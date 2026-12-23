# Roues horreur, « qualité max » : SCP-096 contre un loup-garou, dans un chalet sous la neige. MODÈLE des épisodes de la Roue.
# plan(i, e, u, t) : i = numéro de la scène ; n = nombre de scènes -> plan n = le choix A / B, n + 1 = l'appel à commenter ; 100 / 101 = portraits du duel
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max2d import *
import max2d as M
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from horreur_peau import horreur
from max_scp049 import beton, masque_flou, d_couloir

S = math.sin
NUIT = (.62, .80, 1.0); FEU = (1.0, .70, .40)
PEAU = (214, 209, 200); POIL = (84, 72, 66); RONDIN = (104, 68, 44)

# ================= décors =================
def rondins(c, x0, y0, x1, y1, seed=1, ep=74, col=RONDIN):
    r = np.random.default_rng(seed); y = y0
    while y < y1:
        b = min(y1, y + ep); k = jit(col, r, 9); wood(c, x0, y, x1, b, k, seed=int(r.integers(9999)), bev=False); q = (b - y)
        c.r((x0, y, x1, y + q * .16), mix(k, (255, 220, 170), .16) + (120,)); c.r((x0, b - q * .30, x1, b), (0, 0, 0, 70)); c.r((x0, b - 5, x1, b), (26, 16, 12)); y += ep
def planches(c, y0, seed=3, vx=540): floor_persp(c, y0, H, vx, seed)
def ciel(c, y1, seed=3):
    r = np.random.default_rng(seed); c.grad((0, 0, W, y1), (7, 12, 26), (58, 82, 112))
    for _ in range(150): x, y = r.uniform(0, W), r.uniform(0, y1 * .8); q = r.uniform(.6, 2.2); c.e((x - q, y - q, x + q, y + q), (216, 228, 244, int(r.uniform(70, 220))))
def lune(c, x, y, q): c.soft(lambda d: d.ellipse([x - q * 2.2, y - q * 2.2, x + q * 2.2, y + q * 2.2], fill=255), q * .8, (150, 176, 214), .5); c.e((x - q, y - q, x + q, y + q), (226, 230, 224)); [c.e((x + a * q - b * q, y + d * q - b * q, x + a * q + b * q, y + d * q + b * q), (200, 206, 204)) for a, d, b in ((-.4, -.3, .22), (.3, .1, .3), (-.1, .5, .16), (.45, -.5, .12))]
def congere(c, pts, col, seed): c.p(pts + [(W, H), (0, H)], col); c.l(pts, 5, mix(col, (255, 255, 255), .5)); r = np.random.default_rng(seed); [c.e((x - q, y - q * .4, x + q, y + q * .4), mix(col, (255, 255, 255), .5) + (90,)) for x, y, q in zip(r.uniform(0, W, 160), r.uniform(max(p[1] for p in pts), H, 160), r.uniform(1, 9, 160))]
def sapin_neige(c, x, by, h, seed, col=(24, 42, 48)):
    pine(c, x, by, h, col, seed); r = np.random.default_rng(seed)
    for i in range(11): v = .12 + .078 * i; w = h * .19 * v * r.uniform(.8, 1.1); y = by - h * (1 - v * .92); [c.p([(x + s * w * .15, y - h * .012), (x + s * w * .95, y + h * .030), (x + s * w * .75, y + h * .042), (x + s * w * .1, y + h * .010)], (196, 212, 230, 210)) for s in (-1, 1)]
def d_montagne():
    c = Cv(); ciel(c, 1200); lune(c, 820, 270, 84); r = np.random.default_rng(6)
    for pts, k in (([(0, 900), (150, 640), (300, 780), (520, 420), (700, 700), (860, 560), (W, 800)], (72, 92, 122)), ([(0, 1060), (200, 860), (380, 990), (640, 760), (850, 960), (W, 850)], (98, 120, 150))):
        c.p(pts + [(W, 1300), (0, 1300)], k)
        for (a, b), (x2, y2) in zip(pts, pts[1:]):
            if b < y2: c.p([(a, b), (x2, y2), (a + (x2 - a) * .45, y2 + 30), (a + 20, b + 110)], mix(k, (8, 14, 30), .45))
            else: c.p([(x2, y2), (a + (x2 - a) * .55, y2 + (b - y2) * .55), (x2 - 14, y2 + 90)], mix(k, (255, 255, 255), .45))
    x = -30
    while x < W + 40: sapin_neige(c, x, 1240 + 20 * S(x), r.uniform(120, 220), int(r.integers(999))); x += r.uniform(40, 80)
    congere(c, [(0, 1230), (260, 1190), (560, 1250), (820, 1200), (W, 1240)], (150, 172, 202), 3); congere(c, [(0, 1560), (300, 1500), (700, 1600), (W, 1520)], (176, 196, 222), 4)
    c.light([(820, 400, 800, 800, NUIT, .8), (540, 1400, 800, 500, NUIT, .55)], (.34, .38, .48)); c.noise(3, 2); return c
def d_foret():
    c = Cv(); ciel(c, 1100, 8); lune(c, 540, 330, 100); r = np.random.default_rng(9); x = -40
    while x < W + 60: sapin_neige(c, x, 1060, r.uniform(380, 620), int(r.integers(999)), (30, 50, 60)); x += r.uniform(60, 110)
    c.soft(lambda d: d.rectangle([0, 820, W, 1080], fill=255), 40, (120, 146, 178), .5); congere(c, [(0, 1040), (400, 1070), (700, 1070), (W, 1030)], (160, 182, 210), 3); c.soft(lambda d: d.polygon([(480, 1070), (600, 1070), (900, H), (180, H)], fill=255), 22, (112, 134, 166), .55)
    for i, (x, h) in enumerate(((60, 980), (1010, 1040), (220, 760), (880, 780))): sapin_neige(c, x, 1330 - (i > 1) * 130, h, 40 + i)
    for i, (x, w) in enumerate(((-20, 130), (1010, 150))): wood(c, x, 0, x + w, 1760, (44, 38, 40), True, 60 + i); c.p([(x - 40, 1790), (x, 1640), (x + w, 1640), (x + w + 40, 1790)], (188, 206, 230)); [c.p([(x + 6, y), (x + 40, y - 6), (x + 36, y + 60), (x + 6, y + 80)], (196, 212, 232, 200)) for y in range(120, 1600, 240)]
    c.light([(540, 420, 620, 720, NUIT, .85), (540, 1400, 640, 460, NUIT, .6)], (.24, .28, .38)); c.noise(3, 5); return c
def d_chalet():
    c = Cv(); ciel(c, 1100, 12); lune(c, 230, 260, 78); r = np.random.default_rng(2); x = -40
    while x < W + 60: sapin_neige(c, x, 1190, r.uniform(420, 720), int(r.integers(999)), (24, 42, 52)); x += r.uniform(70, 120)
    congere(c, [(0, 1200), (300, 1180), (800, 1190), (W, 1210)], (150, 172, 204), 3); rondins(c, 250, 860, 850, 1300, 4, 56); c.p([(180, 880), (550, 560), (920, 880)], (60, 40, 30)); c.p([(150, 890), (550, 530), (950, 890), (900, 900), (550, 600), (200, 900)], (206, 220, 238)); c.l([(200, 900), (550, 600), (900, 900)], 5, (120, 140, 170))
    c.r((690, 560, 760, 720), (86, 80, 84)); c.r((680, 540, 770, 566), (214, 226, 240)); wood(c, 480, 990, 620, 1300, (70, 46, 34), True, 5); c.e((596, 1140, 610, 1154), (196, 160, 90)); [(c.r((a - 8, 980, a + 118, 1122), (50, 32, 24)), c.r((a, 988, a + 110, 1114), (255, 206, 120)), c.r((a + 51, 988, a + 59, 1114), (50, 32, 24)), c.r((a, 1047, a + 110, 1055), (50, 32, 24))) for a in (310, 670)]; c.e((520, 670, 580, 730), (255, 200, 110)); c.e((520, 670, 580, 730), None, (50, 32, 24), 7)
    congere(c, [(0, 1330), (260, 1290), (480, 1310), (620, 1310), (860, 1290), (W, 1330)], (178, 198, 224), 4); c.soft(lambda d: d.polygon([(480, 1310), (620, 1310), (800, H), (260, H)], fill=255), 26, (120, 142, 178), .6); c.light([(230, 300, 700, 800, NUIT, .7), (540, 1150, 420, 330, FEU, .75), (540, 1600, 800, 400, NUIT, .55)], (.30, .34, .44)); c.noise(3, 4); return c
def d_salon():
    c = Cv(); rondins(c, 0, 0, W, 1390, 2); planches(c, 1390, 4)
    for x in (150, 540, 930): wood(c, x - 36, 0, x + 36, 250, (70, 44, 30), True, x)
    wood(c, 0, 210, W, 290, (84, 54, 36), seed=9); c.soft(lambda d: d.rectangle([0, 290, W, 330], fill=255), 14, a=.6)
    g = d_foret().im; c.soft(lambda d: d.rectangle([610, 430, 1010, 930], fill=255), 20, a=.5); pane(c, (640, 460, 980, 890), g, (200, 330, 880, 1190)); win_frame(c, (640, 460, 980, 890), (120, 80, 50), 24, 2); c.r((805, 460, 815, 890), (96, 62, 40)); c.r((640, 670, 980, 680), (96, 62, 40)); [c.p([(640 + a, 890), (720 + a, 890), (690 + a, 868), (640 + a, 850)], (206, 220, 238)) for a in (0, 170)]
    c.rr((20, 700, 440, 1400), 10, (74, 70, 72)); r = np.random.default_rng(7)      # cheminée en pierre
    for j in range(10):
        for i in range(5): x, y = 24 + i * 84 + (j % 2) * 30 - 16, 704 + j * 70; k = jit((112, 106, 104), r, 16); c.rr((max(22, x), y, min(438, x + 78), y + 62), 14, k); c.l([(max(30, x + 8), y + 6), (min(430, x + 64), y + 6)], 2, mix(k, (255, 255, 255), .25))
    c.rr((90, 960, 370, 1400), 60, (18, 12, 12)); wood(c, 0, 640, 470, 704, (110, 70, 44), seed=3); [wood(c, 120 + i * 60, 1340 - (i % 2) * 24, 250 + i * 60, 1372 - (i % 2) * 24, (72, 46, 32), seed=i) for i in range(3)]
    c.rr((110, 520, 230, 640), 6, (90, 58, 38)); c.r((122, 532, 218, 628), (150, 160, 150)); c.e((280, 560, 340, 640), (120, 76, 48)); c.rr((292, 540, 328, 570), 6, (150, 100, 60)); c.p([(640, 1040), (1000, 1040), (1040, 1390), (610, 1390)], (92, 48, 42)); [c.rr((a, 1080, a + 190, 1250), 24, (124, 64, 54)) for a in (630, 826)]; c.rr((596, 1200, 1060, 1360), 26, (108, 54, 46))      # canapé
    c.p([(330, 1520), (900, 1520), (1010, 1780), (220, 1780)], (120, 46, 40)); c.p([(370, 1540), (860, 1540), (950, 1756), (290, 1756)], (168, 130, 84)); c.p([(400, 1556), (830, 1556), (906, 1738), (334, 1738)], (110, 42, 38)); c.light([(230, 1200, 560, 620, FEU, 1.15), (810, 640, 260, 360, NUIT, .55), (540, 1640, 640, 300, FEU, .4)], (.24, .22, .27)); c.noise(4, 5); return c
def d_porte(casse=False):
    c = Cv(); rondins(c, 0, 0, W, 1600, 5, 84); planches(c, 1600, 6); c.soft(lambda d: d.rectangle([210, 270, 870, 1610], fill=255), 24, a=.7); wood(c, 215, 280, 865, 1604, (78, 50, 34), True, 7); c.r((262, 326, 818, 1604), (10, 8, 10)); r = np.random.default_rng(4)
    for i in range(6): wood(c, 264 + i * 92.4, 328, 353 + i * 92.4, 1600, jit((126, 82, 52), r, 12), True, 20 + i)
    for y in (470, 1360): wood(c, 264, y, 816, y + 86, (104, 66, 42), seed=y); c.p([(264, y + 24), (640, y + 32), (680, y + 43), (640, y + 54), (264, y + 62)], (44, 46, 50)); [c.e((a, y + 34, a + 18, y + 52), (130, 134, 138)) for a in (300, 420, 540)]
    c.rr((716, 900, 790, 1080), 10, (50, 52, 58)); c.e((738, 1020, 768, 1062), (14, 12, 14)); c.light([(540, 900, 520, 800, FEU, .95)], (.20, .18, .22)); c.noise(4, 5); return c
