# cena2d.py : la poitrine en transparence, puis les poumons en feu et le coeur qui panique
import importlib.util
from ajuda import *
import sac_2d as A; B = A.B; NUIT = A.NUIT
from ator25 import Ator2 as Ator
import plano, random
from defauts import NQ, K1, COEUR, COUPS
def mix(a, b, t): x, y = rgb(a), rgb(b); return B._hex(x + (y - x) * t)
def visage(c, x, y, k, o, b, pu=.024, s=-20):
    c.save(); c.translate(x, y); c.scale(k, k)
    for g in (-1, 1): B.olho(c, o, g * .155, 0, g, (.1 * g, 0), 0, 1., pu); B.sobr(c, g * .155, -.17, g, s)
    B.boca(c, b, 0, .19, 1., .9); c.restore()
def poumon(c, s, t, brule, k=1.):
    """un poumon : bronches, brulure qui monte du bas"""
    c.save(); c.scale(s * k, k); g = cur([(.06, -.62), (.30, -.66), (.52, -.30), (.62, .20), (.58, .62), (.30, .58), (.10, .40), (.05, -.10)], True, .9); C = [mix(a, b, brule) for a, b in (('#FFB0C4', '#B070D8'), ('#F07898', '#7A3AA8'), ('#B84470', '#481A70'))]; c.drawPath(g, F(C[1], 1, gl((.1, -.6), (.6, .6), C))); c.save(); c.clipPath(g, doAntiAlias=True)
    for L, w in (([(.02, -.34), (.22, -.20), (.36, .10), (.40, .44)], .060), ([(.22, -.20), (.40, -.24)], .040), ([(.30, -.04), (.20, .20), (.24, .42)], .040), ([(.36, .10), (.54, .16)], .034)): c.drawPath(cur(L), S(w, C[2], .75))
    y = .66 - 1.0 * brule; P = [(-.1, .8)] + [(x, y + .05 * math.sin(x * 22 + t * 9)) for x in np.linspace(-.1, .8, 14)] + [(.8, .8)]; brule > .02 and (c.drawPath(pol(P), F('#FF7A1E', .55)), c.drawPath(pol(P[1:-1], False), S(.050, '#FFE07A'))); c.restore(); c.drawPath(g, S(.046)); c.drawPath(cur([(.42, -.34), (.50, -.10), (.53, .14)]), S(.034, '#FFFFFF', .55)); c.restore()
def coeur(c, t, bat, peur=True, k=1.):
    c.save(); c.scale(k * (1 + .13 * bat), k * (1 - .09 * bat))
    for L, w, cr in (([(-.10, -.34), (-.16, -.66), (-.02, -.90)], .17, '#5A8CFF'), ([(.10, -.36), (.16, -.68), (.40, -.76), (.46, -.52)], .19, '#E8405A'), ([(-.24, -.28), (-.42, -.52)], .12, '#5A8CFF')): c.drawPath(cur(L), S(w + .08)); c.drawPath(cur(L), S(w, cr)); c.drawPath(cur(L), S(w * .25, '#FFFFFF', .4))
    g = cur([(-.02, -.30), (-.30, -.44), (-.54, -.20), (-.46, .18), (-.16, .48), (.06, .62), (.30, .40), (.52, .08), (.50, -.26), (.26, -.42)], True, .95); c.drawPath(g, F('#E8304E', 1, gr((-.16, -.18), .95, ['#FF8A98', '#E8304E', '#8A1038'], [0, .5, 1]))); c.drawPath(g, S(.050)); [c.drawPath(cur(L), S(.030, '#8A1038', .8)) for L in ([(-.40, .10), (-.28, .24), (-.20, .40)], [(.42, -.02), (.30, .20), (.20, .42)], [(.36, -.30), (.44, -.12)])]; c.drawPath(cur([(-.42, -.22), (-.34, -.33), (-.22, -.36)]), S(.045, '#FFFFFF', .85))
    peur and visage(c, 0, -.06, .92, 'anel', 'grito', .026, -22)
    c.restore()
def bat(q): f = .22 if q < COEUR else .42; p = (q * f / 1.6) % 1; return math.exp(-p * 6) - .45 * math.exp(-((p - .38) * 9) ** 2)
def poitrine(c, s, q):
    """fenetre dans la chemise : cotes, poumons et coeur"""
    u = float(np.clip((q - (K1 - 24)) / 9, 0, 1)); n = np.array(s.N) - np.array(s.Hc)
    if u <= 0: return
    c.save(); c.translate(float(n[0]), float(n[1]) + .36); c.scale(.62 * salta(q - K1 + 24, 1., .35, .6), .62 * salta(q - K1 + 24, 1., .35, .6)); g = cur([(-.40, -.44), (0, -.52), (.40, -.44), (.46, .10), (.36, .50), (0, .58), (-.36, .50), (-.46, .10)], True, .9); c.drawPath(g, F('#2A0C38')); c.save(); c.clipPath(g, doAntiAlias=True); br = .25 + .2 * math.sin(q * .4)
    [poumon(c, sg, q / 24., .15, .72) for sg in (-1, 1)]; c.save(); c.translate(.02, .06); coeur(c, q / 24., bat(q), False, .34); c.restore(); [c.drawPath(cur([(sg * .02, y), (sg * .24, y - .07), (sg * .46, y + .05)]), S(.036, '#F6E8CC', .92)) for sg in (-1, 1) for y in (-.32, -.12, .10, .32)]; c.restore(); c.drawPath(g, S(.085)); c.drawPath(g, S(.040, '#D48CFF')); c.restore()
