#!/usr/bin/env python3
"""ประตูที่ 4 — ตัวตรวจคำตอบรับ/ไม่รับอะไรบ้าง

ประตูอีกสามตัวดูว่า "หน้าเปิดได้ไหม" ไม่ได้ดูว่า **กดตรวจแล้วได้ผลถูกไหม**
ซึ่งเป็นจุดที่พังเงียบที่สุด: คำตอบถูกแต่ถูกนับผิด ผู้เรียนไม่มีทางรู้ว่า
ตัวเองถูกหรือตัวตรวจพัง (เคยเจอจริง — num() ไม่รับ "+1" ในบท 0017)

สคริปต์นี้จำลอง norm()/num()/judge() ของ assets/quiz.js ในภาษา Python
แล้วยิงสองฝั่งกับทุก data-answer ในทุกบท:

  ฝั่งรับ  — คีย์เอง · alt ทุกตัว · รูปแบบที่คนพิมพ์จริง (เว้นวรรค · ขีดยูนิโคด
            · เครื่องหมายบวกนำหน้า · ช่องว่างรอบ *) ต้องได้ 'right'
  ฝั่งปฏิเสธ — ค่าที่ผิดแบบใกล้เคียงที่สุด (เครื่องหมายกลับ · คลาดไปหนึ่ง)
            ต้องได้ 'wrong' · ตัวตรวจที่รับทุกอย่างคือตัวตรวจที่ไม่ได้ตรวจอะไร

⚠️ ห้ามแก้ที่คีย์เพื่อให้ประตูผ่าน — ถ้าฝั่งรับตก แปลว่า quiz.js ต้องแก้
"""
import re, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


# ── จำลอง quiz.js ─────────────────────────────────────────
SUP = str.maketrans("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079",
                    "0123456789")


def norm(v: str) -> str:
    """ต้องตรงกับ norm() ใน assets/quiz.js เป๊ะ — นี่คือเหตุผลทั้งหมดที่ไฟล์นี้มีอยู่"""
    s = str(v).strip().lower()
    s = re.sub(r"[−–—]", "-", s)
    s = s.translate(SUP)                    # ⁰¹²³… → เลขธรรมดา
    s = s.replace("**", "^")
    s = re.sub(r"[\s*·]", "", s)
    # ⚠️ ตัด ^ ทิ้ง — ก๊อป $m^2$ จากหน้าที่เรนเดอร์แล้วได้ "m 2" ไม่มี ^
    #    ไม่ตัดจะปฏิเสธคำตอบที่ถูก (เกิดจริง 2026-09-24)
    s = s.replace("^", "")
    return re.sub(r"[()]", "", s)


def num(v: str):
    s = norm(v)
    # ต้องตรงกับ quiz.js: ตัว O แทนศูนย์ เฉพาะสตริงที่เป็นตัวเลขล้วน (iPad 2026-11-11)
    if re.match(r"^[+-]?[o\d]*\.?[o\d]+(/[+-]?[o\d]*\.?[o\d]+)?$", s):
        s = s.replace("o", "0")
    m = re.match(r"^([+-]?\d*\.?\d+)/([+-]?\d*\.?\d+)$", s)
    if m:
        return float(m.group(1)) / float(m.group(2))
    return float(s) if re.match(r"^[+-]?\d*\.?\d+$", s) else None


def judge(keys, typed: str) -> str:
    if not typed.strip():
        return "empty"
    got = num(typed)
    for k in keys:
        want = num(k)
        if got is not None and want is not None:
            # ต้องตรงกับ quiz.js: คีย์จำนวนเต็มเทียบเป๊ะ · ทศนิยม 0.5% เพดาน 0.5
            tol = 1e-9 if float(want).is_integer() else max(1e-9, min(abs(want) * 5e-3, 0.5))
            if abs(got - want) <= tol:
                return "right"
        elif norm(typed) == norm(k):
            return "right"
    return "wrong"


# ── สร้างเคสจากคีย์ ───────────────────────────────────────
def accept_forms(keys):
    """รูปแบบที่ผู้เรียนพิมพ์จริงแล้วต้องนับว่าถูก"""
    out = []
    for k in keys:
        out += [k, " " + k + " ", k.upper()]
        if num(k) is not None and "0" in k:
            out.append(k.replace("0", "O"))   # ตัว O แทนศูนย์ (iPad)
        n = num(k)
        if n is not None and n > 0 and not k.startswith("+"):
            out.append("+" + k)
        if k.startswith("-"):
            out.append("−" + k[1:])          # ขีดยูนิโคด
        # ⚠️ คีย์ที่เขียน ** อยู่แล้วห้ามแปลงเรื่อง * — จะกลายเป็นสตริงที่ไม่มีใครพิมพ์
        if "*" in k and "**" not in k:
            out.append(k.replace("*", " * "))
            out.append(k.replace("*", ""))        # norm() ตัด * ทิ้งอยู่แล้ว
        if "^" in k:
            out.append(k.replace("^", "**"))
    return out


def reject_forms(keys):
    """ค่าที่ผิดแบบใกล้เคียงที่สุด — ต้องไม่ถูกรับ"""
    out = set()
    main = keys[0]
    n = num(main)
    if n is not None:
        out.add(str(n + 1))
        if abs(n) > 1e-12:
            out.add(str(-n))                      # เครื่องหมายกลับ
    else:
        out.add(main[1:] if main.startswith("-") else "-" + main)
    # ตัดตัวที่ดันไปตรงกับ alt ที่ตั้งใจรับ (ไม่มีในบทไหนตอนนี้ แต่กันไว้)
    return [r for r in out if not any(norm(r) == norm(k) for k in keys)]


