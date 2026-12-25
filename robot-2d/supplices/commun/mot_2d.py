# cena2d.py : les personnages 2D, le sang violet, les bulles censurees et les mains du joueur.
from ajuda import *
from ator25 import Ator2 as Ator, parede
from ator import mola
import bonecos as B, elenco, plano, random
from defauts import ARR, BIPS, BIPE, BOCA, NOIR, CHOIX, FIN, PATRON
VIO, VIO2, NUIT = '#A63CF0', '#D48CFF', '#34104E'       # sang violet : base, reflet, contour
JAUNE = ('#FFE07A', '#F8BE30', '#D8921C', '#8A560E')
# ---------------------------------------------------------------- personnages
cheveux = dict(chapeu=None, bigode=None)
def pull(*c, **k): return lambda *a: B.simples(*a, cor=c, bolso=False, botoes=None, **k)
EL['collegue'] = D(EL['moderna'], cab='#7A3A22', cab2='#4A2014', roupa=lambda *a: B.vestido(*a, cor=JAUNE), w=(.23, .33), topo=-.25, casque=1, arrache=1)
for n, cab, cab2, r, w, h in (('eq1', '#2E2428', '#1C1418', pull('#5CC8F0', '#2A94D0', '#1E6EA4', '#124466'), (.25, .32), .94), ('eq2', '#D8702E', '#A04A1A', pull('#6CD88A', '#36A85A', '#267E42', '#14502A'), (.24, .33), .90),
                              ('eq3', '#C9C4CC', '#9A949E', lambda *a: B.terno(*a, cor=('#F2606A', '#D8303E', '#B02232', '#6A1220')), (.27, .37), 1.0), ('eq4', '#E8C068', '#B08A38', pull('#FF9A5A', '#F0702C', '#C0501A', '#7A2E0C'), (.23, .30), .88),
                              ('eq5', '#5A3E2C', '#38261A', lambda *a: B.terno(*a), (.26, .34), .98)):
    EL[n] = D(EL['marrom'], cab=cab, cab2=cab2, roupa=r, w=w, h=h, topo=-.27, **cheveux)
EL['eq3'] = D(EL['eq3'], patron=1)
FIGE = dict(o='anel', b='enorme', s=(-.075, -14), pu=.013)          # le regard vide et le sourire beaucoup trop large
# ---------------------------------------------------------------- bouche geante
_boca = B.boca
PARLE = [0.]
def boca(c, t, x, y, k=1., fala=0., lw=1.):
    if t != 'enorme': return _boca(c, t, x, y, k, fala, lw)
    fala = max(fala, PARLE[0]); T = '#2E2028'; w, a = .345, .035 + .15 * fala; c.save(); c.translate(x, y - .012); c.scale(k, k); p = skia.Path(); p.moveTo(-w, -.105); p.cubicTo(-w * .62, .02 - a * .2, w * .62, .02 - a * .2, w, -.105); p.cubicTo(w * .80, .115 + a, -w * .80, .115 + a, -w, -.105); p.close(); c.drawPath(p, F('#3A1024')); c.save(); c.clipPath(p, doAntiAlias=True)
    for s, dy in ((-1, 0), (1, a * 1.1)):               # deux rangees de dents
        for i in range(-6, 7): u = i * .052; yb = -.105 + (1 - (u / w) ** 2) * .105; y0 = yb - .02 if s < 0 else yb + .040 + dy; g = ret(u - .0235, y0, u + .0235, y0 + (.062 if s < 0 else .09), .010); c.drawPath(g, F('#FFFDF4')); c.drawPath(g, S(.008, '#8A7080'))
    c.restore(); c.drawPath(p, S(.024, T)); [c.drawPath(cur([(s * (w + .012), -.150), (s * (w + .030), -.108), (s * (w + .004), -.070)]), S(.018, T)) for s in (-1, 1)]; c.restore()
