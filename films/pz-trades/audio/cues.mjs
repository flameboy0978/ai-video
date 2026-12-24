// node audio/cues.mjs > audio/cues.json : hands the film's timing to mix.py
import { VOICE, EV, DUR, RATE } from '../timeline.js'; console.log(JSON.stringify({ dur: DUR, voice: VOICE.map(([k, t]) => [k, +(t / RATE).toFixed(4)]), ev: EV }));
