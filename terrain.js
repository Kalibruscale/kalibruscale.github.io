// An illustrative loss-landscape surface rendered at the screen's pixel density,
// tuned to the dark blueprint hero palette (#7BAAF0 sky -> #53C99B emerald + #F39C4B ridge accents).
(() => {
  const canvas = document.getElementById("landscape");
  const ctx = canvas.getContext("2d");
  function draw() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(2.5, window.devicePixelRatio || 1);
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    ctx.scale((w * dpr) / 920, (h * dpr) / 540);
    // Interpolate blueprint sky (#7BAAF0) -> blueprint emerald (#53C99B).
    const color = (u, t) => {
      const f = Math.min(1, Math.max(0, (u - 0.33) * 1.52 + 0.21 * Math.sin(5 * t)));
      return [Math.round(123 - 40 * f), Math.round(170 + 31 * f), Math.round(240 - 85 * f)].join(",");
    };
    let seed = 37;
    const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 740; i++) {
      const x = rand() * 920,
        y = rand() * 540;
      ctx.fillStyle = "rgba(" + color(x / 920, 0) + "," + rand() ** 3 * 0.45 + ")";
      ctx.fillRect(x, y, 1.4, 1.4);
    }
    for (let xi = 0, x = 68; x < 920; x += 108, xi++)
      for (let yi = 0, y = 58; y < 540; y += 108, yi++) {
        ctx.fillStyle = (xi + yi) % 4 === 1 ? "rgba(243,156,75,.34)" : "rgba(123,170,240,.28)";
        ctx.fillRect(x - 3, y, 7, 1);
        ctx.fillRect(x, y - 3, 1, 7);
      }
    const peak = (x, t, c, d, a, b) => Math.exp(-(((x - c) / a) ** 2 + ((t - d) / b) ** 2));
    function point(u, t) {
      const x = u + 0.19 * (t - 0.5);
      const z =
        223 * peak(x, t, 0.646 + 0.13 * (t - 0.38), 0.38, 0.135, 0.32) +
        112 * peak(x, t, 0.338 - 0.3 * (t - 0.51), 0.51, 0.122, 0.34) +
        102 * peak(x, t, 0.9, 0.68, 0.152, 0.31) -
        98 * peak(x, t, 0.54, 0.76, 0.171, 0.25) +
        25 * Math.sin(13 * x + 6 * t) * Math.cos(8 * t - 2 * x);
      return [920 * x, 225 + t * 207 - z, z];
    }
    // Connect the samples into a fine blueprint mesh and accent high ridge crests in warm amber.
    ctx.globalCompositeOperation = "lighter";
    const rows = 86,
      cols = 164;
    for (let j = 0; j <= rows; j++) {
      const t = j / rows;
      const a = 0.16 + 0.84 * Math.sin(Math.PI * t) ** 0.72;
      const line = ctx.createLinearGradient(0, 0, 920, 0);
      for (let k = 0; k <= 8; k++) line.addColorStop(k / 8, "rgba(" + color(k / 8, t) + "," + 0.29 * a + ")");
      ctx.strokeStyle = line;
      ctx.lineWidth = 0.68;
      ctx.beginPath();
      for (let i = -16; i <= cols + 16; i++) {
        const u = i / cols;
        const [x, y] = point(u, t);
        ctx.lineTo(x, y);
      }
      ctx.stroke();
      for (let i = -16; i <= cols + 16; i++) {
        const u = i / cols,
          [x, y, z] = point(u, t);
        const major = i % 4 === 0 && j % 4 === 0;
        const ridge = major && z > 155;
        const c = ridge ? "243,156,75" : color(x / 920, t);
        const r = 0.64 + 0.64 * t + (major ? 0.4 : 0) + (ridge ? 0.25 : 0);
        ctx.fillStyle = "rgba(" + c + "," + (ridge ? 0.84 : 0.7) * a + ")";
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
        if (j < rows && i % 2 === 0) {
          const [nx, ny] = point(u, (j + 1) / rows);
          ctx.strokeStyle = "rgba(" + color(x / 920, t) + "," + 0.16 * a + ")";
          ctx.lineWidth = 0.6;
          ctx.beginPath();
          ctx.moveTo(x, y);
          ctx.lineTo(nx, ny);
          ctx.stroke();
        }
      }
    }
    ctx.globalCompositeOperation = "source-over";
  }
  new ResizeObserver(draw).observe(canvas);
})();
