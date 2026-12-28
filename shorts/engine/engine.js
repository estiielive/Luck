// Bold cartoon 3D look: lit scene -> ink outlines + bloom + grade -> graphics -> captions. Deterministic: draw(t) for any t.
import * as THREE from 'three';
import { makeUI } from './ui.js';
export { THREE };
export const W = 1080, H = 1920;
let nextId = 1;
export const STYLE = {}; // filled in by doodle() in flat.js: { on, look, person, room, sunburst, onScene }
const NOISE = `
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
  mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .64*n3(p)+.36*n3(p*2.7+7.);}`;

// opts: map, flat (unlit), glow (>1 blooms, implies flat), blot (paint texture strength), scale, metal (0-1 chrome bands), gloss (0-1), group (1-7: bold outline round that group)
export function mat(color, o = {}) {
  const { map = null, blot = .22, scale = 1.6, side = THREE.FrontSide, glow = 0, metal = 0, gloss = 0, group = 0, cut = false } = o; const flat = o.flat || glow > 0, real = o.real ?? !!STYLE.on, rough = o.rough ?? (gloss ? .32 : .6); // real: physically lit with wear; cut: map alpha cuts the shape out
  const pbr = real && !flat, m = pbr ? new THREE.MeshStandardMaterial({ color, map, side, metalness: Math.min(metal, .85) * (o.real ? 1 : .9), roughness: rough }) : new (flat ? THREE.MeshBasicMaterial : THREE.MeshLambertMaterial)({ color, map, side }); if (cut) m.alphaTest = .5; if (pbr && !o.real) m.color.offsetHSL(0, -.1, -.015);
  const id = (nextId++ * 7) % 251 + 1 + group * 256; if (glow) m.color.multiplyScalar(glow);
  m.onBeforeCompile = s => {
    s.uniforms.uId = { value: id }; s.uniforms.uB = { value: blot }; s.uniforms.uS = { value: scale }; s.uniforms.uM = { value: new THREE.Vector3(pbr ? 0 : metal, gloss, group ? .5 : .12) };
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vOP; varying float vVD;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvOP=position; vVD=-mvPosition.z;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
layout(location = 1) out highp vec4 gInfo; uniform float uId,uB,uS; uniform vec3 uM; varying vec3 vOP; varying float vVD;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
diffuseColor.rgb *= 1. + uB*(fbm(vOP*uS+uId)-.5)*1.7;${pbr ? ' float wr=fbm(vOP*uS*4.+uId*3.); diffuseColor.rgb*=1.-.22*smoothstep(.62,.8,wr); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.55),.1*smoothstep(.8,.92,n3(vOP*vec3(3.,40.,3.)*uS+uId)));' : ''}`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor*(.6+.9*wr),.08,1.);')
      .replace('#include <opaque_fragment>', `${flat ? '' : `vec3 nn=normalize(vNormal); float bd=nn.x*6.+nn.y*3.5;
 outgoingLight=mix(outgoingLight,outgoingLight+diffuseColor.rgb*${group ? '.26' : '.04'},1.); outgoingLight*=1.+uM.x*(.95*smoothstep(.55,.7,sin(bd+.6))-.5*smoothstep(.3,.5,sin(bd*1.3+3.4)));
 float sp=dot(nn,normalize(vec3(-.42,.62,.66))); outgoingLight+=uM.y*.55*smoothstep(.955,.975,sp);
 outgoingLight+=uM.z*vec3(.35,.5,.85)*smoothstep(.35,.9,1.-nn.z)*smoothstep(-.1,.7,nn.x+nn.y*.5);`}
#include <opaque_fragment>`)
      .replace('#include <dithering_fragment>', `#include <dithering_fragment>
gInfo = vec4(${flat ? 'vec2(0.)' : 'normalize(vNormal).xy'}, uId, vVD);`);
  };
  m.customProgramCacheKey = () => 'ink' + flat + !!group + pbr;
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
// key/fill lighting. o: key, fill colours; ki, fi intensities; span = shadow area
export function lights(scene, x, y, z, o = {}) {
  const { span = 9, key = 0xfff0d8, ki = 2.9, sky = 0xcfdcff, ground = 0x6a5a78, fi = 1.35 } = STYLE.on ? { span: o.span, key: 0xffe6c4, ki: 2.6, sky: 0xc4d4ff, ground: 0x6b5648, fi: .85 } : o;
  scene.add(new THREE.HemisphereLight(sky, ground, fi));
  const d = new THREE.DirectionalLight(key, ki); d.position.set(x, y, z); d.castShadow = true;
  Object.assign(d.shadow.camera, { left: -span, right: span, top: span, bottom: -span, near: .5, far: 60 });
  d.shadow.mapSize.set(1536, 1536); d.shadow.bias = -.0006; d.shadow.normalBias = .02; scene.add(d, d.target); return d;
}
export function lamp(scene, x, y, z, color, i, dist = 14) { const l = STYLE.on ? new THREE.PointLight(new THREE.Color(color).lerp(new THREE.Color(0xffd9a8), .55), i * .55, dist) : new THREE.PointLight(color, i, dist); l.position.set(x, y, z); scene.add(l); return l; }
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
  const bo = { type: THREE.HalfFloatType, depthBuffer: false }, b1 = new THREE.WebGLRenderTarget(270, 480, bo), b2 = new THREE.WebGLRenderTarget(270, 480, bo), b3 = new THREE.WebGLRenderTarget(270, 480, bo);
  const VS = 'varying vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fsq = (uniforms, fs) => { const q = new THREE.Scene(), m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms, vertexShader: VS, fragmentShader: fs })); m.frustumCulled = false; q.add(m); return q; };
  const bright = fsq({ c: { value: rt.textures[0] } }, 'varying vec2 u; uniform sampler2D c; void main(){ vec2 d=vec2(1./1080.,1./1920.); vec3 a=vec3(0.); for(int i=0;i<4;i++) a+=min(max(texture2D(c,u+d*vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.)).rgb-.95,0.),3.); gl_FragColor=vec4(a*.25,1.); }');
  const bu = { c: { value: null }, d: { value: new THREE.Vector2() } }, blur = fsq(bu, 'varying vec2 u; uniform sampler2D c; uniform vec2 d; void main(){ vec3 a=vec3(0.); float w=0.; for(int i=-14;i<=14;i++){ float x=float(i)/14.,k=exp(-x*x*7.)+.22*exp(-x*x*1.5); a+=texture2D(c,u+d*x).rgb*k; w+=k; } gl_FragColor=vec4(a/w,1.); }');
  const finish = () => { const go = (q, t) => { r.setRenderTarget(t); r.render(q, oc); }; go(bright, b1); bu.c.value = b1.texture; bu.d.value.set(.17, 0); go(blur, b2); bu.c.value = b2.texture; bu.d.value.set(0, .095); go(blur, b3); go(quad, filmOn ? rt8 : null); if (filmOn) { const o = cam.userData; lu.W.value.copy(cam.matrixWorld); lu.was.value.copy(o.was || lu.was.value); lu.f.value.set(o.focus || 10, o.soft ?? 1.6, Math.tan(cam.fov * Math.PI / 360), W / H); go(lens, null); } };
  let filmOn = false;
  const post = new THREE.ShaderMaterial({
    uniforms: { c: { value: rt.textures[0] }, look: { value: new THREE.Vector4(1, 1, 1, 1) }, film: { value: 0 }, i: { value: rt.textures[1] }, b: { value: b3.texture } },
    vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `varying vec2 u; uniform sampler2D c,i,b; uniform vec4 look; uniform float film; ${NOISE}
float e2(vec2 d){ vec4 m=texture2D(i,u),a=texture2D(i,u+d),b=texture2D(i,u-d);
 float id=step(.5,max(abs(m.z-a.z),abs(m.z-b.z)));
 float n=smoothstep(.3,.6,max(distance(m.xy,a.xy),distance(m.xy,b.xy)));
 float z=smoothstep(.012,.03,abs(a.w+b.w-2.*m.w)/max(m.w,.1)); return max(id,max(n*.75,z)); }
float grp(vec2 p){ return floor(texture2D(i,p).z/256.); }
void main(){ vec2 px=1./vec2(${W}.,${H}.); vec4 m=texture2D(i,u);
 float e=e2(vec2(px.x,0.)*1.3)+e2(vec2(0.,px.y)*1.3)+e2(px*.9)+e2(vec2(px.x,-px.y)*.9); e=clamp(e*.45,0.,1.);
 float g=floor(m.z/256.); if(g>0.){ float R=clamp(62./m.w,2.5,9.),q=0.;
  for(int k=0;k<12;k++){ float a=float(k)*.5236; q+=step(.5,abs(grp(u+vec2(cos(a),sin(a))*R*px)-g)); } e=max(e,smoothstep(0.,1.5,q)); }
 vec3 k=texture2D(c,u).rgb; k+=texture2D(b,u).rgb*1.5*look.y;
 k=mix(k,vec3(.02,.015,.03),e*.94*look.x); k=k/(1.+max(max(k.r,max(k.g,k.b))-.85,0.)*.7);
 k=pow(clamp(k,0.,1.),vec3(1./2.2)); float l=dot(k,vec3(.3,.59,.11)); k=mix(vec3(l),k,1.12*look.z);
 k=clamp(k,0.,1.); k=mix(k,k*k*(3.-2.*k),.45); vec2 v=u-.5; k*=1.-.75*dot(v,v);
 if(film>0.){ float d=1.-dot(k,vec3(.3,.59,.11)); k+=film*d*d*vec3(-.012,-.004,.075); k*=mix(1.,mix(.8,1.13,smoothstep(.05,.95,u.y)),film); } // cool shadows, light from above
 gl_FragColor=vec4(clamp(k,0.,1.),1.); }` });
  const quad = new THREE.Scene(); quad.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), post)); quad.children[0].frustumCulled = false;
  // lens: blur along the camera's own movement, and soft focus behind the point it looks at
  const rt8 = new THREE.WebGLRenderTarget(W, H, { depthBuffer: false }), lu = { c: { value: rt8.texture }, i: { value: rt.textures[1] }, W: { value: new THREE.Matrix4() }, was: { value: new THREE.Matrix4() }, f: { value: new THREE.Vector4() } };
  const lens = fsq(lu, `varying vec2 u; uniform sampler2D c,i; uniform mat4 W,was; uniform vec4 f; // f: focus distance, softness, tan(fov/2), aspect
void main(){ float d=texture2D(i,u).w; if(d<.01) d=150.; vec2 n=u*2.-1.; vec4 p=was*W*vec4(n.x*f.z*f.w*d,n.y*f.z*d,-d,1.); vec2 v=(n-p.xy/max(p.w,.01))*.5; float l=length(v); v*=min(1.,.09/max(l,1e-5));
 float r=clamp(f.y*(d-f.x*1.12)/(d*f.x),0.,1.)*16.; if(l<.0006&&r<.6){ gl_FragColor=texture2D(c,u); return; }
 float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); vec3 s=vec3(0.); float w=0.;
 for(int k=0;k<18;k++){ float a=(float(k)+j)/18.,t=float(k)*2.39996+j*1.2; vec2 q=u+v*(a-.5)+vec2(cos(t),sin(t))*sqrt(a)*r/vec2(1080.,1920.); float e=texture2D(i,q).w; if(e<.01) e=150.; float g=(e<d*.86&&r>.6&&l<.004)?.02:1.; s+=texture2D(c,q).rgb*g; w+=g; } gl_FragColor=vec4(s/w,1.); }`);
  const oc = new THREE.OrthographicCamera(), cam = new THREE.PerspectiveCamera(36, W / H, .1, 200);
  const out = document.createElement('canvas'); out.width = W; out.height = H; const g = out.getContext('2d'); document.body.append(out);
  // captions: at most two words, broken at punctuation and long words
  const caps = [];
  for (const L of timing.lines) for (let i = 0; i < L.words.length;) {
    const [a, t] = L.words[i], b = L.words[i + 1];
    const two = b && !/[.,!?]$/.test(a) && (a + b[0]).length <= 9; i += two ? 2 : 1;
    caps.push({ t, text: (two ? a + ' ' + b[0] : a).replace(/[.,]+$/, ''), end: L.words[i]?.[1] ?? L.end });
  }
  const ep = episode(timing, r); const lk = ep.look || STYLE.look; if (lk) post.uniforms.look.value.set(...lk, 1); // look: [ink, bloom, saturation]
  filmOn = !!ep.film; post.uniforms.film.value = ep.film || 0; const cap = ep.film ? { f: 78, w: 13 } : { f: 96, w: 15 };
  window.sfx = ep.sfx; window.duration = timing.duration;
  window.prof = t => { const px = new Uint8Array(4), gl = r.getContext(), T = f => { const a = performance.now(); f(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return Math.round(performance.now() - a); };
    const { scene } = ep.update(t, cam); cam.updateProjectionMatrix(); const o = {}; o.warm = T(() => { r.setRenderTarget(rt); r.render(scene, cam); finish(); });
    o.scene = T(() => { r.setRenderTarget(rt); r.render(scene, cam); r.setRenderTarget(null); }); r.shadowMap.autoUpdate = false; o.noShadowPass = T(() => { r.setRenderTarget(rt); r.render(scene, cam); r.setRenderTarget(null); }); r.shadowMap.autoUpdate = true;
    o.post = T(finish); const a = performance.now(); g.drawImage(r.domElement, 0, 0); out.toDataURL('image/jpeg', .95); o.jpg = Math.round(performance.now() - a); return o; };
  window.draw = t => {
    const shot = ({ scene, ui }) => { STYLE.onScene?.(r, scene); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); r.setRenderTarget(rt); r.render(scene, cam); finish(); g.drawImage(r.domElement, 0, 0); if (ui) ui(makeUI(g, cam, t)); };
    cam.up.set(0, 1, 0); const now = ep.update(t, cam); if (Array.isArray(now)) now.forEach(({ k, go }) => { cam.up.set(0, 1, 0); const v = go(); g.globalAlpha = k; shot(v); g.globalAlpha = 1; }); else shot(now); // a list is a dissolve: each picture laid over the last at strength k
    const c = caps.find(c => t >= c.t && t < c.end);
    if (c) {
      const s = lerp(.7, 1, back(t, c.t - .02, c.t + .1));
      g.save(); g.translate(W / 2, H * .705); g.scale(s, s); g.font = cap.f + 'px Cap'; g.textAlign = 'center'; g.lineJoin = 'round'; g.letterSpacing = '-2px';
      g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 18; g.shadowOffsetY = 7; g.strokeStyle = '#0c0a12'; g.lineWidth = cap.w; g.strokeText(c.text, 0, 0);
      g.shadowColor = 'transparent'; g.fillStyle = '#fff'; g.fillText(c.text, 0, 0); g.restore();
    }
    return out.toDataURL('image/jpeg', .95).slice(23);
  };
  window.ready = true;
}
