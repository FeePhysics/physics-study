"""ตรวจทุกตัวเลขของ T9 ภาค 1 (lessons/t0010-evidence-1.html) และภาค 2 (lessons/t0010-evidence-2.html)

รัน:  python3 scripts/verify/t0010_evidence.py
แหล่ง: [T] Trotta 2008 §4.2 (17)-(21) ตาราง 1 · [B] Trotta Saas-Fee §4.2 (164)-(169) ตาราง 2 ·
      แบบฝึก 4.6 (i)(ii) และเฉลย (189)(191)(192)
"""
import math
import sympy as sp

ok = 0
def check(name, got, want, tol=1e-9):
    global ok
    got, want = float(got), float(want)
    assert abs(got - want) <= tol * max(1, abs(want)), f"{name}: ได้ {got} ต้องการ {want}"
    ok += 1
    print(f"  ✓ {name}: {got:.6g}")

th, m, s, S, D, lam = sp.symbols("theta m sigma Sigma Delta lambda", positive=True)
gauss = lambda x, c, w: sp.exp(-(x - c)**2 / (2 * w**2)) / (w * sp.sqrt(2 * sp.pi))

# ── (1) evidence = ∫ L(θ) p(θ) dθ · M1 prior Gaussian กว้าง Σ ⇒ B01 ของ [B] (168) ──
print("① [B] (168): สูตร Bayes factor ของโมเดลซ้อน (prior Gaussian)")
E0 = gauss(m, 0, s)                                   # M0: θ = 0 ⇒ evidence = likelihood ที่ θ = 0
E1 = sp.integrate(gauss(m, th, s) * gauss(th, 0, S), (th, -sp.oo, sp.oo))
B01 = sp.simplify(E0 / E1)
B168 = sp.sqrt(1 + (s / S)**-2) * sp.exp(-(m / s)**2 / (2 * (1 + (s / S)**2)))
for vals in [{m: 0.3, s: 0.1, S: 2}, {m: 1.7, s: 0.4, S: 0.5}]:
    check("(168) ตรงกับการอินทิเกรตเอง", B01.subs(vals).evalf(), B168.subs(vals).evalf())

# ── สมการ (4) ของบท: prior แบนกว้าง Δ ⇒ evidence(M1) = 1/Δ (likelihood อยู่ในช่วงทั้งตัว) ──
print("② prior แบน: evidence(M1) = 1/Δ · B01 = Δ/(√(2π)σ) · e^(−λ²/2)")
E1flat = sp.integrate(gauss(m, th, s) / D, (th, -sp.oo, sp.oo))
check("∫ L dθ / Δ = 1/Δ (Δ = 1)", E1flat.subs(D, 1), 1)
# ช่วงจำกัดจริง [-1/2, 1/2] ที่ σ = 0.01, m = 0.02: ต่างจาก 1/Δ น้อยมาก
E1box = sp.integrate(gauss(sp.Rational(2, 100), th, sp.Rational(1, 100)), (th, -sp.Rational(1, 2), sp.Rational(1, 2)))
check("ช่วงจำกัด [-0.5, 0.5] ≈ 1", E1box.evalf(), 1, tol=1e-12)

# ── ① Einstein vs Newton 1919 · [B] แบบฝึก 4.6 (ii) เฉลย (192) ──
print("③ Einstein vs Newton")
aE, aN = 1.74, 0.87
def BEN(ahat, sig):
    lE, lN = abs(ahat - aE) / sig, abs(ahat - aN) / sig
    return lE, lN, (lN**2 - lE**2) / 2, math.exp((lN**2 - lE**2) / 2)
lE, lN, lnB, B = BEN(1.61, 0.40)                       # Eddington
check("Eddington ห่าง Einstein (σ)", lE, 0.325)
check("Eddington ห่าง Newton (σ)", lN, 1.85)
check("Eddington ln B", lnB, 1.658, tol=1e-3)
check("Eddington B ≈ 5 ([B] เฉลย 'B ∼ 5')", B, 5.25, tol=1e-2)
lE, lN, lnB, B = BEN(1.98, 0.16)                       # Crommelin
check("Crommelin ห่าง Einstein (σ)", lE, 1.5)
check("Crommelin ห่าง Newton (σ)", lN, 6.9375)
check("Crommelin ln B", lnB, 22.94, tol=1e-3)
assert 1e9 < B < 1e11; ok += 1; print(f"  ✓ Crommelin B ≈ {B:.2g} ([B] เฉลย 'B ∼ 10^10')")

