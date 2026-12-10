"""T8 · ส่งงานให้ Cobaya (lessons/t0009-cobaya.html)

ตัวอย่างหลัก: ภูเขาของ T7 (ยอด 70 กว้าง 3) · ตัวอย่างจาก paper: รูป 2 ของ [C]
รันทั้งสองด้วย Cobaya จริง → วิเคราะห์ด้วย GetDist → ตรวจทุกตัวเลขในบท/ข้อฝึก → ฝัง triangle plot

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

MOUNT = {
    "likelihood": {"mountain": "lambda theta: -(theta - 70)**2 / 18"},
    "params": {"theta": {"prior": {"min": 40, "max": 100}, "ref": 55, "proposal": 3, "latex": r"\theta"}},
    "sampler": {"mcmc": {"Rminus1_stop": 0.001, "seed": 3}},
    "output": str(OUT / "mountain"), "force": True,
}

RERUN = "--rerun" in sys.argv
for info, name in ((MOUNT, "mountain"), (INFO, "ring")):
    if RERUN or not (OUT / f"{name}.1.txt").exists():
        from cobaya.run import run
        OUT.mkdir(parents=True, exist_ok=True)
        run(info)

# ════ ภูเขา (ตัวอย่างหลัก ①–④ · ข้อ 1–4) ════
mrows = np.loadtxt(OUT / "mountain.1.txt")
mh = open(OUT / "mountain.1.txt").readline().split()[1:]
mc = {n: i for i, n in enumerate(mh)}
th = mrows[:, mc["theta"]]
chk("ภูเขา: chi2 = ((θ−70)/3)² ทุกแถว (ไม่มีค่าคงที่)", np.allclose(mrows[:, mc["chi2"]], ((th - 70) / 3) ** 2, atol=1e-5))
chk("ภูเขา: minuslogprior = ln 60 ทุกแถว", np.allclose(mrows[:, mc["minuslogprior"]], math.log(60), atol=1e-6))
chk("ภูเขา: minuslogpost = minuslogprior + chi2/2", np.allclose(mrows[:, mc["minuslogpost"]], mrows[:, mc["minuslogprior"]] + mrows[:, mc["chi2"]] / 2, atol=1e-6))
first4 = [(int(w), round(t, 2), round(c, 2), round(lp, 2)) for w, t, c, lp in zip(mrows[:4, mc["weight"]], th[:4], mrows[:4, mc["chi2"]], mrows[:4, mc["minuslogpost"]])]
print("   สี่แถวแรก (weight, θ, chi2, minuslogpost):", first4)
chk("ตาราง ③ ตรงไฟล์", first4 == [(2, 62.5, 6.25, 7.22), (1, 64.48, 3.39, 5.79), (2, 68.99, 0.11, 4.15), (5, 76.52, 4.72, 6.45)])
chk("ข้อ 1.1 ความสูง prior 40–100 = 1/60", R(1, 100 - 40) == R(1, 60))
chk("ข้อ 1.2 ln L ที่ θ = 76 = −2", R(-(76 - 70) ** 2, 18) == -2)
chk("ข้อ 1.3 chi2 = −2 ln L = 4", -2 * R(-(76 - 70) ** 2, 18) == 4)
chk("ข้อ 2.1 สี่แถวแรกน้ำหนักรวม 10", mrows[:4, mc["weight"]].sum() == 10)
nm = len(mrows); km = nm - int(0.3 * nm); wm = mrows[int(0.3 * nm):, mc["weight"]].sum()
chk("ข้อ 2.2 2040 แถว ตัด 0.3 เหลือ 1428", (nm, km) == (2040, 1428))
chk("ข้อ 2.3 อัตรารับ 1428/3254 ≈ 0.44", wm == 3254 and abs(km / wm - 0.44) < 0.005, f"{km/wm:.4f}")
chk("ข้อ 3 θ = 73: 1σ · chi2 1 · minuslogpost 4.094 + 0.5 = 4.594", abs(math.log(60) + 0.5 - 4.594) < 5e-4)
import matplotlib; matplotlib.use("Agg"); matplotlib.rcParams["svg.fonttype"] = "path"
import logging; logging.disable(logging.WARNING)
from getdist import loadMCSamples, plots
sm = loadMCSamples(str(OUT / "mountain"), settings={"ignore_rows": 0.3})
dm = sm.getMargeStats().parWithName("theta")
mt = (dm.mean, dm.err, dm.limits[0].lower, dm.limits[0].upper, dm.limits[1].lower, dm.limits[1].upper)
print("   θ:", np.round(mt, 3))
chk("ตาราง ④ ของ θ ตรงที่บทพิมพ์", np.allclose(mt, (69.88, 3.00, 66.86, 72.84, 63.72, 75.70), atol=6e-3))
chk("ข้อ 4.1 ครึ่งช่วง 68% = (72.84−66.86)/2 = 2.99", abs((72.84 - 66.86) / 2 - 2.99) < 1e-9)
chk("ข้อ 4.3 (75.70−63.72)/(72.84−66.86) ≈ 2.00", abs((75.70 - 63.72) / (72.84 - 66.86) - 2.00) < 0.005)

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

# ── ข้อ 5 ⭐⭐⭐ วงแหวน ──
chk("5.1 sampled = 2 (x, y มี prior)", sum("prior" in v for v in INFO["params"].values()) == 2)
chk("5.2 r ที่ (0.6, 0.8) = 1", sp.sqrt(R(6, 10) ** 2 + R(8, 10) ** 2) == 1)
chk("5.3 sd x ÷ sd r = 0.158/0.020 ≈ 7.9", abs(0.158 / 0.020 - 7.9) < 1e-9)

# ── ④/⑤ ผลจาก GetDist ของวงแหวน ──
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
def clean(path, label):
    v = path.read_text()
    v = v[v.index("<svg"):]
    v = re.sub(r"<!--.*?-->", "", v, flags=re.S)
    v = re.sub(r"<metadata>.*?</metadata>", "", v, flags=re.S)
    v = re.sub(r"\n\s*", "\n", v)
    v = v.replace("#000000", "currentColor")
    v = re.sub(r'width="[\d.]+pt" height="[\d.]+pt"', 'style="max-width:420px;width:100%;height:auto"', v, count=1)
    v = v.replace("<svg ", f'<svg fill="currentColor" role="img" aria-label="{label}" ', 1)
    assert "$" not in v
    return v

g1 = plots.get_single_plotter(width_inch=3.4)
g1.settings.axes_fontsize = 10
g1.settings.axes_labelsize = 13
g1.plot_1d(sm, "theta")
g1.fig.savefig(OUT / "m1d.svg", transparent=True)
m1d = clean(OUT / "m1d.svg", "posterior ของ θ จาก GetDist เป็นระฆังยอดราว 70 กว้างราว 3")

html = LESSON.read_text(encoding="utf-8")
pm = re.compile(r"(<!--FIG:m1d-->).*?(<!--/FIG:m1d-->)", re.S)
assert pm.search(html), "ไม่เจอ marker FIG:m1d"
html = pm.sub(lambda mm: mm.group(1) + "<figure>" + m1d + "</figure>" + mm.group(2), html)
pat = re.compile(r"(<!--FIG:tri-->).*?(<!--/FIG:tri-->)", re.S)
assert pat.search(html), "ไม่เจอ marker FIG:tri"
html = pat.sub(lambda mm: mm.group(1) + "<figure>" + svg + "</figure>" + mm.group(2), html)
LESSON.write_text(html, encoding="utf-8")
print(f"   ฝัง triangle plot ({len(svg)//1024} KB)")
print(f"\nผ่าน {ok} ข้อ")
