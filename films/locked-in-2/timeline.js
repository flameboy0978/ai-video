// Single source of truth. b = beats at 150 BPM (.4 s, 12 frames at 30 fps).
export const BEAT = .4, BEATS = 52, DUR = BEATS * BEAT;
export const CUTS = [0, 4, 8, 10, 12, 14, 16, 20, 24, 26, 28, 32, 34, 36, 40, 42, 44];
export const NUMS = [8, 8.5, 9], SHEETS = [14, 14.5, 15, 15.5], SMASH = [29, 30, 31], CHECK = i => 34.25 + i * .25, DAY = i => 36.25 + i * .5, BAR = i => 42 + i * .5, CLICK = 46;
export const LYRICS = ['Check your screen time.', 'One more video. One more scroll.', 'Two, three, four hours. Out of control.', 'Likes go up. Grades go down.', 'Round and round and round and round.', 'Enough.', 'Lock in. Put it away.', "Games and TikTok can't come and play.", 'Do the work. Own the day.', 'Build your streak day by day.', 'Less scrolling. More growing.', 'Locked In. Discipline starts today.'];
