"""Puts the chosen vocal takes (voices/) on their beats, then compresses, doubles and echoes them. Used by sound.py."""
import json, os, subprocess, tempfile, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(os.path.dirname(H), 'voices'); SR = 48000; B = .4
# take, first word, last word (exclusive), beat it lands on, most beats it may last, doubled 0..1, echo on the last word 0..1
PH = [('01_1', 0, 4, .95, 3, .0, .0), ('02_2', 0, 3, 4, 2, .0, .0), ('02_2', 3, 6, 6, 1.95, .0, .35), ('03_1', 0, 4, 7.95, 2.2, .3, .0), ('03_3', 4, 7, 10.2, 1.75, .6, .3), ('04_1', 0, 3, 12, 1.95, .0, .0), ('04_3', 3, 6, 14, 1.95, .0, .3), ('05_1', 0, 7, 15.95, 4.15, .4, .6), ('06_0', 0, 1, 20.7, 2, .0, .7),
      ('07_2', 0, 2, 24.02, 1.9, 1, .3), ('07_2', 2, 5, 26, 1.95, 1, .35), ('08_3', 0, 3, 28, 1.95, .8, .0), ('08_3', 3, 7, 30, 2.1, .8, .35), ('09_3', 0, 3, 32.1, 1.85, .8, .0), ('09_3', 3, 6, 34, 1.95, .8, .35), ('10_3', 0, 3, 36, 1.95, .8, .0), ('10_3', 3, 6, 38, 1.95, .8, .35), ('11_1', 0, 2, 40, 1.9, .8, .0), ('11_1', 2, 4, 42, 1.95, .8, .35), ('12_1', 0, 2, 44.2, 1.8, 1, .3), ('12_1', 2, 5, 46.1, 3.4, .5, .5)]
flt = lambda x, f, k, o=2: sosfilt(butter(o, f / (SR / 2) if np.isscalar(f) else [q / (SR / 2) for q in f], k, output='sos'), x)
env = lambda x, w=.01: np.convolve(np.abs(x), np.ones(int(w * SR)) / int(w * SR), 'same')
def ff(x, af):
    with tempfile.TemporaryDirectory() as d: sf.write(d + '/a.wav', x, SR, subtype='FLOAT'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', d + '/a.wav', '-af', af, '-ar', str(SR), '-c:a', 'pcm_f32le', d + '/b.wav'], check=True); return sf.read(d + '/b.wav')[0]
def cut(x, t):  # the quietest point near a word boundary
    a, b = max(0, int((t - .16) * SR)), int((t + .06) * SR); return a + int(np.argmin(env(x, .02)[a:b]))
def build(n):
    W = json.load(open(V + '/words.json')); dry = np.zeros((n, 2)); send = np.zeros(n); rev = np.zeros(n); info = []
    for k, a, b, beat, mx, dbl, ec in PH:
        x, s = sf.read(f'{V}/{k}.wav'); x = resample_poly(x, SR, s); i = cut(x, W[k][a][1]) if a else 0; j = cut(x, W[k][b][1]) if b < len(W[k]) else len(x); x = x[i:j].copy()
        e = env(x); on = np.argmax(e > e.max() * .10); off = len(e) - np.argmax(e[::-1] > e.max() * .05); x = x[max(0, on - 240):min(len(x), off + 1200)]; r = max(1., min(1.38, len(x) / SR / (mx * B)))
        if r > 1.01: x = ff(x, f'rubberband=tempo={r:.4f}:formant=preserved:pitchq=quality')
        x = ff(x, 'highpass=f=95,deesser=i=0.35,equalizer=f=260:t=q:w=1:g=-2.5,equalizer=f=3600:t=q:w=1:g=3.5,highshelf=f=9500:g=2,acompressor=threshold=-26dB:ratio=5:attack=4:release=70:makeup=2'); g = env(x, .05); x *= (.24 if k == '06_0' else .16) / np.sqrt((x[g > g.max() * .2] ** 2).mean()); m = min(240, len(x) // 4); x[:m] *= np.linspace(0, 1, m); q = min(960, len(x) // 3); x[-q:] *= np.linspace(1, 0, q)
        p = int(beat * B * SR); add = lambda bus, y, o, gn: bus.__setitem__(slice(p + o, p + o + len(y)), bus[p + o:p + o + len(y)] + (y * gn)[:len(bus[p + o:p + o + len(y)])])
        for c in (0, 1): add(dry[:, c], x, 0, 1.)
        if dbl:
            for c, st, d in ((0, -.18, .013), (1, .16, .019)): y = ff(x, f'rubberband=pitch={2 ** (st / 12):.5f}:formant=preserved,highpass=f=220'); add(dry[:, c], y, int(d * SR), .42 * dbl)
        if ec: t = x.copy(); z = int(len(t) * .55); t[:z] = 0; t[z:z + 960] *= np.linspace(0, 1, min(960, len(t) - z)); add(send, t, 0, ec)
        add(rev, x, 0, 1.); info.append((k, a, beat, round(r, 2), round(len(x) / SR / B, 2)))
    send = flt(send, (400, 3800), 'band')                         # echoes: three eighth-note repeats, left, right, left
    for i in range(1, 5): o = int(i * .75 * B * SR); dry[o:, i % 2] += send[:n - o] * .62 ** i; dry[o:, 1 - i % 2] += send[:n - o] * .62 ** i * .35
    R = np.random.default_rng(4); t = np.arange(int(.9 * SR)) / SR; src = flt(rev, (300, 7000), 'band')
    for c in (0, 1): h = R.standard_normal(len(t)) * np.exp(-t * 9); h[:int(.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum()); dry[:, c] += fftconvolve(src, h)[:n] * .13
    return dry, env(rev, .06), info
