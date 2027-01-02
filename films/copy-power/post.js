// Ink & Ember: the finishing pass (WebGL2). Two worlds in one shader: the painted dusk, and the stopped world, redrawn as ink on warm paper.
// `drain` is a radius around `c`: inside it, time has stopped. What is alive (the time-stopper, the magic) lives in its own layer and keeps its colour.
const VS = `#version 300 es
in vec2 p; out vec2 uvI; void main(){ vec2 uv = p*.5+.5; uv.y = 1.-uv.y; uvI = uv; gl_Position = vec4(p,0,1); }`;
const FS = `#version 300 es
precision highp float; in vec2 uvI; out vec4 o; uniform vec4 lens; uniform sampler2D W, A, B, G, G2, Fr; uniform float has3, hasF, mb, gk; uniform vec2 R, c; uniform float drain, bleed, flash, inv, ca, T, vig, warm, dark, bp, tintA; uniform vec3 flashC, tint;
float h21(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float L(vec3 c){ return dot(c,vec3(.299,.587,.114)); }
vec3 sketch(vec2 u){ vec2 px = 1./R; vec3 w = texture(W,u).rgb; vec4 bb = texture(B,u); float l = L(w), b = L(bb.rgb)/max(bb.a,.05), e = 0.;
  float a0=L(texture(W,u+px*vec2(-1.6,-1.6)).rgb), a1=L(texture(W,u+px*vec2(1.6,-1.6)).rgb), a2=L(texture(W,u+px*vec2(-1.6,1.6)).rgb), a3=L(texture(W,u+px*vec2(1.6,1.6)).rgb);
  e = length(vec2(a1+a3-a0-a2, a2+a3-a0-a1)); vec2 s = u*R/R.y*1080.;
  float dodge = clamp(l/(b+.05),0.,1.1), ln = max(smoothstep(.9,.5,dodge), smoothstep(.16,.5,e)); ln *= .72+.28*n2(s*.35);
  float tone = smoothstep(.06,.62,b), h = .5+.5*sin((s.x+s.y)*.62+n2(s*.02)*5.), h2 = .5+.5*sin((s.x-s.y)*.62+n2(s*.02+9.)*5.);
  float hat = smoothstep(.62,.9,h+(n2(s*.12)-.5)*.5)*smoothstep(.5,.2,tone)*.42 + smoothstep(.66,.92,h2+(n2(s*.12+4.)-.5)*.5)*smoothstep(.22,.05,tone)*.4;
  vec3 pa = vec3(.957,.912,.832)*(.965+.05*n2(s*.9)+.035*n2(s*.05)); pa = mix(pa, vec3(.62,.58,.72), (1.-tone)*.5); pa = mix(pa, pa*vec3(1.03,.985,.94), tone);
  return mix(pa, vec3(.125,.1,.215), clamp(ln*.92+hat,0.,1.)); }
// the instant a power is copied: the same drawing as a blueprint, cream lines on navy, with a fine grid
vec3 blue(vec3 s, vec2 u){ float k = clamp((.9-L(s))*1.45,0.,1.); vec2 q = u*R/R.y*27.; vec2 f = abs(fract(q)-.5); float gr = smoothstep(.47,.5,max(f.x,f.y))*.16*(1.-.55*has3); vec3 n = mix(vec3(.055,.13,.34), vec3(.075,.18,.44), 1.-length(u-.5)); return mix(n + gr*vec3(.35,.55,.9), vec3(.90,.95,1.), pow(k,1.15)*.92); }
void main(){ vec2 d0 = uvI-.5; float asp = R.x/R.y; vec2 uv = uvI; if (lens.x>0.) { vec2 k = d0*vec2(asp,1.); float cs = cos(lens.w), sn = sin(lens.w); k = vec2(k.x*cs+k.y*sn, -k.x*sn+k.y*cs)/lens.x; uv = k/vec2(asp,1.)+.5+lens.yz; if (uv.x<0.||uv.x>1.) { uv.x = clamp(uv.x,.001,.999); } } vec2 q = (uv-c)*vec2(asp,1.); float r = length(q); vec2 dv = q/(r+1e-4);
  float edge = drain + (n2(dv*3.2+vec2(7.,T*3.))-.5)*.11 + (n2(dv*15.+31.)-.5)*.05, front = drain>.001 && drain<3. ? exp(-pow((r-edge)*16.,2.)) : 0.; vec2 u = uv - normalize(q+1e-5)/vec2(asp,1.)*front*.022;
  vec3 w; if (ca>.0001) { w = vec3(texture(W,u+d0*ca*.012).r, texture(W,u).g, texture(W,u-d0*ca*.012).b); } else w = texture(W,u).rgb;
  float in_ = drain>.001 ? smoothstep(.012,-.012,r-edge) : 0.; if (bleed>0.) in_ *= 1.-smoothstep(0.,.16, bleed*1.9 - (1.35-length(d0*vec2(1.15,1.5))*1.5) + (n2(uv*vec2(asp,1.)*6.)-.5)*.35);
  if (has3<.5) w = mix(w, w*w*vec3(.78,.62,.95)*1.12, dark); vec3 col = w; if (in_>0.) { vec3 sk = sketch(u); if (bp>0.) sk = mix(sk, blue(sk,u), bp); col = mix(w, sk, in_); } if (has3<.5) col *= mix(vec3(1.), tint, 1.-in_); col = mix(col, vec3(1.,.97,.9), front*.75); col = mix(col, vec3(.12,.09,.2), smoothstep(.035,.0,abs(r-edge-.03))*(drain>.001&&drain<2.5?.8:0.));
  vec4 a; if (abs(mb)>.002) { a = vec4(0.); float j = fract(52.9829189*fract(dot(floor(uvI*R),vec2(.06711056,.00583715)))); for (int i=0;i<26;i++) a += texture(A,u+vec2(mb*((float(i)+j)/26.-.5),0.)); a /= 26.; } else a = texture(A,u); a.rgb *= mix(vec3(1.), tint, tintA*(1.-in_)); col = col*(1.-a.a)+a.rgb; if (hasF>.5) { vec4 f = texture(Fr,vec2(uv.x,1.-uv.y)); if (in_>0.) f.rgb = mix(f.rgb, mix(vec3(.957,.912,.832), vec3(.07,.16,.40), bp)*f.a, in_); col = col*(1.-f.a)+f.rgb; } vec3 gl = texture(G,uv).rgb; if (has3>.5) gl = 1.-(1.-gl)*(1.-texture(G2,uv).rgb*gk*(1.-in_)*(1.-.8*a.a)); col = 1.-(1.-clamp(col,0.,1.))*(1.-gl*mix(1.,.72,in_));
  float v = smoothstep(1.05,.25,length(d0*vec2(1.25,1.15))); col *= mix(1.,mix(.62,1.,v),vig*(1.-in_*.45)); col = mix(col, col*vec3(1.05,1.,.95)+vec3(.012,.0,.014), warm*(1.-in_));
  if (inv>0.){ float m = smoothstep(.34,.5,L(col)); vec3 bw = mix(vec3(.07,.05,.14), vec3(1.,.97,.92), inv>1.5?1.-m:m); if (inv>2.5) bw = mix(vec3(.07,.05,.14), vec3(1.,.31,.7), m); col = bw; }
  col = mix(col, flashC, flash); o = vec4(col + (h21(uvI*R)-.5)*.010, 1.); }`;
