# KRAMPUS, 2e histoire : le défilé de la Krampusnacht (tu comptes treize Krampus au lieu de douze). Même look original que dessins/max_krampus.py :
# masque de bois sculpté et fendu, yeux ambrés, corne cassée réparée au fil de fer, fourrure gelée, sabots, bras trop longs et chaînes, cloche rouillée, hotte d'osier et petites mains pâles. Aucun gore.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
from max2d import *
import max2d as M

CHAUD = (1.0, .74, .42); LUNE = (.58, .70, 1.0); BOIS = (150, 98, 58); FOUR = (52, 40, 34); GIVRE = (200, 218, 232); AMBRE = (255, 172, 50)
ROUILLE = (122, 58, 32); OSIER = (150, 112, 62); PALE = (226, 222, 212); FER = (78, 80, 86); PIERRE = (104, 96, 88); NEIGE = (226, 234, 246)
s_ = math.sin; c_ = math.cos

# ================= décors (dessinés une fois) =================
def pierres(c, x0, y0, x1, y1, base, seed, bw=150, bh=96):
    r = np.random.default_rng(seed); c.r((x0, y0, x1, y1), mix(base, (0, 0, 0), .6)); y = y0; row = 0
    while y < y1:
        h = bh * r.uniform(.8, 1.2); x = x0 - r.uniform(0, bw)
        while x < x1:
            w = bw * r.uniform(.7, 1.4); k = jit(base, r, 14); a, b, A, B = x + 4, y + 4, x + w - 4, y + h - 4
            c.rr((a, b, A, B), min(w, h) * .28, k); c.l([(a + 10, b + 3), (A - 10, b + 3)], 2, mix(k, (255, 255, 255), .18)); c.l([(a + 8, B - 2), (A - 8, B - 2)], 3, mix(k, (0, 0, 0), .45))
            for _ in range(14): X, Y = r.uniform(a + 6, A - 6), r.uniform(b + 6, B - 6); q = r.uniform(1, 4); c.e((X - q, Y - q * .7, X + q, Y + q * .7), mix(k, (0, 0, 0), r.uniform(.1, .35)))
            if r.random() < .25: c.soft(lambda d: d.ellipse([a + 10, b + h * .3, a + w * .6, B + 20], fill=255), 10, (30, 40, 26), .25)      # mousse, humidité
            x += w
        y += h; row += 1
def poutres(c, y0, n, col, seed):
    r = np.random.default_rng(seed)
    for i in range(n): x = 60 + i * (W - 120) / max(1, n - 1); wood(c, x - 34, 0, x + 34, y0, col, True, seed + i); c.l([(x - 34, 0), (x - 34, y0)], 3, (14, 10, 8))
    wood(c, 0, y0 - 70, W, y0, mix(col, (0, 0, 0), .15), False, seed + 9); c.l([(0, y0), (W, y0)], 4, (16, 12, 10))
def tonneau(c, x, y, w, h, seed):
    r = np.random.default_rng(seed); c.soft(lambda d: d.ellipse([x - w * .6, y - 20, x + w * .6, y + 26], fill=255), 12, a=.7)
    c.p([(x - w * .46, y - h), (x + w * .46, y - h), (x + w * .5, y - h * .5), (x + w * .46, y), (x - w * .46, y), (x - w * .5, y - h * .5)], (110, 70, 40))
    for i in range(7): u = -.42 + i * .14; c.l([(x + u * w, y - h + 4), (x + u * w * 1.08, y - h * .5), (x + u * w, y - 4)], 2.4, (70, 42, 24))
    for v in (.12, .42, .58, .88): c.l([(x - w * (.47 + .03 * s_(v * 3.1)), y - h * v), (x + w * (.47 + .03 * s_(v * 3.1)), y - h * v)], 9, (48, 44, 42)); c.l([(x - w * .47, y - h * v - 3), (x + w * .47, y - h * v - 3)], 2, (130, 120, 110))
    c.e((x - w * .46, y - h - 22, x + w * .46, y - h + 22), (92, 60, 36)); c.e((x - w * .40, y - h - 16, x + w * .40, y - h + 16), (128, 86, 52))
def pot(c, x, y, w, h, col):
    c.rr((x - w / 2, y - h, x + w / 2, y), 10, (180, 196, 190, 120)); c.rr((x - w / 2 + 5, y - h * .7, x + w / 2 - 5, y - 4), 8, col); c.r((x - w / 2 - 3, y - h - 14, x + w / 2 + 3, y - h + 2), (150, 120, 80)); c.l([(x - w / 2 + 8, y - h + 10), (x - w / 2 + 8, y - 12)], 3, (240, 250, 245, 140))
def porte_bois(c, x0, y0, x1, y1, seed, lum=1.0):
    wood(c, x0, y0, x1, y1, (96, 62, 38), True, seed); n = 5
    for i in range(1, n): x = x0 + (x1 - x0) * i / n; c.l([(x, y0), (x, y1)], 4, (30, 20, 14)); c.l([(x + 3, y0), (x + 3, y1)], 1.5, (150, 110, 74))
    for v in (.16, .82):
        y = y0 + (y1 - y0) * v; c.r((x0, y - 16, x1, y + 16), (52, 50, 50)); c.l([(x0, y - 15), (x1, y - 15)], 2, (130, 128, 124))
        for k in range(6): X = x0 + 30 + k * (x1 - x0 - 60) / 5; c.e((X - 7, y - 7, X + 7, y + 7), (34, 32, 32)); c.e((X - 5, y - 6, X + 3, y + 2), (150, 146, 140))
    mx = x0 + (x1 - x0) * .78; my = y0 + (y1 - y0) * .5; c.rr((mx - 34, my - 70, mx + 34, my + 70), 8, (44, 42, 40)); c.e((mx - 11, my - 26, mx + 11, my - 4), (8, 6, 6)); c.p([(mx - 6, my - 10), (mx + 6, my - 10), (mx + 10, my + 22), (mx - 10, my + 22)], (8, 6, 6))
    c.e((mx - 30, my + 26, mx + 30, my + 86), None, (60, 58, 56), 9)
def soleil_neige(c, x0, y0, x1, y1, seed):     # neige au sol, bosselée
    r = np.random.default_rng(seed); c.grad((x0, y0, x1, y1), (150, 168, 200), (206, 218, 236))
    for _ in range(60): X, Y = r.uniform(x0, x1), r.uniform(y0, y1); w = r.uniform(60, 260); c.soft(lambda d: d.ellipse([X - w, Y - w * .12, X + w, Y + w * .12], fill=255), 14, (240, 246, 255), .35)
    for _ in range(40): X, Y = r.uniform(x0, x1), r.uniform(y0, y1); w = r.uniform(40, 160); c.soft(lambda d: d.ellipse([X - w, Y, X + w, Y + w * .14], fill=255), 10, (90, 110, 150), .22)
def chalet(c, x, y, w, h, seed, lit=(1, 1), toit=1.0):
    r = np.random.default_rng(seed); wood(c, x - w / 2, y - h, x + w / 2, y, (92, 60, 40), False, seed); c.r((x - w / 2, y - h * .3, x + w / 2, y), (120, 116, 110)); pierres(c, x - w / 2, y - h * .3, x + w / 2, y, (120, 114, 108), seed, 50, 30)
    rh = w * .55 * toit; c.p([(x - w * .64, y - h + 8), (x, y - h - rh), (x + w * .64, y - h + 8)], (60, 40, 30)); c.p([(x - w * .66, y - h + 2), (x, y - h - rh - 16), (x + w * .66, y - h + 2), (x + w * .6, y - h - 12), (x, y - h - rh - 2), (x - w * .6, y - h - 12)], NEIGE)
    for k in range(int(w / 16)): X = x - w * .62 + k * 16 + r.uniform(-4, 4); L = r.uniform(8, 26); c.p([(X - 3, y - h + 4), (X + 3, y - h + 4), (X, y - h + 4 + L)], (210, 226, 240))
    for j, on in enumerate(lit):
        X = x + (j - (len(lit) - 1) / 2) * w * .42; Y = y - h * .62; ww, hh = w * .16, h * .22
        c.r((X - ww - 10, Y - hh - 10, X + ww + 10, Y + hh + 10), (54, 36, 24)); c.r((X - ww, Y - hh, X + ww, Y + hh), (255, 196, 110) if on else (24, 30, 44)); c.l([(X, Y - hh), (X, Y + hh)], 5, (54, 36, 24)); c.l([(X - ww, Y), (X + ww, Y)], 5, (54, 36, 24))
        c.r((X - ww - 10, Y + hh + 6, X + ww + 10, Y + hh + 18), NEIGE)
        wood(c, X - ww - 12 - ww * .55, Y - hh - 10, X - ww - 12, Y + hh + 10, (40, 70, 52), True, seed + j); wood(c, X + ww + 12, Y - hh - 10, X + ww + 12 + ww * .55, Y + hh + 10, (40, 70, 52), True, seed + j + 3)
    c.r((x + w * .22, y - h - rh * .7, x + w * .32, y - h - rh * .2), (70, 60, 56)); c.r((x + w * .20, y - h - rh * .74, x + w * .34, y - h - rh * .68), NEIGE)
def montagnes(c, seed, y=900):
    r = np.random.default_rng(seed)
    for k, (yy, col, amp) in enumerate(((y - 380, (52, 64, 96), 300), (y - 160, (40, 50, 80), 220), (y, (30, 38, 62), 150))):
        pts = [(-50, H)]; x = -50; pk = []
        while x < W + 100: hh = yy - r.uniform(0, amp); pts.append((x, hh)); pk.append((x, hh)); x += r.uniform(90, 200)
        pts += [(W + 100, H)]; c.p(pts, col)
        for j in range(1, len(pk) - 1):
            (xa, ya), (xp, yp), (xb, yb) = pk[j - 1], pk[j], pk[j + 1]
            if yp < ya and yp < yb:
                L = [(xp, yp)] + [(xp + (xb - xp) * f, yp + (yb - yp) * f) for f in (.30,)] + [(xp + (xb - xp) * .18, yp + (yb - yp) * .42), (xp + (xb - xp) * .05, yp + (yb - yp) * .26), (xp - (xp - xa) * .10, yp + (ya - yp) * .40), (xp - (xp - xa) * .22, yp + (ya - yp) * .24), (xp - (xp - xa) * .32, yp + (ya - yp) * .32)]
                c.p(L, mix(NEIGE, col, .2 + k * .15))
def ciel(c, seed, lune=(800, 300)):
    r = np.random.default_rng(seed); c.grad((0, 0, W, H), (6, 10, 26), (44, 58, 96))
    for _ in range(260): X, Y = r.uniform(0, W), r.uniform(0, 1100); q = r.uniform(.6, 2.2); c.e((X - q, Y - q, X + q, Y + q), (230, 236, 255, int(r.uniform(80, 255))))
    if lune: x, y = lune; c.soft(lambda d: d.ellipse([x - 260, y - 260, x + 260, y + 260], fill=255), 70, (120, 150, 210), .35); c.e((x - 92, y - 92, x + 92, y + 92), (236, 238, 226)); [c.e((x + a - b, y + d - b, x + a + b, y + d + b), (206, 208, 196)) for a, d, b in ((-30, -20, 22), (24, 30, 16), (34, -36, 11), (-20, 40, 9))]
def d_village():
    c = Cv(); ciel(c, 11, (820, 280)); montagnes(c, 12, 960); soleil_neige(c, 0, 1180, W, H, 13)
    c.p([(470, 1180), (610, 1180), (980, H), (60, H)], (176, 188, 212)); [c.l([(540 + u * 30, 1180), (540 + u * 380, H)], 6, (130, 144, 176)) for u in (-.5, .5)]
    for x, by, hh in ((60, 1220, 300), (980, 1200, 280), (150, 1170, 220), (900, 1160, 200), (30, 1500, 440), (1060, 1560, 470)): pine(c, x, by, hh, (26, 46, 40), int(x))
    c.p([(560, 1000), (590, 760), (620, 1000)], (60, 50, 50)); c.r((556, 1000, 624, 1180), (150, 140, 130)); c.p([(548, 1004), (590, 750), (632, 1004), (590, 790)], NEIGE); c.e((578, 860, 602, 884), (255, 210, 120)); c.r((586, 736, 594, 760), (40, 34, 30)); c.r((578, 742, 602, 748), (40, 34, 30))
    for x, y, w, h, sd, lit in ((200, 1190, 230, 160, 21, (1, 0)), (400, 1150, 150, 110, 22, (1,)), (760, 1160, 190, 130, 23, (0, 1)), (900, 1215, 240, 170, 24, (1, 1)), (120, 1390, 300, 210, 25, (1, 1)), (960, 1420, 320, 230, 26, (0, 1))): chalet(c, x, y, w, h, sd, lit)
    c.light([(820, 280, 600, 600, LUNE, .55), (200, 1150, 260, 200, CHAUD, .45), (900, 1180, 260, 200, CHAUD, .45), (120, 1330, 300, 240, CHAUD, .4), (960, 1360, 300, 240, CHAUD, .35)], (.62, .66, .82)); c.noise(4, 11); return c
