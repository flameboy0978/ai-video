// Single source of truth. 120 BPM: a beat is .5 s, every scene change is on a beat.
export const DUR = 36;
export const T = { type: 3.5, buzz: 5.5, ping: 6.5, chat: 9, card: 13, f1: 14, f2: 14.75, f3: 15.5, f4: 16.25, match: 18, pick: 19.5, mark: 21, more: 24, end: 28 };
export const LINES = [['v1', .35, 'Too many charts.'], ['v2', 1.75, 'Too much noise.'], ['v3', 3.6, 'Let the bot watch it.'], ['v4', 5.55, 'Then, your phone buzzes.'], ['v5', 9.15, 'New signal.'], ['v6', 10.4, 'From Pee Zee Trades.'],
  ['v7', 14.0, 'The pair.'], ['v8', 14.75, 'The direction.'], ['v9', 15.55, 'The time frame.'], ['v10', 16.45, 'The entry.'], ['v11', 18.45, 'Same pair. Your chart.'], ['v12', 21.6, 'You make the call.'],
  ['v13', 24.1, 'More pairs.'], ['v14', 25.0, 'More signals.'], ['v15', 28.35, 'Pee Zee Trades.'], ['v16', 29.7, 'The signal bot. For your trading site.'], ['v17', 32.3, 'Get the bot.']];
export const EV = [...Array(20)].map((_, i) => [i * .085, 'pop']).concat([[1.2, 'alert'], [1.95, 'alert'], [2.35, 'alert'], [2.65, 'alert'], [2.85, 'alert'], [1.6, 'riser'], [3.05, 'suck'], [3.5, 'hit'], [3.95, 'word'], [5.35, 'whip'],
  [6.5, 'buzz'], [6.6, 'ping'], [6.98, 'buzz'], [8.75, 'whooshBig'], [9.0, 'hit'], [9.2, 'word'], [9.3, 'type'], [9.45, 'type'], [9.6, 'type'], [9.75, 'type'], [10.0, 'land'], [12.55, 'whip'], [13, 'hit'], [13.1, 'panel'], [13.3, 'panel'],
  [T.f1, 'row'], [T.f2, 'row'], [T.f3, 'row'], [T.f4, 'row'], [17.75, 'whip'], [18, 'hit'], [18.9, 'zip'], [T.pick, 'click'], [20.7, 'whip'], [T.mark, 'mark'], [23.75, 'whip'], [24, 'hit']], [...Array(8)].map((_, i) => [24.5 + i * .5, 'flick']),
  [[27.2, 'riser2'], [28, 'final'], [30.4, 'land'], [32.2, 'click']]).map(([t, type]) => ({ t, type })).sort((a, b) => a.t - b.t);
