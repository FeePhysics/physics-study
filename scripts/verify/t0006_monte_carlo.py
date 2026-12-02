"""T5 · นับจุดแทนอินทิเกรต (lessons/t0006-monte-carlo.html) · ตรวจทุกตัวเลขด้วย sympy + จำลองของเล่นด้วย numpy

รัน: python3 scripts/verify/t0006_monte_carlo.py
"""
import numpy as np
import sympy as sp
from sympy import Rational as R

ok = 0
def eq(name, got, want):
    global ok
    assert sp.simplify(sp.nsimplify(got) - sp.nsimplify(want)) == 0, f"{name}: {got} ≠ {want}"
    ok += 1
    print("✓", name, "=", want, "≈", round(float(want), 4))

# ── ⓪ ตาราง 10 จุดต่อแกน ──
eq("⓪ 6 มิติ", 10 ** 6, 1000000)
eq("⓪ 20 มิติ", 10 ** 20, 10 ** 20)

# ── ของเล่น: ภูเขาเดียวกับ T3 · b ~ N(3, 2) · s | b ~ N(10 − b, 1) ⇒ s ~ N(7, √5) ──
from sympy.stats import Normal, E, variance
b_rv = Normal("b", 3, 2); e_rv = Normal("e", 0, 1)
s_rv = 10 - b_rv + e_rv          # s | b ~ N(10 − b, 1) ⇒ s = 10 − b + ε
mean_s = E(s_rv); var_s = variance(s_rv)
eq("ของเล่น ค่าเฉลี่ย s จริง", mean_s, 7)
eq("ของเล่น ความแปรปรวน s จริง", var_s, 5)
rng = np.random.default_rng(1)
for M in (100, 10000, 1000000):
    b = rng.normal(3, 2, M); s = rng.normal(10 - b, 1)
    err = abs(s.mean() - 7)
    print(f"   จำลอง M={M}: ค่าเฉลี่ย {s.mean():.4f} (คลาด {err:.4f} · คาด σ/√M = {np.sqrt(5/M):.4f}) · std {s.std():.4f}")
    assert err < 5 * np.sqrt(5 / M)
ok += 1; print("✓ ของเล่น: ค่าเฉลี่ยจากจุดลู่เข้า 7 ด้วยความคลาดราว σ/√M")

# ── ข้อ 1 ⭐ สิบจุด ──
th = [2, 4, 4, 5, 6, 3, 4, 7, 5, 0]
eq("1.1 ค่าเฉลี่ย", R(sum(th), 10), 4)
eq("1.2 P(θ ≥ 5)", R(sum(1 for x in th if x >= 5), 10), R(2, 5))
eq("1.3 ⟨θ²⟩", R(sum(x * x for x in th), 10), R(98, 5))
eq("1.4 ความแปรปรวน ⟨θ²⟩ − ⟨θ⟩²", R(98, 5) - 16, R(18, 5))

# ── ข้อ 2 ⭐ แปดจุดสองพิกัด (s, b) ──
S = [6, 7, 8, 7, 5, 9, 7, 8]; B = [4, 3, 2, 3, 5, 1, 2, 2]
eq("2.1 P(s = 7) นับโดยไม่สน b", R(S.count(7), 8), R(3, 8))
eq("2.2 ค่าเฉลี่ย s", R(sum(S), 8), R(57, 8))
eq("2.3 ค่าเฉลี่ยของ T = s + b", R(sum(x + y for x, y in zip(S, B)), 8), R(79, 8))
eq("2.3 ตรวจ: ค่าเฉลี่ย s + ค่าเฉลี่ย b", R(sum(S), 8) + R(sum(B), 8), R(79, 8))

# ── ข้อ 3 ⭐⭐ ความคลาดของค่าเฉลี่ยจากจุด ──
eq("3.1 σ/√M (σ = 3, M = 100)", R(3, 10), R(3, 10))
eq("3.2 เสียงของค่าเฉลี่ยจากจุด M/σ²", R(100, 9), R(100, 9))
M = sp.symbols("M", positive=True)
eq("3.3 ต้องการคลาด 0.1", sp.solve(sp.Eq(3 / sp.sqrt(M), R(1, 10)), M)[0], 900)

# ── ข้อ 4 ⭐⭐ จุดมีน้ำหนัก ──
pts = [(70, 6), (72, 3), (74, 1)]   # น้ำหนักเอียงพอให้กับดัก "เฉลี่ยไม่ถ่วง" (72) ห่างจากคำตอบ (71)
W = sum(w for _, w in pts)
eq("4.1 จำนวนจุดจริง", W, 10)
eq("4.2 ค่าเฉลี่ยถ่วงน้ำหนัก", R(sum(x * w for x, w in pts), W), 71)
eq("4.3 P(θ ≥ 72)", R(3 + 1, W), R(2, 5))
eq("4.x กับดัก: เฉลี่ยไม่ถ่วง", R(70 + 72 + 74, 3), 72)

# ── ข้อ 5 ⭐⭐⭐ ช่วง credible จากการนับ ──
eq("5.1 68% จาก 1000 จุด ตัดฝั่งละ", R(1000) * (1 - R(68, 100)) / 2, 160)
eq("5.2 95% จาก 1000 จุด ตัดฝั่งละ", R(1000) * (1 - R(95, 100)) / 2, 25)
srt = [61, 64, 65, 66, 67, 67, 68, 68, 69, 69, 70, 70, 71, 71, 72, 72, 73, 74, 76, 79]
assert srt == sorted(srt) and len(srt) == 20
cut = int(R(20) * (1 - R(9, 10)) / 2)   # ใช้เศษส่วนจริง (0.1 ทศนิยมทำให้ int ปัดเหลือ 0)
eq("5.3 ช่วง 90% ตัดฝั่งละ", cut, 1)
eq("5.4 ขอบล่าง", srt[cut], 64)
eq("5.5 ขอบบน", srt[-1 - cut], 76)

print(f"\nผ่าน {ok} ข้อ")