# ── เคสที่เขียนมือ — ความเข้าใจผิดที่เจอจริงของบทนั้น ─────
# ตัวสร้างอัตโนมัติจับได้แค่ "เครื่องหมายกลับ" กับ "คลาดไปหนึ่ง"
# ส่วนนี้ไว้ใส่ค่าที่ผู้เรียนตอบผิดมาจริง ๆ แล้วต้องไม่ถูกรับ
HAND = [
    # ── T2 · คำตอบผิดจริงรอบแรก (2026-11-22) ──────────
    ("t0002-prior.html", "1/12", "1/6", "wrong"),       # ลืม p_L = 1/2 (หาร 1 ด้วยอัตราการยืด)
    ("t0002-prior.html", "1/11", "1/10", "wrong"),      # นับช่วงจาก 0 (10/100)
    ("t0002-prior.html", "9", "1/10", "wrong"),         # ตอบความน่าจะเป็นในขั้นที่ถามความยาว
    ("t0002-prior.html", "1/10", "10", "wrong"),        # หารกลับข้าง
    # ── T3 · คำตอบผิดจริงรอบแรก (2026-11-23) ──────────
    ("t0003-marginal.html", "7", "6", "wrong"),         # ข้อ 3 ขั้น 1 จุดกลางของ s
    # ── T4 · ความเข้าใจผิดที่คาดไว้ (ยังไม่มีผลจริง) ──────────
    ("t0004-chi2.html", "0.135", "0.018", "wrong"),     # ลืมหารสองใน e^(-χ²/2)
    ("t0004-chi2.html", "0.135", "e^-4", "wrong"),
    ("t0004-chi2.html", "3", "1", "wrong"),             # บวกก่อนยกกำลังสอง
    ("t0004-chi2.html", "2", "4", "wrong"),             # ไม่ได้หารด้วย σ / อ่าน χ² แทน Δχ²
    # ── T4 · คำตอบผิดจริงรอบแรก (2026-11-27) ──
    ("t0004-chi2.html", "2", "1.732", "wrong"),         # √χ²min แทนความกว้างของพาราโบลา
    ("t0004-chi2.html", "-1", "1", "wrong"),            # ห่าง = ระยะไม่มีเครื่องหมาย
    # ── ชุดฝึก [B] · ความเข้าใจผิดที่คาดไว้ (ยังไม่มีผลจริง) ──────────
    ("t0005-drill-b.html", "0.161", "0.95", "wrong"),   # สับสน P(+|ป่วย) กับ P(ป่วย|+)
    ("t0005-drill-b.html", "0.059", "0.0095", "wrong"), # ลืมคนไม่ป่วยที่ผลบวกผิด
    ("t0005-drill-b.html", "1/3", "1/2", "wrong"),      # เหลือสองบานจึงเท่ากัน
    ("t0005-drill-b.html", "9/10", "10/9", "wrong"),    # precision แทนความแปรปรวน
    ("t0005-drill-b.html", "1.58", "2.5", "wrong"),     # σ²/N แทน σ/√N
    ("t0005-drill-b.html", "1.47", "2.16", "wrong"),    # ความแปรปรวนแทนความคลาด
    ("t0005-drill-b.html", "3", "18", "wrong"),         # ลบพื้นหลังก่อนหารเวลา
    # ── ชุดฝึก [B] · คำตอบผิดจริงรอบแรก (2026-11-30) ──
    ("t0005-drill-b.html", "7/20", "3/7", "wrong"),     # ตอบ P(S เท็จ|B) แทนตัวหาร
    ("t0005-drill-b.html", "4/7", "7/20", "wrong"),     # หยุดที่ตัวหาร
    ("t0005-drill-b.html", "1.58", "5", "wrong"),       # σ ของการวัดครั้งเดียว
    ("t0005-drill-b.html", "0.4636", "54", "wrong"),    # บวก σ² แทน 1/σ²
    ("t0005-drill-b.html", "29.2", "30.3", "wrong"),    # ค่าเฉลี่ยไม่ถ่วง
    ("t0005-drill-b.html", "1.47", "1/29.2", "wrong"),  # กลับเศษค่าที่วัด
    # ── ชุดฝึกพลิกแพลง · ความเข้าใจผิดที่คาดไว้ (จากรอบแรกของชุดเดิม) ──
    ("t0005-drill-b-variants.html", "9/58", "0.9", "wrong"),     # หารด้วยคนป่วยทั้งหมด (กลับเงื่อนไข)
    ("t0005-drill-b-variants.html", "980", "1000", "wrong"),     # 10% ของทั้งหมื่นคน
    ("t0005-drill-b-variants.html", "1/4", "4", "wrong"),        # σ² แทน 1/σ²
    ("t0005-drill-b-variants.html", "1/4", "1/2", "wrong"),      # 1/σ ลืมยกกำลัง
    ("t0005-drill-b-variants.html", "1", "16", "wrong"),         # บวก σ²
    ("t0005-drill-b-variants.html", "98", "96", "wrong"),        # ใช้ σ ของครั้งเดียว
    ("t0005-drill-b-variants.html", "0.894", "0.8", "wrong"),    # ไม่ถอดราก
    ("t0005-drill-b-variants.html", "9", "3", "wrong"),          # σ แทน σ²
    ("t0005-drill-b-variants.html", "12/29", "0.8", "wrong"),    # ความแม่นของพยาน = คำตอบ
    # ── ชุดฝึกพลิกแพลง · คำตอบผิดจริงรอบแรก (2026-12-01) ──
    ("t0005-drill-b-variants.html", "48/65", "552/961", "wrong"),  # ข้อ 3 ขั้น 3 (ยังไม่รู้ที่มา)
    ("t0005-drill-b-variants.html", "116/5", "68/3", "wrong"),     # เสียง = 1/Σ แทน 1/Σ²
    # ── ชุดฝึกเสียงของค่าเฉลี่ย · กับดักที่คาดไว้ ──
    ("t0005-drill-precision.html", "1", "1/4", "wrong"),        # √N/N
    ("t0005-drill-precision.html", "1/4", "1/2", "wrong"),      # กลับเศษไม่ยกกำลังสอง
    ("t0005-drill-precision.html", "4", "2", "wrong"),          # คลาดครึ่ง = วัดสองเท่า
    ("t0005-drill-precision.html", "1/9", "1/3", "wrong"),      # √N/σ
    ("t0005-drill-precision.html", "435/13", "32.5", "wrong"),  # เฉลี่ยธรรมดาสองแล็บ
    ("t0005-drill-precision.html", "25", "5", "wrong"),         # √N/σ = 1/2
    ("t0005-drill-precision.html", "58", "55", "wrong"),        # เฉลี่ยธรรมดา
    # ── T5 · ความเข้าใจผิดที่คาดไว้ ──
    ("t0006-monte-carlo.html", "98/5", "16", "wrong"),       # ⟨θ⟩² แทน ⟨θ²⟩
    ("t0006-monte-carlo.html", "3/8", "1/4", "wrong"),       # นับคู่ (7,3) ไม่ marginalise
    ("t0006-monte-carlo.html", "3/10", "3", "wrong"),        # σ ของ posterior แทน σ/√M
    ("t0006-monte-carlo.html", "900", "300", "wrong"),       # ลืมยกกำลังสอง
    ("t0006-monte-carlo.html", "71", "72", "wrong"),         # ไม่ถ่วงน้ำหนัก
    ("t0006-monte-carlo.html", "2/5", "2/3", "wrong"),       # นับแถว
    ("t0006-monte-carlo.html", "160", "320", "wrong"),       # ตัดสองฝั่งไว้ฝั่งเดียว
    ("t0006-monte-carlo.html", "64", "61", "wrong"),         # ยังไม่ตัด
    # ── T6 · ความเข้าใจผิดที่คาดไว้ (ยังไม่มีผลจริง) ──────────
    ("t0007-metropolis.html", "1/3", "3", "wrong"),          # หารกลับด้าน (ที่ยืน ÷ ที่เสนอ)
    ("t0007-metropolis.html", "2/3", "1/3", "wrong"),        # โอกาสไม่รับ
    ("t0007-metropolis.html", "0.3679", "0.1353", "wrong"),  # ลืมหารสอง
    ("t0007-metropolis.html", "0.3679", "1/e", "right"),
    ("t0007-metropolis.html", "0.3679", "e^-1", "right"),
    ("t0007-metropolis.html", "0.3679", "e**-1", "right"),
    ("t0007-metropolis.html", "0.3679", "0.37", "right"),
    ("t0007-metropolis.html", "0.3679", "5/6", "wrong"),     # ใช้ χ² เป็นความสูงตรง ๆ
    ("t0007-metropolis.html", "0.1353", "e^-2", "right"),
    ("t0007-metropolis.html", "4/9", "2/5", "wrong"),        # นับจุดเริ่มเป็นการเสนอ
    ("t0007-metropolis.html", "4/9", "5/9", "wrong"),        # นับแถวแทนการย้าย
    ("t0007-metropolis.html", "356/5", "71.6", "wrong"),     # เฉลี่ยแถวไม่ถ่วง
    ("t0007-metropolis.html", "20/7", "17/6", "wrong"),      # ไม่นับจุดเริ่ม
    ("t0007-metropolis.html", "240", "260", "wrong"),        # ลืมหักคนที่ย้ายออก
    ("t0007-metropolis.html", "50", "100", "wrong"),         # ลืมเหรียญ
    ("t0007-metropolis.html", "36/5", "3", "wrong"),         # ไม่คูณ 2.4
    # ── T6 · คำตอบผิดจริงรอบแรก (2026-12-05) ──────────
    ("t0007-metropolis.html", "1", "2", "wrong"),            # ข้อ 2: ก้าว 6 ไม่รับ
    ("t0007-metropolis.html", "2/3", "1/2", "wrong"),        # ข้อ 2: รับ 3 จาก 6
    ("t0007-metropolis.html", "20/7", "3", "wrong"),         # ข้อ 2: chain จบที่ 2
    ("t0007-metropolis.html", "20", "40", "wrong"),          # ข้อ 5: ลืมเหรียญ
    ("t0007-metropolis.html", "140", "280", "wrong"),        # ข้อ 5: ลืมเหรียญ
    ("t0007-metropolis.html", "240", "320", "wrong"),        # ข้อ 5: 40 + 280
    ("t0007-metropolis.html", "240", "360", "wrong"),        # ข้อ 5: 120 − 40 + 280
    ("t0007-metropolis.html", "18/5", "9/5", "wrong"),       # หาร d แทน √d
    ("t0007-metropolis.html", "8/5", "8/15", "wrong"),       # หาร d แทน √d
    # T7 · ความเข้าใจผิดที่คาดไว้ (ยังไม่มีผลจริง)
    ("t0008-convergence.html", "4", "3", "wrong"),          # ข้อ 1: นับจุด χ² = 4 เป็นภูเขาแล้ว
    ("t0008-convergence.html", "1/2", "2", "wrong"),        # ข้อ 2: ลืมหารตัวล่าง
    ("t0008-convergence.html", "-5", "5", "wrong"),         # ข้อ 3: ลืมเครื่องหมาย
    ("t0008-convergence.html", "-1/2", "1/2", "wrong"),
    ("t0008-convergence.html", "2", "8/3", "wrong"),        # ข้อ 5: หาร n−1
    ("t0008-convergence.html", "2/9", "2/3", "wrong"),       # หารความกว้างแทนความแปรปรวน
    ("t0008-convergence.html", "9/100", "0.03", "wrong"),
    ("t0008-convergence.html", "1/450", "0.0022", "right"),
    # T7 รอบแรก 2/5 (ผลจริง 2026-12-06)
    ("t0008-convergence.html", "2", "1", "wrong"),          # ข้อ 2: ข้ามคู่แรก
    ("t0008-convergence.html", "4", "3", "wrong"),
    ("t0008-convergence.html", "1/2", "1/3", "wrong"),
    ("t0008-convergence.html", "5", "4", "wrong"),          # ข้อ 4: นับจุดที่ทิ้งแทนระยะ
    ("t0008-convergence.html", "2000", "5", "wrong"),
    # T7 รอบสอง 4/5 (2026-12-09)
    ("t0008-convergence.html", "2/9", "2", "wrong"),        # ข้อ 5: ลืมหารตัวล่าง
    # T8 · ความเข้าใจผิดที่คาดไว้ (ฉบับเขียนใหม่ 2026-12-10)
    ("t0009-cobaya.html", "1/60", "1/100", "wrong"),        # ข้อ 1: ลืมว่าเริ่ม 40
    ("t0009-cobaya.html", "4", "-4", "wrong"),
    ("t0009-cobaya.html", "10", "4", "wrong"),              # ข้อ 2: นับแถวแทน weight
    ("t0009-cobaya.html", "1428", "612", "wrong"),
    ("t0009-cobaya.html", "0.44", "2.28", "wrong"),
    ("t0009-cobaya.html", "4.594", "5.094", "wrong"),       # ข้อ 3: ไม่หาร 2
    ("t0009-cobaya.html", "2.99", "5.98", "wrong"),         # ข้อ 4: ทั้งช่วง
    ("t0009-cobaya.html", "7.9", "0.13", "wrong"),          # ข้อ 5: หารกลับด้าน
    # T8 รอบแรก 3/5 (ผลจริง 2026-12-10)
    ("t0009-cobaya.html", "1/60", "70", "wrong"),           # ข้อ 1: อ่าน "สูง" เป็นตำแหน่งยอดของ likelihood
    ("t0009-cobaya.html", "2.99", "3.02", "right"),         # ข้อ 4: วัดจาก mean ถึงปลายล่าง (ถูก)
    ("t0009-cobaya.html", "2.99", "2.96", "right"),
    # T9.1 ความเข้าใจผิดที่คาดไว้ (fb เขียนรองรับแล้ว)
    ("t0010-evidence-1.html", "0.5", "1", "wrong"),           # ข้อ 1: ยังไม่หาร σ
    ("t0010-evidence-1.html", "1", "-1", "wrong"),            # ข้อ 1: ลบกลับข้าง
    ("t0010-evidence-1.html", "2.718", "1", "wrong"),         # ข้อ 1: หยุดที่ ln B
    ("t0010-evidence-1.html", "1.5", "0.24", "wrong"),        # ข้อ 2: ยังไม่หาร σ
    ("t0010-evidence-1.html", "6.9375", "6.9", "right"),
    ("t0010-evidence-1.html", "22.94", "-22.94", "wrong"),    # ข้อ 2: ลบกลับข้าง
    ("t0010-evidence-1.html", "22.94", "2.72", "wrong"),      # ข้อ 2: ลบก่อนยกกำลัง
    ("t0010-evidence-1.html", "3.00", "1.30", "wrong"),        # ข้อ 3: log ฐาน 10
    ("t0010-evidence-1.html", "20/21", "0.05", "wrong"),      # ข้อ 3: สลับข้าง
    ("t0010-evidence-1.html", "5/6", "5", "wrong"),           # ข้อ 4: ยังเป็น odds
    ("t0010-evidence-1.html", "1/2", "50", "wrong"),          # ข้อ 4: odds ก่อนกลับข้าง
    ("t0010-evidence-1.html", "27", "9", "wrong"),            # ข้อ 5: บวกแทนคูณ
    ("t0010-evidence-1.html", "5", "1/5", "wrong"),           # ข้อ 6: หารกลับข้าง
    ("t0010-evidence-1.html", "1/4", "1/3", "wrong"),         # ข้อ 7: แบ่งเท่ากัน
    ("t0010-evidence-1.html", "5/4", "0.8", "wrong"),         # ข้อ 7: หารกลับข้าง
    # T9.1 รอบแรก 4/7 (ผลจริง 2026-12-22)
    ("t0010-evidence-1.html", "1.386", "0.6", "wrong"),       # ข้อ 3: log10 4
    ("t0010-evidence-1.html", "1/2", "25/3", "wrong"),        # ข้อ 4: 10 × ความน่าจะเป็น 5/6
    ("t0010-evidence-1.html", "1/3", "1/2", "wrong"),         # ข้อ 4: ยังเป็น odds
    ("t0010-evidence-1.html", "3.296", "2.1", "wrong"),       # ข้อ 5: ln 2 แทน ln 3
    # T9.2
    ("t0010-evidence-2.html", "0.2", "0.6", "wrong"),         # ข้อ 1: ไม่คูณ prior
    ("t0010-evidence-2.html", "0.2", "0.4", "wrong"),         # ข้อ 1: เอายอดแทนค่าเฉลี่ย
    ("t0010-evidence-2.html", "10", "0.1", "wrong"),          # ข้อ 2: หารกลับข้าง
    ("t0010-evidence-2.html", "3.989", "4", "right"),         # ข้อ 3: ปัดเป็น 4 (ถูก)
    ("t0010-evidence-2.html", "2.42", "0.61", "wrong"),       # ข้อ 3: ลืมค่าคงที่
    ("t0010-evidence-2.html", "3/8", "1/16", "wrong"),        # ข้อ 4: ลืม C(4,2)
    ("t0010-evidence-2.html", "1/5", "1/4", "wrong"),         # ข้อ 4: H มี 5 ค่า
    ("t0010-evidence-2.html", "15/8", "0.533", "wrong"),      # ข้อ 4: B10 แทน B01
    ("t0010-evidence-2.html", "10/1024", "1/1024", "wrong"),  # ข้อ 5: ลืม C(10,9)
    ("t0010-evidence-2.html", "1/11", "1/10", "wrong"),       # ข้อ 5: H มี 11 ค่า
    ("t0010-evidence-2.html", "1024/110", "0.107", "wrong"),  # ข้อ 5: B01 แทน B10
    ("t0010-evidence-2.html", "2.23", "0.97", "wrong"),       # ข้อ 5: log ฐาน 10
    ("t0010-evidence-2.html", "1", "39.9", "wrong"),          # ข้อ 6: ความสูงที่ยอดแทนค่าเฉลี่ย
    ("t0010-evidence-2.html", "5.40", "0.135", "wrong"),      # ข้อ 6: ลืมค่าคงที่หน้าระฆัง
    ("t0010-evidence-2.html", "5.40", "0.185", "wrong"),      # ข้อ 6: หารกลับข้าง
    ("t0010-evidence-2.html", "0.54", "1.85", "wrong"),
    ("t0010-evidence-2.html", "2.715", "7.37", "wrong"),      # ข้อ 7: ยังไม่ถอดราก
    ("t0010-evidence-2.html", "4.168", "1.14", "wrong"),      # ข้อ 7: +5 แทน −5
    # ── บทที่ 30 · ความเข้าใจผิดที่คาดไว้ (ยังไม่มีผลจริง) ──────────
    ("0043-friedmann.html", "8", "1/8", "wrong"),            # กลับทิศ: a เล็กลง ความหนาแน่นต้องมากขึ้น
    ("0043-friedmann.html", "-4", "-3", "wrong"),            # ลืมการยืดของโฟตอนแต่ละตัว
    ("0043-friedmann.html", "1101", "1100", "wrong"),        # z แทน 1+z (พลาดจริงในบทที่ 29)
    ("0043-friedmann.html", "3000.2", "2997.5", "wrong"),    # 2.725 × z
    ("0043-friedmann.html", "3000.2", "3000", "right"),
    ("0043-friedmann.html", "999", "1000", "wrong"),         # ตอบ 1/a แทน z
    ("0043-friedmann.html", "2/3", "3/2", "wrong"),          # หารกลับข้าง
    ("0043-friedmann.html", "-3p", "-3", "wrong"),           # ลืม p
    ("0043-friedmann.html", "-3p", "-3*p", "right"),
    ("0043-friedmann.html", "-3p", "−3 p", "right"),
    ("0043-friedmann.html", "1.88", "1.875", "right"),       # ใช้ค่าปัดจากขั้นก่อน
    ("0043-friedmann.html", "1.676", "1.68", "right"),
    # ── บทที่ 26 · ผลรอบสองจริง 2026-11-11 ──────────
    ("0039-dyson.html", "0.005", "O.005", "right"),     # ตัว O แทนศูนย์ — ถูกแต่เคยถูกปฏิเสธ
    ("0039-dyson.html", "-0.1i", "0.1", "wrong"),       # ลืมคูณ -i (ตอบค่า W)
    ("0039-dyson.html", "-0.1i", "O.1", "wrong"),
    ("0039-dyson.html", "1/2", "-i/2", "wrong"),        # คูณ -i ก่อนขั้นที่ถาม
    ("0039-dyson.html", "1/2", "O.5", "right"),
    # (ไฟล์, คีย์, สิ่งที่พิมพ์, ผลที่ต้องได้)
    ("0019-current-T.html", "-px", "px", "wrong"),          # ลืมยกดัชนี (g มีลบ)
    ("0019-current-T.html", "-m^2*phi", "m^2*phi", "wrong"),  # ลืมลบจาก EL
    ("0019-current-T.html", "9", "0", "wrong"),             # นึกว่า T00 = -1/4 F^2
    ("0019-current-T.html", "9", "18", "wrong"),            # ลืม 1/2
    ("0019-current-T.html", "4", "0", "wrong"),             # [T] ไม่ใช่ไร้มิติ
    ("0016-fields.html", "-m^2*phi", "m^2*phi", "wrong"),

    # ── บทที่ 9 · ความเข้าใจผิดที่เกิดจริงในผล 2/8 ของบทที่ 8 ──────────
    ("0020-divergence.html", "ptt-pxx", "pt-px", "wrong"),    # ลืมอนุพันธ์ตัวนอก (คำตอบจริงของแบ)
    ("0020-divergence.html", "ptt-pxx", "ptt+pxx", "wrong"),  # เอาลบของ j^x ไปรวมกับตรงกลาง
    ("0020-divergence.html", "ptt+pxx", "ptt-pxx", "wrong"),  # กลับกัน
    ("0020-divergence.html", "-m^2*phi", "0", "wrong"),       # คำท่อง "อนุรักษ์ = ศูนย์"
    ("0020-divergence.html", "-m^2*phi", "m^2*phi", "wrong"), # ลืมลบตอนย้ายข้าง
    ("0020-divergence.html", "2*ptx", "ptx", "wrong"),        # ลืมว่าสองก้อนเป็นตัวเดียวกัน
    ("0020-divergence.html", "50", "10", "wrong"),            # ลืมยกกำลังสอง m (คำตอบจริงของแบ)
    ("0020-divergence.html", "19", "20", "wrong"),            # ลืม 1/2 ของพจน์จลน์ (คำตอบจริงของแบ)
    ("0020-divergence.html", "1", "2", "wrong"),              # ลืม 1/2 ทั้งสองพจน์
    ("0020-divergence.html", "18", "36", "wrong"),            # ลืม 1/2 ของพจน์มวล
    ("0020-divergence.html", "8", "16", "wrong"),
    ("0020-divergence.html", "-4*phi", "4*phi", "wrong"),
    ("0020-divergence.html", "pt", "phi", "wrong"),           # ไม่ได้อนุพันธ์

    # ── บทที่ 10 · ความเข้าใจผิดที่เกิดจริงในผล 5/8 ของบทที่ 9 ─────────
    # สองเคสแรกคือ "สลับช่อง off-shell กับ on-shell" ซึ่งเป็นทั้งหมดของบทที่ 10
    ("0021-onshell.html", "0", "ptt-pxx", "wrong"),           # เอาค่า off-shell ใส่ช่อง on-shell
    ("0021-onshell.html", "ptt-pxx", "0", "wrong"),           # เอาค่า on-shell ใส่ช่อง off-shell
    ("0021-onshell.html", "ptt-pxx", "Ptt-pxx", "right"),     # ⚠️ ตัวใหญ่ต้องรับ (พิมพ์มาจริง)
    ("0021-onshell.html", "-px", "px", "wrong"),              # เดาเครื่องหมายจากแถวบน
    ("0021-onshell.html", "-m^2*phi", "m^2*phi", "wrong"),
    ("0021-onshell.html", "2", "0", "wrong"),                 # นึกว่า off-shell เป็นศูนย์เสมอ
    ("0021-onshell.html", "6", "5", "wrong"),
    ("0021-onshell.html", "20", "0", "wrong"),                # นึกว่า off-shell เป็นศูนย์เสมอ

    # ── ⚠️ ฝั่งรับ: ก๊อปสมการที่เรนเดอร์แล้วมาวาง ────────────────────
    # $m^2$ บนหน้าเว็บ ก๊อปมาได้ "m 2" (ไม่มี ^) หรือ "m²" (ตัวยกยูนิโคด)
    # ทั้งสองแบบเป็นคำตอบที่ถูก ⇒ ตัวตรวจต้องรับ
    # (เกิดจริง 2026-09-24: ตอบ "pt · ( ptt − pxx + m 2 phi )" ถูกแต่ถูกปฏิเสธ)
    ("0021-onshell.html", "-m^2*phi", "-m 2 phi", "right"),
    ("0021-onshell.html", "-m^2*phi", "-m²*phi", "right"),
    ("0021-onshell.html", "-m^2*phi", "−m 2 phi", "right"),
    ("0020-divergence.html", "-m^2*phi", "-m 2 phi", "right"),
    ("0019-current-T.html", "-m^2*phi", "-m²phi", "right"),
    ("0016-fields.html", "m^2", "m²", "right"),
    # …แต่ยังต้องปฏิเสธเครื่องหมายที่ผิดเหมือนเดิม
    ("0021-onshell.html", "-m^2*phi", "m 2 phi", "wrong"),

    # ── บทที่ 11 · สนามเชิงซ้อน — ความพลาดที่เดาได้จากโครงของบท ──────
    ("0022-u1charge.html", "-i*phis", "i*phis", "wrong"),     # ลืมสังยุคของ i
    ("0022-u1charge.html", "i*phi", "phi", "wrong"),          # ลืม i
    ("0022-u1charge.html", "i*phi", "i*phis", "wrong"),       # สลับสนามกับสังยุค
    ("0022-u1charge.html", "pts", "pt", "wrong"),             # อนุพันธ์เทียบผิดตัว
    ("0022-u1charge.html", "-pxs", "pxs", "wrong"),           # ลืมลบจากเมตริก
    ("0022-u1charge.html", "-2i", "2i", "wrong"),
    ("0022-u1charge.html", "-2", "2", "wrong"),               # ลบผิดทาง (6-4 แทน 4-6)
    ("0022-u1charge.html", "-2i", "-2", "wrong"),             # ลืม i
    ("0022-u1charge.html", "0", "30", "wrong"),               # บวกแทนลบในข้อสนามจริง
    ("0022-u1charge.html", "12", "16", "wrong"),              # 2*7+1*2
    # ฝั่งรับ: เขียนสลับที่ได้ (การคูณสลับที่)
    ("0022-u1charge.html", "i*phi*pts", "i*pts*phi", "right"),
    ("0022-u1charge.html", "i*phi*pts", "phi*pts*i", "right"),
    ("0022-u1charge.html", "-i*phis*pt", "−i*phis*pt", "right"),
    ("0022-u1charge.html", "-2i", "-2*i", "right"),

    # ── บทที่ 12 · gauge — ความพลาดที่เดาได้จากโครงของบท ────────────
    ("0023-gauge.html", "i*dta*phi", "i*alpha*pt", "wrong"),  # ตอบพจน์ปกติแทนพจน์เกิน
    ("0023-gauge.html", "i*dta*phi", "i*alpha*phi", "wrong"), # ลืมว่าอนุพันธ์ไปโดน alpha
    ("0023-gauge.html", "-i*dta*phi", "i*dta*phi", "wrong"),  # เครื่องหมายของชิ้น A
    ("0023-gauge.html", "i*alpha", "i*alpha*phi", "wrong"),   # ตอบทั้ง delta phi แทนตัวคูณ
    ("0023-gauge.html", "dta/e", "e*dta", "wrong"),           # คูณแทนหาร
    ("0023-gauge.html", "dta/e", "dta", "wrong"),             # ลืม 1/e
    ("0023-gauge.html", "-e", "e", "wrong"),                  # เครื่องหมายของการคู่ควบ
    ("0023-gauge.html", "-e", "-i*e", "wrong"),               # ลืมว่า i ไปรวมเป็น j
    ("0023-gauge.html", "3", "12", "wrong"),                  # e*dta แทน dta/e
    ("0023-gauge.html", "-30", "30", "wrong"),
    ("0023-gauge.html", "-11", "-8", "wrong"),                # คิดแค่ช่อง t ลืมช่อง x
    ("0023-gauge.html", "12", "6", "wrong"),                  # ลืมยกกำลัง e
    # ฝั่งรับ
    ("0023-gauge.html", "i*alpha*pt", "i*α*pt", "right"),
    ("0023-gauge.html", "dta/e", "(1/e)*dta", "right"),
    ("0023-gauge.html", "pts*pt", "pt*pts", "right"),

    # ── บทที่ 13 · ลบของ -e ที่หายไปจริงในบทที่ 12 (ตอบ 11 แทน -11) ─────
    ("0024-maxwell-source.html", "-4", "4", "wrong"),         # ลบหายตอน e = 1 (คำตอบจริงรอบก่อน)
    ("0024-maxwell-source.html", "-7", "7", "wrong"),
    ("0024-maxwell-source.html", "-e*jt", "e*jt", "wrong"),
    ("0024-maxwell-source.html", "e*jt", "-e*jt", "wrong"),   # ลืมว่าลบสองตัวหักล้างกัน
    ("0024-maxwell-source.html", "-F", "F", "wrong"),         # ลืมลบจากรูปของ F
    ("0024-maxwell-source.html", "-1", "1", "wrong"),
    ("0024-maxwell-source.html", "12", "6", "wrong"),         # ลืม 2 จากอนุพันธ์ของ A^2
    ("0024-maxwell-source.html", "-5", "5", "wrong"),
    ("0024-maxwell-source.html", "8", "16", "wrong"),         # ลืม 1/2
    ("0024-maxwell-source.html", "-e*jt", "-jt*e", "right"),

    # ── บทที่ 14 · Yang–Mills — ความพลาดที่เดาได้ ─────────────────────
    ("0025-nonabelian.html", "-1", "1", "wrong"),           # ลบลำดับกลับ (BA - AB)
    ("0025-nonabelian.html", "i", "-i", "wrong"),
    ("0025-nonabelian.html", "-i", "i", "wrong"),
    ("0025-nonabelian.html", "2i", "0", "wrong"),           # นึกว่าคอมมิวต์กัน
    ("0025-nonabelian.html", "2i", "2", "wrong"),           # ลืม i
    ("0025-nonabelian.html", "2", "-2", "wrong"),           # -i*2i ผิดเครื่องหมาย
    ("0025-nonabelian.html", "-2", "2", "wrong"),
    ("0025-nonabelian.html", "8", "9", "wrong"),            # ลืมตัดเทรซ
    ("0025-nonabelian.html", "3", "4", "wrong"),
    ("0025-nonabelian.html", "2i", "2*i", "right"),
    ("0025-nonabelian.html", "-i", "−i", "right"),
    ("0025-nonabelian.html", "4", "3", "wrong"),              # นับช่องเชิงซ้อนเป็น 1 (คำตอบจริง)

    # ── บทที่ 15 · ฮิกส์ U(1) — ความพลาดที่เกิดจริงและที่เดาได้ ─────────
    ("0026-higgs-u1.html", "2", "4", "wrong"),                # นับตัวอักษร A แทนกำลัง (คำตอบจริงบท 14)
    ("0026-higgs-u1.html", "2", "1", "wrong"),                # นับเชิงซ้อนเป็น 1 (คำตอบจริงบท 14)
    ("0026-higgs-u1.html", "162", "18", "wrong"),             # ลืมยกกำลังสอง
    ("0026-higgs-u1.html", "162", "81", "wrong"),             # ลืม lambda
    ("0026-higgs-u1.html", "3i", "3", "wrong"),               # ลืม i
    ("0026-higgs-u1.html", "3i", "0", "wrong"),               # นึกว่าสุญญากาศสมมาตร
    ("0026-higgs-u1.html", "18", "9", "wrong"),               # ลืม 2 จากอนุพันธ์
    ("0026-higgs-u1.html", "25", "7", "wrong"),               # k + M^2 แทน k^2 + M^2
    ("0026-higgs-u1.html", "5", "25", "wrong"),               # ลืมถอดราก
    ("0026-higgs-u1.html", "3i", "3*i", "right"),

    # ── บทที่ 16 · นับองศาอิสระ ────────────────────────────────────
    ("0027-dof.html", "2", "1", "wrong"),                     # นับเชิงซ้อนเป็นตัวเดียว
    ("0027-dof.html", "4", "3", "wrong"),                     # ลืม 1 ในฐาน
    ("0027-dof.html", "72", "36", "wrong"),                   # ลืม 4 → 2
    ("0027-dof.html", "72", "24", "wrong"),                   # ลืมยกกำลัง v
    ("0027-dof.html", "-0.3", "0.3", "wrong"),                # เครื่องหมายของ alpha
    ("0027-dof.html", "-0.3", "-3/10", "right"),
    ("0027-dof.html", "5", "0", "wrong"),                     # นึกว่าสนามศูนย์เมื่อไม่มีแหล่ง
    ("0028-oscillator.html", "-9", "9", "wrong"),              # ลืมเครื่องหมายลบของ cos
    ("0028-oscillator.html", "25", "7", "wrong"),              # ลบ k^2 แทนบวก (16 - 9)
    ("0028-oscillator.html", "1/2", "0.5", "right"),
    ("0028-oscillator.html", "1/2", "-1/2", "wrong"),          # เอา d/2 แทน -d/2
    ("0028-oscillator.html", "3/2", "1.5", "right"),
    ("0028-oscillator.html", "11", "8", "wrong"),              # นับ B เป็น 3 (ลืม k)
    ("0028-oscillator.html", "15", "11", "wrong"),             # ตอบเทียบสุญญากาศในขั้นที่ถามพลังงานทั้งหมด
    ("0029-ladder.html", "3", "9", "wrong"),                   # ตอบ c แทน c^2 ไม่ได้ · ยกกำลังผิด
    ("0029-ladder.html", "12", "14", "wrong"),                 # ลืมลบสุญญากาศ (ซ้ำบทที่ 17)
    ("0029-ladder.html", "6", "4", "wrong"),                   # นับเทรซเป็นจำนวนแถว
    ("0029-ladder.html", "0", "-0", "right"),
    ("0029-ladder.html", "6", "24", "wrong"),                  # คูณมวลเข้าไปแบบ p = mv (ผลจริงของแบ)
    ("0030-field-operator.html", "3/2", "1.5", "right"),
    ("0030-field-operator.html", "-2", "2", "wrong"),          # ลืมทิศ
    ("0030-field-operator.html", "-25", "25", "wrong"),        # ลืม i^2 = -1
    ("0030-field-operator.html", "7/2", "3.5", "right"),
    ("0030-field-operator.html", "21/2", "7", "wrong"),        # ใช้ N แทนจำนวนรูปร่าง
    ("0030-field-operator.html", "1/5", "0.2", "right"),
    ("0030-field-operator.html", "150", "15", "wrong"),        # ลืมคูณ 10 เมื่อกล่องยาวขึ้น
    ("0030-field-operator.html", "2", "1/2", "wrong"),         # กลับด้านอัตราส่วน
    ("0030-field-operator.html", "3", "12", "wrong"),          # คูณมวลซ้ำอีกรอบ
    ("0030-field-operator.html", "21/2", "21", "wrong"),       # ลืมหาร L (ผลจริงของแบ)
    ("0030-field-operator.html", "9", "4", "wrong"),           # นับพลังงานตัวเดียว (ผลจริงของแบ)
    ("0030-field-operator.html", "2/5", "0.4", "right"),
    ("0030-field-operator.html", "15", "5", "wrong"),          # นับต่อหนึ่งหน่วย k (ผลจริงของแบ)
    ("0030-field-operator.html", "5", "3", "wrong"),           # ตอบ k แทน ω (ผลจริงของแบ)
    ("0030-field-operator.html", "14", "15", "wrong"),         # ตอบจำนวนตัวในขั้นที่ถามค่า n
    ("0031-propagator.html", "3", "1", "wrong"),               # ลืมสังยุค (2 + i·i)
    ("0031-propagator.html", "4", "2", "wrong"),               # ใช้รากเหมือนบทที่ 19
    ("0031-propagator.html", "-1", "1", "wrong"),              # ลืมเครื่องหมาย
    ("0031-propagator.html", "1/4", "0.25", "right"),
    ("0031-propagator.html", "1/4", "4", "wrong"),             # ตอบ m แทน 1/m
    ("0031-propagator.html", "-4", "4", "wrong"),              # ลืมทิศ
    ("0031-propagator.html", "28", "8", "wrong"),              # ตอบ |P| + ... ไม่ใช่ ω
    ("0031-propagator.html", "5", "16", "wrong"),              # ผลจริงของแบ (ยังไม่รู้ที่มา)
    ("0031-propagator.html", "20", "16", "wrong"),
    ("0032-interaction.html", "1/2", "0.5", "right"),
    ("0032-interaction.html", "2", "4", "wrong"),              # ลืมคูณ ½
    ("0032-interaction.html", "6", "4", "wrong"),              # นับ C(4,1) แทน C(4,2)
    ("0032-interaction.html", "24", "4", "wrong"),             # นับ 4 แทน 4!
    ("0032-interaction.html", "-5", "5", "wrong"),
    ("0032-interaction.html", "2", "4", "wrong"),              # ไม่หารสอง (เส้นหนึ่งใช้สองปลาย)
    ("0032-interaction.html", "1/10", "0.1", "right"),
    ("0032-interaction.html", "1/1000", "0.01", "wrong"),
    ("0033-loop.html", "1/5", "5", "wrong"),                   # กลับเศษส่วน
    ("0033-loop.html", "1/10", "1/5", "wrong"),                # ลืมหาร 2π
    ("0033-loop.html", "1/9", "0.1111", "right"),
    ("0033-loop.html", "1/9", "1/5", "wrong"),                 # ลืม m²
    ("0033-loop.html", "-3", "3", "wrong"),
    ("0033-loop.html", "1/8", "1/4", "wrong"),                 # ลืมยกกำลังสอง m
    ("0033-loop.html", "-1", "1", "wrong"),
    ("0033-loop.html", "1/8", "1/32", "wrong"),                # แทน m = 4 แทน m² = 4 (ผลจริงของแบ)
    ("0033-loop.html", "5", "25", "wrong"),                    # ใช้ a² แทน a

    # ── บทที่ 23 · ผลจริง 2/6 ──────────────────────────────────────────
    ("0034-tong-read.html", "7", "13", "wrong"),             # บวกช่องอวกาศแบบ Euclid (ผลจริงของแบ)
    ("0034-tong-read.html", "3", "1", "wrong"),              # ใส่เครื่องหมายก่อนยกกำลัง (ผลจริงของแบ)
    ("0034-tong-read.html", "1/4", "4", "wrong"),            # ตอบ m แทน 1/m (ผลจริงของแบ)
    ("0034-tong-read.html", "5", "1/25", "wrong"),           # (ผลจริงของแบ)
    ("0034-tong-read.html", "-9", "9", "wrong"),             # เครื่องหมายหาย (ผลจริงของแบ)
    ("0034-tong-read.html", "-29", "-4", "wrong"),           # ตอบแค่ (p0)² (ผลจริงของแบ)
    ("0034-tong-read.html", "10", "7", "wrong"),             # (ผลจริงของแบ)
    ("0034-tong-read.html", "2", "4", "wrong"),              # (ผลจริงของแบ)
    ("0034-tong-read.html", "6", "3", "wrong"),              # (ผลจริงของแบ)
    ("0034-tong-read.html", "-4", "4", "wrong"),             # ลืม i² = -1
    ("0034-tong-read.html", "5", "25", "wrong"),             # ลืมถอดราก (ผลจริงรอบสอง)

    # ── บทที่ 24 · Wick — ความพลาดที่เดาได้ ────────────────────────────
    ("0035-wick.html", "3", "2", "wrong"),                   # นับสตริงที่รอดแทนผลรวมตัวคูณ
    ("0035-wick.html", "15", "120", "wrong"),                # 5! แทน 5!!
    ("0035-wick.html", "15", "48", "wrong"),                 # 6!! แทน 5!!
    ("0035-wick.html", "3/16", "3/4", "wrong"),              # ลืมยกกำลังจำนวนคู่
    ("0035-wick.html", "3/16", "1/16", "wrong"),             # ลืมจำนวนวิธีจับคู่
    ("0035-wick.html", "1/4", "1/2", "wrong"),               # ใช้ 1/ω แทน 1/(2ω)
    ("0035-wick.html", "13", "6", "wrong"),                  # เอาแค่การจับคู่แรก
    ("0035-wick.html", "3/16", "0.1875", "right"),
    ("0035-wick.html", "0", "3", "wrong"),                   # นับคู่ที่หยิบได้แทนวิธีจับคู่ (ผลจริงของแบ)
    ("0035-wick.html", "3", "2", "wrong"),                   # ใช้ D สองตัวแบบสี่จุด (ผลจริงของแบ)

    # ── ชุดฝึก Wick ─────────────────────────────────────────────────
    ("0036-wick-drill.html", "6", "18", "wrong"),            # คูณ 3 ทั้งที่ค่าไม่เท่ากัน
    ("0036-wick-drill.html", "6", "7", "wrong"),             # ลืมว่ามีคู่ศูนย์ (3·1 แทน 3·0)
    ("0036-wick-drill.html", "1/8", "3/8", "wrong"),         # นับสามวิธีทั้งที่สองวิธีเป็นศูนย์
    ("0036-wick-drill.html", "15/8", "15/2", "wrong"),       # ลืมยกกำลังจำนวนคู่
    ("0036-wick-drill.html", "1/4", "1/16", "wrong"),        # ลืมถอดราก
    ("0036-wick-drill.html", "1/8", "2/16", "right"),
    ("0036-wick-drill.html", "3/16", "3/4", "wrong"),        # ใช้ค่าคู่เดียวแทนค่าของวิธี (ผลจริงของแบ)
    ("0036-wick-drill.html", "1/16", "9/64", "wrong"),       # (ผลจริงของแบ)

    # ── บทที่ 25 · จุดยอด (ฉบับเขียนใหม่ · ผลจริงรอบแรก 2/6) ───────────────
    ("0037-vertex.html", "6", "4", "wrong"),                 # นับจุดยอดเป็นจุดเดียว (ผลจริงของแบ: ตอบ 4)
    ("0037-vertex.html", "15", "24", "wrong"),               # (ผลจริงของแบ)
    ("0037-vertex.html", "4", "3", "wrong"),                 # (ผลจริงของแบ)
    ("0037-vertex.html", "12", "24", "wrong"),               # นับขาครบ 4! ลืมว่าเหลือสองขาจับกันเอง
    ("0037-vertex.html", "1/2", "2", "wrong"),               # ตอบ S แทน 1/S
    ("0037-vertex.html", "1/8", "8", "wrong"),
    ("0037-vertex.html", "A", "B", "wrong"),
    ("0037-vertex.html", "A", "รูป A", "right"),
]


