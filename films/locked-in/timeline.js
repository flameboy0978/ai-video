// Single source of truth. Times are in film seconds where one beat is .5; the picture plays at WARP so a beat lands on the music's (140.04 BPM).
export const DUR = 32, WARP = .5 / (60 / 140.04);
export const T = { lock: 5, sea: 7, q: [[8, 8.5], [9.5, 10], [11, 11.5]], rest: 12.0, open: 13, rise: [13.0, 13.9, 14.8], still: 15.9, phone: 17, day: 19.5, week: 21.25, desk: 23.5, end: 28 };
export const TILE = i => .12 + i * .125;                          // when each distraction arrives
export const CHECK = i => 20 + i * .25;
export const DAYS = i => 21.75 + i * .125;
export const EV = [...Array(26)].map((_, i) => [TILE(i), 'pop']).concat([[1, 'buzz'], [2.5, 'buzz'], [3.5, 'buzz'], [4.95, 'riserEnd'], [5, 'slam'], [7, 'sea']],
  T.q.flatMap(([a, b]) => [[a, 'whip'], [b, 'slash'], [b + .32, 'splash']]), [...Array(9)].map((_, i) => [T.rest + .42 + i * .07, 'plop']), T.rise.map(t => [t, 'rise']), [[15.9, 'soft'], [17, 'bigsplash'], [19.5, 'whip']],
  [...Array(5)].map((_, i) => [CHECK(i), 'row']), [[21.25, 'whip']], [...Array(7)].map((_, i) => [DAYS(i), 'flick']), [[23.5, 'hit'], [24.75, 'whip'], [24.9, 'splash'], [26.5, 'sync'], [27.95, 'riserEnd'], [28, 'final'], [30, 'lock']]).map(([t, type]) => ({ t, type })).sort((a, b) => a.t - b.t);