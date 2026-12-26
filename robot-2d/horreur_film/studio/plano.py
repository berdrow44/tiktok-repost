# plano.py : lit l'episode (EP = dossier de travail) et en deduit les plans, la camera et les reperes de temps. Ne pas modifier par episode.
import json, math, os
EP = os.environ['EP']; D = json.load(open(EP + '/episode.json', encoding='utf-8')); T = json.load(open(EP + '/temps.json', encoding='utf-8'))
FPS = 24; NQ = T['NQ']; BOCA = T['bouche'] + [0.] * 40; LANGUE = D['langue']
SOL = (-.45, .55, -.70)
TON = dict(
    nuit=dict(csombra='#2A1030', esc='#5A2A58', luz='#FFB070', ar=('#4A3068', 25, 330, .80), florada=.36, vinheta=.42, sombra='nao', amb=(.94, .84, .92)),
    feu=dict(csombra='#2A1030', esc='#5A2A58', luz='#FFB070', ar=('#8A3048', 25, 330, .80), florada=.40, vinheta=.45, sombra='nao', amb=(.94, .80, .86)),
    dedans=dict(csombra='#2A1440', esc='#4A2A78', luz='#FFC9A0', ar=None, florada=.34, vinheta=.42, sombra='nao', amb=(.95, .86, .94)),
    scp=dict(csombra='#1C1A24', esc='#4A4A56', luz='#FFF0D6', ar=None, florada=.34, vinheta=.50, sombra='nao', amb=(.98, .96, .95)),
    jour=dict(csombra='#3A1C48', esc='#6A3C78', luz='#FFD9A0', ar=('#E88A6A', 30, 420, .55), florada=.30, vinheta=.32, sombra='sol', amb=(1.03, .97, .97)))
DEDANS = ('studio', 'couloir', 'chambre', 'salon', 'classe', 'metro', 'hopital', 'scp', 'scp_cellule', 'scp_labo')
def ton(p):
    d = p['decor']; return TON['feu' if d == 'rue_feu' else 'jour' if d.endswith('_jour') else 'scp' if d.startswith('scp') else 'dedans' if d in DEDANS else p.get('ton', 'nuit')]
PLACES = dict(gauche=(-.62, 4.), centre=(0., 4.), droite=(.62, 4.), tout_pres=(0., 2.5), pres_gauche=(-.45, 2.9), pres_droite=(.45, 2.9), fond=(0., 6.6), fond_gauche=(-1.1, 6.4), fond_droite=(1.1, 6.4), loin=(0., 10.), loin_gauche=(-1.6, 10.), loin_droite=(1.6, 10.))
def place(a): v = a.get('place', 'centre'); return tuple(PLACES[v]) if isinstance(v, str) else (float(v[0]), float(v[1]))
ETROIT = dict(couloir=.72, metro=.42, hopital=.70, scp=1.1)                                            # demi-largeur ou l'on peut se tenir
def borne(d, x): L = ETROIT.get(d, 99.); return max(-L, min(L, x))
for _p in D['plans']:
    for _a in _p.get('acteurs', []):
        x, y = place(_a); _a['place'] = [borne(_p['decor'], x), y]
def possede(q, i): v = D['acteurs'].get(q, {}).get('possede'); return v is not None and v is not False and D['plans'][i].get('n', i + 1) >= (1 if v is True else v)
LONG = dict(couloir=(-2.4, 10.), scp=(-2.4, 9.), metro=(-2., 7.), hopital=(-2., 7.), rue=(-2., 14.), rue_feu=(-2., 10.), rue_jour=(-2., 14.), foret=(-2., 12.))      # jusqu'ou l'on peut courir
def course(p, a, b):
    """en premiere personne : une cle par image, les pas secouent la tete. cours = on file tout droit ; retourne = on regarde derriere en courant"""
    lo, hi = LONG.get(p['decor'], (-1.5, 2.6)); n = b - a; m = p['mouvement']; K = []; y0 = p.get('depuis', lo if m == 'cours' else hi - 1.); v = p.get('vitesse', 5.2 if m == 'cours' else 3.0) / 24
    for q in range(a - 2, b + 3):
        t = q - a; u = max(0, min(n, t)); ph = math.pi * q / 6.; y = min(hi, y0 + v * u) if m == 'cours' else max(lo, y0 - v * u); x = .06 * math.sin(ph); z = 1.60 + .075 * abs(math.sin(ph)); lac = 0.
        if p.get('tourne'): e = max(0., (t - (n - 5)) / 5.); lac += 62 * e * e                  # la tete part vers l'arriere a la fin du plan
        if p.get('arrive', m == 'retourne'): e = max(0., 1 - t / 7.); lac -= 62 * e * e * e              # et finit son demi-tour au debut du suivant
        w = math.radians(lac + 2.2 * math.sin(ph + .6)); K.append((q, (x, y, z), (x + 4 * math.sin(w), y + 4 * math.cos(w), z - .22 + .05 * math.sin(2 * ph)), 1130, 'lin', 2.4 * math.sin(ph)))
    return K, [(a, 3.6 if m == 'cours' else 2.8), (b, 3.6 if m == 'cours' else 2.3)]
