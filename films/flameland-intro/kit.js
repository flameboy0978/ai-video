// Shared toolkit: easing, low-poly builder, lights, post chain.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
export { THREE, RoundedBoxGeometry };
export const W = innerWidth, H = innerHeight, V = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, p) => a + (b - a) * p, seg = (t, a, b) => clamp((t - a) / (b - a));
export const eo = p => 1 - Math.pow(1 - p, 4), ei = p => p * p * p, eio = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2, ss = p => p * p * (3 - 2 * p);
export const back = (p, s = 1.7) => p <= 0 ? 0 : 1 + (s + 1) * Math.pow(p - 1, 3) + s * Math.pow(p - 1, 2);
export const pop = (t, a, k = 9, w = 15) => { const s = t - a; return s <= 0 ? 0 : 1 - Math.exp(-k * s) * Math.cos(w * s); };
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const hash = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
// ---- builder: many primitives, vertex colours, one mesh
export class Build {
  constructor(seed = 1) { this.L = []; this.E = []; this.R = rng(seed); }
  add(g, c, { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s = 1, j = .05, glow = 0 } = {}) {
    if (g.index) g = g.toNonIndexed(); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g.computeVertexNormals();
    const m = new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), Array.isArray(s) ? V(...s) : V(s, s, s)); g.applyMatrix4(m);
    const k = 1 + (this.R() - .5) * 2 * j, q = new THREE.Color(c).multiplyScalar(glow || k), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([q.r, q.g, q.b], i * 3);
    g.setAttribute('color', new THREE.BufferAttribute(a, 3)); (glow ? this.E : this.L).push(g); return this;
  }
  box(x, y, z, w, h, d, c, o = {}) { return this.add(new THREE.BoxGeometry(w, h, d), c, { x, y: y + h / 2, z, ...o }); }          // y is the bottom
  rbox(x, y, z, w, h, d, c, o = {}) { return this.add(new RoundedBoxGeometry(w, h, d, 2, o.r || Math.min(w, h, d) * .22), c, { x, y: y + h / 2, z, ...o }); }
  cone(x, y, z, r, h, c, o = {}) { return this.add(new THREE.ConeGeometry(r, h, o.n || 6), c, { x, y: y + h / 2, z, ...o }); }
  cyl(x, y, z, r, h, c, o = {}) { return this.add(new THREE.CylinderGeometry(o.r2 ?? r, r, h, o.n || 8), c, { x, y: y + h / 2, z, ...o }); }
  ico(x, y, z, r, c, o = {}) { return this.add(new THREE.IcosahedronGeometry(r, o.det || 0), c, { x, y, z, ...o }); }
  mesh() { const g = new THREE.Group(); if (this.L.length) { const m = new THREE.Mesh(mergeGeometries(this.L), LAM); m.castShadow = m.receiveShadow = true; g.add(m); } if (this.E.length) g.add(new THREE.Mesh(mergeGeometries(this.E), GLOW)); return g; }
}
export const LAM = new THREE.MeshLambertMaterial({ vertexColors: true });
export const GLOW = new THREE.MeshBasicMaterial({ vertexColors: true, fog: false });
const mc = {}; export const lam = c => mc[c] || (mc[c] = new THREE.MeshLambertMaterial({ color: c }));
export const glow = (c, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), fog: false });
// ---- a world: scene with sky, fog, key and fill light
export function world({ top, hor, bot, fog = [22, 90], sun = 0xfff0d8, sunI = 2.6, dir = [-6, 9, 6], fill = [0xbfd8ff, 0x7a5a48, 1.5], rim = 0xff9a4a, rimI = 1.1, span = 13, stars = 0 }) {
  const s = new THREE.Scene(); s.fog = new THREE.Fog(hor, ...fog);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(180, 24, 16), new THREE.ShaderMaterial({ side: 1, depthWrite: false, fog: false, uniforms: { a: { value: new THREE.Color(top) }, b: { value: new THREE.Color(hor) }, c: { value: new THREE.Color(bot ?? hor) }, st: { value: stars } },
    vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p;uniform vec3 a,b,c;uniform float st;float h(vec3 q){return fract(sin(dot(q,vec3(12.99,78.23,37.7)))*43758.5);}void main(){vec3 n=normalize(p);vec3 k=mix(b,a,smoothstep(0.,.55,n.y));k=mix(k,c,smoothstep(0.,-.25,n.y));vec3 g=floor(n*70.);vec3 f=fract(n*70.)-.5;k+=st*step(.985,h(g))*smoothstep(.32,.0,length(f))*smoothstep(.05,.4,n.y);gl_FragColor=vec4(k,1.);}' })); s.add(sky); s.sky = sky;
  const k = new THREE.DirectionalLight(sun, sunI); k.position.set(...dir).multiplyScalar(2.2); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); const c = k.shadow.camera; c.left = c.bottom = -span; c.right = c.top = span; c.near = 1; c.far = 70; k.shadow.bias = -.0006; k.shadow.normalBias = .03; k.shadow.radius = 3; s.add(k, k.target); s.key = k; k.userData.d = V(...dir).multiplyScalar(2.2);
  s.add(new THREE.HemisphereLight(...fill)); const r = new THREE.DirectionalLight(rim, rimI); r.position.set(-dir[0], 4, -dir[2]); s.add(r); s.rim = r;
  s.follow = (x, z) => { k.target.position.set(x, 0, z); k.position.copy(k.userData.d).add(k.target.position); };
  return s;
}
// ---- pixelfx sprite sheets on camera-facing planes
export async function sheet(name) { const j = await (await fetch(`assets/${name}.json`)).json(), t = await new THREE.TextureLoader().loadAsync(`assets/${name}.png`); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; t.colorSpace = THREE.SRGBColorSpace; return { j, t }; }
export function fx(S, px, { gain = 1.25, depthTest = true } = {}) { const { cols, rows, n, w, h, fps } = S.j, t = S.t.clone(); t.repeat.set(1 / cols, 1 / rows); t.needsUpdate = true;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w * px, h * px), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, depthTest, fog: false, color: new THREE.Color(gain, gain, gain) })); m.renderOrder = 5; m.visible = false;
  m.play = (dt, cam, rate = 1) => { const f = Math.floor(dt * fps * rate); m.visible = f >= 0 && f < n; if (m.visible) { t.offset.set((f % cols) / cols, 1 - (Math.floor(f / cols) + 1) / rows); m.quaternion.copy(cam.quaternion); } }; return m; }
