# montage.py <travail> : bruitages + sous-titres mot a mot + voix -> short.mp4, controle.json, controle.jpg
import json, os, re, subprocess, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); os.environ['EP'] = W; sys.path[:0] = [ICI + '/moteur/som', ICI + '/moteur', ICI + '/studio']; sys.argv = ['x']
from sons import *
import plano as P, soundfile as sf, skia, cv2
from scipy.ndimage import uniform_filter1d
FP = 24; NQ = P.NQ; N = int(NQ / FP * SR); E = np.zeros((N + SR * 5, 2)); A = np.zeros((N + SR * 5, 2)); PL = P.D['plans']; Q0 = [a for a, _ in P.T['plans']]
def st(x): x = np.asarray(x, float); return x if x.ndim == 2 else np.stack([x, x], 1)
def X(x, q, g=0., pan=0., B=E): x = st(x) * 10 ** (g / 20) * np.array([1 - max(0, pan) * .7, 1 + min(0, pan) * .7]); i = max(0, int(q / FP * SR)); x = x[:max(0, len(B) - i)]; B[i:i + len(x)] += x
def fond(x, q0, q1, g): x = st(x)[:max(1, int((q1 - q0) / FP * SR))]; t = np.arange(len(x)) / SR; X(x * (np.clip(t / .15, 0, 1) * np.clip((t[-1] - t) / .15, 0, 1))[:, None], q0, g, 0, A)
def eclat(d=1.1, sem=0): t = T(d); return norm(pf(branco(d, sem), 180, 2600) * np.exp(-t / .10) * 1.5 + pf(branco(d, sem + 1), 700, 6000) * np.exp(-t / .045))
def nappe(d, f=55.): t = T(d); return norm(np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.414 * t + np.sin(t * .7)) + .3 * np.sin(2 * np.pi * f * 2.02 * t) * (.5 + .5 * np.sin(t * 1.3)))
fond(nappe(NQ / FP + .2), 0, NQ, -25)                                                         # grondement grave qui ne s'arrete jamais
for i, p in enumerate(PL):
    a, b = P.T['plans'][i]; d = (b - a) / FP + .3; dc = p['decor']; dd = max(1., d)
    if i: X(zunido(.22, 700, 2200, i), a - 3, -15); X(baque(.4, 50, i), a, -9)
    if dc.startswith('rue') or dc == 'foret': fond(norm(vento(dd, i)), a, b, -27)
    if dc == 'rue_feu': fond(norm(crepita(dd, 60, i, 9., 900, 7000)), a, b, -22)
    if dc == 'metro': fond(norm(rolar(dd, i)), a, b, -22)
    if p.get('mouvement') in ('cours', 'retourne'): [X(passo(j + 90, 160 + 14 * (j % 3)), a + 6 * j, -5, (-.35, .35)[j % 2]) for j in range((b - a) // 6 + 1)]; [X(norm(pf(branco(.24, j + a), 500, 2600) * np.sin(np.pi * T(.24) / .24) ** 2), a + 4 + 12 * j, -17) for j in range((b - a) // 12)]; X(zunido(.3, 400, 1800, a), b - 6 if p.get('tourne') else a, -9)
    if p.get('pluie'): fond(norm(pa(branco(dd, 31), 900)), a, b, -24)
    if p.get('alarme'): [X(norm(np.sin(2 * np.pi * 640 * T(.26)) * np.clip((.26 - T(.26)) / .05, 0, 1)), q, -27) for q in range(a, b, 15)]
    if p.get('peur') or p.get('mes_mains'): [X(baque(.25, 48, q), q, -10) for q in range(a + 2, b - 6, 13)]                   # le coeur
    for x in p.get('acteurs', []) + ([dict(p['foule'], foule=1)] if p.get('foule') else []):
        ac = x.get('action', 'parle'); t = P.quand(dict(a=x.get('a', .4)), i)
        if ac == 'dos_puis_fige': X(baque(.6, 48, i), t, -4); [X(passo(j, 180), t + j * .6, -14, (-.6, .5, 0)[j % 3]) for j in range(8 if x.get('foule') else 2)]
        if ac in ('fonce', 'fuit', 'marche'): [X(passo(j + 30, 135 + 10 * (j % 5)), t + j * (1.2 if x.get('foule') else 4), -13 + min(8, j * .2), (-.6, .6, 0)[j % 3]) for j in range(int((b - t) / (1.2 if x.get('foule') else 4)))]
        if ac == 'surgit': X(corta_(i), t, -6); X(baque(.8, 44, i), t, -2)
        if ac == 'tombe': X(baque(.6, 56, i), t + 10, -5)
        if ac == 'poursuit': [X(passo(j + 60, 120 + 10 * (j % 4)), a + j * 5, -13 + min(8, j * .5), (-.4, .4)[j % 2]) for j in range((b - a) // 5)]
        if ac == 'arrache' and a <= P.arr(x['qui'], a) < b: t = P.arr(x['qui'], a); [(X(fibra(.34, j + 5), t + u, -9 + j * 2), X(baque(.3, 60, j), t + u, -12 + j * 2)) for j, u in enumerate((-34, -25, -13))]; [X(fibra(.20, j), t - 12 + 2 * j, -13 + j) for j in range(6)]; X(corta_(3), t, -3); X(eclat(1.2, 5), t, -2); X(baque(.6, 48, 2), t, -4)
    for e in p.get('effets', []):
        t = P.quand(e, i); n = e['quoi']
        if n in ('secousse', 'cri'): X(baque(.8, 44, t), t, -3)
        elif n == 'explosion': X(explode(2.2, 4), t, 0); X(baque(1.2, 38, 5), t, -2)
        elif n == 'tache': X(eclat(1.2, t), t, -2); X(baque(.5, 55, t), t, -5)
        elif n == 'noir': X(clique(.25, 1200, 12000, .008, t), t, -8); X(baque(.6, 46, t), t, -8)
        elif n == 'eclair': X(explode(1.8, 11), t + 2, -6)
        elif n == 'flash': X(tinido(1500, 1., 2), t, -12)
        elif n == 'bulle': X(pop(300, 900), t, -13); X(norm(np.sin(2000 * np.pi * T(.45))), t + 2, -16)
        elif n in ('son_porte', 'son_verre', 'son_craque', 'son_rire'): X(dict(son_porte=lambda: madeira(180, .5), son_verre=lambda: tinido(3100, .8), son_craque=lambda: fibra(.5, t), son_rire=lambda: risada(1.3, t, 120))[n](), t, -7)
    if p.get('choix'): [X(madeira(700 + 90 * j, .25), P.T.get(k, a + 6), -7) for j, k in enumerate(('q_a', 'q_b'))]
PDE = {q: i for i, (a, b) in enumerate(P.T['plans']) for q in range(a, b)}
def compte(i, q):
    """le compte a rebours : [debut, fin] dans le plan, reparti sur sa duree (et celle de ses morceaux)"""
    v = PL[i].get('compte')
    if not v: return None
    n = PL[i].get('n'); g = [j for j in range(len(PL)) if PL[j].get('n') == n] if n else [i]; a, b = P.T['plans'][g[0]][0], P.T['plans'][g[-1]][1]; u = (q - a) / max(1, b - a); k = v[0] + (v[1] - v[0]) * u; return int(np.ceil(k - 1e-6)), k
_tic = None
for q in range(NQ):
    h = compte(PDE.get(q, 0), q); h = h and h[0]
    if h and h != _tic: X(clique(.06, 1800, 7000, .006, q), q, -9); X(baque(.12, 70, q), q, -13)
    _tic = h or _tic
V = np.fromfile(W + '/voix.raw', np.int16) / 32768.; V = np.pad(V, (0, max(0, N - len(V))))[:N]; niv = lambda x: np.sqrt(uniform_filter1d(x ** 2, 7200) + 1e-12); en = uniform_filter1d(np.clip(niv(V) / .03, 0, 1), 4800)
import tension; TN, MOM = tension.pistes(P, N, en, V); fx = E[:N] * (1 - .55 * en)[:, None] * (.60 if TN is None else .38) + A[:N] * (1 - .35 * en)[:, None]; fx = fx if TN is None else fx + TN; print('MUSIQUE', 'non' if TN is None else MOM); sf.write(W + '/brut.wav', np.clip(st(V) + fx, -3, 3) * .5, SR, subtype='FLOAT'); w_ = en > .5; RAP = 20 * np.log10(np.sqrt((V[w_] ** 2).mean()) / (np.sqrt((fx[w_] ** 2).mean()) + 1e-9))
AF = 'loudnorm=I=-14:TP=-1.5:LRA=7'
if TN is not None: m_ = subprocess.run(['ffmpeg', '-hide_banner', '-i', W + '/brut.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; AF = 'volume=%.2fdB,alimiter=limit=0.84:attack=3:release=60:level=false' % (-13.4 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m_)[-1]))      # gain fixe : les montees et les coups gardent leur relief
if os.environ.get('SON_SEUL'):                                                                # seul le son change : on garde les images deja montees
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', W + '/short.mp4', '-i', W + '/brut.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', AF, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', W + '/short_son.mp4'], check=True); print('VOIX AU-DESSUS DU RESTE (quand elle parle) %.1f dB' % RAP); sys.exit()
# ---------------------------------------------------------------- sous-titres : 2 ou 3 mots, le mot dit est en couleur
FT = skia.Typeface.MakeFromFile(ICI + '/moteur/fontes/ArchivoBlack-Regular.ttf'); G = []; Z = []
for m in P.T['mots']:
    if Z and (m['r'] != Z[-1]['r'] or len(Z) >= 3 or sum(len(x['m']) for x in Z) + len(m['m']) > 15 or re.search(r'[.,!?…:]$', Z[-1]['m'])): G.append(Z); Z = []
    Z.append(m)
Z and G.append(Z); choix = next((i for i, p in enumerate(PL) if p.get('choix')), None); Y = 1430
def couleur(r):
    q = P.T['repliques'][r]['qui']
    if q == 'narrateur': return 0xFFC77DFF
    h = P.D['acteurs'][q].get('couleur', '#F47A28'); v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; v = [int(x + (255 - x) * .35) for x in v]; return 0xFF000000 | v[0] << 16 | v[1] << 8 | v[2]
def etiquette(c, r):
    """le nom de celui qui parle, a sa couleur, juste au-dessus du sous-titre"""
    q = P.T['repliques'][r]['qui']
    if q == 'narrateur': return
    a = P.D['acteurs'][q].get('nom', q).upper(); f = skia.Font(FT, 46); w = f.measureText(a); R_ = skia.Rect.MakeXYWH(540 - w / 2 - 30, Y - 158, w + 60, 66); c.drawRoundRect(R_, 33, 33, skia.Paint(AntiAlias=True, Color=0xFF0C0610, Style=skia.Paint.kStroke_Style, StrokeWidth=12)); c.drawRoundRect(R_, 33, 33, skia.Paint(AntiAlias=True, Color=couleur(r))); c.drawTextBlob(skia.TextBlob.MakeFromString(a, f), 540 - w / 2, Y - 108, skia.Paint(AntiAlias=True, Color=0xFF160A20))
def ecrit(c, a, y, t, cor, k=1.):
    f = skia.Font(FT, t); b = skia.TextBlob.MakeFromString(a, f); w = f.measureText(a); c.save(); c.translate(540, y); c.scale(float(k), float(k)); c.drawTextBlob(b, -w / 2, 0, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=t * .24, StrokeJoin=skia.Paint.kRound_Join, Color=0xFF0C0610)); c.drawTextBlob(b, -w / 2, 0, skia.Paint(AntiAlias=True, Color=cor)); c.restore()
def haut(q):
    """en haut de l'image : le carton (HIER...) et le compte a rebours"""
    i = PDE.get(q, 0); p = PL[i]; h = compte(i, q)
    if not p.get('carton') and not h: return None
    S_ = skia.Surface(1080, 420); c = S_.getCanvas()
    if p.get('carton'): a = P.T['plans'][i][0]; ecrit(c, p['carton'].upper(), 300, 120, 0xFFFFE07A, 1 + .25 * np.exp(-(q - a) * .5) if not p.get('suite') else 1.)
    else: n, k = h; u = n - k; ecrit(c, str(n), 330, 210, 0xFFFF4256 if n <= 5 else 0xFFFFFFFF, 1 + .28 * np.exp(-u * 9))
    return S_.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)
def titre(q):
    s = q / FP; g = next((i for i in range(len(G)) if G[i][0]['a'] - .03 <= s < min(G[i][-1]['b'] + .12, G[i + 1][0]['a'] - .03 if i + 1 < len(G) else 1e9)), None); S_ = skia.Surface(1080, 1920); c = S_.getCanvas()
    if g is None: return None
    L = [(m['m'].upper() if LG_CRI(m) else m['m'], m) for m in G[g]]; t = 84; f = skia.Font(FT, t); w = [f.measureText(a) for a, _ in L]; e = f.measureText(' '); tot = sum(w) + e * (len(L) - 1); k = min(1, 930 / tot); u = s - G[g][0]['a'] + .03; k *= 1 + .12 * np.exp(-u * 22)
    etiquette(c, G[g][0]['r']); c.translate(540, Y); c.scale(float(k), float(k)); x = -tot / 2; act = max((j for j, (_, m) in enumerate(L) if s >= m['a'] - .02), default=0)
    for p_ in (0, 1):
        x = -tot / 2
        for j, (a, m) in enumerate(L):
            b = skia.TextBlob.MakeFromString(a, f)
            if p_ == 0: c.drawTextBlob(b, x, 0, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=22, StrokeJoin=skia.Paint.kRound_Join, Color=0xFF0C0610))
            else: c.drawTextBlob(b, x, 0, skia.Paint(AntiAlias=True, Color=couleur(m['r']) if j == act else 0xFFFFFFFF))
            x += w[j] + e
    return S_.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)
