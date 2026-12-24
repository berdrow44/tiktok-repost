# DÉMO « narrateur = personnage + nuits comptées + monstre 3D » : le Père Noël du jardin
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max_peau_doom import *
from max_peau_doom import _M
from PIL import ImageFont, ImageFilter, ImageDraw, Image
_G = {}
def garde1(k, f):
    if k not in _G: _G[k] = f()
    return _G[k]
MONSTRE = "pere_noel"          # nom de la fiche 3D (monstre3d/rendus/<nom>)
import m3d as M3
def m3d(plan, i, h, col=None, a=1.0): return M3.image(MONSTRE, plan, i, h, col)
FX0, FY0, FX1, FY1 = 150, 130, 930, 1290          # la fenêtre
def _jardin():
    im = Image.new("RGB", (W, H)); y = np.linspace(0, 1, H)[:, None, None]; a = np.array((14, 20, 46)) * (1 - y) + np.array((74, 96, 150)) * y; im = Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype(np.uint8).copy()); lueur(im, 300, 300, 330, (170, 190, 235), .55); d = ImageDraw.Draw(im); d.ellipse([252, 252, 348, 348], fill=(228, 234, 250)); d.ellipse([276, 280, 296, 300], fill=(204, 212, 234)); r = np.random.default_rng(3)
    for _ in range(60): x, yy = r.uniform(0, W), r.uniform(100, 620); d.ellipse([x, yy, x + 3, yy + 3], fill=(170, 184, 220))
    for couche, (base, col, n, ht) in enumerate(((760, (32, 44, 82), 26, 190), (800, (20, 29, 58), 17, 290))):
        for i in range(n):
            x = i * W / (n - 1) + r.uniform(-20, 20); h = ht * r.uniform(.7, 1.15)
            for k in range(4): w = h * (.10 + .085 * k); yy = base - h + h * k * .22; d.polygon([(x, yy), (x + w, yy + h * .36), (x - w, yy + h * .36)], fill=col)
    d.polygon([(0, 790)] + [(x, 780 + 16 * S(x / 170)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], fill=(78, 100, 154)); d.polygon([(0, 960)] + [(x, 930 + 26 * S(x / 210 + 1)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], fill=(96, 120, 176)); d.polygon([(0, 1190)] + [(x, 1140 + 22 * S(x / 160 + 3)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], fill=(118, 142, 196))
    bois_, dk = (44, 34, 48), (26, 20, 32)              # la balançoire
    for a_, b in (((200, 700), (160, 1010)), ((200, 700), (250, 1000)), ((430, 700), (390, 1000)), ((430, 700), (476, 1010))): d.line([a_, b], fill=bois_, width=13)
    d.line([(185, 700), (445, 700)], fill=bois_, width=16); d.line([(185, 691), (445, 691)], fill=(214, 224, 244), width=8); [d.line([(x, 705), (x + 6, 915)], fill=dk, width=4) for x in (275, 350)]; d.rectangle([268, 912, 366, 926], fill=bois_); d.rectangle([268, 905, 366, 913], fill=(214, 224, 244)); return im
def _piece():             # le mur, les rideaux, l'appui de fenêtre ; None = trou de la vitre
    im = Image.new("RGB", (W, H), (28, 30, 62)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 26, H], fill=(24, 26, 55)) for x in range(0, W, 54)]
    ims, d, _ = calque(0, 0, W, H, 1.0, (46, 38, 46)); c = (52, 43, 58); d.rectangle([FX0 - 46, FY0 - 46, FX1 + 46, FY1 + 46], fill=c); d.rounded_rectangle([FX0 - 90, FY1 + 20, FX1 + 90, FY1 + 150], 12, fill=light_of(c, .10)); d.rectangle([FX0 - 70, 0, FX1 + 70, 62], fill=(38, 30, 42))
    for s in (-1, 1):
        x0 = 540 + s * 560; x1 = 540 + s * 372; L = [(x0, 30), (x1 + s * 20, 30)] + [(x1 + s * (10 + 34 * (v ** 1.5) + 10 * S(v * 9)), 30 + 1430 * v) for v in np.linspace(0, 1, 14)] + [(x0, 1470)]; d.polygon(L, fill=(104, 32, 44)); [d.line([(x1 + s * (50 + 46 * i), 40), (x1 + s * (82 + 42 * i), 1450)], fill=(66, 18, 32), width=13) for i in range(3)]
    lumiere(d=(-.2, -.9), rim=(150, 176, 235), sh=(14, 12, 34), ks=.7, kr=.4, cast=.5, co=(10, 18)); relief(im, ims, 0, 0, 1500, 1.0); m = Image.new("L", (W, H), 255); q = ImageDraw.Draw(m); q.rectangle([FX0, FY0, FX1, FY1], fill=0); [q.polygon([(540 + s * 392, FY0), (540 + s * 372, FY0), (540 + s * 372, FY1), (540 + s * 418, FY1)], fill=255) for s in ()]; return im, m
def _croisee(img):
    d = ImageDraw.Draw(img); c, l = (40, 33, 47), (92, 98, 140); d.rectangle([528, FY0, 552, FY1], fill=c); d.rectangle([FX0, 520, FX1, 542], fill=c); d.line([(528, FY0), (528, FY1)], fill=l, width=3); d.line([(FX0, 520), (FX1, 520)], fill=l, width=3)
def _enfant(img, t, peur=0.0):   # de dos, au bord du lit
    x, y = 540 + 4 * S(t * 1.7), 1640 + 5 * S(t * 2.3) + 30 * peur; ims, d, _ = calque(0, 0, W, H, 1.0, (58, 74, 130)); d.rounded_rectangle([60, 1700, 1020, 2050], 90, fill=(70, 82, 140)); d.rounded_rectangle([x - 190, y + 120, x + 190, 2050], 90, fill=(176, 70, 62)); d.rectangle([x - 52, y + 60, x + 52, y + 160], fill=(196, 150, 126)); [d.ellipse([x + s * 140 - 26, y - 34, x + s * 140 + 26, y + 40], fill=(196, 150, 126)) for s in (-1, 1)]; d.ellipse([x - 142, y - 160, x + 142, y + 104], fill=(78, 50, 38)); [d.polygon([(x + a, y - 120), (x + a + 60, y - 124), (x + a + 34 + b, y - 188)], fill=(78, 50, 38)) for a, b in ((-110, -30), (-54, 6), (0, 26), (50, 46))]
    for i in range(9): u = -1 + i / 4; d.line([(x + u * 40, y - 120), (x + u * 116, y - 10), (x + u * 104, y + 80)], fill=(52, 32, 26), width=6)
    lumiere(d=(0, -.95), rim=(150, 180, 245), sh=(12, 12, 36), ks=.8, kr=.8, cast=.4, co=(0, 20)); relief(img, ims, 0, 0, 900, 1.0)
def traits_nuits(img, n, u):
    d = ImageDraw.Draw(img); r = np.random.default_rng(5); y0, y1 = FY1 + 46, FY1 + 128
    for i in range(n):
        k = 1 if i < n - 1 else E(min(1, u * 1)); x = 400 + i * 62; a, b = r.uniform(-7, 7, 2)
        if i == 4: p, q = (372, y1 - 8), (620, y0 + 8)
        else: p, q = (x + a, y0), (x + b, y1)
        q = lerp(p, q, k); d.line([(p[0] + 3, p[1] + 3), (q[0] + 3, q[1] + 3)], fill=(14, 10, 18), width=12); d.line([p, q], fill=(240, 236, 224), width=8)
def fenetre(t, nuit, un, qui=None, i=0, h=0, x=0, bas=0, teinte=None, pas=0):
    """nuit = nombre de traits ; un = temps écoulé depuis le début de cette nuit ; monstre 3D dehors"""
    img = une_fois("jardin", _jardin).copy(); d = ImageDraw.Draw(img)
    for j in range(pas): v = j / 11; yy = 850 + 440 * v ** 1.5; xx = 660 - 90 * v + (1 if j % 2 else -1) * (10 + 34 * v); r = 7 + 27 * v; d.ellipse([xx - r, yy - r * .5, xx + r, yy + r * .5], fill=(58, 76, 126)); d.arc([xx - r, yy - r * .5, xx + r, yy + r * .5], 10, 170, fill=(168, 188, 232), width=max(2, int(r * .2)))
    if qui:
        s = m3d(qui, i, h, teinte)
        if qui == "debout": g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse([x - h * .22, bas - h * .115, x + h * .22, bas - h * .03], fill=120); img = Image.composite(Image.new("RGB", (W, H), (24, 32, 66)), img, g.filter(ImageFilter.GaussianBlur(max(2, h * .012))))
        img.paste(s, (int(x - s.width / 2), int(bas - s.height)), s)
    FF.neige(img, t); d = ImageDraw.Draw(img, "RGBA"); d.polygon([(700, FY0), (800, FY0), (470, FY1), (370, FY1)], fill=(200, 215, 255, 13)); d.polygon([(840, FY0), (870, FY0), (540, FY1), (510, FY1)], fill=(200, 215, 255, 13)); _croisee(img); p, m = garde1("piece", _piece); img.paste(p, (0, 0), m); traits_nuits(img, nuit, un / .12); _enfant(img, t)
    if un < .16: img = Image.blend(img, Image.new("RGB", (W, H), (196, 208, 236)), .85 * (1 - un / .16))      # une nuit passe
    return img
def zoomer(img, z, cy=760): w, h = W / z, H / z; x, y = (W - w) / 2, cy - h * cy / H; return img.resize((W, H), Image.BICUBIC, (x, y, x + w, y + h))
def v_n1(t, e, u): return zoomer(fenetre(t, 1, e, "debout", 6 - abs(int(t * 8) % 12 - 6), 250, 660, 880, (.40, .46, .62)), 1 + .10 * u, 820)
def v_n2(t, e, u): return fenetre(t, 2, e, "debout", 6 - abs(int(t * 8) % 12 - 6), 430, 650, 985, (.58, .64, .80), 4)
def v_n3(t, e, u): return fenetre(t, 3, e, "debout", 6 - abs(int(t * 8) % 12 - 6), 860, 690, 1330, (.80, .85, .95), 8)
def v_n4(t, e, u): img = fenetre(t, 4, e, "vitre", e * 15, 1330, 560, 1440); return secoue(zoomer(img, 1 + .16 * u, 760), t, 4 * u)
def v_n5(t, e, u): return zoomer(fenetre(t, 5, e, pas=12), 1 + .12 * E(u), 900)
def _chambre():
    im = Image.new("RGB", (W, H), (58, 34, 46)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 40, H], fill=(52, 30, 42)) for x in range(0, W, 84)]; d.rectangle([330, 200, 750, 1500], fill=(6, 5, 10)); im = im.filter(ImageFilter.GaussianBlur(3)); n = Image.new("L", (W, H), 0); ImageDraw.Draw(n).ellipse([-200, 760, 1280, 2300], fill=255); return Image.composite(im, assombrir(im, .80), n.filter(ImageFilter.GaussianBlur(170)))
