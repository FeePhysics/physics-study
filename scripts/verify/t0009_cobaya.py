"""T8 · ส่งงานให้ Cobaya (lessons/t0009-cobaya.html)

รันตัวอย่างรูป 2 ของ [C] ด้วย Cobaya จริง → วิเคราะห์ด้วย GetDist → ตรวจทุกตัวเลขในบท/ข้อฝึก → ฝัง triangle plot

ต้องมี:  pip install cobaya getdist   (ไม่อยู่ใน requirements.txt เพราะหนัก · ใช้แค่บทนี้)
รัน:     python3 scripts/verify/t0009_cobaya.py          (ใช้ chain เดิมใน build/t8chains ถ้ามี)
         python3 scripts/verify/t0009_cobaya.py --rerun  (รัน Cobaya ใหม่ · ไม่กี่นาที)
"""
import math, pathlib, re, sys
import numpy as np
import sympy as sp
from sympy import Rational as R

ROOT = pathlib.Path(__file__).resolve().parents[2]
LESSON = ROOT / "lessons" / "t0009-cobaya.html"
OUT = ROOT / "build" / "t8chains"
ok = 0


def chk(name, cond, show=""):
    global ok
    assert cond, f"{name} ✗ {show}"
    ok += 1
    print("✓", name, show)


# ── อินพุต = รูป 2 ของ [C] หน้า 4 (ตัวต่อตัว · เพิ่มแค่ seed กับ output) ──
INFO = {
    "params": {
        "x": {"prior": {"dist": "uniform", "min": 0, "max": 2}, "ref": {"dist": "norm", "loc": 0.75, "scale": 0.1}, "proposal": 0.01},
        "y": {"prior": [0, 2], "ref": {"dist": "norm", "loc": 0.75, "scale": 0.1}, "proposal": 0.01},
        "r": {"derived": "lambda x, y: np.sqrt(x**2 + y**2)"},
        "theta": {"derived": "lambda x, y: np.arctan(y / x)", "latex": r"\theta"},
    },
    "prior": {"x_eq_y_band": "lambda x, y: stats.norm.logpdf(x - y, loc=0, scale=0.3)"},
    "likelihood": {"ring": "lambda x, y: stats.norm.logpdf(np.sqrt(x**2 + y**2), loc=1, scale=0.02)"},
    "sampler": {"mcmc": {"Rminus1_stop": 0.001, "seed": 1}},
    "output": str(OUT / "ring"), "force": True,
}

if "--rerun" in sys.argv or not (OUT / "ring.1.txt").exists():
    from cobaya.run import run
    OUT.mkdir(parents=True, exist_ok=True)
    run(INFO)

rows = np.loadtxt(OUT / "ring.1.txt")
head = open(OUT / "ring.1.txt").readline().split()[1:]
col = {n: i for i, n in enumerate(head)}
print("   คอลัมน์:", head)
print("   แถว:", len(rows))

# ── ③ ความสัมพันธ์ของคอลัมน์ (ทุกแถว) ──
mlp, mlpr, chi2 = rows[:, col["minuslogpost"]], rows[:, col["minuslogprior"]], rows[:, col["chi2"]]
chk("minuslogpost = minuslogprior + chi2/2 ทุกแถว", np.allclose(mlp, mlpr + chi2 / 2, atol=1e-6))
chk("minuslogprior__0 = ln 4 ทุกแถว", np.allclose(rows[:, col["minuslogprior__0"]], math.log(4), atol=1e-6))
r = rows[:, col["r"]]
chi_pred = ((r - 1) / 0.02) ** 2 + 2 * math.log(0.02 * math.sqrt(2 * math.pi))
chk("chi2 = ((r−1)/0.02)² + 2 ln(0.02√2π) ทุกแถว", np.allclose(chi2, chi_pred, atol=1e-4))
chk("r = √(x²+y²) ทุกแถว", np.allclose(r, np.hypot(rows[:, col["x"]], rows[:, col["y"]]), atol=1e-6))

# ── ข้อ 1 ⭐ บทบาท + derived ──
chk("1.1 sampled = 2 (x, y มี prior)", sum("prior" in v for v in INFO["params"].values()) == 2)
chk("1.2 derived = 2 (r, theta)", sum("derived" in v for v in INFO["params"].values()) == 2)
chk("1.3 r ที่ (0.6, 0.8) = 1", sp.sqrt(R(6, 10) ** 2 + R(8, 10) ** 2) == 1)

# ── ข้อ 2 ⭐ prior ──
chk("2.1 ความสูง uniform(0,2) = 1/2", R(1, 2 - 0) == R(1, 2))
chk("2.2 ความสูงร่วม (x,y) = 1/4", R(1, 2) * R(1, 2) == R(1, 4))
chk("2.3 −ln(1/4) ≈ 1.386", abs(float(-sp.log(R(1, 4))) - 1.386) < 5e-4, f"{float(-sp.log(R(1,4))):.4f}")

# ── ข้อ 3 ⭐⭐ ไฟล์ chain ──
w4 = rows[:4, col["weight"]]
chk("3.1 สี่แถวแรก น้ำหนักรวม 5", w4.sum() == 5, str(w4))
n_all = len(rows); n_keep = n_all - int(0.3 * n_all)
chk("3.2 ignore_rows 0.3 เหลือ 18816", (n_all, n_keep) == (26880, 18816), f"{n_all} → {n_keep}")
wsum = rows[int(0.3 * n_all):, col["weight"]].sum()
acc = n_keep / wsum
chk("3.3 อัตรารับ = แถว ÷ น้ำหนักรวม ≈ 0.18", wsum == 107149 and abs(acc - 0.1756) < 1e-3, f"{n_keep}/{int(wsum)} = {acc:.4f}")

