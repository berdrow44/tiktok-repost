# cena2d.py : joue l'episode. Chaque plan = des acteurs (place, action, visage) + des effets. Ne pas modifier par episode (utiliser episodes/<nom>.py).
import acteurs as M, plano, importlib.util, os
from acteurs import *
from plano import D as EPI, T as TPS, NQ, place, quand
PL = EPI['plans']; HABITS = dict(pull=lambda c: M.pull(*c), costume=lambda c: (lambda *a: B.terno(*a, cor=c)), robe=lambda c: (lambda *a: B.vestido(*a, cor=c)), blouse=lambda c: elenco.avental)
def nuances(h):
    v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; f = lambda k: '#%02X%02X%02X' % tuple(int(max(0, min(255, x * k if k <= 1 else x + (255 - x) * (k - 1)))) for x in v); return (f(1.32), h, f(.76), f(.44))
def fonce(h, k=.62): return nuances(h)[2] if k > .5 else nuances(h)[3]
def distribue():
    for n, a in EPI['acteurs'].items():
        femme = a.get('coiffure') in ('chignon', 'longs'); base = EL['moderna'] if femme else EL['marrom']; ch = a.get('cheveux', '#33262C'); h = a.get('habit', 'robe' if femme else 'pull')
        k = D(base, cab=ch, cab2=fonce(ch), roupa=HABITS[h](nuances(a.get('couleur', '#F47A28'))), topo=-.25 if femme else -.27, chapeu=dict(casquette='capazul', chapeau='panama', quepe='quepe').get(a.get('chapeau')), bigode=None, arrache=int(any(x.get('qui') == n and x.get('action') == 'arrache' for p in PL for x in p.get('acteurs', []))), longs=int(a.get('coiffure') == 'longs'), taille=a.get('taille', 1.))
        if not femme: g = a.get('carrure', 1.); k.w = (.25 * g, .33 * g); k.h = .93
        if a.get('monstre'): k.monstre = 1; k.w = (.22, .30); k.h = 1.25; k.roupa = HABITS['pull'](('#3A2A50', '#1E1430', '#120A20', '#07040C')); k.cab = k.cab2 = '#0C0814'
        if a.get('statue'): k.statue = 1; k.w = (.29, .30); k.h = 1.12; k.roupa = HABITS['pull'](nuances(a.get('couleur', '#B9A98C')))
        k.nom = n; EL['x_' + n] = k
distribue()
_c1 = B.cabeca
def cabeca(c, ch, p):
    if ch.longs:
        c.save(); c.rotate(p.ang or 0); h = cur([(-.50, -.18), (-.40, -.46), (0, -.56), (.40, -.46), (.50, -.18), (.57, .20), (.60, .44), (.44, .50), (.30, .40), (0, .34), (-.30, .40), (-.44, .50), (-.60, .44), (-.57, .20)], True); n = nuances(ch.cab); c.drawPath(h, F(ch.cab, 1, gl((-.5, -.4), (.5, .5), [n[1], n[1], n[3]]))); c.drawPath(h, S(E)); [c.drawPath(cur([(s * .53, .16), (s * .545, .30), (s * .50, .43)]), S(.016, n[3])) for s in (-1, 1)]; c.restore()
    if ch.statue:                                                   # SCP-173 : grosse tete de beton fissuree, visage peint, pas de bouche
        c.save(); c.rotate(p.ang or 0); h = cur([(-.40, -.40), (0, -.60), (.40, -.40), (.50, 0), (.38, .36), (0, .46), (-.38, .36), (-.50, 0)], True); c.drawPath(h, F('#C9B898', 1, gl((-.4, -.5), (.4, .45), ['#E6D8BC', '#C2B08E', '#84745A']))); c.drawPath(h, S(E))
        for L in ([(-.10, -.58), (-.04, -.44), (-.12, -.34), (-.05, -.26)], [(.47, .06), (.36, .12), (.33, .22)], [(-.46, .12), (-.37, .20), (-.38, .30)]): c.drawPath(pol(L, False), S(.018, '#5A4A3A'))
        if not p.costas:
            v = p.vira or 0
            for s in (-1, 1): c.drawPath(el(s * .19 + v, -.06, .165, .195), F('#3E8A5A')); c.drawPath(el(s * .19 + v, -.06, .125, .150), F('#120C14')); c.drawPath(el(s * .19 + v, -.06, .036, .042), F('#FFFFFF'))
            c.drawPath(cur([(-.20 + v, .24), (-.08 + v, .19), (0 + v, .26), (.09 + v, .19), (.21 + v, .25), (.10 + v, .35), (-.09 + v, .35)], True), F('#7A4AA0')); [c.drawLine(s * .19 + v, .15, s * .21 + v, .27, S(.034, '#3E8A5A')) for s in (-1, 1)]
        c.restore(); return
    if not ch.monstre: return _c1(c, ch, p)
    _c1(c, ch, p)
    if p.costas: return
    c.save(); c.rotate(p.ang or 0); v = p.vira or 0                 # yeux vides qui brillent dans le noir
    for s in (-1, 1): c.drawPath(el(s * .17 + v, -.06, .115, .135), F('#0A0410')); c.drawPath(el(s * .17 + v, -.06, .034, .040), F('#FFFFFF')); c.drawPath(el(s * .17 + v, -.06, .070, .080), S(.016, '#A63CF0', .8))
    c.restore()
