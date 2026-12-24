"""Original score (synthesised here, 120 BPM, D minor) + recorded effects (Freesound, CC0) + voice -> out/mix.wav, assets/talk.json
python audio/mix.py    levels: voice loudest, effects next, music under both"""
import json, os, subprocess, re, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
LINES = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', "import {LINES} from '%s/timeline.js';console.log(JSON.stringify(LINES))" % ROOT]))
DUR = 47.; N = int(SR * DUR); B = .5; rng = np.random.default_rng(5)
flt = lambda x, f, k='low', o=2: sosfilt(butter(o, np.array(f) / (SR / 2), k, output='sos'), x, axis=0)
mk = lambda: np.zeros((N, 2))
from functools import lru_cache
def put(bus, x, t, g=1., pan=0.):
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
    i = int(round(t * SR)); s = max(0, -i); i = max(i, 0); n = min(len(x) - s, N - i)
    if n > 0: bus[i:i + n] += x[s:s + n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
ir = lambda d, dec, lo=250, hi=7000: flt(rng.standard_normal((int(d * SR), 2)) * np.exp(-tt(d) * dec)[:, None], [lo, hi], 'band') * .02
def rev(x, h, g): return fftconvolve(x, h, axes=0)[:N] * g
# ---------- instruments
def kick():
    t = tt(.42); f = 46 + 150 * np.exp(-t * 42); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)) * .9 + flt(rng.standard_normal(len(t)), 3000, 'high') * np.exp(-t * 260) * .25
def clap():
    t = tt(.32); n = flt(rng.standard_normal((len(t), 2)), [900, 7500], 'band'); e = sum(np.where(t > d, np.exp(-(t - d) * k), 0) for d, k in ((0, 160), (.011, 160), (.023, 17))); return n * e[:, None] * .55 + (np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .4)[:, None]
def hat(o=False):
    t = tt(.22 if o else .05); return flt(rng.standard_normal(len(t)), 7800, 'high') * np.exp(-t * (16 if o else 85)) * .5
@lru_cache(None)
def sub(m, d, m2=None):
    t = tt(d); f = np.full(len(t), hz(m)); 
    if m2: f = hz(m) * (hz(m2) / hz(m)) ** np.clip((t - d * .55) / (d * .25), 0, 1)
    f = f * (1 + .6 * np.exp(-t * 60)); x = np.sin(2 * np.pi * np.cumsum(f) / SR); x = np.tanh(x * 2.4) * .8 + .12 * flt(np.tanh(x * 9), [150, 1400], 'band'); return x * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 40) * np.exp(-t * .55)
def saw(m, d, det=.10, v=5):
    t = tt(d); L = np.zeros((len(t), 2))
    for i in range(v):
        o = (i / (v - 1) - .5) * 2; ph = (hz(m + o * det) * t + rng.random()) % 1; s = 2 * ph - 1; L[:, 0] += s * (1 - .7 * max(0, o)); L[:, 1] += s * (1 + .7 * min(0, o))
    return L / v
@lru_cache(None)
def bell(m, d=.55):
    t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t + 2.6 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 14)) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 11)) * np.minimum(1, t * 900)

@lru_cache(None)
def pluck(m, d=.4, sq=False):
    t = tt(d); p = (hz(m) * t) % 1; x = np.sign(p - .5) if sq else 2 * p - 1; return flt(x, 3200) * np.exp(-t * 9) * np.minimum(1, t * 700) * .6 + .25 * np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 7)