def marq(c, s, q):
    lagrimas(c, s, q, 0, 99)
    if q >= COUPS[1]: [(c.drawPath(cur([(.14 + i * .085, -.20), (.19 + i * .085, -.02), (.16 + i * .085, .17)]), S(w, cr))) for w, cr in ((.052, NUIT), (.030, A.VIO)) for i in range(3)]
@uma
def _toi():
    K = {0: dict(E=(-.62, .10), D=(.62, .0), cab=-6)}
    for i, h in enumerate(COUPS[:2]): s = (-1) ** i; K[h] = dict(E=(-.72, .10 if i == 0 else -.25), D=(.70, -.25 if i == 0 else .15), cab=s * 18, inc=s * 7, ramp=2); K[h + 7] = dict(E=(-.66, .15), D=(.66, .05), cab=-s * 6, inc=0, ramp=4)
    return Ator('toi', [(0, (0, 1.2, 0)), (NQ, (0, 1.2, 0))], K, [(0, dict(c='grita', s=(.0, -20)))], 0, NQ, U=.60, sem=3, fala=(0, NQ), sombra=0, pisca=False, anda=False, treme=1.2, frente=marq, meio=poitrine)
def C1(Q, q):
    m, g = [max(0, 1 - abs(q - h) / 6) for h in COUPS[:2]]; f = float(np.clip((q - (K1 - 18)) / 14, 0, 1)); pinta(Q, q, [_toi()])
    A.bete(Q, q, (.72 - .15 * g + .6 * f, 1.02, .52), .58, A.chat, -1, -10 + 14 * g, .55 + .45 * g); A.bete(Q, q, (-.98 + .24 * m - .6 * f, .92, .12 + .04 * math.sin(q * .9)), .60, A.chien, 1, -16 + 10 * m, 1 - .9 * m)
    A.eclats(Q, q, (-.46, .86, .90), COUPS[0], sem=1); A.eclats(Q, q, (.18, .86, 1.42), COUPS[1], sem=2)
    if q >= K1 - 3: Q.a = Q.a * (1 - .28 * (q - K1 + 4)) + rgb('#D48CFF') * .28 * (q - K1 + 4)
def C2(Q, q):
    t = q / 24.; b = float(np.clip((q - K1 + 2) / 26, 0, 1)); r = .05 * math.sin(q * .55)
    for s in (-1, 1):
        sprite(Q, q, (s * .10, 1.20, 1.66), 1.42, lambda c, s=s: (poumon(c, s, t + s, b, 1 - .10 * b + r), visage(c, s * .34, -.12, .62, 'meio' if b < .4 else 'anel', 'onda' if b < .4 else 'grito', .022, -22)), (-1.2, 1.2, -1.2, 1.2), sombra=0)
    fl = Q.brilho; Q.brilho = lambda x, y, r, cor, f=1., ry=None: fl(x, y, r * .55, cor, f * .28, ry); A.flammes(Q, q, [(s * x, 1.12, z) for s in (-1, 1) for x, z in ((.30, .98), (.58, .84), (.88, .98), (.95, 1.50), (.74, 2.16), (.36, 2.42))], .25 + .55 * b); Q.brilho = fl
    k = float(np.clip((q - COEUR + 6) / 12, 0, 1)); tr = .018 * k * math.sin(q * 2.7); sprite(Q, q, (.03 + tr, 1.05 - .15 * k, .74 + .34 * k), .56 + .42 * k, lambda c: (coeur(c, t, bat(q)), [gota(c, sg * (.42 + .25 * ((q * .06 + i * .5) % 1)), -.35 + .7 * ((q * .06 + i * .5) % 1) ** 2, 1.5, 1 - ((q * .06 + i * .5) % 1)) for sg in (-1, 1) for i in (0, 1)]), (-1.3, 1.3, -1.4, 1.2), sombra=0, frente=.1)
    R = random.Random(3); Q.pinta(lambda c: [c.drawPath(el(R.uniform(60, 1020) + 14 * math.sin(q * .2 + i), (1700 - (R.uniform(0, 1500) + q * R.uniform(9, 20)) % 1500), e := R.uniform(3, 8), e), F('#FFC860', .8 * b)) for i in range(34)])
    if q < K1 + 4: u = .8 * (1 - (q - K1) / 4); Q.a = Q.a * (1 - u) + rgb('#D48CFF') * u