def _pere(img, t, u, tel=False):       # de face, assis au bord du lit : il lit une histoire, puis lève les yeux vers toi
    x, y = 540, 1320 + 4 * S(t * 2.2); peur = vite(u, .55, .70); ims, d, _ = calque(0, 0, W, H, 1.0, (224, 170, 136)); P, B, CH = (224, 170, 136), (84, 54, 40), (70, 104, 92); k = 1.0
    d.rounded_rectangle([x - 300, y + 190, x + 300, 2100], 130, fill=CH); [d.line([(x + a, y + 210), (x + a * 1.05, 1920)], fill=shade_of(CH, .3), width=14) for a in (-220, -120, 120, 220)]; [d.line([(x - 290, yy), (x + 290, yy)], fill=shade_of(CH, .3), width=12) for yy in range(int(y) + 280, 1920, 95)]; d.polygon([(x - 90, y + 180), (x + 90, y + 180), (x, y + 290)], fill=P); d.rectangle([x - 62, y + 110, x + 62, y + 215], fill=shade_of(P, .2))
    [d.ellipse([x + s * 150 - 30, y - 30, x + s * 150 + 30, y + 50], fill=shade_of(P, .1)) for s in (-1, 1)]; d.ellipse([x - 150, y - 175, x + 150, y + 160], fill=P); d.polygon([(x - 152, y + 10), (x - 128, y + 30), (x - 70, y + 62), (x, y + 50), (x + 70, y + 62), (x + 128, y + 30), (x + 152, y + 10), (x + 128, y + 128), (x + 60, y + 188), (x - 60, y + 188), (x - 128, y + 128)], fill=B); d.polygon([(x - 156, y - 40), (x - 160, y - 130), (x - 90, y - 214), (x + 40, y - 226), (x + 130, y - 170), (x + 158, y - 40), (x + 124, y - 104), (x + 20, y - 128), (x - 100, y - 104)], fill=B)
    for s in (-1, 1):
        ex, ey = x + s * 62, y - 22; h = 24 + 18 * peur; d.ellipse([ex - 34, ey - h, ex + 34, ey + h], fill=(250, 248, 240)); r = 15 - 5 * peur; py = ey + 14 * (1 - peur); d.ellipse([ex - r, py - r, ex + r, py + r], fill=(38, 26, 24)); d.line([(ex - 40, ey - 54 - 14 * peur - s * 13 * peur), (ex + 40, ey - 54 - 14 * peur + s * 13 * peur)], fill=B, width=15)
    d.polygon([(x - 12, y - 10), (x + 14, y - 10), (x + 24, y + 38), (x - 20, y + 38)], fill=shade_of(P, .14)); m = 8 + 20 * peur; d.ellipse([x - 30, y + 96 - m, x + 30, y + 96 + m], fill=(66, 20, 26)); lumiere(d=(-.35, -.75), rim=(255, 206, 140), sh=(26, 14, 40), ks=.85, kr=.8, cast=.5, co=(16, 22)); relief(img, ims, 0, 0, 900, 1.0)
    ims, d, _ = calque(0, 0, W, H, 1.0, P); d.line([(x + 250, y + 640), (x + 330, y + 330), (x + 196, y + 110)], fill=CH, width=120, joint="curve"); d.rounded_rectangle([x + 128, y - 70, x + 190, y + 150], 18, fill=(28, 28, 36)); [d.rounded_rectangle([x + 146, y - 30 + i * 44, x + 236, y + 6 + i * 44], 18, fill=P) for i in range(4)]; relief(img, ims, 0, 0, 900, 1.0); return
    ims, d, _ = calque(0, 0, W, H, 1.0, (150, 46, 50)); yb = 1690 + 40 * peur; [d.polygon([(x, yb + 20), (x + s * 270, yb - 20), (x + s * 290, yb + 210), (x, yb + 250)], fill=(150, 46, 50)) for s in (-1, 1)]; d.line([(x, yb + 20), (x, yb + 250)], fill=(96, 24, 32), width=14); [d.rounded_rectangle([x + s * 230 - 44, yb + 70, x + s * 230 + 60 * s + 44, yb + 170], 40, fill=P) if s > 0 else d.rounded_rectangle([x - 334, yb + 70, x - 186, yb + 170], 40, fill=P) for s in (-1, 1)]; relief(img, ims, 0, 0, 900, 1.0)
