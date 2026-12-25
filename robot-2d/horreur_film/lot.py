# lot.py <travail> <partie i> <sur n> : calcule la partie i des images (decors utiles puis dessin). lot.py <travail> planche : une image par plan.
import os, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(sys.argv[1]); os.environ.update(EP=W, PYTHONUTF8='1', SANS_TEXTE='1'); MO, ST = ICI + '/moteur', ICI + '/studio'; sys.path[:0] = [MO, ST]
import plano, turbo, camera as CM
PLANCHE = sys.argv[2] == 'planche'; TOUT = [(c, q) for c in plano.CLIPES for q in range(plano.CLIPES[c]['q'][0], plano.CLIPES[c]['q'][1] + 1)]
if PLANCHE:
    J = []
    for c in plano.CLIPES: a, b = plano.CLIPES[c]['q']; J += [(c, int(a + (b - a) * k)) for k in ((.22, .75) if len(plano.CLIPES) <= 9 else (.6,))]
    if os.environ.get('CHOIX'): J = [x for x in TOUT if x[1] in {int(v) for v in os.environ['CHOIX'].split(',')}]             # images precises, pour verifier un geste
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
if not PLANCHE:
    i, n = int(sys.argv[2]), int(sys.argv[3]); J = partage(n)[0][i]
    if not J: print('rien a calculer'); os.makedirs(W + '/images', exist_ok=True); open(W + '/images/vide%d.txt' % i, 'w').write('-'); sys.exit()
ESC = .5 if PLANCHE else 1.; TAILLE = '35' if PLANCHE else '60'; bl = os.environ.get('BLENDER'); cmd = [bl, '-b', '--factory-startup', '-P', 'cena3_turbo.py', '--'] if bl else [os.environ.get('BPY', sys.executable), 'cena3_turbo.py', '--']; par = {}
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
if PLANCHE:
    from PIL import Image, ImageDraw
    n = 6; P = Image.new('RGB', (300 * n, 534 * ((len(J) + n - 1) // n)))
    for k, (c, q) in enumerate(J): P.paste(Image.open(f'{W}/images/{c}/q{q:04d}.jpg').resize((300, 533)), (300 * (k % n), 534 * (k // n))); ImageDraw.Draw(P).text((300 * (k % n) + 8, 534 * (k // n) + 6), f'plan {c[1:]}  image {q}', fill=(255, 255, 0))
    P.save(W + '/planche.jpg', quality=88)