B.boca = boca
# ---------------------------------------------------------------- casque audio et machoire arrachee
def casque(c, p):
    c.drawPath(cur([(-.495, .02), (-.50, -.24), (-.33, -.49), (0, -.585), (.33, -.49), (.50, -.24), (.495, .02)]), S(.105)); c.drawPath(cur([(-.495, .02), (-.50, -.24), (-.33, -.49), (0, -.585), (.33, -.49), (.50, -.24), (.495, .02)]), S(.060, '#3A3A52')); c.drawPath(cur([(-.40, -.40), (-.22, -.545), (0, -.590)]), S(.014, '#B8B8D8', .8))
    for s in (-1, 1): g = ret(s * .515 - .085, -.135, s * .515 + .085, .185, .075); c.drawPath(g, F('#FF4A5A', 1, gl((s * .515 - .08, -.1), (s * .515 + .08, .15), ['#FF8A8A', '#F03A4C', '#9A1A34']))); c.drawPath(g, S(.040)); c.drawPath(ret(s * .515 - .035, -.07, s * .515 + .035, .12, .03), S(.016, '#7A1028'))
DENT = [(-.52, .02), (-.43, .10), (-.36, .075), (-.29, .135), (-.21, .105), (-.13, .150), (-.05, .115), (.03, .155), (.11, .110), (.19, .145), (.27, .095), (.35, .125), (.43, .070), (.52, .02)]   # ligne de dechirure
_cab = B.cabeca
def cabeca(c, ch, p):
    q = p.q or 0; PARLE[0] = next(((.9, .3, .7, .1, .8, .45)[(q - a) // 3 % 6] for a, b in PATRON if a <= q < b), 0.) if ch.patron else 0.; coupe = ch.arrache and q >= ARR; t = q - ARR
    if ch.casque:
        c.save(); c.rotate(p.ang or 0); h = cur([(-.50, -.18), (-.40, -.46), (0, -.56), (.40, -.46), (.50, -.18), (.57, .20), (.60, .44), (.44, .50), (.30, .40), (0, .34), (-.30, .40), (-.44, .50), (-.60, .44), (-.57, .20)], True); c.drawPath(h, F('#7A3A22', 1, gl((-.5, -.4), (.5, .5), ['#A8583A', '#7A3A22', '#3E1A14']))); c.drawPath(h, S(E)); [c.drawPath(cur([(s * .53, .16), (s * .545, .30), (s * .50, .43)]), S(.016, '#3E1A14')) for s in (-1, 1)]; c.restore()
    if coupe:
        c.save(); c.rotate(p.ang or 0); g = cur([(-.36, .06), (-.27, .28), (-.12, .40), (.12, .40), (.27, .28), (.36, .06)], True); c.drawPath(g, F('#4A1470', 1, gr((0, .18), .34, ['#1C0630', '#5A1A88', '#7E2CC0'], [0, .55, 1]))); c.drawPath(g, S(.036, NUIT))
        b = .13 * math.sin(t * .42) * math.exp(-t * .02); L = [(0, .16), (.02 + b * .3, .34), (.05 + b * .8, .52), (.03 + b * 1.4, .68)]; c.drawPath(cur(L), S(.175, NUIT)); c.drawPath(cur(L), S(.125, '#E05A9A')); c.drawPath(cur(L), S(.018, '#A82E6C', .8))
        for i, x in enumerate((-.30, -.17, .16, .29)): l = (.10 + .05 * (i % 3)) * min(1, t / 9) + .05 * ((t * .05 + i * .3) % 1); c.drawLine(x, .24, x, .28 + l, S(.062, NUIT)); c.drawLine(x, .22, x, .28 + l, S(.034, VIO))
        k = pol([(-.9, -1.4)] + [(-.9, .02)] + DENT + [(.9, .02), (.9, -1.4)]); c.clipPath(k, doAntiAlias=True); c.rotate(-(p.ang or 0)); _cab(c, ch, p); c.restore()
        c.save(); c.rotate(p.ang or 0)
        for i in range(-3, 4): u = i * .082; g = ret(u - .036, .07, u + .036, .185 - .02 * abs(i) * .5, .014); c.drawPath(g, F('#FFFDF4')); c.drawPath(g, S(.016))
        d = pol(DENT[1:-1], False); c.drawPath(d, S(.072, NUIT)); c.drawPath(d, S(.040, VIO)); [c.drawPath(el(x, y, .016, .010), F(VIO2)) for x, y in DENT[2:-2:3]]
        for x, y, r in ((-.30, -.06, .040), (-.38, -.14, .022), (.26, .0, .034), (.36, -.08, .026), (.05, .03, .022), (-.12, -.20, .018)): c.drawPath(el(x, y, r, r * 1.1), F(VIO))
        c.restore()
    else: _cab(c, ch, p)
    if ch.casque: c.save(); c.rotate(p.ang or 0); (None if coupe else [c.drawPath(el(s * .31 + (p.vira or 0), .165, .060, .034), F('#FF8AA0', .55)) for s in (-1, 1)]); casque(c, p); c.restore()
B.cabeca = cabeca
def morceau(c, s, q):
    """la machoire, dans sa main droite"""
    if q < 200:
        x, y = s.J['D']; c.save(); c.translate(x + .06, y - .16); c.rotate(7 + 2 * math.sin(q * .2)); g = ret(-.23, -.30, .23, .30, .015); c.drawPath(g, F('#FFFDF6')); c.drawPath(g, S(.032)); [c.drawLine(-.16, v, .16 if i % 2 else .10, v, S(.016, '#B8B0C4')) for i, v in enumerate((-.22, -.16, .12, .18, .24))]; R = random.Random(q // 3)
        for i in range(8):
            for j in range(3): c.drawRect(skia.Rect.MakeLTRB(-.18 + i * .045, -.09 + j * .045, -.134 + i * .045, -.044 + j * .045), F(R.choice(('#2A1030', '#B02A44', '#FF5A6A', '#6A1830', '#FFB0B0'))))
        c.restore()
    if q < ARR: return
    x, y = s.J['D']; t = q - ARR; c.save(); c.translate(x + .02, y - .10); c.rotate(28 + 26 * math.exp(-t * .10) * math.sin(t * .7)); c.scale(.86, .86); g = pol([(a, b - .10) for a, b in DENT[1:-1]] + [(.40, .10), (.27, .25), (.10, .315), (-.10, .315), (-.27, .25), (-.40, .10)]); c.drawPath(g, F('#FBF7F5', 1, gl((-.4, 0), (.4, .3), ['#FFFFFF', '#F4ECF0', '#CDB8DC']))); c.drawPath(g, S(E))
    [(c.drawPath(ret(u - .034, -.075, u + .034, .035, .014), F('#FFFDF4')), c.drawPath(ret(u - .034, -.075, u + .034, .035, .014), S(.016))) for u in np.arange(-.24, .25, .08)]
    d = pol([(a, b - .07) for a, b in DENT[1:-1]], False); c.drawPath(d, S(.080, NUIT)); c.drawPath(d, S(.048, VIO)); [c.drawLine(u, .02, u, .02 + l * min(1, t / 8), S(.036, VIO)) for u, l in ((-.30, .20), (-.05, .13), (.20, .24))]; c.restore()
# ---------------------------------------------------------------- sang violet
def tache(c, x, y, r, sem=0, k=1., n=17):
    """une eclaboussure en etoile, bords ronds, reflet mouille"""
    R = random.Random(sem); P = []
    for i in range(n * 2): a = math.pi * i / n + R.uniform(-.06, .06); d = r * (R.uniform(.50, .64) if i % 2 else R.choice((.78, .95, 1.25, 1.55))) * k; P.append((x + d * math.cos(a), y + d * math.sin(a) * .94))
    g = cur(P, True, .85); c.drawPath(g, S(r * .13, NUIT)); c.drawPath(g, F(VIO, 1, gr((x - r * .2, y - r * .25), r * 1.2, ['#C45CFF', VIO, '#7A20C0'], [0, .55, 1])))
    for i in range(9): a = R.uniform(0, 6.28); d = r * R.uniform(1.35, 2.3) * k; e = r * R.uniform(.05, .15); c.drawPath(el(x + d * math.cos(a), y + d * math.sin(a), e, e), F(VIO)); c.drawPath(el(x + d * math.cos(a), y + d * math.sin(a), e, e), S(r * .05, NUIT))
    c.drawPath(cur([(x - r * .42, y - r * .10), (x - r * .32, y - r * .33), (x - r * .08, y - r * .42)]), S(r * .085, '#F2DCFF', .9))
TACHES = [(4, -.40, -.27, .150, 3), (3, .47, .22, .120, 5), (5, .56, -.30, .110, 8), (6, -.62, .24, .090, 11), (8, .14, -.46, .060, 17), (12, -.16, .40, .055, 21)]
def vitre(Q, q):
    def reflets(c):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-1.02, -.64, 1.02, .64))
        for x, w, a in ((-.72, .20, .10), (-.44, .05, .09), (.66, .28, .075)): c.drawPath(pol([(x, .7), (x + w, .7), (x + w + .62, -.7), (x + .62, -.7)]), F('#CFE8FF', a))
        c.restore()
    parede(Q, q, (0, .50, 1.70), 1., reflets, (-1.05, 1.05, -.66, .66), vol=False)
    if q < ARR + 1: return
    t = q - ARR - 1
    def sang(c):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-1.0, -.62, 1.0, .66)); R = random.Random(9)
        for t0, x, y, r, s in TACHES:
            if t < t0: continue
            k = salta(t - t0, .75, .5, .7)
            for j in range(4):                           # les coulures descendent lentement
                u = x + r * R.uniform(-.62, .62); l = r * R.uniform(.5, 1.9) * (1 - math.exp(-(t - t0) * R.uniform(.018, .045))) + r * .3; w = r * R.uniform(.12, .20); c.drawLine(u, y, u, y + r * .2 + l, S(w + .020, NUIT)); c.drawLine(u, y, u, y + r * .2 + l, S(w, VIO)); c.drawPath(el(u, y + r * .2 + l, w * .72, w * .85), F(VIO))
            tache(c, x, y, r, s, k)
        c.restore()
    parede(Q, q, (0, .50, 1.70), 1., sang, (-1.05, 1.05, -.66, .68), ks=.10, kr=.25)
