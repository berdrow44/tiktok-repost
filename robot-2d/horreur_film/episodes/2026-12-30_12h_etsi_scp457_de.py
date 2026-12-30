# SCP-457 (moi, un monstre fait de feu) : champs "moi", "mains", "dossier", "extincteur", "mousse", "bougie", "archives", "fonte", "feux".
from acteurs import *
import plano
N = '#1A1020'; FEU = ('#FF5A1E', '#FFB02A', '#FFF0A0')

def langue(c, pts, w):
    g = cur(pts); c.drawPath(g, S(w + .11, '#3A0C1C')); c.drawPath(g, S(w, FEU[0])); c.drawPath(g, S(w * .55, FEU[1])); c.drawPath(g, S(w * .2, FEU[2]))

def creature(c, q, pose):
    """pieds en (0,0), environ 3 unites de haut"""
    o = math.sin(q * .5); o2 = math.sin(q * .37 + 1)
    for s in (-1, 1): langue(c, [(s * .22, -.95), (s * .34, -.45), (s * .30 + .03 * o, -.02)], .26)
    c.save(); c.translate(0, -.55); c.scale(1.45, 1.20); flamme(c, q * 1.3, 4); c.restore()
    for s in (-1, 1):
        if pose == 'crie': P = [(s * .55, -1.55), (s * 1.15, -1.75 + .08 * o), (s * 1.25 + .05 * o2, -2.65)]
        elif pose == 'bas': P = [(s * .55, -1.55), (s * .95, -1.05), (s * .85 + .05 * o, -.55)]
        else: P = [(s * .55, -1.55), (s * 1.08, -1.20 + .06 * o2), (s * 1.22 + .05 * o, -1.80)]
        langue(c, P, .24); x, y = P[-1]; c.save(); c.translate(x, y + (.05 if pose == 'bas' else .12)); c.scale(.36, .30); flamme(c, q * 1.5 + s, 9 + s); c.restore()
    hy = -1.78 + .04 * o
    h = el(0, hy, .56, .52); c.drawPath(h, F('#FFB02A', 1, gr((0, hy + .1), .62, ['#FFF6C0', '#FFC83A', '#FF7A1E'], [0, .55, 1])))
    c.drawPath(h, S(.05, '#7A2008'))
    for s in (-1, 1):
        c.drawPath(el(s * .21, hy - .06, .125, .135), F('#3A0C1C')); c.drawPath(el(s * .21, hy - .05, .048, .052), F('#FFFFFF'))
        c.drawPath(cur([(s * .06, hy - .20), (s * .24, hy - .26), (s * .39, hy - .33)]), S(.07, '#3A0C1C'))
    if pose == 'crie':
        m = cur([(-.27, hy + .15), (0, hy + .10), (.27, hy + .15), (.19, hy + .40), (0, hy + .48), (-.19, hy + .40)], True); c.drawPath(m, F('#3A0C1C'))
        for i in range(-3, 4): u = i * .062; c.drawPath(ret(u - .024, hy + .125, u + .024, hy + .19, .01), F('#FFFDF4'))
    elif pose == 'bas':
        c.drawPath(cur([(-.17, hy + .30), (0, hy + .22), (.17, hy + .30)]), S(.06, '#3A0C1C'))
    else:
        m = cur([(-.28, hy + .17), (0, hy + .24), (.28, hy + .14), (.16, hy + .34), (0, hy + .38), (-.17, hy + .34)], True); c.drawPath(m, F('#3A0C1C'))
        c.drawLine(-.19, hy + .215, .19, hy + .205, S(.045, '#FFFDF4'))

def etincelles(c, q, x, y, r, n=14, sem=3):
    R = random.Random(sem)
    for i in range(n):
        u = (q * .028 + i / n) % 1; a = R.uniform(-r, r); c.drawPath(el(x + a + .1 * math.sin(q * .2 + i), y - u * r * 3, .035 * (1 - u) + .01, .05 * (1 - u) + .012), F(FEU[1 + i % 2], 1 - u))

def mains(c, q, mode):
    """mes bras de feu, vus par moi"""
    for s in (-1, 1):
        if mode == 'cours':
            e = math.sin(math.pi * q / 6.) * s; x = 540 + s * (300 - 110 * e); y = 1600 - 300 * e
        else:
            x = 540 + s * 330 + 8 * math.sin(q * 1.3 + s); y = 1640 + 30 * s * math.sin(q * .12)
            if mode == 'leve': x = 540 + s * 290; y = 1450 + 22 * math.sin(q * .9 + s)
        g = cur([(540 + s * 640, 2150), ((x + 540 + s * 620) / 2 + s * 40, (y + 2150) / 2 + 40), (x, y + 30)])
        c.drawPath(g, S(150, '#3A0C1C')); c.drawPath(g, S(122, FEU[0])); c.drawPath(g, S(66, FEU[1])); c.drawPath(g, S(24, FEU[2]))
        c.save(); c.translate(x, y + 60); c.scale(150, 150); flamme(c, q * 1.4 + 3 * s, 20 + s); c.restore()
        c.save(); c.translate(x, y + 10); c.rotate(-s * 14)
        for i, (u, l) in enumerate(((-70, 100), (-24, 140), (24, 134), (68, 96))):
            d = cur([(u * .6, -10), (u, -l * .6), (u * 1.15 + 5 * math.sin(q * .8 + i), -l - 20)]); c.drawPath(d, S(54, '#3A0C1C')); c.drawPath(d, S(36, '#FFB02A'))
        p = el(0, 5, 98, 84); c.drawPath(p, F('#FFC83A', 1, gr((0, 20), 100, ['#FFF6C0', '#FFC83A', '#FF7A1E'], [0, .55, 1]))); c.drawPath(p, S(12, '#3A0C1C')); c.restore()

