"""Chatterbox (MIT, built-in default voice) with ONNX Runtime. say.py lines.json outdir ids... ; four takes per line, sampled."""
import sys, json, os, time, subprocess, numpy as np, onnxruntime as ort, soundfile as sf
from tokenizers import Tokenizer
D = '/root/cbx'; L = json.load(open(sys.argv[1])); out = sys.argv[2]; ids = sys.argv[3:] or list(L); os.makedirs(out, exist_ok=True); o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('TH', 4))
S = lambda n: ort.InferenceSession(f'{D}/onnx/{n}.onnx', o); enc, emb, lm, dec = map(S, ('speech_encoder', 'embed_tokens', 'language_model', 'conditional_decoder')); tok = Tokenizer.from_file(f'{D}/tokenizer.json')
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/default_voice.wav', '-f', 'f32le', '-ac', '1', '-ar', '24000', '-'], capture_output=True).stdout; ref = np.frombuffer(raw, np.float32)[None]
cond, ptok, xv, pf = enc.run(None, {'audio_values': ref}); N = int(os.environ.get('TAKES', 4)); START, STOP = 6561, 6562; rng = np.random.default_rng(int(os.environ.get('SEED', 1)))
for k in ids:
    text, ex = L[k]['text'], L[k].get('ex', .75); t0 = time.time(); I = np.array([tok.encode(text).ids], np.int64); pos = np.where(I >= START, 0, np.arange(I.shape[1])[None] - 1); E = np.array([ex], np.float32)
    e = np.concatenate([cond, emb.run(None, {'input_ids': I, 'position_ids': pos, 'exaggeration': E})[0]], 1); e = np.repeat(e, N, 0); pk = {f'past_key_values.{l}.{q}': np.zeros((N, 16, 0, 64), np.float32) for l in range(30) for q in ('key', 'value')}; mask = np.ones((N, e.shape[1]), np.int64); G = np.full((N, 1), START); done = np.zeros(N, bool)
    for i in range(int(40 + 6 * len(text))):
        r = lm.run(None, {'inputs_embeds': e, 'attention_mask': mask, **pk}); z = r[0][:, -1].astype(np.float64); s = np.take_along_axis(z, G, 1); np.put_along_axis(z, G, np.where(s < 0, s * 1.2, s / 1.2), 1); z /= L[k].get('temp', .75); p = np.exp(z - z.max(1, keepdims=True)); p[p < .06] = 0; p /= p.sum(1, keepdims=True)
        n = np.array([STOP if d else rng.choice(p.shape[1], p=q) for d, q in zip(done, p)])[:, None]; G = np.concatenate([G, n], 1); done |= n[:, 0] == STOP
        if done.all(): break
        for j, q in enumerate(pk): pk[q] = r[1 + j]
        mask = np.concatenate([mask, np.ones((N, 1), np.int64)], 1); e = np.concatenate([emb.run(None, {'input_ids': np.minimum(n[a:a + 1], STOP).astype(np.int64), 'position_ids': np.array([[i + 1]], np.int64), 'exaggeration': E})[0] for a in range(N)], 0)
    for a in range(N):
        g = G[a, 1:]; g = g[:np.argmax(g == STOP)] if (g == STOP).any() else g; g = g[g < START]; w = dec.run(None, {'speech_tokens': np.concatenate([ptok, g[None]], 1), 'speaker_embeddings': xv, 'speaker_features': pf})[0][0]; sf.write(f'{out}/{k}_{a}.wav', w, 24000)
    print(k, i, '%.0fs' % (time.time() - t0), flush=True)
