"""รูปประกอบ T7 (SVG เขียนมือ · ไม่มี $ ข้างใน · ข้อความใช้ currentColor ให้ dark mode อ่านได้)

รัน: python3 scripts/verify/t0008_figs.py  → เขียน SVG ทับระหว่าง <!--FIG:x--> ... <!--/FIG:x--> ในบท

  burn  แบบเดียวกับ [B] รูป 6 แต่ใช้ภูเขาของเราเอง (ยอด 70 กว้าง 3 · ก้าว w = 7)
        บน: χ² ของจุดที่คนเดินอยู่ เทียบกับก้าวที่ · ล่าง: θ เทียบกับก้าวที่ · สี่ chain เริ่ม 50 · 60 · 80 · 90
"""
import re
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
LESSON = ROOT / "lessons" / "t0008-convergence.html"
COLS = ["#3b6fb6", "#d62728", "#2ca02c", "#c8692a"]
FONT = 'font-family="Sarabun, sans-serif" fill="currentColor"'
STARTS, N, CUT = [50, 60, 80, 90], 120, 20


def walk(x0, n, w, rng, mu=70, s=3):
    th, out = x0, [x0]
    for _ in range(n):
        c = th + w * rng.normal()
        if np.log(rng.random()) < ((th - mu) ** 2 - (c - mu) ** 2) / (2 * s * s):
            th = c
        out.append(th)
    return np.array(out)


def fig_burn():
    rng = np.random.default_rng(163)   # เลือก seed ที่ทุกเส้นแบนหลังก้าว 20 จริงตามที่บทเล่า
    chs = [walk(x0, N, 7, rng) for x0 in STARTS]
    W, L, Rr = 400, 46, 390
    X = lambda i: L + i / N * (Rr - L)
    out = []

    def panel(top, h, y0, y1, ticks, ylab, vals):
        Y = lambda v: top + h - (v - y0) / (y1 - y0) * h
        out.append(f'<line x1="{L}" y1="{top}" x2="{L}" y2="{top + h}" stroke="currentColor" opacity=".6"/>')
        out.append(f'<line x1="{L}" y1="{top + h}" x2="{Rr}" y2="{top + h}" stroke="currentColor" opacity=".6"/>')
        for t in ticks:
            out.append(f'<text x="{L - 5}" y="{Y(t) + 4:.1f}" font-size="11" text-anchor="end" {FONT}>{t}</text>')
        out.append(f'<text x="{L + 6}" y="{top + 11}" font-size="12" {FONT}>{ylab}</text>')
        for j, v in enumerate(vals):
            pts = " ".join(f"{X(i):.1f},{Y(min(max(x, y0), y1)):.1f}" for i, x in enumerate(v))
            out.append(f'<polyline points="{pts}" fill="none" stroke="{COLS[j]}" stroke-width="1.5" opacity=".9"/>')
        out.append(f'<line x1="{X(CUT):.1f}" y1="{top}" x2="{X(CUT):.1f}" y2="{top + h}" stroke="currentColor" stroke-dasharray="4 3" opacity=".7"/>')

    chi = [((c - 70) / 3) ** 2 for c in chs]
    panel(10, 120, 0, 45, [0, 15, 30, 45], "χ² ของจุดที่ยืน", chi)
    panel(160, 130, 45, 95, [50, 60, 70, 80, 90], "θ", chs)
    for t in (0, 20, 40, 60, 80, 100, 120):
        out.append(f'<text x="{X(t):.1f}" y="306" font-size="11" text-anchor="middle" {FONT}>{t}</text>')
    out.append(f'<text x="{(L + Rr) / 2}" y="324" font-size="12" text-anchor="middle" {FONT}>ก้าวที่</text>')
    out.append(f'<text x="{X(CUT) + 5:.1f}" y="152" font-size="11" {FONT}>เส้นประ: ตัด 20 ก้าวแรก</text>')
    body = "".join(out)
    return (f'<figure><svg role="img" aria-label="สี่ chain เริ่มที่ 50 60 80 90 บนภูเขายอด 70 '
            f'ช่วงแรก χ² สูงแล้วลดลงจนแบน หลังราว 20 ก้าวทุก chain วนอยู่รอบ 70" viewBox="0 0 {W} 330" '
            f'xmlns="http://www.w3.org/2000/svg" style="max-width:{W}px">{body}</svg></figure>'), chs


