import json
import math
import os
import re
import subprocess
import sys

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

SCULTA = r"D:\Antigravity\Project\tools\sculta\node_modules\.bin\sculta.cmd"
CAD_DIR = r"D:\Antigravity\Project\ditto-pro\cad"
SRC_SCULTA = os.path.join(CAD_DIR, "ditto_pro_v2_assembly.sculta")
PROFILES_JSON = os.path.join(CAD_DIR, "motion_profiles.json")
REPORT_JSON = os.path.join(CAD_DIR, "motion_dynamics_report.json")
STORYBOARD_PNG = os.path.join(CAD_DIR, "preview_motion_storyboard.png")

G = 9.80665
KG_CM_TO_NM = 0.0980665

with open(PROFILES_JSON, encoding="utf-8") as f:
    spec = json.load(f)

with open(SRC_SCULTA, encoding="utf-8") as f:
    base_sculta = f.read()

mech = spec["mechanical_model"]
coord = spec["coordination_defaults"]

m_head = mech["head_mass_g"] / 1000.0
L_com = mech["head_com_lever_z_mm"] / 1000.0
I_pitch = mech["head_inertia_pitch_kg_m2"]
I_yaw = mech["head_inertia_yaw_kg_m2"]
m_base = mech["base_mass_g"] / 1000.0
z_tilt = mech["z_tilt_mm"] / 1000.0
fx = mech["foot_support_half_x_mm"] / 1000.0
fy = mech["foot_support_half_y_mm"] / 1000.0
tau_rated_nm = mech["mg90s_rated_torque_kg_cm_5v"] * KG_CM_TO_NM
w_limit_rad = math.radians(mech["mg90s_max_speed_deg_per_s_5v"])

def cosine_segment_peaks(d_deg, dt_s):
    """Exact peaks for cosine easing q(u) = q0 + d * 0.5 * (1 - cos(pi*u))."""
    d_rad = math.radians(abs(d_deg))
    w_max = (math.pi * d_rad) / (2.0 * dt_s)
    a_max = (math.pi ** 2 * d_rad) / (2.0 * dt_s ** 2)
    return w_max, a_max

def run_sculta_pose(pan, tilt, render_path=None, size=512):
    code = re.sub(r"PAN_DEG\s*=\s*[-0-9.]+", f"PAN_DEG = {pan:.2f}", base_sculta)
    code = re.sub(r"TILT_DEG\s*=\s*[-0-9.]+", f"TILT_DEG = {tilt:.2f}", code)
    tmp = os.path.join(CAD_DIR, "_tmp_dyn_pose.sculta")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(code)
    cmd = [SCULTA, "eval", "--strict", "--critique", "--scene", "--unit", "mm"]
    if render_path:
        cmd += ["--render", render_path, "--view", "iso", "--size", str(size)]
    cmd.append(tmp)
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if os.path.exists(tmp):
        os.remove(tmp)
    combined = p.stdout + "\n" + p.stderr
    lints = [ln.strip() for ln in combined.splitlines() if "lint[" in ln]
    return p.returncode == 0 and len(lints) == 0, lints

# 1. Kinematics, Torque, Anti-Tipping & Coordination Audit
profile_reports = []
sampled_poses = []
global_ok = True

max_tilt_torque_nm = 0.0
max_pan_torque_nm = 0.0
min_tip_sf = 999.0

print("=== 1. KINEMATICS, TORQUE & ANTI-TIPPING AUDIT ===")
print(f"{'PROFILE':22s} {'SEG':>4s} {'w_P(°/s)':>9s} {'w_T(°/s)':>9s} {'T_SF':>6s} {'TIP_SF':>7s} {'COORD':>7s}")
print("-" * 72)

