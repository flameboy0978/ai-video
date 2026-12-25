# Vertical re-edits of talking clips: hook card, joined stories, punch-ins, pixel effects, sound. usage: python edit.py <clips dir> <out dir> <edit> [still t,t,..]
import sys, json, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
C, O, E = sys.argv[1:4]; STILL = [float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
W, H, FPS, SR = 1080, 1920, 24000/1001, 48000
SFX = '/home/user/ai-video/films/%s/audio/sfx/fs-%s.mp3'; BGM = '/root/video-shotcraft/assets/audio/bgm/%s.mp3'; PX = '/root/pixelfx/records/'; HERE = '/home/user/ai-video/films/'
S_ = dict(whoosh=('pz-trades-bot', 877978), light=('pz-trades-bot', 701104), boom=('pz-trades-bot', 754422), chime=('pz-trades-bot', 879797), ding=('flameland-intro', 571513), boing=('flameland-intro', 731262), punch=('flameland-intro', 524956), rumble=('pz-trades-bot', 856174), tick=('pz-trades-bot', 872341))
# segs: (clip, from, to, layout). card: (from, text). punch: (t, scale, length, cx, cy). fx: (t, effect, scale, x, y, length). sfx: (t, name, gain dB)
ED = dict(
 brian=dict(segs=[('533', 1.30, 7.75, 'full'), ('532', .40, 2.24, 'full'), ('532', 2.64, 3.62, 'full'), ('532', 3.62, 6.45, 'meme'), ('532', 7.02, 9.62, 'meme')], bgm='tonight-hiphop', cards=[(0, 'His parents never got\nthis yearbook photo 💀'), (6.45, 'His favorite Bad Luck\nBrian meme 😭')]),
 kid=dict(segs=[('540', 0.0, 5.12, 'full'), ('542', .10, 1.66, 'full'), ('542', 1.98, 8.34, 'full')], bgm='g-eazy-nba-type', cards=[(0, 'The Success Kid baby\nis all grown up 😳'), (5.12, 'How the photo\nactually happened 👶')]),
 kelly=dict(segs=[('539', 7.40, 8.50, 'full'), ('539', .06, 11.45, 'full')], bgm='cat-walk', cards=[(0, 'The first time “Kelly” from\n“Shoes” felt famous 😭')]))
D = ED[E]; T0 = [0]
for s in D['segs']: T0.append(T0[-1] + s[2] - s[1])
DUR = T0[-1]; N = int(DUR * FPS); at = lambda i, t: T0[i] + t - D['segs'][i][1]      # clip time -> edit time
if E == 'brian':
    D['punch'] = [(at(0, 5.96), 1.0, 0, 540, 900), (at(0, 6.62), 1.07, 1.1, 540, 900)]; D['fx'] = [(at(3, 5.55), 'lightning/storm-cloud', 5, 540, 890, 99)]
    D['sfx'] = [(0, 'whoosh', -13), (T0[1] - .12, 'light', -13), (at(3, 3.66), 'tick', -12), (at(3, 4.5), 'tick', -12), (at(3, 5.30), 'boom', -9), (at(3, 5.55) + 1.77, 'rumble', -14)]
    WORDS = [(at(3, a), w) for a, w in ((3.64, 'PARENTS'), (3.95, 'GET'), (4.12, 'DIVORCED'))], [(at(3, a), w) for a, w in ((4.45, 'NO'), (4.62, 'ONE'), (4.85, 'FIGHTS'), (5.05, 'OVER'), (5.22, 'CUSTODY'))]; HARD = at(4, 7.15)
if E == 'kid':
    D['punch'] = [(at(0, 1.10), 1.06, .95, 540, 620), (at(2, 6.66), 1.05, 1.7, 540, 700)]; D['fx'] = [(at(2, 5.80), 'ui/achievement', 4, 540, 1530, 2.4)]
    D['sfx'] = [(0, 'light', -14), (at(0, 1.08), 'boom', -13), (T0[1] - .12, 'whoosh', -14), (at(1, 1.0), 'boing', -13), (at(2, 2.66), 'light', -16), (at(2, 5.95), 'chime', -11)]
    D['note'] = [(at(1, .15), at(1, 1.0), '(his mom)')]
if E == 'kelly':
    D['punch'] = [(0, 1.09, 1.10, 540, 850), (at(1, 7.50), 1.09, 1.15, 540, 850), (at(1, 10.2), 1.05, 1.3, 540, 800)]; D['fx'] = [(at(1, 7.60), 'explosions/cartoon-pow', 4, 205, 610, 1.05)]
    D['sfx'] = [(0, 'punch', -11), (T0[1] - .10, 'whoosh', -11), (at(1, 5.12), 'light', -17), (at(1, 7.58), 'punch', -10), (at(1, 10.45), 'whoosh', -13)]
# ---- text
FB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; AN = HERE + 'flameland-intro/fonts/Anton.ttf'; EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
def rich(text, size, fill, font=FB, stroke=0):
    f = ImageFont.truetype(font, size); ims = []
    for ln in text.split('\n'):
        runs = []; [runs.append([ord(c) > 0x1F000, c]) if not runs or runs[-1][0] != (ord(c) > 0x1F000) else runs[-1].__setitem__(1, runs[-1][1] + c) for c in ln]; w = sum(size * 1.12 * len(r) if e else f.getlength(r) for e, r in runs); im = Image.new('RGBA', (int(w) + 2 * stroke + 8, int(size * 1.3) + 2 * stroke), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = stroke + 4
        for e, r in runs:
            if e:
                for c in r: g = Image.new('RGBA', (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(g).text((0, 0), c, font=EMO, embedded_color=True); g = g.resize((int(size * 1.1), int(size * 1.04)), 1); im.alpha_composite(g, (int(x), int(size * .12) + stroke)); x += size * 1.12
            else: d.text((x, stroke), r, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255)); x += f.getlength(r)
        ims.append(im)
    return ims
def card(text):
    L = rich(text, 58, (12, 12, 14, 255)); w = max(i.width for i in L) + 76; lh = 70; h = lh * len(L) + 54; im = Image.new('RGBA', (w + 40, h + 50), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), 30, fill=(0, 0, 0, 110)); im = sh.filter(ImageFilter.GaussianBlur(9)); ImageDraw.Draw(im).rounded_rectangle((20, 16, 20 + w, 16 + h), 30, fill=(255, 255, 255, 255))
    for i, l in enumerate(L): im.alpha_composite(l, (20 + (w - l.width) // 2, 16 + 24 + i * lh))
    return im
CARDS = [(t, card(x)) for t, x in D['cards']]; NOTE = [(a, b, rich(x, 54, (255, 255, 255, 255), stroke=7)[0]) for a, b, x in D.get('note', [])]
pop = lambda u: 1 if u >= .22 else (lambda k: 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2)(max(0, u / .22))
def put(fr, im, cx, cy, s=1, a=1):
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), 1)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    x, y = int(cx - im.width / 2), int(cy - im.height / 2); fr.paste(im, (x, y), im)
# ---- pixel effects, whole-number scaling
FX = []
for t, n, s, x, y, L in D['fx']:
    b = PX + n + '/' + n.split('/')[1]; j = json.load(open(b + '.json')); sh = Image.open(b + '.png').convert('RGBA'); sh = Image.merge('RGBA', [c.point(lambda v: min(255, int(v * 1.7 + 22))) for c in sh.split()[:3]] + [sh.getchannel('A')]) if 'cloud' in n else Image.open(b + '.png').convert('RGBA'); fr = []
    for f in j['frames']: q = f['frame']; fr.append(sh.crop((q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h'])))
    if 'cloud' in n:            # close the see-through gap inside the cloud
        for k, g in enumerate(fr):
            q = np.array(g)
            for r in range(8, 58):
                o = np.where(q[r, :, 3] > 200)[0]
                if len(o) > 30: m = slice(o[0], o[-1]); q[r, m][q[r, m, 3] < 200] = (62, 60, 104, 255)
            fr[k] = Image.fromarray(q)
    FX.append((t, fr, s, x, y, L, L > 50))
# ---- meme layout: clean middle of the picture, big meme lines above and below, nothing on top of each other
def memeword(L, t, y, size, fr):
    f = ImageFont.truetype(AN, size); sp = f.getlength(' ') * 1.1; w = sum(f.getlength(x) for _, x in L) + sp * (len(L) - 1); x = (W - w) / 2; d = ImageDraw.Draw(fr)
    for a, word in L:
        if t >= a: d.text((x, y - 22 * max(0, 1 - (t - a) / .1)), word, font=f, fill='white', stroke_width=9, stroke_fill='black')
        x += f.getlength(word) + sp
def meme(src, t):
    z = 1 + .035 * min(1, max(0, (t - T0[3]) / 5)); cw, ch = 760 / z, 542 / z; cx, cy = 560, 826; im = src.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((1080, 770), 1)
    fr = src.crop((60, 560, 300, 760)).resize((27, 48)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), 3).point(lambda v: int(v * .42)); fr.paste(im, (0, 600)); return fr
def reader(n):
    a, b = min(s[1] for s in D['segs'] if s[0] == n), max(s[2] for s in D['segs'] if s[0] == n); p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', f'{C}/{n}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); k = [-1, None]
    def get(i):
        while k[0] < i:
            q = p.stdout.read(W * H * 3)
            if len(q) < W * H * 3: break
            k[0] += 1; k[1] = q
        return Image.frombytes('RGB', (W, H), k[1])
    return get
RD = {}; cur = [None, None]
def frame(i):
    t = i / FPS; s = next(k for k in range(len(D['segs'])) if t < T0[k + 1] - 1e-6 or k == len(D['segs']) - 1); n, a, b, lay = D['segs'][s]; ct = a + t - T0[s]
    if 'hold' in D and t < D['hold'][1]: ct = D['hold'][2]
    if cur[0] != s:                      # segments can go back in time: open the clip again
        if n not in RD or (s and D['segs'][s - 1][0] != n) or D['segs'][s - 1][2] > a: RD[n] = reader(n)
        cur[0] = s
    src = RD[n](int(round(ct * FPS)))
    if lay == 'meme': fr = meme(src, t)
    else:
        z = 1 + .012 * (t - T0[s]) / max(1, b - a); cx, cy = 540, 800
        for p, k, L, x, y in D['punch']:
            if p <= t < p + L: z *= 1 + (k - 1) * min(1, (t - p) / .08 + .3); cx, cy = x, y
        w, h = W / z, H / z; x, y = min(max(cx - w * cx / W, 0), W - w), min(max(cy - h * cy / H, 0), H - h); fr = src.resize((W, H), 3, box=(x, y, x + w, y + h))
    for p, F, k, x, y, L, loop in FX:
        if p <= t < p + L:
            q = int((t - p) * 30)
            if loop or q < len(F): g = F[q % len(F)]; put(fr, g.resize((g.width * k, g.height * k), 0), x, y, 1, min(1, (t - p) / .25) if loop else 1)
    if lay == 'meme':
        memeword(WORDS[0], t, 345, 122, fr); memeword(WORDS[1][:3], t, 1378, 104, fr); memeword(WORDS[1][3:], t, 1496, 104, fr)
        if t >= HARD: g = rich('WHICH HITS HARD.', 56, (255, 230, 0, 255), stroke=7)[0]; put(fr, g, 540, 1318, pop(t - HARD))
    for p, q, g in NOTE:
        if p <= t < q: put(fr, g, 540, 1455, pop(t - p))
    k = max(k for k, (p, _) in enumerate(CARDS) if t >= p); p, g = CARDS[k]; put(fr, g, 540, 244, 1 + .10 * max(0, 1 - (t - p) / .15) if k else 1); return fr
if STILL:
    ims = [frame(int(t * FPS)).resize((405, 720), 1) for t in STILL]; o = Image.new('RGB', (405 * len(ims), 720)); [o.paste(x, (405 * i, 0)) for i, x in enumerate(ims)]; o.save(f'{O}/{E}_still.jpg', quality=90); print(E, 'dur %.2f' % DUR, 'cuts', [round(x, 2) for x in T0]); sys.exit()
# ---- sound: the speech stays as it was; effects and quiet music sit under it
def load(p, ss=0, d=None): r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(d)] if d else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
n = int(DUR * SR); V = np.zeros((n + SR, 2)); X = V.copy(); db = lambda g: 10 ** (g / 20)
for s, (c, a, b, _) in enumerate(D['segs']):
    v = load(f'{C}/{c}.mp4')[int(a * SR):int(b * SR)]; f = int(.012 * SR); r = np.linspace(0, 1, f)[:, None]; v[:f] *= r; v[-f:] *= r[::-1]; i = int(T0[s] * SR); V[i:i + len(v)] += v
for t, k, g in D['sfx']:
    v = load(SFX % S_[k]); v = v[np.argmax(np.abs(v).max(1) > .02 * np.abs(v).max()):][:int(2.2 * SR)]; v = v / np.abs(v).max() * db(g); f = min(len(v), SR // 4); v[-f:] *= np.linspace(1, 0, f)[:, None]; i = max(0, int(t * SR)); m = min(len(v), len(X) - i); X[i:i + m] += v[:m]
rms = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9); sp = rms(V[:n]); M = load(BGM % D['bgm'], 20, DUR + 1)[:n + SR]; M = M * db(sp - 21 - rms(M)); M = np.pad(M, ((0, n + SR - len(M)), (0, 0))); M[:SR // 4] *= np.linspace(0, 1, SR // 4)[:, None]; mix = (V + X + M)[:n]; f = int(.06 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
print(E, 'speech %.1f effects %.1f music %.1f dB' % (sp, rms(X[:n]), rms(M[:n]))); sf.write(f'{O}/{E}.wav', mix, SR, subtype='FLOAT')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24000/1001', '-i', '-', '-i', f'{O}/{E}.wav', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', f'{O}/{E}.mp4'], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print(E, 'done', round(DUR, 2))