def d_table():
    c = Cv(); [wood(c, 0, i * 214, W, 212 + i * 214, jit((108, 70, 46), np.random.default_rng(i), 9), seed=70 + i) for i in range(9)]; c.e((60, 140, 260, 340), (70, 44, 30, 120)); c.e((74, 154, 246, 326), (108, 70, 46)); c.light([(560, 900, 560, 780, FEU, 1.2)], (.17, .16, .21)); c.noise(4, 6); return c
def d_mur():
    c = Cv(); beton(c, 0, 0, W, 1560, (104, 116, 122), 91, 300, 330); c.r((0, 1560, W, H), (56, 64, 68)); r = np.random.default_rng(3); [c.l([(0, y), (W, y)], 2, (38, 44, 48)) for y in (1600, 1670, 1780)]; c.r((0, 1150, W, 1200), (170, 46, 38)); c.d.text((1080, 520), "ZONE DE CONFINEMENT", font=police(120), fill=(176, 50, 40), anchor="mm"); c.light([(540, 760, 620, 900, (.86, .95, 1), 1.0)], (.22, .24, .28)); c.noise(4, 5); return c
DEC = {"montagne": d_montagne, "foret": d_foret, "chalet": d_chalet, "salon": d_salon, "porte": d_porte, "table": d_table, "mur": d_mur, "couloir": d_couloir}
ROUES = "foret"      # décor derrière les 2 roues
def fond(n): return decor("r096_" + n, DEC[n])

# ================= SCP-096 =================
def pose_calque(img, ims, q, x0, y0, h, f, incline, ombre, alpha=1.0):
    if incline: ims = ims.rotate(incline, Image.BICUBIC, center=q)
    if ombre: a = ims.getchannel("A"); ims = Image.blend(ims, Image.new("RGBA", ims.size, (9, 12, 20, 255)), ombre); ims.putalpha(a)
    relief(img, ims, x0, y0, h, f, alpha)
def toile(x, y, h, m, bas=.10):
    f = 2 if h < 900 else 1.5 if h < 1500 else 1.2; b = (max(x - h * m, -120), max(y - h * 1.2, -120), min(x + h * m, W + 120), min(y + h * bas, H + 120)); b = [int(v) for v in b]; return f, b
def scp096(img, x, y, h, aL=(8, 3), aR=(8, 3), walk=None, jaw=0.0, tilt=0.0, incline=0.0, look=0.0, ombre=0.0, sac=0.0, assis=False, mains=False, dos=False, alpha=1.0):
    """très grand, très maigre, bras immenses. mains = il se cache le visage ; jaw 0..1 = mâchoire ; sac 0..1 = sac posé sur la tête"""
    f, (x0, y0, x1, y1) = toile(x, y, h, .85, .5 if incline else .1); ims, d, P = calque(x0, y0, x1, y1, f, PEAU); q = h * f; X, Y = P(x, y); N = M.NOW; dk, md, lt = shade_of(PEAU, .55), shade_of(PEAU, .22), light_of(PEAU, .6); w1 = max(1, int(q * .003)); X += q * .0025 * S(N * 33)
    sp = S(walk) if walk is not None else 0; X += sp * q * .012; lev = {-1: max(0, sp) * .11, 1: max(0, -sp) * .11}; sh = -.37 if assis else 0; br = .004 * S(N * 2.6) - (abs(math.cos(walk)) * .012 if walk is not None else 0)
    if walk is not None: aL = (aL[0] + 16 * sp, aL[1] - 26 * sp); aR = (aR[0] - 16 * sp, aR[1] + 26 * sp)
    A = lambda u, v: (X + u * q, Y - (v + sh + br) * q); G = lambda u, v: (X + u * q, Y - v * q)
    for s in (-1, 1):                    # jambes
        hp, kn, ft = (A(s * .045, .45), G(s * .062 + s * lev[s] * .2, .235 + lev[s] * .8), G(s * .062, .02 + lev[s])) if not assis else (A(s * .05, .45), G(s * .155, .30), G(s * .105, .02))
        limb(d, [hp, kn], q * .040, PEAU); limb(d, [kn, ft], q * .030, PEAU); d.ellipse([kn[0] - q * .024, kn[1] - q * .026, kn[0] + q * .024, kn[1] + q * .026], fill=PEAU); d.arc([kn[0] - q * .016, kn[1] - q * .018, kn[0] + q * .016, kn[1] + q * .018], 20, 200, fill=dk, width=w1 * 2); d.line([lerp(kn, ft, .15), lerp(kn, ft, .85)], fill=md, width=w1 * 2); d.line([lerp(hp, kn, .2), lerp(hp, kn, .8)], fill=md, width=w1 * 2)
        d.polygon([(ft[0] - q * .018, ft[1] - q * .008), (ft[0] + q * .018, ft[1] - q * .008), (ft[0] + s * q * .012 + q * .032, ft[1] + q * .020), (ft[0] + s * q * .012 - q * .032, ft[1] + q * .020)], fill=PEAU); [d.line([(ft[0] + s * q * .012 + z * q * .013, ft[1] + q * .004), (ft[0] + s * q * .012 + z * q * .016, ft[1] + q * .019)], fill=dk, width=w1) for z in (-1, 0, 1)]
    T = [A(-.098, .785), A(-.100, .72), A(-.062, .575), A(-.070, .47), A(-.045, .43), A(.045, .43), A(.070, .47), A(.062, .575), A(.100, .72), A(.098, .785), A(.03, .81), A(-.03, .81)]; d.polygon(T, fill=PEAU); d.polygon([A(-.052, .572), A(-.020, .560), A(0, .585), A(.020, .560), A(.052, .572), A(.040, .50), A(0, .485), A(-.040, .50)], fill=shade_of(PEAU, .09))
    if dos: d.line([A(0, .80), A(.004, .46)], fill=md, width=w1 * 3); [d.ellipse([A(0, v)[0] - q * .010, A(0, v)[1] - q * .007, A(0, v)[0] + q * .010, A(0, v)[1] + q * .007], fill=lt, outline=dk, width=w1) for v in np.arange(.48, .80, .026)]; [d.line([A(s * .015, .74), A(s * .075, .70), A(s * .058, .64)], fill=dk, width=w1 * 2, joint="curve") for s in (-1, 1)]
    else:
        for s in (-1, 1): d.line([A(s * .008, .775), A(s * .09, .79)], fill=dk, width=w1 * 2); d.line([A(s * .045, .478), A(s * .012, .440)], fill=dk, width=w1 * 2)
        d.ellipse([A(0, .505)[0] - q * .004, A(0, .505)[1] - q * .006, A(0, .505)[0] + q * .004, A(0, .505)[1] + q * .006], fill=dk); d.line([A(0, .765), A(0, .60)], fill=shade_of(PEAU, .18), width=w1 * 2)
    for i in range(8):                   # côtes : fines, creusées, courbes
        v = .748 - i * .0215; w = .082 - i * .0042
        for s in (-1, 1): C_ = [A(s * w * z, v + .010 * math.sin(z * 2.6) - .030 * z * z) for z in np.linspace(.10, 1, 8)]; d.line(C_, fill=shade_of(PEAU, .36), width=max(2, int(q * .0052)), joint="curve"); d.line([(x_, y_ - q * .0055) for x_, y_ in C_], fill=light_of(PEAU, .75), width=max(1, int(q * .0030)), joint="curve")
    def bras(s, a):
        S0 = A(s * .092, .768)
        if mains: e, m = A(s * (.170 + .006 * S(N * 5)), .690), A(s * .026, .838 + .004 * S(N * 9))
        elif assis: e, m = G(s * (.222 + .004 * S(N * 2)), .400), G(s * .156, .305)
        else: e, m = arm_pts(*S0, q * .27, q * .27, a[0], a[1], s)
        limb(d, [S0, e], q * .032, PEAU); limb(d, [e, m], q * .025, PEAU); d.ellipse([S0[0] - q * .026, S0[1] - q * .024, S0[0] + q * .026, S0[1] + q * .024], fill=PEAU); d.line([lerp(S0, e, .12), lerp(S0, e, .9)], fill=md, width=w1 * 2); d.line([lerp(e, m, .1), lerp(e, m, .9)], fill=dk, width=w1); d.arc([e[0] - q * .015, e[1] - q * .015, e[0] + q * .015, e[1] + q * .015], 0, 220, fill=dk, width=w1 * 2)
        if mains or assis: hand(d, (m[0], m[1] + q * .003), (m[0] + s * q * .018, m[1] + q * .1) if mains else e, q * (1.0 if mains else .84), shade_of(PEAU, .50), 1.36 if mains else 1.6)      # contour : les mains se détachent
        hand(d, m, (m[0] + s * q * .018, m[1] + q * .1) if mains else e, q * (.86 if mains else .72), light_of(PEAU, .3), 1.45 if mains else 1.75 if assis else 2.5); return ((m[0]) / f + x0, m[1] / f + y0)
    out = {}
    if not mains: out = {s: bras(s, a) for s, a in ((-1, aL), (1, aR))}
    # tête
    limb(d, [A(0, .79), A(tilt * .02, .845)], q * .042, shade_of(PEAU, .10)); [d.line([A(s * .012, .80), A(s * .016 + tilt * .02, .84)], fill=dk, width=w1 * 2) for s in (-1, 1)]
    hx, hy = A(tilt * .06, .895); ct, st = math.cos(tilt), math.sin(tilt); B = lambda u, v: (hx + (u * ct - v * st) * q, hy + (u * st + v * ct) * q); el = lambda u, v, a, b, col, **k: d.polygon([B(u + a * math.cos(z), v + b * math.sin(z)) for z in np.arange(0, 6.28, .22)], fill=col, **k); J = .125 * jaw
    d.polygon([B(-.046, .02), B(-.040, .062 + J * .7), B(-.022, .082 + J), B(.022, .082 + J), B(.040, .062 + J * .7), B(.046, .02)], fill=PEAU); el(0, -.008, .054, .070, PEAU)
    if not dos:
        lx = look * .012
        for s in (-1, 1): el(lx + s * .023, -.003, .0215, .0255, shade_of(PEAU, .34)); el(lx + s * .023, -.002, .0180, .0215, shade_of(PEAU, .66)); el(lx + s * .023, .000, .0145, .0170, (22, 14, 18)); el(lx + s * .022, .002, .0062, .0068, (252, 252, 248)); d.polygon([B(lx + s * .046, .018), B(lx + s * .030, .030), B(lx + s * .034, .050 + J * .5), B(lx + s * .041, .046 + J * .3)], fill=shade_of(PEAU, .30)); [d.line([B(lx + s * (.006 + z * .006), -.034 - z * .008), B(lx + s * (.024 + z * .003), -.032 - z * .009), B(lx + s * .042, -.024 - z * .008)], fill=shade_of(PEAU, .20), width=w1, joint='curve') for z in range(3)]; d.line([B(lx + s * .010, .012), B(lx + s * .024, .028), B(lx + s * .036, .024)], fill=md, width=w1, joint='curve')
        d.line([B(lx - .004, .018), B(lx, .026), B(lx + .005, .018)], fill=dk, width=w1 * 2)
        a, b = .040, .058 + J; w = .024 + .008 * jaw; d.polygon([B(lx - w * .75, a), B(lx + w * .75, a), B(lx + w, a + (b - a) * .45), B(lx + w * .6, b), B(lx - w * .6, b), B(lx - w, a + (b - a) * .45)], fill=(26, 8, 12))
        if jaw > .15: el(lx, b - J * .22, w * .55, J * .16, (120, 40, 46))
        for z in range(6): u = lx - w * .62 + w * 1.24 * z / 5; d.rectangle([B(u, 0)[0] - q * .0028, B(u, a)[1], B(u, 0)[0] + q * .0028, B(u, a + .007 + .004 * jaw)[1]], fill=(224, 214, 190)); (d.rectangle([B(u * .8, 0)[0] - q * .0026, B(u, b - .008 - .003 * jaw)[1], B(u * .8, 0)[0] + q * .0026, B(u, b - .001)[1]], fill=(214, 202, 176)) if jaw > .1 else None)
        [d.line([B(s * w * 1.05, a + .004), B(s * (w + .012), a + (b - a) * .5), B(s * w * .9, b - .004)], fill=dk, width=w1 * 2, joint="curve") for s in (-1, 1) if jaw > .1]
    [d.line([B(s * .030, -.055), B(s * .044, -.030), B(s * .040, -.012)], fill=shade_of(PEAU, .14), width=w1 * 2, joint="curve") for s in (-1, 1)]
    if mains: out = {s: bras(s, None) for s in (-1, 1)}
    if sac > 0: poser_sac(d, B, q, 1 - sac, N)
    ims = horreur(ims, 96, 1.0, .9); pose_calque(img, ims, (X, Y), x0, y0, h, f, incline, ombre, alpha); out["tete"] = (hx / f + x0, hy / f + y0); return out
