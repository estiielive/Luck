// Environments. buildWorld(kind) -> { group, sun, update(t, focus), dent(x,z,r,depth), set(...) }
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { toon, mesh, rng, lerp, clamp, ss } from './toon.js'; import { enrich, GROUND } from './detail.js';

export const PALETTES = {
  meadow: { sky: ['#1673c9', '#48a8ee', '#c4ebff'], ground: '#74c13a', ground2: '#5cab2f', dirt: '#8a5a3a', hills: ['#5da34a', '#5f9fb0', '#86bfe0'], cloud: '#ffffff', cloudS: '#a9c8ec', leaf: '#3d9a35', sun: '#fff2d8', amb: '#dcebff', gnd: '#a5b6c9', grass: 1, trees: 1, flowers: 1, clouds: 1, sunI: 2.3 },
  sunset: { sky: ['#4a3a8c', '#e8697a', '#ffd08a'], ground: '#8d9c3c', ground2: '#768a35', dirt: '#6e4232', hills: ['#6c6a5a', '#8a5f86', '#c07a92'], cloud: '#ffd9c2', cloudS: '#b0719c', leaf: '#5d7f38', sun: '#ffdcb4', amb: '#e4cbe0', gnd: '#a58cb0', grass: 1, trees: 1, flowers: 0, clouds: 1, sunI: 2.2 },
  desert: { sky: ['#2b8fd0', '#7cc8ec', '#fbe8c0'], ground: '#eac07a', ground2: '#dcab62', dirt: '#b87a44', hills: ['#d08a50', '#c98a72', '#dcb3a0'], cloud: '#fffaf0', cloudS: '#d9c6c4', leaf: '#5f9a4a', sun: '#fff0c8', amb: '#e8e4f0', gnd: '#d4a878', grass: 0, trees: 0, flowers: 0, clouds: .5, rocks: 1, sunI: 2.4 },
  snow: { sky: ['#5a92c4', '#a4cbe6', '#eaf5fb'], ground: '#f2f8fd', ground2: '#dbe9f5', dirt: '#8fb0cc', hills: ['#c9dcec', '#a5c3dc', '#bcd5e8'], cloud: '#ffffff', cloudS: '#b8cfe6', leaf: '#4b7f78', sun: '#fff6ea', amb: '#d4e6ff', gnd: '#b4c6e4', grass: 0, trees: 1, flowers: 0, clouds: 1, sunI: 1.9 },
  dead: { sky: ['#3a2440', '#a3483c', '#ffb25e'], ground: '#a47c62', ground2: '#8f6852', dirt: '#6b4536', hills: ['#7a5346', '#8c5450', '#b86e58'], cloud: '#e0a088', cloudS: '#7a4656', leaf: '#6a5a40', sun: '#ffe2c4', amb: '#e6cfd6', gnd: '#a08494', grass: 0, trees: 0, flowers: 0, clouds: 1, rocks: 1, sunI: 2.1 },
  night: { sky: ['#0b1238', '#1f3372', '#4a6fae'], ground: '#2f6a50', ground2: '#275a46', dirt: '#3a3040', hills: ['#25524a', '#2a4672', '#3a5a92'], cloud: '#8fa6d8', cloudS: '#3f5596', leaf: '#23604a', sun: '#c2d4ff', amb: '#8fa0e0', gnd: '#3c4a84', grass: 1, trees: 1, flowers: 0, clouds: .6, stars: 1, sunI: 1.7 },
  city: { sky: ['#1d7fd0', '#5bb4f0', '#d3f0ff'], ground: '#9aa0a8', ground2: '#8b919a', dirt: '#5f5a5c', hills: ['#8fb0c8', '#9fc0d8', '#b4d2e6'], cloud: '#ffffff', cloudS: '#b2cdec', leaf: '#4aa03e', sun: '#fff2d8', amb: '#dfe9ff', gnd: '#aab4c9', grass: 0, trees: 0, flowers: 0, clouds: 1, city: 1, sunI: 2.2 },
  space: { sky: ['#05060f', '#0b0d24', '#1a1740'], ground: '#b9b6b2', ground2: '#a3a09d', dirt: '#6e6a6c', hills: ['#8f8b8a', '#76727a', '#5d5a68'], cloud: '#fff', cloudS: '#aaa', leaf: '#888', sun: '#ffffff', amb: '#8d92c4', gnd: '#5a5a7c', grass: 0, trees: 0, flowers: 0, clouds: 0, stars: 1, rocks: 1, earth: 1, sunI: 2.7 },
  // drama palettes
  citynight: { sky: ['#0a1030', '#1c2a5c', '#54407c'], ground: '#4b5270', ground2: '#434a66', dirt: '#2f3040', hills: ['#1f2a50', '#2a3768', '#3a477e'], cloud: '#4a5a94', cloudS: '#2a3566', leaf: '#23604a', sun: '#a9c4ff', amb: '#8d9ae6', gnd: '#4a4478', grass: 0, trees: 0, flowers: 0, clouds: .7, city: 1, lit: 1, wide: 1, sunI: 1.7 },
  canyon: { sky: ['#3d2f78', '#b0648c', '#ffc890'], ground: '#cf9a74', ground2: '#c08a66', dirt: '#8f4a34', hills: ['#a34f44', '#b5605c', '#d08070'], cloud: '#ffc49a', cloudS: '#a8567c', leaf: '#6a7a48', sun: '#ffe2b8', amb: '#cdb8e4', gnd: '#a87c80', grass: 0, trees: 0, flowers: 0, clouds: 1, rocks: 1, mesas: 1, sunI: 2.3 },
  blizzard: { sky: ['#27406a', '#5c80ac', '#b4cce0'], ground: '#dbe8f4', ground2: '#c4d6e8', dirt: '#7f9cbc', hills: ['#8ba8c6', '#7a98ba', '#9ab6d0'], cloud: '#c3d6e8', cloudS: '#7f9cbf', leaf: '#3f6a74', sun: '#e8f0ff', amb: '#b4c8f0', gnd: '#8ea6cc', grass: 0, trees: 1, flowers: 0, clouds: 1, sunI: 1.7 },
  ash: { sky: ['#2a1a3a', '#7a2c40', '#f0703c'], ground: '#7a6070', ground2: '#6a5262', dirt: '#5a2a2a', hills: ['#4a3044', '#643848', '#8c4650'], cloud: '#c05a50', cloudS: '#5c2c44', leaf: '#2c2430', sun: '#ffd0b4', amb: '#c4a8d0', gnd: '#7c5870', grass: 0, trees: 0, flowers: 0, clouds: 1, rocks: 1, sunI: 2.1 },
  home: { sky: ['#3f6fb8', '#f0a878', '#ffe2a8'], ground: '#86b84a', ground2: '#6fa23c', dirt: '#7a4c34', hills: ['#6d9a52', '#8aa878', '#c2a890'], cloud: '#fff0dc', cloudS: '#d9a4a0', leaf: '#569a3c', sun: '#ffe6bc', amb: '#f0dcdc', gnd: '#b8a898', grass: 1, trees: 1, flowers: 1, clouds: 1, sunI: 2.2 },
  dawn: { sky: ['#3a5aa8', '#f0a090', '#ffe6b0'], ground: '#7fae5a', ground2: '#6c9a4c', dirt: '#7a5a44', hills: ['#5f7f8a', '#8a8fb0', '#c0a8b8'], cloud: '#fff0e0', cloudS: '#d89ab0', leaf: '#4f8f4a', sun: '#ffe2b4', amb: '#e4d4f0', gnd: '#a890a8', grass: 1, trees: 0, flowers: 1, clouds: 1, rocks: 1, sunI: 2.3 },
  inside: { sky: ['#0b1016', '#0b1016', '#0b1016'], ground: '#1a242b', ground2: '#1a242b', dirt: '#1a242b', hills: [], cloud: '#fff', cloudS: '#ccc', leaf: '#888', sun: '#dff4ff', amb: '#9cc4d4', gnd: '#4c6470', grass: 0, trees: 0, flowers: 0, clouds: 0, flat: 1, sunI: 1.5 },
  void: { sky: ['#ffcb3d', '#ffcb3d', '#ffcb3d'], ground: '#ffcb3d', ground2: '#ffcb3d', dirt: '#c98a1f', hills: [], cloud: '#fff', cloudS: '#ccc', leaf: '#3d9a35', sun: '#fff6e8', amb: '#ffffff', gnd: '#ffdf9a', grass: 0, trees: 0, flowers: 0, clouds: 0, flat: 1, sunI: 2 },
};

