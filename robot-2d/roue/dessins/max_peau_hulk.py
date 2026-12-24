# « Et si tu te réveillais dans la peau de… » nº 2 : HULK. 3D + 2D, 100 % première personne. Reprend le démembrement validé de SCP-096.
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import max2d as _M
# les gardes SCP deviennent des soldats (kaki, badge ARMÉE) : on redessine la tenue sans toucher à max2d.py
for _n in ("habit", "body2", "perso"):
    _s = inspect.getsource(getattr(_M, _n))
    for _a, _b in (('"SCP"', '"ARMÉE"'), ("h * .036", "h * .026"), ("(52, 62, 72)", "(88, 94, 60)"), ("(30, 36, 42)", "(74, 80, 50)"), ("(88, 102, 110)", "(128, 134, 92)"), ("(52, 60, 66)", "(98, 102, 66)"), ("(44, 50, 62)", "(92, 96, 64)"), ("(46, 54, 60)", "(86, 96, 56)"), ("(30, 36, 41)", "(58, 66, 38)"), ("(104, 118, 124)", "(140, 150, 100)")): _s = _s.replace(_a, _b)
    exec(_s, _M.__dict__)
import max_peau_scp096 as P
from max_peau_scp096 import *
import numpy as np

VERT, PEAU = (92, 172, 62), (236, 190, 156)
COUCHANT = (246, 168, 112)
TETE = 1.25                                            # hauteur de tes yeux (le sol est à -1.6 : tu fais 3 m)


