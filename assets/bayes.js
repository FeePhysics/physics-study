/* bayes.js — ของเล่น Bayes แบบกล่องสองใบ (JavaScript ล้วน ไม่มี library)
   ใช้ซ้ำได้ทุกบทในเส้น thesis · แค่วาง markup ไม่ต้องเขียน JS เพิ่ม

   ── เกมกล่องลับ ─────────────────────────────────────────
     <div class="bayes-game" data-ra="0.3" data-rb="0.7" data-pb="0.5"></div>
     ra / rb = สัดส่วนลูกแดงในกล่อง A / B · pb = สัดส่วนกล่อง B ในถุง (คอมพิวเตอร์สุ่มหยิบกล่องจากถุง 1 ใบ)

   ── ตาราง 100 รอบ ──────────────────────────────────────
     <div class="bayes-grid" data-ra="0.3" data-rb="0.7" data-pb="0.5"></div>
     มีแถบเลื่อนปรับทั้งสามค่า (ทีละ 0.1 ⇒ ทุกจำนวนรอบเป็นจำนวนเต็มพอดี ไม่ต้องปัด)

   ── ระฆัง Gaussian / Alice กับ Bob / ยืดแกน ── ดู comment ที่ bell() · duel() · stretch() · mountain() · fit() · samples() · occam() · coin() ข้างล่าง

   ⚠️ build_standalone.py ฝังไฟล์นี้ลงฉบับ build/ ให้เอง (ทุกสคริปต์ที่ชี้ไป ../assets/*.js) */
