# T5 · นับจุดแทนอินทิเกรต (Monte Carlo จากตัวอย่าง) — 2026-12-02

บท `lessons/t0006-monte-carlo.html` (ไฟล์ t0006 · ในบทเรียก T5) · ตรวจ `scripts/verify/t0006_monte_carlo.py` (25 รายการ · sympy.stats + จำลอง numpy) ·
ใบงาน `build/worksheet-t0006-monte-carlo.pdf` · ของเล่นใหม่ `.bayes-samples` ใน `assets/bayes.js`

**แหล่ง (เปิดดูภาพหน้าจริงแล้ว):** Trotta หน้า 79 สมการ (14)(15)(16) + "hundreds of dimensions" + "density is proportional to the posterior" ·
[B] หน้า 35–36 (92)(93)(94) + ช่วง credible "(1−α)/2 outside the interval on either side" · [B] หน้า 46 เชิงอรรถ 9 (น้ำหนัก = จำนวนครั้งที่ไม่ได้กระโดด) ·
Cobaya หน้า 5 "parameter tables, including the corresponding probabilities and sample weights"

**โครง:** ⓪ ทาย: ตาราง 10 ช่องต่อแกน 6 มิติ = 10⁶ (20 มิติ = 10²⁰) → ① กระสอบจุด (ยังไม่ถามว่าสุ่มมายังไง = T6) →
② ของเล่นสุ่มจุดจากภูเขา T3 (10 / 100 / 1,000 / 10,000 จุด · histogram ทิ้ง b · ตารางเทียบค่าจริง 7 / 2.24 / 0.68) →
③ (1) ค่าเฉลี่ย (2) f(θ) [⟨θ²⟩ ≠ ⟨θ⟩²] (3) marginal = histogram → ④ (4) σ/√M = **เสียงของค่าเฉลี่ยจากชุดฝึกที่เพิ่งผ่าน** · ไม่ขึ้นกับมิติ →
⑤ ช่วง credible = ตัดหาง → ⑥ (5) จุดมีน้ำหนักแบบ Cobaya

**ข้อฝึก (⭐→⭐⭐⭐ · ตามที่แบขอให้ไล่ง่ายไปยาก):** 1 สิบจุด → 4 · 2/5 · 98/5 · 18/5 · 2 แปดจุด (s,b) → 3/8 · 57/8 · 79/8 (derived T) ·
3 σ = 3 → 0.3 · 100/9 · 900 · 4 น้ำหนัก 6/3/1 → 10 · 71 · 2/5 (เดิม 3/5/2 ได้ 71.8 ซึ่ง quiz รับ 72 ⇒ เปลี่ยน) · 5 ตัดหาง → 160 · 1 · 64 · 76

## ผลรอบแรก

(รอผล)
