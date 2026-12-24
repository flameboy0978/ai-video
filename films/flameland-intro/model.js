import { THREE, V, world, makePost, Build, W, H } from './kit.js'; import { hero, run, HOLD, mix } from './hero.js';
const r = new THREE.WebGLRenderer({ preserveDrawingBuffer: true }); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.outputColorSpace = THREE.LinearSRGBColorSpace; document.body.append(r.domElement); const post = makePost(r);
const s = world({ top: 0x3a4a78, hor: 0xe8a06a }), b = new Build(); b.box(0, -.5, 0, 40, .5, 40, 0xb98a63); s.add(b.mesh());
const L = [[{}, {}, {}], [{}, run(.1), { mouth: 'grit', tilt: .25 }], [{}, run(.35), { mouth: 'oh' }], [{ blocky: true, trim: 0x2f7bff }, { aR: [2.2, .1, .3] }, {}], [{ hue: 'ice', top: 0x24406e, trim: 0x4fd0ff, skin: 0x12233a, eye: 0xd8f6ff }, { ...HOLD, lean: .1 }, { mouth: 'grit', tilt: .3 }], [{}, { aL: [2.9, .4, .1], aR: [2.9, .4, .1], hip: .3, lL: [.7, 1.2], lR: [-.2, .8] }, { mouth: 'oh', open: 1.2 }]];
const hs = L.map(([o, p, k], i) => { const h = hero(o); h.position.x = (i - 2.5) * 1.9; h.rotation.y = i == 2 ? 1.2 : i == 5 ? -.4 : .25; h.pose(p); h.look(k); s.add(h); return h; });
const cam = new THREE.PerspectiveCamera(28, W / H, .1, 300); cam.position.set(0, 2.4, 14); cam.lookAt(0, 1.2, 0);
window.DUR = 5; window.render = t => { hs.forEach(h => h.fire(t)); post.render(s, cam); }; window.READY = true;
