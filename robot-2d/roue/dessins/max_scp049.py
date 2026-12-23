# SCP-049, format « qualité max ». plan(i, e, u, t) -> image RGB du plan i (e = secondes depuis le début du plan, u = 0..1, t = temps global)
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from max2d import *
import max2d as M
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from horreur_peau import horreur

FROID = (.72, .92, 1.0); CHAUD = (1.0, .82, .56); OS = (222, 212, 186); ROBE = (40, 36, 48); CUIR = (52, 46, 54); LAITON = (190, 146, 74)

# ---------------- décors (dessinés une fois) ----------------
def beton(c, x0, y0, x1, y1, base, seed, px=270, py=300):
    r = np.random.default_rng(seed); c.r((x0, y0, x1, y1), mix(base, (0, 0, 0), .55)); y = y0
    while y < y1:
        x = x0 - (px / 2 if int((y - y0) / py) % 2 else 0)
        while x < x1:
            a, b, A, B = max(x0, x + 3), y + 3, min(x1, x + px - 3), min(y1, y + py - 3)
            if A > a:
                k = jit(base, r, 7); c.r((a, b, A, B), k); c.l([(a, b + 1), (A, b + 1)], 1.6, mix(k, (255, 255, 255), .22)); c.l([(a, B - 1), (A, B - 1)], 2, mix(k, (0, 0, 0), .4))
                for _ in range(60): X, Y = r.uniform(a, A), r.uniform(b, B); q = r.uniform(.6, 2.6); c.e((X - q, Y - q * .7, X + q, Y + q * .7), mix(k, (0, 0, 0), r.uniform(.1, .4)) if r.random() < .7 else mix(k, (255, 255, 255), .16))
                for u, v in ((a + 18, b + 18), (A - 18, b + 18), (a + 18, B - 18), (A - 18, B - 18)):
                    if a < u < A: c.e((u - 6, v - 6, u + 6, v + 6), mix(k, (0, 0, 0), .5)); c.e((u - 4, v - 5, u + 4, v + 3), mix(k, (255, 255, 255), .2)); X = r.uniform(26, 90); c.p([(u - 3, v + 5), (u + 3, v + 5), (u + 1, v + X)], (104, 66, 40, 60))
            x += px
        y += py
    for _ in range(9): X, Y = r.uniform(x0, x1), r.uniform(y0, y1 - 200); c.soft(lambda d: d.ellipse([X, Y, X + r.uniform(60, 190), Y + r.uniform(90, 300)], fill=255), 22, (10, 14, 14), .28)
    for _ in range(6):
        p = [(r.uniform(x0, x1), r.uniform(y0, y1))]; a = r.uniform(0, 6.28)
        for _ in range(8): a += r.uniform(-.7, .7); p.append((p[-1][0] + math.cos(a) * 20, p[-1][1] + math.sin(a) * 20))
        c.l(p, 1.6, (14, 18, 18, 200)); c.l([(q + 1.5, w + 1.5) for q, w in p], .8, (190, 200, 196, 60))
def sol(c, y0, col, vx=540, seed=2):
    r = np.random.default_rng(seed); c.grad((0, y0, W, H), mix(col, (0, 0, 0), .3), col); ys = [y0]; s = 17
    while ys[-1] < H: ys.append(ys[-1] + s); s *= 1.42
    for j in range(len(ys) - 1):
        a, b = ys[j], ys[j + 1]; k0, k1 = 1 + (a - y0) / 210, 1 + (b - y0) / 210
        for i in range(-14, 14):
            q = jit(col, r, 7); c.p([(vx + i * 78 * k0, a), (vx + (i + 1) * 78 * k0, a), (vx + (i + 1) * 78 * k1, b), (vx + i * 78 * k1, b)], q); c.l([(vx + i * 78 * k0, a), (vx + i * 78 * k1, b)], 1.6, mix(q, (0, 0, 0), .5))
        c.l([(0, a), (W, a)], 1.4 + j * .3, mix(col, (0, 0, 0), .5)); c.l([(0, a + 2), (W, a + 2)], .8, mix(col, (255, 255, 255), .16))
def lampe(c, x, y=0, w=120): c.r((x - 3, y, x + 3, y + 26), (30, 34, 36)); c.p([(x - w * .5, y + 26), (x + w * .5, y + 26), (x + w * .7, y + 58), (x - w * .7, y + 58)], (74, 82, 84)); c.r((x - w * .6, y + 56, x + w * .6, y + 66), (246, 250, 236)); c.l([(x - w * .5, y + 28), (x + w * .5, y + 28)], 2, (150, 160, 160))
def d_cellule():
    c = Cv(); beton(c, 0, 0, W, 1380, (92, 108, 108), 3); sol(c, 1380, (74, 86, 88)); c.r((0, 1352, W, 1384), (50, 60, 62)); c.l([(0, 1353), (W, 1353)], 2, (150, 166, 164))
    for i, x in enumerate((0, 24)): c.r((x, 0, x + 17, 1352), (66, 74, 72)); c.l([(x + 5, 0), (x + 5, 1352)], 2.4, (142, 156, 152)); [c.r((x - 3, y, x + 20, y + 12), (44, 50, 50)) for y in range(140 + i * 70, 1352, 300)]
    c.rr((780, 230, 1010, 380), 8, (44, 52, 54)); [c.r((794, 246 + i * 20, 996, 256 + i * 20), (18, 22, 24)) for i in range(6)]; [c.e((q, w, q + 9, w + 9), (120, 130, 128)) for q in (786, 996) for w in (234, 366)]
    c.rr((110, 236, 300, 300), 5, (232, 226, 196)); c.d.text((410, 536), "CELLULE 049", font=police(44), fill=(120, 26, 24), anchor="mm"); c.r((110, 304, 300, 312), (206, 170, 40))
    c.soft(lambda d: d.rectangle([690, 1290, 1080, 1470], fill=255), 14, a=.6); c.r((700, 1200, 1080, 1236), (96, 106, 106)); c.p([(700, 1172), (1080, 1160), (1080, 1204), (700, 1206)], (122, 118, 104)); [c.l([(720 + i * 44, 1176 - i), (728 + i * 44, 1202)], 2, (86, 82, 74)) for i in range(9)]; c.r((712, 1236, 724, 1440), (64, 72, 72)); c.rr((960, 1136, 1080, 1180), 14, (166, 160, 142))
    c.e((420, 1640, 660, 1700), (34, 40, 42)); [c.l([(446 + i * 24, 1650 + abs(i - 4) * 2), (446 + i * 24, 1690 - abs(i - 4) * 2)], 5, (12, 14, 15)) for i in range(9)]; c.arc((420, 1640, 660, 1700), 180, 340, (140, 152, 150), 2); lampe(c, 540, 0, 170)
    c.light([(540, 260, 420, 700, FROID, .75), (540, 1600, 420, 280, FROID, .72)], (.20, .24, .27)); c.noise(4, 3); return c
def d_couloir():
    c = Cv(); vx, vy, a, b = 540, 700, 130, 190; c.r((0, 0, W, H), (20, 24, 26)); r = np.random.default_rng(4)
    def quad(p, q, col): c.p([p[0], p[1], q[1], q[0]], col)
    N = 9; ks = [((i / N) ** 2.0) for i in range(N + 1)]
    for i in range(N):
        k0, k1 = ks[i], ks[i + 1]; X0, X1 = a + (700 - a) * k0, a + (700 - a) * k1; T0, T1 = 170 + 700 * k0, 170 + 700 * k1; B0, B1 = b + 1200 * k0, b + 1200 * k1
        for s in (-1, 1):
            q = jit((82, 98, 100), r, 7); c.p([(vx + s * X0, vy - T0), (vx + s * X1, vy - T1), (vx + s * X1, vy + B1), (vx + s * X0, vy + B0)], q); c.l([(vx + s * X0, vy - T0), (vx + s * X0, vy + B0)], 1.5 + 5 * k0, mix(q, (0, 0, 0), .6)); c.l([(vx + s * (X0 + 2 + 5 * k0), vy - T0), (vx + s * (X0 + 2 + 5 * k0), vy + B0)], 1 + k0 * 2, mix(q, (255, 255, 255), .2))
            for v, col, w in ((.42, (150, 40, 34), .030), (-.62, (58, 68, 70), .05), (-.72, (96, 74, 48), .034)): A = lambda T, B, v: vy + (B * v if v > 0 else T * v); c.p([(vx + s * X0, A(T0, B0, v)), (vx + s * X1, A(T1, B1, v)), (vx + s * X1, A(T1, B1, v) + 1200 * w * k1 + 3), (vx + s * X0, A(T0, B0, v) + 1200 * w * k0 + 3)], col)
        q = jit((62, 74, 76), r, 5); c.p([(vx - X0, vy + B0), (vx + X0, vy + B0), (vx + X1, vy + B1), (vx - X1, vy + B1)], q); c.l([(vx - X0, vy + B0), (vx + X0, vy + B0)], 1 + 4 * k0, (26, 32, 34)); [c.l([(vx + u * X0, vy + B0), (vx + u * X1, vy + B1)], 1 + 2 * k1, (34, 42, 44)) for u in (-.66, -.33, 0, .33, .66)]
        c.p([(vx - X0, vy - T0), (vx + X0, vy - T0), (vx + X1, vy - T1), (vx - X1, vy - T1)], jit((40, 48, 50), r, 4))
        if i % 2 == 0: c.p([(vx - X0 * .3, vy - T0 - 1), (vx + X0 * .3, vy - T0 - 1), (vx + X1 * .3, vy - T1 + (T1 - T0) * .3), (vx - X1 * .3, vy - T1 + (T1 - T0) * .3)], (244, 250, 236)); c.soft(lambda d: d.polygon([(vx - X0 * .3, vy + B0), (vx + X0 * .3, vy + B0), (vx + X1 * .3, vy + B1), (vx - X1 * .3, vy + B1)], fill=255), 10 + 14 * k1, (214, 236, 232), .30)
    c.r((vx - a, vy - 170, vx + a, vy + b), (48, 56, 58)); c.rr((vx - 74, vy - 110, vx + 74, vy + b), 6, (104, 112, 114)); c.l([(vx, vy - 110), (vx, vy + b)], 3, (24, 28, 30)); c.r((vx - 74, vy + 100, vx + 74, vy + 130), (206, 170, 40)); [c.p([(vx - 74 + i * 26, vy + 130), (vx - 62 + i * 26, vy + 130), (vx - 50 + i * 26, vy + 100), (vx - 62 + i * 26, vy + 100)], (24, 24, 24)) for i in range(5)]; c.e((vx - 9, vy - 144, vx + 9, vy - 126), (255, 60, 46)); c.soft(lambda d: d.ellipse([vx - 60, vy - 195, vx + 60, vy - 75], fill=255), 20, (255, 40, 30), .5)
    c.light([(540, 640, 420, 760, FROID, .85), (540, 1700, 500, 420, FROID, .5)], (.26, .30, .33)); c.noise(4, 4); return c
def d_porte():
    c = Cv(); beton(c, 0, 0, W, H, (64, 74, 76), 8, 360, 400); c.soft(lambda d: d.rounded_rectangle([130, 260, 950, 1690], 40, fill=255), 30, a=.8); c.rr((140, 260, 940, 1680), 34, (92, 100, 104)); c.rr((166, 286, 914, 1654), 24, (134, 144, 146)); r = np.random.default_rng(5)
    for _ in range(900): x, y = r.uniform(170, 880), r.uniform(290, 1650); c.l([(x, y), (min(910, x + r.uniform(20, 150)), y + r.uniform(-1, 1))], .6, (255, 255, 255, int(r.uniform(10, 34))) if r.random() < .5 else (0, 0, 0, int(r.uniform(14, 44))))
    for y in (320, 620, 1330, 1620): [(c.e((x - 13, y - 13, x + 13, y + 13), (70, 78, 80)), c.e((x - 10, y - 12, x + 10, y + 8), (166, 176, 176)), c.l([(x - 6, y - 6), (x + 6, y + 2)], 2.4, (60, 66, 68))) for x in (196, 884)]
    c.d.text((1080, 960), "049", font=police(430), fill=(128, 28, 26), anchor="mm")
    for _ in range(220): x, y = r.uniform(280, 800), r.uniform(390, 580); q = r.uniform(2, 11); c.e((x - q, y - q * .4, x + q, y + q * .4), (134, 144, 146))
    c.e((390, 690, 690, 990), (58, 64, 66)); c.e((400, 696, 680, 976), (108, 116, 118)); c.e((440, 736, 640, 936), (72, 80, 82)); [c.l([(540, 836), (540 + math.cos(k) * 132, 836 + math.sin(k) * 132)], 26, (160, 168, 168)) for k in (.5, .5 + 2.094, .5 + 4.189)]; [c.l([(540, 832), (540 + math.cos(k) * 128, 830 + math.sin(k) * 128)], 6, (222, 228, 226)) for k in (.5, .5 + 2.094, .5 + 4.189)]; c.e((500, 796, 580, 876), (176, 184, 184)); c.e((514, 806, 556, 848), (236, 240, 238))
    c.r((166, 1380, 914, 1500), (214, 176, 42)); [c.p([(166 + i * 94, 1500), (212 + i * 94, 1500), (268 + i * 94, 1380), (222 + i * 94, 1380)], (26, 26, 26)) for i in range(7)]; c.r((914, 1380, 940, 1500), (92, 100, 104))
    for _ in range(60): x, y = r.uniform(170, 900), r.uniform(1376, 1500); q = r.uniform(2, 10); c.e((x - q, y - q * .5, x + q, y + q * .5), jit((126, 134, 134), r, 10))
    c.rr((230, 1040, 850, 1290), 8, (230, 224, 200)); c.p([(330, 1090), (400, 1220), (260, 1220)], (24, 24, 24)); c.p([(330, 1112), (382, 1210), (278, 1210)], (232, 190, 44)); c.d.text((660, 2356), "!", font=police(120), fill=(24, 24, 24), anchor="mm"); [c.d.text((860, 2200 + i * 88), s, font=police(62), fill=(40, 34, 32), anchor="lm") for i, s in enumerate(("AUCUN", "CONTACT", "PHYSIQUE"))]
    c.light([(540, 200, 620, 620, (1, .38, .30), .7), (540, 900, 620, 820, FROID, .72)], (.26, .28, .31)); c.noise(4, 6); return c
def d_table(kind):
    c = Cv(); beton(c, 0, 0, W, 900, (60, 66, 68), 12); wood(c, 0, 880, W, 960, (84, 58, 42), seed=1); [wood(c, 0, 960 + i * 160, W, 1118 + i * 160, jit((112, 78, 52), np.random.default_rng(i), 8), seed=30 + i) for i in range(6)]
    if kind == "etude":                                                                       # bureau du médecin : planches d'anatomie, fioles, chandelle
        for x, y in ((90, 180), (760, 150)):
            c.soft(lambda d: d.rectangle([x + 8, y + 10, x + 250, y + 360], fill=255), 9, a=.6); c.r((x, y, x + 240, y + 350), (206, 192, 156)); c.e((x + 90, y + 40, x + 150, y + 112), None, (96, 60, 44), 3); c.l([(x + 120, y + 112), (x + 120, y + 230)], 3, (96, 60, 44)); [c.arc((x + 70, y + 126 + i * 17, x + 170, y + 160 + i * 17), 190, 350, (96, 60, 44), 2.4) for i in range(5)]; [c.l([(x + 120, y + 140), (x + 120 + s * 66, y + 226)], 3, (96, 60, 44)) for s in (-1, 1)]; [c.l([(x + 120, y + 230), (x + 120 + s * 34, y + 318)], 3, (96, 60, 44)) for s in (-1, 1)]; c.e((x + 116, y - 6, x + 128, y + 6), (150, 40, 34))
        for x, q in ((60, (90, 130, 60)), (124, (150, 60, 50)), (190, (70, 110, 130)), (900, (120, 140, 60)), (972, (110, 60, 110))): c.rr((x, 770, x + 50, 884), 10, mix(q, (210, 226, 220), .35)); c.rr((x + 4, 812, x + 46, 880), 8, q); c.r((x + 14, 742, x + 36, 772), (176, 190, 186)); c.r((x + 13, 730, x + 37, 748), (110, 78, 50)); c.l([(x + 9, 786), (x + 9, 868)], 3, (255, 255, 255, 130))
    c.light([(540, 1150, 620, 560, CHAUD if kind == "etude" else FROID, 1.0)], (.22, .22, .25)); c.noise(4, 5); return c
def d_obs():     # salle d'observation : grande vitre, pupitre de contrôle
    c = Cv(); beton(c, 0, 0, W, H, (58, 68, 72), 21); g = d_cellule().out(); c.r((60, 300, 1020, 1180), (24, 28, 30)); pane(c, (90, 330, 990, 1150), g, (270 / 2, 300, 1215 / 2, 780)); c.r((60, 300, 1020, 330), (104, 114, 116)); c.r((60, 1150, 1020, 1190), (104, 114, 116)); [c.e((x - 7, y - 7, x + 7, y + 7), (170, 180, 180)) for x in range(90, 1010, 130) for y in (315, 1170)]
    c.p([(0, 1400), (W, 1400), (W, H), (0, H)], (52, 60, 64)); c.p([(0, 1400), (W, 1400), (W, 1424), (0, 1424)], (130, 142, 144)); r = np.random.default_rng(3)
    for j in range(5):
        for i in range(16): x, y = 40 + i * 64, 1470 + j * 82; k = [(200, 50, 40), (220, 180, 60), (80, 170, 100), (90, 104, 108), (90, 104, 108)][int(r.integers(5))]; c.rr((x, y, x + 40, y + 34), 6, (28, 32, 34)); c.rr((x + 3, y, x + 37, y + 28), 5, k); c.l([(x + 8, y + 5), (x + 32, y + 5)], 2, (255, 255, 255, 110))
    c.light([(540, 740, 620, 520, FROID, .9), (540, 1500, 700, 260, (.6, .9, 1), .35)], (.30, .34, .38)); c.im.paste(c.im.crop((180, 660, 1980, 2300)), (180, 660)); c.noise(3, 8); return c
