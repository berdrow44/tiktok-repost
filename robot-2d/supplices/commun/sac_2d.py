# cena2d.py : la victime, le bourreau cagoule, la foule qui sourit, le chien, le chat et le sac
import importlib.util
from ajuda import *
import mot_2d as M; B = M.B
from ator25 import Ator2 as Ator
import plano, random
from defauts import NQ, COUPS, CHIEN, CHAT, CHUTE
VIO, NUIT = M.VIO, M.NUIT
def tun(*c, **k): return lambda *a: B.simples(*a, cor=c, bolso=False, **dict(dict(botoes=None, cinto='#5A3A26'), **k))
EL['toi'] = D(EL['marrom'], cab='#8A4A26', cab2='#5E3018', roupa=tun('#8AD0C0', '#4AA898', '#2E7E74', '#1A5048'), w=(.25, .33), h=.92, topo=-.27, chapeu=None, bigode=None)
EL['bour'] = D(EL['marrom'], cab='#1C1824', cab2='#0E0C14', roupa=tun('#B84858', '#8A2438', '#5E1428', '#380A18', cinto='#D8A040'), w=(.34, .44), h=1.02, topo=None, chapeu=None, bigode=None, cagoule=1)
for n, cab, c, hat, base in (('v1', '#D8702E', ('#7AB0E8', '#4A80C0', '#345E92', '#203C62'), 'aba', 'marrom'), ('v2', '#C9C4CC', ('#E8B060', '#C08030', '#8E5C20', '#5A3812'), 'plana2', 'marrom'), ('v3', '#6A4A34', ('#8AC078', '#5A9048', '#3E6A32', '#26441E'), 'cocom', 'marrom'), ('v4', '#E8C068', None, 'touca', 'roxa'), ('v5', '#8A5C3A', ('#C87878', '#9A4848', '#723232', '#481C1C'), 'plana2', 'marrom')):
    EL[n] = D(EL[base], cab=cab, chapeu=hat, bigode=None); c and EL[n].update(roupa=tun(*c), w=(.25, .33), h=.92)
_cab = B.cabeca
def cabeca(c, ch, p):
    _cab(c, ch, p)
    if not ch.cagoule or p.costas: return
    v = p.vira or 0; c.save(); c.rotate(p.ang or 0)      # la cagoule pointue : seuls les yeux et le sourire sortent
    g = cur([(-.52, .02), (-.44, -.34), (-.16, -.62), (.10 + v, -.98), (.20, -.60), (.44, -.34), (.52, .02), (.50, .34), (.30, .62), (0, .56), (-.30, .62), (-.50, .34)], True, .8); t = skia.Path(); [t.addPath(el(s * .175 + v, -.02, .125, .115)) for s in (-1, 1)]; t.addPath(ret(-.30 + v, .16, .30 + v, .36, .10)); g = skia.Op(g, t, skia.PathOp.kDifference_PathOp)
    c.drawPath(g, F('#2A2434', 1, gl((-.5, -.8), (.5, .6), ['#4E4662', '#2A2434', '#120E1A']))); c.drawPath(g, S(.040)); c.drawPath(cur([(-.30, -.40), (-.12, -.56), (.02, -.76)]), S(.022, '#8A80A8', .8)); c.restore()
B.cabeca = cabeca
# ---------------------------------------------------------------- betes : origine aux pattes, regardent vers +x
def griffes(c, x, y, a, k=1., cor='#FFFDF4'): c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); [(c.drawPath(pol([(.02, i * .055 - .022), (.17, i * .06), (.02, i * .055 + .022)]), F(cor)), c.drawPath(pol([(.02, i * .055 - .022), (.17, i * .06), (.02, i * .055 + .022)]), S(.016))) for i in (-1, 0, 1)]; c.restore()
def dents(c, x0, x1, y, h, n):
    w = (x1 - x0) / n
    for i in range(n): l = h * (1.7 if i == n - 2 else 1); q = pol([(x0 + i * w, y), (x0 + (i + 1) * w, y), (x0 + (i + .5) * w, y + l)]); c.drawPath(q, F('#FFFDF4')); c.drawPath(q, S(.012))
