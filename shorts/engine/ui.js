// 2D graphics drawn over the 3D frame: labels, stamps, arrows, meters, speed lines.
const c01 = x => Math.min(1, Math.max(0, x));
export function makeUI(g, cam, t) {
  const W = 1080, H = 1920, pop = (a, d = .18) => { const k = c01((t - a) / d) - 1; return t < a ? 0 : 1 + 2.7 * k * k * k + 1.7 * k * k; };
  const at = (x, y, s, r, f) => { if (s <= 0) return; g.save(); g.translate(x, y); g.rotate(r); g.scale(s, s); f(); g.restore(); };
  const rr = (x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
  const u = {
    t, W, H, pop, draw: f => { g.save(); f(g, at); g.restore(); },
    P: v => { const p = cam.position.clone().set(...v).project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H]; },
    on: (a, b, f) => { if (t >= a && t < b) f(t - a, (t - a) / (b - a)); },
    // comic stamp: big coloured word at an angle
    stamp(text, x, y, a, b, { color = '#ffd23c', size = 150, rot = -.09 } = {}) {
      if (t < a || t >= b) return; const s = pop(a, .16) * (t > b - .1 ? c01((b - t) / .1) : 1);
      at(x, y, s, rot, () => { g.font = size + 'px Cap'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.letterSpacing = '-3px';
        g.strokeStyle = '#0c0a12'; g.lineWidth = size * .24; g.strokeText(text, 0, 8); g.strokeStyle = '#fff'; g.lineWidth = size * .1; g.strokeText(text, 0, 0); g.fillStyle = color; g.fillText(text, 0, 0); });
    },
    // rounded label, optionally with a line to a 3D point
    tag(text, x, y, a, b, { color = '#fff', bg = '#15121f', to = null, size = 54 } = {}) {
      if (t < a || t >= b) return; const s = pop(a);
      if (to) { const p = u.P(to), k = c01((t - a) / .2); g.save(); g.lineCap = 'round'; for (const [c, w] of [['#0c0a12', 18], [color, 8]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (p[0] - x) * k, y + (p[1] - y) * k); g.stroke(); } g.fillStyle = color; g.strokeStyle = '#0c0a12'; g.lineWidth = 5; g.beginPath(); g.arc(p[0], p[1], 15 * k, 0, 7); g.fill(); g.stroke(); g.restore(); }
      at(x, y, s, 0, () => { g.font = size + 'px Cap'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '-1px'; const w = g.measureText(text).width + size * 1.1, h = size * 1.7; rr(-w / 2, -h / 2, w, h, size * .42); g.fillStyle = bg; g.fill(); g.strokeStyle = color; g.lineWidth = 7; g.stroke(); g.fillStyle = color; g.fillText(text, 0, 4); });
    },
    mark(ok, x, y, a, b, s = 1) {
      if (t < a || t >= b) return; at(x, y, pop(a, .16) * s, ok ? 0 : .06, () => { g.lineCap = g.lineJoin = 'round'; for (const [c, w] of [['#0c0a12', 74], [ok ? '#3ee06a' : '#ff3b3b', 44]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); if (ok) { g.moveTo(-95, 5); g.lineTo(-25, 75); g.lineTo(105, -80); } else { g.moveTo(-85, -85); g.lineTo(85, 85); g.moveTo(85, -85); g.lineTo(-85, 85); } g.stroke(); } });
    },
    impact(x, y, a, r = 260, color = '#ffd23c', d = .3) {
      if (t < a || t > a + d) return; const s = pop(a, .1); at(x, y, s, a * 9 % 1, () => { for (const [q, c] of [[1.12, '#0c0a12'], [1, color], [.62, '#fff']]) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 22; i++) { const R = r * q * (i % 2 ? .52 : 1 - .22 * ((i * 7) % 5) / 5), an = i / 22 * Math.PI * 2; g.lineTo(Math.cos(an) * R, Math.sin(an) * R); } g.closePath(); g.fill(); } });
    },
    speed(a, b, color = 'rgba(255,255,255,.75)', cx = W / 2, cy = H * .42) {
      if (t < a || t >= b) return; g.save(); g.fillStyle = color; const f = Math.floor(t * 20); for (let i = 0; i < 46; i++) { const h = Math.sin(i * 127.1 + f * 31.7) * 43758.5, q = h - Math.floor(h), an = (i + q) / 46 * Math.PI * 2, r0 = 540 + q * 330, c = Math.cos(an), s = Math.sin(an); g.beginPath(); g.moveTo(cx + c * r0, cy + s * r0 * 1.25); g.lineTo(cx + c * 1900 - s * 16, cy + s * 1900 + c * 16); g.lineTo(cx + c * 1900 + s * 16, cy + s * 1900 - c * 16); g.fill(); } g.restore();
    },
    flash(a, d = .14, c = '255,255,255', k = .8) { if (t >= a && t < a + d) { g.fillStyle = `rgba(${c},${k * (1 - (t - a) / d)})`; g.fillRect(0, 0, W, H); } },
    tint(c) { g.fillStyle = c; g.fillRect(0, 0, W, H); },
    // half-circle gauge, v in 0..1, red from `red`
    gauge(x, y, v, a, b, { label = '', red = .7, r = 170 } = {}) {
      if (t < a || t >= b) return; at(x, y, pop(a), 0, () => { g.fillStyle = '#15121f'; g.strokeStyle = '#fff'; g.lineWidth = 8; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.stroke(); const A = q => Math.PI * (.8 + 1.4 * q); g.lineWidth = 26; for (const [p, q, c] of [[0, red, '#3ee06a'], [red, 1, '#ff3b3b']]) { g.strokeStyle = c; g.beginPath(); g.arc(0, 0, r * .74, A(p), A(q)); g.stroke(); } g.strokeStyle = '#fff'; g.lineCap = 'round'; g.lineWidth = 13; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(A(v)) * r * .62, Math.sin(A(v)) * r * .62); g.stroke(); g.fillStyle = '#fff'; g.font = r * .24 + 'px Cap'; g.textAlign = 'center'; g.fillText(label, 0, r * .62); });
    },
  };
  return u;
}