def _guirlande(d, pts, t, r=11):
    d.line(pts, fill=(30, 60, 44), width=8); c = ((255, 90, 70), (255, 210, 90), (110, 220, 130), (110, 170, 255))
    for i, q in enumerate(pts): k = .55 + .45 * S(t * 5 + i * 1.9); col = shade_of(c[i % 4], .5 * (1 - k)); d.ellipse([q[0] - r, q[1] - r + 8, q[0] + r, q[1] + r + 12], fill=col)
def _sapin(d, x, y, h, t):
    d.rectangle([x - h * .04, y - h * .1, x + h * .04, y], fill=(74, 46, 36))
    for k in range(4): w = h * (.34 - .072 * k); yy = y - h * (.08 + .21 * k); d.polygon([(x - w, yy), (x + w, yy), (x, yy - h * .36)], fill=(28 + 5 * k, 82 + 9 * k, 60 + 5 * k)); _guirlande(d, [(x - w * .82 + w * 1.64 * j / 5, yy - h * .05 + 12 * S(j * 1.3)) for j in range(6)], t + k, h * .015)
    E5 = [(x + h * (.055 if j % 2 == 0 else .024) * S(j * math.pi / 5), y - h * 1.09 - h * (.055 if j % 2 == 0 else .024) * math.cos(j * math.pi / 5)) for j in range(10)]; d.polygon(E5, fill=(255, 214, 90))