const C = c => new THREE.Color(c);
function noise(x, z) { return Math.sin(x * .7 + z * .3) * .5 + Math.sin(z * .9 - x * .4 + 1.7) * .35 + Math.sin(x * 1.9 + z * 1.3 + 4) * .15; }
function blob(r, bumps, seed, detail = 3) { // lumpy ball: tree crowns, bushes
  const g = new THREE.SphereGeometry(r, 8 * detail, 6 * detail), p = g.attributes.position, R = rng(seed), s = Array.from({ length: 14 }, () => new THREE.Vector3(R() - .5, R() - .4, R() - .5).normalize());
  for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i), n = v.clone().normalize(); let k = 0; for (const q of s) k = Math.max(k, ss(.72, 1, n.dot(q))); v.multiplyScalar(.9 + k * bumps); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g;
}

const MAXDENT = 4;
const DENT = `
  uniform vec4 dents[${MAXDENT}]; // x, z, radius, depth
  float dentH(vec2 q, out float inside){ float h=0.; inside=0.;
    for(int i=0;i<${MAXDENT};i++){ vec4 d=dents[i]; if(d.z<.01) continue; float a=atan(q.y-d.y,q.x-d.x); float r=d.z*(1.+.06*sin(a*7.+d.x)+.05*sin(a*13.+2.)); float k=length(q-d.xy)/r;
      h -= d.w*(1.-smoothstep(.0,1.,k)); h += d.w*.28*smoothstep(.8,1.05,k)*(1.-smoothstep(1.05,1.5,k)); inside=max(inside,1.-smoothstep(.97,1.0,k)); }
    return h; }`;

