// The fictional PZ TRADES interface, drawn on canvas in 1920x1080 units. No trade controls, balances or results.
import { clamp, lerp, seg, eio, eo, back, mulberry, hash } from '/core/lib.js';
import { T } from './timeline.js';
export const C = { ink: '#e8edf5', dim: '#8b95a6', low: '#4c5566', line: 'rgba(190,210,255,.10)', s0: '#070a10', s1: '#0c1119', s2: '#131a25', blue: '#2f86ff', up: '#27c98a', dn: '#f0475a' };
const F = (w, s, f = 'Inter') => `${w} ${s}px ${f}`;
export function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
export function txt(g, s, x, y, font, col, { al = 'left', ls = 0, a = 1 } = {}) { g.save(); g.globalAlpha *= a; g.font = font; g.fillStyle = col; g.textAlign = al; g.textBaseline = 'alphabetic'; g.letterSpacing = ls + 'px'; g.fillText(s, x, y); g.restore(); }
export function silver(g, y0, y1) { const l = g.createLinearGradient(0, y0, 0, y1); l.addColorStop(0, '#ffffff'); l.addColorStop(.48, '#c3cbd8'); l.addColorStop(.55, '#8d97a8'); l.addColorStop(1, '#e6ebf3'); return l; }
export function card(g, x, y, w, h, r = 22, fill = C.s1) {
  rr(g, x, y, w, h, r); g.fillStyle = fill; g.fill();
  const l = g.createLinearGradient(0, y, 0, y + h); l.addColorStop(0, 'rgba(200,220,255,.26)'); l.addColorStop(.25, 'rgba(200,220,255,.09)'); l.addColorStop(1, 'rgba(200,220,255,.06)');
  rr(g, x + .75, y + .75, w - 1.5, h - 1.5, r); g.strokeStyle = l; g.lineWidth = 1.5; g.stroke();
}
// mark: two candles forming a notch, cut by the blue line
export function mark(g, x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = '#dfe5ee'; rr(g, 0, 6, 9, 26, 2); g.fill(); rr(g, 19, 0, 9, 26, 2); g.fill(); g.strokeStyle = C.blue; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); g.moveTo(4, 27); g.lineTo(24, 5); g.stroke(); g.restore(); }
// ---- demo market (random walk, rises and falls; not a real instrument)
const R = mulberry(77); export const K = []; { let p = 50, v = 0; for (let i = 0; i < 96; i++) { v = v * .3 + (R() - .5) * 5.2 + Math.sin(i * .21) * .62; const o = p, c = p + v; K.push({ o, c, h: Math.max(o, c) + R() * 1.6 + .2, l: Math.min(o, c) - R() * 1.6 - .2, v: .25 + R() * .75 }); p = c + (50 - c) * .07; } }
const MA = n => K.map((_, i) => { let s = 0, m = 0; for (let j = Math.max(0, i - n + 1); j <= i; j++) { s += K[j].c; m++; } return s / m; });
export const ma1 = MA(6), ma2 = MA(18);
export const CH = { x: 122, y: 214, w: 1180, h: 640 }, N = 56, OFF = 30;
export const nCandles = t => { const p = seg(t, 11.3, 18.6); return 16 + (N - 16) * (.35 * p + .65 * p * p * (3 - 2 * p)); };
const view = K.slice(OFF, OFF + N), lo = Math.min(...view.map(k => k.l)) - 1.5, hi = Math.max(...view.map(k => k.h)) + 1.5;
export const cy = p => CH.y + CH.h * (1 - (p - lo) / (hi - lo)), cx = i => CH.x + (i + .5) * CH.w / N;
const pill = (g, s, x, y, w, on, hov, press = 0) => { g.save(); g.translate(x + w / 2, y + 22); g.scale(1 - press * .07, 1 - press * .07); g.translate(-w / 2, -22); rr(g, 0, 0, w, 44, 13); g.fillStyle = `rgba(47,134,255,${.24 * on})`; g.fill(); if (hov) { g.fillStyle = `rgba(200,220,255,${.08 * hov})`; g.fill(); } g.strokeStyle = on > .01 ? `rgba(70,150,255,${.25 + .7 * on})` : 'rgba(190,210,255,.13)'; g.lineWidth = 1.5; g.stroke(); txt(g, s, w / 2, 29, F(600, 19), on > .5 ? '#fff' : C.dim, { al: 'center' }); g.restore(); };
const bump = (t, a, d = .22) => { const p = seg(t, a, a + d); return Math.sin(p * Math.PI); };
export const opt = { solid: false }, VIEW = view;
export function dash(g, t) {
  g.clearRect(0, 0, 1920, 1080); card(g, 0, 0, 1920, 1080, 34, C.s0);
  g.strokeStyle = C.line; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, 84); g.lineTo(1920, 84); g.moveTo(84, 84); g.lineTo(84, 1080); g.stroke();
  mark(g, 28, 26, 1); txt(g, 'PZ TRADES', 112, 54, F(800, 25, 'Mont'), silver(g, 34, 56), { ls: 3 });
  rr(g, 1660, 24, 220, 38, 19); g.fillStyle = 'rgba(47,134,255,.13)'; g.fill(); txt(g, 'DEMONSTRATION', 1770, 50, F(600, 16, 'JB'), '#8dbcff', { al: 'center', ls: 1.5 });
  for (let i = 0; i < 5; i++) { rr(g, 24, 122 + i * 76, 38, 38, 11); g.fillStyle = i ? C.s2 : 'rgba(47,134,255,.28)'; g.fill(); g.strokeStyle = i ? '#5b667a' : '#7db4ff'; g.lineWidth = 2.4; const y = 141 + i * 76; g.beginPath(); if (i == 0) { g.moveTo(34, y + 7); g.lineTo(40, y - 3); g.lineTo(46, y + 3); g.lineTo(53, y - 8); } else if (i == 1) { g.arc(43, y, 8, 0, 7); g.moveTo(43, y - 4); g.lineTo(43, y + 1); g.lineTo(47, y + 2); } else if (i == 2) { g.arc(43, y, 8, 0, 7); g.moveTo(35, y); g.lineTo(51, y); } else if (i == 3) { for (const k of [-5, 0, 5]) { g.moveTo(35, y + k); g.lineTo(51, y + k); } } else { g.arc(43, y - 1, 7, Math.PI, 0); g.lineTo(52, y + 5); g.lineTo(34, y + 5); g.closePath(); } g.stroke(); }
  txt(g, 'DEMO INDEX', 122, 148, F(700, 32), C.ink); txt(g, 'Fictional data', 334, 147, F(500, 19), C.low);
  const on5 = seg(t, T.tfClick, T.tfClick + .1); ['1m', '5m', '15m', '1h'].forEach((s, i) => pill(g, s, 820 + i * 84, 116, 74, i == 0 ? 1 - on5 : i == 1 ? on5 : 0, i == 1 ? seg(t, T.tfHover - .05, T.tfHover + .08) * (1 - on5) : 0, i == 1 ? bump(t, T.tfClick) : 0));
  const ov = seg(t, T.ovClick, T.ovClick + .1); pill(g, 'Overlay', 1180, 116, 122, ov, seg(t, 17.2, 17.3) * (1 - ov), bump(t, T.ovClick));
  // grid
  g.save(); g.font = F(500, 16, 'JB'); for (let i = 0; i <= 6; i++) { const y = CH.y + i * CH.h / 6; g.strokeStyle = 'rgba(190,210,255,.055)'; g.beginPath(); g.moveTo(CH.x, y); g.lineTo(CH.x + CH.w, y); g.stroke(); txt(g, (hi - (hi - lo) * i / 6 + 50).toFixed(1), CH.x + CH.w + 14, y + 6, F(500, 16, 'JB'), C.low); }
  for (let i = 0; i < 8; i++) { const x = CH.x + i * CH.w / 7; g.strokeStyle = 'rgba(190,210,255,.04)'; g.beginPath(); g.moveTo(x, CH.y); g.lineTo(x, CH.y + CH.h + 130); g.stroke(); if (i < 7) txt(g, `${String(9 + i).padStart(2, '0')}:00`, x + 6, CH.y + CH.h + 160, F(500, 16, 'JB'), C.low); }
  const n = nCandles(t), cw = CH.w / N * .62, last = Math.min(N - 1, Math.floor(n));
  const px = i => { const k = view[i], a = clamp(n - i), wob = i == last && a < 1 ? Math.sin(t * 17) * .22 * (1 - a) : 0; return { a, c: lerp(k.o, k.c, clamp(eo(a) + wob)), h: lerp(k.o, k.h, eo(a * 1.2)), l: lerp(k.o, k.l, eo(a * 1.1)) }; };
  const area = new Path2D(), line = new Path2D(); let lx, ly; for (let i = 0; i <= last; i++) { const q = px(i); lx = cx(i); ly = cy(q.c); i ? line.lineTo(lx, ly) : line.moveTo(lx, ly); } area.addPath(line); area.lineTo(lx, CH.y + CH.h); area.lineTo(CH.x, CH.y + CH.h); area.closePath();
  const ag = g.createLinearGradient(0, CH.y + 80, 0, CH.y + CH.h); ag.addColorStop(0, 'rgba(47,134,255,.17)'); ag.addColorStop(1, 'rgba(47,134,255,0)'); g.fillStyle = ag; g.fill(area);
  if (!opt.solid) for (let i = 0; i <= last; i++) { const k = view[i], q = px(i), up = q.c >= k.o, col = up ? C.up : C.dn, x = cx(i), y0 = cy(Math.max(k.o, q.c)), y1 = cy(Math.min(k.o, q.c)), fresh = 1 - seg(n - i, 0, 2.2);
    g.globalAlpha = clamp(q.a * 4); g.fillStyle = col; g.fillRect(x - 1.2, cy(q.h), 2.4, cy(q.l) - cy(q.h)); if (fresh > 0) { g.shadowColor = col; g.shadowBlur = 26 * fresh; } rr(g, x - cw / 2, y0, cw, Math.max(3, y1 - y0), 3); g.fill(); g.shadowBlur = 0;
    g.globalAlpha *= .34; const vh = k.v * 96 * eo(q.a); rr(g, x - cw / 2, CH.y + CH.h + 126 - vh, cw, vh, 2); g.fill(); } g.globalAlpha = 1;
  // overlays draw on after the click
  const od = eio(seg(t, T.ovClick + .05, T.ovClick + 1)); if (od > 0) for (const [m, col, w] of [[ma2, 'rgba(210,222,240,.75)', 2.5], [ma1, C.blue, 3.5]]) { g.beginPath(); const e = last * od; for (let i = 0; i <= e; i++) { const y = cy(m[i + OFF]); i ? g.lineTo(cx(i), y) : g.moveTo(cx(i), y); } g.strokeStyle = col; g.lineWidth = w; g.lineJoin = 'round'; g.stroke(); }
  // price line
  g.setLineDash([7, 8]); g.strokeStyle = 'rgba(90,160,255,.75)'; g.lineWidth = 1.8; g.beginPath(); g.moveTo(CH.x, ly); g.lineTo(CH.x + CH.w, ly); g.stroke(); g.setLineDash([]);
  const pu = .5 + .5 * Math.sin(t * Math.PI * 2); g.fillStyle = `rgba(47,134,255,${.12 + .16 * pu})`; g.beginPath(); g.arc(lx, ly, 13 + 7 * pu, 0, 7); g.fill(); g.fillStyle = '#d9e9ff'; g.beginPath(); g.arc(lx, ly, 5, 0, 7); g.fill();
  rr(g, CH.x + CH.w + 6, ly - 17, 84, 34, 9); g.fillStyle = C.blue; g.fill(); txt(g, (px(last).c + 50).toFixed(2), CH.x + CH.w + 48, ly + 6, F(600, 17, 'JB'), '#fff', { al: 'center' });
  // crosshair + readout under the cursor
  const ch = Math.min(seg(t, T.crossIn, T.crossIn + .15), 1 - seg(t, T.crossOut, T.crossOut + .2)); if (ch > 0) { const i = clamp(Math.floor((curPos(t)[0] - CH.x) / CH.w * N), 0, last), k = view[i], x = cx(i); g.globalAlpha = ch;
    g.fillStyle = 'rgba(120,175,255,.09)'; g.fillRect(x - CH.w / N / 2, CH.y, CH.w / N, CH.h + 126); g.strokeStyle = 'rgba(200,220,255,.4)'; g.lineWidth = 1.3; g.beginPath(); g.moveTo(x, CH.y); g.lineTo(x, CH.y + CH.h + 126); g.moveTo(CH.x, curPos(t)[1]); g.lineTo(CH.x + CH.w, curPos(t)[1]); g.stroke();
    const bx = x - 236, by = CH.y + 14; card(g, bx, by, 212, 156, 15, 'rgba(17,24,36,.96)'); [['Open', k.o], ['High', k.h], ['Low', k.l], ['Close', k.c]].forEach(([a, b], j) => { txt(g, a, bx + 20, by + 38 + j * 32, F(500, 18), C.dim); txt(g, (b + 50).toFixed(2), bx + 192, by + 38 + j * 32, F(500, 18, 'JB'), C.ink, { al: 'right' }); }); g.globalAlpha = 1; }
  g.restore();
}
// cursor path in panel units; shared by both faces
const CUR = [[11.9, 1500, 1000], [12.55, 944, 142], [13.35, 944, 142], [14.5, 560, 470], [15.4, 742, 392], [16.1, 860, 520], [16.7, 905, 455], [17.25, 1243, 142], [18.0, 1243, 142], [18.9, 1290, 420]];
const CUR2 = [[26.6, 1200, 1010], [27.6, 742, 452], [28.45, 742, 452], [29.0, 1395, 500], [29.9, 1395, 470], [30.42, 1688, 722], [30.8, 1688, 722], [31.35, 1395, 902], [31.75, 1395, 902], [32.6, 1500, 985]];
export function curPos(t) { const k = t < 25 ? CUR : CUR2; if (t <= k[0][0]) return k[0].slice(1); for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) { const p = eio(seg(t, k[i][0], k[i + 1][0])), a = k[i], b = k[i + 1], arc = Math.sin(p * Math.PI) * .07 * Math.hypot(b[1] - a[1], b[2] - a[2]); return [lerp(a[1], b[1], p) + arc * .6, lerp(a[2], b[2], p) - arc]; } return k.at(-1).slice(1); }
export const curPress = t => Math.max(...[T.tfClick, T.ovClick, T.region, T.sound, T.save].map(a => bump(t, a - .06, .2)));
export function cursor(g) { g.clearRect(0, 0, 128, 128); g.save(); g.translate(30, 22); g.scale(2.5, 2.5); g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 10; g.shadowOffsetY = 5; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 24); g.lineTo(6.2, 18.6); g.lineTo(10.4, 28); g.lineTo(14.6, 26.2); g.lineTo(10.6, 17); g.lineTo(18.6, 16.6); g.closePath(); g.fillStyle = '#fff'; g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = '#0a0f18'; g.lineWidth = 1.5; g.lineJoin = 'round'; g.stroke(); g.restore(); }
// floating side cards (460 x 300 each)
export function side(g, t, i) {
  g.clearRect(0, 0, 460, 300); card(g, 0, 0, 460, 300, 24, C.s1); const P = [['MOMENTUM', 0], ['VOLUME', 1], ['VOLATILITY', 2]][i]; txt(g, P[0], 30, 50, F(600, 18, 'JB'), C.dim, { ls: 2.5 });
  if (i == 0) { g.beginPath(); for (let k = 0; k <= 80; k++) { const x = 30 + k * 5, y = 176 - 46 * Math.sin(k * .13 + t * 1.3) * Math.sin(k * .037 + 1) - 14 * Math.sin(k * .31 + t * 2.1); k ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = C.blue; g.lineWidth = 4; g.lineJoin = 'round'; g.shadowColor = C.blue; g.shadowBlur = 16; g.stroke(); g.shadowBlur = 0; }
  if (i == 1) for (let k = 0; k < 20; k++) { const h = 26 + 130 * Math.abs(Math.sin(k * 1.7 + Math.floor(t * 2) * .0 + t * .9) * .6 + .4 * hash(k)); rr(g, 30 + k * 20, 262 - h, 12, h, 4); g.fillStyle = k > 16 ? '#dfe7f4' : '#33425b'; g.fill(); }
  if (i == 2) { const a0 = Math.PI * .85, a1 = Math.PI * 2.15, v = .46 + .1 * Math.sin(t * 1.4) + .04 * Math.sin(t * 5); g.lineCap = 'round'; g.lineWidth = 16; g.strokeStyle = '#1c2635'; g.beginPath(); g.arc(230, 186, 88, a0, a1); g.stroke(); g.strokeStyle = silver(g, 100, 270); g.beginPath(); g.arc(230, 186, 88, a0, lerp(a0, a1, v)); g.stroke(); txt(g, String(Math.round(v * 100)), 230, 204, F(700, 52), C.ink, { al: 'center' }); }
}
// signal panel (1000 x 760)
export function signal(g, t) {
  g.clearRect(0, 0, 1000, 760); card(g, 0, 0, 1000, 760, 40, '#0b1018');
  const l = g.createLinearGradient(0, 0, 0, 230); l.addColorStop(0, `rgba(47,134,255,${.10 + .2 * (1 - seg(t, 20, 21))})`); l.addColorStop(1, 'rgba(47,134,255,0)'); rr(g, 2, 2, 996, 230, 38); g.fillStyle = l; g.fill();
  g.fillStyle = C.blue; g.beginPath(); g.arc(88, 104, 13, 0, 7); g.fill(); const rp = (t - 20) % 1.0; if (t > 20) { g.strokeStyle = `rgba(90,160,255,${.8 * (1 - rp)})`; g.lineWidth = 3; g.beginPath(); g.arc(88, 104, 13 + 34 * eo(rp), 0, 7); g.stroke(); }
  txt(g, 'SIGNAL INFORMATION', 134, 123, F(800, 53, 'Mont'), silver(g, 82, 124), { ls: 2 });
  g.strokeStyle = C.line; g.lineWidth = 2; g.beginPath(); g.moveTo(64, 190); g.lineTo(936, 190); g.stroke();
  [['STATUS', 'DEMONSTRATION', T.r1], ['REGION', 'SELECTED REGION', T.r2], ['TIME', 'CONFIGURED TIME', T.r3]].forEach(([a, b, at], i) => {
    const p = eo(seg(t, at - .1, at + .35)), y = 226 + i * 166; if (p <= 0) return; g.save(); g.globalAlpha = p; g.translate(0, (1 - p) * 34); rr(g, 64, y, 872, 142, 24); g.fillStyle = C.s2; g.fill();
    const gl = 1 - seg(t, at, at + .9); if (gl > 0) { g.strokeStyle = `rgba(70,150,255,${gl})`; g.lineWidth = 3; g.stroke(); }
    txt(g, a, 100, y + 50, F(600, 24, 'JB'), C.dim, { ls: 4 }); txt(g, b, 100, y + 108, F(700, 45), C.ink, { ls: .5 });
    g.strokeStyle = i ? '#7f8ca1' : C.blue; g.lineWidth = 4; g.lineCap = 'round'; g.beginPath(); const X = 868, Y = y + 71; if (i == 0) { g.moveTo(X - 15, Y); g.lineTo(X - 4, Y + 11); g.lineTo(X + 16, Y - 12); } else if (i == 1) { g.arc(X, Y, 19, 0, 7); g.moveTo(X - 19, Y); g.lineTo(X + 19, Y); g.moveTo(X + 8, Y); g.ellipse(X, Y, 8, 19, 0, 0, 7); } else { g.arc(X, Y, 19, 0, 7); g.moveTo(X, Y - 10); g.lineTo(X, Y); g.lineTo(X + 8, Y + 4); } g.stroke(); g.restore(); });
}
// settings face
export const REG = ['Americas', 'Europe', 'Africa', 'Middle East', 'Asia Pacific']; export const SAVE = [1130, 850, 530, 104];
export function config(g, t) {
  g.clearRect(0, 0, 1920, 1080); const st = k => { const p = seg(t, T.strip + k * .14, T.strip + k * .14 + .42); return p * p; };
  const lay = (k, dx, dy, f) => { const p = st(k); if (p >= 1) return; g.save(); g.globalAlpha = 1 - p; g.translate(dx * p, dy * p); f(); g.restore(); };
  lay(4.2, 0, 0, () => card(g, 0, 0, 1920, 1080, 34, C.s0));
  lay(0, 0, -90, () => { mark(g, 52, 50, 1.25); txt(g, 'PZ TRADES', 108, 82, F(800, 30, 'Mont'), silver(g, 58, 84), { ls: 4 }); txt(g, 'Settings', 1860, 82, F(500, 26), C.dim, { al: 'right' }); g.strokeStyle = C.line; g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, 128); g.lineTo(1920, 128); g.stroke(); });
  const sel = seg(t, T.region, T.region + .1), other = 1 - .5 * eo(seg(t, T.region, T.region + .3));
  lay(1, -140, 0, () => { txt(g, 'Region', 70, 230, F(700, 56), silver(g, 188, 232)); });
  REG.forEach((s, i) => lay(1.4 + i * .22, i % 2 ? -70 : -110, 30, () => {
    const en = eo(seg(t, 26.45 + i * .07, 26.95 + i * .07)), on = i == 1 ? sel : 0, y = 282 + i * 142, hv = i == 1 ? seg(t, 27.6, 27.7) * (1 - sel) : 0, pr = i == 1 ? bump(t, T.region) : 0; g.globalAlpha *= en * (i == 1 ? 1 : other); g.translate((1 - en) * 60, 0);
    g.translate(480, y + 60); g.scale(1 + pr * .025, 1 + pr * .025); g.translate(-480, -y - 60); if (on) { g.shadowColor = 'rgba(47,134,255,.55)'; g.shadowBlur = 50 * on; } rr(g, 70, y, 820, 120, 26); g.fillStyle = on ? `rgb(${lerp(19, 22, on)},${lerp(26, 84, on)},${lerp(37, 190, on)})` : hv ? '#1a2331' : C.s2; g.fill(); g.shadowBlur = 0; g.strokeStyle = on ? 'rgba(140,190,255,.8)' : `rgba(190,210,255,${.10 + .22 * hv})`; g.lineWidth = 2; g.stroke();
    // small dot-matrix glyph, unique per region (abstract, not a map)
    for (let a = 0; a < 6; a++) for (let b = 0; b < 4; b++) { g.fillStyle = hash(i * 31 + a * 7 + b * 3) > .42 ? (on ? '#fff' : '#8b98ad') : 'rgba(150,170,200,.18)'; g.beginPath(); g.arc(112 + a * 14, y + 39 + b * 14, 4, 0, 7); g.fill(); }
    txt(g, s, 224, y + 75, F(600, 41), on > .5 ? '#fff' : C.ink); g.lineWidth = 3; g.strokeStyle = on ? '#fff' : '#4c5a70'; g.beginPath(); g.arc(838, y + 60, 17, 0, 7); g.stroke(); if (on) { g.fillStyle = '#fff'; g.beginPath(); g.arc(838, y + 60, 9.5 * back(on, 2), 0, 7); g.fill(); } }));
  lay(2.2, 130, 0, () => { txt(g, 'Time', 960, 230, F(700, 56), silver(g, 188, 232)); card(g, 960, 282, 870, 346, 30, C.s1); rr(g, 990, 401, 810, 108, 22); g.fillStyle = 'rgba(47,134,255,.16)'; g.fill(); g.strokeStyle = 'rgba(80,155,255,.75)'; g.lineWidth = 2; g.stroke();
    g.save(); rr(g, 962, 284, 866, 342, 28); g.clip(); const p = seg(t, T.wheel0, T.wheel1), hr = 9 + 5 * (1 - Math.pow(1 - p, 2.6)), mn = 6 * (1 - Math.pow(1 - seg(t, T.wheel0 + .12, T.wheel1), 2.2));
    const wheel = (v, X, f) => { const b = Math.round(v); for (let k = b - 2; k <= b + 2; k++) { const d = k - v, a = Math.max(0, 1 - Math.abs(d) * .58); g.save(); g.translate(X, 455 + Math.sin(d * .62) * 178); g.scale(1, Math.cos(clamp(d * .62, -1.5, 1.5))); txt(g, f(k), 0, 32, F(700, 90), Math.abs(d) < .5 ? '#fff' : C.dim, { al: 'center', a: a * a }); g.restore(); } };
    wheel(hr, 1270, k => String((k + 24) % 24).padStart(2, '0')); wheel(mn, 1520, k => String((k * 5 + 60) % 60).padStart(2, '0')); txt(g, ':', 1395, 482, F(700, 80), C.ink, { al: 'center' }); g.restore(); });
  const so = back(seg(t, T.sound, T.sound + .25), 1.4);
  lay(3, 110, 40, () => { card(g, 960, 656, 870, 132, 28, C.s1); txt(g, 'Signal notifications', 1000, 736, F(600, 38), C.ink); const o = clamp(so); rr(g, 1630, 686, 118, 70, 35); g.fillStyle = `rgb(${lerp(34, 47, o)},${lerp(45, 134, o)},${lerp(62, 255, o)})`; g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(1665 + 48 * so, 721, 27, 0, 7); g.fill(); });
  // save button slides to the middle of the frame and closes into the line
  const m = eio(seg(t, T.strip + .15, T.strip + .8)), z = eio(seg(t, 33.75, T.line)); if (z < 1) { const pr = bump(t, T.save), sv = seg(t, T.save + .02, T.save + .16), X = lerp(SAVE[0] + SAVE[2] / 2, 960, m), Y = lerp(SAVE[1] + 52, 540, m), w = lerp(530, 760, z), h = lerp(104, 5, z); g.save(); g.translate(X, Y); g.scale(1 - pr * .05, 1 - pr * .05); g.shadowColor = 'rgba(47,134,255,.8)'; g.shadowBlur = 24 + 40 * Math.max(sv * (1 - seg(t, 31.8, 32.6)), m); rr(g, -w / 2, -h / 2, w, h, h * .3); g.fillStyle = z > .5 ? '#9cc8ff' : '#2478f0'; g.fill(); g.shadowBlur = 0; const ta = 1 - seg(z, 0, .4); if (ta > 0) { g.globalAlpha = ta; txt(g, 'Save', 0, 15, F(700, 42), '#fff', { al: 'center', a: 1 - sv }); if (sv > 0) { txt(g, 'Saved', 18, 15, F(700, 42), '#fff', { al: 'center', a: sv }); g.strokeStyle = '#fff'; g.lineWidth = 6; g.lineCap = g.lineJoin = 'round'; g.globalAlpha = ta * sv; g.beginPath(); g.moveTo(-86, 1); g.lineTo(-74, 13); g.lineTo(-54, -11); g.stroke(); } } g.restore(); }
}