def _salon():
    im = Image.new("RGB", (W, H), (112, 58, 62)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 44, 1330], fill=(102, 51, 57)) for x in range(0, W, 96)]; d.rectangle([0, 1330, W, H], fill=(96, 58, 44)); [d.line([(540 + (x - 540) * .7, 1360), (540 + (x - 540) * 1.9, H)], fill=(74, 42, 34), width=7) for x in range(-200, 1400, 130)]; ims, d, _ = calque(0, 0, W, H, 1.0, (120, 84, 74)); d.rectangle([0, 1300, W, 1362], fill=(74, 40, 40))
    c = (142, 96, 82); d.rectangle([60, 830, 560, 1360], fill=c); [d.line([(60, yy), (560, yy)], fill=shade_of(c, .3), width=6) for yy in range(890, 1340, 58)]; [d.line([(60 + ((j * 97 + (i % 2) * 48) % 500), 832 + i * 58), (60 + ((j * 97 + (i % 2) * 48) % 500), 890 + i * 58)], fill=shade_of(c, .3), width=6) for i in range(8) for j in range(6)]; d.rounded_rectangle([30, 780, 590, 846], 10, fill=(92, 54, 42)); d.rectangle([160, 1000, 460, 1360], fill=(22, 12, 16)); d.ellipse([160, 900, 460, 1100], fill=(22, 12, 16))
    for x, col in ((130, (196, 52, 52)), (300, (52, 120, 84)), (450, (196, 52, 52))): d.polygon([(x, 846), (x + 62, 846), (x + 62, 950), (x + 104, 980), (x + 84, 1014), (x + 2, 990)], fill=col); d.rectangle([x - 6, 838, x + 68, 868], fill=(244, 240, 230))
    relief(im, ims, 0, 0, 1500, 1.0); return im