B.cabeca = cabeca
VIS = dict(neutre='neutro', calme='calmo', content='feliz', sourire='sorri', fier='orgulho', malin='esperto', colere='furia', crie='grita', choque='susto', peur='medo', triste='triste', fatigue='cansado', doute='duvida', concentre='foco', emerveille='uau', perdu='confuso', fige=M.FIGE)
def joue(i, a, k):
    """une action -> (trajet, gestes, visages, options)"""
    q0, q1 = TPS['plans'][i]; n = q1 - q0; ac = a.get('action', 'parle'); pos = plano.possede(a['qui'], i) and not a.get('normal') and 'devient' not in a and ac != 'arrache'; parle = any(l['plan'] == i and l['qui'] == a['qui'] for l in TPS['repliques'])
    if ac == 'parle' and not parle: ac = 'attend'                       # celui qui se tait ne fait pas semblant de parler
    x, y = place(a); R = random.Random(i * 31 + k * 7); s = -1 if x > .05 else 1 if x < -.05 else (-1) ** k; t = q0 + int(n * a.get('a', .4)) if a.get('a', .4) <= 1 else q0 + int(a['a']); rep = dict(E=(-.44, .88), D=(.44, .88)); base = s * 14 if len(PL[i].get('acteurs', [])) > 1 else s * 5; visage = VIS[a.get('visage', 'fige' if ac in ('fige', 'fonce', 'dos_puis_fige') else 'neutre')]
    K = {q0 - 30: dict(rep, r=base, cab=0, inc=0, fr=0)}; W = [(q0 - 30, (x, y, 0)), (q1 + 30, (x, y, 0))]; C_ = [(0, visage)]; op = {}
    if ac in ('parle', 'montre', 'peur', 'arrache'):
        q = q0 + R.randint(0, 5); j = 0
        while q < q1: K[q] = dict(cab=R.uniform(4, 9) * (-1) ** j, inc=R.uniform(-3, 3), E=(-R.uniform(.44, .62), R.uniform(.05, .85)), D=(R.uniform(.44, .62), R.uniform(-.05, .85)), ramp=5); q += R.randint(11, 17); j += 1
    if ac == 'montre': K[t] = dict(D=(.72, -.05) if s > 0 else (.44, .85), E=(-.72, -.05) if s < 0 else (-.44, .85), cab=s * 9, fr=5, ramp=4); [K.pop(q) for q in [q for q in K if t < q < t + 26]]
    if ac == 'peur':
        for q in range(q0, q1, 9): K[q] = dict(E=(.36, .40, .16), D=(.36, .40, .16), cab=R.uniform(-9, 9), inc=R.uniform(-4, 4), fr=6, ramp=4)
        op['treme'] = 1.1; C_ = [(0, VIS[a.get('visage', 'peur')])]
    if ac in ('fige', 'attend'):
        for j, q in enumerate(range(q0 + 4, q1, 24)): K[q] = dict(cab=(-1) ** (j + k) * (12 if ac == 'fige' else 4), ramp=9)
        K[q0 - 30]['r'] = 0 if ac == 'fige' else base
    if ac in ('dos', 'dos_puis_fige'):
        K[q0 - 30]['r'] = 180 + R.uniform(-15, 15)
        if ac == 'dos_puis_fige': K[t] = dict(r=0, cab=(-1) ** k * 13, ramp=6); K[t + 20] = dict(cab=(-1) ** k * -9, fr=5, ramp=9); C_ = [(0, 'neutro'), (t, visage)]
    if ac in ('fonce', 'fuit'):
        d = 1 if ac == 'fonce' else -1; y2 = plano.CLIPES['C%d' % (i + 1)]['cam'][-1][1][1] + 1.15 if d > 0 else y + 9; W = [(q0 - 30, (x, y, 0)), (t, (x, y, 0)), (q1 + 2, (x * (.35 if d > 0 else 1.6), y2, 0))]; K[q0 - 30]['r'] = 0
        if d < 0: K[t] = dict(r=180, ramp=4)
        for j, q in enumerate(range(t + 1, q1, 5)): K[q] = dict(E=(.42, .62, -.05 + .30 * (j % 2)), D=(.42, .62, .25 - .30 * (j % 2)), inc=0, fr=9, cab=(-1) ** j * 8, ramp=3)
        op['anda'] = True
    if ac == 'marche': x2, y2 = place(dict(place=a.get('vers', 'centre'))); W = [(q0 - 30, (x, y, 0)), (q0, (x, y, 0)), (q1, (x2, y2, 0))]; op['anda'] = True; K[q0 - 30]['r'] = 90 if x2 > x + .2 else -90 if x2 < x - .2 else 0 if y2 < y else 180
    if ac == 'surgit': W = [(q0 - 30, (x, y, -2.2)), (t, (x, y, -2.2)), (t + 5, (x, y, 0)), (q1 + 9, (x, y, 0))]; K[t + 2] = dict(E=(-.70, -.55), D=(.70, -.55), cab=(-1) ** k * 14, r=0, ramp=3)
    if ac == 'tombe': W = [(q0 - 30, (x, y, 0)), (t, (x, y, 0)), (t + 14, (x + .2, y, -2.0)), (q1 + 30, (x + .2, y, -2.0))]; K[t] = dict(cab=20, inc=14, E=(-.6, -.2), D=(.6, -.1), ramp=5)
    if ac == 'arrache':
        t = plano.arr(a['qui'], q0 + 1); K = {q: v for q, v in K.items() if q < t - 44}; K[t - 44] = dict(E=(.30, .60, .18), D=(.30, .60, .18), cab=0, inc=0, r=0, ramp=8)
        for u, y_, cb in ((-34, .14, 6), (-27, .17, -3), (-24, .08, -7), (-16, .13, 4), (-12, .07, -10)): K[t + u] = dict(E=(.30, .60, y_), D=(.30, .60, y_), cab=cb, fr=-3 if u in (-24, -12) else 3, ramp=4)
        K[t] = dict(D=(.86, -.42), E=(-.80, .05), cab=-10, inc=-6, fr=-6, ramp=2); K[t + 12] = dict(cab=9, inc=5, D=(.80, -.30), ramp=9); C_ = [(0, visage), (t - 46, M.FIGE), (t, dict(o='anel', b='o', s=(-.06, -20), pu=.016))]; op.update(frente=lambda c, s, q, t=t: morceau(c, s, q, t), extra=dict(zE=2, zD=2))
    if ac == 'poursuit':                                                    # il court derriere moi et gagne du terrain
        cy = lambda q: float(np.interp(q, [k_[0] for k_ in plano.CLIPES['C%d' % (i + 1)]['cam']], [k_[1][1] for k_ in plano.CLIPES['C%d' % (i + 1)]['cam']])); d0, d1 = a.get('ecart', (4.2, 1.35)); W = [(q, (.16 * math.sin(q * .26), cy(q) + d0 + (d1 - d0) * max(0., min(1., (q - q0) / n)), 0)) for q in range(q0 - 6, q1 + 7, 2)]; K = {q0 - 30: dict(rep, r=0, cab=0, inc=0, fr=9)}; op['anda'] = True
        for j, q in enumerate(range(q0 - 4, q1 + 4, 5)): K[q] = dict(E=(.40, .62, -.15 + .40 * (j % 2)), D=(.40, .62, .25 - .40 * (j % 2)), inc=(-1) ** j * 4, fr=10, cab=(-1) ** j * 11, ramp=3)
    for g in a.get('gestes', []): q = q0 + int(g['a'] * n); K[q] = {k_: (tuple(v) if isinstance(v, list) else v) for k_, v in g.items() if k_ != 'a'}
    for v, qa, qb in [(l['visage'], *l['q']) for l in TPS['repliques'] if l['plan'] == i and l['qui'] == a['qui']]:        # il parle : la bouche suit la voix
        cri = v in ('crie', 'choque', 'peur', 'colere'); C_ = [c for c in C_ if not qa - 1 <= c[0] <= qb] + [(qa - 1, 'grita' if cri else dict(c='fala', o='meio' if v == 'triste' else 'feliz' if v in ('content', 'sourire') else 'lido')), (qb + 1, VIS.get(v, 'neutro') if cri else C_[-1][1])]; K[qa] = dict(K.get(qa, {}), D=(.60, .0), E=(-.56, .2), cab=s * 8, ramp=4)
    if 'devient' in a: t = quand(dict(a=a['devient']), i); C_ = [(0, visage), (t, M.FIGE)]; K = {q: v for q, v in K.items() if q < t - 4}; K[t - 4] = dict(cab=-14, inc=-5, E=(-.60, .70), D=(.60, .70), r=0, ramp=4); K[t + 2] = dict(cab=15, inc=3, E=(-.44, .92), D=(.44, .92), ramp=3); K[t + 14] = dict(cab=-10, ramp=9)       # on le voit basculer
    if pos: C_ = [(0, M.FIGE)] + [c for l in TPS['repliques'] if l['plan'] == i and l['qui'] == a['qui'] for c in ((l['q'][0] - 1, dict(M.FIGE, parle=1)), (l['q'][1] + 1, M.FIGE))]      # possede : le sourire ne part jamais, meme quand il parle
    if ac != 'arrache' and plano.arr(a['qui'], q0) <= q0: C_ = [(0, dict(o='anel', b='o', s=(-.06, -20), pu=.016))]                          # sa machoire est deja arrachee : elle le reste
    return W, K, sorted(C_, key=lambda c: c[0]), op