@lru_cache(None)
def taiko(g=1.): t = tt(.9); return (np.sin(2 * np.pi * np.cumsum(62 + 60 * np.exp(-t * 26)) / SR) * np.exp(-t * 5.5) + flt(rng.standard_normal(len(t)), [180, 1500], 'band') * np.exp(-t * 34) * .8) * g
def brass(m, d): t = tt(d); x = saw(m, d, .11, 7) + .6 * saw(m - 12, d, .08, 5); c = np.minimum(1, t / .05)[:, None]; return np.tanh(1.6 * flt(x, 1500) * 2.2) * c * (np.minimum(1, (d - t) / .12) * np.exp(-t * .5))[:, None] * .5
K, CL, H, OH = kick(), clap(), hat(), hat(True); drums, bass, keys, pad = mk(), mk(), mk(), mk(); kicks = []; t = np.arange(N) / SR
CH = [(38, [62, 65, 69]), (34, [62, 65, 70]), (31, [62, 67, 70]), (33, [61, 64, 69])]     # Dm  Bb  Gm  A, two seconds each
def bar(t0, w, e=1.):
    """one 2 s bar (4 beats) in the colour of world w"""
    i = int(round(t0 / 2)) % 4; root, ch = CH[i]; four = w in ('snow', 'arena', 'end')
    ks = [0, 1, 2, 3] if four else [0, .75, 2.5] if w != 'candy' else [0, 1.5, 2, 3.5]
    for k in ks: put(drums, K, t0 + k * B, .95 * e); kicks.append(t0 + k * B)
    for k in ([1, 3] if four or w == 'candy' else [2]): put(drums, CL, t0 + k * B, .62 * e)
    for j in range(16):
        if w in ('street', 'arena') and j % 2: continue
        put(drums, OH if j in (6, 14) else H, t0 + j * B / 4, (.30 if j % 4 == 2 else .17) * e * (.7 if j in (6, 14) else 1), .25 * np.sin(j))
    if not four:
        for j in range(5): put(drums, H, t0 + 3.5 * B + j * B / 10, .16 * e, .3)
    for k, L in ([(0, .7), (.75, 1.6), (2.5, 1.3)] if not four else [(q + .5, .42) for q in range(4)]): put(bass, sub(root, L * B * 1.25, root + 12 if k == 2.5 and i % 2 else None), t0 + k * B, .8 * e)
    if w == 'desert': [put(keys, pluck(m), t0 + s * B / 2, .34, .3 * np.sin(s)) for s, m in enumerate([62, 62, 63, 62, 69, 67, 63, 62])]
    if w == 'street': [put(keys, brass(m - 12, .30), t0 + k * B, .30) for k in (0, 1.5, 3) for m in ch]
    if w == 'blocks': [put(keys, bell(ch[s % 3] + 12 * (s % 4 > 1), .7), t0 + s * B / 2, .24, .4 * np.sin(s * 2)) for s in range(8)]
    if w == 'snow': [put(keys, stab_(m, .25), t0 + k * B, .22, (m - 65) * .05) for k in (0, .75, 1.5, 2.25, 3, 3.5) for m in ch]
    if w == 'arena': [put(drums, taiko(), t0 + k * B, .8, p) for k, p in ((0, -.3), (.5, .2), (1.5, .3), (2, -.2), (3, .3), (3.5, -.3))]; [put(keys, brass(m, .5), t0 + k * B, .24) for k in (0, 2.5) for m in ch[:2]]
    if w == 'site': [put(keys, pluck(ch[(s * 2) % 3] + 12, .3), t0 + s * B / 4, .20, .5 * np.sin(s)) for s in range(16)]
    if w == 'candy': [put(keys, pluck(m, .25, True), t0 + s * B / 2, .22, .3 * np.sin(s)) for s, m in enumerate([74, 77, 81, 77, 74, 77, 82, 81])]
    if w == 'end': [put(keys, brass(m, 1.9), t0, .42) for m in ch + [ch[0] + 12]]; [put(keys, pluck(ch[(s * 2) % 3] + 12, .3), t0 + s * B / 4, .12, .5 * np.sin(s)) for s in range(16)]
@lru_cache(None)
def stab_(m, d): q = tt(d); return flt(saw(m, d, .09, 5), 2800) * (np.exp(-q * 11) * np.minimum(1, q * 500))[:, None]
W = ['desert', 'street', 'blocks', 'snow', 'arena', 'site', 'candy']
for i, w in enumerate(W): bar(8 + 4 * i, w); bar(10 + 4 * i, w)
for a in (40, 42, 44): bar(a, 'end', 1.05)
# opening: dark drone, impact at 2, slow pulse under his first words
for a, d, ms, g in ((0, 8.2, (26, 38, 45), .16), (2, 6.1, (50, 57, 62, 65), .10), (36, 4.1, (38, 50, 57, 62), .13), (45.9, 1.1, (38, 50, 62), .2)):
    q = tt(d)
    for m in ms: put(pad, saw(m, d, .14) * (np.minimum(1, q / 1.2 if a in (0, 36) else q / .05) * np.minimum(1, (d - q) / .15))[:, None], a, g)
for k in np.arange(4, 7, 1.): put(drums, taiko(), k, .8); put(drums, taiko(), k + .75, .4, .3)
for k in range(28): put(drums, taiko(), 36 + sum(.5 / (1 + j * .11) for j in range(k)) if k < 13 else 99, .28 + .035 * k, .3 * np.sin(k))
for i in range(16): put(drums, CL, 7.0 + i / 16, .02 + .022 * i); put(drums, CL, 39 + i / 16, .02 + .024 * i)
put(drums, taiko(), 46, 1.); put(bass, sub(26, .9), 46, .9)
sc = np.ones(N)
for k in kicks:
    i = int(k * SR); n = min(int(.26 * SR), N - i); sc[i:i + n] = np.minimum(sc[i:i + n], 1 - .75 * np.exp(-np.arange(n) / SR * 11))
