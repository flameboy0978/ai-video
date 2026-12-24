// The avatar: a small ember person with fire for hair, a gaming headset, and an outfit for every world.
import { THREE, V, RoundedBoxGeometry, lerp, clamp, lam, glow, halo, hash } from './kit.js';
const RB = (w, h, d, r = .08) => new RoundedBoxGeometry(w, h, d, 3, r);
const M = (g, m, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.castShadow = true; q.receiveShadow = true; return q; };
const flameGeo = (() => { const p = [[0, -.12], [.13, -.08], [.2, .06], [.185, .2], [.12, .4], [.05, .6], [0, .74]].map(a => new THREE.Vector2(...a)); return new THREE.LatheGeometry(p, 7); })();
// inner flames are pushed a little toward the camera in depth only, so they always read as the hot core
const core = (c, k, off) => { const m = glow(c, k); if (off) m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
{vec4 q=projectionMatrix*vec4(mvPosition.xyz+normalize(-mvPosition.xyz)*${off.toFixed(3)},1.);gl_Position.z=q.z/q.w*gl_Position.w;}`); }; m.customProgramCacheKey = () => 'core' + off; return m; };
const FL = [[0, 0, -.02, 1.25, 0], [.2, -.03, 0, .95, -.35], [-.2, -.03, 0, .95, .35], [.1, 0, .16, .8, -.15], [-.12, 0, .15, .85, .2], [.33, -.14, -.02, .62, -.7], [-.33, -.14, -.02, .62, .7], [.08, -.03, -.24, .95, -.12], [-.12, -.05, -.22, .8, .2]];
export const POSE = { idle: { hip: 0, lean: 0, twist: 0, roll: 0, aL: [0, .18, .25], aR: [0, .18, .25], lL: [0, 0], lR: [0, 0], head: [0, 0, 0] } };
export function hero({ top = 0x2b2a33, trim = 0xff6a1f, pants = 0x1d2436, shoe = 0xf4efe6, blocky = false, hue = 'fire', skin = 0x2a1c1f, eye = 0xfff2c4 } = {}) {
  const g = new THREE.Group(), body = new THREE.Group(), hips = new THREE.Group(), chest = new THREE.Group(), head = new THREE.Group(); g.add(body); body.add(hips); const r = blocky ? .004 : .1;
  const mt = lam(top), mr = lam(trim), mp = lam(pants), ms = lam(shoe), mk = lam(skin);
  hips.position.y = .62; hips.add(chest); hips.add(M(RB(.46, .2, .32, Math.min(r, .07)), mp, 0, .0, 0));
  chest.add(M(RB(.56, .56, .36, r), mt, 0, .32, 0)); const zip = M(RB(.05, .46, .02, .008), mr, 0, .33, .182); chest.add(zip); chest.add(M(RB(.2, .15, .02, .009), mr, .14, .42, .182));                     // jacket, zip, badge
  if (!blocky) chest.add(M(new THREE.TorusGeometry(.2, .075, 8, 14), mt, 0, .6, -.03).rotateX(Math.PI / 2 - .25));
  chest.add(head); head.position.y = .64; const hs = blocky ? .8 : .86; head.add(M(RB(hs, blocky ? .8 : .74, blocky ? .8 : .74, blocky ? .004 : .24), mk, 0, .36, 0));
  // face
  const face = new THREE.Group(); head.add(face); face.position.set(0, .34, (blocky ? .405 : .375)); const em = glow(eye, 1.35), eyes = [-1, 1].map(s => { const e = new THREE.Mesh(blocky ? new THREE.BoxGeometry(.13, .17, .02) : RB(.125, .215, .03, .014), em); e.position.set(s * .165, .04, 0); face.add(e); return e; });
  const arc = new THREE.Mesh(new THREE.TorusGeometry(.085, .02, 6, 12, Math.PI), em); arc.rotation.z = Math.PI; arc.position.set(0, -.105, .0); const oh = new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, .03, 12).rotateX(Math.PI / 2), em); oh.position.set(0, -.14, 0); const grit = new THREE.Mesh(new THREE.BoxGeometry(.17, .035, .02), em); grit.position.set(0, -.13, 0); face.add(arc, oh, grit);
  // headset
  const hsG = new THREE.Group(); head.add(hsG); const hx = hs / 2 + .03; [-1, 1].forEach(s => { hsG.add(M(new THREE.CylinderGeometry(.17, .17, .13, 12).rotateZ(Math.PI / 2), lam(0xf4efe6), s * hx, .36, 0)); const ring = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, .14, 12).rotateZ(Math.PI / 2), glow(hue == 'ice' ? 0x3fc8ff : 0xff6a1f, 1.5)); ring.position.set(s * hx, .36, 0); hsG.add(ring); });
  const band = M(new THREE.TorusGeometry(hx, .04, 6, 20, Math.PI), lam(0xf4efe6), 0, .36, -.02); hsG.add(band); const mic = M(new THREE.CylinderGeometry(.018, .018, .3, 6).rotateX(Math.PI / 2 - .3), lam(0xf4efe6), -hx, .21, .18); hsG.add(mic); hsG.add(M(new THREE.IcosahedronGeometry(.05), lam(0x1a1a20), -hx, .16, .33));
  // fire hair
  const C = hue == 'ice' ? [0x1a7dff, 0x4fd0ff, 0xe8fbff] : [0xff3a0a, 0xff8a12, 0xffe066], fl = new THREE.Group(); head.add(fl); fl.position.set(0, blocky ? .78 : .7, 0); const tongues = [], CM = C.map((c, k) => core(c, [1.05, 1.15, 1.3][k], k * .17));
  FL.forEach((f, i) => C.forEach((c, k) => { const geo = blocky ? new THREE.BoxGeometry(.26, .6, .26).translate(0, .22, 0) : flameGeo, m = new THREE.Mesh(geo, CM[k]); m.userData = { f, i, k }; m.renderOrder = k; fl.add(m); tongues.push(m); }));
  const hal = halo(C[1], 2.6, .32); hal.position.y = .3; fl.add(hal);
  const limb = (x, y, up, lo, w, m1, m2, par, end) => { const a = new THREE.Group(), b = new THREE.Group(); a.position.set(x, y, 0); par.add(a); a.add(M(RB(w, up + .06, w, Math.min(r, w * .42)), m1, 0, -up / 2, 0)); b.position.y = -up; a.add(b); b.add(M(RB(w * .92, lo + .04, w * .92, Math.min(r, w * .4)), m2, 0, -lo / 2, 0)); end(b, lo); return [a, b]; };
  const hand = (b, lo) => { b.add(M(RB(.19, .19, .19, Math.min(r, .08)), mr, 0, -lo - .05, 0)); }, foot = (b, lo) => { b.add(M(RB(.2, .15, .34, Math.min(r, .06)), ms, 0, -lo + .03, .06)); b.add(M(RB(.21, .05, .35, .008), mr, 0, -lo - .025, .06)); };
  const aL = limb(.36, .5, .24, .22, .17, mt, mt, chest, hand), aR = limb(-.36, .5, .24, .22, .17, mt, mt, chest, hand), lL = limb(.13, 0, .3, .27, .2, mp, mp, hips, foot), lR = limb(-.13, 0, .3, .27, .2, mp, mp, hips, foot);
  Object.assign(g, { body, hips, chest, head, face, fl, hal, hsG, aL, aR, lL, lR, handR: aR[1], handL: aL[1], wind: V(0, 0, 0), size: 1 });
  g.fire = t => { for (const m of tongues) { const { f, i, k } = m.userData, n = Math.sin(t * 13 + i * 2.1) * .5 + Math.sin(t * 21.7 + i * 4.3) * .3 + Math.sin(t * 7.1 + i) * .3, s = f[3] * [1, .7, .4][k] * g.size; m.position.set(f[0] * [1, .95, .9][k], f[1] + k * .02, f[2] + k * .055 * (f[2] >= 0 ? 1 : .2)); m.scale.set(s * (1 - n * .06), s * (1 + n * .2), s * (1 - n * .06)); m.rotation.set(-g.wind.z * .9 + n * .07, 0, f[4] + g.wind.x * .9 + n * .1); } hal.material.opacity = .3 + .05 * Math.sin(t * 17); };
  // mouth: 'smile' | 'oh' | 'grit'; open: eye height; tilt: angry brows
  g.look = ({ mouth = 'smile', open = 1, tilt = 0, dx = 0, dy = 0 } = {}, t = 0) => { arc.visible = mouth == 'smile'; oh.visible = mouth == 'oh'; grit.visible = mouth == 'grit'; const bl = (t % 2.7) > 2.58 ? .12 : 1; eyes.forEach((e, i) => { e.scale.y = open * bl; e.rotation.z = (i ? 1 : -1) * tilt; }); face.position.x = dx; face.position.y = .34 + dy; };
  g.talk = (t, on) => { if (on) { oh.visible = Math.sin(t * 26) > -.1; arc.visible = !oh.visible; grit.visible = false; oh.scale.set(1, .6 + .5 * Math.abs(Math.sin(t * 17)), 1); } };
  g.pose = p => { p = { ...POSE.idle, ...p }; hips.position.y = .62 + p.hip; body.rotation.set(p.pitch || 0, 0, p.tilt || 0); hips.rotation.set(0, p.yaw || 0, 0); chest.rotation.set(p.lean, p.twist, p.roll); head.rotation.set(p.head[0] - p.lean * .7, p.head[1] - p.twist * .7, p.head[2] - p.roll * .6);
    aL[0].rotation.set(-p.aL[0], 0, p.aL[1]); aL[1].rotation.x = -p.aL[2]; aR[0].rotation.set(-p.aR[0], 0, -p.aR[1]); aR[1].rotation.x = -p.aR[2]; lL[0].rotation.set(-p.lL[0], 0, p.sp || 0); lL[1].rotation.x = p.lL[1]; lR[0].rotation.set(-p.lR[0], 0, -(p.sp || 0)); lR[1].rotation.x = p.lR[1]; };
  g.traverse(o => { if (o.material && o.material.isMeshBasicMaterial) o.castShadow = o.receiveShadow = false; }); return g;
}
const L3 = (a, b, p) => a.map((x, i) => lerp(x, b[i], p));
export const mix = (a, b, p) => { a = { ...POSE.idle, pitch: 0, tilt: 0, yaw: 0, sp: 0, ...a }; b = { ...POSE.idle, pitch: 0, tilt: 0, yaw: 0, sp: 0, ...b }; const o = {}; for (const k in a) o[k] = Array.isArray(a[k]) ? L3(a[k], b[k], p) : lerp(a[k], b[k], p); return o; };
// run cycle, f = strides (2 steps) phase in turns
export function run(f, k = 1, o = {}) { const a = f * Math.PI * 2, s = Math.sin(a), c = Math.cos(a), leg = q => [Math.sin(q) * .95 * k + .15, clamp(.35 + .95 * Math.cos(q + .5) , .08, 1.5) * k]; return { hip: (Math.abs(c) * .13 - .05) * k, lean: .22 * k, twist: s * .22 * k, roll: 0, head: [0, 0, s * .04], lL: leg(a), lR: leg(a + Math.PI), aL: [-s * 1.0 * k, .22, 1.35 * k], aR: [s * 1.0 * k, .22, 1.35 * k], ...o }; }
export const HOLD = { aR: [.75, .02, 1.0], aL: [1.25, -.42, .35] };          // both hands on a rifle at the chest
