// one world on its own: ?w=desert
import { THREE, renderer, makePost, W, H } from './kit3.js'; import { loadHuman } from './human.js';
const r = renderer(), post = makePost(r), cam = new THREE.PerspectiveCamera(38, W / H, .08, 400), n = new URLSearchParams(location.search).get('w'); await loadHuman(); const w = await (await import(`./w_${n}.js`)).default(r);
window.DUR = 4; window.render = t => { const o = w.upd(t, cam) || {}, P = { flash: 0, zoom: 0, ...w.post, ...o }; for (const k in P) { const u = post.u[k]; if (!u) continue; Array.isArray(P[k]) ? u.value.setRGB(...P[k]) : u.value = P[k]; } cam.updateProjectionMatrix(); cam.updateMatrixWorld(); post.u.time.value = t; post.render(w.s, cam); }; window.READY = true;
