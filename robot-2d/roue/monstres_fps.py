"""monstres_fps : créatures détaillées pour les vues première personne. Look original : SCP-966 et le Wendigo."""
import math
import numpy as np
from max2d import *
import max2d as M
import fps3d as F
from horreur_peau import horreur
S = math.sin


def squelette(d, A, q, col, aL, aR, sp, lev, fin=1.0, griffes=2.4, sabots=False, poil=None, rg=None):
    """corps maigre et voûté commun : jambes, bassin, cage, bras ; renvoie les mains"""
    dk, md, lt = shade_of(col, .6), shade_of(col, .3), light_of(col, .35); w1 = max(1, int(q * .003))
    for s in (-1, 1):
        l = lev[s]; hp, kn, hk, ft = A(s * .055, .45), A(s * .105, .285 + l), A(s * .070, .13 + l), A(s * .098, .018 + l)
        limb(d, [hp, kn], q * .056 * fin, col); limb(d, [kn, hk], q * .036 * fin, col); limb(d, [hk, ft], q * .028 * fin, col)
        d.ellipse([kn[0] - q * .028, kn[1] - q * .028, kn[0] + q * .028, kn[1] + q * .028], fill=md); d.line([lerp(hp, kn, .15), lerp(hp, kn, .85)], fill=dk, width=w1 * 2)
        if poil: fur(d, hp, kn, q * .075, q * .8, poil, rg, 130, q * .035); fur(d, kn, hk, q * .05, q * .8, poil, rg, 70, q * .028)
        if sabots: d.polygon([(ft[0] - q * .022, ft[1] - q * .02), (ft[0] + q * .022, ft[1] - q * .02), (ft[0] + q * .036, ft[1] + q * .02), (ft[0] - q * .036, ft[1] + q * .02)], fill=(26, 20, 20))
        else:
            for z in (-1, 0, 1): b = (ft[0] + z * q * .026, ft[1] + q * .014); limb(d, [ft, b], q * .014, col); d.polygon([(b[0] - q * .006, b[1]), (b[0] + q * .006, b[1]), (b[0] + z * q * .008, b[1] + q * .028)], fill=(212, 204, 180))
    d.polygon([A(-.120, .775), A(-.128, .70), A(-.070, .56), A(-.076, .46), A(-.040, .42), A(.040, .42), A(.076, .46), A(.070, .56), A(.128, .70), A(.120, .775), A(.05, .825), A(-.05, .825)], fill=col)
    d.polygon([A(-.058, .565), A(0, .60), A(.058, .565), A(.040, .48), A(-.040, .48)], fill=shade_of(col, .45))
    d.line([A(0, .78), A(0, .60)], fill=md, width=w1 * 3)
    for i in range(7):
        v = .755 - i * .027; w = .106 - i * .0065
        for s in (-1, 1): C = [A(s * w * z, v + .012 * S(z * 2.6) - .036 * z * z) for z in np.linspace(.08, 1, 8)]; d.line(C, fill=dk, width=max(2, int(q * .008)), joint="curve"); d.line([(x, y - q * .008) for x, y in C], fill=lt, width=max(1, int(q * .004)), joint="curve")
    if poil: fur(d, A(-.11, .80), A(.11, .80), q * .06, q * .8, poil, rg, 300, q * .075); [fur(d, A(s * .06, .47), A(s * .02, .44), q * .06, q * .8, poil, rg, 90, q * .07) for s in (-1, 1)]
    out = {}
    for s, a in ((-1, aL), (1, aR)):
        a = (a[0] - s * 14 * sp * .8, a[1] + s * 22 * sp * .8); S0 = A(s * .118, .765); e, m = arm_pts(*S0, q * .245, q * .255, a[0], a[1], s)
        limb(d, [S0, e], q * .038 * fin, col); limb(d, [e, m], q * .030 * fin, col); [d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c) for p, r, c in ((S0, q * .036, col), (e, q * .023, md))]
        d.line([lerp(S0, e, .1), lerp(S0, e, .9)], fill=dk, width=w1 * 2); d.line([lerp(e, m, .1), lerp(e, m, .9)], fill=dk, width=w1 * 2)
        if poil: fur(d, S0, e, q * .055, q * .8, poil, rg, 90, q * .045); fur(d, e, m, q * .04, q * .8, poil, rg, 60, q * .035)
        hand(d, m, e, q * 1.0, shade_of(col, .25), griffes, True); out[s] = m
    return out