def salon(t):
    img = une_fois("salon", _salon).copy(); lueur(img, 310, 1250, 430, (255, 140, 50), .42 + .06 * S(t * 13)); d = ImageDraw.Draw(img)
    for x, h, c in ((230, 130, (255, 120, 40)), (310, 190, (255, 150, 50)), (390, 120, (255, 120, 40)), (310, 110, (255, 226, 130))): h *= 1 + .18 * S(t * 15 + x); d.polygon([(x - 52, 1356), (x - 40, 1356 - h * .5), (x + 12 * S(t * 11 + x), 1356 - h), (x + 40, 1356 - h * .5), (x + 52, 1356)], fill=c)
    ims, d, _ = calque(0, 0, W, H, 1.0, (40, 90, 60)); _sapin(d, 850, 1400, 820, t)
    for x, y, w, h, c, r in ((700, 1440, 130, 110, (196, 60, 60), (250, 220, 130)), (845, 1460, 150, 90, (70, 110, 180), (244, 240, 230)), (960, 1430, 100, 130, (90, 150, 90), (220, 60, 60))): d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=c); d.rectangle([x - 10, y - h, x + 10, y], fill=r)
    relief(img, ims, 0, 0, 1200, 1.0); lueur(img, 850, 1000, 420, (255, 210, 120), .20); return img
def _dos(img, x, y, k, col, t, enfant=False):         # personnage de dos
    ims, d, _ = calque(0, 0, W, H, 1.0, col); q = lambda a, b: (x + a * k, y + b * k); CH, P = ((78, 50, 38), (214, 164, 134)); d.rounded_rectangle([*q(-190, 120), *q(190, 900)], int(110 * k), fill=col); [d.line([q(a, 150), q(a, 900)], fill=shade_of(col, .3), width=max(3, int(11 * k))) for a in (-110, 0, 110)]; d.rectangle([*q(-48, 60), *q(48, 160)], fill=P); [d.ellipse([*q(e * 136 - 26, -36), *q(e * 136 + 26, 38)], fill=P) for e in (-1, 1)]; d.ellipse([*q(-138, -165), *q(138, 100)], fill=CH)
    if enfant: [d.polygon([q(a_, -120), q(a_ + 60, -124), q(a_ + 34 + b, -190)], fill=CH) for a_, b in ((-100, -30), (-44, 6), (10, 26))]
    for i in range(8): u = -1 + i / 3.5; d.line([q(u * 40, -128), q(u * 112, -10), q(u * 100, 76)], fill=shade_of(CH, .32), width=max(2, int(6 * k)))
    lumiere(d=(0, -.95), rim=(255, 206, 150), sh=(30, 14, 34), ks=.8, kr=.8, cast=.4, co=(0, 18)); relief(img, ims, 0, 0, 900, 1.0)
def v_toit(t, e, u):        # maison coupée en deux : eux au chaud, LUI couché sur le toit
    haut = une_fois("toit0", lambda: _jardin().crop((0, 150, W, 1110))); bas = salon(t).resize((W, H)).crop((0, 760, W, 1770)); img = Image.new("RGB", (W, H), (20, 14, 26)); img.paste(haut, (0, 0)); img.paste(bas, (0, 910)); s = m3d("derriere", 8 + e * 9, 1330, (.86, .88, 1.0)); ox, oy = int(540 - s.width / 2), -60; img.paste(s, (ox, oy), s); FF.neige(img, t); ims, d, _ = calque(0, 0, W, H, 1.0, (70, 46, 56)); d.polygon([(0, 850), (W, 850), (W, 985), (0, 985)], fill=(70, 46, 56)); [d.line([(x, 885), (x, 985)], fill=(46, 28, 40), width=7) for x in range(30, W, 118)]; d.polygon([(0, 846)] + [(x, 822 + 13 * S(x / 60)) for x in range(0, W + 30, 30)] + [(W, 890)] + [(x, 896 + 16 * S(x / 43)) for x in range(W, -30, -30)], fill=(214, 226, 248)); relief(img, ims, 0, 0, 900, 1.0)
    m = np.asarray(s.split()[3]).astype(np.float32).copy(); hh_, ww = m.shape; m[: int(hh_ * .66)] = 0; m[: int(hh_ * .79), int(ww * .36): int(ww * .735)] = 0; m[:, int(ww * .385): int(ww * .615)] = 0; img.paste(s, (ox, oy), Image.fromarray(m.astype(np.uint8))); _dos(img, 390, 1640, .92, (70, 104, 92), t); _dos(img, 700, 1740 + 5 * S(t * 3), .70, (196, 70, 62), t, True); return zoomer(img, 1 + .08 * u, 620)
