# tension.py : musique + vrais sons (montees, coups, violons, coeur, tic-tac) poses tout seuls sur les moments forts.
# Les sons sont dans le dossier SONS (hors du depot). Sans ce dossier, la video garde les bruitages fabriques.
import os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; FP = 24
def pistes(P, N, en, V):
    """-> (musique + sons, liste des moments) ou (None, []) ; en = presence de la voix (0 a 1), V = voix"""
    D = os.environ.get('SONS') or os.path.abspath(os.path.join(os.path.dirname(__file__), '../../horreur_film_sons'))
    if not os.path.exists(D + '/musique.flac'): return None, []
    lit = {}
    def S(n):
        if n not in lit: lit[n] = sf.read(f'{D}/{n}.flac', always_2d=True, dtype='float32')[0]
        return lit[n]
    def pic(x): k = len(x) // 1200; e = (x[:k * 1200].mean(1).reshape(k, 1200) ** 2).mean(1); return int(np.argmax(e)) * 1200
    E = np.zeros((N, 2), np.float32); PL = P.D['plans']; Q = P.T['plans']; n_ = lambda q: int(q / FP * SR)
    def met(x, i, g):
        x = x * 10 ** (g / 20); d = max(0, -i); i = max(0, i); x = x[d:d + N - i]; E[i:i + len(x)] += x
    def coup(n, q, g=0.): x = S(n); met(x, n_(q) - pic(x), g)                                      # le pic du son tombe pile sur l'image q
    def montee(q, q0, g=0.):                                                                       # la montee finit pile sur q, sans depasser q0
        d = (q - q0) / FP
        if d < .7: return
        n = 'riser_long' if d > 5.5 else 'riser_moyen' if d > 3. else 'riser_court'; x = S(n); k = min(len(x), int(d * SR)); x = x[-k:].copy(); f = min(k // 3, 12000); x[:f] *= np.linspace(0, 1, f)[:, None]; met(x, n_(q) - k, g)
    def tapis(n, a, b, g, g2=None):
        x = S(n); k = n_(b) - n_(a); x = np.concatenate([x] * (k // len(x) + 1))[:k].copy(); f = min(k // 4, 9600); x *= (10 ** (np.linspace(0, (g if g2 is None else g2) - g, k) / 20))[:, None]; x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; met(x, n_(a), g)
    # ---- les moments forts : (image, force, nom)
    M_ = []; deb = None
    for i, p in enumerate(PL):
        a, b = Q[i]; ac = p.get('acteurs', [])
        if i == 1: M_.append((a, 1, 'debut'))
        for x in ac:
            if 'devient' in x: M_.append((P.quand(dict(a=x['devient']), i), 2, 'bascule'))
            if x.get('action') == 'dos_puis_fige': M_.append((P.quand(dict(a=x.get('a', .4)), i), 1, 'tourne'))
            if x.get('action') == 'surgit': M_.append((P.quand(dict(a=x.get('a', .4)), i), 2, 'surgit'))
            if x.get('action') == 'poursuit': M_.append((a + 3, 2, 'poursuite'))
        if p.get('compte') and deb is None: deb = a; M_.append((a, 3, 'compte'))
        if p.get('choix'): M_.append((P.T.get('q_a', a + 6), 2, 'choix'))
    M_ += [(t, 3, 'arrache') for t, _ in P.TOMBES]
    M_.sort(); R_ = []
    for m in M_:                                                                                   # deux moments trop proches : on garde le plus fort
        if R_ and m[0] - R_[-1][0] < 14: R_[-1] = max(R_[-1], m, key=lambda z: z[1])
        else: R_.append(m)
    av = 0
    for q, f, n in R_:
        montee(q, max(av + 6, q - 24 * (2.4 if f < 3 else 5)), (-18, -15, -11)[f - 1]) if n != 'debut' else coup('aspire', q - 2, -10)
        coup('impact', q, (-6, -1, 2)[f - 1]); av = q
        if n in ('bascule', 'surgit', 'poursuite'): coup('stinger', q, -4); coup('violon_coup', q + 1, -11)
        if n == 'tourne': coup('violon_coup', q, -12)
        if n == 'arrache': x = S('chair'); met(x[:int(3.2 * SR)], n_(q - 34), -7); coup('stinger_long', q, -8)
        if n == 'compte': coup('violon', q + 18, -13)
        if n == 'choix': coup('stinger_long', q, -13)
    fin = Q[-1][1]
    if deb is not None: tapis('coeur', deb, fin, -17, -12); tapis('tictac', deb, fin, -20, -14)       # la pression monte jusqu'a la fin
    for i, p in enumerate(PL):
        if p.get('carton'): tapis('drone', Q[i][0], Q[i][1], -14)
    for r in P.T['repliques']:                                                                     # un rire apres la replique d'un possede
        q = r['qui']
        if q != 'narrateur' and P.D['acteurs'].get(q, {}).get('possede'): met(S('rire'), int((r['s'][1] - .3) * SR), -11)
    for t_, qui in P.TOMBES:                                                                       # il hurle de toutes ses forces quand sa machoire lache
        a = P.D['acteurs'].get(qui, {}); x = S('cri_femme' if a.get('coiffure') in ('longs', 'chignon') else 'cri_homme'); f_ = next((b for i, (q0, b) in enumerate(Q) if q0 <= t_ < b), t_ + 40)
        while f_ < fin and any(PL[i].get('suite') and Q[i][0] == f_ for i in range(len(PL))): f_ = next(b for i, (q0, b) in enumerate(Q) if q0 == f_)
        k = min(len(x), n_(f_ + 3 - (t_ - 9))); x = x[:k].copy(); x[-4800:] *= np.linspace(1, 0, 4800)[:, None]; met(x, n_(t_ - 9), 3)
    # ---- la musique : etouffee dans le retour en arriere, coupee juste avant les deux gros coups, a fond pendant la fuite
    x = S('musique'); x = np.concatenate([x] * (N // len(x) + 1))[:N]; sourd = sosfilt(butter(4, 700, fs=SR, output='sos'), x, axis=0).astype(np.float32); t = np.zeros(N, np.float32); g = np.ones(N, np.float32)
    for i, p in enumerate(PL):
        if p.get('carton'): t[n_(Q[i][0]):n_(Q[i][1])] = 1
    for q, f, n in R_:
        if f == 3: g[max(0, n_(q) - int(.42 * SR)):n_(q)] = 0
    if deb is not None: g[n_(deb):] *= 1.18
    li = lambda v, k: np.convolve(v, np.ones(k, np.float32) / k, 'same').astype(np.float32); t = li(t, 4800)[:, None]; g = li(g, 960)[:, None]; mu = (x * (1 - t) + sourd * 1.7 * t) * g
    rms = lambda z, w: np.sqrt((z[w] ** 2).mean() + 1e-12); w = en > .5; v = rms(V, w); mu *= v / rms(mu.mean(1), w) * 10 ** (-10 / 20); mu *= (1.7 - .7 * en)[:, None]      # sous la voix, remonte dans les silences
    c = np.ones(N, np.float32)
    for q, f, n in R_: i = n_(q); c[max(0, i - 1200):i + int(.32 * SR)] = 0                         # un coup garde sa force, meme pendant une phrase
    E *= (1 - .5 * en * li(c, 1920))[:, None]; E *= v / .14
    return mu + E, [dict(s=round(q / FP, 2), force=f, quoi=n) for q, f, n in R_]