op = np.interp(t, [0, 2, 2.05, 7, 8, 36, 36.05, 40, 47], [.05, .15, .7, .5, 1, 1, .1, 1, 1])[:, None]; f3 = lambda x: flt(x, 600) * (1 - op) + flt(x, 6500) * op
pad = f3(pad); bass = flt(bass, 30, 'high') * sc[:, None]; dl = keys.copy()
for n, g in ((.75, .30), (1.5, .14)): k = int(n * B * SR); dl[k:] += keys[:-k][:, ::-1] * g
keys = dl * (.45 + .55 * sc[:, None]); hall = ir(2.4, 2.6); music = drums * .95 + bass * .85 + keys * 1.1 + pad + rev(keys + pad * .3 + flt(drums, 700, 'high') * .14, hall, .9)
gate = np.ones(N)
for a, b, v in ((1.86, 2.0, 0), (6.86, 7.0, .1), (7.85, 8.0, .15), (26.02, 26.55, .25), (34.05, 34.5, .3), (35.9, 36., .1), (39.86, 40., .05)): gate *= np.interp(t, [a - .02, a, b - .003, b], [1, v, v, 1])
music *= gate[:, None]
# ---------- effects: every one is pinned to its frame
def load(i):
    p = os.path.join(HERE, 'sfx', f'fs-{i}.mp3'); r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); return x / np.abs(x).max()
raw = {}
@lru_cache(None)
def snd(i, peak=False, lo=None, hi=None, d=None):
    x = raw[i] if i in raw else raw.setdefault(i, load(i)); env = fftconvolve(np.abs(x).max(1), np.ones(240) / 240, 'same'); on = int(np.argmax(env > env.max() * .12)); pk = int(np.argmax(env)); x = x[on:]
    if d: n = min(len(x), int(d * SR)); x = x[:n] * np.minimum(1, (n - np.arange(n)) / (.25 * n))[:, None]
    if lo: x = flt(x, lo, 'high')
    if hi: x = flt(x, hi)
    return x, (pk - on) / SR if peak else 0.
def pitch(x, r): i = np.arange(0, len(x) - 1, r); return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def boom(d=1.6, f0=95, f1=34): q = tt(d); f = f1 + (f0 - f1) * np.exp(-q * 9); return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-q * 2.6) * np.minimum(1, q * 400)
def swoosh(d, up=True):
    q = tt(d); n = rng.standard_normal((len(q), 2)); e = (q / d) ** 2.6 if up else (1 - q / d) ** 2; return (flt(n, [300, 1800], 'band') * (1 - q / d)[:, None] + flt(n, [1500, 9000], 'band') * (q / d)[:, None]) * e[:, None] * .6