def d_rue():      # ruelle entre les chalets, vue à hauteur d'enfant
    c = Cv(); ciel(c, 31, (560, 420)); montagnes(c, 32, 820); vx, vy = 540, 900
    c.p([(0, vy + 60), (W, vy + 60), (W, H), (0, H)], (170, 184, 210)); soleil_neige(c, 0, vy + 60, W, H, 33)
    for u in (-.42, -.14, .14, .42): c.l([(vx + u * 40, vy + 60), (vx + u * 900, H)], 10, (128, 142, 176))
    for sd in (-1, 1):
        for k, (a, b) in enumerate(((0, .25), (.25, .5), (.5, .72), (.72, .9))):
            xa, xb = vx + sd * (60 + 480 * a ** 1.6 * 1.2), vx + sd * (60 + 480 * b ** 1.6 * 1.2); ta, tb = vy - 40 - 900 * a ** 1.6, vy - 40 - 900 * b ** 1.6; ba, bb = vy + 60 + 1000 * a ** 1.6, vy + 60 + 1000 * b ** 1.6
            col = jit((96, 62, 42), np.random.default_rng(k + (sd + 2) * 9), 10); c.p([(xa, ta), (xb, tb), (xb, bb), (xa, ba)], col)
            for j in range(10): v = j / 10; c.l([(xa, ta + (ba - ta) * v), (xb, tb + (bb - tb) * v)], 1.5 + 2 * b, mix(col, (0, 0, 0), .4))
            m = lambda p, q, v: p + (q - p) * v
            if k % 2 == 0: wx0, wx1 = m(xa, xb, .25), m(xa, xb, .7); c.p([(wx0, m(ta, ba, .3) + (tb - ta) * .25), (wx1, m(tb, bb, .3) - (tb - ta) * .3), (wx1, m(tb, bb, .52) - (tb - ta) * .3), (wx0, m(ta, ba, .52) + (tb - ta) * .25)], (255, 200, 110) if (k + sd) % 4 else (30, 36, 52))
            c.p([(xa, ta - 30 - 40 * a), (xb, tb - 30 - 40 * b), (xb, tb + 6), (xa, ta + 6)], NEIGE)
            c.p([(xa, ba), (xb, bb), (xb, bb - 40 - 120 * b), (xa, ba - 30 - 120 * a)], (220, 228, 244))
    for sd, x, y, h in ((-1, 300, 1260, 520), (1, 820, 1180, 400)): c.r((x - 7, y - h, x + 7, y), (30, 28, 30)); c.rr((x - 30, y - h - 70, x + 30, y - h), 6, (40, 36, 34)); c.r((x - 22, y - h - 60, x + 22, y - h - 10), (255, 214, 140)); c.p([(x - 42, y - h - 70), (x + 42, y - h - 70), (x, y - h - 110)], (40, 36, 34)); c.p([(x - 44, y - h - 74), (x + 44, y - h - 74), (x, y - h - 116)], NEIGE)
    c.light([(560, 420, 520, 520, LUNE, .5), (300, 700, 280, 320, CHAUD, .7), (300, 1300, 330, 180, CHAUD, .45), (820, 760, 220, 260, CHAUD, .6), (820, 1200, 260, 140, CHAUD, .4)], (.55, .60, .78)); c.noise(4, 31); return c
def d_ext():        # la maison de dehors : façade, soupirail allumé, neige
    c = Cv(); ciel(c, 71, (180, 260)); montagnes(c, 72, 760); soleil_neige(c, 0, 1300, W, H, 73)
    wood(c, 40, 520, 1040, 1380, (98, 64, 42), False, 74); c.p([(-40, 540), (540, 140), (1120, 540)], (56, 38, 28)); c.p([(-60, 530), (540, 110), (1140, 530), (1100, 520), (540, 150), (-20, 520)], NEIGE)
    for x in (260, 820): c.r((x - 110, 640, x + 110, 900), (50, 34, 24)); c.r((x - 90, 660, x + 90, 880), (255, 196, 110) if x < 500 else (26, 32, 46)); c.l([(x, 660), (x, 880)], 8, (50, 34, 24)); c.l([(x - 90, 770), (x + 90, 770)], 8, (50, 34, 24)); c.r((x - 120, 892, x + 120, 912), NEIGE)
    c.r((40, 1100, 1040, 1380), (110, 104, 98)); pierres(c, 40, 1100, 1040, 1380, (110, 104, 98), 75, 80, 50)
    c.r((420, 1200, 660, 1330), (40, 28, 20)); c.r((436, 1214, 644, 1316), (255, 170, 80)); [c.r((450 + k * 48, 1214, 460 + k * 48, 1316), (40, 38, 36)) for k in range(5)]
    c.r((40, 1330, 1040, 1420), (220, 230, 246)); c.p([(-20, 1500), (W + 20, 1480), (W, H), (0, H)], (200, 212, 234))
    for x in range(-20, W + 60, 90): c.r((x, 1430, x + 22, 1600), (70, 50, 36)); c.p([(x - 4, 1430), (x + 26, 1430), (x + 11, 1400)], NEIGE)
    c.r((-20, 1470, W + 20, 1490), (70, 50, 36))
    c.light([(540, 1260, 300, 180, CHAUD, .8), (260, 770, 260, 240, CHAUD, .6), (180, 260, 500, 500, LUNE, .5)], (.50, .54, .72)); c.noise(4, 71); return c
# ================= le KRAMPUS (une seule fonction pour toute la vidéo) =================
def poils(d, p, q2, w, n, ln, rg, wd, sway=0.0, col=FOUR):
    L = math.hypot(q2[0] - p[0], q2[1] - p[1]) + 1; nx, ny = -(q2[1] - p[1]) / L, (q2[0] - p[0]) / L
    for _ in range(n):
        u = rg.random(); o = rg.uniform(-.5, .5); x = p[0] + (q2[0] - p[0]) * u + nx * o * w; y = p[1] + (q2[1] - p[1]) * u + ny * o * w; l = ln * rg.uniform(.6, 1.3); a = sway + rg.uniform(-.3, .3) + o * .5
        ex, ey = x + s_(a) * l, y + c_(a) * l; k = rg.random(); cc = shade_of(col, .45) if k < .5 else light_of(col, .10) if k < .9 else mixc(col, GIVRE, .25)
        d.line([(x, y), ((x + ex) / 2 + rg.uniform(-1, 1) * wd, (y + ey) / 2), (ex, ey)], fill=cc, width=wd)
        if rg.random() < .12: d.line([((x + 2 * ex) / 3, (y + 2 * ey) / 3), (ex, ey)], fill=GIVRE, width=wd)