@uma
def _plan(i):
    L = []; q0, q1 = TPS['plans'][i]; P = PL[i]
    for k, a in enumerate(P.get('acteurs', [])):
        W, K, C_, op = joue(i, a, k); n = 'x_' + a['qui']; op.setdefault('anda', False); L.append(Ator(n, W, K, C_, q0 - 2, q1 + 2, U=.60 * EL[n].taille, sem=i * 5 + k * 3 + 1, fala=(0, NQ), sombra=.45, pisca=False, **op))
    f = P.get('foule')
    if f:
        R = random.Random(i + 3); G = [n for n in EPI['acteurs'] if not EPI['acteurs'][n].get('monstre') and not EL['x_' + n].arrache and n not in [a['qui'] for a in P.get('acteurs', [])]] or list(EPI['acteurs']); z = [(x, y) for y in (6.2, 7.6, 9.2, 11., 13.5, 16.) for x in (-2.0, -1.1, -.2, .75, 1.7)]; pro = f.get('distance', 0)
        for k, (x, y) in enumerate(z[:min(30, f.get('nombre', 12))]): e = dict(qui=G[k % len(G)], place=[plano.borne(P['decor'], x + R.uniform(-.25, .25)), y + pro + R.uniform(-.4, .4)], action=f.get('action', 'fige'), a=min(.98, f.get('a', .4) + R.uniform(0, .10)), visage=f.get('visage', 'fige' if f.get('action', 'fige') in ('fige', 'fonce', 'dos_puis_fige') else 'neutre')); W, K, C_, op = joue(i, e, k); op.setdefault('anda', False); L.append(Ator('x_' + e['qui'], W, K, C_, q0 - 2, q1 + 2, U=.60 * EL['x_' + e['qui']].taille * R.uniform(.94, 1.05), sem=k * 5 + 2, fala=(0, 0), sombra=.35, pisca=False, apaga=.12, **op))
    return L
