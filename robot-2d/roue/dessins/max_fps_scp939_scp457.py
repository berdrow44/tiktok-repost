# SCP-939 contre SCP-457 dans la chaufferie, 100 % PREMIÈRE PERSONNE (3D fps3d + plans 2D vus par toi).
# plan(i, e, u, t) : i = scène (0 à 21) ; 22 = choix A / B ; 23 = appel à commenter ; 100 / 101 = portraits du duel.
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.dirname(ICI))
from max2d import *
import max2d as M
import fps3d as F
from langue import L as TL
from horreur_peau import horreur
from max_roue_scp096 import debris
from max_scp049 import beton
from max_scp106_loup_garou import froid, chaud, flou
import max_scp106_scp096 as P
from max_scp106_scp096 import bras, paupiere, MANCHE
from max_fps_scp106_scp096 import mains_course, secoue, rouge, coeur

DEC, fond, ROUES = P.DEC, P.fond, P.ROUES
S = math.sin
def E(u): return ease(u)
def vite(u, a, b): return ease((u - a) / (b - a))


def chaufferie():
    """les murs de la 3D : béton, tuyaux rouillés, panneau « chaufferie »"""
    T = F.textures()
    if "chauf" not in T:
        r = np.random.default_rng(939); c = Cv(1024, 800); beton(c, 0, 0, 1024, 800, (104, 96, 86), 457, 256, 267)
        for y, h, col in ((110, 46, (110, 62, 40)), (190, 26, (96, 98, 96)), (640, 54, (110, 62, 40))):
            c.r((0, y, 1024, y + h), col); c.l([(0, y + 8), (1024, y + 8)], 5, (190, 150, 120))
            for x in range(70, 1024, 320): c.r((x, y - 12, x + 34, y + h + 12), (62, 52, 46))
        for _ in range(30): x, y = r.uniform(20, 1000), r.uniform(120, 660); c.l([(x, y), (x + r.uniform(-8, 8), y + r.uniform(40, 180))], r.uniform(3, 12), (60, 34, 20, int(r.uniform(50, 120))))
        c.rr((330, 300, 700, 420), 8, (220, 182, 44)); c.d.text((1030, 720), TL("CHAUFFERIE"), font=police(66), fill=(30, 24, 18), anchor="mm")
        c.noise(5, 7); T["chauf"] = np.asarray(c.out())
    T["mur"] = T["chauf"]


# ================= SCP-939 =================
ROUGE939 = (158, 44, 38)
def meute(img, x, y, h, jaw=.4, walk=None, tete=0.0, griffes=1.0):
    """SCP-939 : bête rouge sans yeux, à quatre pattes, de face ; pieds en y, hauteur h. Une gueule énorme pleine d'aiguilles."""
    f = 1.4 if h < 1500 else 1.0
    x0, y0, x1, y1 = int(max(x - .62 * h, -200)), int(max(y - 1.12 * h, -200)), int(min(x + .62 * h, W + 200)), int(min(y + .06 * h, H + 200))
    ims, d, Pt = calque(x0, y0, x1, y1, f, ROUGE939)
    N = M.NOW; r = np.random.default_rng(939); c = ROUGE939; dk = shade_of(c, .42); lt = light_of(c, .14)
    pas_ = S(walk) if walk is not None else 0.0
    br = .01 * S(N * 3.1)
    q = lambda u, v: Pt(x + u * h, y - v * h)
    poly = lambda pts, col: d.polygon([q(*p) for p in pts], fill=col)
    def ell(u, v, a, b, col): d.ellipse([*q(u - a, v + b), *q(u + a, v - b)], fill=col)
    def membre(pts, w, col): limb(d, [q(*p) for p in pts], w * h * f, col)
    for s in (-1, 1):                                    # pattes arrière, coudes hauts
        a = .05 * max(0, pas_ * s)
        membre([(s * .16, .60), (s * .46, .66 + a), (s * .40, .05 + a)], .075, dk)
        for k in range(3): poly([(s * (.36 + k * .05), .06 + a), (s * (.40 + k * .05), .06 + a), (s * (.40 + k * .065), -.01 + a)], (214, 200, 168))
    ell(0, .63 + br, .27, .30, shade_of(c, .18))         # dos voûté
    for k in range(13):                                  # épines dorsales
        a = math.pi * (k + .5) / 13; ux, vy = -math.cos(a) * .26, .63 + br + math.sin(a) * .29; lg = .13 + .05 * (k % 2)
        poly([(ux - .022, vy - .03), (ux - math.cos(a) * lg, vy + math.sin(a) * lg), (ux + .022, vy - .03)], (112, 30, 30))
    for _ in range(140):
        u, v = r.uniform(-.25, .25), r.uniform(.40, .88)
        if (u / .26) ** 2 + ((v - .63) / .29) ** 2 < 1: k = r.uniform(.008, .026); ell(u, v + br, k, k * .7, jit(c, r, 22))
    for k in range(5):                                   # côtes
        for s in (-1, 1): d.line([q(s * .05, .52 - k * .035 + br), q(s * .20, .56 - k * .045 + br)], fill=(206, 120, 96), width=max(2, int(h * f * .008)))
    for s in (-1, 1):                                    # pattes avant, longues
        a = .07 * max(0, -pas_ * s)
        membre([(s * .20, .60 + br), (s * .34, .34 + a), (s * .25, .05 + a)], .09, c)
        ell(s * .25, .05 + a, .066, .038, c)
        for k in range(4):
            u = s * .25 + (k - 1.5) * .038; poly([(u - .012, .05 + a), (u + .012, .05 + a), (u + (k - 1.5) * .012, -.035 * griffes + a)], (226, 214, 180))
    hx, hv = .045 * S(tete) + .008 * S(N * 2.3), .50 + br * 1.6 - .02 * abs(pas_)
    o = .02 + .24 * jaw
    poly([(hx - .16, hv + .02), (hx + .16, hv + .02), (hx + .14, hv - .10 - o), (hx + .06, hv - .17 - o), (hx - .06, hv - .17 - o), (hx - .14, hv - .10 - o)], shade_of(c, .1))   # mâchoire
    poly([(hx - .13, hv + .02), (hx + .13, hv + .02), (hx + .11, hv - .09 - o), (hx, hv - .12 - o), (hx - .11, hv - .09 - o)], (34, 4, 6))
    if o > .07: ell(hx, hv - .09 - o * .68, .06, o * .2, (172, 62, 70))
    poly([(hx - .10, hv + .34), (hx + .10, hv + .34), (hx + .17, hv + .20), (hx + .18, hv + .05), (hx + .12, hv - .01), (hx - .12, hv - .01), (hx - .18, hv + .05), (hx - .17, hv + .20)], c)  # crâne lisse, SANS yeux
    for _ in range(70):                                  # peau grumeleuse
        u, v = r.uniform(-.14, .14), r.uniform(.04, .30); k = r.uniform(.006, .017); ell(hx + u, hv + v, k, k * .8, jit(c, r, 30))
    for j in range(5):                                   # plis verticaux, aucun œil
        u = hx + (j - 2) * .045
        d.line([q(u + (j - 2) * .016, hv + .32 - abs(j - 2) * .025), q(u + r.uniform(-.015, .015), hv + .20), q(u - (j - 2) * .008, hv + .09)], fill=dk, width=max(2, int(h * f * .007)), joint="curve")
    for s in (-1, 1): poly([(hx + s * .014, hv + .075), (hx + s * .022, hv + .072), (hx + s * .040, hv + .042), (hx + s * .030, hv + .040)], (24, 4, 6))
    for k in range(13):                                  # aiguilles
        u = hx - .13 + k * .0217; lg = r.uniform(.035, .085) * (1.4 if k in (2, 10) else 1)
        poly([(u - .008, hv + .012), (u + .008, hv + .012), (u + r.uniform(-.01, .01), hv + .012 - lg)], jit((228, 220, 192), r, 16))
    for k in range(9):
        u = hx - .085 + k * .0212; lg = r.uniform(.035, .075)
        poly([(u - .007, hv - .10 - o), (u + .007, hv - .10 - o), (u + r.uniform(-.008, .008), hv - .10 - o + lg)], jit((216, 208, 178), r, 16))
    d.line([q(hx - .14, hv + .015), q(hx, hv + .028), q(hx + .14, hv + .015)], fill=(96, 14, 20), width=max(2, int(h * f * .016)), joint="curve")
    relief(img, horreur(ims, 39, .8, .85), x0, y0, min(h, 1500), f)