def tete_chien(c, ab=.5, t=0.):
    a = 6 + 24 * ab; O = ('#A8683C', '#7A4526', '#4A2614')
    for s, x in ((1, -.12), (-1, -.30)): c.save(); c.translate(x, -.24); c.rotate(-24 - 14 * ab + 6 * math.sin(t * 9 + x)); g = cur([(-.10, .06), (-.16, -.20), (-.02, -.38), (.10, -.16), (.10, .06)], True); c.drawPath(g, F(O[2 if s < 0 else 1])); c.drawPath(g, S(.040)); c.restore()
    c.save(); c.translate(.02, .10); c.rotate(a); g = cur([(-.12, -.06), (.30, -.02), (.60, .02), (.60, .12), (.26, .20), (-.14, .16)], True, .8); c.drawPath(g, F(O[1])); c.drawPath(g, S(.040)); c.drawPath(cur([(.08, .0), (.34, .02), (.52, .05)]), S(.075, '#E0607A')); c.save(); c.scale(1, -1); dents(c, .12, .56, .01, .085, 6); c.restore(); c.restore()
    g = el(-.08, -.02, .36, .33); c.drawPath(g, F(O[0], 1, gr((-.18, -.14), .6, ['#D89058', O[0], O[1]], [0, .5, 1]))); c.drawPath(g, S(.044)); c.save(); c.rotate(-a * .35); dents(c, .16, .66, .055, .10, 6)
    g = cur([(.06, -.18), (.40, -.16), (.68, -.12), (.72, .0), (.62, .075), (.10, .10)], True, .8); c.drawPath(g, F(O[0], 1, gl((0, -.18), (0, .1), ['#E0A068', O[0]]))); c.drawPath(g, S(.040)); c.drawPath(el(.70, -.10, .075, .060), F('#181018')); c.drawPath(el(.68, -.12, .022, .014), F('#FFFFFF')); [c.drawPath(cur([(x, -.155), (x + .03, -.10), (x, -.05)]), S(.018, O[2])) for x in (.40, .50)]; c.restore()
    c.drawPath(el(.06, -.14, .095, .085), F('#FFF6D8')); c.drawPath(el(.06, -.14, .095, .085), S(.026)); c.drawPath(el(.085, -.13, .030, .034), F('#C01838')); c.drawLine(-.08, -.27, .19, -.17, S(.060))
def chien(c, t, ab=.5, corps=True):
    O = ('#A8683C', '#7A4526', '#4A2614')
    if corps:
        w = 12 * math.sin(t * 16); c.save(); c.translate(-.78, -.78); c.rotate(w - 40); g = cur([(.06, .06), (-.20, -.10), (-.46, -.32), (-.24, -.24), (.06, -.10)], True); c.drawPath(g, F(O[1])); c.drawPath(g, S(.040)); c.restore()
        for x, l, d in ((-.60, .52, 1), (.34, .54, 1), (-.44, .58, 0), (.48, .60, 0)): r = .05 * math.sin(t * 14 + x * 9); [c.drawPath(cur([(x, -.52), (x + .03, -.24), (x + r, -.04), (x + r + .13, -.02)]), S(k, cr)) for k, cr in ((.20, TR), (.125, O[2 if d else 1]))]
        g = cur([(-.84, -.70), (-.60, -.98), (.10, -.96), (.52, -1.10), (.66, -.76), (.40, -.42), (-.20, -.42), (-.70, -.44)], True, .9); c.drawPath(g, F(O[0], 1, gl((0, -1.), (0, -.4), ['#D89058', O[0], O[1]]))); c.drawPath(g, S(.046)); [c.drawPath(pol([(x, -.98 + .02 * i), (x + .06, -1.10), (x + .12, -.98)]), F(O[2])) for i, x in enumerate((-.42, -.24, -.06, .12))]
    c.save(); c.translate(.62, -1.14); c.rotate(-8 + 8 * math.sin(t * 13)); c.drawPath(cur([(-.30, .16), (-.18, .34), (.06, .34)]), S(.12)); c.drawPath(cur([(-.30, .16), (-.18, .34), (.06, .34)]), S(.070, '#D83848')); tete_chien(c, ab, t); c.restore()