def gicle(Q, q):
    """les gouttes qui volent de la bouche vers la vitre"""
    L = []; R = random.Random(2)
    for j in range(50):
        q0 = ARR - 1 + (R.randint(0, 3) if j < 30 else R.randint(4, 26)); a, v, h, d, e = R.uniform(-1.15, 1.15), R.uniform(.03, .085), R.uniform(-.02, .062), R.uniform(12, 24), R.uniform(.012, .040); a = math.copysign(.42 + abs(a) * .8, a); e = e * .95; t = q - q0
        if not 0 <= t < d: continue
        W = (math.sin(a) * v * t * .75, 1.62 - math.cos(a) * v * t * .62, 1.42 + h * t - .0022 * t * t)
        if W[1] < .53: continue
        p, z, f = proj(q, W); p2, *_ = proj(q, (W[0] - math.sin(a) * v * .28, W[1], W[2] - (h - .0044 * t) * .28)); L.append((p, p2, f / z * e))
    if L: Q.pinta(lambda c: ([c.drawLine(*map(float, a), *map(float, b), S(r * 2.1 + 9, NUIT)) for a, b, r in L], [c.drawLine(*map(float, a), *map(float, b), S(r * 2.1, VIO)) for a, b, r in L], [c.drawPath(el(float(a[0] - r * .3), float(a[1] - r * .35), r * .28, r * .22), F('#F2DCFF')) for a, b, r in L]))