# ── ข้อ 4 ⭐⭐ chi2 ──
c0 = 2 * math.log(0.02 * math.sqrt(2 * math.pi))
chk("4.0 chi2 ต่ำสุด (r = 1) ≈ −5.99", abs(c0 + 5.99) < 5e-3, f"{c0:.4f}")
chk("4.1 r = 1.04 ห่าง 2σ", sp.Rational(4, 100) / sp.Rational(2, 100) == 2)
chk("4.2 chi2 ที่ r = 1.04 = −5.99 + 4 = −1.99", abs((-5.99 + 4) - (-1.99)) < 1e-9)
chk("4.3 minuslogpost = 1.16 + (−1.99)/2 = 0.165", abs(1.16 + (-1.99) / 2 - 0.165) < 1e-9)

# ── ข้อ 5 ⭐⭐⭐ ผลจาก GetDist ──
import matplotlib; matplotlib.use("Agg"); matplotlib.rcParams["svg.fonttype"] = "path"
import logging; logging.disable(logging.WARNING)
from getdist import loadMCSamples, plots
s = loadMCSamples(str(OUT / "ring"), settings={"ignore_rows": 0.3})
ms = s.getMargeStats()
tab = {}
for p in ["x", "y", "r", "theta"]:
    d = ms.parWithName(p)
    tab[p] = (d.mean, d.err, d.limits[0].lower, d.limits[0].upper, d.limits[1].lower, d.limits[1].upper)
    print(f"   {p}: mean {d.mean:.4f} · sd {d.err:.4f} · 68% [{d.limits[0].lower:.4f}, {d.limits[0].upper:.4f}] · 95% [{d.limits[1].lower:.4f}, {d.limits[1].upper:.4f}]")
m, e, l1, u1, l2, u2 = tab["r"]
# ตัวเลขที่บทพิมพ์ (ปัดสามตำแหน่ง)
BOOK = {"r": (1.000, 0.020, 0.980, 1.020, 0.961, 1.039), "x": (0.687, 0.158, 0.574, 0.872, 0.377, 0.964)}
for p, vals in BOOK.items():
    chk(f"ตาราง GetDist ของ {p} ตรงกับที่บทพิมพ์", np.allclose(tab[p], vals, atol=6e-4), str(np.round(tab[p], 3)))
chk("5.1 ครึ่งความกว้าง 68% ของ r ≈ 0.02", abs((u1 - l1) / 2 - 0.02) < 5e-4, f"{(u1-l1)/2:.4f}")
chk("5.2 เท่ากับ scale ของ likelihood (0.02) ⇒ 1 เท่า", abs((u1 - l1) / 2 / 0.02 - 1) < 0.03)
chk("5.3 ช่วง 95% กว้างราว 2 เท่าของช่วง 68%", abs((u2 - l2) / (u1 - l1) - 2) < 0.05, f"{(u2-l2)/(u1-l1):.3f}")
chk("5.3 ใช้ตัวเลขในตาราง: 0.078/0.040 ≈ 2", abs((1.039 - 0.961) / (1.020 - 0.980) - 1.95) < 1e-9)

# ── triangle plot ──
g = plots.get_subplot_plotter(width_inch=3.4)   # เล็กลง ⇒ ตัวอักษรใหญ่ขึ้นเมื่อย่อลงจอมือถือ
g.settings.axes_fontsize = 10
g.settings.axes_labelsize = 13
g.triangle_plot(s, ["x", "y"], filled=True)
tmp = OUT / "tri.svg"
g.fig.savefig(tmp, transparent=True)
svg = tmp.read_text()
svg = svg[svg.index("<svg"):]
svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)           # คอมเมนต์ของ matplotlib มี LaTeX ดิบ ($) ⇒ ตัดทิ้ง
svg = re.sub(r"<metadata>.*?</metadata>", "", svg, flags=re.S)
svg = re.sub(r"\n\s*", "\n", svg)
svg = re.sub(r"#000000", "currentColor", svg)          # ตัวอักษร/แกนดำ → สีตามธีม (dark mode อ่านได้)
svg = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', 'style="max-width:420px;width:100%;height:auto"', svg, count=1)
svg = svg.replace("<svg ", '<svg fill="currentColor" role="img" aria-label="triangle plot จาก GetDist ของ x กับ y: วงแหวนรัศมี 1 ตัดด้วยแถบ x = y ช่องล่างซ้ายคือ contour 68% และ 95% ช่องบนสุดและขวาสุดคือ posterior ของ x และ y แยกตัว" ', 1)
assert "$" not in svg
html = LESSON.read_text(encoding="utf-8")
pat = re.compile(r"(<!--FIG:tri-->).*?(<!--/FIG:tri-->)", re.S)
assert pat.search(html), "ไม่เจอ marker FIG:tri"
html = pat.sub(lambda mm: mm.group(1) + "<figure>" + svg + "</figure>" + mm.group(2), html)
LESSON.write_text(html, encoding="utf-8")
print(f"   ฝัง triangle plot ({len(svg)//1024} KB)")
print(f"\nผ่าน {ok} ข้อ")