# ================= décor : une rue au coucher du soleil =================
def _rue():
    s = importlib.util.spec_from_file_location("fps3d_rue", os.path.join(os.path.dirname(ICI), "fps3d.py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m
    exec(compile(open(s.origin, encoding="utf-8").read().replace("np.abs(px) < .6", "np.abs(px) < 0").replace("/ 15.0", "/ 48.0"), s.origin, "exec"), m.__dict__)
    m.LARG, m.PLAF, m.PPM = 7.0, 10.9, 64; r = np.random.default_rng(12)
    c = Cv(1024, 800)
    for i, (x0, x1, k) in enumerate(((0, 330, (176, 104, 78)), (330, 690, (196, 176, 146)), (690, 1024, (120, 128, 146)))):
        c.r((x0, 0, x1, 800), k); c.r((x0, 0, x1, 26), shade_of(k, .4)); c.r((x1 - 8, 0, x1, 800), shade_of(k, .5))
        for y in range(60, 560, 125):
            for x in range(x0 + 34, x1 - 70, 98): c.r((x - 7, y - 7, x + 61, y + 87), light_of(k, .35)); c.r((x, y, x + 54, y + 80), (255, 214, 130) if r.random() < .35 else (52, 66, 92)); c.r((x + 25, y, x + 29, y + 80), shade_of(k, .5)); c.r((x - 10, y + 84, x + 64, y + 94), shade_of(k, .3))
        e = ((190, 50, 44), (44, 110, 120), (210, 150, 40))[i]; c.r((x0 + 14, 575, x1 - 20, 625), e); c.r((x0 + 26, 630, x1 - 32, 780), (40, 50, 64)); c.r((x0 + 34, 638, x0 + 150, 772), (255, 206, 130)); c.r((x1 - 130, 638, x1 - 44, 800), shade_of(k, .6)); c.d.text((x0 + x1, 1200), ("PIZZA", "CAFÉ", "JOUETS")[i], font=police(72), fill=(255, 246, 226), anchor="mm")
    c.noise(5, 7); m._TX["mur"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (88, 88, 96)); c.r((0, 0, 110, 1024), (168, 160, 150)); c.r((786, 0, 1024, 1024), (168, 160, 150)); c.r((104, 0, 114, 1024), (214, 206, 190)); c.r((782, 0, 792, 1024), (214, 206, 190))
    for y in range(0, 1024, 256): c.r((436, y, 460, y + 140), (246, 226, 150))
    for y in range(0, 1024, 64): c.l([(0, y), (104, y)], 3, (134, 128, 120)); c.l([(792, y), (900, y)], 3, (134, 128, 120))
    for _ in range(26):
        x, y = r.uniform(130, 760), r.uniform(0, 1000); L = [(x, y)]; [L.append((L[-1][0] + r.uniform(-34, 34), L[-1][1] + r.uniform(8, 40))) for _ in range(4)]; c.l(L, 3, (58, 58, 66))
    c.noise(6, 8); m._TX["sol"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (150, 132, 170))
    for _ in range(46): x, y, q = r.uniform(0, 1024), r.uniform(0, 1024), r.uniform(50, 150); c.e((x - q, y - q * .5, x + q, y + q * .5), (255, 188, 150, 90))
    m._TX["plaf"] = np.asarray(c.out().filter(ImageFilter.GaussianBlur(14)))
    c = Cv(870, 800); c.grad((0, 0, 870, 800), (232, 140, 120), (255, 214, 140)); c.e((330, 330, 540, 540), (255, 244, 206))
    for i in range(14): x, h = i * 64, r.uniform(180, 520); c.r((x, 800 - h, x + 58, 800), jit((150, 96, 106), r, 14))
    m._TX["fond"] = np.asarray(c.out()); m._TX["bruit"] = P._bruit(); m.BROUILLARD = np.array(COUCHANT, np.float32); m._lampes = lambda z, t: np.ones_like(np.asarray(z), np.float32) * .92; return m
def rue(c, t, sp=(), **o):
    if "rue" not in P._M: P._M["rue"] = _rue()
    c.lampe = 0.0; c.fond = 62; return P._M["rue"].vue(c, t, sp, **o)
def oeil(**k): k.setdefault("y", TETE); return Cam(**k)


# ================= tes mains : énormes, vertes, musclées =================
def _peau(img, ims, x0=-300, y0=-200, col=VERT):
    vert = cl((col[1] - col[0]) / 80)
    if vert > .05: ims = horreur(ims, 23, .35 * vert, .34 * vert)
    lumiere(d=(-.4, -.8), rim=(255, 226, 170), sh=(18, 40, 26) if col[1] > col[0] else (90, 40, 40), ks=.72, kr=.5, cast=.42, co=(16, 22)); relief(img, ims, x0, y0, 900, 1.0)
def _bras(d, c, w, gros, col, e0=1.7, e1=.86):
    """avant-bras de la prise c (coude) au poignet w : gros muscle, sillons, veines (coordonnées du calque)"""
    dk, md, lt = shade_of(col, .5), shade_of(col, .26), light_of(col, .28); L = math.hypot(w[0] - c[0], w[1] - c[1]) + 1; nx, ny = -(w[1] - c[1]) / L, (w[0] - c[0]) / L; ep = lambda v: gros * (e0 + (e1 - e0) * v ** .8 + .20 * S(min(1, v * 1.5) * math.pi)) * .5; pt = lambda v, k: (lerp(c, w, v)[0] + nx * ep(v) * k, lerp(c, w, v)[1] + ny * ep(v) * k)
    for v in np.linspace(0, 1, 46): x, y = lerp(c, w, v); r = ep(v); d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    for k0, k1, a, b, cc, e in ((-.55, -.30, .10, .80, md, .06), (.10, .02, .02, .72, md, .07), (.58, .36, .16, .86, dk, .05), (-.24, -.12, .30, .90, lt, .05)): d.line([pt(v, k0 + (k1 - k0) * (v - a) / (b - a) + .10 * S(v * 7)) for v in np.linspace(a, b, 12)], fill=cc, width=max(3, int(gros * e)), joint="curve")
    d.line([pt(v, .30 + .16 * S(v * 13)) for v in np.linspace(.3, .97, 16)], fill=mixc(col, (40, 96, 60), .5), width=max(3, int(gros * .035)), joint="curve")
def griffe_h(img, main, coude, gros=140, doigts=2.2, rouges=0.0, ferme=1.0, col=None, force=1.45):
    """ta main vue du dos. ferme 1 = poing serré, 0 = doigts ouverts"""
    col = col or VERT; gros *= force; ims, d, Q = calque(-300, -200, W + 300, H + 500, 1.0, col); c, w = Q(*coude), Q(*main); dk, md, lt = shade_of(col, .52), shade_of(col, .26), light_of(col, .3); a0 = math.atan2(w[1] - c[1], w[0] - c[0]); cote = 1 if main[0] > 540 else -1
    at = lambda u, v: (w[0] + math.cos(a0) * u * gros - S(a0) * v * gros, w[1] + S(a0) * u * gros + math.cos(a0) * v * gros); _bras(d, c, w, gros, col)
    pouce = [at(.05, -cote * .42), at(.42, -cote * (.72 + .12 * (1 - ferme))), at(.80 + .15 * (1 - ferme), -cote * (.50 + .42 * (1 - ferme)))]; limb(d, pouce, gros * .40, dk); limb(d, pouce, gros * .35, col)
    d.polygon([at(-.10, -.42), at(.30, -.56), at(.72, -.54), at(.80, 0), at(.72, .54), at(.30, .56), at(-.10, .42)], fill=col)
    for i in range(4):
        k = (i - 1.5) / 1.5; l = (1.0, 1.14, 1.10, .92)[i if cote > 0 else 3 - i]; tr = .03 * S(_M.NOW * 9 + i); p0 = at(.72, k * .41); p1 = at(.72 + .44 * l * (1 - .72 * ferme) + tr, k * (.43 + .10 * (1 - ferme))); p2 = at(.72 + .86 * l * (1 - .84 * ferme) + tr, k * (.42 + .20 * (1 - ferme))); g = gros * .29
        for x, y, e in ((p0, p1, 1.0), (p1, p2, .88)): limb(d, [x, y], g * e * 1.16, dk); limb(d, [x, y], g * e, col)
        for q, e in ((p0, 1.12), (p1, .98)): z = g * e * .5; d.ellipse([q[0] - z, q[1] - z, q[0] + z, q[1] + z], fill=mixc(col, lt, .55)); d.arc([q[0] - z, q[1] - z, q[0] + z, q[1] + z], 25, 195, fill=dk, width=max(3, int(gros * .022)))
        if ferme < .6: z = g * .26; d.ellipse([p2[0] - z, p2[1] - z, p2[0] + z, p2[1] + z], fill=light_of(col, .55))
        d.line([at(.16, k * .22), at(.60, k * .38)], fill=md, width=max(3, int(gros * .035)))
    _peau(img, ims, col=col)
def poing_h(img, c, axe, ep, coude, gros, ferme, partie, col=None, force=1.34):
    """ta main qui se referme sur un membre (même logique que poing) : 4 gros doigts par-dessus"""
    col = col or VERT; gros *= force; ux, uy = math.cos(axe), S(axe); vx, vy = -uy, ux
    if (coude[0] - c[0]) * vx + (coude[1] - c[1]) * vy < 0: vx, vy = -vx, -vy
    at = lambda i, v: (c[0] + ux * i + vx * v, c[1] + uy * i + vy * v); ims, d, Q = calque(-300, -200, W + 300, H + 500, 1.0, col); dk, md, lt = shade_of(col, .52), shade_of(col, .26), light_of(col, .3); g = gros * .25
    if partie == "fond":
        w = at(0, ep * .5 + gros * .74); _bras(d, Q(*coude), Q(*w), gros, col, 1.6, .84)
        d.polygon([Q(*q) for q in (at(-gros * .40, ep * .5 + gros * .80), at(-gros * .56, ep * .5 + gros * .2), at(-gros * .44, ep * .1), at(gros * .44, ep * .1), at(gros * .56, ep * .5 + gros * .2), at(gros * .40, ep * .5 + gros * .80))], fill=col)
        p0, p1, p2 = at(-gros * .44, ep * .5 + gros * .45), at(-gros * .82, ep * .1), at(-gros * (.70 - .2 * ferme), -ep * .5 - gros * .12); [limb(d, [Q(*x), Q(*y)], g * z, col) for x, y, z in ((p0, p1, 1.35), (p1, p2, 1.15))]
    else:
        o = Image.new("L", (W // 4, H // 4), 0); od = ImageDraw.Draw(o)
        for i in range(4):
            k = (i - 1.5) / 1.5; f = cl(ferme * 1.35 - i * .10); base = at(k * gros * .43, ep * .5 + gros * .14); j1 = at(k * gros * (.62 - .18 * f), ep * (.5 - .55 * f) - gros * .34 * (1 - f)); j2 = at(k * gros * (.80 - .37 * f), -ep * (.5 + .02 * f) - gros * (.80 * (1 - f) - .02)); j3 = at(k * gros * (.92 - .49 * f), lerp((0, -ep * .5 - gros * 1.15), (0, -ep * .16), f)[1])
            od.line([(q[0] / 4 + 5, q[1] / 4 + 7) for q in (base, j1, j2, j3)], fill=190, width=max(2, int(g * 1.4 / 4)))
            for x, y, z in ((base, j1, 1.10), (j1, j2, 1.0), (j2, j3, .90)): limb(d, [Q(*x), Q(*y)], g * z * 1.16, dk); limb(d, [Q(*x), Q(*y)], g * z, col)
            for q, z in ((base, 1.12), (j1, 1.06)): X, Y = Q(*q); r = g * z * .5; d.ellipse([X - r, Y - r, X + r, Y + r], fill=mixc(col, lt, .55)); d.arc([X - r, Y - r, X + r, Y + r], 20, 200, fill=dk, width=max(3, int(g * .10)))
            X, Y = Q(*j3); r = g * .24; d.ellipse([X - r, Y - r, X + r, Y + r], fill=light_of(col, .5))
        img.paste((8, 14, 10), (0, 0), o.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC).point(lambda v: int(v * .7)))
    _peau(img, ims, col=col)
def course_h(img, t, f=11.0, haut=1300):
    for s in (-1, 1): a = S(t * f) * s; griffe_h(img, (540 + s * (350 - 60 * a), haut + 130 - 330 * a), (540 + s * 700, 2350), 165)
    return img


# ================= soldats, tank, hélicoptère =================
def soldat(t, mode="tire"): return garde(t, mode)
def _detoure(cle, w, h, dessin):
    def f():
        L = []
        for bg in ((0, 0, 0), (255, 255, 255)): im = Image.new("RGB", (w, h), bg); dessin(im); L.append(np.asarray(im, np.float32))
        al = np.clip(1 - (L[1] - L[0]).mean(2) / 255, 0, 1); return Image.fromarray(np.dstack([np.clip(L[0] / np.maximum(al, .02)[..., None], 0, 255), al * 255]).astype(np.uint8), "RGBA")
    return une_fois(cle, f)
KAKI = (104, 112, 66)
def tank():                                             # vu de face, 1200 x 1000, axe au milieu, sol en bas
    def dessin(im):
        lumiere(d=(-.5, -.8), rim=(255, 220, 160), sh=(24, 26, 20), ks=.6, kr=.5, cast=0); ims, d, _ = calque(0, 0, 1200, 1000, 1.0, KAKI); dk, lt = shade_of(KAKI, .5), light_of(KAKI, .3)
        for x in (60, 900):
            d.rounded_rectangle([x, 470, x + 240, 985], 50, fill=(44, 44, 42))
            for y in range(490, 970, 56): d.rounded_rectangle([x + 14, y, x + 226, y + 38], 10, fill=(78, 78, 72)); d.line([(x + 24, y + 8), (x + 216, y + 8)], fill=(130, 128, 116), width=5)
        d.polygon([(200, 860), (270, 480), (930, 480), (1000, 860), (900, 930), (300, 930)], fill=KAKI); d.polygon([(270, 480), (930, 480), (970, 690), (230, 690)], fill=lt); d.line([(230, 690), (970, 690)], fill=dk, width=10)
        d.polygon([(330, 480), (390, 230), (810, 230), (870, 480)], fill=KAKI); d.polygon([(390, 230), (810, 230), (824, 290), (376, 290)], fill=lt); d.rounded_rectangle([620, 170, 760, 236], 16, fill=dk); d.line([(740, 170), (770, 20)], fill=(30, 30, 30), width=8)
        d.ellipse([480, 270, 720, 490], fill=dk); d.ellipse([515, 300, 685, 460], fill=(72, 78, 48)); d.ellipse([548, 330, 652, 430], fill=(12, 12, 14))
        for x in (350, 790): d.ellipse([x - 40, 730, x + 40, 810], fill=(255, 238, 170)); d.ellipse([x - 40, 730, x + 40, 810], outline=dk, width=9)
        d.polygon([(600 + (62 if i % 2 == 0 else 25) * S(i * math.pi / 5), 790 - (62 if i % 2 == 0 else 25) * math.cos(i * math.pi / 5)) for i in range(10)], fill=(240, 236, 220))
        for x in (300, 460, 740, 900): d.ellipse([x - 9, 895, x + 9, 913], fill=dk)
        relief(im, ims, 0, 0, 1000, 1.0)
    return _detoure("tank", 1200, 1000, dessin)
def _dechirure(): r = np.random.default_rng(9); return [(600 + (-1) ** i * r.uniform(20, 74), y) for i, y in enumerate(np.linspace(0, 1000, 15))]
def moitie(s):
    def f():
        a = tank(); m = Image.new("L", a.size, 0); L = _dechirure(); ImageDraw.Draw(m).polygon(L + [(600 + s * 900, 1000), (600 + s * 900, 0)], fill=255); a.putalpha(ImageChops.multiply(a.getchannel("A"), m)); d = ImageDraw.Draw(a); B = L[3:-1]
        d.line(B, fill=(26, 24, 26, 255), width=34, joint="curve"); d.line([(x + s * 12, y) for x, y in B], fill=(196, 200, 206, 255), width=9, joint="curve"); r = np.random.default_rng(5 + s)
        for x, y in B[1:-1]: d.line([(x, y), (x - s * r.uniform(30, 90), y + r.uniform(-20, 50))], fill=((220, 70, 40), (240, 190, 60), (60, 60, 70))[int(r.integers(0, 3))] + (255,), width=9)
        return a
    return une_fois(("moitie", s), f)
def helico():                                           # vu de face, 1200 x 900 ; mât de l'hélice en (600, 190)
    def dessin(im):
        lumiere(d=(-.5, -.8), rim=(255, 224, 170), sh=(20, 22, 26), ks=.6, kr=.5, cast=0); ims, d, _ = calque(0, 0, 1200, 900, 1.0, KAKI); dk, lt = shade_of(KAKI, .5), light_of(KAKI, .3)
        for s in (-1, 1): d.line([(600 + s * 150, 640), (600 + s * 250, 820)], fill=(40, 42, 40), width=20); d.rounded_rectangle([600 + s * 250 - 34, 806, 600 + s * 250 + 34, 836], 14, fill=(40, 42, 40)); d.polygon([(600 + s * 200, 460), (600 + s * 520, 500), (600 + s * 520, 540), (600 + s * 200, 560)], fill=dk); [d.ellipse([600 + s * x - 44, 520, 600 + s * x + 44, 608], fill=(50, 54, 40), outline=(20, 20, 20), width=6) for x in (370, 480)]
        d.rounded_rectangle([560, 190, 640, 320], 16, fill=(50, 52, 50)); d.ellipse([340, 250, 860, 760], fill=KAKI); d.ellipse([390, 300, 810, 640], fill=(24, 40, 52)); z = Image.new("RGBA", ims.size, (0, 0, 0, 0)); relief(im, ims, 0, 0, 900, 1.0); g = Image.new("RGB", im.size, (40, 74, 92)); dd = ImageDraw.Draw(g)
        for x, e in ((505, -.1), (695, .1)): perso(g, x, 1010, 640, 'garde', expr='peur', eyek=1.4, aL=(70, 150), aR=(70, 150))
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse([400, 310, 800, 630], fill=255); im.paste(g, (0, 0), m); d = ImageDraw.Draw(im); d.line([(600, 308), (600, 632)], fill=dk, width=16); d.arc([390, 300, 810, 640], 0, 360, fill=dk, width=14); d.line([(440, 540), (560, 350)], fill=(190, 220, 230), width=10); d.ellipse([570, 680, 630, 740], fill=(255, 240, 180))
    return _detoure("helico", 1200, 900, dessin)
def coller(img, sp, x, y, k=1.0, a=0.0, ax=.5, ay=.5):
    """colle un sprite, point (ax, ay) du sprite en (x, y)"""
    q = sp.resize((max(2, int(sp.width * k)), max(2, int(sp.height * k))), Image.BILINEAR); ox, oy = (ax - .5) * q.width, (ay - .5) * q.height
    if a: q = q.rotate(a, Image.BICUBIC, expand=True); r = math.radians(-a); ox, oy = ox * math.cos(r) - oy * S(r), ox * S(r) + oy * math.cos(r)
    img.paste(q.convert("RGB"), (int(x - ox - q.width / 2), int(y - oy - q.height / 2)), q.getchannel("A")); return img
def pales(img, x, y, l, t, tourne_=True, a=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    if tourne_:
        for i in range(5): q = l * abs(math.cos(t * 43 + i * .5)); d.ellipse([x - q, y - 13, x + q, y + 13], fill=(40, 40, 44, 62))
        d.ellipse([x - l, y - 26, x + l, y + 26], outline=(255, 240, 214, 90), width=5)
    else:
        c, s = math.cos(a), S(a)
        for k in (-1, 1): d.polygon([(x + k * c * u - s * v, y + k * s * u + c * v) for u, v in ((30, -16), (l, -30), (l, 26), (30, 16))], fill=(56, 58, 62, 255)); d.polygon([(x + k * c * u - s * v, y + k * s * u + c * v) for u, v in ((l * .86, -28), (l, -30), (l, 26), (l * .86, 24))], fill=(226, 60, 44, 255))
        d.ellipse([x - 44, y - 44, x + 44, y + 44], fill=(90, 92, 96, 255))
def etincelles(img, x, y, t, n=16, r0=60, r1=300, seed=0):
    d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30) * 7 + seed)
    for a, q in zip(r.uniform(0, 6.28, n), r.uniform(r0, r1, n)): d.line([(x + math.cos(a) * q * .4, y + S(a) * q * .4), (x + math.cos(a) * q, y + S(a) * q)], fill=(255, 236, 160), width=int(r.uniform(4, 10)))
    lueur(img, x, y, r1 * 1.1, (255, 190, 90), .8)
def feu(img, x, y, e, k=1.0):                            # boule de feu dessinée
    if e <= 0 or e > .9: return
    d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(3); q = 1 - math.exp(-7 * e); o = int(255 * cl(1.5 - e * 1.9))
    for c, z in (((70, 56, 56), 1.25), ((226, 84, 30), 1.0), ((255, 170, 50), .74), ((255, 240, 180), .42)):
        for a, u in zip(r.uniform(0, 6.28, 15), r.uniform(.2, 1, 15)): R = 150 * k * z * q * r.uniform(.7, 1.3); X, Y = x + math.cos(a) * 280 * k * q * u * z, y + S(a) * 250 * k * q * u * z - 120 * e; d.ellipse([X - R, Y - R, X + R, Y + R], fill=c + (o,))
    lueur(img, x, y, 760 * k, (255, 150, 60), .8 * cl(1 - e))


# ================= plans =================
def fond_rue(t): return rue(marche(oeil(z=2.0, y=.15, champ=80), t, .25, 1.2), t, [(soldat(t + .1 * i, "peur"), x, z, 1.8) for i, (x, z) in enumerate(((-2.2, 6.6), (2.2, 6.9), (-3.4, 8.2), (3.5, 8.4), (-1.4, 9.4), (1.5, 9.6), (-2.7, 10.8), (2.8, 11.0), (0, 11.6)))])
P.poing, P.tir_fond = (lambda *a: poing_h(*a, force=1.08)), fond_rue; P._MX.clear()
def tete_hulk(img, x, y, k, gueule=1.0, t=0.0):          # ton reflet : le visage de Hulk qui rugit
    ims, d, Q = calque(0, 0, W, H, 1.0, VERT); dk, md, lt = shade_of(VERT, .55), shade_of(VERT, .28), light_of(VERT, .28); p = lambda u, v: (x + u * k, y + v * k); pol = lambda L, c: d.polygon([p(*q) for q in L], fill=c)
    pol([(-620, 900), (-560, 420), (-330, 250), (330, 250), (560, 420), (620, 900)], VERT); [pol([(s * 90, 260), (s * 330, 200), (s * 470, 400), (s * 120, 420)], md) for s in (-1, 1)]; pol([(-210, 100), (210, 100), (250, 360), (-250, 360)], md); [d.line([p(s * 120, 150), p(s * 60, 370)], fill=dk, width=int(14 * k)) for s in (-1, 1)]
    j = 90 * gueule; pol([(-230, -260), (-120, -350), (120, -350), (230, -260), (262, -60), (250, 90), (190, 190 + j), (90, 250 + j), (-90, 250 + j), (-190, 190 + j), (-250, 90), (-262, -60)], VERT)
    [d.ellipse([*p(s * 262 - 34, -80), *p(s * 262 + 34, 40)], fill=md) for s in (-1, 1)]
    pol([(-250, -120), (-262, -300), (-190, -420), (-60, -400), (20, -450), (130, -410), (230, -360), (262, -130), (222, -240), (170, -200), (120, -262), (60, -206), (0, -262), (-60, -200), (-130, -260), (-180, -196), (-220, -246)], (26, 24, 26))
    pol([(-215, -130), (-30, -52), (30, -52), (215, -130), (222, -84), (40, 6), (-40, 6), (-222, -84)], dk); [d.line([p(s * 26, -170), p(s * 34, -76)], fill=dk, width=int(12 * k)) for s in (-1, 1)]
    for s in (-1, 1): pol([(s * 46, -14), (s * 190, -66), (s * 176, 0), (s * 70, 14)], (250, 252, 236)); d.ellipse([*p(s * 118 - 20, -44), *p(s * 118 + 20, -4)], fill=(110, 220, 60)); d.ellipse([*p(s * 118 - 8, -32), *p(s * 118 + 8, -16)], fill=(8, 12, 8)); d.line([p(s * 120, 60), p(s * 196, 130 + j * .5)], fill=md, width=int(16 * k)); d.line([p(s * 60, 40), p(s * 130, 100)], fill=dk, width=int(12 * k))
    pol([(-46, 40), (0, -10), (46, 40), (30, 66), (-30, 66)], md); [d.ellipse([*p(s * 20 - 10, 46), *p(s * 20 + 10, 62)], fill=(20, 40, 20)) for s in (-1, 1)]
    pol([(-140, 96), (140, 96), (152, 130 + j * .6), (104, 196 + j), (-104, 196 + j), (-152, 130 + j * .6)], (56, 12, 18)); pol([(-90, 180 + j), (0, 130 + j * .8), (90, 180 + j), (70, 196 + j), (-70, 196 + j)], (170, 62, 70))
    for i in range(7): u = -126 + i * 36; pol([(u, 96), (u + 34, 96), (u + 31, 132), (u + 3, 132)], (246, 242, 222))
    for i in range(6): u = -92 + i * 31; pol([(u, 196 + j), (u + 29, 196 + j), (u + 26, 168 + j), (u + 3, 168 + j)], (240, 236, 214))
    _peau(img, ims, 0, 0)
def v_visage(t, e, u):                   # sur « HULK » : ton visage hurle dans la vitrine
    fo = une_fois("vis", lambda: Image.blend(flou(rue(oeil(z=4, y=.6, lacet=.5), 1.0), 9), Image.new("RGB", (W, H), (120, 200, 90)), .22)); tete_hulk(fo, 540, 900 - 30 * u, 1.35 + .75 * vite(u, 0, .4) + .03 * S(t * 40), .4 + .6 * vite(u, 0, .3), t); d = ImageDraw.Draw(fo, "RGBA"); r = np.random.default_rng(4)
    for a in r.uniform(0, 6.28, 13): L = [(560, 900)]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.3, .3)) * 200, L[-1][1] + S(a + r.uniform(-.3, .3)) * 240)) for _ in range(5)]; d.line(L[1:], fill=(250, 252, 240, 170), width=5)
    return secoue(traits(fo, t, .6), t, 32 - 12 * u)