# ---------------------------------------------------------------- mes mains (premiere personne)
def bras(Q, q, m):
    """mes bras quand je cours : un devant, l'autre derriere"""
    u = 1560.; ph = math.pi * q / 6.
    def fn(c):
        c.save(); c.scale(u, u)
        for s in ((-1, 1) if m == 'cours' else (1,)):
            e = math.sin(ph) * s; x = 540 + s * (300 - 110 * e); y = 1640 - 330 * e + 40 * math.cos(ph * 2)
            if m == 'retourne': x, y = 850 + 40 * e, 1560 - 120 * e               # la main tendue vers elle, pour la tenir loin
            ax, ay = 540 + s * 520, 2250.; B.membro(c, (ax / u, ay / u), (x / u, y / u), w=.066, mao=.064, joelho=(((x + ax) / 2 + s * 70) / u, ((y + ay) / 2 + 40) / u), ab=.35 if m == 'cours' else 1., manga=EPI.get('ma_manche', '#1E9C8C'))
        c.restore()
    B.LUZ[0] = (-.3, -.9); Q.pinta(fn)
def mains(Q, q, peur, i):
    if PL[i].get('mouvement') in ('cours', 'retourne'): return bras(Q, q, PL[i]['mouvement'])
    u = 1560.; tr = 9 if peur else 2.5; b = 40 * math.sin(q * .10)
    def fn(c):
        c.save(); c.scale(u, u)
        for s in (-1, 1): x = 540 + s * (340 - (60 if peur else 0)) + tr * math.sin(q * 2.3 + s); y = 1640 + b * s - (120 if peur else 0) + tr * math.sin(q * 3.1 + s * 2); ax, ay = 540 + s * 500, 2230.; B.membro(c, (ax / u, ay / u), (x / u, y / u), w=.062, mao=.060, joelho=(((x + ax) / 2 + s * 40) / u, ((y + ay) / 2 + 30) / u), ab=1. if peur else .5, manga=EPI.get('ma_manche', '#1E9C8C'))
        c.restore()
    B.LUZ[0] = (-.3, -.9); Q.pinta(fn)
