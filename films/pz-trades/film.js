import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { clamp, lerp, seg, eio, eo, ei, back, track, mulberry, hash, ss } from '/core/lib.js';
import { DUR, S, T, EV } from './timeline.js';
import * as G from './gfx.js'; import * as U from './ui.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const r = G.makeRenderer(), post = G.makePost(r), env = G.makeEnv(r);
await Promise.all(['800 20px Mont', '500 20px Inter', '700 20px Inter', '600 20px JB'].map(f => document.fonts.load(f)));
const font = await G.loadFont('fonts/Montserrat-800-sub.ttf');
const burst = await new THREE.TextureLoader().loadAsync('assets/collect-burst.png'); burst.magFilter = burst.minFilter = THREE.NearestFilter; burst.generateMipmaps = false; burst.colorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x010204);
const zone = () => { const g = new THREE.Group(); scene.add(g); return g; }, zLogo = zone(), zMkt = zone(), zDash = zone();
const add = (p, geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); p.add(m); return m; };
const glow = (c, k = 1) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(c) }, k: { value: k } }, vertexShader: `varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec2 u;uniform vec3 c;uniform float k;void main(){float d=length(u-.5)*2.;float a=pow(max(0.,1.-d),2.4);gl_FragColor=vec4(c*a*k,1.);}` });
// light beam: a comet head with a long tail
const beamMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 }, sym: { value: 0 }, w: { value: 1 } }, vertexShader: `varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec2 u;uniform float k,sym,w;void main(){float y=abs(u.y-.5)*2.;float tail=mix(pow(u.x,2.2)*smoothstep(1.,.985,u.x),smoothstep(0.,.35,min(u.x,1.-u.x)/max(w,.001)),sym);float c=exp(-y*y*2200.)*4.+exp(-y*y*150.)*.35+exp(-y*y*18.)*.05;gl_FragColor=vec4(mix(vec3(.05,.33,1.),vec3(.8,.92,1.),exp(-y*y*900.))*c*tail*k,1.);}` });
// glossy black floor
const floors = []; function floor(y, w = 90, d = 60, k = .55, fall = .16) {
  const f = new Reflector(new THREE.PlaneGeometry(w, d), { textureWidth: 960, textureHeight: 540, clipBias: .003, multisample: 0, shader: { name: 'floor', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, k: { value: k }, fall: { value: fall } },
    vertexShader: `uniform mat4 textureMatrix;varying vec4 q;varying vec3 w;void main(){q=textureMatrix*vec4(position,1.);w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `uniform sampler2D tDiffuse;uniform float k,fall;varying vec4 q;varying vec3 w;void main(){vec2 p=q.xy/q.w;vec3 s=vec3(0.);float n=0.;for(int i=-3;i<=3;i++)for(int j=-1;j<=1;j++){float g=exp(-float(i*i)*.16-float(j*j)*.6);s+=min(texture2D(tDiffuse,p+vec2(float(j)*.0022,float(i)*.0052)).rgb,vec3(3.))*g;n+=g;}
      float d=length(w.xz-cameraPosition.xz);gl_FragColor=vec4(s/n*k*exp(-max(d-10.,0.)*fall*.35)+vec3(.0012,.002,.0042),1.);}` } });
  f.rotation.x = -Math.PI / 2; f.position.y = y; floors.push(f); return f; }
// dust with real depth: size and softness follow distance from focus
function dust(p, n, box, seed) { const R = mulberry(seed), pos = new Float32Array(n * 3), s = new Float32Array(n * 2); for (let i = 0; i < n; i++) { pos.set([(R() - .5) * box[0], (R() - .5) * box[1] + (box[3] || 0), (R() - .5) * box[2]], i * 3); s.set([R(), R()], i * 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 2));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, focus: { value: 12 }, k: { value: 1 }, bx: { value: 0 }, bk: { value: 0 } },
    vertexShader: `attribute vec2 s;uniform float t,focus,k,bx,bk;varying float a;varying vec3 c;varying float soft;void main(){vec3 p=position+vec3(sin(t*.21+s.x*40.)*.5+t*.05,sin(t*.17+s.y*50.)*.4+t*.03,cos(t*.13+s.x*70.)*.4);vec4 v=modelViewMatrix*vec4(p,1.);float z=-v.z;float coc=abs(1./focus-1./z)*150.;float px=1.6+s.x*2.2;gl_PointSize=min(px*9./z+coc,60.);soft=clamp(coc/8.,0.,1.);float tw=.55+.45*sin(t*(1.+s.y*2.5)+s.x*60.);a=k*tw*(.25+s.y)*.9/(1.+coc*coc*.06)*smoothstep(.3,1.6,z);float d=p.x-bx;c=mix(vec3(.62,.70,.82),vec3(.25,.55,1.),clamp(exp(-d*d*.35)*bk,0.,1.));a*=1.+exp(-d*d*.35)*bk*5.;gl_Position=projectionMatrix*v;}`,
    fragmentShader: `varying float a,soft;varying vec3 c;void main(){float d=length(gl_PointCoord-.5)*2.;if(d>1.)discard;float f=mix(pow(1.-d,1.6),smoothstep(1.,.8,d)*.75,soft);gl_FragColor=vec4(c*a*f,1.);}` });
  const q = new THREE.Points(g, m); q.frustumCulled = false; p.add(q); return m; }
const FACE = new THREE.PlaneGeometry(1, 1), plane = (p, tex, w, h, x = 0, y = 0, z = 0) => { const m = add(p, FACE, G.panelMat(tex), x, y, z); m.scale.set(w, h, 1); return m; };

// ---------- wordmark zone (opening and ending)
const silverM = G.metal(env), word = new THREE.Group(); zLogo.add(word);
const pz = G.text3D(font, 'PZ', 2.0, silverM, { depth: .24, track: .05 }), tr = G.text3D(font, 'TRADES', 2.0, silverM, { depth: .24, track: .05 });
const gap = 1.15, total = pz.width + gap + tr.width; pz.position.x = -total / 2 + pz.width / 2; tr.position.x = total / 2 - tr.width / 2; word.add(pz, tr); const WS = .76; word.scale.setScalar(WS); word.position.y = -.35; const gapX = (-total / 2 + pz.width + gap / 2) * WS, HALF = total / 2 * WS; silverM.u.uSize.value = 2;
zLogo.add(floor(-1.42, 90, 60, .34)); const dL = dust(zLogo, 700, [30, 14, 26, 1], 5);
const beam = add(zLogo, FACE, beamMat(), 0, 0, .95), bp = new THREE.PointLight(0x2f86ff, 0, 14, 1.6); zLogo.add(bp);
const back1 = add(zLogo, FACE, glow(0x0b3fa8, .0), 0, .6, -9); back1.scale.set(34, 15, 1);
const tagC = G.canvasTex(2200, 160), tag = plane(zLogo, tagC.t, 12.4, .9, 0, -.98, .3); tag.renderOrder = 5;
const legC = G.canvasTex(2200, 90), leg = plane(zLogo, legC.t, 12.6, .515, 0, -3.02, 2.2); leg.renderOrder = 6; leg.material.depthFunc = THREE.AlwaysDepth;
legC.g.font = '500 30px Inter'; U.txt(legC.g, 'Demonstration interface with fictional data. Signals are information only, not financial advice. Trading involves risk.', 1100, 54, '500 31px Inter', '#98a3b5', { al: 'center', ls: .5 }); legC.t.needsUpdate = true;

// ---------- market zone
const NC = 60, R = mulberry(9), cd = []; { let p = 2.6, v = 0; for (let i = 0; i < NC; i++) { v = v * .3 + (R() - .5) * 2.1 + Math.sin(i * .28) * .16; const o = p, c = clamp(p + v, 1.0, 5.2); cd.push({ o, c, h: Math.max(o, c) + R() * .45, l: Math.max(.2, Math.min(o, c) - R() * .45) }); p = c; } }
const box = new THREE.BoxGeometry(1, 1, 1), cm = () => { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: .35, roughness: .28, envMap: env, envMapIntensity: .55 }); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight+=diffuseColor.rgb*.42;\n#include <opaque_fragment>'); }; return m; };
const rows = [[0, 1, 1], [-5.5, 1.25, .28], [-11, 1.6, .12]].map(([z, sc, br], ri) => { const b = new THREE.InstancedMesh(box, cm(), NC), w = new THREE.InstancedMesh(box, b.material, NC); for (const m of [b, w]) { m.frustumCulled = false; for (let i = 0; i < NC; i++) { const k = cd[(i + ri * 17) % NC]; m.setColorAt(i, new THREE.Color(k.c >= k.o ? 0x17b877 : 0xe2354a).multiplyScalar(br)); } zMkt.add(m); } return { b, w, z, sc, ri }; });
zMkt.add(floor(0, 120, 70, .5)); const dM = dust(zMkt, 500, [36, 10, 24, 4], 8);
const grid = new THREE.GridHelper(120, 80, 0x2a5fb5, 0x16294a); grid.position.y = .01; grid.material.transparent = true; grid.material.opacity = .32; grid.material.depthWrite = false; zMkt.add(grid);
const LX = i => (i - NC / 2) * .62, lineN = 900, lg = new THREE.BufferGeometry(), lp = new Float32Array(lineN * 6), li = []; { const P = new THREE.CatmullRomCurve3(cd.map((k, i) => V(LX(i), k.c + .55, .42))).getPoints(lineN - 1); for (let i = 0; i < lineN; i++) { const q = P[i], n = P[Math.min(i + 1, lineN - 1)], a = P[Math.max(i - 1, 0)], dx = n.x - a.x, dy = n.y - a.y, L = Math.hypot(dx, dy), w = .028; lp.set([q.x - dy / L * w, q.y + dx / L * w, q.z, q.x + dy / L * w, q.y - dx / L * w, q.z], i * 6); if (i < lineN - 1) li.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } lg.userData = P; } lg.setAttribute('position', new THREE.BufferAttribute(lp, 3)); lg.setIndex(li);
const pl = add(zMkt, lg, new THREE.MeshBasicMaterial({ color: new THREE.Color(.35, .85, 2.6), side: 2 })); pl.frustumCulled = false; const head = add(zMkt, FACE, glow(0x4d9bff, 2.2)); head.scale.set(1.5, 1.5, 1);
const wMat = G.metal(env, { rough: .24 }), _s = (wMat.u.uSize.value = 1.02), WORDS = [['INTELLIGENT', T.w1, 5.05, 1.02], ['SIGNAL', T.w2, 3.52, 1.02], ['INFORMATION', T.w3, 1.99, 1.02]].map(([s, at, y, sz]) => { const g = G.text3D(font, s, sz, wMat, { depth: .2, track: .05 }); g.position.set(0, y, 4.2); zMkt.add(g); return { g, at, y }; });
const chips = [0, 1, 2].map(i => { const c = G.canvasTex(690, 450); const m = plane(zMkt, c.t, 2.5, 1.63, [-9.6, 4.2, 10][i], [5.0, 6.6, 4.4][i], [2.2, .8, 1.6][i]); return { c, m, i }; });
const bM = add(zMkt, FACE, glow(0x0a2f78, .34), 0, 5, -22); bM.scale.set(64, 22, 1);

// ---------- interface zone
const rig = new THREE.Group(); zDash.add(rig); const A = G.canvasTex(2560, 1440), B = G.canvasTex(2560, 1440), SG = G.canvasTex(1250, 950), CU = G.canvasTex(128, 128);
const fA = plane(rig, A.t, 16, 9), fB = plane(rig, B.t, 16, 9, 0, 0, -.04); fB.rotation.y = Math.PI;
const pAt = ([x, y], z) => V((x / 1920 - .5) * 16, (.5 - y / 1080) * 9, z);
const sides = [0, 1, 2].map(i => { const c = G.canvasTex(690, 450); return { c, i, m: plane(rig, c.t, 3.83, 2.5, 5.75, 2.35 - i * 2.72, .55) }; });
const sig = plane(rig, SG.t, 7.4, 5.624, 0, 0, 2.6); U.cursor(CU.g); CU.t.needsUpdate = true; const cur = plane(zDash, CU.t, .62, .62); cur.renderOrder = 9;
const px = [0, 1].map(() => { const tx = burst.clone(); tx.needsUpdate = true; tx.repeat.set(1 / 7, 1 / 6); const m = add(zDash, FACE, new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.renderOrder = 10; return m; });
zDash.add(floor(-5.3, 120, 70, .42)); const dD = dust(zDash, 420, [34, 16, 22, 0], 21), bD = add(zDash, FACE, glow(0x0a2f78, .5), 0, 1, -13); bD.scale.set(52, 26, 1);
const edge = add(rig, FACE, beamMat(), 0, 4.5, .06); edge.scale.set(16, 1.2, 1);

// ---------- camera: keys are [t,[x,y,z, lookx,looky,lookz, fov, focusDist, aperture, roll]]
const D = 15.4, KEYS = {
  logo: [[0, [-1.6, .5, 13.2, -.4, .1, 0, 34, 9, 26, 0]], [2.9, [-.35, .32, 14.4, 0, .05, 0, 34, 13.4, 10, 0]], [3.12, [-.25, .3, 13.7, 0, .02, 0, 34, 13.6, 4, 0]], [4.45, [.0, .22, 13.0, 0, 0, 0, 34, 13, 4, 0]], [4.8, [gapX * .75, .1, 7.5, gapX, 0, 0, 40, 9, 8, 0]], [5, [gapX, 0, .4, gapX, 0, -8, 52, 9, 8, 0]]],
  market: [[5, [-15, 1.0, 7.0, -6, 2.6, -6, 56, 7, 10, -.05]], [5.7, [-10.2, 1.5, 6.2, -4.4, 2.9, -1, 48, 8, 8, -.025]], [6.7, [-5.2, 2.2, 9.8, -1.4, 3.3, 0, 40, 10, 8, 0]], [8.2, [-.9, 3.3, 17.1, 0, 3.55, 0, 34, 12.9, 13, 0]], [10.5, [.7, 3.4, 16.3, .05, 3.55, 0, 34, 12.1, 13, 0]], [10.8, [2.4, 3.4, 15.4, 4, 3.6, 0, 36, 12, 13, 0]], [11, [9, 3.4, 13, 24, 3.6, 0, 42, 12, 13, .02]]],
  dash: [[11, [-14.5, 1.2, 13, -9.5, .5, 0, 38, 15, 7, .03]], [11.45, [-7.4, 1.5, 14.2, -.5, .1, 0, 36, 15.6, 7, .008]], [12.9, [-4.4, 1.1, 15.2, .35, .1, 0, 34, 15.8, 6, 0]], [14.6, [-1.6, .35, 12.8, -1.1, .15, 0, 34, 12.7, 7, 0]], [16.9, [.3, .1, 10.3, -.75, .05, 0, 34, 10.3, 8, 0]], [17.6, [1.6, .5, 12.4, .2, .3, 0, 34, 12.4, 7, 0]], [19.2, [2.8, .5, 14.9, .8, .1, 0, 34, 14.9, 7, 0]], [20, [2.1, .3, 14.6, 1.3, .05, .8, 34, 12.0, 26, 0]], [23, [.8, .1, 12.9, 1.65, .0, 1.5, 34, 10.3, 30, 0]], [25.55, [.1, .05, 12.7, 1.6, 0, 1.4, 34, 10.1, 30, 0]], [26.2, [0, .3, 17.6, 0, 0, 0, 34, 17.4, 8, 0]], [27, [-1.2, .35, D + .4, -.2, 0, 0, 34, 15.6, 7, 0]], [28.2, [-1.2, .2, 14.0, -1.0, .05, 0, 34, 14, 8, 0]], [28.9, [.6, .15, 13.4, .8, .1, 0, 34, 13.4, 8, 0]], [30.2, [2.0, .1, 11.4, 2.6, -.2, 0, 34, 11.4, 9, 0]], [31.5, [1.8, 0, 11.8, 2.3, -.75, 0, 34, 11.8, 9, 0]], [33, [.6, .15, 15.2, .3, 0, 0, 34, 15.2, 7, 0]], [34.2, [0, 0, 14.4, 0, 0, 0, 34, 14.4, 5, 0]]],
  outro: [[34.2, [0, 0, 14.4, 0, 0, 0, 34, 14, 6, 0]], [34.98, [0, .05, 13.6, 0, 0, 0, 34, 13.4, 4, 0]], [35.15, [0, .1, 14.5, 0, -.1, 0, 34, 14.2, 3, 0]], [38, [.5, .22, 14.9, 0, -.18, 0, 34, 14.7, 3, 0]], [43, [-.5, .25, 15.8, 0, -.2, 0, 34, 15.6, 3, 0]]],
}; const TR = Object.fromEntries(Object.entries(KEYS).map(([k, v]) => [k, track(v)]));
const which = t => t < 5 ? 'logo' : t < 11 ? 'market' : t < T.line ? 'dash' : 'outro';
const cam = new THREE.PerspectiveCamera(34, G.W / G.H, .05, 120), pc = cam.clone();
const setCam = (c, k, t) => { const q = TR[k](t); c.position.set(q[0], q[1], q[2]); c.up.set(Math.sin(q[9]), Math.cos(q[9]), 0); c.lookAt(q[3], q[4], q[5]); c.fov = q[6]; c.updateProjectionMatrix(); c.updateMatrixWorld(); return q; };
const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), draw = (C, w, h, f) => { C.g.setTransform(C.c.width / w, 0, 0, C.c.height / h, 0, 0); f(C.g); C.t.needsUpdate = true; };
function tagline(t, end) { draw(tagC, 2200, 160, g => { g.clearRect(0, 0, 2200, 160); if (!end) { const p = eo(seg(t, 3.25, 4.1)), s = 'TRADING SIGNAL TECHNOLOGY'; U.txt(g, s, 1100 + lerp(34, 17, p) / 2, 104, '600 64px Inter', U.silver(g, 58, 106), { al: 'center', ls: lerp(34, 17, p), a: p }); }
  else { const wd = ['TECHNOLOGY.', 'PRECISION.', 'INNOVATION.'], ls = 12; g.font = '600 64px Inter'; g.letterSpacing = ls + 'px'; const w = wd.map(s => g.measureText(s).width), sp = 44, tot = w.reduce((a, b) => a + b) + sp * 2; let x = 1100 - tot / 2; wd.forEach((s, i) => { const at = [T.t1, T.t2, T.t3][i], p = eo(seg(t, at - .05, at + .4)); U.txt(g, s, x + (1 - p) * 24, 104, '600 64px Inter', U.silver(g, 58, 106), { ls, a: p }); x += w[i] + sp; }); } }); }
function pixel(m, t, at, pos, s) { const f = Math.floor((t - at) * 30); m.visible = f >= 0 && f < 42; if (!m.visible) return; m.material.map.offset.set((f % 7) / 7, 1 - (Math.floor(f / 7) + 1) / 6); m.position.copy(pos); m.scale.set(s * 112 / 108, s, 1); m.quaternion.copy(cam.quaternion); }

window.DUR = DUR; window.EV = EV;
window.render = t => {
  const k = which(t), q = setCam(cam, k, t), first = { logo: 0, market: 5, dash: 11, outro: T.line }[k]; setCam(pc, k, Math.max(first, t - 1 / 110));
  const prev = M4.clone().multiplyMatrices(pc.projectionMatrix, pc.matrixWorldInverse), F = post.u.fin, end = k == 'outro'; zLogo.visible = k == 'logo' || end; zMkt.visible = k == 'market'; zDash.visible = k == 'dash';
  post.u.mb.focus.value = q[7]; post.u.mb.aper.value = q[8] * 2.2; F.seed.value = (t * 60) % 97; F.flash.value = 0; F.fade.value = 1; F.bloom.value = .42; F.streak.value = .16;
  if (zLogo.visible) {
    const hit = end ? T.final : T.hit, a = t - hit, lit = a < 0 ? 0 : 1, x = end ? 99 : lerp(-HALF - 4, HALF + 7, eio(seg(t, T.beam0, T.beam1)));
    silverM.u.uFront.value = end ? (a < 0 ? -99 : 99) : lerp(x, 99, seg(t, hit - .02, hit)); silverM.u.uLit.value = end ? 1.25 + 1.6 * Math.exp(-Math.max(a, 0) * 5) : a < 0 ? .22 : 1.25 + 1.5 * Math.exp(-a * 5);
    env && (scene.environmentRotation.set(0, 0, 0)); silverM.envMapRotation.set(.12 * Math.sin(t * .5), end ? .09 + .05 * Math.sin((t - 35) * .5) : (t - 3) * .16 - .1, 0);
    silverM.u.uSweep.value = end ? lerp(-9, 10, eio(seg(t, T.sweep, T.sweep + 1.3))) : lerp(-9, 10, eio(seg(t, 3.5, 4.4))); silverM.u.uSweepK.value = end ? 1.1 : .6;
    [...pz.letters, ...tr.letters].forEach((m, i) => { const s = end ? lerp(.90, 1, eo(seg(a, 0, .5))) : 1; m.position.z = lerp(end ? 0 : -.25, 0, eo(seg(a, 0, .4))); m.position.x = m.userData.x * s; m.visible = !(end && a < 0); });
    beam.material.uniforms.sym.value = end ? 1 : 0; beam.material.uniforms.w.value = 1; if (!end) { beam.scale.set(11, 2.2, 1); beam.position.set(x - 5.5, .0, .95); beam.material.uniforms.k.value = Math.min(seg(t, T.beam0, T.beam0 + .3), 1 - seg(t, 2.75, 3.0)); bp.position.set(x, .1, 1.6); bp.intensity = 60 * beam.material.uniforms.k.value; }
    else { const o = eio(seg(t, T.line, 34.9)); beam.scale.set(lerp(6.4, 22, o), 2.2, 1); beam.position.set(0, 0, .95); beam.material.uniforms.k.value = lerp(.8, 1.35, o) * (1 - eo(seg(a, 0, .45))); bp.position.set(0, 0, 3); bp.intensity = 26 * Math.exp(-Math.max(a, 0) * 3) * lit; }
    back1.material.uniforms.k.value = lit * (end ? .36 : .30) + lit * .7 * Math.exp(-a * 3); F.flash.value = lit * .5 * Math.exp(-a * 9);
    if (k == 'logo') F.flash.value += .9 * ei(seg(t, 4.8, 5)); tag.visible = end ? t > T.t1 - .1 : t > 3.2; if (tag.visible) tagline(t, end); tag.position.y = -.96; leg.visible = end && t > 36; leg.material.uniforms.uA.value = .9 * seg(t, 36, 37); leg.position.set(0, -3.42, 2.2);
    dL.uniforms.t.value = t; dL.uniforms.focus.value = q[7]; dL.uniforms.k.value = end ? .55 * lit : lerp(.0, .8, seg(t, 0, .8)); dL.uniforms.bx.value = x; dL.uniforms.bk.value = end ? 0 : beam.material.uniforms.k.value;
    if (end) F.fade.value = 1 - ss(seg(t, T.fade, 42.9)); F.streak.value = .16 + .5 * lit * Math.exp(-a * 4);
  }
  if (zMkt.visible) {
    const grow = i => back(seg(t, 4.2 + i * .022, 4.9 + i * .022), 1.1), S3 = V(1, 1, 1), P3 = V(0, 0, 0);
    rows.forEach(({ b, w, z, sc, ri }) => { for (let i = 0; i < NC; i++) { const c = cd[(i + ri * 17) % NC], s = Math.max(.001, grow(i)) * sc, br = 1 + .035 * Math.sin(t * 2.2 + i * .9), y0 = Math.min(c.o, c.c) * s, y1 = Math.max(c.o, c.c) * s * br; P3.set(LX(i) * sc, (y0 + y1) / 2, z); S3.set(.40 * sc, Math.max(.06, y1 - y0), .40 * sc); b.setMatrixAt(i, M4.compose(P3, QQ, S3)); P3.y = (c.h + c.l) / 2 * s; S3.set(.05 * sc, (c.h - c.l) * s, .05 * sc); w.setMatrixAt(i, M4.compose(P3, QQ, S3)); } b.instanceMatrix.needsUpdate = w.instanceMatrix.needsUpdate = true; });
    const lpn = lerp(.24, .99, 1 - Math.pow(1 - seg(t, 5, 10.9), 1.7)), hi = Math.floor(lpn * (lineN - 1)); lg.setDrawRange(0, hi * 6); head.position.copy(lg.userData[hi]); head.quaternion.copy(cam.quaternion);
    const dim = 1 - .62 * ss(seg(t, 6.8, 7.8)); rows.forEach(o => { o.b.material.color.setScalar(dim); }); pl.material.color.setRGB(.35 * dim, .85 * dim, 2.6 * dim);
    wMat.u.uFront.value = 99; wMat.u.uLit.value = 1.35; wMat.envMapRotation.set(.1, (t - 8) * .1, 0); wMat.u.uSweep.value = lerp(-9, 11, eio(seg(t, 8.9, 10.2))); wMat.u.uSweepK.value = .7;
    WORDS.forEach(({ g, at }) => g.letters.forEach((m, i) => { const p = seg(t, at - .22 + i * .016, at + .12 + i * .016), e = eo(p); m.visible = p > 0; m.position.set(m.userData.x, (1 - e) * -.9, (1 - e) * 2.4); m.rotation.x = (1 - e) * -1.1; }));
    chips.forEach(({ c, m, i }) => { draw(c, 460, 300, g => U.side(g, t, i)); const p = eo(seg(t, 5.9 + i * .25, 6.8 + i * .25)); m.material.uniforms.uA.value = p * .95; m.position.y = [5.0, 6.6, 4.4][i] + (1 - p) * -.8 + Math.sin(t * .8 + i) * .06; m.rotation.y = [.35, 0, -.35][i]; m.visible = i != 1; });
    dM.uniforms.t.value = t; dM.uniforms.focus.value = q[7]; dM.uniforms.k.value = .5; F.flash.value = .9 * (1 - eo(seg(t, 5, 5.35))); F.streak.value = .12;
  }
  if (zDash.visible) {
    let th = 0; if (t > T.flip0) { const p = t - T.flip0; th = t < 25.86 ? -.17 * eo(seg(t, T.flip0, 25.86)) : t < 26.4 ? lerp(-.17, 3.36, eio(seg(t, 25.86, 26.4))) : 3.1416 + .22 * Math.exp(-(t - 26.4) * 7) * Math.cos((t - 26.4) * 11); } rig.rotation.y = th; const flipLift = Math.sin(clamp(th / Math.PI) * Math.PI); rig.position.z = 0; rig.position.y = flipLift * .25;
    const frontOn = Math.cos(th) > 0; fA.visible = frontOn; fB.visible = !frontOn; const shade = 1 - .55 * (1 - Math.abs(Math.cos(th)));
    if (frontOn) { draw(A, 1920, 1080, g => U.dash(g, t)); fA.material.uniforms.uDim.value = shade * (1 - .45 * ss(seg(t, 19.5, 20.2)) * (1 - seg(t, 25.6, 25.8))); fA.material.uniforms.uA.value = 1; fA.material.uniforms.uSheen.value = lerp(-.6, 2.2, eio(seg(t, 11.2, 12.8))); fA.material.uniforms.uSheenK.value = .16; }
    else { draw(B, 1920, 1080, g => U.config(g, t)); fB.material.uniforms.uDim.value = shade; fB.material.uniforms.uSheen.value = lerp(-.5, 2, seg(t, 26.1, 27.1)); fB.material.uniforms.uSheenK.value = .14; }
    sides.forEach(({ c, m, i }) => { const p = eo(seg(t, 11.7 + i * .12, 12.5 + i * .12)), o = seg(t, 19.2 + i * .06, 19.6 + i * .06); m.visible = frontOn && p > 0 && o < 1; if (!m.visible) return; draw(c, 460, 300, g => U.side(g, t, i)); m.position.x = 5.75 + (1 - p) * 3 + o * o * 6; m.material.uniforms.uA.value = p * (1 - o); });
    const sp = seg(t, T.slide, T.ping), e = back(eo(sp), .9); sig.visible = frontOn && sp > 0; if (sig.visible) { draw(SG, 1000, 760, g => U.signal(g, t)); sig.position.set(lerp(15, 3.15, e), 0, 2.6); sig.rotation.y = lerp(-.9, -.10, eo(sp)); sig.material.uniforms.uA.value = 1; sig.material.uniforms.uDim.value = shade; sig.material.uniforms.uSheen.value = lerp(-.5, 2, eio(seg(t, 20, 21.2))); sig.material.uniforms.uSheenK.value = .14; }
    const ca = Math.min(seg(t, 11.9, 12.1), 1 - seg(t, 18.7, 19)) + Math.min(seg(t, 26.7, 26.9), 1 - seg(t, 32.3, 32.6)); cur.visible = ca > 0; if (cur.visible) { const c = U.curPos(t), s = .66 * (1 - .14 * U.curPress(t)); cur.position.copy(pAt([c[0] + 21, c[1] + 27], .28)); cur.scale.set(s, s, 1); cur.material.uniforms.uA.value = ca; }
    pixel(px[0], t, T.ping, V(.14, 2.06, 3.0), 1.7); pixel(px[1], t, T.save, pAt([1395, 902], .4), 2.0);
    edge.visible = t < 12.6; if (edge.visible) { const p = eio(seg(t, 11.05, 12.0)); edge.material.uniforms.k.value = 1 - seg(t, 12.0, 12.6); edge.scale.x = Math.max(.01, 16 * p); edge.position.x = -8 + 8 * p; }
    const s0 = seg(t, 33, 34); dD.uniforms.t.value = t; dD.uniforms.focus.value = q[7]; dD.uniforms.k.value = .4 * (1 - .6 * s0); bD.material.uniforms.k.value = .5 * (1 - s0); F.streak.value = .10 + .12 * s0;
  }
  post.render(scene, cam, prev);
};
window.READY = true;