fx = mk(); far = mk()
def P(i, at, g, pan=0, r=1., bus=None, **k): x, o = snd(i, **k); x = pitch(x, r) if r != 1 else x; x = x / (np.abs(x).max() + 1e-9); put(fx if bus is None else bus, x * np.array([1 - max(0, pan), 1 + min(0, pan)]), at - o / r, g)
def bed(i, a, b, g, r=1., ss=0., fi=.1, fo=.15, pan=0, **k):
    x, _ = snd(i, **k); x = pitch(x, r) if r != 1 else x; x = x[int(ss * SR):]; n = int((b - a) * SR); x = np.concatenate([x] * (n // len(x) + 1))[:n] if len(x) < n else x[:n]; q = np.arange(n) / SR; x = x / (np.sqrt(np.mean(x ** 2)) * 6 + 1e-9); put(fx, x * (np.minimum(1, q / fi) * np.minimum(1, (b - a - q) / fo))[:, None] * np.array([1 - max(0, pan), 1 + min(0, pan)]), a, g)
# opening
q = tt(2.0); put(fx, np.sin(2 * np.pi * np.cumsum(1900 * np.exp(-q * 1.0)) / SR) * (q / 2) ** 2 * np.minimum(1, (2 - q) * 60), 0, .10); put(fx, swoosh(1.95), .05, .55); P(754422, 2.0, .95); P(446625, 2.0, .8); put(fx, boom(2.2), 2.0, .9); P(412558, 2.05, .6); bed(558983, 2.1, 8.0, .5, fi=.3); P(244926, 2.62, .45); P(244926, 3.0, .35, .3, .85)
for i in range(4): P(754420, 2.62 + i * .5, .12 + .02 * i, d=.35, hi=700)
P(319812, 7.0, 1.0, -.1); P(412558, 7.02, .85); P(244926, 7.25, .5, -.2, .8)
for c in list(range(8, 37, 4)) + [40]: P(244926, c, .62, .3 * (-1) ** (c // 4), .95 + .02 * (c % 5), peak=True); P(701104, c + .02, .40, 0, 1, peak=True)
for i in range(7): c = 8 + 4 * i + .29; P(754420, c, .50, d=1.0); put(fx, boom(.5, 150, 46), c, .45); P(389590, c + 1.35, .25, -.3, 1.2, peak=True)
# desert
bed(494567, 8.0, 10.45, .62); P(204204, 8.75, .55, -.2); P(446625, 10.5, 1.0); put(fx, boom(2.2), 10.5, .95); P(446625, 10.95, .55, .4, .8); P(754422, 10.5, .55); P(105287, 11.0, .35, .3); P(879797, 11.35, .30)
# street
P(754438, 12.05, .30, .5); P(754441, 13.5, .30, .3); P(754438, 14.0, .42, .4, .85); P(389590, 13.12, .5, -.2, peak=True); P(401706, 13.2, .85, .1); P(504626, 13.75, .5, .4); P(389590, 14.6, .7, -.3, .8, peak=True); P(401706, 14.72, 1.0, .1, .86); P(754420, 14.72, .75, d=1.4); put(fx, boom(1.2, 130, 42), 14.72, .8); P(504626, 15.55, .6, .5, .9)
# blocks
for i, a in enumerate((16.5, 17.0, 17.5)): P(431019, a, .85, .25, 1 - .06 * i); P(105287, a + .03, .45, .2, 1.1, d=.8)
P(879797, 17.52, .6, .2)
for i in range(14): P(431019, 18.3 + i * .075, .22 + .012 * i, .6 * np.sin(i * 2.1), 1.5 + .04 * i, d=.2)
P(754420, 19.3, .5, d=1.); P(105287, 19.32, .35)
# snow
bed(454191, 20.0, 24.0, .62, 1.05); bed(534855, 20.0, 24.0, .50, 1.1, ss=12, pan=.2)
for i in range(7): P(163456, 20.25 + i * .155, .22, .5, 1.25, d=.25)
P(446625, 21.2, .75, .5); P(389590, 22.2, .7, 0, .7, peak=True); P(446625, 22.75, .95, -.2, .9); put(fx, boom(1.8), 22.75, .8); P(504626, 23.45, .6); P(105287, 23.47, .35)
# arena
for a, g, r in ((24.5, .75, 1.05), (24.78, .75, 1.12), (25.5, .9, .95)): P(389590, a - .06, .4, 0, 1.3, peak=True); P(524956, a, g, .1, r); put(fx, boom(.5, 150, 50), a, .4)
P(389590, 25.1, .5, -.3, peak=True); put(fx, swoosh(.5), 26.02, .7); P(524956, 26.55, 1.0, 0, .75); P(733906, 26.55, .8); P(754422, 26.55, .8); put(fx, boom(1.8), 26.55, .95); P(879271, 27.05, .85); P(754420, 27.05, .6, d=1.2); P(504626, 27.72, .9, .4, .85); P(105287, 27.74, .35, .4); bed(558983, 24, 28, .22)
# site
P(412558, 28.55, .9, -.2); P(244926, 28.8, .5); bed(558983, 28.6, 30.3, .60, fo=.5); P(278205, 30.05, .35)
for i in range(3): a = 30.5 + .25 * i; P(163456, a, .95, .05, 1 + .03 * i, d=1.0); P(879797, a + .03, .22, .3 * (i - 1), 1 + .12 * i); put(fx, boom(.35, 170, 55), a, .4)
P(389590, 31.25, .4, 0, 1.2, peak=True)
# candy
bed(494567, 32.0, 36.0, .30, 1.1, hi=2500); P(389590, 32.9, .45, .4, .75, peak=True); P(389590, 33.7, .45, -.4, .75, peak=True); put(fx, swoosh(.55), 33.97, .6); P(524956, 34.52, .8, 0, .9); P(731262, 34.52, .95, -.1); P(754420, 34.52, .5, d=.8); q = tt(1.1); put(fx, np.sin(2 * np.pi * np.cumsum(500 + 700 * np.sin(np.pi * q / 1.1)) / SR) * np.sin(np.pi * q / 1.1), 34.62, .10, -.4); P(754420, 35.14, .55, d=.8)
# hall of games
P(278205, 36.1, .5)
for n in range(1, 21): a = 36.25 + n * .125; P(278205, a, .34, .8 * np.sin(n * 2.4), .9 + .02 * n, d=.25); q = tt(.12); put(fx, np.sin(2 * np.pi * hz(50 + [0, 3, 7, 10, 12][n % 5] + 12 * (n // 10)) * q) * np.exp(-q * 22), a, .14, .6 * np.sin(n * 2.4))
P(754420, 36.67, .5, d=1.); put(fx, swoosh(1.3), 38.7, .75); P(859482, 39.95, .35, peak=True)
# finale
for i in range(9): a = 40.55 + i * .0625; P(406197, a, .42 + .02 * i, -.8 + .2 * i, 1.0 + .03 * (i % 3), d=.6); put(fx, boom(.35, 120, 45), a, .3)
P(754422, 41.05, .85); put(fx, boom(2.2), 41.05, .8); P(412558, 41.08, .5); bed(558983, 41.1, 46.9, .34, fi=.4, fo=.9); P(389590, 42.95, .45, 0, 1.1, peak=True); P(384187, 43.0, .4); P(687107, 44.45, 1.0, .1); P(571513, 44.52, .85, .1); P(754420, 44.45, .4, d=.8); P(879797, 44.6, .4, .2)
fx += rev(flt(fx, 180, 'high'), ir(1.9, 3.2), .26)
# ---------- voice
vo, act, raw_v = mk(), np.zeros(N), np.zeros(N)
for k, a, _ in LINES:
    x, sr = sf.read(os.path.join(HERE, 'voice', k + '.wav')); q = np.arange(0, len(x), sr / SR); x = np.interp(q, np.arange(len(x)), x); x = flt(x, 80, 'high'); x = x + .30 * flt(x, 3200, 'high') + .25 * flt(x, 220); x /= np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2)); x = np.tanh(x * .9) * .16; put(vo, x, a); i = int(a * SR); act[i:i + len(x)] = 1; raw_v[i:i + len(x)] += np.abs(x)[:N - i]
env = fftconvolve(raw_v, np.hanning(int(.05 * SR)) / np.hanning(int(.05 * SR)).sum(), 'same'); v = env[(np.arange(int(DUR * 30) + 1) * SR // 30).clip(0, N - 1)]; v = np.clip((v / np.percentile(v[v > .01], 92) - .12) * .72, 0, .72); json.dump(dict(fps=30, v=[round(float(z), 3) for z in v]), open(os.path.join(ROOT, 'assets', 'talk.json'), 'w'))
vo = vo + rev(vo, ir(1.3, 4.5, 400, 6000), .12)
duck = fftconvolve(act, np.hanning(int(.22 * SR)) / np.hanning(int(.22 * SR)).sum(), 'same')[:, None]
rms = lambda x, m: 20 * np.log10(np.sqrt(np.mean(x[m] ** 2)) + 1e-9)
music *= .27 / np.percentile(np.abs(music), 99.5); fx *= .62 / np.percentile(np.abs(fx), 99.8)
music *= 1 - .50 * duck; fxd = fx * (1 - .56 * duck); m = act > 0; mids = lambda x: flt(x, [250, 5000], 'band'); vo *= 1.25
print('while the voice speaks, 250-5000 Hz: voice %.1f  effects %.1f  music %.1f dB' % (rms(mids(vo), m), rms(mids(fxd), m), rms(mids(music), m)))
for k, a, _ in LINES: n = int(a * SR); mm = np.zeros(N, bool); mm[n:n + int(sf.info(os.path.join(HERE, 'voice', k + '.wav')).duration * SR)] = True; d = rms(mids(vo), mm) - rms(mids(fxd + music), mm); print(k, '%.1f' % d, end='  ')
mix = vo + fxd + music; mix = np.tanh(mix * 1.15) / 1.15; mix *= np.interp(t, [0, .02, DUR - .9, DUR - .05, DUR], [0, 1, 1, 0, 0])[:, None]; mix *= .89 / np.abs(mix).max()
os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True); sf.write(os.path.join(ROOT, 'out', 'mix.wav'), mix, SR, subtype='PCM_24'); sf.write(os.path.join(ROOT, 'out', 'fx.wav'), np.clip(fxd, -1, 1), SR); sf.write(os.path.join(ROOT, 'out', 'music.wav'), np.clip(music, -1, 1), SR)
