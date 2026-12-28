import * as THREE from 'three';
import * as K from './toon.js'; import * as PR from './props.js'; import { buildWorld } from './world.js'; import { buildCharacter, PRESETS } from './character.js'; import { POSES, FACES, blend } from './poses.js'; import { drawOverlay } from './overlay.js'; import { Post, GRADES } from './post.js'; import * as FX from './fxsaga.js'; import { Fight, cuts, FCAM } from './fight.js'; import { PRESET } from './preset.js'; import * as SETS from './sets.js';
const { clamp, lerp, ease, ss, wob } = K;

export class Player {
  constructor(canvas, ep, timing = {}, host = null, size) {
    ep = { ...(PRESET[ep.preset] || {}), ...ep }; this.ep = ep; this.fps = ep.fps || 24; [this.W, this.H] = size || ep.size || [1920, 1080]; this.canvas = canvas; canvas.width = this.W; canvas.height = this.H; this.c2 = canvas.getContext('2d', { alpha: false });
    this.gl = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); this.gl.setPixelRatio(1); this.gl.setSize(this.W, this.H, false); this.gl.shadowMap.enabled = true; this.gl.shadowMap.type = THREE.PCFShadowMap; K.inkUniforms.uRes.value.set(this.W, this.H);
    if (ep.preset) { this.gl.autoClear = true; this.post = new Post(this.gl, this.W, this.H); }
    this.cam = new THREE.PerspectiveCamera(35, this.W / this.H, .08, 900); this.worlds = new Map(); this.stages = new Map(); this.hostCfg = host || (typeof ep.host === 'string' ? PRESETS[ep.host] : ep.host) || {};
    let t0 = 0; this.shots = ep.shots.map((s, i) => { const tm = timing[s.id] || {}; const vo = tm.dur || (s.say ? s.say.split(/\s+/).length / 2.7 : 0), pre = s.pre ?? .12, dur = Math.round((s.dur ? Math.max(s.dur, vo ? pre + vo + .1 : 0) : pre + vo + (s.pad ?? .3)) * this.fps) / this.fps;
      const words = (tm.words || estimate(s.say, vo)).map(w => ({ w: w.w, s: w.s + pre, e: w.e + pre })); const o = { ...s, i, start: t0, dur, pre, words, amp: tm.amp || null }; t0 += dur; return o; });
    this.shots.forEach((s, i) => { s.inType = s.cut && s.cut !== 'cut' ? s.cut : null; s.outType = this.shots[i + 1]?.cut && this.shots[i + 1].cut !== 'cut' ? this.shots[i + 1].cut : null; });
    this.dur = t0;
  }
  world(def) { const d = typeof def === 'string' ? { kind: def } : def || { kind: 'meadow' }, k = JSON.stringify(d); if (!this.worlds.has(k)) this.worlds.set(k, buildWorld(d.kind, d)); return this.worlds.get(k); }
  async stage(i) {
    if (this.stages.has(i)) return this.stages.get(i); const sh = this.shots[i], scene = new THREE.Scene(), actors = new THREE.Group(); scene.add(actors); const P = this;
    const s = { shot: sh, scene, actors, world: this.world(sh.world || this.ep.world), dur: sh.dur, H: this.hostCfg.height || 1, portrait: this.H > this.W, words: sh.words, groups: groups(sh.words), captions: sh.captions ?? this.ep.captions ?? true, accent: this.ep.accent || '#ff5a36', inType: sh.inType, outType: sh.outType, wait: [], THREE, ...K, ...PR, ...FX, ...SETS, POSE: POSES, FACE: FACES, blend, ep: this.ep, letterbox: sh.letterbox ?? this.ep.letterbox, capStyle: sh.capStyle || this.ep.capStyle, speaker: (this.ep.cast || {})[sh.voice] || sh.speaker, late: [],
      impact(mode, p) { s.fx.impact = mode; s.hideWorld = true; s.ov.impact = { mode, p }; },
      add(o, x = 0, y = 0, z = 0, ry = 0) { o.position.set(x, y, z); if (ry) o.rotation.y = ry; actors.add(o); if (o.ready) s.wait.push(o.ready); return o; },
      cast(cfg) { const r = buildCharacter(typeof cfg === 'string' ? PRESETS[cfg] : cfg); actors.add(r.group); return r; },
      // time a word is spoken in this shot: s.at('gravity') or s.at('gravity', 2) for the 2nd time
      at(w, n = 1) { if (typeof w === 'number') return w; const q = norm(w); let k = 0; for (const x of s.words) if (norm(x.w).startsWith(q) && ++k === n) return x.s; console.warn(`[${sh.id}] word not found: ${w}`); return 0; },
      act(rig, beats, over = {}, t = s.t) { // [[time|'word', pose, face, overrides, blendTime]]
        let p = null; const val = b => { const f = POSES[b[1]]; if (!f) throw new Error(`Unknown pose "${b[1]}"`); return { ...f(t, b[3]?.speed ?? 1), ...(FACES[b[2]] || {}), ...(typeof b[3] === 'function' ? b[3](t - s.at(b[0])) : b[3]) }; };
        for (const b of beats) { const a = s.at(b[0]); if (!p) { p = val(b); continue; } if (t < a) break; p = blend(p, val(b), ease.io(clamp((t - a) / (b[4] ?? .22)))); }
        p = { ...p, ...over }; if (rig.talking) p.mouth = Math.max(p.mouth, s.amp * .8); rig.pose(p, t); return p; },
      follow: (obj, off = [0, 0, 0]) => obj.localToWorld(new THREE.Vector3(...off)),
      hit(a, power = 1, flash = true) { a = s.at(a); const d = s.t - a; if (d >= 0) { s.shake += power * .16 * Math.exp(-d * 6); if (flash && d < 1.01 / P.fps) s.ov.invert = true; else if (flash && d < 3.01 / P.fps) s.ov.flash = Math.max(s.ov.flash, .55); } return d; },
      label(text, pos, a = 0, o = {}) { a = s.at(a); const d = s.t - a; if (d > 0 && d < (o.life || 99)) s._labels.push({ text, pos, k: d / .2, dx: o.dx ?? 220, dy: o.dy ?? -140, color: o.color }); },
      pop(text, a, o = {}) { s.ov.pops.push({ text, t: s.t - s.at(a), life: o.life || 1.2, ...o }); },
      meter(label, value, max, o = {}) { s.ov.meter = { label, value, max, k: s.ep.meterIn === false ? 1 : 1, ...o }; },
    };     s.host = sh.noHost ? null : buildCharacter({ ...this.hostCfg, ...(sh.host || {}) }); if (s.host) actors.add(s.host.group);
    s.t = 0; s.shake = 0; s.fx = {}; s.ov = blank(); s._labels = []; sh.setup?.(s); await Promise.all(s.wait); this.stages.set(i, s); if (this.stages.size > 6) this.stages.delete(this.stages.keys().next().value); return s;
  }
  locate(t) { let i = this.shots.findIndex(s => t < s.start + s.dur - 1e-6); if (i < 0) i = this.shots.length - 1; return i; }
  async draw(i, t) {
    const s = await this.stage(i), sh = s.shot, p = clamp(t / sh.dur); s.t = t; s.p = p; s.shake = sh.shake || 0; s.ov = blank(); s.fx = {}; s.hideWorld = false; s.frozen = false; s._labels = []; s.amp = sh.amp ? sh.amp[Math.min(sh.amp.length - 1, Math.max(0, Math.floor((t - sh.pre) * 24)))] || 0 : 0; if (t < sh.pre) s.amp = 0;
    const w = s.world; if (w.group.parent !== s.scene) s.scene.add(w.group); for (let k = 0; k < 4; k++) w.dent(0, 0, 0, 0, k);
    s.host && s.host.pose(POSES.idle(t), t); sh.play?.(s, t, p); s.actors.updateMatrixWorld(true);
    const c = typeof sh.cam === 'function' ? sh.cam(t, p, s) : sh.cam || {}, pos = new THREE.Vector3(...(c.pos || [0, 1.4, 5])), look = new THREE.Vector3(...(c.look || [0, 1.1, 0]));
    if (c.fit && s.host) { const k = 1 + (s.host.cfg.height - 1) * c.fit; pos.multiplyScalar(k); look.multiplyScalar(k); } // frame the host whatever his height
    const drift = c.drift ?? .018, d = pos.distanceTo(look); look.x += wob(sh.start + t, 1) * drift * d * .3; look.y += wob(sh.start + t, 2) * drift * d * .25; if (s.shake) { const k = s.shake * (c.shakeScale ?? 1) * d * .16; look.x += Math.sin(t * 97) * k; look.y += Math.cos(t * 113) * k; pos.y += Math.sin(t * 131) * k * .4; }
    this.cam.position.copy(pos); this.cam.up.set(Math.sin(c.roll || 0), Math.cos(c.roll || 0), 0); if (this.cam.fov !== (c.fov || 35)) { this.cam.fov = c.fov || 35; } this.cam.updateProjectionMatrix(); this.cam.lookAt(look); this.cam.updateMatrixWorld(); s.actors.traverse(o => o.visible && o.late?.(this.cam)); for (const f of s.late) f(this.cam);
    w.update(sh.start + t, c.focus ? new THREE.Vector3(...c.focus) : look.clone().setY(0)); for (const l of s._labels) { const q = new THREE.Vector3(...(Array.isArray(l.pos) ? l.pos : l.pos.toArray())).project(this.cam); s.ov.labels.push({ ...l, p: { x: q.x * .5 + .5, y: .5 - q.y * .5, z: q.z } }); }
    const PJ = v => { const q = (Array.isArray(v) ? new THREE.Vector3(...v) : v.clone()).project(this.cam); return { x: q.x * .5 + .5, y: .5 - q.y * .5 }; }; if (s.ov.impact?.p) s.ov.impact.s = PJ(s.ov.impact.p); if (s.ov.burst?.p) s.ov.burst.s = PJ(s.ov.burst.p); for (const h of s.ov.huds) h.s = PJ(h.p);
    if (this.post) { w.group.visible = !s.hideWorld; const im = s.fx.impact, vis = []; if (im) { s.scene.background = new THREE.Color('#ffffff'); s.actors.traverse(o => { if (o.visible && (o.late || o.userData.noImpact)) { o.visible = false; vis.push(o); } }); } else s.scene.background = null; if (s.hideWorld) { s.actors.traverse(o => { if (o.visible && o.userData.set) { o.visible = false; vis.push(o); } }); w.group.visible = true; for (const c of w.group.children) { c.userData.v = c.visible; c.visible = !!c.isLight; } } const g = { ...(GRADES[s.grade || sh.grade || this.ep.grade] || {}) }; if (s.fx.ctrP) { const q = PJ(s.fx.ctrP); s.fx.ctr = [q.x, 1 - q.y]; } this.post.render(s.scene, this.cam, g, { ...s.fx, time: sh.start + t }); if (s.hideWorld) for (const c of w.group.children) c.visible = c.userData.v; for (const o of vis) o.visible = true; w.group.visible = true; } else this.gl.render(s.scene, this.cam);
    this.c2.drawImage(this.gl.domElement, 0, 0, this.W, this.H); drawOverlay(this.c2, this.W, this.H, s);
  }
  async cues() { const out = []; this.hush = {}; for (const sh of this.shots) { const s = await this.stage(sh.i); if (s.f?.stops) this.hush[sh.i] = s.f.stops.filter(e => e.big).map(e => [sh.start + s.f.real(e.f), e.freeze / this.fps]); if (sh.cut === 'wipe') out.push([Math.max(0, sh.start - .2), 'whoosh', .5]); for (const [a, name, g = 1] of (typeof sh.sfx === 'function' ? sh.sfx(s) : sh.sfx) || []) out.push([sh.start + s.at(a), name, g]); } return { dur: this.dur, score: this.ep.score || null, cues: out.sort((a, b) => a[0] - b[0]), shots: this.shots.map(s => ({ id: s.id, start: s.start, dur: s.dur, pre: s.pre, mood: s.mood || null, amb: s.amb || null, fx: s.fx || null, hush: this.hush[s.i] || [] })) }; }
}
const blank = () => ({ speed: 0, tunnel: 0, flash: 0, invert: false, labels: [], pops: [], huds: [], meter: null, tint: null });
const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
function estimate(say, dur) { if (!say) return []; const w = say.split(/\s+/), L = w.map(x => x.length + 2 + (/[.,!?]$/.test(x) ? 4 : 0)), T = L.reduce((a, b) => a + b, 0); let t = 0; return w.map((x, i) => { const s = t; t += L[i] / T * dur; return { w: x, s, e: t }; }); }
function groups(words) { const g = []; let c = []; words.forEach((w, i) => { c.push(w); const n = c.reduce((a, b) => a + b.w.length + 1, 0), nx = words[i + 1]; if (/[.!?,:;]$/.test(w.w) || c.length >= 5 || n > 22 || !nx || nx.s - w.e > .35) { g.push({ w: c, s: c[0].s, e: nx ? Math.min(nx.s, w.e + .5) : w.e + .4 }); c = []; } }); return g; }

// Camera moves for the shot's `cam`
const L3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
export const move = ({ from, to = from, look = [0, 1.1, 0], lookTo = look, fov = 35, fovTo = fov, ease: e = 'io', roll = 0, rollTo = roll, ...r }) => (t, p) => { const k = typeof e === 'function' ? e(p) : e === 'linear' ? p : ease[e](p); return { ...r, pos: L3(from, to, k), look: L3(look, lookTo, k), fov: lerp(fov, fovTo, k), roll: lerp(roll, rollTo, k) }; };
export const orbit = ({ r = 5, h = 1.6, a0 = -.4, a1 = .4, look = [0, 1.1, 0], fov = 35, ...o }) => (t, p) => { const a = lerp(a0, a1, p); return { ...o, pos: [look[0] + Math.sin(a) * r, h, look[2] + Math.cos(a) * r], look, fov }; };
export { ease, lerp, clamp, ss, wob };
export { levelCard, fightShot, dark } from './templates.js'; export { Fight, cuts, FCAM, RULES, FP } from './fight.js';