def krampus(img, x, y, h, face=0.0, aL=(18, 10), aR=(18, 10), ombre=0.0, yeux=.7, pas=None, tete=0.0, dos=False, alpha=1.0, cloche=1.0, mains=1.0, bouche=0.0, hotte_on=True, masque=BOIS, casse=True, bottes=False):
    """x, y = pieds ; h = taille, cornes comprises. face : -1..1 tourne la tête. yeux : lueur ambrée. dos : vu de dos (la hotte devant). mains : petites mains qui sortent de la hotte (0..1)"""
    f = 2 if h < 1100 else 1.3 if h < 2400 else 1.0
    x0, y0, x1, y1 = max(-80, x - h * .44), max(-80, y - h * 1.12), min(W + 80, x + h * .44), min(H + 80, y + h * .04)
    if x1 - x0 < 10 or y1 - y0 < 10: return {}
    ims, d, P = calque(x0, y0, x1, y1, f, FOUR); q = h * f; X, Y = P(x, y); NW = M.NOW; sp = s_(pas) if pas is not None else 0.0; X += sp * q * .012; Y -= abs(sp) * q * .008
    A = lambda u, v: (X + u * q, Y - v * q); rg = np.random.default_rng(7); wd = max(1, int(q * .0028)); w1 = max(1, int(q * .0022)); pa = max(bouche, M.PARLE); sw = .06 * s_(NW * 1.3) + .1 * sp
    aL = (aL[0] + 4 * s_(NW * 1.3) + 12 * pa * s_(NW * 5), aL[1] + 6 * s_(NW * 1.7) + 10 * pa * s_(NW * 4)); aR = (aR[0] + 4 * s_(NW * 1.5 + 1) + 12 * pa * s_(NW * 4.6 + 1), aR[1] + 6 * s_(NW * 1.9 + 2))
    def hotte(big):
        a, b = (.20, .80) if big else (.13, .97); v0 = .46 if big else .64; pts = [A(-a + .02, v0), A(a - .02, v0), A(a, b), A(-a, b)]; d.polygon(pts, fill=shade_of(OSIER, .25))
        for j, v in enumerate(np.arange(v0, b, .026)):
            for i, u in enumerate(np.arange(-a, a, .03)): kk = (i + j) % 2; d.rounded_rectangle([*A(u + .002, v + .024), *A(u + .028, v + .003)], radius=max(1, int(q * .006)), fill=light_of(OSIER, .15) if kk else shade_of(OSIER, .1))
        for u in np.arange(-a + .015, a, .03): d.line([A(u, v0), A(u * (b - v0 + a) / (b - v0 + a), b)], fill=shade_of(OSIER, .5), width=w1)
        d.line([A(-a - .01, b), A(a + .01, b)], fill=shade_of(OSIER, .35), width=int(q * .022)); d.line([A(-a - .01, b + .006), A(a + .01, b + .006)], fill=light_of(OSIER, .3), width=w1 * 2)
        if mains > 0:
            for k, u in enumerate((-.14, -.06, .13) if big else (-.10, .10)):
                lv = (.035 + .035 * s_(NW * 2.3 + k * 2.1)) * mains; wg = .012 * s_(NW * 3.1 + k); e_ = A(u, b - .01); m_ = A(u + wg, b + lv)
                limb(d, [e_, m_], q * .016, PALE); hand(d, m_, e_, q * .26, PALE, 1.1)
    if not dos and hotte_on: hotte(False)
    for sg in (-1, 1):                                                               # jambes de bouc, sabots
        lv = max(0.0, sg * sp) * .04; hip, kn, hk, hf = A(sg * .065, .48), A(sg * .088, .31), A(sg * .058, .15 + lv), A(sg * .068, .012 + lv)
        limb(d, [kn, hk], q * .036, (50, 38, 32)); limb(d, [hk, hf], q * .026, (44, 34, 30)); limb(d, [hip, kn], q * .095, FOUR); poils(d, hip, kn, q * .09, 70, q * .07, rg, wd, sw, FOUR); poils(d, kn, hk, q * .05, 26, q * .045, rg, wd, sw)
        H_ = lambda du, dv: A(sg * .068 + du, lv + dv)
        if bottes: d.rounded_rectangle([*H_(-.04, .07), *H_(.05, -.004)], radius=max(2, int(q * .01)), fill=(40, 28, 20)); d.line([H_(-.04, .05), H_(.05, .05)], fill=(90, 64, 40), width=w1 * 2); continue
        d.polygon([H_(-.03, .02), H_(.03, .02), H_(.036, -.006), H_(-.036, -.006)], fill=(22, 20, 20)); d.line([H_(0, .02), H_(0, -.006)], fill=(70, 64, 60), width=w1 * 2); d.line([H_(-.026, .016), H_(.02, .016)], fill=(96, 90, 86), width=w1)
    T = [A(-.11, .46), A(.11, .46), A(.13, .56), A(.19, .70), A(.17, .775), A(.07, .815), A(-.07, .815), A(-.17, .775), A(-.19, .70), A(-.13, .56)]; d.polygon(T, fill=FOUR)
    for u in np.linspace(-.16, .16, 9): poils(d, A(u * .8, .80), A(u * .75, .47), q * .05, 34, q * .06, rg, wd, sw + u * .6)
    for u in np.linspace(-.12, .12, 7): poils(d, A(u, .49), A(u * 1.05, .44), q * .04, 12, q * .07, rg, wd, sw)
    for _ in range(40): u, v = rg.uniform(-.17, .17), rg.uniform(.70, .80); p = A(u, v); r_ = min(5 * f, q * rg.uniform(.002, .004)); d.ellipse([p[0] - r_, p[1] - r_, p[0] + r_, p[1] + r_], fill=(236, 244, 252))
    m = {}
    if not dos:                                                                      # ceinture et cloche rouillée
        d.line([A(-.125, .505), A(.125, .505)], fill=(70, 46, 30), width=int(q * .018)); d.line([A(-.125, .512), A(.125, .512)], fill=(120, 84, 54), width=w1)
        an = cloche * .38 * s_(NW * 3.2) + .3 * sp; pv = A(.075, .50); Bc = lambda lx, ly: (pv[0] + (lx * c_(an) + ly * s_(an)) * q, pv[1] + (-lx * s_(an) + ly * c_(an)) * q)
        d.line([Bc(0, 0), Bc(0, .022)], fill=(60, 40, 28), width=int(q * .008)); p1, p2 = Bc(-.006, .068), Bc(.006, .08); d.ellipse([min(p1[0], p2[0]), min(p1[1], p2[1]), max(p1[0], p2[0]), max(p1[1], p2[1])], fill=(30, 18, 12))
        d.polygon([Bc(-.016, .02), Bc(.016, .02), Bc(.021, .04), Bc(.031, .068), Bc(-.031, .068), Bc(-.021, .04)], fill=ROUILLE); d.line([Bc(-.031, .067), Bc(.031, .067)], fill=(60, 26, 14), width=max(2, int(q * .006))); d.line([Bc(-.012, .025), Bc(-.022, .062)], fill=(196, 120, 70), width=w1 * 2)
        for lx, ly, rr, cc in ((.008, .035, .004, (170, 96, 40)), (-.004, .052, .005, (70, 34, 20)), (.018, .058, .003, (180, 104, 46)), (-.016, .046, .003, (90, 40, 22))): p = Bc(lx, ly); d.ellipse([p[0] - rr * q, p[1] - rr * q, p[0] + rr * q, p[1] + rr * q], fill=cc)
        m["cloche"] = Bc(0, .05)
    for sg, ar in ((-1, aL), (1, aR)):                                               # bras trop longs, chaînes aux poignets
        S0 = A(sg * .18, .745); e, w_ = arm_pts(*S0, q * .25, q * .27, ar[0], ar[1], sg); th = math.atan2(w_[1] - e[1], w_[0] - e[0])
        hand(d, (w_[0] + c_(th) * q * .01, w_[1] + s_(th) * q * .01), e, q * 1.05, (66, 54, 48), 1.75, claws=True)
        limb(d, [S0, e], q * .072, FOUR); poils(d, S0, e, q * .07, 40, q * .05, rg, wd, sw); limb(d, [e, w_], q * .05, FOUR); poils(d, e, lerp(e, w_, .8), q * .05, 30, q * .04, rg, wd, sw)
        c0 = lerp(e, w_, .86); nx, ny = -s_(th), c_(th); d.line([(c0[0] + nx * q * .034, c0[1] + ny * q * .034), (c0[0] - nx * q * .034, c0[1] - ny * q * .034)], fill=FER, width=int(q * .022)); d.line([(c0[0] + nx * q * .034, c0[1] + ny * q * .034 - q * .006), (c0[0] - nx * q * .034, c0[1] - ny * q * .034 - q * .006)], fill=(160, 162, 168), width=w1)
        ch = .35 * s_(NW * 2.1 + sg) + .3 * sp; l = q * .02
        for k in range(1, 8):
            px, py = c0[0] + s_(ch + k * .03 * sg) * k * l, c0[1] + c_(ch) * k * l
            if k % 2: d.ellipse([px - q * .007, py - q * .012, px + q * .007, py + q * .012], outline=FER, width=max(2, int(q * .004)))
            else: d.line([(px, py - q * .012), (px, py + q * .012)], fill=(110, 112, 118), width=max(2, int(q * .006)))
        m[sg] = (w_[0] / f + x0, w_[1] / f + y0)
    hx, hy = A(face * .03 + .006 * s_(NW * 1.1), .86 - .01 * pa); rot = tete + .05 * s_(NW * 1.05) + .08 * pa * s_(NW * 6); rc, rs = c_(rot), s_(rot)
    B = lambda u, v: (hx + (u * rc - v * rs) * q, hy + (u * rs + v * rc) * q)
    crin = [B(c_(a) * (.088 + .018 * ((i * 7) % 3) / 2), s_(a) * (.10 + .02 * ((i * 5) % 3) / 2) + .012) for i, a in enumerate(np.linspace(0, 6.28, 28))]; d.polygon(crin, fill=shade_of(FOUR, .2))
    for i, a in enumerate(np.linspace(0, 6.28, 40)): p = B(c_(a) * .085, s_(a) * .1 + .012); e2 = B(c_(a) * .108, s_(a) * .125 + .03); d.line([p, e2], fill=GIVRE if i % 4 == 0 else light_of(FOUR, .1), width=wd)
    def corne(sg, casse):                                                            # cornes : une entière, une cassée réparée au fil de fer
        C = [(sg * .040, -.072), (sg * .068, -.128), (sg * .112, -.166), (sg * .160, -.176), (sg * .196, -.156), (sg * .206, -.126)]; Wd = [.030, .024, .019, .014, .009, .004]
        N = 26; T_ = np.linspace(0, len(C) - 1, N); cu = np.interp(T_, range(len(C)), [p[0] for p in C]); cv = np.interp(T_, range(len(C)), [p[1] for p in C]); wv = np.interp(T_, range(len(C)), Wd)
        def seg(i, j, dx=0.0, dy=0.0):
            Lf, Rt, Mid = [], [], []
            for k in range(i, j):
                k2 = min(k + 1, N - 1); k1 = max(k2 - 1, 0); tu, tv = cu[k2] - cu[k1], cv[k2] - cv[k1]; L = math.hypot(tu, tv) + 1e-6; nx, ny = -tv / L, tu / L
                Lf.append(B(cu[k] + dx + nx * wv[k], cv[k] + dy + ny * wv[k])); Rt.append(B(cu[k] + dx - nx * wv[k], cv[k] + dy - ny * wv[k])); Mid.append((cu[k] + dx, cv[k] + dy, nx, ny, wv[k]))
            d.polygon(Lf + Rt[::-1], fill=(150, 132, 104)); d.polygon([B(u - nx * w * .1, v - ny * w * .1) for u, v, nx, ny, w in Mid] + Rt[::-1], fill=(104, 88, 70))
            for n, (u, v, nx, ny, w) in enumerate(Mid):
                if n % 2 == 1: d.line([B(u + nx * w * .95, v + ny * w * .95), B(u + nx * w * .1, v + ny * w * .1 - .004), B(u - nx * w * .95, v - ny * w * .95)], fill=(78, 64, 52), width=w1)
            d.line([B(u + nx * w * .55, v + ny * w * .55) for u, v, nx, ny, w in Mid], fill=(226, 214, 186), width=w1 * 2)
            d.polygon([B(u + nx * w * .5, v + ny * w * .5) for u, v, nx, ny, w in Mid[-4:]] + [B(u - nx * w * .4, v - ny * w * .4) for u, v, nx, ny, w in Mid[-4:]][::-1], fill=(206, 194, 166)) if j == N else None
        if not casse: seg(0, N); return
        cut = 11; seg(0, cut); seg(cut + 1, N, sg * .006, .008)                       # le bout cassé, recollé un peu de travers
        bu, bv = cu[cut], cv[cut]; L = [B(bu - sg * .008 + z * .0028 * sg, bv - .014 + z * .0034) for z in range(9)]; wl = q * (wv[cut] + .004)
        for k, p in enumerate(L): d.line([(p[0] - wl, p[1] - wl * .25), (p[0] + wl, p[1] + wl * .35)], fill=(170, 172, 180) if k % 2 else (110, 112, 120), width=max(2, int(q * .0022)))
        d.line([L[-1], B(bu + sg * .04, bv + .03), B(bu + sg * .052, bv + .018)], fill=(160, 162, 170), width=max(2, int(q * .004)))
    corne(1, False); corne(-1, casse)
    if dos and hotte_on: hotte(True)
    if not dos:                                                                      # masque de bois sculpté, fendu
        MK = [(-.052, -.075), (-.02, -.086), (.02, -.086), (.052, -.075), (.066, -.04), (.064, .0), (.056, .04), (.04, .08), (.018, .108), (0, .116), (-.018, .108), (-.04, .08), (-.056, .04), (-.064, 0), (-.066, -.04)]
        d.polygon([B(u * 1.06, v * 1.04 + .003) for u, v in MK], fill=(40, 26, 16)); d.polygon([B(u, v) for u, v in MK], fill=masque); d.polygon([B(u, v) for u, v in MK[3:9]] + [B(.02, .04), B(.03, -.05)], fill=shade_of(masque, .22))
        for k in range(-4, 5): u = k * .012; d.line([B(u, -.083), B(u * 1.15, -.02), B(u * .95, .05), B(u * .6, .10)], fill=shade_of(masque, .38), width=w1, joint="curve")
        for sg in (-1, 1):
            d.polygon([B(sg * .010, -.034), B(sg * .062, -.052), B(sg * .064, -.036), B(sg * .014, -.020)], fill=light_of(masque, .18)); d.line([B(sg * .014, -.020), B(sg * .064, -.036)], fill=(50, 30, 18), width=w1 * 2)
            cx, cy = B(sg * .031, -.008); rx, ry = q * .022, q * .016; d.ellipse([cx - rx * 1.2, cy - ry * 1.25, cx + rx * 1.2, cy + ry * 1.25], fill=shade_of(masque, .5)); d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(8, 5, 4))
            ye = max(yeux, .5 + .5 * pa) if pa > .02 else yeux; ec = mixc((40, 20, 8), AMBRE, ye); r2 = q * .0068; d.ellipse([cx - r2, cy - r2 + ry * .15, cx + r2, cy + r2 + ry * .15], fill=ec); d.ellipse([cx - r2 * .35, cy - r2 * .5 + ry * .15, cx + r2 * .35, cy + r2 * .5 + ry * .15], fill=mixc((20, 10, 4), (255, 240, 190), ye)); m.setdefault("yeux", []).append((cx / f + x0, (cy + ry * .15) / f + y0))
            d.arc([*B(sg * .05 - .02, .01), *B(sg * .05 + .02, .05)], 200 if sg < 0 else 280, 260 if sg < 0 else 340, fill=light_of(masque, .3), width=w1 * 2)
        d.polygon([B(-.008, -.022), B(.008, -.022), B(.015, .034), B(-.015, .034)], fill=light_of(masque, .12)); [d.ellipse([*B(sg * .009 - .005, .03), *B(sg * .009 + .005, .04)], fill=(30, 18, 10)) for sg in (-1, 1)]
        ho = .008 + .032 * pa; d.polygon([B(-.036, .062), B(.036, .062), B(.03, .062 + ho), B(-.03, .062 + ho)], fill=(12, 6, 4))
        for k in range(7): u = -.031 + k * .0092; d.rectangle([*B(u, .062), *B(u + .007, .071)], fill=light_of(masque, .35)); (d.rectangle([*B(u + .003, .062 + ho - .008), *B(u + .009, .062 + ho)], fill=light_of(masque, .25)) if ho > .02 else None)
        FE = [(.022, -.086), (.015, -.064), (.025, -.052), (.012, -.035), (.006, .0), (.014, .03), (.004, .06), (.012, .09), (.006, .114)]
        d.line([B(u + .0025, v) for u, v in FE], fill=light_of(masque, .4), width=w1); d.line([B(u, v) for u, v in FE], fill=(26, 14, 8), width=max(2, int(q * .005)), joint="curve")
        for u, v in ((.018, -.062), (.010, .015), (.008, .075)): d.line([B(u - .012, v - .002), B(u + .012, v + .002)], fill=FER, width=max(2, int(q * .004))); [d.ellipse([*B(u + z - .003, v - .003), *B(u + z + .003, v + .003)], fill=(170, 170, 176)) for z in (-.012, .012)]
    if ombre: a = ims.getchannel("A"); ims = Image.blend(ims, Image.new("RGBA", ims.size, (6, 6, 10, 255)), ombre); ims.putalpha(a)
    relief(img, ims, x0, y0, h, f, alpha); m["tete"] = (hx / f + x0, hy / f + y0)
    if not dos and yeux > 0:
        for ex, ey in m.get("yeux", []): lueur(img, ex, ey, max(7, h * .028), (255, 150, 40), .85 * min(1, yeux + pa) * alpha)
    return m
def toi(img, x, y, h, **k): k.setdefault("expr", "peur"); k.setdefault("shirt", (60, 84, 110)); return perso(img, x, y, h, 'pull', **k)
FL = [(_u, _v, _s, _p) for _u, _v, _s, _p in np.random.default_rng(9).uniform(0, 1, (260, 4))]
def neige(img, t, box=(0, 0, W, H), n=160, a=200, taille=1.0, vent=.15):
    x0, y0, x1, y1 = box; o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o)
    for u, v, sz, ph in FL[:n]:
        r = (1.2 + sz * 3.6) * taille; yy = y0 + ((v + t * (.05 + .06 * sz)) % 1.05) * (y1 - y0); xx = x0 + ((u + vent * t * .05 * (.5 + sz) + .02 * s_(t * 1.3 + ph * 6)) % 1) * (x1 - x0)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=int(a * (.5 + .5 * sz)))
    img.paste((236, 242, 255), (0, 0), o.filter(ImageFilter.GaussianBlur(.9)))
def lum_lune(k=1.0): lumiere(d=(-.4, -.8), rim=(176, 200, 255), sh=(8, 10, 26), ks=.70, kr=.42 * k, cast=.30, co=(10, 16))
def lum_bougie(k=1.0, d=(0, .6)): lumiere(d=d, rim=(255, 190, 110), sh=(20, 10, 8), ks=.72, kr=.46 * k, cast=.32, co=(0, -14))
def vacille(img, t, k=.10): return assombrir(img, k * (.5 + .5 * s_(t * 11) * s_(t * 4.1)))

# ================= aides de mise en scène =================
def flou(img, r): return img.filter(ImageFilter.GaussianBlur(r))
def bump(u, a, w=.05): return math.exp(-((u - a) / w) ** 2)
def coups(u, L, w=.035): return sum(bump(u, a, w) for a in L)
def secoue(img, box, k, t):          # une porte qui tremble sous les coups
    if k < .02: return img
    r = img.crop(box); dx, dy = int(10 * k * s_(t * 83)), int(5 * k * c_(t * 71)); img.paste(r, (box[0] + dx, box[1] + dy)); return img
def oeil_lueur(img, x, y, r, k):
    if k > .02: lueur(img, x, y, r * 4, (255, 150, 40), .8 * k); d = ImageDraw.Draw(img); d.ellipse([x - r, y - r * .7 * k, x + r, y + r * .7 * k], fill=mixc((60, 30, 10), AMBRE, k)); d.ellipse([x - r * .3, y - r * .3 * k, x + r * .3, y + r * .3 * k], fill=(255, 236, 180))