def v_mains(t, e, u):                    # tes mains : elles s'ouvrent, puis se serrent
    img = rue(marche(oeil(z=2 + .3 * e, tangage=-.42, champ=80), t, .5, .6), t); f = vite(u, .45, .7)
    for s in (-1, 1): griffe_h(img, (540 + s * (305 + 8 * S(t * 11 + s)), 1130 + 420 * (1 - vite(u, 0, .22)) + 8 * S(t * 9)), (540 + s * 560, 2350), 172, ferme=f)
    return secoue(img, t, 4 + 16 * pic(u, .68, .12))
def v_haut(t, e, u):                     # vu de 3 mètres : un minuscule soldat lève les yeux vers toi
    k = E(u); c = marche(oeil(z=2.2 + 1.2 * k, y=1.6 + .5 * k, tangage=-.62 - .10 * k, champ=66), t, .4, .5); img = rue(c, t, [(soldat(t + .13 * i, "peur"), x, z, 1.25) for i, (x, z) in enumerate(((.1, 5.4), (-1.3, 6.2), (1.4, 6.3), (-.5, 7.3), (.8, 7.5), (-2.1, 7.7), (2.2, 7.8), (0, 8.8), (-1.4, 9.0), (1.5, 9.1), (-2.8, 9.6), (2.9, 9.7)))])
    for s in (-1, 1): griffe_h(img, (540 + s * 400, 1420 + 14 * S(t * 5 + s)), (540 + s * 720, 2350), 200)
    return secoue(img, t, 6 + 22 * pic(u, .05, .1))
