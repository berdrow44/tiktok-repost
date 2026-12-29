# SCP-096 (moi, grande creature pale), la photo de mon visage, le sac et les eclats de porte : champs "moi", "photo", "sac", "eclats".
from acteurs import *
import plano
N = '#1A1020'; P1, P2, P3 = '#F4F1EC', '#D3CEDA', '#A49CB4'

def membre(c, pts, w):
    g = cur(pts); c.drawPath(g, S(w + .075, N)); c.drawPath(g, S(w, P1)); c.drawPath(g, S(w * .28, P2))

def main(c, x, y, ang, k=1.):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(k, k)
    for i, u in enumerate((-.19, -.065, .065, .19)):
        membre(c, [(u * .6, 0), (u, .24), (u * 1.12, .46 + .06 * (i in (1, 2)))], .075)
    c.drawPath(el(0, 0, .19, .17), F(P1)); c.drawPath(el(0, 0, .19, .17), S(.038, N)); c.restore()

def tete(c, q, bouche=0., yeux=1.):
    """tete centree en (0,0), rayon .5 ; bouche : 0 fermee -> 1 hurlement geant"""
    d = .62 * bouche
    h = cur([(-.42, -.34), (0, -.55), (.42, -.34), (.50, .06), (.36, .40 + d), (0, .52 + d), (-.36, .40 + d), (-.50, .06)], True)
    c.drawPath(h, F(P1, 1, gl((-.4, -.5), (.45, .6), ['#FFFFFF', P1, P2]))); c.drawPath(h, S(.055, N))
    for s in (-1, 1):
        c.drawPath(el(s * .20, -.10, .135, .115), F('#3A2A48'))
        if yeux: c.drawPath(el(s * .20, -.10, .058, .058), F('#FFFFFF'))
        c.drawPath(cur([(s * .06, -.27), (s * .20, -.25), (s * .36, -.33)]), S(.035, N))
        if bouche < .5: c.drawLine(s * .21, .04, s * .23, .22 + .04 * math.sin(q * .3 + s), S(.045, '#A63CF0'))
    if bouche < .08:
        c.drawPath(cur([(-.17, .27), (-.05, .23), (.06, .27), (.17, .24)]), S(.038, N))
    else:
        m = cur([(-.25, .14), (0, .08), (.25, .14), (.27, .30 + d * .7), (0, .42 + d), (-.27, .30 + d * .7)], True)
        c.drawPath(m, F('#1C0A28')); c.drawPath(m, S(.05, N))
        for i in range(-3, 4):
            u = i * .060; y = .115 + .006 * i * i; g = ret(u - .024, y, u + .024, y + .075, .01); c.drawPath(g, F('#FFFDF4'))
            if abs(i) < 3: y = .36 + d - .010 * i * i; g = ret(u - .024, y - .06, u + .024, y + .005, .01); c.drawPath(g, F('#FFFDF4'))

def creature(c, q, pose):
    tr = (.030 if pose == 'cache' else .055 if pose == 'crie' else .006) * math.sin(q * 2.4)
    br = .025 * math.sin(q * .22)
    for s in (-1, 1): membre(c, [(s * .16, -1.55), (s * .30, -.80), (s * .24, -.05)], .17); c.drawPath(el(s * .30, -.03, .20, .09), F(P1)); c.drawPath(el(s * .30, -.03, .20, .09), S(.035, N))
    t = cur([(-.40 + tr, -2.72 + br), (0 + tr, -2.86 + br), (.40 + tr, -2.72 + br), (.25, -2.05), (.24, -1.50), (0, -1.40), (-.24, -1.50), (-.25, -2.05)], True)
    c.drawPath(t, F(P1, 1, gl((-.4, -2.8), (.45, -1.4), ['#FFFFFF', P1, P2]))); c.drawPath(t, S(.055, N))
    for k in range(3): c.drawPath(cur([(-.17, -2.34 + k * .18), (0, -2.28 + k * .18), (.17, -2.34 + k * .18)]), S(.022, P3))
    hy = -3.28 + br + (.10 if pose == 'cache' else 0)
    if pose == 'crie':
        for s in (-1, 1):
            membre(c, [(s * .36, -2.66), (s * 1.05, -2.45 + tr), (s * 1.28, -3.35 - tr * 2)], .15); main(c, s * 1.28, -3.45 - tr * 2, 180 + s * 20, 1.1)
    elif pose == 'sac':
        for s in (-1, 1): membre(c, [(s * .36, -2.66), (s * .60, -1.70), (s * .52, -.82)], .15); main(c, s * .52, -.80, -s * 6)
    c.save(); c.translate(tr * 1.5, hy)
    if pose == 'sac': sac_(c, 0, .02, 1.)
    else: c.rotate(3 * math.sin(q * .15) if pose != 'cache' else 7); tete(c, q, 1. if pose == 'crie' else 0., 1)
    c.restore()
    if pose == 'cache':
        for s in (-1, 1):
            membre(c, [(s * .36, -2.66), (s * .70 , -2.02 + br), (s * .24 + tr, -2.86 + br)], .15)
            main(c, s * .22 + tr * 2, -2.98 + br, 180 + s * 9, 1.28)
        for i in range(4):
            u = (q * .035 + i * .25) % 1; x = (-1) ** i * (.16 + .05 * i); c.drawPath(el(x, -2.62 + 1.5 * u * u, .045, .065), F('#A63CF0', 1 - u))
    elif pose == 'leve':
        for s in (-1, 1):
            membre(c, [(s * .36, -2.66), (s * .74, -1.95), (s * .52, -2.30)], .15); main(c, s * .50, -2.36, 180 + s * 35, 1.05)

