// Ink-and-watercolour 3D look: lit scene -> outline pass -> captions. Deterministic: draw(t) for any t.
import * as THREE from 'three';
export { THREE };
export const W = 1080, H = 1920;
let nextId = 1;
const NOISE = `
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
  mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .55*n3(p)+.3*n3(p*2.3+7.)+.15*n3(p*5.1+3.);}`;

// opts: map, flat (unlit), blot (watercolour strength), scale (blotch size), side
export function mat(color, o = {}) {
  const { map = null, flat = false, blot = .3, scale = 1.6, side = THREE.FrontSide } = o;
  const m = new (flat ? THREE.MeshBasicMaterial : THREE.MeshLambertMaterial)({ color, map, side });
  const id = (nextId++ * 7) % 251 + 1;
  m.onBeforeCompile = s => {
    s.uniforms.uId = { value: id }; s.uniforms.uB = { value: blot }; s.uniforms.uS = { value: scale };
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOP; varying float vVD;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvOP=position; vVD=-mvPosition.z;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
layout(location = 1) out highp vec4 gInfo; uniform float uId,uB,uS; varying vec3 vOP; varying float vVD;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
diffuseColor.rgb *= 1. + uB*(fbm(vOP*uS+uId)-.5)*1.7;`)
      .replace('#include <dithering_fragment>', `#include <dithering_fragment>
gInfo = vec4(${flat ? 'vec2(0.)' : 'normalize(vNormal).xy'}, uId, vVD);`);
  };
  m.customProgramCacheKey = () => 'ink' + flat;
  return m;
}

export function canvasTex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t;
}
let seed = 7; export const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const planks = (base, line, n, rx, ry) => canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h); const s = h / n;
  for (let i = 0; i < n; i++) {
    g.fillStyle = `rgba(${rnd() > .5 ? '255,255,255' : '40,20,0'},${rnd() * .09})`; g.fillRect(0, i * s, w, s);
    g.strokeStyle = line; g.globalAlpha = .22; g.lineWidth = 1;
    for (let k = 0; k < 4; k++) { const y = (i + rnd()) * s; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * .3, y + 6, w * .6, y - 6, w, y); g.stroke(); }
    g.globalAlpha = 1; g.lineWidth = 3; g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke();
  }
}, rx, ry);

export function mesh(geo, material, x = 0, y = 0, z = 0, parent) {
  const m = new THREE.Mesh(geo, material); m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true; parent?.add(m); return m;
}
export const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
export const cyl = (r, h, r2 = r, s = 40) => new THREE.CylinderGeometry(r2, r, h, s);
export function lights(scene, x, y, z, span = 8, warm = 0xfff0d8) {
  scene.add(new THREE.HemisphereLight(0xfdf6ea, 0xa89a8c, 2.0));
  const d = new THREE.DirectionalLight(warm, 2.1); d.position.set(x, y, z); d.castShadow = true;
  Object.assign(d.shadow.camera, { left: -span, right: span, top: span, bottom: -span, near: .5, far: 60 });
  d.shadow.mapSize.set(2048, 2048); d.shadow.bias = -.0006; d.shadow.normalBias = .02; d.shadow.radius = 5;
  scene.add(d, d.target); return d;
}
// easing
export const clamp = x => Math.min(1, Math.max(0, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const seg = (t, a, b) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
export const back = (t, a, b) => { const k = clamp((t - a) / (b - a)) - 1; return 1 + 2.4 * k * k * k + 1.4 * k * k; };
export const drop = (t, a, d) => { let k = clamp((t - a) / d); return k < .6 ? (k / .6) ** 2 : 1 - .16 * Math.sin((k - .6) / .4 * Math.PI); };

export async function start(episode, timing, fontB64) {
  const f = new FontFace('Cap', `url(data:font/woff2;base64,${fontB64})`); await f.load(); document.fonts.add(f);
  const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
  r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
  const rt = new THREE.WebGLRenderTarget(W, H, { count: 2, type: THREE.HalfFloatType, samples: 4 });
  const post = new THREE.ShaderMaterial({
    uniforms: { c: { value: rt.textures[0] }, i: { value: rt.textures[1] } },
    vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `varying vec2 u; uniform sampler2D c,i; ${NOISE}
float e2(vec2 d){ vec4 m=texture2D(i,u),a=texture2D(i,u+d),b=texture2D(i,u-d);
 float id=step(.5,max(abs(m.z-a.z),abs(m.z-b.z)));
 float n=smoothstep(.3,.6,max(distance(m.xy,a.xy),distance(m.xy,b.xy)));
 float z=smoothstep(.012,.03,abs(a.w+b.w-2.*m.w)/max(m.w,.1)); return max(id,max(n*.75,z)); }
void main(){ vec2 px=1./vec2(${W}.,${H}.);
 vec2 wob=(vec2(n3(vec3(u*90.,1.)),n3(vec3(u*90.,5.)))-.5)*.6; vec2 p=px*(1.25+wob.x);
 float e=0.; e+=e2(vec2(p.x,0.)); e+=e2(vec2(0.,p.y)); e+=e2(p*.7); e+=e2(vec2(p.x,-p.y)*.7); e=clamp(e*.45,0.,1.);
 vec3 k=texture2D(c,u).rgb; float g=dot(k,vec3(.3,.59,.11)); k=mix(vec3(g),k,.93);
 k=pow(clamp(k,0.,1.),vec3(1./2.2));
 k*=1.+.05*(fbm(vec3(u*vec2(9.,16.),2.))-.5)+.035*(h3(vec3(floor(u/px),3.))-.5);
 vec2 v=u-.5; k*=1.-.32*dot(v,v); k=mix(k,k*vec3(1.02,1.,.94),.8);
 gl_FragColor=vec4(mix(k,vec3(.09,.07,.09),e*.9),1.); }` });
  const quad = new THREE.Scene(); quad.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post)); quad.children[0].frustumCulled = false;
  const oc = new THREE.OrthographicCamera(), cam = new THREE.PerspectiveCamera(36, W / H, .1, 200);
  const out = document.createElement('canvas'); out.width = W; out.height = H; const g = out.getContext('2d'); document.body.append(out);
  // captions: at most two words, broken at punctuation and long words
  const caps = [];
  for (const L of timing.lines) for (let i = 0; i < L.words.length;) {
    const [a, t] = L.words[i], b = L.words[i + 1];
    const two = b && !/[.,!?]$/.test(a) && (a + b[0]).length <= 12; i += two ? 2 : 1;
    caps.push({ t, text: (two ? a + ' ' + b[0] : a).replace(/[.,]$/, ''), end: L.words[i]?.[1] ?? L.end });
  }
  const ep = episode(timing);
  window.sfx = ep.sfx; window.duration = timing.duration;
  window.draw = t => {
    const scene = ep.update(t, cam); cam.updateProjectionMatrix();
    r.setRenderTarget(rt); r.render(scene, cam); r.setRenderTarget(null); r.render(quad, oc);
    g.drawImage(r.domElement, 0, 0);
    const c = caps.find(c => t >= c.t && t < c.end);
    if (c) {
      const s = lerp(.82, 1, back(t, c.t, c.t + .12));
      g.save(); g.translate(W / 2, H * .7); g.scale(s, s); g.font = '78px Cap'; g.textAlign = 'center'; g.lineJoin = 'round';
      g.shadowColor = 'rgba(0,0,0,.45)'; g.shadowBlur = 14; g.shadowOffsetY = 5;
      g.strokeStyle = '#1b1420'; g.lineWidth = 17; g.strokeText(c.text, 0, 0); g.shadowColor = 'transparent';
      g.fillStyle = '#fff'; g.fillText(c.text, 0, 0); g.restore();
    }
    return out.toDataURL('image/jpeg', .95).slice(23);
  };
  window.ready = true;
}