GX2 = (-2.7, -.9, .9, 2.7)
RANGS = [((i - 3) * 1.0 + (.5 if j % 2 else 0), 1.7 * j) for j in range(4) for i in range(7)]
def balle(img, x, y, l, a, plate=0.0):                   # une balle en cuivre, pointe vers l'angle a ; plate = écrasée par le choc
    c, n = math.cos(a), S(a); w = l * (.30 + .34 * plate); L = l * (1 - .52 * plate); T = lambda u, v: (x + c * u - n * v, y + n * u + c * v); d = ImageDraw.Draw(img); z = max(3, int(l * .06))
    if plate > .5:                                       # écrasée : une galette de cuivre aux bords déchirés
        g = np.random.default_rng(int(l)); B = [(math.cos(k) * l * .78 * g.uniform(.72, 1.18), S(k) * l * .60 * g.uniform(.72, 1.18)) for k in np.arange(0, 6.28, .48)]; d.polygon([T(u * 1.14, v * 1.16) for u, v in B], fill=(60, 30, 14)); d.polygon([T(*q) for q in B], fill=(214, 128, 48)); d.polygon([T(u * .62, v * .62) for u, v in B], fill=(246, 176, 86)); d.polygon([T(u * .3 - l * .12, v * .3 - l * .10) for u, v in B], fill=(255, 226, 160)); return
    ogive = [(-L, -w), (L * .25, -w), (L * .70, -w * (.62 + .5 * plate)), (L, -w * .9 * plate), (L, w * .9 * plate), (L * .70, w * (.62 + .5 * plate)), (L * .25, w), (-L, w)]
    d.polygon([T(u * 1.10, v * 1.18) for u, v in ogive], fill=(60, 30, 14)); d.polygon([T(*q) for q in ogive], fill=(226, 142, 56)); d.polygon([T(-L, -w), T(L * .3, -w), T(L * .3, -w * .35), T(-L, -w * .35)], fill=(255, 220, 140)); d.line([T(-L * .55, -w), T(-L * .55, w)], fill=(130, 74, 28), width=z)