def grand(img, fn, x, y, h, k=.62, **kw):     # gros plan d'un personnage sur fond flou : dessiné à 62 % puis agrandi (2,5 fois plus rapide)
    sm = img.resize((round(W * k), round(H * k)), Image.BILINEAR); o = fn(sm, x * k, y * k, h * k, **kw); img.paste(sm.resize((W, H), Image.BICUBIC))
    return {a: (tuple(v / k for v in b) if isinstance(b, tuple) else b) for a, b in o.items()}
def fenetres():
    L = []
    for x, y, w, h, sd, lit in ((200, 1190, 230, 160, 21, (1, 0)), (400, 1150, 150, 110, 22, (1,)), (760, 1160, 190, 130, 23, (0, 1)), (900, 1215, 240, 170, 24, (1, 1)), (120, 1390, 300, 210, 25, (1, 1)), (960, 1420, 320, 230, 26, (0, 1))):
        for j, on in enumerate(lit):
            if on: X = x + (j - (len(lit) - 1) / 2) * w * .42; Y = y - h * .62; L.append((X - w * .16, Y - h * .22, X + w * .16, Y + h * .22))
    return L
def silhouette(img, fn, col=(6, 6, 12), a=1.0):    # dessine fn sur un calque noir et n'en garde que l'ombre
    z = Image.new("RGB", (W, H), (0, 0, 0)); fn(z); m = z.convert("L").point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v * a)); img.paste(col, (0, 0), m); return img

# ================= nouveaux décors : la place du défilé, le chalet de grand-père, la fenêtre givrée, le seuil =================
def fontaine(c, x, y, w):
    c.soft(lambda d: d.ellipse([x - w * .62, y - 30, x + w * .62, y + 50], fill=255), 16, a=.6)
    c.e((x - w / 2, y - w * .22, x + w / 2, y + w * .08), (96, 92, 90)); c.r((x - w / 2, y - w * .07, x + w / 2, y + w * .12), (110, 104, 100)); c.e((x - w / 2, y + w * .02, x + w / 2, y + w * .22), (110, 104, 100))
    pierres(c, x - w / 2, y - w * .07, x + w / 2, y + w * .12, (118, 112, 106), 87, 70, 40)
    c.e((x - w * .46, y - w * .20, x + w * .46, y + w * .04), (170, 196, 222)); c.e((x - w * .40, y - w * .18, x + w * .30, y - w * .02), (206, 226, 244))     # glace
    c.r((x - 20, y - w * .62, x + 20, y - w * .10), (104, 98, 94)); c.e((x - 70, y - w * .70, x + 70, y - w * .58), (112, 106, 100)); c.e((x - 74, y - w * .76, x + 74, y - w * .64), NEIGE)
    r = np.random.default_rng(88)
    for k in range(14): X = x - 66 + k * 10 + r.uniform(-3, 3); L = r.uniform(20, 70); c.p([(X - 4, y - w * .62), (X + 4, y - w * .62), (X, y - w * .62 + L)], (214, 232, 248))
    for k in range(26): X = x - w * .5 + k * w / 26 + r.uniform(-4, 4); L = r.uniform(10, 40); c.p([(X - 4, y + w * .1), (X + 4, y + w * .1), (X, y + w * .1 + L)], (214, 232, 248))
    c.e((x - w * .52, y - w * .25, x + w * .52, y - w * .14), NEIGE)
def eglise(c, x, y):
    c.r((x - 110, y - 360, x + 110, y), (116, 108, 100)); pierres(c, x - 110, y - 360, x + 110, y, (122, 114, 106), 84, 50, 32)
    c.p([(x - 140, y - 350), (x, y - 470), (x + 140, y - 350)], (60, 44, 36)); c.p([(x - 146, y - 346), (x, y - 480), (x + 146, y - 346), (x + 120, y - 352), (x, y - 450), (x - 120, y - 352)], NEIGE)
    c.r((x - 45, y - 640, x + 45, y - 420), (108, 100, 94)); c.p([(x - 60, y - 630), (x, y - 860), (x + 60, y - 630)], (70, 52, 40)); c.p([(x - 64, y - 626), (x, y - 870), (x - 4, y - 700)], NEIGE)
    c.e((x - 30, y - 600, x + 30, y - 540), (240, 220, 160)); c.l([(x, y - 570), (x, y - 592)], 3, (40, 30, 24)); c.l([(x, y - 570), (x + 16, y - 566)], 3, (40, 30, 24))
    c.r((x - 4, y - 900, x + 4, y - 860), (40, 34, 30)); c.r((x - 16, y - 890, x + 16, y - 882), (40, 34, 30))
    for X in (x - 60, x + 60): c.rr((X - 22, y - 300, X + 22, y - 180), 20, (255, 200, 120))
    c.rr((x - 40, y - 150, x + 40, y), 36, (60, 40, 28)); c.r((x - 130, y - 10, x + 130, y + 12), NEIGE)
def d_place():     # la place du village : église, chalets, guirlande de lanternes, fontaine gelée au premier plan
    c = Cv(); ciel(c, 81, (860, 230)); montagnes(c, 82, 880); soleil_neige(c, 0, 1080, W, H, 83)
    for x, by, hh in ((40, 1100, 260), (1050, 1090, 240)): pine(c, x, by, hh, (26, 46, 40), int(x))
    eglise(c, 540, 1080)
    for x, y, w, h, sd, lit in ((200, 1110, 250, 170, 85, (1, 1)), (880, 1110, 250, 170, 86, (0, 1)), (40, 1240, 300, 240, 87, (1, 0)), (1050, 1240, 300, 240, 89, (1, 1))): chalet(c, x, y, w, h, sd, lit)
    pts = [(x, 760 + 120 * (1 - ((x - 540) / 560) ** 2)) for x in range(0, W + 1, 30)]; c.l(pts, 3, (30, 26, 24))
    for x, y in pts[1::3]: c.l([(x, y), (x, y + 24)], 2, (30, 26, 24)); c.rr((x - 12, y + 22, x + 12, y + 54), 5, (255, 196, 110)); c.r((x - 14, y + 18, x + 14, y + 24), (40, 34, 30))
    fontaine(c, 230, 1700, 420)
    c.light([(860, 230, 600, 600, LUNE, .5), (540, 900, 500, 360, CHAUD, .55), (200, 1060, 260, 180, CHAUD, .4), (880, 1060, 260, 180, CHAUD, .4), (540, 1350, 700, 260, CHAUD, .35)], (.56, .60, .78)); c.noise(4, 81); return c
def d_chalet():    # l'intérieur du chalet de grand-père : murs de bois, cheminée, porte, fenêtre givrée, lampe à huile
    c = Cv(); wood(c, 0, 0, W, 1500, (110, 72, 46), True, 91); c.r((0, 0, W, 90), (60, 40, 26)); wood(c, 0, 90, W, 150, (84, 54, 34), False, 92); c.l([(0, 150), (W, 150)], 4, (30, 20, 14))
    c.grad((0, 1500, W, H), (70, 46, 30), (112, 76, 48)); r = np.random.default_rng(93)
    for k in range(-6, 7): c.l([(540 + k * 60, 1500), (540 + k * 260, H)], 3, (50, 32, 20))
    for y in (1560, 1650, 1770): c.l([(0, y), (W, y)], 2, (60, 40, 26))
    c.e((240, 1640, 860, 1880), (120, 40, 36)); c.e((280, 1660, 820, 1860), (150, 60, 44)); c.e((340, 1690, 760, 1830), (120, 40, 36))
    c.r((360, 520, 720, 1510), (50, 32, 20)); porte_bois(c, 380, 540, 700, 1500, 94)
    c.r((770, 560, 1050, 1000), (54, 36, 24)); c.grad((790, 580, 1030, 980), (16, 24, 50), (52, 70, 110)); c.r((906, 580, 914, 980), (54, 36, 24)); c.r((790, 776, 1030, 784), (54, 36, 24))
    for (a, b) in ((790, 580), (1030, 580), (790, 980), (1030, 980)): c.soft(lambda d, a=a, b=b: d.ellipse([a - 90, b - 90, a + 90, b + 90], fill=255), 18, (220, 232, 246), .55)
    c.r((760, 1000, 1060, 1024), (90, 60, 38)); wood(c, 1050, 560, 1080, 1000, (40, 70, 52), True, 95)
    c.r((0, 860, 330, 1500), (120, 112, 104)); pierres(c, 0, 860, 330, 1500, (122, 114, 106), 96, 70, 44); c.rr((50, 1110, 290, 1500), 30, (16, 10, 8)); c.r((-10, 830, 350, 880), (70, 46, 30)); c.l([(-10, 832), (350, 832)], 3, (140, 100, 66))
    for k, x in enumerate((90, 150, 210)): c.l([(x, 1470), (x + 70, 1430)], 26, (70, 44, 28)); c.e((x + 54, 1418, x + 86, 1444), (130, 90, 56))
    c.r((60, 780, 120, 830), (60, 40, 28)); c.e((70, 740, 110, 784), (230, 220, 190)); c.r((200, 790, 260, 830), (150, 110, 60)); c.l([(230, 790), (230, 740)], 2, (40, 30, 20))
    for sg in (-1, 1): c.l([(165, 620), (165 + sg * 50, 560), (165 + sg * 90, 520), (165 + sg * 120, 470)], 9, (220, 206, 176)); c.l([(165 + sg * 70, 545), (165 + sg * 70, 500)], 7, (220, 206, 176))
    c.rr((130, 600, 200, 660), 12, (90, 60, 40))
    c.r((820, 1360, 1080, 1384), (90, 60, 38)); c.r((840, 1384, 860, 1560), (70, 46, 30)); c.r((1040, 1384, 1060, 1560), (70, 46, 30))
    c.e((900, 1330, 980, 1366), (150, 120, 70)); c.rr((915, 1250, 965, 1340), 22, (230, 220, 190, 200)); c.r((930, 1300, 950, 1336), (255, 220, 150))
    c.light([(165, 1350, 330, 300, CHAUD, 1.0), (940, 1290, 300, 260, CHAUD, .8), (910, 780, 220, 260, LUNE, .5), (540, 1200, 600, 700, CHAUD, .35)], (.34, .30, .30)); c.noise(4, 91); return c
def d_fen_dehors():   # ce qu'on voit par la fenêtre : nuit, neige, sapins
    c = Cv(); ciel(c, 101, (760, 420)); montagnes(c, 102, 1060); soleil_neige(c, 0, 1260, W, H, 103)
    for x, by, hh in ((120, 1300, 420), (980, 1320, 460), (300, 1240, 260), (820, 1250, 280)): pine(c, x, by, hh, (24, 42, 40), int(x))
    c.light([(760, 420, 500, 500, LUNE, .6)], (.5, .55, .75)); c.noise(4, 101); return c
FEN = (140, 260, 940, 1520)
def d_fen_cadre():    # le cadre de la fenêtre vu de dedans, avec le givre (image RGBA : les vitres laissent voir dehors)
    c = Cv(); wood(c, 0, 0, W, H, (106, 70, 44), True, 111); c.r((100, 220, 980, 1560), (58, 38, 24)); c.r((120, 240, 960, 1540), (84, 56, 36)); c.r(FEN, (0, 0, 0))
    c.r((524, 260, 556, 1520), (78, 52, 34)); c.r((140, 874, 940, 906), (78, 52, 34)); c.r((80, 1520, 1000, 1600), (96, 64, 40)); c.l([(80, 1522), (1000, 1522)], 3, (150, 110, 70))
    c.light([(540, 900, 700, 900, LUNE, .45), (540, 1700, 500, 300, CHAUD, .5)], (.4, .38, .4)); c.noise(4, 111); im = c.out().convert("RGBA")
    a = Image.new("L", (W, H), 34); d = ImageDraw.Draw(a); r = np.random.default_rng(112)
    for cx, cy in ((140, 260), (940, 260), (140, 1520), (940, 1520), (540, 890), (140, 890), (940, 890), (540, 260), (540, 1520)):
        for _ in range(26):
            x, y = cx, cy; ang = math.atan2(890 - cy, 540 - cx) + r.uniform(-1.2, 1.2)
            for k in range(7): L = r.uniform(20, 60); x2, y2 = x + c_(ang) * L, y + s_(ang) * L; d.line([(x, y), (x2, y2)], fill=int(r.uniform(120, 210)), width=2); ang += r.uniform(-.5, .5); x, y = x2, y2
    g = Image.new("L", (W, H), 0); dg = ImageDraw.Draw(g)
    for cx, cy in ((140, 260), (940, 260), (140, 1520), (940, 1520)): dg.ellipse([cx - 230, cy - 230, cx + 230, cy + 230], fill=170)
    a = ImageChops.lighter(a, g.filter(ImageFilter.GaussianBlur(60)))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle(FEN, fill=255); a = Image.composite(a, Image.new("L", (W, H), 255), m)
    im = Image.composite(Image.new("RGBA", (W, H), (226, 236, 248, 255)), im, m); im.putalpha(a); return im
