# plano.py : lit l'episode (EP = dossier de travail) et en deduit les plans, la camera et les reperes de temps. Ne pas modifier par episode.
import json, os
EP = os.environ['EP']; D = json.load(open(EP + '/episode.json', encoding='utf-8')); T = json.load(open(EP + '/temps.json', encoding='utf-8'))
FPS = 24; NQ = T['NQ']; BOCA = T['bouche'] + [0.] * 40; LANGUE = D['langue']
SOL = (-.45, .55, -.70)
TON = dict(
    nuit=dict(csombra='#2A1030', esc='#5A2A58', luz='#FFB070', ar=('#4A3068', 25, 330, .80), florada=.36, vinheta=.42, sombra='nao', amb=(.94, .84, .92)),
    feu=dict(csombra='#2A1030', esc='#5A2A58', luz='#FFB070', ar=('#8A3048', 25, 330, .80), florada=.40, vinheta=.45, sombra='nao', amb=(.94, .80, .86)),
    dedans=dict(csombra='#2A1440', esc='#4A2A78', luz='#FFC9A0', ar=None, florada=.34, vinheta=.42, sombra='nao', amb=(.95, .86, .94)),
    jour=dict(csombra='#3A1C48', esc='#6A3C78', luz='#FFD9A0', ar=('#E88A6A', 30, 420, .55), florada=.30, vinheta=.32, sombra='sol', amb=(1.03, .97, .97)))
DEDANS = ('studio', 'couloir', 'chambre', 'salon', 'classe', 'metro', 'hopital')
def ton(p):
    d = p['decor']; return TON['feu' if d == 'rue_feu' else 'jour' if d.endswith('_jour') else 'dedans' if d in DEDANS else p.get('ton', 'nuit')]
PLACES = dict(gauche=(-.62, 4.), centre=(0., 4.), droite=(.62, 4.), tout_pres=(0., 2.5), pres_gauche=(-.45, 2.9), pres_droite=(.45, 2.9), fond=(0., 6.6), fond_gauche=(-1.1, 6.4), fond_droite=(1.1, 6.4), loin=(0., 10.), loin_gauche=(-1.6, 10.), loin_droite=(1.6, 10.))
def place(a): v = a.get('place', 'centre'); return tuple(PLACES[v]) if isinstance(v, str) else (float(v[0]), float(v[1]))
ETROIT = dict(couloir=.72, metro=.42, hopital=.70)                                            # demi-largeur ou l'on peut se tenir
def borne(d, x): L = ETROIT.get(d, 99.); return max(-L, min(L, x))
for _p in D['plans']:
    for _a in _p.get('acteurs', []):
        x, y = place(_a); _a['place'] = [borne(_p['decor'], x), y]
def possede(q, i): v = D['acteurs'].get(q, {}).get('possede'); return v is not None and v is not False and i + 1 >= (1 if v is True else v)
def camera(p, a, b, i):
    """le cadre voulu -> deux cles de camera qui glissent doucement"""
    c = p.get('cadre', 'moyen'); A = p.get('acteurs', []); voix = next((r['qui'] for r in p.get('repliques', []) if r.get('qui', 'narrateur') != 'narrateur'), None); sur = p.get('sur') or voix          # on cadre toujours celui qui parle
    cible = next((x for x in A if x['qui'] == sur), A[0] if A else None); X, Y = place(cible) if cible else (0., 4.); m = p.get('mouvement', 'avance'); s = (-1) ** i
    if c == 'moyen' and not sur and len(A) > 1: X = sum(place(x)[0] for x in A[:3]) / len(A[:3])
    d, zc, za, f = dict(large=(4.6, 1.70, 1.22, 1330), moyen=(3.5, 1.55, 1.32, 1800), gros=(2.4, 1.55, 1.46, 1750), dessous=(2.9, .55, 1.50, 1350), dessus=(3.6, 2.9, 1.10, 1420), yeux=(3.0, 1.62, 1.28, 1420))[c]
    dedans = p['decor'] in DEDANS; dx = .30 * s if c not in ('gros', 'yeux') else .14 * s; y0 = Y - d
    if dedans: zc = min(zc, 2.55); dx = max(-.5, min(.5, dx))
    C0, C1, f1 = [X + dx, y0, zc], [X + dx * .4, y0 + .40, zc], f * 1.07
    if m == 'recule': C0, C1 = C1, C0; f, f1 = f1, f
    elif m == 'fonce': C1 = [X, Y - max(1.45, d * .42), 1.56]
    elif m == 'gauche': C0, C1, f1 = [X + .55, y0, zc], [X - .45, y0 + .1, zc], f
    elif m == 'droite': C0, C1, f1 = [X - .55, y0, zc], [X + .45, y0 + .1, zc], f
    elif m == 'fixe': C1, f1 = [C0[0], C0[1] + .08, C0[2]], f * 1.01
    elif m == 'survol': C0, C1, f1 = [X + 1.5, y0 - 3.5, 5.6], [X, y0, zc], f
    if p['decor'] in ETROIT:
        for C in (C0, C1): C[0] = borne(p['decor'], C[0] * .75)
    g = p.get('penche', 2.2 if p.get('peur') else 1.) * s; cam = [(a, tuple(C0), (X, Y, za if m != 'survol' else za + .3), f, 'pico', -g * .4), (b, tuple(C1), (X, Y, za), f1, 'pico', g)]
    if p.get('camera'): n = len(p['camera']); cam = [(a + (b - a) * (k['a'] if 'a' in k else j / max(1, n - 1)), tuple(k['de']), tuple(k['vers']), k.get('zoom', 1200), 'pico', k.get('penche', 0)) for j, k in enumerate(p['camera'])]
    n = lambda C: max(1.2, Y - C[1])
    if p.get('camera'): h = lambda k: max(1.2, sum((u - v) ** 2 for u, v in zip(k[1], k[2])) ** .5); return cam, [(a, h(cam[0])), (b, h(cam[-1]))]
    return cam, [(a, n(cam[0][1]) + .15), (b, n(cam[-1][1]))]
def quand(e, i): a, b = T['plans'][i]; v = e.get('a', 0.); return int(round(a + v * (b - a))) if v <= 1 else int(a + v)
CLIPES = {}
for i, p in enumerate(D['plans']):
    a, b = T['plans'][i]; cam, fo = camera(p, a, b - 1, i); tr = []
    for e in p.get('effets', []):
        if e['quoi'] in ('secousse', 'explosion', 'cri', 'tache'): tr.append((quand(e, i), dict(secousse=.05, explosion=.10, cri=.035, tache=.06)[e['quoi']] * e.get('force', 1.), 8))
    CLIPES['C%d' % (i + 1)] = dict(q=(a, b - 1), mac=6., chao=None, ab=4. if p['decor'] in DEDANS else 5., fo=fo, cam=cam, treme=tr, tons=ton(p), monde=p['decor'])
TONS = TON['nuit']; EMENDAS = [('A', 'Z', 99999, (1, 0), 'tronco')]
ARR = min([quand(dict(a=x.get('a', .4)), i) for i, p in enumerate(D['plans']) for x in p.get('acteurs', []) if x.get('action') == 'arrache'] or [99999])      # la machoire