def sac_(c, x, y, k):
    c.save(); c.translate(x, y); c.scale(k, k)
    b = cur([(-.52, -.40), (-.20, -.62), (.06, -.50), (.28, -.66), (.54, -.38), (.50, .46), (.26, .58), (0, .50), (-.28, .60), (-.54, .44)], True)
    c.drawPath(b, F('#B8864A', 1, gl((-.5, -.5), (.5, .5), ['#D8A866', '#B8864A', '#7A5228']))); c.drawPath(b, S(.055, N))
    for a, b_ in (((-.30, -.30), (-.22, .20)), ((.24, -.36), (.32, .05)), ((-.05, .10), (.04, .40))): c.drawLine(*a, *b_, S(.030, '#6A4420'))
    c.drawPath(cur([(-.50, .40), (0, .30), (.50, .40)]), S(.070, '#5A3A20')); c.restore()

def photo(c, q, P):
    """un polaroid avec mon visage, tenu devant nous"""
    c.save(); c.translate(P.get('x', 540), P.get('y', 1300) + 8 * math.sin(q * .2)); k = P.get('s', 1.); c.scale(k, k); c.rotate(P.get('r', -7) + 1.2 * math.sin(q * .9))
    r = ret(-210, -250, 210, 270, 18); c.drawPath(r, S(20, '#0C0610')); c.drawPath(r, F('#FBF7F0'))
    z = ret(-180, -222, 180, 170, 8); c.drawPath(z, F('#4A4258')); c.save(); c.clipPath(z, doAntiAlias=True); c.translate(0, -40); c.scale(285, 285); tete(c, q, 0., 1); c.restore()
    texte(c, 'SCP-096', 0, 235, 58, '#1C1420'); c.restore()

def dessine(Q, q, i, acteurs):
    p = plano.D['plans'][i]; q0, q1 = plano.T['plans'][i]
    M = p.get('moi')
    if M:
        pose = M.get('pose', 'cache')
        if M.get('puis') and q - q0 >= (q1 - q0) * M.get('a', .5): pose = M['puis']
        sprite(Q, q, (M.get('x', 0.), M.get('y', 4.), 0), .60, lambda c: creature(c, q, pose), (-1.9, 1.9, -4.5, .25), sombra=.45)
    if p.get('photo'): Q.pinta(lambda c: photo(c, q, p['photo']))
    if p.get('sac'):
        s = p['sac']
        def fn(c):
            c.save(); c.translate(s.get('x', 540), s.get('y', 1400) + 10 * math.sin(q * .2)); c.scale(s.get('s', 330), s.get('s', 330)); sac_(c, 0, 0, 1.); c.restore()
        Q.pinta(fn)
    if p.get('eclats'):
        t = q - q0 - int((q1 - q0) * p['eclats'].get('a', .15))
        if 0 <= t < 30:
            R = random.Random(7)
            def fn(c):
                for j in range(22):
                    an = R.uniform(0, 6.28); v = R.uniform(18, 46); s = R.uniform(25, 95); x = 540 + math.cos(an) * v * (t + 3); y = 960 + math.sin(an) * v * (t + 3) + 1.3 * t * t
                    c.save(); c.translate(x, y); c.rotate(R.uniform(0, 360) + t * R.uniform(-14, 14))
                    g = pol([(-s, -s * .3), (-s * .2, -s * .6), (s, -s * .1), (s * .3, s * .55), (-s * .5, s * .4)]); c.drawPath(g, F(R.choice(('#8A8E98', '#B4B8C2', '#60646E')))); c.drawPath(g, S(9, N)); c.restore()
            Q.pinta(fn)