def d_seuil():        # dehors, devant la porte du chalet : lanterne, marches enneigées
    c = Cv(); wood(c, 0, 0, W, 1520, (92, 60, 40), False, 121); c.r((0, 0, W, 120), (50, 34, 24)); c.p([(0, 0), (W, 0), (W, 90), (0, 90)], NEIGE)
    for k in range(40): X = k * 28 + 8; L = 18 + (k * 37) % 50; c.p([(X - 4, 90), (X + 4, 90), (X, 90 + L)], (214, 232, 248))
    c.r((300, 440, 780, 1530), (44, 30, 20)); porte_bois(c, 330, 470, 750, 1520, 122)
    c.r((830, 620, 900, 640), (40, 34, 30)); c.l([(865, 640), (865, 700)], 4, (40, 34, 30)); c.rr((830, 700, 900, 800), 10, (40, 34, 30)); c.r((842, 712, 888, 788), (255, 210, 130))
    c.r((0, 1520, W, H), (200, 212, 234)); soleil_neige(c, 0, 1560, W, H, 123); c.r((260, 1520, 820, 1580), (150, 140, 132)); c.r((240, 1580, 840, 1640), (140, 130, 122)); c.r((250, 1514, 830, 1532), NEIGE); c.r((230, 1574, 850, 1590), NEIGE)
    c.light([(865, 750, 300, 360, CHAUD, .9), (540, 1000, 600, 800, LUNE, .4)], (.46, .50, .70)); c.noise(4, 121); return c
DEC = {"village": d_village, "rue": d_rue, "ext": d_ext, "place": d_place, "chalet": d_chalet, "fen_dehors": d_fen_dehors, "fen_cadre": d_fen_cadre, "seuil": d_seuil}
def fond(n): return decor("krampus2_" + n, DEC[n])

# ================= les gens du village, le feu, la buée, les torches =================
def vieux(img, x, y, h, **k):      # grand-père : cheveux blancs, barbe, gilet rouge
    k.setdefault("hair", (214, 212, 206)); k.setdefault("shirt", (118, 42, 36)); k.setdefault("expr", "neutre"); k.setdefault("barbe", True); return perso(img, x, y, h, 'pull', **k)
MASQUES = [(176, 62, 42), (120, 84, 52), (70, 52, 40), (196, 150, 92), (150, 40, 40), (96, 70, 56)]
def torche(img, x, y, s, t, k=1.0):
    d = ImageDraw.Draw(img, "RGBA"); d.line([(x, y + s * .9), (x, y - s * .4)], fill=(70, 46, 28), width=max(3, int(s * .09))); d.ellipse([x - s * .12, y - s * .52, x + s * .12, y - s * .34], fill=(60, 40, 26))
    fl = 1 + .18 * s_(t * 13 + x) * s_(t * 4.7); hh = s * .7 * fl * k; fx, fy = x, y - s * .45
    for sc, col in ((1.0, (255, 120, 30, 170)), (.72, (255, 190, 70, 230)), (.42, (255, 240, 190, 255))):
        w = s * .22 * sc; a = .18 * s_(t * 7 + x)
        d.polygon([(fx - w, fy), (fx - w * .6 + s_(a) * hh * sc * .3, fy - hh * sc * .5), (fx + s_(a) * hh * sc * .5, fy - hh * sc), (fx + w * .6 + s_(a) * hh * sc * .2, fy - hh * sc * .45), (fx + w, fy)], fill=col)
    lueur(img, fx, fy - hh * .4, s * 3.2, (255, 150, 60), .55 * k)
def buee(img, x, y, t, s, a=90, sens=1.0):        # souffle qui fume dans le froid
    d = ImageDraw.Draw(img, "RGBA")
    for j in range(4):
        z = ((t * .8 + j * .25) % 1); r = s * (30 + 70 * z); X = x + sens * s * 120 * z; Y = y - s * 60 * z
        d.ellipse([X - r, Y - r * .7, X + r, Y + r * .7], fill=(230, 238, 250, int(a * (1 - z) * min(1, z * 6))))
def costume(img, x, y, h, t, j, flamme=True, **k):    # un homme du village déguisé : masque peint, bottes, pas de hotte, il souffle de la buée
    garde = M.PARLE; M.PARLE = 0.0; k.setdefault("pas", t * 6 + j); k.setdefault("yeux", 0.0)
    k.setdefault("cloche", 1.6); o = krampus(img, x, y, h, hotte_on=False, masque=MASQUES[j % len(MASQUES)], casse=False, bottes=True, **k); M.PARLE = garde
    if "tete" in o: buee(img, o["tete"][0] + h * .02, o["tete"][1] + h * .07, t + j * .37, h / 1400)
    if flamme and j % 2 == 0 and 1 in o: torche(img, o[1][0], o[1][1] - h * .04, h * .10, t)
    return o
def defile(img, t, u, y=1320, h=430, n=12, treize=None, v=70, num=0.0, krk=None, ph=None):
    """le défilé traverse la place de gauche à droite ; treize = index où marche le vrai Krampus ; num = numéros au-dessus des masques"""
    L = []
    for j in range(n + (1 if treize is not None else 0)): x = -260 + ((j * 150 + (t if ph is None else ph) * v) % 1700); L.append((x, j))
    out = {}
    for x, j in sorted(L, key=lambda a: (a[1] % 3, a[0])):
        yy = y + (j % 3) * 26; hh = h * (1 + (j % 3) * .05)
        if j == treize: ombre_sol(img, x, yy, hh * .2, 18); out["k"] = krampus(img, x, yy, hh, pas=t * 6, yeux=.9, **(krk or {}))
        else: ombre_sol(img, x, yy, hh * .18, 16); out[j] = costume(img, x, yy, hh, t, j)
    return out
def feu(img, x, y, s, t, k=1.0):
    d = ImageDraw.Draw(img, "RGBA")
    for j in range(7):
        fx = x + (j - 3) * s * .22; fl = (1 + .3 * s_(t * 9 + j * 1.7) * s_(t * 3.1 + j)) * k; hh = s * (1.0 - abs(j - 3) * .18) * fl
        for sc, col in ((1.0, (255, 110, 30, 180)), (.65, (255, 190, 70, 230)), (.35, (255, 240, 200, 255))):
            w = s * .16 * sc
            if hh * sc > 2: d.polygon([(fx - w, y), (fx + s_(t * 6 + j) * hh * .15 * sc, y - hh * sc), (fx + w, y)], fill=col)
    for j in range(9): ex = x + (j - 4) * s * .14; d.ellipse([ex - s * .08, y - s * .05, ex + s * .08, y + s * .05], fill=(255, int(90 + 60 * k), 30, int(120 + 100 * (.5 + .5 * s_(t * 5 + j)))))
    lueur(img, x, y - s * .4, s * (1.5 + 2.5 * k), (255, 140, 50), .2 + .5 * k)
def fumee(img, x, y, t, s, a=70):
    o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o)
    for j in range(14): z = ((t * .35 + j / 14) % 1); X = x + s * 60 * s_(t * 1.4 + j + z * 4) * z; Y = y - s * 500 * z; r = s * (16 + 60 * z); d.ellipse([X - r, Y - r, X + r, Y + r], fill=int(a * (1 - z)))
    img.paste((140, 140, 150), (0, 0), o.filter(ImageFilter.GaussianBlur(26)))
def masque_simple(img, cx, cy, s, col, rot=0.0):     # un masque de défilé, tenu à la main (sans personne dessous)
    ims, d, P = calque(cx - s * 1.6, cy - s * 2.0, cx + s * 1.6, cy + s * 1.4, 1.5, col); B = lambda u, v: P(cx + (u * c_(rot) - v * s_(rot)) * s, cy + (u * s_(rot) + v * c_(rot)) * s)
    for sg in (-1, 1): d.polygon([B(sg * .25, -.45), B(sg * .62, -.95), B(sg * .95, -1.6), B(sg * .78, -1.0), B(sg * .42, -.30)], fill=(150, 132, 104))
    rg = np.random.default_rng(5)
    for a in np.linspace(0, 6.28, 50): r1 = .52 + .05 * rg.random(); d.line([B(c_(a) * .45, s_(a) * .62 + .05), B(c_(a) * (r1 + .2), s_(a) * (r1 + .3) + .1)], fill=shade_of(FOUR, .2 * rg.random()), width=max(2, int(s * .03)))
    d.ellipse([*B(-.46, -.62), *B(.46, .70)], fill=col); d.ellipse([*B(-.36, -.52), *B(.10, .40)], fill=light_of(col, .12))
    for sg in (-1, 1): d.ellipse([*B(sg * .18 - .1, -.22), *B(sg * .18 + .1, -.06)], fill=(10, 6, 4))
    d.polygon([B(-.06, -.05), B(.06, -.05), B(.1, .2), B(-.1, .2)], fill=shade_of(col, .2)); d.rectangle([*B(-.26, .34), *B(.26, .46)], fill=(10, 6, 4))
    for k in range(6): u = -.24 + k * .095; d.rectangle([*B(u, .34), *B(u + .06, .40)], fill=(236, 226, 196))
    relief(img, ims, cx - s * 1.6, cy - s * 2.0, s * 3, 1.5); return img
def main_griffe(img, x, y, s, ang=-1.57, col=(52, 42, 38), a=1.0):    # une longue main de Krampus, doigts vers (ang)
    ims, d, P = calque(x - s * 2.4, y - s * 2.4, x + s * 2.4, y + s * 2.4, 1.2, col); m = P(x, y); e = P(x - c_(ang) * s * 2.2, y - s_(ang) * s * 2.2)
    limb(d, [e, m], s * .26 * 1.2, col); hand(d, m, e, s * 8.5 * 1.2, col, 1.9, claws=True); relief(img, ims, x - s * 2.4, y - s * 2.4, s * 3, 1.2, a)
def nombre(img, x, y, txt, col=(255, 255, 255), px=90, a=1.0):
    d = ImageDraw.Draw(img, "RGBA"); f = police(px); d.text((x + 4, y + 5), txt, font=f, fill=(0, 0, 0, int(200 * a)), anchor="mm"); d.text((x, y), txt, font=f, fill=col + (int(255 * a),), anchor="mm")
def cadre_fen(img, k=0.0, t=0.0):
    c = fond("fen_cadre"); r = c.crop((0, 0, W, H))
    if k > .02: dx, dy = int(10 * k * s_(t * 83)), int(6 * k * c_(t * 71)); img.paste(r, (dx, dy), r)
    else: img.paste(r, (0, 0), r)
    return img
def chalet_feu(t, k=1.0):     # le chalet avec le feu qui danse
    img = fond("chalet"); feu(img, 170, 1450, 150, t, k); lueur(img, 940, 1290, 200, (255, 200, 120), .3 + .04 * s_(t * 7)); return img
def lum_feu(k=1.0): lumiere(d=(.5, .3), rim=(255, 176, 100), sh=(26, 12, 10), ks=.7, kr=.44 * k, cast=.3, co=(-12, 10))