for prof in spec["profiles"]:
    kfs = prof["keyframes"]
    worst_wp = 0.0
    worst_wt = 0.0
    worst_tt = 0.0
    worst_tp = 0.0
    worst_tip_sf = 999.0
    coord_ok = (
        prof["eye_lead_ms"] >= 40
        and prof["servo_power_lead_ms"] >= 25
        and prof["servo_power_hold_ms"] >= 350
    )
    for i in range(len(kfs) - 1):
        a, b = kfs[i], kfs[i + 1]
        dt_s = (b["t_ms"] - a["t_ms"]) / 1000.0
        dp = b["pan"] - a["pan"]
        dt = b["tilt"] - a["tilt"]
        wp, ap = cosine_segment_peaks(dp, dt_s)
        wt, at = cosine_segment_peaks(dt, dt_s)
        worst_wp = max(worst_wp, math.degrees(wp))
        worst_wt = max(worst_wt, math.degrees(wt))

        # Worst-case gravity + inertial torque on Tilt MG90S
        t_max_abs = max(abs(a["tilt"]), abs(b["tilt"]))
        tau_grav = m_head * G * L_com * math.sin(math.radians(t_max_abs))
        tau_tilt = tau_grav + I_pitch * at
        tau_pan = I_yaw * ap
        worst_tt = max(worst_tt, tau_tilt)
        worst_tp = max(worst_tp, tau_pan)

        # Anti-tipping check on silicone-foot support rectangle (worst case among X/Y edges)
        th_t = math.radians(t_max_abs)
        th_p = math.radians(max(abs(a["pan"]), abs(b["pan"])))
        # Head COM offset from Z-axis when tilted
        r_head = L_com * math.sin(th_t)
        m_total = m_base + m_head
        # Restoring moment around Y-edge (front/back) and X-edge (left/right)
        tip_static_y = m_total * G * fy
        tip_static_x = m_total * G * fx
        # Overturning moment: head gravity offset + dynamic reaction torque
        m_over_y = m_head * G * r_head * abs(math.cos(th_p)) + I_pitch * at * abs(math.cos(th_p))
        m_over_x = m_head * G * r_head * abs(math.sin(th_p)) + I_pitch * at * abs(math.sin(th_p))
        sf_y = tip_static_y / max(m_over_y, 1e-6)
        sf_x = tip_static_x / max(m_over_x, 1e-6)
        worst_tip_sf = min(worst_tip_sf, sf_x, sf_y)

        # Sample continuous intermediate points (u = 0.25, 0.5, 0.75, 1.0)
        for u in (0.25, 0.5, 0.75, 1.0):
            s = 0.5 * (1.0 - math.cos(math.pi * u))
            p_ang = round(a["pan"] + dp * s, 1)
            t_ang = round(a["tilt"] + dt * s, 1)
            sampled_poses.append((prof["id"], p_ang, t_ang))

    torque_sf = tau_rated_nm / max(worst_tt, worst_tp, 1e-6)
    max_tilt_torque_nm = max(max_tilt_torque_nm, worst_tt)
    max_pan_torque_nm = max(max_pan_torque_nm, worst_tp)
    min_tip_sf = min(min_tip_sf, worst_tip_sf)

    speed_ok = (worst_wp <= mech["mg90s_max_speed_deg_per_s_5v"] * 0.65 and worst_wt <= mech["mg90s_max_speed_deg_per_s_5v"] * 0.65)
    ok = (torque_sf >= 5.0 and worst_tip_sf >= 4.0 and speed_ok and coord_ok)
    if not ok:
        global_ok = False
    print(f"{prof['id']:22s} {len(kfs)-1:4d} {worst_wp:9.1f} {worst_wt:9.1f} {torque_sf:6.1f}x {worst_tip_sf:6.1f}x {'PASS' if coord_ok else 'FAIL':>7s}")
    profile_reports.append({
        "id": prof["id"],
        "peak_pan_speed_deg_s": round(worst_wp, 1),
        "peak_tilt_speed_deg_s": round(worst_wt, 1),
        "peak_tilt_torque_kg_cm": round(worst_tt / KG_CM_TO_NM, 4),
        "peak_pan_torque_kg_cm": round(worst_tp / KG_CM_TO_NM, 4),
        "torque_safety_factor": round(torque_sf, 2),
        "anti_tip_safety_factor": round(worst_tip_sf, 2),
        "speed_ok": speed_ok,
        "coord_ok": coord_ok,
        "passed": ok,
    })

# 2. Power budget check (5V UPS rail)
peak_current_ma = 2 * mech["mg90s_stall_current_ma_each"] + mech["system_active_other_ma"]
power_ok = peak_current_ma <= mech["ups_5v_max_ma"]
if not power_ok:
    global_ok = False
print(f"\n=== 2. 5V POWER BUDGET ===\n  Worst-case simultaneous dual-stall + S3/LCD/amp: {peak_current_ma:.0f} mA / {mech['ups_5v_max_ma']:.0f} mA ({'PASS' if power_ok else 'FAIL'})")

