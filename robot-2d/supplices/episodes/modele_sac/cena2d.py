# cena2d.py : episode 3 complet. Une fonction S<phrase> par plan ; t = image depuis le debut du plan, n = duree du plan
import plano
from ajuda import *
import corps_2d as K_; A = K_.A; B = A.B; M = A.M; VIO, NUIT, CUIR = A.VIO, A.NUIT, A.CUIR
from ator25 import Ator2 as Ator
import plano, random
from plano import DEB, FINP, IDS
K_.COUPS, K_.K1, K_.COEUR, K_.NQ = plano.MORD, plano.K1, plano.COEUR, FINP['19']
cl = lambda x, a=0., b=1.: float(np.clip(x, a, b))
def act(n, p, nom, K, f, U=.60, **k):
    """acteur d'un plan p : K et f en images depuis le debut du plan ; n = nom, p = plan, nom = position (x, y, z) ou liste de cles"""
    q0, q1 = DEB[p], FINP[p]; W = [(q0, nom), (q1 + 9, nom)] if not isinstance(nom, list) else [(q0 + a, *r) for a, *r in nom]
    return Ator(n, W, {q0 + a: v for a, v in K.items()}, [((q0 + a) if a else 0, v) for a, v in (f if isinstance(f, list) else [(0, f)])], q0, q1, U=U, fala=(0, 99999), **dict(dict(sombra=.4, pisca=False, anda=False), **k))