def _entree():
    im = Image.new("RGB", (W, H), (104, 56, 62)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 44, 1620], fill=(94, 49, 57)) for x in range(0, W, 96)]; d.rectangle([0, 1620, W, H], fill=(84, 50, 42)); ims, d, _ = calque(0, 0, W, H, 1.0, (70, 40, 38)); d.rectangle([0, 1590, W, 1640], fill=(66, 36, 38)); d.rectangle([190, 250, 890, 1640], fill=(80, 46, 42)); relief(im, ims, 0, 0, 1500, 1.0); return im
def _porte(img, t, ouv, tr=0):
    """ouv 0 fermée -> 1 ouverte : dehors, la nuit, et le gentil Père Noël en dessin plat"""
    X0, X1, Y0, Y1 = 240, 840, 300, 1630; deh = une_fois("dehors", lambda: _jardin().crop((60, 0, 660, 1330)))
    if ouv > .01:
        c = deh.copy(); f = Image.new("RGB", (W, H)); f.paste(c, (X0, Y0)); lueur(f, 540, 1100, 520, (255, 200, 120), .32); _noel2d(f, 540, 1640, 1090, t, ouv > .9); FF.neige(f, t); img.paste(f.crop((X0, Y0, X1, Y1)), (X0, Y0))
    w = (X1 - X0) * (1 - .86 * ouv); k = 70 * ouv; x0 = X0 + tr; ims, d, _ = calque(0, 0, W, H, 1.0, (126, 52, 48)); c = (126, 52, 48); d.polygon([(x0, Y0), (x0 + w, Y0 - k), (x0 + w, Y1 + k), (x0, Y1)], fill=c)
    for a, b in ((.10, .44), (.52, .92)): [d.polygon([(x0 + w * .12, Y0 + (Y1 - Y0) * a), (x0 + w * .88, Y0 + (Y1 - Y0) * a), (x0 + w * .88, Y0 + (Y1 - Y0) * b), (x0 + w * .12, Y0 + (Y1 - Y0) * b)], fill=shade_of(c, .22))]
    d.ellipse([x0 + w * .90 - 22, 1010, x0 + w * .90 + 22, 1054], fill=(232, 186, 84))
    if ouv < .5: cx = x0 + w * .5; [d.ellipse([cx + 118 * math.cos(b) - 44, 620 + 118 * S(b) - 44, cx + 118 * math.cos(b) + 44, 620 + 118 * S(b) + 44], fill=(44, 104 + 14 * (i % 2), 66)) for i, b in enumerate(np.arange(0, 6.28, .42))]; [d.ellipse([cx + 118 * math.cos(b) - 13, 620 + 118 * S(b) - 13, cx + 118 * math.cos(b) + 13, 620 + 118 * S(b) + 13], fill=(220, 50, 48)) for b in np.arange(.2, 6.28, 1.05)]; d.polygon([(cx, 742), (cx - 62, 706), (cx - 62, 782)], fill=(214, 52, 50)); d.polygon([(cx, 742), (cx + 62, 706), (cx + 62, 782)], fill=(214, 52, 50))
    lumiere(d=(-.35, -.75), rim=(255, 206, 140), sh=(26, 14, 40), ks=.7, kr=.6, cast=.5, co=(12, 18)); relief(img, ims, 0, 0, 1300, 1.0)
def _noel2d(img, x, y, h, t, coucou=True): im = Image.new("RGB", (W, H), (0, 255, 0)); n = int(t * 9) % 4; r = garde1(("n2d", n, coucou), lambda: _detoure(n, coucou)); r = r.resize((int(W * h / 1500), int(H * h / 1500)), Image.LANCZOS); img.paste(r, (int(x - r.width / 2), int(y - r.height * 1650 / 1920)), r)
def _detoure(n, coucou):   # deux fonds -> transparence exacte
    a, b = Image.new("RGB", (W, H), (0, 0, 0)), Image.new("RGB", (W, H), (255, 255, 255)); [noel_plein(i, 540, 1650, 1500 * .8, 1.0 if coucou else 0.0, .16, True, n * .19) for i in (a, b)]; A, B = np.asarray(a).astype(np.float32), np.asarray(b).astype(np.float32); al = np.clip(255 - (B - A).mean(2), 0, 255); c = np.clip(A * 255 / np.maximum(al, 1)[..., None], 0, 255); return Image.fromarray(np.dstack([c, al]).astype(np.uint8), "RGBA")