def tete_chat(c, ab=.6, t=0.):
    O = ('#F49A3C', '#D0701E', '#8A420E')
    for s in (-1, 1): g = pol([(s * .34, -.10), (s * .37, -.52), (s * .08, -.30)]); c.drawPath(g, F(O[0])); c.drawPath(g, S(.040)); c.drawPath(pol([(s * .30, -.20), (s * .33, -.42), (s * .17, -.30)]), F('#F8A8A8'))
    P = []; [P.append(((.42 if i % 2 else .37) * math.cos(a), (.36 if i % 2 else .31) * math.sin(a))) for i, a in enumerate(np.linspace(0, 6.283, 33)[:-1])]; g = pol(P); c.drawPath(g, F(O[0], 1, gr((-.1, -.12), .6, ['#FFC878', O[0], O[1]], [0, .5, 1]))); c.drawPath(g, S(.040)); [c.drawLine(x, -.32, x * .7, -.19, S(.034, O[2])) for x in (-.12, 0, .12)]
    for s in (-1, 1): c.drawPath(el(s * .165, -.06, .105, .095), F('#E8F85A')); c.drawPath(el(s * .165, -.06, .105, .095), S(.026)); c.drawPath(el(s * .155, -.055, .020, .075), F('#141018')); c.drawLine(s * .05, -.115, s * .29, -.205, S(.048)); [c.drawLine(s * .18, .07 + j * .035, s * .50, .02 + j * .075, S(.012)) for j in range(3)]
    h = .06 + .16 * ab; g = cur([(-.17, .07), (0, .05), (.17, .07), (.13, .10 + h), (0, .13 + h), (-.13, .10 + h)], True); c.drawPath(g, F('#8A1838')); c.save(); c.clipPath(g, doAntiAlias=True); c.drawPath(el(0, .14 + h, .09, .07), F('#F07A92')); c.restore(); c.drawPath(g, S(.028)); [(c.drawPath(pol([(s * .11, .068), (s * .045, .062), (s * .08, .062 + h * .75)]), F('#FFFDF4')), c.drawPath(pol([(s * .11, .068), (s * .045, .062), (s * .08, .062 + h * .75)]), S(.012))) for s in (-1, 1)]; c.drawPath(pol([(-.04, .01), (.04, .01), (0, .05)]), F('#E0607A'))
def chat(c, t, ab=.6, corps=True):
    O = ('#F49A3C', '#D0701E', '#8A420E')
    if corps:
        w = 10 * math.sin(t * 11); L = [(-.52, -.52), (-.82, -.72), (-.74 + w * .004, -1.12), (-.92 + w * .008, -1.36)]; c.drawPath(cur(L), S(.24)); c.drawPath(cur(L), S(.16, O[0]))
        for x in (-.46, -.32, .24): r = .04 * math.sin(t * 15 + x * 9); [c.drawPath(cur([(x, -.50), (x + .02, -.24), (x + r, -.03), (x + r + .08, -.02)]), S(k, cr)) for k, cr in ((.16, TR), (.095, O[1]))]
        P = [(-.60, -.40), (-.62, -.66), (-.44, -.86), (-.36, -1.0), (-.26, -.90), (-.16, -1.05), (-.05, -.92), (.06, -1.05), (.14, -.90), (.30, -.92), (.38, -.60), (.20, -.38), (-.20, -.42)]; g = cur(P, True, .45); c.drawPath(g, F(O[0], 1, gl((0, -1.), (0, -.4), ['#FFC878', O[0], O[1]]))); c.drawPath(g, S(.042)); [c.drawLine(x, -.86, x + .03, -.66, S(.04, O[2])) for x in (-.36, -.18, .0)]
        a = -30 + 60 * max(0, math.sin(t * 13)); X, Y = .30 + .50 * math.cos(math.radians(a)), -.66 + .50 * math.sin(math.radians(a)); [c.drawLine(.28, -.66, X, Y, S(k, cr)) for k, cr in ((.17, TR), (.105, O[0]))]; griffes(c, X, Y, a, 1.05)
    c.save(); c.translate(.34, -1.10); c.rotate(7 * math.sin(t * 12)); tete_chat(c, ab, t); c.restore()