def dossier(c, q, d, feu_):
    c.save(); c.translate(d.get('x', 540), d.get('y', 1260) + 7 * math.sin(q * .2)); k = d.get('s', 1.); c.scale(k, k)
    if feu_:
        for x in (-130, 20, 140): c.save(); c.translate(x, -80); c.scale(130, 130); flamme(c, q * 1.5 + x, int(x) % 17); c.restore()
    c.rotate(-6)
    for j, col in enumerate(('#E8E0D0', '#FFFDF4')): r = ret(-205 + j * 14, -185 + j * 14, 185 + j * 14, 105 + j * 14, 8); c.drawPath(r, F(col)); c.drawPath(r, S(8, N))
    r = ret(-215, -110, 215, 160, 16); c.drawPath(r, F('#D9A04A', 1, gl((-200, -100), (200, 160), ['#F0BC66', '#D9A04A', '#9A6A24']))); c.drawPath(r, S(12, N))
    texte(c, 'DOSSIER' if plano.LANGUE == 'fr' else 'AKTE', 0, 45, 66, '#4A2A0A'); c.restore()

def extincteur(c, q, d):
    c.save(); c.translate(d.get('x', 540), d.get('y', 1330) + 6 * math.sin(q * .25)); k = d.get('s', 1.); c.scale(k, k); c.rotate(d.get('r', -12))
    r = ret(-95, -170, 95, 210, 80); c.drawPath(r, F('#E03038', 1, gl((-95, 0), (95, 0), ['#FF7A7A', '#E03038', '#8A101C']))); c.drawPath(r, S(12, N))
    c.drawPath(ret(-95, -20, 95, 50, 0), F('#FFFDF4')); c.drawPath(ret(-34, -225, 34, -165, 10), F('#3A3A4C')); c.drawPath(ret(-34, -225, 34, -165, 10), S(10, N))
    h = cur([(20, -215), (120, -250), (170, -170)]); c.drawPath(h, S(46, N)); c.drawPath(h, S(28, '#2A2A38')); c.restore()

def mousse(c, q, t, o):
    """la mousse blanche : part de (x,y) et arrive sur moi"""
    x0, y0 = o.get('de', [540, 1150]); x1, y1 = o.get('vers', [540, 1750]); R = random.Random(12)
    for i in range(70):
        d = R.uniform(0, 26); u = (t - d * .5) / 15.
        ex = R.uniform(-1, 1); ey = R.uniform(-1, 1)
        if u < 0: continue
        if u > 1: u = (u % 1) if o.get('jet', True) else 1
        x = x0 + (x1 - x0) * u + ex * 520 * u; y = y0 + (y1 - y0) * u + ey * 330 * u; r = 18 + 120 * u
        c.drawPath(el(x, y, r, r * .9), F('#B8C8E0', .95)); c.drawPath(el(x - r * .12, y - r * .16, r * .76, r * .66), F('#FFFFFF', .97))

def bougie(c, q, d):
    c.save(); c.translate(d.get('x', 540), d.get('y', 1280)); k = d.get('s', 1.); c.scale(k, k)
    c.drawPath(el(0, 170, 140, 38), F('#C8A040')); c.drawPath(el(0, 170, 140, 38), S(10, N))
    r = ret(-55, -80, 55, 170, 18); c.drawPath(r, F('#FBF2DC', 1, gl((-55, 0), (55, 0), ['#FFFFFF', '#FBF2DC', '#C8B890']))); c.drawPath(r, S(10, N))
    c.drawLine(0, -78, 0, -108, S(12, N)); c.save(); c.translate(0, -100); c.scale(78, 78); flamme(c, q * 1.2, 2); c.restore(); c.restore()

def boite(c, sem):
    """une pile de cartons d'archives, pieds en (0,0)"""
    R = random.Random(sem)
    for j in range(4):
        x = R.uniform(-.08, .08); y = -j * .55; r = ret(x - .52, y - .52, x + .52, y, .05); c.drawPath(r, F(('#C89050', '#B87E40')[j % 2])); c.drawPath(r, S(.05, N))
        e = ret(x - .28, y - .40, x + .28, y - .18, .03); c.drawPath(e, F('#FFF4DC')); c.drawPath(e, S(.025, N)); c.save(); c.translate(x, y - .25); c.scale(.002, .002); texte(c, 'ARCHIVES', 0, 0, 58, N); c.restore()

