import os

OUT_DIR = r"D:\Antigravity\Project\ditto-pro\cad"
W, H, R, T = 60.0, 42.0, 9.0, 1.5

def dxf_line(x1, y1, x2, y2, layer="OUTLINE"):
    return (
        f"0\nLINE\n8\n{layer}\n"
        f"10\n{x1:.4f}\n20\n{y1:.4f}\n30\n0.0\n"
        f"11\n{x2:.4f}\n21\n{y2:.4f}\n31\n0.0\n"
    )

def dxf_arc(cx, cy, r, a0, a1, layer="OUTLINE"):
    return (
        f"0\nARC\n8\n{layer}\n"
        f"10\n{cx:.4f}\n20\n{cy:.4f}\n30\n0.0\n"
        f"40\n{r:.4f}\n50\n{a0:.4f}\n51\n{a1:.4f}\n"
    )

# Single closed CCW contour, bottom-left at (0, 0)
entities = (
    dxf_line(R, 0.0, W - R, 0.0)
    + dxf_arc(W - R, R, R, 270.0, 360.0)
    + dxf_line(W, R, W, H - R)
    + dxf_arc(W - R, H - R, R, 0.0, 90.0)
    + dxf_line(W - R, H, R, H)
    + dxf_arc(R, H - R, R, 90.0, 180.0)
    + dxf_line(0.0, H - R, 0.0, R)
    + dxf_arc(R, R, R, 180.0, 270.0)
)

dxf = (
    "0\nSECTION\n2\nHEADER\n"
    "9\n$ACADVER\n1\nAC1009\n"
    "9\n$INSUNITS\n70\n4\n"
    "9\n$EXTMIN\n10\n0.0\n20\n0.0\n30\n0.0\n"
    f"9\n$EXTMAX\n10\n{W:.4f}\n20\n{H:.4f}\n30\n0.0\n"
    "0\nENDSEC\n"
    "0\nSECTION\n2\nENTITIES\n"
    + entities
    + "0\nENDSEC\n0\nEOF\n"
)

dxf_path = os.path.join(OUT_DIR, "acrylic_black_mirror_faceplate_60x42_R9.dxf")
with open(dxf_path, "w", encoding="ascii") as f:
    f.write(dxf)

# 1:1 annotated SVG dimension sheet (scale 8 px/mm for crisp preview)
S = 8.0
MX, MY = 80.0, 80.0
sw, sh = W * S + 2 * MX, H * S + 2 * MY

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{sw:.0f}" height="{sh:.0f}" viewBox="0 0 {sw:.0f} {sh:.0f}">
  <rect width="100%" height="100%" fill="#0f172a"/>
  <text x="{MX}" y="38" fill="#f8fafc" font-family="Segoe UI,Arial,sans-serif" font-size="20" font-weight="700">Ditto-Pro V2.0 — Black-Mirror Acrylic Faceplate (1:1 Cutting Sheet)</text>
  <text x="{MX}" y="60" fill="#94a3b8" font-family="Segoe UI,Arial,sans-serif" font-size="12">Material: 1.5 mm Dark Semi-Transparent / Smoke Black Acrylic (嘉立创亚克力面板券) · Contour: 60.0 × 42.0 mm, R9.0 mm</text>
  <rect x="{MX}" y="{MY}" width="{W*S:.1f}" height="{H*S:.1f}" rx="{R*S:.1f}" ry="{R*S:.1f}" fill="#020617" fill-opacity="0.92" stroke="#38bdf8" stroke-width="2.2"/>
  <!-- Active 1.69" ST7789 window reference (dashed, NOT cut!) -->
  <rect x="{MX + (W-31.0)/2*S:.1f}" y="{MY + (H-29.0)/2*S:.1f}" width="{31.0*S:.1f}" height="{29.0*S:.1f}" rx="{5.0*S:.1f}" fill="none" stroke="#34d399" stroke-width="1.2" stroke-dasharray="6,5"/>
  <text x="{MX + W*S/2:.1f}" y="{MY + H*S/2 - 6:.1f}" fill="#34d399" font-family="Consolas,monospace" font-size="12" text-anchor="middle">1.69" ST7789 Active View Area (31×29mm)</text>
  <text x="{MX + W*S/2:.1f}" y="{MY + H*S/2 + 14:.1f}" fill="#64748b" font-family="Consolas,monospace" font-size="11" text-anchor="middle">NO CUTOUT — Flush Black-Mirror Window</text>
  <!-- Outer dimensions -->
  <line x1="{MX}" y1="{MY + H*S + 26}" x2="{MX + W*S}" y2="{MY + H*S + 26}" stroke="#e2e8f0" stroke-width="1.2"/>
  <text x="{MX + W*S/2}" y="{MY + H*S + 44}" fill="#e2e8f0" font-family="Consolas,monospace" font-size="13" text-anchor="middle">60.0 mm</text>
  <line x1="{MX + W*S + 26}" y1="{MY}" x2="{MX + W*S + 26}" y2="{MY + H*S}" stroke="#e2e8f0" stroke-width="1.2"/>
  <text x="{MX + W*S + 48}" y="{MY + H*S/2 + 4}" fill="#e2e8f0" font-family="Consolas,monospace" font-size="13" text-anchor="middle" transform="rotate(-90 {MX + W*S + 48} {MY + H*S/2 + 4})">42.0 mm</text>
  <text x="{MX + 16}" y="{MY + 24}" fill="#38bdf8" font-family="Consolas,monospace" font-size="12">R9.0 mm (4×)</text>
  <text x="{MX + W*S/2}" y="{MY + H*S + 66}" fill="#94a3b8" font-family="Segoe UI,Arial,sans-serif" font-size="11" text-anchor="middle">Upload DXF directly (1 closed loop, 4 LINE + 4 ARC, mm) · Thickness: 1.5 mm</text>
</svg>
'''
svg_path = os.path.join(OUT_DIR, "acrylic_black_mirror_faceplate_60x42_R9.svg")
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg)

print("WROTE", dxf_path, os.path.getsize(dxf_path), "B")
print("WROTE", svg_path, os.path.getsize(svg_path), "B")
