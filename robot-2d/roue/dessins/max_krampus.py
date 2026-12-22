# KRAMPUS (folklore alpin, look original), format « qualité max ». plan(i, e, u, t) -> image RGB du plan i (e = secondes depuis le début du plan, u = 0..1, t = temps global)
# Masque de bois sculpté et fendu, yeux ambrés au fond des orbites, une corne cassée réparée au fil de fer, fourrure gelée, sabots de bouc,
# bras trop longs avec des chaînes aux poignets, cloche rouillée à la ceinture, hotte d'osier d'où sortent de petites mains pâles. Aucun gore.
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
def escalier_pts(vy=560):
    L = []
    for i in range(11): k = (i / 10) ** 1.7; L.append((540 - 140 - 520 * k, 540 + 140 + 520 * k, vy + 140 + 1250 * k))
    return L
def d_escalier():   # du bas de l'escalier : les marches montent vers la porte
    c = Cv(); vy = 560; pierres(c, 0, 0, W, H, (96, 88, 80), 41, 120, 80); c.p([(0, 0), (380, vy - 120), (380, vy + 160), (0, H)], (0, 0, 0, 90)); c.p([(W, 0), (700, vy - 120), (700, vy + 160), (W, H)], (0, 0, 0, 120))
    c.r((390, vy - 300, 690, vy + 140), (24, 18, 14)); porte_bois(c, 400, vy - 290, 680, vy + 136, 42); c.r((400, vy + 128, 680, vy + 140), (190, 210, 240))
    P_ = escalier_pts(vy)
    for i in range(len(P_) - 1):
        a0, a1, ya = P_[i]; b0, b1, yb = P_[i + 1]; hh = (yb - ya) * .45; col = jit(PIERRE, np.random.default_rng(i), 8)
        c.p([(a0, ya), (a1, ya), (b1, yb - hh), (b0, yb - hh)], mix(col, (255, 255, 255), .1)); c.p([(b0, yb - hh), (b1, yb - hh), (b1, yb), (b0, yb)], mix(col, (0, 0, 0), .35)); c.l([(b0, yb - hh), (b1, yb - hh)], 2 + i * .5, mix(col, (255, 255, 255), .3))
        for _ in range(6): r = np.random.default_rng(i * 7 + _); X = r.uniform(b0, b1); c.l([(X, yb - hh + 2), (X + r.uniform(-20, 20), yb - 2)], 1.5, mix(col, (0, 0, 0), .5))
    c.l([(330, 0), (120, H)], 9, (90, 70, 46)); c.l([(334, 0), (124, H)], 3, (150, 120, 80))
    c.light([(540, vy + 140, 260, 120, LUNE, .9), (540, 1700, 600, 360, CHAUD, .9)], (.30, .30, .34)); c.noise(4, 41); return c
def d_porte():      # la porte de la cave, de près, depuis l'intérieur
    c = Cv(); pierres(c, 0, 0, W, H, (92, 86, 80), 51, 170, 110); c.soft(lambda d: d.rectangle([110, 160, 970, 1640], fill=255), 26, a=.8)
    porte_bois(c, 130, 170, 950, 1600, 52); c.r((130, 1600, 950, 1622), (210, 226, 250)); c.r((90, 1622, 990, H), (70, 64, 58)); pierres(c, 90, 1622, 990, H, (96, 90, 84), 53, 220, 120)
    r = np.random.default_rng(54)
    for _ in range(140): X, Y = r.uniform(130, 950), r.choice([r.uniform(170, 260), r.uniform(1500, 1600)]); q = r.uniform(1, 4); c.e((X - q, Y - q, X + q, Y + q), (230, 240, 255, 150))
    c.light([(540, 1640, 520, 160, LUNE, 1.0), (540, 900, 700, 900, CHAUD, .55)], (.34, .32, .34)); c.noise(4, 51); return c
def d_cave():       # la cave : pierre, poutres, tonneaux, bocaux, escalier à droite
    c = Cv(); pierres(c, 0, 0, W, 1480, (100, 92, 84), 61); poutres(c, 240, 4, (74, 50, 34), 62)
    c.r((380, 380, 620, 540), (20, 18, 18)); [c.r((380 + k * 60, 380, 388 + k * 60, 540), (60, 58, 58)) for k in range(5)]; c.r((372, 372, 628, 384), (90, 80, 70)); c.r((382, 520, 618, 540), NEIGE)
    c.r((40, 560, 340, 576), (88, 60, 38)); c.r((40, 760, 340, 776), (88, 60, 38))
    for k, (x, col) in enumerate(((80, (170, 60, 50)), (140, (210, 150, 50)), (200, (110, 130, 60)), (262, (150, 50, 80)), (310, (200, 110, 40)))): pot(c, x, 560, 46, 70 + (k % 2) * 16, col); pot(c, x + 14, 760, 52, 80 - (k % 3) * 10, col[::-1])
    for k in range(4): x = 480 + k * 40; c.l([(x, 240), (x, 300 + k * 12)], 2, (120, 100, 70)); c.e((x - 14, 296 + k * 12, x + 14, 330 + k * 12), (226, 216, 190)); c.e((x - 10, 300 + k * 12, x + 2, 316 + k * 12), (246, 240, 220))
    c.grad((0, 1480, W, H), (60, 50, 40), (92, 76, 56)); r = np.random.default_rng(63)
    for _ in range(900): X, Y = r.uniform(0, W), r.uniform(1490, H); a = r.uniform(-.8, .8); L = r.uniform(10, 34); c.l([(X, Y), (X + c_(a) * L, Y + s_(a) * L * .3)], 1.4, (180, 150, 80) if r.random() < .6 else (110, 90, 50))
    tonneau(c, 140, 1520, 230, 300, 64); tonneau(c, 330, 1500, 180, 240, 65)
    P_ = [(1080 - 100 * i, 1480 - 90 * i) for i in range(9)]
    for i, (x, y) in enumerate(P_): c.r((x - 120, y - 24, x + 30, y + 66), jit(PIERRE, r, 8)); c.l([(x - 120, y - 24), (x + 30, y - 24)], 3, (170, 160, 150)); c.r((x - 120, y + 66, x + 30, y + 72), (30, 26, 24))
    x, y = P_[-1]; c.r((x - 150, y - 300, x + 40, y - 24), (22, 16, 12)); porte_bois(c, x - 140, y - 290, x + 30, y - 26, 66); c.r((x - 140, y - 34, x + 30, y - 24), (190, 210, 240))
    c.light([(480, 1560, 560, 420, CHAUD, 1.05), (500, 460, 200, 200, LUNE, .5), (300, 700, 300, 300, CHAUD, .45), (850, 1000, 360, 600, CHAUD, .35)], (.30, .28, .30)); c.noise(4, 61); return c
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
DEC = {"village": d_village, "rue": d_rue, "escalier": d_escalier, "porte": d_porte, "cave": d_cave, "ext": d_ext}
def fond(n): return decor("krampus_" + n, DEC[n])

# ================= le KRAMPUS (une seule fonction pour toute la vidéo) =================
def poils(d, p, q2, w, n, ln, rg, wd, sway=0.0, col=FOUR):
    L = math.hypot(q2[0] - p[0], q2[1] - p[1]) + 1; nx, ny = -(q2[1] - p[1]) / L, (q2[0] - p[0]) / L
    for _ in range(n):
        u = rg.random(); o = rg.uniform(-.5, .5); x = p[0] + (q2[0] - p[0]) * u + nx * o * w; y = p[1] + (q2[1] - p[1]) * u + ny * o * w; l = ln * rg.uniform(.6, 1.3); a = sway + rg.uniform(-.3, .3) + o * .5
        ex, ey = x + s_(a) * l, y + c_(a) * l; k = rg.random(); cc = shade_of(col, .45) if k < .5 else light_of(col, .10) if k < .9 else mixc(col, GIVRE, .25)
        d.line([(x, y), ((x + ex) / 2 + rg.uniform(-1, 1) * wd, (y + ey) / 2), (ex, ey)], fill=cc, width=wd)
        if rg.random() < .12: d.line([((x + 2 * ex) / 3, (y + 2 * ey) / 3), (ex, ey)], fill=GIVRE, width=wd)