def pluie(img, c, z0, t, cibles, n=12, f=1.5, k=1.0, seed=0):
    """n balles en boucle : elles partent des soldats, grossissent vers toi, s'écrasent sur une cible, puis ricochent"""
    r = np.random.default_rng(40 + seed); L = []
    for i in range(n):
        x, dz = RANGS[int(r.integers(0, 14))]; X, Y, _ = proj(c, x, F.SOL + 1.05, z0 + dz); g = cibles[i % len(cibles)]; b = (g[0] + r.uniform(-120, 120) * k, g[1] + r.uniform(-250, -40) * k); L.append(((t * f + i / n) % 1, (X, Y), b, r.uniform(-2.7, -.45), r.uniform(-1, 1)))
    for q, a, b, ric, sp in sorted(L, key=lambda v: v[0]):
        if q < .5:
            v = (q / .5) ** 1.7; x, y = lerp(a, b, v); an = math.atan2(b[1] - a[1], b[0] - a[0]); o = lerp(a, b, max(0, v - .20)); d = ImageDraw.Draw(img); d.line([o, (x, y)], fill=(255, 226, 130), width=int(5 + 17 * v)); d.line([lerp(o, (x, y), .5), (x, y)], fill=(255, 252, 226), width=int(3 + 8 * v)); balle(img, x, y, (10 + 58 * v) * k, an)
        else:
            w = (q - .5) * 2
            if w < .24: etincelles(img, *b, t, 13, 50, 250 * k, int(sp * 50) + 60); d = ImageDraw.Draw(img); R = 200 * k * (w / .24) ** .5; d.ellipse([b[0] - R, b[1] - R, b[0] + R, b[1] + R], outline=(255, 250, 214), width=int(16 * (1 - w / .24)) + 2)
            x, y = b[0] + math.cos(ric) * 1150 * w, b[1] + S(ric) * 1000 * w + 620 * w * w; d = ImageDraw.Draw(img); d.line([(x - math.cos(ric) * 150, y - S(ric) * 130), (x, y)], fill=(255, 240, 180), width=8); balle(img, x, y, 62 * k, ric + sp * 16 * w, 1.0)