export function makePost(cv, gl) {
  const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); return x; };
  const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); gl.useProgram(P);
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(P, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(P, 'p'), 2, gl.FLOAT, false, 0, 0);
  const U = n => gl.getUniformLocation(P, n), tx = ['W', 'A', 'B', 'G'].map((n, i) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); gl.uniform1i(U(n), i); return t; });
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); const loc = {}; for (const n of ['R', 'c', 'drain', 'bleed', 'flash', 'flashC', 'inv', 'ca', 'T', 'vig', 'warm', 'dark', 'bp', 'tint', 'tintA', 'has3', 'hasF', 'mb', 'gk', 'G2', 'Fr', 'lens']) loc[n] = U(n);
  const up = (i, s) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tx[i]); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, s); return tx[i]; }, bind = (i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); };
  // src: canvases [world, cast, blurred world, glow]; w3: the composed 3D picture { W, B, glow, front }, made by w3(texture of the world canvas)
  return (src, u, w3) => { let q = null; if (w3) { q = w3(up(0, src[0])); up(1, src[1]); up(3, src[3]); bind(0, q.W); bind(2, q.B); bind(4, q.glow); bind(5, q.front ?? tx[3]); } else src.forEach((s, i) => up(i, s)); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.useProgram(P); gl.bindVertexArray(vao); gl.uniform1i(loc.G2, 4); gl.uniform1i(loc.Fr, 5); gl.uniform1f(loc.has3, q ? 1 : 0); gl.uniform1f(loc.hasF, q?.front ? 1 : 0); gl.uniform1f(loc.gk, .8); gl.uniform4f(loc.lens, ...(u.lens ?? [0, 0, 0, 0]));
    gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(loc.R, cv.width, cv.height); gl.uniform2f(loc.c, ...(u.c ?? [.5, .5])); gl.uniform3f(loc.tint, ...(u.tint ?? [1, 1, 1])); gl.uniform3f(loc.flashC, ...(u.flashC ?? [1, .97, .9]));
    for (const [k, d] of [['drain', 0], ['bleed', 0], ['flash', 0], ['inv', 0], ['ca', 0], ['T', 0], ['vig', 1], ['warm', 1], ['dark', .28], ['bp', 0], ['tintA', .45], ['mb', 0]]) gl.uniform1f(loc[k], u[k] ?? d); gl.drawArrays(gl.TRIANGLES, 0, 3); };
}