def krampus(img, x, y, h, face=0.0, aL=(18, 10), aR=(18, 10), ombre=0.0, yeux=.7, pas=None, tete=0.0, dos=False, alpha=1.0, cloche=1.0, mains=1.0, bouche=0.0):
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
    if not dos: hotte(False)
    for sg in (-1, 1):                                                               # jambes de bouc, sabots
        lv = max(0.0, sg * sp) * .04; hip, kn, hk, hf = A(sg * .065, .48), A(sg * .088, .31), A(sg * .058, .15 + lv), A(sg * .068, .012 + lv)
        limb(d, [kn, hk], q * .036, (50, 38, 32)); limb(d, [hk, hf], q * .026, (44, 34, 30)); limb(d, [hip, kn], q * .095, FOUR); poils(d, hip, kn, q * .09, 70, q * .07, rg, wd, sw, FOUR); poils(d, kn, hk, q * .05, 26, q * .045, rg, wd, sw)
        H_ = lambda du, dv: A(sg * .068 + du, lv + dv); d.polygon([H_(-.03, .02), H_(.03, .02), H_(.036, -.006), H_(-.036, -.006)], fill=(22, 20, 20)); d.line([H_(0, .02), H_(0, -.006)], fill=(70, 64, 60), width=w1 * 2); d.line([H_(-.026, .016), H_(.02, .016)], fill=(96, 90, 86), width=w1)
    T = [A(-.11, .46), A(.11, .46), A(.13, .56), A(.19, .70), A(.17, .775), A(.07, .815), A(-.07, .815), A(-.17, .775), A(-.19, .70), A(-.13, .56)]; d.polygon(T, fill=FOUR)
    for u in np.linspace(-.16, .16, 9): poils(d, A(u * .8, .80), A(u * .75, .47), q * .05, 34, q * .06, rg, wd, sw + u * .6)
    for u in np.linspace(-.12, .12, 7): poils(d, A(u, .49), A(u * 1.05, .44), q * .04, 12, q * .07, rg, wd, sw)
    for _ in range(40): u, v = rg.uniform(-.17, .17), rg.uniform(.70, .80); p = A(u, v); r_ = min(5 * f, q * rg.uniform(.002, .004)); d.ellipse([p[0] - r_, p[1] - r_, p[0] + r_, p[1] + r_], fill=(236, 244, 252))
    m = {}
    if not dos:                                                                      # ceinture et cloche rouillée
        d.line([A(-.125, .505), A(.125, .505)], fill=(70, 46, 30), width=int(q * .018)); d.line([A(-.125, .512), A(.125, .512)], fill=(120, 84, 54), width=w1)
        an = cloche * .38 * s_(NW * 3.2) + .3 * sp; pv = A(.075, .50); Bc = lambda lx, ly: (pv[0] + (lx * c_(an) + ly * s_(an)) * q, pv[1] + (-lx * s_(an) + ly * c_(an)) * q)
        d.line([Bc(0, 0), Bc(0, .022)], fill=(60, 40, 28), width=int(q * .008)); d.ellipse([*Bc(-.006, .068), *Bc(.006, .08)], fill=(30, 18, 12))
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
    corne(1, False); corne(-1, True)
    if dos: hotte(True)
    if not dos:                                                                      # masque de bois sculpté, fendu
        MK = [(-.052, -.075), (-.02, -.086), (.02, -.086), (.052, -.075), (.066, -.04), (.064, .0), (.056, .04), (.04, .08), (.018, .108), (0, .116), (-.018, .108), (-.04, .08), (-.056, .04), (-.064, 0), (-.066, -.04)]
        d.polygon([B(u * 1.06, v * 1.04 + .003) for u, v in MK], fill=(40, 26, 16)); d.polygon([B(u, v) for u, v in MK], fill=BOIS); d.polygon([B(u, v) for u, v in MK[3:9]] + [B(.02, .04), B(.03, -.05)], fill=shade_of(BOIS, .22))
        for k in range(-4, 5): u = k * .012; d.line([B(u, -.083), B(u * 1.15, -.02), B(u * .95, .05), B(u * .6, .10)], fill=shade_of(BOIS, .38), width=w1, joint="curve")
        for sg in (-1, 1):
            d.polygon([B(sg * .010, -.034), B(sg * .062, -.052), B(sg * .064, -.036), B(sg * .014, -.020)], fill=light_of(BOIS, .18)); d.line([B(sg * .014, -.020), B(sg * .064, -.036)], fill=(50, 30, 18), width=w1 * 2)
            cx, cy = B(sg * .031, -.008); rx, ry = q * .022, q * .016; d.ellipse([cx - rx * 1.2, cy - ry * 1.25, cx + rx * 1.2, cy + ry * 1.25], fill=shade_of(BOIS, .5)); d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(8, 5, 4))
            ye = max(yeux, .5 + .5 * pa) if pa > .02 else yeux; ec = mixc((40, 20, 8), AMBRE, ye); r2 = q * .0068; d.ellipse([cx - r2, cy - r2 + ry * .15, cx + r2, cy + r2 + ry * .15], fill=ec); d.ellipse([cx - r2 * .35, cy - r2 * .5 + ry * .15, cx + r2 * .35, cy + r2 * .5 + ry * .15], fill=mixc((20, 10, 4), (255, 240, 190), ye)); m.setdefault("yeux", []).append((cx / f + x0, (cy + ry * .15) / f + y0))
            d.arc([*B(sg * .05 - .02, .01), *B(sg * .05 + .02, .05)], 200 if sg < 0 else 280, 260 if sg < 0 else 340, fill=light_of(BOIS, .3), width=w1 * 2)
        d.polygon([B(-.008, -.022), B(.008, -.022), B(.015, .034), B(-.015, .034)], fill=light_of(BOIS, .12)); [d.ellipse([*B(sg * .009 - .005, .03), *B(sg * .009 + .005, .04)], fill=(30, 18, 10)) for sg in (-1, 1)]
        ho = .008 + .032 * pa; d.polygon([B(-.036, .062), B(.036, .062), B(.03, .062 + ho), B(-.03, .062 + ho)], fill=(12, 6, 4))
        for k in range(7): u = -.031 + k * .0092; d.rectangle([*B(u, .062), *B(u + .007, .071)], fill=light_of(BOIS, .35)); (d.rectangle([*B(u + .003, .062 + ho - .008), *B(u + .009, .062 + ho)], fill=light_of(BOIS, .25)) if ho > .02 else None)
        FE = [(.022, -.086), (.015, -.064), (.025, -.052), (.012, -.035), (.006, .0), (.014, .03), (.004, .06), (.012, .09), (.006, .114)]
        d.line([B(u + .0025, v) for u, v in FE], fill=light_of(BOIS, .4), width=w1); d.line([B(u, v) for u, v in FE], fill=(26, 14, 8), width=max(2, int(q * .005)), joint="curve")
        for u, v in ((.018, -.062), (.010, .015), (.008, .075)): d.line([B(u - .012, v - .002), B(u + .012, v + .002)], fill=FER, width=max(2, int(q * .004))); [d.ellipse([*B(u + z - .003, v - .003), *B(u + z + .003, v + .003)], fill=(170, 170, 176)) for z in (-.012, .012)]
    if ombre: a = ims.getchannel("A"); ims = Image.blend(ims, Image.new("RGBA", ims.size, (6, 6, 10, 255)), ombre); ims.putalpha(a)
    relief(img, ims, x0, y0, h, f, alpha); m["tete"] = (hx / f + x0, hy / f + y0)
    if not dos and yeux > 0:
        for ex, ey in m.get("yeux", []): lueur(img, ex, ey, max(7, h * .028), (255, 150, 40), .85 * min(1, yeux + pa) * alpha)
    return m