def feux(img, c, z0, t):
    d = ImageDraw.Draw(img)
    for i, (x, dz) in enumerate(RANGS[:14]):
        if (int(t * 24) + i * 5) % 7 < 3: X, Y, zc = proj(c, x, F.SOL + 1.0, z0 + dz); lueur(img, X, Y, 420 / zc, (255, 214, 120), .9); d.polygon([(X + (210 if j % 2 else 70) / zc * math.cos(j * .628 + i), Y + (210 if j % 2 else 70) / zc * S(j * .628 + i)) for j in range(10)], fill=(255, 246, 206))
def rangs(t, z0, mode="tire", n=28): return [(soldat(t + i * .11, mode), x, z0 + dz, 1.8) for i, (x, dz) in enumerate(RANGS[:n])]
def v_tirs(t, e, u):                     # toute l'armée te barre la route et tire
    c = marche(oeil(z=1.0 + 1.5 * E(u), y=.55, tangage=-.12, champ=78, roulis=2 * S(e * 4)), t, 1.3, .5); z0 = 5.9; img = rue(c, t, rangs(t, z0)); feux(img, c, z0, t); G = [(540 + s * (350 + 14 * S(t * 7 + s)), 1500 + 22 * S(t * 8 + s * 2)) for s in (-1, 1)]
    for s, p in zip((-1, 1), G): griffe_h(img, p, (540 + s * 660, 2450), 165)
    pluie(img, c, z0, t, G, 10, 1.7, .9); return secoue(img, t, 10)
def v_rebond(t, e, u):                   # gros plan : tes deux poings levés, les balles s'écrasent dessus et repartent
    c = marche(oeil(z=2.5 + .9 * u, y=.55, tangage=-.10, champ=74), t, .5, .5); z0 = 5.9; img = rue(c, t, rangs(t, z0)); feux(img, c, z0, t); G = [(540 + s * (345 + 10 * S(t * 6 + s)), 1500 - 110 * vite(u, 0, .2) + 12 * S(t * 31 + s)) for s in (-1, 1)]
    for s, p in zip((-1, 1), G): griffe_h(img, p, (540 + s * 620, 2450), 188)
    pluie(img, c, z0, t, G, 13, 1.25, 1.35, 3); return secoue(img, t, 9)
def v_tank_arrive(t, e, u):              # le tank te fonce dessus et tire
    c = marche(oeil(z=1.5 + 1.5 * u, y=.7, tangage=-.05, champ=80), t, 1.0, .8); img = rue(c, t); z = 17 - 11.2 * u; X, Y, zc = proj(c, 0, F.SOL, z); k = 3.6 * (540 / math.tan(math.radians(40))) / zc / 1080; ombre_sol(img, X, Y, 620 * k, 70 * k, .6); coller(img, tank(), X, Y + 6 * S(t * 40), k, .8 * S(t * 31), .5, .985)
    if .42 < u < .62: lueur(img, X, Y - 620 * k, 900, (255, 200, 110), 1.0)
    return secoue(course_h(img, t, 10, 1430), t, 10 + 34 * pic(u, .48, .12))
def v_tank(t, e, u):                     # tes deux mains l'attrapent… il se déchire en deux
    img = rue(marche(oeil(z=2, y=.5, champ=78), t, .3, 1.0), t); T = .40; pr = vite(u, 0, .12); tire = vite(u, .13, T); D = e / u if u > .02 else 1.6; o = max(0, (u - T) * D); q = 1 - math.exp(-5 * o); trem = (4 + 13 * tire) * (o <= 0); k = .98 + .06 * tire; x0, y0 = 540 + trem * S(t * 47), 1010 + trem * S(t * 39) - 40 * tire; ec = 26 * tire * (o <= 0) + 330 * q; rot = 3 * tire * (o <= 0) + 26 * q
    if o <= 0:
        if tire > .3: lueur(img, x0, y0, 620, (255, 180, 80), tire)
        if tire < .3: coller(img, tank(), x0, y0, k, 1.5 * S(t * 33))
    if o > 0: feu(img, 540, 960, o, 1.5)
    for s in (-1, 1):
        x = x0 + s * ec; y = y0 + 60 * q - 40 * S(min(1, o * 3) * math.pi); c = (x + s * 330 * k * math.cos(math.radians(rot)), y + 40 - 120 * q); c = (min(max(c[0], 60), 1020), c[1] + 420 * (1 - pr)); cd = (540 + s * 760, 2250); ax = 1.57 - s * math.radians(rot) * .6
        poing_h(img, c, ax, 120, cd, 230, pr, "fond")
        if tire >= .3: coller(img, moitie(s), x, y, k, -s * rot)
        poing_h(img, c, ax, 120, cd, 230, pr, "avant")
    if tire > .3 and o < .35: fibres(img, (x0 - ec * .5 - 20, y0 + 40), (x0 + ec * .5 + 20, y0 + 40), .4 * tire + 2.4 * o, 560, t, 13); etincelles(img, x0 + 60 * S(t * 60), y0 + 250 * S(t * 23), t, 14, 40, 330)
    if o > 0: debris(img, o * .8 + .05, 46, 540, 960, (92, 98, 66), 2100, 7, 1700, (14, 74)); img = Image.blend(img, Image.new("RGB", (W, H), (255, 240, 200)), .85 * max(0, 1 - o / .09))
    return secoue(img, t, 5 + 12 * tire * (o <= 0) + 44 * math.exp(-o * 7) * (o > 0))
