import os
import re
import subprocess
import sys

SCULTA = r"D:\Antigravity\Project\tools\sculta\node_modules\.bin\sculta.cmd"
CAD_DIR = r"D:\Antigravity\Project\ditto-pro\cad"
SRC = os.path.join(CAD_DIR, "ditto_pro_v2_assembly.sculta")

with open(SRC, encoding="utf-8") as f:
    base_code = f.read()

poses = [
    ("neutral", 0.0, 0.0, None),
    ("tilt_up_40deg", 0.0, 40.0, os.path.join(CAD_DIR, "preview_tilt_up_40deg.png")),
    ("tilt_down_20deg", 0.0, -20.0, os.path.join(CAD_DIR, "preview_tilt_down_20deg.png")),
    ("diag_right_up", 90.0, 40.0, None),
    ("diag_left_down", -90.0, -20.0, None),
]

all_ok = True
print(f"{'POSE':18s} {'PAN':>6s} {'TILT':>6s} {'HEAD_CLR(mm)':>13s} {'LINT_WARNS':>11s} {'STATUS'}")
print("-" * 68)

for name, pan, tilt, render_path in poses:
    code = re.sub(r"PAN_DEG\s*=\s*[-0-9.]+", f"PAN_DEG = {pan:.1f}", base_code)
    code = re.sub(r"TILT_DEG\s*=\s*[-0-9.]+", f"TILT_DEG = {tilt:.1f}", code)
    tmp_sc = os.path.join(CAD_DIR, f"_tmp_sweep_{name}.sculta")
    with open(tmp_sc, "w", encoding="utf-8") as f:
        f.write(code)
    cmd = [SCULTA, "eval", "--strict", "--critique", "--scene", "--unit", "mm"]
    if render_path:
        cmd += ["--render", render_path, "--view", "iso", "--size", "768"]
    cmd.append(tmp_sc)
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    os.remove(tmp_sc)
    combined = p.stdout + "\n" + p.stderr
    lints = [ln.strip() for ln in combined.splitlines() if "lint[" in ln]
    m_hf = re.search(r"head_front_shell:.*?bbox=\[[^\]]*?,[^\]]*?,([-0-9.]+)\]", combined)
    clr = float(m_hf.group(1)) - 56.0 if m_hf else -99.0
    ok = (p.returncode == 0 and len(lints) == 0 and clr > 0.0)
    if not ok:
        all_ok = False
    print(f"{name:18s} {pan:6.1f} {tilt:6.1f} {clr:13.2f} {len(lints):11d} {'PASS' if ok else 'FAIL'}")
    for ln in lints:
        print("   ", ln)

if not all_ok:
    sys.exit(1)
print("\nALL 5 EXTREME GIMBAL POSES PASSED STRICT CRITIQUE (0 INTERSECTIONS, 0 FLOATING SHELLS).")
