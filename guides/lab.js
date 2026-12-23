/* Open Pretraining · Interactive Guides — SVG Lab Engine (v3)
   Daylight editorial chart palette (--c1..--c6) inside .tool.lab cards;
   high-contrast dark blueprint palette inside .hero-band simulators.
   Zero external dependencies; responsive ResizeObserver redraws. */
(() => {
  const C = {
    navy: "#2C4A6E",
    ochre: "#C85A17",
    emerald: "#1B7A54",
    violet: "#703B9E",
    teal: "#0E7488",
    crimson: "#B53348",
    ink: "#111622",
    muted: "#4E5360",
    track: "#E5E7DF",
    grid: "#D8DCE2",
    ghost: "#B4BCC8",
  };

  const fmt = (n, d = 2) =>
    Number(n).toLocaleString("en-US", {
      maximumFractionDigits: d,
      minimumFractionDigits: d === 0 ? 0 : undefined,
    });
  const fmtFix = (n, d = 1) =>
    Number(n).toLocaleString("en-US", {
      maximumFractionDigits: d,
      minimumFractionDigits: d,
    });
  const fmtUsd = (d) =>
    d >= 1e6
      ? "$" + (d / 1e6).toFixed(d < 1e7 ? 2 : 1) + "M"
      : d >= 1e3
        ? "$" + fmt(d / 1e3, 1) + "k"
        : "$" + fmt(d, d < 10 ? 2 : 0);
  const esc = (s) =>
    String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const kvHtml = (rows) =>
    rows.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("");
  const pth = (pts, X, Y) =>
    pts.map((p, i) => (i ? "L" : "M") + X(p[0]).toFixed(1) + "," + Y(p[1]).toFixed(1)).join("");

  function chart(svg, o) {
    const W = svg.clientWidth || 460;
    const H = svg.clientHeight || 256;
    const m = { l: o.ml ?? 50, r: o.mr ?? 16, t: o.mt ?? 22, b: o.mb ?? 30 };
    const X = (x) => m.l + ((x - o.x0) / (o.x1 - o.x0)) * (W - m.l - m.r);
    const Y = (y) => H - m.b - ((y - o.y0) / (o.y1 - o.y0)) * (H - m.t - m.b);
    let s = "";
    for (const v of o.yt || []) {
      const y = Y(v).toFixed(1);
      s += `<line class="g" x1="${m.l}" x2="${W - m.r}" y1="${y}" y2="${y}"/>`;
      s += `<text x="${m.l - 6}" y="${+y + 4}" text-anchor="end">${o.yl ? o.yl(v) : v}</text>`;
    }
    for (const v of o.xt || []) {
      const x = X(v);
      const a = x > W - m.r - 18 ? "end" : x < m.l + 14 ? "start" : "middle";
      s += `<text x="${x.toFixed(1)}" y="${H - m.b + 18}" text-anchor="${a}">${o.xl ? o.xl(v) : v}</text>`;
    }
    return { W, H, X, Y, m, s, narrow: W < 390 };
  }

  /* =====================================================================
     1. SIX OPENING MICRO-LABS
     ===================================================================== */
  const OPENINGS = {
    pretraining: [
      ["20B", "20 / param", "The Chinchilla-balanced plan: 1B weights reading 20B tokens on 1.2 × 10²⁰ FLOPs."],
      ["10B", "5 / param", "Doubling to 2B cuts the reading list in half—and quarters tokens per parameter."],
      ["5B", "1.25 / param", "Quadrupling to 4B leaves only 5B tokens: severely undertrained at fixed compute."],
    ],
    optimizers: [
      ["Zig-zags (~180 steps)", "8 B/param", "Without preconditioning, gradients point across the steep canyon walls—capping step size by 1/λ_max."],
      ["Coupled drift (~64 steps)", "16 B/param", "Diagonal scaling fixes axis-aligned stretch, but rotating the canyon couples x and y so AdamW curves and drifts."],
      ["Direct descent (~19 steps)", "~12.4 B/param", "Spectral orthogonalization (UVᵀ) equalizes all singular directions at any rotation—while dropping v on 2D matrices."],
    ],
    tokenizers: [
      ["2.0 GB", "50,303", "Every GPT-2 padded ID fits cleanly in uint16 (2 bytes per token × 10⁹ tokens)."],
      ["2.0 GB", "65,535", "Exact uint16 ceiling: 65,536 zero-based entries (0..65,535) still use 2 bytes/token."],
      ["4.0 GB", "65,536", "One extra entry overflows uint16. Promoting to uint32 doubles the entire shard overnight."],
    ],
    "attention-and-kernels": [
      ["33.6M", "1.00 GiB", "At 8,192 tokens, causal attention scores 33.6M pairs/head while 32 layers of GQA-4 cache 1.00 GiB."],
      ["134.2M", "2.00 GiB", "Doubling to 16,384 tokens quadruples causal pairs (4.0×) while only doubling the KV cache (2.0×)."],
      ["536.9M", "4.00 GiB", "At 32,768 tokens, causal work is 16× higher than 8K, while KV memory grew 4×."],
    ],
    "post-training-and-personal-llms": [
      ["25.0%", "65,536 tok", "One attempt per problem solves 1 in 4—cheap to generate, low coverage."],
      ["68.4%", "262,144 tok", "Four independent attempts lift oracle coverage to 68.4% at 4× the rollout tokens."],
      ["90.0%", "524,288 tok", "Eight attempts reach 90% coverage—if and only if your verifier can spot the right trace."],
    ],
    "how-to-pretrain-your-dragon": [
      ["8.50 GB", "−0.50 GB (OOM!)", "Naive 124M AdamW without checkpointing (B=8, S=1024, V=50k) blows past 8.0 GB on step 1."],
      ["3.15 GB", "+4.85 GB free", "Dragon 85M with tied 16K uint16 vocab, Hybrid Muon, and selective checkpointing fits with room to spare."],
      ["2.51 GB", "+5.49 GB free", "Hatchling 42M leaves 5.5 GB free and finishes a full Chinchilla run in ~5 hours on an 8 GB card."],
    ],
  };

  for (const el of document.querySelectorAll("[data-opening]")) {
    const data = OPENINGS[el.dataset.opening];
    if (!data) continue;
    const btns = [...el.querySelectorAll("[data-open-idx]")];
    const render = (idx) => {
      btns.forEach((b, i) => b.setAttribute("aria-pressed", i === idx ? "true" : "false"));
      const [v1, v2, story] = data[idx];
      el.querySelector(".op-v1").textContent = v1;
      el.querySelector(".op-v2").textContent = v2;
      el.querySelector(".op-story").textContent = story;
    };
    btns.forEach((b, i) => (b.onclick = () => render(i)));
    render(0);
  }

  /* =====================================================================
     2. SIX DARK-BLUEPRINT INTERACTIVE HERO SIMULATORS
     ===================================================================== */
  const HEROES = {
    pretraining(el, state) {
      const RUNS = {
        chinchilla1b: { nm: "Chinchilla 1B", short: "1B × 20B", act: 1e9, tok: 20e9 },
        smollm2: { nm: "SmolLM2 1.7B", short: "1.7B × 11T", act: 1.7e9, tok: 11e12 },
        llama8b: { nm: "Llama 3 8B", short: "8B × 15.6T", act: 8e9, tok: 15.6e12 },
        dsv3: { nm: "DeepSeek-V3 MoE", short: "37B × 14.8T", act: 37e9, tok: 14.8e12 },
      };
      const GPUS = {
        h100_bf16: { nm: "H100 BF16", tf: 989, rate: 2.5 },
        h100_fp8: { nm: "H100 FP8", tf: 1979, rate: 2.5 },
        b200_bf16: { nm: "B200 BF16", tf: 2250, rate: 4.5 },
        b200_fp8: { nm: "B200 FP8", tf: 4500, rate: 4.5 },
      };
      const r = RUNS[state.run];
      const g = GPUS[state.gpu];
      const gpus = Number(state.cluster);
      const mfu = state.slider / 100;
      const calc = (rk) => {
        const rr = RUNS[rk];
        const flops = 6 * rr.act * rr.tok;
        const hrs = flops / (g.tf * 1e12 * mfu * 3600);
        const days = hrs / gpus / 24;
        const usd = hrs * g.rate;
        return { flops, hrs, days, usd, ratio: rr.tok / rr.act };
      };
      const cur = calc(state.run);
      const timeTxt =
        cur.days < 1
          ? fmtFix(cur.days * 24, 1) + " hours"
          : cur.days < 100
            ? fmtFix(cur.days, 1) + " days"
            : fmt(cur.days, 0) + " days";

      el.querySelector(".hero-big").textContent = fmtUsd(cur.usd);
      el.querySelector(".hero-lab-caption").textContent =
        `${timeTxt} on ${fmt(gpus, 0)}× ${g.nm} (${fmt(cur.hrs, cur.hrs < 100 ? 1 : 0)} GPU-hrs at ${state.slider}% MFU)`;
      el.querySelector(".hero-sub").textContent =
        `${r.nm} performs ${(cur.flops / 1e21).toFixed(cur.flops < 1e21 ? 3 : 1)} × 10²¹ FLOPs (${fmt(cur.ratio, 0)} tokens/active param). At ${state.slider}% MFU, each ${g.nm} sustains ${fmt(g.tf * mfu, 0)} TF/s.`;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="17" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${r.nm.toUpperCase()} &middot; ${g.nm.toUpperCase()}</text>`;
      s += `<text x="${W - px}" y="17" text-anchor="end" style="fill:#53c99b;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${(cur.flops / 1e21).toFixed(cur.flops < 1e21 ? 3 : 1)} ZFLOPs</text>`;

      // Panel 1: Real Chinchilla Loss Contours L(N, D) = 1.69 + 406.4/N^0.34 + 410.7/D^0.28
      const px0 = px + 34, px1 = W - px - 6, py0 = 32, py1 = 196;
      const LX = (logN) => px0 + ((logN - 8.7) / 2.6) * (px1 - px0); // 0.5B .. 200B
      const LY = (logD) => py1 - ((logD - 9.8) / 4.0) * (py1 - py0); // 6B .. 60T
      s += `<rect x="${px0}" y="${py0}" width="${(px1 - px0).toFixed(1)}" height="${py1 - py0}" rx="7" fill="#0b1322" stroke="#243854"/>`;
      [9, 10, 11].forEach((ln) => {
        const x = LX(ln);
        s += `<line x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${py0}" y2="${py1}" stroke="#18273e"/>`;
        s += `<text x="${x.toFixed(1)}" y="${py1 + 13}" text-anchor="middle" style="fill:#8fa3c2;stroke:none;font:600 9.5px JetBrains Mono,monospace">${ln === 9 ? "1B" : ln === 10 ? "10B" : "100B"}</text>`;
      });
      [10, 11, 12, 13].forEach((ld) => {
        const y = LY(ld);
        s += `<line x1="${px0}" x2="${px1}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#18273e"/>`;
        s += `<text x="${(px0 - 5).toFixed(1)}" y="${(y + 3.5).toFixed(1)}" text-anchor="end" style="fill:#8fa3c2;stroke:none;font:600 9.5px JetBrains Mono,monospace">${ld === 10 ? "10B" : ld === 11 ? "100B" : ld === 12 ? "1T" : "10T"}</text>`;
      });
      // Hoffmann et al. Eq. 10 loss level sets L(N, D) = c
      const A = 406.4, B = 410.7, E = 1.69, al = 0.34, be = 0.28;
      [2.55, 2.30, 2.10, 1.95, 1.84].forEach((Lval, li) => {
        const pts = [];
        for (let ln = 8.75; ln <= 11.25; ln += 0.06) {
          const rem = Lval - E - A / Math.pow(10, ln * al);
          if (rem > 0.02) {
            const ld = Math.log10(B / rem) / be;
            if (ld >= 9.85 && ld <= 13.75) pts.push([ln, ld]);
          }
        }
        if (pts.length > 2) s += `<path d="${pth(pts, LX, LY)}" fill="none" stroke="#b695f8" stroke-width="1.2" opacity="${0.34 + li * 0.1}"/>`;
      });
      // Active iso-compute diagonal 6ND = cur.flops
      const isoPts = [];
      for (let ln = 8.75; ln <= 11.25; ln += 0.1) {
        const ld = Math.log10(cur.flops / (6 * Math.pow(10, ln)));
        if (ld >= 9.85 && ld <= 13.75) isoPts.push([ln, ld]);
      }
      if (isoPts.length > 1) s += `<path d="${pth(isoPts, LX, LY)}" fill="none" stroke="#7baaf0" stroke-width="2" stroke-dasharray="4 3"/>`;
      // Chinchilla 20:1 tangent ridge
      s += `<line x1="${LX(8.75).toFixed(1)}" y1="${LY(8.75 + Math.log10(20)).toFixed(1)}" x2="${LX(11.25).toFixed(1)}" y2="${LY(11.25 + Math.log10(20)).toFixed(1)}" stroke="#53c99b" stroke-width="2.2"/>`;
      s += `<text x="${LX(11.15).toFixed(1)}" y="${(LY(11.15 + Math.log10(20)) - 6).toFixed(1)}" text-anchor="end" style="fill:#53c99b;stroke:none;font:700 9.5px JetBrains Mono,monospace">Chinchilla 20:1 tangent</text>`;
      // Plot all 4 runs on the contour surface
      ["chinchilla1b", "smollm2", "llama8b", "dsv3"].forEach((rk) => {
        const rr = RUNS[rk], sel = rk === state.run;
        const rx = LX(Math.log10(rr.act)), ry = LY(Math.log10(rr.tok));
        s += `<circle cx="${rx.toFixed(1)}" cy="${ry.toFixed(1)}" r="${sel ? 6.5 : 4}" fill="${sel ? "#f39c4b" : "#7baaf0"}" stroke="#080d17" stroke-width="1.5"/>`;
        if (sel) s += `<text x="${(rx + (rx > px1 - 80 ? -9 : 9)).toFixed(1)}" y="${(ry + 4).toFixed(1)}" text-anchor="${rx > px1 - 80 ? "end" : "start"}" style="fill:#f39c4b;stroke:none;font:700 10px JetBrains Mono,monospace">${rr.nm}</text>`;
      });
      s += `<text x="${px0 + 6}" y="${py0 + 13}" style="fill:#b695f8;stroke:none;font:600 9.5px JetBrains Mono,monospace">Loss contours L(N,D) = E + A/N^α + B/D^β</text>`;

      // Compact MFU bar
      const y2 = 224, mfuW = (state.slider / 100) * bw;
      s += `<text x="${px}" y="${y2 - 5}" style="fill:#d6e0f0;stroke:none;font:600 10.5px Inter,sans-serif">Sustained MFU (${fmt(g.tf * mfu, 0)} of ${fmt(g.tf, 0)} TF peak)</text>`;
      s += `<text x="${W - px}" y="${y2 - 5}" text-anchor="end" style="fill:#f39c4b;stroke:none;font:600 10.5px JetBrains Mono,monospace">${state.slider}% MFU</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="16" rx="4" fill="#172438" stroke="#2c4466"/>`;
      s += `<rect x="${px}" y="${y2}" width="${mfuW.toFixed(1)}" height="16" rx="4" fill="#f39c4b"/>`;

      const y3 = 264, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3 - 8}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 9.2 : 10.5}px JetBrains Mono,monospace">ALL 4 RUNS AT ${state.slider}% MFU ON ${fmt(gpus, 0)}× ${g.nm.toUpperCase()}</text>`;
      ["chinchilla1b", "smollm2", "llama8b", "dsv3"].forEach((rk, i) => {
        const cm = calc(rk), cx = px + i * (cw + gap), sel = rk === state.run, pad = narrow ? 5 : 8;
        const tStr = cm.days < 1 ? fmtFix(cm.days * 24, 1) + "h" : fmt(cm.days, cm.days < 10 ? 1 : 0) + "d";
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw.toFixed(1)}" height="70" rx="7" fill="${sel ? "#1a2d4a" : "#0e1726"}" stroke="${sel ? "#7baaf0" : "#233550"}" stroke-width="${sel ? 1.8 : 1}"/>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 18}" style="fill:${sel ? "#fff" : "#a8b9d4"};stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${RUNS[rk].short}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 39}" style="fill:#f39c4b;stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${fmtUsd(cm.usd)}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 58}" style="fill:#53c99b;stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${tStr} &middot; ${fmt(cm.ratio, 0)}×</text>`;
      });
      svg.innerHTML = s;
    },

    optimizers(el, state) {
      const kappa = state.slider;
      const deg = Number(state.rot);
      const rad = (deg * Math.PI) / 180;
      const cosT = Math.cos(rad), sinT = Math.sin(rad);
      const toWorld = (v, u) => [v * cosT - u * sinT, v * sinT + u * cosT];
      const toEig = (x, y) => [x * cosT + y * sinT, -x * sinT + y * cosT];
      const lossAt = (x, y) => {
        const [v, u] = toEig(x, y);
        return 0.5 * (v * v + kappa * u * u);
      };
      const gradAt = (x, y) => {
        const [v, u] = toEig(x, y);
        return toWorld(v, kappa * u);
      };
      const w0 = toWorld(-1.05, 0.28);
      const NSTEPS = 35;

      const sim = (kind) => {
        let [x, y] = w0;
        let mx = 0, my = 0, vx = 0, vy = 0;
        const pts = [[x, y]];
        let hitStep = null;
        for (let t = 1; t <= NSTEPS; t++) {
          const [gx, gy] = gradAt(x, y);
          if (kind === "sgd") {
            const lr = 1.75 / kappa;
            x -= lr * gx;
            y -= lr * gy;
          } else if (kind === "adamw") {
            const b1 = 0.65, b2 = 0.85, lr = 0.13, eps = 1e-4;
            mx = b1 * mx + (1 - b1) * gx;
            my = b1 * my + (1 - b1) * gy;
            vx = b2 * vx + (1 - b2) * gx * gx;
            vy = b2 * vy + (1 - b2) * gy * gy;
            const mxh = mx / (1 - b1 ** t), myh = my / (1 - b1 ** t);
            const vxh = vx / (1 - b2 ** t), vyh = vy / (1 - b2 ** t);
            x -= lr * (mxh / (Math.sqrt(vxh) + eps));
            y -= lr * (myh / (Math.sqrt(vyh) + eps));
          } else if (kind === "soap") {
            const [gv, gu] = toEig(gx, gy);
            const b1 = 0.65, b2 = 0.85, lr = 0.13, eps = 1e-4;
            mx = b1 * mx + (1 - b1) * gv;
            my = b1 * my + (1 - b1) * gu;
            vx = b2 * vx + (1 - b2) * gv * gv;
            vy = b2 * vy + (1 - b2) * gu * gu;
            const mvh = mx / (1 - b1 ** t), muh = my / (1 - b1 ** t);
            const vvh = vx / (1 - b2 ** t), vuh = vy / (1 - b2 ** t);
            const [dx, dy] = toWorld(lr * (mvh / (Math.sqrt(vvh) + eps)), lr * (muh / (Math.sqrt(vuh) + eps)));
            x -= dx;
            y -= dy;
          } else {
            const [gv, gu] = toEig(gx, gy);
            const b1 = 0.55;
            mx = b1 * mx + (1 - b1) * gv;
            my = b1 * my + (1 - b1) * gu;
            const stepV = Math.tanh(mx * 1.4) * 0.125;
            const stepU = Math.tanh((my / Math.sqrt(kappa)) * 1.4) * 0.125;
            const [dx, dy] = toWorld(stepV, stepU);
            x -= dx;
            y -= dy;
          }
          x = Math.max(-1.4, Math.min(1.4, x));
          y = Math.max(-1.1, Math.min(1.1, y));
          pts.push([x, y]);
          if (hitStep === null && lossAt(x, y) < 0.025) hitStep = t;
        }
        return { pts, finalLoss: lossAt(x, y), hitStep };
      };

      const META = {
        sgd: { nm: "SGD", short: "SGD", mem: "8 B/p", col: "#f39c4b", note: "No preconditioning: step size is capped by 2/κ, causing steep-wall bounce." },
        adamw: { nm: "AdamW", short: "AdamW", mem: "16 B/p", col: "#7baaf0", note: deg === 0 ? "Axis-aligned (0°): diagonal 1/√v matches the Hessian axes cleanly." : `Rotated (${deg}°): diagonal 1/√v cannot decouple x and y, causing curved drift.` },
        muon: { nm: "Muon (Polar)", short: "Muon", mem: "~12.4 B/p", col: "#53c99b", note: "Orthogonal polar update UVᵀ equalizes eigen-directions at any rotation while dropping v." },
        soap: { nm: "SOAP (Eigenbasis)", short: "SOAP", mem: "16+ B/p*", col: "#b695f8", note: "Runs Adam inside the rotated Kronecker eigenbasis (invariant to rotation θ)." },
      };
      const sims = { sgd: sim("sgd"), adamw: sim("adamw"), muon: sim("muon"), soap: sim("soap") };
      const cur = sims[state.opt], meta = META[state.opt];

      el.querySelector(".hero-big").textContent = cur.hitStep ? `${cur.hitStep} steps` : `>${NSTEPS} steps`;
      el.querySelector(".hero-lab-caption").textContent = `${meta.nm} · κ=${kappa}, θ=${deg}° · final L=${fmtFix(cur.finalLoss, 3)} · ${meta.mem} static state`;
      el.querySelector(".hero-sub").textContent = meta.note;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      const vx0 = px, vy0 = 26, vw = bw, vh = 212;
      const cx0 = vx0 + vw * 0.54, cy0 = vy0 + vh * 0.50;
      const scale = Math.min(vw / 2.8, vh / 1.9);
      const WX = (x) => cx0 + x * scale;
      const WY = (y) => cy0 - y * scale;

      let s = "";
      s += `<text x="${px}" y="17" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${meta.nm.toUpperCase()} &middot; κ=${kappa} &middot; θ=${deg}°</text>`;
      s += `<text x="${W - px}" y="17" text-anchor="end" style="fill:${cur.hitStep && cur.hitStep <= 20 ? "#53c99b" : "#f39c4b"};stroke:none;font:700 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.hitStep ? "CONVERGED @ " + cur.hitStep : "STILL OSCILLATING"}</text>`;

      s += `<rect x="${vx0}" y="${vy0}" width="${vw.toFixed(1)}" height="${vh}" rx="8" fill="#0b1322" stroke="#243854"/>`;
      s += `<line x1="${vx0}" x2="${vx0 + vw}" y1="${cy0.toFixed(1)}" y2="${cy0.toFixed(1)}" stroke="#1c2c44" stroke-dasharray="3 3"/>`;
      s += `<line x1="${cx0.toFixed(1)}" x2="${cx0.toFixed(1)}" y1="${vy0}" y2="${vy0 + vh}" stroke="#1c2c44" stroke-dasharray="3 3"/>`;

      [0.06, 0.22, 0.55, 1.15, 2.2].forEach((cVal, ci) => {
        const rv = Math.sqrt(2 * cVal), ru = Math.sqrt((2 * cVal) / kappa);
        let dStr = "";
        for (let a = 0; a <= 48; a++) {
          const ang = (a / 48) * Math.PI * 2;
          const [wx, wy] = toWorld(rv * Math.cos(ang), ru * Math.sin(ang));
          const sx = Math.max(vx0 + 2, Math.min(vx0 + vw - 2, WX(wx)));
          const sy = Math.max(vy0 + 2, Math.min(vy0 + vh - 2, WY(wy)));
          dStr += (a ? "L" : "M") + sx.toFixed(1) + "," + sy.toFixed(1);
        }
        s += `<path d="${dStr}Z" fill="none" stroke="#b695f8" stroke-width="${ci === 0 ? 1.3 : 1}" opacity="${0.45 - ci * 0.06}"/>`;
      });

      if (state.opt !== "sgd") {
        const sgdPath = sims.sgd.pts.map(([x, y], i) => (i ? "L" : "M") + WX(x).toFixed(1) + "," + WY(y).toFixed(1)).join("");
        s += `<path d="${sgdPath}" fill="none" stroke="#f39c4b" stroke-width="1.4" stroke-dasharray="3 3" opacity="0.52"/>`;
      }

      const actPath = cur.pts.map(([x, y], i) => (i ? "L" : "M") + WX(x).toFixed(1) + "," + WY(y).toFixed(1)).join("");
      s += `<path d="${actPath}" fill="none" stroke="${meta.col}" stroke-width="2.6" stroke-linejoin="round"/>`;
      cur.pts.forEach(([x, y], i) => {
        if (i === 0 || i === cur.pts.length - 1 || i % 3 === 0) {
          s += `<circle cx="${WX(x).toFixed(1)}" cy="${WY(y).toFixed(1)}" r="${i === 0 ? 4.5 : i === cur.pts.length - 1 ? 5 : 2.3}" fill="${i === 0 ? "#ffffff" : meta.col}" stroke="#080d17" stroke-width="1.2"/>`;
        }
      });

      s += `<circle cx="${cx0.toFixed(1)}" cy="${cy0.toFixed(1)}" r="5" fill="#53c99b" stroke="#080d17" stroke-width="1.6"/>`;
      s += `<text x="${(cx0 + 8).toFixed(1)}" y="${(cy0 + 4).toFixed(1)}" style="fill:#53c99b;stroke:none;font:700 10px JetBrains Mono,monospace">w* (min)</text>`;
      s += `<text x="${(WX(w0[0]) + 6).toFixed(1)}" y="${(WY(w0[1]) - 6).toFixed(1)}" style="fill:#e8eef7;stroke:none;font:600 10px JetBrains Mono,monospace">w₀</text>`;

      const y3 = 264, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3 - 8}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">CONVERGENCE (L &lt; 0.025) &amp; STATIC STATE AT κ=${kappa}, θ=${deg}°</text>`;
      ["sgd", "adamw", "muon", "soap"].forEach((k, i) => {
        const sm = sims[k], mm = META[k], cx = px + i * (cw + gap), sel = k === state.opt, pad = narrow ? 5 : 8;
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw.toFixed(1)}" height="70" rx="7" fill="${sel ? "#1a2d4a" : "#0e1726"}" stroke="${sel ? mm.col : "#233550"}" stroke-width="${sel ? 1.8 : 1}"/>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 18}" style="fill:${sel ? "#fff" : "#a8b9d4"};stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${mm.short}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 39}" style="fill:${sm.hitStep ? "#53c99b" : "#f39c4b"};stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${sm.hitStep ? sm.hitStep + " st" : ">" + NSTEPS + " st"}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 58}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 8.5 : 10}px JetBrains Mono,monospace">${mm.mem}</text>`;
      });
      svg.innerHTML = s;
    },

    tokenizers(el, state) {
      const SAMPLES = {
        prose: {
          text: "In order to scale open pretraining, teams filter noisy web text.",
          bytes: 64,
          bpe50: ["In", " order", " to", " scale", " open", " pre", "train", "ing", ",", " teams", " filter", " nois", "y", " web", " text", "."],
          bpe128: ["In", " order", " to", " scale", " open", " pretraining", ",", " teams", " filter", " noisy", " web", " text", "."],
          superbpe: ["In order to", " scale", " open pretraining", ",", " teams filter", " noisy web", " text."],
          blt: ["In order ", "to scale ", "open ", "pretraining, ", "teams ", "filter ", "noisy ", "web text."],
        },
        code: {
          text: "for i in range(65536): loss += cross_entropy(logits[i], y[i])",
          bytes: 61,
          bpe50: ["for", " i", " in", " range", "(", "655", "36", "):", " loss", " +=", " cross", "_", "ent", "ropy", "(", "log", "its", "[", "i", "],", " y", "[", "i", "])"],
          bpe128: ["for", " i", " in", " range", "(", "655", "36", "):", " loss", " +=", " cross", "_entropy", "(", "logits", "[", "i", "],", " y", "[", "i", "])"],
          superbpe: ["for i in range(", "65536", "):", " loss +=", " cross_entropy(", "logits[i],", " y[i])"],
          blt: ["for i in range(", "65", "536", "): ", "loss += ", "cross_entropy(", "logits", "[i], ", "y[i])"],
        },
        math: {
          text: "C = 6 * 37,000,000,000 * 14.8e12 = 3.2856e24 FLOPs",
          bytes: 50,
          bpe50: ["C", " =", " 6", " *", " 37", ",", "000", ",", "000", ",", "000", " *", " 14", ".", "8", "e", "12", " =", " 3", ".", "285", "6", "e", "24", " FL", "OP", "s"],
          bpe128: ["C", " =", " 6", " *", " 37", ",", "000", ",", "000", ",", "000", " *", " 14", ".", "8", "e", "12", " =", " 3", ".", "285", "6", "e", "24", " FLOPs"],
          superbpe: ["C = 6 *", " 37,000,000,000", " * 14.8e12", " = 3.2856", "e24 FLOPs"],
          blt: ["C = ", "6 * ", "37,", "000,000,000 ", "* 14.", "8e12 = ", "3.28", "56e24 ", "FLOPs"],
        },
        multi: {
          text: "Open weights · オープンウェイト · 开放权重",
          bytes: 56,
          bpe50: ["Open", " weights", " ·", " オ", "ー", "プ", "ン", "ウ", "ェ", "イ", "ト", " ·", " 开", "放", "权", "重", "(×2 byte splits)"],
          bpe128: ["Open", " weights", " ·", " オープン", "ウェイト", " ·", " 开放", "权重"],
          superbpe: ["Open weights", " · ", "オープンウェイト", " · ", "开放权重"],
          blt: ["Open weights ", "· ", "オープン", "ウェイト ", "· ", "开放", "权重"],
        },
      };
      const smp = SAMPLES[state.sample];
      const pieces = state.scheme === "bytes" ? Array.from(smp.text) : smp[state.scheme];
      const count = state.scheme === "bytes" ? smp.bytes : pieces.length;
      const baseCount = smp.bpe50.length;
      const bpt = smp.bytes / count;
      const attnPct = Math.pow(count / baseCount, 2) * 100;

      el.querySelector(".hero-big").textContent = `${count} pieces`;
      el.querySelector(".hero-lab-caption").textContent = `${fmtFix(bpt, 2)} bytes/piece · ${fmt(attnPct, attnPct < 10 ? 1 : 0)}% of 50k BPE quadratic attention FLOPs`;
      el.querySelector(".hero-sub").textContent = `Input holds ${smp.bytes} UTF-8 bytes. Compared with 50k BPE (${baseCount} tokens), this scheme emits ${count} positions—scaling attention work by (${count}/${baseCount})² = ${fmtFix(attnPct / 100, 2)}×.`;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${state.sample.toUpperCase()} (${smp.bytes} UTF-8 BYTES)</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" style="fill:#53c99b;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${fmtFix(bpt, 2)} B/PIECE</text>`;

      [["bytes", "Raw UTF-8 bytes", smp.bytes], ["bpe50", "50k BPE", smp.bpe50.length], ["bpe128", "128k BPE", smp.bpe128.length], ["superbpe", "SuperBPE 200k", smp.superbpe.length], ["blt", "BLT Patches", smp.blt.length]].forEach(([k, lbl, c], i) => {
        const y = 42 + i * 48, sel = k === state.scheme, wBar = Math.max(8, (c / smp.bytes) * (bw * 0.72)), aRatio = Math.pow(c / baseCount, 2);
        s += `<text x="${px}" y="${y}" style="fill:${sel ? "#ffffff" : "#9eb2cc"};stroke:none;font:${sel ? 700 : 500} ${narrow ? 10.5 : 11.5}px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y}" text-anchor="end" style="fill:${sel ? "#f39c4b" : "#8fa4c2"};stroke:none;font:600 ${narrow ? 10 : 11}px JetBrains Mono,monospace">${c} pos &middot; ${aRatio < 10 ? fmtFix(aRatio, 2) : fmt(aRatio, 0)}× L²</text>`;
        s += `<rect x="${px}" y="${y + 6}" width="${bw.toFixed(1)}" height="18" rx="4" fill="#131e30"/>`;
        s += `<rect x="${px}" y="${y + 6}" width="${wBar.toFixed(1)}" height="18" rx="4" fill="${sel ? "#53c99b" : "#7baaf0"}" opacity="${sel ? 1 : 0.45}"/>`;
      });
      svg.innerHTML = s;

      const chipsEl = el.querySelector(".hero-chips");
      const palette = ["#7baaf0", "#53c99b", "#f39c4b", "#b695f8"];
      const shown = pieces.slice(0, 36);
      chipsEl.innerHTML =
        shown.map((tok, i) => `<span style="background:${palette[i % palette.length]}">${esc(tok.replace(/ /g, "·"))}</span>`).join("") +
        (pieces.length > 36 ? `<span style="background:#263854;color:#dbe7f7">+${pieces.length - 36} more</span>` : "");
    },

    "attention-and-kernels"(el, state) {
      const GENS = {
        std: { nm: "Standard Attn (A100)", gpu: "A100", peak: 312, speed: 45, tiled: false, note: "Writes S×S scores to HBM; memory-bandwidth starved." },
        fa1: { nm: "FlashAttention-1 (A100)", gpu: "A100", peak: 312, speed: 130, tiled: true, note: "Online softmax in SRAM cuts HBM attention memory to O(S)." },
        fa2: { nm: "FlashAttention-2 (A100)", gpu: "A100", peak: 312, speed: 220, tiled: true, note: "Sequence-length parallelism and better warp partitioning (~70% peak)." },
        fa3: { nm: "FlashAttention-3 (H100)", gpu: "H100", peak: 989, speed: 740, tiled: true, note: "Hopper TMA async copy + warp specialization (75% BF16 peak; 1.2 PF FP8)." },
        fa4: { nm: "FlashAttention-4 (B200)", gpu: "B200", peak: 2250, speed: 1613, tiled: true, note: "Blackwell TMEM async pipelines solve softmax bottleneck (71% BF16 peak)." },
      };
      const cur = GENS[state.gen], S = state.slider * 1024, util = (cur.speed / cur.peak) * 100;
      const stdGib = (32 * S * S * 2) / 2 ** 30, faGib = (32 * S * 128 * 2 * 2) / 2 ** 30, activeMem = cur.tiled ? faGib : stdGib;

      el.querySelector(".hero-big").textContent = `${fmt(cur.speed, 0)} TF/s`;
      el.querySelector(".hero-lab-caption").textContent = `${fmtFix(util, 0)}% of ${cur.gpu} BF16 peak · HBM score buffer @ ${state.slider}K: ${activeMem >= 1 ? fmtFix(activeMem, 1) + " GiB" : fmtFix(activeMem * 1024, 0) + " MiB"}`;
      el.querySelector(".hero-sub").textContent = `${cur.nm}: ${cur.note} At S = ${fmt(S, 0)}, naive O(S²) scores need ${fmtFix(stdGib, 1)} GiB vs. ${fmtFix(faGib * 1024, 0)} MiB tiled.`;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="17" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.nm.toUpperCase()} &middot; S = ${state.slider}K</text>`;
      s += `<text x="${W - px}" y="17" text-anchor="end" style="fill:${cur.tiled ? "#53c99b" : "#e06678"};stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.tiled ? "O(S) SRAM TILED" : "O(S²) HBM WALL"}</text>`;

      // Panel 1: GPU Memory Hierarchy (HBM slow <-> On-chip SRAM fast)
      const hY = 28, hH = 58;
      s += `<rect x="${px}" y="${hY}" width="${(bw * 0.43).toFixed(1)}" height="${hH}" rx="7" fill="#0d1728" stroke="${cur.tiled ? "#2d4566" : "#e06678"}" stroke-width="1.4"/>`;
      s += `<text x="${(px + 9).toFixed(1)}" y="${hY + 18}" style="fill:${cur.tiled ? "#9eb0cc" : "#ff9aa8"};stroke:none;font:700 10px JetBrains Mono,monospace">OFF-CHIP HBM (80 GB)</text>`;
      s += `<text x="${(px + 9).toFixed(1)}" y="${hY + 34}" style="fill:#d6e0f0;stroke:none;font:500 9.5px Inter,sans-serif">${cur.tiled ? "Only Q, K, V, O + O(S) stats" : "Writes full S×S matrix!"}</text>`;
      s += `<text x="${(px + 9).toFixed(1)}" y="${hY + 49}" style="fill:${cur.tiled ? "#53c99b" : "#e06678"};stroke:none;font:700 9.5px JetBrains Mono,monospace">${activeMem >= 1 ? fmtFix(activeMem, 1) + " GiB" : fmtFix(activeMem * 1024, 0) + " MiB"} @ ${state.slider}K</text>`;
      const midL = px + bw * 0.43, midR = px + bw * 0.55;
      s += `<line x1="${(midL + 4).toFixed(1)}" x2="${(midR - 4).toFixed(1)}" y1="${hY + 29}" y2="${hY + 29}" stroke="${cur.tiled ? "#53c99b" : "#e06678"}" stroke-width="2" stroke-dasharray="${cur.tiled ? "" : "3 2"}"/>`;
      s += `<text x="${((midL + midR) / 2).toFixed(1)}" y="${hY + 22}" text-anchor="middle" style="fill:#9eb0cc;stroke:none;font:600 8.5px JetBrains Mono,monospace">${cur.tiled ? "tiles" : "S² I/O"}</text>`;
      s += `<rect x="${midR.toFixed(1)}" y="${hY}" width="${(bw * 0.45).toFixed(1)}" height="${hH}" rx="7" fill="${cur.tiled ? "#102826" : "#141f31"}" stroke="${cur.tiled ? "#53c99b" : "#2d4566"}" stroke-width="1.4"/>`;
      s += `<text x="${(midR + 9).toFixed(1)}" y="${hY + 18}" style="fill:#53c99b;stroke:none;font:700 10px JetBrains Mono,monospace">ON-CHIP SRAM (20+ TB/s)</text>`;
      s += `<text x="${(midR + 9).toFixed(1)}" y="${hY + 34}" style="fill:#d6e0f0;stroke:none;font:500 9.5px Inter,sans-serif">${cur.tiled ? "Online softmax (m, l) per tile" : "Unused for full-row softmax"}</text>`;
      s += `<text x="${(midR + 9).toFixed(1)}" y="${hY + 49}" style="fill:#7baaf0;stroke:none;font:600 9.5px JetBrains Mono,monospace">${cur.tiled ? "Exact math · zero S² spill" : "Tensor Cores starve on HBM"}</text>`;

      const y1 = 116, bh = 26, uW = (util / 100) * bw;
      s += `<text x="${px}" y="${y1 - 7}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10 : 11.5}px Inter,sans-serif">1. Achieved BF16 speed vs. ${cur.gpu} peak (${fmt(cur.peak, 0)} TF/s)</text>`;
      s += `<text x="${W - px}" y="${y1 - 7}" text-anchor="end" style="fill:#53c99b;stroke:none;font:600 ${narrow ? 10 : 11}px JetBrains Mono,monospace">${fmtFix(util, 0)}% peak</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y1}" width="${Math.max(6, uW).toFixed(1)}" height="${bh}" rx="6" fill="${cur.tiled ? "#53c99b" : "#e06678"}"/>`;
      s += `<text x="${(px + 10).toFixed(1)}" y="${y1 + 17}" style="fill:#080d17;stroke:none;font:700 10.5px JetBrains Mono,monospace">${fmt(cur.speed, 0)} TF/s</text>`;

      const y2 = 176, logW = (gib) => Math.max(8, ((Math.log10(Math.max(0.01, gib)) + 2) / 4.5) * bw);
      s += `<text x="${px}" y="${y2 - 7}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10 : 11.5}px Inter,sans-serif">2. Attention HBM memory @ ${state.slider}K (log scale: 32 heads, BF16)</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="16" rx="4" fill="#141f31"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.min(bw, logW(stdGib)).toFixed(1)}" height="16" rx="4" fill="#e06678"/>`;
      s += `<text x="${W - px}" y="${y2 + 12}" text-anchor="end" style="fill:#ffbfc7;stroke:none;font:600 10px JetBrains Mono,monospace">Naive O(S²): ${fmtFix(stdGib, 1)} GiB</text>`;
      s += `<rect x="${px}" y="${y2 + 22}" width="${bw.toFixed(1)}" height="16" rx="4" fill="#141f31"/>`;
      s += `<rect x="${px}" y="${y2 + 22}" width="${Math.min(bw, logW(faGib)).toFixed(1)}" height="16" rx="4" fill="#7baaf0"/>`;
      s += `<text x="${W - px}" y="${y2 + 34}" text-anchor="end" style="fill:#c9e1ff;stroke:none;font:600 10px JetBrains Mono,monospace">Flash O(S): ${fmtFix(faGib * 1024, 0)} MiB</text>`;

      const y3 = 264, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3 - 8}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 9.2 : 10.5}px JetBrains Mono,monospace">FLASHATTENTION 1 → 4 SCALING (BF16 FORWARD)</text>`;
      ["fa1", "fa2", "fa3", "fa4"].forEach((k, i) => {
        const g = GENS[k], cx = px + i * (cw + gap), sel = k === state.gen, pad = narrow ? 5 : 8;
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw.toFixed(1)}" height="70" rx="7" fill="${sel ? "#1a2d4a" : "#0e1726"}" stroke="${sel ? "#7baaf0" : "#233550"}" stroke-width="${sel ? 1.8 : 1}"/>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 18}" style="fill:${sel ? "#fff" : "#a8b9d4"};stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">FA-${i + 1} (${g.gpu})</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 39}" style="fill:#53c99b;stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${fmt(g.speed, 0)} TF</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 58}" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${Math.round((g.speed / g.peak) * 100)}% peak</text>`;
      });
      svg.innerHTML = s;
    },

    "post-training-and-personal-llms"(el, state) {
      const STAGES = {
        sft: { nm: "Full SFT", polB: 4, extraB: 0, optB: 12, usdPerK8b: 3.5, desc: "Policy weights + gradients + AdamW state; single forward/backward pass per trace." },
        dpo: { nm: "DPO / KTO", polB: 4, extraB: 2, optB: 12, usdPerK8b: 6.0, desc: "Policy + frozen BF16 reference model; no reward model or rollouts." },
        grpo: { nm: "GRPO / DAPO", polB: 4, extraB: 2, optB: 12, usdPerK8b: 140.0, desc: "Deletes Value Critic; heavy rollout generation (G=8–16 traces/prompt)." },
        ppo: { nm: "Classic PPO", polB: 4, extraB: 20, optB: 12, usdPerK8b: 190.0, desc: "Four models in memory: Policy + Reference + Reward + trainable Value Critic." },
        qlora: { nm: "QLoRA Personal", polB: 0.55, extraB: 0, optB: 0.08, usdPerK8b: 0.85, desc: "4-bit frozen NF4 base (0.5 B/p) + rank-16 trainable adapters (<1% weights)." },
      };
      const st = STAGES[state.stage], N = Number(state.scale), kEx = state.slider;
      const calc = (sk) => {
        const o = STAGES[sk];
        return { vram: N * (o.polB + o.extraB + o.optB), cost: o.usdPerK8b * (N / 8) * kEx, pol: N * o.polB, extra: N * o.extraB, opt: N * o.optB };
      };
      const cur = calc(state.stage);

      el.querySelector(".hero-big").textContent = `${fmtFix(cur.vram, cur.vram < 20 ? 1 : 0)} GB`;
      el.querySelector(".hero-lab-caption").textContent = `static model + optimizer VRAM · illustrative ${fmtUsd(cur.cost)} for ${kEx}k prompts on ${N}B`;
      el.querySelector(".hero-sub").textContent = `${st.nm} on ${N}B: ${st.desc} Needs ${Math.ceil(cur.vram / 64)}× 80 GB GPU${Math.ceil(cur.vram / 64) === 1 ? "" : "s"} (or ${cur.vram <= 10 ? "a single 16 GB laptop/4090" : cur.vram <= 24 ? "a single 24 GB RTX 4090" : "multi-GPU sharding"}).`;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="17" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${st.nm.toUpperCase()} &middot; ${N}B &middot; ${kEx}K EXAMPLES</text>`;
      s += `<text x="${W - px}" y="17" text-anchor="end" style="fill:${cur.vram <= 24 ? "#53c99b" : "#f39c4b"};stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.vram <= 24 ? "SINGLE CONSUMER GPU" : Math.ceil(cur.vram / 64) + "× 80 GB H100s"}</text>`;

      // Panel 1: Model-slots architecture visual (which models live in VRAM!)
      const SLOTS = {
        sft: [["Policy (train)", "#7baaf0", true]],
        dpo: [["Policy (train)", "#7baaf0", true], ["Ref (frozen)", "#b695f8", false]],
        grpo: [["Policy (train)", "#7baaf0", true], ["Ref (frozen)", "#b695f8", false], ["Verifier (code)", "#53c99b", false]],
        ppo: [["Policy (train)", "#7baaf0", true], ["Ref (frozen)", "#b695f8", false], ["Reward (frozen)", "#f39c4b", false], ["Critic (train!)", "#e06678", true]],
        qlora: [["4-bit Base (frozen)", "#355078", false], ["Rank-16 LoRA (0.5%)", "#53c99b", true]],
      }[state.stage];
      const slY = 30, slGap = 6, slW = (bw - slGap * (SLOTS.length - 1)) / SLOTS.length;
      SLOTS.forEach(([nm, col, tr], i) => {
        const sx = px + i * (slW + slGap);
        s += `<rect x="${sx.toFixed(1)}" y="${slY}" width="${slW.toFixed(1)}" height="44" rx="6" fill="#0d1728" stroke="${col}" stroke-width="${tr ? 1.8 : 1.1}"/>`;
        s += `<text x="${(sx + slW / 2).toFixed(1)}" y="${slY + 20}" text-anchor="middle" style="fill:#e8eef7;stroke:none;font:700 ${narrow ? 8.5 : 9.8}px JetBrains Mono,monospace">${nm}</text>`;
        s += `<text x="${(sx + slW / 2).toFixed(1)}" y="${slY + 35}" text-anchor="middle" style="fill:${col};stroke:none;font:600 8.5px JetBrains Mono,monospace">${tr ? "optimizer state" : "inference only"}</text>`;
      });

      const maxV = N * 34, y1 = 104, bh = 28;
      s += `<text x="${px}" y="${y1 - 7}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10 : 11.5}px Inter,sans-serif">1. Static VRAM breakdown vs. PPO 4-model footprint (${fmt(maxV, 0)} GB)</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      let xOff = px;
      [[cur.pol, "#7baaf0", "Policy"], [cur.extra, "#b695f8", "Ref/Critic"], [cur.opt, "#53c99b", "Opt"]].forEach(([val, col, lbl]) => {
        if (val <= 0) return;
        const sw = Math.max(4, (val / maxV) * bw);
        s += `<rect x="${xOff.toFixed(1)}" y="${y1}" width="${sw.toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (sw > 46) s += `<text x="${(xOff + sw / 2).toFixed(1)}" y="${y1 + 18}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        xOff += sw + 1;
      });
      const x80 = px + (80 / maxV) * bw;
      if (x80 < W - px - 10) {
        s += `<line x1="${x80.toFixed(1)}" x2="${x80.toFixed(1)}" y1="${y1 - 4}" y2="${y1 + bh + 4}" stroke="#f39c4b" stroke-width="2" stroke-dasharray="3 2"/>`;
        s += `<text x="${(x80 + 4).toFixed(1)}" y="${y1 + bh + 15}" style="fill:#f39c4b;stroke:none;font:600 9.5px JetBrains Mono,monospace">1× H100 (80 GB)</text>`;
      }

      const y2 = 176, logC = (usd) => Math.max(8, (Math.log10(Math.max(1, usd)) / 5.2) * bw);
      s += `<text x="${px}" y="${y2 - 7}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10 : 11.5}px Inter,sans-serif">2. Illustrative compute cost for ${kEx}k prompts (log scale: $1 – $100k+)</text>`;
      s += `<text x="${W - px}" y="${y2 - 7}" text-anchor="end" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 10 : 11}px JetBrains Mono,monospace">${fmtUsd(cur.cost)}</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="24" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.min(bw, logC(cur.cost)).toFixed(1)}" height="24" rx="6" fill="#f39c4b"/>`;

      const y3 = 264, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3 - 8}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 9.2 : 10.5}px JetBrains Mono,monospace">POST-TRAINING LADDER ON ${N}B (${kEx}K PROMPTS)</text>`;
      ["qlora", "sft", "grpo", "ppo"].forEach((k, i) => {
        const cm = calc(k), cx = px + i * (cw + gap), sel = k === state.stage, pad = narrow ? 5 : 8;
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw.toFixed(1)}" height="70" rx="7" fill="${sel ? "#1a2d4a" : "#0e1726"}" stroke="${sel ? "#7baaf0" : "#233550"}" stroke-width="${sel ? 1.8 : 1}"/>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 18}" style="fill:${sel ? "#fff" : "#a8b9d4"};stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${STAGES[k].nm}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 39}" style="fill:#53c99b;stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${fmtFix(cm.vram, cm.vram < 20 ? 1 : 0)} GB</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 58}" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${fmtUsd(cm.cost)}</text>`;
      });
      svg.innerHTML = s;
    },

    "how-to-pretrain-your-dragon"(el, state) {
      const CHASSIS = {
        hatchling42: { nm: "42M Hatchling", short: "42M", N: 42612736, muonN: 34209792, linearN: 42598400, L: 12, d: 512, V: 16384 },
        dragon85: { nm: "85M Dragon", short: "85M", N: 84562176, muonN: 71958528, linearN: 84541440, L: 12, d: 768, V: 16384 },
        elder124: { nm: "124M Elder", short: "124M", N: 123883776, muonN: 85229568, linearN: 123863040, L: 12, d: 768, V: 50304 },
        trap250: { nm: "250M OOM Trap", short: "250M", N: 254450944, muonN: 202899456, linearN: 254410752, L: 18, d: 1024, V: 50304 },
      };
      const S = state.slider, B = 8;
      const isMuon = state.opt === "muon", isSel = state.ckpt === "sel";
      const calc = (ck) => {
        const ch = CHASSIS[ck];
        const adamN = ch.N - ch.muonN;
        const staticGb = isMuon ? (ch.muonN * 12 + adamN * 16) / 1e9 : (ch.N * 16) / 1e9;
        const actGb = isSel ? (ch.L * B * S * ch.d * 2 + 34 * B * S * ch.d) / 1e9 : (ch.L * 34 * B * S * ch.d) / 1e9;
        const logitsGb = (B * S * ch.V * 8) / 1e9;
        const ovhGb = 0.65;
        const peakGb = staticGb + actGb + logitsGb + ovhGb;
        const flopsPerTok = 6 * ch.linearN + 12 * ch.L * ch.d * S;
        const effFlopsPerTok = flopsPerTok * (isSel ? 1.15 : 1.0);
        const tokPerSec = 18e12 / effFlopsPerTok;
        const chinHrs = (20 * ch.N) / tokPerSec / 3600;
        return { ch, staticGb, actGb, logitsGb, ovhGb, peakGb, tokPerSec, chinHrs, oom: peakGb > 8.0 };
      };
      const cur = calc(state.size);

      el.querySelector(".hero-big").textContent = `${fmtFix(cur.peakGb, 2)} GB`;
      el.querySelector(".hero-lab-caption").textContent =
        cur.oom
          ? `OOM by +${fmtFix(cur.peakGb - 8.0, 2)} GB past 8.0 GB wall · ${fmt(cur.tokPerSec / 1000, 1)}k tok/s`
          : `FITS inside 8.0 GB (+${fmtFix(8.0 - cur.peakGb, 2)} GB free) · ${fmt(cur.tokPerSec / 1000, 1)}k tok/s (~${fmtFix(cur.chinHrs, 1)}h Chinchilla)`;
      el.querySelector(".hero-sub").textContent =
        `${cur.ch.nm} (${fmt(cur.ch.N / 1e6, 1)}M params, B=${B}, S=${S}): ${fmtFix(cur.staticGb, 2)} GB static + ${fmtFix(cur.actGb, 2)} GB activations + ${fmtFix(cur.logitsGb, 2)} GB unchunked logits + 0.65 GB runtime.`;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="17" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.ch.nm.toUpperCase()} &middot; ${isMuon ? "HYBRID MUON" : "ADAMW"} &middot; S=${S}</text>`;
      s += `<text x="${W - px}" y="17" text-anchor="end" style="fill:${cur.oom ? "#e06678" : "#53c99b"};stroke:none;font:700 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.oom ? "EXCEEDS 8.0 GB!" : "FITS 8.0 GB GPU"}</text>`;

      // Pipeline diagram showing Dragon forward/backward flow
      const pY = 28, pGap = 5, pW = (bw - pGap * 3) / 4;
      [
        ["1. uint16 Emb", `V=${cur.ch.V / 1024}K tied`, "#b695f8"],
        ["2. " + cur.ch.L + "× Blocks", isSel ? "Ckpt (save inputs)" : "Save all acts", "#53c99b"],
        ["3. GQA + SwiGLU", isMuon ? "Muon 12B/p" : "AdamW 16B/p", "#7baaf0"],
        ["4. LM Head", "Logits [B,S,V]", "#f39c4b"],
      ].forEach(([t1, t2, col], i) => {
        const bx = px + i * (pW + pGap);
        s += `<rect x="${bx.toFixed(1)}" y="${pY}" width="${pW.toFixed(1)}" height="42" rx="6" fill="#0d1728" stroke="${col}" stroke-width="1.2"/>`;
        s += `<text x="${(bx + pW / 2).toFixed(1)}" y="${pY + 18}" text-anchor="middle" style="fill:#e8eef7;stroke:none;font:700 ${narrow ? 8 : 9.5}px JetBrains Mono,monospace">${t1}</text>`;
        s += `<text x="${(bx + pW / 2).toFixed(1)}" y="${pY + 33}" text-anchor="middle" style="fill:${col};stroke:none;font:600 ${narrow ? 7.5 : 8.8}px JetBrains Mono,monospace">${t2}</text>`;
      });

      const maxG = Math.max(9.0, cur.peakGb * 1.08);
      const y1 = 102, bh = 32;
      s += `<text x="${px}" y="${y1 - 7}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10 : 11.5}px Inter,sans-serif">1. Peak GPU VRAM breakdown vs. 8.0 GB ceiling (B=${B}, S=${S})</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      let xOff = px;
      [[cur.staticGb, "#7baaf0", "Static"], [cur.actGb, "#53c99b", "Act"], [cur.logitsGb, "#b695f8", "Logits"], [cur.ovhGb, "#f39c4b", "CUDA"]].forEach(([val, col, lbl]) => {
        const sw = Math.max(3, (val / maxG) * bw);
        s += `<rect x="${xOff.toFixed(1)}" y="${y1}" width="${Math.max(2, sw - 1.5).toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (sw > 42) s += `<text x="${(xOff + sw / 2).toFixed(1)}" y="${y1 + 20}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        xOff += sw;
      });
      const xWall = px + (8.0 / maxG) * bw;
      s += `<line x1="${xWall.toFixed(1)}" x2="${xWall.toFixed(1)}" y1="${y1 - 5}" y2="${y1 + bh + 16}" stroke="#e06678" stroke-width="2.2" stroke-dasharray="4 3"/>`;
      s += `<text x="${Math.min(W - px, xWall - 5).toFixed(1)}" y="${y1 + bh + 15}" text-anchor="end" style="fill:#e06678;stroke:none;font:700 9.5px JetBrains Mono,monospace">8.0 GB CEILING</text>`;

      const y2 = 186;
      const tShare = Math.min(1, cur.tokPerSec / 60000);
      s += `<text x="${px}" y="${y2 - 7}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10 : 11.5}px Inter,sans-serif">2. Modeled throughput @ 18 TF/s sustained (${fmt(cur.tokPerSec / 1000, 1)}k tok/s)</text>`;
      s += `<text x="${W - px}" y="${y2 - 7}" text-anchor="end" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 10 : 11}px JetBrains Mono,monospace">~${fmtFix(cur.chinHrs, 1)}h Chinchilla</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="22" rx="5" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.max(12, tShare * bw).toFixed(1)}" height="22" rx="5" fill="#53c99b"/>`;

      const y3 = 264, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3 - 8}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 9.2 : 10.5}px JetBrains Mono,monospace">ALL 4 DRAGON CHASSIS (${isMuon ? "MUON" : "ADAMW"} &middot; ${isSel ? "SEL CKPT" : "NO CKPT"} &middot; S=${S})</text>`;
      ["hatchling42", "dragon85", "elder124", "trap250"].forEach((k, i) => {
        const cm = calc(k), cx = px + i * (cw + gap), sel = k === state.size, pad = narrow ? 5 : 8;
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw.toFixed(1)}" height="70" rx="7" fill="${sel ? "#1a2d4a" : "#0e1726"}" stroke="${sel ? "#7baaf0" : cm.oom ? "#6b2b38" : "#233550"}" stroke-width="${sel ? 1.8 : 1}"/>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 18}" style="fill:${sel ? "#fff" : "#a8b9d4"};stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${cm.ch.short}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 39}" style="fill:${cm.oom ? "#e06678" : "#53c99b"};stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${fmtFix(cm.peakGb, 2)} GB</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 58}" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${cm.oom ? "OOM!" : fmtFix(cm.chinHrs, 1) + "h"}</text>`;
      });
      svg.innerHTML = s;
    },
  };

  for (const el of document.querySelectorAll("[data-hero]")) {
    const fn = HEROES[el.dataset.hero];
    if (!fn) continue;
    const state = {};
    for (const b of el.querySelectorAll("[data-hg]")) {
      if (b.getAttribute("aria-pressed") === "true") state[b.dataset.hg] = b.dataset.hv;
      b.onclick = () => {
        const g = b.dataset.hg;
        state[g] = b.dataset.hv;
        el.querySelectorAll(`[data-hg="${g}"]`).forEach((x) =>
          x.setAttribute("aria-pressed", x === b ? "true" : "false"),
        );
        draw();
      };
    }
    const slider = el.querySelector('input[type="range"]');
    const out = el.querySelector(".hero-slider-out");
    if (slider) {
      state.slider = slider.valueAsNumber;
      slider.oninput = () => {
        state.slider = slider.valueAsNumber;
        draw();
      };
    }
    const draw = () => {
      if (slider && out) out.textContent = fmt(slider.valueAsNumber, 0) + (slider.dataset.unit || "");
      fn(el, state);
    };
    const svg = el.querySelector(".hero-svg");
    if (svg && "ResizeObserver" in window) new ResizeObserver(draw).observe(svg);
    draw();
  }

  /* =====================================================================
     3. THIRTY DEEP INTERACTIVE LIGHT-EDITORIAL SVG LABS
     ===================================================================== */
  const LABS = {
    /* ---------- GUIDE 1: PRETRAINING (5 CONCEPTUAL + ANALYTICAL DUAL LABS) ---------- */
    budget(svg, [n, cUnit]) {
      const flops = cUnit * 1e20;
      const tokensB = flops / (6 * n * 1e9) / 1e9;
      const ratio = tokensB / n;
      const chinMult = ratio / 20;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2, narrow = W < 380;
      let s = "";

      // Panel A (top): Where does "6" in C ≈ 6ND come from? Three matmuls per weight per token
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Why 6 FLOPs per weight per token? Each weight runs 3 multiply-adds (×2 FLOPs each)</text>`;
      const gap = 6, cw = (bw - gap * 2) / 3;
      [
        ["Forward: Y = XW", "2N FLOPs", "1 mul + 1 add", C.navy],
        ["Grad X: dX = dYWᵀ", "2N FLOPs", "backprop signal", C.emerald],
        ["Grad W: dW = XᵀdY", "2N FLOPs", "weight update", C.violet],
      ].forEach(([eq, fl, sub, col], i) => {
        const cx = px + i * (cw + gap);
        s += `<rect x="${cx.toFixed(1)}" y="24" width="${cw.toFixed(1)}" height="54" rx="6" fill="#F5F6F0" stroke="${col}" stroke-width="1.3"/>`;
        s += `<text x="${(cx + 8).toFixed(1)}" y="40" style="fill:${col};stroke:none;font:700 ${narrow ? 9 : 10}px JetBrains Mono,monospace">${eq}</text>`;
        s += `<text x="${(cx + 8).toFixed(1)}" y="56" style="fill:${C.ink};stroke:none;font:700 11.5px JetBrains Mono,monospace">${fl}</text>`;
        s += `<text x="${(cx + 8).toFixed(1)}" y="71" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">${sub}</text>`;
      });

      // Panel B (bottom): Log-log Iso-FLOP curve & Chinchilla 20:1 ridge
      const ml = 48, mr = 16, mt = 104, mb = 26;
      const X = (v) => ml + ((v + 0.7) / 3.5) * (W - ml - mr);
      const Y = (v) => H - mb - (v / 4.5) * (H - mt - mb);
      s += `<text x="${ml}" y="95" class="k" style="font-size:10.5px">2. Fixed-compute trade-off: doubling N halves D and quarters D/N</text>`;
      [0, 1, 2, 3, 4].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv === 0 ? "1B" : yv === 1 ? "10B" : yv === 2 ? "100B" : yv === 3 ? "1T" : "10T"}</text>`;
      });
      [0, 1, 2].forEach((xv) => {
        s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 16}" text-anchor="middle">${xv === 0 ? "1B" : xv === 1 ? "10B" : "100B"}</text>`;
      });
      const chPts = [[-0.7, Math.log10(20 * Math.pow(10, -0.7))], [2.8, Math.min(4.45, Math.log10(20 * Math.pow(10, 2.8)))]];
      s += `<path d="${pth(chPts, X, Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.2" stroke-dasharray="5 3"/>`;
      s += `<text x="${X(2.0).toFixed(1)}" y="${(Y(Math.log10(2000)) - 7).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.emerald};font-size:10px">Chinchilla 20:1</text>`;

      const isoPts = [];
      for (let lx = -0.7; lx <= 2.8; lx += 0.1) {
        const nn = Math.pow(10, lx), tt = flops / (6 * nn * 1e9) / 1e9;
        if (tt >= 1 && tt <= 30000) isoPts.push([lx, Math.log10(tt)]);
      }
      if (isoPts.length > 1) s += `<path d="${pth(isoPts, X, Y)}" fill="none" stroke="${C.navy}" stroke-width="2.8"/>`;

      [["SmolLM2 1.7B", 1.7, 11000, -6, 12], ["Llama 3 8B", 8, 15600, 6, -7], ["Chinchilla 70B", 70, 1400, -7, 17], ["DS-V3 (37B)", 37, 14800, 6, 12]].forEach(([lbl, rn, rt, dx, dy]) => {
        const rx = X(Math.log10(rn)), ry = Y(Math.log10(rt));
        s += `<circle cx="${rx.toFixed(1)}" cy="${ry.toFixed(1)}" r="4.5" fill="${C.ochre}" stroke="#fff" stroke-width="1.4"/>`;
        if (!narrow || lbl.includes("Llama") || lbl.includes("Chinchilla")) {
          s += `<text x="${(rx + dx).toFixed(1)}" y="${(ry + dy).toFixed(1)}" text-anchor="${dx < 0 ? "end" : "start"}" class="k" style="fill:${C.ochre};font-size:9.8px">${lbl}</text>`;
        }
      });

      const ux = X(Math.log10(n)), uy = Y(Math.max(0.05, Math.min(4.45, Math.log10(tokensB))));
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="8" fill="none" stroke="${C.violet}" stroke-width="2.4"/>`;
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="3.8" fill="${C.violet}"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(tokensB, tokensB < 10 ? 2 : 1)}B tokens`,
        value: tokensB,
        tag: chinMult >= 0.9 && chinMult <= 1.1 ? "Chinchilla-balanced (~20:1)" : chinMult > 1.1 ? `${fmtFix(chinMult, 1)}× overtrained` : `${fmtFix(chinMult, 2)}× undertrained`,
        tagCls: chinMult >= 0.8 ? "ok" : "warn",
        insight: `Each weight runs 6 FLOPs/token (2 fwd + 4 bwd). A ${fmt(n)}B model on ${fmtFix(cUnit, 1)}×10²⁰ FLOPs reads ${fmt(tokensB, 1)}B tokens (${fmt(ratio, 1)} tokens/parameter).`,
        kv: [["Tokens / parameter", `${fmt(ratio, 1)}×`], ["Chinchilla multiple", `${fmtFix(chinMult, 2)}×`], ["Total FLOPs (6ND)", `${fmtFix(cUnit, 1)} × 10²⁰`], ["Forward / backward", `${fmtFix(cUnit / 3, 2)} / ${fmtFix((2 * cUnit) / 3, 2)} × 10²⁰`]],
      };
    },

    deadline(svg, [gpus, effPct]) {
      const baseHrs = 120e18 / 400e12 / 3600, eff = effPct / 100, hrs = baseHrs / (gpus * eff), gpuHrs = hrs * gpus, bill = gpuHrs * 2.5;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2;
      let s = "";

      // Panel A (top): Synchronous step timeline showing compute vs AllReduce sync stall
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Why ${effPct}% efficiency raises the bill by 1/e = ${fmtFix(1 / eff, 2)}× (synchronous step timeline)</text>`;
      const shownG = Math.min(4, gpus);
      const compW = bw * eff;
      for (let i = 0; i < shownG; i++) {
        const yy = 24 + i * 16;
        s += `<rect x="${px}" y="${yy}" width="${compW.toFixed(1)}" height="11" rx="3" fill="${C.emerald}"/>`;
        if (eff < 1) s += `<rect x="${(px + compW + 2).toFixed(1)}" y="${yy}" width="${Math.max(3, bw - compW - 2).toFixed(1)}" height="11" rx="3" fill="${C.ochre}" opacity="0.75"/>`;
      }
      s += `<text x="${(px + 6).toFixed(1)}" y="33" style="fill:#fff;stroke:none;font:700 8.5px JetBrains Mono,monospace">USEFUL COMPUTE (${effPct}%)</text>`;
      if (eff < 0.92) s += `<text x="${(W - px - 4).toFixed(1)}" y="33" text-anchor="end" style="fill:#fff;stroke:none;font:700 8.5px JetBrains Mono,monospace">SYNC / STALL (${100 - effPct}%)</text>`;
      s += `<text x="${px}" y="${24 + shownG * 16 + 10}" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">All ${gpus} GPU${gpus === 1 ? "" : "s"} stay billed during AllReduce wait → bill multiplies by 1/${fmtFix(eff, 2)} = ${fmtFix(1 / eff, 2)}× (${fmtUsd(bill)}).</text>`;

      // Panel B (bottom): Wall-clock hours vs GPU count
      const ml = 42, mr = 16, mt = 116, mb = 26;
      const X = (v) => ml + ((v - 1) / 15) * (W - ml - mr);
      const Y = (v) => H - mb - (v / 90) * (H - mt - mb);
      s += `<text x="${ml}" y="108" class="k" style="font-size:10.5px">2. Wall-clock hours vs. GPU count (dashed = 100% ideal scaling)</text>`;
      [0, 20, 40, 60, 80].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv}h</text>`;
      });
      [1, 4, 8, 12, 16].forEach((xv) => s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 16}" text-anchor="middle">${xv} GPU</text>`);
      const y10 = Y(10);
      s += `<line x1="${ml}" x2="${W - mr}" y1="${y10.toFixed(1)}" y2="${y10.toFixed(1)}" stroke="${C.crimson}" stroke-width="1.8" stroke-dasharray="4 3"/>`;
      s += `<text x="${(W - mr - 4).toFixed(1)}" y="${(y10 - 5).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:10px">10h deadline</text>`;
      const idealPts = [], realPts = [];
      for (let g = 1; g <= 16; g += 0.5) { idealPts.push([g, Math.min(88, baseHrs / g)]); realPts.push([g, Math.min(88, baseHrs / (g * eff))]); }
      s += `<path d="${pth(idealPts, X, Y)}" fill="none" stroke="${C.ghost}" stroke-width="1.8" stroke-dasharray="4 3"/>`;
      s += `<path d="${pth(realPts, X, Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.8"/>`;
      s += `<circle cx="${X(gpus).toFixed(1)}" cy="${Y(Math.min(88, hrs)).toFixed(1)}" r="6" fill="${hrs <= 10 ? C.emerald : C.crimson}" stroke="#fff" stroke-width="1.6"/>`;
      svg.innerHTML = s;

      const over = hrs - 10;
      return {
        readout: `${fmt(hrs, 2)} hours`, value: hrs,
        tag: over <= 0 ? `beats 10h deadline by ${fmt(-over, 2)}h` : `misses 10h deadline by ${fmt(over, 2)}h`,
        tagCls: over <= 0 ? "ok" : "warn",
        insight: `Renting ${gpus} GPU${gpus === 1 ? "" : "s"} at ${effPct}% efficiency bills ${fmt(gpuHrs, 1)} GPU-hours (${fmtUsd(bill)}), +${fmt((1 / eff - 1) * 100, 0)}% above ideal linear scaling.`,
        kv: [["Elapsed wall-clock", `${fmt(hrs, 2)} h`], ["Billed GPU-hours", `${fmt(gpuHrs, 1)} h`], ["Invoice ($2.50/hr)", fmtUsd(bill)], ["Inefficiency tax", `+${fmt((1 / eff - 1) * 100, 1)}%`]],
      };
    },

    repeat(svg, [uniqueB, totalB]) {
      const passes = totalB / uniqueB;
      const effTok = (u, d, rd) => (d <= u ? d : u + u * rd * (1 - Math.exp(-(d / u - 1) / rd)));
      const dEff15 = effTok(uniqueB, totalB, 15), dEff4 = effTok(uniqueB, totalB, 4);
      const marg15 = passes <= 1 ? 100 : Math.exp(-(passes - 1) / 15) * 100;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, ml = 42, mr = 16;
      let s = "";

      // Panel A (top): Marginal fresh-token value per pass dD_eff/dE = e^{-(E-1)/R_D*}
      const tTop = 24, tBot = 122;
      const X1 = (e) => ml + ((e - 1) / 19) * (W - ml - mr);
      const Y1 = (pct) => tBot - (pct / 105) * (tBot - tTop);
      s += `<text x="${ml}" y="14" class="k" style="font-size:10.5px">1. Marginal fresh value of pass E: dD_eff/dE = exp(−(E−1) / R_D*)</text>`;
      [0, 50, 100].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y1(yv).toFixed(1)}" y2="${Y1(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y1(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv}%</text>`;
      });
      [1, 4, 8, 12, 16, 20].forEach((ev) => s += `<text x="${X1(ev).toFixed(1)}" y="${tBot + 13}" text-anchor="middle">ep ${ev}</text>`);
      const m15 = [], m4 = [];
      for (let e = 1; e <= 20; e += 0.4) { m15.push([e, Math.exp(-(e - 1) / 15) * 100]); m4.push([e, Math.exp(-(e - 1) / 4) * 100]); }
      s += `<path d="${pth(m15, X1, Y1)}" fill="none" stroke="${C.navy}" stroke-width="2.3"/>`;
      s += `<path d="${pth(m4, X1, Y1)}" fill="none" stroke="${C.ochre}" stroke-width="1.8" stroke-dasharray="4 3"/>`;
      const epClamped = Math.max(1, Math.min(20, passes));
      s += `<circle cx="${X1(epClamped).toFixed(1)}" cy="${Y1(marg15).toFixed(1)}" r="4.8" fill="${C.navy}" stroke="#fff" stroke-width="1.4"/>`;
      s += `<text x="${(W - mr - 4).toFixed(1)}" y="${tTop + 12}" text-anchor="end" style="fill:${C.navy};stroke:none;font:700 9.5px JetBrains Mono,monospace">Pass ${fmtFix(passes, 1)} adds ${fmtFix(marg15, 0)}% fresh value</text>`;

      // Panel B (bottom): Cumulative effective unique tokens vs total processed
      const bTop = 166, bBot = H - 24;
      const X2 = (d) => ml + (d / 60) * (W - ml - mr);
      const Y2 = (d) => bBot - (d / 60) * (bBot - bTop);
      s += `<text x="${ml}" y="156" class="k" style="font-size:10.5px">2. Cumulative effective tokens vs. total processed tokens (B)</text>`;
      [0, 20, 40, 60].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y2(yv).toFixed(1)}" y2="${Y2(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y2(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv}B</text>`;
      });
      [0, 15, 30, 45, 60].forEach((xv) => s += `<text x="${X2(xv).toFixed(1)}" y="${bBot + 15}" text-anchor="middle">${xv}B</text>`);
      const x4 = Math.min(60, uniqueB * 4);
      if (x4 > 0 && x4 < 60) {
        s += `<rect x="${X2(x4).toFixed(1)}" y="${bTop}" width="${(X2(60) - X2(x4)).toFixed(1)}" height="${bBot - bTop}" fill="${C.crimson}" opacity=".08"/>`;
        s += `<line x1="${X2(x4).toFixed(1)}" x2="${X2(x4).toFixed(1)}" y1="${bTop}" y2="${bBot}" stroke="${C.crimson}" stroke-dasharray="4 3"/>`;
      }
      s += `<line x1="${X2(0)}" y1="${Y2(0)}" x2="${X2(60)}" y2="${Y2(60)}" stroke="${C.emerald}" stroke-width="1.5" stroke-dasharray="4 3"/>`;
      const p15 = [], p4 = [];
      for (let d = 0; d <= 60; d += 1.5) { p15.push([d, Math.min(60, effTok(uniqueB, d, 15))]); p4.push([d, Math.min(60, effTok(uniqueB, d, 4))]); }
      s += `<path d="${pth(p15, X2, Y2)}" fill="none" stroke="${C.navy}" stroke-width="2.6"/>`;
      s += `<path d="${pth(p4, X2, Y2)}" fill="none" stroke="${C.ochre}" stroke-width="2.1"/>`;
      s += `<circle cx="${X2(totalB).toFixed(1)}" cy="${Y2(Math.min(60, dEff15)).toFixed(1)}" r="5.5" fill="${C.navy}" stroke="#fff" stroke-width="1.5"/>`;
      s += `<circle cx="${X2(totalB).toFixed(1)}" cy="${Y2(Math.min(60, dEff4)).toFixed(1)}" r="4.8" fill="${C.ochre}" stroke="#fff" stroke-width="1.4"/>`;
      svg.innerHTML = s;

      const repShare = Math.max(0, (1 - uniqueB / totalB) * 100);
      return {
        readout: `${fmt(passes, 2)} ${passes === 1 ? "pass" : "passes"}`, value: passes,
        tag: passes <= 4 ? "inside ~4-epoch near-lossless zone" : "past 4-epoch diminishing-returns knee",
        tagCls: passes <= 4 ? "ok" : "warn",
        insight: `Pass ${fmtFix(passes, 1)} delivers ${fmtFix(marg15, 0)}% of a fresh pass's value (R_D*=15). Across ${fmt(totalB, 0)}B tokens, effective volume reaches ~${fmt(dEff15, 1)}B.`,
        kv: [["Unique corpus (U)", `${fmt(uniqueB, 1)}B`], ["Last-pass fresh value", `${fmtFix(marg15, 0)}%`], ["Effective (R_D*=15)", `${fmt(dEff15, 1)}B`], ["Conservative (R_D*=4)", `${fmt(dEff4, 1)}B`]],
      };
    },

    anatomy(svg, [d, L, sparse]) {
      const vocab = d <= 1024 ? 50304 : 128256, tied = d <= 1024;
      const emb = (tied ? 1 : 2) * vocab * d, attn = L * 2.5 * d * d, mlpAct = L * 8.0 * d * d, mlpTot = mlpAct * sparse;
      const active = emb + attn + mlpAct, total = emb + attn + mlpTot, embPct = (emb / active) * 100;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2;
      let s = "";

      // Panel A (top): Inside 1 Transformer Layer (GQA Attention + MoE Expert Router)
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Inside 1 Transformer block: GQA Attention (2.5 d²) + ${sparse === 1 ? "Dense SwiGLU (8 d²)" : `MoE Router (1 of ${sparse} expert pools active)`}</text>`;
      const bY = 24, bH = 68;
      s += `<rect x="${px}" y="${bY}" width="${(bw * 0.27).toFixed(1)}" height="${bH}" rx="6" fill="#EBF0F7" stroke="${C.navy}" stroke-width="1.3"/>`;
      s += `<text x="${(px + bw * 0.135).toFixed(1)}" y="${bY + 26}" text-anchor="middle" style="fill:${C.navy};stroke:none;font:700 10px JetBrains Mono,monospace">GQA-4 Attn</text>`;
      s += `<text x="${(px + bw * 0.135).toFixed(1)}" y="${bY + 42}" text-anchor="middle" style="fill:${C.muted};stroke:none;font:600 9.5px JetBrains Mono,monospace">2.5 d²</text>`;
      s += `<text x="${(px + bw * 0.135).toFixed(1)}" y="${bY + 57}" text-anchor="middle" style="fill:${C.muted};stroke:none;font:500 9px Inter,sans-serif">23.8% of layer</text>`;
      // Arrow to MLP / MoE experts
      const xM = px + bw * 0.31, wMBox = bw * 0.69;
      s += `<line x1="${(px + bw * 0.27).toFixed(1)}" x2="${xM.toFixed(1)}" y1="${bY + bH / 2}" y2="${bY + bH / 2}" stroke="${C.ink}" stroke-width="1.5"/>`;
      s += `<rect x="${xM.toFixed(1)}" y="${bY}" width="${wMBox.toFixed(1)}" height="${bH}" rx="6" fill="#F5F6F0" stroke="${C.emerald}" stroke-width="1.3"/>`;
      const nCells = Math.min(18, sparse);
      const cellGap = 3, cellW = (wMBox - 16 - cellGap * (nCells - 1)) / nCells;
      for (let i = 0; i < nCells; i++) {
        const isAct = i === 0;
        const ex = xM + 8 + i * (cellW + cellGap);
        s += `<rect x="${ex.toFixed(1)}" y="${bY + 24}" width="${Math.max(4, cellW).toFixed(1)}" height="28" rx="3" fill="${isAct ? C.emerald : C.track}" stroke="${isAct ? C.emerald : C.grid}"/>`;
      }
      s += `<text x="${(xM + 8).toFixed(1)}" y="${bY + 16}" style="fill:${C.emerald};stroke:none;font:700 9.5px JetBrains Mono,monospace">${sparse === 1 ? "SwiGLU MLP (3 × d × 8/3 d = 8.0 d² — 100% active)" : `MoE Experts (${sparse}× stored in HBM · green = active per token)`}</text>`;
      s += `<text x="${(xM + 8).toFixed(1)}" y="${bY + 62}" style="fill:${C.muted};stroke:none;font:500 9px Inter,sans-serif">${sparse === 1 ? "Every token multiplies through all 8.0 d² MLP weights." : "Compute scales with active green slot; HBM rent pays for all slots."}</text>`;

      // Panel B (bottom): Active vs Total parameter breakdown
      s += `<line x1="${px}" x2="${W - px}" y1="106" y2="106" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="122" class="k" style="font-size:10.5px">2. Active weights (${(active / 1e9).toFixed(2)}B) vs. Total stored (${(total / 1e9).toFixed(2)}B)</text>`;
      const y1 = 132, bh = 30, wE = (emb / active) * bw, wA = (attn / active) * bw, wM = (mlpAct / active) * bw;
      s += `<rect x="${px}" y="${y1}" width="${Math.max(4, wE).toFixed(1)}" height="${bh}" rx="5" fill="${C.violet}"/>`;
      s += `<rect x="${(px + wE + 2).toFixed(1)}" y="${y1}" width="${Math.max(4, wA - 2).toFixed(1)}" height="${bh}" rx="5" fill="${C.navy}"/>`;
      s += `<rect x="${(px + wE + wA + 2).toFixed(1)}" y="${y1}" width="${Math.max(4, wM - 2).toFixed(1)}" height="${bh}" rx="5" fill="${C.emerald}"/>`;
      if (wM > 70) s += `<text x="${(px + wE + wA + wM / 2).toFixed(1)}" y="${y1 + 19}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10.5px JetBrains Mono,monospace">Active MLP ${(mlpAct / 1e9).toFixed(2)}B</text>`;

      const y2 = 192, actShare = active / total;
      s += `<text x="${px}" y="${y2 - 7}" style="fill:${C.muted};stroke:none;font:600 10px JetBrains Mono,monospace">TOTAL STORED IN HBM: ${(total / 1e9).toFixed(2)}B (${fmtFix(actShare * 100, 1)}% ACTIVE)</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="28" rx="5" fill="${C.track}" stroke="${C.grid}"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.max(8, actShare * bw).toFixed(1)}" height="28" rx="5" fill="${C.emerald}"/>`;
      s += `<text x="${(px + 8).toFixed(1)}" y="${y2 + 18}" style="fill:${actShare > 0.22 ? "#fff" : C.ink};stroke:none;font:700 10px JetBrains Mono,monospace">${fmtFix(actShare * 100, 1)}% ACTIVE</text>`;
      if ((1 - actShare) * bw > 110) s += `<text x="${(W - px - 8).toFixed(1)}" y="${y2 + 18}" text-anchor="end" style="fill:${C.muted};stroke:none;font:600 10px JetBrains Mono,monospace">${((total - active) / 1e9).toFixed(1)}B INACTIVE</text>`;

      const y3 = 248, gap2 = 6, cw2 = (bw - gap2 * 3) / 4;
      [["Embeddings", (emb / 1e9).toFixed(2) + "B", tied ? "tied" : "untied", C.violet], ["Attention", (attn / 1e9).toFixed(2) + "B", "2.5 d²/L", C.navy], ["Active MLP", (mlpAct / 1e9).toFixed(2) + "B", "8.0 d²/L", C.emerald], ["Total HBM", ((total * 2) / 1e9).toFixed(0) + " GB", "BF16 disk", C.ochre]].forEach(([lbl, val, sub, col], i) => {
        const cx = px + i * (cw2 + gap2);
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw2.toFixed(1)}" height="62" rx="6" fill="#F5F6F0" stroke="${C.grid}"/>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="${y3 + 16}" style="fill:${C.muted};stroke:none;font:600 9px JetBrains Mono,monospace">${lbl}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="${y3 + 36}" style="fill:${col};stroke:none;font:700 12.5px JetBrains Mono,monospace">${val}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="${y3 + 52}" style="fill:${C.muted};stroke:none;font:500 9px Inter,sans-serif">${sub}</text>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${(active / 1e9).toFixed(2)}B active`, value: active / 1e9,
        tag: sparse === 1 ? "dense Transformer (100% active)" : `${(total / 1e9).toFixed(1)}B total (${fmtFix(actShare * 100, 1)}% active MoE)`,
        tagCls: "ok",
        insight: `Embeddings take ${fmtFix(embPct, 1)}% of active weights; SwiGLU MLPs take ${fmtFix((mlpAct / active) * 100, 1)}% (3 × d × 8/3 d = 8 d² per layer).`,
        kv: [["Active params", `${(active / 1e9).toFixed(2)}B`], ["Total stored", `${(total / 1e9).toFixed(2)}B`], ["Embedding share", `${fmtFix(embPct, 1)}%`], ["BF16 weight disk", `${((total * 2) / 1e9).toFixed(1)} GB`]],
      };
    },

    precision(svg, [nB, dT, pBits]) {
      const gamma = 2.0;
      const nEffOf = (N, P) => N * (1 - Math.exp(-P / gamma));
      const nEff = nEffOf(nB, pBits);
      const bitFlops = 6 * nB * 1e9 * dT * 1e12 * (pBits / 16);
      const wGb = nB * (pBits / 8);
      const dOverN = (dT * 1000) / nB;
      const highRisk = pBits <= 6 && dOverN > 300;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2;
      let s = "";

      // Panel A (top): Bit-layout comparison (BF16 vs FP8 E4M3 vs FP4 E2M1)
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Floating-point bit anatomy: Sign (purple) · Exponent range (navy) · Mantissa precision (green)</text>`;
      [
        ["BF16 (16b)", 1, 8, 7, 26, pBits >= 12],
        ["FP8 E4M3 (8b)", 1, 4, 3, 56, pBits >= 7 && pBits < 12],
        ["FP4 E2M1 (4b)", 1, 2, 1, 86, pBits < 7],
      ].forEach(([lbl, sB, eB, mB, yy, activeRow]) => {
        const x0 = px + 92, uW = Math.min(18, (bw - 96) / 16);
        s += `<text x="${px}" y="${yy + 13}" style="fill:${activeRow ? C.ink : C.muted};stroke:none;font:${activeRow ? 700 : 500} 10px JetBrains Mono,monospace">${lbl}</text>`;
        let curX = x0;
        for (let i = 0; i < sB + eB + mB; i++) {
          const col = i < sB ? C.violet : i < sB + eB ? C.navy : C.emerald;
          s += `<rect x="${curX.toFixed(1)}" y="${yy}" width="${(uW - 2).toFixed(1)}" height="18" rx="3" fill="${col}" opacity="${activeRow ? 1 : 0.45}"/>`;
          curX += uW;
        }
        s += `<text x="${(curX + 6).toFixed(1)}" y="${yy + 13}" style="fill:${C.muted};stroke:none;font:500 9.5px JetBrains Mono,monospace">${eB}e/${mB}m</text>`;
      });

      // Panel B (bottom): Effective parameters N_eff(N, P) = N(1 - e^{-P/γ})
      const ml = 44, mr = 16, mt = 132, mb = 26;
      const yMax = Math.max(40, nEff * 1.4, nB * (pBits / 4) * 1.05);
      const X = (v) => ml + ((v - 4) / 12) * (W - ml - mr);
      const Y = (v) => H - mb - (v / yMax) * (H - mt - mb);
      s += `<line x1="${px}" x2="${W - px}" y1="112" y2="112" stroke="${C.grid}"/>`;
      s += `<text x="${ml}" y="126" class="k" style="font-size:10.5px">2. Effective capacity N_eff = N·(1 − e^(−P/γ)) vs. bit-matched scaling (dashed)</text>`;
      [0, Math.round(yMax * 0.33), Math.round(yMax * 0.67), Math.round(yMax)].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv}B</text>`;
      });
      [4, 6, 8, 12, 16].forEach((xv) => s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 16}" text-anchor="middle">${xv}-bit</text>`);
      s += `<rect x="${X(4).toFixed(1)}" y="${mt}" width="${(X(6) - X(4)).toFixed(1)}" height="${H - mb - mt}" fill="${C.crimson}" opacity=".08"/>`;
      const pFixed = [], pMatched = [];
      for (let p = 4; p <= 16; p += 0.5) {
        pFixed.push([p, nEffOf(nB, p)]);
        const nMatch = nB * (pBits / p);
        pMatched.push([p, Math.min(yMax * 0.98, nEffOf(nMatch, p))]);
      }
      s += `<path d="${pth(pFixed, X, Y)}" fill="none" stroke="${C.navy}" stroke-width="2.4"/>`;
      s += `<path d="${pth(pMatched, X, Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.6" stroke-dasharray="5 3"/>`;
      s += `<circle cx="${X(pBits).toFixed(1)}" cy="${Y(nEff).toFixed(1)}" r="6" fill="${highRisk ? C.crimson : C.ochre}" stroke="#fff" stroke-width="1.6"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(nEff, 2)}B eff.`, value: nEff,
        tag: highRisk ? `high quantization risk (${fmt(dOverN, 0)}× overtrained @ ${pBits}-bit)` : `${fmtFix((nEff / nB) * 100, 1)}% of nominal ${nB}B capacity`,
        tagCls: highRisk ? "warn" : "ok",
        insight: `At ${pBits}-bit precision, ${nB}B weights on ${fmtFix(dT, 1)}T tokens deliver ${fmtFix(nEff, 2)}B effective parameters (${fmtFix(wGb, 1)} GB weights, ${(bitFlops / 1e22).toFixed(2)}×10²² BF16-eq FLOPs).`,
        kv: [["Effective params", `${fmtFix(nEff, 2)}B`], ["BF16-eq FLOPs", `${(bitFlops / 1e22).toFixed(2)}×10²²`], ["Weight footprint", `${fmtFix(wGb, 1)} GB`], ["Tokens / param", `${fmt(dOverN, 0)}×`]],
      };
    },

    /* ---------- GUIDE 2: OPTIMIZERS (5 CONCEPTUAL + ANALYTICAL DUAL LABS) ---------- */
    buffers(svg, [muonPct]) {
      const stateGb = 16 - (4 * muonPct) / 100, vGb = stateGb - 12, saved = 16 - stateGb;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, narrow = W < 380;
      let s = "";

      const nlY = 74, wMin = 0.989, wMax = 1.011;
      const NX = (v) => px + ((v - wMin) / (wMax - wMin)) * bw;
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">1. Why BF16 needs FP32 master weights: 7-bit mantissa grid near w = 1.0</text>`;
      const dzL = NX(1 - 1 / 256), dzR = NX(1 + 1 / 256);
      s += `<rect x="${dzL.toFixed(1)}" y="${nlY - 26}" width="${(dzR - dzL).toFixed(1)}" height="52" rx="4" fill="${C.crimson}" opacity="0.11"/>`;
      s += `<line x1="${dzL.toFixed(1)}" x2="${dzL.toFixed(1)}" y1="${nlY - 26}" y2="${nlY + 26}" stroke="${C.crimson}" stroke-dasharray="3 2" stroke-width="1.2"/>`;
      s += `<line x1="${dzR.toFixed(1)}" x2="${dzR.toFixed(1)}" y1="${nlY - 26}" y2="${nlY + 26}" stroke="${C.crimson}" stroke-dasharray="3 2" stroke-width="1.2"/>`;
      s += `<text x="${NX(1).toFixed(1)}" y="${nlY - 32}" text-anchor="middle" style="fill:${C.crimson};stroke:none;font:600 ${narrow ? 9 : 10}px JetBrains Mono,monospace">BF16 rounding dead zone (±2⁻⁸ = ±0.00391)</text>`;
      s += `<line x1="${px}" x2="${W - px}" y1="${nlY}" y2="${nlY}" stroke="${C.ink}" stroke-width="1.5"/>`;
      [1 - 1 / 128, 1.0, 1 + 1 / 128].forEach((val) => {
        const tx = NX(val);
        s += `<line x1="${tx.toFixed(1)}" x2="${tx.toFixed(1)}" y1="${nlY - 14}" y2="${nlY + 14}" stroke="${C.navy}" stroke-width="2.6"/>`;
        s += `<text x="${tx.toFixed(1)}" y="${nlY + 29}" text-anchor="middle" style="fill:${C.navy};stroke:none;font:700 10px JetBrains Mono,monospace">${val.toFixed(4)}</text>`;
      });
      const stepX = NX(1 + 0.00055);
      s += `<circle cx="${stepX.toFixed(1)}" cy="${nlY}" r="4.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.4"/>`;
      s += `<text x="${px}" y="128" style="fill:${C.muted};stroke:none;font:500 ${narrow ? 9 : 10.5}px Inter,sans-serif">Step η·0.2 ≈ 6×10⁻⁵ sits 65× inside BF16's dead zone → needs FP32 master (ulp 1.2×10⁻⁷).</text>`;

      const y1 = 176, bh = 32, cap = 16.5;
      s += `<line x1="${px}" x2="${W - px}" y1="146" y2="146" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="166" class="k" style="font-size:11px">2. 1B-parameter static state (${fmtFix(stateGb, 1)} GB) vs. 12 GB GPU wall</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="${C.track}"/>`;
      let x = px;
      [[4, C.navy, "W 4G"], [4, C.violet, "G 4G"], [4, C.emerald, "m 4G"], [vGb, C.ochre, `v ${fmtFix(vGb, 1)}G`]].forEach(([val, col, lbl]) => {
        if (val <= 0.01) return;
        const w = (val / cap) * bw;
        s += `<rect x="${x.toFixed(1)}" y="${y1}" width="${Math.max(3, w - 2).toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (w > 44) s += `<text x="${(x + w / 2).toFixed(1)}" y="${y1 + 20}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        x += w;
      });
      const wallX = px + (12 / cap) * bw;
      s += `<line x1="${wallX.toFixed(1)}" x2="${wallX.toFixed(1)}" y1="${y1 - 5}" y2="${y1 + bh + 16}" stroke="${C.crimson}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${(wallX - 5).toFixed(1)}" y="${y1 + bh + 14}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:9.5px">12 GB LIMIT</text>`;

      [["Weights (BF16 + FP32 master)", 4, C.navy], ["Gradients", 4, C.violet], ["First moment (m)", 4, C.emerald], ["Second moment (v, AdamW share)", vGb, C.ochre]].forEach(([lbl, val, col], i) => {
        const yy = 242 + i * 26;
        s += `<text x="${px}" y="${yy}" style="fill:${C.ink};stroke:none;font:500 10.5px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${yy}" text-anchor="end" style="fill:${col};stroke:none;font:600 10.5px JetBrains Mono,monospace">${fmtFix(val, 2)} GB</text>`;
        s += `<rect x="${px}" y="${yy + 4}" width="${bw.toFixed(1)}" height="8" rx="3" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${yy + 4}" width="${((val / 4) * bw).toFixed(1)}" height="8" rx="3" fill="${col}"/>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${fmt(stateGb, 2)} GB`, value: stateGb,
        tag: stateGb > 12 ? `exceeds 12 GB by ${fmtFix(stateGb - 12, 1)} GB (before activations)` : "fills all 12 GB (0 GB left for activations)",
        tagCls: "warn",
        insight: `BF16's 7-bit mantissa forces FP32 master state; routing ${muonPct}% of weights to Muon drops ${fmt(saved, 2)} GB of second moments (v), leaving ${fmtFix(stateGb, 2)} B/param.`,
        kv: [["Static total", `${fmtFix(stateGb, 2)} GB`], ["Saved vs. AdamW", `${fmtFix(saved, 2)} GB`], ["BF16 half-ULP", "3.91×10⁻³"], ["Bytes / param", `${fmtFix(stateGb, 2)} B`]],
      };
    },

    batch(svg, [bExp, mWidth]) {
      const batchTok = 2 ** bExp, steps = 2 ** (24 - bExp), updSec = steps * 0.02, nsPct = ((4 * mWidth) / batchTok) * 100;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, ml = 46, mr = 16;
      const nsPoly = (x) => 3.4445 * x - 4.775 * x ** 3 + 2.0315 * x ** 5;
      const nsK = (x, k) => {
        let v = x;
        for (let i = 0; i < k; i++) v = nsPoly(v);
        return v;
      };
      let s = "";

      const tTop = 24, tBot = 158;
      const X1 = (v) => ml + v * (W - ml - mr);
      const Y1 = (v) => tBot - (v / 1.25) * (tBot - tTop);
      s += `<text x="${ml}" y="14" class="k" style="font-size:10.5px">1. Quintic Newton-Schulz snaps singular values σ ∈ (0, 1] → ~1.0 in 5 steps</text>`;
      [0, 0.5, 1.0].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y1(yv).toFixed(1)}" y2="${Y1(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y1(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv.toFixed(1)}</text>`;
      });
      [0, 0.25, 0.5, 0.75, 1.0].forEach((xv) => {
        s += `<text x="${X1(xv).toFixed(1)}" y="${tBot + 14}" text-anchor="middle">${xv === 0 ? "0" : xv === 1 ? "σ=1" : xv}</text>`;
      });
      s += `<line x1="${X1(0).toFixed(1)}" y1="${Y1(0).toFixed(1)}" x2="${X1(1).toFixed(1)}" y2="${Y1(1).toFixed(1)}" stroke="${C.ghost}" stroke-dasharray="3 3" stroke-width="1.3"/>`;
      s += `<line x1="${ml}" x2="${W - mr}" y1="${Y1(1).toFixed(1)}" y2="${Y1(1).toFixed(1)}" stroke="${C.ochre}" stroke-dasharray="4 3" stroke-width="1.2"/>`;
      [1, 2, 5].forEach((k) => {
        const pts = [];
        for (let i = 0; i <= 60; i++) {
          const xv = i / 60;
          pts.push([xv, Math.max(0, Math.min(1.22, nsK(xv, k)))]);
        }
        s += `<path d="${pth(pts, X1, Y1)}" fill="none" stroke="${k === 5 ? C.emerald : C.violet}" stroke-width="${k === 5 ? 2.6 : 1.3}" opacity="${k === 5 ? 1 : k === 2 ? 0.55 : 0.32}"/>`;
      });
      [0.05, 0.14, 0.28, 0.48, 0.72, 0.94].forEach((sv) => {
        const y0 = Y1(sv), y5 = Y1(nsK(sv, 5)), x0 = X1(sv);
        s += `<line x1="${x0.toFixed(1)}" x2="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" y2="${y5.toFixed(1)}" stroke="${C.emerald}" stroke-width="1.1" stroke-dasharray="2 2" opacity="0.7"/>`;
        s += `<circle cx="${x0.toFixed(1)}" cy="${y0.toFixed(1)}" r="2.6" fill="${C.ghost}"/>`;
        s += `<circle cx="${x0.toFixed(1)}" cy="${y5.toFixed(1)}" r="3.8" fill="${C.emerald}" stroke="#fff" stroke-width="1.1"/>`;
      });
      s += `<text x="${(W - mr - 4).toFixed(1)}" y="14" text-anchor="end" style="fill:${C.emerald};stroke:none;font:700 9.5px JetBrains Mono,monospace">p₅(0.05)=${fmtFix(nsK(0.05, 5), 2)}</text>`;

      const bTop = 204, bBot = H - 24;
      const X2 = (v) => ml + ((v - 12) / 10) * (W - ml - mr);
      const Y2 = (v) => bBot - ((v + 1) / 3.3) * (bBot - bTop);
      s += `<text x="${ml}" y="194" class="k" style="font-size:10.5px">2. Batch amortization: 5 NS steps cost 4m / B_tok of fwd+bwd FLOPs</text>`;
      [-1, 0, 1, 2].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y2(yv).toFixed(1)}" y2="${Y2(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y2(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv === -1 ? "0.1%" : yv === 0 ? "1%" : yv === 1 ? "10%" : "100%"}</text>`;
      });
      [12, 14, 16, 18, 20, 22].forEach((xv) => {
        const lbl = xv === 20 ? "1M" : xv === 22 ? "4M" : xv === 14 ? "16K" : xv === 16 ? "65K" : xv === 18 ? "262K" : "4K";
        s += `<text x="${X2(xv).toFixed(1)}" y="${bBot + 16}" text-anchor="middle">${lbl}</text>`;
      });
      s += `<line x1="${ml}" x2="${W - mr}" y1="${Y2(0).toFixed(1)}" y2="${Y2(0).toFixed(1)}" stroke="${C.ochre}" stroke-dasharray="4 3"/>`;
      const pts2 = [];
      for (let e = 12; e <= 22; e += 0.25) pts2.push([e, Math.max(-0.98, Math.min(2.25, Math.log10(((4 * mWidth) / 2 ** e) * 100)))]);
      s += `<path d="${pth(pts2, X2, Y2)}" fill="none" stroke="${C.navy}" stroke-width="2.6"/>`;
      const cx = X2(bExp), cy = Y2(Math.max(-0.98, Math.min(2.25, Math.log10(nsPct))));
      s += `<line x1="${cx.toFixed(1)}" x2="${cx.toFixed(1)}" y1="${bTop}" y2="${bBot}" stroke="${C.emerald}" stroke-dasharray="2 3"/>`;
      s += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="5.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.6"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(steps, steps < 10 ? 2 : 0)} updates`, value: steps,
        tag: nsPct <= 1 ? `NS5 costs ${fmtFix(nsPct, 2)}% extra FLOPs (nearly free)` : `NS5 costs ${fmt(nsPct, 1)}% extra FLOPs`,
        tagCls: nsPct <= 2 ? "ok" : "warn",
        insight: `Five quintic steps map σ=0.05 → ${fmtFix(nsK(0.05, 5), 2)} without an SVD; at ${fmt(batchTok, 0)} tokens/step and m=${fmt(mWidth, 0)}, those matmuls add ${fmtFix(nsPct, 2)}% FLOPs.`,
        kv: [["Batch size", `${fmt(batchTok, 0)} tok`], ["Updates / 2²⁴ tok", fmt(steps, steps < 10 ? 2 : 0)], ["p₅(σ=0.05)", fmtFix(nsK(0.05, 5), 3)], ["NS5 FLOP ratio", `${fmtFix(nsPct, 2)}%`]],
      };
    },

    race(svg, [steps, ms]) {
      const sec = (steps * ms) / 1000, breakEven = 100000 / ms;
      const W = svg.clientWidth || 460, ml = 46, mr = 16;
      const tTop = 22, tBot = 200;
      const X = (v) => ml + ((v - 80) / 100) * (W - ml - mr);
      const Y = (v) => tBot - ((v - 500) / 600) * (tBot - tTop);
      let s = "";
      s += `<text x="${ml}" y="13" class="k" style="font-size:10.5px">1. Wall-clock crossover plane: steps × ms/step vs. 100 s baseline</text>`;
      [500, 700, 900, 1100].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv}</text>`;
      });
      [80, 100, 120, 140, 160, 180].forEach((xv) => {
        s += `<text x="${X(xv).toFixed(1)}" y="${tBot + 15}" text-anchor="middle">${xv}ms</text>`;
      });
      [60, 80, 100, 120].forEach((tSec) => {
        const pts = [];
        for (let m = 80; m <= 180; m += 2) {
          const st = (tSec * 1000) / m;
          if (st >= 500 && st <= 1100) pts.push([m, st]);
        }
        if (pts.length > 1) {
          if (tSec === 100) {
            const winPoly = `M${X(80).toFixed(1)},${Y(500).toFixed(1)} ` + pts.map((p) => `L${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ") + ` L${X(180).toFixed(1)},${Y(500).toFixed(1)} Z`;
            s += `<path d="${winPoly}" fill="${C.emerald}" opacity=".10"/>`;
            s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.navy}" stroke-width="2.5"/>`;
          } else {
            s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.ghost}" stroke-width="1" stroke-dasharray="3 3"/>`;
          }
        }
      });
      s += `<text x="${X(84).toFixed(1)}" y="${Y(555).toFixed(1)}" class="k" style="fill:${C.emerald};font-size:10px">WINS (&lt;100s)</text>`;
      s += `<text x="${X(176).toFixed(1)}" y="${Y(1050).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:10px">TRAILS (&gt;100s)</text>`;
      [[100, 1000, "AdamW 100s", C.muted], [115, 550, "Moonlight ~63s", C.emerald], [105, 750, "DMuon-2 ~79s", C.teal]].forEach(([lm, ls, lbl, col]) => {
        s += `<circle cx="${X(lm).toFixed(1)}" cy="${Y(ls).toFixed(1)}" r="4" fill="${col}" stroke="#fff" stroke-width="1.2"/>`;
        s += `<text x="${(X(lm) + 7).toFixed(1)}" y="${(Y(ls) + 3.5).toFixed(1)}" style="fill:${col};stroke:none;font:600 9px JetBrains Mono,monospace">${lbl}</text>`;
      });
      s += `<circle cx="${X(ms).toFixed(1)}" cy="${Y(steps).toFixed(1)}" r="6.5" fill="${sec < 100 ? C.emerald : C.ochre}" stroke="#fff" stroke-width="1.8"/>`;

      const px = 12, bw = W - px * 2, yB = 250;
      s += `<line x1="${px}" x2="${W - px}" y1="228" y2="228" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="244" class="k" style="font-size:10.5px">2. Why Moonlight scales by 0.2·√max(m, n): entry RMS across layer shapes</text>`;
      [
        ["Raw Muon · Attn (4k×4k): 1/√4096 = 0.0156", 0.0156 / 0.22, C.crimson, yB + 14],
        ["Raw Muon · SwiGLU (4k×14k): 1/√14336 = 0.0084", 0.0084 / 0.22, C.crimson, yB + 42],
        ["RMS-matched Muon (both shapes): 0.2000 (matches AdamW)", 0.2 / 0.22, C.emerald, yB + 70],
      ].forEach(([lbl, frac, col, yy]) => {
        s += `<text x="${px}" y="${yy}" style="fill:${C.ink};stroke:none;font:500 10px Inter,sans-serif">${lbl}</text>`;
        s += `<rect x="${px}" y="${yy + 4}" width="${bw.toFixed(1)}" height="9" rx="3" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${yy + 4}" width="${Math.max(8, frac * bw).toFixed(1)}" height="9" rx="3" fill="${col}"/>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${fmt(sec, 1)} seconds`, value: sec,
        tag: sec < 100 ? `beats 100s baseline by ${fmt(100 - sec, 1)} s` : sec === 100 ? "exact tie with baseline" : `trails baseline by ${fmt(sec - 100, 1)} s`,
        tagCls: sec <= 100 ? "ok" : "warn",
        insight: `At ${ms} ms/step, the candidate needs fewer than ${Math.floor(breakEven)} steps to beat 100 s—and RMS matching (0.2·√max(m,n)) ensures both optimizers share one fair LR scale.`,
        kv: [["Candidate time", `${fmtFix(sec, 1)} s`], ["Baseline time", "100.0 s"], ["Break-even steps", `${fmtFix(breakEven, 1)}`], ["Matched update RMS", "0.200"]],
      };
    },

    schedules(svg, [coolPct, branchPct]) {
      const w = 5;
      const cosLr = (p) => (p < w ? p / w : 0.5 * (1 + Math.cos((Math.PI * (p - w)) / (100 - w))));
      const wsdStart = 100 - coolPct;
      const wsdLr = (p) => (p < w ? p / w : p <= wsdStart ? 1 : Math.max(0, 1 - Math.sqrt((p - wsdStart) / coolPct)));
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, ml = 42, mr = 16;
      const X = (v) => ml + (v / 100) * (W - ml - mr);
      let s = "";

      const rvTop = 24, rvBot = 148;
      s += `<text x="${ml}" y="14" class="k" style="font-size:10.5px">1. River-valley geometry: high-LR plateau bounces down canyon; cooldown drops to riverbed</text>`;
      s += `<rect x="${ml}" y="${rvTop}" width="${(W - ml - mr).toFixed(1)}" height="${rvBot - rvTop}" rx="6" fill="#F1F3EC" stroke="${C.grid}"/>`;
      s += `<rect x="${X(wsdStart).toFixed(1)}" y="${rvTop}" width="${(X(100) - X(wsdStart)).toFixed(1)}" height="${rvBot - rvTop}" fill="${C.ochre}" opacity="0.11"/>`;
      const bedY = (p) => rvTop + 34 + (p / 100) * 58;
      [-32, -18, 0, 18, 32].forEach((off) => {
        const cPts = [];
        for (let p = 0; p <= 100; p += 5) {
          const y = Math.max(rvTop + 4, Math.min(rvBot - 4, bedY(p) + off));
          cPts.push([p, y]);
        }
        s += `<path d="${cPts.map((pt, i) => (i ? "L" : "M") + X(pt[0]).toFixed(1) + "," + pt[1].toFixed(1)).join("")}" fill="none" stroke="${off === 0 ? C.navy : C.grid}" stroke-width="${off === 0 ? 1.4 : 1}" stroke-dasharray="${off === 0 ? "4 3" : ""}"/>`;
      });
      const platPts = [], coolPts = [];
      for (let p = 0; p <= 100; p += 1.2) {
        const amp = p < w ? (p / w) * 28 : p <= wsdStart ? 28 : 28 * Math.max(0, 1 - Math.sqrt((p - wsdStart) / coolPct)) ** 1.35;
        const y = Math.max(rvTop + 5, Math.min(rvBot - 5, bedY(p) + Math.sin(p * 0.95) * amp));
        if (p <= wsdStart) platPts.push([p, y]);
        if (p >= wsdStart - 1.2) coolPts.push([p, y]);
      }
      s += `<path d="${platPts.map((pt, i) => (i ? "L" : "M") + X(pt[0]).toFixed(1) + "," + pt[1].toFixed(1)).join("")}" fill="none" stroke="${C.emerald}" stroke-width="2.1"/>`;
      s += `<path d="${coolPts.map((pt, i) => (i ? "L" : "M") + X(pt[0]).toFixed(1) + "," + pt[1].toFixed(1)).join("")}" fill="none" stroke="${C.ochre}" stroke-width="2.6"/>`;
      s += `<text x="${(ml + 6).toFixed(1)}" y="${rvBot - 6}" style="fill:${C.emerald};stroke:none;font:600 9px JetBrains Mono,monospace">Wall bounce (plateau)</text>`;
      s += `<text x="${(W - mr - 6).toFixed(1)}" y="${rvTop + 13}" text-anchor="end" style="fill:${C.ochre};stroke:none;font:700 9px JetBrains Mono,monospace">Riverbed drop</text>`;

      const bTop = 190, bBot = H - 24;
      const Y2 = (v) => bBot - (v / 1.12) * (bBot - bTop);
      s += `<text x="${ml}" y="178" class="k" style="font-size:10.5px">2. Normalized learning rate η / η_max across training progress</text>`;
      [0, 0.5, 1.0].forEach((yv) => {
        s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y2(yv).toFixed(1)}" y2="${Y2(yv).toFixed(1)}"/>`;
        s += `<text x="${ml - 6}" y="${(Y2(yv) + 3.5).toFixed(1)}" text-anchor="end">${Math.round(yv * 100)}%</text>`;
      });
      [0, 25, 50, 75, 100].forEach((xv) => {
        s += `<text x="${X(xv).toFixed(1)}" y="${bBot + 16}" text-anchor="middle">${xv}%</text>`;
      });
      s += `<rect x="${X(wsdStart).toFixed(1)}" y="${bTop}" width="${(X(100) - X(wsdStart)).toFixed(1)}" height="${bBot - bTop}" fill="${C.ochre}" opacity=".12"/>`;
      const pCos = [], pWsd = [];
      for (let p = 0; p <= 100; p += 1) { pCos.push([p, cosLr(p)]); pWsd.push([p, wsdLr(p)]); }
      s += `<path d="${pth(pCos, X, Y2)}" fill="none" stroke="${C.navy}" stroke-width="2.1" stroke-dasharray="5 3"/>`;
      s += `<path d="${pth(pWsd, X, Y2)}" fill="none" stroke="${C.emerald}" stroke-width="2.7"/>`;
      const cosAtB = cosLr(branchPct) * 100, wsdAtB = wsdLr(branchPct) * 100, bx = X(branchPct);
      s += `<line x1="${bx.toFixed(1)}" x2="${bx.toFixed(1)}" y1="${rvTop}" y2="${bBot}" stroke="${C.ochre}" stroke-width="1.5" stroke-dasharray="3 2"/>`;
      s += `<circle cx="${bx.toFixed(1)}" cy="${Y2(cosAtB / 100).toFixed(1)}" r="4.5" fill="${C.navy}" stroke="#fff" stroke-width="1.4"/>`;
      s += `<circle cx="${bx.toFixed(1)}" cy="${Y2(wsdAtB / 100).toFixed(1)}" r="5" fill="${C.emerald}" stroke="#fff" stroke-width="1.4"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(wsdAtB, 0)}% LR`, value: wsdAtB,
        tag: branchPct <= wsdStart ? `WSD plateau ready to branch (Cosine already at ${fmtFix(cosAtB, 1)}%)` : `inside ${coolPct}% annealing cooldown`,
        tagCls: branchPct <= wsdStart ? "ok" : "warn",
        insight: `At ${branchPct}% of planned tokens, Cosine has decayed to ${fmtFix(cosAtB, 1)}% while WSD holds ${fmtFix(wsdAtB, 1)}%—quietly advancing down the riverbed until cooldown drops loss into the basin.`,
        kv: [["WSD LR at branch", `${fmtFix(wsdAtB, 1)}%`], ["Cosine LR at branch", `${fmtFix(cosAtB, 1)}%`], ["Plateau length", `${100 - w - coolPct}% of run`], ["Mean cooldown LR", "33.3% (1 − √τ)"]],
      };
    },

    stability(svg, [sMax, tau]) {
      const gamma = Math.min(1, tau / sMax);
      const sqrtG = Math.sqrt(gamma);
      const sPost = Math.min(sMax, tau);
      const e4m3 = 448;
      const headPre = e4m3 / sMax, headPost = e4m3 / sPost;
      const active = sMax > tau;

      const ratios = [1.0, 0.985, 0.975, 0.965, 0.955, 0.945, 0.935, 0.92];
      const sm = (scale) => {
        const zs = ratios.map((r) => r * scale);
        const m = Math.max(...zs);
        const ex = zs.map((z) => Math.exp(Math.max(-60, z - m)));
        const sum = ex.reduce((a, b) => a + b, 0);
        const ps = ex.map((v) => v / sum);
        const ent = -ps.reduce((acc, p) => acc + (p > 1e-12 ? p * Math.log2(p) : 0), 0);
        return { ps, ent, jac: ps[0] * (1 - ps[0]) };
      };
      const preSm = sm(sMax), postSm = sm(sPost);

      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, cap = 460, narrow = W < 380;
      let s = "";

      const pTop = 36, pBot = 148, pH = pBot - pTop;
      s += `<text x="${px}" y="16" class="k" style="font-size:10.5px">1. Softmax entropy collapse at S_max = ${sMax} vs. QK-Clip rescue (τ = ${tau})</text>`;
      s += `<text x="${px}" y="30" style="fill:${active ? C.crimson : C.emerald};stroke:none;font:600 ${narrow ? 9 : 9.5}px JetBrains Mono,monospace">Pre: H=${fmtFix(preSm.ent, 2)} bits, p₁=${fmtFix(preSm.ps[0] * 100, 1)}%</text>`;
      s += `<text x="${W - px}" y="30" text-anchor="end" style="fill:${C.emerald};stroke:none;font:600 ${narrow ? 9 : 9.5}px JetBrains Mono,monospace">Post: H=${fmtFix(postSm.ent, 2)} bits, p₁=${fmtFix(postSm.ps[0] * 100, 1)}%</text>`;
      s += `<line x1="${px}" x2="${W - px}" y1="${pBot}" y2="${pBot}" stroke="${C.grid}"/>`;
      const slotW = bw / 8;
      for (let i = 0; i < 8; i++) {
        const gx = px + i * slotW + 4, barW = Math.max(4, (slotW - 10) / 2);
        const hPre = Math.max(2, preSm.ps[i] * (pH - 8));
        const hPost = Math.max(2, postSm.ps[i] * (pH - 8));
        s += `<rect x="${gx.toFixed(1)}" y="${(pBot - hPre).toFixed(1)}" width="${barW.toFixed(1)}" height="${hPre.toFixed(1)}" rx="2" fill="${active ? C.crimson : C.navy}" opacity="0.85"/>`;
        s += `<rect x="${(gx + barW + 2).toFixed(1)}" y="${(pBot - hPost).toFixed(1)}" width="${barW.toFixed(1)}" height="${hPost.toFixed(1)}" rx="2" fill="${C.emerald}" opacity="0.9"/>`;
        s += `<text x="${(gx + barW + 1).toFixed(1)}" y="${pBot + 13}" text-anchor="middle" style="font-size:9.5px">t${i + 1}</text>`;
      }

      s += `<line x1="${px}" x2="${W - px}" y1="170" y2="170" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="186" class="k" style="font-size:10.5px">2. Bilinear QK-Clip (W_Q, W_K × √γ) vs. FP8 E4M3 ceiling (448)</text>`;
      const xTau = px + (tau / cap) * bw, x448 = px + (e4m3 / cap) * bw;
      [["Pre-clip S_max", sMax, active ? C.crimson : C.emerald, 204], ["Post-clip min(S_max, τ)", sPost, C.emerald, 246]].forEach(([lbl, val, col, y]) => {
        s += `<text x="${px}" y="${y - 4}" style="fill:${C.ink};stroke:none;font:500 10px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${(x448 - 6).toFixed(1)}" y="${y - 4}" text-anchor="end" style="fill:${col};stroke:none;font:700 10px JetBrains Mono,monospace">${fmtFix(val, 1)}</text>`;
        s += `<rect x="${px}" y="${y}" width="${bw.toFixed(1)}" height="18" rx="4" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y}" width="${Math.min(bw, (val / cap) * bw).toFixed(1)}" height="18" rx="4" fill="${col}"/>`;
      });
      s += `<line x1="${xTau.toFixed(1)}" x2="${xTau.toFixed(1)}" y1="204" y2="274" stroke="${C.ochre}" stroke-width="1.8" stroke-dasharray="4 3"/>`;
      s += `<text x="${(xTau + 4).toFixed(1)}" y="280" class="k" style="fill:${C.ochre};font-size:9.5px">τ=${tau}</text>`;
      s += `<line x1="${x448.toFixed(1)}" x2="${x448.toFixed(1)}" y1="204" y2="274" stroke="${C.violet}" stroke-width="1.8" stroke-dasharray="3 2"/>`;
      s += `<text x="${(x448 - 4).toFixed(1)}" y="280" text-anchor="end" class="k" style="fill:${C.violet};font-size:9.5px">E4M3 (448)</text>`;

      s += `<rect x="${px}" y="290" width="${bw.toFixed(1)}" height="48" rx="7" fill="#F5F6F0" stroke="${C.grid}"/>`;
      s += `<text x="${px + 10}" y="310" style="fill:${C.ink};stroke:none;font:700 11.5px JetBrains Mono,monospace">W_Q, W_K scale √γ = ${fmtFix(sqrtG, 4)} (${active ? "−" + fmtFix((1 - sqrtG) * 100, 1) + "%" : "dormant"})</text>`;
      s += `<text x="${px + 10}" y="328" style="fill:${C.muted};stroke:none;font:500 10px Inter,sans-serif">Softmax Jacobian p₁(1−p₁): ${fmtFix(preSm.jac, 3)} → ${fmtFix(postSm.jac, 3)} · E4M3 headroom ${fmtFix(headPre, 2)}× → ${fmtFix(headPost, 2)}×</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(sqrtG, 4)}×`, value: sqrtG,
        tag: active ? `scales W_Q & W_K by −${fmtFix((1 - sqrtG) * 100, 1)}% (restores H → ${fmtFix(postSm.ent, 2)} bits)` : "QK-Clip dormant (S_max ≤ τ)",
        tagCls: active ? "warn" : "ok",
        insight: `At S_max = ${sMax}, peak softmax weight hits ${fmtFix(preSm.ps[0] * 100, 1)}% (entropy ${fmtFix(preSm.ent, 2)} bits). Scaling W_Q and W_K by √γ = ${fmtFix(sqrtG, 4)} clamps logits to ${tau} and restores ${fmtFix(headPost, 2)}× E4M3 headroom.`,
        kv: [["Weight scale √γ", fmtFix(sqrtG, 4)], ["Pre → Post entropy", `${fmtFix(preSm.ent, 2)} → ${fmtFix(postSm.ent, 2)} b`], ["Post-clip S_max", fmtFix(sPost, 1)], ["E4M3 headroom", `${fmtFix(headPre, 2)}× → ${fmtFix(headPost, 2)}×`]],
      };
    },

    /* ---------- GUIDE 3: TOKENIZERS (5 CONCEPTUAL + ANALYTICAL DUAL LABS) ---------- */
    pieces(svg, [stage]) {
      const stages = [Array.from("retraining"), ["re", "t", "r", "a", "i", "n", "ing"], ["re", "train", "ing"], ["retraining"]];
      const parts = stages[stage], len = parts.length, attnPct = len * len;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2, narrow = W < 380;
      let s = "";
      s += `<text x="${px}" y="16" class="k" style="font-size:10.5px">1. Stage ${stage}: "retraining" → ${len} piece${len === 1 ? "" : "s"} · notice the L×L attention square shrink</text>`;
      const cols = [C.navy, C.emerald, C.ochre, C.violet], gap = 4;
      const chipAreaW = bw - (narrow ? 88 : 114);
      let xOff = px;
      parts.forEach((tok, i) => {
        const tw = Math.max(18, (tok.length / 10) * (chipAreaW - gap * (len - 1)));
        s += `<rect x="${xOff.toFixed(1)}" y="30" width="${tw.toFixed(1)}" height="36" rx="6" fill="${cols[i % cols.length]}"/>`;
        s += `<text x="${(xOff + tw / 2).toFixed(1)}" y="53" text-anchor="middle" style="fill:#fff;stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${tok}</text>`;
        xOff += tw + gap;
      });
      s += `<text x="${px}" y="84" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">${len}×${len} = ${attnPct} pairwise interactions (vs. 10×10 = 100 raw letters).</text>`;

      // Right-hand miniature L×L attention square scaled to 10×10 reference box
      const boxSz = narrow ? 72 : 90, bx = W - px - boxSz, by = 24;
      s += `<rect x="${bx}" y="${by}" width="${boxSz}" height="${boxSz}" rx="4" fill="#F1F3EC" stroke="${C.grid}" stroke-dasharray="3 2"/>`;
      const activeSz = (len / 10) * boxSz;
      const cell = activeSz / len;
      for (let r = 0; r < len; r++) {
        for (let c0 = 0; c0 <= r; c0++) {
          s += `<rect x="${(bx + c0 * cell + 0.6).toFixed(1)}" y="${(by + r * cell + 0.6).toFixed(1)}" width="${Math.max(1.5, cell - 1.2).toFixed(1)}" height="${Math.max(1.5, cell - 1.2).toFixed(1)}" fill="${C.emerald}" opacity="0.85"/>`;
        }
      }
      s += `<text x="${(bx + boxSz / 2).toFixed(1)}" y="${by + boxSz + 12}" text-anchor="middle" style="fill:${C.emerald};stroke:none;font:700 9px JetBrains Mono,monospace">${len}×${len} (${attnPct}% area)</text>`;

      // Panel B (bottom): Quadratic attention work vs merge stage
      const ml = 42, mr = 16, mt = 154, mb = 28;
      const X = (i) => ml + (i / 3) * (W - ml - mr), Y = (v) => H - mb - (v / 100) * (H - mt - mb);
      s += `<text x="${ml}" y="144" class="k" style="font-size:10.5px">2. Quadratic drop: cutting L by 70% cuts L² attention by 91%</text>`;
      [0, 25, 50, 100].forEach((v) => { const y = Y(v).toFixed(1); s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${y}" y2="${y}"/><text x="${ml - 6}" y="${+y + 4}" text-anchor="end">${v}%</text>`; });
      const pts = stages.map((st, i) => [i, st.length * st.length]);
      s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.6"/>`;
      pts.forEach(([i, v]) => {
        const sel = i === stage;
        s += `<circle cx="${X(i).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="${sel ? 7 : 4.5}" fill="${sel ? C.ochre : C.navy}" stroke="#fff" stroke-width="1.5"/>`;
        s += `<text x="${X(i).toFixed(1)}" y="${H - mb + 18}" text-anchor="middle">Stage ${i}</text>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${len} ${len === 1 ? "piece" : "pieces"}`, value: len,
        tag: `${fmt(attnPct, 0)}% of character-level attention work`, tagCls: len <= 3 ? "ok" : "warn",
        insight: `Still 10 letters of text, now packed into ${len} integer IDs (${2 * len} bytes in uint16). Cutting sequence length from 10 to ${len} shrinks quadratic pairs by ${fmt(100 - attnPct, 0)}%.`,
        kv: [["Emitted pieces", String(len)], ["Bytes / token", `${fmtFix(10 / len, 2)} B`], ["16-bit ID bytes", `${2 * len} B`], ["L² attention ratio", `${fmt(attnPct, 0)}%`]],
      };
    },

    width(svg, [vocab]) {
      const bpi = vocab > 65536 ? 4 : 2, maxId = vocab - 1, exactBits = Math.ceil(Math.log2(vocab)), packedGb = exactBits / 8;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2;
      let s = "";

      // Panel A (top): Binary odometer showing all 17 bits of maxId = vocab - 1
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Binary odometer for largest ID = ${fmt(maxId, 0)} (${maxId >= 65536 ? "17th bit overflows 16-bit box!" : "fits inside 16 bits"})</text>`;
      const bits = maxId.toString(2).padStart(17, "0");
      const bitGap = 3, bitW = Math.min(22, (bw - bitGap * 16) / 17), startX = px + (bw - (bitW * 17 + bitGap * 16)) / 2;
      for (let i = 0; i < 17; i++) {
        const isOverflow = i === 0, on = bits[i] === "1", bx = startX + i * (bitW + bitGap);
        const col = isOverflow ? (on ? C.crimson : C.track) : on ? C.emerald : "#E9ECE4";
        s += `<rect x="${bx.toFixed(1)}" y="26" width="${bitW.toFixed(1)}" height="28" rx="4" fill="${col}" stroke="${isOverflow ? C.crimson : C.grid}" stroke-width="${isOverflow ? 1.5 : 1}"/>`;
        s += `<text x="${(bx + bitW / 2).toFixed(1)}" y="45" text-anchor="middle" style="fill:${on ? "#fff" : C.muted};stroke:none;font:700 11px JetBrains Mono,monospace">${bits[i]}</text>`;
        if (i === 0 || i === 1 || i === 16) {
          s += `<text x="${(bx + bitW / 2).toFixed(1)}" y="66" text-anchor="middle" style="fill:${isOverflow ? C.crimson : C.muted};stroke:none;font:600 8.5px JetBrains Mono,monospace">2^${16 - i}</text>`;
        }
      }
      s += `<text x="${px}" y="84" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">${bpi === 2 ? "16 bits hold 2¹⁶ = 65,536 IDs (0..65,535) → 2 bytes/token (uint16)." : "ID 65,536 needs bit 2¹⁶ (17th bit) → promotes every token to 32-bit uint32 (15 wasted zero bits!)."}</text>`;

      // Panel B (bottom): Step cliff chart
      const ml = 46, mr = 16, mt = 114, mb = 26;
      const X = (v) => ml + ((v - 65530) / 12) * (W - ml - mr);
      const Y = (v) => H - mb - (v / 4.6) * (H - mt - mb);
      s += `<text x="${ml}" y="105" class="k" style="font-size:10.5px">2. 1B-token shard size (GB) across the 2¹⁶ = 65,536 boundary</text>`;
      [0, 1, 2, 3, 4].forEach((yv) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/><text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv} GB</text>`; });
      [65530, 65534, 65536, 65538, 65542].forEach((xv) => s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 16}" text-anchor="middle">${fmt(xv, 0)}</text>`);
      const xCliff = X(65536.5);
      s += `<rect x="${ml}" y="${Y(2).toFixed(1)}" width="${(xCliff - ml).toFixed(1)}" height="${(Y(0) - Y(2)).toFixed(1)}" fill="${C.emerald}" opacity=".12"/>`;
      s += `<rect x="${xCliff.toFixed(1)}" y="${Y(4).toFixed(1)}" width="${(W - mr - xCliff).toFixed(1)}" height="${(Y(0) - Y(4)).toFixed(1)}" fill="${C.crimson}" opacity=".12"/>`;
      s += `<path d="M${X(65530).toFixed(1)},${Y(2).toFixed(1)} L${X(65536).toFixed(1)},${Y(2).toFixed(1)} L${X(65537).toFixed(1)},${Y(4).toFixed(1)} L${X(65542).toFixed(1)},${Y(4).toFixed(1)}" fill="none" stroke="${bpi === 2 ? C.emerald : C.crimson}" stroke-width="3"/>`;
      s += `<line x1="${X(65530).toFixed(1)}" x2="${X(65542).toFixed(1)}" y1="${Y(packedGb).toFixed(1)}" y2="${Y(packedGb).toFixed(1)}" stroke="${C.navy}" stroke-dasharray="4 3"/>`;
      s += `<circle cx="${X(vocab).toFixed(1)}" cy="${Y(bpi).toFixed(1)}" r="6.5" fill="${bpi === 2 ? C.emerald : C.crimson}" stroke="#fff" stroke-width="1.6"/>`;
      svg.innerHTML = s;

      return {
        readout: `${bpi} GB`, value: bpi,
        tag: bpi === 2 ? "fits in uint16 (IDs 0..65,535)" : "overflows uint16 → forces uint32!", tagCls: bpi === 2 ? "ok" : "warn",
        insight: `Largest zero-based ID is ${fmt(maxId, 0)} (needs ${exactBits} bits). On a 15T-token corpus, crossing 65,536 expands raw shard storage from 30 TB to 60 TB.`,
        kv: [["Storage dtype", bpi === 2 ? "uint16 (2 B)" : "uint32 (4 B)"], ["Largest token ID", fmt(maxId, 0)], ["1B-token shard", `${bpi}.0 GB`], ["15T-token corpus", `${bpi * 15} TB`]],
      };
    },

    table(svg, [vk, d]) {
      const tiedM = (vk * d) / 1000, untiedM = 2 * tiedM, bf16Mb = untiedM * 2;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, maxM = Math.max(250, untiedM * 1.15);
      let s = "";
      s += `<text x="${px}" y="16" class="k" style="font-size:10.5px">1. Embedding matrix [V × d] = ${vk}k × ${fmt(d, 0)} (grows linearly in d, while layers grow as d²)</text>`;
      [["Tied (shared input & LM head: V×d)", tiedM, C.emerald, 36], ["Untied (separate input + LM head: 2×V×d)", untiedM, C.navy, 88]].forEach(([lbl, val, col, y]) => {
        s += `<text x="${px}" y="${y - 5}" style="fill:${C.ink};stroke:none;font:500 10.5px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y - 5}" text-anchor="end" style="fill:${col};stroke:none;font:600 10.5px JetBrains Mono,monospace">${fmt(val, 1)}M (${fmt(val * 2, 0)} MB BF16)</text>`;
        s += `<rect x="${px}" y="${y}" width="${bw.toFixed(1)}" height="24" rx="5" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y}" width="${Math.max(6, (val / maxM) * bw).toFixed(1)}" height="24" rx="5" fill="${col}"/>`;
      });
      s += `<line x1="${px}" x2="${W - px}" y1="130" y2="130" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="146" class="k" style="font-size:10.5px">2. Why small models tie weights: embedding share shrinks as backbone grows (L·d²)</text>`;
      [
        ["On a 500M model (untied share)", Math.min(100, (untiedM / (500 + untiedM)) * 100), 166, C.crimson],
        ["On a 2B model (untied share)", Math.min(100, (untiedM / (2000 + untiedM)) * 100), 214, C.ochre],
        ["On an 8B model (untied share)", Math.min(100, (untiedM / (8000 + untiedM)) * 100), 262, C.emerald],
        ["On a 70B model (untied share)", Math.min(100, (untiedM / (70000 + untiedM)) * 100), 310, C.navy],
      ].forEach(([lbl, pct, y, col]) => {
        s += `<text x="${px}" y="${y}" style="fill:${C.ink};stroke:none;font:500 10.5px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y}" text-anchor="end" style="fill:${col};stroke:none;font:700 10.5px JetBrains Mono,monospace">${fmtFix(pct, 1)}%</text>`;
        s += `<rect x="${px}" y="${y + 5}" width="${bw.toFixed(1)}" height="14" rx="4" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y + 5}" width="${Math.max(4, (pct / 100) * bw).toFixed(1)}" height="14" rx="4" fill="${col}"/>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${fmt(tiedM, 1)}M weights`, value: tiedM,
        tag: `untied doubles to ${fmt(untiedM, 1)}M (${fmt(bf16Mb, 0)} MB BF16)`, tagCls: tiedM < 150 ? "ok" : "warn",
        insight: `Tying embeddings and the output head saves ${fmt(tiedM, 1)}M parameters (${fmt(tiedM * 16, 0)} MB of static AdamW training VRAM), though output projection FLOPs stay unchanged.`,
        kv: [["Tied weights", `${fmt(tiedM, 1)}M`], ["Untied weights", `${fmt(untiedM, 1)}M`], ["Untied BF16 disk", `${fmt(bf16Mb, 0)} MB`], ["Untied AdamW VRAM", `${fmt((untiedM * 16) / 1000, 2)} GB`]],
      };
    },

    patches(svg, [theta]) {
      const STREAM = [
        ["f", 3.4], ["o", 1.1], ["r", 0.6], [" ", 0.8], ["i", 2.9], [" ", 0.7], ["i", 1.5], ["n", 0.5],
        [" ", 0.8], ["r", 2.6], ["a", 1.2], ["n", 0.7], ["g", 0.5], ["e", 0.4], ["(", 1.3], ["6", 4.1],
        ["5", 3.8], ["5", 3.5], ["3", 3.9], ["6", 3.7], [")", 0.9], [":", 0.5], [" ", 0.8], ["t", 2.8],
        ["r", 1.4], ["a", 1.1], ["i", 0.6], ["n", 0.5], ["(", 1.8], ["x", 3.2], [")", 0.7], ["\n", 1.2],
      ];
      let patchCount = 1;
      for (let i = 1; i < STREAM.length; i++) if (STREAM[i][1] > theta) patchCount++;
      const avgBytes = STREAM.length / patchCount;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2, narrow = W < 380;
      let s = "";

      // Panel A (top): Shannon surprise intuition H = -log2(p)
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. What is entropy (bits)? Number of yes/no questions to guess the next byte: −log₂(p)</text>`;
      const gap = 6, cw = (bw - gap * 2) / 3;
      [
        ["'e' after 'rang'", "p ≈ 0.76 → 0.4 bits", "Predictable: merge!", C.emerald],
        ["'i' in 'for i'", "p ≈ 0.13 → 2.9 bits", "Variable name", C.ochre],
        ["'6' in '65536'", "p ≈ 0.06 → 4.1 bits", "Surprise: new patch!", C.crimson],
      ].forEach(([lbl, bits, sub, col], i) => {
        const cx = px + i * (cw + gap);
        s += `<rect x="${cx.toFixed(1)}" y="24" width="${cw.toFixed(1)}" height="54" rx="6" fill="#F5F6F0" stroke="${col}" stroke-width="1.3"/>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="39" style="fill:${col};stroke:none;font:700 ${narrow ? 8.5 : 9.5}px JetBrains Mono,monospace">${lbl}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="55" style="fill:${C.ink};stroke:none;font:700 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${bits}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="70" style="fill:${C.muted};stroke:none;font:500 9px Inter,sans-serif">${sub}</text>`;
      });

      // Panel B (bottom): BLT skyline
      const ml = 34, mr = 10, mt = 112, mb = 26;
      const Y = (v) => H - mb - (v / 4.8) * (H - mt - mb);
      s += `<text x="${ml}" y="102" class="k" style="font-size:10.5px">2. BLT byte-entropy skyline — red spikes (&gt; θ) start a new dynamic patch</text>`;
      [0, 1, 2, 3, 4].forEach((yv) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/><text x="${ml - 5}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv}b</text>`; });
      const barW = (W - ml - mr) / STREAM.length;
      STREAM.forEach(([ch, h], i) => {
        const x = ml + i * barW, spike = i > 0 && h > theta, yTop = Y(h), hPx = Y(0) - yTop;
        s += `<rect x="${(x + 1).toFixed(1)}" y="${yTop.toFixed(1)}" width="${Math.max(2, barW - 2).toFixed(1)}" height="${hPx.toFixed(1)}" rx="2" fill="${spike ? C.crimson : C.emerald}"/>`;
        if (spike) s += `<line x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${mt}" y2="${Y(0)}" stroke="${C.crimson}" stroke-width="1" opacity=".45"/>`;
        if (!narrow || i % 2 === 0) s += `<text x="${(x + barW / 2).toFixed(1)}" y="${H - 8}" text-anchor="middle" style="font:600 9px JetBrains Mono,monospace">${ch === "\n" ? "↵" : ch === " " ? "·" : ch}</text>`;
      });
      const yT = Y(theta);
      s += `<line x1="${ml}" x2="${W - mr}" y1="${yT.toFixed(1)}" y2="${yT.toFixed(1)}" stroke="${C.ochre}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${(W - mr - 3).toFixed(1)}" y="${(yT - 5).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.ochre};font-size:10px">θ = ${fmtFix(theta, 1)} bits</text>`;
      svg.innerHTML = s;

      return {
        readout: `${patchCount} ${patchCount === 1 ? "patch" : "patches"}`, value: patchCount,
        tag: `${fmtFix(avgBytes, 2)} bytes/patch across 32 bytes`, tagCls: avgBytes >= 4 ? "ok" : "warn",
        insight: `At threshold θ = ${fmtFix(theta, 1)} bits, BLT allocates tight patches to high-entropy digits ("65536") while merging predictable keywords ("range", "train").`,
        kv: [["Dynamic patches", String(patchCount)], ["Mean patch size", `${fmtFix(avgBytes, 2)} B`], ["Relative L² vs bytes", `${fmtFix(Math.pow(patchCount / 32, 2) * 100, 1)}%`], ["Threshold θ", `${fmtFix(theta, 1)} bits`]],
      };
    },

    fertility(svg, [langIdx, vocabIdx]) {
      const LANGS = ["English prose", "Python code", "CJK (JA/ZH)", "Devanagari / Arabic"];
      const VOCABS = ["32k BPE", "50k BPE", "128k BPE", "262k Gemma 3"];
      const MAT = [
        [1.18, 1.10, 1.00, 0.95],
        [1.55, 1.40, 1.15, 1.08],
        [2.85, 2.50, 1.45, 1.20],
        [4.20, 3.60, 1.95, 1.35],
      ];
      const k = MAT[langIdx][vocabIdx];
      const l2 = k * k;
      const effCtx = 128 / k;

      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, narrow = W < 380;
      let s = "";
      // Panel A (top): UTF-8 byte width visual (1 byte ASCII vs 3 bytes CJK/Devanagari)
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Root cause: UTF-8 byte width × BPE merge starvation</text>`;
      const gap = 6, cw = (bw - gap * 2) / 3;
      [
        ["ASCII 'a'", "1 UTF-8 byte", "0x61 → 1/4 token", C.emerald],
        ["Arabic 'ع'", "2 UTF-8 bytes", "0xD8 0xB9 → 1–2 tok", C.ochre],
        ["Hindi 'अ' / 汉", "3 UTF-8 bytes", "3 bytes → up to 3 tok!", C.crimson],
      ].forEach(([lbl, bytes, sub, col], i) => {
        const cx = px + i * (cw + gap);
        s += `<rect x="${cx.toFixed(1)}" y="24" width="${cw.toFixed(1)}" height="52" rx="6" fill="#F5F6F0" stroke="${col}" stroke-width="1.3"/>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="39" style="fill:${col};stroke:none;font:700 ${narrow ? 9 : 10}px JetBrains Mono,monospace">${lbl}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="54" style="fill:${C.ink};stroke:none;font:700 10px JetBrains Mono,monospace">${bytes}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="68" style="fill:${C.muted};stroke:none;font:500 9px Inter,sans-serif">${sub}</text>`;
      });

      // Panel B (bottom): Fertility across scripts on active vocab
      s += `<line x1="${px}" x2="${W - px}" y1="90" y2="90" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="106" class="k" style="font-size:10.5px">2. Fertility k× &amp; quadratic prefill k²× on ${VOCABS[vocabIdx]} (En @ 128k = 1.00×)</text>`;
      LANGS.forEach((nm, i) => {
        const val = MAT[i][vocabIdx], sel = i === langIdx, y = 128 + i * 48;
        const wBar = Math.max(8, (val / 4.4) * (bw * 0.78));
        s += `<text x="${px}" y="${y}" style="fill:${sel ? C.ink : C.muted};stroke:none;font:${sel ? 700 : 500} 10.5px Inter,sans-serif">${nm}</text>`;
        s += `<text x="${W - px}" y="${y}" text-anchor="end" style="fill:${sel ? (val > 2 ? C.crimson : C.emerald) : C.muted};stroke:none;font:700 10.5px JetBrains Mono,monospace">${fmtFix(val, 2)}× tok &middot; ${fmtFix(val * val, 2)}× L²</text>`;
        s += `<rect x="${px}" y="${y + 6}" width="${bw.toFixed(1)}" height="18" rx="4" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y + 6}" width="${wBar.toFixed(1)}" height="18" rx="4" fill="${sel ? (val > 2 ? C.crimson : C.navy) : C.ghost}"/>`;
      });
      s += `<text x="${px}" y="332" style="fill:${C.muted};stroke:none;font:600 10px JetBrains Mono,monospace">EFFECTIVE 128K CONTEXT IN ${LANGS[langIdx].toUpperCase()}: ${fmtFix(effCtx, 1)}K EQUIVALENT ENGLISH TOKENS</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(k, 2)}× tokens`, value: k,
        tag: `${fmtFix(l2, 2)}× prefill attention · ${fmtFix(effCtx, 1)}k effective context`,
        tagCls: k <= 1.5 ? "ok" : "warn",
        insight: `${LANGS[langIdx]} on ${VOCABS[vocabIdx]} emits ${fmtFix(k, 2)}× as many tokens as English on 128k BPE—shrinking a 128k window to ${fmtFix(effCtx, 1)}k and multiplying quadratic prefill work ${fmtFix(l2, 2)}×.`,
        kv: [["API / token tax", `${fmtFix(k, 2)}×`], ["Quadratic prefill L²", `${fmtFix(l2, 2)}×`], ["Effective 128k ctx", `${fmtFix(effCtx, 1)}k`], ["Active tokenizer", VOCABS[vocabIdx]]],
      };
    },

    /* ---------- GUIDE 4: ATTENTION & KERNELS (5 CONCEPTUAL + ANALYTICAL DUAL LABS) ---------- */
    pairs(svg, [S]) {
      const totalPairs = (S * (S + 1)) / 2;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, narrow = W < 400;
      const matSize = narrow ? 124 : 146, mx = 12, my = 26, cell = matSize / S;
      let s = "";
      s += `<defs><linearGradient id="pfade" gradientUnits="userSpaceOnUse" x1="${mx}" y1="${my}" x2="${mx + matSize}" y2="${my + matSize}"><stop stop-color="${C.navy}"/><stop offset="1" stop-color="${C.emerald}"/></linearGradient></defs>`;
      s += `<text x="${mx}" y="15" class="k" style="font-size:10.5px">1. Gauss triangle: S(S+1)/2 = ${fmt(totalPairs, 0)}</text>`;
      s += `<rect x="${mx}" y="${my}" width="${matSize}" height="${matSize}" rx="4" fill="#F0F2EC" stroke="${C.grid}"/>`;
      for (let i = 0; i < S; i++) s += `<rect x="${mx}" y="${(my + i * cell).toFixed(1)}" width="${Math.max(1, (i + 1) * cell - 0.6).toFixed(1)}" height="${Math.max(1, cell - 0.6).toFixed(1)}" fill="url(#pfade)"/>`;
      const tile = matSize / 4;
      for (let t = 1; t < 4; t++) {
        s += `<line x1="${(mx + t * tile).toFixed(1)}" x2="${(mx + t * tile).toFixed(1)}" y1="${my}" y2="${my + matSize}" stroke="#fff" stroke-width="1.2" opacity=".75"/>`;
        s += `<line x1="${mx}" x2="${mx + matSize}" y1="${(my + t * tile).toFixed(1)}" y2="${(my + t * tile).toFixed(1)}" stroke="#fff" stroke-width="1.2" opacity=".75"/>`;
      }
      // Top-right: RoPE 2D Rotation Clock showing relative angle (m - n)θ
      const rCx = mx + matSize + (W - (mx + matSize) - 12) / 2, rCy = my + matSize / 2, rad = Math.min(54, (W - (mx + matSize) - 36) / 2);
      if (rad > 28) {
        s += `<text x="${rCx.toFixed(1)}" y="15" text-anchor="middle" class="k" style="font-size:10px">RoPE 2D rotation: ⟨R_m q, R_n k⟩</text>`;
        s += `<circle cx="${rCx.toFixed(1)}" cy="${rCy.toFixed(1)}" r="${rad.toFixed(1)}" fill="#F5F6F0" stroke="${C.grid}" stroke-width="1.3"/>`;
        const aM = -0.35 - (S / 64) * 1.4, aN = aM + 0.72;
        const qx = rCx + rad * 0.86 * Math.cos(aM), qy = rCy + rad * 0.86 * Math.sin(aM);
        const kx = rCx + rad * 0.86 * Math.cos(aN), ky = rCy + rad * 0.86 * Math.sin(aN);
        s += `<line x1="${rCx.toFixed(1)}" y1="${rCy.toFixed(1)}" x2="${qx.toFixed(1)}" y2="${qy.toFixed(1)}" stroke="${C.navy}" stroke-width="2.4"/>`;
        s += `<circle cx="${qx.toFixed(1)}" cy="${qy.toFixed(1)}" r="4" fill="${C.navy}"/>`;
        s += `<line x1="${rCx.toFixed(1)}" y1="${rCy.toFixed(1)}" x2="${kx.toFixed(1)}" y2="${ky.toFixed(1)}" stroke="${C.emerald}" stroke-width="2.4"/>`;
        s += `<circle cx="${kx.toFixed(1)}" cy="${ky.toFixed(1)}" r="4" fill="${C.emerald}"/>`;
        s += `<text x="${rCx.toFixed(1)}" y="${(my + matSize + 12).toFixed(1)}" text-anchor="middle" style="fill:${C.muted};stroke:none;font:600 9px JetBrains Mono,monospace">Angle = (m−n)θ only!</text>`;
      }

      // Panel B (bottom): Quadratic O(S^2) growth curve
      const ml = 46, mr = 16, mt = 208, mb = 26;
      const X = (v) => ml + ((v - 4) / 60) * (W - ml - mr), Y = (v) => H - mb - (v / 2150) * (H - mt - mb);
      s += `<text x="${ml}" y="198" class="k" style="font-size:10.5px">2. Quadratic triangle growth: doubling S multiplies pairs ~4× (Flash tiles keep HBM O(S))</text>`;
      [0, 1000, 2000].forEach((v) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}"/><text x="${ml - 6}" y="${(Y(v) + 3.5).toFixed(1)}" text-anchor="end">${v}</text>`; });
      [4, 16, 32, 48, 64].forEach((xv) => s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 15}" text-anchor="middle">S=${xv}</text>`);
      const pts = [];
      for (let k = 4; k <= 64; k += 2) pts.push([k, (k * (k + 1)) / 2]);
      s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.ochre}" stroke-width="2.5"/>`;
      s += `<circle cx="${X(S).toFixed(1)}" cy="${Y(totalPairs).toFixed(1)}" r="6" fill="${C.emerald}" stroke="#fff" stroke-width="1.6"/>`;
      svg.innerHTML = s;

      const dblRatio = ((2 * S + 1) * 2) / (S + 1);
      return {
        readout: `${fmt(totalPairs, 0)} pairs`, value: totalPairs,
        tag: `doubling S multiplies pairs by ${fmtFix(dblRatio, 2)}×`, tagCls: "ok",
        insight: `Row 1 sees 1 key; row ${S} sees ${S} keys (Gauss sum S(S+1)/2). FlashAttention tiles this triangle in SRAM while RoPE encodes relative distance (m−n)θ.`,
        kv: [["Visible pairs", fmt(totalPairs, 0)], ["Full square S²", fmt(S * S, 0)], ["Causal density", `${fmtFix((totalPairs / (S * S)) * 100, 1)}%`], ["Next 2× jump", `${fmtFix(dblRatio, 2)}×`]],
      };
    },

    cache(svg, [exp, ki]) {
      const heads = 2 ** exp, pos = ki * 1024;
      const gib = (2 * 32 * heads * 128 * pos * 2) / 2 ** 30;
      const mhaGib = (2 * 32 * 32 * 128 * pos * 2) / 2 ** 30;
      const mlaGib = (32 * 576 * pos * 2) / 2 ** 30;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 300, px = 12, bw = W - px * 2, maxG = Math.max(4, mhaGib);
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">KV cache @ ${fmt(pos, 0)} tokens (32 layers, BF16, 1 sequence)</text>`;
      [["MHA baseline (32 KV heads)", mhaGib, C.crimson, 34], [`Your GQA (${heads} KV head${heads === 1 ? "" : "s"}, ${32 / heads}× sharing)`, gib, C.emerald, 78], ["DeepSeek MLA latent (576 dim)", mlaGib, C.navy, 122]].forEach(([lbl, val, col, y]) => {
        s += `<text x="${px}" y="${y}" style="fill:${C.ink};stroke:none;font:500 10.8px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y}" text-anchor="end" style="fill:${col};stroke:none;font:600 11px JetBrains Mono,monospace">${fmtFix(val, 2)} GiB</text>`;
        s += `<rect x="${px}" y="${y + 6}" width="${bw.toFixed(1)}" height="16" rx="4" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y + 6}" width="${Math.max(4, (val / maxG) * bw).toFixed(1)}" height="16" rx="4" fill="${col}"/>`;
      });
      const ml = 46, mr = 16, mt = 176, mb = 28, yMax = Math.max(8, (2 * 32 * 32 * 128 * 64 * 1024 * 2) / 2 ** 30);
      const X = (v) => ml + ((v - 1) / 63) * (W - ml - mr), Y = (v) => H - mb - (v / yMax) * (H - mt - mb);
      s += `<text x="${ml}" y="${mt - 8}" style="font-size:10px">Linear KV growth from 1K to 64K tokens (GiB)</text>`;
      [0, 16, 32].forEach((v) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}"/><text x="${ml - 6}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end">${v}G</text>`; });
      [1, 16, 32, 64].forEach((k) => { s += `<text x="${X(k).toFixed(1)}" y="${H - mb + 17}" text-anchor="${k === 64 ? "end" : k === 1 ? "start" : "middle"}">${k}K</text>`; });
      s += `<path d="${pth([[1, (2 * 32 * 32 * 128 * 1024 * 2) / 2 ** 30], [64, yMax]], X, Y)}" fill="none" stroke="${C.crimson}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<path d="${pth([[1, (2 * 32 * heads * 128 * 1024 * 2) / 2 ** 30], [64, (2 * 32 * heads * 128 * 64 * 1024 * 2) / 2 ** 30]], X, Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.6"/>`;
      s += `<path d="${pth([[1, (32 * 576 * 1024 * 2) / 2 ** 30], [64, (32 * 576 * 64 * 1024 * 2) / 2 ** 30]], X, Y)}" fill="none" stroke="${C.navy}" stroke-width="2"/>`;
      s += `<circle cx="${X(ki).toFixed(1)}" cy="${Y(gib).toFixed(1)}" r="5.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.5"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(gib, 2)} GiB`, value: gib,
        tag: `${fmt((heads / 32) * 100, 1)}% of MHA cache (${32 / heads} query ${32 / heads === 1 ? "head" : "heads"} / KV head)`, tagCls: heads <= 8 ? "ok" : "warn",
        insight: `At ${fmt(pos, 0)} tokens, ${heads} KV heads store ${fmtFix(gib, 2)} GiB vs. ${fmtFix(mhaGib, 2)} GiB for MHA—while DeepSeek MLA's 576-dim latent needs only ${fmtFix(mlaGib, 2)} GiB.`,
        kv: [["Active GQA cache", `${fmtFix(gib, 2)} GiB`], ["MHA (32 KV) cache", `${fmtFix(mhaGib, 2)} GiB`], ["MLA latent equiv.", `${fmtFix(mlaGib, 2)} GiB`], ["Max users in 40 GiB", fmt(Math.floor(40 / gib), 0)]],
      };
    },

    window(svg, [ki]) {
      const S = ki * 1024, full = 30 * S, kept = 25 * Math.min(S, 1024) + 5 * S, pct = (kept / full) * 100;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 274, px = 12, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">30-layer retention map @ ${ki} Ki tokens (5:1 local/global)</text>`;
      const topY = 30, mapH = 88, colW = bw / 30;
      for (let i = 0; i < 30; i++) {
        const isGlobal = (i + 1) % 6 === 0, frac = isGlobal ? 1 : Math.min(1, 1024 / S), bh = Math.max(4, frac * mapH), x = px + i * colW;
        s += `<rect x="${(x + 1).toFixed(1)}" y="${topY}" width="${Math.max(3, colW - 2).toFixed(1)}" height="${mapH}" rx="2" fill="${C.track}"/>`;
        s += `<rect x="${(x + 1).toFixed(1)}" y="${(topY + mapH - bh).toFixed(1)}" width="${Math.max(3, colW - 2).toFixed(1)}" height="${bh.toFixed(1)}" rx="2" fill="${isGlobal ? C.navy : C.emerald}"/>`;
      }
      s += `<text x="${px}" y="${topY + mapH + 14}" style="font-size:9.5px">Layer 1 → Layer 30 (every 6th layer is global steel-navy; others cap at 1,024 tokens)</text>`;
      const ml = 42, mr = 16, mt = 160, mb = 26;
      const X = (v) => ml + ((v - 1) / 63) * (W - ml - mr), Y = (v) => H - mb - (v / 100) * (H - mt - mb);
      [0, 16.7, 50, 100].forEach((v) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}"/><text x="${ml - 6}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end">${v === 16.7 ? "1/6" : v + "%"}</text>`; });
      const pts = [];
      for (let k = 1; k <= 64; k += 1) pts.push([k, ((25 + 5 * k) / (30 * k)) * 100]);
      s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.ochre}" stroke-width="2.5"/>`;
      s += `<circle cx="${X(ki).toFixed(1)}" cy="${Y(pct).toFixed(1)}" r="5.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.5"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(pct, 2)}% retained`, value: kept,
        tag: `${fmt(kept, 0)} of ${fmt(full, 0)} layer-token slots kept`, tagCls: "ok",
        insight: `Five global layers retain ${fmt(5 * S, 0)} positions; the 25 local layers cap at ${fmt(25 * Math.min(S, 1024), 0)}. Retained KV memory approaches 1/6 (16.7%).`,
        kv: [["Retained slots", fmt(kept, 0)], ["All-global slots", fmt(full, 0)], ["KV reduction", `${fmtFix(full / kept, 2)}×`], ["Asymptotic floor", "16.67% (1/6)"]],
      };
    },

    kernels(svg, [bsKi, vk]) {
      const bs = bsKi * 1024, V = vk * 1000, naiveGb = (bs * V * 8) / 1e9, fusedGb = (2048 * V * 8) / 1e9, saving = naiveGb / fusedGb;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, cap = Math.max(85, naiveGb * 1.12);
      let s = "";
      s += `<text x="${px}" y="20" class="k" style="font-size:11px">FP32 logit + gradient peak memory vs. 80 GB H100</text>`;
      [["Naive PyTorch [B, S, V] FP32", naiveGb, naiveGb > 64 ? C.crimson : C.ochre, 46], ["Liger Fused Linear Cross-Entropy", fusedGb, C.emerald, 118]].forEach(([lbl, val, col, y]) => {
        s += `<text x="${px}" y="${y - 8}" style="fill:${C.ink};stroke:none;font:600 11px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y - 8}" text-anchor="end" style="fill:${col};stroke:none;font:700 11.5px JetBrains Mono,monospace">${fmtFix(val, 2)} GB</text>`;
        s += `<rect x="${px}" y="${y}" width="${bw.toFixed(1)}" height="30" rx="6" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y}" width="${Math.max(5, (val / cap) * bw).toFixed(1)}" height="30" rx="6" fill="${col}"/>`;
      });
      const x80 = px + (80 / cap) * bw;
      s += `<line x1="${x80.toFixed(1)}" x2="${x80.toFixed(1)}" y1="36" y2="164" stroke="${C.crimson}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${Math.min(W - px, x80 + 4).toFixed(1)}" y="175" text-anchor="${x80 > W - 90 ? "end" : "start"}" class="k" style="fill:${C.crimson};font-size:10px">80 GB H100 CEILING</text>`;
      s += `<rect x="${px}" y="194" width="${bw.toFixed(1)}" height="58" rx="8" fill="#F5F6F0" stroke="${C.grid}"/>`;
      s += `<text x="${px + 12}" y="218" style="fill:${C.ink};stroke:none;font:700 12.5px JetBrains Mono,monospace">Chunked FLCE cuts logit peak ${fmtFix(saving, 1)}× (saves ${fmtFix(naiveGb - fusedGb, 1)} GB)</text>`;
      s += `<text x="${px + 12}" y="238" style="fill:${C.muted};stroke:none;font:500 11px Inter,sans-serif">Micro-batch ${fmt(bs, 0)} tok × ${vk}k vocab = ${fmtFix((bs * V) / 1e9, 2)}B logit floats per step</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(naiveGb, 1)} GB`, value: naiveGb,
        tag: naiveGb > 64 ? `blows past 80 GB H100! Fused needs ${fmtFix(fusedGb, 2)} GB` : `fused kernel drops this to ${fmtFix(fusedGb, 2)} GB`,
        tagCls: naiveGb > 64 ? "warn" : "ok",
        insight: `Materializing FP32 logits and gradients for ${fmt(bs, 0)} tokens × ${vk}k vocab consumes ${fmtFix(naiveGb, 2)} GB before layer weights or optimizer state.`,
        kv: [["Naive logits+grad", `${fmtFix(naiveGb, 2)} GB`], ["Liger FLCE (2K chunk)", `${fmtFix(fusedGb, 2)} GB`], ["VRAM saved", `${fmtFix(naiveGb - fusedGb, 2)} GB`], ["Peak reduction", `${fmtFix(saving, 1)}×`]],
      };
    },

    roofline(svg, [bw, peak, oi]) {
      const ridge = (peak * 1000) / bw;
      const attTf = Math.min(peak, (bw * oi) / 1000);
      const utilPct = (attTf / peak) * 100;
      const c = chart(svg, { x0: -0.2, x1: 3.0, y0: -0.6, y1: 3.6, xt: [0, 1, 2, 3], xl: (v) => (v === 0 ? "1 F/B" : v === 1 ? "10 F/B" : v === 2 ? "100 F/B" : "1k F/B"), yt: [0, 1, 2, 3], yl: (v) => (v === 0 ? "1 TF" : v === 1 ? "10 TF" : v === 2 ? "100 TF" : "1k TF"), ml: 48, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      [["B200", 8000, 2250], ["H100", 3350, 989], ["A100", 2039, 312], ["M3 Max", 400, 14]].forEach(([nm, gbw, gpk]) => {
        const gpts = [];
        for (let lx = -0.2; lx <= 3.0; lx += 0.1) gpts.push([lx, Math.max(-0.58, Math.log10(Math.min(gpk, (gbw * Math.pow(10, lx)) / 1000)))]);
        s += `<path d="${pth(gpts, c.X, c.Y)}" fill="none" stroke="${C.ghost}" stroke-width="1.3" stroke-dasharray="4 3"/>`;
        if (Math.abs(gbw - bw) > 10 || Math.abs(gpk - peak) > 2) s += `<text x="${(c.W - c.m.r - 2).toFixed(1)}" y="${(c.Y(Math.log10(gpk)) - 4).toFixed(1)}" text-anchor="end" style="fill:${C.muted};font-size:9.5px">${nm}</text>`;
      });
      const pts = [];
      for (let lx = -0.2; lx <= 3.0; lx += 0.05) pts.push([lx, Math.max(-0.58, Math.log10(Math.min(peak, (bw * Math.pow(10, lx)) / 1000)))]);
      s += `<path d="${pth(pts, c.X, c.Y)}" fill="none" stroke="${C.ink}" stroke-width="2.8"/>`;
      const rx = Math.log10(ridge);
      if (rx >= -0.1 && rx <= 2.95) {
        s += `<line x1="${c.X(rx).toFixed(1)}" x2="${c.X(rx).toFixed(1)}" y1="${c.Y(Math.log10(peak)).toFixed(1)}" y2="${c.Y(-0.6).toFixed(1)}" stroke="${C.navy}" stroke-dasharray="4 3"/>`;
        s += `<text x="${(c.X(rx) + (rx > 2.2 ? -6 : 6)).toFixed(1)}" y="${(c.Y(-0.6) - 8).toFixed(1)}" text-anchor="${rx > 2.2 ? "end" : "start"}" class="k" style="fill:${C.navy};font-size:10px">Ridge ${fmtFix(ridge, 1)}</text>`;
      }
      const ux = c.X(Math.log10(oi)), uy = c.Y(Math.max(-0.55, Math.log10(Math.max(0.28, attTf))));
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="8" fill="none" stroke="${C.ochre}" stroke-width="2.4"/>`;
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="3.8" fill="${C.ochre}"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Log-log Roofline: attainable TFLOPs/s vs. operational intensity (FLOP/B)</text>`;
      svg.innerHTML = s;

      return {
        readout: `${attTf < 10 ? fmtFix(attTf, 2) : fmt(attTf, 1)} TF/s`, value: attTf,
        tag: oi < ridge ? `bandwidth-bound (${utilPct < 10 ? fmtFix(utilPct, 2) : fmtFix(utilPct, 1)}% of peak)` : "compute-bound (100% roof)",
        tagCls: oi >= ridge ? "ok" : "warn",
        insight: `Ridge point = ${fmtFix(ridge, 1)} FLOP/B. At ${oi} FLOP/B, this GPU delivers ${attTf < 10 ? fmtFix(attTf, 2) : fmt(attTf, 1)} TF/s (${utilPct < 10 ? fmtFix(utilPct, 2) : fmtFix(utilPct, 1)}% peak).`,
        kv: [["Ridge point", `${fmtFix(ridge, 1)} F/B`], ["Attainable TF/s", `${attTf < 10 ? fmtFix(attTf, 2) : fmt(attTf, 1)} TF`], ["Peak utilization", `${utilPct < 10 ? fmtFix(utilPct, 2) : fmtFix(utilPct, 1)}%`], ["8B FP16 b=1 ceil", `${fmtFix(bw / 16, 1)} tok/s`]],
      };
    },

    /* ---------- GUIDE 5: POST-TRAINING & PERSONAL LLMS (5 CONCEPTUAL DUAL LABS) ---------- */
    rollouts(svg, [G, Lout]) {
      const tokens = 128 * G * Lout, budget = 500000, decShare = ((2 / 0.18) / (2 / 0.18 + 6 / 0.4)) * 100;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, maxT = Math.max(budget * 1.25, tokens * 1.1);
      let s = "";

      // Panel A (top): Live GRPO Group Advantage z-score visualizer (A_i = (r_i - mean)/std)
      const gShow = Math.min(8, Math.max(2, G));
      const rewards = [];
      for (let i = 0; i < gShow; i++) rewards.push(i % 3 === 0 ? 1 : 0);
      const meanR = rewards.reduce((a, b) => a + b, 0) / gShow;
      const stdR = Math.sqrt(rewards.reduce((a, r) => a + (r - meanR) ** 2, 0) / gShow) || 1;
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. How GRPO scores without a Critic: z-score advantage A_i = (r_i − μ) / σ (μ = ${fmtFix(meanR, 2)})</text>`;
      const midY = 66, slotW = bw / gShow;
      s += `<line x1="${px}" x2="${W - px}" y1="${midY}" y2="${midY}" stroke="${C.ink}" stroke-width="1.2"/>`;
      rewards.forEach((r, i) => {
        const adv = (r - meanR) / stdR;
        const barH = Math.min(34, Math.abs(adv) * 20);
        const gx = px + i * slotW + 5, gw = Math.max(10, slotW - 10);
        const by = adv >= 0 ? midY - barH : midY;
        s += `<rect x="${gx.toFixed(1)}" y="${by.toFixed(1)}" width="${gw.toFixed(1)}" height="${barH.toFixed(1)}" rx="3" fill="${adv >= 0 ? C.emerald : C.crimson}" opacity="0.88"/>`;
        s += `<text x="${(gx + gw / 2).toFixed(1)}" y="${(adv >= 0 ? by - 4 : by + barH + 11).toFixed(1)}" text-anchor="middle" style="fill:${adv >= 0 ? C.emerald : C.crimson};stroke:none;font:700 8.5px JetBrains Mono,monospace">${adv >= 0 ? "+" : ""}${fmtFix(adv, 1)}</text>`;
      });
      s += `<text x="${px}" y="118" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">Green winners (r=1) get positive probability push; red misses (r=0) get pushed down—zero Value Critic needed.</text>`;

      // Panel B (bottom): Rollout token volume & decode vs update split
      s += `<line x1="${px}" x2="${W - px}" y1="130" y2="130" stroke="${C.grid}"/>`;
      s += `<text x="${px}" y="146" class="k" style="font-size:10.5px">2. Rollout tokens / step (128 prompts × ${G} tries × ${Lout} tok) &amp; GPU-time split</text>`;
      const y1 = 156, bh = 28;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="${C.track}"/>`;
      s += `<rect x="${px}" y="${y1}" width="${Math.min(bw, (tokens / maxT) * bw).toFixed(1)}" height="${bh}" rx="6" fill="${tokens <= budget ? C.emerald : C.crimson}"/>`;
      const xBud = px + (budget / maxT) * bw;
      s += `<line x1="${xBud.toFixed(1)}" x2="${xBud.toFixed(1)}" y1="${y1 - 4}" y2="${y1 + bh + 14}" stroke="${C.ochre}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${Math.min(W - px, xBud + 4).toFixed(1)}" y="${y1 + bh + 13}" text-anchor="${xBud > W - 110 ? "end" : "start"}" class="k" style="fill:${C.ochre};font-size:9.5px">500K CAP</text>`;
      s += `<text x="${px + 10}" y="${y1 + 18}" style="fill:#fff;stroke:none;font:700 10.5px JetBrains Mono,monospace">${fmt(tokens, 0)} tok</text>`;

      const y2 = 224, dW = (decShare / 100) * bw;
      s += `<text x="${px}" y="${y2 - 6}" style="fill:${C.muted};stroke:none;font:600 9.5px JetBrains Mono,monospace">DECODE (2N @ 18% MFU) VS. UPDATE (6N @ 40% MFU)</text>`;
      s += `<rect x="${px}" y="${y2}" width="${dW.toFixed(1)}" height="26" rx="5" fill="${C.navy}"/>`;
      s += `<rect x="${(px + dW + 3).toFixed(1)}" y="${y2}" width="${(bw - dW - 3).toFixed(1)}" height="26" rx="5" fill="${C.violet}"/>`;
      s += `<text x="${(px + dW / 2).toFixed(1)}" y="${y2 + 17}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10px JetBrains Mono,monospace">DECODE ${fmtFix(decShare, 1)}%</text>`;
      s += `<text x="${(px + dW + (bw - dW) / 2).toFixed(1)}" y="${y2 + 17}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10px JetBrains Mono,monospace">UPDATE ${fmtFix(100 - decShare, 1)}%</text>`;

      s += `<rect x="${px}" y="272" width="${bw.toFixed(1)}" height="58" rx="8" fill="#F5F6F0" stroke="${C.grid}"/>`;
      s += `<text x="${px + 12}" y="294" style="fill:${C.ink};stroke:none;font:700 12px JetBrains Mono,monospace">Across 1,000 RL steps: ${fmtFix((tokens * 1000) / 1e9, 2)}B rollout tokens</text>`;
      s += `<text x="${px + 12}" y="314" style="fill:${C.muted};stroke:none;font:500 10.5px Inter,sans-serif">Max group size inside 500k cap at ${Lout} tok/answer: G = ${Math.floor(budget / (128 * Lout))}</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(tokens, 0)} tokens`, value: tokens,
        tag: tokens <= budget ? `${fmt(budget - tokens, 0)} tokens under 500k cap` : `${fmt(tokens - budget, 0)} tokens over 500k cap`,
        tagCls: tokens <= budget ? "ok" : "warn",
        insight: `${fmt(128 * G, 0)} completions averaging ${Lout} tokens generate ${fmt(tokens, 0)} tokens for a single GRPO update.`,
        kv: [["Completions / step", fmt(128 * G, 0)], ["Output tokens", fmt(tokens, 0)], ["Max G in 500k cap", String(Math.floor(budget / (128 * Lout)))], ["1,000-step volume", `${fmtFix((tokens * 1000) / 1e9, 2)}B tok`]],
      };
    },

    odds(svg, [k, pPct, vPct]) {
      const p = pPct / 100, v = vPct / 100;
      const passAt = (kk) => (1 - Math.pow(1 - p, kk)) * 100;
      const effAcc = (kk) => pPct + (passAt(kk) - pPct) * Math.pow(Math.max(0, (v - 0.5) / 0.5), 1.4);
      const cov = passAt(k), sel = effAcc(k);
      const c = chart(svg, { x0: 1, x1: 16, y0: 0, y1: 105, xt: [1, 4, 8, 12, 16], xl: (x) => "k=" + x, yt: [0, 25, 50, 75, 100], yl: (y) => y + "%", ml: 42, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      s += `<line x1="${c.m.l}" x2="${c.W - c.m.r}" y1="${c.Y(pPct).toFixed(1)}" y2="${c.Y(pPct).toFixed(1)}" stroke="${C.ochre}" stroke-dasharray="4 3"/>`;
      const pOrc = [], pSel = [];
      for (let kk = 1; kk <= 16; kk++) { pOrc.push([kk, passAt(kk)]); pSel.push([kk, effAcc(kk)]); }
      s += `<path d="${pth(pOrc, c.X, c.Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.6"/>`;
      s += `<path d="${pth(pSel, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.4" stroke-dasharray="6 3"/>`;
      s += `<circle cx="${c.X(k).toFixed(1)}" cy="${c.Y(cov).toFixed(1)}" r="5.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.5"/>`;
      s += `<circle cx="${c.X(k).toFixed(1)}" cy="${c.Y(sel).toFixed(1)}" r="5" fill="${C.navy}" stroke="#fff" stroke-width="1.5"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Oracle pass@k (emerald) vs. imperfect verifier selection (navy)</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(cov, 3)}% success`, value: cov,
        tag: vPct === 100 ? "oracle verifier captures full pass@k" : `${fmtFix(sel, 1)}% delivered to user (${fmtFix(cov - sel, 1)} pt verifier gap)`,
        tagCls: cov - sel < 10 ? "ok" : "warn",
        insight: `With k=${k} independent tries at p=${pPct}%, oracle coverage hits ${fmt(cov, 2)}%. An imperfect ${vPct}% verifier leaves ${fmtFix(cov - sel, 1)} percentage points on the table.`,
        kv: [["Oracle pass@k", `${fmtFix(cov, 2)}%`], ["Selected accuracy", `${fmtFix(sel, 1)}%`], ["All attempts miss", `${fmtFix(100 - cov, 2)}%`], ["Next attempt gain", `+${fmtFix(((100 - cov) * pPct) / 100, 2)} pt`]],
      };
    },

    adapter(svg, [r]) {
      const full = 4096 * 4096, lora = 2 * 4096 * r, pct = (lora / full) * 100, kib = (lora * 2) / 1024, disk8bMb = 2.6 * r;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">Matrix geometry: frozen W₀ (4096×4096) vs. LoRA B·A (rank r=${r})</text>`;
      const sq = 108, sx = px + 6, sy = 34;
      s += `<rect x="${sx}" y="${sy}" width="${sq}" height="${sq}" rx="5" fill="${C.track}" stroke="${C.grid}"/>`;
      s += `<text x="${sx + sq / 2}" y="${sy + sq / 2 - 4}" text-anchor="middle" style="fill:${C.ink};stroke:none;font:700 12px JetBrains Mono,monospace">W₀ frozen</text>`;
      s += `<text x="${sx + sq / 2}" y="${sy + sq / 2 + 14}" text-anchor="middle" style="fill:${C.muted};stroke:none;font:600 10px JetBrains Mono,monospace">16.78M</text>`;
      const pxPlus = sx + sq + 20;
      s += `<text x="${pxPlus}" y="${sy + sq / 2 + 5}" text-anchor="middle" style="fill:${C.ink};stroke:none;font:700 18px JetBrains Mono,monospace">+</text>`;
      const rib = Math.max(6, Math.min(34, (r / 128) * 34)), bx = pxPlus + 20;
      s += `<rect x="${bx}" y="${sy}" width="${rib.toFixed(1)}" height="${sq}" rx="3" fill="${C.emerald}"/>`;
      s += `<text x="${(bx + rib / 2).toFixed(1)}" y="${sy + sq + 14}" text-anchor="middle" style="fill:${C.emerald};stroke:none;font:700 10px JetBrains Mono,monospace">B</text>`;
      const ax = bx + rib + 18;
      if (ax + sq <= W - 10) {
        s += `<rect x="${ax.toFixed(1)}" y="${(sy + (sq - rib) / 2).toFixed(1)}" width="${sq}" height="${rib.toFixed(1)}" rx="3" fill="${C.navy}"/>`;
        s += `<text x="${(ax + sq / 2).toFixed(1)}" y="${sy + sq + 14}" text-anchor="middle" style="fill:${C.navy};stroke:none;font:700 10px JetBrains Mono,monospace">A (${r}×4096)</text>`;
      }
      const y2 = 182, qloraGb = 4.5 + (disk8bMb * 8) / 1000;
      s += `<text x="${px}" y="${y2}" style="fill:${C.muted};stroke:none;font:600 10px JetBrains Mono,monospace">8B MODEL TRAINING VRAM: ADAMW (128 GB) VS. QLORA (4-BIT BASE + RANK ${r})</text>`;
      s += `<rect x="${px}" y="${y2 + 12}" width="${bw.toFixed(1)}" height="18" rx="4" fill="${C.track}"/>`;
      s += `<text x="${W - px - 6}" y="${y2 + 25}" text-anchor="end" style="fill:${C.muted};stroke:none;font:600 10px JetBrains Mono,monospace">Full AdamW: 128 GB</text>`;
      s += `<rect x="${px}" y="${y2 + 38}" width="${Math.max(16, (qloraGb / 128) * bw).toFixed(1)}" height="18" rx="4" fill="${C.emerald}"/>`;
      s += `<text x="${(px + Math.max(16, (qloraGb / 128) * bw) + 8).toFixed(1)}" y="${y2 + 51}" style="fill:${C.emerald};stroke:none;font:700 10.5px JetBrains Mono,monospace">QLoRA: ~${fmtFix(qloraGb, 1)} GB (~${fmt(disk8bMb, 0)} MB disk)</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(lora, 0)} weights`, value: lora,
        tag: `${fmt(pct, 3)}% of full 4,096² projection (${fmt(kib, 0)} KiB BF16)`, tagCls: "ok",
        insight: `A rank-${r} adapter trains ${fmt(lora, 0)} weights (${fmt(kib, 0)} KiB) on one projection; across an 8B model, the personal checkpoint fits in ~${fmt(disk8bMb, 0)} MB.`,
        kv: [["Trainable weights", fmt(lora, 0)], ["Share of W₀", `${fmt(pct, 3)}%`], ["1-layer BF16 size", `${fmt(kib, 0)} KiB`], ["Est. 8B adapter", `~${fmt(disk8bMb, 0)} MB`]],
      };
    },

    personal(svg, [nEx, niche]) {
      const persona = () => 52 + 2.5 * (1 - niche / 12);
      const icl = (x) => 56 + 13 * (1 - Math.exp(-x / 18)) - 0.5 * Math.max(0, niche - 6);
      const dirichlet = (x) => 54 + (16 + niche * 0.7) * (1 - Math.exp(-x / 65));
      const dpo = (x) => 51 + (22 + niche * 1.4) * (1 - Math.exp(-x / 135));
      const vP = persona(nEx), vI = icl(nEx), vR = dirichlet(nEx), vD = dpo(nEx);
      const best = Math.max(vI, vR, vD);
      const winner = best === vD ? "QLoRA + DPO / GAP-DPO" : best === vR ? "Dirichlet reward routing" : "Winning-Only ICL";
      const c = chart(svg, { x0: 10, x1: 500, y0: 48, y1: 92, xt: [10, 100, 200, 350, 500], xl: (v) => v + " ex", yt: [50, 60, 70, 80, 90], yl: (v) => v + "%", ml: 42, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      [[persona, C.ochre, "4 3", 1.8], [icl, C.violet, "", 2.2], [dirichlet, C.navy, "", 2.4], [dpo, C.emerald, "", 2.8]].forEach(([fn, col, dash, w]) => {
        const pts = [];
        for (let x = 10; x <= 500; x += 10) pts.push([x, fn(x)]);
        s += `<path d="${pth(pts, c.X, c.Y)}" fill="none" stroke="${col}" stroke-width="${w}" ${dash ? `stroke-dasharray="${dash}"` : ""}/>`;
      });
      const cx = c.X(nEx);
      s += `<line x1="${cx.toFixed(1)}" x2="${cx.toFixed(1)}" y1="${c.m.t}" y2="${c.Y(48)}" stroke="${C.muted}" stroke-dasharray="2 3"/>`;
      [[vI, C.violet], [vR, C.navy], [vD, C.emerald]].forEach(([val, col]) => { s += `<circle cx="${cx.toFixed(1)}" cy="${c.Y(val).toFixed(1)}" r="5" fill="${col}" stroke="#fff" stroke-width="1.4"/>`; });
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Illustrative personal win-rate (%) vs. number of user choices</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(best, 1)}% win-rate`, value: best,
        tag: `best strategy here: ${winner}`, tagCls: "ok",
        insight: `With ${nEx} personal choices and taste distinctiveness ${niche}/10, ${winner} leads (+${fmtFix(best - vP, 1)} pts over generic persona prompting).`,
        kv: [["Winning-Only ICL", `${fmtFix(vI, 1)}%`], ["Dirichlet routing", `${fmtFix(vR, 1)}%`], ["QLoRA + DPO", `${fmtFix(vD, 1)}%`], ["Persona baseline", `${fmtFix(vP, 1)}%`]],
      };
    },

    testtime(svg, [R, K]) {
      const B = 32, Lp = 1000, Tout = 200 + R;
      const calcCost = (mod, rVal, kVal) => {
        const to = 200 + rVal, Wg = mod === 8 ? 16 : 140, kvB = mod === 8 ? 131072 : 327680, bw = mod === 8 ? 3350 : 13400, rate = mod === 8 ? 2.5 : 10.0;
        const hbmGb = kVal * to * (Wg / B + ((Lp + 0.5 * to) * kvB) / 1e9);
        const latS = (to * (Wg + (B * (Lp + 0.5 * to) * kvB) / 1e9)) / bw;
        const cents = (hbmGb / bw / 3600) * rate * 100;
        const kvShare = ((((Lp + 0.5 * to) * kvB) / 1e9) / (Wg / B + ((Lp + 0.5 * to) * kvB) / 1e9)) * 100;
        const vramGb = Wg + (B * (Lp + to) * kvB) / 1e9;
        return { cents, latS, hbmGb, kvShare, vramGb };
      };
      const base70 = calcCost(70, 0, 1);
      const cur8 = calcCost(8, R, K);
      const ratio = cur8.cents / base70.cents;

      const c = chart(svg, { x0: 0, x1: 16, y0: -2.8, y1: 0.2, xt: [0, 4, 8, 12, 16], xl: (v) => v + "k", yt: [-2, -1, 0], yl: (v) => (v === -2 ? "0.01¢" : v === -1 ? "0.1¢" : "1¢"), ml: 48, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      const y70 = c.Y(Math.log10(base70.cents));
      s += `<line x1="${c.m.l}" x2="${c.W - c.m.r}" y1="${y70.toFixed(1)}" y2="${y70.toFixed(1)}" stroke="${C.navy}" stroke-width="2" stroke-dasharray="5 3"/>`;
      s += `<text x="${(c.W - c.m.r - 4).toFixed(1)}" y="${(y70 - 5).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.navy};font-size:10px">70B single-shot (${base70.cents.toFixed(4)}¢)</text>`;
      const pts8 = [];
      for (let rk = 0; rk <= 16; rk += 0.4) pts8.push([rk, Math.max(-2.78, Math.min(0.18, Math.log10(calcCost(8, rk * 1000, K).cents)))]);
      s += `<path d="${pth(pts8, c.X, c.Y)}" fill="none" stroke="${C.ochre}" stroke-width="2.8"/>`;
      const ux = c.X(R / 1000), uy = c.Y(Math.max(-2.78, Math.min(0.18, Math.log10(cur8.cents))));
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="6" fill="${cur8.vramGb > 80 ? C.crimson : C.ochre}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: serving cost / query (¢, log) vs. X: reasoning chain R (K=${K})</text>`;
      svg.innerHTML = s;

      return {
        readout: `${cur8.cents.toFixed(4)}¢ / q`, value: cur8.cents,
        tag: cur8.vramGb > 80 ? `8B replica OOM (${fmtFix(cur8.vramGb, 1)} > 80 GB)! ${fmtFix(ratio, 1)}× 70B cost` : `${fmtFix(ratio, 2)}× 70B single-shot cost (${fmtFix(cur8.latS, 1)} s)`,
        tagCls: cur8.cents <= base70.cents && cur8.vramGb <= 80 ? "ok" : "warn",
        insight: `8B thinking ${fmt(R, 0)} tokens × ${K} rollouts moves ${(cur8.hbmGb / 1000).toFixed(2)} TB of HBM traffic (${fmtFix(cur8.kvShare, 1)}% KV cache) vs. ${base70.cents.toFixed(4)}¢ for instant 70B.`,
        kv: [["8B thinker cost", `${cur8.cents.toFixed(4)}¢`], ["70B instant cost", `${base70.cents.toFixed(4)}¢`], ["Replica VRAM (B=32)", `${fmtFix(cur8.vramGb, 1)} GB`], ["Latency / query", `${fmtFix(cur8.latS, 1)} s`]],
      };
    },

    /* ---------- GUIDE 6: HOW TO PRETRAIN YOUR DRAGON (5 LABS) ---------- */
    dragon_corpus(svg, [nM, uPapers, uBase]) {
      const targetM = 20 * nM, uTot = uPapers + uBase, passes = targetM / uTot, RD = 15.0;
      const dEff = passes <= 1.0 ? targetM : uTot * (1.0 + RD * (1.0 - Math.exp(-(passes - 1.0) / RD)));
      const fillPct = (100 * Math.min(dEff, targetM)) / targetM;
      const coolEp = uBase > 0 ? (0.1 * 0.1 * targetM) / uPapers : passes;

      const c = chart(svg, { x0: 0, x1: 2500, y0: 0, y1: 2500, xt: [0, 500, 1000, 1500, 2000, 2500], xl: (v) => (v === 0 ? "0" : v >= 1000 ? (v / 1000).toFixed(1) + "B" : v + "M"), yt: [0, 500, 1000, 1500, 2000, 2500], yl: (v) => (v === 0 ? "0" : v >= 1000 ? (v / 1000).toFixed(1) + "B" : v + "M"), ml: 44, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      s += `<line x1="${c.X(0)}" y1="${c.Y(0)}" x2="${c.X(2500)}" y2="${c.Y(2500)}" stroke="${C.emerald}" stroke-width="1.6" stroke-dasharray="4 3"/>`;
      const pts = [];
      for (let d = 0; d <= 2500; d += 50) {
        const pp = d / uTot;
        const de = pp <= 1 ? d : uTot * (1 + RD * (1 - Math.exp(-(pp - 1) / RD)));
        pts.push([d, Math.min(2500, de)]);
      }
      s += `<path d="${pth(pts, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.6"/>`;
      s += `<circle cx="${c.X(Math.min(2500, targetM)).toFixed(1)}" cy="${c.Y(Math.min(2500, dEff)).toFixed(1)}" r="6" fill="${passes <= 4 ? C.emerald : C.crimson}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: Muennighoff effective tokens vs. X: Chinchilla target (20×N)</text>`;
      svg.innerHTML = s;

      return {
        readout: `${passes >= 100 ? fmt(passes, 0) : fmtFix(passes, 2)} passes`, value: passes,
        tag: passes <= 4 ? `clean Stage-1 base (${fmtFix(coolEp, 1)} paper epochs in Stage-2 WSD)` : `severe repetition (${fmtFix(fillPct, 1)}% effective Chinchilla fill)`,
        tagCls: passes <= 4 ? "ok" : "warn",
        insight: `A ${nM}M Dragon wants ${fmt(targetM, 0)}M Chinchilla tokens against ${fmtFix(uTot, 2)}M unique tokens (${fmtFix(fillPct, 1)}% effective saturation).`,
        kv: [["Chinchilla target", `${fmt(targetM, 0)}M tok`], ["Unique pool", `${fmtFix(uTot, 2)}M tok`], ["Effective tokens", `${fmtFix(dEff, 1)}M tok`], ["Stage-2 paper ep", `${fmtFix(coolEp, 1)}×`]],
      };
    },

    dragon_vocab(svg, [V, d], toggles) {
      const tied = toggles.tied !== false;
      const backbone = 122 * d * d + 25 * d;
      const emb = (tied ? 1 : 2) * V * d;
      const total = backbone + emb;
      const embShare = (100 * emb) / total;
      const bpi = V <= 65536 ? 2 : 4;
      const shardGb = (bpi * 1.69e9) / 1e9;
      const logitsGb = (8 * 1024 * V * 8) / 1e9;
      const estBpt = 2.0 + 0.4 * Math.log2(V / 1024);

      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">Dragon parameter split @ V=${fmt(V, 0)}, d=${d} (${tied ? "tied" : "untied"}): ${(total / 1e6).toFixed(1)}M total</text>`;
      const wE = (embShare / 100) * bw;
      s += `<rect x="${px}" y="28" width="${Math.max(4, wE).toFixed(1)}" height="36" rx="5" fill="${C.violet}"/>`;
      s += `<rect x="${(px + wE + 2).toFixed(1)}" y="28" width="${Math.max(4, bw - wE - 2).toFixed(1)}" height="36" rx="5" fill="${C.navy}"/>`;
      if (wE > 55) s += `<text x="${(px + wE / 2).toFixed(1)}" y="50" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10.5px JetBrains Mono,monospace">Emb ${fmtFix(embShare, 1)}%</text>`;
      if (bw - wE > 70) s += `<text x="${(px + wE + (bw - wE) / 2).toFixed(1)}" y="50" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10.5px JetBrains Mono,monospace">Layers ${(backbone / 1e6).toFixed(1)}M</text>`;

      // Bar 2: Unchunked logits @ B=8, S=1024 vs 8 GB wall
      const y2 = 112, maxL = Math.max(9.0, logitsGb * 1.1);
      s += `<text x="${px}" y="${y2 - 8}" class="k" style="font-size:11px">Unchunked logit + grad peak (B=8, S=1,024) vs. 8.0 GB GPU</text>`;
      s += `<text x="${W - px}" y="${y2 - 8}" text-anchor="end" style="fill:${logitsGb > 4 ? C.crimson : C.emerald};stroke:none;font:700 11px JetBrains Mono,monospace">${fmtFix(logitsGb, 2)} GB</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="28" rx="5" fill="${C.track}"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.min(bw, (logitsGb / maxL) * bw).toFixed(1)}" height="28" rx="5" fill="${logitsGb > 4 ? C.crimson : C.ochre}"/>`;
      const x8 = px + (8.0 / maxL) * bw;
      s += `<line x1="${x8.toFixed(1)}" x2="${x8.toFixed(1)}" y1="${y2 - 5}" y2="${y2 + 38}" stroke="${C.crimson}" stroke-width="2" stroke-dasharray="4 3"/>`;

      // Bottom card
      s += `<rect x="${px}" y="176" width="${bw.toFixed(1)}" height="64" rx="8" fill="#F5F6F0" stroke="${C.grid}"/>`;
      s += `<text x="${px + 12}" y="200" style="fill:${bpi === 2 ? C.emerald : C.crimson};stroke:none;font:700 12.5px JetBrains Mono,monospace">${bpi === 2 ? "uint16 shard (2 B/tok)" : "uint32 shard (4 B/tok — past 65,536 cliff!)"} · 1.69B tok = ${fmtFix(shardGb, 2)} GB</text>`;
      s += `<text x="${px + 12}" y="222" style="fill:${C.muted};stroke:none;font:500 11px Inter,sans-serif">Modeled ML-prose density ~${fmtFix(estBpt, 2)} bytes/token (${fmt(emb / 1e6, 2)}M embedding weights)</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(embShare, 2)}% emb`, value: embShare,
        tag: bpi === 2 && embShare <= 22 ? `lean uint16 sweet spot (${(total / 1e6).toFixed(1)}M total)` : `${bpi === 4 ? "uint32 penalty + " : ""}${fmtFix(embShare, 1)}% eaten by vocab`,
        tagCls: bpi === 2 && embShare <= 22 ? "ok" : "warn",
        insight: `At V=${fmt(V, 0)} and d=${d} (${tied ? "tied" : "untied"}), embeddings take ${(emb / 1e6).toFixed(2)}M of ${(total / 1e6).toFixed(2)}M total weights and ${fmtFix(logitsGb, 2)} GB of unchunked logits.`,
        kv: [["Embedding share", `${fmtFix(embShare, 2)}%`], ["Total params", `${(total / 1e6).toFixed(2)}M`], ["Shard dtype", bpi === 2 ? "uint16" : "uint32"], ["Unchunked logits", `${fmtFix(logitsGb, 2)} GB`]],
      };
    },

    dragon_vram(svg, [B, S, vK], toggles) {
      const muon = toggles.muon !== false, ckpt = toggles.ckpt !== false, chunkCe = toggles.chunk_ce !== false;
      const V = vK * 1024, L = 12, d = 768, muonN = 71958528, normsN = 20736, embN = V * d, adamN = embN + normsN;
      const staticGb = muon ? (muonN * 12 + adamN * 16) / 1e9 : ((muonN + adamN) * 16) / 1e9;
      const actGb = ckpt ? (L * B * S * d * 2 + 34 * B * S * d) / 1e9 : (L * 34 * B * S * d) / 1e9;
      const logitRows = chunkCe ? Math.min(B * S, 512) : B * S;
      const logitsGb = (logitRows * V * 8) / 1e9;
      const ovhGb = 0.65;
      const peakGb = staticGb + actGb + logitsGb + ovhGb;
      const oom = peakGb > 8.0;

      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, cap = Math.max(9.0, peakGb * 1.08);
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">8.0 GB VRAM Ledger (Dragon 85M, B=${B}, S=${S}, V=${vK}K)</text>`;
      const y1 = 30, bh = 38;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="${C.track}"/>`;
      let xOff = px;
      [[staticGb, C.navy, "Static"], [actGb, C.emerald, "Act"], [logitsGb, C.violet, "Logits"], [ovhGb, C.ochre, "CUDA"]].forEach(([val, col, lbl]) => {
        const sw = Math.max(3, (val / cap) * bw);
        s += `<rect x="${xOff.toFixed(1)}" y="${y1}" width="${Math.max(2, sw - 1.5).toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (sw > 44) s += `<text x="${(xOff + sw / 2).toFixed(1)}" y="${y1 + 23}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        xOff += sw;
      });
      const xWall = px + (8.0 / cap) * bw;
      s += `<line x1="${xWall.toFixed(1)}" x2="${xWall.toFixed(1)}" y1="${y1 - 6}" y2="${y1 + bh + 18}" stroke="${C.crimson}" stroke-width="2.2" stroke-dasharray="4 3"/>`;
      s += `<text x="${(xWall - 4).toFixed(1)}" y="${y1 + bh + 16}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:10px">8.0 GB OOM WALL</text>`;

      [["1. Static state (" + (muon ? "Hybrid Muon" : "AdamW") + ")", staticGb, C.navy], ["2. Activations (" + (ckpt ? "Selective ckpt" : "Uncheckpointed") + ")", actGb, C.emerald], ["3. Logits + CE (" + (chunkCe ? "Chunked 512" : "Unchunked [B,S,V]") + ")", logitsGb, C.violet], ["4. CUDA + allocator overhead", ovhGb, C.ochre]].forEach(([lbl, val, col], i) => {
        const yy = 114 + i * 38;
        s += `<text x="${px}" y="${yy}" style="fill:${C.ink};stroke:none;font:500 11px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${yy}" text-anchor="end" style="fill:${col};stroke:none;font:700 11px JetBrains Mono,monospace">${fmtFix(val, 2)} GB</text>`;
        s += `<rect x="${px}" y="${yy + 6}" width="${bw.toFixed(1)}" height="12" rx="3" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${yy + 6}" width="${Math.min(bw, (val / Math.max(8, peakGb)) * bw).toFixed(1)}" height="12" rx="3" fill="${col}"/>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(peakGb, 2)} GB`, value: peakGb,
        tag: oom ? `OOM! exceeds 8.0 GB by +${fmtFix(peakGb - 8.0, 2)} GB` : `fits cleanly (+${fmtFix(8.0 - peakGb, 2)} GB headroom)`,
        tagCls: oom ? "warn" : "ok",
        insight: `Toggle Hybrid Muon, Selective Checkpointing, or Chunked CE off to see which component blows past 8.0 GB first.`,
        kv: [["Static state", `${fmtFix(staticGb, 2)} GB`], ["Activations", `${fmtFix(actGb, 2)} GB`], ["Logits + CE", `${fmtFix(logitsGb, 2)} GB`], ["8 GB headroom", `${oom ? "−" : "+"}${fmtFix(Math.abs(8.0 - peakGb), 2)} GB`]],
      };
    },

    dragon_loop(svg, [B, accum, tfS]) {
      const S = 1024, dChin = 1691243520, effFlopsTok = 0.6205e9 * 1.15;
      const tokPerStep = B * accum * S;
      const totalSteps = Math.ceil(dChin / tokPerStep);
      const tokPerSec = (tfS * 1e12) / effFlopsTok;
      const stepSec = tokPerStep / tokPerSec;
      const chinHrs = dChin / tokPerSec / 3600;
      const actMb = (12 * B * S * 768 * 2 + 34 * B * S * 768) / 1e6;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2;
      let s = "";

      // Panel A (top): Gradient accumulation visual (accum micro-trips -> 1 optimizer step)
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Gradient accumulation: ${accum} micro-trips × ${fmt(B * S, 0)} tok = ${fmt(tokPerStep, 0)} tok/step (same ${fmt(actMb, 0)} MB slab!)</text>`;
      const nBoxes = Math.min(16, accum), boxGap = 3, boxW = (bw - 88 - boxGap * (nBoxes - 1)) / nBoxes;
      for (let i = 0; i < nBoxes; i++) {
        const bx = px + i * (boxW + boxGap);
        s += `<rect x="${bx.toFixed(1)}" y="26" width="${Math.max(4, boxW).toFixed(1)}" height="28" rx="3" fill="${C.emerald}" opacity="${0.45 + 0.55 * ((i + 1) / nBoxes)}"/>`;
      }
      const xStep = px + bw - 76;
      s += `<rect x="${xStep.toFixed(1)}" y="24" width="76" height="32" rx="5" fill="${C.navy}"/>`;
      s += `<text x="${(xStep + 38).toFixed(1)}" y="44" text-anchor="middle" style="fill:#fff;stroke:none;font:700 9.5px JetBrains Mono,monospace">1 STEP</text>`;
      s += `<text x="${px}" y="70" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">Summing gradients in place averages all ${accum} micro-batches mathematically identically to a ${accum}-GPU cluster.</text>`;

      // Panel B (bottom): Two-stage WSD curve
      const ml = 42, mr = 16, mt = 104, mb = 26;
      const X = (v) => ml + (v / 100) * (W - ml - mr), Y = (v) => H - mb - (v / 1.15) * (H - mt - mb);
      s += `<text x="${ml}" y="94" class="k" style="font-size:10.5px">2. Dragon 85M WSD schedule · ${fmtFix(stepSec, 2)} s/step · ${fmtFix(chinHrs, 1)}h Chinchilla</text>`;
      [0, 0.5, 1.0].forEach((yv) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/><text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${Math.round(yv * 100)}%</text>`; });
      [0, 25, 50, 75, 90, 100].forEach((xv) => s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 15}" text-anchor="middle">${xv}%</text>`);
      s += `<rect x="${X(3).toFixed(1)}" y="${mt}" width="${(X(90) - X(3)).toFixed(1)}" height="${H - mb - mt}" fill="${C.emerald}" opacity=".09"/>`;
      s += `<rect x="${X(90).toFixed(1)}" y="${mt}" width="${(X(100) - X(90)).toFixed(1)}" height="${H - mb - mt}" fill="${C.ochre}" opacity=".16"/>`;
      const pts = [];
      for (let p = 0; p <= 100; p += 1) {
        const lr = p < 3 ? p / 3 : p <= 90 ? 1.0 : Math.max(0.05, 1.0 - 0.95 * Math.sqrt((p - 90) / 10));
        pts.push([p, lr]);
      }
      s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.navy}" stroke-width="2.8"/>`;
      s += `<text x="${X(46).toFixed(1)}" y="${Y(0.55).toFixed(1)}" text-anchor="middle" class="k" style="fill:${C.emerald};font-size:10px">Stage 1: Open base plateau (90%)</text>`;
      s += `<text x="${(X(95)).toFixed(1)}" y="${Y(0.22).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.ochre};font-size:9.5px">Stage 2: anneal</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(tokPerStep, 0)} tok/step`, value: tokPerStep,
        tag: `${fmtFix(chinHrs, 1)}h Chinchilla @ ${tfS} TF/s (act ${fmt(actMb, 0)} MB)`,
        tagCls: tokPerStep >= 65536 ? "ok" : "warn",
        insight: `Micro-batch ${B} × ${accum} accum steps × 1,024 = ${fmt(tokPerStep, 0)} global tokens/step (${fmt(totalSteps, 0)} total steps; Stage-2 paper cooldown takes ${fmtFix(0.1 * chinHrs, 1)}h).`,
        kv: [["Global batch", `${fmt(tokPerStep, 0)} tok`], ["Total steps", fmt(totalSteps, 0)], ["Throughput", `${fmtFix(tokPerSec / 1000, 1)}k tok/s`], ["Micro-batch act", `${fmt(actMb, 0)} MB`]],
      };
    },

    dragon_eval(svg, [ce, bpt, ep]) {
      const bpb = ce / Math.LN2 / bpt;
      const ppl = Math.exp(ce);
      const tr = (e) => 0.22 + 1.25 * Math.pow(e, -0.48);
      const valWsd = (e) => 0.88 + 0.65 * Math.pow(e, -0.55) + 0.0025 * Math.max(0, e - 8);
      const valOver = (e) => 1.08 + 0.55 * Math.pow(e, -0.45) + 0.018 * Math.pow(Math.max(0, e - 5), 1.15);
      const W = svg.clientWidth || 460, H = svg.clientHeight || 348, px = 12, bw = W - px * 2, narrow = W < 380;
      let s = "";

      // Panel A (top): Unit conversion pipeline nats -> bits/tok -> bits/byte
      s += `<text x="${px}" y="15" class="k" style="font-size:10.5px">1. Exact unit conversion: why Bits Per Byte beats raw cross-entropy across tokenizers</text>`;
      const gap = 6, cw = (bw - gap * 2) / 3;
      [
        ["Raw loss (nats)", `${fmtFix(ce, 2)} nats/tok`, "base-e surprise", C.navy],
        ["÷ ln(2) = 0.6931", `${fmtFix(ce / Math.LN2, 2)} bits/tok`, "base-2 yes/no bits", C.violet],
        [`÷ ${fmtFix(bpt, 2)} B/tok`, `${fmtFix(bpb, 3)} BPB`, "tokenizer-invariant!", C.emerald],
      ].forEach(([t1, val, sub, col], i) => {
        const cx = px + i * (cw + gap);
        s += `<rect x="${cx.toFixed(1)}" y="24" width="${cw.toFixed(1)}" height="54" rx="6" fill="#F5F6F0" stroke="${col}" stroke-width="1.3"/>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="39" style="fill:${col};stroke:none;font:700 ${narrow ? 8.5 : 9.5}px JetBrains Mono,monospace">${t1}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="56" style="fill:${C.ink};stroke:none;font:700 ${narrow ? 10 : 11.5}px JetBrains Mono,monospace">${val}</text>`;
        s += `<text x="${(cx + 7).toFixed(1)}" y="71" style="fill:${C.muted};stroke:none;font:500 9px Inter,sans-serif">${sub}</text>`;
      });

      // Panel B (bottom): Generalization gap curves
      const ml = 40, mr = 16, mt = 108, mb = 26;
      const X = (v) => ml + ((v - 1) / 39) * (W - ml - mr), Y = (v) => H - mb - ((v - 0.2) / 2.0) * (H - mt - mb);
      s += `<text x="${ml}" y="98" class="k" style="font-size:10.5px">2. Illustrative train vs. held-out BPB (WSD stays flat; papers-only memorizes &amp; bends up)</text>`;
      [0.5, 1.0, 1.5, 2.0].forEach((yv) => { s += `<line class="g" x1="${ml}" x2="${W - mr}" y1="${Y(yv).toFixed(1)}" y2="${Y(yv).toFixed(1)}"/><text x="${ml - 6}" y="${(Y(yv) + 3.5).toFixed(1)}" text-anchor="end">${yv.toFixed(1)}</text>`; });
      [1, 4, 10, 20, 30, 40].forEach((xv) => s += `<text x="${X(xv).toFixed(1)}" y="${H - mb + 15}" text-anchor="middle">${xv}ep</text>`);
      const pT = [], pW = [], pO = [];
      for (let e = 1; e <= 40; e += 1) { pT.push([e, tr(e)]); pW.push([e, valWsd(e)]); pO.push([e, Math.min(2.15, valOver(e))]); }
      s += `<path d="${pth(pT, X, Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.2"/>`;
      s += `<path d="${pth(pW, X, Y)}" fill="none" stroke="${C.navy}" stroke-width="2.6"/>`;
      s += `<path d="${pth(pO, X, Y)}" fill="none" stroke="${C.crimson}" stroke-width="2.2" stroke-dasharray="5 3"/>`;
      s += `<line x1="${X(ep).toFixed(1)}" x2="${X(ep).toFixed(1)}" y1="${mt}" y2="${Y(0.2)}" stroke="${C.muted}" stroke-dasharray="2 3"/>`;
      s += `<circle cx="${X(ep).toFixed(1)}" cy="${Y(Math.max(0.25, Math.min(2.15, bpb))).toFixed(1)}" r="6" fill="${C.ochre}" stroke="#fff" stroke-width="1.6"/>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(bpb, 3)} BPB`, value: bpb,
        tag: bpb < 1.0 ? `strong compression (ppl ${fmtFix(ppl, 1)})` : `higher bits/byte despite ${fmtFix(ce, 2)} nats CE`,
        tagCls: bpb < 1.0 && ep <= 8 ? "ok" : "warn",
        insight: `Raw CE of ${fmtFix(ce, 2)} nats at ${fmtFix(bpt, 2)} B/tok equals ${fmtFix(bpb, 3)} bits/byte (${fmtFix(ce / Math.LN2, 2)} bits/tok). Always compare tokenizers in BPB, never raw nats.`,
        kv: [["Held-out BPB", `${fmtFix(bpb, 3)} b/B`], ["Bits / token", `${fmtFix(ce / Math.LN2, 2)} b/t`], ["Perplexity", fmtFix(ppl, 2)], ["Paper epochs", `${ep} ep`]],
      };
    },
  };

  for (const lab of document.querySelectorAll(".tool.lab")) {
    const fn = LABS[lab.id];
    if (!fn) continue;
    const fields = [...lab.querySelectorAll('input[type="range"]')];
    const toggleBtns = [...lab.querySelectorAll("[data-toggle]")];
    const svg = lab.querySelector(".lab-svg");
    const readout = lab.querySelector(".readout");
    const tag = lab.querySelector(".tag");
    const insight = lab.querySelector(".insight");
    const kvEl = lab.querySelector(".kv");
    const presets = [...lab.querySelectorAll("[data-preset]")];

    const getToggles = () => {
      const obj = {};
      toggleBtns.forEach((b) => { obj[b.dataset.toggle] = b.getAttribute("aria-pressed") === "true"; });
      return obj;
    };

    const update = () => {
      fields.forEach((f) => {
        const out = f.parentElement.querySelector("output");
        if (out) {
          const dec = f.step && f.step.includes(".") ? (f.step.split(".")[1].length > 1 ? 2 : 1) : 0;
          out.textContent = fmt(f.valueAsNumber, dec) + (f.dataset.unit || "");
        }
      });
      const res = fn(svg, fields.map((f) => f.valueAsNumber), getToggles());
      readout.textContent = res.readout;
      readout.dataset.value = res.value;
      if (tag) {
        tag.textContent = res.tag;
        tag.className = "tag " + (res.tagCls || "");
      }
      if (insight) insight.textContent = res.insight;
      if (kvEl && res.kv) kvEl.innerHTML = kvHtml(res.kv);
    };

    fields.forEach((f) => f.addEventListener("input", () => {
      presets.forEach((b) => b.setAttribute("aria-pressed", "false"));
      update();
    }));

    toggleBtns.forEach((b) => {
      b.onclick = () => {
        b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true");
        update();
      };
    });

    presets.forEach((btn) => {
      btn.onclick = () => {
        const vals = btn.dataset.preset.split(",");
        fields.forEach((f, i) => { if (vals[i] !== undefined) f.value = vals[i]; });
        presets.forEach((b) => b.setAttribute("aria-pressed", b === btn ? "true" : "false"));
        update();
      };
    });

    const reset = lab.querySelector(".reset");
    if (reset) {
      reset.onclick = () => {
        fields.forEach((f) => { f.value = f.defaultValue; });
        toggleBtns.forEach((b) => { b.setAttribute("aria-pressed", b.dataset.default || "true"); });
        presets.forEach((b) => b.setAttribute("aria-pressed", "false"));
        update();
      };
    }

    if (svg && "ResizeObserver" in window) new ResizeObserver(update).observe(svg);
    update();
  }

  /* =====================================================================
     4. PRACTICE QUESTIONS
     ===================================================================== */
  for (const quiz of document.querySelectorAll(".question")) {
    const choices = [...quiz.querySelectorAll("button")];
    choices.forEach((choice, i) => {
      choice.onclick = () => {
        const correct = Number(quiz.dataset.answer);
        choices.forEach((c, k) => {
          c.setAttribute("aria-pressed", i === k ? "true" : "false");
          c.classList.toggle("correct", k === correct);
        });
        quiz.querySelector(".answer").textContent =
          (correct === i ? "Correct. " : "The answer is " + choices[correct].textContent + ". ") +
          quiz.dataset.why;
      };
    });
  }

  /* =====================================================================
     5. STICKY TOC SCROLL SPY
     ===================================================================== */
  const tocLinks = [...document.querySelectorAll("nav.toc a")];
  if (tocLinks.length && "IntersectionObserver" in window) {
    const map = new Map(
      tocLinks
        .map((a) => [document.getElementById(a.getAttribute("href").slice(1)), a])
        .filter(([el]) => el),
    );
    const obs = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            tocLinks.forEach((a) => a.classList.remove("on"));
            const link = map.get(e.target);
            if (link) link.classList.add("on");
          }
        }
      },
      { rootMargin: "-20% 0px -65% 0px", threshold: 0 },
    );
    map.forEach((_, sec) => obs.observe(sec));
  }
})();
