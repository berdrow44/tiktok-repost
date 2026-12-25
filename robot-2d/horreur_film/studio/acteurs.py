# acteurs.py : les personnages 2D, le liquide violet, les bulles, le feu. Repris du film « Le mot ». Ne pas modifier.
from ajuda import *
from ator25 import Ator2 as Ator, parede
from ator import mola, sprite, CTX, proj, pinta
import bonecos as B, elenco, random
from plano import arr, tire
PATRON = []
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
PARLE = [0.]; SANS = [0]
def boca(c, t, x, y, k=1., fala=0., lw=1.):
    if SANS[0]: return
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
def jets(c, t, n, f):
    """le violet qui gicle en arc : gouttes etirees dans leur direction"""
    if not 0 <= t < 34: return
    R = random.Random(11 + n)
    for i in range(n):
        d = R.randint(0, 9); u = (t - d) / 24.; s = R.choice((-1, 1)); a = -math.pi / 2 + s * R.uniform(.65, 1.45); v = R.uniform(1.0, 3.0) * f; r = R.uniform(.018, .060); x0 = s * R.uniform(.12, .34)
        if not 0 <= u < .95: continue
        x = x0 + v * math.cos(a) * u; y = .10 + v * math.sin(a) * u + 3.4 * u * u; vx, vy = v * math.cos(a), v * math.sin(a) + 6.8 * u; w = math.hypot(vx, vy) + 1e-6; l = min(.16, .035 * w); r *= 1 - .5 * u; c.drawLine(x, y, x - vx / w * l, y - vy / w * l, S(r * 2 + .026, NUIT)); c.drawLine(x, y, x - vx / w * l, y - vy / w * l, S(r * 2, VIO)); c.drawPath(el(x - r * .3, y - r * .3, r * .3, r * .3), F(VIO2))
