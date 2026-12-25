# lot.py <episode> <travail> <partie> <sur n> <apercu|video> : calcule une partie des images. lot.py <episode> <travail> planche : assemble l'apercu.
import os, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); EP, W = sys.argv[1], os.path.abspath(sys.argv[2]); ST = f'{ICI}/episodes/{EP}'; MO = os.path.join(os.path.dirname(ICI), 'horreur_film', 'moteur'); os.environ.update(EP=W, COMMUN=ICI + '/commun', PYTHONUTF8='1', SANS_TEXTE='1'); sys.path[:0] = [MO, ST]
import plano; AP = sys.argv[-1] != 'video'; TOUT = [(c, q) for c in plano.CLIPES for q in range(plano.CLIPES[c]['q'][0], plano.CLIPES[c]['q'][1] + 1)]; A2 = [(c, int(a + (b - a) * k)) for c in plano.CLIPES for a, b in [plano.CLIPES[c]['q']] for k in (.25, .8)]
if sys.argv[3] == 'planche':
    from PIL import Image, ImageDraw
    os.makedirs(W + '/planches', exist_ok=True); n = 6
    for p in range(0, len(A2), 18):
        J = A2[p:p + 18]; P = Image.new('RGB', (320 * n, 569 * 3))
        for k, (c, q) in enumerate(J):
            f = f'{W}/images/{c}/q{q:04d}.jpg'; x, y = 320 * (k % n), 569 * (k // n); os.path.exists(f) and P.paste(Image.open(f).resize((320, 569)), (x, y)); ImageDraw.Draw(P).text((x + 8, y + 6), f'{c[1:]}  image {q}' + ('' if os.path.exists(f) else '  MANQUE'), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0), font_size=22)
        P.save(f'{W}/planches/planche{p // 18}.jpg', quality=88)
    sys.exit()
import turbo, camera as CM
def partage(n):
    """coupe le film en n morceaux de meme POIDS : un nouveau decor coute 15 fois plus cher qu'une image (les courses en demandent un par image)"""
    P_ = []; c0 = None
    for c, q in TOUT:
        if c != c0: K = turbo.cles(plano, CM, c); vu = set(); c0 = c
        v = set()
        for x in (q - .2, q, q + .2): j = next((j for j, k in enumerate(K) if k >= x), len(K) - 1); v |= {K[j], K[max(0, j - 1)]}
        P_.append(1 + 15 * len(v - vu)); vu |= v
    s = 0; tot = sum(P_); R = [[] for _ in range(n)]
    for x, w in zip(TOUT, P_): R[min(n - 1, int((s + w / 2) * n / tot))].append(x); s += w
    return R, P_
i, n = int(sys.argv[3]), int(sys.argv[4]); cs = list(plano.CLIPES); J = [x for x in A2 if cs.index(x[0]) * n // len(cs) == i] if AP else partage(n)[0][i]
if not J: print('rien a calculer'); os.makedirs(W + '/images', exist_ok=True); open(W + '/images/vide%d.txt' % i, 'w').write('-'); sys.exit()
ESC = .5 if AP else 1.; TAILLE = '35' if AP else '60'; bl = os.environ.get('BLENDER'); cmd = [bl, '-b', '--factory-startup', '-P', 'cena3_turbo.py', '--'] if bl else [os.environ.get('BPY', sys.executable), 'cena3_turbo.py', '--']; par = {}
for c, q in J: par.setdefault(c, []).append(q)
monde = {}; t0 = time.time()
for c in par: monde.setdefault(plano.CLIPES[c]['monde'], []).append(c)
for m, cl in monde.items():
    vu = set()
    for c in cl:
        K = turbo.cles(plano, CM, c)
        for x in [q + d for q in par[c] for d in (-.2, 0, .2)]: j = next((j for j, k in enumerate(K) if k >= x), len(K) - 1); vu |= {K[j], K[max(0, j - 1)]}
    r = subprocess.run(cmd + [ST, '+'.join(cl), W + '/decor', TAILLE, '8'], cwd=MO, env=dict(os.environ, VUES=','.join(map(str, sorted(vu)))), capture_output=True, text=True, encoding='utf-8', errors='replace'); manque = [f'{c}/{q}' for c in cl for q in vu if q in turbo.cles(plano, CM, c) and not os.path.exists(f'{W}/decor/{c}/z{q:04d}.png')]; print(f'decor {m} : {len(vu)} vues, {time.time() - t0:.0f} s', flush=True)
    if manque: print((r.stdout + r.stderr)[-3500:]); sys.exit(f'decor {m} : vues manquantes {manque[:4]}')
r = subprocess.run([sys.executable, '-W', 'ignore', 'turbo.py', 'rend', ST, '+'.join(par), ','.join(str(q) for _, q in J), str(ESC), W + '/decor', W + '/images', os.environ.get('OUVRIERS', '3')], cwd=MO); print(f'TOTAL {time.time() - t0:.0f} s, {len(J)} images', flush=True)
abs_ = [x for x in J if not os.path.exists(f'{W}/images/{x[0]}/q{x[1]:04d}.jpg')]
if r.returncode or abs_: sys.exit(f'{len(abs_)} images manquantes')