# ================= toi, ta sœur, la bougie, la couverture, la neige =================
def toi(img, x, y, h, **k): k.setdefault("expr", "peur"); k.setdefault("shirt", (60, 84, 110)); return perso(img, x, y, h, 'pull', **k)
def soeur(img, x, y, h, **k): k.setdefault("blink", True); k.setdefault("hair", (176, 126, 66)); return perso(img, x, y, h, 'pyjama', **k)
def bougie(img, x, y, s, t, eteint=0.0, penche=0.0):
    d = ImageDraw.Draw(img, "RGBA"); d.ellipse([x - s * .62, y - s * .12, x + s * .62, y + s * .14], fill=(120, 86, 40)); d.ellipse([x - s * .56, y - s * .14, x + s * .56, y + s * .06], fill=(196, 150, 70)); d.ellipse([x - s * .5, y - s * .12, x + s * .5, y + s * .02], fill=(150, 108, 50))
    d.rectangle([x - s * .16, y - s * 1.0, x + s * .16, y - s * .05], fill=(236, 226, 196)); d.rectangle([x + s * .06, y - s * 1.0, x + s * .16, y - s * .05], fill=(206, 192, 160)); d.ellipse([x - s * .16, y - s * 1.05, x + s * .16, y - s * .95], fill=(246, 238, 214))
    for u, l in ((-.12, .3), (.02, .5), (.1, .22)): d.rounded_rectangle([x + u * s - s * .03, y - s * 1.0, x + u * s + s * .03, y - s * (1 - l)], radius=int(s * .03), fill=(246, 240, 220))
    d.line([(x, y - s * 1.0), (x + s * .01, y - s * 1.1)], fill=(30, 24, 20), width=max(2, int(s * .025))); fx, fy = x, y - s * 1.1
    k = 1 - cl(eteint)
    if k > 0:
        fl = 1 + .14 * s_(t * 17) * s_(t * 5.3); a = penche + .10 * s_(t * 9); hh = s * .46 * k * fl
        for sc, col in ((1.0, (255, 140, 40, 150)), (.78, (255, 196, 80, 230)), (.5, (255, 244, 200, 255))):
            pts = [(fx + s_(a) * hh * sc * z + c_(a) * s * .1 * sc * k * s_(z * math.pi) * sd, fy - c_(a) * hh * sc * z + s_(a) * s * .1 * sc * s_(z * math.pi) * sd * .3) for sd in (1, -1) for z in (np.linspace(0, 1, 9) if sd == 1 else np.linspace(1, 0, 9))]
            d.polygon(pts, fill=col)
        d.ellipse([fx - s * .04, fy - s * .04, fx + s * .04, fy + s * .03], fill=(90, 130, 255, 200)); lueur(img, fx + s_(a) * hh * .4, fy - hh * .4, s * 2.4 * k, (255, 160, 70), .65 * fl)
    if eteint > 0:
        for j in range(14): z = j / 13; d.line([(fx + 14 * s_(t * 2 + z * 6) * z * s * .02, fy - z * s * 1.6), (fx + 14 * s_(t * 2 + z * 6 + .4) * z * s * .02, fy - (z + .08) * s * 1.6)], fill=(200, 200, 210, int(120 * (1 - z) * min(1, eteint * 2))), width=max(2, int(s * .03)))
    return (fx, fy)