def lentille(Q, q, q0, sem):
    """le liquide violet eclabousse la vitre devant nous et coule"""
    t = q - q0; R = random.Random(sem)
    if t < 0: return
    L = [(R.uniform(40, 270) if j % 2 else R.uniform(810, 1040), R.uniform(150, 1250), R.uniform(55, 150), R.randint(0, 5), j) for j in range(8)]
    def fn(c):
        for x, y, r, d, j in L:
            if t < d: continue
            k = salta(t - d, .75, .5, .7); g = random.Random(j + sem)
            for m in range(3): ux = x + r * g.uniform(-.5, .5); l = r * g.uniform(.6, 2.2) * (1 - math.exp(-(t - d) * .03)); w = r * g.uniform(.12, .2); c.drawLine(ux, y, ux, y + l, S(w + 12, NUIT)); c.drawLine(ux, y, ux, y + l, S(w, VIO)); c.drawPath(el(ux, y + l, w * .72, w * .85), F(VIO))
            tache(c, x, y, r, j + sem, k)
    Q.pinta(fn)
def boum(Q, q, q0, P):
    t = q - q0
    if not 0 <= t < 30: return
    k = 1 - math.exp(-t * .33); a = max(0, 1 - t / 30)
    def ex(c):
        for cor, e in (('#3A0C1C', 1.08), ('#FF5A1E', 1.), ('#FFB02A', .72), ('#FFF6C8', .42 * a)): c.drawPath(cur([(math.cos(u) * (1 + .28 * (j % 2)) * e * k * 3.6, -2. * k - math.sin(u) * (1 + .28 * (j % 2)) * e * k * 3.2) for j, u in enumerate(np.linspace(0, 6.283, 23)[:-1])], True, .8), F(cor, min(1, a * 2.2)))
    sprite(Q, q, P, 1., ex, (-6, 6, -9, 3), sombra=0, vol=False); p, z, f = proj(q, (P[0], P[1], P[2] + 2)); Q.brilho(float(p[0]), float(p[1]), 620, '#FFB060', .9 * a * a)
def pluie(Q, q):
    R = random.Random(5); L = []
    for i in range(170): v = R.uniform(95, 150); x = R.uniform(-60, 1140); y = (R.uniform(0, 2100) + q * v) % 2100 - 90; L.append((x - y * .10, y, R.uniform(50, 110), R.uniform(.25, .7)))
    Q.pinta(lambda c: [c.drawLine(x, y, x - l * .10, y + l, S(4.5, '#D8ECFF', al)) for x, y, l, al in L])
