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
.quiz { break-inside: auto !important; border: 1px solid #999 !important; padding: 8px 12px !important;
        margin: 10px 0 !important; background: #fff !important; }
.quiz > h3 { break-after: avoid; }
.steps > li { display: block !important; break-inside: avoid; }
.steps > li::before { background: #fff !important; color: #000 !important; border: 1px solid #000; }
.work { height: SPACEcm; border: 1px dashed #aaa; border-radius: 4px; margin: 4px 0 10px 0;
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
        pg = b.new_page()
        pg.emulate_media(color_scheme="light")
        pg.goto(built.as_uri())
        pg.wait_for_timeout(400)
        pg.add_style_tag(content=CSS.replace("SPACE", str(space)))
        n = pg.evaluate("""() => {
            // ข้อปรนัย (มี .choices) ไม่ต้องทด · ข้อพิมพ์คำตอบ: วางช่องทดหลังหัวขั้น
            document.querySelectorAll('.quiz[data-warmup]').forEach(q => q.remove());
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
        pg.pdf(path=str(out), format="A4", print_background=True,
               margin={"top": "14mm", "bottom": "16mm", "left": "14mm", "right": "14mm"})
        b.close()
    print(f"เขียน {out.relative_to(ROOT)} · ช่องทด {n} ช่อง")


if __name__ == "__main__":
    main()
