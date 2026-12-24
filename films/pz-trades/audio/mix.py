"""Original score (synthesised here, 140 BPM, D minor) + sound effects + voice -> out/mix.wav
python audio/mix.py    levels: voice loudest, effects next, music under both"""
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
C = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'cues.mjs')])); DUR = C['dur']; N = int(SR * DUR); B = 60 / 140; rng = np.random.default_rng(5)
flt = lambda x, f, k='low', o=2: sosfilt(butter(o, np.array(f) / (SR / 2), k, output='sos'), x, axis=0)
mk = lambda: np.zeros((N, 2))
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
def sub(m, d, m2=None):
    t = tt(d); f = np.full(len(t), hz(m)); 
    if m2: f = hz(m) * (hz(m2) / hz(m)) ** np.clip((t - d * .55) / (d * .25), 0, 1)
    f = f * (1 + .6 * np.exp(-t * 60)); x = np.sin(2 * np.pi * np.cumsum(f) / SR); x = np.tanh(x * 2.4) * .8 + .12 * flt(np.tanh(x * 9), [150, 1400], 'band'); return x * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 40) * np.exp(-t * .55)
def saw(m, d, det=.10, v=5):
    t = tt(d); L = np.zeros((len(t), 2))
    for i in range(v):
        o = (i / (v - 1) - .5) * 2; ph = (hz(m + o * det) * t + rng.random()) % 1; s = 2 * ph - 1; L[:, 0] += s * (1 - .7 * max(0, o)); L[:, 1] += s * (1 + .7 * min(0, o))
    return L / v
def bell(m, d=.55):
    t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t + 2.6 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 14)) * np.exp(-t * 7) + .35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 11)) * np.minimum(1, t * 900)
K, CL, H, OH = kick(), clap(), hat(), hat(True)
drums, bass, keys, pad = mk(), mk(), mk(), mk(); kicks = []
SECT = [(10, 3, 1), (22, 4, 1), (40, 3, .9), (52, 3.5, 1.05), (70, 3, 1)]           # start beat, bars, energy
CH = [(38, [62, 65, 69, 72]), (34, [58, 62, 65, 69]), (41, [60, 65, 69, 72]), (36, [60, 64, 67, 74])]   # Dm7 Bbmaj7 F Cadd9
RIFF = [74, 77, 81, 77, 84, 81, 77, 72, 74, 81, 77, 86, 84, 81, 79, 77]
for si, (b0, bars, e) in enumerate(SECT):
    last = si == 4
    for b in range(int(np.ceil(bars))):
        nb = min(4, (bars - b) * 4); root, ch = CH[b % 4]; T0 = lambda x: (b0 + b * 4 + x) * B
        for x in ([0, 1.5, 2.75] if b % 2 == 0 else [0, .75, 1.5, 3.25]) if not last else [0, 2.5]:
            if x < nb: put(drums, K, T0(x), .95 * e); kicks.append(T0(x))
        if nb > 2: put(drums, CL, T0(2), .62 * e)
        if not last:
            for i in range(int(nb * 4)):
                roll = b % 2 == 1 and i >= 12
                if i % 2 == 0 or roll or i in (5, 11): put(drums, H, T0(i / 4), (.30 if i % 4 == 0 else .20) * e, .25 * np.sin(i))
                if roll: put(drums, H, T0(i / 4 + .125), .13 * e, .3)
            put(drums, OH, T0(.5), .13 * e, -.3)
        put(bass, sub(root, min(1.45, nb) * B), T0(0), .62 * e)
        if nb > 1.5: put(bass, sub(root, 1.2 * B), T0(1.5), .55 * e)
        if nb > 2.75: put(bass, sub(root, min(nb - 2.75, 1.2) * B, root + (12 if b % 2 else -2)), T0(2.75), .55 * e)
        for i in range(int(nb * 4)):
            if last and i % 2: continue
            if (i * 5 + b) % 8 in (0, 3, 5, 6) or i % 4 == 0:
                m = RIFF[(i + b * 4) % 16]; m = min(ch, key=lambda c: abs((c - m) % 12 if (c - m) % 12 < 7 else 12 - (c - m) % 12)); put(keys, bell(m + 12 * (1 + (i % 3 == 0))), T0(i / 4), .16 * e, .5 * np.sin(i * 1.7 + b))
        d = nb * B + .06
        for m in ch: x = saw(m, d); t = tt(d); put(pad, x * (np.minimum(1, t * 60) * np.minimum(1, (d - t) * 25))[:, None], T0(0), .11 * e)
# intro bed, build, held breath, ending
def drone(ms, t0, d, g, a=1.2, r=.4):
    t = tt(d)
    for m in ms: put(pad, saw(m, d, .14) * (np.minimum(1, t / a) * np.minimum(1, (d - t) / r))[:, None], t0, g)