def bete(Q, q, P, U, fn, sens=1, inc=0, ab=.5, **k):
    def d(c): c.save(); c.scale(sens, 1); c.rotate(inc); fn(c, q / 24., ab); c.restore()
    sprite(Q, q, P, U, d, (-1.9, 1.9, -2.4, .5), sombra=0, **k)
def marques(c, s, q):
    """sur la victime : griffures sur la joue, morsures sur les bras (violet)"""
    if q >= COUPS[1] and q < 43: [(c.drawPath(cur([(.14 + i * .085, -.20), (.19 + i * .085, -.02), (.16 + i * .085, .17)]), S(.052, NUIT)), c.drawPath(cur([(.14 + i * .085, -.20), (.19 + i * .085, -.02), (.16 + i * .085, .17)]), S(.030, VIO))) for i in range(3)]
    if q < 43: lagrimas(c, s, q, 0, 43)
def eclats(Q, q, P, q0, n=16, sem=1):
    t = q - q0
    if not 0 <= t < 13: return
    R = random.Random(sem); L = []
    for i in range(n): a = R.uniform(0, 6.28); v = R.uniform(.02, .055); p, z, f = proj(q, (P[0] + math.cos(a) * v * t, P[1] - .012 * t, P[2] + math.sin(a) * v * t + .02 * t - .0032 * t * t)); L.append((float(p[0]), float(p[1]), f / z * R.uniform(.012, .034) * (1 - t / 15)))
    Q.pinta(lambda c: ([c.drawPath(el(x, y, r + 5, r + 5), F(NUIT)) for x, y, r in L], [c.drawPath(el(x, y, r, r), F(VIO)) for x, y, r in L], [c.drawPath(el(x - r * .3, y - r * .3, r * .3, r * .25), F('#F2DCFF')) for x, y, r in L]))
# ---------------------------------------------------------------- C1 : dans le sac
@uma
def _toi1():
    K = {0: dict(E=(-.62, .10), D=(.60, -.05), cab=-8, inc=-6, ag=.35)}
    for i, h in enumerate(COUPS): s = (-1) ** i; K[h] = dict(E=(-.70, -.25 if i % 2 else .20), D=(.66, .25 if i % 2 else -.30), cab=s * 18, inc=s * 9, ramp=2); K[h + 6] = dict(E=(-.60, .15), D=(.60, .0), cab=-s * 9, inc=-s * 5, ramp=4)
    return Ator('toi', [(0, (0, 1.2, 0)), (NQ, (0, 1.2, 0))], K, [(0, dict(c='grita', s=(.0, -20)))], 0, 60, U=.60, sem=3, fala=(0, 60), sombra=0, pisca=False, anda=False, treme=1.6, frente=marques)
def C1(Q, q):
    a = [max(0, 1 - abs(q - h) / 5) for h in COUPS]; m, g = max(a[0], a[2]), a[1]; r = math.sin(q * 1.1)
    chat_av = .04 + .13 * g; pinta(Q, q, [_toi1()])
    bete(Q, q, (.74 - chat_av, 1.02, .52 + .05 * r), .58, chat, -1, -10 + 14 * g, .55 + .45 * g)
    bete(Q, q, (-.98 + .22 * m, .92, .12 + .04 * math.sin(q * .9)), .60, chien, 1, -16 + 10 * m, 1 - .9 * m)
    eclats(Q, q, (-.42, .86, .98), COUPS[0], sem=1); eclats(Q, q, (.18, .86, 1.42), COUPS[1], sem=2); eclats(Q, q, (-.42, .86, .98), COUPS[2], sem=3)