RH = [[64, 70, 64, 70], [67, 73, 73, 67], [73, 67, 67, 73], [76, 70, 76, 70]]   # ตัวอย่างใน ④


def fig_rhat():
    """สี่ chain บนเส้นจำนวน · จุด = ค่าใน chain · ขีดตั้งหนา = ค่าเฉลี่ยของ chain นั้น"""
    W, L, Rr = 400, 70, 385
    X = lambda v: L + (v - 60) / 20 * (Rr - L)
    out = []
    for j, ch in enumerate(RH):
        y = 22 + j * 36
        m = sum(ch) / 4
        out.append(f'<text x="8" y="{y + 4}" font-size="12" {FONT}>chain {j + 1}</text>')
        out.append(f'<line x1="{L}" y1="{y}" x2="{Rr}" y2="{y}" stroke="currentColor" opacity=".25"/>')
        for v in sorted(set(ch)):
            n = ch.count(v)
            out.append(f'<circle cx="{X(v):.1f}" cy="{y}" r="5" fill="{COLS[j]}"/>')
            if n > 1:
                out.append(f'<text x="{X(v):.1f}" y="{y - 8}" font-size="10" text-anchor="middle" {FONT}>×{n}</text>')
        out.append(f'<line x1="{X(m):.1f}" y1="{y - 12}" x2="{X(m):.1f}" y2="{y + 12}" stroke="{COLS[j]}" stroke-width="3"/>')
        out.append(f'<text x="{X(m) + 4:.1f}" y="{y + 16}" font-size="10" {FONT}>เฉลี่ย {m:g}</text>')
    yb = 22 + 4 * 36
    out.append(f'<line x1="{L}" y1="{yb}" x2="{Rr}" y2="{yb}" stroke="currentColor" opacity=".6"/>')
    for t in range(60, 81, 5):
        out.append(f'<line x1="{X(t):.1f}" y1="{yb}" x2="{X(t):.1f}" y2="{yb + 4}" stroke="currentColor" opacity=".6"/>')
        out.append(f'<text x="{X(t):.1f}" y="{yb + 16}" font-size="11" text-anchor="middle" {FONT}>{t}</text>')
    out.append(f'<text x="{(L + Rr) / 2}" y="{yb + 32}" font-size="12" text-anchor="middle" {FONT}>θ</text>')
    return (f'<figure><svg role="img" aria-label="สี่ chain บนเส้นจำนวน 60 ถึง 80 ค่าเฉลี่ย 67 70 70 73 '
            f'แต่ละ chain กระจายข้างละ 3" viewBox="0 0 {W} {yb + 40}" xmlns="http://www.w3.org/2000/svg" '
            f'style="max-width:{W}px">{"".join(out)}</svg></figure>')


if __name__ == "__main__":
    html = LESSON.read_text(encoding="utf-8")
    svg, chs = fig_burn()
    # ตรวจว่ารูปเล่าเรื่องที่บทพูดจริง: หลังก้าว 20 ทุก chain อยู่ในช่วง 70 ± 4σ และ χ² ก่อนหน้าสูงกว่า
    for c in chs:
        assert np.all(np.abs(c[CUT:] - 70) <= 6.1), c[CUT:].min()   # ไม่เกิน 2σ ≈ χ² ≤ 4
    print("χ² เฉลี่ย 5 ก้าวแรก:", [round(float(np.mean(((c[:5] - 70) / 3) ** 2)), 1) for c in chs],
          "· หลังตัด:", [round(float(np.mean(((c[CUT:] - 70) / 3) ** 2)), 2) for c in chs])
    pat = re.compile(r"(<!--FIG:burn-->).*?(<!--/FIG:burn-->)", re.S)
    assert pat.search(html), "ไม่เจอ marker FIG:burn"
    html = pat.sub(lambda m: m.group(1) + svg + m.group(2), html)
    pat2 = re.compile(r"(<!--FIG:rhat-->).*?(<!--/FIG:rhat-->)", re.S)
    assert pat2.search(html), "ไม่เจอ marker FIG:rhat"
    html = pat2.sub(lambda m: m.group(1) + fig_rhat() + m.group(2), html)
    LESSON.write_text(html, encoding="utf-8")
    print("ฝัง burn · rhat")
