import os, re, subprocess, sys

SCULTA = r"D:\Antigravity\Project\tools\sculta\node_modules\.bin\sculta.cmd"
CAD = r"D:\Antigravity\Project\ditto-pro\cad"
SRC = os.path.join(CAD, "ditto_pro_v2_jlc_free_sprue.sculta")

with open(SRC, encoding="utf-8") as f:
    src = f.read()

plates = [
    ("JLC_Free_1of2_Base_Lid", "plate1_base_lid"),
    ("JLC_Free_2of2_Head_Neck_Btn", "plate2_head_neck_btn"),
]

total_cm3 = 0.0
all_ok = True
for fname, pname in plates:
    tmp = os.path.join(CAD, f"_tmp_{fname}.sculta")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(src + f"\nexport_plate = {pname}\n")
    out_stl = os.path.join(CAD, f"{fname}.stl")
    out_png = os.path.join(CAD, f"_tmp_{fname}.png")
    p = subprocess.run([
        SCULTA, "eval", "--strict", "--critique", "--unit", "mm",
        "--out", out_stl,
        "--render", out_png, "--view", "iso", "--size", "640",
        tmp
    ], capture_output=True, text=True, encoding="utf-8")
    os.remove(tmp)
    combined = p.stdout + "\n" + p.stderr
    if p.returncode != 0:
        print(f"FAIL {fname}: rc={p.returncode}\n{combined[:600]}")
        all_ok = False
        continue
    m = re.search(r"export_plate:.*?WT=(\w+)\s+NM=(\d+)\s+B=(\d+).*?vol=([0-9.]+).*?size=\[([0-9.]+),([0-9.]+),([0-9.]+)\]", combined)
    lints = [ln.strip() for ln in combined.splitlines() if "FLOATING_SHELL" in ln and "export_plate" in ln]
    vol_cm3 = float(m.group(4)) / 1000.0 if m else 0.0
    sx, sy, sz_mm = (float(m.group(5)), float(m.group(6)), float(m.group(7))) if m else (999, 999, 999)
    total_cm3 += vol_cm3
    fsize = os.path.getsize(out_stl) if os.path.exists(out_stl) else 0
    bbox_ok = max(sx, sy, sz_mm) <= 98.0
    if not bbox_ok:
        all_ok = False
    print(f"{fname:28s} WT={m.group(1)} NM={m.group(2)} B={m.group(3)} vol={vol_cm3:5.2f}cm3  size={sx/10:.2f}x{sy/10:.2f}x{sz_mm/10:.2f}cm ({'OK' if bbox_ok else 'OVER 10cm'})  STL={fsize:,}B")
    for ln in lints:
        print("  ", ln)
        all_ok = False

print(f"\nCOMBINED VOLUME = {total_cm3:.2f} cm3 (limit: 70.00 cm3 -> {'PASS' if total_cm3 <= 69.5 else 'OVER LIMIT'})")

try:
    from PIL import Image, ImageDraw
    im1 = Image.open(os.path.join(CAD, "_tmp_JLC_Free_1of2_Base_Lid.png")).convert("RGB")
    im2 = Image.open(os.path.join(CAD, "_tmp_JLC_Free_2of2_Head_Neck_Btn.png")).convert("RGB")
    sheet = Image.new("RGB", (1280, 640), (242, 245, 249))
    sheet.paste(im1, (0, 0))
    sheet.paste(im2, (640, 0))
    d = ImageDraw.Draw(sheet)
    d.rectangle([16, 598, 624, 628], fill=(15, 23, 42))
    d.text((28, 606), "Plate 1/2: Vertical Stack Base+Lid (<10x10x10cm)", fill=(248, 250, 252))
    d.rectangle([656, 598, 1264, 628], fill=(15, 23, 42))
    d.text((668, 606), "Plate 2/2: Compact Head+Back+Neck+PTT (<10x10x10cm)", fill=(248, 250, 252))
    out_prev = os.path.join(CAD, "preview_jlc_free_plates.png")
    sheet.save(out_prev)
    print(f"WROTE {out_prev}")
except Exception as e:
    print("PIL stitch skipped:", e)

for fname, _ in plates:
    tp = os.path.join(CAD, f"_tmp_{fname}.png")
    if os.path.exists(tp):
        os.remove(tp)

if not all_ok or total_cm3 > 69.5:
    sys.exit(1)
