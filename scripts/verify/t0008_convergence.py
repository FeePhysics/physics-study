"""T7 · chain ลู่เข้าหรือยัง (lessons/t0008-convergence.html) · ตรวจทุกตัวเลขด้วย sympy + จำลองด้วย numpy

รัน: python3 scripts/verify/t0008_convergence.py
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

mean = lambda xs: R(sum(xs), len(xs))
def var(xs):                      # หารด้วยจำนวนตัว (ตามที่บทประกาศ)
    m = mean(xs); return R(sum((x - m) ** 2 for x in xs), len(xs))
def acf(ch, k):                   # [B] (107): ตัวบนและตัวล่างบวกช่วง i เดียวกัน (ทุก i ที่มีคู่ห่าง k)
    m = mean(ch); M = len(ch)
    num = sum((ch[i] - m) * (ch[i + k] - m) for i in range(M - k))
    den = sum((ch[i] - m) ** 2 for i in range(M - k))
    return num, den, R(num, den)

# ── ตัวอย่างในเนื้อบท ③ : γ̂(1) ของ 72, 72, 70, 68, 68 ──
n, d, g = acf([72, 72, 70, 68, 68], 1)
eq("③ ตัวอย่าง ตัวบน", n, 8); eq("③ ตัวอย่าง ตัวล่าง", d, 12); eq("③ ตัวอย่าง γ̂(1)", g, R(2, 3))
# ── ตัวอย่าง thinning: 12 จุด K = 3 ⇒ เก็บจุด 1, 4, 7, 10 ──
ex12 = [70, 71, 71, 69, 68, 68, 70, 72, 72, 71, 69, 69]
assert ex12[::3] == [70, 69, 70, 71]; ok += 1; print("✓ ③ thinning เก็บ", ex12[::3])
# ── ตัวอย่างในเนื้อบท ④ (ต้องตรงกับ RH ใน t0008_figs.py) ──
RH = [[64, 70, 64, 70], [67, 73, 73, 67], [73, 67, 67, 73], [76, 70, 76, 70]]
eq("④ ค่าเฉลี่ยแต่ละ chain", sum(mean(c) for c in RH), 67 + 70 + 70 + 73)
assert [mean(c) for c in RH] == [67, 70, 70, 73] and all(var(c) == 9 for c in RH)
eq("④ ความแปรปรวนของค่าเฉลี่ย", var([mean(c) for c in RH]), R(9, 2))
eq("④ R − 1", var([mean(c) for c in RH]) / 9, R(1, 2))

# ── ข้อ 1 ⭐ burn-in ──
th = [46, 52, 58, 64, 68, 71, 69, 70, 72, 70, 69, 71]
chi2 = [R((t - 70) ** 2, 9) for t in th]          # σ = 3 · ยอด 70
print("   χ² ทีละจุด:", [round(float(c), 1) for c in chi2])
assert all(c <= R(4, 9) for c in chi2[4:]) and chi2[3] == 4
eq("1.1 ทิ้งกี่จุด", 4, 4)
eq("1.2 เฉลี่ยทุกจุด", mean(th), 65)
eq("1.3 เฉลี่ยหลังตัด", mean(th[4:]), 70)

# ── ข้อ 2 ⭐ γ̂(1) ของ chain ที่ขยับช้า ──
smooth = [69, 69, 70, 71, 71, 70]
n, d, g = acf(smooth, 1)
eq("2.1 θ̄", mean(smooth), 70)
eq("2.2 ตัวบน", n, 2)
eq("2.3 ตัวล่าง", d, 4)
eq("2.4 γ̂(1)", g, R(1, 2))
# จุดสุดท้ายเท่ากับค่าเฉลี่ย ⇒ ตัวล่างจะบวกถึงจุดสุดท้ายหรือไม่ก็ได้ผลเท่ากัน (ไม่ขึ้นกับวิธีอ่านขอบเขตของ [B])
assert sum((x - 70) ** 2 for x in smooth) == d

# ── ข้อ 3 ⭐⭐ chain ที่กระโดดสลับ ──
jumpy = [68, 72, 70, 69, 71, 70]
n, d, g = acf(jumpy, 1)
eq("3.1 θ̄", mean(jumpy), 70)
eq("3.2 ตัวบน", n, -5)
eq("3.3 γ̂(1)", g, R(-1, 2))
assert sum((x - 70) ** 2 for x in jumpy) == d

# ── ข้อ 4 ⭐⭐ thinning จากตาราง ACF (ค่าจริงของของเล่น: ยอด 70 กว้าง 3 · ก้าว w = 7 · 400,000 ก้าว) ──
def walk1(x0, n, w, rng, mu=70, s=3):
    th, out = x0, np.empty(n)
    for i in range(n):
        c = th + w * rng.normal()
        if np.log(rng.random()) < ((th - mu) ** 2 - (c - mu) ** 2) / (2 * s * s):
            th = c
        out[i] = th
    return out
xx = walk1(70, 400000, 7, np.random.default_rng(1)); mm = xx.mean()
acf_tab = [round(float(np.sum((xx[:-k] - mm) * (xx[k:] - mm)) / np.sum((xx[:-k] - mm) ** 2)), 2) for k in range(1, 9)]
print("   γ̂(1..8) =", acf_tab)
assert acf_tab == [0.63, 0.39, 0.25, 0.16, 0.1, 0.06, 0.04, 0.03]
K = 1 + next(i for i, v in enumerate(acf_tab) if v <= 0.1)   # เกณฑ์ในโจทย์: ≤ 0.1
eq("4.1 K (lag แรกที่ γ̂ ≤ 0.1)", K, 5)
eq("4.2 เหลือกี่จุดจาก 10,000", R(10000, K), 2000)

# ── ข้อ 5 ⭐⭐⭐ R − 1 รูปง่าย = ความแปรปรวนของค่าเฉลี่ยแต่ละ chain ÷ ค่าเฉลี่ยของความแปรปรวนในแต่ละ chain ──
means = [68, 70, 70, 72]
eq("5.1 ความแปรปรวนของค่าเฉลี่ย", var(means), 2)
eq("5.2 R − 1 (ภายในกว้าง 3 ⇒ 9)", var(means) / 9, R(2, 9))
means2 = [R(698, 10), 70, 70, R(702, 10)]
eq("5.3 R − 1 ทีหลัง", var(means2) / 9, R(1, 450))
eq("5.4 ความแปรปรวนของค่าเฉลี่ยที่ R − 1 = 0.01", R(1, 100) * 9, R(9, 100))

# ── ของเล่น: 4 chain เริ่มคนละที่ · R − 1 ลดลงเมื่อเดินนานขึ้น · ACF ของก้าวยาว/สั้น ──
def walk(x0, n, w, rng, mu=70, s=3):
    th, out = x0, np.empty(n)
    for i in range(n):
        c = th + w * rng.normal()
        if np.log(rng.random()) < ((th - mu) ** 2 - (c - mu) ** 2) / (2 * s * s):
            th = c
        out[i] = th
    return out
rng = np.random.default_rng(5)
starts = [50, 60, 80, 90]
for n in (100, 1000, 10000):
    chs = [walk(x0, n, 7, rng)[n // 5:] for x0 in starts]   # ตัด 20% แรก
    r1 = np.var([c.mean() for c in chs]) / np.mean([c.var() for c in chs])
    print(f"   4 chain · {n} ก้าว · R − 1 ≈ {r1:.4f}")
assert r1 < 0.01
ok += 1; print("✓ ของเล่น: R − 1 ลดลงต่ำกว่า 0.01 เมื่อเดินนานพอ")
def acf_np(x, k):
    m = x.mean(); return np.sum((x[:-k] - m) * (x[k:] - m)) / np.sum((x[:-k] - m) ** 2)
for w in (0.3, 7, 60):
    x = walk(70, 50000, w, np.random.default_rng(1))
    print(f"   w = {w}: γ̂(1) = {acf_np(x, 1):.2f} · γ̂(10) = {acf_np(x, 10):.2f}")
x7 = walk(70, 50000, 7, np.random.default_rng(1)); x03 = walk(70, 50000, 0.3, np.random.default_rng(1))
assert acf_np(x03, 10) > acf_np(x7, 10)
ok += 1; print("✓ ของเล่น: ก้าวสั้นมาก ⇒ จุดติดกันนานกว่า")

print(f"\nผ่าน {ok} ข้อ")
