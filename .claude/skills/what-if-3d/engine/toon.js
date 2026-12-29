// Cel-shading + ink outlines. Everything on screen is made with toon() and ink().
import * as THREE from 'three';

const ramp = (() => {
  // 3 hard steps: shadow, half-tone, light
  const d = new Uint8Array([120, 120, 205, 255, 255, 255].flatMap(v => [v, v, v, 255]));
  const t = new THREE.DataTexture(d, 6, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
})();

export const col = c => new THREE.Color(c);

export function toon(color, o = {}) {
  const { rim = 0.22, rimC = null, ...rest } = o, rc = rimC && col(rimC).multiplyScalar(1.15);
  const m = new THREE.MeshToonMaterial({ color, gradientMap: ramp, ...rest });
  m.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `
      float rimF = 1.0 - saturate(dot(normalize(vViewPosition), normal));
      outgoingLight += diffuseColor.rgb * step(0.72, rimF) * step(0.1, normal.y + normal.x * .4) * ${rim.toFixed(3)};${rc ? `\n      outgoingLight = mix(outgoingLight, vec3(${rc.r.toFixed(3)},${rc.g.toFixed(3)},${rc.b.toFixed(3)}), smoothstep(.56,.62,rimF) * (.35 + .65 * step(-.1, normal.y + abs(normal.x) * .6)));` : ''}
      #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'toon' + rim + (rimC || '');
  return m;
}

export const inkUniforms = { uRes: { value: new THREE.Vector2(1920, 1080) }, uPx: { value: 1 }, uFog: { value: new THREE.Color('#000') }, uFogR: { value: new THREE.Vector2(1e8, 2e8) } };

const inkCache = new Map();
export function inkMaterial(color = '#15131c', px = 3.2) {
  const key = color + px;
  if (inkCache.has(key)) return inkCache.get(key);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    uniforms: { c: { value: col(color) }, px: { value: px }, ...inkUniforms },
    vertexShader: `
      uniform vec2 uRes, uFogR; uniform float px, uPx; varying float vF;
      #ifdef USE_SMOOTH_INK
      attribute vec3 inkN;
      #endif
      void main(){
        vec3 n = normal;
        #ifdef USE_SMOOTH_INK
        n = inkN;
        #endif
        vec4 lp = vec4(position,1.);
        #ifdef USE_INSTANCING
        lp = instanceMatrix * lp; n = mat3(instanceMatrix) * n;
        #endif
        vec4 p = projectionMatrix * modelViewMatrix * lp;
        vec3 vn = normalize(normalMatrix * n);
        vec2 d = (projectionMatrix * vec4(vn,0.)).xy; d.x *= uRes.x/uRes.y;
        float l = length(d); d = l > 1e-5 ? d/l : vec2(0.); d.x *= uRes.y/uRes.x;
        vF = smoothstep(uFogR.x, uFogR.y, p.w);
        // constant pen width up close, thinner far away
        float w = px * uPx * clamp(9./p.w, .22, 1.35) * (uRes.y/1080.);
        p.xy += d * w * 2. / uRes.y * p.w * min(1., length(vn.xy)*2.5);
        p.z += .0004 * p.w;
        gl_Position = p;
      }`,
    fragmentShader: `uniform vec3 c, uFog; varying float vF;
      void main(){
        gl_FragColor = vec4(mix(c,uFog,vF),1.);
        #include <colorspace_fragment>
      }`,
  });
  inkCache.set(key, m);
  return m;
}
const inkSmoothCache = new Map();
function inkSmooth(color, px) {
  const key = color + px;
  if (!inkSmoothCache.has(key)) {
    const b = inkMaterial(color, px), m = b.clone();
    m.uniforms = b.uniforms; m.defines = { USE_SMOOTH_INK: 1 };
    inkSmoothCache.set(key, m);
  }
  return inkSmoothCache.get(key);
}

// Averages normals of coincident vertices so hard-edged shapes get an unbroken outline.
export function smoothInk(geo) {
  const p = geo.attributes.position, idx = geo.index, acc = new Map();
  const k = i => `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const n = idx ? idx.count : p.count;
  for (let i = 0; i < n; i += 3) {
    const v = [0, 1, 2].map(j => idx ? idx.getX(i + j) : i + j);
    a.fromBufferAttribute(p, v[0]); b.fromBufferAttribute(p, v[1]); c.fromBufferAttribute(p, v[2]);
    const f = b.sub(a).cross(c.sub(a)).normalize();
    if (!isFinite(f.x)) continue;
    for (const q of v) { const s = k(q); (acc.get(s) || acc.set(s, new THREE.Vector3()).get(s)).add(f); }
  }
  const out = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const v = (acc.get(k(i)) || a.set(0, 1, 0)).clone().normalize(); out.set([v.x, v.y, v.z], i * 3); }
  geo.setAttribute('inkN', new THREE.BufferAttribute(out, 3));
  return geo;
}

// A toon mesh with its ink outline attached.
export function mesh(geo, mat, o = {}) {
  const { ink = 3.2, inkColor = '#15131c', hard = false, shadow = true } = o;
  if (typeof mat === 'string') mat = toon(mat);
  if (hard && !geo.userData.flat) { geo = geo.index ? geo.toNonIndexed() : geo; geo.computeVertexNormals(); geo.userData.flat = true; }
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = shadow; m.receiveShadow = shadow;
  if (ink) {
    if (hard && !geo.attributes.inkN) smoothInk(geo);
    const h = new THREE.Mesh(geo, hard ? inkSmooth(inkColor, ink) : inkMaterial(inkColor, ink));
    h.userData.ink = true; h.frustumCulled = m.frustumCulled;
    m.add(h);
  }
  return m;
}

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const ease = {
  in: t => t * t * t, out: t => 1 - (1 - t) ** 3, io: t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2,
  back: t => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2,
  bounce: t => { const n = 7.5625, d = 2.75; if (t < 1 / d) return n * t * t; if (t < 2 / d) return n * (t -= 1.5 / d) * t + .75; if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + .9375; return n * (t -= 2.625 / d) * t + .984375; },
};
export function rng(seed = 1) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const wob = (t, s = 0) => (Math.sin(t * 1.7 + s * 5.1) + Math.sin(t * 2.9 + s * 9.7) * .6 + Math.sin(t * 5.3 + s * 3.3) * .3) / 1.9;
