import { LINES, EV, DUR } from '../timeline.js'; console.log(JSON.stringify({ dur: DUR, voice: LINES.map(([k, t]) => [k, t]), ev: EV }));