def _base(x, y, h, walk):
    ims, d, P = calque(-260, -260, W + 260, H + 160, 1.0, (30, 26, 26)); X, Y = P(x, y); sp = S(walk) if walk is not None else 0
    lev = {-1: max(0, sp) * .09, 1: max(0, -sp) * .09}; X += sp * h * .014; br = .006 * S(M.NOW * 2.6)
    return ims, d, (lambda u, v: (X + u * h, Y - (v + (br if v > .4 else 0)) * h)), sp, lev


def scp966(img, x, y, h, aL=(20, 8), aR=(20, 8), walk=None, gueule=.4, tilt=0.0):
    """prédateur glabre : crâne étiré, bouche fendue pleine d'aiguilles, yeux laiteux, griffes immenses"""
    col = (176, 166, 158); ims, d, A, sp, lev = _base(x, y, h, walk); q = h; squelette(d, A, q, col, aL, aR, sp, lev, 1.0, 2.7)
    limb(d, [A(0, .79), A(tilt * .03, .87)], q * .050, shade_of(col, .25)); hx, hy = A(tilt * .06, .905); ct, st = math.cos(tilt), math.sin(tilt)
    B = lambda u, v: (hx + (u * ct - v * st) * q, hy + (u * st + v * ct) * q); el = lambda u, v, a, b, c: d.polygon([B(u + a * math.cos(z), v + b * S(z)) for z in np.arange(0, 6.28, .2)], fill=c)
    J = .075 * gueule; pg = lambda p, c: d.polygon([B(*z) for z in p], fill=c)
    pg([(-.058, -.062), (-.045, -.092), (-.026, -.113), (-.009, -.121), (.009, -.121), (.026, -.113), (.045, -.092), (.058, -.062), (.066, -.02), (.056, .035), (.036, .078 + J), (0, .092 + J), (-.036, .078 + J), (-.056, .035), (-.066, -.02)], col)
    for s in (-1, 1): el(s * .031, -.022, .023, .017, shade_of(col, .75)); el(s * .031, -.020, .013, .011, (20, 12, 14)); el(s * .031, -.020, .0072, .0072, (250, 250, 240)); d.line([B(s * .008, -.048), B(s * .032, -.046), B(s * .058, -.030)], fill=shade_of(col, .6), width=max(2, int(q * .005)), joint="curve"); d.line([B(s * .056, .0), B(s * .040, .04)], fill=shade_of(col, .5), width=max(2, int(q * .004)))
    for s in (-1, 1): el(s * .006, .012, .0035, .008, (24, 14, 16))
    pg([(-.052, .022), (-.022, .036), (0, .038), (.022, .036), (.052, .022), (.040, .058 + J), (0, .074 + J), (-.040, .058 + J)], (28, 6, 10))
    for i in range(13):
        u = -.044 + i * .0073; k = 1 - (u / .06) ** 2; pg([(u - .003, .026 + .012 * k), (u + .003, .026 + .012 * k), (u, .026 + .012 * k + .013 + .022 * gueule)], (236, 228, 204)); pg([(u * .85 - .003, .056 + .014 * k + J), (u * .85 + .003, .056 + .014 * k + J), (u * .85, .050 + .010 * k + J * .62)], (224, 214, 188))
    ims = horreur(ims, 66, .9, .85); relief(img, ims, -260, -260, h, 1.0)


