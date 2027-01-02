import * as Q from './lib.js';
const { register, place, act, fly, prop3 } = Q;
const L = [['den', 'night'], ['class', 'day'], ['shop', 'night'], ['platform', 'dawn'], ['between', 'between'], ['yard', 'day'], ['inbus', 'rain'], ['ward', 'rain']];
const sh = k => T => { const n = Math.floor(T.t) % 2, [s, h] = L[k]; fly([[0, [{ x: 2000, y: 560, z: .92 }, { x: 2000, y: 540, z: 1.5, yaw: .5, pitch: .05 }][n]]], { hand: 0 }); place(s, h); if (s === 'platform') prop3('train', { x: 0 }); if (s === 'yard' ) Q.tag('whole'); act('hero', { x: 2000, pose: 'hips', face: 'happy' }); };
register(Object.fromEntries(['k24', 'k20', 'k19', 'k15', 'k12', 'k18', 'j22', 'k2'].map((id, i) => [id, sh(i)])));
