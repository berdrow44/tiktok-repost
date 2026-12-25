# « Monstre 3D » : La Llorona. Le père raconte. Plus ses pleurs s'éloignent, plus elle est près. Monstre 3D : fiche « dame ».
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max_nuits import *
from max_nuits import _M, _police, garde1
from PIL import ImageFont, ImageFilter, ImageDraw, Image
from langue import L as TL
import m3d as M3
MONSTRE = "dame"
def m3d(plan, i, h, col=None): return M3.image(MONSTRE, plan, i, h, col)
FX0, FY0, FX1, FY1 = 140, 150, 940, 1180          # la fenêtre de la cuisine
PULL, PEAU, CHEV = (196, 146, 52), (176, 122, 92), (34, 24, 22)


# ================= dehors : le jardin qui descend vers la rivière =================
def _ciel(im, h0=0.0):
    y = np.linspace(0, 1, H)[:, None, None]; a = np.array((8, 18, 34)) * (1 - y) + np.array((40, 70, 96)) * y; im.paste(Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype(np.uint8).copy())); lueur(im, 780, 300, 300, (190, 220, 230), .50); d = ImageDraw.Draw(im); d.ellipse([730, 250, 830, 350], fill=(232, 240, 236)); d.ellipse([760, 270, 784, 294], fill=(206, 218, 214)); r = np.random.default_rng(8)
    for _ in range(70): x, yy = r.uniform(0, W), r.uniform(60, 560); d.ellipse([x, yy, x + 3, yy + 3], fill=(170, 196, 210))
    return d
def _saule(d, x, y, h, col):         # un saule pleureur : tronc tordu, branches qui tombent dans l'eau
    d.polygon([(x - h * .05, y), (x - h * .02, y - h * .45), (x - h * .08, y - h * .62), (x + h * .03, y - h * .60), (x + h * .04, y - h * .40), (x + h * .07, y)], fill=col); r = np.random.default_rng(int(x))
    for i in range(46): a = r.uniform(-1, 1); bx, by = x + a * h * .42, y - h * (.62 + .22 * (1 - a * a)); d.line([(x, y - h * .62), (bx, by), (bx + a * h * .06, by + h * r.uniform(.35, .62))], fill=col, width=max(3, int(h * .012)), joint="curve")