RUE_FEUX = [(-3.4, 15.5, .9, 1.5), (3.9, 21, .8, 1.9), (-1.2, 33, 1.2, 2.4), (5.6, 41, .4, 2.4), (-6, 50, .3, 3.0), (1.5, 66, .4, 3.6)]
def scene(Q, q, i):
    P = PL[i]; Z = _plan(i); ef = [(e['quoi'], quand(e, i), e) for e in P.get('effets', [])]; peur = bool(P.get('peur'))
    if P['decor'] == 'rue_feu': [feu(Q, q, x, y, z, t, k + 1) for k, (x, y, z, t) in sorted(enumerate(RUE_FEUX), key=lambda a: -a[1][1])]
    for n, a, e in ef:
        if n == 'explosion': boum(Q, q, a, tuple(e.get('ou', (-1.6, 14., 1.))))
    pinta(Q, q, Z); X = _module()
    if X and hasattr(X, 'dessine'): X.dessine(Q, q, i, Z)
    if P.get('pluie'): pluie(Q, q)
    for n, a, e in ef:
        if n == 'bulle' and a <= q:
            s = next((z for z, v in zip(Z, P['acteurs']) if v['qui'] == e['qui']), Z[0]); w = s.W[int(np.clip(q - s.q0, 0, s.n - 1))]; bulle(Q, q, a, a + int(e.get('duree', 1.) * 24), P=(w[0], w[1], 2.05), t=58, sem=a % 50)
    if P['decor'] in plano.DEDANS and P.get('alarme'): r = .5 + .5 * math.sin(q * .42); Q.a *= np.array([1. + .10 * r, 1 - .42 * r, 1 - .30 * r], np.float32)
    if P.get('mes_mains'): mains(Q, q, peur, i)
    for n, a, e in ef:
        if n == 'tache': lentille(Q, q, a, i * 7 + 1)
        elif n == 'noir' and 0 <= q - a < 9: k = (.10, .03, .03, .55, .12, .85, .30, 1., .7)[q - a]; Q.a *= k; Q.top[..., :3] *= k
        elif n == 'eclair' and 0 <= q - a < 6: k = (.8, .5, .1, .6, .3, .1)[q - a]; Q.a = Q.a * (1 - k * .7) + rgb('#E8E0FF') * k * .7
        elif n == 'flash' and 0 <= q - a < 4: k = (.7, .45, .25, .1)[q - a]; Q.a = Q.a * (1 - k) + rgb('#D48CFF') * k
    if P.get('choix'): cartes(Q, q, i)
def cartes(Q, q, i):
    a, b = TPS['plans'][i]; C_ = P_ = EPI['choix']; g = [k for k in ('q_a', 'q_b') if k in TPS]; t = [TPS.get('q_a', a + 4), TPS.get('q_b', a + 14)]
    def fn(c):
        for q0, x, l, tx, cor in ((t[0], 275, 'A', C_['a'], '#FF4256'), (t[1], 805, 'B', C_['b'], '#5CF0E0')):
            if q < q0: continue
            k = salta(q - q0, .8, .45, .7) * (1 + .02 * math.sin((q - q0) * .35)); c.save(); c.translate(x, 1135); c.scale(k, k); r = ret(-235, -150, 235, 165, 36); c.drawPath(r, S(24, '#0C0610')); c.drawPath(r, F('#221430', .97)); c.drawPath(r, S(9, cor)); c.drawPath(el(0, -150, 68, 68), F('#0C0610')); c.drawPath(el(0, -150, 58, 58), F(cor)); texte(c, l, 0, -120, 84, '#160A20'); L = tx if isinstance(tx, list) else [tx]
            for n, s_ in enumerate(L[:2]): texte(c, s_, 0, (12 if len(L) > 1 else 50) + n * 78, 72, '#FFFFFF', 0, 420)
            c.restore()
    Q.pinta(fn)
_mod = [0]
def _module():
    f = plano.EP + '/extra.py'
    if _mod[0] == 0: _mod[0] = None; os.path.exists(f) and _charge(f)
    return _mod[0]
def _charge(f): s = importlib.util.spec_from_file_location('extra', f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); _mod[0] = m
for i in range(len(PL)): globals()['C%d' % (i + 1)] = (lambda Q, q, i=i: scene(Q, q, i))