def run_hand(bad):
    for fname, key, typed, want in HAND:
        f = ROOT / "lessons" / fname
        src = f.read_text(encoding="utf-8")
        hit = None
        for tag in re.findall(r"<(?:div|li)[^>]*data-answer=[^>]*>", src):
            ks = keys_of(tag)
            if ks and ks[0] == key:
                hit = ks
                break
        if hit is None:
            bad.append(f"{fname}: เคสมือชี้คีย์ {key!r} ซึ่งไม่มีในไฟล์แล้ว")
            continue
        got = judge(hit, typed)
        if got != want:
            bad.append(f"{fname}: คีย์ {key!r} + {typed!r} ได้ {got!r} (ควร {want!r})")


def keys_of(tag: str):
    a = re.search(r'data-answer="([^"]*)"', tag)
    if not a:
        return None
    ks = [html.unescape(a.group(1))]
    alt = re.search(r'data-alt="([^"]*)"', tag)
    if alt:
        ks += [x for x in html.unescape(alt.group(1)).split("|") if x]
    return ks


def main():
    files = sorted((ROOT / "lessons").glob("*.html"))
    bad, n_keys, n_cases = [], 0, 0

    for f in files:
        src = f.read_text(encoding="utf-8")
        # ทุก element ที่มี data-answer (ทั้ง .quiz แบบพิมพ์เอง และ <li> ของขั้น)
        for tag in re.findall(r"<(?:div|li)[^>]*data-answer=[^>]*>", src):
            if "data-answer" not in tag:
                continue
            ks = keys_of(tag)
            # ปรนัยใช้ data-answer เป็นดัชนีตัวเลือก ไม่ได้ผ่าน judge()
            if "data-open" not in tag and "<li" not in tag and "data-steps" not in src[: src.index(tag)] :
                pass
            if re.match(r"^<div", tag) and "data-open" not in tag:
                continue                          # ปรนัย — ข้าม
            n_keys += 1
            for t in accept_forms(ks):
                n_cases += 1
                if judge(ks, t) != "right":
                    bad.append(f"{f.name}: คีย์ {ks[0]!r} ไม่รับ {t!r} (ควรถูก)")
            for t in reject_forms(ks):
                n_cases += 1
                if judge(ks, t) == "right":
                    bad.append(f"{f.name}: คีย์ {ks[0]!r} ดันรับ {t!r} (ควรผิด)")

    run_hand(bad)

    if bad:
        print("❌ ตัวตรวจคำตอบมีปัญหา")
        for b in bad:
            print("   " + b)
        sys.exit(1)
    print(f"✅ ผ่าน — {n_keys} คีย์ · {n_cases} เคส ({len(files)} ไฟล์)")


if __name__ == "__main__":
    main()