def LG_CRI(m): return P.T['repliques'][m['r']]['visage'] in ('crie', 'choque')
QC = {q: c for c in P.CLIPES for q in range(P.CLIPES[c]['q'][0], P.CLIPES[c]['q'][1] + 1)}; assert len(QC) == NQ, (len(QC), NQ)
pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FP), '-i', '-', '-i', W + '/brut.wav', '-af', AF, '-ar', '48000', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', W + '/short.mp4'], stdin=subprocess.PIPE); noir = []; gele = []; av = None; PG = []
for q in range(NQ):
    im = cv2.imread(f'{W}/images/{QC[q]}/q{q:04d}.jpg'); assert im is not None, f'image {q} manquante'; pt = im[::16, ::16].astype(np.float32); pt.mean() < 6 and noir.append(q); av is not None and np.abs(pt - av).mean() < .02 and gele.append(q); av = pt; s = titre(q)
    if s is not None: z = s[1200:1600]; al = z[..., 3:] / 255; im[1200:1600] = np.clip(im[1200:1600] * (1 - al) + z[..., :3], 0, 255).astype(np.uint8)
    z = haut(q)
    if z is not None: al = z[..., 3:] / 255; im[:420] = np.clip(im[:420] * (1 - al) + z[..., :3], 0, 255).astype(np.uint8)
    pr.stdin.write(im.tobytes()); q in [int((k + .5) * NQ / 12) for k in range(12)] and PG.append(cv2.resize(im, (300, 533)))
pr.stdin.close(); assert pr.wait() == 0, 'ffmpeg'
cv2.imwrite(W + '/controle.jpg', np.vstack([np.hstack(PG[:6]), np.hstack(PG[6:12])]), [1, 88]); e = niv(V); mu = e < .006; bl = cur_ = 0
for x in mu[::480]: cur_ = cur_ + 1 if x else 0; bl = max(bl, cur_)
C = dict(duree=round(NQ / FP, 2), images=NQ, images_noires=len(noir), images_gelees=len(gele), plus_long_blanc=round(bl * .01, 2), voix_au_dessus_des_bruits_dB=round(float(RAP), 1), poids_Mo=round(os.path.getsize(W + '/short.mp4') / 2 ** 20, 1)); json.dump(C, open(W + '/controle.json', 'w')); print('CONTROLE', C)