def d_radio():
    c = Cv(); beton(c, 0, 0, W, H, (44, 52, 56), 31); c.soft(lambda d: d.rectangle([150, 240, 930, 1500], fill=255), 60, (150, 210, 235), .55); c.rr((170, 260, 910, 1480), 14, (206, 232, 242)); c.grad((214, 304, 866, 1436), (22, 48, 66), (10, 26, 40)); r = np.random.default_rng(1)
    for x in (260, 780): c.rr((x, 240, x + 60, 286), 5, (80, 90, 94));
    for _ in range(500): x, y = r.uniform(216, 864), r.uniform(306, 1434); c.e((x - 1, y - 1, x + 1, y + 1), (170, 214, 230, int(r.uniform(10, 60))))
    c.d.text((470, 2760), "SCP-049", font=police(64), fill=(206, 232, 242), anchor="lm"); c.noise(3, 2); return c
def d_infirmerie():
    c = Cv(); beton(c, 0, 0, W, 1420, (74, 84, 80), 41); sol(c, 1420, (62, 72, 70)); cx = 540
    c.r((40, 300, 1040, 316), (150, 160, 158)); r = np.random.default_rng(2); c.p([(60, 316), (1020, 316), (1020, 1480), (60, 1480)], (196, 190, 160))
    for i in range(26): x = 60 + i * 37.5; w = r.uniform(8, 20); c.p([(x, 316), (x + 6, 316), (x + w, 1480), (x - 4, 1480)], (96, 88, 66, 120) if i % 2 else (255, 250, 220, 90)); c.e((x + 8, 304, x + 24, 328), None, (110, 118, 118), 3)
    for _ in range(30): x, y = r.uniform(70, 1010), r.uniform(1000, 1470); q = r.uniform(4, 26); c.e((x - q, y - q * .7, x + q, y + q * .7), (110, 96, 60, 50))
    c.light([(cx, 900, 420, 560, CHAUD, 1.25)], (.24, .24, .24)); c.noise(4, 5); return c
DEC = {"cellule": d_cellule, "couloir": d_couloir, "porte": d_porte, "etude": lambda: d_table("etude"), "table": lambda: d_table("sac"), "obs": d_obs, "radio": d_radio, "infirmerie": d_infirmerie, "entree": lambda: hall_base(True)}
def fond(n): return decor("scp049_" + n, DEC[n])

# ---------------- SCP-049 ----------------
def medecin(img, x, y, h, face=-1, aL=(10, 4), aR=(10, 4), alpha=1.0, ombre=0.0, yeux=0.0, sac=False, xray=False, pas=None, tete=0.0):
    """robe, cape, capuche, masque à bec. face = -1 regarde à gauche, 1 à droite. ombre = 0..1 noyé dans le noir. yeux = lueur des verres"""
    f = 2 if h < 1300 else 1.4; x0, y0, x1, y1 = x - h * .62, y - h * 1.12, x + h * .62, y + h * .04; x0, x1, y0, y1 = max(x0, -80), min(x1, W + 80), max(y0, -80), min(y1, H + 80); ims, d, P = calque(x0, y0, x1, y1, f, ROBE); q = h * f; X, Y = P(x, y); NW = M.NOW; sp = math.sin(pas) if pas is not None else 0; X += sp * q * .014; Y -= abs(sp) * q * .010; sw = math.sin(NW * 1.4) * .016 + sp * .024; aL = (aL[0] + 4 * math.sin(NW * 1.5) + 9 * M.PARLE * math.sin(NW * 5), aL[1] + 6 * math.sin(NW * 1.9)); aR = (aR[0] + 4 * math.sin(NW * 1.7 + 1) + 9 * M.PARLE * math.sin(NW * 4.4 + 1), aR[1] + 6 * math.sin(NW * 2.1 + 1)); rot = tete + .06 * math.sin(NW * 1.15) + .09 * M.PARLE * math.sin(NW * 7); rc, rs = math.cos(rot), math.sin(rot); w1 = max(1, int(q * .003)); rg = np.random.default_rng(3)
    A = lambda u, v: (X + u * q, Y - v * q); n = 22; rb, dk, lt = ROBE, shade_of(ROBE, .5), light_of(ROBE, .13); bas = [A(-.215 + .43 * i / n + sw + .007 * math.sin(NW * 2.6 + i * .8), .0 + .012 * ((i * 7) % 3) + .006 * math.sin(NW * 3 + i * 1.1)) for i in range(n + 1)]
    d.polygon([A(-.10, .80), A(-.155, .72), A(-.135, .46)] + bas + [A(.135, .46), A(.155, .72), A(.10, .80)], fill=rb)
    for i in range(17):                                                                        # plis de la robe
        u = -.93 + 1.86 * i / 16; a, b = u * .128, u * .205 + sw; w = .011 + .010 * ((i * 5) % 4) / 3; d.polygon([A(a - .002, .47), A(a + .003, .47), A(b + w, .01), A(b - w, .01)], fill=dk if i % 2 else lt)
    d.line([A(.0, .74), A(sw, .02)], fill=dk, width=w1 * 2); [d.ellipse([*(lambda p: (p[0] - q * .007, p[1] - q * .007, p[0] + q * .007, p[1] + q * .007))(A(.012, v))], fill=(118, 104, 84)) for v in np.arange(.08, .72, .055) if abs(v - .47) > .03]
    for _ in range(70): u, v = rg.uniform(-.17, .17), rg.uniform(.02, .7); p = A(u, v); d.line([p, (p[0] + rg.uniform(-3, 3), p[1] + q * .014)], fill=lt if rg.random() < .4 else dk, width=w1)
    d.polygon([A(-.142, .485), A(.142, .485), A(.139, .445), A(-.139, .445)], fill=(74, 48, 34)); d.line([A(-.14, .480), A(.14, .480)], fill=(140, 96, 64), width=w1); d.rounded_rectangle([*A(-.032, .496), *A(.032, .434)], radius=int(q * .006), outline=LAITON, width=max(2, int(q * .008)))
    for u, c in ((-.095, (96, 128, 70)), (-.07, (140, 60, 50)), (.082, (80, 116, 130))): d.rounded_rectangle([*A(u - .009, .455), *A(u + .009, .395)], radius=int(q * .005), fill=mixc(c, (220, 230, 220), .3)); d.rectangle([*A(u - .006, .462), *A(u + .006, .452)], fill=(120, 84, 54)); d.line([A(u - .005, .444), A(u - .005, .404)], fill=(240, 246, 240), width=w1)
    m = {}
    for s, ar in ((-1, aL), (1, aR)):
        S0 = A(s * .128, .715); e, w_ = arm_pts(*S0, q * .185, q * .175, ar[0], ar[1], s); th = math.atan2(w_[1] - e[1], w_[0] - e[0]); nx, ny = -math.sin(th), math.cos(th); hand(d, (w_[0] + math.cos(th) * q * .012, w_[1] + math.sin(th) * q * .012), e, q * .98, CUIR, 1.35)
        limb(d, [S0, e], q * .078, rb); d.ellipse([e[0] - q * .043, e[1] - q * .043, e[0] + q * .043, e[1] + q * .043], fill=rb); d.polygon([(e[0] + nx * q * .040, e[1] + ny * q * .040), (e[0] - nx * q * .040, e[1] - ny * q * .040), (w_[0] - nx * q * .058, w_[1] - ny * q * .058), (w_[0] + nx * q * .058, w_[1] + ny * q * .058)], fill=rb)
        for k in (-.6, -.1, .45): d.line([(e[0] + nx * q * .03 * k, e[1] + ny * q * .03 * k), (w_[0] + nx * q * .055 * k, w_[1] + ny * q * .055 * k)], fill=dk if k < .3 else lt, width=w1 * 2)
        d.line([(w_[0] - nx * q * .058, w_[1] - ny * q * .058), (w_[0] + nx * q * .058, w_[1] + ny * q * .058)], fill=(74, 48, 34), width=max(2, int(q * .009))); m[s] = (w_[0] / f + x0, w_[1] / f + y0)
    cape = [A(-.09, .82), A(-.175, .735), A(-.19, .60)] + [A(-.19 + .38 * i / 12, .60 - .028 * math.sin(i / 12 * math.pi) - (.016 if i % 2 else 0)) for i in range(1, 12)] + [A(.19, .60), A(.175, .735), A(.09, .82)]; d.polygon(cape, fill=light_of(rb, .05)); [d.polygon([A(u * .5 - .002, .80), A(u * .5 + .002, .80), A(u + .010, .59), A(u - .010, .59)], fill=dk if i % 2 else lt) for i, u in enumerate(np.linspace(-.16, .16, 9))]; d.line(cape[2:14], fill=(92, 80, 96), width=w1, joint="curve")
    hx, hy = X + q * .007 * math.sin(NW * 1.15 + .6) + face * q * (.006 + .010 * M.PARLE), Y - q * (.885 - .012 * M.PARLE); E = lambda a, b, r1, r2, c, **k: d.ellipse([hx + a * q - r1 * q, hy + b * q - r2 * q, hx + a * q + r1 * q, hy + b * q + r2 * q], fill=c, **k)       # capuche
    d.polygon([(hx - q * .100, hy - q * .01), (hx - q * .055, hy - q * .108), (hx + face * -q * .012, hy - q * .142), (hx + q * .055, hy - q * .108), (hx + q * .100, hy - q * .01), (hx + q * .108, hy + q * .115), (hx - q * .108, hy + q * .115)], fill=rb); E(0, -.015, .098, .112, rb)
    [d.arc([hx - q * (.094 - i * .010), hy - q * (.118 - i * .012), hx + q * (.094 - i * .010), hy + q * (.13 - i * .01)], 196, 344, fill=lt if i % 2 else dk, width=w1 * 2) for i in range(3)]; E(face * .008, .012, .070, .088, (12, 11, 15)); mx = face * .012; E(mx, .012, .058, .072, OS)
    d.arc([hx + (mx - .05) * q, hy - q * .05, hx + (mx + .05) * q, hy + q * .076], 20, 160, fill=shade_of(OS, .35), width=w1 * 2)
    B = lambda u, v: (hx + face * (u * rc - v * rs) * q, hy + (u * rs + v * rc) * q); top = [B(-.012, .014), B(.05, .012), B(.12, .034), B(.185, .076), B(.232, .132)]; bot = [B(.232, .132), B(.17, .110), B(.10, .090), B(.03, .082), B(-.014, .070)]; d.polygon(top + bot, fill=OS); d.polygon([B(-.014, .050), B(.06, .056), B(.13, .076), B(.232, .132), B(.17, .110), B(.10, .090), B(.03, .082), B(-.014, .070)], fill=shade_of(OS, .28)); d.line(top, fill=light_of(OS, .6), width=w1 * 2, joint="curve")
    for u, v in ((.035, .040), (.080, .052), (.125, .070), (.168, .093)): d.line([B(u, v - .017), B(u + .004, v + .017)], fill=(84, 66, 50), width=max(1, int(q * .0035))); [d.line([B(u - .009, v + w), B(u + .013, v + w + .002)], fill=(84, 66, 50), width=max(1, int(q * .003))) for w in (-.010, 0, .010)]
    d.ellipse([*(lambda p: (p[0] - q * .005, p[1] - q * .003, p[0] + q * .005, p[1] + q * .003))(B(.10, .046))], fill=(60, 46, 38)); [d.line([B(a, b), B(a + .010, b + .013), B(a + .006, b + .026)], fill=shade_of(OS, .5), width=w1, joint="curve") for a, b in ((-.045, -.045), (.02, -.05), (-.05, .03))]
    yeux = max(yeux, .45 + .55 * M.PARLE) if M.PARLE > .02 else yeux
    vit = mixc((22, 34, 36), (196, 240, 214), yeux)
    for u in (-.026, .034):
        gx, gy = B(u, -.010); R_ = q * .0265
        for k, c in ((1.0, shade_of(LAITON, .55)), (.90, LAITON), (.70, shade_of(LAITON, .4)), (.60, vit)): d.ellipse([gx - R_ * k, gy - R_ * k, gx + R_ * k, gy + R_ * k], fill=c)
        d.arc([gx - R_ * .82, gy - R_ * .82, gx + R_ * .82, gy + R_ * .82], 190, 280, fill=(250, 224, 160), width=w1); d.ellipse([gx - R_ * .36, gy - R_ * .42, gx - R_ * .06, gy - R_ * .12], fill=(214, 236, 232)); [d.ellipse([gx + math.cos(k) * R_ * .8 - q * .002, gy + math.sin(k) * R_ * .8 - q * .002, gx + math.cos(k) * R_ * .8 + q * .002, gy + math.sin(k) * R_ * .8 + q * .002], fill=(70, 50, 28)) for k in np.arange(0, 6.2, 1.05)]
    d.line([B(-.052, -.012), B(-.074, -.018)], fill=(74, 48, 34), width=max(2, int(q * .008)))
    if ombre:
        a = ims.getchannel("A"); ims = Image.blend(ims, Image.new("RGBA", ims.size, (8, 10, 13, 255)), ombre); ims.putalpha(a)
    if sac: sacoche_petite(ims, (m[face][0] - x0) * f, (m[face][1] - y0) * f + q * .03, q * .17)
    ims = horreur(ims, 49, .25, .7); relief(img, ims, x0, y0, h, f, alpha)
    if yeux:
        for u in (-.026, .034): lueur(img, x + face * (.006 + u) * h, y - h * .895, max(8, h * .05), (150, 220, 190), .75 * yeux)
    return {"g": m[-1], "d": m[1], "tete": (x, y - h * .885), "verre": h * .0265}
def sacoche_petite(ims, x, y, s):
    d = ImageDraw.Draw(ims); d.arc([x - s * .3, y - s * .28, x + s * .3, y + s * .4], 180, 360, fill=(52, 32, 24), width=max(2, int(s * .07))); d.polygon([(x - s * .5, y + s * .12), (x + s * .5, y + s * .12), (x + s * .56, y + s * .72), (x - s * .56, y + s * .72)], fill=(78, 48, 34)); d.polygon([(x - s * .5, y + s * .12), (x + s * .5, y + s * .12), (x + s * .52, y + s * .30), (x - s * .52, y + s * .30)], fill=(98, 62, 42)); d.rectangle([x - s * .07, y + s * .24, x + s * .07, y + s * .37], fill=LAITON); d.line([(x - s * .47, y + s * .15), (x + s * .47, y + s * .15)], fill=(150, 104, 72), width=max(1, int(s * .02)))
def poser_sac(img, x, y, s): ims, d, P = calque(x - s, y - s, x + s, y + s); p = P(x, y); sacoche_petite(ims, p[0], p[1] - s * 1.4, s * 2); ombre_sol(img, x, y + 6, s * .8, s * .12, .7); relief(img, ims, x - s, y - s, s * 2)
def proie(img, x, y, h, **k): k.setdefault("barbe", True); k.setdefault("tenue", "combi"); return perso(img, x, y, h, **k)
def gant(img, x, y, s, ang, t, tremble=1.0):   # très gros plan : la main gantée. (x, y) = paume, ang = direction des doigts (radians)
    r = s * 3.2; ims, d, P = calque(x - r, y - r, x + r, y + r, 1.5, CUIR); q = s * 1.5; X, Y = P(x, y); dk, lt = shade_of(CUIR, .5), light_of(CUIR, .2); c, n = math.cos, math.sin; bx, by = X - c(ang) * q * 5, Y - n(ang) * q * 5; px, py = -n(ang), c(ang)
    d.polygon([(X - c(ang) * q * .9 + px * q * .62, Y - n(ang) * q * .9 + py * q * .62), (X - c(ang) * q * .9 - px * q * .62, Y - n(ang) * q * .9 - py * q * .62), (bx - px * q * 1.5, by - py * q * 1.5), (bx + px * q * 1.5, by + py * q * 1.5)], fill=ROBE); [d.line([(X - c(ang) * q * .9 + px * q * k * .5, Y - n(ang) * q * .9 + py * q * k * .5), (bx + px * q * k * 1.3, by + py * q * k * 1.3)], fill=shade_of(ROBE, .5) if i % 2 else light_of(ROBE, .14), width=int(q * .07)) for i, k in enumerate((-.8, -.4, .1, .5, .85))]
    limb(d, [(X, Y), (X - c(ang) * q * 1.1, Y - n(ang) * q * 1.1)], q * .92, CUIR); d.line([(X - c(ang) * q * .95 + px * q * .62, Y - n(ang) * q * .95 + py * q * .62), (X - c(ang) * q * .95 - px * q * .62, Y - n(ang) * q * .95 - py * q * .62)], fill=(84, 54, 38), width=int(q * .26)); d.ellipse([X - q * .62, Y - q * .62, X + q * .62, Y + q * .62], fill=CUIR)
    for i, (a0, l1) in enumerate(((-1.02, .92), (-.42, 1.32), (-.12, 1.48), (.17, 1.38), (.46, 1.10))):
        a = ang + a0 + .05 * tremble * n(t * 3 + i * 1.7); b = a + (.10 if i else .42) + .10 * tremble * n(t * 2.2 + i); p = (X + c(a) * q * .46, Y + n(a) * q * .46); k = (p[0] + c(a) * q * l1 * .52, p[1] + n(a) * q * l1 * .52); z = (k[0] + c(b) * q * l1 * .52, k[1] + n(b) * q * l1 * .52); limb(d, [p, k, z], q * .30, dk); limb(d, [p, k, z], q * .25, CUIR); d.line([(p[0] - px * q * .05, p[1] - py * q * .05), (k[0] - px * q * .05, k[1] - py * q * .05), (z[0] - px * q * .04, z[1] - py * q * .04)], fill=lt, width=max(2, int(q * .035)), joint="curve")
        for m_ in (k, lerp(p, k, .5)): [d.line([(m_[0] + px * q * .12 + c(a) * w, m_[1] + py * q * .12 + n(a) * w), (m_[0] - px * q * .12 + c(a) * w, m_[1] - py * q * .12 + n(a) * w)], fill=dk, width=max(1, int(q * .02))) for w in (-q * .04, 0, q * .04)]
    for k in (-.3, 0, .3): d.arc([X - q * .5 + k * q, Y - q * .5, X + q * .5 + k * q, Y + q * .5], 200, 320, fill=dk, width=max(1, int(q * .02)))
    relief(img, ims, x - r, y - r, s * 5, 1.5)