# ================= les plans de base (un par phrase) =================
def base(i, e, u, t):
    M.horloge(t)
    if i == 0:                       # le défilé traverse la place ; toi, de dos, tu regardes
        img = fond("place"); lum_lune(); defile(img, t, u, v=90); toi(img, 860, 2300, 1350, back=True, look=(-.2, 0)); neige(img, t); return img
    if i == 1:                       # dans la ruelle, les Krampus déguisés arrivent vers toi, torches levées
        img = fond("rue"); lum_lune(); k = ease(u)
        for j, (dx, z) in enumerate(((-120, .0), (130, .18), (-20, .36))):
            p = cl(k * .8 + z); costume(img, 540 + dx * (1 + p), 1000 + 560 * p, 300 + 700 * p, t, j)
        neige(img, t); fog(img, 1000, t, 30, .25, (200, 210, 240)); return img
    if i == 3:                       # toi, près de la fontaine gelée : le défilé passe derrière
        img = fond("place"); lum_lune(); defile(img, t, u, y=1290, h=380, v=80); ombre_sol(img, 640, 1840, 170, 24); o = toi(img, 640, 1840, 900, look=(-.25 + .3 * ease(u), .02), aR=(30, 50), aL=(24, 40), expr="inquiet")
        buee(img, o["tete"][0] - 20, o["tete"][1] + 30, t, .7, 70, -1); neige(img, t); return img
    if i == 4:                       # les numéros s'allument au-dessus des masques, un par un : 10, 11, 12… et le treizième, qui porte une hotte
        img = fond("place"); lum_lune(); o = defile(img, t, u, y=1340, h=470, n=12, treize=4, v=40, ph=e)
        for nb, j in ((10, 7), (11, 6), (12, 5), (13, "k")):
            a = ease((u - .06 - (nb - 10) * .2) / .08)
            if a > 0 and j in o and "tete" in o[j]: x, y = o[j]["tete"]; nombre(img, min(max(x, 110), 970), y - 160, str(nb), (255, 60, 50) if nb == 13 else (255, 255, 255), 120 if nb == 13 else 90, a)
        neige(img, t); return img
    if i == 5:                       # trois Krampus marchent côte à côte : les deux de côté fument, celui du milieu, non
        img = flou(fond("place"), 3); lum_lune(); k = ease(u)
        for x, j in ((170, 1), (910, 4)): ombre_sol(img, x + 120 * k, 1760, 150, 20); costume(img, x + 120 * k, 1760, 1050, t, j)
        ombre_sol(img, 540 + 120 * k, 1800, 170, 22); krampus(img, 540 + 120 * k, 1800, 1150, pas=t * 6, yeux=.6 + .4 * k); neige(img, t); return img
    if i == 7:                       # le vrai Krampus, en entier, au milieu de la ruelle : il lève ses bras trop longs
        img = fond("rue"); lum_lune(); k = ease(u * 1.3); ombre_sol(img, 540, 1720, 260, 30); krampus(img, 540, 1720, 1240, aL=(16 + 70 * k, 10 + 110 * k), aR=(16 + 70 * k, 10 + 110 * k), yeux=.5 + .5 * k, cloche=1.4)
        fog(img, 1500, t, 40, .35, (200, 210, 240)); neige(img, t); return img
    if i == 10:                      # le défilé continue… lui s'arrête et tourne la tête vers toi
        img = fond("place"); lum_lune(); k = ease((u - .15) / .5)
        for j, x in enumerate((60, 300, 820, 1060)): costume(img, x + 160 * u, 1500 + (j % 2) * 30, 640, t, j)
        ombre_sol(img, 560, 1640, 140, 20); krampus(img, 560, 1640, 820, face=.9 * (1 - k), tete=.35 * (1 - k), yeux=.2 + .8 * k); neige(img, t); return img
    if i == 13:                      # la porte claque ; grand-père la retient de tout son poids
        img = chalet_feu(t); lum_feu(); k = ease(u / .35); d = ImageDraw.Draw(img); d.rectangle([380, 540, 700, 1500], fill=(30, 40, 70)); neige(img, t, (380, 540, 700, 1500), n=60)
        door = fond("chalet").crop((380, 540, 700, 1500)); w = max(8, int(320 * k)); img.paste(door.resize((w, 960)), (380, 540))
        vieux(img, 560 + 60 * (1 - k), 1560, 900, back=True, aL=(60, 100), aR=(60, 100)); o = toi(img, 860, 1720, 860, look=(-.25, .05), walk=t * 13 if u < .3 else None, aR=(30, 40))
        buee(img, o["tete"][0] - 20, o["tete"][1] + 30, t * 2, .7, 90, -1); return img
    if i == 14:                      # grand-père t'éloigne de la porte, vers la cheminée
        img = chalet_feu(t); lum_feu(); k = ease(u); vieux(img, 760 - 300 * k, 1700, 940, walk=t * 6, look=(.15, .0), aR=(40, 60)); toi(img, 960 - 330 * k, 1760, 820, walk=t * 7, look=(.3, -.02)); motes(img, t, (0, 0, W, H), (255, 200, 140), 60); return img
    if i == 16:                      # sur la vitre givrée, un doigt trop long trace des lettres
        img = fond("fen_dehors"); lum_lune(); k = ease(u / .85); cadre_fen(img); trace(img, k); x, y = trace_pt(k); main_griffe(img, x + 10, y + 30, 150, -1.75, a=.9); return img
    if i == 17:                      # il frappe au carreau : la vitre tremble
        img = fond("fen_dehors"); lum_lune(); L = (.08, .2, .32); kk = coups(u, L); cadre_fen(img, kk, t); trace(img, 1); main_griffe(img, 760 + 30 * kk, 1150 - 50 * kk, 170, -2.2, a=.9); return img
    if i == 19:                      # grand-père sourit, il revient vers toi
        img = chalet_feu(t, .6); lum_feu(); k = ease(u); vieux(img, 700 - 150 * k, 1720, 980, smile=u > .3, walk=t * 5 if u < .7 else None, look=(-.2, .03), aL=(20 + 30 * k, 30 + 40 * k), expr="neutre")
        toi(img, 260, 1820, 860, look=(.3, -.03), expr="inquiet"); return img
    if i == 21:                      # gros plan sur grand-père : pas la moindre buée ; ses yeux luisent un instant
        img = assombrir(flou(fond("chalet"), 10), .3); lum_lune(); o = grand(img, vieux, 540, 2950, 2500, smile=True, look=(-.05, .04)); hx, hy, hr = o["tete"]; k = ease((u - .5) / .3)
        for sg in (-1, 1): oeil_lueur(img, hx + sg * hr * .33, hy - hr * .02, 12, k * .8)
        return img
    if i == 23:                      # derrière toi, sur le mur, l'ombre de grand-père a deux cornes
        img = assombrir(fond("chalet"), .3); lum_lune(); k = ease(u / .7); silhouette(img, lambda z: krampus(z, 760, 1560, 900 + 500 * k, yeux=0, aL=(30, 40 + 40 * k), aR=(30, 40 + 40 * k)), (8, 6, 8), .8)
        vieux(img, 780, 1760, 900, smile=True, look=(-.2, 0)); toi(img, 300, 2050, 1150, look=(.15, -.04), expr="peur"); return img
    if i == 24:                      # au loin, le défilé repart : treize torches ; le dernier porte une hotte
        img = fond("village"); lum_lune(); k = ease(u); d = ImageDraw.Draw(img)
        for j in range(13): p = (j / 13 + k * .25) % 1; x = 540 + 360 * (p - .5) * (1 - p); y = 1700 - 520 * p; torche(img, x, y, 40 * (1.2 - p), t + j)
        krampus(img, 560, 1640 - 300 * k, 600 - 300 * k, dos=True, pas=t * 5, mains=1.0); neige(img, t); fog(img, 1300, t, 30, .3, (200, 210, 240)); return img
    return fond("place")
_TOI = {}
def trace_pt(k):           # le bout du doigt : il avance de gauche à droite sur les lettres
    x = 250 + 580 * cl(k); return (x, 640 + 60 * s_(k * 19))
def trace(img, k):        # « TOI », écrit au doigt dans le givre : les lettres apparaissent de gauche à droite
    if k <= 0: return
    if "m" not in _TOI:
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).text((540, 660), "TOI", font=police(330), fill=255, anchor="mm"); _TOI["m"] = m
        _TOI["bord"] = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    c = Image.new("L", (W, H), 0); ImageDraw.Draw(c).rectangle([0, 0, 250 + 580 * cl(k), H], fill=255)
    img.paste((236, 244, 255), (0, 0), ImageChops.multiply(_TOI["bord"], c)); img.paste((22, 32, 62), (0, 0), ImageChops.multiply(_TOI["m"], c).point(lambda v: int(v * .9)))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(280, int(250 + 580 * cl(k)), 70): d.line([(x, 790), (x + 3, 790 + 40 + (x * 7) % 50)], fill=(200, 220, 240, 150), width=6)

# ================= les plans en plus : de vraies images différentes =================
def v_masque_noir(t, e, u):          # le masque sort du noir, les yeux s'allument
    img = Image.new("RGB", (W, H), (4, 4, 8)); lum_bougie(1.2, d=(.5, .6)); k = ease(u); krampus(img, 560, 3000 + 400 * k, 2700 + 500 * k, ombre=.5 - .2 * k, yeux=ease(u * 2), tete=.12 * s_(t)); torche(img, 980, 1500, 160, t, .8); fog(img, 1300, t, 40, .35, (60, 40, 30)); return img
def v_montagne_torches(t, e, u):     # le village sous les Alpes : une file de torches descend la route
    img = fond("village"); lum_lune()
    for j in range(13): p = cl((j / 13 + u * .3) % 1); x = 540 + 440 * (p - .5) * p; y = 1180 + 720 * p; torche(img, x, y, 22 + 40 * p, t + j)
    neige(img, t, n=200); return img
def v_masque_mis(t, e, u):           # un homme du village enfile son masque de Krampus
    img = flou(fond("place"), 6); lum_lune(); k = ease((u - .1) / .6); o = perso(img, 540, 2700, 2300, 'pull', shirt=(80, 62, 48), hair=(60, 44, 34), barbe=True, expr="neutre", aL=(40 + 50 * k, 60 + 110 * k), aR=(40 + 50 * k, 60 + 110 * k))
    hx, hy, hr = o["tete"]; my = 1700 - (1700 - hy - hr * .1) * k; masque_simple(img, hx, my, hr * (.95 + .2 * k), MASQUES[0], .3 * (1 - k)); torche(img, 940, 1500, 140, t); neige(img, t, n=90, taille=1.6); return img
def v_cloches(t, e, u):              # les cloches des costumes : elles se balancent en rythme
    img = flou(fond("place"), 10); lum_lune(1.2); o = costume(img, 160 + 260 * u, 3560, 5200, t, 3, flamme=False, cloche=2.4); cx, cy = o.get("cloche", (540, 960)); d = ImageDraw.Draw(img, "RGBA"); a = abs(s_(t * 3.2))
    for j in range(3): r = 220 + j * 90 + 60 * a; d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(255, 230, 190, int(120 * a / (j + 1))), width=6)
    torche(img, 900, 1300, 200, t); neige(img, t, n=90, taille=2); return img
def v_pieds_defile(t, e, u):         # ras du sol : les bottes du défilé passent dans la neige
    img = flou(fond("place").crop((0, 900, W, H)).resize((W, H)), 6); lum_lune()
    for j, x0 in enumerate((-500, 200, 900)): x = x0 + 700 * u; costume(img, x, 1760 + 40 * (j % 2), 2600, t, j, flamme=False, aL=(8, 2), aR=(8, 2))
    neige(img, t, n=110, taille=1.7); return img
def v_compte(t, e, u):               # ton doigt compte les masques qui passent
    img = flou(fond("place"), 5); lum_lune(); defile(img, t, u, y=1500, h=700, v=110); ims, d, P = calque(0, 900, W, H + 200, 1, SKIN); a = -.6 + .9 * ((u * 4) % 1)
    m = P(540 + 420 * s_(a), 1240 + 80 * c_(a)); e_ = P(560, H + 180); limb(d, [e_, m], 170, (60, 84, 110)); hand(d, m, e_, 2600, SKIN, 1.05); relief(img, ims, 0, 900, 900, 1); neige(img, t, n=80); return img
def v_buee2(t, e, u):                # très gros plan : le masque peint fume ; le masque fendu, non
    img = assombrir(flou(fond("place"), 12), .2); lum_lune(1.2); costume(img, 260, 940 + .86 * 2000, 2000, t, 0, flamme=False, tete=.08)
    krampus(img, 830, 960 + .86 * 2100, 2100, tete=-.06, yeux=.5 + .5 * ease(u)); neige(img, t, n=80, taille=2); return img
def v_traces(t, e, u):               # dans la neige : à gauche, des traces de bottes ; à droite, des traces de sabots qui apparaissent
    img = flou(fond("place").crop((360, 1300, 1080, 1920)).resize((W, H)), 3); lum_lune(); d = ImageDraw.Draw(img, "RGBA")
    for j in range(7):
        y = 1820 - j * 230; a = ease(u * 8 - j)
        if a > 0: x = 260 + (j % 2) * 110; d.rounded_rectangle([x - 55, y - 140, x + 55, y + 10], 50, fill=(70, 86, 130, int(170 * a))); d.line([(x - 40, y - 45), (x + 40, y - 45)], fill=(50, 64, 104, int(170 * a)), width=10)
        a2 = ease(u * 8 - j - 1.2)
        if a2 > 0:
            x = 760 + (j % 2) * 110
            for sg in (-1, 1): d.polygon([(x + sg * 10, y - 110), (x + sg * 58, y - 84), (x + sg * 52, y + 10), (x + sg * 14, y + 4)], fill=(36, 44, 86, int(220 * a2)))
    nombre(img, 310, 240, "BOTTES", (255, 255, 255), 64, ease(u * 4)); nombre(img, 800, 240, "SABOTS", (255, 90, 70), 64, ease(u * 4 - 1.5)); neige(img, t, n=60); return img
def v_sabot_gp(t, e, u):             # ras du sol : ses jambes de bouc et ses sabots avancent dans la neige
    img = flou(fond("rue").crop((0, 1000, W, H)).resize((W, H)), 7); lum_lune(1.2); k = ease(u); krampus(img, 900 - 600 * k, 1820, 3000, pas=t * 5, aL=(4, 0), aR=(4, 0))
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(int(t * 5))
    for _ in range(30): x = r.uniform(-200, 300) + 900 - 600 * k; y = 1800 - r.uniform(0, 120); q = r.uniform(3, 9); d.ellipse([x - q, y - q, x + q, y + q], fill=(236, 242, 255, 170))
    neige(img, t, n=80, taille=2); return img
_GRAV = {}
def v_gravure(t, e, u):              # gravure ancienne : le parchemin se déroule
    if "g" not in _GRAV:
        z = Image.new("RGB", (W, H), (240, 236, 226)); lumiere(cast=0); krampus(z, 540, 1500, 1050, aL=(40, 60), aR=(60, 110), yeux=0, cloche=0, mains=1)
        L = z.convert("L"); ed = L.filter(ImageFilter.FIND_EDGES).point(lambda v: 0 if v > 22 else 255); hatch = Image.new("L", (W, H), 255); dh = ImageDraw.Draw(hatch)
        for k in range(-H, W, 10): dh.line([(k, 0), (k + H, H)], fill=0, width=2)
        for k in range(0, W + H, 14): dh.line([(k, 0), (k - H, H)], fill=0, width=1)
        mid = L.point(lambda v: 255 if v > 130 else 0); dark = L.point(lambda v: 255 if v > 45 else 0)
        _GRAV["g"] = ImageChops.multiply(ImageChops.multiply(ed, ImageChops.lighter(hatch, mid)), dark).convert("RGB")
    c = Cv(); r = np.random.default_rng(4); c.grad((0, 0, W, H), (214, 190, 140), (186, 154, 104))
    for _ in range(30): X, Y = r.uniform(0, W), r.uniform(0, H); w = r.uniform(40, 200); c.soft(lambda dd: dd.ellipse([X - w, Y - w * .6, X + w, Y + w * .6], fill=255), 30, (140, 100, 60), .2)
    img = ImageChops.multiply(c.out(), _GRAV["g"]); d = ImageDraw.Draw(img); d.text((540, 160), "DER WAHRE KRAMPUS", font=police(80), fill=(60, 36, 20), anchor="mm"); d.text((540, 260), "TIROL · ANNO 1702", font=police(48), fill=(80, 50, 28), anchor="mm")
    k = ease(u / .7); yb = int(160 + (H - 160) * k); bg = Image.new("RGB", (W, H), (20, 14, 10)); bg.paste(img.crop((0, 0, W, yb)), (0, 0)); dd = ImageDraw.Draw(bg); dd.rounded_rectangle([20, yb - 30, W - 20, yb + 60], 40, fill=(196, 168, 116)); dd.line([(30, yb + 40), (W - 30, yb + 40)], fill=(120, 90, 56), width=10)
    lueur(bg, 900, 1700, 500, (255, 160, 70), .25 + .05 * s_(t * 9)); return bg