def couverture(img, pts, h, col=(126, 52, 44)):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, y0, x1, y1 = int(min(xs)) - 4, int(min(ys)) - 4, int(max(xs)) + 4, int(max(ys)) + 4
    ims = Image.new("RGBA", (x1 - x0, y1 - y0), col + (255,)); d = ImageDraw.Draw(ims); g = max(30, int(h * .09))
    for z in range(0, ims.width + ims.height, g): d.line([(z, 0), (z - ims.height, ims.height)], fill=light_of(col, .25), width=max(2, g // 9)); d.line([(z - ims.height, 0), (z, ims.height)], fill=shade_of(col, .3), width=max(2, g // 12))
    for z in range(g // 2, ims.width + ims.height, g): d.line([(z, 0), (z - ims.height, ims.height)], fill=(220, 190, 120), width=max(1, g // 20))
    m = Image.new("L", ims.size, 0); ImageDraw.Draw(m).polygon([(px - x0, py - y0) for px, py in pts], fill=255); ims.putalpha(m); relief(img, ims, x0, y0, h, 1)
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
def cave(t, k=.12): img = fond("cave"); return vacille(img, t, k)
def secoue(img, box, k, t):          # une porte qui tremble sous les coups
    if k < .02: return img
    r = img.crop(box); dx, dy = int(10 * k * s_(t * 83)), int(5 * k * c_(t * 71)); img.paste(r, (box[0] + dx, box[1] + dy)); return img
def poussiere(img, t, u, L, box):     # poussière qui tombe après chaque coup
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(3)
    for a in L:
        z = (u - a) * 6
        if 0 < z < 1.6:
            for _ in range(40): x = r.uniform(box[0], box[2]); y = box[1] + z * r.uniform(200, 700); q = r.uniform(1.5, 4); d.ellipse([x - q, y - q, x + q, y + q], fill=(200, 186, 160, int(200 * (1 - z / 1.6))))
def groupe(img, t, x=470, fy=1720, couv=0.0, look=(.14, .02), expr="peur", aR=None, aL=None, blink=True, sx=0.0, tilt=0.0, talk=None):
    """toi assis contre le mur, ta sœur endormie contre toi, sous la couverture"""
    k = {} if talk is None else {"talk": talk}
    o = toi(img, x, fy + 360, 1180, look=look, expr=expr, aR=aR or (24, 30), aL=aL or REST, tilt=tilt, **k)
    soeur(img, x + 215 + sx, fy + 330, 820, incline=14, blink=blink, look=(-.1, .05))
    top = fy - 30 - 230 * couv
    couverture(img, [(x - 360, fy + 40), (x - 200, top + 40), (x + 40, top + 10 * s_(t)), (x + 300, top + 30), (x + 470, fy + 20), (x + 520, H + 10), (x - 380, H + 10)], 700)
    return o
def bras_bougie(img, x, y, t, s=230, sw=0.0):     # ta main qui tient la bougie, au premier plan
    ims, d, P = calque(x - 400, y - 200, x + 500, H + 100, 1.5, (60, 84, 110)); q = lambda a, b: P(a, b)
    d.polygon([q(x + 120, y + 90), q(x + 500, y + 320), q(x + 500, H + 100), q(x + 260, H + 100)], fill=(60, 84, 110)); [d.line([q(x + 180 + z, y + 160 + z * .5), q(x + 330 + z, H)], fill=(44, 62, 84), width=6) for z in (0, 60, 120)]
    d.rounded_rectangle([*q(x + 70, y + 40), *q(x + 200, y + 170)], radius=40, fill=SKIN); [d.rounded_rectangle([*q(x + 40 - j * 8, y + 50 + j * 30), *q(x + 120, y + 78 + j * 30)], radius=14, fill=SKIN) for j in range(4)]
    relief(img, ims, x - 400, y - 200, 900, 1.5); return bougie(img, x + 60 + sw, y + 70, s, t)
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

# ================= les plans de base (un par phrase) =================
def base(i, e, u, t):
    M.horloge(t)
    if i == 0:                       # on frappe à ta cave : la porte tremble, des sabots dans la lumière du dessous
        img = fond("porte"); L = (.22, .42); img = secoue(img, (130, 170, 950, 1622), coups(u, L), t); d = ImageDraw.Draw(img)
        for xx in (380 + 260 * u, 520 + 260 * u): d.rectangle([xx, 1600, xx + 90, 1624], fill=(14, 12, 16))
        poussiere(img, t, u, L, (140, 170, 940, 260)); lueur(img, 80, 1880, 520, (255, 150, 60), .35 + .05 * s_(t * 9)); fog(img, 1550, t, 30, .25, (190, 200, 230)); return img
    if i == 2:                       # dans la ruelle, un voisin rentre vite ; la lanterne s'éteint
        img = fond("rue"); lum_lune(); k = ease(u)
        if u > .62: d = ImageDraw.Draw(img); d.rectangle([278, 680, 322, 730], fill=(30, 30, 40)); lueur(img, 300, 705, 90, (255, 200, 120), .6 * max(0, 1 - (u - .62) * 8))
        else: lueur(img, 300, 705, 130, (255, 200, 120), .55)
        ombre_sol(img, 600 + 60 * k, 1500 - 380 * k, 80 - 40 * k, 12); perso(img, 600 + 60 * k, 1500 - 380 * k, 620 - 330 * k, 'pull', back=True, walk=t * 11, shirt=(70, 60, 50)); neige(img, t); return img
    if i == 3:                       # tu traverses la cave et tu poses la bougie
        img = cave(t, .05); lum_bougie(); k = ease(u / .6); x = 820 - 360 * k; y = 1760 + 40 * k; ombre_sol(img, x, y, 140, 20)
        pose = ease((u - .6) / .3)
        o = toi(img, x, y + 420 * pose, 980, walk=t * 8 if u < .6 else None, look=(-.1 + .1 * pose, .1 * pose), aR=(40 - 25 * pose, 70 - 40 * pose), expr="inquiet")
        bougie(img, o[1][0] + 10, o[1][1] - 10 + 60 * pose if pose < 1 else 1790, 70 + 20 * pose, t); motes(img, t, (0, 0, W, H), (255, 220, 160), 70); return img
    if i == 4:                       # ta sœur dort contre toi : tu remontes la couverture sur elle
        img = flou(cave(t, .06), 3); lum_bougie(); k = ease(u * 1.4); groupe(img, t, couv=k, look=(.20, .06), expr="inquiet", aR=(40 + 50 * k, 90 + 40 * k)); bougie(img, 840, 1840, 120, t); motes(img, t, (0, 0, W, H), (255, 220, 160), 60); return img
    if i == 6:                       # trois coups contre la porte : tu sursautes à chaque coup
        img = fond("escalier"); L = (.10, .19, .28); k = coups(u, L); img = secoue(img, (390, 260, 690, 700), k, t); poussiere(img, t, u, L, (300, 0, 780, 120)); lum_bougie()
        toi(img, 540 + 8 * k * s_(t * 60), 2300 - 40 * min(1, k), 1500, back=True, aL=(20 + 30 * min(1, k), 20 + 60 * min(1, k)), aR=(20 + 30 * min(1, k), 20 + 60 * min(1, k))); fog(img, 600, t, 30, .25, (180, 200, 240)); return img
    if i == 9:                       # le Krampus, en entier : il lève ses bras trop longs
        img = fond("rue"); lum_lune(); k = ease(u * 1.3); ombre_sol(img, 540, 1720, 260, 30); krampus(img, 540, 1720, 1240, aL=(16 + 70 * k, 10 + 110 * k), aR=(16 + 70 * k, 10 + 110 * k), yeux=.5 + .5 * k, cloche=1.4); fog(img, 1500, t, 40, .35, (200, 210, 240)); neige(img, t); return img
    if i == 12:                      # il frappe encore : ses longs doigts glissent sous la porte
        img = fond("porte"); img = secoue(img, (130, 170, 950, 1622), coups(u, (.05, .14)), t); lum_lune(); k = ease((u - .04) / .3); ims, d, P = calque(200, 1560, 900, H, 2, (60, 50, 46))
        for j, xx in enumerate((400, 470, 540, 610)):
            l = (250 + 50 * (j % 2)) * k + 10 * s_(t * 3 + j); a = (j - 1.5) * .18; p0 = P(xx, 1612); p1 = P(xx + s_(a) * l * .6, 1612 + l * .6); p2 = P(xx + s_(a) * l, 1612 + l)
            if l > 6: limb(d, [p0, p1, p2], 50, (40, 32, 30)); limb(d, [p0, p1, p2], 40, (82, 66, 58)); d.polygon([(p2[0] - 12, p2[1]), (p2[0] + 12, p2[1]), (p2[0] + s_(a) * 40, p2[1] + 50)], fill=(214, 206, 180))
        d2 = ImageDraw.Draw(img); d2.rectangle([130, 1590, 950, 1614], fill=(18, 16, 20)); relief(img, ims, 200, 1560, 300, 2); lueur(img, 540, 1640, 300, (150, 180, 255), .25); return img
    if i == 16:                      # le loquet se soulève lentement ; une ombre bouche la lumière sous la porte
        img = fond("escalier"); d = ImageDraw.Draw(img); k = ease((u - .2) / .5); d.rectangle([400, 684, 680, 698], fill=(190, 210, 240)); d.rectangle([420 + 40 * k, 684, 660 - 30 * k, 698], fill=(12, 10, 14)) if k > .05 else None
        d.ellipse([594, 492, 642, 538], fill=(96, 62, 38)); cx, cy = 618, 506; a = -1.3 * k; d.ellipse([cx + s_(a) * 34 - 22, cy + c_(a) * 34 - 22, cx + s_(a) * 34 + 22, cy + c_(a) * 34 + 22], outline=(70, 68, 66), width=8)
        fog(img, 620, t, 30, .25, (180, 200, 240)); motes(img, t, (0, 0, W, H), (255, 220, 160), 60); return img
    if i == 17:                      # tu respires enfin : tu relèves la bougie
        img = cave(t, .06); lum_bougie(); k = ease((u - .2) / .5); o = groupe(img, t, look=(.10 - .1 * k, -.12 * k), expr="inquiet", aR=(40 + 60 * k, 70 + 80 * k), tilt=-.06 * k)
        bougie(img, o[1][0] + 10, o[1][1] - 20, 110, t); d = ImageDraw.Draw(img, "RGBA"); hx, hy, hr = o["tete"]
        for j in range(3): z = ((e * 1.2 + j * .33) % 1); d.ellipse([hx + 40 + z * 120 - 30 * (1 + z), hy + hr * .5 - z * 80 - 18 * (1 + z), hx + 40 + z * 120 + 30 * (1 + z), hy + hr * .5 - z * 80 + 18 * (1 + z)], fill=(230, 236, 246, int(90 * (1 - z))))
        return img
    if i == 19:                      # il se penche sur vous : sa longue main s'approche de ta sœur
        img = cave(t, .1); lum_bougie(d=(-.3, .6)); groupe(img, t, x=330, look=(.22, -.06), expr="peur"); k = ease(u / .8)
        krampus(img, 830, 1900, 1300, tete=-.30, face=-.6, aL=(20 + 60 * k, 30 + 60 * k), aR=(12, 6), yeux=.8); bougie(img, 640, 1860, 110, t, penche=.3); return img
    if i == 21:                      # il recule et remonte l'escalier, à reculons
        img = cave(t, .08); lum_bougie(); k = ease(u * 1.1); x, y = 820 - 420 * k, 1560 - 400 * k; h = 1000 - 260 * k
        krampus(img, x, y, h, pas=t * 4, yeux=.8 - .4 * k, cloche=1.2, ombre=.2 + .35 * k); groupe(img, t, x=300, look=(.24, -.12), expr="peur"); bougie(img, 600, 1860, 110, t); return img
    if i == 23:                      # contre toi, sous la couverture, deux yeux ambrés s'ouvrent
        img = assombrir(flou(cave(t, .08), 8), .35); lum_bougie(.7); grand(img, toi, 160, 2900, 2600, look=(.25, .05), expr="peur")
        ims, d, P = calque(300, 500, 1180, H, 1.5, (110, 44, 38)); d.ellipse([*P(380, 560), *P(1010, 1320)], fill=(110, 44, 38)); d.polygon([P(360, 1000), P(1040, 1000), P(1180, H), P(260, H)], fill=(110, 44, 38))
        for z in range(10): d.arc([*P(420 + z * 20, 600 + z * 15), *P(980 - z * 10, 1300)], 200, 320, fill=(150, 70, 56) if z % 2 else (80, 30, 26), width=6)
        d.ellipse([*P(500, 760), *P(900, 1130)], fill=(14, 8, 8)); relief(img, ims, 300, 500, 1400, 1.5); k = ease((u - .25) / .4)
        for ex in (630, 770): oeil_lueur(img, ex, 940 + 4 * s_(t * 2), 34, k)
        return img
    if i == 24:                      # au loin, il repart avec sa hotte : les petites mains s'agitent
        img = fond("village"); lum_lune(); k = ease(u); krampus(img, 560, 1800 - 330 * k, 900 - 420 * k, dos=True, pas=t * 5, mains=1.0); neige(img, t); fog(img, 1300, t, 30, .3, (200, 210, 240)); return img
    return cave(t)

# ================= les plans en plus : de vraies images différentes =================
def v_masque_noir(t, e, u):          # le masque sort du noir, les yeux s'allument
    img = Image.new("RGB", (W, H), (4, 4, 8)); lum_bougie(1.2, d=(.5, .6)); k = ease(u); krampus(img, 560, 3000 + 400 * k, 2700 + 500 * k, ombre=.5 - .2 * k, yeux=ease(u * 2), tete=.12 * s_(t)); fog(img, 1300, t, 40, .35, (60, 40, 30)); return img
def v_village(t, e, u):              # vue large : le Krampus descend la rue du village
    img = fond("village"); lum_lune(); k = ease(u); ombre_sol(img, 540, 1240 + 300 * k, 40 + 30 * k, 8); krampus(img, 540 + 30 * s_(u * 2), 1240 + 300 * k, 220 + 160 * k, pas=t * 6, yeux=.8)
    fog(img, 640, t, 20, .2, (160, 170, 210)); neige(img, t, n=200); return img
def v_pieds(t, e, u):                # ras du sol : les sabots dans la neige, les chaînes qui traînent
    img = flou(fond("rue").crop((0, 900, W, H)).resize((W, H)), 5); lum_lune(); k = ease(u); d = ImageDraw.Draw(img, "RGBA")
    for j in range(6): y = 1500 - j * 150 + 300 * k; d.ellipse([480 + (j % 2) * 120 - 40, y, 480 + (j % 2) * 120 + 40, y + 24], fill=(70, 80, 110, 160))
    krampus(img, 540, 1640 + 200 * k, 2500 + 400 * k, pas=t * 5, aL=(8, 2), aR=(8, 2)); neige(img, t, n=120, taille=1.6); return img
def v_montagne(t, e, u):             # les Alpes, le village : les fenêtres s'éteignent une à une
    img = fond("village"); d = ImageDraw.Draw(img); L = fenetres()
    for j, (a, b, c2, d2) in enumerate(L):
        if u > .2 + j * .1: d.rectangle([a, b, c2, d2], fill=(22, 28, 44))
    px = 60 + 420 * ease(u); img = img.crop((px, 560, px + 540, 560 + 960)).resize((W, H), Image.BICUBIC); neige(img, t, n=180, taille=1.3); return img
def v_descente(t, e, u):             # tu descends l'escalier de la cave, la bougie à la main
    img = fond("escalier"); b = abs(s_(t * 4)); img = cam(img, t, 1.5 - .35 * ease(u), (540, 1300 - 300 * ease(u) + 20 * b)); lum_bougie(); bras_bougie(img, 560, 1180 + 30 * b, t, 260, 10 * s_(t * 4)); motes(img, t, (0, 0, W, H), (255, 220, 160), 70); return img
def v_soeur_gp(t, e, u):             # gros plan : ta sœur dort ; ta main lui caresse les cheveux
    img = flou(cave(t, .06), 10); lum_bougie(); o = grand(img, soeur, 540, 2950, 2400, look=(0, .05)); hx, hy, hr = o["tete"]; k = ease(u); ims, d, P = calque(0, 0, W, H, 1, SKIN)
    m = P(220 + 500 * k, hy - hr * .95 + 60 * s_(k * 3)); e_ = P(-80, hy - hr * 1.4); limb(d, [e_, m], 150, (60, 84, 110)); hand(d, (m[0] + 60, m[1] + 10), m, 1800, SKIN); relief(img, ims, 0, 0, 900, 1); lueur(img, 900, 1700, 400, (255, 160, 70), .3); return img
def v_cloche(t, e, u):               # très gros plan : la cloche rouillée qui se balance
    img = flou(fond("rue"), 14); lum_lune(); o = krampus(img, 160, 3560, 5200, cloche=2.2, pas=t * 3); cx, cy = o.get("cloche", (540, 960)); d = ImageDraw.Draw(img, "RGBA"); a = abs(s_(t * 3.2))
    for j in range(3): r = 220 + j * 90 + 60 * a; d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(255, 230, 190, int(120 * a / (j + 1))), width=6)
    neige(img, t, n=90, taille=2); return img
def v_chaines(t, e, u):              # la chaîne du poignet traîne dans la neige
    img = flou(fond("rue").crop((0, 800, W, H)).resize((W, H)), 6); lum_lune(); krampus(img, -100 + 260 * ease(u), 1760, 3400, pas=t * 4, aR=(4, 0), aL=(4, 0)); d = ImageDraw.Draw(img, "RGBA")
    for j in range(8): x = 540 + 260 * ease(u) - j * 70; d.line([(x, 1700 + 6 * s_(j)), (x - 50, 1712)], fill=(140, 150, 180, 150), width=14)
    neige(img, t, n=100, taille=1.8); return img
def v_serrure(t, e, u):              # par le trou de la serrure : le masque, dehors, qui parle
    z = flou(fond("rue"), 4); lum_lune(); k = ease(u); krampus(z, 520, 960 + .86 * (2400 + 300 * k) + 120, 2400 + 300 * k, yeux=1, tete=.15 - .15 * k); neige(z, t)
    img = Image.new("RGB", (W, H), (10, 7, 5)); m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m); dm.ellipse([290, 520, 790, 1020], fill=255); dm.polygon([(420, 900), (660, 900), (760, 1560), (320, 1560)], fill=255); img.paste(z, (0, 0), m.filter(ImageFilter.GaussianBlur(4)))
    r = np.random.default_rng(1); d = ImageDraw.Draw(img)
    for _ in range(30): y = r.uniform(0, H); d.line([(0, y), (W, y + r.uniform(-20, 20))], fill=(30, 20, 12), width=3)
    return img
def v_toi_gp(t, e, u):               # gros plan : tu réponds « oui »… et tu regardes ta sœur
    img = flou(cave(t, .06), 10); lum_bougie(); lk = .25 * bump(u, .55, .2); grand(img, toi, 540, 2950, 2500, look=(lk, .04), talk=t if u < .4 else None, expr="peur", tilt=.05 * lk); lueur(img, 800, 1900, 500, (255, 160, 70), .3); return img
def v_doigts(t, e, u):               # derrière ton dos, tu croises les doigts
    img = flou(cave(t, .06).crop((200, 1300, 740, 1920)).resize((W, H)), 8); lum_bougie(); ims, d, P = calque(0, 0, W, H, 1, SKIN); k = ease((u - .2) / .4)
    d.polygon([P(200, H + 50), P(900, H + 50), P(760, 1400), P(360, 1400)], fill=(60, 84, 110)); [d.line([P(380 + z * 70, 1420), P(300 + z * 110, H)], fill=(44, 62, 84), width=8) for z in range(6)]
    d.rounded_rectangle([*P(380, 1050), *P(720, 1430)], radius=110, fill=SKIN)
    for j, xx in enumerate((400, 490, 580, 670)):
        if j == 2: continue
        d.rounded_rectangle([*P(xx - 40, 620 + abs(j - 1.5) * 60), *P(xx + 40, 1120)], radius=40, fill=SKIN); d.line([P(xx - 30, 860), P(xx + 30, 860)], fill=(200, 196, 190), width=5)
    mx = 580 - 120 * k; d.polygon([P(560, 1110), P(620, 1110), P(mx + 40, 620), P(mx - 40, 620)], fill=SKIN); d.line([P(mx - 30, 800), P(mx + 34, 812)], fill=(200, 196, 190), width=5)
    d.rounded_rectangle([*P(700, 1180), *P(860, 1270)], radius=40, fill=SKIN); relief(img, ims, 0, 0, 1000, 1); return img
def v_rue_loin(t, e, u):             # trente mètres : tout au bout de la ruelle, la cloche sonne
    img = fond("rue"); lum_lune(); k = ease(u); o = krampus(img, 540, 1010 + 80 * k, 300 + 90 * k, pas=t * 5, cloche=1.8, yeux=.9); cx, cy = o.get("cloche", (540, 900)); d = ImageDraw.Draw(img, "RGBA"); a = abs(s_(t * 3.2))
    for j in range(3): r = 30 + j * 30 + 30 * a; d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(255, 230, 190, int(140 * a / (j + 1))), width=3)
    neige(img, t); return img