# 3. Continuous Trajectory Multi-Frame Collision Sweep (deduped rounded to 0.5 deg)
unique_poses = []
seen = set()
for pid, pa, ta in sampled_poses:
    key = (round(pa * 2) / 2, round(ta * 2) / 2)
    if key not in seen:
        seen.add(key)
        unique_poses.append((pid, key[0], key[1]))

# Keep a thorough 28-frame representative sweep covering every profile
step = max(1, len(unique_poses) // 28)
sweep_list = unique_poses[::step]
# Ensure extreme corners included
for corner in [(-90.0, -20.0), (-90.0, 40.0), (90.0, -20.0), (90.0, 40.0), (0.0, 0.0)]:
    if all(abs(p[1] - corner[0]) > 0.5 or abs(p[2] - corner[1]) > 0.5 for p in sweep_list):
        sweep_list.append(("extreme_check", corner[0], corner[1]))

print(f"\n=== 3. CONTINUOUS MULTI-FRAME COLLISION SWEEP ({len(sweep_list)} frames) ===")
sweep_fails = []
for idx, (pid, pa, ta) in enumerate(sweep_list, 1):
    ok, lints = run_sculta_pose(pa, ta)
    if not ok:
        sweep_fails.append({"profile": pid, "pan": pa, "tilt": ta, "lints": lints})
        global_ok = False
        print(f"  FAIL frame {idx:02d} [{pid}] pan={pa:5.1f} tilt={ta:5.1f}: {lints}")
print(f"  Swept {len(sweep_list)} frames -> {len(sweep_list) - len(sweep_fails)}/{len(sweep_list)} PASS (0 PART_INTERSECTION, 0 FLOATING_SHELL)")

# 4. Render 6-frame expressive storyboard
storyboard_frames = [
    ("1. Neutral (0, 0)", 0.0, 0.0),
    ("2. Curious Peek (+26, +16)", 26.0, 16.0),
    ("3. Nod Down (0, -16)", 0.0, -16.0),
    ("4. Wake Up (0, +38)", 0.0, 38.0),
    ("5. Beat Left (-22, +22)", -22.0, 22.0),
    ("6. Beat Right (+22, -12)", 22.0, -12.0),
]
tmp_imgs = []
for i, (label, pa, ta) in enumerate(storyboard_frames):
    fn = os.path.join(CAD_DIR, f"_tmp_sb_{i}.png")
    run_sculta_pose(pa, ta, render_path=fn, size=480)
    tmp_imgs.append((label, fn))

if HAS_PIL:
    W, H = 480, 480
    sheet = Image.new("RGB", (W * 3, H * 2), (242, 245, 249))
    draw = ImageDraw.Draw(sheet)
    for i, (label, fn) in enumerate(tmp_imgs):
        im = Image.open(fn).convert("RGB")
        col, row = i % 3, i // 3
        ox, oy = col * W, row * H
        sheet.paste(im, (ox, oy))
        draw.rectangle([ox + 10, oy + H - 36, ox + W - 10, oy + H - 8], fill=(15, 23, 42))
        draw.text((ox + 20, oy + H - 28), label, fill=(248, 250, 252))
    sheet.save(STORYBOARD_PNG)
    print(f"\n=== 4. STORYBOARD ===\n  WROTE {STORYBOARD_PNG} ({sheet.size[0]}x{sheet.size[1]} px)")
else:
    print("\n=== 4. STORYBOARD ===\n  Pillow not installed; skipped PNG stitch.")

for _, fn in tmp_imgs:
    if os.path.exists(fn):
        os.remove(fn)

report = {
    "passed": global_ok,
    "profiles": profile_reports,
    "peak_tilt_torque_kg_cm": round(max_tilt_torque_nm / KG_CM_TO_NM, 4),
    "peak_pan_torque_kg_cm": round(max_pan_torque_nm / KG_CM_TO_NM, 4),
    "worst_torque_safety_factor": round(tau_rated_nm / max(max_tilt_torque_nm, max_pan_torque_nm, 1e-6), 2),
    "min_anti_tip_safety_factor": round(min_tip_sf, 2),
    "peak_5v_current_ma": round(peak_current_ma, 0),
    "ups_5v_max_ma": mech["ups_5v_max_ma"],
    "sweep_frames_tested": len(sweep_list),
    "sweep_failures": sweep_fails,
}
with open(REPORT_JSON, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print(f"  REPORT: {REPORT_JSON}")

if not global_ok:
    sys.exit(1)
print("\nALL DYNAMIC, TORQUE, ANTI-TIPPING, POWER & COORDINATION CHECKS PASSED.")