def v_masque_gp(t, e, u):            # gros plan : le masque fendu se tourne, les yeux s'allument
    img = flou(fond("place"), 12); lum_lune(1.2); k = ease(u * 1.3); krampus(img, 540, 900 + .86 * 3600, 3600, tete=.45 * (1 - k), face=.8 * (1 - k), yeux=k); torche(img, 120, 1400, 180, t); neige(img, t, n=80, taille=2); return img
def v_corne(t, e, u):                # très gros plan : la corne cassée, recollée au fil de fer
    img = flou(fond("village"), 14); lum_lune(1.3); h = 6000; tl = .10 * ease(u); krampus(img, 1212, 1956 + .86 * h, h, tete=tl, yeux=.6); neige(img, t, n=70, taille=2.4); return img
def v_hotte(t, e, u):                # dans la hotte d'osier, de petites mains pâles sortent et s'agrippent
    img = flou(fond("place"), 10); lum_lune(1.2); krampus(img, 540, 1000 + .80 * 2600, 2600, dos=True, mains=.2 + .8 * ease(u), pas=t * 2); neige(img, t, n=80, taille=2); return img
def v_main_osier(t, e, u):           # très gros plan : une petite main pâle agrippe le bord de la hotte
    img = flou(fond("place"), 14); lum_lune(1.3); krampus(img, 700 - 120 * ease(u), 900 + .80 * 6200, 6200, dos=True, mains=.3 + .7 * ease(u * 1.5), pas=t * 1.5); neige(img, t, n=70, taille=2.4); return img
def v_masque_parle(t, e, u):         # « Tu m'as compté. »
    img = assombrir(flou(fond("place"), 12), .25); lum_lune(1.3); krampus(img, 600, 1060 + .86 * 3000, 3000, tete=-.2, face=-.2, yeux=1); torche(img, 160, 1500, 200, t, .8); neige(img, t, n=70, taille=2); return img
def v_course(t, e, u):               # tu cours dans la ruelle, tu te retournes ; au fond, lui
    img = fond("rue"); lum_lune(); k = ease(u); krampus(img, 680, 1000 + 40 * k, 300 + 80 * k, pas=t * 6, yeux=1)
    ombre_sol(img, 330, 1500 + 300 * k, 120, 16); toi(img, 330 + 40 * s_(t * 6), 1500 + 300 * k, 700 + 400 * k, walk=t * 13, look=(-.3 * ease((u - .4) / .2), -.05), expr="peur"); neige(img, t); return img
def v_ext_course(t, e, u):           # le chalet de grand-père : tu cours vers la fenêtre allumée
    img = fond("ext"); lum_lune(); k = ease(u); ombre_sol(img, 540, 1900 - 380 * k, 90, 14); toi(img, 540 + 60 * k, 1900 - 380 * k, 900 - 420 * k, back=True, walk=t * 13); neige(img, t); return img
def v_rue_loin(t, e, u):             # cent mètres : tout au bout de la ruelle, la cloche sonne
    img = fond("rue"); lum_lune(); k = ease(u); o = krampus(img, 540, 1010 + 80 * k, 300 + 90 * k, pas=t * 5, cloche=1.8, yeux=.9); cx, cy = o.get("cloche", (540, 900)); d = ImageDraw.Draw(img, "RGBA"); a = abs(s_(t * 3.2))
    for j in range(3): r = 30 + j * 30 + 30 * a; d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(255, 230, 190, int(140 * a / (j + 1))), width=3)
    neige(img, t); return img
def v_cloche(t, e, u):               # très gros plan : la cloche rouillée qui se balance
    img = flou(fond("rue"), 10); lum_lune(1.2); o = krampus(img, 345, 2390, 2600, cloche=2.2, pas=t * 3, yeux=.9); cx, cy = o.get("cloche", (540, 960)); d = ImageDraw.Draw(img, "RGBA"); a = abs(s_(t * 3.2))
    for j in range(3): r = 220 + j * 90 + 60 * a; d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(255, 230, 190, int(120 * a / (j + 1))), width=6)
    neige(img, t, n=90, taille=2); return img
def v_cle(t, e, u, jeune=False):     # très gros plan : la clé tourne dans la vieille serrure
    img = fond("chalet").crop((520, 860, 760, 1287)).resize((W, H), Image.BICUBIC); lum_feu(); d = ImageDraw.Draw(img); cx, cy = 540, 1000
    d.rounded_rectangle([cx - 150, cy - 330, cx + 150, cy + 330], 30, fill=(44, 42, 40)); d.rounded_rectangle([cx - 130, cy - 310, cx + 130, cy + 310], 24, fill=(70, 66, 62))
    for y in (cy - 270, cy + 270): d.ellipse([cx - 16, y - 16, cx + 16, y + 16], fill=(30, 28, 26))
    d.ellipse([cx - 34, cy + 20, cx + 34, cy + 88], fill=(10, 8, 8)); d.polygon([(cx - 20, cy + 70), (cx + 20, cy + 70), (cx + 30, cy + 160), (cx - 30, cy + 160)], fill=(10, 8, 8))
    k = 0.0 if jeune else ease((u - .25) / .35); w = 130 * abs(c_(1.57 * k)) + 22; by = cy - 150
    if jeune: kk = ease(u / .7); toi_main(img, (cx + 140, by + 40 + 500 * (1 - kk)), (cx + 520, H + 200), SKIN, 2400)
    else: toi_main(img, (cx + w + 30, by + 30), (cx + 560, by + 900), (226, 196, 176), 2400)
    d = ImageDraw.Draw(img); d.rectangle([cx - 16, by + 60, cx + 16, cy + 60], fill=(168, 140, 76)); d.rectangle([cx - 16, by + 60, cx - 4, cy + 60], fill=(210, 182, 110))
    d.ellipse([cx - w, by - 110, cx + w, by + 70], fill=(176, 146, 80)); d.ellipse([cx - w * .55, by - 60, cx + w * .55, by + 20], fill=(70, 66, 62)); d.arc([cx - w + 8, by - 100, cx + w - 8, by + 60], 200, 300, fill=(236, 214, 150), width=8)
    lueur(img, cx - w * .5, by - 60, 80, (255, 220, 150), .3); return img
def toi_main(img, m, e_, col, s):
    ims, d, P = calque(0, 0, W, H, 1, col); limb(d, [P(*e_), P(*m)], s * .07, (118, 42, 36) if col != SKIN else (60, 84, 110)); hand(d, P(*m), P(*e_), s, col, 1.0); relief(img, ims, 0, 0, 900, 1)
def v_vieux_gp(t, e, u):             # grand-père porte un doigt à sa bouche et chuchote
    img = flou(chalet_feu(t), 10); lum_feu(); k = ease(u / .35); o = grand(img, vieux, 540, 2950, 2500, talk=t if u > .4 else None, look=(.0, .03), expr="inquiet"); hx, hy, hr = o["tete"]
    toi_main(img, (hx + hr * .1, hy + hr * (1.08 + 1.4 * (1 - k))), (hx + hr * 1.5, hy + hr * 3.6), (226, 196, 176), 1500); return img
def v_ext_chaines(t, e, u):          # vingt mètres : il longe le chalet, sa chaîne racle les volets
    img = fond("ext"); lum_lune(); k = ease(u); x = 1300 - 1500 * k; ombre_sol(img, x, 1480, 200, 24); o = krampus(img, x, 1480, 1150, pas=t * 4, aR=(70, 80), aL=(10, 4), yeux=.9)
    d = ImageDraw.Draw(img, "RGBA")
    if 1 in o: d.line([o[1], (o[1][0] + 260, o[1][1] + 40)], fill=(150, 154, 170, 200), width=10)
    for j in range(int(10 * k)): xx = 1200 - j * 150; d.line([(xx, 700 + 6 * j % 3), (xx - 120, 712)], fill=(220, 220, 230, 120), width=3)
    neige(img, t); return img
def v_volet(t, e, u):                # gros plan : la chaîne racle le volet, des rayures blanches apparaissent
    c = M._dec.get("volet")
    if c is None: cv = Cv(); wood(cv, 0, 0, W, H, (40, 70, 52), True, 131); [cv.l([(0, y), (W, y)], 6, (24, 44, 32)) for y in range(120, H, 240)]; cv.light([(540, 960, 700, 900, LUNE, .6)], (.4, .44, .6)); cv.noise(4, 131); M._dec["volet"] = c = cv.out()
    img = c.copy(); d = ImageDraw.Draw(img, "RGBA"); k = ease(u)
    for j in range(5): y = 600 + j * 170; x1 = -100 + 1300 * cl(k * 1.3 - j * .08); d.line([(-100, y), (x1, y + 60)], fill=(220, 226, 210, 200), width=6); d.line([(-100, y + 8), (x1, y + 70)], fill=(20, 30, 24, 200), width=3)
    x = -200 + 1400 * k
    for z in range(9): px = x - z * 70; py = 900 + 30 * s_(z + t * 3); d.ellipse([px - 40, py - 22, px + 40, py + 22], outline=(120, 124, 136), width=14) if z % 2 else d.line([(px - 40, py), (px + 40, py)], fill=(150, 154, 166), width=18)
    lueur(img, x, 900, 120, (255, 220, 160), .3); return img
def v_toi_fen(t, e, u):              # toi, éclairé par la fenêtre, tu lis les lettres
    img = assombrir(flou(fond("chalet"), 10), .3); lumiere(d=(.6, -.3), rim=(170, 200, 255), sh=(8, 10, 26), ks=.7, kr=.5, cast=.3); k = ease(u); grand(img, toi, 540, 2950, 2500, look=(.30, -.10 * k), expr="peur", tilt=.04 * k); lueur(img, 1080, 700, 500, (150, 180, 255), .3); return img
def v_masque_vitre(t, e, u):         # le masque collé à la vitre parle : « As-tu été sage ? »
    img = fond("fen_dehors"); lum_lune(1.3); krampus(img, 540, 900 + .86 * 2400, 2400, yeux=1, tete=.08 * s_(t)); cadre_fen(img); trace(img, 1); return img
def v_oeil_vitre(t, e, u):           # deux mètres : son œil ambré, collé au carreau givré
    img = fond("fen_dehors"); lum_lune(1.3); h = 8000; krampus(img, 540 - .031 * h, 960 + .008 * h + .86 * h, h, yeux=.4 + .6 * ease(u)); d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(14)
    for _ in range(60): x, y = r.uniform(0, W), r.uniform(0, H); L = r.uniform(30, 120); a = r.uniform(0, 6.3); d.line([(x, y), (x + c_(a) * L, y + s_(a) * L)], fill=(226, 236, 250, 120), width=3)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse([140, 560, 940, 1360], fill=255); img = Image.composite(img, Image.blend(img, Image.new("RGB", (W, H), (210, 224, 240)), .6), g.filter(ImageFilter.GaussianBlur(120))); return img
def v_vieux_dos(t, e, u):            # grand-père, de dos, se met entre toi et la fenêtre
    img = assombrir(chalet_feu(t, .8), .15); lum_feu(); k = ease(u); vieux(img, 700 + 120 * k, 1900, 1300, back=True, walk=t * 5 if u < .6 else None, aL=(40 + 40 * k, 30), aR=(20, 10)); toi(img, 260, 2000, 1000, look=(.2, -.05)); return img
def v_ext_part(t, e, u):             # il repart dans la ruelle, sa hotte sur le dos
    img = fond("rue"); lum_lune(); k = ease(u); krampus(img, 540, 1700 - 600 * k, 1100 - 700 * k, dos=True, pas=t * 5, mains=1.0); neige(img, t); fog(img, 1000, t, 30, .3, (200, 210, 240)); return img
def v_feu_eteint(t, e, u):           # le feu s'éteint : il ne reste que des braises et un filet de fumée
    img = fond("chalet").crop((0, 960, 360, 1600)).resize((W, H), Image.BICUBIC); k = 1 - ease(u / .6); img = assombrir(img, .45 * (1 - k)); feu(img, 510, 1720, 420, t, k); fumee(img, 510, 1660, t, 2.2, int(90 * (1 - k))); return img
def v_buee_toi(t, e, u):             # ta buée qui flotte dans le froid
    img = assombrir(flou(fond("chalet"), 10), .35); lum_lune(); o = grand(img, toi, 600, 3000, 2600, look=(-.05, -.06), expr="peur", tilt=-.04, talk=t); hx, hy, hr = o["tete"]; buee(img, hx - hr * .3, hy + hr * .55, t, 2.6, 110, -1); return img
def v_deux(t, e, u):                 # vous deux côte à côte : toi, tu fumes ; lui, non. tu tournes la tête vers lui
    img = assombrir(fond("chalet"), .3); lum_lune(); k = ease((u - .2) / .4); o = toi(img, 330, 2350, 1500, look=(.3 * k, .02), expr="peur"); buee(img, o["tete"][0] + 40, o["tete"][1] + 60, t, 1.3, 100, 1)
    vieux(img, 790, 2350, 1600, smile=True, look=(-.15, .02)); return img
