# voix.py <episode> <dossier de travail> : voix Fish Audio (2 prises, garde la plus fidele), pose sur le temps, sous-titres mot a mot -> temps.json, voix.wav
import difflib, json, os, re, subprocess, sys, unicodedata, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); EP, W = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(W + '/voix', exist_ok=True); SR = 48000; F = 24
D = json.load(open(f'{ICI}/episodes/{EP}.json', encoding='utf-8')); LG = D['langue']; json.dump(D, open(W + '/episode.json', 'w', encoding='utf-8'), ensure_ascii=False)
for a, b in (('.py', 'extra.py'), ('_decor.py', 'extra_decor.py')):
    if os.path.exists(f'{ICI}/episodes/{EP}{a}'): open(f'{W}/{b}', 'w', encoding='utf-8').write(open(f'{ICI}/episodes/{EP}{a}', encoding='utf-8').read())
VOIX = dict(fr='1be6987ed92549dba884ac01aec8c2b8', de='8aff879ba6b74cc0b484b61500d99cc7')[LG]      # regle du createur : une seule voix par langue, ne jamais les echanger
BLANC = .07; nu = lambda s: re.sub(r'\[.*?\]\s*', '', s).strip()
L = [dict(r, plan=i) for i, p in enumerate(D['plans']) for r in p.get('repliques', [])]
def prise(a):
    n, r, k = a; o = f'{W}/voix/{n:02d}_{k}'; t = r['texte'] if r['texte'].startswith('[') else ('[screaming, terrified] ' if LG == 'fr' else '[shouting, scared] ') + r['texte']
    if not os.path.exists(o + '.mp3'):
        c = json.dumps(dict(text=t, reference_id=VOIX, format='mp3', latency='normal', temperature=(.8, .95, .85, .9)[k] if LG == 'fr' else .7, top_p=.85 if LG == 'fr' else .7, prosody=dict(speed=1.0, volume=0))).encode(); err = None
        for e in range(4):
            try: x = urllib.request.urlopen(urllib.request.Request('https://api.fish.audio/v1/tts', data=c, headers={'Authorization': 'Bearer ' + os.environ['FISH_API_KEY'].strip(), 'Content-Type': 'application/json', 'model': 's2.1-pro-free'}), timeout=90).read(); open(o + '.mp3', 'wb').write(x); break
            except Exception as z: err = z
        else: raise SystemExit(f'voix impossible : {type(err).__name__} {getattr(err, "code", "")}')
    s = 'silenceremove=start_periods=1:start_threshold=-42dB'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', o + '.mp3', '-af', f'{s},areverse,{s},areverse', '-ar', str(SR), '-ac', '1', '-f', 's16le', o + '.raw'], check=True)
