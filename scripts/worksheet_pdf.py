"""ทำใบงาน PDF จากบทเรียน — โจทย์ครบทุกขั้น เว้นที่ว่างให้ทดใต้แต่ละขั้น ไม่มีเฉลย

ใช้: python3 scripts/worksheet_pdf.py lessons/t0005-drill-b.html [--space 5.5]
  → เขียน build/worksheet-<ชื่อบท>.pdf (build/ ไม่เข้า git)

อ่านจากฉบับ build/ (สมการเป็น MathML แล้ว ไม่ต้องพึ่ง CDN) · ต้อง build ก่อน
แบขอเมื่อ 2026-11-30: "คำถามมันต้องลงมือทด ช่วยทำเป็น pdf พร้อมเว้นที่ให้ทด แล้วค่อยไปตอบใน html"
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
MM = 96 / 25.4                       # px ต่อมิลลิเมตร (CSS 96 dpi)
PAGE_H = (297 - 14 - 16) * MM - 8    # ความสูงพื้นที่พิมพ์ของ A4 เผื่อขอบ 8 px
MIN_CM = 2.2                         # ช่องทดเล็กสุดที่ยังเขียนได้


def chromium(p):
    # คลาวด์มี Chromium ที่ /opt/pw-browsers · เครื่องแบใช้ Chrome/Edge ที่ติดตั้งอยู่
    for exe in ("/opt/pw-browsers/chromium", None):
        try:
            return p.chromium.launch(executable_path=exe) if exe else p.chromium.launch(channel="chrome")
        except Exception:
            continue
    return p.chromium.launch(channel="msedge")


CSS = """
@page { size: A4; margin: 14mm 14mm 16mm 14mm; }
html, body { background: #fff !important; color: #000 !important; }
body { max-width: none !important; font-size: 11pt; }
#score, .ask, .score-btns, .ans, .fb, script, .meta a, nav { display: none !important; }
.quiz { break-inside: avoid !important; break-before: page; border: 1px solid #999 !important; padding: 8px 12px !important;
        margin: 10px 0 !important; background: #fff !important; }
.quiz > h3 { break-after: avoid; }
.steps > li { display: block !important; break-inside: avoid; }
.steps > li::before { background: #fff !important; color: #000 !important; border: 1px solid #000; }
.work { height: SPACEcm; box-sizing: border-box; border: 1px dashed #aaa; border-radius: 4px; margin: 4px 0 10px 0;
        background-image: repeating-linear-gradient(#fff 0 0.9cm, #e6e6e6 0.9cm calc(0.9cm + 1px)); }
.work::after { content: "คำตอบ: ____________"; float: right; margin: 4px 8px; font-size: 10pt; color: #555; }
"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    space = 5.5
    if "--space" in sys.argv:
        space = float(sys.argv[sys.argv.index("--space") + 1])
    if not args:
        print(__doc__)
        sys.exit(1)
    src = pathlib.Path(args[0])
    built = ROOT / "build" / src.name
    if not built.exists():
        sys.exit(f"ไม่เจอ {built} — รัน python3 scripts/build_standalone.py --all ก่อน")
    out = ROOT / "build" / f"worksheet-{src.stem}.pdf"
    with sync_playwright() as p:
        b = chromium(p)
        # กว้างเท่าพื้นที่พิมพ์ของ A4 (210 − 28 มม.) ⇒ วัดความสูงได้ตรงกับตอนพิมพ์
        pg = b.new_page(viewport={"width": round(182 * MM), "height": 1200})
        pg.emulate_media(media="print", color_scheme="light")
        pg.goto(built.as_uri())
        pg.wait_for_timeout(400)
        pg.add_style_tag(content=CSS.replace("SPACE", str(space)))
        n = pg.evaluate("""() => {
            // ข้อปรนัย (มี .choices) ไม่ต้องทด · ข้อพิมพ์คำตอบ: วางช่องทดหลังหัวขั้น
            document.querySelectorAll('.quiz[data-warmup]').forEach(q => q.remove());
            // ตัดทุกอย่างหลังข้อสุดท้าย (อ่านต่อ · ที่มา) และหัวข้อ "ลองเอง" ที่จะค้างท้ายหน้าแรก
            const qs = document.querySelectorAll('.quiz'); let n = qs[qs.length - 1].nextElementSibling;
            while (n) { const nx = n.nextElementSibling; n.remove(); n = nx; }
            document.querySelectorAll('h2').forEach(h => { if (/ลองเอง/.test(h.textContent)) h.remove(); });
            let k = 0;
            document.querySelectorAll('.steps > li').forEach(li => {
                const ans = li.querySelector('.ans');
                const box = document.createElement('div'); box.className = 'work';
                (ans || li.lastElementChild).before(box); k++;
            });
            document.querySelectorAll('.quiz:not([data-steps])').forEach(q => {
                if (q.querySelector('.choices')) return;
                const box = document.createElement('div'); box.className = 'work';
                q.appendChild(box); k++;
            });
            return k;
        }""")
        # ── หนึ่งข้อต่อหนึ่งหน้า ไม่ขาดตอน (แบขอ 2026-11-30) ──
        # ข้อที่มีหลายขั้นจะยาวเกินหน้า ⇒ ย่อช่องทดของข้อนั้นให้พอดีหน้า (ไม่ต่ำกว่า MIN_CM)
        squeezed = pg.evaluate("""([pageH, mm, minCm]) => {
            const out = [];
            document.querySelectorAll('.quiz').forEach((q, i) => {
                const boxes = [...q.querySelectorAll('.work')];
                if (!boxes.length) return;
                const h = q.getBoundingClientRect().height;
                if (h <= pageH) return;
                const each = boxes[0].getBoundingClientRect().height;
                const fixed = h - each * boxes.length;
                const fit = Math.max(minCm * 10 * mm, (pageH - fixed) / boxes.length - 2);
                boxes.forEach(b => b.style.height = fit + 'px');
                // ช่องทดเล็กสุดแล้วยังล้น ⇒ ลดขนาดตัวอักษรของข้อนั้นทีละนิดจนพอดีหน้า
                let fs = 11;
                while (q.getBoundingClientRect().height > pageH && fs > 8) { fs -= 0.5; q.style.fontSize = fs + 'pt'; }
                out.push([i + 1, Math.round(fit / mm) / 10, fs]);
            });
            return out;
        }""", [PAGE_H, MM, MIN_CM])
        for qi, cm, fs in squeezed:
            print(f"   ข้อที่ {qi}: ช่องทด {cm} ซม." + (f" · ตัวอักษร {fs}pt" if fs < 11 else "") + " ให้พอดีหน้าเดียว")
        left = pg.evaluate("() => [...document.querySelectorAll('.quiz')].filter(q => q.getBoundingClientRect().height > %f).length" % PAGE_H)
        if left:
            print(f"   ⚠️ ยังมี {left} ข้อที่ยาวเกินหน้าเดียว")
        pg.pdf(path=str(out), format="A4", print_background=True,
               margin={"top": "14mm", "bottom": "16mm", "left": "14mm", "right": "14mm"})
        b.close()
    print(f"เขียน {out.relative_to(ROOT)} · ช่องทด {n} ช่อง")


if __name__ == "__main__":
    main()
