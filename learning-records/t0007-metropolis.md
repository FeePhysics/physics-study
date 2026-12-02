# T6 · คนเดินสุ่มบนภูเขา (Metropolis) — 2026-12-02

บท `lessons/t0007-metropolis.html` (ไฟล์ t0007 · ในบทเรียก T6) · ตรวจ `scripts/verify/t0007_metropolis.py` (29 รายการ · sympy + จำลอง numpy) ·
ใบงาน `build/worksheet-t0007-metropolis.pdf` · ของเล่นใหม่ `.bayes-walk` (ศาลาห้าหลัง · ทาย α ทีละก้าว · เดินเอง 10,000 ก้าว) และ `.bayes-chain` (ภูเขาต่อเนื่อง · แถบเลื่อนความยาวก้าว · trace + histogram)

**แหล่ง (อ่านข้อความต้นฉบับแล้ว):** [B] §3.6.2 หน้า 36–37 ขั้น (i)–(iv) · (95) · (96) · "accepting the candidate sample if u < α" ·
"stay at the old point (which is thus counted twice in the chain)" · "only the unnormalized posterior is required…" · ก้าวสั้น/ยาว + 25% ·
[B] หน้า 35 (90) detailed balance · [B] หน้า 46 เชิงอรรถ 9 · Cobaya หน้า 5 "includes a Metropolis-Hastings MCMC sampler"

**โครง:** ⓪ Bayes (1) · รู้ตัวบนทีละจุด ไม่รู้ Z · ทาย 6/Z ÷ 2/Z = 3 → ① เรื่องเล่าคนเดินในหมอก ศาลาสูง 1,2,4,2,1 → ② ของเล่น →
③ [B] (i)–(iv) · (95) ยกมา · (2) = (96) → ④ ค้าง = นับซ้ำ = น้ำหนัก (ต่อ T5 ⑥) → ⑤ (3) α = min(e^{−Δχ²/2}, 1) (ต่อ T4) →
⑥ (4) = (90) นับคน 300:100 → ⑦ ความยาวก้าว (ทาย · ของเล่น · [B] 25%)

**ข้อฝึก (⭐→⭐⭐⭐):** 1 ยืนสูง 6 → 1 · 1/3 · 2/3 · 1 · 1/3 (คูณ 1000 ทุกจุด) · 2 เดินตามมือ → 4 · 1 · 2/3 · 3 · 20/7 ·
3 χ²₀ = 10 → 1 · e⁻¹ · e⁻² · 4 chain ดิบ → 5 แถว · 3 · 4/9 · 71.2 · 5 สองหลัง 400 คน → 1/3 · 50 · 50 · 20 · 140 · 240

**ยังไม่แตะโดยตั้งใจ:** q ไม่สมมาตร (Hastings) · 2.4/√d · burn-in / autocorrelation / ลู่เข้า (T7) · เขียนโค้ด MH เอง (แบบฝึก (viii) ของ [B])

## ผลรอบแรก

(รอผล)
