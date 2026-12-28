// 2D layer drawn over the 3D frame: captions, meter, labels, pop text, speed lines, transitions.
import { clamp, ss, ease, lerp, rng } from './toon.js';
const DISPLAY = '"Dela Gothic One", Rubik, sans-serif', TEXT = 'Rubik, sans-serif', INK = '#17131a';

export function drawOverlay(c, W, H, s) {
  const u = Math.min(W, H) / 1080, tall = H > W, o = s.ov; c.save(); c.scale(u, u); const w = W / u, h = H / u; c.lineJoin = c.lineCap = 'round'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
  const outlined = (t, x, y, size, fill, font = TEXT, weight = 900, sw = .2) => { c.font = `${weight} ${size}px ${font}`; c.lineWidth = size * sw; c.strokeStyle = INK; c.strokeText(t, x, y); c.fillStyle = fill; c.fillText(t, x, y); };

  if (o.speed > 0) { const r = rng(Math.floor(s.t * 12) + 5); c.fillStyle = `rgba(255,255,255,${.85 * o.speed})`; for (let i = 0; i < 70; i++) { const a = r() * 6.283, q = (.62 + r() * .3) + (1 - o.speed) * .4, x = w / 2, y = h / 2, R = Math.hypot(w, h) / 2, d = .004 + r() * .012; c.beginPath(); c.moveTo(x + Math.cos(a) * R * q, y + Math.sin(a) * R * q); c.lineTo(x + Math.cos(a - d) * R * 1.1, y + Math.sin(a - d) * R * 1.1); c.lineTo(x + Math.cos(a + d) * R * 1.1, y + Math.sin(a + d) * R * 1.1); c.fill(); } }
  if (o.tint) { c.fillStyle = o.tint; c.fillRect(0, 0, w, h); }
  if (o.tunnel > 0) { const R = Math.hypot(w, h) / 2, r0 = lerp(R * 1.05, 0, o.tunnel), g = c.createRadialGradient(w / 2, h / 2, r0 * .55, w / 2, h / 2, Math.max(1, r0)); g.addColorStop(0, 'rgba(10,8,14,0)'); g.addColorStop(1, 'rgba(10,8,14,1)'); c.fillStyle = g; c.fillRect(0, 0, w, h); if (o.tunnel > .97) { c.fillStyle = '#0a080e'; c.fillRect(0, 0, w, h); } }

  for (const l of o.labels) { // pinned to something in the scene
    const p = l.p, k = ease.back(clamp(l.k)); if (k <= 0 || p.z > 1) continue; const x = p.x * w, y = p.y * h, lx = x + l.dx, ly = y + l.dy; c.font = `900 46px ${TEXT}`; const tw = c.measureText(l.text).width + 48;
    c.strokeStyle = INK; c.lineWidth = 7; c.beginPath(); c.moveTo(x, y); c.lineTo(lerp(x, lx, k), lerp(y, ly, k)); c.stroke(); c.beginPath(); c.arc(x, y, 9, 0, 7); c.fillStyle = INK; c.fill();
    c.save(); c.translate(lx, ly); c.scale(k, k); c.fillStyle = INK; c.beginPath(); c.roundRect(-tw / 2 - 5, -41, tw + 10, 82, 16); c.fill(); c.fillStyle = l.color || '#fff'; c.beginPath(); c.roundRect(-tw / 2, -36, tw, 72, 12); c.fill(); c.fillStyle = INK; c.fillText(l.text, 0, 16); c.restore(); }

  if (o.meter) { // corner dial: { label, value, unit, max, k }
    const m = o.meter, k = ease.back(clamp(m.k ?? 1)), f = clamp(m.value / m.max), hot = f > .66 ? '#ff4b33' : f > .33 ? '#ffb01f' : '#38c06a'; c.save(); c.translate(w - 190, 178 + (1 - k) * -330); if (f > .6) c.translate(Math.sin(s.t * 60) * 3 * f, 0);
    c.fillStyle = INK; c.beginPath(); c.arc(0, 0, 128, 0, 7); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(0, 0, 118, 0, 7); c.fill(); c.lineCap = 'butt'; c.lineWidth = 22; c.strokeStyle = '#e4e2ea'; c.beginPath(); c.arc(0, 0, 96, Math.PI * .8, Math.PI * 2.2); c.stroke(); c.strokeStyle = hot; c.beginPath(); c.arc(0, 0, 96, Math.PI * .8, Math.PI * (.8 + 1.4 * Math.max(.02, f))); c.stroke();
    c.fillStyle = INK; const v = m.value % 1 > .04 && m.value % 1 < .96 ? m.value.toFixed(1) : Math.round(m.value).toString(); c.font = `400 ${(v + (m.unit || '')).length > 3 ? 48 : 66}px ${DISPLAY}`; c.fillText(v + (m.unit || ''), 0, 20); c.font = `700 27px ${TEXT}`; c.fillText(m.label, 0, 62); c.restore(); }

  for (const p of o.pops) { // giant word that slams in
    const a = p.t, L = p.life; if (a < 0 || a > L) continue; const k = a < .14 ? lerp(2.4, 1, ease.out(a / .14)) : 1 + .012 * Math.sin(a * 5), al = clamp(a / .05) * clamp((L - a) / .12); c.save(); c.globalAlpha = al; c.translate((p.x ?? .5) * w, (p.y ?? .3) * h); c.rotate(p.rot ?? -.05); c.scale(k, k); let z = p.size || 170; c.font = `400 ${z}px ${DISPLAY}`; z *= Math.min(1, w * .92 / c.measureText(p.text).width); outlined(p.text, 0, 0, z, p.color || '#ffe14d', DISPLAY, 400, .16); c.restore(); }

  if (s.captions && s.words.length) { // short phrase groups, current word highlighted
    const g = s.groups.find(g => s.t >= g.s - .04 && s.t < g.e + .12); if (g) { let size = 58; c.font = `900 ${size}px ${TEXT}`; const full = c.measureText(g.w.map(q => q.w).join('  ')).width; if (full > w * .9) size *= w * .9 / full; c.font = `900 ${size}px ${TEXT}`; const sp = size * .3, ws = g.w.map(q => c.measureText(q.w).width), tot = ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1); let x = w / 2 - tot / 2; c.textAlign = 'left'; const y = tall ? h * .76 : 985, pop = ease.back(clamp((s.t - g.s + .04) / .12)); c.save(); c.translate(w / 2, y); c.scale(.85 + .15 * pop, .85 + .15 * pop); c.translate(-w / 2, -y); g.w.forEach((q, i) => { const on = s.t >= q.s - .03 && s.t < (g.w[i + 1]?.s ?? 1e9) - .03; outlined(q.w, x, y, size, on ? '#ffe14d' : '#fff', TEXT, 900, .24); x += ws[i] + sp; }); c.restore(); c.textAlign = 'center'; } }

  if (o.flash > 0) { c.fillStyle = `rgba(255,255,255,${clamp(o.flash)})`; c.fillRect(0, 0, w, h); }
  if (o.invert) { c.globalCompositeOperation = 'difference'; c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.globalCompositeOperation = 'source-over'; }

  // transitions run half on each side of the cut
  const T = .22, tr = (type, k) => { // k 0..1 = how covered the frame is
    if (type === 'wipe') { const x = lerp(-w * .75, w * 1.25, k.x); c.fillStyle = INK; c.beginPath(); c.moveTo(x - w * .72, h + 20); c.lineTo(x - w * .46, -20); c.lineTo(x + w * .72, -20); c.lineTo(x + w * .46, h + 20); c.fill(); c.fillStyle = s.accent; c.beginPath(); c.moveTo(x + w * .46, h + 20); c.lineTo(x + w * .72, -20); c.lineTo(x + w * .79, -20); c.lineTo(x + w * .53, h + 20); c.fill(); }
    if (type === 'iris') { const R = Math.hypot(w, h) / 2 * (1 - k.c); c.fillStyle = INK; c.beginPath(); c.rect(0, 0, w, h); c.arc(w / 2, h / 2, Math.max(0, R), 0, 7, true); c.fill(); }
    if (type === 'flash') { c.fillStyle = `rgba(255,255,255,${k.c})`; c.fillRect(0, 0, w, h); } };
  if (s.inType && s.t < T) { const q = s.t / T; tr(s.inType, { x: .5 + q / 2, c: 1 - q }); }
  if (s.outType && s.t > s.dur - T) { const q = clamp((s.t - s.dur + T) / T); tr(s.outType, { x: q / 2, c: q }); }
  c.restore();
}