_cab = B.cabeca
def cabeca(c, ch, p):
    q = p.q or 0; PARLE[0] = next(((.9, .3, .7, .1, .8, .45)[(q - a) // 3 % 6] for a, b in PATRON if a <= q < b), 0.) if ch.patron else 0.; ARR = arr(ch.nom, q) if ch.arrache and ch.nom else 99999; coupe = q >= ARR and not p.costas; t = q - ARR
    if ch.casque:
        c.save(); c.rotate(p.ang or 0); h = cur([(-.50, -.18), (-.40, -.46), (0, -.56), (.40, -.46), (.50, -.18), (.57, .20), (.60, .44), (.44, .50), (.30, .40), (0, .34), (-.30, .40), (-.44, .50), (-.60, .44), (-.57, .20)], True); c.drawPath(h, F('#7A3A22', 1, gl((-.5, -.4), (.5, .5), ['#A8583A', '#7A3A22', '#3E1A14']))); c.drawPath(h, S(E)); [c.drawPath(cur([(s * .53, .16), (s * .545, .30), (s * .50, .43)]), S(.016, '#3E1A14')) for s in (-1, 1)]; c.restore()
    e = tire(q, ARR)
    if e > .01:                                                             # avant de lacher : ca s'etire, ca craque, ca coule
        d = .40 * e; c.save(); c.rotate(p.ang or 0); tr = .010 * math.sin(q * 2.9) * (1 + e); g = cur([(-.40, .02), (-.36, .22 + d * .7), (-.22, .36 + d), (.22, .36 + d), (.36, .22 + d * .7), (.40, .02)], True); c.drawPath(g, F('#4A1470', 1, gr((0, .15 + d * .5), .42, ['#1C0630', '#4A1470', '#7E2CC0'], [0, .6, 1]))); c.drawPath(g, S(.036, NUIT)); L = [(0, .10), (.02, .20 + d * .5), (.04 + tr, .26 + d * .95)]; c.drawPath(cur(L), S(.20, NUIT)); c.drawPath(cur(L), S(.15, '#E05A9A')); c.drawPath(cur(L), S(.018, '#A82E6C', .8))
        SANS[0] = 1; haut = [(-.9, -1.4), (-.9, .02)] + DENT + [(.9, .02), (.9, -1.4)]; bas_ = [(-.9, 1.6), (-.9, .02)] + DENT + [(.9, .02), (.9, 1.6)]
        c.save(); c.translate(tr, d); c.clipPath(pol(bas_), doAntiAlias=True); c.save(); c.rotate(-(p.ang or 0)); _cab(c, ch, p); c.restore(); c.restore()
        c.save(); c.clipPath(pol(haut), doAntiAlias=True); c.rotate(-(p.ang or 0)); _cab(c, ch, p); c.restore(); SANS[0] = 0
        for i, (x, y) in enumerate(DENT[1:-1]):                             # les fils qui relient encore les deux bords
            if i % 2 and e > .9: continue
            w = .050 * (1 - .62 * e); xm = x * (1 - .10 * e) + .02 * math.sin(q * .8 + i); c.drawPath(cur([(x, y - .01), (xm, y + d * .5), (x + tr, y + d + .01)]), S(w + .028, NUIT)); c.drawPath(cur([(x, y - .01), (xm, y + d * .5), (x + tr, y + d + .01)]), S(w, VIO))
        for dy in (0, d): z = pol([(x + (tr if dy else 0), y + dy) for x, y in DENT[1:-1]], False); c.drawPath(z, S(.062, NUIT)); c.drawPath(z, S(.034, VIO))
        for i in range(-3, 4): u = i * .082; k = ret(u - .036, .07, u + .036, .175, .014); c.drawPath(k, F('#FFFDF4')); c.drawPath(k, S(.016)); k = ret(u - .034 + tr, .045 + d, u + .034 + tr, .135 + d, .014); c.drawPath(k, F('#FFFDF4')); c.drawPath(k, S(.016))
        for s in (-1, 1): c.drawPath(cur([(s * .44, .03), (s * .47, -.06), (s * .43, -.13 - .08 * e), (s * .46, -.20 - .10 * e)]), S(.026, NUIT)); c.drawPath(cur([(s * .44, .03), (s * .47, -.06), (s * .43, -.13 - .08 * e)]), S(.012, VIO)); c.drawLine(s * .40, .10, s * .40, .16 + .30 * e, S(.060, NUIT)); c.drawLine(s * .40, .08, s * .40, .16 + .30 * e, S(.034, VIO))
        jets(c, q - ARR + 13, 9, .55); c.restore()
    elif coupe:
        c.save(); c.rotate(p.ang or 0); g = cur([(-.36, .06), (-.27, .28), (-.12, .40), (.12, .40), (.27, .28), (.36, .06)], True); c.drawPath(g, F('#4A1470', 1, gr((0, .18), .34, ['#1C0630', '#5A1A88', '#7E2CC0'], [0, .55, 1]))); c.drawPath(g, S(.036, NUIT))
        b = .13 * math.sin(t * .42) * math.exp(-t * .02); L = [(0, .16), (.02 + b * .3, .34), (.05 + b * .8, .52), (.03 + b * 1.4, .68)]; c.drawPath(cur(L), S(.175, NUIT)); c.drawPath(cur(L), S(.125, '#E05A9A')); c.drawPath(cur(L), S(.018, '#A82E6C', .8))
        for i, x in enumerate((-.30, -.17, .16, .29)): l = (.10 + .05 * (i % 3)) * min(1, t / 9) + .05 * ((t * .05 + i * .3) % 1); c.drawLine(x, .24, x, .28 + l, S(.062, NUIT)); c.drawLine(x, .22, x, .28 + l, S(.034, VIO))
        k = pol([(-.9, -1.4)] + [(-.9, .02)] + DENT + [(.9, .02), (.9, -1.4)]); c.clipPath(k, doAntiAlias=True); c.rotate(-(p.ang or 0)); _cab(c, ch, p); c.restore()
        c.save(); c.rotate(p.ang or 0)
        for i in range(-3, 4): u = i * .082; g = ret(u - .036, .07, u + .036, .185 - .02 * abs(i) * .5, .014); c.drawPath(g, F('#FFFDF4')); c.drawPath(g, S(.016))
        d = pol(DENT[1:-1], False); c.drawPath(d, S(.072, NUIT)); c.drawPath(d, S(.040, VIO)); [c.drawPath(el(x, y, .016, .010), F(VIO2)) for x, y in DENT[2:-2:3]]
        for x, y, r in ((-.30, -.06, .040), (-.38, -.14, .022), (.26, .0, .034), (.36, -.08, .026), (.05, .03, .022), (-.12, -.20, .018)): c.drawPath(el(x, y, r, r * 1.1), F(VIO))
        jets(c, t, 34, 1.); c.restore()
    else: _cab(c, ch, p)
    if ch.casque: c.save(); c.rotate(p.ang or 0); (None if coupe else [c.drawPath(el(s * .31 + (p.vira or 0), .165, .060, .034), F('#FF8AA0', .55)) for s in (-1, 1)]); casque(c, p); c.restore()
B.cabeca = cabeca
def morceau(c, s, q, ARR):
    """la machoire, dans sa main droite"""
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
def texte(c, s, x, y, t, cor, contour=0, larg=None):
    ft = skia.Font(fonte(), t); w = ft.measureText(s)
    if larg and w > larg: ft = skia.Font(fonte(), t * larg / w); w = larg
    b = skia.TextBlob.MakeFromString(s, ft); contour and c.drawTextBlob(b, x - w / 2, y, S(contour, '#0C0610')); c.drawTextBlob(b, x - w / 2, y, F(cor))
def flamme(c, t, sem, s=1.):
    """une flamme de dessin anime : trois couches, contour epais"""
    for k, (cor, e) in enumerate((('#3A0C1C', 1.10), ('#FF5A1E', 1.), ('#FFB02A', .68), ('#FFF0A0', .36))):
        P = [(-.62 * e, 0)]
        for i in range(7): u = -.52 + i * .1735; h = (.62 + .55 * (1 - abs(u) * 1.6)) * (1.15 if i % 2 else .52) * (1 + .22 * math.sin(t * .55 + i * 2.1 + sem)); P.append((u * e + .05 * math.sin(t * .4 + i + sem), -h * e * 1.5))
        P.append((.62 * e, 0)); c.save(); c.translate(0, -.02 * k); c.drawPath(cur(P, True, .8), F(cor)); c.restore()
def fumee(c, t, sem, n=11, cor=('#1E1424', '#4A2A3C', '#7A3E46')):
    R = random.Random(sem)
    for i in range(n):
        u = ((t * .006 + i / n) % 1); r = .28 + u * 1.0; x = math.sin(i * 2.4 + sem) * .28 + u * u * 1.7; y = -.5 - u * 6.4; a = min(1, u * 6) * (1 - u) ** .7 * .86; c.drawPath(el(x, y, r, r * .92), F(cor[0], a)); c.drawPath(el(x - r * .18, y + r * .16, r * .70, r * .64), F(cor[1], a * .8)); c.drawPath(el(x - r * .26, y + r * .34, r * .38, r * .30), F(cor[2], a * (1 - u) * .8))
def feu(Q, q, x, y, z, t, sem):
    if abs(y - 0) < .1 or CTX['cam'](q)[0][1] > y - 1.5: return
    sprite(Q, q, (x, y + .9, z), t, lambda c: fumee(c, q + sem * 37, sem), (-3, 4, -8.5, .6), sombra=0, vol=False); sprite(Q, q, (x, y - .75, z - .1), t, lambda c: flamme(c, q * 1.3, sem), (-1, 1, -2.6, .2), sombra=0, vol=False)
    p, d, f = proj(q, (x, y - .8, z + t * .7)); Q.brilho(float(p[0]), float(p[1]), f / d * t * 1.5, '#FF7A28', .40 + .08 * math.sin(q * .9 + sem))
