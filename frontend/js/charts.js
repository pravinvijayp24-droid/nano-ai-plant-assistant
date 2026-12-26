/**
 * Nano AI Plant Assistant — Lightweight Offline-Ready Canvas Line Charts
 * Renders crisp dark-emerald telemetry charts with zero external CDN dependencies.
 */
(function (global) {
  function drawDualLineChart(canvasId, labels, seriesA, seriesB) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 500;
    const height = canvas.clientHeight || 220;
    canvas.width = width * dpr;
    canvas.height = height * dpr;

    const ctx = canvas.getContext("2d");
    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, width, height);

    const pad = { top: 28, right: 44, bottom: 32, left: 42 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;

    if (!labels.length) {
      ctx.fillStyle = "rgba(226,245,232,0.6)";
      ctx.font = "13px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("No sensor readings yet", width / 2, height / 2);
      return;
    }

    // Horizontal grid lines
    ctx.strokeStyle = "rgba(134, 239, 172, 0.14)";
    ctx.lineWidth = 1;
    ctx.font = "11px Inter, sans-serif";
    for (let i = 0; i <= 4; i++) {
      const y = pad.top + (ch / 4) * i;
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(width - pad.right, y);
      ctx.stroke();

      const valA = seriesA.max - ((seriesA.max - seriesA.min) / 4) * i;
      ctx.fillStyle = "rgba(196, 226, 206, 0.65)";
      ctx.textAlign = "right";
      ctx.fillText(`${valA.toFixed(seriesA.decimals || 0)}`, pad.left - 8, y + 4);

      if (seriesB) {
        const valB = seriesB.max - ((seriesB.max - seriesB.min) / 4) * i;
        ctx.textAlign = "left";
        ctx.fillStyle = seriesB.color;
        ctx.fillText(`${valB.toFixed(seriesB.decimals || 0)}`, width - pad.right + 8, y + 4);
      }
    }

    // X-axis labels
    ctx.fillStyle = "rgba(196, 226, 206, 0.68)";
    ctx.textAlign = "center";
    const stepX = labels.length > 1 ? cw / (labels.length - 1) : cw;
    const labelEvery = Math.max(1, Math.ceil(labels.length / 7));
    labels.forEach((lbl, idx) => {
      if (idx % labelEvery === 0 || idx === labels.length - 1) {
        const x = pad.left + (labels.length > 1 ? stepX * idx : cw / 2);
        ctx.fillText(lbl, x, height - 10);
      }
    });

    function plotSeries(series) {
      const pts = series.values.map((v, idx) => {
        const x = pad.left + (labels.length > 1 ? stepX * idx : cw / 2);
        const norm = (v - series.min) / Math.max(series.max - series.min, 0.0001);
        const clamped = Math.max(0, Math.min(1, norm));
        const y = pad.top + ch - clamped * ch;
        return { x, y };
      });

      // Soft area fill under primary series
      if (series.fill) {
        const grad = ctx.createLinearGradient(0, pad.top, 0, pad.top + ch);
        grad.addColorStop(0, series.fill);
        grad.addColorStop(1, "rgba(0,0,0,0)");
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pad.top + ch);
        pts.forEach((p) => ctx.lineTo(p.x, p.y));
        ctx.lineTo(pts[pts.length - 1].x, pad.top + ch);
        ctx.closePath();
        ctx.fillStyle = grad;
        ctx.fill();
      }

      // Line stroke
      ctx.beginPath();
      pts.forEach((p, idx) => (idx === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
      ctx.strokeStyle = series.color;
      ctx.lineWidth = 2.4;
      ctx.lineJoin = "round";
      ctx.lineCap = "round";
      ctx.stroke();

      // Points
      pts.forEach((p) => {
        ctx.beginPath();
        ctx.arc(p.x, p.y, 3.2, 0, Math.PI * 2);
        ctx.fillStyle = "#06160e";
        ctx.fill();
        ctx.strokeStyle = series.color;
        ctx.lineWidth = 2;
        ctx.stroke();
      });
    }

    plotSeries(seriesA);
    if (seriesB) plotSeries(seriesB);

    // Legend top-left
    let lx = pad.left;
    [seriesA, seriesB].filter(Boolean).forEach((s) => {
      ctx.fillStyle = s.color;
      ctx.fillRect(lx, 8, 12, 4);
      ctx.fillStyle = "rgba(232, 248, 236, 0.88)";
      ctx.textAlign = "left";
      ctx.fillText(s.label, lx + 17, 14);
      lx += ctx.measureText(s.label).width + 38;
    });
  }

  global.NanoCharts = { drawDualLineChart };
})(window);