def v_soupirail(t, e, u):            # par le soupirail : des sabots passent dans la neige
    z = fond("rue").crop((0, 1000, W, 1600)).resize((W, 600)); lum_lune(); krampus(z, 1300 - 1600 * ease(u), 540, 1500, pas=t * 5, ombre=.35); neige(z, t, (0, 0, W, 600))
    img = assombrir(fond("cave"), .35); img.paste(z.crop((90, 0, 990, 500)), (90, 700)); d = ImageDraw.Draw(img); d.rectangle([80, 690, 1000, 1210], outline=(50, 40, 30), width=24)
    for x in range(190, 1000, 130): d.rectangle([x - 9, 700, x + 9, 1200], fill=(40, 40, 44)); d.line([(x - 4, 700), (x - 4, 1200)], fill=(120, 120, 126), width=3)
    d.rectangle([90, 1150, 990, 1200], fill=NEIGE); lueur(img, 540, 1500, 500, (255, 150, 60), .25); return img
_GRAV = {}
def v_gravure(t, e, u):              # gravure ancienne de la Krampusnacht : le parchemin se déroule
    if "g" not in _GRAV:
        z = Image.new("RGB", (W, H), (240, 236, 226)); lumiere(cast=0); krampus(z, 540, 1500, 1050, aL=(40, 60), aR=(60, 110), yeux=0, cloche=0, mains=1)
        L = z.convert("L"); ed = L.filter(ImageFilter.FIND_EDGES).point(lambda v: 0 if v > 22 else 255); hatch = Image.new("L", (W, H), 255); dh = ImageDraw.Draw(hatch)
        for k in range(-H, W, 10): dh.line([(k, 0), (k + H, H)], fill=0, width=2)
        for k in range(0, W + H, 14): dh.line([(k, 0), (k - H, H)], fill=0, width=1)
        mid = L.point(lambda v: 255 if v > 130 else 0); dark = L.point(lambda v: 255 if v > 45 else 0)
        g = ImageChops.multiply(ImageChops.multiply(ed, ImageChops.lighter(hatch, mid)), dark); _GRAV["g"] = g.convert("RGB")
    c = Cv(); r = np.random.default_rng(4); c.grad((0, 0, W, H), (214, 190, 140), (186, 154, 104))
    for _ in range(30): X, Y = r.uniform(0, W), r.uniform(0, H); w = r.uniform(40, 200); c.soft(lambda dd: dd.ellipse([X - w, Y - w * .6, X + w, Y + w * .6], fill=255), 30, (140, 100, 60), .2)
    img = ImageChops.multiply(c.out(), _GRAV["g"])
    d = ImageDraw.Draw(img); d.text((540, 160), "KRAMPUSNACHT", font=police(96), fill=(60, 36, 20), anchor="mm"); d.text((540, 260), "5. DEZEMBER · ANNO 1689", font=police(48), fill=(80, 50, 28), anchor="mm")
    k = ease(u / .7); yb = int(160 + (H - 160) * k); bg = Image.new("RGB", (W, H), (20, 14, 10)); bg.paste(img.crop((0, 0, W, yb)), (0, 0)); dd = ImageDraw.Draw(bg); dd.rounded_rectangle([20, yb - 30, W - 20, yb + 60], 40, fill=(196, 168, 116)); dd.line([(30, yb + 40), (W - 30, yb + 40)], fill=(120, 90, 56), width=10)
    lueur(bg, 900, 1700, 500, (255, 160, 70), .25 + .05 * s_(t * 9)); return bg