def lum(k=1.0, d=(0, -1), rim=(196, 226, 222), cast=.30): lumiere(d=d, rim=rim, sh=(8, 14, 24), ks=.74, kr=.42 * k, cast=cast, co=(10, 18))
def ambiance(img, t, bas=1150, a=.26): fog(img, bas, t, 26, a, (150, 176, 180)); fog(img, bas + 260, t, -18, a * .8, (150, 176, 180), seed=1); motes(img, t, (180, 80, 900, 1700), (226, 240, 236), 80)
def cellule(t, a=.16, vac=True): img = fond("cellule"); fl = (.35 if math.sin(t * 31) > .9 and math.sin(t * 2.3) > .55 else 1) if vac else 1; faisceau(img, (440, 640, 60), (150, 930, 1640), a=a * fl, flou=30); lueur(img, 540, 62, 190, (214, 236, 226), .55 * fl); return img

# ---------------- plans ----------------
def approche(t, e, u, x, y, h, dist, **k):
    img = cellule(t); lum(); ombre_sol(img, x, y - 6, h * .26, h * .035); medecin(img, x - 26 * math.sin(e * 1.6), y, h, -1, yeux=.35, pas=t * 5, **k); ombre_sol(img, 270, 1702, 170, 24); proie(img, 270 + 3 * math.sin(t * 38), 1700, 640, walk=t * 8 if dist < 3 else None, expr="inquiet" if dist > 2 else "peur", look=(.16, -.10)); poser_sac(img, 480, 1716, 70); ambiance(img, t); return cam(img, t, 1.02 + .08 * u, (560, 980))
def gros_plan(t, e, u, dy, s, expr="peur", z=0):
    img = cellule(t).filter(ImageFilter.GaussianBlur(9)); lum(); medecin(img, 790, 1900, 1560, -1, yeux=.30, aR=(20, 10)); img = img.filter(ImageFilter.GaussianBlur(5)); proie(img, 400 - 70 * ease(u * 1.4), 2560, 2000, expr=expr, look=(.13, .02), tilt=-.10 * ease(u * 1.4)); gant(img, 835 - 40 * u, dy, s, math.pi * 1.12, t); motes(img, t, (0, 0, W, H), (226, 240, 236), 90); return cam(img, t, 1.0 + .07 * u, (450, 1000), shake=1.5 + z)