TOILE = (166, 132, 88)
def poser_sac(d, B, q, haut, N):         # sac en toile de jute, haut = 0 (posé) .. 1 (au-dessus de la tête)
    v = -haut * .20; g = .006 * S(N * 4); w1 = max(1, int(q * .0025)); p = [(-.060, .100 + v), (-.074, .04 + v), (-.070, -.05 + v), (-.040 + g, -.100 + v), (.036 + g, -.104 + v), (.072, -.05 + v), (.074, .04 + v), (.060, .100 + v), (.03, .108 + v), (0, .098 + v), (-.03, .110 + v)]; d.polygon([B(*z) for z in p], fill=TOILE)
    for i in range(12): u = -.062 + i * .0113; d.line([B(u, .088 + v), B(u * 1.06, 0 + v), B(u * .75 + g, -.088 + v)], fill=shade_of(TOILE, .20) if i % 2 else light_of(TOILE, .12), width=w1, joint="curve")
    for i in range(14): y = -.085 + i * .0135; k = .068 if y > -.05 else .050; d.line([B(-k, y + v), B(0, y + .006 + v), B(k, y + v)], fill=shade_of(TOILE, .10), width=w1, joint="curve")
    for s in (-1, 1): d.polygon([B(s * .010, -.012 + v), B(s * .026, -.022 + v), B(s * .040, -.010 + v), B(s * .030, .010 + v), B(s * .014, .008 + v)], fill=shade_of(TOILE, .34)); d.line([B(s * .055, -.06 + v), B(s * .034, .0 + v), B(s * .052, .07 + v)], fill=shade_of(TOILE, .34), width=w1 * 3, joint="curve")
    d.line([B(-.064, .070 + v), B(0, .082 + v), B(.064, .070 + v)], fill=(92, 64, 40), width=max(2, int(q * .009)), joint="curve"); d.line([B(.020, .080 + v), B(.034, .120 + v)], fill=(92, 64, 40), width=max(2, int(q * .006)))

# ================= le loup-garou =================
def loup(img, x, y, h, aL=(24, 10), aR=(24, 10), walk=None, gueule=0.0, tilt=0.0, incline=0.0, look=0.0, ombre=0.0, dos=False, bave=False, hurle=False, alpha=1.0):
    """gueule 0..1 ; look -1..1 : la tête se tourne ; dos : vu de derrière"""
    f, (x0, y0, x1, y1) = toile(x, y, h, .80, .5 if incline else .1); ims, d, P = calque(x0, y0, x1, y1, f, POIL); q = h * f; X, Y = P(x, y); N = M.NOW; gueule = max(gueule, .15 + .8 * M.PARLE if M.PARLE > .02 else 0); dk, lt = shade_of(POIL, .5), light_of(POIL, .16); w1 = max(1, int(q * .003)); rg = np.random.default_rng(5); sp = S(walk) if walk is not None else 0; X += sp * q * .016; lev = {-1: max(0, sp) * .07, 1: max(0, -sp) * .07}; br = .006 * S(N * 2.8)
    if walk is not None: aL = (aL[0] + 14 * sp, aL[1] - 18 * sp); aR = (aR[0] - 14 * sp, aR[1] + 18 * sp)
    A = lambda u, v: (X + u * q, Y - (v + br * (v > .4)) * q); fu = lambda p, r, w, n, ln, c=POIL: fur(d, p, r, w * q, q * .8, c, rg, n, ln * q)
    for s in (-1, 1):
        L_ = lev[s]; hp, kn, hk, ft = A(s * .070, .44), A(s * .125, .27 + L_), A(s * .088, .13 + L_), A(s * .120, .018 + L_); limb(d, [hp, kn], q * .115, POIL); limb(d, [kn, hk], q * .070, POIL); limb(d, [hk, ft], q * .052, POIL); fu(kn, hk, .075, 60, .030); fu(hk, ft, .055, 40, .022)
        d.ellipse([ft[0] - q * .052, ft[1] - q * .022, ft[0] + q * .052, ft[1] + q * .022], fill=dk); [d.polygon([(ft[0] + z * q * .026 - q * .008, ft[1] + q * .004), (ft[0] + z * q * .026 + q * .008, ft[1] + q * .004), (ft[0] + z * q * .030, ft[1] + q * .032)], fill=(226, 218, 196)) for z in (-1.4, -.5, .5, 1.4)]
        jn = (66, 78, 104); d.polygon([A(s * .002, .47), A(s * .140, .47), A(s * .188, .30 + L_), A(s * .165, .245 + L_), A(s * .150, .275 + L_), A(s * .125, .225 + L_), A(s * .100, .265 + L_), A(s * .070, .235 + L_), A(s * .055, .30 + L_)], fill=jn); [d.line([A(s * a, .45), A(s * b, .29 + L_)], fill=shade_of(jn, .4), width=w1 * 2) for a, b in ((.05, .09), (.10, .15))]; d.line([A(s * .085, .33), A(s * .13, .315)], fill=light_of(jn, .4), width=w1 * 2)
    d.polygon([A(-.150, .47), A(-.135, .56), A(-.205, .68), A(-.200, .78), A(-.10, .835), A(.10, .835), A(.200, .78), A(.205, .68), A(.135, .56), A(.150, .47)], fill=POIL); fu(A(0, .79), A(0, .50), .30, 520, .040); d.line([A(-.142, .475), A(.142, .475)], fill=(50, 34, 26), width=int(q * .020))
    if not dos: ct = light_of(POIL, .20); d.polygon([A(-.115, .76), A(0, .73), A(.115, .76), A(.105, .66), A(.055, .52), A(-.055, .52), A(-.105, .66)], fill=ct); fu(A(0, .745), A(0, .55), .15, 200, .030, ct); [d.arc([*A(s * .058 - .052, .735), *A(s * .058 + .052, .635)], 20, 160, fill=dk, width=w1 * 3) for s in (-1, 1)]; [d.line([A(-.045, v), A(0, v - .008), A(.045, v)], fill=dk, width=w1 * 2, joint="curve") for v in (.61, .575, .54)]; [d.line([A(.03 + z * .022, .74 - z * .008), A(.07 + z * .022, .655 - z * .008)], fill=(140, 84, 78), width=max(1, int(q * .0045))) for z in range(3)]
    out = {}
    for s, a in ((-1, aL), (1, aR)): S0 = A(s * .178, .755); e, m = arm_pts(*S0, q * .215, q * .205, a[0], a[1], s); limb(d, [S0, e], q * .092, POIL); limb(d, [e, m], q * .070, POIL); d.ellipse([S0[0] - q * .066, S0[1] - q * .062, S0[0] + q * .066, S0[1] + q * .062], fill=POIL); fu(S0, e, .10, 130, .034); fu(e, m, .078, 110, .034); hand(d, m, e, q * 1.12, shade_of(POIL, .35), 1.45, True); out[s] = (m[0] / f + x0, m[1] / f + y0)
    # tête
    fu(A(0, .84), A(0, .77), .26, 260, .055); hx, hy = A(tilt * .06 + look * .02, .895); ct, st = math.cos(tilt), math.sin(tilt); B = lambda u, v: (hx + (u * ct - v * st) * q, hy + (u * st + v * ct) * q); pg = lambda p, c: d.polygon([B(*z) for z in p], fill=c); lx = look * .040
    for s in (() if hurle else (-1, 1)): k = .008 * S(N * 3 + s); pg([(s * .030, -.060), (s * .078 + k, -.150), (s * .084, -.020)], dk); pg([(s * .044, -.058), (s * .073 + k, -.122), (s * .074, -.030)], (128, 92, 84) if not dos else POIL)
    pg([(-.050, -.078), (0, -.088), (.050, -.078), (.086, -.020), (.092, .040), (.050, .078), (-.050, .078), (-.092, .040), (-.086, -.020)], POIL); [fur(d, B(s * .078, -.02), B(s * .070, .070), q * .05, q * .8, POIL, rg, 90, q * .045) for s in (-1, 1)]; fur(d, B(0, -.075), B(0, -.02), q * .13, q * .8, POIL, rg, 150, q * .028)
    if hurle:                            # tête de profil, museau levé vers la lune
        pg([(.055, -.060), (.150, -.105), (.085, -.005)], dk); pg([(-.095, .10), (-.085, .02), (-.100, -.010), (-.176, -.060), (-.190, -.080), (-.172, -.090), (-.095, -.062), (-.100, -.080), (-.168, -.176), (-.176, -.204), (-.160, -.222), (-.134, -.220), (-.066, -.160), (-.012, -.146), (.046, -.118), (.085, -.045), (.105, .03), (.110, .10)], POIL); [pg([(a_, b_), (a_ + .012, b_ + .004), (a_ + .001, b_ + .022)], (236, 228, 206)) for a_, b_ in ((-.160, -.176), (-.140, -.146))]; fur(d, B(.03, -.06), B(.05, .09), q * .16, q * .8, POIL, rg, 200, q * .045)
    if not dos and not hurle:
        g = .075 * gueule; pg([(lx - .030, .050), (lx + .030, .050), (lx + .032, .080 + g), (lx + .014, .100 + g), (lx - .014, .100 + g), (lx - .032, .080 + g)], shade_of(POIL, .15))
        pg([(lx - .036, .040), (lx + .036, .040), (lx + .028, .072 + g), (lx, .084 + g), (lx - .028, .072 + g)], (44, 10, 14)); (pg([(lx - .016, .070 + g * .4), (lx + .016, .070 + g * .4), (lx + .013, .078 + g), (lx - .013, .078 + g)], (176, 66, 72)) if gueule > .15 else None)
        for z in (-1, 1): (pg([(lx + z * .025, .078 + g), (lx + z * .013, .080 + g), (lx + z * .020, .046 + g * .55)], (236, 228, 206)) if gueule > .1 else None)
        mz = light_of(POIL, .24); [pg([(lx * .55 + z * .024, -.030), (lx * .55 + z * .056, -.004), (lx + z * .056, .044), (lx + z * .034, .066), (lx + z * .030, .0)], shade_of(POIL, .30)) for z in (-1, 1)]; pg([(lx * .6 - .022, -.034), (lx * .6 + .022, -.034), (lx + .036, .006), (lx + .043, .040), (lx + .028, .062), (lx, .052), (lx - .028, .062), (lx - .043, .040), (lx - .036, .006)], mz); [d.line([B(lx + z * .010, -.016 + w), B(lx + z * .026, -.010 + w), B(lx + z * .036, .004 + w)], fill=dk, width=w1 * 2, joint='curve') for z in (-1, 1) for w in (0, -.012)]; fur(d, B(lx * .7, -.015), B(lx, .030), q * .06, q * .7, mz, rg, 70, q * .014)
        for z in (-1.9, -1.1, 1.1, 1.9): pg([(lx + z * .015 - .0055, .050), (lx + z * .015 + .0055, .050), (lx + z * .015, .072 + .012 * (abs(z) < 1.5))], (240, 234, 214))
        pg([(lx - .024, .004), (lx - .012, -.004), (lx + .012, -.004), (lx + .024, .004), (lx + .017, .024), (lx, .032), (lx - .017, .024)], (16, 14, 16)); d.line([B(lx - .010, .005), B(lx + .004, .004)], fill=(150, 150, 156), width=w1 * 3); d.line([B(lx, .028), B(lx, .048)], fill=dk, width=w1 * 2)
        for s in (-1, 1): c = lx * .55 + s * .040; pg([(c - .021, -.022), (c, -.038), (c + .021, -.024), (c, -.012)], (18, 12, 12)); pg([(c - .016, -.023), (c, -.034), (c + .016, -.024), (c, -.015)], (250, 190, 50)); p = B(c + look * .004, -.0245); d.ellipse([p[0] - q * .0036, p[1] - q * .0075, p[0] + q * .0036, p[1] + q * .0075], fill=(12, 8, 8)); d.line([B(lx * .55 + s * .014, -.024), B(lx * .55 + s * .070, -.052)], fill=dk, width=max(2, int(q * .013)))
        if bave: [d.line([B(lx + z * .02, .070 + g * .3), B(lx + z * .02, .10 + g + .02 * (1 + S(N * 3 + z)))], fill=(206, 222, 230), width=w1 * 2) for z in (-1, .6)]
    pose_calque(img, ims, (X, Y), x0, y0, h, f, incline, ombre, alpha)
    if not dos and not hurle and not incline and ombre > .3:
        for s in (-1, 1): p = B(lx * .55 + s * .040, -.024); lueur(img, p[0] / f + x0, p[1] / f + y0, max(8, h * .05), (255, 180, 60), .8)
    out["tete"] = (hx / f + x0, hy / f + y0); return out