def dessine(Q, q, i, acteurs):
    p = plano.D['plans'][i]; q0, q1 = plano.T['plans'][i]; n = max(1, q1 - q0)
    if p.get('archives'):
        for k, (x, y) in enumerate(p['archives'] if isinstance(p['archives'], list) else [(-1.05, 6.0), (1.05, 6.2), (-1.0, 7.8), (1.0, 8.0)]):
            sprite(Q, q, (x, y, 0), .60, lambda c, k=k: boite(c, k), (-.8, .8, -2.4, .2), sombra=.4)
    for k, f in enumerate(p.get('feux', [])):
        x, y, t = f; sprite(Q, q, (x, y, 0), t, lambda c, k=k: flamme(c, q * 1.3, k + 5), (-1, 1, -2.6, .2), sombra=0, vol=False)
    M = p.get('moi')
    if M:
        t = (q - q0) / n; k = M.get('k', 1.); pose = M.get('pose', 'calme')
        if 'k2' in M:
            a = M.get('a', .2); u = max(0., min(1., (t - a) / M.get('d', .35))); e = u * u * (3 - 2 * u); k = k + (M['k2'] - k) * e + (.07 * math.sin(q * 1.6) if 0 < u < 1 else 0)
            if u > .2: pose = M.get('pose2', pose)
        pos = (M.get('x', 0.), M.get('y', 4.), 0)
        sprite(Q, q, pos, .60 * k, lambda c: (creature(c, q, pose), etincelles(c, q, 0, -1., .9)), (-2.1, 2.1, -4.6, .25), sombra=0, vol=False)
        pt, d, f = proj(q, (pos[0], pos[1], 1.0 * k)); Q.brilho(float(pt[0]), float(pt[1]), float(f / d * 1.9 * k), '#FF7A28', .32 + .08 * math.sin(q * .9))
    if p.get('fonte'):
        o = p['fonte']; t = q - q0
        def fn(c):
            """une porte en acier qui fond : le haut s'affaisse et coule"""
            R = random.Random(8); e = min(1., t / 50.)
            c.drawPath(ret(215, 420, 865, 1290, 12), F('#3A3A46')); c.drawPath(ret(215, 420, 865, 1290, 12), S(16, N))
            top = [(250 + i * 58, 470 + e * (170 + 190 * math.sin(i * .9 + .6) ** 2 + R.uniform(-40, 60)) + 8 * math.sin(q * .4 + i)) for i in range(11)]
            g = cur([(250, 1270)] + top + [(830, 1270)], True, .5)
            c.drawPath(g, F('#A8AEBC', 1, gl((250, 500), (830, 1250), ['#D0D6E2', '#A8AEBC', '#6A7080']))); c.drawPath(g, S(14, N))
            c.drawPath(el(740, 1050, 40, 40), S(20, '#4A4E5A')); c.drawPath(el(740, 1050, 40, 40), S(8, '#D0D6E2'))
            h = cur(top); c.drawPath(h, S(58, '#FF6A1E')); c.drawPath(h, S(24, '#FFD850'))
            for j, (x, y) in enumerate(top[1:-1]):
                l = max(0, t - R.uniform(0, 12)) * R.uniform(5, 12); w = R.uniform(22, 44); y1 = min(1270, y + l)
                c.drawLine(x, y, x, y1, S(w + 12, '#5A1808')); c.drawLine(x, y, x, y1, S(w, '#FF6A1E')); c.drawPath(el(x, y1, w * .7, w * .8), F('#FF8A28'))
            c.drawPath(el(540, 1290, 120 + 260 * e, 20 + 30 * e), F('#FF6A1E')); c.drawPath(el(540, 1290, 80 + 180 * e, 10 + 16 * e), F('#FFC83A'))
        Q.pinta(fn); Q.brilho(540, 800, 700, '#FF7A28', .45)
    if p.get('dossier'):
        d = p['dossier']; Q.pinta(lambda c: dossier(c, q, d, (q - q0) / n >= d.get('feu', 9)))
    if p.get('extincteur'):
        d = p['extincteur']; Q.pinta(lambda c: extincteur(c, q, d))
    if p.get('bougie'):
        d = p['bougie']; Q.pinta(lambda c: bougie(c, q, d)); Q.brilho(d.get('x', 540), d.get('y', 1280) - 180 * d.get('s', 1.), 320, '#FFB060', .4)
    if p.get('mains'):
        def fm(c): mains(c, q, p['mains'])
        Q.pinta(fm)
    if p.get('mousse'):
        o = p['mousse']; t = q - q0 - int(n * o.get('a', 0.))
        if t >= 0: Q.pinta(lambda c: mousse(c, q, t, o))