def base(i, e, u, t):
    M.horloge(t); s = math.sin
    if i == 0:
        img = fond("couloir"); lum(); k = ease(u); ombre_sol(img, 800, 1410 + 70 * k, 120, 18); perso(img, 800, 1410 + 110 * k, 700 + 100 * k, 'garde', expr="neutre", look=(-.10, 0), walk=t * 7 + 1); y = 1640 + 130 * k; h = 960 + 130 * k; ombre_sol(img, 440, 1640 + 90 * k, 190, 26); o = proie(img, 440, y, h, expr="neutre", look=(.05 * s(t), 0), walk=t * 7); poser_sac(img, o[-1][0] - 10 + 12 * s(t * 7 - .8), o[-1][1] + 190, 112); ambiance(img, t, 1250, .2); return cam(img, t, 1.0 + .05 * u, (500, 900))
    if i == 1:
        img = cellule(t); lum(); ombre_sol(img, 540, 1690, 180, 24); kk = ease((u - .30) / .25); proie(img, 540, 1690 + 90 * kk, 860 + 150 * kk, expr="peur" if u > .45 else "neutre", back=False, look=(.18 * s(t * 1.6) * (1 - kk), 0), walk=t * 9 if .28 < u < .6 else None, aL=(14 + 60 * kk, 6 + (150 + 16 * s(t * 14)) * kk), aR=(14 + 60 * kk, 6 + (150 - 16 * s(t * 14)) * kk)); ambiance(img, t); k = ease((u - .15) / .57); g = 540 * (1 - k); ims = Image.new("RGB", (W, H)); p = fond("porte")
        for sd in (-1, 1): x = 540 + sd * g; w = 540; q = p.crop((0, 0, 540, H) if sd < 0 else (540, 0, 1080, H)); x0 = int(x - w) if sd < 0 else int(x); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([x - 6 if sd > 0 else 0, 0, W if sd > 0 else x + 6, H], fill=200); img.paste((2, 3, 4), (0, 0), m.filter(ImageFilter.GaussianBlur(22))) if g > 30 else None; img.paste(q, (x0, 0))
        lueur(img, 540, 150, 260, (255, 50, 36), .55 + .35 * s(t * 7)); return cam(img, t, 1.0 + .04 * u, shake=10 if .68 < u < .78 else 0)
    if i == 2:
        img = fond("porte"); a = .5 + .5 * s(t * 5); rw = img.crop((396, 692, 684, 980)).rotate(-150 * ease((u - .56) / .36), Image.BICUBIC); mw = Image.new("L", rw.size, 0); ImageDraw.Draw(mw).ellipse([10, 10, 278, 278], fill=255); img.paste(rw, (396, 692), mw); lueur(img, 540, 150, 420, (255, 46, 34), .35 + .5 * a); d = ImageDraw.Draw(img); d.rounded_rectangle([470, 118, 610, 190], 20, fill=mixc((150, 26, 22), (255, 120, 96), a), outline=(30, 32, 34), width=8); fog(img, 1450, t, 40, .35); motes(img, t, (0, 0, W, H), (230, 200, 190), 70); return cam(img, t, 1.0 + .16 * ease(u), (540, 640))
    if i == 3:
        img = fond("table"); lum(d=(-.2, -1)); s2 = 390; x, y = 540, 1500; ims, d, P = calque(40, 500, 1040, 1700); q = lambda a, b: P(x + a, y + b);
        d.polygon([q(-330, -560), q(330, -560), q(300, -420), q(-300, -420)], fill=(30, 20, 18)); d.arc([*q(-190, -800), *q(190, -330)], 180, 360, fill=(58, 36, 26), width=50); d.arc([*q(-184, -794), *q(184, -336)], 190, 300, fill=(140, 94, 62), width=8)
        for k, (a, b, an) in enumerate(((-230, 270, -.12), (-150, 320, .04), (-60, 250, -.03), (60, 330, .06), (150, 260, -.05), (235, 300, .13))):
            an += .05 * s(t * 3 + k * 1.3); kp = cl((e - .10 * k) / .32); px, py = a, -430 + b * max(-.12, (1 - kp) ** 3 - .22 * s(kp * math.pi)); ex, ey = a + math.sin(an) * b, py - b * math.cos(an); st = (176, 188, 192)
            if k in (0, 3): d.line([q(px, py), q((px + ex) / 2, (py + ey) / 2)], fill=(120, 130, 134), width=30); d.polygon([q((px + ex) / 2 - 13, (py + ey) / 2), q((px + ex) / 2 + 13, (py + ey) / 2), q(ex + 10, ey + 40), q(ex, ey)], fill=(218, 228, 230)); d.line([q((px + ex) / 2 - 8, (py + ey) / 2), q(ex - 1, ey + 20)], fill=(255, 255, 255), width=5)
            elif k in (1, 4): [d.line([q(px + o_, py), q(ex + o_ * .25, ey)], fill=st, width=17) for o_ in (-20, 20)]; [d.line([q(px + o_ - 3, py), q(ex + o_ * .25 - 3, ey)], fill=(244, 250, 250), width=4) for o_ in (-20, 20)]
            else: d.rounded_rectangle([*q(ex - 30, ey + 70), *q(ex + 30, py)], radius=12, fill=(196, 220, 226)); d.rounded_rectangle([*q(ex - 24, ey + 130), *q(ex + 24, py)], radius=8, fill=(126, 160, 74)); d.line([q(ex, ey + 70), q(ex, ey - 40)], fill=(210, 216, 218), width=6); d.rectangle([*q(ex - 38, ey + 62), *q(ex + 38, ey + 76)], fill=(150, 160, 164)); [d.line([q(ex - 24, ey + 100 + z * 24), q(ex - 6, ey + 100 + z * 24)], fill=(50, 60, 64), width=4) for z in range(5)]
        d.polygon([q(-350, -440), q(350, -440), q(390, 0), q(-390, 0)], fill=(82, 50, 35)); r = np.random.default_rng(2)
        for _ in range(420): a, b = r.uniform(-350, 350), r.uniform(-430, -10); d.line([q(a, b), q(a + r.uniform(-9, 9), b + r.uniform(-6, 6))], fill=(60, 36, 26) if r.random() < .6 else (112, 72, 50), width=2)
        d.polygon([q(-350, -440), q(350, -440), q(364, -290), q(0, -230), q(-364, -290)], fill=(100, 62, 43)); d.line([q(-364, -290), q(0, -230), q(364, -290)], fill=(50, 30, 22), width=10, joint="curve"); [d.line([q(-354 + z * 24, -302 + 60 * (1 - abs(z * 24 - 354) / 354)), q(-342 + z * 24, -302 + 60 * (1 - abs(z * 24 - 342) / 354))], fill=(170, 126, 84), width=5) for z in range(30)]
        d.rounded_rectangle([*q(-60, -300), *q(60, -170)], radius=18, fill=shade_of(LAITON, .3)); d.rounded_rectangle([*q(-54, -296), *q(54, -180)], radius=14, fill=LAITON); d.ellipse([*q(-14, -262), *q(14, -234)], fill=(40, 28, 18)); d.polygon([q(-7, -244), q(7, -244), q(12, -204), q(-12, -204)], fill=(40, 28, 18)); [d.polygon([q(z * 350, -440), q(z * 270, -440), q(z * 356, -330)], fill=LAITON) for z in (-1, 1)]; [d.polygon([q(z * 390, 0), q(z * 300, 0), q(z * 380, -100)], fill=LAITON) for z in (-1, 1)]
        ombre_sol(img, 540, 1506, 440, 50, .8); relief(img, ims, 40, 500, 900); k = (e * .5) % 1; lueur(img, 330 + 480 * k, 860 - 60 * s(k * 3), 90, (240, 250, 255), .8 * s(k * math.pi)); motes(img, t, (0, 0, W, H), (230, 240, 240), 90); return cam(img, t, 1.0 + .10 * u, (540, 980))
    if i == 4:
        img = assombrir(cellule(t, .14), .18); lum(.5, cast=0); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([640, 200, 1300, 1700], fill=235); img.paste((4, 6, 8), (0, 0), m.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BICUBIC)); medecin(img, 930 - 110 * ease(u), 1480 + 60 * u, 980 + 80 * u, -1, ombre=.80 - .16 * u, yeux=.45 + .4 * ease((u - .35) / .3), pas=t * 4, tete=.16 * s(t * .9)); lum(); ombre_sol(img, 300, 1702, 180, 24); proie(img, 300, 1700, 700, expr="inquiet", look=(.18, -.04)); poser_sac(img, 520, 1716, 76); ambiance(img, t); return cam(img, t, 1.0 + .12 * ease(u), (640, 900))
    if i == 5:
        img = assombrir(fond("cellule").filter(ImageFilter.GaussianBlur(12)), .6); k = ease(u * 1.5); lum(1.3, d=(-.7, -.6)); o = medecin(img, 660 + 60 * (1 - k), 2860, 2500, -1, ombre=.78 * (1 - k), yeux=.2 + .3 * k, tete=.30 * (1 - ease((u - .25) / .3)) - .12 * ease((u - .62) / .12)); fog(img, 1250, t, 40, .4); motes(img, t, (0, 0, W, H), (226, 240, 236), 100); return cam(img, t, 1.0 + .10 * u, (560, 860))
    if i == 6:                                                                                # la lumière saute : à chaque fois il est plus près
        k = 0 if u < .40 else 1 if u < .74 else 2
        if any(0 <= u - q < .035 for q in (.40, .74)): return Image.new("RGB", (W, H), (3, 4, 5))
        return approche(t, e, 0, (900, 820, 740)[k], (1430, 1470, 1520)[k], (640, 780, 920)[k], 3)
    if i == 7: k = ease(u * 1.8); return approche(t, e, 0, 800 - 40 * k, 1550 + 40 * k - abs(s(t * 5)) * 9 * (1 - k), 960 + 80 * k, 2, aL=(26, -34), aR=(26, -34))
    if i == 8: return gros_plan(t, e, u, 1330 - 330 * ease(u), 150)
    if i == 9:
        img = cellule(t, .26, False); lum(1.4, d=(0, -1)); k = ease(e / .5); ombre_sol(img, 540, 1690, 330, 40); medecin(img, 540, 1690, 1240 + 60 * (1 - k), -1 if u < .5 else 1, yeux=.5, aL=(16 + 44 * ease(u * 3), 8 + 40 * ease(u * 3)), aR=(16 + 44 * ease(u * 3), 8 + 40 * ease(u * 3)), sac=True, tete=.35 * (1 - ease(u * 3))); ambiance(img, t, 1300, .42); return cam(img, t, 1.0 + .10 * u, (540, 820), shake=7 * (1 - k))
    if i == 10:
        img = fond("radio"); xr = Image.new("RGB", (W, H)); lum(0, cast=0); medecin(xr, 540, 1390, 960, 1); g = ImageOps_colore(xr); m = g.convert("L").point(lambda v: min(255, int(v * 2.6))); lay = Image.new("RGB", (W, H), (150, 214, 236)); img.paste(lay, (0, 0), m.point(lambda v: int(v * .62))); d = ImageDraw.Draw(img); c = (226, 246, 252); [d.arc([540 - 78, 690 + z * 34, 540 + 78, 750 + z * 34], 195, 345, fill=c, width=8) for z in range(7)]; d.line([(540, 640), (540, 1010)], fill=c, width=12); [d.line([(528, 650 + z * 30), (552, 650 + z * 30)], fill=(70, 130, 160), width=3) for z in range(12)]; [d.line([(540, 1010), (540 + z * 50, 1060), (540 + z * 54, 1350)], fill=c, width=11, joint="curve") for z in (-1, 1)]
        k = .5 + .5 * s(t * 4); y = 306 + (e * 420) % 1120; d.rectangle([216, y, 864, y + 4], fill=(230, 250, 255)); R_ = 150 + 10 * k; d.ellipse([565 - R_, 560 - R_, 565 + R_, 560 + R_], outline=(255, 70, 60), width=9); lum(d=(-.9, -.2), rim=(190, 232, 246)); perso(img, 880, 2010, 860, 'blouse', expr="inquiet", look=(-.18, -.12), aL=(70 + 14 * s(t * 3), 128 + 12 * s(t * 3))); return cam(img, t, 1.0 + .10 * u, (580, 700))
    if i == 11:
        img = cellule(t); lum(); k = ease((u - .22) / .14); ch = ease((u - .66) / .16); ombre_sol(img, 330, 1650, 300, 34); med = lambda: medecin(img, 330, 1650, 1120, 1, yeux=.4 + .5 * k, aR=(14 + 66 * k, 6 + 82 * k)); med() if ch else None; ombre_sol(img, 800 - 60 * ch, 1690 + 60 * ch, 200 + 190 * ch, 26); perso(img, 800 - 480 * ch, 1690 + 40 * ch, 800, 'garde', expr="peur" if u < .4 else "mort", incline=-84 * ch, aL=(120 - 80 * k, 165 - 120 * k), aR=(120 - 60 * k, 165 - 100 * k)); med() if not ch else None; ambiance(img, t)
        if .34 < u < .42: lueur(img, 660, 1010, 260, (190, 255, 220), .8)
        d = ImageDraw.Draw(img); d.rounded_rectangle([90, 210, 990, 430], 22, fill=(6, 16, 12), outline=(70, 84, 80), width=8); pts = []
        for z in range(0, 860, 5): tt = e - (860 - z) / 300; viv = tt < 0 or tt / max(.1, e / max(u, .01)) < .52; ph = (tt * 1.5) % 1; y = (s(ph * 40) * 70 * math.exp(-((ph - .3) * 14) ** 2)) if viv else 0; pts.append((110 + z, 320 - y))
        d.line(pts, fill=(70, 240, 140) if u < .52 else (255, 70, 60), width=7, joint="curve"); return cam(img, t, 1.02, shake=8 if .34 < u < .44 else 0)
    if i in (12, 13):
        if i == 12:
            img = fond("etude"); lumiere(d=(.6, -.5), rim=(255, 206, 130), sh=(20, 12, 20), cast=.4); medecin(img, 500, 1700, 1300, 1, yeux=.25, tete=.16 + .10 * s(t * 2.2), aL=(22, -36), aR=(60, -20 + 4 * s(t * 7))); tb = fond("etude").crop((0, 1180, W, H)); img.paste(tb, (0, 1180)); ims, d, P = calque(420, 1180, 1000, 1560); d.polygon([P(480, 1300), P(700, 1270), P(720, 1470), P(470, 1500)], fill=(222, 208, 170)); d.polygon([P(700, 1270), P(930, 1300), P(960, 1500), P(720, 1470)], fill=(234, 222, 186)); r = np.random.default_rng(1)
            for z in range(9): d.line([P(500, 1326 + z * 17), P(500 + r.uniform(110, 180), 1322 + z * 17)], fill=(80, 58, 44), width=4); (d.line([P(735, 1316 + z * 17), P(735 + min(170, max(0, e * 110 - z * 60)), 1320 + z * 17)], fill=(80, 58, 44), width=4) if e * 110 > z * 60 else None)
            relief(img, ims, 420, 1110, 300); d = ImageDraw.Draw(img); px, py = 740 + (e * 110) % 170, 1262 + 17 * int(e * 110 / 170); d.line([(px, py), (px + 34, py - 120)], fill=(60, 44, 34), width=7); d.polygon([(px + 22, py - 84), (px + 2, py - 190), (px + 62, py - 330), (px + 84, py - 210), (px + 44, py - 90)], fill=(226, 224, 214)); d.line([(px + 30, py - 100), (px + 60, py - 310)], fill=(150, 146, 136), width=4); d.rounded_rectangle([170, 1130, 230, 1330], 10, fill=(226, 214, 180)); d.polygon([(170, 1140), (188, 1200), (180, 1230), (170, 1210)], fill=(244, 236, 208)); d.ellipse([130, 1316, 270, 1350], fill=(150, 112, 60)); fx, fy = 200 + 5 * s(t * 9), 1070 + 6 * s(t * 13); d.line([(200, 1130), (200, 1112)], fill=(40, 30, 26), width=5); d.polygon([(184, 1112), (fx - 2, fy - 20), (216, 1112), (200, 1124)], fill=(255, 170, 60)); d.polygon([(191, 1114), (fx, fy + 12), (209, 1114)], fill=(255, 240, 170)); lueur(img, 200, 1090, 330 + 16 * s(t * 11), (255, 170, 80), .7); motes(img, t, (0, 0, W, H), (255, 214, 150), 110); return cam(img, t, 1.0 + .09 * u, (520, 900))
        img = fond("couloir"); lum(cast=0); mal = [(250 + 30 * u, 1560 + 90 * u, 720 + 90 * u), (830 - 30 * u, 1500 + 90 * u, 660 + 90 * u), (540, 1700 + 130 * u, 900 + 150 * u)]           # vu à travers ses verres : la Pestilence
        for z, (x, y, h) in enumerate(mal): perso(img, x, y, h, ('blouse', 'garde', 'combi')[z], expr="neutre", walk=t * 6 + z * 1.4)
        g = img.convert("L"); img = Image.merge("RGB", (g.point(lambda v: int(v * .42)), g.point(lambda v: int(min(255, v * .92))), g.point(lambda v: int(v * .48))))
        for z, (x, y, h) in enumerate(mal):
            for w in range(9): p = (t * .22 + w / 9 + z * .3) % 1; lueur(img, x + s(w * 2.4 + t) * h * .2, y - h * (.25 + .75 * p), h * (.10 + .10 * p), (120, 220, 60), .55 * s(p * math.pi))
            lueur(img, x, y - h * .56, h * .17 * (1 + .18 * s(t * 7 + z)), (190, 255, 90), .8)
        fog(img, 1100, t, 60, .4, (110, 190, 70)); m = Image.new("L", (W, H), 255); d = ImageDraw.Draw(m); [d.ellipse([x - 480, 960 - 640, x + 480, 960 + 640], fill=0) for x in (300, 780)]; img.paste((9, 8, 8), (0, 0), m.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)); d = ImageDraw.Draw(img); [d.arc([x - 486, 314, x + 486, 1606], a, b, fill=LAITON, width=14) for x, a, b in ((300, 62, 298), (780, 242, 478))]; return cam(img, t, 1.0 + .06 * u, (540, 900), shake=1.5)
    if i == 14:
        img = fond("infirmerie"); fl = .9 + .1 * s(t * 11); sh = Image.new("RGB", (W, H), (255, 255, 255)); lumiere(ks=0, kr=0, cast=0); nr = lambda **k: None; lay = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(lay); medecin(lay, 330, 1470, 1010, 1, aR=(60 + 10 * s(t * 4), 84 + 14 * s(t * 4)), aL=(20, 50)); d = ImageDraw.Draw(lay); d.rectangle([420, 1190, 980, 1220], fill=(0, 0, 0)); [d.rectangle([x, 1220, x + 16, 1470], fill=(0, 0, 0)) for x in (450, 930)]; k = ease((u - .62) / .22); a = -1.5 * k; hx, hy = 860, 1180; L_ = 260; ex, ey = hx - L_ * math.cos(a), hy + L_ * math.sin(a) - 30; limb(d, [(hx, hy - 34), (ex, ey)], 90, (0, 0, 0)); limb(d, [(hx, hy - 24), (hx + 110, hy - 20)], 60, (0, 0, 0)); tx, ty = hx - (L_ + 92) * math.cos(a), hy + (L_ + 92) * math.sin(a) - 30; d.ellipse([tx - 62, ty - 62, tx + 62, ty + 62], fill=(0, 0, 0)); limb(d, [(ex + 40, ey + 40), (ex + 20 + 40 * k, ey + 150 - 70 * k)], 34, (0, 0, 0))
        m = lay.convert("L").point(lambda v: 0 if v > 200 else 255); m.paste(0, (0, 0, W, 330)); m.paste(0, (0, 1478, W, H)); img = img.point(lambda v: int(v * fl)); img.paste(ImageChops.multiply(img, Image.new("RGB", (W, H), (52, 34, 34))), (0, 0), m.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)); lum(); motes(img, t, (0, 0, W, H), (255, 230, 180), 90); fog(img, 1450, t, 30, .3); return cam(img, t, 1.0 + .12 * ease(u), (640, 960), shake=6 if .66 < u < .78 else 0)
    if i == 15:
        img = assombrir(fond("couloir"), .18); lum()
        for z, (x, y, h, tn) in enumerate(((560, 1180, 430, 'blouse'), (300, 1390, 640, 'garde'), (790, 1530, 800, 'combi'))): k = u * (230 + 150 * z); y += k; h *= 1 + .22 * u; ombre_sol(img, x, y, h * .2, h * .03); perso(img, x + 12 * s(t * 1.7 + z * 2), y - abs(s(t * 2.4 + z)) * 9, h, tn, col=(176, 190, 180), expr="mort", hair=(60, 56, 52), aL=(74 + 8 * s(t * 2 + z), 88), aR=(16, 2), tilt=.22 * s(t * 1.3 + z * 1.4), hands=True, dead=True, incline=7 * s(t * 1.7 + z), walk=t * 5 + z * 1.3)
        ambiance(img, t, 1150, .5); return cam(img, t, 1.0 + .10 * u, (560, 960), shake=1.5)
    if i in (16, 18, 17):
        if i == 16:
            img = fond("obs"); lum(cast=.2); lay = img.copy(); medecin(lay, 540 + 190 * s(t * 1.3), 1330, 900, 1 if math.cos(t * 1.3) > 0 else -1, yeux=.4, pas=t * 5); b = (90, 330, 990, 1150); img.paste(lay.crop(b), b[:2]); d = ImageDraw.Draw(img); ov = Image.new("L", (W, H), 0); q = ImageDraw.Draw(ov); q.polygon([(200, 330), (330, 330), (120, 1150), (90, 1150), (90, 760)], fill=28); q.polygon([(380, 330), (420, 330), (190, 1150), (150, 1150)], fill=22); img.paste((220, 240, 244), (0, 0), ov); lum(d=(0, -1)); perso(img, 250, 1960, 1040, 'blouse', back=True); perso(img, 830, 1990, 1040, 'blouse', back=True, hair=(120, 110, 104), aL=(40 + 10 * s(t * 4), 140 + 14 * s(t * 5))); motes(img, t, (0, 0, W, H), (220, 236, 240), 70); return cam(img, t, 1.0 + .10 * u, (540, 820))
        if i == 17:
            img = cellule(t, .2); lum(); kb = ease((u - .06) / .34); medecin(img, 760, 1700, 1130, -1, yeux=.35, tete=.30 * s(math.pi * cl((u - .28) / .3)), aL=(24, -30 + 4 * s(t * 3)), aR=(18, -20)); perso(img, 270, 1700, 850, 'blouse', expr="inquiet", look=(.16, -.08), aR=(20 + 26 * s(math.pi * kb), 70 + 16 * s(math.pi * kb))); ims, d, P = calque(0, 1330, W, H); d.rectangle([*P(60, 1400), *P(1020, 1440)], fill=(128, 138, 140)); d.line([P(60, 1402), P(1020, 1402)], fill=(220, 230, 230), width=6); [d.rectangle([*P(x, 1440), *P(x + 26, 1900)], fill=(84, 94, 96)) for x in (100, 950)]; d.rectangle([*P(60, 1440), *P(1020, 1452)], fill=(60, 68, 70)); relief(img, ims, 0, 1330, 500); poser_sac(img, 420 + 230 * kb, 1404, 88); d = ImageDraw.Draw(img); d.polygon([(270, 1396), (420, 1390), (436, 1404), (262, 1408)], fill=(236, 234, 222)); ambiance(img, t, 1350, .2); return cam(img, t, 1.0 + .08 * u, (520, 960))
        img = cellule(t).filter(ImageFilter.GaussianBlur(3)); lum(); k = ease(u); lay = img.copy(); m = Image.new("RGB", (W, H), (255, 255, 255)); lumiere(ks=0, kr=0, cast=0); medecin(m, 700, 1860 - 40 * k, 1500 + 200 * k, -1, aL=(30 + 70 * ease((u - .5) * 2.6), 40 + 100 * ease((u - .5) * 2.6)), aR=(30 + 70 * ease((u - .5) * 2.6), 40 + 100 * ease((u - .5) * 2.6))); m = m.convert("L").point(lambda v: 0 if v > 235 else 210); img.paste((5, 7, 10), (0, 0), m.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)); lum(); proie(img, 400, 2050, 1330, expr="peur", look=(.14 * k, -.04)); motes(img, t, (0, 0, W, H), (226, 240, 236), 80); return cam(img, t, 1.0 + .10 * u, (460, 940), shake=1.5)
    if i in (19, 20, 21, 22):                                                                 # vidéosurveillance, le prisonnier précédent
        if i == 22 and u > .14:
            img = assombrir(fond("cellule").filter(ImageFilter.GaussianBlur(8)), .35); lum(1.2); hz = 2250 + 420 * ease((u - .14) / .8); proie(img, 540 + 5 * s(t * 23) + 22 * s(t * 5), 860 + .84 * hz, hz, expr="mort", badge="D-7112", col=(200, 208, 200), dead=True, tilt=.10 * s(t * 1.4) + .22 * ease((u - .55) / .05)); return cam(img, t, 1.0 + .16 * ease((u - .3) / .7), (540, 1000), shake=5 if u < .42 else 2)
        if i == 21 and any(0 <= e - q < .10 for q in (.75, 1.45, 1.62)): f = base(5, 3, .62, t).crop((120, 420, 840, 1700)).resize((W, H), Image.BICUBIC); return Image.blend(f, ImageChops.offset(f, 60, 0), .4)      # flashs du masque dans la neige
        if i == 21 or (i == 22 and u <= .14): im = np.random.default_rng(int(t * 24)).integers(0, 34, (H // 8, W // 8), np.uint8); return Image.fromarray(im).resize((W, H)).convert("RGB")
        img = cellule(t, .16, False); lum(); k = ease(u); medecin(img, 800, 1470, 860, -1, yeux=.6, aL=(30 + 30 * k, 40 + 20 * k) if i == 20 else (10, 4), tete=.35 * s(math.pi * cl((u - .7) / .3)) if i == 20 else 0); ka = cl((u - .5) / .42); x = 330 - (150 * k if i == 20 else 190 * (1 - ka)); y = 1640 + (110 * k if i == 20 else 130 * (1 - ka)); o = proie(img, x, y, 700, walk=t * 7 if i == 20 or ka < 1 else None, expr="inquiet", badge="D-7112", back=i == 19, look=(.14, 0), hair=(120, 84, 48)); poser_sac(img, *((o[1][0] + 8, o[1][1] + 130) if i == 19 else (560, 1650)), 80); return cam(img, t, 1.12, (560 + 14 * s(t * .7), 900))
    if i == 23: return gros_plan(t, e, u, 1190 - 60 * ease(u), 190, z=1.5)
    img = fond("entree"); lum(1.0, d=(0, -.8)); lay = img.copy(); k = ease(u); medecin(lay, 540 + 20 * (1 - k), 1412 + 50 * k, 740 + 130 * k, -1, pas=t * 4.5, tete=.22 * s(t * 1.2), ombre=.45 - .3 * k, yeux=.5 + .5 * k, aL=(12, 6), aR=(30 + 40 * k, 60 + 60 * k)); b = (358, 546, 724, 1424); img.paste(lay.crop(b), b[:2]); fog(img, 1130, t, 60, .45, box=(358, 546, 722, 1424)); fog(img, 1380, t, 40, .3); rain(img, t, b, 60, 50); motes(img, t, (0, 0, W, H), (190, 220, 214), 70); return cam(img, t, 1.0 + .20 * ease(u), (540, 960))
def ImageOps_colore(im): from PIL import ImageOps; return ImageOps.autocontrast(im.convert("L")).convert("RGB")

# ================= PLANS EN PLUS : de vraies images différentes (autre lieu, autre angle, autre sujet) =================
def d_ext():     # le Site-19 vu de l'extérieur, la nuit
    c = Cv(); c.grad((0, 0, W, 1250), (8, 14, 22), (52, 78, 88)); r = np.random.default_rng(5)
    c.soft(lambda d: d.ellipse([660, 160, 980, 480], fill=255), 60, (150, 180, 186), .5); c.e((760, 260, 880, 380), (206, 214, 206)); [c.e(a, (180, 190, 182)) for a in ((790, 290, 814, 314), (832, 320, 860, 346), (800, 340, 814, 354))]
    for i in range(14): x, y = r.uniform(-100, W), r.uniform(120, 760); c.soft(lambda d: d.ellipse([x, y, x + r.uniform(240, 520), y + r.uniform(30, 70)], fill=255), 26, (26, 40, 50), .7)
    c.p([(0, 1010), (240, 850), (430, 960), (700, 820), (900, 930), (W, 860), (W, 1300), (0, 1300)], (20, 32, 38)); [pine(c, x, 1240, r.uniform(150, 260), (12, 24, 26)) if False else c.p([(x, 1240 - q), (x - q * .28, 1250), (x + q * .28, 1250)], (12, 22, 26)) for x, q in zip(r.uniform(0, W, 46), r.uniform(110, 250, 46))]
    c.r((190, 900, 890, 1300), (62, 72, 76)); c.r((190, 900, 890, 926), (104, 116, 118)); c.r((330, 760, 620, 900), (54, 64, 68)); c.r((330, 760, 620, 778), (98, 110, 112))
    for i in range(7): c.l([(190 + i * 116, 926), (190 + i * 116, 1300)], 2, (36, 44, 48))
    for i in range(6):
        for j in range(3): k = r.random() < .3; c.r((222 + i * 112, 960 + j * 74, 276 + i * 112, 990 + j * 74), (250, 220, 150) if k else (24, 32, 38)); c.l([(222 + i * 112, 960 + j * 74), (276 + i * 112, 960 + j * 74)], 2, (120, 130, 130))
    c.r((470, 1190, 610, 1300), (28, 32, 36)); c.r((478, 1200, 602, 1300), (130, 140, 142)); c.l([(540, 1200), (540, 1300)], 3, (30, 34, 38)); c.d.text((950, 1656), "SITE-19", font=police(70), fill=(222, 226, 220), anchor="mm")
    c.l([(700, 760), (700, 520)], 6, (80, 90, 92)); c.l([(680, 640), (720, 640)], 4, (80, 90, 92)); c.r((90, 700, 150, 1300), (48, 56, 60)); c.r((60, 640, 180, 712), (70, 80, 84)); c.r((74, 654, 166, 696), (232, 226, 180))
    c.p([(0, 1290), (W, 1290), (W, H), (0, H)], (44, 54, 56)); c.p([(470, 1300), (610, 1300), (900, H), (180, H)], (66, 74, 76)); [c.p([(536, 1330 + i * i * 14), (546, 1330 + i * i * 14), (552 + i * 2, 1360 + i * i * 18), (528 - i * 2, 1360 + i * i * 18)], (190, 184, 130)) for i in range(7)]
    for x in range(-40, W + 60, 90): c.l([(x, 1380), (x, 1640)], 6, (24, 30, 32)); c.l([(x, 1380), (x + 24, 1350)], 5, (24, 30, 32))
    for i in range(80): x = i * 26 - 900; c.l([(x, 1400), (x + 240, 1640)], 1.2, (90, 104, 106, 120)); c.l([(x + 240, 1400), (x, 1640)], 1.2, (90, 104, 106, 120))
    for w in range(3): c.l([(x, 1362 - w * 10 + 5 * math.sin(x * .1 + w)) for x in range(0, W + 1, 12)], 2, (130, 140, 140))
    c.rr((330, 1450, 750, 1580), 8, (220, 180, 40)); c.d.text((1080, 3000), "ZONE INTERDITE", font=police(82), fill=(24, 22, 20), anchor="mm"); c.d.text((1080, 3092), "FONDATION SCP", font=police(52), fill=(24, 22, 20), anchor="mm")
    c.light([(540, 1230, 420, 260, CHAUD, .7), (820, 320, 700, 620, FROID, .8), (540, 1520, 700, 260, FROID, .55)], (.36, .40, .44)); c.noise(3, 4); return c
def d_bureau():  # dessus de bureau, lampe
    c = Cv(); [wood(c, 0, i * 240, W, 238 + i * 240, jit((98, 66, 44), np.random.default_rng(i), 8), seed=60 + i) for i in range(8)]; c.e((830, 140, 1010, 320), (96, 60, 36, 90)); c.e((842, 152, 998, 308), (98, 66, 44)); c.light([(520, 900, 560, 720, CHAUD, 1.15)], (.20, .19, .22)); c.noise(4, 5); return c
def d_ecrans():
    c = Cv(); beton(c, 0, 0, W, H, (40, 48, 52), 51)
    for j in range(3):
        for i in range(2): x, y = 50 + i * 500, 170 + j * 400; c.soft(lambda d: d.rectangle([x, y + 10, x + 480, y + 380], fill=255), 16, a=.7); c.rr((x, y, x + 480, y + 370), 20, (46, 52, 56)); c.rr((x + 4, y + 2, x + 476, y + 360), 18, (74, 82, 86)); c.rr((x + 24, y + 22, x + 456, y + 318), 14, (10, 16, 14)); c.e((x + 430, y + 330, x + 446, y + 346), (70, 230, 110)); c.d.text(((x + 30) * 2, (y + 340) * 2), f"CAM-0{j * 2 + i + 1}", font=police(34), fill=(200, 208, 206), anchor="lm")
    c.p([(0, 1440), (W, 1440), (W, H), (0, H)], (48, 54, 58)); c.r((0, 1440, W, 1456), (112, 122, 124)); r = np.random.default_rng(3)
    for j in range(6):
        for i in range(15): x, y = 60 + i * 65, 1500 + j * 66; c.rr((x, y, x + 54, y + 50), 8, (24, 28, 30)); c.rr((x + 4, y + 2, x + 50, y + 42), 7, jit((86, 94, 98), r, 8))
    c.light([(540, 760, 640, 700, (.7, 1, .82), .9), (540, 1640, 600, 260, FROID, .4)], (.30, .33, .34)); c.noise(3, 4); return c
def d_village():  # gravure ancienne : la peste
    c = Cv(); P0 = (214, 196, 152); c.r((0, 0, W, H), P0); r = np.random.default_rng(8); K = (44, 32, 26)
    for _ in range(1600): x, y = r.uniform(0, W), r.uniform(0, H); q = r.uniform(.5, 2.2); c.e((x - q, y - q, x + q, y + q), (120, 92, 56, int(r.uniform(20, 90))))
    for _ in range(14): x, y = r.uniform(0, W), r.uniform(0, H); c.soft(lambda d: d.ellipse([x, y, x + r.uniform(90, 320), y + r.uniform(80, 260)], fill=255), 30, (140, 106, 60), .3)
    for y in range(120, 860, 15): c.l([(x, y + 7 * math.sin(x * .012 + y * .05)) for x in range(60, 1021, 20)], 1.4, K + (120,))
    c.e((700, 210, 880, 390), P0); c.e((700, 210, 880, 390), None, K, 4); [c.l([(790 + math.cos(k) * 104, 300 + math.sin(k) * 104), (790 + math.cos(k) * 140, 300 + math.sin(k) * 140)], 4, K) for k in np.arange(0, 6.28, .39)]
    for i, (x, w, h) in enumerate(((60, 230, 460), (300, 200, 560), (560, 210, 430), (780, 240, 520))):
        y = 1330 - h; c.r((x, y, x + w, 1330), (196, 174, 128)); c.r((x, y, x + w, 1330), None, outline=K, width=8); c.p([(x - 26, y), (x + w / 2, y - 170), (x + w + 26, y)], (150, 112, 74)); [c.l([(x - 26 + q * (w / 2 + 26), y - 170 * q), (x + w + 26 - q * (w / 2 + 26), y - 170 * q)], 3, K) for q in np.arange(0, 1, .1)]; c.l([(x - 26, y), (x + w / 2, y - 170), (x + w + 26, y)], 6, K)
        c.l([(x, y + h * .4), (x + w, y + h * .4)], 7, K); c.l([(x, y + h * .4), (x + w * .5, y), (x + w, y + h * .4)], 5, K); c.r((x + w * .3, 1330 - 190, x + w * .7, 1330), (92, 64, 44)); c.r((x + w * .3, 1330 - 190, x + w * .7, 1330), None, outline=K, width=7); c.l([(x + w * .36, 1330 - 170), (x + w * .64, 1330 - 40)], 11, (166, 34, 28)); c.l([(x + w * .64, 1330 - 170), (x + w * .36, 1330 - 40)], 11, (166, 34, 28))
        for z in range(18): c.l([(x + w - 4 - z * 3, y + 20 + z * 20), (x + w - 4, y + 6 + z * 20)], 2, K + (170,))
    for y in range(1340, 1880, 20): c.l([(x, y + 6 * math.sin(x * .02 + y)) for x in range(60, 1021, 24)], 1.6, K + (110,))
    c.r((40, 90, 1040, 1870), None, outline=K, width=14); c.r((58, 108, 1022, 1852), None, outline=K, width=5); c.light([(540, 960, 700, 1000, CHAUD, .95)], (.22, .20, .20)); c.noise(4, 6); return c
def d_morgue():
    c = Cv(); beton(c, 0, 0, W, 1100, (70, 86, 88), 61); c.r((0, 1090, W, 1110), (40, 48, 50)); sol(c, 1110, (60, 72, 74))
    for i in range(3):
        for j in range(2): x, y = 60 + i * 330, 260 + j * 330; c.rr((x, y, x + 300, y + 300), 10, (60, 70, 74)); c.rr((x + 8, y + 6, x + 292, y + 286), 8, (138, 152, 154)); c.l([(x + 14, y + 12), (x + 286, y + 12)], 3, (206, 218, 218)); c.rr((x + 220, y + 120, x + 262, y + 190), 8, (70, 80, 84)); c.rr((x + 40, y + 36, x + 150, y + 82), 4, (226, 222, 204)); c.d.text(((x + 95) * 2, (y + 59) * 2), f"0{j * 3 + i + 1}", font=police(46), fill=(40, 36, 34), anchor="mm")
    c.light([(540, 900, 520, 620, FROID, .95)], (.20, .24, .27)); c.noise(4, 5); return c
def d_haut():    # cellule vue du plafond
    c = Cv(); r = np.random.default_rng(9)
    for j in range(13):
        for i in range(8): k = jit((84, 98, 100), r, 7); x, y = i * 136 - 4, j * 150 - 10; c.r((x, y, x + 134, y + 148), k); c.l([(x, y + 1), (x + 134, y + 1)], 1.5, mix(k, (255, 255, 255), .2)); c.l([(x + 133, y), (x + 133, y + 148)], 2, (30, 38, 40)); c.l([(x, y + 148), (x + 134, y + 148)], 2, (30, 38, 40))
    c.e((400, 820, 680, 1100), (44, 52, 54)); c.e((412, 832, 668, 1088), (24, 28, 30)); [c.l([(430 + i * 24, 850 + abs(i - 4.5) * 14), (430 + i * 24, 1070 - abs(i - 4.5) * 14)], 9, (92, 104, 106)) for i in range(10)]
    for _ in range(9): x, y = r.uniform(0, W), r.uniform(0, H); c.soft(lambda d: d.ellipse([x, y, x + r.uniform(80, 260), y + r.uniform(60, 200)], fill=255), 20, (12, 16, 18), .45)
    c.light([(540, 960, 400, 520, FROID, 1.15)], (.13, .16, .19)); c.noise(4, 5); return c
def d_judas():   # couloir d'immeuble derrière le judas
    c = Cv(); paper(c, 0, 0, W, 1350, (96, 70, 58), (70, 48, 42), (120, 88, 68), seed=3); wood(c, 0, 1350, W, 1420, (76, 50, 36), seed=1); [wood(c, 0, 1420 + i * 84, W, 1502 + i * 84, (90, 60, 42), seed=5 + i) for i in range(6)]; c.light([(540, 500, 420, 620, CHAUD, 1.1)], (.16, .15, .18)); c.noise(4, 5); return c
def d_tiroir():
    c = Cv(); beton(c, 0, 0, W, H, (54, 62, 66), 71); c.rr((90, 1060, 990, 1900), 12, (74, 84, 86)); c.rr((110, 1080, 970, 1440), 10, (118, 130, 132)); c.l([(116, 1086), (964, 1086)], 3, (190, 202, 202)); c.rr((430, 1240, 650, 1290), 14, (54, 62, 64)); c.rr((440, 1236, 640, 1270), 12, (176, 186, 186)); c.rr((380, 1120, 700, 1200), 4, (228, 222, 200)); c.d.text((1080, 2320), "CLASSÉ SECRET", font=police(66), fill=(150, 30, 26), anchor="mm"); c.rr((110, 1470, 970, 1840), 10, (104, 116, 118)); c.rr((430, 1640, 650, 1690), 14, (54, 62, 64)); c.light([(540, 900, 600, 640, CHAUD, 1.05)], (.24, .25, .28)); c.noise(4, 5); return c
DEC.update({"ext": d_ext, "bureau": d_bureau, "ecrans": d_ecrans, "village": d_village, "morgue": d_morgue, "haut": d_haut, "judas": d_judas, "tiroir": d_tiroir})

def masque_flou(pts, flou, a=255):
    m = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(m).polygon([(x / 4, y / 4) for x, y in pts], fill=a); return m.filter(ImageFilter.GaussianBlur(flou / 4)).resize((W, H), Image.BICUBIC)
def dos_medecin(img, x, y, h, t, bras=0.0):      # le Médecin de dos, au premier plan
    ims, d, P = calque(x - h * .6, y - h * 1.1, x + h * .6, min(H + 60, y), 1.5, ROBE); q = h; A = lambda u, v: P(x + u * q, y - v * q); rb, dk, lt = shade_of(ROBE, .25), shade_of(ROBE, .6), light_of(ROBE, .10); br = .004 * math.sin(t * 2)
    if bras: hx, hy = -.27 - .06 * bras, .44 + .10 * bras; hand(d, A(hx, hy), A(-.27, .56), q * 1.5, CUIR, 1.35); limb(d, [A(-.16, .68), A(-.275, .57), A(hx + .01, hy + .01)], q * .15, rb)
    d.polygon([A(-.10, .84), A(-.20, .74 + br), A(-.23, .40), A(-.27, 0), A(.27, 0), A(.23, .40), A(.20, .74 + br), A(.10, .84)], fill=rb)
    for i, u in enumerate(np.linspace(-.2, .2, 13)): d.polygon([A(u * .5 - .003, .82), A(u * .5 + .003, .82), A(u * 1.25 + .012, 0), A(u * 1.25 - .012, 0)], fill=dk if i % 2 else lt)
    d.polygon([A(-.115, .80), A(-.112, .94), A(-.055, 1.02), A(0, 1.055), A(.055, 1.02), A(.112, .94), A(.115, .80), A(.06, .74), A(-.06, .74)], fill=light_of(rb, .06)); [d.line([A(u, .76), A(u * .9, .92), A(u * .25, 1.03)], fill=dk if i % 2 else lt, width=int(q * .006), joint="curve") for i, u in enumerate((-.085, -.05, 0, .05, .085))]
    relief(img, ims.rotate(1.6 * math.sin(t * 1.2), Image.BICUBIC, center=P(x, y)), x - h * .6, y - h * 1.1, h, 1.5)
def boite_vue(img, box, src):      # colle une image dans un écran
    x0, y0, x1, y1 = box; k = max((x1 - x0) / src.width, (y1 - y0) / src.height); s = src.resize((int(src.width * k) + 1, int(src.height * k) + 1), Image.BILINEAR); a, b = (s.width - x1 + x0) // 2, int((s.height - y1 + y0) * .45); m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, x1 - x0 - 1, y1 - y0 - 1], 14, fill=255); img.paste(s.crop((a, b, a + x1 - x0, b + y1 - y0)), (x0, y0), m)

def v_pieds(t, e, u):              # ras du sol : il marche, la sacoche se balance
    img = fond("couloir").crop((300, 800, 780, 1653)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(7)); lum(d=(-.4, -.8)); ims, d, P = calque(0, 0, W, H, 1.5, (120, 60, 30)); o = (206, 100, 34); s = math.sin(t * 5.2)
    for k, sg in ((-1, -s), (1, s)):
        hx = 560 + k * 105; fx, fy = hx + 10 * k, 1560 - max(0, sg) * 150; kx, ky = hx + 14 * k, 820 - max(0, sg) * 60; ombre_sol(img, fx, 1640, 170, 26, .75); limb(d, [P(hx, -80), P(kx, ky), P(fx, fy - 110)], 255, shade_of(o, .0 if sg < 0 else .14)); [d.line([P(kx - 70, ky + z), P(kx + 60, ky + z + 26)], fill=shade_of(o, .4), width=7) for z in (-60, 0, 60)]; d.line([P(hx + k * 60, 0), P(kx + k * 60, ky), P(fx + k * 60, fy - 130)], fill=shade_of(o, .45), width=6, joint="curve")
        d.rectangle([*P(fx - 98, fy - 150), *P(fx + 98, fy - 96)], fill=shade_of(o, .3)); d.rounded_rectangle([*P(fx - 128, fy - 96), *P(fx + 128, fy + 50)], radius=105, fill=(206, 202, 190)); d.rounded_rectangle([*P(fx - 134, fy + 26), *P(fx + 134, fy + 62)], radius=26, fill=(70, 66, 62)); [d.line([P(fx - 44, fy - 62 + z * 26), P(fx + 44, fy - 50 + z * 26)], fill=(120, 116, 108), width=8) for z in range(3)]
    a = .10 * math.sin(t * 5.2 + .6); bx, by = 200 + 170 * math.sin(a), 1010; limb(d, [P(bx + 60, -80), P(bx + 26, 300), P(bx + 4, by - 430)], 190, shade_of(o, .06)); [d.line([P(bx - 60, z), P(bx + 70, z + 24)], fill=shade_of(o, .4), width=7) for z in (120, 190, 330)]; d.rectangle([*P(bx - 84, by - 470), *P(bx + 90, by - 410)], fill=shade_of(o, .35)); hand(d, P(bx, by - 330), P(bx + 10, by - 620), 2500, (226, 222, 214), 1.0); relief(img, ims, 0, 0, 900, 1.5); b2, d2, P2 = calque(bx - 330, by - 330, bx + 330, by + 330); q = P2(bx, by - 260); sacoche_petite(b2, q[0], q[1], 760); relief(img, b2.rotate(math.degrees(a) * 1.6, Image.BICUBIC), bx - 330, by - 330, 500); fog(img, 1500, t, 60, .4); motes(img, t, (0, 0, W, H), (226, 240, 236), 80); return img
def v_fleur(t, e, u):              # un seul toucher : la fleur meurt
    img = fond("bureau").filter(ImageFilter.GaussianBlur(3)); lum(d=(-.3, -.9)); k = ease((u - .40) / .42); ims, d, P = calque(100, 300, 1000, 1800, 1.5); tg = mixc((72, 118, 60), (66, 56, 44), k); pt = mixc((214, 60, 70), (60, 50, 48), k); hd = 190 * k; hx, hy = 470 - 130 * k, 860 + hd * 1.5
    d.polygon([P(370, 1420), P(650, 1420), P(620, 1720), P(400, 1720)], fill=(150, 90, 62)); d.rounded_rectangle([*P(350, 1380), *P(670, 1440)], radius=14, fill=(176, 108, 74)); d.ellipse([*P(368, 1386), *P(652, 1420)], fill=(48, 36, 30)); d.line([P(512, 1400), P(520, 1180), P(500 - 30 * k, 1000 + hd * .5), P(hx, hy)], fill=tg, width=24, joint="curve")
    for s_, y in ((-1, 1200), (1, 1110)): d.polygon([P(515, y), P(515 + s_ * 90, y - 70 + 130 * k), P(515 + s_ * 190, y - 40 + 200 * k), P(515 + s_ * 100, y + 20 + 110 * k)], fill=tg); d.line([P(515, y), P(515 + s_ * 170, y - 40 + 190 * k)], fill=shade_of(tg, .4), width=5)
    for i in range(10): a = i * .628 + .2; r1 = 150 * (1 - .42 * k); cx, cy = hx + math.cos(a) * r1 * .62, hy + math.sin(a) * r1 * .62; pr = (76 - 18 * k); d.ellipse([*P(cx - pr, cy - pr), *P(cx + pr, cy + pr)], fill=shade_of(pt, .12 * (i % 3))); d.line([P(hx, hy), P(cx + math.cos(a) * pr * .7, cy + math.sin(a) * pr * .7)], fill=shade_of(pt, .4), width=4)
    d.ellipse([*P(hx - 58, hy - 58), *P(hx + 58, hy + 58)], fill=mixc((236, 190, 70), (50, 40, 34), k)); [d.ellipse([*P(hx + 40 * math.cos(z) * .8 - 6, hy + 40 * math.sin(z) * .8 - 6), *P(hx + 40 * math.cos(z) * .8 + 6, hy + 40 * math.sin(z) * .8 + 6)], fill=shade_of((200, 140, 40), .3 + .4 * k)) for z in np.arange(0, 6.2, .7)]
    for i in range(6): z = max(0, k - .35 - i * .07); (d.ellipse([*P(330 + i * 74 + 30 * math.sin(z * 9 + i), 980 + z * 1300), *P(388 + i * 74 + 30 * math.sin(z * 9 + i), 1012 + z * 1300)], fill=shade_of(pt, .1)) if z > 0 and 980 + z * 1300 < 1700 else None)
    relief(img, ims, 100, 300, 900, 1.5); q = ease(u / .38); gant(img, 960 - 175 * q, 800 + 20 * q, 135, math.pi * 1.02, t); lueur(img, hx, hy, 260, (150, 255, 200), .7 * math.sin(math.pi * min(1, max(0, (u - .34) / .22)))); motes(img, t, (0, 0, W, H), (255, 220, 170), 80); return img
def v_ext(t, e, u):
    img = fond("ext"); a = math.sin(t * .9) * 330; faisceau(img, (100, 140, 676), (420 + a, 760 + a, 1700), (246, 240, 190), .38, 18); lueur(img, 120, 676, 120, (255, 246, 200), .9); lueur(img, 700, 520, 60, (255, 40, 30), .5 + .5 * math.sin(t * 6)); hx_, hy_ = -160 + 1250 * u, 560 - 60 * math.sin(u * 3) + 8 * math.sin(t * 5); faisceau(img, (hx_ - 6, hx_ + 14, hy_ + 30), (hx_ - 190 + 60 * math.sin(t * 2), hx_ + 60 + 60 * math.sin(t * 2), 1290), (226, 240, 250), .30, 16); d = ImageDraw.Draw(img); c_ = (14, 18, 22)
    d.ellipse([hx_ - 72, hy_ - 34, hx_ + 72, hy_ + 38], fill=c_); d.polygon([(hx_ - 40, hy_ - 14), (hx_ - 220, hy_ - 26), (hx_ - 220, hy_ - 12), (hx_ - 40, hy_ + 18)], fill=c_); d.polygon([(hx_ - 214, hy_ - 20), (hx_ - 244, hy_ - 66), (hx_ - 222, hy_ - 66), (hx_ - 194, hy_ - 18)], fill=c_); d.pieslice([hx_ + 8, hy_ - 26, hx_ + 68, hy_ + 30], 270, 60, fill=(120, 150, 160)); d.line([(hx_, hy_ - 30), (hx_, hy_ - 50)], fill=c_, width=8); w_ = 170 * abs(math.cos(t * 37)) + 20; d.line([(hx_ - w_, hy_ - 52), (hx_ + w_, hy_ - 52)], fill=(120, 134, 140), width=5); d.line([(hx_ - 50, hy_ + 56), (hx_ + 60, hy_ + 56)], fill=c_, width=6); [d.line([(hx_ + z, hy_ + 30), (hx_ + z, hy_ + 56)], fill=c_, width=5) for z in (-30, 34)]; lueur(img, hx_ - 226, hy_ - 60, 60, (255, 50, 40), .5 + .5 * math.sin(t * 12))
    fog(img, 1330, t, 50, .5); rain(img, t, (0, 0, W, H), 170, 70, 46); return img
def v_oeil(t, e, u, tend=False):   # très gros plan du verre : le prisonnier se reflète dedans
    img = Image.new("RGB", (W, H), (150, 140, 118)); c = ImageDraw.Draw(img); r = np.random.default_rng(6)
    if "os" not in M._dec:
        cv = Cv(); cv.r((0, 0, W, H), (206, 196, 168)); [cv.e((x - q, y - q * .6, x + q, y + q * .6), (150, 134, 100, 40)) for x, y, q in zip(r.uniform(0, W, 240), r.uniform(0, H, 240), r.uniform(4, 60, 240))]
        for _ in range(9):
            p = [(r.uniform(0, W), r.uniform(0, H))]; a = r.uniform(0, 6.28)
            for _ in range(14): a += r.uniform(-.6, .6); p.append((p[-1][0] + math.cos(a) * 34, p[-1][1] + math.sin(a) * 34))
            cv.l(p, 3, (96, 80, 58, 200)); cv.l([(x + 3, y + 3) for x, y in p], 1.4, (246, 240, 220, 120))
        for i in range(11): x = 30 + i * 104; cv.l([(x, 1660), (x + 26, 1800)], 13, (74, 56, 42)); cv.l([(x + 4, 1662), (x + 28, 1790)], 3, (150, 120, 90))
        cv.l([(0, 1730), (W, 1746)], 8, (84, 68, 50)); cv.light([(420, 700, 800, 1000, FROID, .75)], (.22, .24, .27)); M._dec["os"] = cv.out()
    img = M._dec["os"].copy(); X, Y, R = 540, 880, 500; ims, d, P = calque(X - R - 40, Y - R - 40, X + R + 40, Y + R + 40, 1.5); E = lambda k, col: d.ellipse([*P(X - R * k, Y - R * k), *P(X + R * k, Y + R * k)], fill=col); E(1.05, (60, 42, 24)); E(1.0, LAITON); E(.95, light_of(LAITON, .25)); E(.90, LAITON); E(.80, shade_of(LAITON, .5)); E(.76, (16, 26, 28))
    for a in np.arange(.2, 6.4, .628): x, y = X + math.cos(a) * R * .885, Y + math.sin(a) * R * .885; d.ellipse([*P(x - 24, y - 24), *P(x + 24, y + 24)], fill=(110, 78, 38)); d.ellipse([*P(x - 19, y - 21), *P(x + 17, y + 15)], fill=(226, 184, 108)); d.line([P(x - 12, y - 8), P(x + 10, y + 6)], fill=(90, 62, 30), width=7)
    relief(img, ims, X - R - 40, Y - R - 40, 900, 1.5); z = cellule(t, .2, False); lum(); k = 1 + .25 * u; proie(z, 540, 1500, 900 * k, expr="peur", look=(0, -.1), aR=(60, 70) if tend else (10, 4)); (poser_sac(z, 800, 1240, 110) if tend else None); z = z.resize((760, 1351)).crop((0, 330, 760, 1090)); z = Image.blend(z, Image.new("RGB", z.size, (120, 220, 190)), .22); m = Image.new("L", (760, 760), 0); ImageDraw.Draw(m).ellipse([8, 8, 752, 752], fill=225); img.paste(z, (X - 380, Y - 380), m.filter(ImageFilter.GaussianBlur(3)))
    v = Image.new("L", (W, H), 0); q = ImageDraw.Draw(v); q.pieslice([X - 350, Y - 350, X + 350, Y + 350], 200, 262, fill=80); q.pieslice([X - 290, Y - 290, X + 290, Y + 290], 0, 360, fill=0); q.ellipse([X - 210, Y - 250, X - 110, Y - 170], fill=110); img.paste((240, 255, 250), (0, 0), v.filter(ImageFilter.GaussianBlur(6))); lueur(img, X, Y, 520, (120, 220, 180), .22 + .5 * M.PARLE); return img
def v_reflet_tend(t, e, u): return v_oeil(t, e, u, True)
def v_epaule(t, e, u, bras=0.0):   # par-dessus l'épaule du Médecin : le prisonnier tout petit
    img = cellule(t + 9, .24); lum(); k = ease(u); ombre_sol(img, 300, 1560, 150, 20); proie(img, 300 + 3 * math.sin(t * 40), 1590 - 60 * k, 760 - 110 * k, walk=t * 9, expr="peur", look=(.12, -.16), aL=(20, 40), aR=(20, 60)); ambiance(img, t, 1250, .3); dos_medecin(img, 900 - 40 * k, 2150, 1650, t, bras); return img
def v_epaule_bras(t, e, u): return v_epaule(t, e, u, ease(u * 1.5))
def v_dossier(t, e, u):            # le dossier classé
    img = fond("bureau"); lum(d=(-.4, -.8), rim=(255, 220, 170)); ims, d, P = calque(90, 190, 990, 1700, 1.5); d.polygon([P(130, 330), P(420, 320), P(450, 260), P(700, 252), P(730, 314), P(960, 306), P(976, 1640), P(150, 1660)], fill=(196, 158, 96)); d.polygon([P(170, 380), P(920, 356), P(940, 1590), P(192, 1610)], fill=(236, 230, 212)); T_ = lambda x, y, s_, z, col=(40, 34, 32), an="lm": d.text(P(x, y), s_, font=police(z * 1.5), fill=col, anchor=an)
    T_(210, 440, "FONDATION SCP", 34); T_(210, 520, "SCP-049", 92, (150, 30, 26)); d.line([P(210, 580), P(890, 572)], fill=(60, 50, 46), width=5); r = np.random.default_rng(4); T_(630, 660, "CLASSE", 30); T_(630, 706, "EUCLIDE", 44, (190, 110, 20)); T_(630, 790, "TAILLE", 30); T_(630, 834, "1,90 M", 44); T_(630, 916, "CONTACT", 30); T_(630, 960, "MORTEL", 48, (150, 30, 26))
    for i in range(11): y = 1130 + i * 38; w = r.uniform(420, 670); d.line([P(214, y), P(214 + w, y - 5)], fill=(96, 88, 82), width=9); (d.rectangle([*P(214 + w * .35, y - 15), *P(214 + w * .7, y + 12)], fill=(24, 22, 22)) if i % 3 == 1 else None)
    d.polygon([P(200, 620), P(590, 608), P(600, 1070), P(208, 1084)], fill=(248, 246, 238)); relief(img, ims, 90, 190, 900, 1.5); ph = assombrir(fond("cellule").filter(ImageFilter.GaussianBlur(6)), .3); medecin(ph, 540, 2420, 2100, -1, yeux=.3); ph = ph.resize((360, 640)).crop((0, 60, 360, 480)); img.paste(ph, (220, 640)); d = ImageDraw.Draw(img); d.rounded_rectangle([350, 580, 390, 680], 14, outline=(170, 178, 180), width=8)
    k = 1 if e > .55 else 0
    if k: st = Image.new("RGBA", (720, 220), (0, 0, 0, 0)); q = ImageDraw.Draw(st); q.rounded_rectangle([8, 8, 712, 212], 18, outline=(186, 26, 24, 235), width=14); q.text((360, 110), "DANGER", font=police(130), fill=(186, 26, 24, 235), anchor="mm"); st = st.rotate(14, Image.BICUBIC, expand=True); z = 1 + .6 * (1 - ease((e - .55) / .12)); st = st.resize((int(st.width * z), int(st.height * z))); img.paste(st, (560 - st.width // 2, 1330 - st.height // 2), st)
    k = ease(e / .30)
    if k < 1: o = fond("bureau"); mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon([(128, 330), (420, 320), (450, 260), (700, 252), (730, 314), (962, 306), (978, 1640), (148, 1660)], fill=255); an = 14 * (1 - k); o.paste(img.rotate(an, Image.BICUBIC), (int(260 * (1 - k)), int(-1900 * (1 - k))), mk.rotate(an, Image.BICUBIC)); return o      # le dossier est jeté sur la table
    return img
def v_couture(t, e, u):            # le masque est cousu à la peau : impossible à enlever
    v_oeil(t, 0, 0) if "os" not in M._dec else None; img = M._dec["os"].copy(); lum(d=(-.5, -.8)); ims, d, P = calque(0, 0, W, H, 1.5, ROBE); tr = 34 * abs(math.sin(e * 5)) * (1 if e > .3 else 0); ed_ = [(620 + 40 * math.sin(y * .006) - (tr * math.exp(-((y - 900) / 260) ** 2)), y) for y in range(0, H + 1, 60)]; d.polygon([P(x, y) for x, y in ed_] + [P(W, H), P(W, 0)], fill=(178, 150, 138)); d.polygon([P(x + 330, y) for x, y in ed_] + [P(W, H), P(W, 0)], fill=shade_of(ROBE, .2)); r = np.random.default_rng(2)
    for _ in range(160): x, y = r.uniform(660, 940), r.uniform(0, H); d.line([P(x, y), P(x + r.uniform(-20, 20), y + r.uniform(10, 60))], fill=(146, 112, 104), width=4)
    d.line([P(x, y) for x, y in ed_], fill=(110, 62, 58), width=26, joint="curve")
    for i in range(1, len(ed_) - 1, 2): x, y = ed_[i]; d.line([P(x - 66, y - 20), P(x + 66, y + 22)], fill=(40, 28, 26), width=17); d.line([P(x - 60, y - 24), P(x + 60, y + 14)], fill=(120, 96, 80), width=5); [d.ellipse([*P(x + s_ * 66 - 13, y + s_ * 21 - 13), *P(x + s_ * 66 + 13, y + s_ * 21 + 13)], fill=(70, 34, 32)) for s_ in (-1, 1)]
    relief(img, ims, 0, 0, 900, 1.5); px = 560 - tr; tw, d, P = calque(0, 700, 700, 1300, 1.5); [d.polygon([P(-20, 980 + s_ * 70), P(-20, 1030 + s_ * 70), P(px, 905 + s_ * 8), P(px - 10, 890 + s_ * 8)], fill=(190, 202, 206)) for s_ in (-1, 1)]; [d.line([P(-20, 988 + s_ * 70), P(px - 10, 892 + s_ * 8)], fill=(250, 254, 254), width=6) for s_ in (-1, 1)]; relief(img, tw, 0, 700, 600, 1.5); motes(img, t, (0, 0, W, H), (226, 240, 236), 70); return img
def v_coeur(t, e, u):              # le cœur bat… puis s'arrête et noircit
    img = assombrir(fond("radio").crop((214, 304, 866, 1436)).resize((W, H), Image.BICUBIC), .1); stop = .50; b = (abs(math.sin(e * 7)) ** 6) * (1 if u < stop else 0); k = ease((u - stop) / .3); d = ImageDraw.Draw(img); [d.arc([120 - z * 6, 260 + z * 170, 960 + z * 6, 620 + z * 170], 200, 340, fill=(96, 150, 176), width=30) for z in range(7)]; d.rounded_rectangle([505, 120, 575, 1800], 30, fill=(104, 160, 186)); lum(d=(-.5, -.7)); q = 330 * (1 + .10 * b); X, Y = 560, 930; ims, d, P = calque(100, 400, 1000, 1500, 1.5); col = mixc((190, 40, 48), (42, 34, 40), k)
    limb(d, [P(X - 40, Y - 220), P(X - 60, Y - 420), P(X + 60, Y - 470), P(X + 150, Y - 330)], 130, shade_of(col, .15)); limb(d, [P(X + 90, Y - 200), P(X + 60, Y - 400)], 100, mixc((80, 90, 160), (40, 40, 50), k)); d.polygon([P(X + q * .92 * math.cos(a) * (1 - .12 * math.sin(a)) - 60 * math.sin(a) * (math.sin(a) > 0), Y + q * 1.12 * math.sin(a) + (30 if math.sin(a) > .9 else 0)) for a in np.linspace(0, 6.28, 60)], fill=col); d.pieslice([*P(X - q * .95, Y - q * 1.1), *P(X + q * .25, Y + q * .3)], 150, 330, fill=light_of(col, .12))
    for pts in (((40, -250), (10, -60), (-60, 120), (-70, 290)), ((10, -60), (120, 40), (150, 180)), ((-10, 0), (-170, 60), (-200, 170)), ((90, 20), (210, -20))): d.line([P(X + a, Y + b_) for a, b_ in pts], fill=mixc((236, 120, 110), (20, 16, 20), k), width=20, joint="curve"); d.line([P(X + a + 5, Y + b_) for a, b_ in pts], fill=shade_of(col, .4), width=6, joint="curve")
    if k > 0: r = np.random.default_rng(3); [d.line([P(X + math.cos(a) * z * k, Y + math.sin(a) * z * k + 14 * math.sin(z)) for z in range(0, int(300), 30)], fill=(8, 6, 10), width=9, joint="curve") for a in r.uniform(0, 6.28, 9)]
    relief(img, ims, 100, 400, 900, 1.5); lueur(img, X, Y, 480, (255, 70, 60), .5 * b); return img
def v_miroir(t, e, u):             # il se regarde dans un miroir fendu
    img = assombrir(fond("etude").crop((0, 0, W, 860)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(8)), .25); lumiere(d=(.5, -.6), rim=(255, 206, 130), sh=(20, 12, 20), cast=.4); ims, d, P = calque(200, 200, 1000, 1500, 1.5); d.ellipse([*P(250, 240), *P(950, 1420)], fill=(96, 62, 36)); d.ellipse([*P(270, 258), *P(930, 1400)], fill=(170, 122, 62)); [d.ellipse([*P(600 + 335 * math.cos(a) - 24, 830 + 572 * math.sin(a) - 24), *P(600 + 335 * math.cos(a) + 24, 830 + 572 * math.sin(a) + 24)], fill=(206, 160, 90)) for a in np.arange(0, 6.2, .314)]; relief(img, ims, 200, 200, 900, 1.5)
    r_ = assombrir(fond("etude"), .15); medecin(r_, 600, 2260, 1650, 1 if u < .55 else -1, yeux=.3 + .4 * ease((u - .5) / .2)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([310, 300, 890, 1360], fill=255); img.paste(Image.blend(r_, Image.new("RGB", (W, H), (190, 210, 210)), .08), (0, 0), m); d = ImageDraw.Draw(img); [d.line(p, fill=(232, 240, 240), width=w, joint="curve") for p, w in (([(700, 360), (640, 560), (700, 700), (610, 900), (640, 1200)], 5), ([(700, 700), (850, 780)], 4), ([(640, 560), (420, 640), (340, 780)], 4), ([(610, 900), (400, 1060)], 3))]; dos_medecin(img, 180, 2300, 1500, t); lueur(img, 990, 1500, 380, (255, 170, 80), .5 + .06 * math.sin(t * 12)); motes(img, t, (0, 0, W, H), (255, 214, 150), 90); return img
def v_village(t, e, u):            # la peste, gravure ancienne qui prend vie
    img = fond("village"); lumiere(ks=0, kr=0, cast=0); m = Image.new("RGB", (W, H), (255, 255, 255)); medecin(m, 230 + 420 * u, 1660, 760, 1, pas=t * 6, aR=(50, 60), sac=True); g = m.convert("L"); a = g.point(lambda v: 0 if v > 250 else 255); img.paste(Image.merge("RGB", [g.point(lambda v, z=z: int(24 + v * z)) for z in (.75, .62, .48)]), (0, 0), a); d = ImageDraw.Draw(img); s_ = np.random.default_rng(3)
    for i in range(7): x, y = 640 + i * 60 + 30 * math.sin(t * 1.3 + i), 420 + (i % 3) * 90 + 26 * math.sin(t * 2 + i * 2); w = 30 * math.sin(t * 9 + i); d.line([(x - 42, y - w), (x, y), (x + 42, y - w)], fill=(40, 30, 26), width=9, joint="curve")
    for i in range(6): x = 620 + i * 74 + (t * 110) % 74; y = 1760 + 12 * math.sin(i * 2); d.ellipse([x - 28, y - 14, x + 24, y + 14], fill=(44, 34, 30)); d.line([(x - 26, y), (x - 60, y - 12 + 8 * math.sin(t * 9 + i))], fill=(44, 34, 30), width=5)
    fog(img, 1150, t, 60, .45, (120, 160, 70)); return img
def v_outils(t, e, u):             # la main gantée choisit un scalpel
    img = fond("bureau").filter(ImageFilter.GaussianBlur(2)); lum(d=(-.4, -.8)); ims, d, P = calque(60, 460, 1020, 1640, 1.5); d.rounded_rectangle([*P(100, 560), *P(980, 1560)], radius=70, fill=(120, 132, 136)); d.rounded_rectangle([*P(130, 590), *P(950, 1530)], radius=54, fill=(164, 176, 180)); [d.line([P(150, 640 + i * 90), P(930, 600 + i * 90)], fill=(178, 190, 194), width=5) for i in range(10)]; k = ease((u - .45) / .4)
    for i, x in enumerate((230, 390, 550, 710, 860)):
        dy = -330 * k if i == 2 else 0; y0, y1 = 690 + dy, 1430 + dy; [d.line([P(x + 16, y0 + 20), P(x + 16, y1 + 16)], fill=(98, 108, 112), width=26)]
        if i == 1: [d.ellipse([*P(x + s_ * 42 - 36, y1 - 90), *P(x + s_ * 42 + 36, y1)], outline=(216, 226, 230), width=20) for s_ in (-1, 1)]; [d.line([P(x + s_ * 34, y1 - 80), P(x - s_ * 12, y0)], fill=(226, 236, 240), width=22) for s_ in (-1, 1)]
        elif i == 3: d.polygon([P(x - 44, y0), P(x + 44, y0), P(x + 44, y0 + 440), P(x - 44, y0 + 440)], fill=(222, 232, 236)); [d.polygon([P(x - 44, y0 + z * 27), P(x - 64, y0 + 13 + z * 27), P(x - 44, y0 + 27 + z * 27)], fill=(222, 232, 236)) for z in range(16)]; d.rounded_rectangle([*P(x - 40, y0 + 440), *P(x + 40, y1)], radius=30, fill=(104, 66, 44))
        else: d.rounded_rectangle([*P(x - 15, y0 + 210), *P(x + 15, y1)], radius=14, fill=(206, 216, 220)); d.polygon([P(x - 15, y0 + 210), P(x + 24, y0 + 210), P(x + 20, y0 + 90), P(x - 12, y0)], fill=(240, 248, 250)); d.line([P(x - 10, y0 + 20), P(x - 11, y0 + 210)], fill=(255, 255, 255), width=5)
    relief(img, ims, 60, 460, 900, 1.5); gant(img, 640 + 260 * (1 - ease(u / .4)), 1480 - 330 * k + 160 * (1 - ease(u / .4)), 135, math.pi * 1.28, t); lueur(img, 548, 760 - 330 * k, 150, (240, 252, 255), .9 * math.sin(math.pi * k)); return img
def v_morgue(t, e, u):             # sous le drap, un orteil bouge… puis le corps s'assoit
    img = fond("morgue"); lum(d=(0, -1)); k = ease((u - .58) / .22); ims, d, P = calque(0, 500, W, 1800, 1.5); d.rectangle([*P(40, 1300), *P(1040, 1346)], fill=(150, 162, 166)); d.line([P(40, 1304), P(1040, 1304)], fill=(232, 240, 242), width=7); [d.rectangle([*P(x, 1346), *P(x + 30, 1700)], fill=(92, 102, 106)) for x in (120, 930)]; sh = (206, 214, 212); a = 1.35 * k; tx, ty = 640 + 330 * math.cos(a), 1240 - 330 * math.sin(a); w = [(330, 1310), (330, 1150), (460, 1130), (640, 1110 - 40 * k), (tx - 90 * math.sin(a), ty - 80 * math.cos(a) - 60), (tx + 50, ty - 110 * (1 - k * .3)), (tx + 100, ty + 30), (760 + 60 * (1 - k), 1310)]; d.polygon([P(*p) for p in w], fill=sh); d.ellipse([*P(tx - 90, ty - 130), *P(tx + 100, ty + 60)], fill=sh); d.rectangle([*P(330, 1230), *P(860, 1400)], fill=sh)
    for i in range(14): x = 340 + i * 38; d.line([P(x, (1190 if i < 8 else 1250) + 30 * math.sin(i)), P(x - 8, 1398)], fill=shade_of(sh, .28), width=8); d.line([P(x + 9, 1210 if i < 8 else 1280), P(x + 2, 1398)], fill=light_of(sh, .5), width=4)
    if k > .3: [d.line([P(tx + z, ty - 90 + abs(z)), P(tx + z * 1.3 - 6, ty + 90)], fill=shade_of(sh, .22), width=7) for z in (-60, -28, 12, 48)]; limb(d, [P(tx - 60, ty + 150), P(tx - 190, ty + 170 - 30 * k), P(tx - 250, ty + 60 - 40 * k)], 62, (186, 196, 182)); hand(d, P(tx - 256, ty + 50 - 40 * k), P(tx - 190, ty + 170), 1000, (196, 206, 192), 1.2)
    for s_, y in ((0, 1210), (1, 1262)):
        d.rounded_rectangle([*P(190, y - 40), *P(350, y + 34)], radius=50, fill=(196, 204, 190))
        for z in range(5): f_ = 16 * math.sin(t * 22 + z) if z == 0 and .25 < u < .55 else 0; d.ellipse([*P(172 - 6 * (z == 0) + f_, y - 58 + z * 21), *P(222 + f_, y - 34 + z * 21 + 6 * (z == 0))], fill=(206, 214, 200), outline=(130, 136, 124), width=4)
    d.line([P(206, 1176), P(150, 1060)], fill=(120, 96, 70), width=5); d.polygon([P(80, 960), P(210, 950), P(218, 1060), P(88, 1072)], fill=(228, 214, 172)); d.text(P(148, 1012), "049-2", font=police(48), fill=(120, 26, 24), anchor="mm"); relief(img, ims, 0, 500, 900, 1.5); fog(img, 1560, t, 40, .45); motes(img, t, (0, 0, W, H), (226, 240, 236), 80); return img
def v_vitre(t, e, u):              # les mains des morts contre la vitre
    img = assombrir(fond("couloir").filter(ImageFilter.GaussianBlur(6)), .45); lum(d=(0, -1))
    for z, (x, tn) in enumerate(((250, 'garde'), (830, 'blouse'), (540, 'combi'))): perso(img, x + 16 * math.sin(t * 2 + z * 2), 2350 + 30 * z, 1700, tn, col=(176, 190, 180), expr="mort", hair=(60, 56, 52), tilt=.2 * math.sin(t * 1.7 + z), hands=True, dead=True)
    fog(img, 700, t, 40, .5); ims, d, P = calque(0, 0, W, H, 1.5, (170, 184, 174))
    for i, (x, y, q) in enumerate(((190, 860, 150), (880, 780, 160), (420, 1480, 140), (760, 1420, 150))):
        z = min(1, max(0, (e - i * .28) / .1));
        if not z: continue
        y += 40 * max(0, e - i * .28 - .3) * .5; c = (184, 198, 186); d.ellipse([*P(x - q * .52, y - q * .5), *P(x + q * .52, y + q * .62)], fill=c); limb(d, [P(x, y + q * .4), P(x + (30 if x < 540 else -30), y + q * 2.2)], q * .95, shade_of(c, .25)); [limb(d, [P(x + math.cos(a) * q * .4, y + math.sin(a) * q * .4), P(x + math.cos(a) * q * l, y + math.sin(a) * q * l)], q * .30, c) for a, l in ((-2.75 if x < 540 else -.4, 1.0), (-2.05, 1.32), (-1.7, 1.45), (-1.35, 1.40), (-1.0, 1.2))]
    relief(img, ims, 0, 0, 700, 1.5); d = ImageDraw.Draw(img); v = Image.new("L", (W, H), 0); q = ImageDraw.Draw(v); q.polygon([(120, 0), (330, 0), (60, H), (0, H), (0, 900)], fill=24); q.polygon([(430, 0), (490, 0), (230, H), (170, H)], fill=18); img.paste((220, 240, 244), (0, 0), v); [d.rectangle(b, fill=(56, 64, 68)) for b in ((0, 0, W, 90), (0, H - 90, W, H), (0, 0, 64, H), (W - 64, 0, W, H))]; [d.line([(x, 90), (x, H - 90)], fill=(40, 46, 50), width=9) for x in (360, 720)]; d.line([(64, 960), (W - 64, 960)], fill=(40, 46, 50), width=9); return img
def v_haut(t, e, u):               # vu du plafond : l'ombre du Médecin recouvre le prisonnier
    img = fond("haut"); k = ease(u); lum(d=(-.3, -.8)); mx, my = 560, 330 + 330 * k; img.paste((3, 5, 8), (0, 0), masque_flou([(mx - 200, my), (mx + 200, my), (mx + 260, my + 900), (mx - 260, my + 900)], 50, 200)); ims, d, P = calque(100, 0, 1000, 1700, 1.5); px, py = 540, 1270
    [d.ellipse([*P(px + s_ * 150 - 62, py - 50), *P(px + s_ * 150 + 62, py + 74)], fill=(206, 100, 34)) for s_ in (-1, 1)]; d.ellipse([*P(px - 190, py - 80), *P(px + 190, py + 110)], fill=(214, 104, 34)); d.ellipse([*P(px - 120, py - 118), *P(px + 120, py + 112)], fill=HAIR); [d.line([P(px, py - 6), P(px + math.cos(a) * 112, py - 4 + math.sin(a) * 108)], fill=light_of(HAIR, .18) if i % 2 else shade_of(HAIR, .4), width=5) for i, a in enumerate(np.arange(0, 6.28, .2))]; [d.ellipse([*P(px + s_ * 122 - 16, py - 24), *P(px + s_ * 122 + 16, py + 22)], fill=(214, 208, 200)) for s_ in (-1, 1)]
    q = 250; n = 26; d.polygon([P(mx + math.cos(a) * q * (1.25 + .06 * (i % 2)), my + math.sin(a) * q * (1.05 + .06 * (i % 2))) for i, a in enumerate(np.linspace(0, 6.28, n))], fill=ROBE); [d.line([P(mx, my), P(mx + math.cos(a) * q * 1.25, my + math.sin(a) * q * 1.06)], fill=shade_of(ROBE, .5) if i % 2 else light_of(ROBE, .14), width=11) for i, a in enumerate(np.arange(0, 6.28, .26))]; d.ellipse([*P(mx - 128, my - 118), *P(mx + 128, my + 140)], fill=light_of(ROBE, .08)); d.polygon([P(mx - 60, my + 96), P(mx + 60, my + 96), P(mx + 26, my + 250), P(mx, my + 370), P(mx - 26, my + 250)], fill=OS); d.polygon([P(mx, my + 100), P(mx + 60, my + 96), P(mx + 26, my + 250), P(mx, my + 370)], fill=shade_of(OS, .25)); [d.line([P(mx - 34 + z * 3, my + 150 + z * 46), P(mx + 34 - z * 3, my + 154 + z * 46)], fill=(84, 66, 50), width=8) for z in range(4)]
    for s_ in (-1, 1): g = (mx + s_ * 170, my + 330 + 120 * k); limb(d, [P(mx + s_ * 210, my + 60), P(mx + s_ * 250, my + 220), P(*g)], 96, ROBE); hand(d, P(*g), P(mx + s_ * 250, my + 220), 1700, CUIR, 1.35)
    relief(img, ims, 100, 0, 800, 1.5); motes(img, t, (0, 0, W, H), (226, 240, 236), 90); return img
def v_brancard(t, e, u):           # on lui amène un corps
    img = fond("couloir"); lum(); k = u; y = 1330 + 210 * k; h = 620 + 150 * k; ombre_sol(img, 540, y + 40, 330, 30); [perso(img, 540 + s_ * (215 + 40 * k), y, h, 'garde', walk=t * 7 + s_, expr="neutre", look=(-s_ * .1, .1)) for s_ in (-1, 1)]; w = 175 + 45 * k; yy = y - h * .30; ims, d, P = calque(200, yy - 260, 880, yy + 420, 1.5); d.polygon([P(540 - w * .8, yy - 60), P(540 + w * .8, yy - 60), P(540 + w, yy + 110), P(540 - w, yy + 110)], fill=(150, 162, 166)); d.polygon([P(540 - w * .55, yy - 120), P(540 + w * .55, yy - 120), P(540 + w * .95, yy + 130), P(540 - w * .95, yy + 130)], fill=(208, 214, 210)); d.ellipse([*P(540 - w * .42, yy - 170), *P(540 + w * .42, yy + 10)], fill=(216, 222, 218)); [d.ellipse([*P(540 + s_ * w * .34 - 34, yy + 30), *P(540 + s_ * w * .34 + 34, yy + 136)], fill=(222, 228, 224)) for s_ in (-1, 1)]; [d.line([P(540 + z * w * .13, yy - 40 + abs(z) * 14), P(540 + z * w * .15, yy + 128)], fill=(160, 170, 168), width=6) for z in range(-6, 7)]
    for s_ in (-1, 1): d.rectangle([*P(540 + s_ * w * .9 - 9, yy + 110), *P(540 + s_ * w * .9 + 9, yy + 330)], fill=(110, 122, 126)); a = t * 9; d.ellipse([*P(540 + s_ * w * .9 - 30, yy + 316), *P(540 + s_ * w * .9 + 30, yy + 376)], fill=(26, 28, 30)); d.line([P(540 + s_ * w * .9 + 22 * math.cos(a), yy + 346 + 22 * math.sin(a)), P(540 + s_ * w * .9 - 22 * math.cos(a), yy + 346 - 22 * math.sin(a))], fill=(150, 160, 164), width=6)
    relief(img, ims, 200, yy - 260, 500, 1.5); ambiance(img, t, 1250, .4); return img
def v_ecrans(t, e, u):             # la salle des caméras
    img = fond("ecrans"); lum(cast=0); vues = []
    for n, nm in enumerate(("couloir", "cellule", "porte", "infirmerie", "morgue", "ext")):
        z = fond(nm).resize((270, 480), Image.BILINEAR).convert("L"); z = Image.merge("RGB", (z.point(lambda v: int(v * .5)), z.point(lambda v: min(255, int(v * 1.15))), z.point(lambda v: int(v * .68)))); vues.append(z)
    big = fond("cellule"); medecin(big, 760, 1500, 900, -1, yeux=.6); proie(big, 300, 1600, 700, expr="inquiet", hair=(120, 84, 48)); z = big.resize((540, 960), Image.BILINEAR).convert("L"); vues[1] = Image.merge("RGB", (z.point(lambda v: int(v * .6)), z.point(lambda v: min(255, int(v * 1.4))), z.point(lambda v: int(v * .8)))); d = ImageDraw.Draw(img)
    for n in range(6):
        i, j = n % 2, n // 2; b = (74 + i * 500, 192 + j * 400, 506 + i * 500, 488 + j * 400); zz = np.random.default_rng(int(t * 20) + n).integers(0, 90, (37, 54), np.uint8); vues[n] = vues[n] if n != 3 else Image.merge("RGB", (Image.fromarray(zz // 3).resize((270, 480)), Image.fromarray(zz * 2).resize((270, 480)), Image.fromarray(zz).resize((270, 480)))); boite_vue(img, b, vues[n]); [d.line([(b[0], y), (b[2], y)], fill=(8, 14, 10), width=1) for y in range(b[1], b[3], 6)]; y = b[1] + int((t * 160 + n * 90) % 290); d.line([(b[0], y), (b[2], y)], fill=(120, 200, 150), width=3)
    if int(e * 5) % 2 == 0: d.rounded_rectangle([556, 176, 1024, 504], 20, outline=(255, 60, 48), width=12)
    lum(d=(0, -1)); perso(img, 420, 2230, 1050, 'garde', back=True); return img
def v_sortie(t, e, u):             # de dos, il marche vers la sortie : vivant… pour l'instant
    img = fond("couloir"); lueur(img, 540, 760, 520, (240, 255, 246), .8); lum(d=(0, -1), rim=(236, 255, 246)); k = u; y = 1640 - 260 * k; ombre_sol(img, 540, y, 170 - 50 * k, 22); perso(img, 540, y, 860 - 250 * k, 'combi', back=True, walk=t * 7.5, hair=(120, 84, 48)); ambiance(img, t, 1300, .3)
    if u > .55: q = ease((u - .55) / .3); gant(img, 1190 - 210 * q, 1080, 170, math.pi * 1.04, t)
    return img
def v_iris(t, e, u):               # très gros plan de son œil : le masque dedans
    img = Image.new("RGB", (W, H), (226, 220, 212)); lum(d=(-.4, -.8)); ims, d, P = calque(0, 0, W, H, 1.2, (226, 220, 212)); d.rectangle([0, 0, *P(W, H)], fill=(228, 222, 214)); r = np.random.default_rng(2); [d.line([P(x, y), P(x + r.uniform(-60, 60), y + r.uniform(-14, 14))], fill=(206, 196, 188), width=4) for x, y in zip(r.uniform(0, W, 120), r.uniform(0, H, 120))]; tr = 6 * math.sin(t * 34); X, Y = 540 + tr, 900; d.ellipse([*P(60, 560), *P(1020, 1260)], fill=(188, 172, 166)); d.ellipse([*P(90, 590), *P(990, 1220)], fill=(250, 250, 246)); [d.line([P(110 + z * 6, 900 + 20 * z), P(220 + z * 10, 890 + 24 * z), P(290 + 9 * z, 910 + 18 * z)], fill=(206, 96, 90), width=4, joint="curve") for z in range(-6, 8)]; [d.line([P(970 - z * 5, 900 + 20 * z), P(870 - z * 8, 900 + 22 * z), P(800, 905 + 16 * z)], fill=(206, 96, 90), width=4, joint="curve") for z in range(-6, 8)]
    d.ellipse([*P(X - 270, Y - 270), *P(X + 270, Y + 270)], fill=(48, 34, 26)); d.ellipse([*P(X - 256, Y - 256), *P(X + 256, Y + 256)], fill=(116, 78, 46)); [d.line([P(X + math.cos(a) * 130, Y + math.sin(a) * 130), P(X + math.cos(a) * 246, Y + math.sin(a) * 246)], fill=(150, 106, 62) if i % 2 else (84, 54, 32), width=7) for i, a in enumerate(np.arange(0, 6.28, .11))]; pr = 190 - 40 * ease(u * 2); d.ellipse([*P(X - pr, Y - pr), *P(X + pr, Y + pr)], fill=(8, 8, 10))
    d.pieslice([*P(40, 470), *P(1040, 1330)], 180, 360, fill=None); [d.line([P(110 + z * 72, 912 - 350 * math.sqrt(max(0, 1 - ((110 + z * 72 - 540) / 482) ** 2))), P(60 + z * 80, 800 - 350 * math.sqrt(max(0, 1 - ((110 + z * 72 - 540) / 500) ** 2)))], fill=(40, 30, 26), width=17) for z in range(13)]; relief(img, ims, 0, 0, 900, 1.2); z = Image.new("RGB", (W, H), (8, 9, 11)); lum(); medecin(z, 560, 2500, 2000, -1, yeux=.7); z = z.resize((405, 720)).crop((20, 150, 380, 510)); m = Image.new("L", (360, 360), 0); ImageDraw.Draw(m).ellipse([180 - pr, 180 - pr, 180 + pr, 180 + pr], fill=235); img.paste(z, (int(X - 180), int(Y - 180)), m.filter(ImageFilter.GaussianBlur(3))); d = ImageDraw.Draw(img); d.ellipse([X - 150, Y - 190, X - 84, Y - 124], fill=(255, 255, 255)); sy = 1240 + (t * 260) % 560; d.ellipse([300, sy, 344, sy + 64], fill=(168, 206, 224)); d.ellipse([310, sy + 8, 324, sy + 26], fill=(250, 254, 255)); return img
def v_judas(t, e, u):              # il est derrière ta porte, vu par le judas
    z = fond("judas"); lum(rim=(255, 220, 170)); k = ease((u - .35) / .3); medecin(z, 540, 1900 + 1000 * k, 1350 + 1150 * k, -1, pas=t * 4, tete=.40 * math.sin(max(0, u - .55) * 7), yeux=.4 + .5 * k); a = np.asarray(z); yy, xx = np.mgrid[0:H:2, 0:W:2]; dx, dy = (xx - 540) / 470., (yy - 900) / 470.; r = np.sqrt(dx * dx + dy * dy); f = .62 + .75 * r * r; sx, sy = (540 + dx * f * 640).clip(0, W - 1).astype(int), (900 + dy * f * 640).clip(0, H - 1).astype(int); o = a[sy, sx].astype(np.float32) * np.clip((1.02 - r) * 5, 0, 1)[..., None]; img = Image.fromarray(o.astype(np.uint8)).resize((W, H), Image.BICUBIC); d = ImageDraw.Draw(img); d.ellipse([58, 418, 1022, 1382], outline=(120, 90, 50), width=26); d.arc([62, 422, 1018, 1378], 200, 290, fill=(226, 184, 108), width=9); v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([210, 540, 420, 690], fill=70); img.paste((255, 255, 255), (0, 0), v.filter(ImageFilter.GaussianBlur(16))); return img
def v_tend(t, e, u):               # A : il tend la sacoche
    img = cellule(t, .22, False).filter(ImageFilter.GaussianBlur(4)); lum(); medecin(img, 800, 1960, 1500, -1, yeux=.6, aL=(46 + 12 * ease(u), 40)); k = ease(u * 1.5); o = proie(img, 210, 2250, 1420, expr="inquiet", look=(.16, -.08), aR=(40 + 25 * k, 62 + 14 * k)); poser_sac(img, o[1][0] + 40, o[1][1] + 330 - 40 * k, 190); motes(img, t, (0, 0, W, H), (226, 240, 236), 80); return img
def v_court(t, e, u):              # B : il court, le Médecin derrière
    img = fond("couloir"); lum(); a = abs(math.sin(t * 9)); medecin(img, 660 + 20 * math.sin(t * 3), 1330 + 90 * u, 640 + 210 * u, -1, yeux=.9, aL=(70, 100), aR=(70, 100)); ambiance(img, t, 1100, .4); ombre_sol(img, 430, 1790, 230, 28); proie(img, 430 + 20 * math.sin(t * 9), 1780 - 60 * a, 1050, walk=t * 13, expr="peur", aL=(50 + 60 * math.sin(t * 9), 120), aR=(50 - 60 * math.sin(t * 9), 120), tilt=.08 * math.sin(t * 9)); return cam(img, t, 1.05, (520, 900), shake=9)
def v_masque(t, e, u):             # décompte : le masque avance dans le noir
    img = assombrir(fond("cellule").filter(ImageFilter.GaussianBlur(14)), .72); lum(1.2, d=(-.7, -.6)); medecin(img, 620, 2700 + 260 * u, 2100 + 700 * u, -1, ombre=.25, yeux=.4 + .5 * abs(math.sin(t * 3))); fog(img, 1250, t, 40, .4); return img
def v_tiroir(t, e, u):             # les dossiers du prochain épisode
    img = fond("tiroir"); lum(d=(-.3, -.9), rim=(255, 220, 170)); ims, d, P = calque(100, 300, 980, 1100, 1.5); n = ("096", "106", "682", "035", "939", "???")
    for i, s_ in enumerate(n): up = 150 * ease((u * 7 - i) / .8) * (1 if i == 5 else (1 - ease((u * 7 - i - 1.1) / .6))); x = 150 + i * 30; y = 640 + i * 74 - up; c = ((196, 158, 96), (206, 170, 108))[i % 2]; d.polygon([P(x + 20 + (i % 3) * 180, y), P(x + 30 + (i % 3) * 180, y - 62), P(x + 220 + (i % 3) * 180, y - 62), P(x + 232 + (i % 3) * 180, y)], fill=c); d.polygon([P(x, y), P(x + 640, y), P(x + 640, 1100), P(x, 1100)], fill=c); d.line([P(x, y), P(x + 640, y)], fill=light_of(c, .5), width=6); d.text(P(x + 125 + (i % 3) * 180, y - 30), "SCP-" + s_, font=police(46), fill=(140, 26, 24) if i == 5 else (50, 40, 34), anchor="mm")
    relief(img, ims, 100, 300, 800, 1.5); gant(img, 960 - 60 * math.sin(u * 3), 560 + 190 * u, 120, math.pi * 1.05, t); motes(img, t, (0, 0, W, H), (255, 220, 170), 80); return img

def v_trappe(t, e, u):             # la trappe de la porte s'ouvre : deux verres brillent dans le noir
    img = Image.new("RGB", (W, H), (5, 7, 9)); lum(1.3, d=(-.7, -.5)); medecin(img, 590, 2900, 2300, -1, ombre=.35, yeux=.5 + .5 * ease(u * 2)); fog(img, 1000, t, 40, .4); k = ease(u / .35)
    if "trp" not in M._dec: c = Cv(); beton(c, 0, 0, W, H, (88, 100, 104), 81); [c.e((x - 17, y - 17, x + 17, y + 17), (50, 58, 62)) or c.e((x - 14, y - 16, x + 12, y + 10), (170, 184, 188)) for y in (560, 1210) for x in range(90, W, 150)]; c.rr((90, 610, 990, 1160), 16, (44, 52, 56)); c.rr((104, 622, 976, 1146), 12, (120, 132, 136)); c.r((140, 660, 940, 1110), (10, 12, 14)); c.d.text((1080, 2760), "NE PAS OUVRIR", font=police(110), fill=(170, 34, 28), anchor="mm"); c.light([(540, 560, 620, 760, FROID, 1.0)], (.22, .26, .29)); c.noise(4, 5); M._dec["trp"] = c.out()
    o = M._dec["trp"].copy(); b = (140, 660, 940, 1110); o.paste(img.crop(b), b[:2]); x = int(800 * k)
    if x < 796: v = M._dec["trp"].crop((140, 1230, 940 - x, 1680)); o.paste(assombrir(v, .15), (140 + x, 660)); ImageDraw.Draw(o).line([(140 + x, 660), (140 + x, 1110)], fill=(190, 204, 208), width=8)
    d = ImageDraw.Draw(o); [d.rectangle([x, 660, x + 26, 1110], fill=(70, 80, 84)) or d.line([(x + 5, 660), (x + 5, 1110)], fill=(170, 184, 188), width=5) for x in (330, 727)]; motes(o, t, (0, 0, W, H), (226, 240, 236), 60); return o
def v_conseil(t, e, u):            # ceux qui décident : des ombres autour d'une table, le Médecin à l'écran
    if "csl" not in M._dec: c = Cv(); beton(c, 0, 0, W, H, (44, 50, 56), 83); c.rr((130, 230, 950, 1010), 14, (24, 28, 32)); c.p([(230, 1330), (850, 1330), (1180, H), (-100, H)], (58, 42, 36)); c.l([(230, 1330), (850, 1330)], 6, (150, 112, 86)); c.light([(540, 720, 620, 620, FROID, 1.0), (540, 1500, 500, 300, FROID, .5)], (.16, .18, .22)); c.noise(4, 5); M._dec["csl"] = c.out()
    img = M._dec["csl"].copy(); z = fond("cellule").copy(); lum(); medecin(z, 540, 1560, 1150, -1, yeux=.6 + .3 * math.sin(t * 2)); z = z.crop((90, 250, 990, 1100)); boite_vue(img, (150, 250, 930, 990), z); faisceau(img, (540, 1300, 1290), (170, 910, 960), (190, 226, 240), .16, 26); d = ImageDraw.Draw(img); d.text((540, 940), "SCP-049", font=police(58), fill=(236, 240, 238), anchor="mm")
    lay = Image.new("L", (W, H), 0); q = ImageDraw.Draw(lay)
    for i, (x, y, h) in enumerate(((190, 1360, 250), (890, 1360, 250), (120, 1640, 380), (960, 1640, 380), (540, 1960, 520))): dx = 5 * math.sin(t * 1.4 + i * 2); q.ellipse([x + dx - h * .26, y - h, x + dx + h * .26, y - h * .38], fill=255); q.rounded_rectangle([x - h * .5, y - h * .42, x + h * .5, y + h * .9], int(h * .3), fill=255); kv = ease((e - .15 - .12 * i) / .20); (q.line([(x + dx + h * .36 * (1 if x < 700 else -1), y), (x + dx + h * .44 * (1 if x < 700 else -1), y - h * 1.05 * kv)], fill=255, width=int(h * .17)), q.ellipse([x + dx + h * .44 * (1 if x < 700 else -1) - h * .12, y - h * 1.05 * kv - h * .14, x + dx + h * .44 * (1 if x < 700 else -1) + h * .12, y - h * 1.05 * kv + h * .10], fill=255)) if kv > .3 else None      # ils votent
    e_ = ImageChops.subtract(lay, ImageChops.offset(lay, 0, 9)); img.paste((9, 11, 15), (0, 0), lay); img.paste((120, 160, 176), (0, 0), e_.filter(ImageFilter.GaussianBlur(2))); motes(img, t, (0, 0, W, H), (190, 220, 230), 90); return img
def v_technicien(t, e, u):         # le garde voit son écran sauter
    img = assombrir(fond("couloir").filter(ImageFilter.GaussianBlur(14)), .6); lumiere(d=(0, 1), rim=(120, 255, 170), sh=(4, 14, 12), cast=.35); perso(img, 540 + 7 * math.sin(t * 31), 2560 - 40 * u, 1900 + 200 * u, 'garde', expr="peur", look=(.10 * math.sin(t * 9), .12)); f = np.random.default_rng(int(t * 14)).uniform(.25, 1); lueur(img, 540, 1880, 900, (90, 255, 150), .55 * f); return assombrir(img, .30 * (1 - f))
def v_sac_tombe(t, e, u):          # dans le noir, la sacoche tombe
    img = fond("cellule").crop((200, 1100, 740, 1920)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)); lum(d=(-.4, -.8)); k = min(1, e / .22); y = 500 + 800 * k * k - (70 * abs(math.sin((e - .22) * 13)) * math.exp(-(e - .22) * 7) if e > .22 else 0); ims, d, P = calque(100, y - 380, 980, y + 560); q = P(540, y); sacoche_petite(ims, q[0], q[1] - 120, 900); ombre_sol(img, 540, 1606, 380, 44, .85); relief(img, ims.rotate(9 * (1 - k) + 3, Image.BICUBIC), 100, y - 380, 700); fog(img, 1480, t, 50, .5); f = np.random.default_rng(int(t * 11)).uniform(0, 1); return assombrir(img, .0 if f > .3 else .5)

B = None        # B = le plan d'origine de la phrase
SHOTS = {       # phrase -> [(moment, plan)] : de vraies images différentes, toutes les 1 à 2 s (réglé pour la version de 1 min 14)
 0: [(0, B), (.36, v_pieds), (.68, v_trappe)],
 1: [(0, v_fleur), (.55, B)],
 2: [(0, v_ext), (.52, B)],
 4: [(0, B), (.55, v_oeil)],
 5: [(0, B), (.62, v_couture)],
 6: [(0, B)],
 7: [(0, v_epaule), ("dit", B)],
 8: [(0, v_epaule_bras), (.48, B)],
 9: [(0, B), (.50, v_dossier)],
 11: [(0, B), (.46, v_coeur), (.74, B)],
 12: [(0, B), (.46, v_miroir)],
 13: [(0, B), (.24, v_village), ("dit", v_oeil)],
 14: [(0, v_outils), (.32, B), (.56, v_morgue)],
 15: [(0, B), (.50, v_vitre)],
 16: [(0, B), (.45, v_conseil)],
 17: [(0, v_conseil), (.44, v_brancard)],
 18: [(0, v_haut), (.50, B)],
 19: [(0, v_ecrans), (.42, B)],
 20: [(0, v_sortie), ("dit", B)],
 21: [(0, v_technicien), (.62, B)],
 23: [(0, B), (.28, v_iris), ("dit", B)],
 24: [(0, v_judas), (.52, B)],
 25: [(0, v_haut), (.17, v_tend), (.38, v_court), (.66, v_masque)],     # le choix A / B
 26: [(0, v_tiroir)],                                                   # appel à commenter
}
PLAN_CHOIX = 25
CHOIX_ANIME = True
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
PARLANTS = (7, 13, 20, 23)     # plans où il parle
CAMERA = {   # (moment, zoom, x, y, genre)
 "v_pieds": [(0, 1.02, 540, 1000, "c"), (.5, 1.25, 400, 1250, "c")], "v_fleur": [(0, 1.05, 540, 1000, "c"), (.42, 1.45, 520, 950, "choc")], "v_dossier": [(0, 1.04, 540, 900, "c"), (.45, 1.18, 540, 1000, "z")],
 "v_iris": [(0, 1.18, 540, 900, "c"), (.5, 1.5, 540, 900, "z")], "v_oeil": [(0, 1.05, 540, 900, "c"), (.55, 1.3, 540, 860, "z")], "v_epaule": [(0, 1.05, 540, 960, "c"), (.55, 1.4, 390, 1050, "z")], "v_haut": [(0, 1.05, 540, 880, "c"), (.5, 1.3, 540, 960, "z")],
 "v_vitre": [(0, 1.03, 540, 960, "choc")], "v_morgue": [(0, 1.5, 330, 1200, "c"), (.55, 1.05, 540, 1050, "choc")], "v_coeur": [(0, 1.05, 540, 940, "c"), (.5, 1.25, 560, 940, "choc")], "v_ecrans": [(0, 1.02, 540, 900, "c"), (.5, 1.7, 790, 420, "z")], "v_judas": [(0, 1.03, 540, 900, "c"), (.4, 1.1, 540, 900, "choc")],
 0: [(0, 1, 540, 960, "c"), (.30, 1.5, 444, 860, "z"), (.55, 1.8, 280, 1500, "c"), (.80, 1.05, 500, 900, "c")],
 1: [(0, 1, 540, 960, "c"), (.22, 1.5, 540, 1050, "z"), (.44, 1, 540, 960, "c"), (.70, 1.06, 540, 960, "choc")],
 2: [(0, 1, 540, 960, "c"), (.45, 1.5, 540, 620, "z")],
 3: [(0, 1, 540, 1000, "c"), (.30, 1.7, 480, 850, "c"), (.62, 1.7, 780, 900, "z")],
 4: [(0, 1, 540, 960, "c"), (.45, 1.6, 830, 700, "z"), (.80, 2.0, 840, 620, "c")],
 5: [(0, 1.05, 560, 900, "c"), (.34, 1.6, 600, 700, "z"), (.68, 1.45, 330, 860, "c")],
 6: [(0, 1, 540, 960, "c"), (.40, 1.12, 620, 960, "c"), (.74, 1.35, 700, 900, "choc")],
 7: [(0, 1, 540, 960, "c"), (.30, 1.6, 270, 1180, "z"), ("dit", 1.75, 740, 680, "choc")],
 8: [(0, 1, 540, 960, "c"), (.40, 1.45, 440, 900, "z"), (.72, 1.35, 700, 1050, "c")],
 9: [(0, 1, 540, 960, "choc"), (.38, 1.7, 560, 640, "z"), (.70, 1.08, 540, 860, "c")],
 10: [(0, 1, 540, 960, "c"), (.35, 1.7, 540, 620, "z"), (.72, 1.45, 850, 1450, "c")],
 11: [(0, 1, 540, 960, "c"), (.20, 1.35, 720, 1080, "z"), (.33, 1.4, 740, 1060, "choc"), (.46, 1.55, 540, 380, "c"), (.64, 1.05, 540, 1100, "choc")],
 12: [(0, 1, 540, 960, "c"), (.35, 1.6, 540, 620, "z"), (.70, 1.5, 800, 1220, "c")],
 13: [(0, 1, 540, 960, "c"), (.30, 1.5, 540, 1000, "z"), ("dit", 1.25, 540, 960, "choc")],
 14: [(0, 1, 540, 960, "c"), (.34, 1.35, 420, 800, "z"), (.60, 1.35, 780, 1040, "choc")],
 15: [(0, 1, 540, 960, "c"), (.35, 1.6, 720, 960, "c"), (.68, 1.1, 540, 1000, "z")],
 16: [(0, 1, 540, 960, "c"), (.45, 1.5, 540, 720, "z")],
 17: [(0, 1, 540, 960, "c"), (.30, 1.6, 720, 700, "z"), (.66, 1.7, 580, 1380, "c")],
 18: [(0, 1, 540, 960, "c"), (.45, 1.5, 430, 1000, "z"), (.78, 1.0, 540, 900, "c")],
 19: [(0, 1, 540, 960, "c"), (.50, 1.12, 500, 1040, "c")],
 20: [(0, 1, 540, 960, "c"), (.35, 1.4, 360, 1100, "c"), ("dit", 1.7, 780, 760, "choc")],
 21: [(0, 1, 540, 960, "c")],
 22: [(0, 1, 540, 960, "c"), (.14, 1.05, 540, 960, "choc"), (.62, 1.55, 540, 820, "choc")],
 23: [(0, 1, 540, 960, "c"), (.34, 1.4, 460, 860, "z"), ("dit", 1.6, 800, 560, "choc")],
 24: [(0, 1, 540, 960, "c"), (.40, 1.5, 540, 820, "z"), (.74, 2.1, 530, 760, "c")],
}
ICONES = {"A": (3, .5), "B": (2, .75)}     # cartes du choix : plan et moment