# ================= outils =================
def toi(img, x, y, h, **k): return perso(img, x, y, h, 'pull', **k)
def froid(k=1.0, d=(0, -1)): lumiere(d=d, rim=(196, 216, 250), sh=(8, 12, 30), ks=.70, kr=.45 * k, cast=.30, co=(10, 18))
def chaud(d=(-.8, -.3), k=1.0): lumiere(d=d, rim=(255, 190, 110), sh=(20, 10, 24), ks=.66, kr=.50 * k, cast=.36, co=(18, 14))
_fl = [np.random.default_rng(21).uniform(0, 1, 5) for _ in range(1)]; _R = np.random.default_rng(22); FLOC = [tuple(_R.uniform(0, 1, 5)) for _ in range(170)]
def neige(img, t, n=130, vent=160, vite=260, box=(0, 0, W, H), gros=1.0):
    x0, y0, x1, y1 = box; o = Image.new("L", (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(o); w, h = o.size
    for a, b, c, e, g in FLOC[:n]: k = .5 + c; X = (a * w + (vent * k) * t + 30 * S(t * 2 + e * 6)) % (w + 40) - 20; Y = (b * h + vite * k * t) % (h + 40) - 20; r = (1.2 + 4.2 * c * c) * gros; d.line([(X - vent * .02 * k, Y - vite * .02 * k), (X, Y)], fill=int(120 + 120 * e), width=max(1, int(r * 1.6))); d.ellipse([X - r, Y - r, X + r, Y + r], fill=int(130 + 120 * e))
    img.paste((236, 242, 252), (x0, y0), o)
def feu(img, t, x=230, y=1350, k=1.0):
    d = ImageDraw.Draw(img)
    for j, (c, z) in enumerate((((226, 84, 30), 1.0), ((255, 150, 50), .72), ((255, 226, 130), .42))):
        for i in range(5): X = x + (i - 2) * 40 * k; hh = (150 - abs(i - 2) * 34) * z * k * (1 + .22 * S(t * 11 + i * 2.1 + j)); a = 26 * z * k; d.polygon([(X - a, y), (X - a * .8, y - hh * .45), (X + 9 * S(t * 9 + i), y - hh), (X + a * .8, y - hh * .4), (X + a, y)], fill=c)
    lueur(img, x, y - 60, 420 * k, (255, 140, 60), .55 + .08 * S(t * 13))
def salon(t, a=0): img = fond("salon"); feu(img, t); neige(img, t, 60, 120, 300, (640, 460, 980, 890), .7); d = ImageDraw.Draw(img); d.rectangle([805, 460, 815, 890], fill=(60, 40, 28)); d.rectangle([640, 670, 980, 680], fill=(60, 40, 28)); return assombrir(img, a) if a else img
def braises(img, t): motes(img, t * 2, (0, 0, W, H), (255, 190, 110), 130)
def debris(img, e, n, x, y, col, v=1400, seed=3, g=1900, sz=(18, 70)):       # éclats projetés
    r = np.random.default_rng(seed); d = ImageDraw.Draw(img)
    for _ in range(n):
        a = r.uniform(-3.0, -.14); s = r.uniform(.35, 1.15) * v; q = r.uniform(*sz); w = r.uniform(-9, 9); px = x + math.cos(a) * s * e + r.uniform(-60, 60); py = y + math.sin(a) * s * e + g * e * e / 2; b = w * e + a; c = jit(col, r, 16); k = q * r.uniform(.22, .6)
        if -90 < px < W + 90 and py < H + 90: p = [(px + math.cos(b) * q - math.sin(b) * k * m, py + math.sin(b) * q + math.cos(b) * k * m) for m in (-1, 1)] + [(px - math.cos(b) * q - math.sin(b) * k * m, py - math.sin(b) * q + math.cos(b) * k * m) for m in (1, -1)]; d.polygon(p, fill=c); d.line([p[0], p[3]], fill=mixc(c, (255, 255, 255), .4), width=3)
_C = {}
def carte_photo():      # la photo : une montagne, et 4 pixels blancs au fond
    if "ph" not in _C:
        im = Image.new("RGBA", (720, 860), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, 719, 859], 10, fill=(232, 224, 204)); m = fond("montagne").crop((0, 330, 1080, 1410)).resize((640, 640), Image.LANCZOS); g = m.convert("L"); m = Image.merge("RGB", (g.point(lambda v: min(255, int(v * 1.5 + 26))), g.point(lambda v: min(255, int(v * 1.36 + 20))), g.point(lambda v: min(255, int(v * 1.12 + 14))))); im.paste(m, (40, 40)); d.rectangle([452, 468, 459, 475], fill=(255, 255, 250)); d.rectangle([452, 476, 459, 486], fill=(236, 232, 226)); d.text((360, 768), "HIVER 1994", font=police(54), fill=(70, 56, 50), anchor="mm"); r = np.random.default_rng(3); [d.line([(a, b), (a + r.uniform(-60, 60), b + r.uniform(-30, 60))], fill=(200, 188, 164, 150), width=2) for a, b in zip(r.uniform(0, 700, 26), r.uniform(0, 850, 26))]; d.polygon([(719, 0), (650, 0), (719, 80)], fill=(206, 194, 170)); _C["ph"] = im
    return _C["ph"]
def photo(img, x, y, s, a=0.0):
    p = carte_photo().resize((int(720 * s), int(860 * s)), Image.LANCZOS).rotate(a, Image.BICUBIC, expand=True); m = p.getchannel("A"); b = (int(x - p.width / 2), int(y - p.height / 2)); img.paste((10, 6, 8), (b[0] + int(16 * s + 4), b[1] + int(22 * s + 6)), m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * .5))); img.paste(p, b, m)
def sil(fn, fl=3):      # silhouette (masque) de ce que dessine fn
    g = dict(M.LIGHT); lumiere(ks=0, kr=0, cast=0); m = Image.new("RGB", (W, H), (255, 0, 255)); fn(m); M.LIGHT.clear(); M.LIGHT.update(g); k = ImageChops.difference(m, Image.new("RGB", (W, H), (255, 0, 255))).convert("L").point(lambda v: 255 if v > 12 else 0); return k.filter(ImageFilter.GaussianBlur(fl)) if fl else k
def planche(d, P, x, y, L, w, a, c):      # planche cassée
    ca, sa = math.cos(a), math.sin(a); d.polygon([P(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in ((-L, -w), (L * .8, -w), (L, -w * .3), (L * .86, w * .1), (L * 1.04, w * .6), (L * .8, w), (-L * .9, w), (-L * 1.05, w * .2))], fill=c); d.line([P(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in ((-L, -w * .8), (L * .8, -w * .8))], fill=light_of(c, .35), width=5)

# ================= plans =================
def v_chalet(t, e, u):              # le chalet perdu ; quelqu'un avance vers la porte
    img = fond("chalet"); froid(); [lueur(img, a, 1050, 170, (255, 190, 100), .5 + .06 * S(t * 11 + a)) for a in (365, 725)]; [lueur(img, 725 + 70 * z + 16 * S(z * 7 + t), 530 - 330 * z, 50 + 110 * z, (150, 160, 180), .5 * (1 - z)) for z in [((t * .22 + i / 7) % 1) for i in range(7)]]; y = 1840 - 330 * ease(u); h = 560 - 190 * ease(u); ombre_sol(img, 540, y, h * .2, h * .03, .5); toi(img, 540, y, h, back=True, walk=t * 7); neige(img, t); return img
def v_trouve(t, e, u):              # devant le feu, tu ramasses une photo
    img = salon(t); chaud(); ombre_sol(img, 600, 1700, 210, 28); k = ease(u * 1.7); o = toi(img, 600, 1700, 960, expr="neutre" if u < .55 else "inquiet", look=(-.14 * k, .06 * (1 - k)), aL=(20 + 52 * k, 20 + 118 * k)); photo(img, o[-1][0] - 20, o[-1][1] - 62, .24, 8 + 5 * S(t * 3)); braises(img, t); return img
def v_photo(t, e, u):               # la photo dans tes mains ; un point blanc au fond
    img = fond("table").filter(ImageFilter.GaussianBlur(4)); chaud(d=(-.4, -.8)); dy = 700 * (1 - ease(e / .30)); a = -4 + 2.2 * S(t * 2); photo(img, 540, 860 + dy, 1.16, a); ims, d, P = calque(0, 900, W, H, 1.5, SKIN); gl = dy + 6 * S(t * 3)
    for s, x in ((-1, 150), (1, 930)): limb(d, [P(x + s * 150, 1900 + gl), P(x + s * 20, 1480 + gl)], 250, (150, 60, 48)); limb(d, [P(x + s * 26, 1450 + gl), P(x, 1360 + gl)], 190, SKIN); limb(d, [P(x - s * 10, 1370 + gl), P(x - s * 86, 1270 + gl)], 82, SKIN); d.arc([*P(x - s * 86 - 26, 1250 + gl), *P(x - s * 86 + 26, 1302 + gl)], 180, 360, fill=shade_of(SKIN, .25), width=6); [d.line([P(x + s * 90 + z * 34, 1560 + gl), P(x + s * 90 + z * 40, 1700 + gl)], fill=shade_of((150, 60, 48), .3), width=8) for z in (-2, -1, 0, 1)]
    relief(img, ims, 0, 900, 600, 1.5); lueur(img, 652, 913 + dy, 60 + 14 * S(t * 9), (255, 255, 240), .9 * ease((u - .4) / .2)); braises(img, t); return img
def v_pixels(t, e, u):              # on agrandit : 4 pixels… puis un visage
    if "vis" not in _C: z = Image.new("RGB", (W, H), (70, 84, 104)); froid(); scp096(z, 540, 3560, 3000, look=0); _C["vis"] = z
    n = (3, 6, 11, 21, 44)[min(4, int(u * 5.4))]; g = _C["vis"].resize((n, max(2, int(n * 16 / 9))), Image.BOX); g = Image.blend(g, Image.new("RGB", g.size, (196, 184, 158)), .12); img = g.resize((W, H), Image.NEAREST); d = ImageDraw.Draw(img); q = W / n
    if q > 40: [d.line([(i * q, 0), (i * q, H)], fill=(40, 44, 52), width=3) for i in range(1, n)]; [d.line([(0, i * H / g.height), (W, i * H / g.height)], fill=(40, 44, 52), width=3) for i in range(1, g.height)]
    return img
def v_lache(t, e, u):               # la photo t'échappe
    img = salon(t, .18); chaud(); k = ease(u * 1.5); ombre_sol(img, 560, 1700, 210, 28); toi(img, 560, 1700 - 40 * k, 980 - 60 * k, expr="peur", look=(0, .12 - .1 * k), walk=t * 9 if .1 < u < .7 else None, aL=(20 + 60 * k, 60 + 70 * k), aR=(20 + 60 * k, 60 + 70 * k)); y = 900 + 1500 * max(0, u - .08) ** 1.6; photo(img, 540 + 150 * S(e * 4.5), y, .50 + .25 * u, 40 * S(e * 5)); braises(img, t); return img
def v_montagne(t, e, u):            # au loin, une silhouette assise
    img = fond("montagne"); froid(); fog(img, 960, t, 60, .4, (160, 180, 210)); scp096(img, 500, 1290, 330, assis=True, mains=True, ombre=.12); ombre_sol(img, 500, 1292, 70, 10, .5); neige(img, t, 170, 420, 200); return img
def v_pleure(t, e, u):              # il pleure, les mains sur le visage
    img = fond("montagne").crop((200, 700, 880, 1909)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(8)); froid(1.2, (.5, -.8)); ombre_sol(img, 540, 1730, 330, 40, .55); scp096(img, 540, 1730 + 8 * S(t * 9), 2050, assis=True, mains=True, tilt=.10 * S(t * 3.2)); fog(img, 1450, t, 90, .5, (170, 190, 220)); neige(img, t, 170, 520, 180, gros=1.5); return img
def v_dossier(t, e, u):             # le dossier : visage censuré
    img = fond("table"); chaud(d=(-.4, -.8)); ims, d, P = calque(90, 190, 990, 1640, 1.5); T_ = lambda x, y, s, z, c=(40, 34, 32), an="lm": d.text(P(x, y), s, font=police(z * 1.5), fill=c, anchor=an); d.polygon([P(130, 330), P(420, 320), P(450, 262), P(700, 254), P(730, 314), P(960, 306), P(976, 1590), P(150, 1610)], fill=(196, 158, 96)); d.polygon([P(172, 380), P(920, 356), P(940, 1540), P(192, 1560)], fill=(236, 230, 212)); T_(212, 440, "FONDATION SCP", 34); T_(212, 522, "SCP-096", 92, (150, 30, 26)); d.line([P(210, 584), P(890, 576)], fill=(60, 50, 46), width=5)
    for i, (a, b, c) in enumerate((("CLASSE", "EUCLIDE", (190, 110, 20)), ("TAILLE", "2,38 M", (40, 34, 32)), ("VISAGE", "INTERDIT", (150, 30, 26)))): T_(630, 660 + i * 128, a, 30); T_(630, 706 + i * 128, b, 44, c)
    for i in range(9): y = 1140 + i * 40; w = 640 - (i * 97) % 230; d.line([P(214, y), P(214 + w, y - 5)], fill=(96, 88, 82), width=9); (d.rectangle([*P(214 + w * .3, y - 15), *P(214 + w * .7, y + 12)], fill=(24, 22, 22)) if i % 3 == 1 else None)
    relief(img, ims, 90, 190, 900, 1.5); z = Image.new("RGB", (W, H), (60, 76, 96)); froid(); scp096(z, 540, 2050, 1700); z = z.resize((380, 676)).crop((0, 40, 380, 480)); img.paste(z, (212, 630)); d = ImageDraw.Draw(img); k = ease((e - .35) / .16); d.rectangle([402 - 130 * k, 716, 402 + 130 * k, 800], fill=(12, 12, 14)) if k > .02 else None; d.rounded_rectangle([350, 580, 390, 670], 14, outline=(170, 178, 180), width=8)
    q = ease(e / .26)
    if q < 1: o = fond("table"); o.paste(img, (0, int(-1500 * (1 - q)))); img = o
    return img
def v_regarde(t, e, u):             # il baisse les mains : ses yeux te trouvent
    img = fond("foret").filter(ImageFilter.GaussianBlur(9)); froid(1.3, (.4, -.8)); k = ease((u - .30) / .35); q = 2500 + 260 * u; scp096(img, 540, 3050 + 200 * u, q, mains=u < .42, aL=(30, 150 - 60 * k), aR=(30, 150 - 60 * k), tilt=.20 * (1 - k) + .05 * S(t * 19) * k, jaw=.10 * k); neige(img, t, 170, 520, 180, gros=1.6); return img
def v_balles(t, e, u):              # les gardes tirent : il avance quand même
    img = fond("couloir"); froid(.9); y = 1240 + 230 * u; h = 760 + 260 * u; ombre_sol(img, 540, y, 130, 18); scp096(img, 540, y, h, walk=t * 9, aL=(26, 30), aR=(26, 30), jaw=.4 + .2 * S(t * 11), tilt=.16 * S(t * 8)); d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 18))
    for s in (-1, 1): gx, gy = 540 + s * 260, 1330; [d.line([(gx - s * 20, gy), (540 + r.uniform(-60, 60), y - h * r.uniform(.45, .85))], fill=(255, 226, 140), width=7) for _ in range(2)]
    [lueur(img, 540 + r.uniform(-80, 80), y - h * r.uniform(.45, .9), 60, (255, 210, 120), .9) for _ in range(3)]
    for s in (-1, 1): X = 540 + s * 330; perso(img, X, 2160, 1150, 'garde', back=True, walk=t * 5 + s, aL=(26, 24), aR=(26, 24)); gx = 540 + s * 262; d = ImageDraw.Draw(img); d.line([(gx + s * 50, 1510), (gx - s * 6, 1350)], fill=(20, 22, 26), width=34); d.line([(gx + s * 44, 1500), (gx - s * 4, 1356)], fill=(84, 92, 100), width=7); f = r.uniform(.3, 1); lueur(img, gx - s * 10, 1330, 230, (255, 200, 110), .9 * f)
    return img