def _hotte(img, x, y, k, t, bouge=0.0):
    ims, d, _ = calque(0, 0, W, H, 1.0, (122, 84, 54)); c = (122, 84, 54); r = np.random.default_rng(4); b = lambda a: 1 + .035 * S(a * 5) + bouge * .13 * S(t * 19 + a * 4) * max(0, S(a * 1.5 + int(t * 5) * 1.7)); d.polygon([(x + 330 * k * b(a) * math.cos(a), y - 330 * k + 340 * k * b(a) * S(a)) for a in np.arange(0, 6.28, .10)], fill=c); d.polygon([(x - 130 * k, y - 640 * k), (x + 130 * k, y - 640 * k), (x + 190 * k, y - 560 * k), (x - 190 * k, y - 560 * k)], fill=c); d.polygon([(x - 90 * k, y - 640 * k), (x - 170 * k, y - 780 * k), (x - 40 * k, y - 730 * k), (x + 50 * k, y - 790 * k), (x + 170 * k, y - 750 * k), (x + 90 * k, y - 640 * k)], fill=light_of(c, .12)); d.rounded_rectangle([x - 140 * k, y - 664 * k, x + 140 * k, y - 624 * k], int(18 * k), fill=(196, 160, 96)); [d.line([(x + a * k, y - 600 * k), (x + a * 1.9 * k, y - 420 * k), (x + a * 2.1 * k, y - 170 * k)], fill=shade_of(c, .35), width=max(3, int(11 * k))) for a in (-110, -50, 20, 90)]; d.rectangle([x + 60 * k, y - 330 * k, x + 200 * k, y - 200 * k], fill=(150, 60, 56)); [d.line([(x + (60 + i * 28) * k, y - 338 * k), (x + (60 + i * 28) * k, y - 318 * k)], fill=(230, 214, 180), width=max(2, int(6 * k))) for i in range(6)]; lumiere(d=(-.6, -.6), rim=(255, 190, 110), sh=(26, 14, 34), ks=.9, kr=.8, cast=.5, co=(16, 20)); relief(img, ims, 0, 0, 900 * k, 1.0)
def v_frappe(t, e, u):
    img = une_fois("entree", _entree).copy(); f = sum(max(0, 1 - abs(u - k) / .035) for k in (.47, .57, .67)); _porte(img, t, 0, 7 * f); _dos(img, 330, 1560, 1.0, (70, 104, 92), t); _dos(img, 760, 1700, .74, (196, 70, 62), t, True); lueur(img, 540, 1640, 330, (150, 180, 255), .30); return secoue(zoomer(assombrir(img, .12), 1 + .12 * u, 850), t, 16 * f)
def v_ouvre(t, e, u):
    k = vite(u, .56, .80); img = une_fois("entree", _entree).copy(); _porte(img, t, k); _dos(img, 210 - 60 * k, 1600, 1.0, (70, 104, 92), t); _dos(img, 850 + 60 * k, 1730 - 26 * abs(S(t * 9)) * (u < .6), .74, (196, 70, 62), t, True); return zoomer(img, 1.04 + .10 * k, 900)
def v_entre(t, e, u):        # le gentil Père Noël en 2D dans le salon, sa hotte posée
    img = salon(t); _hotte(img, 800, 1600, .72, t); _noel2d(img, 400 + 40 * (1 - E(min(1, u * 2))), 1640 - 14 * abs(S(e * 7)) * (u < .45), 1130, t, u > .45); _dos(img, 930, 1880, .62, (196, 70, 62), t, True); return zoomer(img, 1 + .09 * u, 1080)