def v_porte_coups(t, e, u):          # on frappe à la porte : elle tremble, la poussière tombe du linteau
    img = chalet_feu(t, .2); img = assombrir(img.crop((300, 440, 780, 1293)).resize((W, H), Image.BICUBIC), .2); L = (.08, .2, .32); kk = coups(u, L); img = secoue(img, (180, 180, 900, 1920), kk, t)
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(3)
    for a in L:
        z = (u - a) * 6
        if 0 < z < 1.6:
            for _ in range(40): x = r.uniform(180, 900); y = 200 + z * r.uniform(200, 900); q = r.uniform(2, 5); d.ellipse([x - q, y - q, x + q, y + q], fill=(220, 200, 170, int(200 * (1 - z / 1.6))))
    return img
def v_vrai(t, e, u):                 # dehors, devant la porte : un autre grand-père, une torche à la main, frappe et crie
    img = fond("seuil"); lum_lune(); kk = coups(u, (.12, .26, .40)); o = vieux(img, 790, 1900, 1250, aL=(80 + 30 * kk, 130 + 30 * kk), aR=(30, 30), talk=t, expr="peur", look=(-.25, -.05))
    torche(img, o[1][0], o[1][1] - 40, 130, t); buee(img, o["tete"][0] - 40, o["tete"][1] + 50, t * 1.5, 1.1, 110, -1); neige(img, t); return img
def v_faux_parle(t, e, u):           # « Qui vas-tu croire ? » : grand-père sourit, ses yeux luisent ; derrière lui, l'ombre à cornes
    img = assombrir(fond("chalet"), .4); lum_lune(); silhouette(img, lambda z: krampus(z, 640, 2400, 2400, yeux=0), (6, 4, 6), .8); o = grand(img, vieux, 540, 2950, 2400, smile=True, talk=t if M.PARLE > .05 else None, look=(0, .04))
    hx, hy, hr = o["tete"]
    for sg in (-1, 1): oeil_lueur(img, hx + sg * hr * .33, hy - hr * .02, 14, .9)
    return img
def v_fenetre_ombre(t, e, u):        # une ombre à cornes passe derrière le rideau d'une fenêtre allumée
    img = fond("ext").crop((110, 590, 410, 1123)).resize((W, H), Image.BICUBIC); x = 1500 - 2100 * u
    z = Image.new("RGB", (W, H), (0, 0, 0)); lumiere(cast=0); krampus(z, x, 2600, 2600, yeux=0); mm = z.convert("L").point(lambda v: 255 if v > 6 else 0); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).rectangle([70, 250, 1010, 1640], fill=150)
    img.paste((60, 30, 14), (0, 0), ImageChops.multiply(mm.filter(ImageFilter.GaussianBlur(14)), g)); neige(img, t, n=90, taille=2); return img
def v_porte_choix(t, e, u): return v_cle(t, e, u, jeune=True)      # ta main s'approche de la clé…
def v_A(t, e, u):                    # A : tu ouvres : la porte s'ouvre sur la neige et l'autre grand-père, torche à la main
    img = chalet_feu(t, .2); lum_lune(); k = ease(u / .7); d = ImageDraw.Draw(img); d.rectangle([380, 540, 700, 1500], fill=(30, 44, 80)); neige(img, t, (380, 540, 700, 1500), n=80)
    silhouette(img, lambda z: vieux(z, 560, 1480, 760, aR=(30, 30)), (10, 10, 20), .9); torche(img, 470, 1080, 70, t)
    door = fond("chalet").crop((380, 540, 700, 1500)); w = max(8, int(320 * (1 - k))); img.paste(door.resize((w, 960)), (380, 540)); toi(img, 760, 2300, 1300, back=True, aL=(40, 60)); return img
def v_B(t, e, u):                    # B : tu restes : grand-père te tend la main ; son ombre à cornes grandit
    img = assombrir(chalet_feu(t, .05), .35); lum_lune(); k = ease(u); silhouette(img, lambda z: krampus(z, 700, 1700, 1300 + 400 * k, yeux=0, aL=(40 + 40 * k, 80)), (6, 4, 6), .8)
    vieux(img, 720, 1900, 1150, smile=True, aL=(40 + 40 * k, 60 + 30 * k)); toi(img, 280, 2150, 1150, back=True); return img
def v_colline(t, e, u):              # l'appel à commenter : le Krampus sous la lune, il agite sa cloche
    img = fond("village"); lum_lune(); img = img.crop((300, 0, 1080, 1387)).resize((W, H), Image.BICUBIC); krampus(img, 600, 1820, 1150, ombre=.55, aR=(70, 130 + 20 * s_(t * 4)), cloche=2, yeux=1); neige(img, t, n=200); return img

B = None
SHOTS = {        # phrase -> [(moment, plan)] : une nouvelle image toutes les 1,5 à 3 s
 0: [(0, B), (.52, v_masque_noir)],
 1: [(0, v_montagne_torches), (.50, B)],
 2: [(0, v_masque_mis), (.52, v_cloches)],
 3: [(0, B), (.52, v_pieds_defile)],
 4: [(0, v_compte), (.40, B)],
 5: [(0, v_buee2), (.50, B)],
 6: [(0, v_traces), (.52, v_sabot_gp)],
 7: [(0, B), (.52, v_gravure)],
 8: [(0, v_masque_gp), (.45, v_corne)],
 9: [(0, v_hotte), (.50, v_main_osier)],
 10: [(0, B), ("dit", v_masque_parle)],
 11: [(0, v_course), (.50, v_ext_course)],
 12: [(0, v_rue_loin), (.50, v_cloche)],
 13: [(0, B), (.55, v_cle)],
 14: [(0, v_vieux_gp), (.50, B)],
 15: [(0, v_ext_chaines), (.50, v_volet)],
 16: [(0, B), (.60, v_toi_fen)],
 17: [(0, B), ("dit", v_masque_vitre)],
 18: [(0, v_oeil_vitre), (.50, v_vieux_dos)],
 19: [(0, v_ext_part), (.45, B)],
 20: [(0, v_feu_eteint), (.50, v_buee_toi)],
 21: [(0, B), (.50, v_deux)],
 22: [(0, v_porte_coups), (.45, v_vrai)],
 23: [(0, B), ("dit", v_faux_parle)],
 24: [(0, B), (.50, v_fenetre_ombre)],
 25: [(0, v_porte_choix), (.17, v_A), (.38, v_B), (.66, v_masque_noir)],     # le choix A / B
 26: [(0, v_colline)],                                                          # appel à commenter
}
PLAN_CHOIX = 25
CHOIX_ANIME = True
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
PARLANTS = (10, 17, 23)     # plans où il parle
CAMERA = {   # (moment, zoom, x, y, genre)
 "v_masque_noir": [(0, 1.03, 540, 900, "c"), (.5, 1.25, 540, 860, "z")], "v_montagne_torches": [(0, 1.03, 540, 1300, "c"), (.5, 1.3, 540, 1500, "z")], "v_masque_mis": [(0, 1.03, 540, 960, "c"), (.55, 1.25, 540, 760, "z")],
 "v_cloches": [(0, 1.05, 540, 960, "c"), (.5, 1.3, 540, 1000, "z")], "v_pieds_defile": [(0, 1.03, 540, 1300, "c"), (.5, 1.2, 540, 1500, "z")], "v_compte": [(0, 1.03, 540, 1100, "c"), (.5, 1.2, 540, 1000, "z")],
 "v_buee2": [(0, 1.03, 540, 960, "c"), (.5, 1.25, 700, 960, "z")], "v_traces": [(0, 1.03, 540, 960, "c"), (.6, 1.12, 540, 900, "z")], "v_sabot_gp": [(0, 1.05, 540, 1500, "c")],
 "v_gravure": [(0, 1.03, 540, 960, "c"), (.6, 1.25, 540, 900, "z")], "v_masque_gp": [(0, 1.05, 540, 900, "c"), (.55, 1.25, 540, 880, "z")], "v_corne": [(0, 1.05, 540, 960, "c"), (.5, 1.2, 520, 900, "z")],
 "v_hotte": [(0, 1.04, 540, 900, "c"), (.5, 1.3, 540, 800, "z")], "v_main_osier": [(0, 1.05, 540, 900, "c")], "v_masque_parle": [(0, 1.05, 540, 860, "c"), (.45, 1.3, 540, 860, "choc")],
 "v_course": [(0, 1.03, 540, 1300, "c"), (.5, 1.3, 540, 1250, "z")], "v_ext_course": [(0, 1.03, 540, 1200, "c")], "v_rue_loin": [(0, 1.03, 540, 900, "c"), (.45, 1.6, 540, 880, "z")],
 "v_cloche": [(0, 1.05, 540, 960, "c"), (.5, 1.3, 540, 1000, "z")], "v_cle": [(0, 1.05, 540, 960, "c"), (.45, 1.2, 540, 900, "choc")], "v_vieux_gp": [(0, 1.05, 540, 880, "c"), (.5, 1.2, 540, 860, "z")],
 "v_ext_chaines": [(0, 1.03, 540, 1000, "c"), (.5, 1.3, 540, 900, "z")], "v_volet": [(0, 1.05, 540, 960, "c")], "v_toi_fen": [(0, 1.05, 540, 880, "c"), (.5, 1.2, 540, 860, "z")],
 "v_masque_vitre": [(0, 1.05, 540, 900, "c"), (.45, 1.3, 540, 880, "choc")], "v_oeil_vitre": [(0, 1.05, 540, 960, "choc"), (.5, 1.3, 540, 960, "z")], "v_vieux_dos": [(0, 1.03, 540, 1000, "c"), (.5, 1.2, 600, 900, "z")],
 "v_ext_part": [(0, 1.03, 540, 1100, "c"), (.5, 1.3, 540, 1000, "z")], "v_feu_eteint": [(0, 1.05, 540, 1500, "c"), (.5, 1.2, 540, 1300, "z")], "v_buee_toi": [(0, 1.05, 520, 900, "c"), (.5, 1.2, 460, 950, "z")],
 "v_deux": [(0, 1.03, 540, 960, "c"), (.5, 1.25, 600, 800, "z")], "v_porte_coups": [(0, 1.03, 540, 960, "choc")], "v_vrai": [(0, 1.03, 540, 1100, "c"), (.5, 1.3, 600, 850, "z")],
 "v_faux_parle": [(0, 1.05, 540, 880, "c"), (.45, 1.3, 540, 860, "choc")], "v_fenetre_ombre": [(0, 1.03, 540, 960, "c")], "v_porte_choix": [(0, 1.05, 540, 960, "c")],
 "v_A": [(0, 1.03, 540, 1000, "c"), (.5, 1.3, 540, 1000, "z")], "v_B": [(0, 1.03, 540, 1100, "c"), (.6, 1.2, 640, 1000, "z")], "v_colline": [(0, 1.03, 540, 960, "c"), (.5, 1.3, 600, 1000, "z")],
 0: [(0, 1, 540, 960, "c"), (.25, 1.3, 400, 1200, "z")],
 1: [(0, 1, 540, 960, "c"), (.5, 1.03, 540, 1200, "c"), (.75, 1.3, 540, 1300, "z")],
 2: [(0, 1, 540, 960, "c")],
 3: [(0, 1, 540, 1200, "c"), (.25, 1.4, 640, 1300, "z")],
 4: [(0, 1, 540, 960, "c"), (.40, 1.03, 540, 1100, "c"), (.70, 1.12, 540, 1000, "z")],
 5: [(0, 1, 540, 960, "c"), (.5, 1.03, 540, 1200, "c"), (.75, 1.4, 580, 840, "z")],
 6: [(0, 1, 540, 960, "c")],
 7: [(0, 1.03, 540, 1000, "c"), (.22, 1.55, 540, 720, "z")],
 8: [(0, 1, 540, 960, "c")],
 9: [(0, 1, 540, 960, "c")],
 10: [(0, 1.03, 540, 1200, "c"), (.30, 1.5, 560, 1000, "z")],
 11: [(0, 1, 540, 960, "c")],
 12: [(0, 1, 540, 960, "c")],
 13: [(0, 1.03, 540, 1100, "choc"), (.30, 1.3, 600, 1200, "z")],
 14: [(0, 1, 540, 960, "c"), (.5, 1.03, 540, 1300, "c"), (.75, 1.3, 400, 1300, "z")],
 15: [(0, 1, 540, 960, "c")],
 16: [(0, 1.03, 540, 800, "c"), (.30, 1.4, 560, 640, "z")],
 17: [(0, 1.03, 540, 800, "c"), (.08, 1.12, 540, 850, "choc"), (.20, 1.2, 540, 900, "choc"), (.32, 1.1, 540, 900, "choc")],
 18: [(0, 1, 540, 960, "c")],
 19: [(0, 1, 540, 960, "c"), (.45, 1.03, 540, 1200, "c"), (.72, 1.35, 560, 1000, "z")],
 20: [(0, 1, 540, 960, "c")],
 21: [(0, 1.03, 540, 900, "c"), (.25, 1.25, 540, 860, "z")],
 22: [(0, 1, 540, 960, "c")],
 23: [(0, 1.03, 540, 1100, "c"), (.25, 1.3, 700, 1000, "z")],
 24: [(0, 1.03, 540, 1300, "c"), (.25, 1.3, 560, 1400, "z")],
}
ICONES = {"A": (25, .27), "B": (25, .52)}     # cartes du choix : plan et moment