def v_mur(t, e, u):                 # il traverse le béton
    img = fond("mur"); froid(1.2, (0, -.6)); k = ease((e - .10) / .14); r = np.random.default_rng(8); c = (540, 900)
    if k > 0:
        p = [(c[0] + math.cos(a) * w * k, c[1] + math.sin(a) * w * 1.62 * k) for a, w in zip(np.linspace(0, 6.28, 27)[:-1], r.uniform(300, 430, 26))]; m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(p, fill=255); z = Image.new("RGB", (W, H), (14, 18, 26)); lueur(z, 540, 700, 700, (150, 186, 220), .8); img.paste(z, (0, 0), m); d = ImageDraw.Draw(img); d.line(p + [p[0]], fill=(176, 186, 190), width=16, joint="curve"); d.line([(x + 6, y + 9) for x, y in p + [p[0]]], fill=(48, 54, 58), width=9, joint="curve")
        for a in np.arange(.2, 6.3, .7): q = [(c[0] + math.cos(a) * 380 * k, c[1] + math.sin(a) * 620 * k)]; [q.append((q[-1][0] + math.cos(a + r.uniform(-.8, .8)) * 70, q[-1][1] + math.sin(a + r.uniform(-.8, .8)) * 80)) for _ in range(4)]; d.line(q, fill=(34, 40, 44), width=6)
        v = ease((e - .14) / .5); av = img.copy(); scp096(img, 540, 1650 + 330 * v, 1180 + 560 * v, walk=t * 12, jaw=.8, aL=(70 + 30 * v, 110), aR=(70 + 30 * v, 110), tilt=.10 * S(t * 13), ombre=.5 * (1 - v)); img = img if k >= 1 else Image.composite(img, av, m); debris(img, e - .10, 46, 540, 900, (128, 140, 146), 1700)
    fog(img, 1250, t, 120, .6 * k, (186, 196, 202)); return cam(img, t, 1.05, shake=16 * k * max(0, 1 - e))
def v_course(t, e, u):              # il court vers toi dans la forêt
    img = fond("foret"); froid(1.2); k = u ** 1.5; y = 1190 + 560 * k; h = 430 + 1150 * k; ombre_sol(img, 540, y, h * .16, h * .02, .5); scp096(img, 540 + 60 * S(t * 5) * (1 - k), y, h, walk=t * 17, jaw=.5 + .5 * k, aL=(58 + 26 * S(t * 17), 92), aR=(58 - 26 * S(t * 17), 92), tilt=.14 * S(t * 15)); r = np.random.default_rng(int(t * 24)); [lueur(img, 540 + r.uniform(-.25, .25) * h, y - r.uniform(0, .1) * h, 40 + h * .06, (220, 232, 250), .6) for _ in range(6)]; neige(img, t, 170, 200, 900, gros=1.5); return cam(img, t, 1.05, shake=10)
def v_traces(t, e, u):              # ras du sol : ses pieds nus défoncent la neige
    img = fond("foret").crop((330, 960, 750, 1707)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(9)); froid(d=(-.3, -.9)); ims, d, P = calque(0, 0, W, H, 1.2, PEAU); p = t * 13; dk = shade_of(PEAU, .5)
    for s in (-1, 1): a = max(0, S(p) * s); x = 540 + s * (190 + 40 * a); y = 1560 - 430 * a; limb(d, [P(x - s * 40, -100), P(x + s * 30, 640 - 300 * a), P(x, y - 120)], 135, PEAU); d.ellipse([*P(x + s * 30 - 84, 560 - 300 * a), *P(x + s * 30 + 84, 730 - 300 * a)], fill=PEAU); d.arc([*P(x + s * 30 - 56, 590 - 300 * a), *P(x + s * 30 + 56, 700 - 300 * a)], 10, 190, fill=dk, width=9); d.line([P(x + s * 26, 760 - 300 * a), P(x + 6, y - 190)], fill=dk, width=8); d.polygon([P(x - 74, y - 150), P(x + 74, y - 150), P(x + 124, y + 30), P(x - 124, y + 30)], fill=PEAU); [d.ellipse([*P(x + z * 48 - 32, y - 14), *P(x + z * 48 + 32, y + 66)], fill=light_of(PEAU, .3), outline=dk, width=5) for z in (-2, -1, 0, 1, 2)]; [d.line([P(x + z * 30, y - 120), P(x + z * 46, y - 6)], fill=dk, width=6) for z in (-1, 0, 1)]
    relief(img, ims, 0, 0, 900, 1.2); f = abs(math.cos(p)); debris(img, .06 + .30 * (1 - f), 24, 540 - 190 * (1 if S(p) > 0 else -1), 1600, (214, 226, 242), 900, 5, 1500, (8, 30)); fog(img, 1450, t, 200, .7, (206, 220, 240)); neige(img, t, 170, 300, 700, gros=2); return cam(img, t, 1.05, shake=12)
def sprite_sapin():
    if "sap" not in _C: c = Cv(700, 1400, im=Image.new("RGBA", (1400, 2800), (0, 0, 0, 0))); sapin_neige(c, 350, 1380, 1340, 77, (30, 52, 60)); _C["sap"] = c.im.resize((700, 1400), Image.LANCZOS)
    return _C["sap"]
def v_arbres(t, e, u):              # par la fenêtre : les arbres tombent un par un, vers toi
    img = fond("foret"); froid(); sp = sprite_sapin(); scp096(img, 540, 1130 + 90 * u, 230 + 200 * u, walk=t * 16, aL=(70, 100), aR=(70, 100), ombre=.35, jaw=.6)
    for i, (x, by, s, t0, sg) in enumerate(((330, 1190, .42, -.1, 1), (760, 1230, .50, .10, -1), (180, 1420, .72, .28, 1), (900, 1500, .82, .46, -1))):
        k = cl((u - t0) / .30) ** 2; a = -sg * 82 * k; q = sp.resize((int(700 * s), int(1400 * s)), Image.BICUBIC); z = Image.new("RGBA", (int(2900 * s), int(2900 * s)), (0, 0, 0, 0)); z.paste(q, (int(1100 * s), int(70 * s))); z = z.rotate(a, Image.BICUBIC); img.paste(z.convert("RGB"), (int(x - 1450 * s), int(by - 1450 * s)), z.getchannel("A")); (lueur(img, x + sg * 500 * s, by, 400 * s, (226, 236, 250), .7 * (1 - cl((u - t0 - .3) / .25))) if k >= 1 else None)
    neige(img, t, 170, 300, 400, gros=1.3); return cam(img, t, 1.05, shake=8)
def porte(t, a=0): img = fond("porte"); lueur(img, 540, 1000, 900, (255, 150, 70), .10 + .05 * S(t * 12)); return assombrir(img, a) if a else img
def v_bloque(t, e, u):              # tu pousses une armoire devant la porte
    img = porte(t); chaud(d=(-.5, -.6)); k = ease(u * 1.15); x = 690 - 320 * k; toi(img, x + 400, 1800, 980, expr="peur", look=(-.18, 0), incline=14, walk=t * 9, aL=(70, 100), aR=(-30, -70)); ims, d, P = calque(0, 560, W + 300, 1800, 1.4, (96, 60, 40)); c = (112, 70, 46); d.rectangle([*P(x - 270, 640), *P(x + 270, 1690)], fill=c); d.rectangle([*P(x - 300, 600), *P(x + 300, 660)], fill=light_of(c, .14))
    for s in (-1, 1): d.rectangle([*P(x + s * 135 - 118, 690), *P(x + s * 135 + 118, 1620)], fill=shade_of(c, .15), outline=shade_of(c, .5), width=9); [d.rectangle([*P(x + s * 135 - 84, a), *P(x + s * 135 + 84, b)], outline=shade_of(c, .4), width=7) for a, b in ((730, 1120), (1170, 1580))]; d.ellipse([*P(x + s * 28 - 13, 1130), *P(x + s * 28 + 13, 1156)], fill=(206, 164, 90))
    [d.line([P(x - 262, v), P(x + 262, v + 5 * S(v))], fill=shade_of(c, .22), width=3) for v in range(690, 1680, 37)]; relief(img, ims, 0, 560, 900, 1.4); ombre_sol(img, x, 1704, 300, 24, .7); braises(img, t); return cam(img, t, 1.03, shake=3)
