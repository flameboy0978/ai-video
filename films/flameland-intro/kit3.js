// Realistic kit: filmic post, image-based light, triplanar surface detail.
import * as THREE from 'three'; import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
export { THREE }; export const W = innerWidth, H = innerHeight;
export const V = (x, y, z) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, lerp = (a, b, t) => a + (b - a) * t;
export function renderer() { const r = new THREE.WebGLRenderer({ preserveDrawingBuffer: true }); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.outputColorSpace = THREE.LinearSRGBColorSpace; document.body.append(r.domElement); return r; }
// tileable height maps drawn in code -> normal maps
const cache = {};
export function detail(kind) {
  if (cache[kind]) return cache[kind]; const N = 256, h = new Float32Array(N * N); let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const noise = (f) => { const g = Array.from({ length: f * f }, R); return (x, y) => { const X = x / N * f, Y = y / N * f, i = X | 0, j = Y | 0, a = X - i, b = Y - j, s = q => q * q * (3 - 2 * q), G = (i, j) => g[(j % f) * f + i % f]; return lerp(lerp(G(i, j), G(i + 1, j), s(a)), lerp(G(i, j + 1), G(i + 1, j + 1), s(a)), s(b)); }; };
  const n1 = noise(16), n2 = noise(64), n3 = noise(128);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) h[y * N + x] = kind == 'wool' ? .6 * n3(x, y) + .5 * n2(x, y) + .25 * Math.sin((x + y) / N * Math.PI * 2 * 32) : kind == 'cotton' ? .5 * Math.sin(x / N * Math.PI * 64) * Math.sin(y / N * Math.PI * 64) + .2 * n3(x, y) : kind == 'skin' ? .7 * n3(x, y) + .5 * n2(x, y) : .5 * n1(x, y) + .3 * n2(x, y) + .3 * n3(x, y);
  const d = new Uint8Array(N * N * 4); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const g = (a, b) => h[((b + N) % N) * N + (a + N) % N], k = (y * N + x) * 4; d[k] = cl(.5 + (g(x - 1, y) - g(x + 1, y)) * .5) * 255; d[k + 1] = cl(.5 + (g(x, y - 1) - g(x, y + 1)) * .5) * 255; d[k + 2] = cl(h[y * N + x]) * 255; d[k + 3] = 255; }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return cache[kind] = t;
}
// fine bumps that stick to the rest pose, no UVs needed. Geometry needs a `rest` attribute.
export function bumpy(m, kind, scale, amt) {
  m.userData.clip = { value: -99 }; m.onBeforeCompile = s => { s.uniforms.clipY = m.userData.clip; s.uniforms.dMap = { value: detail(kind) }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 rest;varying vec3 vRest,vRN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest=rest;vRN=abs(normal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest,vRN;uniform sampler2D dMap;uniform float clipY;').replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    if(vRest.y<clipY)discard;{vec3 w=pow(vRN,vec3(4.));w/=w.x+w.y+w.z+1e-4;vec3 p=vRest*${scale.toFixed(3)};vec2 d=(texture2D(dMap,p.zy).xy-.5)*w.x+(texture2D(dMap,p.xz).xy-.5)*w.y+(texture2D(dMap,p.xy).xy-.5)*w.z;vec3 up=abs(normal.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.),tx=normalize(cross(up,normal)),ty=cross(normal,tx);normal=normalize(normal+(tx*d.x+ty*d.y)*${amt.toFixed(3)});}`); };
  m.customProgramCacheKey = () => kind + scale + amt; return m;
}
export function studio(r, { sky = 0x8fa3bd, ground = 0x2a2622, lights = [] } = {}) { // small emissive set -> soft reflections
  const s = new THREE.Scene(), c = new THREE.Color(sky), g = new THREE.Color(ground); s.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { a: { value: c }, b: { value: g } }, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;uniform vec3 a,b;void main(){gl_FragColor=vec4(mix(b,a,smoothstep(-.25,.35,p.y)),1.);}' })));
  lights.forEach(([x, y, z, w, h, col, k]) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); });
  const p = new THREE.PMREMGenerator(r), t = p.fromScene(s, .03).texture; p.dispose(); return t;
}
const VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
export function makePost(r) {
  const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...o }), main = rt(W, H, { samples: 4, depthBuffer: true });
  const L = [2, 3, 4, 5].map(k => [rt(W >> k, H >> k), rt(W >> k, H >> k)]), q = (fs, u) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false }));
  const br = q('varying vec2 vUv;uniform sampler2D t;uniform vec2 px;void main(){vec3 s=vec3(0.);for(int x=0;x<2;x++)for(int y=0;y<2;y++){vec3 c=min(texture2D(t,vUv+(vec2(x,y)-.5)*px*2.).rgb,vec3(12.));float l=max(c.r,max(c.g,c.b));s+=c*smoothstep(1.,3.,l)+c*.03;}gl_FragColor=vec4(s*.25,1.);}', { t: { value: main.texture }, px: { value: new THREE.Vector2(1 / W, 1 / H) } });
  const bl = q('varying vec2 vUv;uniform sampler2D t;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float f=float(i),g=exp(-f*f/14.);s+=texture2D(t,vUv+d*f).rgb*g;w+=g;}gl_FragColor=vec4(s/w,1.);}', { t: { value: null }, d: { value: new THREE.Vector2 } });
  const fin = q(`varying vec2 vUv;uniform sampler2D t,b0,b1,b2,b3,tH,tP;uniform float burn,neg,useH,bloom,sat,vig,fade,flash,ca,expo,zoom,grain,time,con;uniform vec3 fcol,lift,gain;
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
    float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.07+11.3;a*=.5;}return s;}
    vec3 aces(vec3 v){v=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*v;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.);}
    void main(){vec2 c=vUv-.5;float r2=dot(c,c);vec3 x;if(zoom>.001){x=vec3(0.);float j=h(gl_FragCoord.xy);for(int i=0;i<10;i++){float f=(float(i)+j)/10.;x+=texture2D(t,.5+c*(1.-zoom*f)).rgb;}x/=10.;}else{vec2 o=c*r2*ca;x=vec3(texture2D(t,vUv+o).r,texture2D(t,vUv).g,texture2D(t,vUv-o).b);}
      x+=(texture2D(b0,vUv).rgb*.4+texture2D(b1,vUv).rgb*.35+texture2D(b2,vUv).rgb*.3+texture2D(b3,vUv).rgb*.3)*bloom;x*=expo;x+=fcol*flash*(.55+1.5*exp(-r2*7.));x*=1.-smoothstep(.1,.62,r2)*vig;x=aces(x*1.7);
      float l=dot(x,vec3(.2126,.7152,.0722));x=max(mix(vec3(l),x,sat),0.);x=x*gain+lift*(1.-l);x=pow(max(x,0.),vec3(con));x*=fade;
      x=mix(12.92*x,1.055*pow(max(x,0.),vec3(1./2.4))-.055,step(.0031308,x));
      if(neg>.001){float m=dot(x,vec3(.33));vec3 iv=vec3(1.)-smoothstep(.12,.62,m)*vec3(.95,.97,1.);float an=atan(c.y,c.x*1.78);float ry=step(.80,vn(vec2(an*17.,floor(time*30.)*7.)))*smoothstep(.16,.42,length(c*vec2(1.78,1.)));iv=mix(iv,vec3(1.,.97,.9),ry);x=mix(x,iv,neg);}
      if(burn>-.5){vec2 q=vUv*vec2(1.78,1.);float f=fb(q*3.2+vec2(0.,-time*.5))*.95+fb(q*11.+vec2(3.,-time*1.6))*.18+vUv.y*.42-.18,e=f-(burn*1.55-.20);vec3 pv=texture2D(tP,vUv).rgb;pv*=smoothstep(-.02,.16,e)*vec3(1.,.93,.88)+vec3(.0);x=e>0.?pv:x;x+=vec3(1.,.36,.05)*exp(-abs(e)*17.)*1.15+vec3(1.,.8,.45)*exp(-abs(e)*70.)*1.1;}
      vec4 hu=texture2D(tH,vUv);hu.rgb=mix(12.92*hu.rgb,1.055*pow(max(hu.rgb,0.),vec3(1./2.4))-.055,step(.0031308,hu.rgb));hu.a*=useH;x=mix(x,hu.rgb,hu.a);x+=(h(gl_FragCoord.xy+fract(time)*91.)-.5)*grain*(1.-hu.a);gl_FragColor=vec4(x,1.);}`,
    { t: { value: main.texture }, b0: { value: L[0][0].texture }, b1: { value: L[1][0].texture }, b2: { value: L[2][0].texture }, b3: { value: L[3][0].texture }, tH: { value: null }, tP: { value: null }, burn: { value: -1 }, neg: { value: 0 }, useH: { value: 1 }, bloom: { value: .5 }, sat: { value: 1.08 }, vig: { value: .5 }, fade: { value: 1 }, flash: { value: 0 }, fcol: { value: new THREE.Color(1, .9, .75) }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, ca: { value: .006 }, expo: { value: 1 }, zoom: { value: 0 }, grain: { value: .02 }, time: { value: 0 }, con: { value: 1.06 } });
  const u = bl.material.uniforms, pass = (src, d, dst) => { u.t.value = src.texture; u.d.value.set(...d); r.setRenderTarget(dst); bl.render(r); };
  return { main, u: fin.material.uniforms, render(s, cam, dst = null) { r.setRenderTarget(main); r.clear(); r.render(s, cam); r.setRenderTarget(L[0][1]); br.render(r); let src = L[0][1];
    L.forEach(([a, b], i) => { const w = a.width, h = a.height; if (i) { pass(src, [1 / w, 0], b); pass(b, [0, 1 / h], a); } else { const tmp = L[0][0]; pass(src, [1 / w, 0], tmp); pass(tmp, [0, 1 / h], b); pass(b, [.5 / w, .5 / h], a); } src = a; }); r.setRenderTarget(dst); fin.render(r); r.setRenderTarget(null); } };
}