HX, HY, HZ = .3, 9.2, 13.0                               # place de l'hélico dans le monde, il n'en bouge pas
def helico3d(img, c, t, tir=False):
    X, Y, zc = proj(c, HX, HY, HZ); k = 4.6 * (540 / math.tan(math.radians(c.champ) / 2)) / zc / 1080
    if zc > 1.2 and -900 < Y < H + 900:
        coller(img, helico(), X, Y, k, 2.5 * S(t * 2.6)); pales(img, X, Y - 262 * k, 620 * k, t)
        if tir and int(t * 24) % 2: [lueur(img, X + s * 420 * k, Y + 110 * k, 300 * k, (255, 220, 120), 1.0) for s in (-1, 1)]
    return X, Y, k
def v_repere(t, e, u):                   # l'hélico plane au-dessus de la rue et te mitraille
    c = marche(oeil(z=2, tangage=.30, champ=70), t, .2, .5); img = rue(c, t); X, Y, k = helico3d(img, c, t, True); d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30))
    for s in (-1, 1): griffe_h(img, (540 + s * 380, 1600 + 10 * S(t * 8 + s)), (540 + s * 680, 2450), 160)
    for s in (-1, 1): a = (X + s * 420 * k, Y + 110 * k); b = (540 + s * 330 + r.uniform(-90, 90), 1430); q = r.uniform(0, .5); d.line([lerp(a, b, q), lerp(a, b, q + .4)], fill=(255, 240, 170), width=13); etincelles(img, *b, t, 9, 40, 170, s + 2)
    return secoue(img, t, 9)
def v_accroupi(t, e, u):                 # tu t'accroupis : tes poings s'enfoncent dans la route, elle craque
    k = vite(u, 0, .45); c = marche(oeil(z=2, y=TETE - 1.3 * k, tangage=.30 - 1.10 * k, champ=74), t, .1, .6); img = rue(c, t); fissures(img, c, 3.6, .7 * vite(u, .4, .9) + .01, 9)
    for s in (-1, 1): griffe_h(img, (540 + s * 250, 1500 - 330 * k + 10 * S(t * 41) * (u > .45)), (540 + s * 600, 2450), 200)
    if u > .45: debris(img, (u - .45) * .7, 26, 540, 1180, (112, 110, 116), 1000, 4, 1500, (10, 40))
    return secoue(img, t, 5 + 26 * pic(u, .5, .15))
def file_haut(img, t, k):                 # l'air défile vers le bas : tu montes
    o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o); r = np.random.default_rng(17)
    for x, y0, l, w in zip(r.uniform(0, W, 44), r.uniform(0, 1, 44), r.uniform(200, 640, 44), r.uniform(3, 11, 44)):
        if abs(x - 540) > 170: y = ((y0 + t * 3.4) % 1.3) * H - 300; d.line([(x, y - l), (x, y)], fill=int(150 * k), width=int(w))
    img.paste((255, 250, 236), (0, 0), o.filter(ImageFilter.GaussianBlur(2))); return img
def v_envol(t, e, u):                    # tu décolles : la rue et les soldats rapetissent sous tes pieds, puis tu arrives à sa hauteur
    h = 1 - (1 - cl(u * 1.05)) ** 2.0; reg = vite(u, .40, .66); c = Cam(x=.2 * h, y=-.05 + 9.9 * h, z=2 + 7.2 * h ** 1.3, tangage=-.95 * (1 - reg) - .10 * reg, champ=88, roulis=4 * S(e * 6)); sp = [(soldat(t + i * .11, "peur"), x * 1.3, 7.0 + dz * 1.5, 1.8) for i, (x, dz) in enumerate(RANGS)]
    img = rue(c, t, sp); fissures(img, c, 3.6, .55, 9); X, Y, k = helico3d(img, c, t)
    for s in (-1, 1): griffe_h(img, (540 + s * (400 - 40 * reg), 1720 - 330 * reg + 10 * S(t * 19 + s)), (540 + s * 700, 2550), 160, ferme=1 - reg)
    if u < .2: debris(img, u * 1.3 + .06, 40, 540, 1300, (112, 110, 116), 1700, 6, 1700, (14, 60))
    return secoue(file_haut(img, t, .95 * (1 - .5 * reg)), t, 8 + 32 * max(0, 1 - u / .18))
def v_helice(t, e, u):                   # en l'air : une main tient le nez, l'autre arrache l'hélice
    c = oeil(z=5, y=7.2, tangage=-.05 + .05 * S(t * 3), roulis=7 * S(t * 3.1), champ=88); T = .46; D = e / u if u > .02 else 1.6; o = max(0, (u - T) * D); q = 1 - math.exp(-5 * o); img = rue(c, t); pr = vite(u, 0, .10); tire = vite(u, .11, T); tr = 5 + 12 * tire * (o <= 0); x0, y0 = 540 + tr * S(t * 41), 1090 + 150 * math.exp(-e * 7) * S(e * 24) + tr * S(t * 35) + 1500 * max(0, o - .22) ** 2 * 3; mx, my = x0, y0 - 262
    coller(img, helico(), x0, y0 + 60, 1.32, 5 * S(t * 9) + 60 * max(0, o - .15)); hx, hy = mx + 6 * S(t * 50), my - 60 * tire * (o <= 0) - (60 + 270 * q) * (o > 0) - 20; an = t * 31 * (1 - tire) if o <= 0 else .22 + .5 * S(o * 5)
    if tire > .1 and o < .3: fibres(img, (mx, my + 60), (hx, hy + 30), .4 * tire + 2.4 * o, 90, t, 9); etincelles(img, mx, my + 20, t, 16, 40, 340)
    if o > 0: feu(img, mx, my + 160, o, 1.0)
    C = (hx, hy + 60 + 520 * (1 - pr)); poing_h(img, C, 1.57, 70, (1300, 1900), 200, pr, "fond"); d = ImageDraw.Draw(img); d.line([(hx, hy), (hx, hy + 190)], fill=(60, 62, 66), width=66); d.line([(hx - 16, hy), (hx - 16, hy + 190)], fill=(150, 152, 156), width=10); pales(img, hx, hy - 26, 760, t, tire < .25, an if tire >= .25 else 0); poing_h(img, C, 1.57, 70, (1300, 1900), 200, pr, "avant")
    if o < .3: griffe_h(img, (x0 - 330, y0 + 420 + 400 * (1 - pr)), (-260, 2450), 150, ferme=.75)
    if o > 0: debris(img, o * .8 + .05, 30, mx, my, (70, 72, 70), 1900, 11, 1700, (12, 56)); img = Image.blend(img, Image.new("RGB", (W, H), (255, 240, 200)), .8 * max(0, 1 - o / .08))
    return secoue(img, t, 7 + 34 * math.exp(-e * 9) + 12 * tire * (o <= 0) + 40 * math.exp(-o * 7) * (o > 0))