def v_verrou(t, e, u):              # très gros plan : le verrou claque
    img = fond("porte").crop((420, 700, 960, 1660)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)); chaud(d=(-.4, -.8)); k = ease((u - .25) / .25); ims, d, P = calque(0, 500, W, 1500, 1.4, (90, 94, 100)); c = (92, 96, 104); x = 300 + 330 * k
    d.rounded_rectangle([*P(90, 700), *P(700, 1060)], radius=26, fill=(58, 60, 66)); [d.ellipse([*P(a - 22, b - 22), *P(a + 22, b + 22)], fill=(130, 134, 140)) for a in (140, 650) for b in (745, 1015)]; d.rounded_rectangle([*P(820, 740), *P(1010, 1020)], radius=20, fill=(58, 60, 66)); d.rounded_rectangle([*P(x - 230, 820), *P(x + 330, 940)], radius=56, fill=c); d.line([P(x - 200, 842), P(x + 300, 842)], fill=(206, 212, 220), width=12); [d.rounded_rectangle([*P(a, 790), *P(a + 70, 970)], radius=14, fill=(72, 76, 82)) for a in (190, 560)]; d.rounded_rectangle([*P(x - 40, 900), *P(x + 20, 1130)], radius=26, fill=c)
    relief(img, ims, 0, 500, 700, 1.4); hx, hy = x + 10, 1150; ims, d, P = calque(0, 900, W, H, 1.4, SKIN); limb(d, [P(hx + 260, 2000), P(hx + 130, 1500)], 270, (150, 60, 48)); limb(d, [P(hx + 110, 1440), P(hx + 40, 1270)], 220, SKIN); [limb(d, [P(hx + 60 - z * 20, 1230 + z * 8), P(hx - 56 + z * 8, 1090 + z * 52)], 66, SKIN) for z in range(3)]; limb(d, [P(hx + 90, 1240), P(hx + 60, 1080)], 72, SKIN); relief(img, ims, 0, 900, 600, 1.4); (lueur(img, 860, 880, 200, (255, 236, 190), .9 * (1 - cl((u - .5) / .15))) if u > .48 else None); braises(img, t); return cam(img, t, 1.02, shake=9 if .48 < u < .62 else 0)
def v_silence(t, e, u):             # l'oreille contre le bois
    img = porte(t, .30); chaud(d=(-.7, -.4)); lueur(img, 160, 1500, 520, (255, 150, 70), .32 + .05 * S(t * 12)); toi(img, 700, 2050, 1500, expr="inquiet", look=(.12 * S(t * 2.4), -.02), incline=9 - 3 * ease(u), aL=(95, 224), aR=(14, 6)); d = ImageDraw.Draw(img); z = .5 + .5 * S(t * 3); [d.ellipse([220 - 26 * i, 940 - 26 * i, 220 + 26 * i, 940 + 26 * i], outline=(255, 220, 170), width=2) for i in ()]; braises(img, t); return img
def v_poignee(t, e, u):             # la poignée tourne toute seule
    img = fond("porte").crop((480, 640, 960, 1493)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)); chaud(d=(-.4, -.8)); a = -34 * ease((u - .25) / .5) + 2 * S(t * 40) * (u > .25); ims, d, P = calque(200, 500, 1000, 1500, 1.4, (120, 100, 70)); d.rounded_rectangle([*P(480, 620), *P(720, 1300)], radius=40, fill=(74, 70, 68)); [d.ellipse([*P(600 - 20, b - 20), *P(600 + 20, b + 20)], fill=(150, 146, 140)) for b in (670, 1250)]; d.ellipse([*P(566, 1090), *P(634, 1158)], fill=(10, 8, 10)); d.polygon([P(582, 1130), P(618, 1130), P(630, 1220), P(570, 1220)], fill=(10, 8, 10)); relief(img, ims, 200, 500, 700, 1.4)
    ims, d, P = calque(100, 500, 1000, 1300, 1.4, (190, 150, 84)); c = (190, 150, 84); limb(d, [P(600, 860), P(420, 860), P(250, 880)], 78, c); d.ellipse([*P(540, 800), *P(660, 920)], fill=light_of(c, .2)); d.line([P(590, 836), P(260, 852)], fill=(255, 236, 180), width=12); ims = ims.rotate(-a, Image.BICUBIC, center=P(600, 860)); relief(img, ims, 100, 500, 600, 1.4); lueur(img, 600, 1125, 90, (200, 220, 255), .5 * ease((u - .5) / .2)); braises(img, t); return img
def trou(img, cx, cy, rx, ry, seed, z=None):
    r = np.random.default_rng(seed); p = [(cx + math.cos(a) * rx * q, cy + math.sin(a) * ry * q) for a, q in zip(np.linspace(0, 6.28, 19)[:-1], np.where(np.arange(18) % 2, r.uniform(.62, .8, 18), r.uniform(.95, 1.25, 18)))]; m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(p, fill=255); img.paste(z or Image.new("RGB", (W, H), (12, 20, 38)), (0, 0), m); d = ImageDraw.Draw(img); d.line(p + [p[0]], fill=(196, 148, 98), width=11, joint="curve"); d.line([(x + 5, y + 7) for x, y in p + [p[0]]], fill=(48, 28, 20), width=6, joint="curve")
def v_mains(t, e, u):               # deux mains blanches traversent la porte
    img = porte(t); froid(1.1, (0, -.7)); z = fond("foret").filter(ImageFilter.GaussianBlur(8)); neige(z, t, 120, 200, 300)
    for i, (x, y, t0, s) in enumerate(((330, 760, .0, -1), (740, 960, .16, 1))):
        k = ease((e - t0) / .13)
        if k <= 0: continue
        trou(img, x, y, 105 * k, 235 * k, 4 + i, z); ims, d, P = calque(0, 0, W, H, 1.2, PEAU); w = S(t * 9 + i * 2); m = (x + s * (30 + 70 * w), y + 470 * k + 40 * S(t * 7 + i)); el = (x + s * 120, y + 190 * k); limb(d, [P(x, y - 20), P(*el), P(*m)], 74, PEAU); d.line([P(x, y), P(*el), P(*m)], fill=shade_of(PEAU, .3), width=6, joint="curve"); hand(d, P(*m), P(*el), 2300, light_of(PEAU, .3), 2.4); relief(img, ims, 0, 0, 700, 1.2); debris(img, e - t0, 26, x, y, (150, 100, 64), 1300, 7 + i)
    fog(img, 700, t, 120, .3, (200, 214, 236)); return cam(img, t, 1.05, shake=14 * max(.25, 1 - e))
def v_face(t, e, u):                # il se courbe sous le plafond, tu es tout petit
    img = salon(t, .12); froid(1.0, (.6, -.6)); k = ease(u); ombre_sol(img, 700, 1650, 210, 28); scp096(img, 720 - 60 * k, 1650 + 60 * k, 1360 + 80 * k, walk=t * 6, aL=(40 + 20 * k, 62), aR=(24, 20), tilt=-.24 + .08 * S(t * 7), jaw=.12 + .2 * u, incline=5); chaud(); ombre_sol(img, 230, 1780, 150, 20); toi(img, 230 - 30 * k, 1780, 640, expr="peur", look=(.14, -.16), walk=t * 9, aL=(50, 130), aR=(50, 130)); braises(img, t); return img
def v_cri(t, e, u):                 # la mâchoire s'ouvre jusqu'à la poitrine
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(12)), .45); lueur(img, 150, 1500, 700, (255, 130, 60), .4); froid(1.4, (.4, -.8)); k = ease(u * 1.7); q = 2500 + 420 * k; scp096(img, 540, 3000 + 380 * k, q, jaw=k * (1 + .06 * S(t * 40)), aL=(80, 150), aR=(80, 150), tilt=.05 * S(t * 23)); return cam(img, t, 1.05, shake=4 + 16 * k)
def v_lune(t, e, u):                # sur le toit : il hurle à la lune
    c = "lun"
    if c not in _C: z = Cv(); ciel(z, 1500, 30); lune(z, 560, 760, 380); z.p([(0, 1500), (1080, 1180), (1080, H), (0, H)], (44, 32, 34)); z.p([(0, 1440), (1080, 1120), (1080, 1200), (0, 1520)], (196, 212, 236)); [z.l([(i * 120 - 200, H), (i * 120, 1480 - i * 34)], 6, (28, 20, 22)) for i in range(12)]; z.light([(560, 760, 800, 900, NUIT, 1.0)], (.30, .34, .44)); z.noise(3, 3); _C[c] = z.out()
    img = _C[c].copy(); froid(1.5); k = ease(u * 1.6); loup(img, 560, 1370, 960, ombre=.80, hurle=True, tilt=.30 * (1 - k) + .03 * S(t * 20), aL=(40 + 26 * k, 70), aR=(40 + 26 * k, 70)); fog(img, 1250, t, 90, .5, (170, 190, 220)); neige(img, t, 150, 300, 300, gros=1.3); return img
def v_toit(t, e, u):                # il tombe à travers le toit, entre toi et lui
    img = salon(t, .10); froid(1.1); k = cl(e / .20) ** 2; z = Image.new("RGB", (W, H), (30, 46, 80)); lueur(z, 540, 90, 500, (190, 210, 240), .9); neige(z, t, 100, 60, 500); trou(img, 540, 120, 380, 210, 9, z); faisceau(img, (330, 750, 150), (180, 900, 1700), (190, 212, 246), .30, 30); scp096(img, 880, 1560, 1120, aL=(60, 100), aR=(60, 100), jaw=.3, tilt=.14, ombre=.12, incline=-7 * k); chaud(); toi(img, 170, 1720, 620, expr="peur", look=(.14, -.14), walk=t * 9, aL=(80, 150), aR=(80, 150)); froid(1.2); y = 1720 - 1500 * (1 - k); ombre_sol(img, 520, 1724, 300 * k, 36); loup(img, 520, y, 1120 - 60 * math.exp(-max(0, e - .2) * 8), aL=(70 - 30 * ease((e - .25) / .3), 60), aR=(70 - 30 * ease((e - .25) / .3), 60), gueule=.8, look=.5); debris(img, e, 40, 540, 260, (120, 78, 50), 900, 4, 2400); braises(img, t); return cam(img, t, 1.05, shake=20 * math.exp(-max(0, e - .2) * 4) if e > .18 else 3)
def gros_loup(t, e, u, faim=False):
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(11)), .30); lueur(img, 160, 1500, 640, (255, 140, 60), .45); chaud(d=(-.7, -.5), k=1.2); k = ease(u); loup(img, 540, 2560 + 140 * k, 2050 + 160 * k, gueule=.25 + .12 * S(t * 3), look=.35 * (1 - k) if faim else .25 * S(t * 2), tilt=.08 * S(t * 2.2), aL=(30, 120) if faim else (24, 10), aR=(30, 120) if faim else (24, 10), bave=faim); braises(img, t); neige(img, t, 60, 100, 300); return img
def v_loup(t, e, u): return gros_loup(t, e, u)
def v_faim(t, e, u): return gros_loup(t, e, u, True)
def v_combat(t, e, u):              # griffes contre os
    img = salon(t, .06); froid(1.0, (.4, -.8)); a = S(t * 11); dx = 60 * S(t * 5); ombre_sol(img, 540, 1690, 420, 40); scp096(img, 740 + dx, 1680, 1200, aL=(96 + 24 * a, 120), aR=(110 - 30 * a, 60), walk=t * 9, jaw=.8, tilt=.24 * S(t * 7), incline=9 * S(t * 5)); chaud(); loup(img, 380 + dx, 1700, 1080, aL=(50, 90 + 40 * a), aR=(100 + 40 * a, 118 + 30 * a), walk=t * 9 + 1, gueule=.8 + .2 * a, look=.8, incline=-9 * S(t * 5)); debris(img, (e * 1.4) % .7, 18, 560 + dx, 1000, (170, 120, 80), 900, int(e * 1.4 / .7) + 2); braises(img, t); return cam(img, t, 1.08, (560, 1000), shake=16)
def v_griffes(t, e, u):             # la patte s'abat : trois griffures
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(9)), .3); froid(1.3, (.4, -.8)); k = ease(e / .22); scp096(img, 560 + 40 * k, 2750, 2700, jaw=.5, aL=(20, 20), aR=(20, 20), incline=-5 * k); d = ImageDraw.Draw(img)
    for i in range(3): a, b = (820 - i * 100, 560 + i * 60), (820 - i * 100 - 460 * k, 560 + i * 60 + 640 * k); m = lerp(a, b, .5); d.polygon([a, (m[0] + 22, m[1] + 12), b, (m[0] - 22, m[1] - 12)], fill=(60, 48, 54)); d.line([a, b], fill=(255, 250, 236), width=5)
    chaud(); ims, d, P = calque(-100, 300, W + 100, H, 1.2, POIL); mx, my = 800 - 500 * k, 640 + 640 * k; limb(d, [P(mx + 700, my + 460), P(mx, my)], 230, POIL); fur(d, P(mx + 600, my + 400), P(mx, my), 240, 900, POIL, np.random.default_rng(3), 240, 90); hand(d, P(mx, my), P(mx + 300, my + 160), 3600, shade_of(POIL, .35), 1.5, True); relief(img, ims, -100, 300, 900, 1.2); return cam(img, t, 1.05, shake=14 * (1 - u))
