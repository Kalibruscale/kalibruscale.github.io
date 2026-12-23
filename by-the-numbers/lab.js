/* Open Pretraining · By the Numbers — Interactive SVG Lab Engine (v2)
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
      ["2.0 GB", "+10.0 GB free", "Inference keeps only BF16 weights (2 B/param). Plenty of headroom on a 12 GB GPU."],
      ["16.0 GB", "−4.0 GB (OOM!)", "AdamW adds gradients + FP32 master + m + v (16 B/param). You OOM before a single activation."],
      ["13.2 GB", "−1.2 GB (OOM!)", "Moving 70% of weights to Muon drops 2.8 GB of second moments—still tight without sharding."],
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
      s += `<text x="${px}" y="18" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${r.nm.toUpperCase()} &middot; ${g.nm.toUpperCase()}</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" style="fill:#53c99b;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${(cur.flops / 1e21).toFixed(cur.flops < 1e21 ? 3 : 1)} ZFLOPs</text>`;

      const y1 = 48, bh = 34, fwdW = bw / 3;
      s += `<text x="${px}" y="${y1 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">1. Compute split (C ≈ 6 N_active D)</text>`;
      s += `<text x="${W - px}" y="${y1 - 8}" text-anchor="end" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 10.5 : 11.5}px JetBrains Mono,monospace">33% fwd / 67% bwd</text>`;
      s += `<rect x="${px}" y="${y1}" width="${fwdW.toFixed(1)}" height="${bh}" rx="6" fill="#7baaf0"/>`;
      s += `<rect x="${(px + fwdW + 3).toFixed(1)}" y="${y1}" width="${(bw - fwdW - 3).toFixed(1)}" height="${bh}" rx="6" fill="#53c99b"/>`;
      s += `<text x="${(px + fwdW / 2).toFixed(1)}" y="${y1 + 21}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 11px JetBrains Mono,monospace">2ND FWD</text>`;
      s += `<text x="${(px + fwdW + (bw - fwdW) / 2).toFixed(1)}" y="${y1 + 21}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 11px JetBrains Mono,monospace">4ND BACKWARD</text>`;

      const y2 = 122, mfuW = (state.slider / 100) * bw;
      s += `<text x="${px}" y="${y2 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">2. Sustained MFU (${fmt(g.tf * mfu, 0)} of ${fmt(g.tf, 0)} TF peak)</text>`;
      s += `<text x="${W - px}" y="${y2 - 8}" text-anchor="end" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 10.5 : 11.5}px JetBrains Mono,monospace">${state.slider}% MFU</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#172438" stroke="#2c4466"/>`;
      s += `<rect x="${px}" y="${y2}" width="${mfuW.toFixed(1)}" height="${bh}" rx="6" fill="#f39c4b"/>`;
      s += `<text x="${(px + mfuW / 2).toFixed(1)}" y="${y2 + 21}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 11px JetBrains Mono,monospace">${state.slider}% USEFUL</text>`;
      if (bw - mfuW > 80) s += `<text x="${(px + mfuW + (bw - mfuW) / 2).toFixed(1)}" y="${y2 + 21}" text-anchor="middle" style="fill:#9eb0cc;stroke:none;font:600 10.5px JetBrains Mono,monospace">${100 - state.slider}% COMM / STALLS</text>`;

      const y3 = 198, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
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
      const OPTS = {
        adamw: { nm: "AdamW", wg: 4, mast: 4, m1: 4, m2: 4, note: "2B BF16 w + 2B grad + 4B FP32 master + 4B m + 4B v." },
        muon: { nm: "Muon Hybrid", wg: 4, mast: 4, m1: 4, m2: 0.4, note: "90% 2D hidden matrices drop v; 10% emb/norms keep AdamW." },
        lion: { nm: "Lion", wg: 4, mast: 4, m1: 4, m2: 0, note: "Sign-based single momentum buffer (12 B/param)." },
        soap: { nm: "SOAP", wg: 4, mast: 4, m1: 4, m2: 5, note: "Adam moments (16 B/p) plus shape-dependent Kronecker preconditioners & eigenbases (L, Q_L, R, Q_R); bar shows an illustrative ~17 B/p large-layer/blocked figure (unblocked two-sided layers can exceed 20 B/p)." },
        fp8: { nm: "FP8 Moments", wg: 4, mast: 4, m1: 1, m2: 1, note: "Quantizes m and v to 8-bit (~10 B/param total static state)." },
      };
      const opt = OPTS[state.opt], N = Number(state.size), gpus = state.slider;
      const bpp = opt.wg + opt.mast + opt.m1 + opt.m2, totGb = N * bpp, perGpu = totGb / gpus, min80 = Math.ceil(totGb / 64);

      el.querySelector(".hero-big").textContent = `${fmtFix(totGb, 1)} GB`;
      el.querySelector(".hero-lab-caption").textContent = `${fmtFix(bpp, 1)} bytes/param static state · ${fmtFix(perGpu, 1)} GB/GPU across ${gpus} FSDP ranks`;
      el.querySelector(".hero-sub").textContent = `${opt.nm} on a ${N}B model needs ${fmtFix(totGb, 1)} GB before activations (at least ${min80}× 80 GB GPU${min80 === 1 ? "" : "s"} leaving 20% headroom). ${opt.note}`;

      const svg = el.querySelector(".hero-svg");
      const W = svg.clientWidth || 520, narrow = W < 440, px = narrow ? 10 : 16, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${opt.nm.toUpperCase()} &middot; ${N}B MODEL &middot; ${gpus}× FSDP</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" style="fill:${perGpu > 64 ? "#e06678" : "#53c99b"};stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${perGpu > 64 ? "TIGHT ON 80 GB" : "FITS 80 GB H100"}</text>`;

      const y1 = 48, bh = 36, maxB = 18;
      s += `<text x="${px}" y="${y1 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">1. Static bytes per parameter (${fmtFix(bpp, 1)} B)</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      let xOff = px;
      [[opt.wg, "#7baaf0", "W+G"], [opt.mast, "#b695f8", "FP32"], [opt.m1, "#53c99b", "m"], [opt.m2, "#f39c4b", "v"]].forEach(([val, col, lbl]) => {
        if (val <= 0) return;
        const sw = (val / maxB) * bw;
        s += `<rect x="${xOff.toFixed(1)}" y="${y1}" width="${Math.max(3, sw - 1.5).toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (sw > 30) s += `<text x="${(xOff + sw / 2).toFixed(1)}" y="${y1 + 22}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 10.5px JetBrains Mono,monospace">${lbl} ${val}B</text>`;
        xOff += sw;
      });

      const y2 = 122, cap = Math.max(80, perGpu * 1.12), fillW = (perGpu / cap) * bw, wallX = px + (80 / cap) * bw;
      s += `<text x="${px}" y="${y2 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">2. Static VRAM per GPU (${gpus}-way FSDP) vs. 80 GB H100</text>`;
      s += `<text x="${W - px}" y="${y2 - 8}" text-anchor="end" style="fill:${perGpu > 80 ? "#e06678" : "#53c99b"};stroke:none;font:600 ${narrow ? 10.5 : 11.5}px JetBrains Mono,monospace">${fmtFix(perGpu, 1)} / 80 GB</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.min(bw, fillW).toFixed(1)}" height="${bh}" rx="6" fill="${perGpu > 80 ? "#e06678" : "#53c99b"}"/>`;
      s += `<line x1="${wallX.toFixed(1)}" x2="${wallX.toFixed(1)}" y1="${y2 - 5}" y2="${y2 + bh + 5}" stroke="#f39c4b" stroke-width="2" stroke-dasharray="3 2"/>`;
      s += `<text x="${Math.min(W - px, wallX + 4).toFixed(1)}" y="${y2 + bh + 15}" text-anchor="${wallX > W - 80 ? "end" : "start"}" style="fill:#f39c4b;stroke:none;font:600 10px JetBrains Mono,monospace">80 GB H100</text>`;

      const y3 = 198, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3 - 8}" style="fill:#9eb0cc;stroke:none;font:600 ${narrow ? 9.2 : 10.5}px JetBrains Mono,monospace">COMPARE OPTIMIZERS ON ${N}B MODEL</text>`;
      ["adamw", "muon", "soap", "fp8"].forEach((k, i) => {
        const o = OPTS[k], b = o.wg + o.mast + o.m1 + o.m2, cx = px + i * (cw + gap), sel = k === state.opt, pad = narrow ? 5 : 8;
        s += `<rect x="${cx.toFixed(1)}" y="${y3}" width="${cw.toFixed(1)}" height="70" rx="7" fill="${sel ? "#1a2d4a" : "#0e1726"}" stroke="${sel ? "#7baaf0" : "#233550"}" stroke-width="${sel ? 1.8 : 1}"/>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 18}" style="fill:${sel ? "#fff" : "#a8b9d4"};stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${o.nm}</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 39}" style="fill:#53c99b;stroke:none;font:700 ${narrow ? 11 : 13}px JetBrains Mono,monospace">${fmtFix(b * N, 0)} GB</text>`;
        s += `<text x="${(cx + pad).toFixed(1)}" y="${y3 + 58}" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 9 : 10.5}px JetBrains Mono,monospace">${fmtFix(b, 1)} B/param</text>`;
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
      s += `<text x="${px}" y="18" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.nm.toUpperCase()} &middot; S = ${state.slider}K</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" style="fill:${cur.tiled ? "#53c99b" : "#e06678"};stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.tiled ? "O(S) SRAM TILED" : "O(S²) HBM WALL"}</text>`;

      const y1 = 48, bh = 34, uW = (util / 100) * bw;
      s += `<text x="${px}" y="${y1 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">1. Achieved BF16 speed vs. ${cur.gpu} peak (${fmt(cur.peak, 0)} TF/s)</text>`;
      s += `<text x="${W - px}" y="${y1 - 8}" text-anchor="end" style="fill:#53c99b;stroke:none;font:600 ${narrow ? 10.5 : 11.5}px JetBrains Mono,monospace">${fmtFix(util, 0)}% peak</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y1}" width="${Math.max(6, uW).toFixed(1)}" height="${bh}" rx="6" fill="${cur.tiled ? "#53c99b" : "#e06678"}"/>`;
      s += `<text x="${(px + 10).toFixed(1)}" y="${y1 + 21}" style="fill:#080d17;stroke:none;font:700 11px JetBrains Mono,monospace">${fmt(cur.speed, 0)} TF/s</text>`;

      const y2 = 122, logW = (gib) => Math.max(8, ((Math.log10(Math.max(0.01, gib)) + 2) / 4.5) * bw);
      s += `<text x="${px}" y="${y2 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">2. Attention HBM memory @ ${state.slider}K (log scale: 32 heads, BF16)</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="16" rx="4" fill="#141f31"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.min(bw, logW(stdGib)).toFixed(1)}" height="16" rx="4" fill="#e06678"/>`;
      s += `<text x="${W - px}" y="${y2 + 12}" text-anchor="end" style="fill:#ffbfc7;stroke:none;font:600 10px JetBrains Mono,monospace">Naive O(S²): ${fmtFix(stdGib, 1)} GiB</text>`;
      s += `<rect x="${px}" y="${y2 + 22}" width="${bw.toFixed(1)}" height="16" rx="4" fill="#141f31"/>`;
      s += `<rect x="${px}" y="${y2 + 22}" width="${Math.min(bw, logW(faGib)).toFixed(1)}" height="16" rx="4" fill="#7baaf0"/>`;
      s += `<text x="${W - px}" y="${y2 + 34}" text-anchor="end" style="fill:#c9e1ff;stroke:none;font:600 10px JetBrains Mono,monospace">Flash O(S): ${fmtFix(faGib * 1024, 0)} MiB</text>`;

      const y3 = 198, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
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
      s += `<text x="${px}" y="18" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${st.nm.toUpperCase()} &middot; ${N}B &middot; ${kEx}K EXAMPLES</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" style="fill:${cur.vram <= 24 ? "#53c99b" : "#f39c4b"};stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.vram <= 24 ? "SINGLE CONSUMER GPU" : Math.ceil(cur.vram / 64) + "× 80 GB H100s"}</text>`;

      const maxV = N * 34, y1 = 48, bh = 36;
      s += `<text x="${px}" y="${y1 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">1. Static VRAM breakdown vs. PPO 4-model footprint (${fmt(maxV, 0)} GB)</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      let xOff = px;
      [[cur.pol, "#7baaf0", "Policy"], [cur.extra, "#b695f8", "Ref/Critic"], [cur.opt, "#53c99b", "Opt"]].forEach(([val, col, lbl]) => {
        if (val <= 0) return;
        const sw = Math.max(4, (val / maxV) * bw);
        s += `<rect x="${xOff.toFixed(1)}" y="${y1}" width="${sw.toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (sw > 46) s += `<text x="${(xOff + sw / 2).toFixed(1)}" y="${y1 + 22}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        xOff += sw + 1;
      });
      const x80 = px + (80 / maxV) * bw;
      if (x80 < W - px - 10) {
        s += `<line x1="${x80.toFixed(1)}" x2="${x80.toFixed(1)}" y1="${y1 - 4}" y2="${y1 + bh + 4}" stroke="#f39c4b" stroke-width="2" stroke-dasharray="3 2"/>`;
        s += `<text x="${(x80 + 4).toFixed(1)}" y="${y1 + bh + 15}" style="fill:#f39c4b;stroke:none;font:600 10px JetBrains Mono,monospace">1× H100 (80 GB)</text>`;
      }

      const y2 = 124, logC = (usd) => Math.max(8, (Math.log10(Math.max(1, usd)) / 5.2) * bw);
      s += `<text x="${px}" y="${y2 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">2. Illustrative compute cost for ${kEx}k prompts (log scale: $1 – $100k+)</text>`;
      s += `<text x="${W - px}" y="${y2 - 8}" text-anchor="end" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 10.5 : 11.5}px JetBrains Mono,monospace">${fmtUsd(cur.cost)}</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="28" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.min(bw, logC(cur.cost)).toFixed(1)}" height="28" rx="6" fill="#f39c4b"/>`;

      const y3 = 198, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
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
      s += `<text x="${px}" y="18" style="fill:#7baaf0;stroke:none;font:600 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.ch.nm.toUpperCase()} &middot; ${isMuon ? "HYBRID MUON" : "ADAMW"} &middot; S=${S}</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" style="fill:${cur.oom ? "#e06678" : "#53c99b"};stroke:none;font:700 ${narrow ? 9.5 : 11}px JetBrains Mono,monospace">${cur.oom ? "EXCEEDS 8.0 GB!" : "FITS 8.0 GB GPU"}</text>`;

      // Bar 1: Stacked VRAM slab vs 8.0 GB wall
      const maxG = Math.max(9.0, cur.peakGb * 1.08);
      const y1 = 48, bh = 38;
      s += `<text x="${px}" y="${y1 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">1. Peak GPU VRAM breakdown vs. 8.0 GB ceiling (B=${B}, S=${S})</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="#141f31" stroke="#283d5c"/>`;
      let xOff = px;
      [[cur.staticGb, "#7baaf0", "Static"], [cur.actGb, "#53c99b", "Act"], [cur.logitsGb, "#b695f8", "Logits"], [cur.ovhGb, "#f39c4b", "CUDA"]].forEach(([val, col, lbl]) => {
        const sw = Math.max(3, (val / maxG) * bw);
        s += `<rect x="${xOff.toFixed(1)}" y="${y1}" width="${Math.max(2, sw - 1.5).toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (sw > 42) s += `<text x="${(xOff + sw / 2).toFixed(1)}" y="${y1 + 23}" text-anchor="middle" style="fill:#080d17;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        xOff += sw;
      });
      const xWall = px + (8.0 / maxG) * bw;
      s += `<line x1="${xWall.toFixed(1)}" x2="${xWall.toFixed(1)}" y1="${y1 - 6}" y2="${y1 + bh + 18}" stroke="#e06678" stroke-width="2.2" stroke-dasharray="4 3"/>`;
      s += `<text x="${Math.min(W - px, xWall - 5).toFixed(1)}" y="${y1 + bh + 16}" text-anchor="end" style="fill:#e06678;stroke:none;font:700 10px JetBrains Mono,monospace">8.0 GB CEILING</text>`;

      // Bar 2: Sustained throughput & hours
      const y2 = 132;
      const tShare = Math.min(1, cur.tokPerSec / 60000);
      s += `<text x="${px}" y="${y2 - 8}" style="fill:#d6e0f0;stroke:none;font:600 ${narrow ? 10.5 : 12}px Inter,sans-serif">2. Modeled throughput @ 18 TF/s sustained (${fmt(cur.tokPerSec / 1000, 1)}k tok/s)</text>`;
      s += `<text x="${W - px}" y="${y2 - 8}" text-anchor="end" style="fill:#f39c4b;stroke:none;font:600 ${narrow ? 10.5 : 11.5}px JetBrains Mono,monospace">~${fmtFix(cur.chinHrs, 1)}h Chinchilla</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="24" rx="5" fill="#141f31" stroke="#283d5c"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.max(12, tShare * bw).toFixed(1)}" height="24" rx="5" fill="#53c99b"/>`;

      // Bottom strip: 4 chassis compared
      const y3 = 198, gap = narrow ? 5 : 8, cw = (bw - gap * 3) / 4;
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
    /* ---------- GUIDE 1: PRETRAINING (5 LABS) ---------- */
    budget(svg, [n, cUnit]) {
      const flops = cUnit * 1e20;
      const tokensB = flops / (6 * n * 1e9) / 1e9;
      const ratio = tokensB / n;
      const chinMult = ratio / 20;
      const c = chart(svg, {
        x0: -0.7, x1: 2.8, y0: 0, y1: 4.5,
        xt: [0, 1, 2], xl: (v) => (v === 0 ? "1B" : v === 1 ? "10B" : "100B"),
        yt: [0, 1, 2, 3, 4], yl: (v) => (v === 0 ? "1B" : v === 1 ? "10B" : v === 2 ? "100B" : v === 3 ? "1T" : "10T"),
        ml: 48, mr: 16, mt: 20, mb: 28,
      });
      let s = c.s;
      const chPts = [[-0.7, Math.log10(20 * Math.pow(10, -0.7))], [2.8, Math.min(4.45, Math.log10(20 * Math.pow(10, 2.8)))]];
      s += `<path d="${pth(chPts, c.X, c.Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.2" stroke-dasharray="5 3"/>`;
      s += `<text x="${c.X(2.0).toFixed(1)}" y="${(c.Y(Math.log10(2000)) - 7).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.emerald};font-size:10px">Chinchilla 20:1</text>`;

      const isoPts = [];
      for (let lx = -0.7; lx <= 2.8; lx += 0.1) {
        const nn = Math.pow(10, lx), tt = flops / (6 * nn * 1e9) / 1e9;
        if (tt >= 1 && tt <= 30000) isoPts.push([lx, Math.log10(tt)]);
      }
      if (isoPts.length > 1) s += `<path d="${pth(isoPts, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.8"/>`;

      [["SmolLM2 1.7B", 1.7, 11000, -6, 12], ["Llama 3 8B", 8, 15600, 6, -7], ["Chinchilla 70B", 70, 1400, -7, 17], ["DS-V3 (37B)", 37, 14800, 6, 12]].forEach(([lbl, rn, rt, dx, dy]) => {
        const rx = c.X(Math.log10(rn)), ry = c.Y(Math.log10(rt));
        s += `<circle cx="${rx.toFixed(1)}" cy="${ry.toFixed(1)}" r="4.5" fill="${C.ochre}" stroke="#fff" stroke-width="1.4"/>`;
        if (!c.narrow || lbl.includes("Llama") || lbl.includes("Chinchilla")) {
          s += `<text x="${(rx + dx).toFixed(1)}" y="${(ry + dy).toFixed(1)}" text-anchor="${dx < 0 ? "end" : "start"}" class="k" style="fill:${C.ochre};font-size:9.8px">${lbl}</text>`;
        }
      });

      const ux = c.X(Math.log10(n)), uy = c.Y(Math.max(0.05, Math.min(4.45, Math.log10(tokensB))));
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="8" fill="none" stroke="${C.violet}" stroke-width="2.4"/>`;
      s += `<circle cx="${ux.toFixed(1)}" cy="${uy.toFixed(1)}" r="3.8" fill="${C.violet}"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: training tokens (log) vs. X: active parameters (log)</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(tokensB, tokensB < 10 ? 2 : 1)}B tokens`,
        value: tokensB,
        tag: chinMult >= 0.9 && chinMult <= 1.1 ? "Chinchilla-balanced (~20:1)" : chinMult > 1.1 ? `${fmtFix(chinMult, 1)}× overtrained` : `${fmtFix(chinMult, 2)}× undertrained`,
        tagCls: chinMult >= 0.8 ? "ok" : "warn",
        insight: `A ${fmt(n)}B model on ${fmtFix(cUnit, 1)}×10²⁰ FLOPs reads ${fmt(tokensB, 1)}B tokens (${fmt(ratio, 1)} tokens/parameter).`,
        kv: [["Tokens / parameter", `${fmt(ratio, 1)}×`], ["Chinchilla multiple", `${fmtFix(chinMult, 2)}×`], ["Total FLOPs (6ND)", `${fmtFix(cUnit, 1)} × 10²⁰`], ["Forward / backward", `${fmtFix(cUnit / 3, 2)} / ${fmtFix((2 * cUnit) / 3, 2)} × 10²⁰`]],
      };
    },

    deadline(svg, [gpus, effPct]) {
      const baseHrs = 120e18 / 400e12 / 3600, eff = effPct / 100, hrs = baseHrs / (gpus * eff), gpuHrs = hrs * gpus, bill = gpuHrs * 2.5;
      const c = chart(svg, { x0: 1, x1: 16, y0: 0, y1: 90, xt: [1, 4, 8, 12, 16], xl: (v) => v + " GPU", yt: [0, 20, 40, 60, 80], yl: (v) => v + "h", ml: 42, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      const y10 = c.Y(10);
      s += `<line x1="${c.m.l}" x2="${c.W - c.m.r}" y1="${y10.toFixed(1)}" y2="${y10.toFixed(1)}" stroke="${C.crimson}" stroke-width="1.8" stroke-dasharray="4 3"/>`;
      s += `<text x="${(c.W - c.m.r - 4).toFixed(1)}" y="${(y10 - 5).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:10px">10h deadline</text>`;
      const idealPts = [], realPts = [];
      for (let g = 1; g <= 16; g += 0.5) { idealPts.push([g, Math.min(88, baseHrs / g)]); realPts.push([g, Math.min(88, baseHrs / (g * eff))]); }
      s += `<path d="${pth(idealPts, c.X, c.Y)}" fill="none" stroke="${C.ghost}" stroke-width="1.8" stroke-dasharray="4 3"/>`;
      s += `<path d="${pth(realPts, c.X, c.Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.8"/>`;
      s += `<circle cx="${c.X(gpus).toFixed(1)}" cy="${c.Y(Math.min(88, hrs)).toFixed(1)}" r="6" fill="${hrs <= 10 ? C.emerald : C.crimson}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Wall-clock hours vs. GPU count (dashed = 100% ideal scaling)</text>`;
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
      const c = chart(svg, { x0: 0, x1: 60, y0: 0, y1: 60, xt: [0, 15, 30, 45, 60], xl: (v) => v + "B", yt: [0, 15, 30, 45, 60], yl: (v) => v + "B", ml: 42, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      const x4 = Math.min(60, uniqueB * 4);
      if (x4 > 0 && x4 < 60) {
        s += `<rect x="${c.X(x4).toFixed(1)}" y="${c.m.t}" width="${(c.X(60) - c.X(x4)).toFixed(1)}" height="${(c.Y(0) - c.m.t).toFixed(1)}" fill="${C.crimson}" opacity=".08"/>`;
        s += `<line x1="${c.X(x4).toFixed(1)}" x2="${c.X(x4).toFixed(1)}" y1="${c.m.t}" y2="${c.Y(0)}" stroke="${C.crimson}" stroke-dasharray="4 3"/>`;
        s += `<text x="${(c.X(x4) + (x4 > 44 ? -5 : 5)).toFixed(1)}" y="${(c.m.t + 12).toFixed(1)}" text-anchor="${x4 > 44 ? "end" : "start"}" class="k" style="fill:${C.crimson};font-size:10px">4-epoch cliff (${fmt(x4, 0)}B)</text>`;
      }
      s += `<line x1="${c.X(0)}" y1="${c.Y(0)}" x2="${c.X(60)}" y2="${c.Y(60)}" stroke="${C.emerald}" stroke-width="1.6" stroke-dasharray="4 3"/>`;
      const p15 = [], p4 = [];
      for (let d = 0; d <= 60; d += 1.5) { p15.push([d, Math.min(60, effTok(uniqueB, d, 15))]); p4.push([d, Math.min(60, effTok(uniqueB, d, 4))]); }
      s += `<path d="${pth(p15, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.6"/>`;
      s += `<path d="${pth(p4, c.X, c.Y)}" fill="none" stroke="${C.ochre}" stroke-width="2.2"/>`;
      s += `<circle cx="${c.X(totalB).toFixed(1)}" cy="${c.Y(Math.min(60, dEff15)).toFixed(1)}" r="5.5" fill="${C.navy}" stroke="#fff" stroke-width="1.5"/>`;
      s += `<circle cx="${c.X(totalB).toFixed(1)}" cy="${c.Y(Math.min(60, dEff4)).toFixed(1)}" r="5" fill="${C.ochre}" stroke="#fff" stroke-width="1.5"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: effective unique tokens vs. X: total tokens processed</text>`;
      svg.innerHTML = s;

      const repShare = Math.max(0, (1 - uniqueB / totalB) * 100);
      return {
        readout: `${fmt(passes, 2)} ${passes === 1 ? "pass" : "passes"}`, value: passes,
        tag: passes <= 4 ? "inside ~4-epoch near-lossless zone" : "past 4-epoch diminishing-returns knee",
        tagCls: passes <= 4 ? "ok" : "warn",
        insight: `${fmt(repShare, 1)}% of processed tokens are repeats. Under Muennighoff decay (R_D*=15), ${fmt(totalB, 0)}B processed tokens yield ~${fmt(dEff15, 1)}B effective tokens.`,
        kv: [["Unique corpus (U)", `${fmt(uniqueB, 1)}B`], ["Repeat exposure", `${fmt(repShare, 1)}%`], ["Effective (R_D*=15)", `${fmt(dEff15, 1)}B`], ["Conservative (R_D*=4)", `${fmt(dEff4, 1)}B`]],
      };
    },

    anatomy(svg, [d, L, sparse]) {
      const vocab = d <= 1024 ? 50304 : 128256, tied = d <= 1024;
      const emb = (tied ? 1 : 2) * vocab * d, attn = L * 2.5 * d * d, mlpAct = L * 8.0 * d * d, mlpTot = mlpAct * sparse;
      const active = emb + attn + mlpAct, total = emb + attn + mlpTot, embPct = (emb / active) * 100;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">Active per-token weights: ${(active / 1e9).toFixed(2)}B</text>`;
      s += `<text x="${W - px}" y="18" text-anchor="end" class="n" style="fill:${C.emerald}">Emb ${fmtFix(embPct, 1)}% &middot; Attn ${fmtFix((attn / active) * 100, 1)}% &middot; MLP ${fmtFix((mlpAct / active) * 100, 1)}%</text>`;
      const y1 = 28, bh = 36, wE = (emb / active) * bw, wA = (attn / active) * bw, wM = (mlpAct / active) * bw;
      s += `<rect x="${px}" y="${y1}" width="${Math.max(4, wE).toFixed(1)}" height="${bh}" rx="5" fill="${C.violet}"/>`;
      s += `<rect x="${(px + wE + 2).toFixed(1)}" y="${y1}" width="${Math.max(4, wA - 2).toFixed(1)}" height="${bh}" rx="5" fill="${C.navy}"/>`;
      s += `<rect x="${(px + wE + wA + 2).toFixed(1)}" y="${y1}" width="${Math.max(4, wM - 2).toFixed(1)}" height="${bh}" rx="5" fill="${C.emerald}"/>`;
      if (wM > 70) s += `<text x="${(px + wE + wA + wM / 2).toFixed(1)}" y="${y1 + 22}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 11px JetBrains Mono,monospace">MLP ${(mlpAct / 1e9).toFixed(2)}B</text>`;

      const y2 = 112, actShare = active / total;
      s += `<text x="${px}" y="${y2 - 10}" class="k" style="font-size:11px">Total stored weights (including inactive routed experts): ${(total / 1e9).toFixed(2)}B</text>`;
      s += `<rect x="${px}" y="${y2}" width="${bw.toFixed(1)}" height="${bh}" rx="5" fill="${C.track}" stroke="${C.grid}"/>`;
      s += `<rect x="${px}" y="${y2}" width="${Math.max(8, actShare * bw).toFixed(1)}" height="${bh}" rx="5" fill="${C.emerald}"/>`;
      s += `<text x="${(px + 10).toFixed(1)}" y="${y2 + 22}" style="fill:${actShare > 0.22 ? "#fff" : C.ink};stroke:none;font:700 10.5px JetBrains Mono,monospace">${fmtFix(actShare * 100, 1)}% ACTIVE</text>`;
      if ((1 - actShare) * bw > 110) s += `<text x="${(W - px - 10).toFixed(1)}" y="${y2 + 22}" text-anchor="end" style="fill:${C.muted};stroke:none;font:600 10.5px JetBrains Mono,monospace">${((total - active) / 1e9).toFixed(1)}B INACTIVE</text>`;

      const y3 = 182, gap = 8, cw = (bw - gap * 3) / 4;
      s += `<text x="${px}" y="${y3}" style="font-size:10.5px">Per-layer composition (${L} layers × d=${fmt(d, 0)}, SwiGLU, GQA-4)</text>`;
      [["Embeddings", (emb / 1e9).toFixed(2) + "B", tied ? "tied" : "untied", C.violet], ["Attention", (attn / 1e9).toFixed(2) + "B", "2.5 d²/layer", C.navy], ["Active MLP", (mlpAct / 1e9).toFixed(2) + "B", "8.0 d²/layer", C.emerald], ["Total Params", (total / 1e9).toFixed(2) + "B", sparse + "× sparsity", C.ochre]].forEach(([lbl, val, sub, col], i) => {
        const cx = px + i * (cw + gap);
        s += `<rect x="${cx.toFixed(1)}" y="${y3 + 10}" width="${cw.toFixed(1)}" height="58" rx="6" fill="#F5F6F0" stroke="${C.grid}"/>`;
        s += `<text x="${(cx + 8).toFixed(1)}" y="${y3 + 26}" style="fill:${C.muted};stroke:none;font:600 9.5px JetBrains Mono,monospace">${lbl}</text>`;
        s += `<text x="${(cx + 8).toFixed(1)}" y="${y3 + 44}" style="fill:${col};stroke:none;font:700 13px JetBrains Mono,monospace">${val}</text>`;
        s += `<text x="${(cx + 8).toFixed(1)}" y="${y3 + 59}" style="fill:${C.muted};stroke:none;font:500 9.5px Inter,sans-serif">${sub}</text>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${(active / 1e9).toFixed(2)}B active`, value: active / 1e9,
        tag: sparse === 1 ? "dense Transformer (100% active)" : `${(total / 1e9).toFixed(1)}B total (${fmtFix(actShare * 100, 1)}% active MoE)`,
        tagCls: "ok",
        insight: `Embeddings account for ${fmtFix(embPct, 1)}% of active weights; SwiGLU MLPs account for ${fmtFix((mlpAct / active) * 100, 1)}%.`,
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

      const yMax = Math.max(40, nEff * 1.4, nB * (pBits / 4) * 1.05);
      const c2 = chart(svg, { x0: 4, x1: 16, y0: 0, y1: yMax, xt: [4, 6, 8, 12, 16], xl: (v) => v + "-bit", yt: [0, Math.round(yMax * 0.25), Math.round(yMax * 0.5), Math.round(yMax * 0.75), Math.round(yMax)], yl: (v) => v + "B", ml: 44, mr: 16, mt: 20, mb: 28 });
      let s = c2.s;
      // Risk zone on left (<=6 bit)
      s += `<rect x="${c2.X(4).toFixed(1)}" y="${c2.m.t}" width="${(c2.X(6) - c2.X(4)).toFixed(1)}" height="${(c2.Y(0) - c2.m.t).toFixed(1)}" fill="${C.crimson}" opacity=".08"/>`;
      const pFixed = [], pMatched = [];
      for (let p = 4; p <= 16; p += 0.5) {
        pFixed.push([p, nEffOf(nB, p)]);
        const nMatch = nB * (pBits / p);
        pMatched.push([p, Math.min(yMax * 0.98, nEffOf(nMatch, p))]);
      }
      s += `<path d="${pth(pFixed, c2.X, c2.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.4"/>`;
      s += `<path d="${pth(pMatched, c2.X, c2.Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.6" stroke-dasharray="5 3"/>`;
      s += `<circle cx="${c2.X(pBits).toFixed(1)}" cy="${c2.Y(nEff).toFixed(1)}" r="6" fill="${highRisk ? C.crimson : C.ochre}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c2.m.l}" y="12" style="font-size:10px">Y: effective params N_eff (B) vs. X: training bit-width P</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(nEff, 2)}B eff.`, value: nEff,
        tag: highRisk ? `high quantization risk (${fmt(dOverN, 0)}× overtrained @ ${pBits}-bit)` : `${fmtFix((nEff / nB) * 100, 1)}% of nominal ${nB}B capacity`,
        tagCls: highRisk ? "warn" : "ok",
        insight: `At ${pBits}-bit precision, ${nB}B weights on ${fmtFix(dT, 1)}T tokens deliver ${fmtFix(nEff, 2)}B effective parameters (${fmtFix(wGb, 1)} GB weights, ${(bitFlops / 1e22).toFixed(2)}×10²² BF16-eq FLOPs).`,
        kv: [["Effective params", `${fmtFix(nEff, 2)}B`], ["BF16-eq FLOPs", `${(bitFlops / 1e22).toFixed(2)}×10²²`], ["Weight footprint", `${fmtFix(wGb, 1)} GB`], ["Tokens / param", `${fmt(dOverN, 0)}×`]],
      };
    },

    /* ---------- GUIDE 2: OPTIMIZERS (5 LABS) ---------- */
    buffers(svg, [muonPct]) {
      const stateGb = 16 - (4 * muonPct) / 100, vGb = stateGb - 12, saved = 16 - stateGb;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, cap = 16.5, y1 = 36, bh = 36;
      let s = "";
      s += `<text x="${px}" y="22" class="k" style="font-size:11px">1B-parameter static buffers (${fmtFix(stateGb, 1)} GB) vs. 12 GB GPU wall</text>`;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="${C.track}"/>`;
      let x = px;
      [[4, C.navy, "W 4G"], [4, C.violet, "G 4G"], [4, C.emerald, "m 4G"], [vGb, C.ochre, `v ${fmtFix(vGb, 1)}G`]].forEach(([val, col, lbl]) => {
        if (val <= 0.01) return;
        const w = (val / cap) * bw;
        s += `<rect x="${x.toFixed(1)}" y="${y1}" width="${Math.max(3, w - 2).toFixed(1)}" height="${bh}" rx="4" fill="${col}"/>`;
        if (w > 46) s += `<text x="${(x + w / 2).toFixed(1)}" y="${y1 + 22}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10px JetBrains Mono,monospace">${lbl}</text>`;
        x += w;
      });
      const wallX = px + (12 / cap) * bw;
      s += `<line x1="${wallX.toFixed(1)}" x2="${wallX.toFixed(1)}" y1="${y1 - 6}" y2="${y1 + bh + 18}" stroke="${C.crimson}" stroke-width="2.2" stroke-dasharray="4 3"/>`;
      s += `<text x="${(wallX - 5).toFixed(1)}" y="${y1 + bh + 16}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:10px">12 GB GPU LIMIT</text>`;

      [["Weights (FP32 / BF16+master)", 4, C.navy], ["Gradients", 4, C.violet], ["First moment (m)", 4, C.emerald], ["Second moment (v, AdamW only)", vGb, C.ochre]].forEach(([lbl, val, col], i) => {
        const yy = 122 + i * 36;
        s += `<text x="${px}" y="${yy}" style="fill:${C.ink};stroke:none;font:500 11px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${yy}" text-anchor="end" style="fill:${col};stroke:none;font:600 11px JetBrains Mono,monospace">${fmtFix(val, 2)} GB</text>`;
        s += `<rect x="${px}" y="${yy + 6}" width="${bw.toFixed(1)}" height="12" rx="3" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${yy + 6}" width="${((val / 4) * bw).toFixed(1)}" height="12" rx="3" fill="${col}"/>`;
      });
      svg.innerHTML = s;

      return {
        readout: `${fmt(stateGb, 2)} GB`, value: stateGb,
        tag: stateGb > 12 ? `exceeds 12 GB by ${fmtFix(stateGb - 12, 1)} GB (before activations)` : "fills all 12 GB (0 GB left for activations)",
        tagCls: "warn",
        insight: `Moving ${muonPct}% of weights to Muon frees ${fmt(saved, 2)} GB of second moments—still leaving no activation headroom on 12 GB without ZeRO/sharding.`,
        kv: [["Static total", `${fmtFix(stateGb, 2)} GB`], ["Saved vs. AdamW", `${fmtFix(saved, 2)} GB`], ["AdamW 2nd moment", `${fmtFix(vGb, 2)} GB`], ["Bytes / param", `${fmtFix(stateGb, 2)} B`]],
      };
    },

    batch(svg, [bExp, mWidth]) {
      const batchTok = 2 ** bExp, steps = 2 ** (24 - bExp), updSec = steps * 0.02, nsPct = ((4 * mWidth) / batchTok) * 100;
      const c = chart(svg, { x0: 12, x1: 22, y0: -1, y1: 2.3, xt: [12, 14, 16, 18, 20, 22], xl: (v) => (v === 20 ? "1M" : v === 22 ? "4M" : v === 14 ? "16K" : v === 16 ? "65K" : v === 18 ? "262K" : "4K"), yt: [-1, 0, 1, 2], yl: (v) => (v === -1 ? "0.1%" : v === 0 ? "1%" : v === 1 ? "10%" : "100%"), ml: 46, mr: 16, mt: 22, mb: 28 });
      let s = c.s;
      const y1 = c.Y(0);
      s += `<line x1="${c.m.l}" x2="${c.W - c.m.r}" y1="${y1.toFixed(1)}" y2="${y1.toFixed(1)}" stroke="${C.ochre}" stroke-dasharray="4 3"/>`;
      s += `<text x="${(c.W - c.m.r - 4).toFixed(1)}" y="${(y1 - 5).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.ochre};font-size:10px">1% NS5 FLOP threshold</text>`;
      const pts = [];
      for (let e = 12; e <= 22; e += 0.25) pts.push([e, Math.max(-0.98, Math.min(2.25, Math.log10(((4 * mWidth) / 2 ** e) * 100)))]);
      s += `<path d="${pth(pts, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.8"/>`;
      const cx = c.X(bExp), cy = c.Y(Math.max(-0.98, Math.min(2.25, Math.log10(nsPct))));
      s += `<line x1="${cx.toFixed(1)}" x2="${cx.toFixed(1)}" y1="${c.m.t}" y2="${c.Y(-1)}" stroke="${C.emerald}" stroke-dasharray="2 3"/>`;
      s += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="6" fill="${C.emerald}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: Newton-Schulz FLOP overhead % (log) vs. X: batch tokens</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(steps, steps < 10 ? 2 : 0)} updates`, value: steps,
        tag: nsPct <= 1 ? `NS5 costs ${fmtFix(nsPct, 2)}% extra FLOPs (nearly free)` : `NS5 costs ${fmt(nsPct, 1)}% extra FLOPs`,
        tagCls: nsPct <= 2 ? "ok" : "warn",
        insight: `At ${fmt(batchTok, 0)} tokens/batch (2^${bExp}), fixed update overhead over 16.8M tokens takes ${fmt(updSec, 2)} s while 5 Newton-Schulz iterations at m=${fmt(mWidth, 0)} add ${fmtFix(nsPct, 2)}% FLOPs.`,
        kv: [["Batch size", `${fmt(batchTok, 0)} tok`], ["Updates / 2²⁴ tok", fmt(steps, steps < 10 ? 2 : 0)], ["Update time (20ms)", `${fmt(updSec, 2)} s`], ["NS5 FLOP ratio", `${fmtFix(nsPct, 2)}%`]],
      };
    },

    race(svg, [steps, ms]) {
      const sec = (steps * ms) / 1000, breakEven = 100000 / ms;
      const c = chart(svg, { x0: 80, x1: 180, y0: 500, y1: 1100, xt: [80, 100, 120, 140, 160, 180], xl: (v) => v + "ms", yt: [500, 700, 900, 1100], yl: (v) => v, ml: 44, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      const bPts = [];
      for (let m = 80; m <= 180; m += 2) bPts.push([m, Math.min(1100, Math.max(500, 100000 / m))]);
      const winPoly = `M${c.X(80).toFixed(1)},${c.Y(500).toFixed(1)} ` + bPts.map((p) => `L${c.X(p[0]).toFixed(1)},${c.Y(p[1]).toFixed(1)}`).join(" ") + ` L${c.X(180).toFixed(1)},${c.Y(500).toFixed(1)} Z`;
      s += `<path d="${winPoly}" fill="${C.emerald}" opacity=".10"/>`;
      s += `<path d="${pth(bPts, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.4"/>`;
      s += `<text x="${c.X(102).toFixed(1)}" y="${c.Y(610).toFixed(1)}" class="k" style="fill:${C.emerald};font-size:10.5px">CANDIDATE WINS (&lt;100s)</text>`;
      s += `<text x="${c.X(174).toFixed(1)}" y="${c.Y(1030).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.crimson};font-size:10.5px">BASELINE WINS (&gt;100s)</text>`;
      s += `<circle cx="${c.X(100).toFixed(1)}" cy="${c.Y(1000).toFixed(1)}" r="5" fill="${C.muted}" stroke="#fff" stroke-width="1.4"/>`;
      s += `<circle cx="${c.X(ms).toFixed(1)}" cy="${c.Y(steps).toFixed(1)}" r="6.5" fill="${sec < 100 ? C.emerald : C.ochre}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: steps to target loss vs. X: milliseconds per step</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(sec, 1)} seconds`, value: sec,
        tag: sec < 100 ? `beats 100s baseline by ${fmt(100 - sec, 1)} s` : sec === 100 ? "exact tie with baseline" : `trails baseline by ${fmt(sec - 100, 1)} s`,
        tagCls: sec <= 100 ? "ok" : "warn",
        insight: `At ${ms} ms/step, the candidate must reach target validation loss in fewer than ${Math.floor(breakEven)} steps to beat the 100-second baseline.`,
        kv: [["Candidate time", `${fmtFix(sec, 1)} s`], ["Baseline time", "100.0 s"], ["Break-even steps", `${fmtFix(breakEven, 1)}`], ["Step latency ratio", `${fmtFix(ms / 100, 2)}×`]],
      };
    },

    schedules(svg, [coolPct, branchPct]) {
      const w = 5;
      const cosLr = (p) => (p < w ? p / w : 0.5 * (1 + Math.cos((Math.PI * (p - w)) / (100 - w))));
      const wsdStart = 100 - coolPct;
      const wsdLr = (p) => (p < w ? p / w : p <= wsdStart ? 1 : Math.max(0, 1 - Math.sqrt((p - wsdStart) / coolPct)));
      const c = chart(svg, { x0: 0, x1: 100, y0: 0, y1: 1.12, xt: [0, 25, 50, 75, 100], xl: (v) => v + "%", yt: [0, 0.25, 0.5, 0.75, 1.0], yl: (v) => Math.round(v * 100) + "%", ml: 42, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      s += `<rect x="${c.X(wsdStart).toFixed(1)}" y="${c.m.t}" width="${(c.X(100) - c.X(wsdStart)).toFixed(1)}" height="${(c.Y(0) - c.m.t).toFixed(1)}" fill="${C.ochre}" opacity=".12"/>`;
      const pCos = [], pWsd = [];
      for (let p = 0; p <= 100; p += 1) { pCos.push([p, cosLr(p)]); pWsd.push([p, wsdLr(p)]); }
      s += `<path d="${pth(pCos, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.2" stroke-dasharray="5 3"/>`;
      s += `<path d="${pth(pWsd, c.X, c.Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.8"/>`;
      const cosAtB = cosLr(branchPct) * 100, wsdAtB = wsdLr(branchPct) * 100, bx = c.X(branchPct);
      s += `<line x1="${bx.toFixed(1)}" x2="${bx.toFixed(1)}" y1="${c.m.t}" y2="${c.Y(0)}" stroke="${C.ochre}" stroke-width="1.6" stroke-dasharray="3 2"/>`;
      s += `<circle cx="${bx.toFixed(1)}" cy="${c.Y(cosAtB / 100).toFixed(1)}" r="5" fill="${C.navy}" stroke="#fff" stroke-width="1.4"/>`;
      s += `<circle cx="${bx.toFixed(1)}" cy="${c.Y(wsdAtB / 100).toFixed(1)}" r="5.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.4"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Normalized learning rate η / η_max across training progress</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(wsdAtB, 0)}% LR`, value: wsdAtB,
        tag: branchPct <= wsdStart ? `WSD plateau ready to branch (Cosine already at ${fmtFix(cosAtB, 1)}%)` : `inside ${coolPct}% annealing cooldown`,
        tagCls: branchPct <= wsdStart ? "ok" : "warn",
        insight: `At ${branchPct}% of planned tokens, Cosine has decayed to ${fmtFix(cosAtB, 1)}% of peak LR while WSD sits at ${fmtFix(wsdAtB, 1)}%—ready for a clean cooldown or horizon extension.`,
        kv: [["WSD LR at branch", `${fmtFix(wsdAtB, 1)}%`], ["Cosine LR at branch", `${fmtFix(cosAtB, 1)}%`], ["Plateau length", `${100 - w - coolPct}% of run`], ["Cooldown phase", `${coolPct}% (1 − √τ)`]],
      };
    },

    stability(svg, [sMax, tau]) {
      const gamma = Math.min(1, tau / sMax);
      const sqrtG = Math.sqrt(gamma);
      const sPost = Math.min(sMax, tau);
      const e4m3 = 448;
      const headPre = e4m3 / sMax, headPost = e4m3 / sPost;
      const active = sMax > tau;

      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, cap = 460;
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">Max attention logit vs. QK-Clip threshold τ = ${tau} &amp; FP8 E4M3 ceiling (448)</text>`;
      [["Pre-clip max logit S_max", sMax, active ? C.crimson : C.emerald, 42], ["Post-clip logit min(S_max, τ)", sPost, C.emerald, 108]].forEach(([lbl, val, col, y]) => {
        s += `<text x="${px}" y="${y - 6}" style="fill:${C.ink};stroke:none;font:500 11px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y - 6}" text-anchor="end" style="fill:${col};stroke:none;font:700 11px JetBrains Mono,monospace">${fmtFix(val, 1)}</text>`;
        s += `<rect x="${px}" y="${y}" width="${bw.toFixed(1)}" height="28" rx="5" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y}" width="${Math.min(bw, (val / cap) * bw).toFixed(1)}" height="28" rx="5" fill="${col}"/>`;
      });
      const xTau = px + (tau / cap) * bw, x448 = px + (e4m3 / cap) * bw;
      s += `<line x1="${xTau.toFixed(1)}" x2="${xTau.toFixed(1)}" y1="32" y2="152" stroke="${C.ochre}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${(xTau + 4).toFixed(1)}" y="158" class="k" style="fill:${C.ochre};font-size:10px">τ = ${tau}</text>`;
      s += `<line x1="${x448.toFixed(1)}" x2="${x448.toFixed(1)}" y1="32" y2="152" stroke="${C.violet}" stroke-width="2" stroke-dasharray="3 2"/>`;
      s += `<text x="${(x448 - 4).toFixed(1)}" y="158" text-anchor="end" class="k" style="fill:${C.violet};font-size:10px">FP8 E4M3 max (448)</text>`;

      // Bottom W_Q / W_K rescaling card
      s += `<rect x="${px}" y="178" width="${bw.toFixed(1)}" height="66" rx="8" fill="#F5F6F0" stroke="${C.grid}"/>`;
      s += `<text x="${px + 12}" y="202" style="fill:${C.ink};stroke:none;font:700 13px JetBrains Mono,monospace">W_Q, W_K multiplier √γ = ${fmtFix(sqrtG, 4)} (${active ? "−" + fmtFix((1 - sqrtG) * 100, 1) + "%" : "dormant"})</text>`;
      s += `<text x="${px + 12}" y="224" style="fill:${C.muted};stroke:none;font:500 11px Inter,sans-serif">FP8 E4M3 headroom rises from ${fmtFix(headPre, 2)}× → ${fmtFix(headPost, 2)}× without disturbing non-spiking heads.</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(sqrtG, 4)}×`, value: sqrtG,
        tag: active ? `scales W_Q & W_K by −${fmtFix((1 - sqrtG) * 100, 1)}% (clamps S → ${tau})` : "QK-Clip dormant (S_max ≤ τ)",
        tagCls: active ? "warn" : "ok",
        insight: `At S_max = ${sMax} and τ = ${tau}, γ = ${fmtFix(gamma, 4)} applies √γ = ${fmtFix(sqrtG, 4)} symmetrically to W_Q and W_K, restoring ${fmtFix(headPost, 2)}× FP8 E4M3 headroom.`,
        kv: [["Weight scale √γ", fmtFix(sqrtG, 4)], ["Logit scale γ", fmtFix(gamma, 4)], ["Post-clip S_max", fmtFix(sPost, 1)], ["E4M3 headroom", `${fmtFix(headPre, 2)}× → ${fmtFix(headPost, 2)}×`]],
      };
    },

    /* ---------- GUIDE 3: TOKENIZERS (5 LABS) ---------- */
    pieces(svg, [stage]) {
      const stages = [Array.from("retraining"), ["re", "t", "r", "a", "i", "n", "ing"], ["re", "train", "ing"], ["retraining"]];
      const parts = stages[stage], len = parts.length, attnPct = len * len;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 274, px = 12, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="20" class="k" style="font-size:11px">Stage ${stage}: "retraining" → ${len} piece${len === 1 ? "" : "s"} (${2 * len} bytes in uint16)</text>`;
      const cols = [C.navy, C.emerald, C.ochre, C.violet], gap = 5;
      let xOff = px;
      parts.forEach((tok, i) => {
        const tw = Math.max(22, (tok.length / 10) * (bw - gap * (len - 1)));
        s += `<rect x="${xOff.toFixed(1)}" y="34" width="${tw.toFixed(1)}" height="40" rx="7" fill="${cols[i % cols.length]}"/>`;
        s += `<text x="${(xOff + tw / 2).toFixed(1)}" y="59" text-anchor="middle" style="fill:#fff;stroke:none;font:700 14px JetBrains Mono,monospace">${tok}</text>`;
        xOff += tw + gap;
      });

      const ml = 42, mr = 16, mt = 112, mb = 28;
      const X = (i) => ml + (i / 3) * (W - ml - mr), Y = (v) => H - mb - (v / 100) * (H - mt - mb);
      s += `<text x="${ml}" y="${mt - 10}" style="font-size:10px">Relative self-attention work (L² vs. raw characters)</text>`;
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
      const c = chart(svg, { x0: 65530, x1: 65542, y0: 0, y1: 4.6, xt: [65530, 65534, 65536, 65538, 65542], xl: (v) => fmt(v, 0), yt: [0, 1, 2, 3, 4], yl: (v) => v + " GB", ml: 46, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      const xCliff = c.X(65536.5);
      s += `<rect x="${c.m.l}" y="${c.Y(2).toFixed(1)}" width="${(xCliff - c.m.l).toFixed(1)}" height="${(c.Y(0) - c.Y(2)).toFixed(1)}" fill="${C.emerald}" opacity=".12"/>`;
      s += `<rect x="${xCliff.toFixed(1)}" y="${c.Y(4).toFixed(1)}" width="${(c.W - c.m.r - xCliff).toFixed(1)}" height="${(c.Y(0) - c.Y(4)).toFixed(1)}" fill="${C.crimson}" opacity=".12"/>`;
      s += `<path d="M${c.X(65530).toFixed(1)},${c.Y(2).toFixed(1)} L${c.X(65536).toFixed(1)},${c.Y(2).toFixed(1)} L${c.X(65537).toFixed(1)},${c.Y(4).toFixed(1)} L${c.X(65542).toFixed(1)},${c.Y(4).toFixed(1)}" fill="none" stroke="${bpi === 2 ? C.emerald : C.crimson}" stroke-width="3"/>`;
      s += `<line x1="${c.X(65530).toFixed(1)}" x2="${c.X(65542).toFixed(1)}" y1="${c.Y(packedGb).toFixed(1)}" y2="${c.Y(packedGb).toFixed(1)}" stroke="${C.navy}" stroke-dasharray="4 3"/>`;
      s += `<circle cx="${c.X(vocab).toFixed(1)}" cy="${c.Y(bpi).toFixed(1)}" r="6.5" fill="${bpi === 2 ? C.emerald : C.crimson}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">1B-token shard size (GB) across the 16-bit integer boundary</text>`;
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
      s += `<text x="${px}" y="22" class="k" style="font-size:11px">Embedding weights at V=${vk}k × d=${fmt(d, 0)}</text>`;
      [["Tied (shared input & LM head)", tiedM, C.emerald, 40], ["Untied (separate input + LM head)", untiedM, C.navy, 98]].forEach(([lbl, val, col, y]) => {
        s += `<text x="${px}" y="${y - 6}" style="fill:${C.ink};stroke:none;font:500 11px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y - 6}" text-anchor="end" style="fill:${col};stroke:none;font:600 11px JetBrains Mono,monospace">${fmt(val, 1)}M (${fmt(val * 2, 0)} MB BF16)</text>`;
        s += `<rect x="${px}" y="${y}" width="${bw.toFixed(1)}" height="30" rx="5" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y}" width="${Math.max(6, (val / maxM) * bw).toFixed(1)}" height="30" rx="5" fill="${col}"/>`;
      });
      const y3 = 166;
      s += `<text x="${px}" y="${y3}" style="fill:${C.muted};stroke:none;font:600 10.5px JetBrains Mono,monospace">EMBEDDING SHARE OF TOTAL MODEL (UNTIED)</text>`;
      [["If placed on a 500M model", Math.min(100, (untiedM / (500 + untiedM)) * 100), y3 + 18, C.crimson], ["If placed on an 8B model", Math.min(100, (untiedM / (8000 + untiedM)) * 100), y3 + 56, C.ochre]].forEach(([lbl, pct, y, col]) => {
        s += `<text x="${px}" y="${y}" style="fill:${C.ink};stroke:none;font:500 11px Inter,sans-serif">${lbl}</text>`;
        s += `<text x="${W - px}" y="${y}" text-anchor="end" style="fill:${col};stroke:none;font:600 11px JetBrains Mono,monospace">${fmtFix(pct, 1)}%</text>`;
        s += `<rect x="${px}" y="${y + 6}" width="${bw.toFixed(1)}" height="14" rx="4" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y + 6}" width="${((pct / 100) * bw).toFixed(1)}" height="14" rx="4" fill="${col}"/>`;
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
      const c = chart(svg, { x0: 0, x1: STREAM.length, y0: 0, y1: 4.8, xt: [], yt: [0, 1, 2, 3, 4], yl: (v) => v + "b", ml: 34, mr: 10, mt: 20, mb: 26 });
      let s = c.s;
      const barW = (c.W - c.m.l - c.m.r) / STREAM.length;
      STREAM.forEach(([ch, h], i) => {
        const x = c.m.l + i * barW, spike = i > 0 && h > theta, yTop = c.Y(h), hPx = c.Y(0) - yTop;
        s += `<rect x="${(x + 1).toFixed(1)}" y="${yTop.toFixed(1)}" width="${Math.max(2, barW - 2).toFixed(1)}" height="${hPx.toFixed(1)}" rx="2" fill="${spike ? C.crimson : C.emerald}"/>`;
        if (spike) s += `<line x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${c.m.t}" y2="${c.Y(0)}" stroke="${C.crimson}" stroke-width="1" opacity=".45"/>`;
        if (!c.narrow || i % 2 === 0) s += `<text x="${(x + barW / 2).toFixed(1)}" y="${c.H - 8}" text-anchor="middle" style="font:600 9px JetBrains Mono,monospace">${ch === "\n" ? "↵" : ch === " " ? "·" : ch}</text>`;
      });
      const yT = c.Y(theta);
      s += `<line x1="${c.m.l}" x2="${c.W - c.m.r}" y1="${yT.toFixed(1)}" y2="${yT.toFixed(1)}" stroke="${C.ochre}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${(c.W - c.m.r - 3).toFixed(1)}" y="${(yT - 5).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.ochre};font-size:10px">θ = ${fmtFix(theta, 1)} bits</text>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Next-byte entropy (bits) — red spikes start a new BLT patch</text>`;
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

      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2;
      let s = "";
      s += `<text x="${px}" y="18" class="k" style="font-size:11px">Token fertility across scripts on ${VOCABS[vocabIdx]} (normalized to En @ 128k = 1.00×)</text>`;
      LANGS.forEach((nm, i) => {
        const val = MAT[i][vocabIdx], sel = i === langIdx, y = 40 + i * 50;
        const wBar = Math.max(8, (val / 4.4) * (bw * 0.78));
        s += `<text x="${px}" y="${y}" style="fill:${sel ? C.ink : C.muted};stroke:none;font:${sel ? 700 : 500} 11px Inter,sans-serif">${nm}</text>`;
        s += `<text x="${W - px}" y="${y}" text-anchor="end" style="fill:${sel ? (val > 2 ? C.crimson : C.emerald) : C.muted};stroke:none;font:700 11px JetBrains Mono,monospace">${fmtFix(val, 2)}× tok &middot; ${fmtFix(val * val, 2)}× L²</text>`;
        s += `<rect x="${px}" y="${y + 6}" width="${bw.toFixed(1)}" height="18" rx="4" fill="${C.track}"/>`;
        s += `<rect x="${px}" y="${y + 6}" width="${wBar.toFixed(1)}" height="18" rx="4" fill="${sel ? (val > 2 ? C.crimson : C.navy) : C.ghost}"/>`;
      });
      s += `<text x="${px}" y="250" style="fill:${C.muted};stroke:none;font:600 10.5px JetBrains Mono,monospace">EFFECTIVE 128K CONTEXT IN ${LANGS[langIdx].toUpperCase()}: ${fmtFix(effCtx, 1)}K EQUIVALENT ENGLISH TOKENS</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmtFix(k, 2)}× tokens`, value: k,
        tag: `${fmtFix(l2, 2)}× prefill attention · ${fmtFix(effCtx, 1)}k effective context`,
        tagCls: k <= 1.5 ? "ok" : "warn",
        insight: `${LANGS[langIdx]} on ${VOCABS[vocabIdx]} emits ${fmtFix(k, 2)}× as many tokens as English on 128k BPE—shrinking a 128k window to ${fmtFix(effCtx, 1)}k and multiplying quadratic prefill work ${fmtFix(l2, 2)}×.`,
        kv: [["API / token tax", `${fmtFix(k, 2)}×`], ["Quadratic prefill L²", `${fmtFix(l2, 2)}×`], ["Effective 128k ctx", `${fmtFix(effCtx, 1)}k`], ["Active tokenizer", VOCABS[vocabIdx]]],
      };
    },

    /* ---------- GUIDE 4: ATTENTION & KERNELS (5 LABS) ---------- */
    pairs(svg, [S]) {
      const totalPairs = (S * (S + 1)) / 2;
      const W = svg.clientWidth || 460, H = svg.clientHeight || 274, narrow = W < 400;
      const matSize = Math.min(H - 44, narrow ? 150 : 196), mx = 12, my = 30, cell = matSize / S;
      let s = "";
      s += `<defs><linearGradient id="pfade" gradientUnits="userSpaceOnUse" x1="${mx}" y1="${my}" x2="${mx + matSize}" y2="${my + matSize}"><stop stop-color="${C.navy}"/><stop offset="1" stop-color="${C.emerald}"/></linearGradient></defs>`;
      s += `<text x="${mx}" y="18" class="k" style="font-size:10.5px">Causal triangle (${S}×${S} → ${fmt(totalPairs, 0)} lit pairs)</text>`;
      s += `<rect x="${mx}" y="${my}" width="${matSize}" height="${matSize}" rx="4" fill="#F0F2EC" stroke="${C.grid}"/>`;
      for (let i = 0; i < S; i++) s += `<rect x="${mx}" y="${(my + i * cell).toFixed(1)}" width="${Math.max(1, (i + 1) * cell - 0.6).toFixed(1)}" height="${Math.max(1, cell - 0.6).toFixed(1)}" fill="url(#pfade)"/>`;
      const tile = matSize / 4;
      for (let t = 1; t < 4; t++) {
        s += `<line x1="${(mx + t * tile).toFixed(1)}" x2="${(mx + t * tile).toFixed(1)}" y1="${my}" y2="${my + matSize}" stroke="#fff" stroke-width="1.2" opacity=".75"/>`;
        s += `<line x1="${mx}" x2="${mx + matSize}" y1="${(my + t * tile).toFixed(1)}" y2="${(my + t * tile).toFixed(1)}" stroke="#fff" stroke-width="1.2" opacity=".75"/>`;
      }
      const cx0 = mx + matSize + 24;
      if (W - cx0 > 120) {
        const cr = W - 14, ct = 36, cb = H - 30;
        const X = (v) => cx0 + ((v - 4) / 60) * (cr - cx0), Y = (v) => cb - (v / 2100) * (cb - ct);
        s += `<text x="${cx0}" y="18" style="font-size:10px">O(S²) growth (4→64)</text>`;
        [0, 1000, 2000].forEach((v) => { s += `<line class="g" x1="${cx0}" x2="${cr}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}"/>`; });
        const pts = [];
        for (let k = 4; k <= 64; k += 2) pts.push([k, (k * (k + 1)) / 2]);
        s += `<path d="${pth(pts, X, Y)}" fill="none" stroke="${C.ochre}" stroke-width="2.4"/>`;
        s += `<circle cx="${X(S).toFixed(1)}" cy="${Y(totalPairs).toFixed(1)}" r="5.5" fill="${C.emerald}" stroke="#fff" stroke-width="1.5"/>`;
        s += `<text x="${cx0}" y="${cb + 16}" style="font-size:9.5px">S=4</text><text x="${cr}" y="${cb + 16}" text-anchor="end" style="font-size:9.5px">S=64</text>`;
      }
      svg.innerHTML = s;

      const dblRatio = ((2 * S + 1) * 2) / (S + 1);
      return {
        readout: `${fmt(totalPairs, 0)} pairs`, value: totalPairs,
        tag: `doubling S multiplies pairs by ${fmtFix(dblRatio, 2)}×`, tagCls: "ok",
        insight: `Row 1 sees 1 key; row ${S} sees ${S} keys. FlashAttention tiles this triangle inside on-chip SRAM so those ${fmt(totalPairs, 0)} scores never spill into HBM.`,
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

    /* ---------- GUIDE 5: POST-TRAINING & PERSONAL LLMS (5 LABS) ---------- */
    rollouts(svg, [G, Lout]) {
      const tokens = 128 * G * Lout, budget = 500000, decShare = ((2 / 0.18) / (2 / 0.18 + 6 / 0.4)) * 100;
      const W = svg.clientWidth || 460, px = 12, bw = W - px * 2, maxT = Math.max(budget * 1.25, tokens * 1.1);
      let s = "";
      s += `<text x="${px}" y="20" class="k" style="font-size:11px">Generated tokens per step (128 prompts × ${G} rollouts × ${Lout} tok)</text>`;
      const y1 = 36, bh = 32;
      s += `<rect x="${px}" y="${y1}" width="${bw.toFixed(1)}" height="${bh}" rx="6" fill="${C.track}"/>`;
      s += `<rect x="${px}" y="${y1}" width="${Math.min(bw, (tokens / maxT) * bw).toFixed(1)}" height="${bh}" rx="6" fill="${tokens <= budget ? C.emerald : C.crimson}"/>`;
      const xBud = px + (budget / maxT) * bw;
      s += `<line x1="${xBud.toFixed(1)}" x2="${xBud.toFixed(1)}" y1="${y1 - 6}" y2="${y1 + bh + 16}" stroke="${C.ochre}" stroke-width="2" stroke-dasharray="4 3"/>`;
      s += `<text x="${Math.min(W - px, xBud + 4).toFixed(1)}" y="${y1 + bh + 15}" text-anchor="${xBud > W - 110 ? "end" : "start"}" class="k" style="fill:${C.ochre};font-size:10px">500K BUDGET</text>`;
      s += `<text x="${px + 10}" y="${y1 + 20}" style="fill:#fff;stroke:none;font:700 11px JetBrains Mono,monospace">${fmt(tokens, 0)} tok</text>`;

      const y2 = 122, dW = (decShare / 100) * bw;
      s += `<text x="${px}" y="${y2 - 8}" class="k" style="font-size:11px">Modeled GPU-hour split (decode 2N @ 18% MFU vs. update 6N @ 40% MFU)</text>`;
      s += `<rect x="${px}" y="${y2}" width="${dW.toFixed(1)}" height="30" rx="6" fill="${C.navy}"/>`;
      s += `<rect x="${(px + dW + 3).toFixed(1)}" y="${y2}" width="${(bw - dW - 3).toFixed(1)}" height="30" rx="6" fill="${C.violet}"/>`;
      s += `<text x="${(px + dW / 2).toFixed(1)}" y="${y2 + 19}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10.5px JetBrains Mono,monospace">DECODE ${fmtFix(decShare, 1)}%</text>`;
      s += `<text x="${(px + dW + (bw - dW) / 2).toFixed(1)}" y="${y2 + 19}" text-anchor="middle" style="fill:#fff;stroke:none;font:700 10.5px JetBrains Mono,monospace">UPDATE ${fmtFix(100 - decShare, 1)}%</text>`;

      s += `<rect x="${px}" y="182" width="${bw.toFixed(1)}" height="64" rx="8" fill="#F5F6F0" stroke="${C.grid}"/>`;
      s += `<text x="${px + 12}" y="206" style="fill:${C.ink};stroke:none;font:700 12.5px JetBrains Mono,monospace">Across 1,000 RL steps: ${fmtFix((tokens * 1000) / 1e9, 2)}B rollout tokens</text>`;
      s += `<text x="${px + 12}" y="228" style="fill:${C.muted};stroke:none;font:500 11px Inter,sans-serif">Max group size inside 500k cap at ${Lout} tok/answer: G = ${Math.floor(budget / (128 * Lout))}</text>`;
      svg.innerHTML = s;

      return {
        readout: `${fmt(tokens, 0)} tokens`, value: tokens,
        tag: tokens <= budget ? `${fmt(budget - tokens, 0)} tokens under 500k cap` : `${fmt(tokens - budget, 0)} tokens over 500k cap`,
        tagCls: tokens <= budget ? "ok" : "warn",
        insight: `${fmt(128 * G, 0)} completions averaging ${Lout} tokens generate ${fmt(tokens, 0)} tokens for a single RL update.`,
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

      const c = chart(svg, { x0: 0, x1: 100, y0: 0, y1: 1.15, xt: [0, 25, 50, 75, 90, 100], xl: (v) => v + "%", yt: [0, 0.5, 1.0], yl: (v) => Math.round(v * 100) + "%", ml: 42, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      s += `<rect x="${c.X(3).toFixed(1)}" y="${c.m.t}" width="${(c.X(90) - c.X(3)).toFixed(1)}" height="${(c.Y(0) - c.m.t).toFixed(1)}" fill="${C.emerald}" opacity=".09"/>`;
      s += `<rect x="${c.X(90).toFixed(1)}" y="${c.m.t}" width="${(c.X(100) - c.X(90)).toFixed(1)}" height="${(c.Y(0) - c.m.t).toFixed(1)}" fill="${C.ochre}" opacity=".16"/>`;
      const pts = [];
      for (let p = 0; p <= 100; p += 1) {
        const lr = p < 3 ? p / 3 : p <= 90 ? 1.0 : Math.max(0.05, 1.0 - 0.95 * Math.sqrt((p - 90) / 10));
        pts.push([p, lr]);
      }
      s += `<path d="${pth(pts, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.8"/>`;
      s += `<text x="${c.X(46).toFixed(1)}" y="${c.Y(0.55).toFixed(1)}" text-anchor="middle" class="k" style="fill:${C.emerald};font-size:10.5px">Stage 1: Open base plateau (90%)</text>`;
      s += `<text x="${(c.X(95)).toFixed(1)}" y="${c.Y(0.22).toFixed(1)}" text-anchor="end" class="k" style="fill:${C.ochre};font-size:10px">Stage 2: paper anneal</text>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Dragon 85M WSD schedule · ${fmt(tokPerStep, 0)} tok/step · ${fmtFix(stepSec, 2)} s/step</text>`;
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

      const c = chart(svg, { x0: 1, x1: 40, y0: 0.2, y1: 2.2, xt: [1, 4, 10, 20, 30, 40], xl: (v) => v + "ep", yt: [0.5, 1.0, 1.5, 2.0], yl: (v) => v.toFixed(1), ml: 40, mr: 16, mt: 20, mb: 28 });
      let s = c.s;
      const pT = [], pW = [], pO = [];
      for (let e = 1; e <= 40; e += 1) { pT.push([e, tr(e)]); pW.push([e, valWsd(e)]); pO.push([e, Math.min(2.15, valOver(e))]); }
      s += `<path d="${pth(pT, c.X, c.Y)}" fill="none" stroke="${C.emerald}" stroke-width="2.2"/>`;
      s += `<path d="${pth(pW, c.X, c.Y)}" fill="none" stroke="${C.navy}" stroke-width="2.6"/>`;
      s += `<path d="${pth(pO, c.X, c.Y)}" fill="none" stroke="${C.crimson}" stroke-width="2.2" stroke-dasharray="5 3"/>`;
      s += `<line x1="${c.X(ep).toFixed(1)}" x2="${c.X(ep).toFixed(1)}" y1="${c.m.t}" y2="${c.Y(0.2)}" stroke="${C.muted}" stroke-dasharray="2 3"/>`;
      s += `<circle cx="${c.X(ep).toFixed(1)}" cy="${c.Y(Math.max(0.25, Math.min(2.15, bpb))).toFixed(1)}" r="6" fill="${C.ochre}" stroke="#fff" stroke-width="1.6"/>`;
      s += `<text x="${c.m.l}" y="12" style="font-size:10px">Y: Bits Per Byte (BPB) vs. X: paper epochs (WSD vs. papers-only overfit)</text>`;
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