# ---------------------------------------------------------------- le sac
CUIR = ('#D08A52', '#A05E32', '#6A381C')
def point(c, x, y, a): c.save(); c.translate(x, y); c.rotate(a); c.drawLine(-.07, 0, .07, 0, S(.050)); c.drawLine(-.07, 0, .07, 0, S(.026, '#F6E2B0')); c.restore()
def sac_devant(c, q):
    w = .02 * math.sin(q * .9); g = cur([(-.98, -1.42), (-.60, -1.34), (-.20, -1.40), (.24, -1.33), (.64, -1.40), (.98, -1.42), (1.10 + w, -.86), (1.18 - w, -.30), (.92, .04), (.0, .10), (-.92, .04), (-1.18 + w, -.30), (-1.10 - w, -.86)], True, .8); c.drawPath(g, F(CUIR[1], 1, gl((-1, -1.2), (1, 0), list(CUIR)))); c.save(); c.clipPath(g, doAntiAlias=True)
    [c.drawPath(cur([(x, -1.40), (x * 1.1 + .04, -1.05), (x * 1.05, -.70 + abs(x) * .2)]), S(.030, CUIR[2], .8)) for x in (-.74, -.46, -.12, .20, .52, .80)]; b = .5 + .5 * math.sin(q * .7); c.drawPath(el(-.55, -.55, .30 + .05 * b, .26), S(.028, CUIR[2], .7)); c.drawPath(el(.52, -.48, .26, .24 + .05 * b), S(.028, CUIR[2], .7)); c.drawPath(cur([(-.98, -.9), (-1.02, -.5), (-.92, -.2)]), S(.045, '#F2B880', .7)); c.restore(); c.drawPath(g, S(.052)); h = cur([(-1.0, -1.44), (-.60, -1.36), (-.20, -1.42), (.24, -1.35), (.64, -1.42), (1.0, -1.44)]); c.drawPath(h, S(.17)); c.drawPath(h, S(.105, CUIR[0]))
    [point(c, -.84 + i * .21, -1.39 + .02 * math.sin(i * 2), 70 + 8 * math.sin(i)) for i in range(int(np.clip((q - 46) / 6, 0, 5)))]
def sac_dos(c, q): g = cur([(-.98, -1.42), (-.50, -1.60), (0, -1.64), (.50, -1.60), (.98, -1.42), (.80, -.60), (-.80, -.60)], True, .8); c.drawPath(g, F('#4A2414')); c.drawPath(g, S(.052))
def aiguille(c, s, q):
    x, y = s.J['E']; c.save(); c.translate(x, y); c.rotate(58 + 10 * math.sin(q * .52)); g = pol([(-.34, -.035), (.30, -.045), (.72, 0), (.30, .045), (-.34, .035)]); c.drawPath(g, F('#D8DCF0', 1, gl((0, -.05), (0, .05), ['#FFFFFF', '#8A90B0']))); c.drawPath(g, S(.032)); c.drawPath(el(-.25, 0, .040, .016), F('#1A1424')); L = [(-.25, 0), (-.48, .18), (-.60, .52), (-.40, .84)]; c.drawPath(cur(L), S(.040)); c.drawPath(cur(L), S(.020, '#F6E2B0')); c.restore()