# ---------------------------------------------------------------- bulles : le mot est toujours cache
def bulle(Q, q, q0, q1, P=None, xy=None, t=60, bec=(0, 1), sem=0):
    if not q0 <= q < q1: return
    k = salta(q - q0, .8, .42, .7) * min(1, (q1 - q) / 4); X, Y = xy if xy else map(float, proj(q, P)[0]); R = random.Random(sem * 97 + q // 2); w, h = t * 2.15, t * .80; X = float(np.clip(X, w + 26, 1080 - w - 26))
    def fn(c):
        c.save(); c.translate(X + 3 * math.sin(q * 1.9 + sem), Y); c.scale(k, k); c.rotate(3 * math.sin(sem * 2.1 + q * .2)); b = ret(-w, -h, w, h, h * .75); g = pol([(-t * .30 + bec[0] * t * .3, bec[1] * h * .8), (t * .30 + bec[0] * t * .3, bec[1] * h * .8), (bec[0] * t * 1.1, bec[1] * h * 1.75)])
        b = skia.Op(b, g, skia.PathOp.kUnion_PathOp); c.drawPath(b, S(t * .24, '#1A1020')); c.drawPath(b, F('#FFFFFF')); n = 13; e = t * .27                        # mosaique qui grouille
        for i in range(n):
            for j in range(4): u = (i - n / 2) * e; v = (j - 2) * e; bord = j in (0, 3) or i in (0, n - 1); g_ = R.choice((.10, .22, .35, .55, .75)) if not bord else R.choice((.45, .7, .9, 1.)); c.drawRect(skia.Rect.MakeLTRB(u, v, u + e + .6, v + e + .6), F('#%02X%02X%02X' % (int(20 + 235 * g_), int(8 + 247 * g_), int(34 + 221 * g_))))
        c.restore()
    Q.pinta(fn)
# ---------------------------------------------------------------- les acteurs
@uma
def _col():
    a = {0: dict(E=(-.42, .60), D=(.44, .45), r=8), 20: dict(cab=-5, inc=-3, D=(.52, .30)), 44: dict(cab=4, inc=2), 62: dict(E=(-.56, -.42), cab=-9, r=-8), 100: dict(E=(-.44, .55), D=(.60, .02), cab=8, r=14, inc=3), 122: dict(E=(-.66, .05), cab=-10, r=0, inc=-4, ramp=4), 146: dict(D=(.58, -.02), E=(-.46, .55), cab=9, r=12, ramp=4), 154: dict(cab=-6, r=0, fr=6, inc=3, ramp=3),
         172: dict(cab=0, inc=0, fr=0, D=(.58, .30), ramp=4), 186: dict(E=(-.44, .85), D=(.44, .85), ramp=3), 199: dict(E=(.37, .42, .17), D=(.37, .42, .17), cab=5, ramp=7), 208: dict(cab=-8, fr=9, ramp=4), 214: dict(cab=9, fr=-3, E=(.40, .46, .08), D=(.40, .46, .10), ramp=3)}
    a[ARR] = dict(D=(.86, -.42), E=(-.80, .05), cab=-10, inc=-6, fr=-6, ramp=2); a[228] = dict(cab=9, inc=5, fr=2, D=(.80, -.30), ramp=9); a[238] = dict(cab=20, inc=11, E=(-.5, .9), D=(.66, .30), ramp=9)
    return Ator('collegue', [(0, (0, 1.75, 0)), (238, (0, 1.75, 0)), (264, (.22, 1.75, -1.9))], a, [(0, 'sorri'), (60, 'neutro'), (84, 'duvida'), (120, dict(c='fala', s=(-.05, -6))), (145, 'duvida'), (152, dict(c='fala', s=(-.05, -6))), (170, 'neutro'), (179, dict(c='confuso', b='linha')), (189, FIGE), (ARR, dict(o='anel', b='o', s=(-.06, -20), pu=.016))], 0, plano.NQ, U=.62, sem=4, fala=(0, plano.NQ), sombra=0, pisca=False, frente=morceau, extra=dict(zE=2, zD=2), olhar=[(0, None), (58, (0, -.8, 1.6)), (98, (.62, 1.3, 1.30)), (120, (0, -.8, 1.6)), (144, (.62, 1.3, 1.30)), (156, (0, -.8, 1.6))])
PRES = (((-.95, 2.35), (-.02, 2.45), (.62, 2.30), (1.25, 2.45), (1.05, 3.3), (-1.35, 3.3)),
        ((-.78, 1.85), (.0, 1.62), (.70, 1.85), (1.25, 2.1), (.42, 2.5), (-.45, 2.5)),
        ((-.56, .72), (.0, .66), (.56, .72), (1.02, 1.7), (.52, 1.75), (-.98, 1.7)))
@uma
def _equipe():
    L = []; R = random.Random(5)
    for i, (n, x, y, U, q0) in enumerate((('eq1', -1.05, 3.45, .60, 262), ('eq3', -.36, 4.25, .62, 267), ('eq2', .34, 3.70, .59, 259), ('eq4', 1.06, 3.40, .58, 270), ('eq5', 1.62, 4.40, .62, 264), ('eq5', -1.72, 4.45, .61, 273))):
        r = 180 + R.uniform(-35, 35); K = {0: dict(E=(-.40, .70), D=(.40, .55), r=r)}
        for q in range(12, 240, 17): K[q + i * 3 % 11] = dict(D=(.42, R.uniform(.25, .75)), E=(-.42, R.uniform(.35, .8)), cab=R.uniform(-6, 6), inc=R.uniform(-3, 3))
        K[248] = dict(E=(-.44, .98), D=(.44, .98), cab=0, inc=0, ramp=3); K[q0] = dict(r=0 if x * 0 == 0 else 0, cab=(-1) ** i * 13, ramp=7); K[q0 + 22] = dict(cab=(-1) ** i * -6, fr=5)
        for j, (q, d) in enumerate(BIPE): K[q + 1] = dict(K.get(q + 1, {}), cab=(-1) ** (i + j) * 9, ramp=3)
        W = [(0, (x, y)), (276, (x, y)), (354, (x * .86, y - .55)), (NOIR[0], (x * .84, y - .60))]          # puis un bond a chaque coupure
        for a, S_ in zip(NOIR, PRES): W += [(a + 1, S_[i]), ((NOIR + (plano.NQ + 9,))[NOIR.index(a) + 1], S_[i])]
        C_ = [(0, 'neutro'), (q0, FIGE)]
        for k, a in enumerate(NOIR): K[a + 1] = dict(r=0, cab=((-1) ** (i + k)) * (6 + 4 * k), inc=0, fr=0, E=(-.44, .95) if k < 2 else (-.40, -.10, .2), D=(.44, .95) if k < 2 else (.40, -.10, .2), ramp=1)
        for q in range(CHOIX + 8, FIN, 26): K[q + i * 5 % 13] = dict(cab=(-1) ** (i + q // 26) * 13, ramp=9)
        L.append(Ator(n, W, K, C_, 0, plano.NQ, U=U, sem=i * 3 + 1, fala=(0, 354), sombra=0, pisca=False, anda=False, olhar=[(0, None), (q0, (0, -.6, 1.62))]))
    return L
# ---------------------------------------------------------------- vumetres et ecran
def appareils(Q, q):
    v = .35 + .25 * math.sin(q * .5) + (.45 if any(a <= q < a + d for a, d in BIPS + BIPE) else 0); R = random.Random(q // 2); al = q >= ARR
    def vu(c):
        for i in range(16):
            x = -.80 + i * .107; n = int(8 * min(1, max(.1, v + R.uniform(-.25, .2)))); [c.drawRect(skia.Rect.MakeLTRB(x - .036, .062 - j * .0165, x + .036, .073 - j * .0165), F(('#46F08A' if j < 5 else '#FFD040' if j < 7 else '#FF3A4A') if j < n else '#23243A')) for j in range(8)]
    parede(Q, q, (0, .172, 1.108), 1., vu, (-.88, .88, -.10, .10), vol=False, frente=.10)
    def onde(c):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-.27, -.17, .27, .17)); [c.drawLine(-.27, y, .27, y, S(.002, '#2A7A8A', .6)) for y in (-.11, -.055, 0, .055, .11)]
        for i in range(54): u = -.265 + i * .01; h = (.012 + .11 * v * abs(math.sin(i * 1.7 + q * .9) * math.sin(i * .31 - q * .22))); c.drawLine(u, -h, u, h, S(.0062, '#FF4A6A' if v > .7 or al else '#5CF0E0', 1, True))
        c.restore()
    parede(Q, q, (.79, .128, 1.24), 1., onde, (-.28, .28, -.18, .18), (math.cos(.32), -math.sin(.32), 0), vol=False, frente=.06)
# ---------------------------------------------------------------- mes mains (premiere personne)
@uma
def _mains():
    G = {0: (318, 1690, .1), 18: (330, 1650, .1), 34: (330, 1720, .1), 58: (280, 1760, .7), 74: (240, 1620, 1.), 112: (270, 1790, .6), 150: (240, 1850, .5), 168: (250, 1640, 1.), 190: (270, 1800, .8), 214: (240, 1880, .7), ARR + 3: (150, 1330, 1.), 236: (180, 1470, 1.), 262: (230, 1800, .8), 300: (190, 1720, 1.), 353: (170, 1660, 1.), 380: (210, 1760, .8), 440: (230, 1800, .6), 478: (180, 1640, 1.), 510: (230, 1790, .7), 546: (130, 1420, 1.), 566: (270, 1640, .9), 650: (285, 1625, .9), 759: (270, 1600, 1.)}
    M = {0: (770, 1700, .1), 14: (750, 1640, .1), 30: (760, 1700, .1), 58: (850, 1740, .7), 78: (840, 1600, 1.), 112: (820, 1800, .6), 150: (830, 1860, .5), 168: (830, 1620, 1.), 190: (820, 1810, .8), 214: (850, 1890, .7), ARR + 4: (935, 1310, 1.), 236: (900, 1450, 1.), 262: (850, 1790, .8), 300: (900, 1720, 1.), 353: (915, 1650, 1.), 380: (870, 1770, .8), 440: (850, 1800, .6), 478: (900, 1640, 1.), 510: (850, 1790, .7), 546: (950, 1420, 1.), 594: (745, 1640, .9), 650: (735, 1625, .9), 759: (745, 1600, 1.)}
    return [mola(np.array([[np.interp(q, sorted(K), [K[k][j] for k in sorted(K)]) for j in range(3)] for q in range(plano.NQ + 2)]), f=2.6, z=.55, r=-.3) for K in (G, M)]
def mains(Q, q):
    G, M = _mains(); u = 1560.; tr = 4 + 9 * max(0, (q - 620) / 110) if q >= CHOIX else (0 if q < 186 else 5 if q < ARR else 11)
    def fn(c):
        c.save(); c.scale(u, u)
        for s, X in ((-1, G[q]), (1, M[q])):
            x = X[0] + tr * math.sin(q * 2.3 + s); y = X[1] + tr * math.sin(q * 3.1 + s * 2); a = float(np.clip(X[2], 0, 1)); ax = 540 + s * (430 + .25 * abs(x - 540)); ay = 2230.; jx, jy = (x + ax) / 2 + s * 40, (y + ay) / 2 + 30
            B.membro(c, (ax / u, ay / u), (x / u, y / u), w=.062, mao=.060, joelho=(jx / u, jy / u), ab=a, manga='#1E9C8C')
        c.restore()
    B.LUZ[0] = (-.3, -.9); Q.pinta(fn); r = .5 + .5 * math.sin(q * .42) if q >= ARR else 0.; Q.top[..., :3] *= np.array([.93, .80 - .28 * r, .90 - .30 * r], np.float32)
# ---------------------------------------------------------------- la scene
def A(Q, q):
    q < 150 and appareils(Q, q); e = _equipe(); c = _col(); c.treme = 0. if q < 200 else 1.3 if q < ARR else .6
    pinta(Q, q, e if q > 266 else e + [c]); 
    if ARR - 1 <= q <= ARR + 52: gicle(Q, q)
    vitre(Q, q)
    p, z, f = proj(q, (0, .33, 2.66)); Q.brilho(float(p[0]), float(p[1]), f / z * .42, '#FF2A3C', .30 + .10 * math.sin(q * .3), f / z * .22)
    if q >= ARR:                                         # alarme rouge
        r = .5 + .5 * math.sin((q - ARR) * .42 + 1.2); Q.a *= np.array([1. + .10 * r, 1 - .42 * r, 1 - .30 * r], np.float32)
        if q < ARR + 3: Q.a = Q.a * .45 + rgb('#D48CFF') * .55
    mains(Q, q)
    n = next((q - a for a in NOIR if a <= q < a + 9), None)
    if n is not None: k = (.10, .03, .03, .55, .12, .85, .30, 1., .7)[n]; Q.a *= k; Q.top[..., :3] *= k
    if q >= CHOIX - 2: choix(Q, q)
    bulle(Q, q, 8, 50, xy=(770, 610), t=74, bec=(-1.2, 1), sem=1)
    bulle(Q, q, BIPS[0][0], 196, xy=(300, 560), t=82, bec=(1.3, 1), sem=2)
    for i, k in enumerate((0, 3, 1, 2, 4)):
        a = e[k]; w = a.W[int(np.clip(q - a.q0, 0, a.n - 1))]; bulle(Q, q, BIPE[0][0] + i * 2, 330 + i * 2, P=(w[0], w[1], 2.10 + .16 * (i % 2)), t=44, bec=(0, 1), sem=i + 20)
    if not __import__('os').environ.get('SANS_TEXTE'): sous_titres(Q, q)
# ---------------------------------------------------------------- le choix de fin
CARTES = [(CHOIX, 275, 'A', ('RESTER',), ('La vitre', 'va céder.'), '#FF4256'), (CHOIX + 32, 733, 'B', ('SORTIR',), ('Toute la ville', "t'attend."), '#5CF0E0')]
def texte(c, s, x, y, t, cor, contour=0, larg=None):
    ft = skia.Font(fonte(), t); w = ft.measureText(s)
    if larg and w > larg: ft = skia.Font(fonte(), t * larg / w); w = larg
    b = skia.TextBlob.MakeFromString(s, ft); contour and c.drawTextBlob(b, x - w / 2, y, S(contour, '#0C0610')); c.drawTextBlob(b, x - w / 2, y, F(cor))
def choix(Q, q):
    if q >= FIN:                                         # noir : a toi de repondre
        Q.a *= 0; Q.top[..., :] = 0; Q.top[..., 3] = 1
        if q >= FIN + 5: k = salta(q - FIN - 5, .75, .5, .7); Q.pinta(lambda c: (c.save(), c.translate(540, 960), c.scale(k, k), texte(c, 'A', -330, 60, 300, '#FF4256'), texte(c, 'ou', -115, 40, 110, '#FFFFFF'), texte(c, 'B ?', 215, 60, 300, '#5CF0E0'), c.restore()))
        return
    def fn(c):
        for q0, x, l, a, b, cor in CARTES:
            if q < q0: continue
            k = salta(q - q0, .8, .45, .7) * (1 + .02 * math.sin((q - q0) * .35)); c.save(); c.translate(x, 1215); c.scale(k, k); g = ret(-218, -190, 218, 205, 36); c.drawPath(g, S(24, '#0C0610')); c.drawPath(g, F('#221430', .97)); c.drawPath(g, S(9, cor))
            c.drawPath(el(0, -190, 68, 68), F('#0C0610')); c.drawPath(el(0, -190, 58, 58), F(cor)); texte(c, l, 0, -160, 84, '#160A20')
            for n, s_ in enumerate(a): texte(c, s_, 0, (-52 if len(a) > 1 else -15) + n * 74, 72, '#FFFFFF', 0, 392)
            for n, s_ in enumerate(b): texte(c, s_, 0, 108 + n * 58, 54, cor, 0, 392)
            c.restore()
        for i, q0 in enumerate((646, 676, 706)):           # 3, 2, 1
            if q0 <= q < q0 + 30 + 2 * (i == 2): k = salta(q - q0, .7, .5, .7); c.save(); c.translate(540, 520); c.scale(k, k); texte(c, str(3 - i), 0, 90, 260, '#FFFFFF', 34); c.restore()
    Q.pinta(fn)
# ---------------------------------------------------------------- sous-titres : blanc, dernier mot en rouge
MOTS = [(3, 14, 'Ce', 'mot'), (14, 28, 'tue tous', 'ceux'), (28, 54, "qui l'", 'entendent'), (57, 77, '', 'Surtout,'), (77, 91, 'ne lis', 'pas'), (91, 118, 'le mot sur', 'ta feuille.'), (118, 132, '', 'Hein ?'), (132, 151, 'Quel', 'mot ?'), (308, 344, 'Je', 'démissionne.')]
def sous_titres(Q, q):
    x = next((m for m in MOTS if m[0] <= q < m[1]), None)
    if not x: return
    ft = skia.Font(fonte(), 78); a = x[2] + ('' if x[2].endswith("'") or not x[2] else ' '); wa, wb = ft.measureText(a), ft.measureText(x[3]); k = min(1, 940 / (wa + wb)) * salta(q - x[0] + 1, .22, .55, .9)
    def fn(c): c.save(); c.translate(540, 1395); c.scale(k, k); u = -(wa + wb) / 2; [(c.drawTextBlob(skia.TextBlob.MakeFromString(s_, ft), u_, 0, p_)) for p1 in (0, 1) for s_, u_, cr in ((a, u, '#FFFFFF'), (x[3], u + wa, '#FF4256')) if s_ for p_ in ([S(17, '#0C0610')] if p1 == 0 else [F(cr)])]; c.restore()
    Q.pinta(fn)
