# T8 · ส่งงานให้ Cobaya — `lessons/t0009-cobaya.html`

**วันที่:** 2026-12-09 · ต่อจาก T7 (รอบสอง 4/5) · บทสุดท้ายของช่วง 1

## สอนอะไร
- ⓪ ตารางเทียบ: ของเล่น T1–T7 ↔ ชื่อใน Cobaya/GetDist
- ① ยกรูป 2 ของ [C] (YAML) ทั้งรูป · อ่านทีละบล็อก · ตาราง sampled/fixed/derived ([C] น.4)
- ② **รัน Cobaya 3.6.2 จริงในคลาวด์** (seed 1 · 26,880 แถว · acceptance 0.175) · log R−1 · หนึ่ง chain = เทียบท่อน ([C] น.5)
- ③ ไฟล์ chain สี่แถวแรกจริง · weight · minuslogprior (__0 = ln 4) · chi2 = −2 ln L เต็ม (ติดลบได้ · ต่ำสุด −5.99) · สมการ (1) minuslogpost = minuslogprior + chi2/2
- ④ GetDist ignore_rows 0.3 · ตาราง mean/sd/68/95 ของ x, r · triangle plot จริง (SVG จาก GetDist · ตัดคอมเมนต์ที่มี $)
- ยังไม่แตะ: credible vs confidence · KDE · learned covariance · รันเอง · CAMB/Planck

## ข้อฝึก (คำตอบ)
1. ⭐ sampled 2 · derived 2 · r(0.6, 0.8) = 1
2. ⭐ 1/2 · 1/4 · 1.386
3. ⭐⭐ 5 · 18816 · 0.18
4. ⭐⭐ 2 · −1.99 · 0.165
5. ⭐⭐⭐ 0.02 · 1 · 1.95

ตรวจ: `scripts/verify/t0009_cobaya.py` (23 ข้อ · ต้องมี cobaya + getdist · chain เก็บที่ `build/t8chains/` ไม่เข้า git · รันซ้ำได้ด้วย `--rerun`)

## ผลรอบแรก
(รอผล)