H939 = 1.75
def s939(t, v=9, jaw=.55):
    k = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    def d(im): M.horloge(k * .2); meute(im, 540, 1650, 1000, jaw=jaw, walk=k * math.pi / 4 if v else None)
    return F.sprite(("939", k, jaw, bool(v)), d, 1000)


# ================= SCP-457 =================
def brule(img, x, y, h, k=1.0, visage=1.0, bouche=.4, t=None, bras_=0.0, halo=1.0):
    """SCP-457 : un homme fait de flammes. pieds en y, hauteur h ; bras_ 0 = le long du corps, 1 = tendus vers toi"""
    t = M.NOW if t is None else t
    h = h * k
    if h < 8: return
    if halo: lueur(img, x, y - .55 * h, max(30, .8 * h), (255, 120, 30), .34 * halo)
    x0, y0, x1, y1 = int(max(x - .8 * h, -200)), int(max(y - 1.35 * h, -200)), int(min(x + .8 * h, W + 200)), int(min(y + .05 * h, H + 200))
    if x1 - x0 < 8 or y1 - y0 < 8: return
    f = 1.0
    r = np.random.default_rng(457)
    couches = (((150, 24, 8), 1.22, 235), ((226, 62, 10), 1.06, 255), ((255, 138, 20), .80, 255), ((255, 214, 72), .50, 255))
    for col, w, al in couches:
        ims, d, Pt = calque(x0, y0, x1, y1, f, col)
        q = lambda u, v: Pt(x + u * h, y - v * h)
        def langue(u, v, lu, lv, larg, ph):          # une flamme qui ondule
            pts = []
            for side in (1, -1):
                seq = range(0, 7) if side > 0 else range(6, -1, -1)
                for j in seq:
                    a = j / 6; on = .045 * S(t * 11 + ph + a * 5) * a
                    pts.append(q(u + lu * a + on + side * larg * (1 - a) ** 1.1, v + lv * a))
            d.polygon(pts, fill=col + (al,))
        def corps(pts, ep): limb(d, [q(*p) for p in pts], ep * h * f, col + (al,))
        corps([(-.09, .02), (-.07, .26), (0, .42)], .10 * w); corps([(.09, .02), (.07, .26), (0, .42)], .10 * w)
        corps([(0, .42), (0, .70)], .21 * w)
        for s in (-1, 1):
            coude = (s * (.22 + .02 * S(t * 3 + s)), .52 + .12 * bras_); main = (s * (.27 - .10 * bras_), .34 + .28 * bras_)
            corps([(s * .09, .68), coude, main], .068 * w)
            for j in range(3): langue(main[0] + s * (j - 1) * .025, main[1], s * .03, .10 + .03 * j, .022 * w, j * 2 + s)
        d.ellipse([*q(-.085 * w, .90), *q(.085 * w, .72)], fill=col + (al,))
        for j in range(9):
            u = -.13 + j * .032; langue(u, .62 + .24 * (1 - abs(u) / .14), r.uniform(-.06, .06), (.18 + r.uniform(0, .20)) * (.6 + .4 * S(t * 9 + j * 2.1)) * w, .034 * w, j * 1.7)
        for j in range(8):
            s = 1 if j % 2 else -1; v = .10 + j * .07; langue(s * .08, v, s * (.10 + .04 * S(t * 7 + j)), .15, .034 * w, j * 2.9)
        flo = ims.filter(ImageFilter.GaussianBlur(max(.6, h * .004)))
        img.paste(flo.convert("RGB"), (x0, y0), flo.getchannel("A"))
    if visage > 0:
        ims, d, Pt = calque(x0, y0, x1, y1, f, (50, 10, 4))
        q = lambda u, v: Pt(x + u * h, y - v * h)
        for s in (-1, 1):
            d.polygon([q(s * .012, .818), q(s * .068, .852), q(s * .074, .815), q(s * .040, .795)], fill=(46, 6, 2, 255))
            d.ellipse([*q(s * .040 - .011, .826), *q(s * .040 + .011, .806)], fill=(255, 250, 214, 255))
        o = .012 + .06 * bouche
        d.polygon([q(-.058, .778), q(-.02, .765), q(0, .775), q(.02, .765), q(.058, .778), q(.034, .765 - o), q(0, .752 - o), q(-.034, .765 - o)], fill=(46, 6, 2, 255))
        a = ims.getchannel("A").point(lambda v: int(v * visage))
        img.paste(ims.convert("RGB"), (x0, y0), a)
    for j in range(26):                               # braises qui montent
        a = (t * (.35 + (j % 7) * .07) + j * .137) % 1
        px = x + h * (.34 * math.sin(j * 2.7) + .05 * S(t * 4 + j)); py = y - h * (.3 + 1.0 * a); qq = max(2, h * .006 * (1 - a))
        ImageDraw.Draw(img).ellipse([px - qq, py - qq, px + qq, py + qq], fill=(255, int(220 - 120 * a), 60))


def feu(img, x, y, s, t, graine=1):
    """un foyer : des langues de flammes qui ondulent, pied en (x, y)"""
    r = np.random.default_rng(graine); lueur(img, x, y - 90 * s, max(20, int(230 * s)), (255, 130, 30), .35)
    ims = Image.new("RGBA", (int(260 * s) + 4, int(420 * s) + 4), (200, 40, 8, 0)); d = ImageDraw.Draw(ims); cx, by = 130 * s, 400 * s
    for col, k in (((196, 34, 8, 210), 1.0), ((255, 112, 16, 235), .74), ((255, 204, 64, 255), .46)):
        r2 = np.random.default_rng(graine + 5)
        for i in range(7):
            u = (i - 3) * 26 * s * k + r2.uniform(-10, 10) * s; hh = (150 + r2.uniform(0, 210) * (1 - abs(i - 3) / 4)) * s * k * (.8 + .2 * S(t * 11 + i * 2)); j = 34 * s * S(t * 8 + i * 1.7); w = 30 * s * k
            d.polygon([(cx + u - w, by), (cx + u - w * .7 + j * .3, by - hh * .45), (cx + u + j, by - hh), (cx + u + w * .5 + j * .5, by - hh * .4), (cx + u + w, by), (cx + u, by + 16 * s)], fill=col)
    ims = ims.filter(ImageFilter.GaussianBlur(max(1, 4 * s))); img.paste(ims.convert("RGB"), (int(x - cx), int(y - by)), ims.getchannel("A"))

