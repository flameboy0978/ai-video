// Single source of truth. Scene clock: beat .5 s. The film plays that clock at 140 BPM with speed ramps, see warp().
export const RATE = 7 / 6, DUR = 43 / RATE;
// [from, to, strength, shape]: 'd' rushes in then brakes, 'v' is fast, slow, fast. Ends stay on the beat.
const RAMP = [[3, 5, .55, 'v'], [5, 7, .72, 'd'], [8, 11, .55, 'v'], [11, 13, .6, 'd'], [14.5, 17, .45, 'v'], [17, 19, .5, 'v'], [20, 21, .55, 'd'], [26, 28, .55, 'd'], [28.8, 30.7, .45, 'v'], [33, 34.2, -.6, 'd'], [35, 37.5, .6, 'd']];
export function warp(r) { const f = r * RATE; for (const [a, b, k, m] of RAMP) if (f > a && f < b) { const p = (f - a) / (b - a); return a + (b - a) * (m == 'd' ? p + k * Math.sin(Math.PI * p) / Math.PI : p + k * Math.sin(2 * Math.PI * p) / (2 * Math.PI)); } return f; }
export function unwarp(f) { let a = 0, b = DUR; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; warp(m) < f ? a = m : b = m; } return +((a + b) / 2).toFixed(4); }
export const S = { logo: 0, market: 5, dash: 11, signal: 19, flip: 26, outro: 33 };
export const T = {
  beam0: .9, beam1: 2.9, hit: 3.0,
  w1: 7.0, w2: 7.5, w3: 8.0,
  dashIn: 11.0, tfHover: 12.6, tfClick: 13.0, crossIn: 14.6, crossOut: 16.8, ovClick: 17.5,
  slide: 19.4, ping: 20.0, r1: 21.0, r2: 21.75, r3: 22.4,
  flip0: 25.7, flip1: 26.5, region: 28.0, wheel0: 28.9, wheel1: 30.0, sound: 30.5, save: 31.5,
  strip: 33.0, line: 34.2, final: 35.0, t1: 37.5, t2: 38.5, t3: 39.5, sweep: 40.4, fade: 41.9,
};
export const VOICE = [['v1', .75], ['v2', 3.45], ['v3', 5.7], ['v4', 8.45], ['v5', 11.9], ['v6', 14.9], ['v7', 18.85],
  ['v8', 21.0], ['v9', 27.2], ['v10', 32.0 - .35], ['v11', 35.5], ['v12', 37.5]];
const E = [[.1, 'air'], [.5, 'riser'], [T.hit, 'impact'], [T.hit, 'metal'], [4.75, 'whooshBig'], [T.w1, 'word'], [T.w2, 'word'], [T.w3, 'wordBig'],
  [9, 'word'], [9.5, 'word'], [10, 'word'], [10.45, 'dive2'], [10.95, 'whip'], [11.6, 'panel'], [11.75, 'panel'], [11.9, 'panel'], [T.tfHover, 'tick'], [T.tfClick, 'click'], [14.45, 'whip'], [15.4, 'tick'], [16.1, 'tick'], [17, 'whip'], [T.ovClick, 'click'], [T.ovClick + .06, 'shine'],
  [19.35, 'fall'], [T.ping, 'ping'], [T.ping, 'boom'], [T.r1, 'row'], [T.r2, 'row'], [T.r3, 'row'], [23.9, 'whip'], [25.8, 'whip'],
  [26.3, 'thud'], [26.45, 'thud'], [26.6, 'thud'], [26.75, 'thud'], [27, 'tick'], [27.33, 'tick'], [27.67, 'tick'], [T.region, 'click'], [T.region + .02, 'select'], [28.65, 'whip'],
  [29.0, 'ratchet'], [29.12, 'ratchet'], [29.25, 'ratchet'], [29.4, 'ratchet'], [29.57, 'ratchet'], [29.78, 'ratchet'], [30.0, 'ratchet'], [30.55, 'whip'], [T.save, 'switch'], [T.save + .1, 'boom'], [33.4, 'dive'],
  [T.line, 'beam2'], [T.final, 'impactBig'], [T.final, 'metal'], [T.t1, 'row'], [T.t2, 'row'], [T.t3, 'row'], [T.sweep, 'shine']];
export const EV = E.map(([t, type]) => ({ t: unwarp(t), type }));