def _jardin_riv():
    im = Image.new("RGB", (W, H)); d = _ciel(im)
    for base, col, n, ht in ((560, (18, 34, 44), 22, 170), (600, (12, 24, 32), 15, 240)):
        r = np.random.default_rng(base)
        for i in range(n): x = i * W / (n - 1) + r.uniform(-20, 20); h = ht * r.uniform(.7, 1.1); d.ellipse([x - h * .4, base - h, x + h * .4, base + 20], fill=col)
    d.rectangle([0, 600, W, 760], fill=(22, 44, 58)); [d.line([(x, 640 + (x * 7) % 100), (x + 90, 640 + (x * 7) % 100)], fill=(70, 110, 126), width=3) for x in range(-40, W, 70)]; d.polygon([(720, 600), (840, 600), (880, 760), (680, 760)], fill=(60, 96, 110))
    d.polygon([(0, 760)] + [(x, 750 + 14 * S(x / 150)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], fill=(30, 56, 48)); d.polygon([(0, 900)] + [(x, 880 + 18 * S(x / 190 + 1)) for x in range(0, W + 40, 40)] + [(W, H), (0, H)], fill=(36, 66, 54)); _saule(d, 120, 760, 520, (10, 22, 24))
    for x in range(0, W, 26): d.line([(x, 760), (x + 6, 730 - (x * 13) % 30)], fill=(16, 34, 32), width=4)
    return im
def _portail(img):           # la clôture et le portail du jardin, devant elle
    d = ImageDraw.Draw(img); c, l = (52, 40, 34), (98, 86, 76)
    for x in range(-10, W + 40, 58):
        if 560 < x < 760: continue
        d.polygon([(x, 1000), (x + 20, 985), (x + 40, 1000), (x + 40, 1100), (x, 1100)], fill=c); d.line([(x + 3, 1000), (x + 3, 1100)], fill=l, width=3)
    d.rectangle([0, 1020, 560, 1034], fill=c); d.rectangle([760, 1020, W, 1034], fill=c); d.rectangle([0, 1068, 560, 1080], fill=c); d.rectangle([760, 1068, W, 1080], fill=c)
    for x in (548, 760): d.rectangle([x, 960, x + 24, 1110], fill=(44, 32, 28))
    d.line([(572, 990), (760, 990)], fill=c, width=10); d.line([(572, 1090), (760, 1090)], fill=c, width=10); d.line([(572, 1090), (760, 990)], fill=c, width=9)
def brume(img, t, y0, y1, a=40, n=9):
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(2)
    for i in range(n): x = (r.uniform(0, W) + t * 40 * (1 + i % 3)) % (W + 600) - 300; y = r.uniform(y0, y1); w = r.uniform(260, 520); d.ellipse([x - w, y - w * .16, x + w, y + w * .16], fill=(170, 200, 210, a))
    return img.filter(ImageFilter.GaussianBlur(1)) if False else img
def cri(img, x, y, k, t, a=1.0):        # ses pleurs, écrits dans l'air : énormes quand elle est loin, minuscules quand elle est près
    if a <= .02: return
    tx = TL("AY… MIS HIJOS !"); f = _police(int(118 * k)); c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    L_ = tx.split(" ", 1)
    for j, mot in enumerate(L_):
        yy = y + j * 120 * k - 60 * k * (len(L_) - 1); xx = x + 14 * k * S(t * 9 + j * 2); d.text((xx + 6 * k, yy + 6 * k), mot, font=f, fill=(4, 10, 14, int(200 * a)), anchor="mm"); d.text((xx, yy), mot, font=f, fill=(220, 238, 240, int(255 * a)), anchor="mm")
    img.paste(c, (0, 0), c)


# ================= dedans : la cuisine =================
def _cuisine():
    im = Image.new("RGB", (W, H), (44, 58, 66)); d = ImageDraw.Draw(im)
    for y in range(0, H, 72):
        for x in range(-36 * ((y // 72) % 2), W, 72): d.rectangle([x + 3, y + 3, x + 69, y + 69], fill=(52, 68, 78))
    ims, d, _ = calque(0, 0, W, H, 1.0, (40, 52, 44)); c = (40, 58, 48); d.rectangle([FX0 - 50, FY0 - 50, FX1 + 50, FY1 + 50], fill=c); d.rectangle([FX0 - 26, FY0 - 26, FX1 + 26, FY1 + 26], fill=light_of(c, .08))
    d.rectangle([0, FY1 + 160, W, FY1 + 230], fill=(150, 120, 92)); d.rectangle([0, FY1 + 230, W, H], fill=(84, 60, 50)); [d.rectangle([x, FY1 + 270, x + 300, H - 40], outline=(66, 46, 40), width=10) for x in (40, 380, 720)]; [d.rounded_rectangle([x + 120, FY1 + 300, x + 180, FY1 + 320], 8, fill=(196, 170, 120)) for x in (40, 380, 720)]
    d.rounded_rectangle([340, FY1 + 140, 740, FY1 + 175], 12, fill=(160, 170, 178)); d.line([(560, FY1 + 150), (560, FY1 + 60), (640, FY1 + 50), (650, FY1 + 90)], fill=(170, 180, 188), width=18, joint="curve")
    d.rectangle([FX0 - 40, FY1 + 50, 330, FY1 + 140], fill=(22, 24, 26)); d.rectangle([FX0 - 40, FY1 + 50, 330, FY1 + 140], outline=(120, 90, 60), width=10)        # l'ardoise des nuits
    d.polygon([(800, FY1 + 140), (880, FY1 + 140), (870, FY1 + 70), (810, FY1 + 70)], fill=(160, 80, 60)); [d.ellipse([820 + a, FY1 - 20 + b, 860 + a, FY1 + 76 + b], fill=(50, 110, 70)) for a, b in ((-40, 20), (0, -30), (40, 10))]
    lumiere(d=(-.2, -.9), rim=(150, 196, 214), sh=(10, 16, 24), ks=.7, kr=.4, cast=.5, co=(10, 18)); relief(im, ims, 0, 0, 1500, 1.0); m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).rectangle([FX0, FY0, FX1, FY1], fill=0); return im, m
def _croisee(img):
    d = ImageDraw.Draw(img); c, l = (34, 50, 42), (90, 120, 110); d.rectangle([528, FY0, 552, FY1], fill=c); d.rectangle([FX0, 590, FX1, 612], fill=c); d.line([(528, FY0), (528, FY1)], fill=l, width=3); d.line([(FX0, 590), (FX1, 590)], fill=l, width=3)
def craie(img, n, u):            # les traits à la craie sur l'ardoise
    d = ImageDraw.Draw(img); r = np.random.default_rng(5); y0, y1 = FY1 + 64, FY1 + 128
    for i in range(n):
        k = 1 if i < n - 1 else E(min(1, u)); x = FX0 + 10 + i * 50; a, b = r.uniform(-6, 6, 2); p, q = (x + a, y0), (x + b, y1); q = lerp(p, q, k); d.line([p, q], fill=(236, 236, 226), width=8)


# ================= les personnages, à plat =================
def papa(img, x, y, k, peur, t, mug=True):         # de face : pull moutarde, cheveux frisés, moustache, lunettes rondes
    y += 4 * S(t * 2.2) * k; ims, d, _ = calque(0, 0, W, H, 1.0, PEAU); q = lambda a, b: (x + a * k, y + b * k)
    d.rounded_rectangle([*q(-300, 190), *q(300, 1100)], int(130 * k), fill=PULL); [d.line([q(a, 260), q(a * 1.05, 1000)], fill=shade_of(PULL, .25), width=max(3, int(12 * k))) for a in (-200, -100, 0, 100, 200)]; d.rounded_rectangle([*q(-110, 170), *q(110, 230)], int(30 * k), fill=shade_of(PULL, .3)); d.rectangle([*q(-62, 100), *q(62, 200)], fill=shade_of(PEAU, .2))
    [d.ellipse([*q(s * 150 - 30, -30), *q(s * 150 + 30, 50)], fill=shade_of(PEAU, .1)) for s in (-1, 1)]; d.ellipse([*q(-148, -170), *q(148, 160)], fill=PEAU)
    for a in range(-150, 160, 42):
        for b in (-200, -160): d.ellipse([*q(a - 44, b - 40 + abs(a) * .25), *q(a + 44, b + 44 + abs(a) * .25)], fill=CHEV)
    for s in (-1, 1):
        ex, ey = x + s * 62 * k, y - 22 * k; h = (22 + 20 * peur) * k; d.ellipse([ex - 32 * k, ey - h, ex + 32 * k, ey + h], fill=(248, 244, 236)); r = (14 - 5 * peur) * k; py = ey + 10 * k * (1 - peur); d.ellipse([ex - r, py - r, ex + r, py + r], fill=(30, 20, 18))
        d.ellipse([ex - 48 * k, ey - 46 * k, ex + 48 * k, ey + 46 * k], outline=(30, 26, 26), width=max(3, int(9 * k))); d.line([(ex - 40 * k, ey - (62 + 16 * peur) * k - s * 12 * peur * k), (ex + 40 * k, ey - (62 + 16 * peur) * k + s * 12 * peur * k)], fill=CHEV, width=max(3, int(14 * k)))
    d.line([q(-14, -22), q(14, -22)], fill=(30, 26, 26), width=max(3, int(8 * k))); d.polygon([q(-12, -6), q(14, -6), q(22, 40), q(-18, 40)], fill=shade_of(PEAU, .16)); d.polygon([q(-80, 64), q(0, 54), q(80, 64), q(64, 84), q(0, 74), q(-64, 84)], fill=CHEV)
    m = (6 + 26 * peur) * k; d.ellipse([x - 32 * k, y + (110) * k - m, x + 32 * k, y + 110 * k + m], fill=(70, 22, 26))
    if peur < .3: d.arc([*q(-50, 80), *q(50, 130)], 20, 160, fill=(70, 22, 26), width=max(3, int(9 * k)))
    if mug: d.line([q(260, 900), q(300, 520), q(150, 380)], fill=PULL, width=int(120 * k), joint="curve"); d.rounded_rectangle([*q(40, 250), *q(180, 420)], int(20 * k), fill=(200, 64, 56)); d.arc([*q(150, 280), *q(230, 380)], 270, 90, fill=(200, 64, 56), width=max(4, int(20 * k))); [d.rounded_rectangle([*q(90 + i * 4, 280 + i * 36), *q(210, 312 + i * 36)], int(16 * k), fill=PEAU) for i in range(4)]
    lumiere(d=(-.35, -.75), rim=(150, 200, 220), sh=(14, 16, 30), ks=.8, kr=.8, cast=.4, co=(14, 20)); relief(img, ims, 0, 0, 900 * k, 1.0)
def papa_dos(img, x, y, k, t, mains=False):        # de dos, devant la fenêtre
    ims, d, _ = calque(0, 0, W, H, 1.0, PULL); q = lambda a, b: (x + a * k, y + b * k + 3 * S(t * 2) * k)
    if mains: [d.line([q(s * 170, 220), q(s * 260, 20), q(s * 230, -170)], fill=PULL, width=int(90 * k), joint="curve") for s in (-1, 1)]; [d.ellipse([*q(s * 230 - 50, -230), *q(s * 230 + 50, -130)], fill=PEAU) for s in (-1, 1)]
    d.rounded_rectangle([*q(-200, 110), *q(200, 900)], int(110 * k), fill=PULL); [d.line([q(a, 150), q(a, 900)], fill=shade_of(PULL, .3), width=max(3, int(11 * k))) for a in (-120, 0, 120)]; d.rectangle([*q(-50, 50), *q(50, 150)], fill=PEAU); [d.ellipse([*q(e * 138 - 26, -36), *q(e * 138 + 26, 38)], fill=PEAU) for e in (-1, 1)]; d.ellipse([*q(-140, -165), *q(140, 100)], fill=CHEV)
    for a in range(-140, 150, 40):
        for b in (-170, -110, -50): d.ellipse([*q(a - 40, b - 36), *q(a + 40, b + 40)], fill=light_of(CHEV, .05 * ((a + b) % 3)))
    lumiere(d=(0, -.95), rim=(150, 200, 220), sh=(12, 14, 26), ks=.8, kr=.8, cast=.4, co=(0, 18)); relief(img, ims, 0, 0, 900 * k, 1.0)


# ================= la fenêtre, nuit après nuit =================
def fenetre(t, nuit, un, qui=None, i=0, h=0, x=0, bas=0, teinte=None, pleurs=0.0, kc=1.0, yc=360):
    img = une_fois("jardin_riv", _jardin_riv).copy()
    if qui:
        s = m3d(qui, i, h, teinte)
        if qui == "debout": ombre_sol(img, x, bas - h * .04, h * .22, h * .04, .5)
        img.paste(s, (int(x - s.width / 2), int(bas - s.height)), s)
        if qui == "debout" and bas > 900: _portail(img)
    if not qui or bas <= 900: _portail(img)
    img = brume(img, t, 620, 1100, 34); cri(img, 540, yc, kc, t, pleurs); d = ImageDraw.Draw(img, "RGBA"); d.polygon([(700, FY0), (800, FY0), (470, FY1), (370, FY1)], fill=(200, 230, 240, 12)); _croisee(img); p, m = garde1("cuisine", _cuisine); img.paste(p, (0, 0), m); craie(img, nuit, un / .12)
    if un < .16: img = Image.blend(img, Image.new("RGB", (W, H), (190, 214, 222)), .85 * (1 - un / .16))      # une nuit passe
    return img
def _resp(t): return 6 - abs(int(t * 8) % 12 - 6)
def v_n1(t, e, u):          # 1re nuit : ses pleurs ÉNORMES… mais elle, toute petite, au bord de la rivière
    img = fenetre(t, 1, e, "debout", _resp(t), 200, 330, 745, (.34, .42, .52), 1.0, 1.15, 440); papa_dos(img, 560, 1560, 1.0, t, True); return zoomer(img, 1 + .10 * u, 760)
def v_n2(t, e, u):          # 2e nuit : pleurs plus petits… elle, derrière le portail
    img = fenetre(t, 2, e, "debout", _resp(t), 560, 660, 1095, (.48, .56, .66), .75, .62, 400); papa_dos(img, 470, 1600, .95, t); return zoomer(img, 1 + .08 * u, 860)
def v_n3(t, e, u):          # 3e nuit : presque plus rien… il sourit, de dos à la vitre : elle est collée au verre
    img = fenetre(t, 3, e, "vitre", e * 13, 1250, 600, 1200, (.78, .84, .9), .55, .26, 330); papa(img, 470, 1380, .95, 0.0, t); return secoue(zoomer(img, 1 + .10 * u, 900), t, 3 * u)
def v_n4(t, e, u):          # 4e nuit : plus un bruit, la fenêtre est vide
    img = fenetre(t, 4, e); papa_dos(img, 540, 1600, .95, t); return zoomer(img, 1 + .12 * E(u), 900)


# ================= le premier plan : elle, dans la rivière, sous la maison =================
def _berge():
    im = Image.new("RGB", (W, H)); d = _ciel(im); d.polygon([(0, 700), (300, 610), (640, 650), (W, 720), (W, 1060), (0, 1060)], fill=(22, 40, 40))
    hx, hy = 250, 720; d.rectangle([hx - 150, hy - 170, hx + 150, hy], fill=(54, 48, 52)); d.polygon([(hx - 180, hy - 165), (hx, hy - 300), (hx + 180, hy - 165)], fill=(40, 30, 34)); d.rectangle([hx - 90, hy - 130, hx - 10, hy - 50], fill=(255, 206, 120)); d.rectangle([hx + 40, hy - 120, hx + 110, hy - 40], fill=(60, 50, 56))
    d.ellipse([hx - 66, hy - 118, hx - 34, hy - 86], fill=(40, 26, 24)); d.rectangle([hx - 70, hy - 88, hx - 30, hy - 50], fill=(110, 80, 40))       # le père, tout petit, à la fenêtre
    _saule(d, 900, 1060, 620, (10, 20, 22)); d.rectangle([0, 1060, W, H], fill=(16, 32, 42))
    for y in range(1070, H, 38): w = 40 + (y - 1060) * .25; [d.line([(x, y), (x + w, y)], fill=(44, 74, 90), width=3 + (y - 1060) // 300) for x in range(int(-(y * 37) % 160), W, 160)]
    d.polygon([(700, 1060), (860, 1060), (980, H), (560, H)], fill=(40, 70, 84))
    return im
def _roseaux(img, t):
    d = ImageDraw.Draw(img)
    for x in list(range(-10, 260, 22)) + list(range(820, W + 20, 22)): h = 260 + (x * 31) % 220; b = 10 * S(t * 2 + x); d.line([(x, H), (x + b + 20, H - h)], fill=(8, 18, 18), width=9); d.ellipse([x + b + 12, H - h - 40, x + b + 30, H - h + 10], fill=(30, 22, 18))
def v_riviere(t, e, u):
    img = une_fois("berge", _berge).copy(); lueur(img, 210, 630, 130, (255, 190, 100), .55); s = m3d("debout", _resp(t), 860, (.42, .5, .62)); ox, oy = int(560 - s.width / 2), 1500 - s.height; img.paste(s, (ox, oy), s)
    eau = une_fois("berge", _berge).crop((0, 1440, W, H)); m = Image.new("L", eau.size, 0); ImageDraw.Draw(m).rectangle([0, 0, W, H], fill=200); img.paste(eau, (0, 1440), m); d = ImageDraw.Draw(img)
    for j in range(3): r = 140 + ((t * 120 + j * 90) % 260); d.ellipse([560 - r, 1470 - r * .12, 560 + r, 1470 + r * .12], outline=(120, 160, 176), width=4)
    img = brume(img, t, 1000, 1400, 40); _roseaux(img, t); cri(img, 540, 430, 1.0, t, 1.0); return secoue(zoomer(img, 1.04 + .14 * E(u), 1100), t, 4 * pic(u, .1, .1))


# ================= la chambre de ma fille =================
def _chambre_fille():
    im = Image.new("RGB", (W, H), (70, 52, 88)); d = ImageDraw.Draw(im); [d.polygon([(x, y - 14), (x + 12, y + 10), (x - 12, y + 10)], fill=(96, 74, 120)) for x in range(60, W, 160) for y in range(80, 1100, 180)]
    ims, d, _ = calque(0, 0, W, H, 1.0, (120, 80, 140)); d.rounded_rectangle([40, 1180, 1040, 1500], 40, fill=(150, 110, 70)); d.rounded_rectangle([20, 1000, 120, 1600], 30, fill=(130, 92, 60)); d.rounded_rectangle([960, 1000, 1060, 1600], 30, fill=(130, 92, 60)); d.rounded_rectangle([60, 1300, 1020, 1700], 60, fill=(220, 120, 150)); [d.line([(60, y), (1020, y)], fill=(196, 100, 130), width=10) for y in range(1360, 1700, 70)]
    d.rounded_rectangle([700, 1180, 960, 1300], 40, fill=(236, 230, 240)); lumiere(d=(-.3, -.8), rim=(255, 210, 160), sh=(30, 16, 40), ks=.7, kr=.5, cast=.5, co=(12, 18)); relief(im, ims, 0, 0, 1500, 1.0); lueur(im, 880, 520, 200, (255, 214, 120), .4); return im
def fille(img, t, cri_=0.0):
    x, y = 470, 940 + 4 * S(t * 3); P, CH, PY = (196, 140, 108), (60, 34, 26), (150, 110, 200); ims, d, _ = calque(0, 0, W, H, 1.0, P)
    d.rounded_rectangle([x - 190, y + 180, x + 190, y + 560], 90, fill=PY); [d.ellipse([x + a - 20, y + b - 20, x + a + 20, y + b + 20], fill=(250, 220, 120)) for a, b in ((-90, 280), (60, 340), (-30, 450), (120, 480))]
    for s in (-1, 1): d.ellipse([x + s * 150 - 50, y - 120, x + s * 150 + 50, y - 10], fill=CH); d.ellipse([x + s * 196 - 46, y - 40, x + s * 196 + 46, y + 120], fill=CH); d.ellipse([x + s * 150 - 16, y - 60, x + s * 150 + 16, y - 28], fill=(220, 60, 90))
    d.ellipse([x - 140, y - 150, x + 140, y + 170], fill=P); d.chord([x - 146, y - 160, x + 146, y + 60], 180, 360, fill=CH)
    for s in (-1, 1): ex, ey = x + s * 56, y + 10; h = 26 + 10 * cri_; d.ellipse([ex - 26, ey - h, ex + 26, ey + h], fill=(250, 246, 240)); d.ellipse([ex - 12, ey - 8, ex + 12, ey + 16], fill=(30, 20, 18)); d.line([(ex - 30, ey - 42 - s * 10 * cri_), (ex + 30, ey - 42 + s * 10 * cri_)], fill=CH, width=10)
    m = 8 + 30 * cri_; d.ellipse([x - 28, y + 100 - m, x + 28, y + 100 + m], fill=(80, 20, 30))
    d.rounded_rectangle([x - 330, y + 300, x + 330, y + 820], 18, fill=(246, 240, 226)); [d.rounded_rectangle([x + s * 300 - 60, y + 500, x + s * 300 + 60, y + 600], 40, fill=P) for s in (-1, 1)]
    lumiere(d=(-.3, -.8), rim=(255, 214, 170), sh=(30, 16, 40), ks=.75, kr=.7, cast=.4, co=(10, 16)); relief(img, ims, 0, 0, 900, 1.0)
    d = ImageDraw.Draw(img); bx, by = x, y + 560                              # son dessin : la dame loin = elle est là
    d.line([(bx - 300, by + 120), (bx + 300, by + 100)], fill=(70, 130, 200), width=10); d.ellipse([bx - 250, by - 140, bx - 190, by - 80], fill=(30, 30, 40)); d.polygon([(bx - 250, by - 90), (bx - 190, by - 90), (bx - 170, by + 40), (bx - 270, by + 40)], fill=(170, 176, 190))
    d.text((bx + 60, by - 110), TL("LOIN = PRÈS"), font=_police(84), fill=(190, 30, 40), anchor="mm"); d.line([(bx - 140, by - 20), (bx + 200, by - 20)], fill=(190, 30, 40), width=9); d.polygon([(bx + 200, by - 40), (bx + 240, by - 20), (bx + 200, by)], fill=(190, 30, 40))
def v_fille(t, e, u):
    img = une_fois("chfille", _chambre_fille).copy(); fille(img, t, vite(u, .05, .25)); papa_dos(img, 900, 1560, .78, t); return secoue(zoomer(img, 1.02 + .14 * E(u), 1100), t, 5 * pic(u, .2, .12))


# ================= la fin : derrière moi =================
def _cuis_nuit():
    p, m = _cuisine(); dehors = assombrir(_jardin_riv(), .35); dehors.paste(p, (0, 0), m); _croisee(dehors); return assombrir(dehors, .30)
def v_derriere(t, e, u):    # il boit son café, soulagé… dans le noir derrière lui, elle se penche
    img = une_fois("cuisnuit", _cuis_nuit).copy(); craie(img, 4, 1); k = E(min(1, u / .35)); s = m3d("derriere", e * 12, 1750); a = np.asarray(s).astype(np.float32).copy(); a[..., :3] *= .10 + .85 * k; s = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); img.paste(s, (int(540 - s.width / 2), -40), s)
    papa(img, 540, 1360, 1.0, .2 + .7 * vite(u, .55, .8), t, u < .7); lueur(img, 1000, 1500, 500, (255, 200, 120), .22); img = zoomer(img, 1.0 + .14 * E(u), 800); return secoue(img, t, 14 * pic(u, .74, .14))
def v_gros(t, e, u):        # son visage au-dessus de mon épaule, la bouche s'ouvre trop grand
    img = une_fois("cuisnuit", _cuis_nuit).copy(); img = assombrir(flou(img, 6), .3); s = m3d("gros", e * 10, 1280); img.paste(s, (int(600 - s.width / 2), 60), s); papa(img, 430, 1420, .95, 1.0, t, False); return secoue(zoomer(img, 1.0 + .08 * E(u), 1000), t, 4 + 10 * pic(u, .5, .2))


# ================= les petits plans de la version longue =================
def _gros_ardoise():
    im = Image.new("RGB", (W, H), (44, 58, 66)); d = ImageDraw.Draw(im)
    for y in range(0, H, 150):
        for x in range(-75 * ((y // 150) % 2), W, 150): d.rectangle([x + 6, y + 6, x + 144, y + 144], fill=(54, 70, 80))
    d.rectangle([90, 520, 990, 1300], fill=(120, 90, 60)); d.rectangle([120, 550, 960, 1270], fill=(22, 24, 26)); return im
def craie_gros(n):
    def f(t, e, u):
        img = une_fois("ardoise", _gros_ardoise).copy(); d = ImageDraw.Draw(img); r = np.random.default_rng(5)
        for i in range(n):
            k = 1 if i < n - 1 else E(min(1, u / .45)); x = 260 + i * 150; a, b = r.uniform(-16, 16, 2); p, q = (x + a, 640), (x + b, 1180); q = lerp(p, q, k); d.line([p, q], fill=(236, 236, 226), width=26)
        q = (260 + (n - 1) * 150, 640 + 540 * E(min(1, u / .45))); ims, d, _ = calque(0, 0, W, H, 1.0, PEAU)
        d.line([(q[0] + 40, q[1] + 40), (q[0] + 330, q[1] + 520), (q[0] + 420, H + 100)], fill=PULL, width=200, joint="curve"); d.rounded_rectangle([q[0] - 14, q[1] - 30, q[0] + 30, q[1] + 90], 10, fill=(240, 240, 232)); d.ellipse([q[0] - 10, q[1] + 30, q[0] + 190, q[1] + 230], fill=PEAU); [d.rounded_rectangle([q[0] + 10 + j * 40, q[1] - 10 + j * 10, q[0] + 50 + j * 40, q[1] + 110 + j * 20], 18, fill=PEAU) for j in range(4)]
        lumiere(d=(-.3, -.8), rim=(150, 200, 220), sh=(14, 16, 30), ks=.8, kr=.8, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0); return zoomer(img, 1.02 + .06 * u, 900)
    return f
def _chambre_papa():
    im = Image.new("RGB", (W, H), (30, 40, 56)); d = ImageDraw.Draw(im); [d.rectangle([x, 0, x + 30, H], fill=(26, 36, 50)) for x in range(0, W, 70)]
    ims, d, _ = calque(0, 0, W, H, 1.0, (60, 70, 100)); d.rounded_rectangle([0, 1100, W, 1500], 50, fill=(80, 60, 50)); d.rounded_rectangle([-40, 1250, W + 40, 1900], 80, fill=(70, 96, 140)); [d.line([(0, y), (W, y)], fill=(60, 84, 124), width=12) for y in range(1320, 1900, 90)]; d.rounded_rectangle([300, 1150, 780, 1290], 40, fill=(214, 220, 230))
    d.rounded_rectangle([780, 1060, 990, 1180], 16, fill=(40, 30, 30)); lumiere(d=(-.3, -.8), rim=(150, 190, 230), sh=(12, 14, 30), ks=.7, kr=.5, cast=.5, co=(12, 18)); relief(im, ims, 0, 0, 1500, 1.0); ImageDraw.Draw(im).text((885, 1120), "3:00", font=_police(70), fill=(255, 70, 60), anchor="mm"); return im
def v_lit(t, e, u):         # il ne dort pas, les mains sur les oreilles ; ses pleurs remplissent la chambre
    img = une_fois("chpapa", _chambre_papa).copy(); ims, d, _ = calque(0, 0, W, H, 1.0, PEAU); x, y = 540, 1130 + 6 * S(t * 18)
    d.ellipse([x - 150, y - 170, x + 150, y + 150], fill=PEAU); [d.ellipse([x + a - 44, y - 200 + abs(a) * .2, x + a + 44, y - 120 + abs(a) * .2], fill=CHEV) for a in range(-150, 160, 42)]
    for s in (-1, 1): ex, ey = x + s * 60, y - 20; d.ellipse([ex - 34, ey - 40, ex + 34, ey + 40], fill=(248, 244, 236)); d.ellipse([ex - 11, ey - 11, ex + 11, ey + 11], fill=(30, 20, 18)); d.ellipse([ex - 50, ey - 48, ex + 50, ey + 48], outline=(30, 26, 26), width=9)
    d.polygon([(x - 80, y + 60), (x, y + 50), (x + 80, y + 60), (x + 64, y + 80), (x, y + 70), (x - 64, y + 80)], fill=CHEV); d.ellipse([x - 30, y + 90, x + 30, y + 130], fill=(70, 22, 26))
    for s in (-1, 1): d.line([(x + s * 330, y + 500), (x + s * 300, y + 200), (x + s * 170, y - 10)], fill=PULL, width=110, joint="curve"); d.ellipse([x + s * 170 - 60, y - 80, x + s * 170 + 60, y + 60], fill=PEAU)
    lumiere(d=(-.3, -.8), rim=(150, 200, 220), sh=(14, 16, 30), ks=.8, kr=.8, cast=.4, co=(14, 20)); relief(img, ims, 0, 0, 900, 1.0); cri(img, 540, 520, 1.1, t, 1.0); return secoue(zoomer(img, 1 + .08 * u, 900), t, 3)
def _porte_gros():
    im = Image.new("RGB", (W, H), (50, 40, 36)); ims, d, _ = calque(0, 0, W, H, 1.0, (110, 70, 50)); d.rectangle([60, 0, 1020, H], fill=(112, 72, 50)); [d.rectangle([140, y, 940, y + 560], outline=(84, 52, 38), width=18) for y in (80, 720, 1360)]; lumiere(d=(-.3, -.8), rim=(150, 190, 230), sh=(12, 14, 30), ks=.7, kr=.5, cast=.5, co=(12, 18)); relief(im, ims, 0, 0, 1500, 1.0); return im
def verrou(ouvre):
    def f(t, e, u):
        img = une_fois("porte", _porte_gros).copy(); k = E(min(1, u / .4)); a = (1 - k) if ouvre else k; d = ImageDraw.Draw(img); d.rounded_rectangle([380, 760, 700, 1160], 30, fill=(186, 160, 100)); d.ellipse([500, 900, 580, 980], fill=(40, 30, 24)); d.rectangle([700, 900 - 60, 700 + 200 * a, 900 + 60], fill=(200, 176, 110))
        cx, cy = 540, 940; ang = -math.pi / 2 * a; ims, d, _ = calque(0, 0, W, H, 1.0, PEAU); bx, by = cx + 160 * math.cos(ang), cy + 160 * math.sin(ang); d.line([(cx, cy), (bx, by)], fill=(214, 200, 150), width=34); d.ellipse([bx - 60, by - 60, bx + 60, by + 60], fill=(214, 200, 150))
        d.line([(bx + 40, by + 60), (bx + 260, by + 560), (bx + 300, H + 100)], fill=PULL, width=210, joint="curve"); d.ellipse([bx - 100, by - 40, bx + 120, by + 180], fill=PEAU); [d.rounded_rectangle([bx - 110 + j * 46, by - 90, bx - 70 + j * 46, by + 40], 20, fill=PEAU) for j in range(4)]
        lumiere(d=(-.3, -.8), rim=(150, 200, 220), sh=(14, 16, 30), ks=.8, kr=.8, cast=.5, co=(14, 22)); relief(img, ims, 0, 0, 900, 1.0); return secoue(zoomer(img, 1.0 + .06 * u, 900), t, 6 * pic(u, .42, .08))
    return f


def choix_(t, e, u): return zoomer(v_gros(t, 9.0, .7), 1.03 + .04 * E(u), 780)
PLANS = [v_riviere, v_n1, v_n2, v_n3, v_n4, v_fille, v_derriere, v_gros, choix_, choix_, craie_gros(1), v_lit, verrou(False), craie_gros(2), craie_gros(3), verrou(True)]
SHOTS = {i: [(0, f)] for i, f in enumerate(PLANS)}
PLAN_CHOIX, CHOIX_ANIME, PARLANTS, CAMERA, DEC = 8, True, (), {}, {}
ICONES = {"A": (7, .9), "B": (5, .7)}
def plan(i, e, u, t):
    _M.horloge(t); f, el, ul = _M.segment(SHOTS, i, e, u); return (f or choix_)(t, el, ul).convert("RGB").point(LUTD)