def chauffe(img, k):
    """la lumière orange du feu sur tout le décor"""
    if k <= 0: return img
    o = ImageChops.multiply(img, Image.new("RGB", img.size, (255, 186, 128)))
    o = ImageChops.screen(o, Image.new("RGB", img.size, (46, 16, 0)))
    return Image.blend(img, o, min(1, k))


def vue457(img, c, t, x, z, hm, **k):
    """pose SCP-457 dans le couloir 3D (dessiné par-dessus, sans assombrissement : il est la lumière)"""
    ca, sa = math.cos(c.lacet), math.sin(c.lacet); rx, rz = x - c.x, z - c.z
    zc, xc = rx * sa + rz * ca, rx * ca - rz * sa
    if zc < .25: return img
    f = (F.RW / 2) / math.tan(math.radians(c.champ) / 2)
    sx = 1.5 * (F.RW / 2 + f * xc / zc); sy = 1.5 * (F.RH / 2 - f * ((F.SOL - c.y) / zc - math.tan(c.tangage)))
    brule(img, sx, sy, 1.5 * f * hm / zc, t=t, **k); return img

def cam3d(t, z, v=.2, peur=.8, **k):
    chaufferie(); return F.marche(F.Cam(z=z, **k), t, v, peur)


# ================= tes mains, l'allumette, le téléphone =================
def flamme(img, x, y, s, t):
    lueur(img, x, y - 40 * s, int(260 * s), (255, 170, 70), .5)
    ims, d, Pt = calque(int(x - 90 * s), int(y - 240 * s), int(x + 90 * s), int(y + 30 * s), 2, (255, 130, 20))
    j = 12 * S(t * 17) * s
    for col, k in (((255, 110, 20, 235), 1.0), ((255, 196, 50, 255), .68), ((255, 250, 214, 255), .36)):
        d.polygon([Pt(x - 40 * s * k, y - 30 * s), Pt(x - 24 * s * k, y - 90 * s * k), Pt(x + j * k, y - 200 * s * k), Pt(x + 26 * s * k, y - 88 * s * k), Pt(x + 40 * s * k, y - 30 * s), Pt(x, y + 6 * s)], fill=col)
    ims = ims.filter(ImageFilter.GaussianBlur(2))
    a = ims.resize((ims.width // 2, ims.height // 2), Image.LANCZOS); img.paste(a.convert("RGB"), (int(x - 90 * s), int(y - 240 * s)), a.getchannel("A"))

def allumette(img, t, x=690, y=1330, allume=1.0, brule_=0.0):
    """ta main droite qui tient l'allumette, en bas de l'image"""
    j = 7 * S(t * 3.3); d = ImageDraw.Draw(img)
    bx, by = x - 70, y - 250 + j
    d.line([(x + 6, y + 40 + j), (bx, by)], fill=(196, 160, 106), width=22)
    d.line([(bx + 4 + 40 * brule_, by + 14 + 130 * brule_), (bx, by)], fill=(40, 24, 18), width=24)
    d.ellipse([bx - 16, by - 20, bx + 16, by + 16], fill=(70, 20, 14))
    chaud(); bras(img, (x + 20, y + 90 + j), (1120, 2450), 140, .55)
    if allume > 0: flamme(img, bx, by, allume, t)

def noir_allumette(img, t, x, y, r=620, amb=.20):
    """tout est noir sauf autour de la flamme"""
    m = Image.new("L", (W // 4, H // 4), 0); rr = r * (1 + .05 * S(t * 13) + .03 * S(t * 31))
    ImageDraw.Draw(m).ellipse([(x - rr) / 4, (y - rr * 1.25) / 4, (x + rr) / 4, (y + rr * 1.25) / 4], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(rr * .11)).resize((W, H), Image.BICUBIC)
    chaudt = ImageChops.multiply(img, Image.new("RGB", img.size, (255, 208, 156)))
    return Image.composite(chaudt, Image.blend(Image.new("RGB", img.size, (2, 3, 5)), img, amb), m)

def telephone(img, t, y=1150, sonne=1.0):
    """le téléphone dans ta main : « MAMAN » appelle depuis la maison"""
    j = 14 * S(t * 45) * sonne * (S(t * 7) > -.3)
    ims = Image.new("RGBA", (560, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(ims)
    d.rounded_rectangle([0, 0, 559, 1079], 76, fill=(16, 16, 20), outline=(110, 112, 120), width=8)
    d.rounded_rectangle([28, 28, 531, 1051], 52, fill=(20, 34, 54))
    d.ellipse([160, 190, 400, 430], fill=(190, 120, 110)); d.ellipse([230, 240, 330, 340], fill=(236, 204, 180)); d.ellipse([200, 340, 360, 470], fill=(236, 204, 180))
    d.text((280, 530), TL("MAMAN"), font=police(110), fill=(255, 255, 255), anchor="mm")
    d.text((280, 640), TL("Domicile"), font=police(54), fill=(170, 200, 230), anchor="mm")
    for x, col in ((150, (214, 40, 40)), (410, (50, 190, 80))):
        q = 80 + (10 * S(t * 9) if x > 300 else 0); d.ellipse([x - q, 880 - q, x + q, 880 + q], fill=col)
        d.arc([x - 46, 862, x + 46, 954], 215, 325, fill=(255, 255, 255), width=20)
        for sx in (-34, 34): d.ellipse([x + sx - 16, 862, x + sx + 16, 896], fill=(255, 255, 255))
    lueur(img, 540, y, 620, (110, 160, 230), .25)
    r = ims.rotate(-4 + 2 * S(t * 2), Image.BICUBIC, expand=True)
    img.paste(r, (int(540 - r.width / 2 + j), int(y - r.height / 2)), r.getchannel("A"))
    chaud()
    bras(img, (230 + j, y + 440), (-120, 2450), 150, .6); bras(img, (880 + j, y + 500), (1200, 2450), 150, .6)


# ================= décors 2D =================
def chaudiere_base():
    c = Cv(); beton(c, 0, 0, W, H, (96, 84, 74), 4570, 320, 300)
    for x in (60, 1000): c.l([(x, 0), (x, 1500)], 60, (112, 66, 42)); c.l([(x - 16, 0), (x - 16, 1500)], 10, (184, 140, 110))
    c.rr((140, 330, 940, 1460), 60, (64, 52, 46)); c.rr((200, 520, 880, 1330), 36, (24, 12, 8))
    for x in range(170, 940, 96): c.e((x, 345, x + 22, 367), (160, 146, 120)); c.e((x, 1420, x + 22, 1442), (160, 146, 120))
    c.rr((230, 370, 850, 490), 12, (220, 182, 44)); c.d.text((1080, 862), TL("NE PAS OUVRIR"), font=police(128), fill=(150, 24, 20), anchor="mm")
    c.r((0, 1520, W, H), (50, 44, 40)); c.light([(540, 900, 620, 760, (1.0, .72, .46), .7), (540, 430, 500, 200, (1.0, .9, .66), .5)], (.30, .30, .32)); c.noise(5, 6)
    return c.out()

def chaudiere(t, k=.34, casse=0.0, visage=1.0, bouche=.3, vide=False):
    """le four vitré : la petite flamme (SCP-457) qui te regarde ; casse 0..1 = la vitre se fissure"""
    if "four457" not in DEC: DEC["four457"] = chaudiere_base
    img = decor("four457", chaudiere_base)
    z = img.copy(); lueur(z, 540, 1150, 460, (255, 130, 30), .5 if not vide else .1)
    if not vide: brule(z, 540, 1300, 900, k=k, visage=visage, bouche=bouche, t=t, halo=.6)
    img.paste(z.crop((214, 534, 866, 1316)), (214, 534))
    d = ImageDraw.Draw(img)
    for x in (420, 660): d.line([(x, 534), (x, 1316)], fill=(56, 42, 34), width=16)
    if casse < 1: d.line([(250, 640), (390, 580)], fill=(255, 220, 190), width=10); d.line([(246, 690), (246, 920)], fill=(220, 170, 140), width=8)
    if casse > 0:
        r = np.random.default_rng(4)
        for i in range(13):
            a = i / 13 * 6.28; p = [(540, 920)]
            for j in range(1, 6): p.append((540 + math.cos(a + r.uniform(-.2, .2)) * j * 68 * casse, 920 + math.sin(a + r.uniform(-.2, .2)) * j * 80 * casse))
            d.line(p, fill=(255, 232, 206), width=6)
    return img

def mur2d(t):
    if "mur457" not in DEC:
        def f():
            c = Cv(); beton(c, 0, 0, W, H, (96, 88, 80), 93, 360, 320)
            for y in (300, 1560): c.r((0, y, W, y + 70), (112, 66, 42)); c.l([(0, y + 12), (W, y + 12)], 8, (184, 140, 110))
            c.noise(5, 4); c.light([(540, 900, 640, 800, (1.0, .9, .7), .8)], (.24, .24, .28)); return c.out()
        DEC["mur457"] = f
    return decor("mur457", DEC["mur457"])

def disjoncteur(img, t, mort):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([230, 430, 850, 1250], 26, fill=(84, 88, 84), outline=(22, 22, 22), width=12)
    d.rounded_rectangle([280, 470, 800, 590], 12, fill=(220, 182, 44)); d.text((540, 530), TL("COURANT"), font=police(76), fill=(30, 20, 14), anchor="mm")
    for i in range(4):
        x = 320 + i * 140; d.rounded_rectangle([x, 700, x + 80, 960], 16, fill=(20, 18, 18))
        d.rounded_rectangle([x + 10, 850 if mort else 712, x + 70, 948 if mort else 810], 12, fill=(190, 40, 34))
        on = not mort and S(t * 30 + i) > -.6
        d.ellipse([x + 16, 1040, x + 64, 1088], fill=(90, 240, 110) if on else (60, 16, 14))


# ================= plans =================
def v_neon(t, e, u):              # le couloir de la chaufferie, les lumières s'éteignent
    c = cam3d(t, 1.0 + 1.1 * u, .9, .3, lampe=.9 * (1 - vite(u, .45, .62)))
    img = F.vue(c, t); k = vite(u, .5, .62)
    if u > .45 and S(t * 47) > .1: k = 1
    return assombrir(img, .9 * k)
def v_courant(t, e, u):           # le tableau électrique claque
    mort = u > .35; img = mur2d(t); disjoncteur(img, t, mort)
    if .3 < u < .55: lueur(img, 540, 830, 420, (190, 220, 255), .8 * (S(t * 40) > 0)); debris(img, e - .3 * e / max(u, .01), 24, 540, 830, (255, 240, 170), 700, 9, 1500, (5, 14))
    return secoue(assombrir(img, .55 * vite(u, .4, .55)), t, 16 * max(0, 1 - abs(u - .38) / .14) + 2)
def v_craque(t, e, u):            # tu craques une allumette
    img = mur2d(t); k = vite(u, .35, .5); x, y = 690 - 40 * u, 1340
    allumette(img, t, x + (40 * S(t * 40) if u < .35 else 0), y, 1.3 * k)
    return cam(noir_allumette(img, t, x - 80, y - 330, 120 + 620 * k, .05), t, 1.05, shake=2 + 10 * max(0, 1 - abs(u - .38) / .08))
def v_boite(t, e, u):             # la boîte : plus que trois allumettes
    img = mur2d(t); d = ImageDraw.Draw(img)
    d.rounded_rectangle([190, 800, 890, 1220], 24, fill=(150, 40, 30), outline=(30, 10, 8), width=10); d.rounded_rectangle([230, 840, 850, 1180], 14, fill=(34, 24, 20))
    for i in range(3):
        x = 330 + i * 200 + 8 * S(t * 2 + i); d.line([(x, 1150), (x + 30, 900)], fill=(206, 170, 112), width=34); d.ellipse([x + 4, 860, x + 56, 930], fill=(110, 30, 20))
    d.text((540, 690), "3", font=police(int(240 * (1 + .3 * max(0, 1 - abs(u - .4) / .15)))), fill=(255, 214, 40), anchor="mm", stroke_width=10, stroke_fill=(20, 8, 6))
    chaud(); bras(img, (230, 1270), (-150, 2450), 170, .5)
    return cam(noir_allumette(img, t, 540, 930, 620, .1), t, 1.0 + .12 * E(u), (540, 920), shake=2)
def v_appel(t, e, u):             # dans le noir, au fond, la voix : des ondes
    c = cam3d(t, 3.0 + .4 * u, .1, .8, lampe=.2); img = noir_allumette(F.vue(c, t), t, 560, 1050, 620, .35)
    d = ImageDraw.Draw(img)
    for k in range(4):
        a = (t * .9 + k / 4) % 1; r = 40 + 330 * a; g = int(230 * (1 - a))
        d.arc([540 - r, 800 - r, 540 + r, 800 + r], -40, 40, fill=(g, g, g), width=8); d.arc([540 - r, 800 - r, 540 + r, 800 + r], 140, 220, fill=(g, g, g), width=8)
    allumette(img, t); return secoue(img, t, 3)
def v_tete(t, e, u):              # ta tête se tourne d'un coup
    k = vite(u, .1, .4); c = cam3d(t, 3.4, .2, 1.2, lacet=-.9 * (1 - k), lampe=.3)
    img = F.vue(c, t, flou_lacet=.6 * max(0, 1 - abs(u - .25) / .15)); img = noir_allumette(img, t, 610, 1050, 640, .3); allumette(img, t); return secoue(img, t, 6)
def v_maman(t, e, u):             # la silhouette d'une femme, au loin… trop immobile
    c = cam3d(t, 3.0 + .5 * u, .2, 1.0, lampe=.35, champ=74 - 30 * E(u)); img = F.vue(c, t)
    d = ImageDraw.Draw(img); h = 330 + 300 * E(u); x, y = 540, 980 + .3 * h; col = (6, 5, 8)
    d.polygon([(x - .2 * h, y), (x - .09 * h, y - .66 * h), (x + .09 * h, y - .66 * h), (x + .2 * h, y)], fill=col)
    d.ellipse([x - .11 * h, y - .90 * h, x + .11 * h, y - .66 * h], fill=col)
    d.polygon([(x - .11 * h, y - .80 * h), (x - .17 * h, y - .44 * h), (x - .05 * h, y - .52 * h), (x, y - .70 * h), (x + .05 * h, y - .52 * h), (x + .17 * h, y - .44 * h), (x + .11 * h, y - .80 * h)], fill=col)
    for s in (-1, 1): d.line([(x + s * .06 * h, y - .05 * h), (x + s * .07 * h, y + .16 * h)], fill=col, width=int(.055 * h))
    for s in (-1, 1): d.line([(x + s * .08 * h, y - .62 * h), (x + s * .17 * h, y - .25 * h)], fill=col, width=int(.05 * h))
    img = noir_allumette(img, t, 600, 1100, 700, .4); allumette(img, t); return secoue(img, t, 3)
def v_bouche_ombre(t, e, u):      # très près : la silhouette ouvre une bouche trop grande
    img = assombrir(mur2d(t), .82); d = ImageDraw.Draw(img)
    d.polygon([(130, H), (300, 1150), (780, 1150), (950, H)], fill=(5, 4, 8)); d.ellipse([290, 450, 790, 1190], fill=(5, 4, 8))
    d.polygon([(300, 760), (150, 1660), (330, 1500), (420, 1180), (660, 1180), (750, 1500), (930, 1660), (780, 760)], fill=(5, 4, 8))
    for i in range(16): d.line([(340 + i * 27, 520 + abs(i - 8) * 14), (300 + i * 32 + 14 * S(t * 2 + i), 760 + (i % 3) * 60)], fill=(22, 16, 22), width=7)
    o = 20 + 250 * vite(u, .35, .8); d.ellipse([430, 900 - o * .5, 650, 900 + o], fill=(56, 4, 6))
    for i in range(8):
        x = 440 + i * 29; d.polygon([(x, 900 - o * .45), (x + 20, 900 - o * .45), (x + 10, 900 - o * .45 + 20 + o * .2)], fill=(214, 204, 176))
    return cam(img, t, 1.0 + .2 * u, (540, 850), shake=4 + 10 * vite(u, .5, .8))
def v_avance_voix(t, e, u):       # tu avances vers la voix, l'allumette devant toi
    c = cam3d(t, 3.6 + 2.2 * u, 1.0, .5, lampe=.3); img = noir_allumette(F.vue(c, t), t, 600, 1050, 700, .28); allumette(img, t); return img
def v_pas(t, e, u):               # tes pieds avancent sur le béton
    c = cam3d(t, 5.0 + 1.2 * u, 1.1, .5, tangage=-.75, lampe=.6); img = F.vue(c, t)
    ims, d, Pt = calque(0, 900, W, H + 300, 1.0, MANCHE)
    for s in (-1, 1):
        a = max(0, S(t * 6) * s); px, py = 540 + s * 200, 1760 - 220 * a
        limb(d, [Pt(px + s * 100, 2200), Pt(px, py)], 190, MANCHE); d.rounded_rectangle([*Pt(px - 82, py - 230), *Pt(px + 82, py + 60)], 80, fill=(34, 30, 30))
    relief(img, ims, 0, 900, 700, 1.0); return noir_allumette(img, t, 540, 1350, 640, .3)
def v_tel(t, e, u):               # ton téléphone vibre : MAMAN
    img = assombrir(flou("couloir", 14), .6); telephone(img, t, 1950 - 800 * vite(u, 0, .3)); return secoue(img, t, 4)
def v_tel_zoom(t, e, u):
    img = assombrir(flou("couloir", 14), .65); telephone(img, t, 1150); return cam(img, t, 1.35 + .2 * u, (540, 950), shake=5)
def v_tel_baisse(t, e, u):        # tu lèves les yeux du téléphone vers le noir
    c = cam3d(t, 5.6, .1, 1.3, lampe=.25); img = noir_allumette(F.vue(c, t), t, 560, 900, 560, .3)
    d = ImageDraw.Draw(img); h = 640
    d.polygon([(410, 1190), (480, 760), (600, 760), (670, 1190)], fill=(6, 5, 8)); d.ellipse([468, 610, 612, 770], fill=(6, 5, 8))
    telephone(img, t, 1500 + 700 * vite(u, .1, .7)); return secoue(img, t, 6)
def v_qui(t, e, u):               # qui t'appelle, alors ? deux formes, un point d'interrogation
    img = v_bouche_ombre(t, e, .25); d = ImageDraw.Draw(img)
    d.text((540, 300 + 20 * S(t * 4)), "?", font=police(int(300 + 60 * E(u))), fill=(255, 214, 40), anchor="mm", stroke_width=12, stroke_fill=(20, 8, 6))
    return secoue(rouge(img, .4 * u), t, 5)
def v_eclaire(t, e, u):           # la flamme monte : une forme rouge apparaît
    k = vite(u, .15, .6); c = cam3d(t, 4.0, .1, 1.2, lampe=.2 + .5 * k)
    img = F.vue(c, t, [(s939(t, 0, .2), 0, 7.4 - 1.0 * k, H939)]); img = noir_allumette(img, t, 540, 1000, 260 + 560 * k, .12)
    allumette(img, t, 800, 1500, 1.0 + .5 * k); return secoue(img, t, 4 + 14 * max(0, 1 - abs(u - .55) / .12))
def v_gueule(t, e, u):            # sa gueule pleine de dents, sans yeux
    img = assombrir(mur2d(t), .55); meute(img, 540, 2700 + 60 * u, 2500 + 260 * u, jaw=.3 + .6 * vite(u, .2, .7), tete=.3 * S(t * 2))
    return secoue(noir_allumette(img, t, 540, 960, 900, .3), t, 7)
def v_dossier(t, e, u):           # la fiche : elle vole les voix
    img = assombrir(mur2d(t), .35); y = int(900 * (1 - vite(u, 0, .25)) + 8 * S(t * 3))
    ims, d, Pt = calque(60, 100, 1020, 1900, 1.3)
    tx = lambda x, yy, s, z, c=(40, 34, 32): d.text(Pt(x, yy + y), s, font=police(z * 1.3), fill=c, anchor="mm")
    q = lambda pts, c: d.polygon([Pt(a, b + y) for a, b in pts], fill=c)
    q([(160, 420), (920, 400), (942, 1500), (180, 1530)], (196, 158, 96)); q([(206, 470), (880, 454), (896, 1460), (222, 1480)], (236, 230, 212))
    tx(545, 560, "SCP-939", 106, (150, 30, 26)); tx(545, 690, TL("IMITE LES VOIX"), 62)
    d.rectangle([*Pt(300, 790 + y), *Pt(790, 1290 + y)], fill=(40, 40, 34)); tx(545, 1390, TL("AVEUGLE"), 80, (150, 30, 26))
    relief(img, ims, 60, 100, 900, 1.3)
    if 0 <= 790 + y < H - 500:
        z = Image.new("RGB", (W, H), (30, 30, 26)); froid(); meute(z, 545, 1310 + y, 540, jaw=.7); img.paste(z.crop((300, 790 + y, 790, 1290 + y)), (300, 790 + y))
    chaud()
    for s in (-1, 1): bras(img, (540 + s * 440, 1500 + y), (540 + s * 640, 2400), 150)
    return img
def v_voix_meute(t, e, u):        # sa gueule s'ouvre, des ondes en sortent : la voix volée
    img = v_gueule(t, e, .3 + .25 * S(t * 5)); d = ImageDraw.Draw(img)
    for k in range(4):
        a = (t * 1.1 + k / 4) % 1; r = 120 + 520 * a; g = int(255 * (1 - a))
        for a0 in (-40, 140): d.arc([540 - r, 1150 - r, 540 + r, 1150 + r], a0, a0 + 80, fill=(g, g, g), width=12)
    return img
def v_aveugle(t, e, u):           # sa tête passe tout près : pas d'yeux
    img = assombrir(mur2d(t), .6); meute(img, 100 + 700 * E(u), 3200, 3000, jaw=.15, tete=S(t * 2.4))
    return secoue(noir_allumette(img, t, 540, 800, 900, .3), t, 4)
def v_oreille(t, e, u):           # elle écoute : la tête penche à chaque souffle
    c = cam3d(t, 4.0, .05, .8, lampe=.4); x = .35 * S(t * 2.2)
    img = F.vue(c, t, [(s939(t, 0, .1), x, 6.4 - .8 * u, H939)]); img = noir_allumette(img, t, 540, 1000, 700, .22)
    d = ImageDraw.Draw(img)
    for k in range(3):                                   # ton souffle, petites volutes
        a = (t * .7 + k / 3) % 1; r = 30 + 90 * a; g = int(170 * (1 - a)) + 30
        d.arc([540 - r + 120 * a, 1640 - 260 * a - r, 540 + r + 120 * a, 1640 - 260 * a + r], 200, 340, fill=(g, g, g + 10), width=7)
    return img
def v_souffle(t, e, u):           # tu mets la main sur ta bouche
    c = cam3d(t, 4.0, .02, 1.4, lampe=.4); img = F.vue(c, t, [(s939(t, 0, .2), 0, 5.6 - .6 * u, H939)])
    img = noir_allumette(img, t, 540, 950, 700, .2); chaud(); bras(img, (500 + 6 * S(t * 33), 1950 - 420 * vite(u, 0, .45)), (-150, 2500), 330, .5); return coeur(img, t, 1.6)
def v_face(t, e, u):              # elle est juste devant toi
    img = assombrir(mur2d(t), .6); meute(img, 540 + 8 * S(t * 27), 2500 + 260 * E(u), 2200 + 500 * E(u), jaw=.25 + .15 * S(t * 3), tete=.5 * S(t * 1.6))
    return paupiere(coeur(noir_allumette(img, t, 540, 960, 900, .3), t, 2.2), .12 + .1 * S(t * 4))
def v_doigts(t, e, u):            # la flamme descend jusqu'à tes doigts
    img = assombrir(mur2d(t), .7); b = E(u)
    y = 1450; x = 640
    d = ImageDraw.Draw(img); d.line([(x + 6, y + 40), (x - 90, y - 420)], fill=(196, 160, 106), width=44)
    hx, hy = x - 90 + 92 * b, y - 420 + 440 * b
    d.line([(x - 90, y - 420), (hx, hy)], fill=(40, 24, 18), width=46)
    chaud(); bras(img, (x + 30, y + 130), (1150, 2450), 230, .55); flamme(img, hx, hy, 2.0, t)
    return secoue(rouge(noir_allumette(img, t, hx, hy - 160, 650, .1), .5 * vite(u, .7, 1)), t, 3 + 8 * u)
def v_cri(t, e, u):               # tu cries : la bête se redresse
    img = assombrir(mur2d(t), .5); meute(img, 540, 2150, 1700 + 500 * E(u), jaw=.5 + .5 * vite(u, .2, .5), tete=S(t * 11))
    img = rouge(img, .6 * vite(u, .2, .5)); return secoue(img, t, 10 + 24 * vite(u, .2, .5))
def v_bondit(t, e, u):            # elle fonce sur toi
    k = vite(u, 0, .9) ** 1.5; c = cam3d(t, 4.0, .4, 2.0, lampe=1.0, champ=78 + 10 * k)
    img = F.vue(c, t, [(s939(t, 18, .9), 0, 9.0 - 4.6 * k, H939, {"sol": F.SOL + .5 * S(k * 3.14)})], flou_avant=.14); return secoue(img, t, 14 + 20 * k)
def v_course(t, e, u):            # demi-tour, tu cours
    k = vite(u, 0, .22); c = cam3d(t, 5.0 + 6.0 * u, 2.2, .6, champ=90, lacet=3.0 * (1 - k), fond=15)
    img = F.vue(c, t, flou_lacet=-.55 * max(0, 1 - abs(u - .11) / .11), flou_avant=.4 * (u > .25)); mains_course(img, t); return secoue(img, t, 10)
def v_derriere(t, e, u):          # coup d'œil : elle galope derrière toi
    k = vite(u, 0, .2); c = cam3d(t, 11.0, 1.8, 1.0, lacet=math.pi * k, fond=15, lampe=1.2)
    img = F.vue(c, t, [(s939(t, 18, .8), .2 * S(t * 6), 11.0 - (6.0 - 3.2 * E(u)), H939)], flou_lacet=.8 * max(0, 1 - abs(u - .1) / .1), flou_avant=.1); return secoue(img, t, 16)
def v_porte(t, e, u):             # la porte est fermée, tu tapes dessus
    j = S(t * 23); c = cam3d(t, 13.6, .1, 1.6, fond=15, roulis=2.0 * j, lampe=1.0)
    img = F.vue(c, t); chaud()
    for s in (-1, 1): a = max(0, S(t * 13 + s * 1.6)); bras(img, (540 + s * 220, 900 + 260 * a), (540 + s * 600, 2350), 160, .4)
    return secoue(rouge(img, .3 * max(0, S(t * 9))), t, 26 * max(0, S(t * 13)) + 4)
def v_deux(t, e, u):              # tu te retournes : deux autres sortent du noir
    k = vite(u, 0, .3); c = cam3d(t, 11.5, .2, 1.4, lacet=math.pi * (.4 + .6 * k), fond=15, lampe=1.0)
    a = vite(u, .25, .9)
    img = F.vue(c, t, [(s939(t, 8, .5), .0, 6.0 + 1.0 * a, H939), (s939(t + .3, 8, .7), -.95, 8.8 - 3.0 * a, H939), (s939(t + .6, 8, .7), .95, 9.4 - 3.2 * a, H939)], flou_lacet=.5 * max(0, 1 - abs(u - .15) / .15))
    return secoue(img, t, 8)
def v_trois(t, e, u):             # trois gueules
    img = assombrir(mur2d(t), .7)
    meute(img, 180, 1750, 900 + 120 * u, jaw=.6 + .2 * S(t * 7), tete=S(t * 3)); meute(img, 900, 1750, 900 + 120 * u, jaw=.6 + .2 * S(t * 6 + 2), tete=S(t * 2.6 + 2))
    meute(img, 540, 2050, 1200 + 200 * u, jaw=.5 + .4 * vite(u, .3, .7), tete=.3 * S(t * 2)); return secoue(img, t, 9)
def v_lueur(t, e, u):             # derrière une vitre : une lueur orange
    k = vite(u, 0, .35); c = cam3d(t, 12.0, .2, 1.0, lacet=-.9 * (1 - k), fond=15, lampe=.5)
    img = F.vue(c, t, flou_lacet=.6 * max(0, 1 - abs(u - .2) / .18))
    z = chaudiere(t, .3).resize((W // 2, H // 2)); m = Image.new("L", z.size, 0); ImageDraw.Draw(m).rounded_rectangle([60, 150, 480, 750], 30, fill=255)
    x = int(270 + 600 * (1 - k)); img.paste(z, (x, 430), m); lueur(img, x + 270, 900, 520, (255, 130, 40), .35); return secoue(img, t, 6)
def v_four(t, e, u):              # le four : NE PAS OUVRIR, la petite flamme
    img = chaudiere(t, .3 + .04 * u, visage=vite(u, .4, .7)); return cam(img, t, 1.0 + .16 * E(u), (540, 930), shake=2)
def v_yeux_flamme(t, e, u):       # la petite flamme ouvre les yeux sur toi
    img = chaudiere(t, .44, visage=vite(u, .1, .4), bouche=.2 + .6 * vite(u, .5, .8)); return cam(img, t, 1.7 + .35 * E(u), (540, 1010), shake=3)
def v_fiche457(t, e, u):          # qui c'est : un feu vivant
    img = assombrir(mur2d(t), .65); brule(img, 540, 1650, 900 + 140 * E(u), visage=1, bouche=.3 + .3 * S(t * 6), bras_=.2, t=t)
    d = ImageDraw.Draw(img)
    d.text((540, 300), "SCP-457", font=police(150), fill=(255, 214, 40), anchor="mm", stroke_width=12, stroke_fill=(30, 8, 4))
    d.text((540, 440), TL("LE FEU VIVANT"), font=police(70), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(30, 8, 4))
    return secoue(img, t, 4)
def v_meute_saute(t, e, u):       # la meute saute sur toi
    k = E(u); c = cam3d(t, 11.6, .3, 2.0, lacet=math.pi, fond=15, lampe=1.0, champ=82)
    img = F.vue(c, t, [(s939(t, 18, 1.0), .5 - .2 * k, 8.4 - 3.6 * k, H939, {"sol": F.SOL + .9 * k}), (s939(t + .4, 14, .8), -.8, 8.6 - 2.0 * k, H939)], flou_avant=.12)
    return secoue(img, t, 12 + 16 * u)
def v_coup_vitre(t, e, u):        # ton coude… ton poing brise la vitre
    q = vite(u, .15, .5); img = chaudiere(t, .34, casse=vite(u, .48, .62)); chaud()
    bras(img, (880 - 320 * q, 1750 - 780 * q), (1180, 2450), 210, .15)
    if u > .5: debris(img, e * (u - .5) / max(u, .01), 60, 540, 950, (206, 226, 236), 1500, 4, 1700, (8, 34))
    return secoue(img, t, 40 * max(0, 1 - abs(u - .52) / .12) + 4)
def v_papier(t, e, u):            # la petite flamme avale les papiers
    img = chaudiere(t, .36 + .4 * E(u), casse=1, bouche=.8); d = ImageDraw.Draw(img); r = np.random.default_rng(8)
    for i in range(9):
        a = min(1, max(0, u * 1.8 - i * .09))
        if 0 < a < 1:
            x0, y0 = r.uniform(0, W), r.uniform(1500, 1850); x = x0 + (540 - x0) * a; y = y0 + (1050 - y0) * a - 220 * math.sin(a * 3.14); q = 80 * (1 - .6 * a); an = a * 7 + i
            pts = [(x + q * math.cos(an + k * 1.571) * (1.3 if k % 2 else 1), y + q * math.sin(an + k * 1.571) * (1.3 if k % 2 else 1)) for k in range(4)]
            d.polygon(pts, fill=(236, 226, 200) if a < .65 else (90, 50, 20))
    return secoue(img, t, 8)
def v_geant(t, e, u):             # il devient géant
    k = E(u); c = cam3d(t, 11.0, .2, 1.6, lacet=.05 * S(t * 3), fond=16, lampe=.6, tangage=.02 + .10 * k)
    img = chauffe(F.vue(c, t), .6 + .4 * k); vue457(img, c, t, 0, 14.0 - .6 * k, .9 + 1.9 * k, bras_=.3 * k, bouche=.4 + .5 * k)
    return secoue(img, t, 10 + 20 * max(0, 1 - abs(u - .7) / .2))
def v_attrape(t, e, u):           # il attrape la première bête
    k = vite(u, .05, .55); c = cam3d(t, 3.0, .3, 1.6, lampe=1.0)
    img = chauffe(F.vue(c, t, [(s939(t, 14, .9), .3 * S(t * 8) * (1 - k), 5.4 + .9 * k, H939, {"sol": F.SOL + .75 * k})]), .7)
    vue457(img, c, t, -1.25 + .75 * k, 5.6, 2.4, bras_=k, bouche=.8)
    if k > .7:
        for i in range(4): feu(img, 430 + i * 110 + 20 * S(t * 9 + i), 1180 - 30 * (i % 3), .8, t + i, 20 + i)
    return secoue(img, t, 12 + 16 * vite(u, .4, .7))
def v_brule939(t, e, u):          # la bête en feu hurle
    img = chauffe(assombrir(mur2d(t), .35), .8); meute(img, 540 + 24 * S(t * 33), 2300, 1900, jaw=.95, tete=2 * S(t * 9))
    r = np.random.default_rng(12)
    for i in range(18):
        x = r.uniform(120, 960); y = r.uniform(1500, 2100) if i % 3 else r.uniform(900, 1100); feu(img, x + 20 * S(t * 11 + i), y - 60 * vite(u, 0, 1), r.uniform(.8, 1.7) * (.5 + .5 * E(u)), t + i * .3, 40 + i)
    return secoue(img, t, 24)
def v_fuient(t, e, u):            # les deux autres reculent dans le noir
    k = E(u); c = cam3d(t, 3.0, .2, .8, lampe=.9)
    img = chauffe(F.vue(c, t, [(s939(t, 12, .3), -.7 - .3 * k, 6.5 + 8.0 * k, H939), (s939(t + .4, 12, .3), .8 + .3 * k, 7.0 + 9.0 * k, H939)]), .55 * (1 - .5 * k))
    lueur(img, 1100, 1300, 700, (255, 130, 30), .4); return secoue(img, t, 6)
def v_sauve(t, e, u):             # tu souffles : tes mains retombent, le couloir est vide
    c = cam3d(t, 3.0 + .3 * u, .2, .4, lampe=1.0, tangage=-.1 * u); img = chauffe(F.vue(c, t), .5); chaud()
    for s in (-1, 1): bras(img, (540 + s * 260, 1350 + 700 * E(u) + 14 * S(t * 7)), (540 + s * 560, 2500), 170)
    return img
def v_tourne(t, e, u):            # l'homme en feu se tourne vers toi
    k = vite(u, 0, .6); c = cam3d(t, 2.0, .15, 1.0, lampe=.8)
    img = chauffe(F.vue(c, t), .7); vue457(img, c, t, 0, 6.6 - 1.0 * k, 2.2, visage=vite(u, .25, .55), bouche=.2)
    return secoue(img, t, 6)
def v_rapetisse(t, e, u):         # il devient petit
    k = E(u); c = cam3d(t, 2.0, .1, .7, lampe=.8, tangage=-.24 * k)
    img = chauffe(F.vue(c, t), .7 - .4 * k); vue457(img, c, t, 0, 4.8, 2.0 - 1.15 * k, bouche=.1)
    return img
def v_montre(t, e, u):            # il tend la main vers ta veste
    k = E(u); c = cam3d(t, 2.0, .15, 1.4, lampe=.8, tangage=-.14)
    img = chauffe(F.vue(c, t), .7); vue457(img, c, t, 0, 4.4 - 2.0 * k, 1.5, bras_=.4 + .6 * vite(u, 0, .5), bouche=.5)
    return secoue(img, t, 6 + 8 * u)
def v_veste(t, e, u):             # tu baisses les yeux : ta veste fume
    img = assombrir(mur2d(t), .5); ims, d, Pt = calque(0, 700, W, H + 100, 1.0, MANCHE)
    d.polygon([Pt(130, 2000), Pt(210, 1000), Pt(430, 780), Pt(540, 1050), Pt(650, 780), Pt(870, 1000), Pt(950, 2000)], fill=MANCHE)
    d.line([Pt(540, 1050), Pt(540, 1990)], fill=(20, 24, 30), width=14)
    for y in (1200, 1400, 1600): d.ellipse([*Pt(566, y), *Pt(606, y + 40)], fill=(150, 150, 156))
    relief(img, ims, 0, 700, 900, 1.0)
    for i in range(3): feu(img, 300 + i * 80 + 10 * S(t * 7 + i), 1540 - 30 * (i % 2), .35 + .55 * E(u), t + i, 60 + i)
    d = ImageDraw.Draw(img)
    for k in range(6):
        a = (t * .5 + k / 6) % 1; q = 24 + 70 * a; g = int(120 * (1 - a)) + 40; x = 330 + 60 * S(k * 2 + t); y = 1420 - 520 * a
        d.arc([x - q, y - q, x + q, y + q], 180, 350, fill=(g, g, g), width=10)
    chaud(); bras(img, (840 - 240 * vite(u, .3, .8), 1700 - 240 * vite(u, .3, .8)), (1200, 2450), 170); return secoue(img, t, 6)
def v_optA(t, e, u):              # A : tu prends l'extincteur
    img = chauffe(assombrir(mur2d(t), .3), .6); brule(img, 540, 1650, 800 - 380 * vite(u, .25, .9), bouche=.9, bras_=.3, t=t)
    d = ImageDraw.Draw(img)
    for i in range(90):
        a = (t * 2.4 + i * .061) % 1
        if a < vite(u, .1, .35) * 1.2:
            x = 800 - 330 * a + 120 * a * math.sin(i * 7.1); y = 1500 - 500 * a + 110 * a * math.cos(i * 3.7); q = 8 + 46 * a
            d.ellipse([x - q, y - q, x + q, y + q], fill=(int(236 - 40 * a), int(240 - 36 * a), int(244 - 30 * a)))
    d.rounded_rectangle([760, 1550, 990, 2000], 90, fill=(186, 30, 26), outline=(40, 8, 8), width=10); d.rectangle([840, 1500, 900, 1560], fill=(40, 40, 44))
    d.line([(870, 1510), (790, 1480)], fill=(30, 30, 34), width=40)
    chaud(); bras(img, (960, 1720), (1200, 2450), 170, .5); return secoue(img, t, 8)
def v_optB(t, e, u):              # B : tu lui tends tes papiers
    img = chauffe(assombrir(mur2d(t), .3), .6); brule(img, 540, 1500, 700 + 420 * vite(u, .35, .9), bouche=.6, bras_=.9, t=t)
    y = 1650 - 260 * vite(u, 0, .5); d = ImageDraw.Draw(img)
    d.polygon([(330, y - 150), (720, y - 190), (760, y + 170), (370, y + 210)], fill=(236, 228, 204), outline=(60, 40, 20))
    for i in range(6): d.line([(390 + i * 4, y - 100 + i * 46), (690 + i * 4, y - 130 + i * 46)], fill=(110, 90, 70), width=10)
    chaud(); bras(img, (370, y + 200), (-100, 2450), 160, .5); bras(img, (740, y + 190), (1180, 2450), 160, .5); return secoue(img, t, 6)
def v_decompte(t, e, u):          # il approche, tes yeux se ferment
    c = cam3d(t, 2.0, .2, 1.2, lampe=.8); img = chauffe(F.vue(c, t), .7); vue457(img, c, t, 0, 5.4 - 3.0 * u, 1.9, bras_=u, bouche=.4 + .4 * u)
    return paupiere(coeur(img, t, 1 + 2 * u), .08 + .28 * u + .1 * max(0, S(t * 5)))
def v_fin_vitre(t, e, u):         # le four vide, la vitre cassée
    img = chaudiere(t, vide=True, casse=1); lueur(img, 540, 1250, 300, (255, 120, 30), .3 * max(0, S(t * 5))); return cam(img, t, 1.05 + .15 * u, (540, 1000), shake=3)
def v_fin_noir(t, e, u):          # le noir, puis son visage
    k = u > .5; img = Image.new("RGB", (W, H), (3, 2, 2))
    brule(img, 540, 2500 if k else 1500, 1900 if k else 500, bouche=.9 if k else .2, bras_=.6 if k else 0, t=t)
    return secoue(rouge(img, .5 * k), t, 34 * max(0, 1 - abs(u - .56) / .1) + 3)


def base(i, e, u, t):
    if i == 100:
        img = assombrir(flou("couloir", 9), .3); froid(1.4, (.5, -.8)); meute(img, 540, 2000 + 40 * u, 1750 + 90 * u, jaw=.3 + .55 * vite(u, .3, .6), tete=t * 3); motes(img, t, (0, 0, W, H), (220, 214, 190), 90); return img
    img = chauffe(assombrir(flou("couloir", 9), .45), .7); brule(img, 540, 2460 + 40 * u, 1850 + 90 * u, bouche=.3 + .4 * vite(u, .3, .6), t=t); return img

SHOTS = {
 0: [(0, v_neon), (.55, v_courant)],
 1: [(0, v_craque), (.6, v_boite)],
 2: [(0, v_appel), (.55, v_tete)],
 3: [(0, v_maman), (.55, v_bouche_ombre)],
 4: [(0, v_avance_voix), (.55, v_pas)],
 5: [(0, v_tel), (.55, v_tel_zoom)],
 6: [(0, v_tel_baisse), (.55, v_qui)],
 7: [(0, v_eclaire), (.6, v_gueule)],
 8: [(0, v_dossier), (.55, v_voix_meute)],
 9: [(0, v_aveugle), (.55, v_oreille)],
 10: [(0, v_souffle), (.55, v_face)],
 11: [(0, v_doigts), (.6, v_cri)],
 12: [(0, v_bondit), (.45, v_course), (.75, v_derriere)],
 13: [(0, v_porte), (.5, v_deux)],
 14: [(0, v_lueur), (.55, v_four)],
 15: [(0, v_yeux_flamme), (.55, v_fiche457)],
 16: [(0, v_meute_saute), (.5, v_coup_vitre)],
 17: [(0, v_papier), (.5, v_geant)],
 18: [(0, v_attrape), (.55, v_brule939)],
 19: [(0, v_fuient), (.6, v_sauve)],
 20: [(0, v_tourne), (.55, v_rapetisse)],
 21: [(0, v_montre), (.55, v_veste)],
 22: [(0, v_optA), (.27, v_optB), (.50, v_decompte)],
 23: [(0, v_fin_vitre), (.5, v_fin_noir)],
}
PLAN_CHOIX = 22
CHOIX_ANIME = True
PARLANTS = ()
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")]}
ICONES = {"A": (22, .2), "B": (22, .42)}