drone([38, 50, 57], 0, 6 * B, .16); drone([38, 50, 57, 62, 69], 6 * B, 4 * B, .20, .02); drone([50, 57], 38 * B, 2 * B, .05, .5, .2); drone([46, 53, 62, 65], 66 * B, 4 * B, .12, .6, .25); drone([38, 50, 57, 65, 69, 76], 70 * B, 15.6 * B, .13, .01, 3.2)
for i in range(16): put(drums, CL, (8 + i / 8) * B, .04 + .016 * i); put(drums, CL, (67.5 + i / 8) * B, .03 + .014 * i) 
for b in (6, 14, 15, 16): put(drums, K, b * B, 1.); put(bass, sub(38, (3 if b == 6 else .9) * B), b * B, .7); kicks.append(b * B)
# arrangement filters and side-chain
sc = np.ones(N)
for k in kicks:
    i = int(k * SR); n = min(int(.24 * SR), N - i); sc[i:i + n] = np.minimum(sc[i:i + n], 1 - .75 * np.exp(-np.arange(n) / SR * 13))
t = np.arange(N) / SR; dark, bright = flt(pad, 520), flt(pad, 3600); op = np.interp(t / B, [0, 5.5, 6, 10, 20, 22, 36, 38, 40, 52, 66, 70, 80, 86], [0, .55, .8, .7, .85, .45, .9, .1, .5, .8, .5, .95, .4, 0])[:, None]
pad = (dark * (1 - op) + bright * op) * sc[:, None]; bass = flt(bass, 28, 'high') * (.35 + .65 * sc[:, None])
dl = keys.copy()
for n, g in ((.75, .42), (1.5, .24), (2.25, .13)): k = int(n * B * SR); dl[k:] += keys[:-k][:, ::-1] * g
hall = ir(2.6, 2.3); keys = dl * (.5 + .5 * sc[:, None]); music = drums * .9 + bass * .95 + keys + pad * 1.05 + rev(keys * 1.2 + pad * .35 + flt(drums, 900, 'high') * .12, hall, 1.0)
for a, b in ((37.6, 39.95), (69.0, 69.97)):            # the two held breaths: near silence before the ping and the logo
    e = np.interp(t / B, [a - .25, a, b, b + .02], [1, .10, .06, 1]); music *= e[:, None]
# ---------- effects
def load(i):
    p = os.path.join(HERE, 'sfx', f'fs-{i}.mp3'); r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float); return x / np.abs(x).max()
raw = {}
def snd(i, peak=False, lo=None, hi=None, d=None):
    x = raw.setdefault(i, load(i)); env = np.convolve(np.abs(x).max(1), np.ones(240) / 240, 'same'); on = int(np.argmax(env > env.max() * .12)); pk = int(np.argmax(env)); x = x[on:]
    if d: n = min(len(x), int(d * SR)); x = x[:n] * np.minimum(1, (n - np.arange(n)) / (.25 * n))[:, None]
    if lo: x = flt(x, lo, 'high')
    if hi: x = flt(x, hi)
    return x, (pk - on) / SR if peak else 0.
def pitch(x, r): i = np.arange(0, len(x) - 1, r); return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def boom(d=1.6, f0=95, f1=34): q = tt(d); f = f1 + (f0 - f1) * np.exp(-q * 9); return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-q * 2.6) * np.minimum(1, q * 400)
def swoosh(d, up=True):
    q = tt(d); n = rng.standard_normal((len(q), 2)); e = (q / d) ** 2.6 if up else (1 - q / d) ** 2; return (flt(n, [300, 1800], 'band') * (1 - q / d)[:, None] + flt(n, [1500, 9000], 'band') * (q / d)[:, None]) * e[:, None] * .6