def remue(p, a=8, pas=9, **b):
    n = FINP[p] - DEB[p]; K = {0: dict(b, cab=-a)}; [K.__setitem__(q, dict(cab=(-1) ** (q // pas) * a, inc=(-1) ** (q // pas) * a * .4, ramp=4)) for q in range(pas, n, pas)]; return K
@uma
def foule(p, y0=6.3, z=0., dx=0.):
    R = random.Random(3); L = []; n = FINP[p] - DEB[p]
    for i, (m, x, y) in enumerate((('v1', -2.05, 0), ('v4', -1.25, .6), ('v3', -.45, .2), ('v5', .40, .7), ('v2', 1.25, .3), ('v1', 2.2, .4), ('v2', -2.9, 1.3), ('v5', -1.7, 1.7), ('v4', 1.6, 1.6), ('v3', 2.9, 1.7))):
        K = {0: dict(E=(-.44, .85), D=(.44, .85), cab=R.uniform(-9, 9))}
        for q in range(4 + i % 7, n, 13): K[q] = dict(cab=(-1) ** (i + q // 13) * 10, D=(.52, R.choice((.8, -.55))), E=(-.52, R.choice((.8, -.55))), ramp=5)
        L.append(act(m, p, (x + dx, y0 + (y if z == 0 else 0), z), K, M.FIGE, sem=i * 5 + 1, apaga=.25))
    return L
def torches(Q, q, av=True): A.flammes(Q, q, [(-3.4, 8.8, 2.66), (3.4, 9.2, 2.66)]); av and A.flammes(Q, q, [(-1.95, 5.2, 2.31), (1.95, 5.4, 2.31)])
def spr(Q, q, P, U, fn, box=(-2, 2, -2, 2), **k): sprite(Q, q, P, U, fn, box, **dict(dict(sombra=0), **k))
def boite(c, g, cor, w=.045): c.drawPath(g, F(cor)); c.drawPath(g, S(w))
def sacd(Q, q): spr(Q, q, (0, 3.66, 0), .78, lambda c: A.sac_dos(c, q), (-1.5, 1.5, -2.2, .4), sombra=.4)
def sacf(Q, q): spr(Q, q, (.012 * math.sin(q * 1.7), 3.40, 0), .78, lambda c: A.sac_devant(c, 20 + q % 20), (-1.5, 1.5, -2.2, .4))
def tete(Q, q, x, z, fn, sg, U=.62, ab=None, y=3.50, inc=0): spr(Q, q, (x, y, z), U, lambda c: (c.save(), c.scale(sg, 1), c.rotate(inc + 6 * math.sin(q * .8)), fn(c, .5 + .45 * math.sin(q * .55) if ab is None else ab, q / 24.), c.restore()), (-1.2, 1.2, -1., 1.))
def bulles(Q, q, n=26, sem=1, v=9., a=.75, x0=60, x1=1020):
    R = random.Random(sem); L = [(R.uniform(x0, x1), R.uniform(0, 2000), R.uniform(6, 26), R.uniform(.7, 1.5), i) for i in range(n)]
    Q.pinta(lambda c: [(c.drawPath(el(X := x + 16 * math.sin(q * .13 + i), Y := (y - q * v * w) % 2000 - 40, r, r), F('#BFF4FF', .28 * a)), c.drawPath(el(X, Y, r, r), S(3.5, '#E8FCFF', a)), c.drawPath(el(X - r * .35, Y - r * .35, r * .25, r * .2), F('#FFFFFF', a))) for x, y, r, w, i in L])
def larmes(c, s, q): lagrimas(c, s, q, 0, 99999)
# ---------------------------------------------------------------- les plans
_cab0 = B.cabeca; HURLE = dict(q=0)
def hurleur(c, ch, p):
    """le cri du debut : machoire qui s'etire, bouche geante, langue qui vibre, yeux qui sortent de la tete"""
    f = p.cara or {}; _cab0(c, ch, p)
    if not f.get('hurle'): return
    q = HURLE['q']; b = max([math.exp(-max(0, q - h) / 4.) if q >= h else 0 for h in plano.COUPS]); fin = 1 - .55 * cl((q - 38) / 4); k = (.62 + .38 * cl(q / 3) + .16 * b) * fin; v = lambda a, s=0: a * math.sin(q * 2.7 + s) * k; J = .46 + .62 * k + v(.035); W = .37 + .12 * k + v(.018, 1)
    c.save(); c.rotate((p.ang or 0) * .6); PEAU = '#FFF4F2'
    m = cur([(-.485, -.06), (-.50 - .05 * k, .30 + v(.02, 2)), (-W - .04, J * .72), (-W * .62, J + .07), (0, J + .13), (W * .62, J + .07), (W + .04, J * .72), (.50 + .05 * k, .30 + v(.02, 3)), (.485, -.06)], False, .9); g = skia.Path(m); g.lineTo(.30, -.14); g.lineTo(-.30, -.14); g.close()
    c.drawPath(g, F(PEAU, 1, gl((0, -.1), (0, J + .1), [PEAU, '#FFE2E6', '#E8AFC4']))); c.drawPath(m, S(.046))
    [c.drawPath(cur([(s * (W + .015), .22), (s * (W + .055), .40), (s * (W + .005), .56)]), S(.018, '#B86A8A', .8)) for s in (-1, 1)]
    h = .115 - .03 * k; B_ = cur([(-W * .55, h + .01), (0, h - .035 + v(.015)), (W * .55, h + .01), (W * .93, h + .17), (W * .90 + v(.02, 4), J * .66), (W * .52, J * .97), (0, J + .03), (-W * .52, J * .97), (-W * .90 + v(.02, 5), J * .66), (-W * .93, h + .17)], True, .95)
    c.drawPath(B_, F('#3A0A1C', 1, gr((0, (h + J) * .46), .52, ['#0A0208', '#3A0A1C', '#7A1C38'], [0, .55, 1]))); c.save(); c.clipPath(B_, doAntiAlias=True)
    c.drawPath(el(0, h + .24, .030 + .008 * b, .085 + v(.03, 1)), F('#D84A6A')); c.drawPath(el(0, h + .24, .030, .085 + v(.03, 1)), S(.016))
    lx = v(.10, .6); L = cur([(-W * .55, J + .1), (-W * .50, J * .74), (-W * .20 + lx, J * .60 + v(.03, 2)), (lx * 1.3, J * .57 + v(.05, 2)), (W * .22 + lx, J * .60 + v(.03, 3)), (W * .50, J * .74), (W * .55, J + .1)], True, .9); c.drawPath(L, F('#E8607E', 1, gl((0, J * .55), (0, J), ['#FF8AA0', '#C83A5C']))); c.drawPath(L, S(.026)); c.drawPath(cur([(lx, J * .64), (lx * .5, J * .78), (0, J * .95)]), S(.018, '#9A2444'))
    for i in range(6): x = (i - 2.5) * W * .30; d = ret(x - W * .135, h - .10, x + W * .135, h + .085 - .010 * abs(i - 2.5), .022); c.drawPath(d, F('#FFFEF8')); c.drawPath(d, S(.013))
    for i in range(4): x = (i - 1.5) * W * .27; d = ret(x - W * .12, J * .93 - .02, x + W * .12, J + .10, .020); c.drawPath(d, F('#F4EEE8')); c.drawPath(d, S(.013))
    [c.drawPath(cur([(x, h + .06), (x + v(.02, x), h + .28), (x * 1.05, J * .80)]), S(.011, '#E8F4FF', .75)) for x in (-W * .62, W * .58)]; c.restore(); c.drawPath(B_, S(.044))
    for s, r in ((-1, .150 + .030 * k), (1, .125 + .030 * k)):                # les yeux sortent de la tete
        x, y = s * .185, -.115 - .05 * k; c.drawPath(el(x, y, r, r * 1.10), F('#FFFFFF')); [c.drawPath(cur([(x + math.cos(a) * r * .95, y + math.sin(a) * r), (x + math.cos(a + .16) * r * .72, y + math.sin(a + .16) * r * .76), (x + math.cos(a - .05) * r * .5, y + math.sin(a - .05) * r * .55)]), S(.010, '#9A4AD8', .85)) for a in (.5, 2.5, 3.5, 5.6)]; c.drawPath(el(x, y, r, r * 1.10), S(.030)); c.drawPath(el(x + v(.018, s), y + v(.016, s + 2), .024, .026), F('#201018'))
        c.save(); c.translate(x + s * .01, y - r * 1.25); c.rotate(s * 26); c.drawLine(-.11, 0, .11, 0, S(.046, '#3A2030')); c.restore()
    c.restore()
B.cabeca = hurleur
@uma
def _00():
    K = {0: dict(E=(-.72, -.40), D=(.70, -.35), cab=-10, inc=-6, ag=.25)}
    for i, h in enumerate(plano.COUPS_CRI): s = (-1) ** i; K[h] = dict(E=(-.76, -.55 if i % 2 else -.20), D=(.74, -.20 if i % 2 else -.55), cab=s * 15, inc=s * 9, ramp=2); K[h + 6] = dict(E=(-.70, -.35), D=(.70, -.40), cab=-s * 9, inc=-s * 5, ramp=4)
    return act('toi', '00', (0, 1.2, 0), K, dict(o='nada', b='nada', hurle=1), sombra=0, treme=2.6, sem=3, frente=lambda c, s, q: larmes(c, s, q))
def cris(Q, q):
    """ondes et postillons qui sortent de la bouche"""
    p, z, f = proj(q, (0, 1.1, 1.05)); X, Y = map(float, p); u = f / z; fin = 1 - cl((q - 37) / 4)
    def fn(c):
        for i in range(26):
            a = i * 6.283 / 26 + .12 * math.sin(q * 1.9 + i); r0 = u * (.80 + .10 * ((q * 3 + i * 5) % 7) / 7); r1 = r0 + u * (.16 + .16 * ((q * 5 + i * 3) % 5) / 5); c.drawLine(X + math.cos(a) * r0, Y + math.sin(a) * r0, X + math.cos(a) * r1, Y + math.sin(a) * r1, S(11, '#FFF2C8', .75 * fin))
        for i in range(12): e = ((q + i * 2.3) % 11) / 11; a = -2.6 + i * .19 + .5 * math.sin(i * 7); d = u * (.34 + .62 * e); r = u * .024 * (1 - e * .5); x, y = X + math.cos(a) * d, Y + u * .10 + math.sin(a) * d * .7 + u * .5 * e * e; c.drawPath(el(x, y, r + 4, r + 4), F(NUIT, .8 * fin)); c.drawPath(el(x, y, r, r), F('#D8F0FF', fin))
    Q.pinta(fn)
def s00(Q, q, t, n):
    HURLE['q'] = q; a = [max(0, 1 - abs(q - h) / 5) for h in plano.COUPS_CRI]; m, g = max(a[0], a[2]), a[1]; pinta(Q, q, [_00()]); x = .10 * cl(q / 40)
    A.bete(Q, q, (.86 - x * .5 - .06 * g, 1.02, .42 + .05 * math.sin(q * 1.1)), .56, A.chat, -1, -8 + 8 * g, .55 + .45 * g); A.bete(Q, q, (-1.10 + x * .5 + .10 * m, .92, .04 + .04 * math.sin(q * .9)), .58, A.chien, 1, -8 + 6 * m, 1 - .9 * m)
    A.eclats(Q, q, (-.50, .86, .80), 5, sem=1); A.eclats(Q, q, (.42, .86, 1.10), 18, sem=2); A.eclats(Q, q, (-.50, .86, .80), 31, sem=3); cris(Q, q)
def s01(Q, q, t, n): A.C2(Q, q)
def poele(c, s, q):
    x, y = s.J['D']; c.save(); c.translate(x, y); c.rotate(-18); c.drawLine(0, .05, .0, -.34, S(.12)); c.drawLine(0, .05, 0, -.34, S(.065, '#6A3A22')); g = el(0, -.62, .31, .31); c.drawPath(g, F('#4A4A58', 1, gr((-.1, -.72), .5, ['#8A8AA0', '#4A4A58', '#24242E'], [0, .5, 1]))); c.drawPath(g, S(.045)); M.tache(c, .04, -.60, .10, 3); c.restore()
@uma
def _03():
    k = remue('03', 7, 10, E=(-.50, .75), D=(.60, .10)); return act('toi', '03', (0, 3.6, 0), k, [(0, 'medo'), (16, 'susto')], frente=lambda c, s, q: (poele(c, s, q), suor(c, s, q, 0, 99999)), treme=.6), act('v4', '03', (1.75, 6.4, 0), {0: dict(E=(-.7, .1), D=(.5, -.4)), 12: dict(E=(-.85, -.05), cab=9, ramp=3)}, 'grita')
def s03(Q, q, t, n):
    a, b = _03(); torches(Q, q)
    def mere(c):                                         # les pieds de la mere derriere le tonneau
        c.drawPath(el(.55, .02, .62, .11), F(NUIT)); c.drawPath(el(.55, .01, .57, .085), F(VIO))
        for i, x in enumerate((.42, .78)): c.drawLine(.0, -.10 - .06 * i, x, -.12, S(.17)); c.drawLine(.0, -.10 - .06 * i, x, -.12, S(.10, '#F0E8F0')); g = el(x + .06, -.24, .085, .19); boite(c, g, '#D85A8A', .036); c.drawPath(el(x + .06, -.38, .06, .05), F('#FFFFFF'))
        g = cur([(-.62, .04), (-.74, -.45), (-.62, -.94), (.06, -.94), (.18, -.45), (.06, .04)], True, .8); c.drawPath(g, F('#8A5230', 1, gl((-.7, 0), (.2, 0), ['#B87844', '#8A5230', '#4E2A18']))); c.drawPath(g, S(.046)); [(c.drawLine(-.69, y, .13, y, S(.10)), c.drawLine(-.69, y, .13, y, S(.055, '#6A6A80'))) for y in (-.72, -.20)]
    pinta(Q, q, [b]); spr(Q, q, (-1.05, 4.4, 0), .85, mere, (-1.2, 1.4, -1.3, .4)); pinta(Q, q, [a])
@uma
def _04():
    n = FINP['04'] - DEB['04']; h = plano.ATTRAPE - DEB['04']; L = [act('toi', '04', [(0, (0, 6.6, 0)), (h, (0, 4.4, 0)), (n + 9, (0, 4.5, 0))], {0: dict(E=(-.6, .2), D=(.6, .2)), h: dict(E=(-.72, -.45), D=(.72, -.45), fr=-10, cab=-10, ramp=2)}, [(0, 'medo'), (h, 'grita')], pes='passo')]
    for i, (m, x) in enumerate((('v1', -1.1), ('v3', 1.0), ('v5', -.3), ('v2', 1.9), ('v4', -2.1))): L.append(act(m, '04', [(0, (x, 8.6 + i * .3, 0)), (h, (x, 7.2 + i * .3, 0)), (n + 9, (x, 6.2 + i * .3, 0))], {0: dict(E=(-.6, -.3), D=(.6, -.5)), 9: dict(D=(.6, -.2), ramp=4), 18: dict(D=(.6, -.6), ramp=4)}, M.FIGE, sem=i * 3))
    return L, act('bour', '04', [(0, (-3.2, 3.3, 0)), (h - 5, (-3.0, 3.3, 0)), (h + 2, (-.72, 3.3, 0)), (n + 9, (-.66, 3.3, 0))], {0: dict(E=(-.5, .3), D=(.75, .1)), h: dict(D=(.85, -.05), E=(-.6, -.4), cab=8, ramp=3)}, M.FIGE, U=.72)
def s04(Q, q, t, n): L, b = _04(); torches(Q, q); pinta(Q, q, L + [b])
@uma
def _05(): return act('bour', '05', (.72, 4.2, 0), {0: dict(E=(-.72, -.35), D=(.46, .8)), **{i * 6: dict(cab=(-1) ** i * 13, E=(-.72 + .16 * (i % 2), -.40), ramp=3) for i in range(1, 9)}}, M.FIGE, U=.72), act('toi', '05', (-.35, 4.4, 0), remue('05', 5, 12, E=(-.46, .8), D=(.46, .8)), [(0, 'duvida'), (20, 'medo')])
def s05(Q, q, t, n): torches(Q, q); pinta(Q, q, foule('05', 7.0)); pinta(Q, q, list(_05()))
def vide(c, s, q):
    a, b = s.J['E'], s.J['D']; w = .03 * math.sin(q * .6); g = cur([(a[0], a[1] - .05), (0, a[1] + .06), (b[0], b[1] - .05), (b[0] + .10, b[1] + .6 + w), (b[0] - .02, b[1] + 1.32), (0, b[1] + 1.42 - w), (a[0] + .02, a[1] + 1.32), (a[0] - .10, a[1] + .6 - w)], True, .7); c.drawPath(g, F(CUIR[1], 1, gl((-.8, -.2), (.8, 1.2), list(CUIR)))); c.drawPath(g, S(.050)); c.drawPath(cur([(a[0], a[1] - .02), (0, a[1] + .16), (b[0], b[1] - .02), (0, a[1] + .02)], True), F('#3A1A10')); [c.drawPath(cur([(x, a[1] + .22), (x * 1.1, a[1] + .7), (x, a[1] + 1.2)]), S(.026, CUIR[2], .8)) for x in (-.4, -.1, .22, .46)]
    for x, y in (a, b): c.drawPath(el(x, y, .10, .085), F('#FFFDF6')); c.drawPath(el(x, y, .10, .085), S(.036))
@uma
def _06(): return act('bour', '06', (0, 3.6, 0), {0: dict(E=(-.62, .75), D=(.62, .75)), 5: dict(E=(-.68, .02), D=(.68, .02), cab=-8, ramp=4), 18: dict(cab=9, ramp=5), 28: dict(cab=-6, ramp=5)}, M.FIGE, U=.72, frente=vide, extra=dict(zE=2, zD=2))
def s06(Q, q, t, n): torches(Q, q); pinta(Q, q, foule('06')); pinta(Q, q, [_06()])
@uma
def bour(p, x=1.26, y=3.30): return act('bour', p, (x, y, 0), {**remue(p, 6, 11, E=(-.62, .30), D=(.44, .85)), 6: dict(E=(-.80, .10), ramp=4), 18: dict(E=(-.70, .45), ramp=4), 28: dict(E=(-.80, .05), ramp=4)}, M.FIGE, U=.72, sem=6)
def s07(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('07')); sacd(Q, q); e = .42 * salta(t, 1., .2, .4)
    def jambes(c):
        for s in (-1, 1):
            a = math.sin(q * .95 + s * 1.3); P_ = [(s * .16, .55), (s * (.22 + .12 * a), -.20), (s * .20 + .34 * a, -.78)]; c.drawPath(cur(P_), S(.24)); c.drawPath(cur(P_), S(.155, '#2E5A4A')); X, Y = P_[-1]; c.save(); c.translate(X, Y); c.rotate(30 * a); g = cur([(-.12, .06), (-.13, -.10), (.02, -.16), (.30, -.12), (.32, .0), (.12, .08)], True, .9); boite(c, g, '#6A3A24', .042); c.restore()
    spr(Q, q, (0, 3.52, 1.75 - e), .80, jambes, (-1.2, 1.2, -1.5, 1.)); sacf(Q, q); pinta(Q, q, [bour('07')])
@uma
def toi_sac(p, cotes=0): return act('toi', p, (0, 3.6, .10), {**remue(p, 8, 8, E=(-.50, .30), D=(.50, .30)), 8: dict(cab=14 * cotes, inc=8 * cotes, ramp=3)}, [(0, 'medo'), (9, 'susto')], sombra=0, treme=1.)
def tombe(Q, q, p, x, fn, sg):
    h = plano.TOMBE[p]; d = q - h
    if d < 0: A.bete(Q, q, (x, 3.50, 1.05 + .034 * d * d), .62, fn, sg, 25 * math.sin(q * .9), .8); return False
    return .10 * math.exp(-d * .25) * math.cos(d * .9)
def s08(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('08')); sacd(Q, q); pinta(Q, q, [toi_sac('08', 1)]); r = tombe(Q, q, '08', -.52, A.chien, 1)
    if r is not False: tete(Q, q, -.66, 1.20 - r, A.tete_chien, 1, .62, .28 + .22 * math.sin(q * 1.3))
    sacf(Q, q); pinta(Q, q, [bour('08')])
def s09(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('09')); sacd(Q, q); pinta(Q, q, [toi_sac('09', -1)]); r = tombe(Q, q, '09', .52, A.chat, -1); tete(Q, q, -.68, 1.18, A.tete_chien, 1, .62)
    if r is not False: tete(Q, q, .54, 1.28 - r, A.tete_chat, 1, .66, inc=-8)
    sacf(Q, q); pinta(Q, q, [bour('09')])
def serpent(c, q, k=1.):
    L = [(-.62, .30), (-.36, .06), (-.10, .30), (.14, .06), (.34, .24), (.44, -.04), (.40, -.26)]; L = [(x, y + .03 * math.sin(q * .5 + i)) for i, (x, y) in enumerate(L)]; c.drawPath(cur(L), S(.24)); c.drawPath(cur(L), S(.155, '#5AB84A')); c.drawPath(cur(L), S(.05, '#D8F27A')); x, y = L[-1]; g = el(x + .05, y - .04, .20, .14); boite(c, g, '#5AB84A', .040); [(c.drawPath(el(x + .02 + .11 * i, y - .10, .045, .050), F('#FFE84A')), c.drawPath(el(x + .03 + .11 * i, y - .10, .014, .040), F('#181018'))) for i in (0, 1)]; c.drawPath(cur([(x + .22, y), (x + .34, y + .02), (x + .42, y - .04)]), S(.024, '#E8304E')); c.drawPath(cur([(x + .34, y + .02), (x + .42, y + .07)]), S(.024, '#E8304E'))
@uma
def _10(): return act('bour', '10', (.95, 3.45, 0), {0: dict(E=(-.46, .7), D=(.46, .7)), 6: dict(D=(.42, -.02, .2), cab=12, ramp=4), 24: dict(cab=6, D=(.40, -.06, .2), ramp=6), 36: dict(cab=14, ramp=5)}, dict(o='lido', b='linha', s=(.02, 10, -.05, -8)), U=.72)
def s10(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('10')); sacd(Q, q); pinta(Q, q, [toi_sac('10')]); tete(Q, q, -.66, 1.18, A.tete_chien, -1, .60, .2); tete(Q, q, .46, 1.22, A.tete_chat, 1, .60, .2); sacf(Q, q); pinta(Q, q, [_10()]); k = salta(t - 7, 1., .35, .6)
    def nuage(c):
        c.scale(k, k); g = skia.Path(); [g.addPath(el(x, y, r * 1.15, r)) for x, y, r in ((-.55, .05, .36), (-.20, -.26, .42), (.28, -.26, .42), (.60, .04, .36), (.20, .26, .40), (-.25, .28, .40), (0, 0, .5))]; g = skia.Simplify(g); c.drawPath(g, S(.10)); c.drawPath(g, F('#FFFFFF')); c.save(); c.scale(.92, .92); serpent(c, q); c.restore()
    if k > 0: spr(Q, q, (-.20, 3.3, 2.42), .95, nuage, (-1.4, 1.4, -1., 1.), vol=False); [spr(Q, q, (x, 3.3, z), .5, lambda c, r=r: (c.drawPath(el(0, 0, r, r), F('#FFFFFF')), c.drawPath(el(0, 0, r, r), S(.09))), vol=False) for x, z, r in ((.46, 2.08, .16), (.62, 1.98, .10))]
def feuille(c, q, u, txt=None):
    g = pol([(-.92, -.62), (.94, -.66), (.90, .62), (-.95, .60)]); c.drawPath(g, F('#F6E8C4', 1, gl((-.9, -.6), (.9, .6), ['#FFF6DC', '#EAD6A6']))); c.drawPath(g, S(.050))
    if txt: return
    L = [(-.66 + 1.12 * i / 40, .10 + .20 * math.sin(i * .42)) for i in range(41)]; m = max(2, int(2 + 39 * u)); c.drawPath(cur(L[:m]), S(.070, '#2A1A24')); X, Y = L[m - 1]
    if u >= 1: c.drawPath(el(X + .10, Y - .02, .13, .11), S(.050, '#2A1A24')); [c.drawPath(el(X + .06 + .09 * i, Y - .06, .020, .024), F('#2A1A24')) for i in (0, 1)]; c.drawPath(cur([(X + .22, Y), (X + .34, Y + .02), (X + .40, Y - .05)]), S(.024, '#E8304E')); c.drawPath(cur([(X + .02, Y + .02), (X + .10, Y + .06), (X + .17, Y + .01)]), S(.022, '#2A1A24'))
    else: c.save(); c.translate(X, Y); c.rotate(28); c.drawLine(0, 0, .0, -.55, S(.13)); c.drawLine(0, -.10, 0, -.55, S(.075, '#E8B040')); c.restore()
@uma
def _11(): h = plano.PAPIER - DEB['11']; return act('bour', '11', (0, 3.6, 0), {0: dict(E=(-.46, .8), D=(.46, .8)), 4: dict(E=(-.84, .18), D=(.84, .18), cab=12, ag=.08, ramp=4), h: dict(E=(-.72, .55, .3), D=(.72, .55, .3), cab=-5, ag=0, ramp=4), h + 24: dict(cab=7)}, [(0, dict(o='anel', b='linha', s=(-.05, -10), pu=.024)), (h + 26, M.FIGE)], U=.72, extra=dict(zE=2, zD=2))
def s11(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('11')); pinta(Q, q, [_11()]); d = q - plano.PAPIER
    if d >= 0: k = salta(d, 1., .35, .6); spr(Q, q, (0, 3.25, 1.02), .74, lambda c: (c.scale(k, k), c.rotate(-3 + 2 * math.sin(q * .3)), feuille(c, q, cl((d - 3) / max(12, n - (plano.PAPIER - DEB['11']) - 22))), [(c.drawPath(el(x, .10, .11, .09), F('#FFFDF6')), c.drawPath(el(x, .10, .11, .09), S(.036))) for x in (-.93, .93)]), (-1.3, 1.3, -1., 1.))
def s12(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('12')); pinta(Q, q, [bour('12', 1.05, 3.7)]); u = cl(t / (n - 5)); nb = 8; X0, X1 = -.86, .86; xs = X0 + (X1 - X0) * u; ph = (u * nb) % 1
    def cuir(c):
        g = cur([(-1.25, -.74), (-.6, -.86), (.6, -.86), (1.25, -.74), (1.34, .0), (1.38, .9), (1.2, 1.9), (-1.2, 1.9), (-1.38, .9), (-1.34, .0)], True, .8); c.drawPath(g, F(CUIR[1], 1, gl((-1.2, -.8), (1.2, 1.4), list(CUIR)))); c.drawPath(g, S(.050)); o = lambda x: .24 * cl((x - xs + .10) / .4) * math.cos(cl(abs(x) / 1.02, 0, 1) * 1.45); X = np.linspace(-1.02, 1.02, 40); f = pol([(x, -.05 - o(x)) for x in X] + [(x, -.05 + o(x) + .012) for x in X[::-1]]); c.drawPath(f, F('#1A0A10')); c.save(); c.clipPath(f, doAntiAlias=True)
        [(c.drawPath(el(x, -.05, .11, .11), F('#FFFFFF')), c.drawPath(el(x + .03 * math.sin(q * .5), -.05, .030, .030), F('#181018'))) for x in (.02, .28)]; [(c.drawPath(el(x, -.03, .07, .08), F('#E8F85A')), c.drawPath(el(x, -.03, .016, .07), F('#181018'))) for x in (.60, .76)]; c.drawPath(el(-.34, -.04, .08, .08), F('#FFF6D8')); c.drawPath(el(-.34, -.04, .030, .030), F('#C01838')); c.restore(); c.drawPath(f, S(.050)); [c.drawPath(cur([(x, .35), (x * 1.06, .8), (x, 1.3)]), S(.028, CUIR[2], .7)) for x in (-.9, -.5, -.1, .35, .8)]
        for i in range(int(u * nb) + 1):
            x = X0 + (X1 - X0) * i / nb
            if x <= xs + .01: c.drawLine(x - .05, -.20, x + .05, .10, S(.085)); c.drawLine(x - .05, -.20, x + .05, .10, S(.046, '#F6E2B0'))
        c.save(); c.translate(xs + .10, -.10 - .34 * abs(math.sin(math.pi * ph))); c.rotate(118 + 26 * math.sin(math.pi * 2 * ph)); g = pol([(-.62, -.035), (-.2, -.045), (.20, 0), (-.2, .045), (-.62, .035)]); c.drawPath(g, F('#E8ECFF', 1, gl((0, -.05), (0, .05), ['#FFFFFF', '#8A90B0']))); c.drawPath(g, S(.034)); c.drawPath(el(-.54, 0, .036, .014), F('#1A1424')); g = cur([(-.95, -.16), (-.60, -.17), (-.48, .0), (-.60, .17), (-.95, .16)], True); boite(c, g, '#FFFDF6', .040); c.restore()
    spr(Q, q, (0, 2.9, 1.42), .74, cuir, (-1.6, 1.6, -1.4, 2.1))
def _sac(p, f, K=None, frente=larmes, **k): return act('toi', p, (0, 1.2, 0), K or remue(p, 7, 9, E=(-.52, .30), D=(.52, .30)), f, sombra=0, treme=1., frente=frente, **k)
def yeux(Q, q, a):
    """les yeux qui brillent dans le noir"""
    L = [(-.10, .86, 1.33, 'h'), (.10, .86, 1.33, 'h'), (-.60, .8, .98, 'd'), (-.44, .8, .98, 'd'), (.52, .8, 1.12, 'c'), (.70, .8, 1.12, 'c')]; f_ = (q // 2) % 23 != 0
    def fn(c):
        for x, y, z, k in L:
            p, zz, f = proj(q, (x + .01 * math.sin(q * .6), y, z)); r = f / zz * .062; X, Y = map(float, p); r2 = r * (1. if f_ else .15); cor = {'h': '#FFFFFF', 'd': '#FF5A4A', 'c': '#E8F85A'}[k]; c.drawPath(el(X, Y, r, r2), F(cor, a)); c.drawPath(el(X + r * .25 * math.sin(q * .35), Y, r * (.30 if k != 'c' else .18), min(r2, r * (.30 if k != 'c' else .8))), F('#100810', a))
    Q.pinta(fn)
def betes_sac(Q, q, d=0., ab=.4): A.bete(Q, q, (.74 - d, 1.02, .52), .58, A.chat, -1, -8, ab); A.bete(Q, q, (-.98 + d, .92, .14), .60, A.chien, 1, -12, ab)
@uma
def _13(): return _sac('13', 'medo')
def s13(Q, q, t, n):
    pinta(Q, q, [_13()]); betes_sac(Q, q); a = cl((q - plano.NOIRCI + 5) / 6); Q.a *= 1 - .965 * a; a > .3 and yeux(Q, q, a)
def poix(c, q, u):
    A.sac_ferme(c, q); b = lambda i: .07 * math.sin(q * .95 + i * 2.1); g = cur([(-.16, -1.02), (-.62 - b(0), -.66), (-.86 - b(1), .0), (-.66, .62 + b(2)), (0, .84), (.66 + b(3), .62), (.86 + b(4), .0), (.62, -.66 - b(5)), (.16, -1.02)], True, .9); y = -1.05 + 1.95 * u; P_ = [(-1.2, -1.5)] + [(x, y + .10 * math.sin(x * 9) + .09 * math.sin(x * 17 + 1) + .05 * (i % 2)) for i, x in enumerate(np.linspace(-1.2, 1.2, 26))] + [(1.2, -1.5)]; m = skia.Op(g, cur(P_, True, .6), skia.PathOp.kIntersect_PathOp); c.drawPath(m, F('#1C1626', 1, gl((-.8, -.8), (.8, .8), ['#4A4260', '#1C1626', '#0A0810']))); c.drawPath(m, S(.030)); u > .3 and c.drawPath(cur([(-.62, -.30), (-.66, -.05), (-.58, .15)]), S(.050, '#B8B0D8', .8)); c.drawPath(g, S(.055))
def brosse(c, s, q): x, y = s.J['E']; c.save(); c.translate(x, y); c.rotate(-70); c.drawLine(0, .10, 0, -.50, S(.12)); c.drawLine(0, .10, 0, -.50, S(.065, '#B8783E')); g = ret(-.15, -.80, .15, -.48, .05); boite(c, g, '#1C1626', .040); c.restore()
@uma
def _14(): n = FINP['14'] - DEB['14']; return act('bour', '14', (1.22, 3.40, 0), {0: dict(E=(-.76, -.40), D=(.44, .85)), **{q: dict(E=(-.76, -.40 + 1.1 * q / n + (.22 if q // 6 % 2 else -.12)), cab=(-1) ** (q // 6) * 6, ramp=4) for q in range(6, n, 6)}}, M.FIGE, U=.72, frente=brosse)
def s14(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('14')); spr(Q, q, (-.05, 3.6, .95), 1.12, lambda c: poix(c, q, cl(t / (n - 8))), (-1.5, 1.5, -1.7, 1.3))
    def pot(c): g = cur([(-.36, -.52), (-.44, -.2), (-.30, .04), (.30, .04), (.44, -.2), (.36, -.52)], True, .8); boite(c, g, '#3A3A4A', .046); boite(c, el(0, -.52, .37, .11), '#120E1A', .040); [c.drawPath(el(.16 * math.sin(i * 2.4), -.52 - .02 * ((q * .1 + i) % 1), .04, .03), F('#4A4260')) for i in range(3)]
    spr(Q, q, (.78, 3.1, 0), .80, pot, (-.8, .8, -1., .3), sombra=.4); pinta(Q, q, [_14()])
@uma
def _15(): n = FINP['15'] - DEB['15']; return _sac('15', [(0, 'medo'), (int(n * .45), dict(o='anel', b='o', s=(-.05, -20), pu=.018))], {**remue('15', 6, 8, E=(-.52, .30), D=(.52, .30)), int(n * .45): dict(E=(-.17, .10, .22), D=(.17, .10, .22), cab=8, ramp=4)})
def s15(Q, q, t, n): a = _15(); a.extra['roxo'] = cl((t - n * .40) / (n * .62)) * .92 or None; a.extra['q'] = q; pinta(Q, q, [a]); betes_sac(Q, q, .0, .25)
def eauhaut(Q, q, u, a=.55):
    """l'eau qui monte dans la poitrine"""
    if u <= 0: return
    y = 1960 - 1700 * u; P_ = [(-20, 2000)] + [(x, y + 16 * math.sin(x * .012 + q * .22) + 9 * math.sin(x * .027 - q * .3)) for x in range(-20, 1120, 40)] + [(1120, 2000)]; Q.pinta(lambda c: (c.drawPath(cur(P_, True, .3), F('#2A8AE0', a, gl((0, y), (0, 1920), [('#7AD0FF', a), ('#1A4AA8', a + .2)]))), c.drawPath(cur(P_[1:-1], False), S(12, '#DFF8FF', .9))))
def organes(Q, q, viol, vis, regard, bat, k=1., souffle=.06, larme=False):
    r = souffle * math.sin(q * .55)
    for s in (-1, 1): spr(Q, q, (s * .10, 1.20, 1.66), 1.42, lambda c, s=s: (K_.poumon(c, s, q / 24., 0., 1 - .08 * viol + r), c.save(), c.translate(s * .34, -.12), c.scale(.62, .62), [(B.olho(c, vis[0], g * .155, 0, g, regard, 0, 1., .034), B.sobr(c, g * .155, -.17, g, -22)) for g in (-1, 1)], B.boca(c, vis[1], 0, .19, 1., .9), c.restore()), (-1.2, 1.2, -1.2, 1.2))
    spr(Q, q, (.03, 1.05, .74 + .20 * (k - 1)), .60 * k, lambda c: (K_.coeur(c, q / 24., bat, False), K_.visage(c, 0, -.06, .92, 'meio' if larme else 'anel', 'triste' if larme else 'onda', .026, -22), larme and [gota(c, g * (.20 + .06 * u), .06 + .5 * u, 1.3, 1 - u) for g in (-1, 1) for u in ((q * .035 + (g > 0) * .5) % 1,)]), (-1.3, 1.3, -1.4, 1.2))
def s15b(Q, q, t, n):
    u = cl((t - n * .5) / (n * .4)); organes(Q, q, u, ('anel', 'bico' if u < .3 else 'grito'), (1.1 * math.sin(q * .30), .5 * math.sin(q * .17)), K_.bat(q), 1., .07 * (1 - u)); Q.a = Q.a * (1 - .42 * u * np.array([1., .9, .35], np.float32))
    for s in (-1, 1): p, z, f = proj(q, (s * .55, 1.1, 2.55)); X, Y = map(float, p); k = salta(t - 5 - 3 * (s > 0), .9, .4, .6); k > 0 and Q.pinta(lambda c: (c.save(), c.translate(X, Y), c.rotate(8 * s * math.sin(q * .4)), c.scale(k, k), letra(c, '?', 0, 0, 170, '#FFFFFF'), c.restore()), alfa=1 - u)
@uma
def _16(): n = FINP['16'] - DEB['16']; h = int(n * .52); return act('bour', '16', (0, 3.6, 0), {0: dict(E=(-.46, .8), D=(.46, .8)), 5: dict(D=(.66, -.40), cab=-8, ramp=4), 12: dict(D=(.60, -.40), cab=8, ramp=4), 20: dict(D=(.70, -.40), cab=-8, ramp=4), h: dict(E=(-.18, .06, .2), D=(.18, .06, .2), cab=12, fr=12, ramp=5), h + 14: dict(cab=-6, ramp=6)}, M.FIGE, U=.72, extra=dict(zE=2, zD=2))
def s16(Q, q, t, n): torches(Q, q); pinta(Q, q, foule('16')); pinta(Q, q, [_16()])
@uma
def _17(): return act('bour', '17', (0, 3.6, 0), {**remue('17', 7, 12), 1: dict(E=(-.72, .55, .3), D=(.72, .55, .3), ramp=2)}, M.FIGE, U=.72, extra=dict(zE=2, zD=2))
def s17(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('17')); pinta(Q, q, [_17()]); k = salta(t + 1, 1., .35, .6); b = 1 + .06 * math.sin(q * .5)
    def pan(c):
        c.scale(k, k); feuille(c, q, 0, 'x'); c.save(); c.scale(b, b); g = ret(-.70, -.22, .70, .24, .12); c.drawPath(g, F('#FE2C55')); c.drawPath(g, S(.045)); letra(c, '+ FOLGEN', 0, .01, .25, '#FFFFFF', esp=0, larg=1.2); c.restore(); [(c.drawPath(el(x, .10, .11, .09), F('#FFFDF6')), c.drawPath(el(x, .10, .11, .09), S(.036))) for x in (-.93, .93)]
    spr(Q, q, (0, 3.25, 1.02), .76, pan, (-1.3, 1.3, -1., 1.), vol=False)
def s18(Q, q, t, n): K_.C1(Q, q)
def s19(Q, q, t, n): K_.C2(Q, q)
# ---------------------------------------------------------------- le pont
def feux_pont(Q, q): A.flammes(Q, q, [(-4.6, 14.4, 8.3), (3.9, 14.4, 8.3)], 1.5)
@uma
def _pont(p):
    n = FINP[p] - DEB[p]; Z = []; R = random.Random(8)
    for i, (m, x) in enumerate((('v3', -6.4), ('v1', -5.1), ('v4', -3.9), ('v2', -2.8), ('v5', 2.8), ('v1', 3.9), ('v4', 5.1), ('v3', 6.3))): Z.append(act(m, p, (x, 14.9, 6.15), {0: dict(E=(-.46, .5), D=(.46, .5)), **{q: dict(E=(-.56, -.70 + .4 * (q // 10 % 2)), D=(.56, -.70 + .4 * (q // 10 % 2)), cab=(-1) ** (i + q // 10) * 9, ramp=4) for q in range(3 + i % 5, n, 10)}}, M.FIGE, U=.72, sem=i * 3, sombra=0))
    if p == '20': Z += [act('bour', p, [(0, (s * 1.25 - 2.6, 14.9, 6.15)), (n + 9, (s * 1.25 + .3, 14.9, 6.15))], {0: dict(E=(-.78, .0) if s > 0 else (-.46, .6), D=(.78, .0) if s < 0 else (.46, .6))}, M.FIGE, U=.80, sem=s + 3, sombra=0, pes='passo') for s in (-1, 1)]
    else: Z += [act('bour', p, (s * 1.35, 14.9, 6.15), {0: dict(E=(-.78, -.1) if s > 0 else (-.46, .6), D=(.78, -.1) if s < 0 else (.46, .6)), **({q: dict(inc=(-1) ** j * 8, cab=(-1) ** j * -6, ramp=6) for j, q in enumerate(range(6, n, 11))} if p == '22' else {}), **({1: dict(E=(-.72, -.55), D=(.72, -.55), fr=10, ramp=2)} if p == '23' else {})}, M.FIGE, U=.80, sem=s + 3, sombra=0) for s in (-1, 1)]
    return Z
def fsac(Q, q, P, rot=0, U=1.05, **k): spr(Q, q, P, U, lambda c: (c.save(), c.rotate(rot), poix(c, q, 1.), c.restore()), (-1.8, 1.8, -1.8, 1.8), **k)
def s02(Q, q, t, n): pinta(Q, q, _pont('02')); feux_pont(Q, q); spr(Q, q, (0, 14.2, 7.65 + .05 * math.sin(q * .9)), 1.05, lambda c: A.sac_ferme(c, q), (-1.8, 1.8, -1.8, 1.8))
def s20(Q, q, t, n): pinta(Q, q, _pont('20')); x = -2.6 + 2.9 * t / (n + 9); fsac(Q, q, (x, 14.75, 7.45 + .10 * abs(math.sin(q * .42))), 5 * math.sin(q * .42)); feux_pont(Q, q)
def s21(Q, q, t, n):
    R = random.Random(2); a = 7 * math.sin(q * .22)
    def fn(c):
        c.save(); c.translate(540, -260); c.rotate(a); c.translate(0, 830); c.scale(330, 330); c.drawLine(0, -2.6, 0, -1.1, S(.12)); c.drawLine(0, -2.6, 0, -1.1, S(.066, '#E8C88A')); poix(c, q, 1.); c.restore()
        for i in range(3): u = (t * .8 + i * 9) % 26; c.drawPath(el(700, 330 + u * u * 2.1, max(2, 15 - u * .45), max(2, 20 - u * .6)), F('#1C1626'))
    Q.pinta(fn)
def s22(Q, q, t, n):
    pinta(Q, q, _pont('22')); a = 24 * math.sin(t * .285) * min(1, t / 10); fsac(Q, q, (.9 * math.sin(math.radians(a)) * 1.6, 14.3, 7.55 + .5 * (1 - math.cos(math.radians(a * 2)))), -a); feux_pont(Q, q); i = max([j for j, c0 in enumerate(plano.COMPTE) if q >= c0 - 1], default=-1)
    if i >= 0: k = salta(q - plano.COMPTE[i] + 1, .9, .35, .6); Q.pinta(lambda c: (c.save(), c.translate(540, 470), c.scale(k, k), letra(c, str(3 - i), 0, 0, 380, '#FFD23E'), c.restore()))
def s23(Q, q, t, n):
    pinta(Q, q, _pont('23')); feux_pont(Q, q); u = t / n; fsac(Q, q, (.1 * u, 13.9 - 5.2 * u, 8.1 - 6.9 * u ** 1.6), -13 * t, 1.05)
    Q.pinta(lambda c: [c.drawLine(x, y, x + (x - 540) * .10, y - 170, S(5, '#DCE8FF', .45 * u)) for R in (random.Random(q // 2),) for x, y in [(R.uniform(0, 1080), R.uniform(100, 1900)) for _ in range(22)]])
@uma
def _24(): return _sac('24', 'grita', remue('24', 13, 5, E=(-.66, -.30), D=(.66, -.30)))
def s24(Q, q, t, n):
    p = abs(math.sin(q * .55)); a = _24(); pinta(Q, q, [a]); betes_sac(Q, q, .06 + .05 * p, .9); u = cl(t / n)
    def fend(c):                                         # la couture craque : le jour bleu passe
        for x, s, l in ((-.55, -1, .5), (.05, 1, .7), (.58, 1, .55)): R = random.Random(int(x * 100)); L = [(x, 0)]; [L.append((L[-1][0] + s * R.uniform(-.05, .12), L[-1][1] + l * u / 5)) for _ in range(5)]; c.drawPath(pol(L, False), S(.075 * u + .02)); c.drawPath(pol(L, False), S(.040 * u + .008, '#8AD8FF'))
    spr(Q, q, (0, 1.74, 2.13), 1., fend, (-1.2, 1.2, -.4, 1.2), vol=False)
def gerbe(Q, q, ti, P, U):
    if not 0 <= ti < 26: return
    R = random.Random(4); k = 1 - math.exp(-ti * .4); d = max(0, 1 - ti / 26); h = k * (1 - (ti / 26) ** 2)
    def fn(c):
        for cor, e in (('#1E2C60', 1.10), ('#7AA8F0', 1.), ('#E8F4FF', .62)): c.drawPath(cur([(-1.5 * e * k, .1), (-1.2 * e * k, -1.5 * e * h), (-.7 * e * k, -.8 * e * h), (-.35 * k, -2.5 * e * h), (.1 * k, -1.1 * e * h), (.6 * e * k, -2.2 * e * h), (.8 * e * k, -.8 * e * h), (1.35 * e * k, -1.4 * e * h), (1.5 * e * k, .1)], True, .8), F(cor, min(1, d * 2.5)))
        for i in range(26): a = R.uniform(-2.8, -.35); v = R.uniform(.10, .30) * ti; c.drawPath(el(math.cos(a) * v * 1.6, math.sin(a) * v * 2 + .02 * ti * ti, .06, .06), F('#E8F4FF', d))
    spr(Q, q, P, U, fn, (-4, 4, -5, 1), vol=False)
def s25(Q, q, t, n):
    u = cl((t - 10) / 8); y = .02 + .05 * math.sin(q * .4)
    if t > 5:
        A.bete(Q, q, (-.85 * u - .1, 8.7, .30 * u + y - .3), .72, A.chien, -1, 14, .8); A.bete(Q, q, (.85 * u + .1, 8.7, .35 * u + y - .3), .72, A.chat, 1, -14, .9); a = _25(); pinta(Q, q, [a])
        def trou(c):                                     # le sac eclate flotte autour
            for s in (-1, 1): g = cur([(s * .10, .0), (s * .32, -.42), (s * .72, -.60 - .06 * math.sin(q * .5)), (s * 1.10, -.35), (s * 1.15, .4), (s * .3, .5)], True, .8); c.drawPath(g, F('#1C1626', 1, gl((0, -.6), (0, .5), ['#4A4260', '#1C1626']))); c.drawPath(g, S(.050)); [c.drawLine(s * (.36 + .16 * i), -.40 - .05 * i, s * (.30 + .16 * i), -.60 - .04 * i, S(.045, '#F6E2B0')) for i in range(3)]
        spr(Q, q, (0, 8.45, .05 + y), .95, trou, (-1.6, 1.6, -1.2, 1.))
    gerbe(Q, q, t, (0, 8.2, .05), .85)
@uma
def _25(): return act('toi', '25', (0, 8.6, -.95), remue('25', 12, 6, E=(-.66, -.40), D=(.66, -.40)), 'grita', U=.76, sombra=0, treme=1.)
# ---------------------------------------------------------------- sous l'eau
def rayons(Q, q):
    Q.pinta(lambda c: [c.drawPath(pol([(x, -20), (x + w, -20), (x + w * 2.4 - 160, 1700), (x - 260, 1700)]), F('#BFF4FF', .10 + .04 * math.sin(q * .15 + x), gl((0, 0), (0, 1700), [('#DFFBFF', .24), ('#DFFBFF', 0.)]))) for x, w in ((160, 90), (430, 150), (760, 80), (960, 130))])
@uma
def _26(): return act('toi', '26', (0, 3.0, .75), remue('26', 14, 7, E=(-.72, -.10), D=(.72, -.10)), dict(o='anel', b='o', s=(-.06, -20), pu=.018), U=.62, sombra=0, pes='livre' if False else 'passo')
def s26(Q, q, t, n):
    rayons(Q, q); A.bete(Q, q, (-.80, 3.2, 1.55 + .07 * math.sin(q * .4)), .56, A.chien, -1, 18 + 9 * math.sin(q * .3), .3); A.bete(Q, q, (1.02, 3.1, 1.95 + .07 * math.sin(q * .4 + 2)), .56, A.chat, 1, -20 + 9 * math.sin(q * .33), .7); pinta(Q, q, [_26()]); bulles(Q, q, 44, 3, 16.)
def nage(Q, q, x, chat=False):
    y = .035 * math.sin(q * .55); A.bete(Q, q, (x, 7.0, -.26 + y), .82, A.chien, 1, -4 + 3 * math.sin(q * .55), .12)
    if chat: A.bete(Q, q, (x - .20, 7.05, .44 + y), .66, A.chat, 1, 3 * math.sin(q * .55), .15)
    def vag(c):
        for i in range(4): u = (q * .05 + i / 4) % 1; c.drawPath(cur([(-.9 - u * .9, -.02), (-.5 - u * .9, -.10 * (1 - u)), (-.1 - u * .9, -.02)]), S(.050 * (1 - u) + .01, '#DCEEFF', 1 - u))
        c.drawPath(cur([(.35, .02), (.62, -.10 - .03 * math.sin(q)), (.95, .02)]), S(.055, '#E8F6FF', .9))
    spr(Q, q, (x, 6.7, .03), .85, vag, (-2.4, 1.6, -.5, .4), vol=False)
def s27(Q, q, t, n): nage(Q, q, -1.25 + 1.5 * t / n)
def s28(Q, q, t, n): nage(Q, q, .10 + .35 * t / n, True)
def corde(c, s, q):
    n_ = np.array(s.N) - np.array(s.Hc); c.save(); c.translate(float(n_[0]), float(n_[1])); [(c.drawPath(cur([(-.40, y), (0, y + .07), (.40, y - .02)]), S(.13)), c.drawPath(cur([(-.40, y), (0, y + .07), (.40, y - .02)]), S(.078, '#E8C88A')), [c.drawLine(x, y + .02, x + .05, y + .09, S(.018, '#9A7238')) for x in np.arange(-.32, .3, .11)]) for y in (.20, .40, .60)]; c.restore()
@uma
def _29(): n = FINP['29'] - DEB['29']; return act('toi', '29', [(0, (0, 3.0, 1.30)), (n + 9, (0, 3.0, .15))], {0: dict(E=(-.27, .66), D=(.27, .66), cab=-6), 14: dict(cab=9, inc=5, ramp=9), 30: dict(cab=-10, inc=-6, ramp=9), 46: dict(cab=8, inc=4, ramp=9)}, [(0, 'medo'), (int(n * .55), 'triste')], U=.66, sombra=0, meio=None, frente=corde)
def s29(Q, q, t, n): rayons(Q, q); pinta(Q, q, [_29()]); bulles(Q, q, 16, 6, 11., .8, 380, 700); bulles(Q, q, 14, 9, 6., .4)
def s29b(Q, q, t, n):
    u = cl(t / (n * .80)); T_ = np.interp(t, [0, n * .5, n], [16, 24, 46]); p = (t / T_) % 1; b = (math.exp(-p * 6) - .45 * math.exp(-((p - .38) * 9) ** 2)) * (1 - .4 * u); organes(Q, q, .5, ('anel' if u < .55 else 'meio', 'onda' if u < .55 else 'triste'), (0, .8), b, 1 + .55 * cl((t - n * .45) / 18), .03 * (1 - u), True); eauhaut(Q, q, u, .50); bulles(Q, q, int(10 + 24 * u), 12, 7., .7); Q.a *= 1 - .25 * u * np.array([1., .6, .1], np.float32)
# ---------------------------------------------------------------- la fin
@uma
def _30(): return act('toi', '30', (0, 4.6, 1.25), remue('30', 6, 16, E=(-.60, .30), D=(.60, .30)), [(0, 'triste'), (40, 'duvida')], U=.62, sombra=0, tras=lambda c, s, q: [(c.save(), c.scale(s_, 1), c.drawPath(g := cur([(.18, .62), (.62, .10), (1.12, .16), (1.0, .55), (.72, .86), (.30, .96)], True, .8), F('#FFFFFF')), c.drawPath(g, S(.040)), c.restore()) for s_ in (-1, 1)], frente=lambda c, s, q: (c.drawPath(el(0, -.68, .30, .085), S(.10)), c.drawPath(el(0, -.68, .30, .085), S(.055, '#FFE46A'))))
def s30(Q, q, t, n):
    torches(Q, q); pinta(Q, q, foule('30', 6.6)); _30().desenha(Q, q, alfa=.72); y = .02 * math.sin(q * .5); A.bete(Q, q, (-.86, 3.6, y), .72, A.chien, 1, 0, .12); A.bete(Q, q, (.84, 3.6, -y), .76, A.chat, -1, 0, .12); R = random.Random(q // 2)
    Q.pinta(lambda c: [c.drawPath(el(*map(float, proj(q, (x0 + R.uniform(-.5, .5), 3.5, R.uniform(.2, 1.2)))[0]), 5, 9), F('#A8E0FF', .8)) for x0 in (-.86, .84) for _ in range(5)]); m = plano.mots('30'); h = m[2] if len(m) > 2 else DEB['30'] + 24
    def cartes(c):
        for i, (x, l, cor) in enumerate(((285, 'HUND', '#FF8A3A'), (795, 'KATZE', '#5CE0E8'))):
            k = salta(q - h - 7 * i, .8, .45, .7) * (1 + .025 * math.sin(q * .35 + i * 3))
            if k > 0: c.save(); c.translate(x, 1440); c.scale(k, k); g = ret(-205, -78, 205, 78, 32); c.drawPath(g, S(24, '#0C0610')); c.drawPath(g, F('#221430')); c.drawPath(g, S(10, cor)); letra(c, l, 0, 0, 92, cor, '#0C0610', .12, larg=350); c.restore()
    q >= h and Q.pinta(cartes)
for _n in IDS: globals()['S' + _n] = (lambda n: lambda Q, q: globals()['s' + n](Q, q, q - DEB[n], FINP[n] - DEB[n]))(_n)
