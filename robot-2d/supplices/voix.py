# voix.py <episode> <travail> : voix allemande (2 prises, garde la plus fidele) -> voz.wav, temps.json, textes.json, scores.json
import json, os, re, sys, urllib.request, subprocess, difflib, numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); EP, W = sys.argv[1], os.path.abspath(sys.argv[2]).replace(os.sep, '/') + '/'; D = W + 'voix/'; os.makedirs(D, exist_ok=True); VOIX = '40f470ff12064bf1897215b41819147c'   # choix du createur, ne jamais changer
J = json.load(open(f'{ICI}/episodes/{EP}/script.json', encoding='utf-8')); L = [(p['id'], p['emotion'], p['texte'], p['pause'], p.get('dit')) for p in J['phrases']]; assert len({l[0] for l in L}) == len(L), 'id en double'
nu = lambda x: x.replace('|', ' ').replace('*', '')
def f(z):
    (n, em, x, _, dit), k = z; o = f'{D}{n}_{k}.mp3'
    if not os.path.exists(o):
        b = json.dumps(dict(text=f'[{em}] {dit or nu(x)}', reference_id=VOIX, format='mp3', latency='normal', temperature=(.7, .85)[k], top_p=.85, prosody=dict(speed=1.0, volume=0))).encode()
        for e in range(4):
            try: open(o, 'wb').write(urllib.request.urlopen(urllib.request.Request('https://api.fish.audio/v1/tts', data=b, headers={'Authorization': 'Bearer ' + os.environ['FISH_API_KEY'].strip(), 'Content-Type': 'application/json', 'model': 's2.1-pro-free'}), timeout=60).read()); break
            except Exception as err: os.path.exists(o) and os.remove(o); print(n, k, type(err).__name__, getattr(err, 'code', ''))
        else: raise SystemExit(f'::error::voix {n} impossible')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', o, '-af', 'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse', '-ar', '48000', '-ac', '1', o[:-3] + 'wav'], check=True)
with ThreadPoolExecutor(6) as p: list(p.map(f, [(l, k) for l in L for k in (0, 1)]))
from faster_whisper import WhisperModel
WM = WhisperModel('small', device='cpu', compute_type='int8'); nor = lambda s: re.sub(r'[^a-zäöüß0-9 ]', '', s.lower()); SR = 48000
def court(a,mx=.20):
    """raccourcit les silences internes trop longs"""
    h=480; e=np.array([np.abs(a[i:i+h]).max() for i in range(0,len(a),h)]); s=e<.018; o=[]; run=0
    for i,z in enumerate(s):
        run=run+1 if z else 0
        if run*h/SR<=mx: o.append(a[i*h:(i+1)*h])
    return np.concatenate(o)
t = 1.80; V = []; T = {}; S = [[0, J['titre']]]; SC = {}
for n, em, x, pa, dit in L:
    R = []
    for k in (0, 1):
        a, _ = sf.read(f'{D}{n}_{k}.wav'); a = court(a); seg = list(WM.transcribe(np.pad(a[::3].astype(np.float32), (1600, 3200)), language='de', word_timestamps=True)[0]); q = ' '.join(g.text.strip() for g in seg)
        w = [(y.word, max(0, y.start - .1), y.end - .1) for g in seg for y in g.words]; R.append((max(difflib.SequenceMatcher(None, nor(nu(c)), nor(q)).ratio() for c in (x, dit or x)), a, w, q))
    b = max(R, key=lambda r: (round(min(r[0], .92), 2), -len(r[1]))); a = b[1] / np.abs(b[1]).max() * .8; d = len(a) / SR; T[n] = [round(t, 3), round(t + d, 3)]; V.append((t, a)); SC[n] = round(b[0], 2); print(('A REVOIR ' if b[0] < .85 else '') + n, '%.2f' % b[0], '%.2fs' % d, b[3])
    ch = x.split('|'); C = [len(nu(c)) for c in ch]; tot = sum(C); cum = 0; ww = b[2]; wc = [len(z[0].strip()) for z in ww]; wt = sum(wc) or 1
    for c, m in zip(ch, C):
        fr = cum / tot; best = 0
        if ww and cum: best = min(((abs(sum(wc[:i]) / wt - fr), z[1]) for i, z in enumerate(ww)))[1]
        S.append([round(t + best - .03, 3), c]); cum += m
    t += d + pa
Z = np.zeros(int(t * SR) + SR)
for q, a in V: i = int(q * SR); Z[i:i + len(a)] += a
sf.write(W + 'voz.wav', Z[:int(t * SR)], SR)
for nom, o in (('temps', dict(T=T, fin=t)), ('textes', S), ('scores', SC)): json.dump(o, open(f'{W}{nom}.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('DUREE %.1f s' % t); 61 <= t <= 78 or print('::warning::duree hors de 61 a 78 s : %.1f s' % t)
