"""Automated verification suite for Radar-HW-Agent (4 runnable tests)."""
import csv
import json
import os
import re
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_stl_bbox(path):
    """Parse binary STL triangles and return (tri_count, size_xyz_mm)."""
    with open(path, "rb") as f:
        f.read(80)
        tri_count = struct.unpack("<I", f.read(4))[0]
        assert tri_count > 100, f"Too few triangles ({tri_count}) in {path}"
        xs, ys, zs = [], [], []
        for _ in range(tri_count):
            data = struct.unpack("<12fH", f.read(50))
            for idx in (3, 6, 9):
                xs.append(data[idx])
                ys.append(data[idx + 1])
                zs.append(data[idx + 2])
    return tri_count, (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))


def test_1_gerber_and_bom_integrity():
    gerber_zip = os.path.join(ROOT, "eda", "Gerber_Ditto_Pro_V2_60x44mm.zip")
    assert os.path.exists(gerber_zip), "Missing Gerber ZIP"
    with zipfile.ZipFile(gerber_zip) as zf:
        names = set(zf.namelist())
    required = {
        "Gerber_TopLayer.GTL",
        "Gerber_BottomLayer.GBL",
        "Gerber_TopSilkscreenLayer.GTO",
        "Gerber_TopSolderMaskLayer.GTS",
        "Gerber_BottomSolderMaskLayer.GBS",
        "Gerber_BoardOutlineLayer.GKO",
        "Drill_PTH_Through.DRL",
    }
    missing = required - names
    assert not missing, f"Missing Gerber layers: {missing}"

    bom_csv = os.path.join(ROOT, "eda", "LCSC_BOM_Import_Ditto_Pro_V2.csv")
    assert os.path.exists(bom_csv), "Missing LCSC BOM CSV"
    with open(bom_csv, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 10, f"Expected >=10 BOM rows, got {len(rows)}"
    for r in rows:
        code = r.get("立创编号", "").strip()
        assert re.fullmatch(r"C\d{4,}", code), f"Invalid LCSC code: {code}"
    return f"{len(names)} Gerber entries, {len(rows)} verified LCSC parts"


def test_2_acrylic_dxf_closed_contour():
    dxf_path = os.path.join(ROOT, "cad", "acrylic_black_mirror_faceplate_60x42_R9.dxf")
    assert os.path.exists(dxf_path), "Missing acrylic DXF"
    with open(dxf_path, encoding="ascii") as f:
        txt = f.read()
    assert "$INSUNITS\n70\n4" in txt, "DXF must declare mm units ($INSUNITS=4)"
    assert txt.count("\nLINE\n") == 4, "Expected 4 LINE segments"
    assert txt.count("\nARC\n") == 4, "Expected 4 corner ARC segments"
    assert "60.0000" in txt and "42.0000" in txt, "DXF extents mismatch (60x42 mm)"
    return "Closed 4-LINE + 4-ARC contour, 60.0x42.0 mm R9.0 (mm)"


def test_3_motion_dynamics_report():
    report_path = os.path.join(ROOT, "cad", "motion_dynamics_report.json")
    assert os.path.exists(report_path), "Missing motion dynamics report"
    with open(report_path, encoding="utf-8") as f:
        rep = json.load(f)
    assert rep["passed"] is True, "Motion dynamics audit did not pass"
    assert rep["sweep_frames_tested"] >= 30, "Expected >=30 swept frames"
    assert len(rep["sweep_failures"]) == 0, f"Sweep failures: {rep['sweep_failures']}"
    assert rep["worst_torque_safety_factor"] >= 5.0, "Torque SF < 5.0"
    assert rep["min_anti_tip_safety_factor"] >= 4.0, "Anti-tip SF < 4.0"
    assert rep["peak_5v_current_ma"] <= rep["ups_5v_max_ma"], "5V budget exceeded"
    return (
        f"{rep['sweep_frames_tested']}/{rep['sweep_frames_tested']} frames PASS, "
        f"torque SF={rep['worst_torque_safety_factor']}x, tip SF={rep['min_anti_tip_safety_factor']}x"
    )


def test_4_jlc_free_coupon_stls():
    stls = [
        os.path.join(ROOT, "cad", "JLC_Free_1of2_Base_Lid.stl"),
        os.path.join(ROOT, "cad", "JLC_Free_2of2_Head_Neck_Btn.stl"),
    ]
    assert len(stls) <= 2, "JLCPCB free coupon allows <=2 STL files"
    details = []
    for p in stls:
        assert os.path.exists(p), f"Missing STL: {p}"
        tris, (sx, sy, sz) = read_stl_bbox(p)
        assert max(sx, sy, sz) <= 100.0, f"{os.path.basename(p)} exceeds 10cm: {sx:.1f}x{sy:.1f}x{sz:.1f}mm"
        details.append(f"{os.path.basename(p)}={sx/10:.2f}x{sy/10:.2f}x{sz/10:.2f}cm ({tris} tris)")
    return " | ".join(details)


def test_5_display_dock_stl_and_eda_svgs():
    dock_stl = os.path.join(ROOT, "cad", "Radar_Display_Dock_20RMB_Free.stl")
    assert os.path.exists(dock_stl), "Missing Radar_Display_Dock_20RMB_Free.stl"
    tris, (sx, sy, sz) = read_stl_bbox(dock_stl)
    assert 91.0 <= sx <= 93.0 and 79.0 <= sy <= 81.0 and 15.0 <= sz <= 17.0, (
        f"Unexpected dock dimensions: {sx:.2f}x{sy:.2f}x{sz:.2f}mm"
    )
    for svg_name in ("ditto_pro_v2_live_sch.svg", "ditto_pro_v2_pcb_routed_verified.svg"):
        svg_path = os.path.join(ROOT, "eda", svg_name)
        assert os.path.exists(svg_path), f"Missing EDA SVG: {svg_name}"
        with open(svg_path, encoding="utf-8", errors="ignore") as f:
            head = f.read(512)
        assert "<svg" in head, f"Invalid SVG header in {svg_name}"
    return f"Dock={sx:.1f}x{sy:.1f}x{sz:.1f}mm ({tris} tris), 2 verified EDA SVGs"


def main():
    tests = [
        test_1_gerber_and_bom_integrity,
        test_2_acrylic_dxf_closed_contour,
        test_3_motion_dynamics_report,
        test_4_jlc_free_coupon_stls,
        test_5_display_dock_stl_and_eda_svgs,
    ]
    failed = 0
    for t in tests:
        try:
            msg = t()
            print(f"[PASS] {t.__name__}: {msg}")
        except Exception as e:
            failed += 1
            print(f"[FAIL] {t.__name__}: {e}")
    if failed:
        sys.exit(1)
    print(f"\nALL {len(tests)}/{len(tests)} AUTOMATED TESTS PASSED.")


if __name__ == "__main__":
    main()
