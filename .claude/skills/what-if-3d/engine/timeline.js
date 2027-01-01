// Script + voice timing -> shots. Shared by every engine.
import { EMOTIONS, parse, checkLine } from './acting.js';
// script lines: ep.lines[id] = 'who: {emotion} words {emotion} words'
export function line(s, ep) { let raw = ep.lines?.[s.line || s.id] ?? s.say; if (!raw || s.mute) return s; const m = raw.match(/^(\w+):\s*(.*)$/s), who = m && ep.cast[m[1]] ? m[1] : s.voice || ep.voice?.name, { say, beats } = parse(m && ep.cast[m[1]] ? m[2] : raw); if (ep.twoEmotions) checkLine(s.id, beats); const c = ep.cast[who] || {}; return { ...s, say, beats: beats?.map(b => ({ ...b, how: `Speak as ${c.role || 'a storyteller'}, ${EMOTIONS[b.emo].v}.` })), voice: who, who }; }
export const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');
function estimate(say, dur) { if (!say) return []; const w = say.split(/\s+/), L = w.map(x => x.length + 2 + (/[.,!?]$/.test(x) ? 4 : 0)), T = L.reduce((a, b) => a + b, 0); let t = 0; return w.map((x, i) => { const s = t; t += L[i] / T * dur; return { w: x, s, e: t }; }); }
export function groups(words) { const g = []; let c = []; words.forEach((w, i) => { c.push(w); const n = c.reduce((a, b) => a + b.w.length + 1, 0), nx = words[i + 1]; if (/[.!?,:;]$/.test(w.w) || c.length >= 5 || n > 22 || !nx || nx.s - w.e > .35) { g.push({ w: c, s: c[0].s, e: nx ? Math.min(nx.s, w.e + .5) : w.e + .4 }); c = []; } }); return g; }

export function buildShots(ep, timing, fps) {
    let t0 = 0; const shots = ep.shots.map((s, i) => { const tm = timing[s.id] || {}; const vo = tm.dur || (s.say ? s.say.split(/\s+/).length / 2.7 : 0), pre = s.pre ?? .12, dur = Math.round((s.dur ? Math.max(s.dur, vo ? pre + vo + .1 : 0) : pre + vo + (s.pad ?? .3)) * fps) / fps;
      const words = (tm.words || estimate(s.say, vo)).map(w => ({ w: w.w, s: w.s + pre, e: w.e + pre })); const o = { ...s, i, start: t0, dur, pre, words, amp: tm.amp || null }; if (o.beats) o.beats = o.beats.map((b, k) => ({ ...b, t: k ? (words[b.from]?.s ?? pre) - .1 : Math.max(0, pre - .45) })); t0 += dur; return o; });
    shots.forEach((s, i) => { s.inType = s.cut && s.cut !== 'cut' ? s.cut : null; s.outType = shots[i + 1]?.cut && shots[i + 1].cut !== 'cut' ? shots[i + 1].cut : null; });
  return { shots, dur: t0 };
}