def camera(p, a, b, i):
    """le cadre voulu -> deux cles de camera qui glissent doucement"""
    if p.get('mouvement') in ('cours', 'retourne'): return course(p, a, b)
    c = p.get('cadre', 'moyen'); A = p.get('acteurs', []); voix = next((r['qui'] for r in p.get('repliques', []) if r.get('qui', 'narrateur') != 'narrateur'), None); sur = p.get('sur') or voix          # on cadre toujours celui qui parle
    cible = next((x for x in A if x['qui'] == sur), A[0] if A else None); X, Y = place(cible) if cible else (0., 4.); m = p.get('mouvement', 'avance'); s = (-1) ** i
    if c == 'moyen' and not sur and len(A) > 1: X = sum(place(x)[0] for x in A[:3]) / len(A[:3])
    d, zc, za, f = dict(large=(4.6, 1.70, 1.22, 1330), moyen=(3.5, 1.55, 1.32, 1800), gros=(2.4, 1.55, 1.46, 1750), dessous=(2.9, .55, 1.50, 1350), dessus=(3.6, 2.9, 1.10, 1420), yeux=(3.0, 1.62, 1.28, 1420), visage=(1.75, 1.50, 1.52, 1750))[c]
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
    if m == 'sursaut': k = cam[0]; r = (k[1][0], k[1][1] - .85, k[1][2] + .06); cam = [(a, k[1], k[2], f, 'pico', 0), (a + 3, k[1], k[2], f, 'pico', g), (a + 9, r, k[2], f, 'pico', -g * 1.6), (b, (r[0], r[1] - .12, r[2]), k[2], f, 'pico', g * .5)] if b - a > 12 else cam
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
    CLIPES['C%d' % (i + 1)] = dict(q=(a, b - 1), mac=1. if p.get('mouvement') in ('cours', 'retourne') else 2.2 if p.get('mouvement') == 'sursaut' else 6., chao=None, ab=4. if p['decor'] in DEDANS else 5., fo=fo, cam=cam, treme=tr, tons=ton(p), monde=p['decor'])
TONS = TON['nuit']; EMENDAS = [('A', 'Z', 99999, (1, 0), 'tronco')]
ARRS = {}                                                                                      # qui -> [(debut, fin, image ou la machoire lache)] ; elle reste arrachee jusqu'a la fin
for i, p in enumerate(D['plans']):
    for x in p.get('acteurs', []):
        if x.get('action') != 'arrache': continue
        g = p.get('n', i + 1); L_ = ARRS.setdefault(x['qui'], []); a, b = T['plans'][i]
        if not L_ or L_[-1]['g'] != g: L_.append(dict(g=g, a=a, b=b, t=None, sec=quand(dict(a=.6), i)))
        L_[-1]['b'] = b
        if 'a' in x: L_[-1]['t'] = quand(x, i)
for q_, L_ in ARRS.items(): ARRS[q_] = [(z['a'], 10 ** 6, z['t'] or z['sec']) for z in L_]
def arr(nom, q):
    """l'image ou la machoire de ce personnage lache, vue de l'image q (99999 : elle est en place)"""
    return next((t for a, b, t in reversed(ARRS.get(nom, [])) if a <= q < b), 99999)
TOMBES = sorted((t, q_) for q_, L_ in ARRS.items() for _, _, t in L_); ARR = TOMBES[0][0] if TOMBES else 99999
def tire(q, ARR):
    """de combien la machoire est tiree (0 a 1) : trois coups, de plus en plus forts, puis elle lache"""
    t = q - ARR
    if t < -34 or t >= 0: return 0.
    for a, b, h, r in ((-34, -25, .22, .10), (-25, -13, .50, .28), (-13, 0, 1., 1.)):
        if t < b: e = (t - a) / (b - a); bas = dict([(-34, 0.), (-25, .10), (-13, .28)])[a]; return bas + (h - bas) * min(1., e / .55) ** .6 if r == 1. or e < .55 else h + (r - h) * (e - .55) / .45
    return 0.      # la machoire