def v_masque_gp(t, e, u):            # gros plan : la tête se tourne vers toi, les yeux s'allument
    img = flou(fond("rue"), 12); lum_lune(1.2); k = ease(u * 1.3); krampus(img, 540, 900 + .86 * 3600, 3600, tete=.45 * (1 - k), face=.8 * (1 - k), yeux=k); neige(img, t, n=80, taille=2); return img
def v_corne(t, e, u):                # très gros plan : la corne cassée, recollée au fil de fer
    img = flou(fond("village"), 14); lum_lune(1.3); h = 6000; tl = .10 * ease(u); krampus(img, 1212, 1956 + .86 * h, h, tete=tl, yeux=.6); neige(img, t, n=70, taille=2.4); return img
def v_hotte(t, e, u):                # dans la hotte d'osier, de petites mains pâles sortent et s'agrippent
    img = flou(fond("village"), 10); lum_lune(1.2); krampus(img, 540, 1000 + .80 * 2600, 2600, dos=True, mains=.2 + .8 * ease(u), pas=t * 2); neige(img, t, n=80, taille=2); return img
def v_epaule(t, e, u):               # par-dessus son épaule : ta maison, le soupirail allumé
    img = fond("ext"); lum_lune(); k = ease(u); krampus(img, 900 - 80 * k, 2700 - 60 * k, 2400 - 200 * k, dos=True, pas=t * 4); neige(img, t); return img
def v_dehors_porte(t, e, u):         # dehors : il se penche vers ton soupirail et parle
    img = fond("ext"); lum_lune(); k = ease(u); ombre_sol(img, 760, 1480, 200, 24); krampus(img, 760 - 40 * k, 1480, 1150, tete=-.35 * k, face=-.5, aL=(20 + 40 * k, 50 + 60 * k), yeux=1); neige(img, t); return img
def v_bougie(t, e, u):               # la flamme se couche vers la porte
    img = assombrir(flou(cave(t, .05), 12), .35); bougie(img, 540, 1650, 560, t, penche=.9 * ease((u - .15) / .6)); return img
def v_dos_toi(t, e, u):              # de dos : tu serres ta sœur contre toi, face à l'escalier
    img = fond("escalier"); lum_bougie(); k = ease(u); toi(img, 420, 2400, 1500, back=True, aR=(30 + 50 * k, 40 + 70 * k)); soeur(img, 820 - 160 * k, 2350, 1000, back=True); fog(img, 620, t, 30, .25, (180, 200, 240)); return img
def v_rue_proche(t, e, u):           # dix mètres : ses chaînes raclent la neige
    img = fond("rue"); lum_lune(); k = ease(u); ombre_sol(img, 560, 1420 + 120 * k, 180, 22); o = krampus(img, 560, 1420 + 120 * k, 760 + 160 * k, pas=t * 5, aL=(6, 2), aR=(6, 2), yeux=.9)
    d = ImageDraw.Draw(img, "RGBA"); [d.line([(o[sg][0], o[sg][1] + 120), (o[sg][0] + sg * 10, 1600)], fill=(140, 150, 180, 120), width=12) for sg in (-1, 1) if sg in o]; neige(img, t); return img
def v_ext_ombre(t, e, u):            # son ombre passe sur la façade et cache le soupirail
    img = fond("ext"); x = 1400 - 1800 * u; silhouette(img, lambda z: krampus(z, x, 1750, 1700, pas=t * 4, yeux=0), (8, 8, 16), .75)
    neige(img, t); return img
def v_chuchote(t, e, u):             # tu murmures « je dors » : ta buée dans le froid
    img = flou(fond("escalier"), 10); lum_lune(); o = grand(img, toi, 600, 3000, 2600, look=(-.05, -.16), talk=t, expr="peur", tilt=-.08); hx, hy, hr = o["tete"]; d = ImageDraw.Draw(img, "RGBA")
    for j in range(4): z = ((e * .9 + j * .25) % 1); d.ellipse([hx - 60 - z * 240 - 60 * (1 + z), hy + hr * .55 - z * 160 - 40 * (1 + z), hx - 60 - z * 240 + 60 * (1 + z), hy + hr * .55 - z * 160 + 40 * (1 + z)], fill=(230, 236, 246, int(70 * (1 - z))))
    return img
def v_haut(t, e, u):                 # vu du plafond : vous deux dans le cercle de la bougie ; une ombre à cornes s'allonge
    c = M._dec.get("haut")
    if c is None:
        cv = Cv(); cv.r((0, 0, W, H), (78, 62, 44)); r = np.random.default_rng(8)
        for _ in range(1400): X, Y = r.uniform(0, W), r.uniform(0, H); a = r.uniform(0, 6.3); L = r.uniform(10, 40); cv.l([(X, Y), (X + c_(a) * L, Y + s_(a) * L)], 1.4, (170, 140, 80) if r.random() < .6 else (100, 80, 50))
        cv.rr((180, 1060, 900, 1560), 80, (126, 52, 44)); [cv.l([(180 + z, 1060), (180 + z - 300, 1560)], 5, (160, 90, 70)) for z in range(60, 1100, 60)]
        cv.e((300, 900, 520, 1120), (60, 84, 110)); cv.e((330, 860, 490, 1020), (62, 46, 36)); cv.e((600, 940, 780, 1110), (64, 104, 120)); cv.e((620, 900, 760, 1040), (176, 126, 66)); cv.e((520, 1240, 560, 1280), (236, 226, 196)); M._dec["haut"] = c = cv.out()
    img = c.copy(); k = ease(u); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse([140, 760, 940, 1760], fill=255)
    img = Image.composite(img, assombrir(img, .8), g.filter(ImageFilter.GaussianBlur(120))); silhouette(img, lambda z: krampus(z, 540, 150 + 1050 * k, 1300, yeux=0, aL=(30, 40), aR=(30, 40)), (4, 2, 2), .85); lueur(img, 540, 1240, 160, (255, 170, 80), .8 + .1 * s_(t * 11)); return img
def v_sabots(t, e, u):               # trois mètres : ses sabots descendent les marches
    img = fond("escalier"); lum_lune(); k = ease(u); krampus(img, 540, 820 + 260 * k, 1500 + 500 * k, pas=t * 3, ombre=.35, aL=(6, 2), aR=(6, 2)); fog(img, 700, t, 30, .3, (180, 200, 240)); return img
def v_poignee(t, e, u):              # l'anneau retombe ; l'ombre sous la porte s'en va
    img = fond("porte"); img = secoue(img, (130, 170, 950, 1622), bump(u, .1, .06), t); d = ImageDraw.Draw(img); k = ease(u / .5); cx, cy = 770, 911; a = -1.6 * (1 - k) + .5 * s_(e * 9) * math.exp(-e * 2) * k; d.rectangle([700, 880, 840, 1000], fill=(44, 42, 40))
    d.ellipse([cx + s_(a) * 30 - 30, cy + c_(a) * 30 - 30, cx + s_(a) * 30 + 30, cy + c_(a) * 30 + 30], outline=(70, 68, 66), width=10); xx = 480 + 600 * k; d.rectangle([xx, 1600, xx + 160, 1624], fill=(14, 12, 16))
    img = cam(img, t, 1.6, (700, 1200)); return img
def v_rue_vide(t, e, u):             # la ruelle vide ; la lanterne s'éteint
    img = fond("rue"); on = u < .5; d = ImageDraw.Draw(img); d.rectangle([798, 1080 - 400 - 60, 842, 1080 - 400 - 10], fill=(255, 214, 140) if on else (30, 30, 40)); lueur(img, 820, 650, 140, (255, 200, 120), .5 if on else .0); fog(img, 1100, t, 30, .3, (200, 210, 240)); neige(img, t, n=220); return img
def v_jumpscare(t, e, u):            # dix centimètres : le masque surgit
    img = assombrir(cave(t, .2), .5); lum_bougie(1.3); k = min(1, e / .18); h = 2500 + 1700 * ease(k); krampus(img, 540, 1000 + .86 * h, h, yeux=1, bouche=.6, tete=.1 * s_(t * 3)); return img
