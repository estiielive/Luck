// Film finish: HDR glow, colour grade, directional/zoom blur, lens fringing, and two-tone manga "impact frames".
import * as THREE from 'three';
export const GRADES = {
  neutral: {}, 
  warm: { gain: [1.08, 1, .88], lift: [.03, .012, 0], con: 1.05, sat: 1.08, vig: .35, bloom: .8 },
  memory: { gain: [1.12, 1.02, .86], lift: [.09, .06, .03], con: .9, sat: .72, vig: .75, bloom: 1.5, soft: .5 },
  lab: { gain: [.86, 1.04, 1.02], lift: [0, .018, .026], con: 1.14, sat: .8, vig: .6, bloom: 1 },
  lens: { gain: [.95, 1, 1.08], lift: [0, .008, .028], con: 1.14, sat: .98, vig: .42, bloom: .95 },
  dusk: { gain: [1.06, .98, .96], lift: [.012, 0, .035], con: 1.1, sat: 1, vig: .42, bloom: .95 },
  storm: { gain: [.94, 1, 1.1], lift: [0, .01, .03], con: 1.18, sat: .86, vig: .55, bloom: 1.1 },
  truth: { gain: [1.07, .99, .92], lift: [.015, .005, .01], con: 1.06, sat: .92, vig: .45, bloom: 1 },
  villain: { gain: [1.12, .74, .76], lift: [.03, 0, .015], con: 1.22, sat: .78, vig: .8, bloom: 1.25 },
  evil: { gain: [1.12, .98, .97], lift: [.035, .008, .03], con: 1.1, sat: .95, vig: .45, bloom: .95 },
};
const VS = 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }';
export class Post {
  constructor(gl, W, H) {
    this.gl = gl; const o = { type: THREE.HalfFloatType, depthBuffer: false }; this.rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }); const w = W >> 2, h = H >> 2; this.b1 = new THREE.WebGLRenderTarget(w, h, o); this.b2 = new THREE.WebGLRenderTarget(w, h, o); this.b3 = new THREE.WebGLRenderTarget(w >> 1, h >> 1, o); this.b4 = new THREE.WebGLRenderTarget(w >> 1, h >> 1, o);
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.q); const M = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: 'varying vec2 v;' + f, depthTest: false, depthWrite: false }), U = v => ({ value: v });
    this.mB = M({ t: U(null), k: U(1.15) }, 'uniform sampler2D t; uniform float k; void main(){ vec3 c=min(texture2D(t,v).rgb,vec3(6.)); float l=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c*smoothstep(k,k+.6,l),1.); }');
    this.mG = M({ t: U(null), d: U(new THREE.Vector2()) }, 'uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,v).rgb*.227; c+=(texture2D(t,v+d*1.385).rgb+texture2D(t,v-d*1.385).rgb)*.316; c+=(texture2D(t,v+d*3.231).rgb+texture2D(t,v-d*3.231).rgb)*.0703; gl_FragColor=vec4(c,1.); }');
    this.mF = M({ t: U(null), g1: U(null), g2: U(null), gain: U(new THREE.Vector3(1, 1, 1)), lift: U(new THREE.Vector3()), con: U(1), sat: U(1), vig: U(0), bloom: U(.8), soft: U(0), ca: U(0), blur: U(new THREE.Vector2()), zoom: U(0), ctr: U(new THREE.Vector2(.5, .5)), imp: U(0), acc: U(new THREE.Color('#ff1e2d')), glitch: U(0), time: U(0), fade: U(0), asp: U(W / H) }, `
      uniform sampler2D t,g1,g2; uniform vec3 gain,lift,acc; uniform float con,sat,vig,bloom,soft,ca,zoom,imp,glitch,time,fade,asp; uniform vec2 blur,ctr;
      vec3 S(vec3 c){ c=max(c,0.); return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c)); } float h1(float n){ return fract(sin(n)*43758.5453); }
      vec3 get(vec2 p){ vec2 e=(p-ctr)*ca; vec3 c=texture2D(t,p).rgb; if(ca>0.) c=vec3(texture2D(t,p+e).r,c.g,texture2D(t,p-e).b); return c; }
      void main(){ vec2 p=v; if(glitch>0.){ float r=floor(v.y*28.); float n=h1(r+floor(time*24.)*7.); p.x+=(n-.5)*step(1.-glitch*.7,h1(r*3.1+floor(time*24.)))*.16*glitch; }
        vec3 c; if(imp>.5){ c=texture2D(t,p).rgb; float l=dot(S(c),vec3(.3,.55,.15)); float k=smoothstep(.40,.43,l); vec3 A=vec3(.02,.015,.03), B=vec3(1.); if(imp<1.5) c=mix(B,A,k); else if(imp<2.5) c=mix(A,B,smoothstep(.2,.23,l)); else c=mix(A,acc,k); gl_FragColor=vec4(c,1.); return; }
        if(zoom>0.||dot(blur,blur)>0.){ c=vec3(0.); vec2 d=(p-ctr)*zoom; for(int i=0;i<10;i++){ float f=float(i)/9.-.5; c+=texture2D(t,p-d*(f+.5)+blur*f).rgb; } c*=.1; } else c=get(p);
        vec3 gl=texture2D(g1,p).rgb*.6+texture2D(g2,p).rgb*.8; c+=gl*bloom; c=mix(c,texture2D(g2,p).rgb+c*.75,soft*.0);
        if(glitch>0.) { c.r=mix(c.r,texture2D(t,p+vec2(.012*glitch,0.)).r,.9); c.b=mix(c.b,texture2D(t,p-vec2(.012*glitch,0.)).b,.9); }
        c=S(c/(1.+max(vec3(0.),c-1.)*.35)); c=c*gain+lift*(1.-c); c=(c-.5)*con+.5; float L=dot(c,vec3(.3,.59,.11)); c=mix(vec3(L),c,sat);
        vec2 q=(v-.5)*vec2(min(asp,1.8),1.); c*=1.-vig*smoothstep(.32,1.1,length(q)); c+=(h1(dot(v,vec2(12.9898,78.233))*99.+time)-.5)*.012; gl_FragColor=vec4(c*(1.-fade),1.); }`);
  }
  pass(m, dst) { this.q.material = m; this.gl.setRenderTarget(dst); this.gl.render(this.sc, this.cam); }
  render(scene, cam, g = {}, x = {}) {
    const gl = this.gl, u = this.mF.uniforms; gl.setRenderTarget(this.rt); gl.render(scene, cam);
    if (!x.impact) { const B = (s, d, v) => { this.mG.uniforms.t.value = s.texture; this.mG.uniforms.d.value.set(...v); this.pass(this.mG, d); }; this.mB.uniforms.t.value = this.rt.texture; this.pass(this.mB, this.b1); const a = 1 / this.b1.width, b = 1 / this.b1.height; B(this.b1, this.b2, [a, 0]); B(this.b2, this.b1, [0, b]); B(this.b1, this.b3, [a * 2, 0]); B(this.b3, this.b4, [0, b * 2]); B(this.b4, this.b3, [a * 4, 0]); B(this.b3, this.b4, [0, b * 4]); }
    u.t.value = this.rt.texture; u.g1.value = this.b1.texture; u.g2.value = this.b4.texture; u.gain.value.set(...(g.gain || [1, 1, 1])); u.lift.value.set(...(g.lift || [0, 0, 0])); u.con.value = g.con ?? 1.04; u.sat.value = x.sat ?? g.sat ?? 1; u.vig.value = g.vig ?? .25; u.bloom.value = (g.bloom ?? .8) * (x.bloom ?? 1);
    u.ca.value = x.ca || 0; u.blur.value.set(...(x.blur || [0, 0])); u.zoom.value = x.zoom || 0; u.ctr.value.set(...(x.ctr || [.5, .5])); u.imp.value = x.impact || 0; u.glitch.value = x.glitch || 0; u.time.value = x.time || 0; u.fade.value = x.fade || 0; this.pass(this.mF, null);
  }
}