fx = mk(); cnt = {}
UI = dict(tick=2.6, click=2.3, ratchet=2.2, panel=1.8, row=1.5, whip=1.9, shine=1.5, thud=1.2, select=1.4)   # small sounds must still read over the beat
def P(s, t, g, pan=0, r=1.): g *= UI.get(k, 1); x, o = s; x = pitch(x, r) if r != 1 else x; put(fx, x * np.array([1 - max(0, pan), 1 + min(0, pan)]), t - o / r, g)
for e in C['ev']:
    t0, k = e['t'], e['type']; n = cnt[k] = cnt.get(k, 0) + 1; pn = [-.35, .3, -.15, .4][n % 4]
    if k == 'air': x = flt(rng.standard_normal((int(2.5 * SR), 2)), [60, 500], 'band'); put(fx, x * np.interp(tt(2.5), [0, .8, 2.3, 2.5], [0, 1, 1.4, 0])[:, None], t0, .10)
    elif k == 'riser': put(fx, swoosh(2.571 - t0), t0, .75); P((snd(859482)[0][-int((2.571 - t0) * SR):], 0), t0, .28)
    elif k in ('impact', 'impactBig'): big = k == 'impactBig'; P(snd(754422), t0, .95 if big else .75); P(snd(754420), t0, .75 if big else .5); put(fx, boom(2.2 if big else 1.5), t0, .85 if big else .7); P(snd(856174), t0, .35)
    elif k == 'metal': P(snd(879797), t0, .85, .2); P(snd(778444), t0, .35, -.2, .6)
    elif k == 'whooshBig': P(snd(701104, True), t0 + .06, 1.); put(fx, swoosh(.5), t0 - .42, .7); put(fx, boom(1.0, 120, 40), t0 + .1, .55)
    elif k == 'word': P(snd(754420, d=.9), t0, .6, pn * .4); P(snd(389590, True), t0, .55, pn); put(fx, boom(.5, 160, 48), t0, .6)
    elif k == 'wordBig': P(snd(754422, d=2.2), t0, .8); P(snd(683096, True), t0, .7); put(fx, boom(1.4), t0, .75)
    elif k == 'whip': P(snd([683096, 877978, 389590][n % 3], True), t0 + .05, .75, pn)
    elif k == 'panel': P(snd(878250), t0, .6, pn, .9 + .12 * n)
    elif k == 'tick': P(snd(384187), t0, .5, pn)
    elif k == 'click': P(snd(687107), t0, 1.0, .08)
    elif k == 'shine': P(snd(879797), t0, .6, .25, 1.12)
    elif k == 'fall': q = tt(.85); f = 1500 * np.exp(-q * 1.7); put(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * (q / .85) ** 1.5 * np.minimum(1, (.85 - q) * 40), t0, .10); put(fx, swoosh(.55), t0 + .28, .22)
    elif k == 'ping': P(snd(879786), t0, 1.0); q = tt(1.8); put(fx, sum(np.sin(2 * np.pi * f * q) * np.exp(-q * d) * a for f, d, a in ((1174.7, 3.2, .5), (1760, 4, .35), (2349.3, 6, .22))), t0, .42)
    elif k == 'boom': put(fx, boom(1.7), t0, .8); P(snd(856174), t0, .3)
    elif k == 'row': P(snd(872341), t0, .55, pn, 1 + .06 * n); q = tt(.35); put(fx, np.sin(2 * np.pi * [880, 1046.5, 1318.5][(n - 1) % 3] * q) * np.exp(-q * 13), t0, .16, pn)
    elif k == 'thud': P(snd(754420, d=.7, hi=900), t0, .7, pn, .85 + .06 * n); put(fx, boom(.4, 110, 45), t0, .45)
    elif k == 'select': q = tt(.9); f = 220 * 2 ** (np.minimum(q / .16, 1) * 2); put(fx, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-q * 5), t0, .16); P(snd(879797), t0 + .04, .4)
    elif k == 'ratchet': P(snd(778444, d=.12), t0, .42, pn, 1.5); P(snd(384187), t0, .5, -pn)
    elif k == 'switch': P(snd(778444), t0, .9, 0, .62); P(snd(872341), t0, .8, 0, .7)
    elif k == 'dive': P(snd(859482)[0][-int(1.1 * SR):] if False else (snd(859482)[0][-int(.95 * SR):], 0), t0 - .1, .4); put(fx, swoosh(.65), t0, .6)
    elif k == 'dive2': put(fx, swoosh(.45), t0, .6)
    elif k == 'beam2': put(fx, swoosh(30.0 - t0), t0, .6)
fx += rev(flt(fx, 180, 'high'), ir(1.9, 3.2), .30)
# ---------- voice
vo, act = mk(), np.zeros(N)
for k, a in C['voice']:
    x, sr = sf.read(os.path.join(ROOT, 'voices', k + '.wav')); q = np.arange(0, len(x), sr / SR); x = np.interp(q, np.arange(len(x)), x); x = flt(x, 85, 'high'); x = x + .35 * flt(x, 3200, 'high'); x /= np.sqrt(np.mean(x[np.abs(x) > .02 * np.abs(x).max()] ** 2)); x = np.tanh(x * .32) / .32; put(vo, x, a, .118); i = int(a * SR); act[i:i + len(x)] = 1
vo = vo + rev(vo, ir(1.2, 5, 400, 6000), .10) + np.roll(flt(vo, [500, 5000], 'band'), int(.011 * SR), 0) * np.array([.10, -.10])
duck = np.convolve(act, np.hanning(int(.22 * SR)) / np.hanning(int(.22 * SR)).sum(), 'same')[:, None]
rms = lambda x, m: 20 * np.log10(np.sqrt(np.mean(x[m] ** 2)) + 1e-9)
music *= .30 / np.percentile(np.abs(music), 99.5); fx *= .62 / np.percentile(np.abs(fx), 99.8)
music *= 1 - .52 * duck; fxd = fx * (1 - .38 * duck); m = act > 0
mids = lambda x: flt(x, [250, 5000], 'band')
print('while the voice speaks, 250-5000 Hz: voice %.1f  effects %.1f  music %.1f dB' % (rms(mids(vo), m), rms(mids(fxd), m), rms(mids(music), m)))
mix = vo + fxd + music; mix = np.tanh(mix * 1.15) / 1.15; mix *= np.interp(t, [0, .02, DUR - 1.0, DUR - .05, DUR], [0, 1, 1, 0, 0])[:, None]; mix *= .89 / np.abs(mix).max()
os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True); sf.write(os.path.join(ROOT, 'out', 'mix.wav'), mix, SR, subtype='PCM_24')
for nme, x in (('music', music), ('fx', fxd), ('voice', vo)): sf.write(os.path.join(ROOT, 'out', nme + '.wav'), np.clip(x, -1, 1), SR)