(function () {
  "use strict";
  const pct = x => Math.round(x * 100) + "%";
  const el = (tag, cls, txt) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  };
  const num = (root, k, d) => {
    const v = parseFloat(root.dataset[k]);
    return isNaN(v) ? d : v;
  };

  /* ---------- เกมกล่องลับ ---------- */
  function game(root) {
    const ra = num(root, "ra", 0.3), rb = num(root, "rb", 0.7), pb = num(root, "pb", 0.5);
    let secret, drawn, pB, wins = 0, plays = 0, totalDraws = 0, over;

    const boxes = el("div", "bg-boxes");
    [["A", ra], ["B", rb]].forEach(([n, r]) => {
      const b = el("div", "bg-box bg-box-" + n);
      b.append(el("strong", null, "กล่อง " + n));
      const dots = el("div", "bg-dots");
      for (let i = 0; i < 10; i++) dots.append(el("span", i < Math.round(r * 10) ? "ball red" : "ball white"));
      b.append(dots, el("small", null, "แดง " + Math.round(r * 10) + " ใน 10"));
      boxes.append(b);
    });
    const prompt = el("p", "bg-prompt");
    const row = el("div", "bg-drawn");
    const meterWrap = el("div", "bg-meter-wrap");
    const meter = el("div", "bg-meter");
    const mA = el("div", "bg-mA"), mB = el("div", "bg-mB");
    meter.append(mA, mB);
    const toggle = el("label", "bg-toggle");
    const cb = el("input"); cb.type = "checkbox";
    toggle.append(cb, document.createTextNode(" เปิดเครื่องวัดความเชื่อ (Bayes คำนวณให้หลังหยิบแต่ละลูก)"));
    meterWrap.append(toggle, meter);
    const btns = el("div", "bg-btns");
    const bDraw = el("button", "bg-draw", "🎲 หยิบลูก (ใส่คืนทุกครั้ง)");
    const gA = el("button", null, "ทายว่า A"), gB = el("button", null, "ทายว่า B");
    const bNew = el("button", "bg-new", "↻ เกมใหม่");
    [bDraw, gA, gB, bNew].forEach(b => b.type = "button");
    btns.append(bDraw, gA, gB, bNew);
    const result = el("p", "bg-result");
    const score = el("p", "bg-score");
    root.append(boxes, prompt, row, btns, meterWrap, result, score);

    function paint() {
      mA.style.width = pct(1 - pB); mB.style.width = pct(pB);
      mA.textContent = "A " + pct(1 - pB); mB.textContent = "B " + pct(pB);
      meter.hidden = !cb.checked;
    }
    function reset() {
      secret = Math.random() < pb ? "B" : "A";
      drawn = 0; pB = pb; over = false;
      row.textContent = ""; result.textContent = "";
      prompt.textContent = "คอมพิวเตอร์สุ่มหยิบกล่องจากถุงไว้แล้ว 1 ใบ แต่ไม่บอกว่าใบไหน · หยิบลูกดูก่อน แล้วค่อยทาย";
      bDraw.disabled = gA.disabled = gB.disabled = false;
      boxes.classList.remove("reveal-A", "reveal-B");
      paint();
    }
    bDraw.onclick = () => {
      if (over) return;
      const r = secret === "A" ? ra : rb;
      const red = Math.random() < r;
      drawn++;
      row.append(el("span", red ? "ball red" : "ball white"));
      // Bayes หนึ่งขั้น: posterior ของลูกก่อน = prior ของลูกนี้
      const lB = red ? rb : 1 - rb, lA = red ? ra : 1 - ra;
      pB = lB * pB / (lB * pB + lA * (1 - pB));
      prompt.textContent = "หยิบไปแล้ว " + drawn + " ลูก · พร้อมทายหรือยัง";
      paint();
    };
    function guess(g) {
      if (over) return;
      over = true; plays++; totalDraws += drawn;
      const ok = g === secret;
      if (ok) wins++;
      boxes.classList.add("reveal-" + secret);
      result.textContent = (ok ? "✅ ถูก" : "❌ ผิด") + " — กล่องลับคือ " + secret +
        " · ตอนทาย Bayes ให้ B " + pct(pB) + " (หยิบ " + drawn + " ลูก)";
      score.textContent = "ทายถูก " + wins + " จาก " + plays + " เกม · หยิบเฉลี่ย " +
        (totalDraws / plays).toFixed(1) + " ลูกต่อเกม";
      bDraw.disabled = gA.disabled = gB.disabled = true;
    }
    gA.onclick = () => guess("A");
    gB.onclick = () => guess("B");
    bNew.onclick = reset;
    cb.onchange = paint;
    reset();
  }

  /* ---------- ตาราง 100 รอบ ---------- */
  function grid(root) {
    const st = { pb: num(root, "pb", 0.5), ra: num(root, "ra", 0.3), rb: num(root, "rb", 0.7), seen: false };
    const ctrls = el("div", "bgr-ctrls");
    const mk = (key, label) => {
      const w = el("label", "bgr-slider");
      const s = el("input"); s.type = "range"; s.min = 0; s.max = 10; s.step = 1;
      s.value = Math.round(st[key] * 10);
      const out = el("output");
      s.oninput = () => { st[key] = s.value / 10; draw(); };
      w.append(el("span", null, label), s, out);
      ctrls.append(w);
      return out;
    };
    const oPB = mk("pb", "กล่อง B ในถุง"), oRA = mk("ra", "ลูกแดงในกล่อง A"), oRB = mk("rb", "ลูกแดงในกล่อง B");
    const bSeen = el("button", "bgr-seen"); bSeen.type = "button";
    bSeen.onclick = () => { st.seen = !st.seen; draw(); };
    const field = el("div", "bgr-field");
    const out = el("div", "bgr-out");
    root.append(ctrls, bSeen, field, out);

    function draw() {
      // ทีละ 0.1 ⇒ nB เป็นพหุคูณของ 10 ⇒ nB·rb เป็นจำนวนเต็มพอดี
      const nB = Math.round(st.pb * 100), nA = 100 - nB;
      const redA = Math.round(nA * st.ra), redB = Math.round(nB * st.rb), red = redA + redB;
      // แสดงเป็น "กี่ใบ/กี่ลูก จาก 10" — นับได้ด้วยตา ไม่ต้องแปลทศนิยม
      oPB.textContent = Math.round(st.pb * 10) + " / 10"; oRA.textContent = Math.round(st.ra * 10) + " / 10";
      oRB.textContent = Math.round(st.rb * 10) + " / 10";
      bSeen.textContent = st.seen ? "↺ ดูทั้ง 100 รอบอีกครั้ง" : "👁 สมมติว่าหยิบได้แดง — ตัดรอบที่ไม่แดงทิ้ง";
      field.textContent = "";
      [["A", nA, redA], ["B", nB, redB]].forEach(([n, tot, r]) => {
        const g = el("div", "bgr-group bgr-" + n);
        g.append(el("div", "bgr-label", "กล่อง " + n + " · " + tot + " รอบ"));
        const dots = el("div", "bgr-dots");
        for (let i = 0; i < tot; i++) {
          const isRed = i < r;
          dots.append(el("span", "ball " + (isRed ? "red" : "white") + (st.seen && !isRed ? " gone" : "")));
        }
        g.append(dots);
        if (tot) field.append(g);
      });
      out.textContent = "";
      const line = t => out.append(el("p", null, t));
      line("แดงจากกล่อง A: " + nA + " × " + st.ra.toFixed(1) + " = " + redA + " รอบ");
      line("แดงจากกล่อง B: " + nB + " × " + st.rb.toFixed(1) + " = " + redB + " รอบ");
      line("แดงทั้งหมด: " + redA + " + " + redB + " = " + red + " รอบ");
      const p = el("p", "bgr-answer");
      p.textContent = red
        ? "ในรอบที่ได้แดง เป็นกล่อง B " + redB + " / " + red + " = " + (redB / red).toFixed(3).replace(/\.?0+$/, "")
        : "ไม่มีรอบไหนได้แดงเลย — หยิบได้แดงเป็นไปไม่ได้";
      out.append(p);
    }
    draw();
  }

  /* ---------- ระฆัง Gaussian: prior × likelihood → posterior ----------
     <div class="bayes-bell" data-mu="0" data-sw="3" data-m="10" data-s="1" data-n="1" data-hide="n"></div>
     mu/sw = จุดกลาง/ความกว้างของ prior (Σ) · m/s = ค่าที่วัดได้/ความคลาดของเครื่อง (σ)
     n = จำนวนครั้งที่วัด (m คือค่าเฉลี่ย) · data-hide = ชื่อแถบที่ซ่อน คั่นด้วยช่องว่าง */
  const COL = { prior: "#3b6fb6", like: "#d62728", post: "#2ca02c", bob: "#c8692a" };
  const gauss = (x, c, w) => Math.exp(-(x - c) * (x - c) / (2 * w * w)) / (w * Math.sqrt(2 * Math.PI));
  // สูตร (3)(4): precision บวกกัน · ค่ากลางถ่วงด้วย precision
  const update = (mu, S, m, s, n) => {
    const P = 1 / (S * S), D = n / (s * s), T = P + D;
    return { P, D, T, c: (mu * P + m * D) / T, w: Math.sqrt(1 / T) };
  };
  function canvasFor(root, h) {
    const cv = el("canvas", "bb-canvas");
    const ctx = cv.getContext("2d");
    const size = () => {
      const W = Math.max(260, root.clientWidth - 32), r = window.devicePixelRatio || 1;
      cv.width = W * r; cv.height = h * r; cv.style.width = W + "px"; cv.style.height = h + "px";
      ctx.setTransform(r, 0, 0, r, 0, 0);
      return W;
    };
    return { cv, ctx, size };
  }
  function axes(ctx, W, H, x0, x1) {
    const ink = getComputedStyle(document.body).color || "#555";
    ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(0, H - 18); ctx.lineTo(W, H - 18); ctx.stroke();
    ctx.font = "12px sans-serif"; ctx.textAlign = "center";
    const step = (x1 - x0) > 30 ? 10 : 5;
    for (let t = Math.ceil(x0 / step) * step; t <= x1; t += step) {
      const X = (t - x0) / (x1 - x0) * W;
      ctx.fillText(String(t), X, H - 3);
      ctx.beginPath(); ctx.moveTo(X, H - 18); ctx.lineTo(X, H - 14); ctx.stroke();
    }
    ctx.textAlign = "right"; ctx.fillText("θ", W - 2, H - 22);
    ctx.globalAlpha = 1;
  }
  function curve(ctx, W, H, x0, x1, f, ymax, col, dash, fill) {
    ctx.beginPath();
    for (let i = 0; i <= 400; i++) {
      const x = x0 + (x1 - x0) * i / 400, X = W * i / 400, Y = (H - 18) - f(x) / ymax * (H - 30);
      i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y);
    }
    ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.setLineDash(dash ? [7, 5] : []); ctx.stroke(); ctx.setLineDash([]);
    if (fill) {
      ctx.lineTo(W, H - 18); ctx.lineTo(0, H - 18); ctx.closePath();
      ctx.globalAlpha = .15; ctx.fillStyle = col; ctx.fill(); ctx.globalAlpha = 1;
    }
  }

  function bell(root) {
    const st = { mu: num(root, "mu", 0), sw: num(root, "sw", 3), m: num(root, "m", 10), s: num(root, "s", 1),
                 n: num(root, "n", 1), boxes: false };
    const hide = (root.dataset.hide || "").split(/\s+/);
    const x0 = num(root, "xmin", -6), x1 = num(root, "xmax", 16);
    const ctrls = el("div", "bgr-ctrls");
    const mk = (key, label, lo, hi, step) => {
      const w = el("label", "bgr-slider");
      const s = el("input"); s.type = "range"; s.min = lo; s.max = hi; s.step = step; s.value = st[key];
      const out = el("output");
      s.oninput = () => { st[key] = parseFloat(s.value); draw(); };
      w.append(el("span", null, label), s, out);
      if (!hide.includes(key)) ctrls.append(w);
      return out;
    };
    const o = {
      mu: mk("mu", "prior: เชื่อว่าราว ๆ", -5, 15, 0.5), sw: mk("sw", "prior: คลาดได้ ±", 0.5, 6, 0.5),
      m: mk("m", "วัดได้", -5, 15, 0.5), s: mk("s", "เครื่องคลาดได้ ±", 0.5, 6, 0.5),
      n: mk("n", "วัดกี่ครั้ง", 1, 100, 1)
    };
    const tg = el("label", "bg-toggle"); const cb = el("input"); cb.type = "checkbox";
    tg.append(cb, document.createTextNode(" แสดงเป็นกล่อง (θ = จำนวนเต็ม แต่ละค่าคือกล่องหนึ่งใบแบบ T0)"));
    cb.onchange = () => { st.boxes = cb.checked; draw(); };
    const legend = el("p", "bb-legend");
    [["prior", COL.prior, false], ["likelihood", COL.like, true], ["posterior", COL.post, false]].forEach(([t, c, d]) => {
      const k = el("span", "bb-key"); k.style.borderTop = `3px ${d ? "dashed" : "solid"} ${c}`; legend.append(k, document.createTextNode(" " + t + "  "));
    });
    const { cv, ctx, size } = canvasFor(root, 220);
    const out = el("div", "bgr-out");
    root.append(ctrls, tg, legend, cv, out);

    function draw() {
      const W = size(), H = 220;
      ctx.clearRect(0, 0, W, H);
      for (const k in o) o[k].textContent = String(st[k]);
      const r = update(st.mu, st.sw, st.m, st.s, st.n);
      const sd = st.s / Math.sqrt(st.n);                       // ข้อมูล n ตัว = วัดครั้งเดียวที่แม่นขึ้น √n เท่า
      const fP = x => gauss(x, st.mu, st.sw), fL = x => gauss(x, st.m, sd), fQ = x => gauss(x, r.c, r.w);
      const ymax = Math.max(fP(st.mu), fL(st.m), fQ(r.c)) * 1.08;
      axes(ctx, W, H, x0, x1);
      if (st.boxes) {
        // T0 ทุกขั้น: กล่องละ prior × likelihood แล้วหารด้วยผลรวม ⇒ แท่งต้องทับเส้นเขียวพอดี
        const xs = []; for (let t = Math.ceil(x0); t <= x1; t++) xs.push(t);
        const prod = xs.map(t => fP(t) * fL(t)), Z = prod.reduce((a, b) => a + b, 0);
        const bw = W / (x1 - x0) * 0.6;
        ctx.fillStyle = COL.post; ctx.globalAlpha = .45;
        xs.forEach((t, i) => {
          const hh = Z ? prod[i] / Z / ymax * (H - 30) : 0, X = (t - x0) / (x1 - x0) * W;
          ctx.fillRect(X - bw / 2, (H - 18) - hh, bw, hh);
        });
        ctx.globalAlpha = 1;
      }
      curve(ctx, W, H, x0, x1, fP, ymax, COL.prior, false, false);
      curve(ctx, W, H, x0, x1, fL, ymax, COL.like, true, false);
      curve(ctx, W, H, x0, x1, fQ, ymax, COL.post, false, true);
      out.textContent = "";
      const line = (t, cls) => out.append(el("p", cls || null, t));
      const f = x => (Math.round(x * 100) / 100).toString();
      line("precision ของ prior = 1/" + f(st.sw * st.sw) + " = " + f(r.P));
      line("precision ของข้อมูล = " + st.n + "/" + f(st.s * st.s) + " = " + f(r.D));
      line("precision ของ posterior = " + f(r.P) + " + " + f(r.D) + " = " + f(r.T) + "  ⇒ คลาดได้ ±" + f(r.w));
      line("posterior อยู่ราว ๆ " + f(r.c) + " ± " + f(r.w), "bgr-answer");
    }
    window.addEventListener("resize", draw);
    draw();
  }

  /* ---------- Alice กับ Bob: วัดเพิ่มทีละครั้ง ----------
     <div class="bayes-duel" data-truth="10"></div>
     Alice prior 0 ± 3 · Bob prior 20 ± 1 · เครื่องคลาด ±1 · ค่าจริงซ่อนอยู่ */
  function duel(root) {
    const truth = num(root, "truth", 10), s = 1, A = [0, 3], B = [20, 1], x0 = -6, x1 = 26;
    let data = [];
    const randn = () => { // Box–Muller
      let u = 0; while (!u) u = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * Math.random());
    };
    const btns = el("div", "bg-btns");
    const b1 = el("button", "bg-draw", "📏 วัดเพิ่ม 1 ครั้ง"), b10 = el("button", null, "+10 ครั้ง"),
          b0 = el("button", "bg-new", "↻ เริ่มใหม่");
    [b1, b10, b0].forEach(b => b.type = "button");
    btns.append(b1, b10, b0);
    const legend = el("p", "bb-legend");
    [["Alice (เริ่ม 0 ± 3)", COL.prior], ["Bob (เริ่ม 20 ± 1)", COL.bob]].forEach(([t, c]) => {
      const k = el("span", "bb-key"); k.style.borderTop = `3px solid ${c}`; legend.append(k, document.createTextNode(" " + t + "  "));
    });
    const { cv, ctx, size } = canvasFor(root, 200);
    const out = el("div", "bgr-out");
    root.append(btns, legend, cv, out);
    function draw() {
      const W = size(), H = 200, n = data.length;
      const mean = n ? data.reduce((a, b) => a + b, 0) / n : 0;
      const a = n ? update(A[0], A[1], mean, s, n) : { c: A[0], w: A[1] };
      const b = n ? update(B[0], B[1], mean, s, n) : { c: B[0], w: B[1] };
      const fa = x => gauss(x, a.c, a.w), fb = x => gauss(x, b.c, b.w);
      const ymax = Math.max(fa(a.c), fb(b.c)) * 1.08;
      ctx.clearRect(0, 0, W, H);
      axes(ctx, W, H, x0, x1);
      curve(ctx, W, H, x0, x1, fa, ymax, COL.prior, false, true);
      curve(ctx, W, H, x0, x1, fb, ymax, COL.bob, false, true);
      out.textContent = "";
      const f = x => (Math.round(x * 100) / 100).toString();
      out.append(el("p", null, "วัดไปแล้ว " + n + " ครั้ง" + (n ? " · ค่าเฉลี่ยของข้อมูล " + f(mean) : "")));
      out.append(el("p", null, "Alice: " + f(a.c) + " ± " + f(a.w) + " · Bob: " + f(b.c) + " ± " + f(b.w)));
      out.append(el("p", "bgr-answer", "สองคนห่างกัน " + f(Math.abs(a.c - b.c))));
    }
    const add = k => { for (let i = 0; i < k; i++) data.push(truth + s * randn()); draw(); };
    b1.onclick = () => add(1); b10.onclick = () => add(10); b0.onclick = () => { data = []; draw(); };
    window.addEventListener("resize", draw);
    draw();
  }

  /* ---------- ยืดแกน: สุ่มด้านยาว L แล้วดูพื้นที่ A = L² ----------
     <div class="bayes-stretch" data-n="2000"></div>
     ปุ่มเลือกว่าจะสุ่ม "แบนบน L" หรือ "แบนบน A" · จุดเดียวกันโผล่บนสองแกน มีเส้นเชื่อม
     histogram 8 ช่องบนแต่ละแกน ⇒ เห็นว่าแบนบนแกนหนึ่ง ไม่แบนบนอีกแกน */
  function stretch(root) {
    const N = num(root, "n", 2000), L0 = 1, L1 = 3, A0 = 1, A1 = 9, H = 260;
    let mode = "L", pts = [];
    const btns = el("div", "bg-btns");
    const bL = el("button", null, "สุ่มแบบแบนบนด้านยาว L"), bA = el("button", null, "สุ่มแบบแบนบนพื้นที่ A"),
          bR = el("button", "bg-new", "↻ สุ่มใหม่");
    [bL, bA, bR].forEach(b => b.type = "button");
    btns.append(bL, bA, bR);
    const { cv, ctx, size } = canvasFor(root, H);
    const out = el("div", "bgr-out");
    root.append(btns, cv, out);
    function roll() {
      pts = [];
      for (let i = 0; i < N; i++) {
        const L = mode === "L" ? L0 + (L1 - L0) * Math.random() : Math.sqrt(A0 + (A1 - A0) * Math.random());
        pts.push(L);
      }
      draw();
    }
    function hist(vals, lo, hi, k) {
      const h = new Array(k).fill(0);
      vals.forEach(v => { h[Math.min(k - 1, Math.floor((v - lo) / (hi - lo) * k))]++; });
      return h;
    }
    function draw() {
      const W = size(), pad = 16, w = W - 2 * pad;
      const ink = getComputedStyle(document.body).color || "#555";
      ctx.clearRect(0, 0, W, H);
      const yL = 95, yA = 185, bh = 70;
      const xL = L => pad + (L - L0) / (L1 - L0) * w, xA = A => pad + (A - A0) / (A1 - A0) * w;
      // histogram 8 ช่อง: L ขึ้นด้านบนแกน · A ลงด้านล่างแกน
      const hL = hist(pts, L0, L1, 8), hA = hist(pts.map(L => L * L), A0, A1, 8);
      const mx = Math.max(...hL, ...hA, 1);
      ctx.globalAlpha = .35;
      ctx.fillStyle = COL.prior;
      hL.forEach((c, i) => { const h = c / mx * bh; ctx.fillRect(pad + i * w / 8 + 1, yL - h, w / 8 - 2, h); });
      ctx.fillStyle = COL.bob;
      hA.forEach((c, i) => { const h = c / mx * bh; ctx.fillRect(pad + i * w / 8 + 1, yA, w / 8 - 2, h); });
      // เส้นเชื่อม: จุดเดียวกันบนสองแกน (วาดแค่ 60 เส้นแรกพอให้เห็นการยืด)
      ctx.globalAlpha = .25; ctx.strokeStyle = ink; ctx.lineWidth = 1;
      pts.slice(0, 60).forEach(L => { ctx.beginPath(); ctx.moveTo(xL(L), yL); ctx.lineTo(xA(L * L), yA); ctx.stroke(); });
      ctx.globalAlpha = 1;
      // แกน + ขีดเลข
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.font = "12px sans-serif"; ctx.textAlign = "center";
      [[yL, L0, L1, xL, "ด้านยาว L", [1, 1.5, 2, 2.5, 3]], [yA, A0, A1, xA, "พื้นที่ A = L²", [1, 3, 5, 7, 9]]].forEach(([y, lo, hi, X, name, ticks]) => {
        ctx.beginPath(); ctx.moveTo(pad, y); ctx.lineTo(W - pad, y); ctx.stroke();
        ticks.forEach(t => { ctx.beginPath(); ctx.moveTo(X(t), y - 3); ctx.lineTo(X(t), y + 3); ctx.stroke(); ctx.fillText(String(t), X(t), y === yL ? y + 15 : y - 6); });
        // ป้ายชื่อแกน: L อยู่มุมซ้ายบน · A อยู่ชิดขวาเหนือแกน (มุมซ้ายล่างทับแท่ง)
        if (y === yL) { ctx.textAlign = "left"; ctx.fillText(name, pad, 14); }
        else { ctx.textAlign = "right"; ctx.fillText(name, W - pad, y - 20); }
        ctx.textAlign = "center";
      });
      // เส้นแบ่ง L = 2 ⇔ A = 4
      ctx.strokeStyle = COL.like; ctx.setLineDash([5, 4]); ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(xL(2), yL - bh); ctx.lineTo(xL(2), yL); ctx.lineTo(xA(4), yA); ctx.lineTo(xA(4), yA + bh); ctx.stroke();
      ctx.setLineDash([]);
      const k = pts.filter(L => L < 2).length;
      out.textContent = "";
      out.append(el("p", null, "กำลังสุ่มแบบ: แบนบน" + (mode === "L" ? "ด้านยาว L" : "พื้นที่ A") + " · " + N + " จุด"));
      out.append(el("p", "bgr-answer", "ด้านยาวน้อยกว่า 2 (เส้นประแดง): " + k + " จาก " + N + " = " + Math.round(k / N * 100) + "%"));
      bL.classList.toggle("bg-draw", mode === "L"); bA.classList.toggle("bg-draw", mode === "A");
    }
    bL.onclick = () => { mode = "L"; roll(); };
    bA.onclick = () => { mode = "A"; roll(); };
    bR.onclick = roll;
    window.addEventListener("resize", draw);
    roll();
  }

  /* ---------- ภูเขาสองมิติ: แสงรวม T = s + b · ส่องเงาลงแกน s ----------
     <div class="bayes-mountain" data-t="10" data-st="1" data-mb="3" data-sb="2"></div>
     t ± st = แสงรวมที่วัดได้ (มีแถบเลื่อนทั้งสี่ค่า) · mb ± sb = ความรู้เรื่องพื้นหลัง b · prior บน s แบน
     บน = ภูเขา p(s, b) · ล่าง = เงา (marginal ของ s · เขียว) กับรอยตัดที่ b = mb (แดงประ = ถ้ารู้ b แน่นอน) */
  function mountain(root) {
    const st = { t: num(root, "t", 10), st: num(root, "st", 1), mb: num(root, "mb", 3), sb: num(root, "sb", 2) };
    const s0 = -4, s1 = 18, b0 = -6, b1 = 12, H = 360, top = 200;
    const ctrls = el("div", "bgr-ctrls");
    const mk = (key, label, lo, hi, step) => {
      const w = el("label", "bgr-slider");
      const sl = el("input"); sl.type = "range"; sl.min = lo; sl.max = hi; sl.step = step; sl.value = st[key];
      const out = el("output");
      sl.oninput = () => { st[key] = parseFloat(sl.value); draw(); };
      w.append(el("span", null, label), sl, out); ctrls.append(w);
      return out;
    };
    const o = { t: mk("t", "แสงรวมวัดได้", 6, 14, 0.5), st: mk("st", "แสงรวมคลาดได้ ±", 0.5, 4, 0.5),
                mb: mk("mb", "พื้นหลังราว ๆ", 0, 6, 0.5), sb: mk("sb", "พื้นหลังคลาดได้ ±", 0.25, 4, 0.25) };
    const legend = el("p", "bb-legend");
    [["เงาบนแกน s (marginal)", COL.post, false], ["ถ้ารู้พื้นหลังแน่นอน", COL.like, true]].forEach(([t, c, d]) => {
      const k = el("span", "bb-key"); k.style.borderTop = `3px ${d ? "dashed" : "solid"} ${c}`; legend.append(k, document.createTextNode(" " + t + "  "));
    });
    const { cv, ctx, size } = canvasFor(root, H);
    const out = el("div", "bgr-out");
    root.append(ctrls, cv, legend, out);
    function draw() {
      const W = size(), L = 40, w = W - L - 6;
      const ink = getComputedStyle(document.body).color || "#555";
      for (const k in o) o[k].textContent = String(st[k]);
      ctx.clearRect(0, 0, W, H);
      const X = s => L + (s - s0) / (s1 - s0) * w, Y = b => top - (b - b0) / (b1 - b0) * top;
      const joint = (s, b) => Math.exp(-((s + b - st.t) ** 2) / (2 * st.st ** 2) - ((b - st.mb) ** 2) / (2 * st.sb ** 2));
      // ภูเขา: ระบายช่องเล็ก ๆ ความเข้มตามความสูง
      const nx = 90, ny = 60, cw = w / nx, ch = top / ny;
      ctx.fillStyle = COL.prior;
      for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
        const sv = s0 + (i + .5) / nx * (s1 - s0), bv = b1 - (j + .5) / ny * (b1 - b0);
        const z = joint(sv, bv); if (z < .02) continue;
        ctx.globalAlpha = .85 * z; ctx.fillRect(L + i * cw, j * ch, cw + .5, ch + .5);
      }
      ctx.globalAlpha = 1;
      // แกน
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.lineWidth = 1; ctx.font = "12px sans-serif";
      ctx.globalAlpha = .6;
      ctx.beginPath(); ctx.moveTo(L, 0); ctx.lineTo(L, top); ctx.lineTo(W - 6, top); ctx.stroke();
      ctx.textAlign = "right";
      [0, 4, 8].forEach(v => ctx.fillText(String(v), L - 4, Y(v) + 4));
      ctx.save(); ctx.translate(11, top / 2); ctx.rotate(-Math.PI / 2); ctx.textAlign = "center"; ctx.fillText("พื้นหลัง b", 0, 0); ctx.restore();
      // แกนนอนของภาพบน = s ตัวเดียวกับภาพล่าง (เส้นจาง ๆ ลากลงไปให้เห็นว่าเป็นแกนเดียวกัน)
      ctx.textAlign = "center";
      [0, 5, 10, 15].forEach(v => ctx.fillText(String(v), X(v), top + 14));
      ctx.textAlign = "right"; ctx.fillText("กาแล็กซี s →", W - 6, top + 30);
      ctx.globalAlpha = .15; ctx.setLineDash([2, 4]);
      [0, 5, 10, 15].forEach(v => { ctx.beginPath(); ctx.moveTo(X(v), 0); ctx.lineTo(X(v), H - 22); ctx.stroke(); });
      ctx.setLineDash([]);
      ctx.globalAlpha = 1;
      // เส้น b = mb (ถ้ารู้พื้นหลังแน่นอน)
      ctx.strokeStyle = COL.like; ctx.setLineDash([5, 4]); ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(L, Y(st.mb)); ctx.lineTo(W - 6, Y(st.mb)); ctx.stroke(); ctx.setLineDash([]);
      // ด้านล่าง: เงา (marginal) กับรอยตัด · normalize ให้ยอดเท่ากับความสูงตามพื้นที่จริง
      const mW = Math.sqrt(st.st ** 2 + st.sb ** 2), c = st.t - st.mb;
      const g = (x, m, sd) => Math.exp(-((x - m) ** 2) / (2 * sd * sd)) / sd;
      const base = H - 22, hh = H - top - 62, ymax = 1 / st.st;
      [[x => g(x, c, mW), COL.post, false], [x => g(x, c, st.st), COL.like, true]].forEach(([f, col, dash]) => {
        ctx.beginPath();
        for (let i = 0; i <= 300; i++) { const x = s0 + (s1 - s0) * i / 300, yy = base - f(x) / ymax * hh; i ? ctx.lineTo(X(x), yy) : ctx.moveTo(X(x), yy); }
        ctx.strokeStyle = col; ctx.lineWidth = 3; ctx.setLineDash(dash ? [7, 5] : []); ctx.stroke(); ctx.setLineDash([]);
      });
      ctx.strokeStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(L, base); ctx.lineTo(W - 6, base); ctx.stroke();
      ctx.textAlign = "center"; ctx.fillStyle = ink;
      [0, 5, 10, 15].forEach(v => ctx.fillText(String(v), X(v), base + 15));
      ctx.textAlign = "right"; ctx.fillText("กาแล็กซี s", W - 6, base - 4);
      ctx.globalAlpha = 1;
      const f2 = x => (Math.round(x * 100) / 100).toString();
      out.textContent = "";
      out.append(el("p", null, "ถ้ารู้พื้นหลังแน่นอน: s ราว ๆ " + f2(c) + " ± " + f2(st.st)));
      out.append(el("p", "bgr-answer", "ไม่รู้พื้นหลังแน่นอน (marginalise): s ราว ๆ " + f2(c) + " ± " + f2(mW)));
    }
    window.addEventListener("resize", draw);
    draw();
  }

  /* ---------- ลากเส้นผ่านจุด · χ² (T4) ----------
     <div class="bayes-fit" data-x="10,20,30,40" data-y="700,1500,2100,3600" data-s="100,100,100,600"
          data-k="90" data-kmin="50" data-kmax="100"></div>
     ทฤษฎี: y = k·x (เส้นผ่านจุดกำเนิด) · ภาพบน = ข้อมูล ± σ กับเส้นทฤษฎี · ตาราง = ห่างกี่ σ ของแต่ละจุด
     ภาพล่าง = χ²(k) ทั้งเส้น + จุดของ k ปัจจุบัน + เส้น Δχ² = 1 และ 4 */
  function fit(root) {
    const list = k => (root.dataset[k] || "").split(",").map(Number);
    const xs = list("x"), ys = list("y"), ss = list("s");
    const kmin = num(root, "kmin", 50), kmax = num(root, "kmax", 100);
    let k = num(root, "k", (kmin + kmax) / 2);
    const chi2 = kk => xs.reduce((a, x, i) => a + ((ys[i] - kk * x) / ss[i]) ** 2, 0);
    // เส้นตรงผ่านจุดกำเนิด ⇒ χ² เป็นพาราโบลาใน k · จุดต่ำสุดหาได้ตรง ๆ
    const Sxy = xs.reduce((a, x, i) => a + x * ys[i] / ss[i] ** 2, 0);
    const Sxx = xs.reduce((a, x, i) => a + x * x / ss[i] ** 2, 0);
    const kbest = Sxy / Sxx, cmin = chi2(kbest);
    const xmax = Math.max(...xs) * 1.15;
    const ymax = Math.max(...ys.map((y, i) => y + ss[i]), kmax * Math.max(...xs)) * 1.05;

    const w = el("label", "bgr-slider");
    const sl = el("input"); sl.type = "range"; sl.min = kmin; sl.max = kmax; sl.step = 0.5; sl.value = k;
    const out = el("output");
    sl.oninput = () => { k = parseFloat(sl.value); draw(); };
    w.append(el("span", null, "ทฤษฎี: H₀ ="), sl, out);
    const ctrls = el("div", "bgr-ctrls"); ctrls.append(w);
    const top = canvasFor(root, 240), bot = canvasFor(root, 190);
    const tab = el("table", "bf-table");
    const res = el("div", "bgr-out");
    root.append(ctrls, top.cv, tab, bot.cv, res);
    const f1 = v => (Math.round(v * 10) / 10).toString();
    const f2 = v => (Math.round(v * 100) / 100).toString();

    function frame(ctx, W, H, L, B, x0, x1, y0, y1, xt, yt, xl, yl, ink) {
      const X = v => L + (v - x0) / (x1 - x0) * (W - L - 8), Y = v => H - B - (v - y0) / (y1 - y0) * (H - B - 8);
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1; ctx.font = "12px sans-serif";
      ctx.beginPath(); ctx.moveTo(L, 4); ctx.lineTo(L, H - B); ctx.lineTo(W - 4, H - B); ctx.stroke();
      ctx.textAlign = "center"; xt.forEach(t => ctx.fillText(String(t), X(t), H - B + 14));
      ctx.textAlign = "right"; yt.forEach(t => ctx.fillText(String(t), L - 4, Y(t) + 4));
      ctx.fillText(xl, W - 6, H - B - 6);
      ctx.textAlign = "left"; ctx.fillText(yl, L + 6, 14);
      ctx.globalAlpha = 1;
      return { X, Y };
    }
    function draw() {
      const ink = getComputedStyle(document.body).color || "#555";
      out.textContent = String(k);
      // ── ภาพบน: ข้อมูลกับเส้นทฤษฎี
      let W = top.size(), H = 240, c = top.ctx; c.clearRect(0, 0, W, H);
      const yt = []; for (let t = 0; t <= ymax; t += 1000) yt.push(t);
      const xt = []; for (let t = 0; t <= xmax; t += 10) xt.push(t);
      let { X, Y } = frame(c, W, H, 44, 20, 0, xmax, 0, ymax, xt, yt, "ระยะทาง d (Mpc)", "ความเร็ว v (km/s)", ink);
      c.strokeStyle = COL.prior; c.lineWidth = 2.5;
      c.beginPath(); c.moveTo(X(0), Y(0)); c.lineTo(X(xmax), Y(Math.min(k * xmax, ymax))); c.stroke();
      xs.forEach((x, i) => {
        c.strokeStyle = COL.like; c.setLineDash([3, 3]); c.lineWidth = 1.5;     // ระยะห่างจากเส้น
        c.beginPath(); c.moveTo(X(x) + 6, Y(ys[i])); c.lineTo(X(x) + 6, Y(Math.min(k * x, ymax))); c.stroke(); c.setLineDash([]);
        c.strokeStyle = ink; c.fillStyle = ink; c.lineWidth = 1.5;                 // จุดข้อมูล ± σ
        c.beginPath(); c.moveTo(X(x), Y(ys[i] - ss[i])); c.lineTo(X(x), Y(ys[i] + ss[i]));
        c.moveTo(X(x) - 5, Y(ys[i] - ss[i])); c.lineTo(X(x) + 5, Y(ys[i] - ss[i]));
        c.moveTo(X(x) - 5, Y(ys[i] + ss[i])); c.lineTo(X(x) + 5, Y(ys[i] + ss[i])); c.stroke();
        c.beginPath(); c.arc(X(x), Y(ys[i]), 4, 0, 2 * Math.PI); c.fill();
      });
      // ── ตาราง: ห่างกี่ σ ของแต่ละจุด
      tab.textContent = "";
      const hr = el("tr"); ["d", "v ± σ", "ทฤษฎี H₀·d", "ห่างกี่ σ", "(ห่าง)²"].forEach(t => hr.append(el("th", null, t)));
      tab.append(hr);
      xs.forEach((x, i) => {
        const p = (ys[i] - k * x) / ss[i], tr = el("tr");
        [x, ys[i] + " ± " + ss[i], f1(k * x), f2(p), f2(p * p)].forEach(t => tr.append(el("td", null, String(t))));
        tab.append(tr);
      });
      const tr = el("tr"); tr.append(el("td", null, "")); tr.append(el("td", null, "")); tr.append(el("td", null, ""));
      tr.append(el("th", null, "รวม = χ²")); tr.append(el("th", null, f2(chi2(k)))); tab.append(tr);
      // ── ภาพล่าง: χ²(H₀)
      W = bot.size(); H = 190; c = bot.ctx; c.clearRect(0, 0, W, H);
      const cmax = cmin + 16;   // ซูมให้เห็นเส้น Δχ² = 1 กับ 4 ชัด · χ² ที่สูงกว่านี้จุดแดงจะติดขอบบน
      const ct = []; const step = cmax > 30 ? 10 : 5; for (let t = 0; t <= cmax; t += step) ct.push(t);
      const kt = []; for (let t = Math.ceil(kmin / 10) * 10; t <= kmax; t += 10) kt.push(t);
      ({ X, Y } = frame(c, W, H, 44, 20, kmin, kmax, 0, cmax, kt, ct, "H₀", "χ²", ink));
      c.save(); c.beginPath(); c.rect(44, 0, W, H - 20); c.clip();
      c.strokeStyle = COL.post; c.lineWidth = 2.5; c.beginPath();
      for (let i = 0; i <= 200; i++) { const kk = kmin + (kmax - kmin) * i / 200; i ? c.lineTo(X(kk), Y(chi2(kk))) : c.moveTo(X(kk), Y(chi2(kk))); }
      c.stroke();
      [[1, "Δχ² = 1"], [4, "Δχ² = 4"]].forEach(([d, t]) => {
        c.strokeStyle = ink; c.globalAlpha = .55; c.setLineDash([5, 4]); c.lineWidth = 1;
        c.beginPath(); c.moveTo(44, Y(cmin + d)); c.lineTo(W - 4, Y(cmin + d)); c.stroke(); c.setLineDash([]);
        c.fillStyle = ink; c.textAlign = "left"; c.fillText(t, 50, Y(cmin + d) - 3); c.globalAlpha = 1;
      });
      c.restore();
      const cy = chi2(k);
      c.fillStyle = COL.like; c.beginPath(); c.arc(X(k), Y(Math.min(cy, cmax)), 5, 0, 2 * Math.PI); c.fill();
      res.textContent = "";
      res.append(el("p", null, "χ² ที่ H₀ = " + k + " คือ " + f2(cy) + " · ต่ำสุดที่เป็นไปได้คือ " + f2(cmin) + " ที่ H₀ = " + f1(kbest)));
      res.append(el("p", "bgr-answer", "Δχ² = χ² − χ²ต่ำสุด = " + f2(cy - cmin)));
    }
    window.addEventListener("resize", draw);
    draw();
  }

  /* ---------- กระสอบจุด · Monte Carlo (T5) ----------
     <div class="bayes-samples" data-t="10" data-st="1" data-mb="3" data-sb="2"></div>
     ภูเขาเดียวกับ .bayes-mountain (T3) แต่แทนที่จะวาดสูตร ให้สุ่มจุดจากมันจริง ๆ
     b ~ N(mb, sb) แล้ว s | b ~ N(t − b, st) ⇒ s ~ N(t − mb, √(st² + sb²)) (prior ของ s แบน)
     ภาพบน = จุด (s, b) · ภาพล่าง = histogram ของ s (นับโดยไม่สน b) + เส้นเงาจริง
     ตาราง = ค่าที่นับจากจุด เทียบค่าจริง · ปุ่มเลือกจำนวนจุด 10 / 100 / 1000 / 10000 */
  function samples(root) {
    const st = { t: num(root, "t", 10), st: num(root, "st", 1), mb: num(root, "mb", 3), sb: num(root, "sb", 2) };
    const s0 = -4, s1 = 18, b0 = -6, b1 = 12;
    const mTrue = st.t - st.mb, sdTrue = Math.sqrt(st.st ** 2 + st.sb ** 2);
    let pts = [];
    const randn = () => {            // Box–Muller
      let u = 0, v = 0; while (u === 0) u = Math.random(); while (v === 0) v = Math.random();
      return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
    };
    const draw1 = () => { const b = st.mb + st.sb * randn(); return [st.t - b + st.st * randn(), b]; };
    const btns = el("div", "bs-btns");
    [10, 100, 1000, 10000].forEach(M => {
      const bt = el("button", null, "สุ่ม " + M.toLocaleString() + " จุด"); bt.type = "button";
      bt.onclick = () => { pts = Array.from({ length: M }, draw1); render(); };
      btns.append(bt);
    });
    const top = canvasFor(root, 230), bot = canvasFor(root, 150);
    const tab = el("table", "bf-table");
    const note = el("p", "bgr-out");
    root.append(btns, top.cv, bot.cv, tab, note);
    function frame(ctx, W, H, L, B, x0, x1, y0, y1, xt, yt, xl, yl, ink) {
      const X = v => L + (v - x0) / (x1 - x0) * (W - L - 8), Y = v => H - B - (v - y0) / (y1 - y0) * (H - B - 8);
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1; ctx.font = "12px sans-serif";
      ctx.beginPath(); ctx.moveTo(L, 4); ctx.lineTo(L, H - B); ctx.lineTo(W - 4, H - B); ctx.stroke();
      ctx.textAlign = "center"; xt.forEach(t => ctx.fillText(String(t), X(t), H - B + 14));
      ctx.textAlign = "right"; yt.forEach(t => ctx.fillText(String(t), L - 4, Y(t) + 4));
      ctx.fillText(xl, W - 6, H - B - 6);
      ctx.textAlign = "left"; ctx.fillText(yl, L + 6, 14);
      ctx.globalAlpha = 1;
      return { X, Y };
    }
    function render() {
      const ink = getComputedStyle(document.body).color || "#555";
      const M = pts.length;
      // ── ภาพบน: จุด (s, b)
      let W = top.size(), H = 230, c = top.ctx; c.clearRect(0, 0, W, H);
      let { X, Y } = frame(c, W, H, 40, 20, s0, s1, b0, b1, [0, 5, 10, 15], [-4, 0, 4, 8], "กาแล็กซี s", "พื้นหลัง b", ink);
      c.fillStyle = COL.prior; c.globalAlpha = M > 2000 ? .25 : M > 200 ? .5 : .9;
      const r = M > 2000 ? 1.2 : M > 200 ? 1.8 : 3;
      pts.forEach(([s, b]) => { if (s > s0 && s < s1 && b > b0 && b < b1) { c.beginPath(); c.arc(X(s), Y(b), r, 0, 2 * Math.PI); c.fill(); } });
      c.globalAlpha = 1;
      // ── ภาพล่าง: histogram ของ s (ทิ้งพิกัด b) + เงาจริง
      W = bot.size(); H = 150; c = bot.ctx; c.clearRect(0, 0, W, H);
      const nb = 22, bw = (s1 - s0) / nb, cnt = new Array(nb).fill(0);
      pts.forEach(([s]) => { const k = Math.floor((s - s0) / bw); if (k >= 0 && k < nb) cnt[k]++; });
      const dens = cnt.map(n => M ? n / (M * bw) : 0);
      const peak = 1 / (sdTrue * Math.sqrt(2 * Math.PI));
      const ymax = Math.max(peak, ...dens) * 1.1;
      ({ X, Y } = frame(c, W, H, 40, 20, s0, s1, 0, ymax, [0, 5, 10, 15], [0, 0.05, 0.1, 0.15].filter(v => v <= ymax), "กาแล็กซี s", "สัดส่วนจุดต่อหนึ่งหน่วย s", ink));
      c.fillStyle = COL.prior; c.globalAlpha = .55;
      dens.forEach((d, k) => { const xa = X(s0 + k * bw), xb = X(s0 + (k + 1) * bw); c.fillRect(xa + 1, Y(d), xb - xa - 2, Y(0) - Y(d)); });
      c.globalAlpha = 1; c.strokeStyle = COL.post; c.lineWidth = 2.5; c.beginPath();
      for (let i = 0; i <= 200; i++) { const s = s0 + (s1 - s0) * i / 200, y = Math.exp(-((s - mTrue) ** 2) / (2 * sdTrue ** 2)) * peak; i ? c.lineTo(X(s), Y(y)) : c.moveTo(X(s), Y(y)); }
      c.stroke();
      // ── ตาราง
      const f2 = v => (Math.round(v * 100) / 100).toString();
      tab.textContent = "";
      const hr = el("tr"); ["", "นับจากจุด", "ค่าจริง"].forEach(t => hr.append(el("th", null, t))); tab.append(hr);
      let mean = NaN, sd = NaN, frac = NaN;
      if (M) {
        mean = pts.reduce((a, [s]) => a + s, 0) / M;
        sd = Math.sqrt(pts.reduce((a, [s]) => a + (s - mean) ** 2, 0) / M);
        frac = pts.filter(([s]) => Math.abs(s - mTrue) < sdTrue).length / M;
      }
      [["ค่าเฉลี่ยของ s", M ? f2(mean) : "–", f2(mTrue)],
       ["ความกว้าง (σ) ของ s", M ? f2(sd) : "–", f2(sdTrue)],
       ["สัดส่วนจุดในช่วง 1σ", M ? f2(frac) : "–", "0.68"]].forEach(row => {
        const tr = el("tr"); row.forEach(t => tr.append(el("td", null, t))); tab.append(tr);
      });
      note.textContent = M ? "จุดทั้งหมด " + M.toLocaleString() + " จุด · ค่าเฉลี่ยที่นับได้ควรคลาดจากค่าจริงราว σ/√M = " + f2(sdTrue / Math.sqrt(M))
                           : "กดปุ่มเพื่อสุ่มจุด";
    }
    window.addEventListener("resize", render);
    render();
  }

  /* ---------- ศาลาบนเกาะ · Metropolis ทีละก้าว (T6) ----------
     <div class="bayes-walk" data-h="1,2,4,2,1" data-start="3"></div>
     h = ความสูง (posterior ไม่ normalise) ของศาลาหลัง 1..n · start = หลังที่เริ่ม
     ทุกก้าว: โยนเหรียญ ซ้าย/ขวา (q สมมาตร) · นอกเกาะสูง 0 ⇒ ไม่รับ · รับด้วยโอกาส min(pc/p0, 1) = [B] (96) */
  const frac = (a, b) => {               // เศษส่วนอย่างต่ำ (จำนวนเต็มบวก)
    const g = (x, y) => y ? g(y, x % y) : x, d = g(a, b);
    return b / d === 1 ? String(a / d) : (a / d) + "/" + (b / d);
  };
  function walk(root) {
    const h = (root.dataset.h || "1,2,4,2,1").split(",").map(Number), n = h.length;
    const start = Math.round(num(root, "start", Math.ceil(n / 2)));
    const H = i => (i >= 1 && i <= n ? h[i - 1] : 0), sumH = h.reduce((a, b) => a + b, 0);
    let pos, cnt, steps, acc, cand = null, guessR = 0, guessN = 0;
    const reset = () => { pos = start; cnt = new Array(n).fill(0); cnt[pos - 1] = 1; steps = 0; acc = 0; cand = null; };
    // หนึ่งก้าวเต็ม · คืนข้อความบันทึก
    const step = c => {
      const p0 = H(pos), pc = H(c), a = Math.min(pc / p0, 1), u = Math.random(), ok = u < a;
      steps++; if (ok) { pos = c; acc++; } cnt[pos - 1]++;
      return { p0, pc, a, u, ok };
    };
    const coin = () => pos + (Math.random() < .5 ? -1 : 1);
    const cv = canvasFor(root, 210);
    const game = el("div", "bw-game"), say = el("p", "bgr-out"), opts = el("div", "bs-btns"), log = el("p", "bw-log");
    const btns = el("div", "bs-btns"), tab = el("table", "bf-table"), note = el("p", "bgr-out");
    const propose = el("button", null, "🪙 โยนเหรียญเสนอก้าว (แล้วทาย α)"); propose.type = "button";
    game.append(propose, say, opts, log);
    [100, 1000, 10000].forEach(M => {
      const b = el("button", null, "เดินเอง " + M.toLocaleString() + " ก้าว"); b.type = "button";
      b.onclick = () => { cand = null; opts.textContent = ""; for (let i = 0; i < M; i++) step(coin()); say.textContent = ""; render(); };
      btns.append(b);
    });
    const rb = el("button", null, "↻ เริ่มใหม่"); rb.type = "button";
    rb.onclick = () => { reset(); guessR = guessN = 0; say.textContent = ""; log.textContent = ""; opts.textContent = ""; render(); };
    btns.append(rb);
    root.append(cv.cv, game, btns, tab, note);
    propose.onclick = () => {
      cand = coin(); const p0 = H(pos), pc = H(cand);
      say.textContent = "ยืนที่หลัง " + pos + " (สูง " + p0 + ") · เหรียญเสนอไป" + (cand < pos ? "ซ้าย" : "ขวา") + " หลัง " +
        (pc ? cand + " (สูง " + pc + ")" : cand + " ซึ่งอยู่นอกเกาะ (สูง 0)") + " · โอกาสรับ α เท่าไร";
      const right = pc >= p0 ? "1" : frac(pc, p0);
      const pool = [right, "1", "0", pc ? frac(pc, p0) : "0", pc ? frac(p0, pc) : "1/2", "1/2"];
      const seen = [...new Set(pool)].slice(0, 4).sort();
      opts.textContent = "";
      seen.forEach(v => {
        const b = el("button", null, "α = " + v); b.type = "button";
        b.onclick = () => {
          guessN++; const hit = v === right; if (hit) guessR++;
          const r = step(cand); cand = null; opts.textContent = "";
          say.textContent = (hit ? "✅ ถูก" : "❌ ยัง — α = min(" + r.pc + "/" + r.p0 + ", 1) = " + right) +
            " · สุ่ม u = " + r.u.toFixed(2) + (r.ok ? " < α ⇒ รับ ย้ายไปหลัง " + pos : " ≥ α ⇒ ไม่รับ อยู่หลัง " + pos + " ต่อ (นับซ้ำ)");
          log.textContent = "ทายถูก " + guessR + "/" + guessN;
          render();
        };
        opts.append(b);
      });
      render();
    };
    function render() {
      const ink = getComputedStyle(document.body).color || "#555";
      const W = cv.size(), Ht = 210, c = cv.ctx; c.clearRect(0, 0, W, Ht);
      const L = 40, B = 34, top = 22, total = cnt.reduce((a, b) => a + b, 0);
      const ymax = Math.max(...h) / sumH * 1.15;
      const X = i => L + (i - .5) / n * (W - L - 8), bw = (W - L - 8) / n, Y = v => Ht - B - v / ymax * (Ht - B - top);
      c.strokeStyle = ink; c.fillStyle = ink; c.globalAlpha = .6; c.lineWidth = 1; c.font = "12px sans-serif";
      c.beginPath(); c.moveTo(L, top - 8); c.lineTo(L, Ht - B); c.lineTo(W - 4, Ht - B); c.stroke();
      c.textAlign = "right";
      for (let t = 0; t <= ymax + 1e-9; t += .1) c.fillText(t.toFixed(1), L - 4, Y(t) + 4);
      c.textAlign = "left"; c.fillText("สัดส่วน", L + 6, 12);
      c.textAlign = "center";
      for (let i = 1; i <= n; i++) { c.fillText("หลัง " + i, X(i), Ht - B + 14); c.fillText("สูง " + h[i - 1], X(i), Ht - B + 28); }
      c.globalAlpha = 1;
      for (let i = 1; i <= n; i++) {
        const v = h[i - 1] / sumH, f = Math.min(total ? cnt[i - 1] / total : 0, ymax);   // ตอนเริ่ม (1 จุด = 1.00) ตัดที่ขอบบน
        c.fillStyle = COL.prior; c.globalAlpha = .25; c.fillRect(X(i) - bw * .4, Y(v), bw * .8, Y(0) - Y(v));
        c.globalAlpha = .85; c.fillStyle = COL.post; c.fillRect(X(i) - bw * .15, Y(f), bw * .3, Y(0) - Y(f));
      }
      c.globalAlpha = 1;
      const tri = (i, col, dash) => {
        const x = X(i), y = top - 2; c.beginPath(); c.moveTo(x, y + 12); c.lineTo(x - 7, y); c.lineTo(x + 7, y); c.closePath();
        c.fillStyle = col; c.strokeStyle = col; c.setLineDash(dash ? [3, 3] : []); dash ? c.stroke() : c.fill(); c.setLineDash([]);
      };
      tri(pos, COL.like, false);
      if (cand !== null && cand >= 1 && cand <= n) tri(cand, COL.like, true);
      tab.textContent = "";
      const hr = el("tr"); ["หลัง", "ความสูง", "สัดส่วนความสูง (ฟ้า)", "สัดส่วนเวลาที่อยู่ (เขียว)"].forEach(t => hr.append(el("th", null, t))); tab.append(hr);
      for (let i = 1; i <= n; i++) {
        const tr = el("tr");
        [String(i), String(h[i - 1]), frac(h[i - 1], sumH), total ? (cnt[i - 1] / total).toFixed(2) : "–"].forEach(t => tr.append(el("td", null, t)));
        tab.append(tr);
      }
      note.textContent = "สามเหลี่ยมแดง = คนเดิน (เส้นประ = ที่เสนอ) · chain ยาว " + total.toLocaleString() + " จุด (รวมจุดเริ่ม) · เสนอ " +
        steps.toLocaleString() + " ครั้ง รับ " + acc.toLocaleString() + " ครั้ง" + (steps ? " · อัตรารับ " + (acc / steps).toFixed(2) : "");
    }
    reset();
    window.addEventListener("resize", render);
    render();
  }

  /* ---------- chain ต่อเนื่อง · ปรับความกว้างก้าว (T6) ----------
     <div class="bayes-chain" data-mu="70" data-s="3" data-x0="55"></div>
     เป้า = ระฆังไม่ normalise กลาง mu กว้าง s · ข้อเสนอ = ระฆังกว้าง w รอบจุดปัจจุบัน (แถบเลื่อน)
     ภาพบน = trace (ก้าวที่ vs θ) · ภาพล่าง = histogram ของ chain เทียบเป้า */
  function chain(root) {
    const mu = num(root, "mu", 70), s = num(root, "s", 3), x0 = num(root, "x0", 55);
    const lo = mu - 6 * s, hi = mu + 6 * s;
    const randn = () => { let u = 0, v = 0; while (u === 0) u = Math.random(); while (v === 0) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
    let pts, acc, w = 7;
    const reset = () => { pts = [x0]; acc = 0; };
    const lab = el("label", "bw-lab"), sl = el("input"), wv = el("span");
    sl.type = "range"; sl.min = "0.2"; sl.max = "60"; sl.step = "0.1"; sl.value = String(w);
    lab.append("ความกว้างของก้าว w = ", wv, sl);
    const btns = el("div", "bs-btns");
    [200, 2000].forEach(M => {
      const b = el("button", null, "เดิน " + M.toLocaleString() + " ก้าว"); b.type = "button";
      b.onclick = () => {
        let th = pts[pts.length - 1];
        for (let i = 0; i < M; i++) {
          const c = th + w * randn();
          // α = exp(−[(c−μ)² − (θ−μ)²]/(2s²)) · เทียบ log เพื่อกันตัวเลขล้น
          if (Math.log(Math.random()) < ((th - mu) ** 2 - (c - mu) ** 2) / (2 * s * s)) { th = c; acc++; }
          pts.push(th);
        }
        render();
      };
      btns.append(b);
    });
    const rb = el("button", null, "↻ เริ่มใหม่"); rb.type = "button"; rb.onclick = () => { reset(); render(); }; btns.append(rb);
    const top = canvasFor(root, 190), bot = canvasFor(root, 150), note = el("p", "bgr-out");
    root.append(lab, btns, top.cv, bot.cv, note);
    sl.oninput = () => { w = parseFloat(sl.value); reset(); render(); };
    // เลขบนแกนแบบกลม (1, 2, 5 × 10^k) ประมาณ k ช่อง
    const nice = (a, b, k) => {
      const raw = (b - a) / k, e = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / e;
      const st = (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * e, out = [];
      for (let t = Math.ceil(a / st - 1e-9) * st; t <= b + 1e-9; t += st) out.push(Math.round(t * 1000) / 1000);
      return out;
    };
    function frame(ctx, W, H, Lm, Bm, xa, xb, ya, yb, xt, yt, xl, yl, ink) {
      const X = v => Lm + (v - xa) / (xb - xa) * (W - Lm - 8), Y = v => H - Bm - (v - ya) / (yb - ya) * (H - Bm - 8);
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1; ctx.font = "12px sans-serif";
      ctx.beginPath(); ctx.moveTo(Lm, 4); ctx.lineTo(Lm, H - Bm); ctx.lineTo(W - 4, H - Bm); ctx.stroke();
      ctx.textAlign = "center"; xt.forEach(t => ctx.fillText(String(t), X(t), H - Bm + 14));
      ctx.textAlign = "right"; yt.forEach(t => ctx.fillText(String(t), Lm - 4, Y(t) + 4));
      ctx.fillText(xl, W - 6, H - Bm - 6);
      ctx.textAlign = "left"; ctx.fillText(yl, Lm + 6, 14);
      ctx.globalAlpha = 1;
      return { X, Y };
    }
    function render() {
      wv.textContent = w.toFixed(1) + " ";
      const ink = getComputedStyle(document.body).color || "#555", M = pts.length;
      // ── trace
      let W = top.size(), H = 190, c = top.ctx; c.clearRect(0, 0, W, H);
      const nmax = Math.max(200, M) * 1.05;   // เผื่อขอบขวาให้เลขตัวท้ายไม่ถูกตัด
      let { X, Y } = frame(c, W, H, 40, 20, 0, nmax, lo, hi, nice(0, nmax, 4), nice(lo, hi, 4), "ก้าวที่", "θ", ink);
      c.strokeStyle = COL.post; c.globalAlpha = .25; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(X(0), Y(mu)); c.lineTo(X(nmax), Y(mu)); c.stroke(); c.setLineDash([]);
      c.globalAlpha = 1; c.strokeStyle = COL.prior; c.lineWidth = 1.2; c.beginPath();
      const stride = Math.max(1, Math.floor(M / 2000));
      for (let i = 0; i < M; i += stride) { const y = Y(Math.min(hi, Math.max(lo, pts[i]))); i ? c.lineTo(X(i), y) : c.moveTo(X(i), y); }
      c.stroke();
      // ── histogram
      W = bot.size(); H = 150; c = bot.ctx; c.clearRect(0, 0, W, H);
      const nb = 36, bw = (hi - lo) / nb, cnt = new Array(nb).fill(0);
      pts.forEach(t => { const k = Math.floor((t - lo) / bw); if (k >= 0 && k < nb) cnt[k]++; });
      const dens = cnt.map(k => k / (M * bw)), peak = 1 / (s * Math.sqrt(2 * Math.PI));
      const ymax = Math.max(peak * 1.15, ...dens);
      ({ X, Y } = frame(c, W, H, 40, 20, lo, hi, 0, ymax, nice(lo, hi, 4), nice(0, ymax, 3), "θ", "สัดส่วนจุดต่อหนึ่งหน่วย θ", ink));
      c.fillStyle = COL.prior; c.globalAlpha = .55;
      dens.forEach((d, k) => { const xa = X(lo + k * bw), xb = X(lo + (k + 1) * bw); c.fillRect(xa + .5, Y(d), xb - xa - 1, Y(0) - Y(d)); });
      c.globalAlpha = 1; c.strokeStyle = COL.post; c.lineWidth = 2.5; c.beginPath();
      for (let i = 0; i <= 200; i++) { const t = lo + (hi - lo) * i / 200, y = peak * Math.exp(-((t - mu) ** 2) / (2 * s * s)); i ? c.lineTo(X(t), Y(y)) : c.moveTo(X(t), Y(y)); }
      c.stroke();
      const f2 = v => (Math.round(v * 100) / 100).toString();
      if (M > 1) {
        const mean = pts.reduce((a, b) => a + b, 0) / M, sd = Math.sqrt(pts.reduce((a, b) => a + (b - mean) ** 2, 0) / M);
        note.textContent = "เสนอ " + (M - 1).toLocaleString() + " ครั้ง · รับ " + acc.toLocaleString() + " · อัตรารับ " + f2(acc / (M - 1)) +
          " · ค่าเฉลี่ยของ chain " + f2(mean) + " (เป้า " + mu + ") · σ ของ chain " + f2(sd) + " (เป้า " + s + ")";
      } else note.textContent = "เริ่มที่ θ = " + x0 + " · กดปุ่มเพื่อเดิน";
    }
    reset();
    window.addEventListener("resize", render);
    render();
  }

  /* ---------- หลาย chain พร้อมกัน · burn-in · R − 1 · ACF (T7) ----------
     <div class="bayes-chains" data-mu="70" data-s="3" data-starts="50,60,80,90"></div>
     เป้า = ระฆังกลาง mu กว้าง s · ทุก chain ใช้ Metropolis ก้าวกว้าง w (แถบเลื่อน) · เริ่มคนละที่
     ตัดช่วงต้นทิ้งด้วยแถบเลื่อน (%) · R − 1 รูปง่าย = ความแปรปรวนของค่าเฉลี่ยแต่ละ chain ÷ ค่าเฉลี่ยของความแปรปรวนในแต่ละ chain
     ภาพล่าง = γ̂(k) ของ chain ที่ 1 หลังตัด ตาม [B] (107) */
  function chains(root) {
    const mu = num(root, "mu", 70), s = num(root, "s", 3);
    const starts = (root.dataset.starts || "50,60,80,90").split(",").map(Number);
    const cols = [COL.prior, COL.like, COL.post, COL.bob];
    const lo = Math.min(mu - 5 * s, ...starts) - 2, hi = Math.max(mu + 5 * s, ...starts) + 2;
    const randn = () => { let u = 0, v = 0; while (u === 0) u = Math.random(); while (v === 0) v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
    let tr, w = 7, cutPct = 20;
    const reset = () => { tr = starts.map(x => [x]); };
    const mk = (txt, min, max, step, val) => {
      const lab = el("label", "bw-lab"), sl = el("input"), out = el("span");
      sl.type = "range"; sl.min = String(min); sl.max = String(max); sl.step = String(step); sl.value = String(val);
      lab.append(txt, out, sl); return { lab, sl, out };
    };
    const W1 = mk("ความยาวก้าว w = ", 0.3, 60, 0.1, w), C1 = mk("ตัดช่วงต้นทิ้ง (burn-in) ", 0, 60, 1, cutPct);
    const btns = el("div", "bs-btns");
    [50, 500, 5000].forEach(M => {
      const b = el("button", null, "เดินอีก " + M.toLocaleString() + " ก้าว"); b.type = "button";
      b.onclick = () => {
        tr.forEach(ch => {
          let th = ch[ch.length - 1];
          for (let i = 0; i < M; i++) {
            const c = th + w * randn();
            if (Math.log(Math.random()) < ((th - mu) ** 2 - (c - mu) ** 2) / (2 * s * s)) th = c;
            ch.push(th);
          }
        });
        render();
      };
      btns.append(b);
    });
    const rb = el("button", null, "↻ เริ่มใหม่"); rb.type = "button"; rb.onclick = () => { reset(); render(); }; btns.append(rb);
    const top = canvasFor(root, 210), bot = canvasFor(root, 150), tab = el("table", "bf-table"), note = el("p", "bgr-out");
    root.append(W1.lab, C1.lab, btns, top.cv, tab, note, bot.cv);
    W1.sl.oninput = () => { w = parseFloat(W1.sl.value); reset(); render(); };
    C1.sl.oninput = () => { cutPct = parseInt(C1.sl.value, 10); render(); };
    const nice = (a, b, k) => {
      const raw = (b - a) / k, e = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / e;
      const st = (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * e, out = [];
      for (let t = Math.ceil(a / st - 1e-9) * st; t <= b + 1e-9; t += st) out.push(Math.round(t * 1000) / 1000);
      return out;
    };
    function frame(ctx, W, H, Lm, Bm, xa, xb, ya, yb, xt, yt, xl, yl, ink) {
      const X = v => Lm + (v - xa) / (xb - xa) * (W - Lm - 8), Y = v => H - Bm - (v - ya) / (yb - ya) * (H - Bm - 8);
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1; ctx.font = "12px sans-serif";
      ctx.beginPath(); ctx.moveTo(Lm, 4); ctx.lineTo(Lm, H - Bm); ctx.lineTo(W - 4, H - Bm); ctx.stroke();
      ctx.textAlign = "center"; xt.forEach(t => ctx.fillText(String(t), X(t), H - Bm + 14));
      ctx.textAlign = "right"; yt.forEach(t => ctx.fillText(String(t), Lm - 4, Y(t) + 4));
      ctx.fillText(xl, W - 6, H - Bm - 6);
      ctx.textAlign = "left"; ctx.fillText(yl, Lm + 6, 14);
      ctx.globalAlpha = 1;
      return { X, Y };
    }
    const meanOf = a => a.reduce((x, y) => x + y, 0) / a.length;
    const varOf = a => { const m = meanOf(a); return a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length; };
    function render() {
      W1.out.textContent = w.toFixed(1) + " "; C1.out.textContent = cutPct + "% ";
      const ink = getComputedStyle(document.body).color || "#555", M = tr[0].length, cut = Math.floor(M * cutPct / 100);
      // ── trace ทั้งสี่ chain
      let W = top.size(), H = 210, c = top.ctx; c.clearRect(0, 0, W, H);
      const nmax = Math.max(50, M) * 1.05;
      let { X, Y } = frame(c, W, H, 40, 20, 0, nmax, lo, hi, nice(0, nmax, 4), nice(lo, hi, 4), "ก้าวที่", "θ", ink);
      const stride = Math.max(1, Math.floor(M / 1500));
      tr.forEach((ch, j) => {
        c.strokeStyle = cols[j]; c.lineWidth = 1.2; c.globalAlpha = .85; c.beginPath();
        for (let i = 0; i < M; i += stride) { const y = Y(ch[i]); i ? c.lineTo(X(i), y) : c.moveTo(X(i), y); }
        c.stroke();
      });
      c.globalAlpha = 1;
      if (cut > 0) {
        c.strokeStyle = ink; c.setLineDash([4, 4]); c.beginPath(); c.moveTo(X(cut), 4); c.lineTo(X(cut), H - 20); c.stroke(); c.setLineDash([]);
        c.globalAlpha = .08; c.fillStyle = ink; c.fillRect(X(0), 4, X(cut) - X(0), H - 24); c.globalAlpha = 1;
      }
      // ── ตาราง + R − 1
      const f2 = v => (Math.round(v * 100) / 100).toString();
      tab.textContent = "";
      const hr = el("tr"); ["chain", "เริ่มที่", "ค่าเฉลี่ย (หลังตัด)", "ความแปรปรวน (หลังตัด)"].forEach(t => hr.append(el("th", null, t))); tab.append(hr);
      const kept = tr.map(ch => ch.slice(cut)), ok = kept[0].length >= 2;
      kept.forEach((k, j) => {
        const row = el("tr"), sw = el("td"); sw.textContent = "● " + (j + 1); sw.style.color = cols[j]; row.append(sw);
        [String(starts[j]), ok ? f2(meanOf(k)) : "–", ok ? f2(varOf(k)) : "–"].forEach(t => row.append(el("td", null, t)));
        tab.append(row);
      });
      if (ok) {
        const ms = kept.map(meanOf), vs = kept.map(varOf), r1 = varOf(ms) / meanOf(vs);
        note.textContent = "เดินแล้วคนละ " + (M - 1).toLocaleString() + " ก้าว · ตัดทิ้ง " + cut.toLocaleString() + " จุดแรก · " +
          "ความแปรปรวนของค่าเฉลี่ยสี่ตัว = " + varOf(ms).toPrecision(2) + " · ค่าเฉลี่ยของความแปรปรวน = " + f2(meanOf(vs)) +
          " · R − 1 ≈ " + r1.toPrecision(2) + (r1 < 0.01 ? " ✅ ต่ำกว่า 0.01" : " (ยังเกิน 0.01)");
      } else note.textContent = "กดปุ่มเพื่อเดิน";
      // ── ACF ของ chain ที่ 1 หลังตัด
      W = bot.size(); H = 150; c = bot.ctx; c.clearRect(0, 0, W, H);
      const K = 20;
      ({ X, Y } = frame(c, W, H, 40, 20, -0.5, K + 0.5, -0.2, 1, [0, 5, 10, 15, 20], [0, 0.5, 1], "lag k", "γ̂(k) ของ chain ที่ 1", ink));
      c.strokeStyle = ink; c.globalAlpha = .4; c.beginPath(); c.moveTo(X(-0.5), Y(0)); c.lineTo(X(K + 0.5), Y(0)); c.stroke(); c.globalAlpha = 1;
      const x = kept[0];
      if (x.length > K + 5) {
        const m = meanOf(x);
        for (let k = 0; k <= K; k++) {
          let nu = 0, de = 0;
          for (let i = 0; i + k < x.length; i++) { nu += (x[i] - m) * (x[i + k] - m); de += (x[i] - m) ** 2; }
          const g = de ? Math.max(-0.2, Math.min(1, nu / de)) : 0;
          c.fillStyle = cols[0]; c.globalAlpha = .7;
          c.fillRect(X(k) - 4, Math.min(Y(g), Y(0)), 8, Math.abs(Y(g) - Y(0)));
        }
        c.globalAlpha = 1;
      }
    }
    reset();
    window.addEventListener("resize", render);
    render();
  }

  /* ---------- Occam: โมเดลซ้อนสองตัว (T9) ----------
     <div class="bayes-occam" data-m="0.02" data-s="0.01" data-d="1"></div>
     M0: θ = 0 พอดี (ไม่มีพารามิเตอร์) · M1: θ แบนในช่วง −Δ/2 ถึง Δ/2 · วัดได้ m ± s
     evidence(M0) = ความสูงของ likelihood ที่ θ = 0
     evidence(M1) = (1/Δ) × พื้นที่ใต้ likelihood ที่อยู่ในช่วง prior ≈ 1/Δ (สมการ (1) ของ T9) */
  // erf แบบ Abramowitz–Stegun 7.1.26 (คลาด < 2e-7) — พอสำหรับของเล่น
  const erf = x => {
    const t = 1 / (1 + 0.3275911 * Math.abs(x));
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return x >= 0 ? y : -y;
  };
  const Phi = z => 0.5 * (1 + erf(z / Math.SQRT2));
  // ตาราง Jeffreys ([T] ตาราง 1 · [B] ตาราง 2): |ln B| = 1, 2.5, 5
  const jeffreys = lnB => {
    const a = Math.abs(lnB);
    return a < 1 ? "ยังสรุปไม่ได้ (inconclusive)" : a < 2.5 ? "หลักฐานอ่อน (weak)" : a < 5 ? "หลักฐานปานกลาง (moderate)" : "หลักฐานแข็ง (strong)";
  };
  const sig3 = x => {
    if (x === 0) return "0";
    if (Math.abs(x) >= 1e5 || Math.abs(x) < 1e-3) return x.toExponential(2);
    return String(Number(x.toPrecision(3)));
  };
  function occam(root) {
    const st = { m: num(root, "m", 0.02), s: num(root, "s", 0.01), d: num(root, "d", 1) };
    const ctrls = el("div", "bgr-ctrls");
    const mk = (key, label, lo, hi, step) => {
      const w = el("label", "bgr-slider");
      const s = el("input"); s.type = "range"; s.min = lo; s.max = hi; s.step = step; s.value = st[key];
      const out = el("output");
      s.oninput = () => { st[key] = parseFloat(s.value); draw(); };
      w.append(el("span", null, label), s, out);
      ctrls.append(w);
      return out;
    };
    const o = { m: mk("m", "วัดได้", 0, 0.06, 0.005), s: mk("s", "เครื่องคลาดได้ ±", 0.005, 0.02, 0.005),
                d: mk("d", "M1: prior กว้าง Δ", 0.02, 1, 0.02) };
    const legend = el("p", "bb-legend");
    [["M1: prior แบน", COL.prior, false], ["likelihood", COL.like, true], ["M0: θ = 0 พอดี", COL.bob, false]].forEach(([t, c, d]) => {
      const k = el("span", "bb-key"); k.style.borderTop = `3px ${d ? "dashed" : "solid"} ${c}`; legend.append(k, document.createTextNode(" " + t + "  "));
    });
    const H = 220, { cv, ctx, size } = canvasFor(root, H);
    const out = el("div", "bgr-out");
    root.append(ctrls, legend, cv, out);
    const x0 = -0.08, x1 = 0.08;

    function draw() {
      const W = size();
      ctx.clearRect(0, 0, W, H);
      for (const k in o) o[k].textContent = String(st[k]);
      const { m, s, d } = st;
      const L = x => gauss(x, m, s), hP = 1 / d;
      const e0 = L(0);
      const e1 = hP * (Phi((d / 2 - m) / s) - Phi((-d / 2 - m) / s));
      const ymax = Math.max(L(m), hP) * 1.12;
      const X = x => (x - x0) / (x1 - x0) * W, Y = y => (H - 18) - y / ymax * (H - 30);
      // แกน θ
      const ink = getComputedStyle(document.body).color || "#555";
      ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.globalAlpha = .6; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(0, H - 18); ctx.lineTo(W, H - 18); ctx.stroke();
      ctx.font = "12px sans-serif"; ctx.textAlign = "center";
      for (const t of [-0.06, -0.03, 0, 0.03, 0.06]) {
        ctx.fillText(String(t), X(t), H - 3);
        ctx.beginPath(); ctx.moveTo(X(t), H - 18); ctx.lineTo(X(t), H - 14); ctx.stroke();
      }
      ctx.textAlign = "right"; ctx.fillText("θ", W - 2, H - 22); ctx.globalAlpha = 1;
      // prior ของ M1: กล่องสูง 1/Δ (ตัดที่ขอบจอถ้ากว้างเกิน)
      const a = Math.max(x0, -d / 2), b = Math.min(x1, d / 2);
      ctx.globalAlpha = .15; ctx.fillStyle = COL.prior; ctx.fillRect(X(a), Y(hP), X(b) - X(a), (H - 18) - Y(hP)); ctx.globalAlpha = 1;
      ctx.strokeStyle = COL.prior; ctx.lineWidth = 3; ctx.beginPath();
      ctx.moveTo(X(a), H - 18); ctx.lineTo(X(a), Y(hP)); ctx.lineTo(X(b), Y(hP)); ctx.lineTo(X(b), H - 18); ctx.stroke();
      if (d / 2 > x1) { ctx.fillStyle = COL.prior; ctx.font = "12px sans-serif"; ctx.textAlign = "right";
        ctx.fillText("prior ยาวถึง ±" + sig3(d / 2) + " →", W - 4, 14); }
      // M0: เข็มที่ θ = 0
      ctx.strokeStyle = COL.bob; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(X(0), H - 18); ctx.lineTo(X(0), 8); ctx.stroke();
      // likelihood
      curve(ctx, W, H, x0, x1, L, ymax, COL.like, true, false);
      // จุดที่อ่าน evidence(M0): likelihood ที่ θ = 0
      ctx.fillStyle = COL.bob; ctx.beginPath(); ctx.arc(X(0), Y(e0), 6, 0, 2 * Math.PI); ctx.fill();
      // ตัวเลข
      out.textContent = "";
      const line = (t, cls) => out.append(el("p", cls || null, t));
      const B01 = e0 / e1, lnB = Math.log(B01);
      line("ห่างจาก 0 = " + sig3(m) + " ÷ " + sig3(s) + " = " + sig3(m / s) + " σ");
      line("evidence(M0) = ความสูงของ likelihood ที่ θ = 0 (จุดส้ม) = " + sig3(e0));
      line("evidence(M1) = ความสูงของ prior = 1/Δ = " + sig3(hP) + (Math.abs(e1 - hP) / hP > 0.01 ? " (ส่วนหางของ likelihood หลุดกล่อง ⇒ จริง ๆ ได้ " + sig3(e1) + ")" : ""));
      line("B01 = " + sig3(e0) + " ÷ " + sig3(e1) + " = " + sig3(B01) + " · ln B01 = " + (Math.round(lnB * 100) / 100));
      line((B01 >= 1 ? "ข้อมูลเข้าข้าง M0 (θ = 0)" : "ข้อมูลเข้าข้าง M1 (θ ≠ 0)") + " · " + jeffreys(lnB), "bgr-answer");
    }
    window.addEventListener("resize", draw);
    draw();
  }

  /* ---------- เหรียญ: ยุติธรรม vs ลำเอียงไม่รู้เท่าไร (T9) ----------
     <div class="bayes-coin" data-n="10" data-h="9"></div>
     M0: p = 1/2 ⇒ P(H) = C(N,H)/2^N (แท่งแดง) · M1: p แบนบน [0,1] ⇒ P(H) = 1/(N+1) ทุก H (เส้นน้ำเงิน) */
  function coin(root) {
    const st = { n: num(root, "n", 10), h: num(root, "h", 9) };
    const ctrls = el("div", "bgr-ctrls");
    const sN = el("input"), sH = el("input"), oN = el("output"), oH = el("output");
    sN.type = sH.type = "range"; sN.min = 1; sN.max = 40; sN.step = sH.step = 1; sH.min = 0;
    const lab = (t, s, o) => { const w = el("label", "bgr-slider"); w.append(el("span", null, t), s, o); ctrls.append(w); };
    lab("โยนกี่ครั้ง (N)", sN, oN); lab("ออกหัวกี่ครั้ง (H)", sH, oH);
    sN.oninput = () => { st.n = +sN.value; st.h = Math.min(st.h, st.n); draw(); };
    sH.oninput = () => { st.h = +sH.value; draw(); };
    const legend = el("p", "bb-legend");
    [["M0 เหรียญยุติธรรม", COL.like, false], ["M1 ลำเอียงเท่าไรก็ได้", COL.prior, false]].forEach(([t, c]) => {
      const k = el("span", "bb-key"); k.style.borderTop = `3px solid ${c}`; legend.append(k, document.createTextNode(" " + t + "  "));
    });
    const H = 200, { cv, ctx, size } = canvasFor(root, H);
    const out = el("div", "bgr-out");
    root.append(ctrls, legend, cv, out);
    const choose = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = r * (n - k + i) / i; return r; };

    function draw() {
      const W = size(), N = st.n, Hh = st.h;
      sN.value = N; sH.max = N; sH.value = Hh; oN.textContent = N; oH.textContent = Hh;
      ctx.clearRect(0, 0, W, H);
      const p0 = []; for (let k = 0; k <= N; k++) p0.push(choose(N, k) / Math.pow(2, N));
      const p1 = 1 / (N + 1), ymax = Math.max(p1, ...p0) * 1.1;
      const bw = W / (N + 1), Y = y => (H - 18) - y / ymax * (H - 30);
      const ink = getComputedStyle(document.body).color || "#555";
      ctx.font = "11px sans-serif"; ctx.textAlign = "center";
      p0.forEach((v, k) => {
        ctx.fillStyle = COL.like; ctx.globalAlpha = k === Hh ? 0.9 : 0.3;
        ctx.fillRect(k * bw + bw * 0.15, Y(v), bw * 0.7, (H - 18) - Y(v));
        ctx.globalAlpha = 0.7; ctx.fillStyle = ink;
        if (N <= 20 || k % 5 === 0) ctx.fillText(String(k), k * bw + bw / 2, H - 4);
      });
      ctx.globalAlpha = 1;
      ctx.strokeStyle = COL.prior; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, Y(p1)); ctx.lineTo(W, Y(p1)); ctx.stroke();
      ctx.strokeStyle = ink; ctx.lineWidth = 2; ctx.strokeRect(Hh * bw + 1, 4, bw - 2, H - 22);
      out.textContent = "";
      const line = (t, cls) => out.append(el("p", cls || null, t));
      const a = p0[Hh], B10 = p1 / a, lnB = Math.log(B10);
      line("P(H = " + Hh + " | M0) = C(" + N + "," + Hh + ") ÷ 2^" + N + " = " + sig3(a));
      line("P(H = " + Hh + " | M1) = 1/(N+1) = 1/" + (N + 1) + " = " + sig3(p1) + " (เท่ากันทุก H)");
      line("B10 = " + sig3(p1) + " ÷ " + sig3(a) + " = " + sig3(B10) + " · ln B10 = " + (Math.round(lnB * 100) / 100));
      line((B10 >= 1 ? "เข้าข้าง M1 (ลำเอียง)" : "เข้าข้าง M0 (ยุติธรรม)") + " · " + jeffreys(lnB), "bgr-answer");
    }
    window.addEventListener("resize", draw);
    draw();
  }

  function init() {
    document.querySelectorAll(".bayes-occam").forEach(occam);
    document.querySelectorAll(".bayes-coin").forEach(coin);
    document.querySelectorAll(".bayes-chains").forEach(chains);
    document.querySelectorAll(".bayes-walk").forEach(walk);
    document.querySelectorAll(".bayes-chain").forEach(chain);
    document.querySelectorAll(".bayes-game").forEach(game);
    document.querySelectorAll(".bayes-grid").forEach(grid);
    document.querySelectorAll(".bayes-bell").forEach(bell);
    document.querySelectorAll(".bayes-duel").forEach(duel);
    document.querySelectorAll(".bayes-stretch").forEach(stretch);
    document.querySelectorAll(".bayes-mountain").forEach(mountain);
    document.querySelectorAll(".bayes-fit").forEach(fit);
    document.querySelectorAll(".bayes-samples").forEach(samples);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
