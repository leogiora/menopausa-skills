// Paste into mcp__Claude_Browser__javascript_tool on a public Reel page
// (https://www.instagram.com/menopausa.cancelada/reel/<id>/). No login, no download.
// Step 1: run this whole file -> starts the cut scan (0.1 s steps, ~2-4 min per reel).
// Step 2: poll `({p:window.cutProgress, done:window.cutDone})`.
// Step 3: `await window.report()` -> JSON {id, meta, diffs, img}. The result is too big for
//         the tool, so the harness saves it to a file: run decode_report.py on that file.
// Audio: the IG page hands out silent samples to WebAudio (cross-origin). Do not try to bypass it.

window.cutScan = async function (step) {
  const v = document.querySelector('video'); v.muted = true; v.pause();
  const W = 36, H = 64, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d', { willReadFrequently: true });
  // timeout: some seeks never fire 'seeked' when the buffer stalls
  const seek = t => new Promise(res => { const f = () => { v.removeEventListener('seeked', f); clearTimeout(to); res(); }; const to = setTimeout(() => { v.removeEventListener('seeked', f); res(); }, 4000); v.addEventListener('seeked', f); v.currentTime = t; });
  let prev = null; const diffs = []; const dur = v.duration;
  for (let t = 0.05; t < dur - 0.05; t += step) { // start at 0.05: seeking to the current time (0) never fires 'seeked'
    await seek(t); g.drawImage(v, 0, 0, W, H);
    const d = g.getImageData(0, 0, W, H).data, gray = new Float32Array(W * H);
    for (let i = 0; i < W * H; i++) gray[i] = (d[i * 4] + d[i * 4 + 1] + d[i * 4 + 2]) / 3;
    if (prev) { let s = 0; for (let i = 0; i < gray.length; i++) s += Math.abs(gray[i] - prev[i]); diffs.push([t, s / gray.length]); }
    prev = gray; window.cutProgress = t / dur;
  }
  window.cutDiffs = diffs; window.cutDone = true;
};

// 18-frame contact sheet with timecodes + metadata + diff series.
window.report = async function (times) {
  const v = document.querySelector('video'); v.pause();
  const seek = t => new Promise(res => { const f = () => { v.removeEventListener('seeked', f); res(); }; v.addEventListener('seeked', f); v.currentTime = t + 0.001; });
  const dur = v.duration, n = 18;
  times = times || [...Array(n)].map((_, i) => +(0.3 + i * (dur - 0.6) / (n - 1)).toFixed(1));
  const o = document.createElement('canvas'), cols = 9, w = 110, h = 196;
  o.width = cols * w; o.height = Math.ceil(times.length / cols) * (h + 14);
  const g = o.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, o.width, o.height); g.font = 'bold 11px sans-serif';
  for (let i = 0; i < times.length; i++) {
    await seek(Math.min(times[i], dur - 0.1));
    const x = (i % cols) * w, y = Math.floor(i / cols) * (h + 14);
    g.drawImage(v, x, y + 14, w - 2, h); g.fillStyle = '#ff0'; g.fillText(times[i] + 's', x + 2, y + 11);
  }
  const id = location.pathname.split('/').filter(Boolean).pop();
  return JSON.stringify({
    id, meta: { dur, url: location.href, og: (document.querySelector('meta[property="og:description"]') || {}).content },
    diffs: (window.cutDiffs || []).map(x => x[0].toFixed(2) + ':' + x[1].toFixed(1)).join(' '),
    img: o.toDataURL('image/jpeg', 0.75)
  });
};

// Typography zoom: a few frames at 270x480 to read caption style (returns a bare dataURL).
window.zoom = async function (times) {
  const v = document.querySelector('video'); v.pause();
  const seek = t => new Promise(res => { const f = () => { v.removeEventListener('seeked', f); res(); }; v.addEventListener('seeked', f); v.currentTime = t + 0.001; });
  const o = document.createElement('canvas'), w = 270, h = 480; o.width = times.length * w; o.height = h;
  const g = o.getContext('2d');
  for (let i = 0; i < times.length; i++) { await seek(times[i]); g.drawImage(v, i * w, 0, w - 2, h); }
  return o.toDataURL('image/jpeg', 0.8);
};

window.cutDone = false;
setTimeout(() => { const v = document.querySelector('video'); if (v && v.duration < 400) window.cutScan(0.1); }, 1500); // skip lives (hours long)
'scan scheduled';
