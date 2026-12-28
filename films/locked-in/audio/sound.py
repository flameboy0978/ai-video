"""Soundtrack: a composed track (Magmi.Soundtracks, "Hybrid Action Music 01", CC0) cut on its own beats, plus recorded sound effects (CC0). Nothing synthesised, no voice.
python audio/sound.py  -> out/mix.wav"""
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); SR = 48000
C = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', f"import {{DUR,WARP,EV}} from '{R}/timeline.js';console.log(JSON.stringify({{DUR,WARP,EV}}))"]))
W = C['WARP']; B = 60 / 140.04; DUR = C['DUR'] / W; N = int(DUR * SR); db = lambda g: 10 ** (g / 20)
def load(p, lo=None, hi=None):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    for f, k in ((lo, 'high'), (hi, 'low')):
        if f: x = sosfilt(butter(2, f / (SR / 2), k, output='sos'), x, axis=0)
    return x
def put(bus, x, t, g=0., pan=0.):
    i = int(round(t * SR)); s = max(0, -i); i = max(0, i); n = min(len(x) - s, N - i)
    if n > 0: bus[i:i + n] += x[s:s + n] * db(g) * np.array([1 - max(0, pan), 1 + min(0, pan)])
def fade(x, a=.004, b=.05): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
# ---------- music: (film beat it starts on, first and last beat in the track)
M = load(os.path.join(H, 'music-hybrid-action.mp3')); mu = np.zeros((N, 2)); X = .02
for at, a, b, g in ((2, 0, 32, 0), (34, 64, 86, -1.5), (56, 232, 242, 0)):
    s = M[max(0, int((a * B - X) * SR)):int((b * B + X) * SR)]; put(mu, fade(s, X, .35 if b == 242 else 2 * X), at * B - (X if a else 0), g)
# ---------- recorded effects
raw = {}
def snd(i, d=None, lo=None, hi=None, peak=False, r=1., at=None, cut=0):
    x = raw.setdefault(i, load(os.path.join(H, 'sfx', f'fs-{i}.mp3'))); x = x[int((at or 0) * SR):] if at else x
    if lo or hi:
        for f, k in ((lo, 'high'), (hi, 'low')):
            if f: x = sosfilt(butter(2, f / (SR / 2), k, output='sos'), x, axis=0)
    e = np.convolve(np.abs(x).max(1), np.ones(240) / 240, 'same'); on = max(0, int(np.argmax(e > e.max() * .12)) - 60); pk = int(np.argmax(e)) - on; x = x[on:]
    if r != 1: q = np.arange(0, len(x) - 1, r); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); pk = int(pk / r)
    if d: x = x[:int(d * SR)]
    x = fade(x, .001, min(.3 * len(x) / SR, .4)); return x / np.abs(x).max(), pk / SR if peak else 0.