def _tel(img, x, y, t, u):   # sa main, son téléphone qui sonne : « Voisin »
    v = 9 * S(t * 60) * (int(t * 2.2) % 2 == 0) * (u < .75); x += v; ims, d, _ = calque(0, 0, W, H, 1.0, (224, 170, 136)); P = (224, 170, 136); d.polygon([(x - 170, y + 330), (x + 210, y + 330), (x + 330, 2050), (x - 230, 2050)], fill=P); d.rounded_rectangle([x - 250, y + 60, x - 130, y + 420], 56, fill=P); d.rounded_rectangle([x - 215, y - 420, x + 215, y + 430], 50, fill=(26, 26, 34)); d.rounded_rectangle([x - 190, y - 392, x + 190, y + 402], 34, fill=(40, 58, 96)); d.ellipse([x - 86, y - 290, x + 86, y - 118], fill=(128, 150, 190)); d.ellipse([x - 34, y - 256, x + 34, y - 188], fill=(222, 230, 246)); d.pieslice([x - 62, y - 184, x + 62, y - 70], 180, 360, fill=(222, 230, 246)); [d.ellipse([x + a - 50, y + 250, x + a + 50, y + 350], fill=c) for a, c in ((-100, (216, 62, 58)), (100, (70, 184, 96)))]; [d.rounded_rectangle([x + 170, y - 60 + i * 100, x + 262, y + 14 + i * 100], 36, fill=P) for i in range(4)]; lumiere(d=(-.35, -.75), rim=(180, 206, 255), sh=(26, 14, 40), ks=.7, kr=.6, cast=.5, co=(12, 18)); relief(img, ims, 0, 0, 900, 1.0); d = ImageDraw.Draw(img); d.text((x, y - 20), "Voisin", font=_police(74), fill=(255, 255, 255), anchor="mm"); d.text((x, y + 60), "appel entrant…", font=_police(38), fill=(190, 206, 236), anchor="mm")
def _police(n): return garde1(("pol", n), lambda: ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Montserrat-Black.ttf"), int(n * .8)))
def v_tel(t, e, u):
    img = garde1(("flousalon", int(t * 6) % 3), lambda: _flousalon((int(t * 6) % 3) * .33)).copy(); _tel(img, 540, 900, t, u); lueur(img, 540, 860, 560, (120, 160, 255), .22); return zoomer(img, 1 + .12 * u, 900)
def _flousalon(t): i = salon(t); _noel2d(i, 330, 1640, 1130, t, False); return assombrir(flou(i, 14), .25)
def v_voisin(t, e, u):       # le père au téléphone : son visage change ; derrière lui, une forme immense, dans le noir
    img = une_fois("chambre", _chambre).copy(); s = m3d("derriere", min(14, e * 3), 1700, (.07, .06, .10)); img.paste(s, (int(540 - s.width / 2), -90), s); _pere(img, t, .50 + .24 * vite(u, .5, .85), True); img = zoomer(img, 1.12 + .30 * E(u), 1180); return secoue(img, t, 3 * u)
def v_hotte(t, e, u):
    img = une_fois("coin", lambda: assombrir(flou(salon(0), 9), .52)).copy(); lueur(img, 250, 1250, 520, (255, 140, 50), .30); b = vite(u, .30, .45); _hotte(img, 560, 1640, 1.25, t, b); ims, d, _ = calque(0, 0, W, H, 1.0, (214, 164, 134)); m = vite(u, .62, .80)
    if m > 0: x, y = 560, 790 - 150 * m; [d.rounded_rectangle([x + a - 17, y - l * m, x + a + 17, y + 60], 17, fill=(214, 164, 134)) for a, l in ((-60, 60), (-22, 92), (18, 96), (56, 70))]; d.rounded_rectangle([x - 78, y + 10, x + 76, 800], 40, fill=(214, 164, 134)); relief(img, ims, 0, 0, 500, 1.0)
    return secoue(zoomer(img, 1 + .16 * u, 1050), t, 9 * b)
def v_derriere(t, e, u):    # le père lit, dans le noir derrière lui… il se penche
    img = une_fois("chambre", _chambre).copy(); k = E(min(1, u / .30)); s = m3d("derriere", e * 13, 1700); a = np.asarray(s).astype(np.float32).copy(); a[..., :3] *= .10 + .95 * k; s = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); img.paste(s, (int(540 - s.width / 2), -90), s); _pere(img, t, .5 + u * .3, True); lueur(img, 110, 1500, 520, (255, 170, 80), .30); img = zoomer(img, 1.0 + .13 * E(u), 780); return secoue(img, t, 16 * pic(u, .72, .14))
def v_cta(t, e, u): return v_derriere(t, 9.0, 1.0)
SHOTS = {0: [(0, v_toit)], 1: [(0, v_n1)], 2: [(0, v_n2), (.48, v_n3)], 3: [(0, v_n4)], 4: [(0, v_frappe)], 5: [(0, v_ouvre)], 6: [(0, v_entre)], 7: [(0, v_tel)], 8: [(0, v_voisin)], 9: [(0, v_hotte)], 10: [(0, v_derriere)]}
def plan(i, e, u, t):
    _M.horloge(t); f, el, ul = _M.segment(SHOTS, i, e, u); im = (f or v_cta)(t, el, ul).convert("RGB"); return im.point(LUTD)