def fissures(img, c, z0, k=1.0, seed=6):
    d = ImageDraw.Draw(img); r = np.random.default_rng(seed)
    for a in np.arange(0, 6.28, .42):
        L = [(0, z0)]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.4, .4)) * .8 * k, L[-1][1] + S(a + r.uniform(-.4, .4)) * .9 * k)) for _ in range(6)]; Q = [proj(c, x, F.SOL, z) for x, z in L if z - c.z > .9 and abs(x) < 6.6]
        for p, q in zip(Q, Q[1:]): w = 90 / q[2]; d.line([p[:2], q[:2]], fill=(30, 26, 32), width=int(w * 1.0) + 3); d.line([p[:2], q[:2]], fill=(255, 150, 60), width=int(w * .3) + 1)
def v_frappe(t, e, u):                   # tes deux poings montent… et écrasent la route
    up = vite(u, 0, .45); dn = vite(u, .58, .74) ** 2; c = marche(oeil(z=3, y=TETE - .9 * dn, tangage=.05 + .15 * up - .85 * dn, champ=86), t, .3, .6); img = rue(c, t, rangs(t, 8.2, "peur", 21))
    if dn > .95: fissures(img, c, 5.0, .8 + .5 * vite(u, .74, 1)); lueur(img, 540, 1330, 700, (255, 170, 80), .8)
    for s in (-1, 1): griffe_h(img, (540 + s * 185, 1350 - 900 * up * (1 - dn) - 60 * dn), (540 + s * 520, 2450), 230)
    if dn > .95: img = Image.blend(img, Image.new("RGB", (W, H), (255, 246, 220)), .8 * max(0, 1 - (u - .72) / .08))
    return secoue(traits(img, t, .7 * dn), t, 5 + 50 * pic(u, .78, .2))
def v_boum(t, e, u):                     # l'onde de choc : soldats, tank et route s'envolent
    v = e + .05; c = marche(oeil(z=3 + .4 * u, y=.9, champ=92, tangage=.02), t, .4, 1.6); img = rue(c, t); X, Y, _ = proj(c, 0, F.SOL, 9); fissures(img, c, 6.5, 1.1, 8)
    feu(img, 200, Y - 120, v, .75); feu(img, 880, Y - 160, v - .12, .8); feu(img, 540, Y - 260, v - .25, .8); debris(img, v * .75, 60, 540, 1450, (112, 110, 116), 2500, 5, 1700, (16, 80)); coller(img, moitie(1), 540 + 330 * (1 + v), Y - 900 * v + 700 * v * v, .34, -300 * v)
    for i, x in enumerate((-430, -250, -80, 110, 280, 450, -340, -170, 20, 200, 370)): w = max(0, v - .03 * (i % 3)); coller(img, soldat(.1 * i + t, "vole"), 540 + x * (1 + .7 * w), Y - 90 - (1250 + 190 * (i % 4)) * w + 1050 * w * w, .34 + .10 * w + .05 * (i % 2), (-1) ** i * w * (430 + 60 * i))
    for s in (-1, 1): griffe_h(img, (540 + s * 360, 1590 + 10 * S(t * 30)), (540 + s * 660, 2450), 180)
    return secoue(traits(img, t, .6 * (1 - u)), t, 40 * (1 - u) + 8)
def v_calme_h(t, e, u):                  # la colère s'arrête : tes mains rétrécissent et redeviennent roses
    k = vite(u, .38, .86); col = VERT if k <= 0 else mixc(VERT, PEAU, k); pul = 1 + .07 * S(t * 26) * pic(u, .58, .3); c = marche(oeil(z=3, y=TETE - 1.0 * k, tangage=-.70, champ=78), t, .1, .8); img = rue(c, t); fissures(img, c, 6.4, 1.0, 8); g = lerp((225, 0), (92, 0), k)[0] * pul
    for s in (-1, 1): griffe_h(img, (540 + s * (260 - 80 * k), 1080 + 40 * k + 7 * S(t * 23 + s)), (540 + s * (560 - 170 * k), 2350), g, ferme=.9 * (1 - vite(u, .05, .3)), col=col)
    return assombrir(flou(img, 5 * max(0, S(e * 5)) ** 6) if u > .3 else img, .25 * pic(u, .5, .4))
def v_cent(t, e, u):                     # tu relèves la tête : cent soldats, tous braqués sur toi
    k = vite(u, .06, .36); c = marche(Cam(z=1.0, y=.05, tangage=-.7 * (1 - k) - .02, champ=84 - 16 * vite(u, .62, .75)), t, .2, 1.4); r = np.random.default_rng(4); sp = []
    for j in range(5):
        for i in range(9): x = (i - 4) * 1.15 + (.55 if j % 2 else 0); sp.append((soldat(t + .13 * (i + j) * (j < 2), "tire"), x, 4.6 + 1.5 * j, 1.8))
    img = rue(c, t, sp); d = ImageDraw.Draw(img); m = vite(u, .30, .5)
    if k > .5:
        for i in range(7): X, Y, zc = proj(c, (i - 3) * 1.15, F.SOL + 1.05, 4.6); x, y = 540 + 230 * S(i * 2.1 + t * 1.3), 1500 + 90 * S(i * 3.3 + t * 1.7); d.line([(X, Y), (x, y)], fill=(255, 50, 40), width=4); lueur(img, X, Y, 60, (255, 60, 40), .9)
    for s in (-1, 1): griffe_h(img, (540 + s * (330 + 8 * S(t * 31 + s)), 1900 - 520 * m + 8 * S(t * 27)), (540 + s * 470, 2500), 92, ferme=0, col=PEAU)
    return secoue(coeur(img, t, 2.6), t, 3 + 22 * pic(u, .36, .08))
def v_cta(t, e, u): return v_cent(t, e + 3, .9)

LUTH = [min(255, int(255 * (v / 255) ** .90)) for v in range(256)] * 3
SHOTS = {0: [(0, v_demembre), (.72, v_visage)], 1: [(0, v_mains), (.50, v_haut)], 2: [(0, v_tirs), (.42, v_rebond)], 3: [(0, v_tank_arrive), (.36, v_tank)], 4: [(0, v_repere), (.24, v_accroupi), (.38, v_envol), (.64, v_helice)], 5: [(0, v_frappe), (.44, v_boum)], 6: [(0, v_calme_h)], 7: [(0, v_cent)]}
DEC, PARLANTS, ICONES, CHOIX_ANIME = {}, (), {}, False
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(14)}
def fond(n): return Image.new("RGB", (W, H))
def plan(i, e, u, t):
    _M.horloge(t); f, el, ul = _M.segment(SHOTS, i, e, u); im = (f or v_cta)(t, el, ul).convert("RGB"); return im.point(LUTH)