def v_ombres(t, e, u):              # vu de dehors : leurs ombres dans la fenêtre, le chalet tremble
    if "om" not in _C: z = Cv(); rondins(z, 0, 0, W, H, 8, 110, (70, 50, 42)); z.r((150, 420, 930, 1360), (44, 28, 22)); z.light([(540, 900, 700, 900, NUIT, .8)], (.30, .34, .44)); z.r((190, 460, 890, 1320), (255, 190, 100)); z.soft(lambda d: d.rectangle([190, 1000, 890, 1320], fill=255), 60, (226, 110, 50), .7); z.p([(110, 1360), (970, 1360), (1000, 1440), (80, 1440)], (206, 220, 240)); z.noise(3, 2); _C["om"] = z.out()
    img = _C["om"].copy(); a = S(t * 12); fl = .86 + .14 * S(t * 17)
    def deux(m): scp096(m, 690 + 40 * a, 1560, 1050, aL=(100 + 30 * a, 120), aR=(90, 60), jaw=.9, tilt=.3 * S(t * 8)); loup(m, 380 + 40 * a, 1580, 980, aL=(40, 80), aR=(100 - 40 * a, 130), gueule=.9, look=.9, incline=-10 * a)
    k = sil(deux, 6); w = Image.new("L", (W, H), 0); ImageDraw.Draw(w).rectangle([190, 460, 890, 1320], fill=235); img = img.point(lambda v: int(v * fl)); img.paste((34, 14, 14), (0, 0), ImageChops.multiply(k, w)); d = ImageDraw.Draw(img); d.rectangle([526, 460, 554, 1320], fill=(44, 28, 22)); d.rectangle([190, 870, 890, 896], fill=(44, 28, 22)); (d.line([(700, 460), (640, 640), (720, 760), (610, 870)], fill=(255, 244, 220), width=5) if u > .4 else None); lueur(img, 540, 900, 700, (255, 160, 80), .25); debris(img, e, 24, 540, 60, (226, 236, 250), 500, 6, 1800, (8, 40)); neige(img, t, 160, 260, 300, gros=1.6); return cam(img, t, 1.05, shake=12)
def v_sac(t, e, u):                 # le sac descend sur sa tête
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(8)), .22); lueur(img, 160, 1500, 600, (255, 140, 60), .4); chaud(d=(-.6, -.6)); k = ease((u - .30) / .28); loup(img, 540, 2150, 1720, aL=(140 - 8 * k, 206 + 8 * k), aR=(140 - 8 * k, 206 + 8 * k), gueule=.6, look=0); froid(1.1, (.3, -.8)); scp096(img, 540 + 8 * S(t * 30) * (1 - k), 2620, 2000, jaw=.8 * (1 - k), sac=max(.02, k), aL=(30 + 40 * (1 - k), 60 + 60 * (1 - k)), aR=(30 + 40 * (1 - k), 60 + 60 * (1 - k)), tilt=.16 * S(t * 12) * (1 - k)); braises(img, t); return cam(img, t, 1.04, shake=8 if .5 < u < .66 else 2)
def v_calme(t, e, u):               # il s'assoit, le sac sur la tête
    img = salon(t); chaud(d=(-.8, -.4)); k = ease(u * 2.2); ombre_sol(img, 560, 1700, 300, 36); scp096(img, 560, 1700 - 40 * (1 - k), 1560, assis=True, sac=1, aL=(34 - 14 * k, -8), aR=(34 - 14 * k, -8), tilt=.10 + .07 * S(t * 1.8)); braises(img, t); neige(img, t, 50, 60, 260); return img
def v_soulage(t, e, u):             # tu glisses contre le mur, tu souffles
    img = salon(t).crop((300, 500, 1080, 1887)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)); chaud(); k = ease(u * 1.6); toi(img, 540, 2150 + 130 * k, 1560, expr="inquiet" if u < .5 else None, smile=u >= .5, look=(-.10 + .1 * k, .06 * k), aL=(16, 6), aR=(30 + 70 * k, 60 + 112 * k), tilt=.08 * k); fog(img, 620, t, 60, .12 * k, (230, 230, 236)); braises(img, t); return img
def v_retourne(t, e, u):            # le loup, de dos… il tourne la tête
    img = salon(t, .15); chaud(d=(-.8, -.3), k=1.3); froid(.9); scp096(img, 860, 1600, 900, assis=True, sac=1, ombre=.2, tilt=.1); chaud(d=(-.8, -.3), k=1.3); k = ease((u - .25) / .4); ombre_sol(img, 470, 1740, 300, 36); loup(img, 470, 1740, 1220 + 40 * u, dos=k < .5, look=-.9 + .9 * k if k >= .5 else .6 * k, ombre=.25, aL=(26 + 12 * k, 14), aR=(26 + 12 * k, 14), tilt=.10 * k); braises(img, t); return img
def v_montre(t, e, u):              # A : tu montres la photo au loup
    img = assombrir(salon(t), .10); chaud(d=(-.6, -.6)); loup(img, 690, 2050, 1200, look=-.6, gueule=.2, tilt=-.10 * ease(u)); k = ease(u * 2); o = toi(img, 230, 2330, 1100, back=True, aR=(40 + 60 * k, 60 + 100 * k), aL=(16, 8)); photo(img, o[1][0] + 10, o[1][1] - 110, .36, -8 + 4 * S(t * 9)); braises(img, t); return img
def v_arrache(t, e, u):             # B : ta main tire sur le sac
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(8)), .25); lueur(img, 160, 1500, 600, (255, 140, 60), .4); froid(1.1, (.4, -.8)); k = ease((u - .35) / .5); scp096(img, 480, 2880, 2000, sac=1 - .42 * k, jaw=.5 * k, tilt=.05 * S(t * 20)); chaud(d=(-.4, -.8)); ims, d, P = calque(300, 300, W + 300, 1800, 1.4, SKIN); y = 1020 - 170 * k; limb(d, [P(1200, y + 560), P(850, y + 150)], 200, (150, 60, 48)); limb(d, [P(830, y + 130), P(690, y + 10)], 150, SKIN); [limb(d, [P(690 + z * 14, y - 10 + z * 40), P(545 + z * 10, y - 50 + z * 46)], 54, SKIN) for z in range(4)]; limb(d, [P(690, y + 60), P(580, y + 150)], 58, SKIN); relief(img, ims, 300, 300, 600, 1.4); braises(img, t); return cam(img, t, 1.03, shake=3 + 5 * k)
def v_triangle(t, e, u):            # le décompte : le loup avance, l'autre remue sous son sac
    img = salon(t, .15); froid(.9); scp096(img, 880, 1720, 860, assis=True, sac=1, tilt=.22 * S(t * 6), ombre=.15); chaud(d=(-.7, -.4)); k = ease(u); loup(img, 540 - 60 * (1 - k), 2160 + 420 * k, 1080 + 420 * k, walk=t * 5, gueule=.4 + .4 * k, look=.1, aL=(40 + 40 * k, 60 + 60 * k), aR=(40 + 40 * k, 60 + 60 * k), bave=True); braises(img, t); return img
def v_perdue(t, e, u):              # la photo dans la neige, une main blanche la ramasse
    img = fond("montagne").crop((0, 1430, 276, 1920)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)); froid(1.0, (-.4, -.8)); k = ease((u - .40) / .35); photo(img, 540, 960 + 5 * S(t * 7), .92, 12 + 2 * S(t * 6)); ims, d, P = calque(0, 0, W + 200, H, 1.2, PEAU); m = (1240 - 420 * k, 1500 - 300 * k); el = (1500 - 380 * k, 1900 - 200 * k); limb(d, [P(*el), P(*m)], 92, PEAU); d.line([P(*el), P(*m)], fill=shade_of(PEAU, .3), width=7); hand(d, P(*m), P(*el), 2900, light_of(PEAU, .3), 2.4); relief(img, ims, 0, 0, 800, 1.2); neige(img, t, 170, 200, 300, gros=2); return img
def v_fin(t, e, u):                 # le chalet : la lumière s'éteint, deux yeux dans la forêt
    img = fond("chalet"); froid(); on = 0 if u > .55 or .34 < u < .40 or .46 < u < .49 else 1; [lueur(img, a, 1050, 170, (255, 190, 100), .5) for a in (365, 725) if on]
    if not on: d = ImageDraw.Draw(img); [d.rectangle([a, 988, a + 110, 1114], fill=(22, 26, 40)) for a in (310, 670)]; d.ellipse([523, 673, 577, 727], fill=(22, 26, 40)); [d.rectangle([a + 51, 988, a + 59, 1114], fill=(40, 28, 24)) for a in (310, 670)]; img = assombrir(img, .18)
    k = ease((u - .56) / .14); scp096(img, 540, 3150 - 330 * k, 1600, ombre=.22, jaw=.15 + .6 * ease((u - .78) / .12), tilt=.10 * S(t * 9)) if u > .56 else None; neige(img, t, 170, 220, 280, gros=1.3); return img
def v_quatre(t, e, u):              # une loupe passe sur la photo : 4 pixels blancs
    img = fond("table").filter(ImageFilter.GaussianBlur(4)); chaud(d=(-.4, -.8)); photo(img, 540, 900, 1.25, 2); k = ease(u * 1.7); cx, cy, r = 980 - 440 * k, 1560 - 660 * k, 330; z = Image.new("RGB", (2 * r, 2 * r), (74, 66, 54)); d = ImageDraw.Draw(z); g = np.random.default_rng(4); q = 82; ox, oy = r - q + int(300 * (1 - k)), r - q + int(300 * (1 - k))
    for i in range(-9, 10):
        for j in range(-9, 10): v = int(g.integers(-13, 14)); on = i in (0, 1) and j in (0, 1); c = (252, 250, 240) if on else (96 + v, 86 + v, 68 + v); d.rectangle([ox + i * q, oy + j * q, ox + i * q + q - 4, oy + j * q + q - 4], fill=c)
    lueur(z, ox + q, oy + q, 230, (255, 255, 240), .35 + .15 * S(t * 9)); m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255); x, y = int(cx - r), int(cy - r)
    ims, d, P = calque(0, 300, W + 300, H + 200, 1.3, (70, 50, 40)); limb(d, [P(cx + r * .74, cy + r * .74), P(cx + r * 2.0, cy + r * 2.0)], 96, (96, 58, 38)); limb(d, [P(cx + r * .70, cy + r * .70), P(cx + r * .98, cy + r * .98)], 70, (196, 160, 90)); a = P(cx, cy); f = r * 1.3; d.ellipse([a[0] - f - 40, a[1] - f - 40, a[0] + f + 40, a[1] + f + 40], fill=(196, 160, 90)); relief(img, ims, 0, 300, 700, 1.3)
    img.paste(z, (x, y), m); d = ImageDraw.Draw(img); d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(70, 52, 30), width=7); d.arc([cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30], 190, 250, fill=(255, 255, 255), width=12); braises(img, t); return img