// ---- soft glow billboard
const gt = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), l = g.createRadialGradient(64, 64, 0, 64, 64, 64); l.addColorStop(0, 'rgba(255,255,255,1)'); l.addColorStop(.3, 'rgba(255,255,255,.42)'); l.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = l; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
export const halo = (c, s, o = .5) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: gt, color: c, transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.scale.setScalar(s); return m; };
// ---- instanced bits (sparks, snow, debris). upd(i) returns [x,y,z,scale,rot]
export function bits(n, geo, mat) { const m = new THREE.InstancedMesh(geo, mat, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(); m.frustumCulled = false;
  m.each = f => { for (let i = 0; i < n; i++) { const [x, y, z, s, r = 0] = f(i); e.set(r, r * 1.3, r * .7); M.compose(V(x, y, z), q.setFromEuler(e), V(s, s, s)); m.setMatrixAt(i, M); } m.instanceMatrix.needsUpdate = true; }; return m; }
// ---- post: MSAA, bloom, filmic shoulder, saturation, vignette, HUD on top
const VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
export function makePost(r) {
  const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...o }), main = rt(W, H, { samples: 4, depthBuffer: true });
  const L = [2, 3, 4].map(k => [rt(W >> k, H >> k), rt(W >> k, H >> k)]), q = (fs, u) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false }));
  const br = q('varying vec2 vUv;uniform sampler2D t;uniform vec2 px;void main(){vec3 s=vec3(0.);for(int x=0;x<2;x++)for(int y=0;y<2;y++){vec3 c=min(texture2D(t,vUv+(vec2(x,y)-.5)*px*2.).rgb,vec3(5.));float l=max(c.r,max(c.g,c.b));s+=c*smoothstep(.95,1.7,l);}gl_FragColor=vec4(s*.25,1.);}', { t: { value: main.texture }, px: { value: new THREE.Vector2(1 / W, 1 / H) } });
  const bl = q('varying vec2 vUv;uniform sampler2D t;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float f=float(i),g=exp(-f*f/14.);s+=texture2D(t,vUv+d*f).rgb*g;w+=g;}gl_FragColor=vec4(s/w,1.);}', { t: { value: null }, d: { value: new THREE.Vector2 } });
  const fin = q(`varying vec2 vUv;uniform sampler2D t,b0,b1,b2,tH;uniform float bloom,sat,vig,fade,flash,ca,expo,zoom;uniform vec3 fcol;
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}vec3 sh(vec3 x){vec3 k=vec3(.72);return mix(x,k+(1.-k)*(1.-exp(-(x-k)/(1.-k))),step(k,x));}
    void main(){vec2 c=vUv-.5;float r2=dot(c,c);vec3 x;if(zoom>.001){x=vec3(0.);float j=h(gl_FragCoord.xy);for(int i=0;i<10;i++){float f=(float(i)+j)/10.;x+=texture2D(t,.5+c*(1.-zoom*f)).rgb;}x/=10.;}else{vec2 o=c*r2*ca;x=vec3(texture2D(t,vUv+o).r,texture2D(t,vUv).g,texture2D(t,vUv-o).b);}
      x=x*expo+(texture2D(b0,vUv).rgb*.5+texture2D(b1,vUv).rgb*.4+texture2D(b2,vUv).rgb*.35)*bloom;x+=fcol*flash*(.55+1.5*exp(-r2*7.));x*=1.-smoothstep(.12,.62,r2)*vig;x=sh(x);float l=dot(x,vec3(.2126,.7152,.0722));x=max(mix(vec3(l),x,sat),0.);x*=fade;
      vec4 hu=texture2D(tH,vUv);x=mix(x,hu.rgb,hu.a);x=mix(12.92*x,1.055*pow(max(x,0.),vec3(1./2.4))-.055,step(.0031308,x));gl_FragColor=vec4(x+(h(gl_FragCoord.xy)-.5)/255.,1.);}`,
    { t: { value: main.texture }, b0: { value: L[0][0].texture }, b1: { value: L[1][0].texture }, b2: { value: L[2][0].texture }, tH: { value: null }, bloom: { value: .7 }, sat: { value: 1.12 }, vig: { value: .4 }, fade: { value: 1 }, flash: { value: 0 }, fcol: { value: new THREE.Color(1, .9, .75) }, ca: { value: .004 }, expo: { value: 1 }, zoom: { value: 0 } });
  const u = bl.material.uniforms, pass = (src, d, dst) => { u.t.value = src.texture; u.d.value.set(...d); r.setRenderTarget(dst); bl.render(r); };
  return { u: fin.material.uniforms, render(s, cam) { r.setRenderTarget(main); r.clear(); r.render(s, cam); r.setRenderTarget(L[0][1]); br.render(r); let src = L[0][1];
    L.forEach(([a, b], i) => { const w = a.width, h = a.height; if (i) { pass(src, [1 / w, 0], b); pass(b, [0, 1 / h], a); } else { const tmp = L[0][0]; pass(src, [1 / w, 0], tmp); pass(tmp, [0, 1 / h], b); pass(b, [.5 / w, .5 / h], a); } src = a; }); r.setRenderTarget(null); fin.render(r); } };
}
