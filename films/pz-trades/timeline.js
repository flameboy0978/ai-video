// Single source of truth: scenes, beats, cues. 120 BPM: beat .5 s, bar 2 s.
export const DUR = 43;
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
export const EV = [
  { t: .1, type: 'air' }, { t: T.beam0, type: 'beam' }, { t: T.hit, type: 'impact' }, { t: T.hit, type: 'metal' },
  { t: 5.0, type: 'whooshBig' }, { t: T.w1, type: 'word' }, { t: T.w2, type: 'word' }, { t: T.w3, type: 'wordBig' },
  { t: 10.95, type: 'whip' }, { t: 11.5, type: 'panel' }, { t: T.tfHover, type: 'tick' }, { t: T.tfClick, type: 'click' },
  { t: T.crossIn, type: 'tick' }, { t: 15.4, type: 'tick' }, { t: 16.1, type: 'tick' }, { t: 17.2, type: 'tick' }, { t: T.ovClick, type: 'click' },
  { t: T.ovClick + .06, type: 'shine' }, { t: 19.7, type: 'whooshSoft' }, { t: T.ping, type: 'ping' },
  { t: T.r1, type: 'row' }, { t: T.r2, type: 'row' }, { t: T.r3, type: 'row' },
  { t: 26.1, type: 'flip' }, { t: 26.5, type: 'thud' }, { t: 27.65, type: 'tick' }, { t: T.region, type: 'click' }, { t: T.region + .03, type: 'select' },
  { t: T.sound, type: 'click' }, { t: T.sound + .04, type: 'switch' }, { t: T.save, type: 'click' }, { t: T.save + .05, type: 'saved' },
  { t: 33.1, type: 'strip' }, { t: 33.3, type: 'strip' }, { t: 33.5, type: 'strip' }, { t: 33.7, type: 'strip' }, { t: T.line, type: 'beam2' },
  { t: T.final, type: 'impactBig' }, { t: T.final, type: 'metal' },
  { t: T.t1, type: 'row' }, { t: T.t2, type: 'row' }, { t: T.t3, type: 'row' }, { t: T.sweep, type: 'shine' },
];