def _bois(d, p, a, l, e, n, rg, s):
    """un bois de cerf : tige courbe et andouillers"""
    pts = [p]
    for i in range(7): a += s * .11 * (1 if i < 3 else -1.5); p = (p[0] + math.cos(a) * l / 7, p[1] - S(a) * l / 7); pts.append(p)
    for i, (u, v) in enumerate(zip(pts, pts[1:])): w = max(2, int(e * (1 - i * .11))); limb(d, [u, v], w, (112, 92, 72)); d.line([(u[0] - w * .2, u[1]), (v[0] - w * .2, v[1])], fill=(168, 146, 116), width=max(1, w // 4))
    if n:
        for i in (2, 4, 5): _bois(d, pts[i], a + s * (-1.0 if i == 2 else -.75) * (1 if i != 4 else -.6), l * (.40 - .03 * i), e * .55, 0, rg, s)


def wendigo(img, x, y, h, aL=(22, 8), aR=(22, 8), walk=None, gueule=.3, tilt=0.0, yeux=1.0):
    """affamé, trois mètres : crâne de cerf fendu, grands bois, pelage gelé, sabots, bras jusqu'aux genoux"""
    col = (118, 106, 100); poil = (50, 42, 42); ims, d, A, sp, lev = _base(x, y, h, walk); q = h; rg = np.random.default_rng(4)
    squelette(d, A, q, col, aL, aR, sp, lev, .95, 2.5, True, poil, rg)
    limb(d, [A(0, .78), A(tilt * .03, .86)], q * .07, poil); fur(d, A(-.03, .88), A(0, .76), q * .15, q * .8, poil, rg, 320, q * .075)
    hx, hy = A(tilt * .06, .880); ct, st = math.cos(tilt), math.sin(tilt); B = lambda u, v: (hx + (u * ct - v * st) * q, hy + (u * st + v * ct) * q); pg = lambda p, c: d.polygon([B(*z) for z in p], fill=c); os_ = (206, 194, 168); J = .055 * gueule
    for s in (-1, 1): _bois(d, B(s * .034, -.070), math.pi / 2 - s * .75 - tilt, q * .31, q * .020, 1, rg, s)
    pg([(-.026, .03), (.026, .03), (.022, .115 + J), (.010, .135 + J), (-.010, .135 + J), (-.022, .115 + J)], shade_of(os_, .45)); pg([(-.020, .05), (.020, .05), (.014, .118 + J), (-.014, .118 + J)], (24, 8, 10))
    pg([(-.048, -.072), (-.020, -.092), (.020, -.092), (.048, -.072), (.062, -.030), (.050, .008), (.031, .045), (.026, .098), (.012, .116), (-.012, .116), (-.026, .098), (-.031, .045), (-.050, .008), (-.062, -.030)], os_)
    for s in (-1, 1):
        pg([(s * .016, -.026), (s * .036, -.042), (s * .054, -.026), (s * .046, .000), (s * .026, .002)], (16, 9, 10)); r = q * .0085; c = B(s * .036, -.020)
        if yeux: d.ellipse([c[0] - r * 1.8, c[1] - r * 1.8, c[0] + r * 1.8, c[1] + r * 1.8], fill=(120, 60, 16)); d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(255, 226, 150))
        pg([(s * .003, .062), (s * .012, .050), (s * .013, .088), (s * .004, .098)], (26, 14, 14)); d.line([B(s * .046, .006), B(s * .030, .040), B(s * .026, .09)], fill=shade_of(os_, .5), width=max(2, int(q * .004)), joint="curve")
        for i in range(4): u = s * (.007 + i * .0055); pg([(u - .0025, .108 - i * .003), (u + .0025, .108 - i * .003), (u, .124 + J * .5 - i * .002)], (240, 232, 208))
    d.line([B(.004, -.09), B(-.006, -.06), B(.006, -.035), B(-.002, -.005), B(.005, .02)], fill=(60, 44, 38), width=max(2, int(q * .005)), joint="curve"); d.line([B(-.006, -.06), B(-.022, -.05)], fill=(60, 44, 38), width=max(1, int(q * .003)))
    ims = horreur(ims, 31, .4, .7); relief(img, ims, -260, -260, h, 1.0)


def sprite(fn, nom, t, v, h=1150, **k):
    """créature détourée ; v = vitesse de marche (0 = debout), 8 poses en boucle"""
    n = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    k = {a: (round(b, 1) if isinstance(b, float) else b) for a, b in k.items()}
    def d(im): M.horloge(n * .2); fn(im, 540, 1650, h, walk=n * math.pi / 4 if v else None, **k)
    now = M.NOW; sp = F.sprite((nom, n, bool(v), h, tuple(sorted(k.items()))), d, h); M.horloge(now); return sp