def v_reflet_oeil(t, e, u):          # dans ton œil : le reflet du masque
    img = Image.new("RGB", (W, H), (236, 214, 200)); d = ImageDraw.Draw(img); d.ellipse([-200, 520, 1280, 1400], fill=(250, 246, 240)); d.ellipse([-210, 500, 1290, 1420], outline=(200, 160, 150), width=30)
    k = .6 + .4 * ease(u); R = 330; d.ellipse([540 - R, 960 - R, 540 + R, 960 + R], fill=(96, 64, 40)); [d.line([(540 + c_(a) * 90, 960 + s_(a) * 90), (540 + c_(a) * R, 960 + s_(a) * R)], fill=(70, 44, 26) if j % 2 else (130, 90, 56), width=6) for j, a in enumerate(np.arange(0, 6.28, .12))]
    pr = 120 + 130 * k; d.ellipse([540 - pr, 960 - pr, 540 + pr, 960 + pr], fill=(6, 4, 4)); z = Image.new("RGB", (W, H), (0, 0, 0)); lum_bougie(); krampus(z, 540, 960 + .86 * 2400, 2400, yeux=1); z = z.resize((540, 960)).crop((120, 260, 420, 560)).resize((2 * int(pr), 2 * int(pr)))
    m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse([0, 0, z.width, z.height], fill=150); img.paste(z, (540 - int(pr), 960 - int(pr)), m); d = ImageDraw.Draw(img); d.ellipse([380, 760, 470, 830], fill=(255, 255, 255))
    for j in range(14): x = 60 + j * 70; d.line([(x, 560 + abs(j - 7) * 6), (x - 20, 420 + abs(j - 7) * 10)], fill=(40, 26, 20), width=8)
    ty = 1300 + 400 * ease((u - .4) / .6); d.ellipse([760, ty, 830, ty + 100], fill=(190, 220, 240)); return img
def v_masque_parle(t, e, u):         # « Qui dort contre toi ? »
    img = assombrir(flou(cave(t, .1), 12), .3); lum_bougie(1.3, d=(.2, .8)); krampus(img, 600, 1060 + .86 * 3000, 3000, tete=-.28, face=-.3, yeux=1); return img
def v_verite(t, e, u):               # tu dis la vérité, une larme coule
    img = flou(cave(t, .05), 10); lum_bougie(); o = grand(img, toi, 540, 2950, 2500, blink=u > .3, talk=t if u < .6 else None, expr="peur", look=(0, .05)); hx, hy, hr = o["tete"]; d = ImageDraw.Draw(img)
    ty = hy + hr * (.1 + .7 * ease(u)); d.ellipse([hx + hr * .32, ty, hx + hr * .32 + 28, ty + 44], fill=(170, 210, 236)); d.ellipse([hx + hr * .32 + 6, ty + 6, hx + hr * .32 + 14, ty + 18], fill=(250, 255, 255)); return img
def v_main_recule(t, e, u):          # sa longue main se retire, la chaîne se balance
    img = flou(cave(t, .08), 9); lum_bougie(); k = ease(u); grand(img, soeur, 300, 2700, 1700, look=(.1, 0)); krampus(img, 1060, 2150, 1500, aL=(60 - 45 * k, 70 - 60 * k), yeux=.6); return img
def v_porte_ferme(t, e, u):          # la porte se referme en haut de l'escalier
    img = fond("escalier"); d = ImageDraw.Draw(img); k = ease(u / .55); d.rectangle([400, 270, 680, 696], fill=(30, 40, 62)); lueur(img, 540, 480, 200, (150, 180, 255), .3 * (1 - k))
    if k < .9: lumiere(); krampus(img, 520, 696, 380, dos=True, ombre=.6, alpha=1 - k)
    door = fond("escalier").crop((400, 270, 680, 696)); w = max(6, int(280 * k)); img.paste(door.resize((w, 426)), (400, 270)); poussiere(img, t, u, (.55,), (300, 0, 780, 120)); return img
def v_voix(t, e, u):                 # en haut de l'escalier, la petite silhouette de ta sœur t'appelle
    img = fond("escalier"); d = ImageDraw.Draw(img); d.rectangle([400, 270, 520, 696], fill=(220, 210, 180)); lueur(img, 460, 480, 220, (255, 220, 160), .5); lumiere(ks=.9, kr=.6, rim=(255, 230, 190))
    silhouette(img, lambda z: soeur(z, 460, 690, 360, aR=wave_ok(t, ease(u * 2)), blink=False), (14, 10, 10)); fog(img, 700, t, 30, .3, (200, 200, 220)); return img
def v_toi_tourne(t, e, u):           # tu tournes la tête vers l'escalier
    img = flou(fond("escalier"), 10); lum_bougie(); k = ease(u); grand(img, toi, 520, 3000, 2600, look=(.28 * k, -.16 * k), tilt=.08 * k, expr="inquiet" if k < .5 else "peur"); return img
def v_petite_main(t, e, u):          # une petite main pâle sort de la couverture et agrippe ta manche
    img = flou(cave(t, .06), 10); lum_bougie(); ims, d, P = calque(0, 0, W, H, 1, (60, 84, 110))
    d.polygon([P(-50, 700), P(1130, 1050), P(1130, 1480), P(-50, 1220)], fill=(60, 84, 110)); [d.line([P(-50, 760 + z), P(1130, 1110 + z)], fill=(44, 62, 84), width=8) for z in range(0, 420, 60)]
    k = ease(u / .7); m = P(560 + 40 * k, 1560 - 330 * k); e_ = P(600, 1700); limb(d, [e_, m], 90, PALE); hand(d, m, e_, 2700, PALE, 1.15 - .3 * k)
    d.polygon([P(-50, 1350), P(400, 1400), P(800, 1480), P(1130, 1500), P(1130, H + 50), P(-50, H + 50)], fill=(110, 44, 38)); [d.line([P(-50, 1400 + z), P(1130, 1550 + z)], fill=(150, 70, 56), width=6) for z in range(0, 500, 70)]; relief(img, ims, 0, 0, 1000, 1); return img
def v_fenetre(t, e, u):              # une ombre à cornes passe derrière le rideau d'une fenêtre allumée
    img = fond("ext").crop((110, 590, 410, 1123)).resize((W, H), Image.BICUBIC); x = 1500 - 2100 * u; ims = Image.new("RGB", (W, H)); m = Image.new("L", (W, H), 0)
    z = Image.new("RGB", (W, H), (0, 0, 0)); lumiere(cast=0); krampus(z, x, 2600, 2600, yeux=0); mm = z.convert("L").point(lambda v: 255 if v > 6 else 0); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).rectangle([70, 250, 1010, 1640], fill=150)
    img.paste((60, 30, 14), (0, 0), ImageChops.multiply(mm.filter(ImageFilter.GaussianBlur(14)), g)); neige(img, t, n=90, taille=2); return img
def v_escalier_vide(t, e, u):        # ta bougie balaie l'escalier vide
    img = fond("escalier"); lum_bougie(); a = s_(u * 4 - 1.2); img = cam(img, t, 1.25, (540 + 200 * a, 900)); lueur(img, 540 + 380 * a, 900, 320, (255, 170, 80), .45); bras_bougie(img, 520 + 260 * a, 1250 - 80 * ease(u), t, 240); return img
def v_A(t, e, u):                    # A : tu montes vers la voix
    img = fond("escalier"); d = ImageDraw.Draw(img); d.rectangle([400, 270, 520, 696], fill=(220, 210, 180)); lueur(img, 460, 480, 220, (255, 220, 160), .5); lum_bougie(); k = ease(u)
    toi(img, 540, 1900 - 500 * k, 1100 - 400 * k, back=True, walk=t * 7, aR=(70, 120)); return img
def v_B(t, e, u):                    # B : tu souffles la bougie… deux yeux restent allumés
    img = assombrir(flou(cave(t, .05), 12), .3 + .6 * ease((u - .35) / .3)); bougie(img, 540, 1650, 500, t, eteint=ease((u - .3) / .25))
    for ex in (380, 520): oeil_lueur(img, ex, 820, 30, ease((u - .6) / .3))
    return img
def v_colline(t, e, u):              # l'appel à commenter : le Krampus sous la lune, il agite sa cloche
    img = fond("village"); lum_lune(); img = img.crop((300, 0, 1080, 1387)).resize((W, H), Image.BICUBIC); krampus(img, 600, 1820, 1150, ombre=.55, aR=(70, 130 + 20 * s_(t * 4)), cloche=2, yeux=1); neige(img, t, n=200); return img