def v_oeil(t, e, u):                # ton œil : il est déjà dedans
    k = "oeil"
    if k not in _C:
        c = Cv(); c.grad((0, 0, W, H), (232, 224, 220), (206, 192, 190)); c.soft(lambda d: d.ellipse([-60, 480, 1140, 1440], fill=255), 60, (150, 120, 126), .55); c.p([(40 + 1000 * v, 960 - 330 * math.sin(math.pi * v) ** .8) for v in np.linspace(0, 1, 40)] + [(1040 - 1000 * v, 960 + 270 * math.sin(math.pi * v) ** .8) for v in np.linspace(0, 1, 40)], (246, 242, 238)); r = np.random.default_rng(2)
        for s in (0, 1): [c.l([(90 + 900 * s, 960 + r.uniform(-60, 60)), (260 + 560 * s, 960 + r.uniform(-120, 120)), (330 + 420 * s, 960 + r.uniform(-120, 120))], 3, (206, 90, 90)) for _ in range(6)]
        c.e((290, 710, 790, 1210), (60, 36, 26)); [c.l([(540 + 120 * math.cos(a), 960 + 120 * math.sin(a)), (540 + 236 * math.cos(a), 960 + 236 * math.sin(a))], 7, jit((126, 82, 50), r, 26)) for a in np.arange(0, 6.28, .075)]; c.noise(3, 3); _C[k] = c.out()
    img = _C[k].copy(); q = 225 - 60 * ease(u * 1.6) + 5 * S(t * 11); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([540 - q, 960 - q, 540 + q, 960 + q], fill=255); z = Image.new("RGB", (W, H), (8, 8, 14)); lueur(z, 540, 960, 260, (120, 160, 210), .5); froid(); scp096(z, 540, 960 + 330 + 250 * u, 420 + 330 * u, walk=t * 12, jaw=.7, aL=(60, 100), aR=(60, 100)); img.paste(z, (0, 0), m); d = ImageDraw.Draw(img); d.ellipse([610, 800, 690, 880], fill=(255, 255, 255)); d.ellipse([440, 1060, 474, 1094], fill=(240, 240, 250))
    up = 330 - 70 * ease(1 - u) - 300 * max(0, 1 - abs(u - .30) / .07); arc = lambda h, b: [(40 + 1000 * v, 960 - h * math.sin(math.pi * v) ** .8) for v in np.linspace(0, 1, 40)]; d.polygon(arc(up, 0) + [(W, 940), (W, 0), (0, 0), (0, 940)], fill=(226, 214, 210)); d.line(arc(up, 0), fill=(40, 28, 28), width=20, joint="curve"); d.line([(x, y - 90) for x, y in arc(up, 0)][3:-3], fill=(176, 156, 156), width=10, joint="curve"); a = arc(up, 0); [d.line([a[i], (a[i][0] + (i - 20) * 5, a[i][1] - 74)], fill=(40, 28, 28), width=11) for i in range(3, 38, 3)]; d.line([(40 + 1000 * v, 960 + 270 * math.sin(math.pi * v) ** .8) for v in np.linspace(0, 1, 40)], fill=(120, 84, 84), width=12, joint="curve"); return cam(img, t, 1.05, shake=5)
def v_fenetre(t, e, u):             # il passe derrière la vitre, tu te baisses dessous
    if "fen" not in _C: z = fond("foret").crop((180, 560, 900, 1460)).resize((820, 1025), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)); _C["fen"] = z; c = Cv(); rondins(c, 0, 0, W, H, 12, 96); c.soft(lambda d: d.rectangle([90, 190, 990, 1300], fill=255), 26, a=.6); c.light([(540, 760, 700, 700, NUIT, .5), (100, 1600, 700, 600, FEU, .75)], (.26, .24, .29)); c.noise(4, 5); _C["fenm"] = c.out()
    img = _C["fenm"].copy(); z = Image.new("RGB", (W, H)); z.paste(_C["fen"], (130, 220)); froid(1.3, (0, -.8)); x = -60 + 1000 * u; scp096(z, x, 1900 + 14 * S(t * 7), 1560, walk=t * 5.5, tilt=.10, look=.8, jaw=.10, aL=(18, 20), aR=(18, 20)); neige(z, t, 150, 220, 300, gros=1.4); img.paste(z.crop((130, 220, 950, 1245)), (130, 220)); d = ImageDraw.Draw(img); c = (112, 74, 46); w = 34
    [d.rectangle(b, fill=c) for b in ((96, 186, 130, 1280), (950, 186, 984, 1280), (96, 186, 984, 220), (70, 1245, 1010, 1300), (540 - w // 2, 220, 540 + w // 2, 1245), (130, 700, 950, 700 + w))]; [d.line(b, fill=(170, 122, 80), width=5) for b in ((96, 188, 984, 188), (70, 1248, 1010, 1248), (132, 702, 948, 702))]; d.polygon([(130, 1245), (130, 1150), (300, 1210), (420, 1245)], fill=(214, 226, 242)); lueur(img, 40, 1700, 700, (255, 140, 60), .30 + .05 * S(t * 12)); chaud(d=(-.8, .2)); ombre_sol(img, 640, 1900, 260, 30); toi(img, 640 + 5 * S(t * 24), 2230, 960, expr="peur", look=(-.10 + .22 * u, -.14), aL=(40, 150), aR=(40, 150)); braises(img, t); return img
def v_saisi(t, e, u):               # ses doigts se referment sur ton bras
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(11)), .25); lueur(img, 150, 1500, 700, (255, 140, 60), .5); chaud(d=(-.6, -.7)); k = ease((u - .10) / .30); j = 10 * S(t * 31) * k; ims, d, P = calque(-100, 500, W + 100, 1700, 1.3, (170, 64, 52)); c = (170, 64, 52); limb(d, [P(-160, 1330 + j), P(760, 1090 + j)], 330, c); [d.line([P(x, 1290 - .26 * x - 118 + j), P(x + 50, 1290 - .26 * x + 118 + j)], fill=shade_of(c, .2), width=7) for x in range(-60, 760, 46)]; limb(d, [P(770, 1088 + j), P(850, 1066 + j)], 215, shade_of(c, .2)); limb(d, [P(880, 1060 + j), P(960, 1040 + j)], 165, SKIN); [limb(d, [P(960, 1000 + z * 34 + j), P(1090 - 40 * k, 950 + z * 62 + j)], 58, SKIN) for z in range(4)]; relief(img, ims, -100, 500, 700, 1.3)
    froid(1.2, (.4, -.8)); ims, d, P = calque(-100, -100, W + 100, 1800, 1.3, PEAU); dk = shade_of(PEAU, .45); oy = -520 * (1 - k); limb(d, [P(620, -260 + oy), P(470, 700 + oy + j)], 150, PEAU); d.line([P(610, -200 + oy), P(476, 660 + oy + j)], fill=dk, width=9); a = P(440, 830 + oy + j); d.ellipse([a[0] - 190, a[1] - 170, a[0] + 190, a[1] + 170], fill=PEAU)
    for i in range(4): x0 = 330 + i * 78; f = [P(x0, 860 + oy + j), P(x0 - 40 + i * 14, 1080 + oy * .8 + j), P(x0 - 30 + i * 14 + 60 * k, 1300 + oy * .5 + j - 40 * k), P(x0 - 40 + i * 14 + 120 * k, 1440 - 110 * k + j)]; [limb(d, [f[n], f[n + 1]], w, PEAU) for n, w in ((0, 82), (1, 70), (2, 58))]; d.line(f, fill=shade_of(PEAU, .22), width=6, joint="curve"); [d.arc([f[n][0] - 30, f[n][1] - 30, f[n][0] + 30, f[n][1] + 30], 200, 340, fill=dk, width=6) for n in (1, 2)]
    relief(img, ims, -100, -100, 700, 1.3); [lueur(img, 330 + i * 96, 1180, 60, (200, 226, 255), .25 * k) for i in range(4)]; fog(img, 1150, t, 60, .3 * k, (210, 226, 246)); braises(img, t); return cam(img, t, 1.04, shake=3 + 12 * k * max(0, 1 - e))
def v_projette(t, e, u):            # il projette le loup contre la cheminée
    img = salon(t, .06); k = ease(e / .32); f = cl((e - .30) / .10); froid(1.0, (.4, -.8)); ombre_sol(img, 850, 1690, 190, 26); scp096(img, 850, 1690, 1240, aL=(70 + 34 * k, 90 + 10 * k), aR=(60, 40), jaw=.5 + .4 * k, tilt=-.14, incline=7 * (1 - k)); chaud(); y = 1660 - 260 * math.sin(math.pi * min(1, k)) * .6 + 130 * ease((e - .5) / .5); loup(img, 700 - 440 * k, y, 1000, aL=(110, 150), aR=(110, 150), gueule=.9, incline=-10 - 22 * k + 14 * ease((e - .5) / .5), look=.4, walk=t * 10)
    if f > 0: debris(img, e - .30, 34, 230, 1000, (124, 116, 112), 1100, 6, 2100, (16, 60)); r = np.random.default_rng(3); [lueur(img, 230 + math.cos(a) * s * (e - .3), 1300 + math.sin(a) * s * (e - .3), 26, (255, 180, 80), max(0, 1 - (e - .3) * .8)) for a, s in zip(r.uniform(-3.1, -.05, 26), r.uniform(300, 1300, 26))]
    braises(img, t); return cam(img, t, 1.06, shake=22 * math.exp(-max(0, e - .3) * 4) if f else 5)

def base(i, e, u, t):
    if i == 100:      # portrait du tueur (duel de l'intro) : visage vers (540, 960)
        img = fond("foret").filter(ImageFilter.GaussianBlur(7)); froid(1.4, (.5, -.8)); scp096(img, 540, 2740 + 60 * u, 2050 + 120 * u, jaw=.25 + .5 * ease((u - .3) / .3), tilt=.06 * S(t * 15), aL=(70, 130), aR=(70, 130)); neige(img, t, 150, 400, 260, gros=1.5); return img
    img = assombrir(fond("salon").filter(ImageFilter.GaussianBlur(9)), .15); lueur(img, 150, 1300, 700, (255, 140, 60), .5); chaud(d=(-.7, -.5), k=1.3); loup(img, 540, 2500 + 50 * u, 1760 + 90 * u, gueule=.3 + .6 * ease((u - .45) / .2), tilt=.06 * S(t * 4), aL=(50, 130), aR=(50, 130)); braises(img, t); return img

B = None
SHOTS = {      # scène -> [(moment, plan)]
 0: [(0, v_chalet), (.48, v_trouve)],
 1: [(0, v_photo), (.52, v_pixels)],
 2: [(0, v_lache)],
 3: [(0, v_montagne), (.48, v_pleure)],
 4: [(0, v_dossier), (.44, v_regarde)],
 5: [(0, v_balles), (.62, v_mur)],
 6: [(0, v_course)],
 7: [(0, v_traces), (.48, v_arbres)],
 8: [(0, v_bloque), (.60, v_verrou)],
 9: [(0, v_silence), (.50, v_poignee)],
 10: [(0, v_mains)],
 11: [(0, v_face), (.42, v_cri)],
 12: [(0, v_lune), (.27, v_toit), ("dit", v_loup)],
 13: [(0, v_combat), (.36, v_griffes), (.64, v_ombres)],
 14: [(0, v_sac)],
 15: [(0, v_calme), (.55, v_soulage)],
 16: [(0, v_retourne), ("dit", v_faim)],
 17: [(0, v_montre), (.27, v_arrache), (.50, v_triangle)],      # le choix A / B, puis le décompte
 20: [(0, v_quatre), (.52, v_oeil)], 21: [(0, v_fenetre)], 22: [(0, v_saisi)], 23: [(0, v_projette)],
 18: [(0, v_perdue), (.50, v_fin)],                             # l'appel à commenter
}
PLAN_CHOIX = 17
CHOIX_ANIME = True
PARLANTS = (12, 16)
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {
 "v_chalet": [(0, 1.05, 540, 1050, "c")], "v_trouve": [(0, 1.08, 560, 1050, "c"), (.5, 1.5, 480, 950, "z")], "v_photo": [(0, 1.03, 540, 960, "c"), (.5, 1.7, 660, 930, "z")], "v_lache": [(0, 1.05, 540, 1050, "choc")],
 "v_montagne": [(0, 1.05, 540, 960, "c"), (.45, 1.7, 500, 1180, "z")], "v_pleure": [(0, 1.05, 540, 1050, "c")], "v_dossier": [(0, 1.03, 540, 900, "c"), (.55, 1.4, 420, 800, "z")], "v_regarde": [(0, 1.05, 540, 960, "c"), (.45, 1.35, 540, 800, "choc")],
 "v_mur": [(0, 1.03, 540, 960, "choc")], "v_traces": [(0, 1.05, 540, 1100, "c")], "v_mains": [(0, 1.05, 540, 1000, "choc"), (.55, 1.3, 540, 1150, "c")], "v_cri": [(0, 1.05, 540, 960, "choc")], "v_toit": [(0, 1.03, 540, 1000, "choc")],
 "v_loup": [(0, 1.05, 540, 900, "choc")], "v_faim": [(0, 1.10, 540, 880, "choc")], "v_griffes": [(0, 1.05, 540, 960, "choc")], "v_sac": [(0, 1.03, 540, 900, "c")], "v_retourne": [(0, 1.05, 500, 1000, "c")], "v_triangle": [(0, 1.03, 540, 1000, "c")],
 "v_perdue": [(0, 1.05, 540, 1000, "c")], "v_fin": [(0, 1.03, 540, 1050, "c")],
 100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")],
}
ICONES = {"A": (1, .30), "B": (14, .85)}
