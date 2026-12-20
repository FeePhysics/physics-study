"""รูปประกอบ T9 (SVG เขียนมือ · ไม่มี $ ข้างใน · ข้อความใช้ currentColor ให้ dark mode อ่านได้)

รัน: python3 scripts/verify/t0010_figs.py → เขียน SVG ทับระหว่าง <!--FIG:x--> ... <!--/FIG:x--> ในบท

  edd     likelihood ของ Eddington (1.61 ± 0.40 arcsec) · เส้นตั้งที่คำทำนาย Newton 0.87 และ Einstein 1.74
          จุดบนเส้นโค้ง = ความสูงที่แต่ละทฤษฎีได้ = evidence ของทฤษฎีที่ไม่มีพารามิเตอร์ ([B] เฉลย 4.6 (ii) (192))
  teller  หมอดูสองคน: A วางเดิมพันทั้งหมดที่เลข 7 · B กระจายเท่า ๆ กันที่ 5–9 (ลูกบอลเลข 1–10)
"""
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
LESSON = ROOT / "lessons" / "t0010-evidence-1.html"   # รูปทั้งสองอยู่ในภาค 1
FONT = 'font-family="Sarabun, sans-serif" fill="currentColor"'
RED, BLUE, ORANGE, GREEN = "#d62728", "#3b6fb6", "#c8692a", "#2ca02c"


def txt(x, y, s, size=12, anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" {FONT}{extra}>{s}</text>'


def fig_edd():
    m, s, aN, aE = 1.61, 0.40, 0.87, 1.74
    L = lambda a: math.exp(-(a - m) ** 2 / (2 * s * s))          # สูงสุด = 1 ที่ยอด (หน่วยเทียบ)
    W, H, left, right, top, base = 400, 250, 40, 390, 20, 200
    a0, a1 = 0.0, 3.0
    X = lambda a: left + (a - a0) / (a1 - a0) * (right - left)
    Y = lambda v: base - v * (base - top)
    out = [f'<line x1="{left}" y1="{base}" x2="{right}" y2="{base}" stroke="currentColor" opacity=".6"/>',
           f'<line x1="{left}" y1="{top}" x2="{left}" y2="{base}" stroke="currentColor" opacity=".6"/>']
    for t in [0, 0.5, 1, 1.5, 2, 2.5, 3]:
        out.append(f'<line x1="{X(t):.1f}" y1="{base}" x2="{X(t):.1f}" y2="{base + 4}" stroke="currentColor" opacity=".6"/>')
        out.append(txt(X(t), base + 17, f"{t:g}", 11, "middle"))
    out.append(txt((left + right) / 2, base + 36, "มุมเบน α (arcsec)", 12, "middle"))
    for v in [0, 0.5, 1]:
        out.append(txt(left - 5, Y(v) + 4, f"{v:g}", 11, "end"))
    out.append(txt(left + 4, top - 6, "likelihood (เทียบกับยอด = 1)", 11))
    pts = " ".join(f"{X(a0 + (a1 - a0) * i / 300):.1f},{Y(L(a0 + (a1 - a0) * i / 300)):.1f}" for i in range(301))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{RED}" stroke-width="2.5" stroke-dasharray="7 5"/>')
    for a, col, name in [(aN, ORANGE, "Newton 0.87"), (aE, BLUE, "Einstein 1.74")]:
        h = L(a)
        out.append(f'<line x1="{X(a):.1f}" y1="{base}" x2="{X(a):.1f}" y2="{Y(h):.1f}" stroke="{col}" stroke-width="3"/>')
        out.append(f'<circle cx="{X(a):.1f}" cy="{Y(h):.1f}" r="5" fill="{col}"/>')
        dx, anc = (-8, "end") if a < m else (8, "start")
        out.append(txt(X(a) + dx, Y(h) - 4, f"{name} · สูง {h:.2f}", 12, anc))
    out.append(txt(X(m) - 8, Y(1) + 6, "วัดได้ 1.61", 11, "end"))
    svg = (f'<svg role="img" aria-label="likelihood ของ Eddington ยอดที่ 1.61 กว้าง 0.40 · ที่คำทำนาย Einstein 1.74 สูง 0.95 · '
           f'ที่คำทำนาย Newton 0.87 สูง 0.18" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="max-width:{W}px">'
           + "".join(out) + "</svg>")
    # ตัวเลขที่บทเล่า
    assert round(L(aE), 2) == 0.95 and round(L(aN), 2) == 0.18
    assert abs(L(aE) / L(aN) - 5.25) < 0.01
    return svg


def fig_teller():
    W, H, left, right, base, top = 400, 230, 70, 390, 190, 30
    bw = (right - left) / 10
    out = []
    rows = [("หมอดู A", {7: 1.0}, ORANGE, 0), ("หมอดู B", {k: 0.2 for k in range(5, 10)}, BLUE, 1)]
    hgt = 62
    for name, bets, col, r in rows:
        b = top + r * (hgt + 22) + hgt
        out.append(txt(8, b - 6, name, 12))
        out.append(f'<line x1="{left}" y1="{b}" x2="{right}" y2="{b}" stroke="currentColor" opacity=".5"/>')
        for k, v in bets.items():
            x = left + (k - 1) * bw
            out.append(f'<rect x="{x + 3:.1f}" y="{b - v * hgt:.1f}" width="{bw - 6:.1f}" height="{v * hgt:.1f}" fill="{col}" opacity=".8"/>')
            out.append(txt(x + bw / 2, b - v * hgt - 4, "1" if v == 1 else "1/5", 11, "middle"))
    for k in range(1, 11):
        out.append(txt(left + (k - 0.5) * bw, base + 16, str(k), 11, "middle"))
    out.append(txt((left + right) / 2, base + 34, "เลขบนลูกบอล", 12, "middle"))
    svg = (f'<svg role="img" aria-label="หมอดู A วางความน่าจะเป็น 1 ทั้งหมดที่เลข 7 · หมอดู B วาง 1/5 ที่เลข 5 6 7 8 9" '
           f'viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="max-width:{W}px">' + "".join(out) + "</svg>")
    return svg


def put(html, key, svg):
    pat = re.compile(rf"(<!--FIG:{key}-->).*?(<!--/FIG:{key}-->)", re.S)
    assert pat.search(html), f"ไม่เจอ marker FIG:{key}"
    return pat.sub(lambda mm: mm.group(1) + "<figure>" + svg + "</figure>" + mm.group(2), html)


if __name__ == "__main__":
    html = LESSON.read_text(encoding="utf-8")
    html = put(html, "edd", fig_edd())
    html = put(html, "teller", fig_teller())
    assert "$" not in fig_edd() + fig_teller()
    LESSON.write_text(html, encoding="utf-8")
    print("✅ เขียนรูป edd · teller แล้ว")