# ── ② posterior odds = B × prior odds · ตาราง Jeffreys ──
print("④ posterior odds")
post = 5 * sp.Rational(1, 10)                           # prior odds E:N = 1:10 · B = 5
check("posterior odds E:N", post, 0.5)
check("P(Einstein | d)", post / (1 + post), sp.Rational(1, 3))
for odds, p in [(3, 0.750), (12, 0.923), (150, 0.993)]:   # คอลัมน์ Probability ของตาราง
    check(f"odds {odds}:1 ⇒ P", odds / (odds + 1), p, tol=1e-3)
for lnb, odds in [(1.0, 3), (2.5, 12), (5.0, 150)]:      # e^1 ≈ 2.7 · e^2.5 ≈ 12 · e^5 ≈ 148
    check(f"e^{lnb} ≈ {odds}", math.exp(lnb), odds, tol=0.1)

# ── ③ หมอดูสองคน (ลูกบอล 1-10) ──
print("⑤ หมอดู")
check("ลูกออก 7: B_AB = 1 ÷ (1/5)", 1 / sp.Rational(1, 5), 5)

# ── ⑤ เหรียญ: prior แบนบน p ⇒ P(H | M1) = 1/(N+1) ทุก H ──
print("⑥ เหรียญ")
p, Nn, Hh = sp.symbols("p N H", positive=True)
for N in [4, 10, 250]:
    for H in [0, 1, N // 2, N]:
        val = sp.binomial(N, H) * sp.integrate(p**H * (1 - p)**(N - H), (p, 0, 1))
        assert val == sp.Rational(1, N + 1), (N, H, val)
ok += 1; print("  ✓ P(H | M1) = 1/(N+1) ทุก H (N = 4, 10, 250)")
N = 10
for H, want01 in [(5, sp.Rational(252, 1024) * 11), (9, sp.Rational(10, 1024) * 11), (10, sp.Rational(11, 1024))]:
    B01c = (sp.binomial(N, H) / sp.Integer(2)**N) / sp.Rational(1, N + 1)
    assert B01c == want01; ok += 1
    print(f"  ✓ N = 10, H = {H}: B01 = {float(B01c):.4g} · B10 = {float(1 / B01c):.4g} · ln B10 = {math.log(1 / B01c):.3f}")
check("P(9 | ยุติธรรม) = 10/1024", sp.Rational(10, 1024), 0.009765625)
check("H = 9: B10 = 1024/110", sp.Rational(1024, 110), 9.309, tol=1e-3)
check("H = 9: ln B10", math.log(1024 / 110), 2.231, tol=1e-3)
check("H = 5: B01 = 2772/1024", sp.Rational(2772, 1024), 2.707, tol=1e-3)
check("H = 4 (N = 4): B10 = 16/5", (sp.Rational(1, 5)) / (sp.Rational(1, 16)), 3.2)
# ของจริงใน [B] (189): N = 250, H = 140 ⇒ B10 ≈ 0.48
B189 = sp.Rational(1, 251) / (sp.binomial(250, 140) / sp.Integer(2)**250)
check("[B] (189) B10 (250 ครั้ง ออกหัว 140)", B189.evalf(), 0.48, tol=0.02)
B191 = (sp.Rational(140, 250)**140 * sp.Rational(110, 250)**110) / sp.Rational(1, 2)**250
check("[B] (191) prior เดลต้าที่ p = H/N", B191.evalf(), 6.1, tol=0.02)

# ── ④ โมเดลซ้อน prior แบน: ข้อ 5 · ตัวอย่างในบท ──
print("⑦ โมเดลซ้อน prior แบน")
def nested(thhat, sig, Dw):
    l = thhat / sig
    e0 = math.exp(-l * l / 2) / (math.sqrt(2 * math.pi) * sig)
    return l, e0, 1 / Dw, e0 * Dw
l, e0, e1, b = nested(0.02, 0.01, 1)
check("ข้อ 5 λ", l, 2)
check("ข้อ 5 evidence M0", e0, 5.399, tol=1e-3)
check("ข้อ 5 evidence M1", e1, 1)
check("ข้อ 5 B01", b, 5.399, tol=1e-3)
l, e0, e1, b = nested(0.02, 0.01, 0.1)
check("ข้อ 5 prior แคบ 0.1: evidence M1", e1, 10)
check("ข้อ 5 prior แคบ: B01", b, 0.540, tol=1e-3)
check("ข้อ 5 prior แคบ: B10", 1 / b, 1.852, tol=1e-3)
# ตัวอย่างในบท ④: วัดได้ 0.01 ± 0.01 (λ = 1) prior กว้าง 1
l, e0, e1, b = nested(0.01, 0.01, 1)
check("ตัวอย่าง ④ evidence M0", e0, 24.20, tol=1e-3)
check("ตัวอย่าง ④ B01", b, 24.20, tol=1e-3)
# ตัวอย่าง ④ ที่ 5σ: แพ้ขาด
# ตาราง ④: prior กว้าง 1 · σ = 0.01 ⇒ √(2π)σ ≈ 0.02507 ⇒ ตัวคูณ Occam Δ/(√(2π)σ) ≈ 39.89
check("ตัวคูณ Occam 1/(√(2π)·0.01)", 1 / (math.sqrt(2 * math.pi) * 0.01), 39.89, tol=1e-3)
for lam_, want in [(1, 24.20), (2, 5.399), (3, 0.4432), (5, 1.487e-4)]:
    l, e0, e1, b = nested(0.01 * lam_, 0.01, 1)
    check(f"ตาราง ④ λ = {lam_}: B01", b, want, tol=1e-3)
check("ตาราง ④ λ = 3: B10", 1 / nested(0.03, 0.01, 1)[3], 2.256, tol=1e-3)
check("ตาราง ④ λ = 5: B10", 1 / nested(0.05, 0.01, 1)[3], 6726, tol=1e-3)
# เทียบ [B] (169): ln B01 ≈ ln(Σ/σ) − λ²/2 · ของเรา Σ ↔ Δ/√(2π) (ความสูงของ prior ตรงกลางเท่ากัน)
check("ความสูง prior Gaussian กว้าง Σ = 1/(√(2π)Σ)", gauss(0, 0, S).subs(S, 2).evalf(), 1 / (math.sqrt(2 * math.pi) * 2))

# ── ข้อฝึกใหม่หลังแบ่งสองภาค (2026-12-20) ──
print("⑧ ภาค 1 ข้อใหม่")
lA, lB = abs(11 - 10) / 2, abs(11 - 14) / 2
check("ภาค 1 ข้อ 1 λA", lA, 0.5); check("ภาค 1 ข้อ 1 λB", lB, 1.5)
check("ภาค 1 ข้อ 1 ln B_AB", (lB**2 - lA**2) / 2, 1)
check("ภาค 1 ข้อ 1 B_AB = e", math.exp(1), 2.718, tol=1e-3)
check("ภาค 1 ข้อ 3 ln 20", math.log(20), 2.996, tol=1e-3)
check("ภาค 1 ข้อ 3 P = 20/21", 20 / 21, 0.952, tol=1e-3)
check("ภาค 1 ข้อ 3 B10 = 1/(1/4)", 1 / 0.25, 4)
check("ภาค 1 ข้อ 3 ln 4", math.log(4), 1.386, tol=1e-3)
check("ภาค 1 ข้อ 5 B รวม 3×3×3", 3**3, 27)
check("ภาค 1 ข้อ 5 ln 27", math.log(27), 3.296, tol=1e-3)
check("ภาค 1 ข้อ 5 ln 3 × 3", 3 * math.log(3), math.log(27))
check("ภาค 1 ข้อ 5 P = 27/28", 27 / 28, 0.964, tol=1e-3)
# ข้อมูลอิสระ ⇒ evidence ของโมเดลไม่มีพารามิเตอร์คูณกัน ⇒ ln B บวกกัน (Eddington + Crommelin)
check("Eddington + Crommelin: ln B รวม", BEN(1.61, 0.40)[2] + BEN(1.98, 0.16)[2], 24.60, tol=1e-3)
check("ภาค 1 ข้อ 7 ลูก 8: (1/4)/(1/5)", sp.Rational(1, 4) / sp.Rational(1, 5), 1.25)
check("ภาค 1 ข้อ 7 ลูก 7: (1/2)/(1/5)", sp.Rational(1, 2) / sp.Rational(1, 5), 2.5)

print("⑨ ภาค 2 ข้อใหม่")
Ls, pri1, pri2 = [sp.Rational(1, 10), sp.Rational(4, 10), sp.Rational(1, 10)], [sp.Rational(1, 3)] * 3, [sp.Rational(1, 4), sp.Rational(1, 2), sp.Rational(1, 4)]
e1 = sum(a * b for a, b in zip(Ls, pri1)); e2 = sum(a * b for a, b in zip(Ls, pri2))
check("ภาค 2 ข้อ 1 evidence prior เท่ากัน", e1, 0.2)
check("ภาค 2 ข้อ 1 B01 (θ = 2 พอดี)", Ls[1] / e1, 2)
check("ภาค 2 ข้อ 1 evidence prior 1/4 1/2 1/4", e2, 0.25)
check("ภาค 2 ข้อ 2 Δ = 2", 1 / sp.Integer(2), 0.5)
check("ภาค 2 ข้อ 2 Δ = 0.2", 1 / sp.Rational(2, 10), 5)
check("ภาค 2 ข้อ 2 แคบ ÷ กว้าง", 5 / sp.Rational(1, 2), 10)
c = 1 / (math.sqrt(2 * math.pi) * 0.1)
check("ภาค 2 ข้อ 3 ความสูงยอด σ = 0.1", c, 3.989, tol=1e-3)
check("ภาค 2 ข้อ 3 λ = 1", c * math.exp(-0.5), 2.420, tol=1e-3)
check("ภาค 2 ข้อ 4 P(2|ยุติธรรม) = 6/16", sp.binomial(4, 2) / sp.Integer(16), 0.375)
check("ภาค 2 ข้อ 4 B01 = (3/8)/(1/5)", sp.Rational(3, 8) / sp.Rational(1, 5), 1.875)
check("ภาค 2 ข้อ 4 ln B01", math.log(1.875), 0.6286, tol=1e-3)
occ = 1 / (math.sqrt(2 * math.pi) * 0.01)
check("ภาค 2 ข้อ 7 ln 39.89", math.log(occ), 3.686, tol=1e-3)
lam1 = math.sqrt(2 * math.log(occ)); lam5 = math.sqrt(2 * (math.log(occ) + 5))
check("ภาค 2 ข้อ 7 λ ที่ B01 = 1", lam1, 2.715, tol=1e-3)
check("ภาค 2 ข้อ 7 λ ที่ ln B01 = −5", lam5, 4.168, tol=1e-3)
check("ภาค 2 ข้อ 7 ย้อนตรวจ ln B01 ที่ λ = 4.168", math.log(occ) - lam5**2 / 2, -5)

# ── รอบแรก T9.1 (2026-12-22): ตัวอย่าง odds ก่อน ≠ 1 · ตาราง ln ในตัวข้อ ──
print("⑩ ตัวอย่างคนที่สอง · ตาราง ln")
check("odds หลัง 5.25 × 1/4", 5.25 / 4, 1.3125)
check("P(Einstein) คนที่สอง", 1.3125 / 2.3125, 0.5676, tol=1e-3)
check("P ก่อน คนที่สอง", (1 / 4) / (1 / 4 + 1), 0.2)
for x, v in [(2, 0.693), (3, 1.099), (4, 1.386), (5, 1.609), (10, 2.303), (20, 2.996), (9, 2.197),
             (2.23, 0.802), (9.31, 2.231), (11, 2.398), (2.507, 0.919), (39.89, 3.686), (100, 4.605)]:
    check(f"ln {x}", math.log(x), v, tol=6e-4)
check("ความผิดจริง: log10 4", math.log10(4), 0.602, tol=1e-3)
check("ความผิดจริง: 3 ln 2", 3 * math.log(2), 2.079, tol=1e-3)
check("ความผิดจริง: 10 × 5/6", 10 * 5 / 6, 25 / 3)

print(f"\n✅ ผ่าน {ok} ข้อ")