@uma
def _place():
    sg = {43: dict(E=(-.50, .30), D=(.50, .30), cab=-6)}
    for q in range(52, 133, 11): s = (-1) ** (q // 11); sg[q] = dict(cab=s * 9, inc=s * 4, ramp=5)
    toi = Ator('toi', [(0, (0, 3.6, .10)), (NQ, (0, 3.6, .10))], sg, [(0, 'medo'), (CHIEN, 'susto'), (CHAT + 3, 'medo')], 43, 133, U=.60, sem=2, fala=(0, NQ), sombra=0, pisca=False, anda=False, treme=.9)
    b = {43: dict(E=(-.62, .40), D=(.44, .85), r=-28, cab=6)}
    for i, q in enumerate(range(50, 133, 12)): b[q] = dict(E=(-.70, .55 if i % 2 else -.10), cab=(-1) ** i * 7, inc=(-1) ** i * 3, ramp=6)
    bo = Ator('bour', [(0, (1.26, 3.30, 0)), (NQ, (1.26, 3.30, 0))], b, [(0, M.FIGE)], 43, 133, U=.72, sem=6, fala=(0, NQ), sombra=.5, pisca=False, anda=False, frente=aiguille)
    Z = []; R = random.Random(3)
    for i, (n, x, y) in enumerate((('v1', -2.05, 6.3), ('v4', -1.25, 6.9), ('v3', -.45, 6.5), ('v5', .40, 7.0), ('v2', 2.35, 6.7), ('v2', -2.9, 7.6), ('v5', -1.7, 8.0), ('v1', .0, 8.2), ('v4', 1.25, 7.9), ('v3', 2.9, 8.0))):
        K = {43: dict(E=(-.44, .85), D=(.44, .85), cab=R.uniform(-9, 9))}
        for q in range(50 + i % 7, 133, 15): K[q] = dict(cab=(-1) ** (i + q // 15) * 10, D=(.52, R.choice((.8, -.55))), E=(-.52, R.choice((.8, -.55))), ramp=5)
        Z.append(Ator(n, [(0, (x, y, 0)), (NQ, (x, y, 0))], K, [(0, M.FIGE)], 43, 133, U=.60, sem=i * 5 + 1, fala=(0, NQ), sombra=.4, pisca=False, anda=False, apaga=.25))
    return toi, bo, Z
def flammes(Q, q, L, k=1.):
    for j, P in enumerate(L):
        def fn(c, j=j):
            for cor, e in (('#3A0C1C', 1.16), ('#FF5A1E', 1.), ('#FFB02A', .70), ('#FFF6C8', .38)): c.drawPath(cur([(-.13 * e, 0), (-.15 * e, -.16 * e), (-.05 * e + .04 * math.sin(q * .9 + j), -.34 * e), (.03 + .06 * math.sin(q * .7 + j * 2), -.62 * e), (.08 * e, -.30 * e), (.15 * e, -.15 * e), (.12 * e, .02)], True, .8), F(cor))
        sprite(Q, q, P, k, fn, (-.6, .6, -1., .3), sombra=0, vol=False); p, z, f = proj(q, (P[0], P[1], P[2] + .2)); Q.brilho(float(p[0]), float(p[1]), f / z * .9 * k, '#FF9A48', .34 + .05 * math.sin(q * .8 + j))
def C2(Q, q):
    toi, bo, Z = _place(); flammes(Q, q, [(-3.4, 8.8, 2.66), (3.4, 9.2, 2.66)]); pinta(Q, q, Z); flammes(Q, q, [(-1.95, 5.2, 2.31), (1.95, 5.4, 2.31)]); tr = .012 * math.sin(q * 1.7)
    sprite(Q, q, (tr, 3.66, 0), .78, lambda c: sac_dos(c, q), (-1.5, 1.5, -2.2, .4), sombra=.4); pinta(Q, q, [toi])
    for q0, x, fn, sg, U in ((CHIEN, -.60, tete_chien, -1, .62), (CHAT, .50, tete_chat, 1, .62)):
        if q >= q0 - 1: k = salta(q - q0 + 1, 1., .30, .55); sprite(Q, q, (x, 3.50, .62 + .62 * k), U, lambda c, fn=fn, sg=sg: (c.save(), c.scale(sg, 1), c.rotate(6 * math.sin(q * .8)), fn(c, .5 + .45 * math.sin(q * .55), q / 24.), c.restore()), (-1.2, 1.2, -1., 1.), sombra=0)
    sprite(Q, q, (tr, 3.40, 0), .78, lambda c: sac_devant(c, q), (-1.5, 1.5, -2.2, .4), sombra=0); pinta(Q, q, [bo])
# ---------------------------------------------------------------- C3 : le pont
def sac_ferme(c, q):
    b = lambda i: .07 * math.sin(q * .95 + i * 2.1); g = cur([(-.16, -1.02), (-.62 - b(0), -.66), (-.86 - b(1), .0), (-.66, .62 + b(2)), (0, .84), (.66 + b(3), .62), (.86 + b(4), .0), (.62, -.66 - b(5)), (.16, -1.02)], True, .9); c.drawPath(g, F(CUIR[1], 1, gl((-.8, -.8), (.8, .8), list(CUIR)))); c.drawPath(g, S(.060)); n = cur([(-.18, -1.0), (-.40, -1.36), (-.10, -1.28), (.08, -1.42), (.40, -1.32), (.18, -1.0)], True, .7); c.drawPath(n, F(CUIR[0])); c.drawPath(n, S(.050)); c.drawLine(-.20, -1.0, .20, -1.0, S(.14)); c.drawLine(-.20, -1.0, .20, -1.0, S(.080, '#F6E2B0'))
    c.drawPath(el(.10, -.22, .27, .30), S(.034, CUIR[2])); [c.drawPath(el(.10 + s * .10, -.27, .040, .050), F(CUIR[2])) for s in (-1, 1)]; c.drawPath(el(.10, -.08, .075, .105), F(CUIR[2]))         # le visage pousse sous le cuir
    for x, y, a in ((-.46, -.10, -30), (.52, .30, 25)): c.save(); c.translate(x, y); c.rotate(a); [c.drawLine(i * .05, .06, i * .085, -.13, S(.040, CUIR[2])) for i in (-1, 0, 1)]; c.drawPath(el(0, .10, .10, .08), F(CUIR[2])); c.restore()
@uma
def _pont():
    Z = []; R = random.Random(8)
    for i, (n, x) in enumerate((('v3', -6.4), ('v1', -5.1), ('v4', -3.9), ('v2', -2.8), ('bour', -1.35), ('bour', 1.35), ('v5', 2.8), ('v1', 3.9), ('v4', 5.1), ('v3', 6.3))):
        K = {133: dict(E=(-.46, .5), D=(.46, .5), cab=R.uniform(-8, 8))}
        if n == 'bour': K[133] = dict(E=(-.75, -.1) if x > 0 else (-.46, .6), D=(.75, -.1) if x < 0 else (.46, .6)); K[CHUTE - 4] = dict(E=(-.80, .35), D=(.80, .35), ramp=4); K[CHUTE] = dict(E=(-.72, -.55), D=(.72, -.55), fr=10, ramp=3)
        else:
            for q in range(136 + i % 5, 183, 10): K[q] = dict(E=(-.56, -.70 + .4 * (q // 10 % 2)), D=(.56, -.70 + .4 * (q // 10 % 2)), cab=(-1) ** (i + q // 10) * 9, ramp=4)
        Z.append(Ator(n, [(0, (x, 14.9, 6.15)), (NQ, (x, 14.9, 6.15))], K, [(0, M.FIGE)], 133, 184, U=.80 if n == 'bour' else .72, sem=i * 3, fala=(0, NQ), sombra=0, pisca=False, anda=False))
    return Z
def C3(Q, q):
    pinta(Q, q, _pont()); flammes(Q, q, [(-4.6, 14.4, 8.3), (3.9, 14.4, 8.3)], 1.5); t = max(0, q - CHUTE); u = t / 24.
    P = (-.05 - .5 * u, 14.2 - 3.6 * u - (.45 if t else 0), 7.6 + 1.9 * u - 5.4 * u * u + .06 * math.sin(q * .9) * (not t)); eau = P[2] < .8
    if not eau: sprite(Q, q, P, 1.05, lambda c: (c.save(), c.rotate(-9 * t + 4 * math.sin(q)), sac_ferme(c, q), c.restore()), (-1.8, 1.8, -1.8, 1.8), sombra=0)
    ti = q - (CHUTE + 31)
    if ti >= 0:                                          # la gerbe
        R = random.Random(4); k = 1 - math.exp(-ti * .4)
        def fn(c):
            for cor, e in (('#1E2C60', 1.10), ('#7AA8F0', 1.), ('#E8F4FF', .62)): c.drawPath(cur([(-1.5 * e * k, .1), (-1.2 * e * k, -1.5 * e * k), (-.7 * e * k, -.8 * e * k), (-.35 * k, -2.5 * e * k), (.1 * k, -1.1 * e * k), (.6 * e * k, -2.2 * e * k), (.8 * e * k, -.8 * e * k), (1.35 * e * k, -1.4 * e * k), (1.5 * e * k, .1)], True, .8), F(cor))
            for i in range(26): a = R.uniform(-2.8, -.35); v = R.uniform(.10, .34) * ti; c.drawPath(el(math.cos(a) * v * 1.6, math.sin(a) * v * 2 + .02 * ti * ti, .07, .07), F('#E8F4FF'))
        sprite(Q, q, (-.7, 9.4, .05), 1.2, fn, (-4, 4, -5, 1), sombra=0, vol=False)
