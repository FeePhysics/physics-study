"""T6 · คนเดินสุ่มบนภูเขา · Metropolis (lessons/t0007-metropolis.html) · ตรวจทุกตัวเลขด้วย sympy + จำลองด้วย numpy

รัน: python3 scripts/verify/t0007_metropolis.py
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

alpha = lambda pc, p0: sp.Min(R(pc) / R(p0), 1)      # [B] (96)

# ── ของเล่นศาลาห้าหลัง: ความสูง 1, 2, 4, 2, 1 · เดินซ้าย/ขวาด้วยเหรียญ (q สมมาตร) ──
h = [1, 2, 4, 2, 1]
# จำลองยาว ๆ: สัดส่วนเวลาที่อยู่แต่ละหลังต้องเป็น h / Σh = 1/10, 2/10, 4/10, 2/10, 1/10
rng = np.random.default_rng(7)
x, cnt, N = 2, np.zeros(5), 400_000
for _ in range(N):
    c = x + (1 if rng.random() < 0.5 else -1)
    pc = h[c] if 0 <= c < 5 else 0                     # นอกเกาะ = ความสูง 0 ⇒ ไม่รับ
    if rng.random() < pc / h[x]:
        x = c
    cnt[x] += 1
frac = cnt / N
print("   จำลองศาลา:", np.round(frac, 3), "· คาด", [hi / 10 for hi in h])
assert np.allclose(frac, np.array(h) / 10, atol=0.01)
ok += 1; print("✓ ของเล่นศาลา: เวลาที่อยู่แต่ละหลัง ∝ ความสูง")

# ── ของเล่นต่อเนื่อง: เป้า N(70, 3) · ก้าวกว้างต่าง ๆ ⇒ อัตรารับ ──
def run(w, n=200_000, mu=70, s=3, seed=3):
    r = np.random.default_rng(seed); th, acc, out = 60.0, 0, np.empty(n)
    lp = lambda t: -(t - mu) ** 2 / (2 * s * s)
    for i in range(n):
        c = th + w * r.normal()
        if np.log(r.random()) < lp(c) - lp(th):
            th, acc = c, acc + 1
        out[i] = th
    return acc / n, out[n // 10:]
for w in (0.3, 7.0, 60.0):
    a, ch = run(w)
    print(f"   ก้าวกว้าง {w}: รับ {a:.2f} · ค่าเฉลี่ย {ch.mean():.2f} · σ {ch.std():.2f}")
a, ch = run(7.0)
assert abs(ch.mean() - 70) < 0.2 and abs(ch.std() - 3) < 0.2
ok += 1; print("✓ ของเล่นต่อเนื่อง: chain ได้ค่าเฉลี่ย 70 σ 3")

# ── ⓪ warmup: ตัวหารหายจากอัตราส่วน ──
Z = sp.symbols("Z", positive=True)
eq("⓪ (6/Z)/(2/Z)", (6 / Z) / (2 / Z), 3)

# ── ① ตัวอย่างเดิน 30 วัน (วันที่ 1 = เริ่มหลัง 3 · ข้อเสนอและ u ตามตารางในบท) ──
hh = {1: 1, 2: 2, 3: 4, 4: 2, 5: 1}
prop = [2, 3, 2, 1, 2, 1, 0, 0, 2, 3, 2, 3, 4, 3, 2, 3, 4, 4, 5, 6, 6, 4, 3, 4, 3, 4, 4, 2, 4]
us = [.1, .4, .3, .2, .1, .2, .4, .4, .4, .6, .3, .7, .3, .7, .2, .2, .7, .1, .2, .2, .7, .2, .4, .2, .2, .6, .7, .7, .4]
pos, ch = 3, [3]
for cand, u in zip(prop, us):
    a = alpha(hh.get(cand, 0), hh[pos])
    if a == 1 or R(u).limit_denominator(10) < a:
        pos = cand
    ch.append(pos)
assert len(ch) == 30
assert ch == [3, 2, 3, 2, 1, 2, 1, 1, 1, 2, 3, 2, 3, 4, 3, 2, 3, 3, 4, 5, 5, 5, 4, 3, 4, 3, 3, 3, 3, 4]
cnt = [ch.count(i) for i in range(1, 6)]
assert cnt == [4, 6, 12, 5, 3]; ok += 1; print("✓ ① chain 30 วัน · นับได้", cnt, "· ควรได้ [3, 6, 12, 6, 3]")
# ① warmup: ไปเฉพาะที่สูงกว่า เริ่มหลัง 1 ⇒ ติดที่ 3
pos, ch = 1, [1]
for _ in range(5):
    best = max((c for c in (pos - 1, pos + 1) if c in hh and hh[c] > hh[pos]), key=hh.get, default=pos)
    pos = best; ch.append(pos)
assert ch[2:] == [3] * 4; ok += 1; print("✓ ① warmup: ไปเฉพาะที่สูงกว่า ⇒", ch)

# ── ข้อ 1 ⭐ กฎหนึ่งก้าว · ยืนที่ความสูง 6 ──
eq("1.1 เสนอ 9", alpha(9, 6), 1)
eq("1.2 เสนอ 2", alpha(2, 6), R(1, 3))
eq("1.3 เสนอ 4", alpha(4, 6), R(2, 3))
eq("1.4 เสนอ 6 (สูงเท่ากัน)", alpha(6, 6), 1)

# ── ข้อ 2 ⭐ เดินตามมือ (ตำแหน่ง 1–5 ความสูง 1, 2, 4, 2, 1 · เริ่มที่ 3) ──
H = {1: 1, 2: 2, 3: 4, 4: 2, 5: 1}
moves = [(4, R(3, 10)), (5, R(7, 10)), (3, R(9, 10)), (2, R(6, 10)), (2, R(1, 10)), (1, R(4, 10))]
pos, chain, acc = 3, [3], 0
for cand, u in moves:
    a = alpha(H[cand], H[pos])
    if u < a:
        pos, acc = cand, acc + 1
    chain.append(pos)
print("   chain:", chain)
eq("2.1 หลังก้าวที่ 2", chain[2], 4)
eq("2.2 หลังก้าวที่ 6", chain[6], 1)
eq("2.3 อัตรารับ", R(acc, len(moves)), R(2, 3))
eq("2.4 ศาลาหลัง 3 ถูกนับกี่ครั้งใน chain 7 จุด", chain.count(3), 3)
eq("2.5 ค่าเฉลี่ยของ chain", R(sum(chain), len(chain)), R(20, 7))

# ── ข้อ 3 ⭐⭐ ใช้ χ² แทนความสูง: p ∝ exp(−χ²/2) ⇒ α = exp(−(χ²c − χ²0)/2) ──
chi = lambda c, z: sp.Min(sp.exp(-R(c - z, 2)), 1)
eq("3.1 χ² 10 → 8", chi(8, 10), 1)
eq("3.2 χ² 10 → 12", chi(12, 10), sp.exp(-1))
eq("3.3 χ² 10 → 14", chi(14, 10), sp.exp(-2))
print("   ทศนิยม e^-1 =", sp.N(sp.exp(-1), 6), "· e^-2 =", sp.N(sp.exp(-2), 6))

# ── ข้อ 4 ⭐⭐ ไม่ก้าว = นับซ้ำ = น้ำหนัก ──
raw = [70, 70, 70, 72, 72, 74, 72, 72, 70, 70]
rows = []
for v in raw:
    if rows and rows[-1][0] == v:
        rows[-1][1] += 1
    else:
        rows.append([v, 1])
print("   แถวแบบ Cobaya:", rows)
eq("4.1 จำนวนแถว", len(rows), 5)
eq("4.2 น้ำหนักแถวแรก", rows[0][1], 3)
eq("4.3 อัตรารับ (ย้ายจริง / ข้อเสนอ)", R(len(rows) - 1, len(raw) - 1), R(4, 9))
eq("4.4 ค่าเฉลี่ยถ่วงน้ำหนัก", R(sum(v * w for v, w in rows), sum(w for _, w in rows)), R(356, 5))
eq("4.4 ตรวจ = ค่าเฉลี่ยของ chain ดิบ", R(sum(raw), len(raw)), R(356, 5))
eq("4.x กับดัก: เฉลี่ยแถวไม่ถ่วง", R(sum(v for v, _ in rows), len(rows)), R(358, 5))

# ── ข้อ 5 ⭐⭐⭐ ทำไมกองตามความสูง: detailed balance [B] (90) ด้วยการนับคน ──
# ศาลา A (ซ้าย) สูง 3 · B (ขวา) สูง 1 · เหรียญซ้าย/ขวาแบบ ① · ออกนอกเกาะ = อยู่ ⇒ แต่ละหลังเสนออีกหลังครึ่งหนึ่ง
hA, hB = 3, 1
aAB, aBA = alpha(hB, hA), alpha(hA, hB)
eq("5.1 α จาก A ไป B", aAB, R(1, 3))
def step(nA, nB):
    ab = nA * R(1, 2) * aAB; ba = nB * R(1, 2) * aBA
    return ab, ba, nA - ab + ba, nB - ba + ab
ab, ba, nA, nB = step(300, 100)
eq("5.2 300 คนที่ A ย้ายไป B", ab, 50)
eq("5.3 100 คนที่ B ย้ายไป A", ba, 50)
eq("5.3 ตรวจ: [B] (90) p_A T(A→B) = p_B T(B→A)", R(hA) * R(1, 2) * aAB - R(hB) * R(1, 2) * aBA, 0)
ab, ba, nA, nB = step(120, 280)
eq("5.4 เริ่ม 120/280 ย้าย A→B", ab, 20)
eq("5.5 เริ่ม 120/280 ย้าย B→A", ba, 140)
eq("5.6 หลังหนึ่งก้าว คนที่ A", nA, 240)
# เดินต่อไปเรื่อย ๆ ลู่เข้า 300 : 100
a_, b_ = R(120), R(280)
for _ in range(60):
    _, _, a_, b_ = step(a_, b_)
assert abs(float(a_) - 300) < 1e-6
ok += 1; print("✓ 5.x เดินต่อ 60 ก้าว: คนที่ A ลู่เข้า 300 (= 3 : 1 ตามความสูง)")

# ── ⑦ ความยาวก้าวกับความคลาดของค่าเฉลี่ย (2,000 ก้าว × 400 chain · เริ่มบนภูเขาแล้ว ไม่มี burn-in) ──
def scan(w, n=2000, reps=400, mu=70, s=3, seed=0):
    r = np.random.default_rng(seed); th = r.normal(mu, s, reps); acc = 0; S = np.zeros(reps)
    for _ in range(n):
        c = th + w * r.normal(size=reps)
        okm = np.log(r.random(reps)) < ((th - mu) ** 2 - (c - mu) ** 2) / (2 * s * s)
        th = np.where(okm, c, th); acc += okm.sum(); S += th
    return acc / (n * reps), np.sqrt(np.mean((S / n - mu) ** 2))
table = {0.3: (0.97, 1.23), 1: (0.89, 0.43), 3: (0.71, 0.18), 5: (0.56, 0.15), 7: (0.45, 0.14),
         10: (0.34, 0.15), 15: (0.24, 0.17), 30: (0.13, 0.23), 60: (0.06, 0.32)}
errs = {}
for w, (a_want, e_want) in table.items():
    a_got, e_got = scan(w); errs[w] = e_got
    print(f"   w={w}: รับ {a_got:.2f} (บท {a_want}) · คลาด {e_got:.3f} (บท {e_want})")
    assert abs(a_got - a_want) < 0.01 and abs(e_got - e_want) < 0.01
assert min(errs, key=errs.get) == 7
ok += 1; print("✓ ⑦ ตารางความยาวก้าว · ต่ำสุดที่ w = 7 ≈ 2.4 × 3")
assert abs(float(3 / sp.sqrt(2000)) - 0.07) < 0.005; ok += 1; print("✓ ⑦ อิสระ 2,000 จุด 3/√2000 ≈", round(float(3 / sp.sqrt(2000)), 4))

# ── ข้อ 6 ⭐⭐ [B] หน้า 37: w ≈ 2.4/√d × σ ──
wopt = lambda d, sig: R(24, 10) / sp.sqrt(d) * sig
eq("6.1 d=1 σ=3", wopt(1, 3), R(36, 5))
eq("6.2 d=4 σ=3", wopt(4, 3), R(18, 5))
eq("6.3 d=9 σ=2", wopt(9, 2), R(8, 5))

print(f"\nผ่าน {ok} ข้อ")