def lis(n, k, sil=.11):
    """la prise, avec les silences internes raccourcis (la vitesse de la voix ne change pas)"""
    x = np.fromfile(f'{W}/voix/{n:02d}_{k}.raw', np.int16) / 32768.; h = 480; e = np.sqrt([(x[i:i + h] ** 2).mean() for i in range(0, len(x), h)]); m = e < e.max() * .05; S = []; i = 0
    while i < len(m):
        j = i
        while j < len(m) and m[j] == m[i]: j += 1
        y = x[i * h:j * h].copy(); lim = int(sil * SR)
        if m[i] and len(y) > lim: y = np.concatenate([y[:lim // 2], y[-(lim - lim // 2):]])
        if len(y) > 200: r = np.linspace(0, 1, 96); y[:96] *= r; y[-96:] *= r[::-1]
        S.append(y); i = j
    return np.concatenate(S)
with ThreadPoolExecutor(4) as p: list(p.map(prise, [(n, r, k) for n, r in enumerate(L) for k in (0, 1)]))
from faster_whisper import WhisperModel
MO = WhisperModel('small', device='cpu', compute_type='int8'); nor = lambda s: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower().replace('ß', 'ss')).encode('ascii', 'ignore').decode())
def ecoute(x):
    y = np.interp(np.arange(0, len(x), 3), np.arange(len(x)), x).astype(np.float32); s, _ = MO.transcribe(np.pad(y, 3200), language=LG, word_timestamps=True, beam_size=1); return [(w.word.strip(), max(0, w.start - .2), max(0, w.end - .2)) for g in s for w in g.words]
V = []; R = []; PLA = []; MOTS = []; t = .04; DOUTE = []
for i, p in enumerate(D['plans']):
    q0 = t if i else 0.; suivi = p.get('repliques', []); t += p.get('avant', 0.)
    for r in suivi:
        n = next(k for k, l in enumerate(L) if l['plan'] == i and l.get('ok') is None); L[n]['ok'] = 1; C = []
        for k in range(4):
                if k > 1: prise((n, r, k))                    # mal comprise deux fois : deux prises de plus
                x = lis(n, k); w = ecoute(x); C.append((difflib.SequenceMatcher(None, nor(nu(r['texte'])), nor(' '.join(a for a, _, _ in w))).ratio(), -len(x), k, x, w))
                if C[0][0] >= .93 or (k and max(c[0] for c in C) >= .8): break
        b = max(C, key=lambda c: (min(c[0], .88), c[1])); x, w = b[3], b[4]; x = np.tanh(x * (.13 / max(1e-4, np.sqrt((x[np.abs(x) > .012] ** 2).mean()))) * 1.2) / 1.15; d = len(x) / SR; b[0] < .72 and DOUTE.append((round(b[0], 2), nu(r['texte']), ' '.join(a for a, _, _ in w)))
        M = nu(r['texte']).split(); M = [m + (' ' + M[j + 1] if j + 1 < len(M) and not re.search(r'\w', M[j + 1]) else '') for j, m in enumerate(M) if re.search(r'\w', m)] or M                    # les mots du script, au moment ou ils sont dits
        if len(M) == len(w): Z = [(m, t + a, t + e) for m, (_, a, e) in zip(M, w)]
        else: c = np.cumsum([0] + [len(m) + 1.5 for m in M]); c = c / c[-1] * d; Z = [(m, t + c[j], t + c[j + 1]) for j, m in enumerate(M)]
        MOTS += [dict(m=m, a=round(a, 3), b=round(e, 3), r=len(R)) for m, a, e in Z]; R.append(dict(qui=r.get('qui', 'narrateur'), plan=i, visage=r.get('visage', 'neutre'), q=[round(t * F), round((t + d) * F)], s=[t, t + d], texte=nu(r['texte']))); V.append((t, x)); print(i + 1, r.get('qui', 'narrateur'), round(t, 2), round(d, 2), 'prise', b[2], round(b[0], 2)); t += d + BLANC
    t = max(t + p.get('apres', 0.), q0 + p.get('duree', 0.)); PLA.append([q0, t])
FIN = t + .25; PLA[-1][1] = FIN; NQ = int(round(FIN * F)); v = np.zeros(int(NQ / F * SR) + SR)
for a, x in V: i = int(a * SR); v[i:i + len(x)] += x
v = v[:int(NQ / F * SR)]; e = np.array([np.sqrt((v[int(q / F * SR):int((q + 1) / F * SR)] ** 2).mean()) for q in range(NQ)]); e = np.clip(e / np.percentile(e[e > .01], 85), 0, 1); Q = [round(a * F) for a, _ in PLA] + [NQ]
T = dict(NQ=NQ, plans=[[Q[i], Q[i + 1]] for i in range(len(PLA))], repliques=R, mots=MOTS, bouche=[round(float(x), 3) for x in e])
for k in ('a', 'b'):                                                                          # la carte A ou B apparait quand la voix la dit
    z = [m for m in MOTS if R[m['r']]['plan'] == next((i for i, p in enumerate(D['plans']) if p.get('choix')), -1) and nor(m['m']) == k]
    if z: T['q_' + k] = round(z[-1]['a'] * F)
json.dump(T, open(W + '/temps.json', 'w', encoding='utf-8'), ensure_ascii=False); (v * 32767 * .95).clip(-32767, 32767).astype(np.int16).tofile(W + '/voix.raw')
print('DUREE %.1f s, %d images' % (NQ / F, NQ)); [print('A REVOIR (mal compris) :', *x) for x in DOUTE]
mi, ma = (18, 33) if LG == 'fr' else (62, 90)
if not mi <= NQ / F <= ma: print(f'::error::Duree {NQ / F:.1f} s hors limites ({mi} a {ma} s) : raccourcir ou allonger le texte'); sys.exit(1)