export function buildWorld(kind = 'meadow', opt = {}) {
  const P = { ...(PALETTES[kind] || PALETTES.meadow), ...(opt.rich && ['canyon', 'blizzard'].includes(kind) ? { mesas: 0, trees: 0 } : {}), ...opt }, G = new THREE.Group(), R = rng(opt.seed || 11), U = { time: { value: 0 }, dents: { value: Array.from({ length: MAXDENT }, () => new THREE.Vector4()) } };
  if (P.color) { P.sky = [P.color, P.color, P.color]; P.ground = P.ground2 = P.color; }

  // sky
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { a: { value: C(P.sky[0]) }, b: { value: C(P.sky[1]) }, c: { value: C(P.sky[2]) }, sd: { value: new THREE.Vector3(.5, .75, -.6).normalize() }, sc: { value: P.flat || P.stars ? 0 : 1 } },
    vertexShader: 'varying vec3 d; void main(){ d=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z=gl_Position.w*.99999; }',
    fragmentShader: `varying vec3 d; uniform vec3 a,b,c,sd; uniform float sc; void main(){ vec3 n=normalize(d); float h=n.y; vec3 k=mix(c,b,smoothstep(-.02,.24,h)); k=mix(k,a,smoothstep(.22,.85,h)); 
      gl_FragColor=vec4(k,1.);
      #include <colorspace_fragment>
    }` }));
  sky.renderOrder = -10; sky.frustumCulled = false; G.add(sky);

  // lights
  const amb = new THREE.HemisphereLight(P.amb, P.gnd, 1.5), sun = new THREE.DirectionalLight(P.sun, P.sunI); const sunDir = new THREE.Vector3(...(opt.sunDir || (P.city ? [1.2, 7, 6] : [4, 8, 5]))).normalize();
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0005; sun.shadow.normalBias = .045; G.add(amb, sun, sun.target);
  const setShadow = s => { Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s, near: .5, far: 90 }); sun.shadow.camera.updateProjectionMatrix(); }; setShadow(opt.shadowSize || 8);

  const RX = opt.rich ? enrich(kind, P, G, sky) : null, gmode = RX?.ground || 0;
  // ground: dense near the action, craters happen in the shader
  const ring = new THREE.RingGeometry(.0001, 1, 128, 90), gp = ring.attributes.position; for (let i = 0; i < gp.count; i++) { const x = gp.getX(i), y = gp.getY(i), r = Math.hypot(x, y), k = (r * 14 + 246 * r ** 5) / (r || 1); gp.setXYZ(i, x * k, 0, -y * k); }
  for (let r = 0; r <= 90; r++) gp.setXYZ(r * 129 + 128, gp.getX(r * 129), 0, gp.getZ(r * 129)); // close the seam
  ring.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(gp.count * 3).map((_, i) => i % 3 === 1 ? 1 : 0), 3));
  const gm = toon(P.ground, { rim: 0, transparent: gmode === 1 }), base = gm.onBeforeCompile;
  gm.onBeforeCompile = s => { base(s); s.uniforms.dents = U.dents; s.uniforms.g2 = { value: C(P.ground2) }; s.uniforms.dirt = { value: C(P.dirt) }; s.uniforms.flatG = { value: P.flat ? 1 : 0 }; s.uniforms.gT = U.time;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vG;' + DENT).replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=position.xz; float ins; transformed.y += dentH(position.xz,ins);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vG; uniform vec3 g2, dirt; uniform float flatG, gT;${DENT}${gmode ? GROUND : ''}
      float n2(vec2 p){ return sin(p.x*.7+p.y*.3)*.5+sin(p.y*.9-p.x*.4+1.7)*.35+sin(p.x*1.9+p.y*1.3+4.)*.15; }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        diffuseColor.rgb = mix(diffuseColor.rgb, g2, step(.12, n2(vG*.55)+.35*n2(vG*2.3))*(1.-flatG));
        float ins; dentH(vG,ins); if(ins>.01){ float rr=0.; for(int i=0;i<${MAXDENT};i++) if(dents[i].z>.01) rr=max(rr,1.-length(vG-dents[i].xy)/dents[i].z);
          vec3 dd=mix(dirt*.72,dirt,step(.0,sin(rr*26.+n2(vG*3.)*2.2)+.2)); dd=mix(dd,dirt*.5,step(ins,.93)); diffuseColor.rgb=mix(diffuseColor.rgb,dd,step(.4,ins)); }${gmode ? `
        if(ins<.4){ vec4 rg=richG(diffuseColor.rgb,vG,${gmode.toFixed(1)},gT,ins); diffuseColor.rgb=rg.rgb; diffuseColor.a=rg.a; }` : ''}`); };
  gm.customProgramCacheKey = () => 'ground' + gmode;
  const ground = new THREE.Mesh(ring, gm); ground.receiveShadow = true; ground.frustumCulled = false; if (gmode === 1) ground.renderOrder = -5; if (P.ground) G.add(ground);

  // hills: layered ridges, paler with distance
  P.hills.forEach((c, i) => { const r = 55 + i * 45, h = 5 + i * 9, n = 160, v = [], ix = []; const seed = i * 13.7;
    for (let k = 0; k <= n; k++) { const a = k / n * Math.PI * 2, y = h * (.45 + .3 * Math.sin(a * 5 + seed) + .2 * Math.sin(a * 11 + seed * 2) + .12 * Math.sin(a * 23 + seed)); v.push(Math.cos(a) * r, -4, Math.sin(a) * r, Math.cos(a) * r, Math.max(.6, y), Math.sin(a) * r); if (k < n) { const q = k * 2; ix.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); G.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide }))); });

  const at = (lo, hi, front = 0) => { const a = R() * Math.PI * 2, r = lerp(lo, hi, Math.sqrt(R())); return [Math.cos(a) * r, Math.sin(a) * r]; };

  if (P.grass) { // bent blades, coloured like the ground at the root
    const n = opt.blades || 46000, b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, -.36, .5, 0, .36, .5, 0, 0, 1, 0], 3)); b.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]);
    const inst = new THREE.InstancedBufferGeometry(); inst.index = b.index; inst.setAttribute('position', b.attributes.position); const o = new Float32Array(n * 4), q = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { const a = R() * Math.PI * 2, r = 30 * Math.pow(R(), .62); o.set([Math.cos(a) * r, Math.sin(a) * r, R() * 6.28, .55 + R() * .75], i * 4); q.set([R(), R()], i * 2); }
    inst.setAttribute('o', new THREE.InstancedBufferAttribute(o, 4)); inst.setAttribute('q', new THREE.InstancedBufferAttribute(q, 2)); inst.instanceCount = n;
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...U, g1: { value: C(P.ground) }, g2: { value: C(P.ground2) }, hue: { value: C(P.ground).multiplyScalar(1.45) } }, vertexShader: `attribute vec4 o; attribute vec2 q; uniform float time; varying float h, tone; ${DENT}
        float n2(vec2 p){ return sin(p.x*.7+p.y*.3)*.5+sin(p.y*.9-p.x*.4+1.7)*.35+sin(p.x*1.9+p.y*1.3+4.)*.15; }
        void main(){ h=position.y; float ins; float y=dentH(o.xy,ins); float r=length(o.xy); float H=.105*o.w*(1.+r*.035)*(1.-step(.3,ins)); float c=cos(o.z),s=sin(o.z); vec3 p=vec3(position.x*.02*(1.+r*.06)*c, h*H, position.x*.02*(1.+r*.06)*s);
          float w=sin(time*2.+o.x*.8+o.y*.5)*.35+sin(time*3.7+o.x*2.)*.12; p.x+=h*h*H*(w+(q.x-.5)*.9); p.z+=h*h*H*(q.y-.5)*.9; tone=step(.12,n2(o.xy*.55)+.35*n2(o.xy*2.3));
          gl_Position=projectionMatrix*modelViewMatrix*vec4(p+vec3(o.x,y,o.y),1.); }`,
      fragmentShader: `varying float h, tone; uniform vec3 g1,g2,hue; void main(){ vec3 b=mix(g1,g2,tone); gl_FragColor=vec4(mix(b*.86,mix(b,hue,.45),smoothstep(.1,1.,h)),1.);
        #include <colorspace_fragment>
      }` });
    const gr = new THREE.Mesh(inst, m); gr.frustumCulled = false; G.add(gr);
  }
  const M = new THREE.Matrix4(), QQ = new THREE.Quaternion(), S3 = new THREE.Vector3(), E = new THREE.Euler(), V3 = new THREE.Vector3();
  const scatter = (geo, mat, n, fn, ink = 0) => { const im = new THREE.InstancedMesh(geo, mat, n); for (let i = 0; i < n; i++) { const [x, y, z, s, ry = 0, rx = 0] = fn(i); im.setMatrixAt(i, M.compose(V3.set(x, y, z), QQ.setFromEuler(E.set(rx, ry, 0)), S3.setScalar(s))); } im.frustumCulled = false; G.add(im); return im; };
  if (P.flowers) { const petals = []; for (let i = 0; i < 6; i++) { const g = new THREE.CircleGeometry(.018, 8); g.scale(1, .55, 1); g.rotateX(-Math.PI / 2); g.translate(.022, 0, 0); g.rotateY(i / 6 * Math.PI * 2); petals.push(g); } const fl = mergeGeometries(petals), ce = new THREE.SphereGeometry(.012, 8, 6), pos = Array.from({ length: 700 }, () => { const [x, z] = at(1.2, 26); return [x, .085 + R() * .05, z, 1 + R() * .7, R() * 6, .5 + R() * .3]; });
    scatter(fl, new THREE.MeshBasicMaterial({ color: '#fff', side: THREE.DoubleSide }), 700, i => pos[i]); scatter(ce, new THREE.MeshBasicMaterial({ color: '#ffcf33' }), 700, i => pos[i]); }

  const treeSpots = []; if (P.trees) for (let i = 0; i < 34; i++) { const [x, z] = at(13, 48); if (!(z > 0 && Math.abs(x) < 5)) treeSpots.push([x, z, .8 + R() * .8, i]); }
  for (const [x, z, s, i] of treeSpots) { const t = makeTree(P.leaf, i % 5, s); t.position.set(x, 0, z); G.add(t); }
  if (P.rocks) for (let i = 0; i < 26; i++) { const [x, z] = at(6, 45), r = makeRock(.2 + R() * R() * 2, C(P.dirt).lerp(C(P.ground), .45).getStyle(), i); r.position.set(x, 0, z); G.add(r); }

  const clouds = new THREE.Group(); G.add(clouds);
  if (P.clouds) { // stacked cumulus: two flat tones, no ink
    const m = new THREE.ShaderMaterial({ uniforms: { a: { value: C(P.cloud) }, b: { value: C(P.cloudS) }, c: { value: C(P.sky[2]) }, l: { value: new THREE.Vector3(.45, .8, .4).normalize() } }, vertexShader: 'varying vec3 n; varying float y; void main(){ n=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); y=w.y; gl_Position=projectionMatrix*viewMatrix*w; }',
      fragmentShader: `varying vec3 n; varying float y; uniform vec3 a,b,c,l; void main(){ float d=dot(normalize(n),l); vec3 k=mix(b,mix(b,a,.6),step(-.12,d)); k=mix(k,a,step(.2,d)); k=mix(c,k,smoothstep(2.,34.,y)*.75+.25); gl_FragColor=vec4(k,1.);
        #include <colorspace_fragment>
      }` });
    const N = Math.round(26 * P.clouds); for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2 + R() * .25, r = 170 + R() * 60, big = .6 + R() * 1.1, parts = [], n = 16 + R() * 12 | 0; for (let k = 0; k < n; k++) { const u = R() * 2 - 1, h = R() * (1 - u * u), rad = (4 + 7 * (1 - Math.abs(u)) * R() + 3) * big; const g = new THREE.SphereGeometry(rad, 20, 14); g.translate(u * 26 * big, h * 24 * big, (R() - .5) * 12 * big); parts.push(g); }
      const c = new THREE.Mesh(mergeGeometries(parts), m); c.position.set(Math.cos(a) * r, 12 + R() * 48, Math.sin(a) * r); c.rotation.y = -a + Math.PI / 2; clouds.add(c); } }
  if (P.stars) { const v = [], n = 1500; for (let i = 0; i < n; i++) { const y = R(), a = R() * 6.283, q = Math.sqrt(1 - y * y); v.push(Math.cos(a) * q * 390, y * 390, Math.sin(a) * q * 390); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); const p = new THREE.Points(g, new THREE.PointsMaterial({ color: '#fff', size: 2.6, sizeAttenuation: false, fog: false })); p.frustumCulled = false; G.add(p); }
  if (P.earth) { const e = makePlanet(24); e.position.set(-60, 62, -170); G.add(e); }
  if (P.city) { if (!gmode) { const road = new THREE.Mesh(new THREE.PlaneGeometry(P.wide ? 14 : 9, 220), toon(P.lit ? '#39405a' : '#5b6068', { rim: 0 })); road.rotation.x = -Math.PI / 2; road.position.y = .012; road.receiveShadow = true; G.add(road); for (let i = -20; i < 20; i++) { const d = new THREE.Mesh(new THREE.PlaneGeometry(.18, 2), new THREE.MeshBasicMaterial({ color: '#f4efe0' })); d.rotation.x = -Math.PI / 2; d.position.set(0, .02, i * 5); G.add(d); } }
    const cs = ['#f2b45c', '#e8785a', '#8cc4d8', '#f0dcb4', '#b6a4d8', '#7fb69a']; for (const s of [-1, 1]) for (let i = 0; i < 15; i++) { const h = 7 + R() * 20, b = makeBuilding(5.6 + R() * 2, h, 6.5, P.lit ? ['#3b4676', '#4c3f74', '#2f4a72', '#57416c'][R() * 4 | 0] : cs[R() * cs.length | 0], i, P.lit, gmode === 1); b.position.set(s * ((P.wide ? 14.5 : 10.5) + R()), 0, -72 + i * 7.6); b.rotation.y = -s * Math.PI / 2; G.add(b); } }

  if (P.mesas) for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283 + R() * .3, r = 24 + R() * 26, h = 7 + R() * 13, w = 3 + R() * 5, g = new THREE.Group(); let y = 0; for (let k = 0; k < 4; k++) { const q = h / 4, b = mesh(new THREE.CylinderGeometry(w * (1 - k * .1), w * (1.06 - k * .08), q, 9), ['#a5604e', '#bd7a5c', '#96544a', '#c98e6a'][k], { hard: true }); b.position.y = y + q / 2; b.rotation.y = k * .4 + i; y += q; g.add(b); } g.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); G.add(g); }
  let dn = 0; const targetPos = new THREE.Vector3();
  return { group: G, fog: RX?.fog ? new THREE.Fog(P.fogc || RX.fog[0], P.fogn || RX.fog[1], P.fogf || RX.fog[2]) : null, sun, amb, ground, clouds, P, setShadow,
    dent(x, z, r, depth, i = dn++) { U.dents.value[i % MAXDENT].set(x, z, r, depth); return i; }, // call each frame with the same i to animate
    update(t, focus) { U.time.value = t; RX?.update(t); clouds.rotation.y = t * .0025; if (focus) { sun.target.position.copy(focus); sun.position.copy(focus).addScaledVector(sunDir, 40); sky.position.copy(targetPos.set(focus.x, 0, focus.z)); } } };
}

export function makeTree(leaf = '#3d9a35', v = 0, s = 1) {
  const t = new THREE.Group(), tr = new THREE.CylinderGeometry(.13, .24, 1.7, 10); tr.translate(0, .85, 0); const trunk = mesh(tr, '#7a4a2c', { ink: 2.4 }); t.add(trunk); const crown = new THREE.Group(); t.add(crown); const r = rng(v + 3), m = toon(leaf);
  for (let i = 0; i < 5; i++) { const b = mesh(blob(.75 + r() * .3, .26, i + v * 7), m, { ink: 2.6 }); const a = i / 4 * 6.283; b.position.set(i ? Math.cos(a) * .7 : 0, i ? 1.75 + r() * .4 : 2.55, i ? Math.sin(a) * .7 : 0); crown.add(b); }
  t.scale.setScalar(s); t.userData = { trunk, crown }; return t;
}
export function makeRock(size = .5, color = '#8d8a94', seed = 1) {
  const g = new THREE.IcosahedronGeometry(1, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + .26 * Math.sin(p.getX(i) * 5.1 + seed) * Math.cos(p.getY(i) * 4.3 + seed * 2) + .14 * Math.sin(p.getZ(i) * 7 + seed * 3); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * .8, p.getZ(i) * k); }
  const m = mesh(g, color, { hard: true, ink: 2.8 }); m.scale.setScalar(size); m.rotation.y = seed; return m;
}
export function makePlanet(r = 1, { water = '#2f86d6', land = '#5cb24c', cloud = '#ffffff' } = {}) {
  const G = new THREE.Group(), R = rng(5); G.add(mesh(new THREE.SphereGeometry(r, 48, 32), water, { ink: 4 })); const put = (c, n, lo, hi, lift) => { for (let i = 0; i < n; i++) { const v = new THREE.Vector3(R() - .5, R() - .5, R() - .5).normalize(), s = lerp(lo, hi, R()) * r, b = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 12), toon(c)); b.scale.set(s, s * (.6 + R() * .5), r * .05); b.position.copy(v).multiplyScalar(r * lift); b.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), v); G.add(b); } }; put(land, 24, .16, .42, .972); put(cloud, 13, .1, .3, 1.02); return G;
}
export function makeBuilding(w, h, d, color, seed = 0, lit = 0, mirror = false) {
  const G = new THREE.Group(), R = rng(seed + 9), b = mesh(new THREE.BoxGeometry(w, h, d), color, { hard: true }); b.position.y = h / 2; G.add(b); const gl = lit ? new THREE.MeshBasicMaterial() : toon('#4f7fa8', { rim: .5 }), fl = Math.floor(h / 1.7), n = Math.floor(w / 1.25), im = new THREE.InstancedMesh(new THREE.BoxGeometry(.72, 1.0, .08), gl, Math.max(1, fl * n)), M = new THREE.Matrix4(); let k = 0; for (let i = 0; i < fl; i++) for (let j = 0; j < n; j++) { if (lit) { const q = R(); im.setColorAt(k, new THREE.Color(q < .52 ? '#232a4c' : q < .8 ? '#ffcf7a' : q < .92 ? '#7fd8ff' : '#ff7ab0').multiplyScalar(q < .52 ? 1 : 1.25)); } im.setMatrixAt(k++, M.makeTranslation((j - (n - 1) / 2) * 1.2, i * 1.7 + 1.1, d / 2 + .02)); } im.frustumCulled = false; G.add(im); if (mirror) { const q = new THREE.Group(), i2 = im.clone(); i2.frustumCulled = false; q.scale.y = -1; q.add(i2); G.add(q); } const c = mesh(new THREE.BoxGeometry(w + .3, .35, d + .3), new THREE.Color(color).multiplyScalar(.8).getStyle(), { hard: true }); c.position.y = h; G.add(c); return G;
}