B = None
SHOTS = {        # phrase -> [(moment, plan)] : une nouvelle image toutes les 1,5 à 3 s
 0: [(0, B), (.52, v_masque_noir)],
 1: [(0, v_village), (.50, v_pieds)],
 2: [(0, v_montagne), (.50, B)],
 3: [(0, v_descente), (.45, B)],
 4: [(0, B), (.50, v_soeur_gp)],
 5: [(0, v_cloche), (.50, v_chaines)],
 6: [(0, B), ("dit", v_serrure)],
 7: [(0, v_toi_gp), (.50, v_doigts)],
 8: [(0, v_rue_loin), (.50, v_soupirail)],
 9: [(0, B), (.52, v_gravure)],
 10: [(0, v_masque_gp), (.50, v_corne)],
 11: [(0, v_hotte), (.50, v_epaule)],
 12: [(0, B), ("dit", v_dehors_porte)],
 13: [(0, v_bougie), (.50, v_dos_toi)],
 14: [(0, v_rue_proche), (.50, v_ext_ombre)],
 15: [(0, v_chuchote), (.50, v_haut)],
 16: [(0, v_sabots), (.50, B)],
 17: [(0, v_poignee), (.36, v_rue_vide), (.66, B)],
 18: [(0, v_jumpscare), (.50, v_reflet_oeil)],
 19: [(0, B), ("dit", v_masque_parle)],
 20: [(0, v_verite), (.50, v_main_recule)],
 21: [(0, B), (.50, v_porte_ferme)],
 22: [(0, v_voix), (.50, v_toi_tourne)],
 23: [(0, B), (.50, v_petite_main)],
 24: [(0, B), (.50, v_fenetre)],
 25: [(0, v_escalier_vide), (.17, v_A), (.38, v_B), (.66, v_masque_noir)],     # le choix A / B
 26: [(0, v_colline)],                                                          # appel à commenter
}
PLAN_CHOIX = 25
CHOIX_ANIME = True
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
PARLANTS = (6, 12, 19)     # plans où il parle
CAMERA = {   # (moment, zoom, x, y, genre)
 "v_masque_noir": [(0, 1.03, 540, 900, "c"), (.5, 1.25, 540, 860, "z")], "v_village": [(0, 1.03, 540, 1100, "c"), (.5, 1.5, 540, 1350, "z")], "v_pieds": [(0, 1.03, 540, 1200, "c"), (.5, 1.2, 540, 1400, "z")],
 "v_montagne": [(0, 1.03, 540, 960, "c")], "v_descente": [(0, 1.03, 540, 1000, "c")], "v_soeur_gp": [(0, 1.05, 540, 900, "c"), (.5, 1.2, 560, 860, "z")], "v_cloche": [(0, 1.05, 540, 960, "c"), (.5, 1.3, 540, 1000, "z")],
 "v_chaines": [(0, 1.03, 540, 1300, "c"), (.5, 1.2, 600, 1500, "z")], "v_serrure": [(0, 1.05, 540, 900, "choc"), (.5, 1.3, 540, 820, "z")], "v_toi_gp": [(0, 1.05, 540, 880, "c"), (.5, 1.2, 540, 860, "z")], "v_doigts": [(0, 1.05, 540, 1050, "c"), (.45, 1.35, 520, 900, "z")],
 "v_rue_loin": [(0, 1.03, 540, 900, "c"), (.45, 1.6, 540, 880, "z")], "v_soupirail": [(0, 1.04, 540, 960, "c"), (.5, 1.3, 540, 950, "z")], "v_gravure": [(0, 1.03, 540, 960, "c"), (.6, 1.25, 540, 900, "z")],
 "v_masque_gp": [(0, 1.05, 540, 900, "c"), (.55, 1.25, 540, 880, "z")], "v_corne": [(0, 1.05, 540, 960, "c"), (.5, 1.2, 520, 900, "z")], "v_hotte": [(0, 1.04, 540, 900, "c"), (.5, 1.3, 540, 800, "z")], "v_epaule": [(0, 1.03, 540, 1000, "c"), (.5, 1.4, 540, 1250, "z")],
 "v_dehors_porte": [(0, 1.03, 540, 1000, "c"), (.45, 1.6, 720, 600, "choc")], "v_bougie": [(0, 1.05, 540, 1300, "c"), (.5, 1.3, 600, 1150, "z")], "v_dos_toi": [(0, 1.03, 540, 900, "c"), (.5, 1.3, 540, 600, "z")],
 "v_rue_proche": [(0, 1.03, 540, 1000, "c"), (.5, 1.4, 560, 900, "z")], "v_ext_ombre": [(0, 1.03, 540, 1000, "c")], "v_chuchote": [(0, 1.05, 520, 900, "c"), (.5, 1.2, 460, 900, "z")], "v_haut": [(0, 1.05, 540, 1100, "c"), (.5, 1.3, 540, 1100, "z")],
 "v_sabots": [(0, 1.05, 540, 800, "c"), (.5, 1.3, 540, 900, "z")], "v_poignee": [(0, 1.03, 540, 960, "c")], "v_rue_vide": [(0, 1.03, 540, 900, "c"), (.5, 1.2, 700, 700, "z")], "v_jumpscare": [(0, 1.05, 540, 900, "choc")],
 "v_reflet_oeil": [(0, 1.05, 540, 960, "c"), (.5, 1.4, 540, 960, "z")], "v_masque_parle": [(0, 1.05, 540, 860, "c"), (.45, 1.3, 520, 860, "choc")], "v_verite": [(0, 1.05, 540, 880, "c"), (.5, 1.25, 560, 900, "z")],
 "v_main_recule": [(0, 1.03, 540, 960, "c"), (.5, 1.2, 700, 1100, "z")], "v_porte_ferme": [(0, 1.03, 540, 600, "c"), (.5, 1.5, 540, 500, "choc")], "v_voix": [(0, 1.03, 540, 700, "c"), (.5, 1.8, 470, 520, "z")],
 "v_toi_tourne": [(0, 1.05, 540, 880, "c"), (.5, 1.2, 600, 860, "z")], "v_petite_main": [(0, 1.05, 540, 1250, "c"), (.5, 1.35, 580, 1200, "z")], "v_fenetre": [(0, 1.03, 540, 960, "c")], "v_escalier_vide": [(0, 1.03, 540, 900, "c")],
 "v_A": [(0, 1.03, 540, 900, "c"), (.5, 1.3, 520, 700, "z")], "v_B": [(0, 1.05, 540, 1200, "c"), (.6, 1.2, 480, 900, "z")], "v_colline": [(0, 1.03, 540, 960, "c"), (.5, 1.3, 600, 1000, "z")],
 0: [(0, 1, 540, 960, "c"), (.22, 1.1, 540, 960, "choc"), (.42, 1.6, 600, 1550, "choc")],
 1: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 1300, "z")],
 2: [(0, 1, 540, 960, "c"), (.5, 1.03, 540, 1100, "c"), (.75, 1.5, 300, 720, "z")],
 3: [(0, 1, 540, 960, "c"), (.45, 1.05, 600, 1300, "c"), (.75, 1.5, 480, 1600, "z")],
 4: [(0, 1, 540, 1300, "c"), (.25, 1.4, 640, 1350, "z"), (.50, 1.2, 600, 1250, "c")],
 5: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 1300, "z")],
 6: [(0, 1.03, 540, 900, "c"), (.10, 1.4, 540, 520, "choc"), (.19, 1.5, 540, 500, "choc"), (.28, 1.15, 540, 900, "choc")],
 7: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 1000, "z")],
 8: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 960, "z")],
 9: [(0, 1.03, 540, 1000, "c"), (.22, 1.55, 540, 720, "z"), (.40, 1.2, 540, 1050, "c")],
 10: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 11: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 12: [(0, 1.03, 540, 1300, "c"), (.05, 1.1, 540, 1300, "choc"), (.25, 1.6, 540, 1620, "z")],
 13: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 14: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 15: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 16: [(0, 1, 540, 960, "c"), (.5, 1.03, 540, 700, "c"), (.72, 1.8, 600, 560, "z")],
 17: [(0, 1, 540, 960, "c"), (.66, 1.05, 520, 1350, "c"), (.84, 1.35, 520, 1150, "z")],
 18: [(0, 1, 540, 960, "choc"), (.5, 1.2, 540, 960, "z")],
 19: [(0, 1.03, 540, 1100, "c"), (.22, 1.4, 640, 1250, "z")],
 20: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 21: [(0, 1.03, 540, 1100, "c"), (.25, 1.35, 600, 1150, "z")],
 22: [(0, 1, 540, 960, "c"), (.5, 1.2, 540, 900, "z")],
 23: [(0, 1.03, 600, 1000, "c"), (.25, 1.5, 700, 950, "z")],
 24: [(0, 1.03, 540, 1200, "c"), (.25, 1.4, 560, 1450, "z")],
}
ICONES = {"A": (25, .27), "B": (25, .55)}     # cartes du choix : plan et moment
