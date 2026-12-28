"""Soundtrack: "Putrid | Trap instrumental" by kontraamusic (CC0), cut on its own beats, plus recorded sound effects (CC0). The lyrics are performed by an AI voice (voice.py).
python audio/sound.py  -> out/mix.wav"""
import os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); SR = 48000; B = .4; DUR = 52 * B; N = int(DUR * SR); db = lambda g: 10 ** (g / 20)
flt = lambda x, f, k, o=2: sosfilt(butter(o, f / (SR / 2), k, output='sos'), x, axis=0)
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def put(bus, x, t, g=0., pan=0.):
    i = int(round(t * SR)); s = max(0, -i); i = max(0, i); n = min(len(x) - s, N - i)
    if n > 0: bus[i:i + n] += x[s:s + n] * db(g) * np.array([1 - max(0, pan), 1 + min(0, pan)])
def fade(x, a=.004, b=.05): x = x.copy(); a, b = int(a * SR), int(b * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
# ---------- music: (film beat, first and last beat in the track, gain, low cut). Verse one is thin, so the bass lands with the lock
M = load(os.path.join(H, 'music-putrid.mp3')); mu = np.zeros((N, 2)); X = .008
for at, a, b, g, lo in ((0, 48, 68, -1.5, 130), (20.5, 28.5, 32, 1, 0), (24, 32, 52, 0, 0), (44, 56, 64, 0, 0)):
    s = M[int((a * B - X) * SR):int((b * B + X) * SR)]; s = flt(s, lo, 'high') if lo else s; put(mu, fade(s, X, .04 if at == 0 else 2 * X), at * B - X, g)
# ---------- recorded effects
raw = {}
def snd(i, d=None, hi=None, r=1., peak=False, rev=False):
    x = raw.setdefault(i, load(os.path.join(H, 'sfx', f'fs-{i}.mp3'))); x = flt(x, hi, 'low') if hi else x
    e = np.convolve(np.abs(x).max(1), np.ones(240) / 240, 'same'); on = max(0, int(np.argmax(e > e.max() * .12)) - 60); pk = int(np.argmax(e)) - on; x = x[on:]
    if r != 1: q = np.arange(0, len(x) - 1, r); x = np.stack([np.interp(q, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); pk = int(pk / r)
    if d: x = x[:int(d * SR)]
    if rev: x = x[::-1]
    x = fade(x, .001, min(.3 * len(x) / SR, .4)); return x / np.abs(x).max(), pk / SR if peak else 0.
fx = np.zeros((N, 2)); P = lambda s, b, g, pan=0.: put(fx, s[0], b * B - s[1], g, pan)
WH = [683096, 877978, 389590]; whoosh = lambda b, g=-9, k=0, pan=0.: P(snd(WH[k % 3], peak=True, r=1.1), b, g, pan)
P(snd(754422), 0, -6); [P(snd(872341, r=.9 + .012 * i), .1 + i * .11, -15, .3 * np.sin(i)) for i in range(16)]; whoosh(2, -7); P(snd(754420, d=.9), 2.1, -9)                  # the counter runs up, then the push in
for i, b in enumerate((4, 5, 6, 7)): whoosh(b + .1, -11, i, [-.3, .3][i % 2]); P(snd(687107, r=1.1), b, -11)                                                                                # a flick for every video
P(snd(754422), 4, -10); P(snd(754422), 6, -10)
for i, b in enumerate((8, 8.5, 9)): P(snd(754420, d=.8, r=1 + .06 * i), b, -5); P(snd(256211, d=.35), b, -13, [-.4, .4, 0][i])
P(snd(583065, d=1.6), 10, -14); P(snd(754422), 10, -7); [P(snd(256211, d=.25, r=1 + .05 * i), 10 + i * .25, -15, .7 * np.sin(i * 2.4)) for i in range(8)]
whoosh(12, -8); [P(snd(879786, r=1 + .06 * i), 12.25 + i * .25, -18 + .4 * i, .6 * np.sin(i * 2)) for i in range(7)]                                                                       # likes going up in pitch
whoosh(14, -8, 1); [(P(snd(701104, peak=True, r=1.3), b, -11, [-.3, .3, -.2, 0][i]), P(snd(754420, d=.6, r=1.15 - .1 * i), b + .12, -9 + i)) for i, b in enumerate((14, 14.5, 15, 15.5))]     # each paper lands lower
[whoosh(16 + i * .5, -10 + .5 * i, i, .6 * (-1) ** i) for i in range(8)]
P(snd(43404), 20, -4)                                                                                                                                                                      # the record stops
P(snd(412751, d=3 * B), 20.9, -16); x, _ = snd(859482); m = int(np.argmax(np.convolve(np.abs(x).max(1), np.ones(2400) / 2400, 'same'))); x = fade(x[max(0, m - int(1.5 * SR)):m], .7, .01); put(fx, x, 24 * B - len(x) / SR, -12)
P(snd(406197, d=2.2), 24, -3); P(snd(754422), 24, -4); P(snd(391704, r=.6), 24, -6); P(snd(778444, r=.8), 24.02, -9); P(snd(57204, d=.8), 24, -9)
P(snd(754420, d=.8), 25, -7); whoosh(26, -8); whoosh(26.9, -6, 1, .3); P(snd(57204, d=.8), 27, -13)
for i, b in enumerate((29, 30, 31)): P(snd([758207, 583065, 758207][i], r=[1, 1.05, .88][i], d=1.5), b, -4); P(snd(754422), b, -5); whoosh(b - .6, -12, i); P(snd(57204, d=.6, r=1 + .03 * i), b, -13)
whoosh(32, -8); P(snd(754420, d=.9), 32, -7); P(snd(754420, d=.7), 32.8, -10); whoosh(34, -8, 1)
[(P(snd(687107, r=.92 + .05 * i), 34.25 + i * .25, -5, .15), P(snd(872341, r=.9 + .07 * i), 34.25 + i * .25, -10, -.2)) for i in range(5)]
whoosh(36, -8, 2); [(P(snd(391704, r=.9 + .05 * i), 36.3 + i * .5, -8, -.4 + .13 * i), P(snd(754420, d=.4, r=1.3), 36.3 + i * .5, -11)) for i in range(7)]; P(snd(879786), 39.3, -9)
whoosh(40, -8); P(snd(754420, d=.8), 40.8, -8); whoosh(41.6, -6, 1); [P(snd(754420, d=.7, r=.9 + .1 * i), 42.02 + i * .5, -5 + .5 * i, -.3 + .2 * i) for i in range(4)]
P(snd(754422), 44, -3); P(snd(406197, d=1.6, hi=2500), 44, -9); whoosh(44, -9, 2); P(snd(57204, d=.9), 44, -11)
P(snd(391704, r=.75), 46, -4); P(snd(406197, d=1.4, r=1.25), 46, -7); P(snd(754422), 46, -7); P(snd(754422), 48, -14)
g = np.ones(N)                                                                                                                                                                            # the beat steps back a touch under the hits
for b in (24, 29, 30, 31, 44, 46): i = int(b * B * SR); q = np.arange(int(.4 * SR)) / SR; g[i:i + len(q)] = np.minimum(g[i:i + len(q)], 1 - .3 * np.exp(-q * 8))
import sys; sys.path.insert(0, H); from voice import build
vo, ve, info = build(N); print(info); sg = np.clip(ve / .05, 0, 1); k9 = np.exp(-np.arange(int(.25 * SR)) / (.07 * SR)); sg = np.minimum(1, np.convolve(sg, k9 / k9.sum())[:N] * 1.15)
lo = flt(mu, 180, 'low'); mu = lo * (1 - .22 * sg)[:, None] + (mu - lo) * (1 - .52 * sg)[:, None]; fx *= (1 - .38 * sg)[:, None]                                                          # the beat dips under the words, its bass much less
mix = mu * db(-4) * g[:, None] + fx + vo * db(float(os.environ.get('VO', 3))); e = int(1.0 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.3
os.makedirs(R + '/out', exist_ok=True); sf.write(R + '/out/mix.wav', mix, SR, subtype='FLOAT'); r = lambda x, a: 20 * np.log10(np.sqrt((x[int(a * B * SR):int((a + 2) * B * SR)] ** 2).mean()) + 1e-5)
sf.write(R + '/out/vo.wav', vo, SR, subtype='FLOAT'); print('peak %.1f dB | beat: music/effects/voice ' % (20 * np.log10(np.abs(mix).max())) + '  '.join('%d: %.0f/%.0f/%.0f' % (a, r(mu * db(-4), a), r(fx, a), r(vo * db(3), a)) for a in range(0, 52, 2)))