fx = np.zeros((N, 2)); n = {}
def P(s, t, g, pan=0.): put(fx, s[0], t - s[1], g, pan)
for e in C['EV']:
    k, t = e['type'], e['t'] / W; c = n[k] = n.get(k, 0) + 1; pan = [-.4, .35, -.15, .45][c % 4]
    if k == 'pop': P(snd(872341, r=.86 + .02 * c), t + .05, -21 + .2 * c, .8 * np.sin(c * 2.4)); P(snd([683096, 877978, 389590][c % 3], peak=True, d=.6, r=1.1), t + .06, -25, .8 * np.sin(c * 2.4)) if c % 2 else None
    elif k == 'buzz': P(snd(256211, d=.7), t, -17, pan)
    elif k == 'slam': P(snd(406197, d=2.6), t, -5); P(snd(754422), t, -6); P(snd(391704, r=.6), t + .01, -7, .1); P(snd(778444, r=.8), t + .02, -11, -.1)
    elif k == 'sea': P(snd(701104, peak=True), t, -10); P(snd(442773, r=.55, hi=1800), t + .1, -13)
    elif k == 'whip': P(snd([683096, 877978, 389590][c % 3], peak=True), t + .03, -12, pan)
    elif k == 'slash': P(snd([877978, 683096, 389590][c % 3], peak=True, r=1.15), t + .02, -9, pan); P(snd(754420, d=1.1), t, -7); P(snd(391704, r=.8), t, -13, -pan)
    elif k == 'splash': P(snd(442773, r=.84 + .05 * c), t, -9, pan * .6)
    elif k == 'plop': P(snd(442773, d=.55, r=1.25 + .06 * c, hi=5000), t, -17, .7 * np.sin(c * 2.1))
    elif k == 'rise': P(snd(442773, d=1.2, r=1.1, hi=3500), t, -14, [-.4, 0, .4][c - 1]); P(snd(879797, r=[.9, 1.0, 1.12][c - 1]), t + .12, -17, [-.4, 0, .4][c - 1])
    elif k == 'soft': P(snd(754420, hi=300), t, -11); P(snd(879797), t, -14)
    elif k == 'bigsplash': P(snd(442773, r=.7), t - .03, -7); P(snd(754422), t, -8); P(snd(701104, peak=True), t, -13)
    elif k == 'row': P(snd(687107, r=.92 + .05 * c), t + .05, -6, .15); P(snd(872341, r=.9 + .06 * c), t + .05, -11, -.2)
    elif k == 'flick': P(snd(872341, r=1. + .05 * c), t + .04, -8, -.45 + .13 * c)
    elif k == 'hit': P(snd(754420, d=1.4), t, -8); P(snd(701104, peak=True), t, -11)
    elif k == 'sync': P(snd(879786), t, -12, -.4); P(snd(879786, r=1.06), t + B / 2, -13, .4)
    elif k == 'final': P(snd(754422), t, -5); P(snd(754420), t, -8); P(snd(442773, r=.62), t, -12)
    elif k == 'lock': P(snd(406197, d=1.6, r=1.25), t, -10); P(snd(391704, r=.75), t, -6); P(snd(754420, d=1.2, hi=500), t, -9)
    elif k == 'riserEnd': x, _ = snd(859482); m = int(np.argmax(np.convolve(np.abs(x).max(1), np.ones(2400) / 2400, 'same'))); x = fade(x[max(0, m - int(2.1 * SR)):m], .8, .02); put(fx, x, t - len(x) / SR, -13)
x = snd(412751)[0]; put(fx, fade(np.tile(x, (2, 1))[:int(4.1 / W * SR)], .005, .5), 0, -11)                      # the clock on the wall
x = fade(raw.setdefault(504641, load(os.path.join(H, 'sfx', 'fs-504641.mp3')))[int(6 * SR):int((6 + 10 / W) * SR)], .5, .5); put(fx, x / np.abs(x).max(), 7 / W, -19)     # under the sea
# ---------- the music steps back a little under the big hits
g = np.ones(N)
for e in C['EV']:
    if e['type'] in ('slash', 'lock', 'bigsplash', 'hit'): i = int(e['t'] / W * SR); q = np.arange(min(int(.5 * SR), N - i)) / SR; g[i:i + len(q)] = np.minimum(g[i:i + len(q)], 1 - .35 * np.exp(-q * 7))
mix = mu * db(-3.5) * g[:, None] + fx; e = int(.45 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.5
print('peak %.1f dB before limiting' % (20 * np.log10(np.abs(mix).max()))); os.makedirs(R + '/out', exist_ok=True); sf.write(R + '/out/mix.wav', mix, SR, subtype='FLOAT')
r = lambda x, a: 20 * np.log10(np.sqrt((x[int(a * SR):int((a + 1) * SR)] ** 2).mean()) + 1e-5)
print('sec: music/effects  ' + '  '.join('%d: %.0f/%.0f' % (a, r(mu * db(-3.5), a), r(fx, a)) for a in range(int(DUR))))
