# KUCHISAKE-ONNA en 2D + 3D, 100 % PREMIÈRE PERSONNE : un passage souterrain la nuit. Si tu la fuis, elle est toujours devant toi.
# Règle : à « Suis-je belle ? », ni oui ni non -> « normale ». Piège : en haut de l'escalier, elle t'attend sans masque.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fps_outils import *
from langue import L as TL
from horreur_peau import horreur
from max_scp049 import beton
HK = 1.86                                   # sa taille en mètres
F.BROUILLARD = np.array((10, 12, 15), np.float32)
MANT, PEAU, CHEV = (118, 26, 30), (226, 222, 212), (14, 12, 16)

# ================= le tunnel (textures du couloir 3D remplacées) =================
def _carreaux(c, x0, y0, x1, y1, s, col, r, sale=0):
    c.r((x0, y0, x1, y1), (70, 72, 66))
    for i in range(int((x1 - x0) // s) + 1):
        for j in range(int((y1 - y0) // s) + 1):
            a, b = x0 + i * s, y0 + j * s
            if a + 6 >= x1 or b + 6 >= y1: continue
            k = jit(col, r, 9); k = mix(k, (96, 84, 56), sale * cl((b - y0) / (y1 - y0)) * r.uniform(.5, 1))
            c.r((a + 2, b + 2, min(x1, a + s - 2), min(y1, b + s - 2)), k); c.l([(a + 5, b + 6), (min(x1, a + s) - 8, b + 6)], 2, light_of(k, .25))
def _tags(c, r, x0, x1, y0, y1, n):
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); col = [(40, 60, 150, 200), (160, 30, 120, 190), (20, 20, 24, 220), (30, 120, 70, 190)][int(r.integers(0, 4))]; a = r.uniform(0, 6.28); P = []
        for i in range(int(r.integers(8, 16))): a += r.uniform(-1.3, 1.3); x, y = x + math.cos(a) * 18, y + math.sin(a) * 12; P.append((x, y))
        c.l(P, r.uniform(4, 9), col)
def escalier_img(w, h, col_haut=(70, 86, 120)):
    """le bas d'un escalier qui monte vers la rue (vu de face) : pour le fond du tunnel"""
    c = Cv(w, h); r = np.random.default_rng(9); _carreaux(c, 0, 0, w, h, 52, (196, 194, 178), r, .8)
    x0, x1 = w * .25, w * .75; c.r((x0 - 14, h * .12 - 14, x1 + 14, h), (40, 40, 40)); c.grad((x0, h * .12, x1, h * .40), col_haut, (24, 26, 32))
    for i in range(14):
        k = i / 14; y = h * .40 + (h * .60) * (1 - (1 - k) ** 1.6); y2 = h * .40 + (h * .60) * (1 - (1 - (i + 1) / 14) ** 1.6)
        c.r((x0, y, x1, y2), mix((96, 98, 104), (150, 148, 140), k)); c.l([(x0, y), (x1, y)], 2 + 3 * k, (200, 196, 180))
    for s in (-1, 1): c.l([(w / 2 + s * w * .22, h * .44), (w / 2 + s * w * .245, h)], 6, (150, 154, 160))
    c.rr((w * .32, h * .03, w * .68, h * .11), 6, (30, 150, 80)); c.d.text((w, h * .14), TL("SORTIE"), font=police(h * .065), fill=(236, 250, 236), anchor="mm")
    c.light([(w / 2, h * .3, w * .5, h * .5, (1.2, 1.15, 1.0), .9)], (.75, .75, .78)); c.noise(5, 3); return c.out()
def textures_tunnel():
    T = F._TX
    if "mur" in T: return
    r = np.random.default_rng(21)
    c = Cv(1024, 800); _carreaux(c, 0, 0, 1024, 560, 64, (206, 204, 188), r, .6); c.r((0, 560, 1024, 800), (54, 72, 78)); _carreaux(c, 0, 568, 1024, 800, 46, (62, 92, 100), r, .9)
    c.r((0, 548, 1024, 566), (150, 40, 34))
    for _ in range(30): x = r.uniform(10, 1010); c.l([(x, r.uniform(0, 300)), (x + r.uniform(-6, 6), r.uniform(340, 780))], r.uniform(3, 14), (80, 62, 40, int(r.uniform(30, 90))))
    _tags(c, r, 120, 900, 300, 520, 7); c.rr((620, 150, 860, 420), 4, (190, 176, 150)); c.p([(620, 150), (860, 150), (860, 260), (760, 300), (620, 230)], (140, 120, 96)); c.r((640, 300, 840, 410), (166, 70, 50, 120))
    c.grad((0, 700, 1024, 800), (40, 34, 26, 0), (20, 16, 12, 200)); c.noise(6, 7); T["mur"] = np.asarray(c.out())
    c = Cv(1024, 1024); beton(c, 0, 0, 1024, 1024, (74, 74, 70), 31, 256, 256)
    for _ in range(9): x, y, a, b = r.uniform(0, 1024), r.uniform(0, 1024), r.uniform(60, 180), r.uniform(30, 90); c.e((x - a, y - b, x + a, y + b), (120, 130, 140, 70)); c.e((x - a * .6, y - b * .5, x + a * .4, y + b * .3), (170, 180, 190, 50))
    c.r((500, 0, 524, 1024), (34, 32, 30)); [c.r((500, y, 524, y + 6), (90, 90, 86)) for y in range(0, 1024, 24)]; c.noise(6, 8); T["sol"] = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (52, 54, 54))
    for y in range(0, 1024, 256): c.l([(0, y), (1024, y)], 6, (28, 30, 30))
    for x in (80, 130, 900): c.r((x, 0, x + 34, 1024), (96, 90, 80)); c.r((x + 6, 0, x + 12, 1024), (150, 140, 120))
    c.noise(5, 9); T["plaf"] = np.asarray(c.out())
    T["fond"] = np.asarray(escalier_img(870, 800))
    g = np.random.default_rng(2); T["bruit"] = np.asarray(Image.fromarray(g.integers(0, 255, (16, 16), np.uint8)).resize((256, 256), Image.BICUBIC)).astype(np.float32) / 255 - .5
textures_tunnel()
def vue(c, t, sp=(), **k): return F.vue(c, t, sp, **k)
Cam, marche = F.Cam, F.marche
class Cam(F.Cam):
    def __init__(s, **k): k.setdefault('fond', 23.0); super().__init__(**k)

# ================= KUCHISAKE-ONNA (une seule fonction pour toute la vidéo) =================
def kuchi(img, x, y, h, walk=None, masque=1.0, tilt=0.0, gueule=0.0, ciseaux=None, bras_d=(16, 10), bras_g=(12, 6), regard=(0, 0), main_masque=0.0):
    """grande femme en long manteau rouge sombre, cheveux noirs jusqu'à la taille, masque blanc ; dessous, la bouche fendue jusqu'aux oreilles"""
    b0 = (-220, -220, W + 220, H + 220); ims, d, P = calque(*b0, 1.0, (30, 20, 22)); X, Y = P(x, y); q = h
    A = lambda u, v: (X + u * q, Y - v * q); sp = S(walk) if walk is not None else 0; rg = np.random.default_rng(7); now = M.NOW; w1 = max(1, int(q * .003))
    hx, hy = A(.004 + tilt * .02, .925); ct, st = math.cos(tilt), math.sin(tilt); B = lambda u, v: (hx + (u * ct - v * st) * q, hy + (u * st + v * ct) * q)
    pg = lambda p, c: d.polygon([B(*z) for z in p], fill=c); el = lambda u, v, a, b, c: d.polygon([B(u + a * math.cos(z), v + b * S(z)) for z in np.arange(0, 6.3, .15)], fill=c)
    # cheveux, derrière
    ond = .006 * S(now * 1.7)
    d.polygon([B(-.060, -.040), B(.060, -.040), B(.090, .060)] + [A(.105 + .01 * S(i * 2.1) + ond, .78 - i * .035) for i in range(9)] + [A(-.105 - .01 * S(i * 1.7) + ond, .78 - (8 - i) * .035) for i in range(9)] + [B(-.090, .060)], fill=CHEV)
    # jambes
    for s in (-1, 1):
        l = max(0, s * sp) * .05; kx = s * .030 + sp * s * .012
        limb(d, [A(s * .034, .16), A(kx, .075 + l), A(s * .028 + sp * s * .02, .012 + l)], q * .026, (34, 28, 32)); f = A(s * .028 + sp * s * .02, .012 + l)
        d.polygon([(f[0] - q * .018, f[1] - q * .012), (f[0] + q * .026, f[1] - q * .006), (f[0] + q * .030, f[1] + q * .010), (f[0] - q * .020, f[1] + q * .010)], fill=(60, 8, 12)); d.line([(f[0] - q * .016, f[1] + q * .008), (f[0] - q * .014, f[1] + q * .022)], fill=(40, 6, 8), width=max(2, int(q * .006)))
    # manteau
    col = MANT; dk, lt = shade_of(col, .45), light_of(col, .18); fl = .006 * S(now * 2.1)
    co = [A(-.098, .80), A(-.060, .815), A(.060, .815), A(.098, .80), A(.090, .60), A(.082, .55), A(.118 + fl, .14), A(.060, .128), A(0, .132), A(-.060, .128), A(-.118 + fl, .14), A(-.082, .55), A(-.090, .60)]
    d.polygon(co, fill=col)
    for u in (-.07, -.035, .03, .065, .095): d.line([A(u * .8, .55), A(u * 1.25, .14)], fill=dk, width=max(2, int(q * .005)))
    d.line([A(-.005, .80), A(.012, .14)], fill=dk, width=max(2, int(q * .006))); d.polygon([A(-.086, .565), A(.086, .565), A(.088, .535), A(-.088, .535)], fill=dk); d.rectangle([*A(-.014, .565), *A(.014, .535)], outline=(170, 150, 110), width=max(2, int(q * .004)))
    for s in (-1, 1): d.polygon([A(s * .016, .805), A(s * .062, .812), A(s * .040, .70), A(s * .010, .74)], fill=lt)
    for v in (.70, .64, .46, .38): [d.ellipse([*A(s * .035 - .006, v + .006), *A(s * .035 + .006, v - .006)], fill=(40, 10, 12)) for s in (-1, 1)]
    # cou + bras + mains
    limb(d, [A(.002, .825), A(.004, .86)], q * .034, shade_of(PEAU, .25)); d.polygon([A(-.040, .80), A(-.024, .838), A(.028, .838), A(.044, .80)], fill=shade_of(MANT, .2)); d.line([A(-.026, .836), A(.030, .836)], fill=light_of(MANT, .2), width=max(2, int(q * .003)))
    mains = {}
    for s, a in ((-1, bras_g), (1, bras_d)):
        S0 = A(s * .088, .785); e, m = arm_pts(*S0, q * .23, q * .21, a[0], a[1], s)
        limb(d, [S0, e], q * .046, col); limb(d, [e, lerp(e, m, .82)], q * .040, col); d.line([lerp(S0, e, .15), lerp(S0, e, .9)], fill=dk, width=w1 * 2)
        hand(d, m, e, q * .55, PEAU, 2.1); mains[s] = (m, e)
    if ciseaux is not None:                 # grands ciseaux de couturière, dans la main droite
        m, e = mains[1]; r0 = math.atan2(m[1] - e[1], m[0] - e[0]); L = q * .17; o = .05 + .28 * ciseaux
        for z in (-1, 1):
            a = r0 + z * o; p1 = (m[0] + math.cos(a) * L, m[1] + math.sin(a) * L); n = (-math.sin(a) * q * .010, math.cos(a) * q * .010)
            d.polygon([(m[0] + n[0], m[1] + n[1]), p1, (m[0] - n[0], m[1] - n[1])], fill=(196, 202, 210)); d.line([m, p1], fill=(250, 252, 255), width=max(1, int(q * .003)))
            rr = q * .018; c2 = (m[0] - math.cos(r0 - z * o * 1.8) * q * .03, m[1] - math.sin(r0 - z * o * 1.8) * q * .03); d.ellipse([c2[0] - rr, c2[1] - rr, c2[0] + rr, c2[1] + rr], outline=(36, 36, 40), width=max(2, int(q * .007)))
        d.ellipse([m[0] - q * .007, m[1] - q * .007, m[0] + q * .007, m[1] + q * .007], fill=(90, 90, 96))
    # visage
    pg([(-.040, -.060), (-.026, -.074), (0, -.079), (.026, -.074), (.040, -.060), (.046, -.020), (.043, .022), (.034, .052), (.016, .072), (0, .076), (-.016, .072), (-.034, .052), (-.043, .022), (-.046, -.020)], PEAU)
    pg([(-.046, -.020), (-.043, .022), (-.034, .052), (-.016, .072), (-.024, .040), (-.036, .004)], shade_of(PEAU, .12))
    for s in (-1, 1):                       # orbites creuses, petits yeux clairs
        g, gy = regard
        el(s * .019, -.008, .019, .013, shade_of(PEAU, .10)); el(s * .019, -.008, .016, .010, shade_of(PEAU, .24)); el(s * .019, -.008, .013, .0075, shade_of(PEAU, .42)); el(s * .019, -.008, .0115, .0058, shade_of(PEAU, .62))
        d.polygon([B(s * .019 + .010 * z, -.008 + .0036 * (1 - z * z) * (1 if z0 else -1)) for z0 in (0, 1) for z in (np.linspace(-1, 1, 9) if z0 else np.linspace(1, -1, 9))], fill=(14, 8, 10))
        r = q * .0030 * (1 + .6 * M.PARLE); c = B(s * .019 + g * .004, -.008 + gy * .002)
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(222, 216, 198)); d.ellipse([c[0] - r * .4, c[1] - r * .4, c[0] + r * .4, c[1] + r * .4], fill=(8, 6, 6))
        d.line([B(s * .034, -.030), B(s * .020, -.026), B(s * .008, -.020)], fill=(34, 28, 30), width=max(2, int(q * .0028)), joint="curve")
        d.line([B(s * .010, .004), B(s * .019, .007), B(s * .029, .004)], fill=shade_of(PEAU, .4), width=max(1, int(q * .0022)), joint="curve")
    d.line([B(.001, -.004), B(.003, .016), B(-.002, .020)], fill=shade_of(PEAU, .35), width=max(1, int(q * .003)), joint="curve")
    # la bouche fendue (sans sang : une longue fente sombre et des dents)
    if masque < .999:
        J = .010 + .026 * gueule; up = [(u, .036 - .012 * math.cos(u / .044 * 1.4) - .004) for u in np.linspace(-.044, .044, 17)]; lo = [(u, .036 - .012 * math.cos(u / .044 * 1.4) + J * (1 - (u / .046) ** 2)) for u in np.linspace(.044, -.044, 17)]
        pg(up + lo, (22, 6, 8))
        for u in np.linspace(-.036, .036, 15): v = .036 - .012 * math.cos(u / .044 * 1.4); pg([(u - .0024, v - .003), (u + .0024, v - .003), (u, v + .004 + .006 * gueule)], (226, 218, 196)); pg([(u - .0022, v + J * (1 - (u / .046) ** 2) + .002), (u + .0022, v + J * (1 - (u / .046) ** 2) + .002), (u, v + J * (1 - (u / .046) ** 2) - .004 - .004 * gueule)], (210, 200, 178))
        d.line([B(*p) for p in up], fill=(70, 26, 30), width=max(2, int(q * .003)), joint="curve")
        for s in (-1, 1):
            for i in range(4): u = s * (.026 + i * .005); v = .036 - .012 * math.cos(u / .044 * 1.4); d.line([B(u - .002, v - .006), B(u + .002, v + .006)], fill=(50, 30, 32), width=max(1, int(q * .0025)))
    if masque > .001:                        # masque chirurgical blanc, plis, élastiques
        dy = (1 - masque) * .10; ro = (1 - masque) * .4
        M_ = lambda u, v: (u * math.cos(ro) - (v - .02) * math.sin(ro) * .2, v + dy + u * ro * .3)
        msk = [(-.047, .002), (-.026, -.004), (0, -.008), (.026, -.004), (.047, .002), (.046, .044), (.026, .074), (0, .082), (-.026, .074), (-.046, .044)]
        pg([M_(*z) for z in msk], (236, 238, 240)); pg([M_(*z) for z in [(-.047, .002), (-.026, -.004), (-.030, .07), (-.046, .044)]], (204, 208, 214))
        for v in (.024, .040, .056): d.line([B(*M_(-.044, v)), B(*M_(0, v + .004)), B(*M_(.044, v))], fill=(190, 194, 202), width=max(1, int(q * .003)), joint="curve")
        if masque > .7:
            for s in (-1, 1): d.line([B(*M_(s * .046, .006)), B(s * .052, -.004)], fill=(220, 222, 226), width=max(1, int(q * .003))); d.line([B(*M_(s * .046, .040)), B(s * .052, .030)], fill=(220, 222, 226), width=max(1, int(q * .003)))
    if main_masque > 0:                      # sa main qui tient le bas du masque
        c = B(.010, .078 + (1 - masque) * .10); d.ellipse([c[0] - q * .016, c[1] - q * .010, c[0] + q * .016, c[1] + q * .010], fill=PEAU)
        for i in range(4): a = (c[0] - q * .018 + i * q * .011, c[1]); d.line([a, (a[0] + q * .002, a[1] - q * .020)], fill=PEAU, width=max(2, int(q * .0075)))
    # frange droite et longs rideaux de cheveux devant les joues
    pg([(-.058, -.034), (-.050, -.072), (-.028, -.094), (0, -.100), (.028, -.094), (.050, -.072), (.058, -.034), (.046, -.032), (.044, -.036)] + [(u, -.036 + .0015 * S(u * 900)) for u in np.linspace(.040, -.040, 14)] + [(-.044, -.036), (-.046, -.032)], CHEV)
    for s in (-1, 1): pg([(s * .044, -.040), (s * .062, -.034), (s * (.068 + ond * 3), .060), (s * .072, .14), (s * .052, .15), (s * .045, .06)], CHEV)
    for _ in range(80): u = rg.uniform(-.06, .06); v = rg.uniform(-.095, .12);
    for _ in range(30):
        u = rg.uniform(-.065, .065); v0 = rg.uniform(-.09, -.04)
        if abs(u) > .040 or v0 < -.06: d.line([B(u, v0), B(u * 1.05 + ond, v0 + rg.uniform(.04, .16) * (abs(u) > .04))], fill=(30, 28, 36), width=max(1, int(q * .0014)))
    ims = horreur(ims, 13, .25, .55); relief(img, ims, b0[0], b0[1], min(h, 1500), 1.0)
    return mains

def k_sp(t=0, v=0, **k): return Z.sprite(kuchi, "kuchi", t, v, 1150, **k)
_VS = {}
def visage(img, cx, cy, taille, **k):
    """gros plan : elle est redessinée en grand (mise en cache), son visage centré en (cx, cy), tête de « taille » px"""
    k = {a: (round(b, 2) if isinstance(b, float) else b) for a, b in k.items()}; cle = tuple(sorted(k.items()))
    if cle not in _VS:
        hh = 5200
        def dess(im): M.horloge(0); kuchi(im, 540, 900 + .925 * hh, hh, **k)
        _VS[cle] = F.sprite(("vis",) + cle, dess, 100, 900)
        if len(_VS) > 60: _VS.pop(next(iter(_VS)))
    sp = _VS[cle]; z = taille / (hh_tete := .16 * 5200); w, h = int(sp.width * z), int(sp.height * z)
    im = sp.resize((max(1, w), max(1, h)), Image.BICUBIC); ox, oy = cx - sp.info["axe"] * z, cy - sp.info["pieds"] * z; img.paste(im, (int(ox), int(oy)), im); return img

# ================= objets tenus en main =================
def tel(img, t, y, ecran, inc=0):
    """ton téléphone, tenu à deux mains ; ecran(d, P, x0, y0, x1, y1) dessine le contenu"""
    chaud(); ims, d, P = calque(0, 200, W, H + 200, 1.0, (20, 20, 24)); x0, y0, x1, y1 = 230, y, 850, y + 1180
    d.rounded_rectangle([*P(x0 - 26, y0 - 30), *P(x1 + 26, y1 + 34)], 70, fill=(22, 22, 26)); d.rounded_rectangle([*P(x0 - 18, y0 - 22), *P(x1 + 18, y1 + 26)], 64, outline=(70, 72, 78), width=4)
    d.rounded_rectangle([*P(x0, y0), *P(x1, y1)], 46, fill=(236, 232, 222)); ecran(d, P, x0, y0, x1, y1); d.rounded_rectangle([*P(480, y0 + 14), *P(600, y0 + 40)], 13, fill=(10, 10, 12))
    relief(img, ims, 0, 200, 700, 1.0); lueur(img, 540, y + 590, 620, (220, 226, 240), .12)
    for s in (-1, 1): bras(img, (540 + s * 380, y + 1010 + 6 * S(t * 23 + s)), (540 + s * 640, 2500), 160, .8)
    return img
_PORT = []
def portrait():
    if not _PORT:
        z = Image.new("RGB", (W, H), (56, 58, 62)); lumiere(d=(-.4, -.8), rim=(220, 226, 236), sh=(10, 10, 16), ks=.6, kr=.4, cast=0); visage(z, 540, 860, 700, masque=1.0); _PORT.append(z.crop((150, 360, 930, 1400)).resize((420, 560), Image.LANCZOS))
    return _PORT[0]
def page_nom(d, P, x0, y0, x1, y1, ims=None):
    d.rectangle([*P(x0, y0 + 70), *P(x1, y0 + 170)], fill=(150, 26, 30)); d.text(P(540, y0 + 120), "KUCHISAKE-ONNA", font=police(56), fill=(255, 246, 236), anchor="mm")
    d.text(P(540, y0 + 220), TL("LÉGENDE DU JAPON"), font=police(38), fill=(60, 50, 50), anchor="mm"); d.rectangle([*P(330, y0 + 270), *P(750, y0 + 830)], fill=(30, 30, 34))
    d.text(P(540, y0 + 900), TL("LA FEMME"), font=police(52), fill=(40, 34, 34), anchor="mm"); d.text(P(540, y0 + 965), TL("AU MASQUE"), font=police(52), fill=(150, 26, 30), anchor="mm")
    [d.rounded_rectangle([*P(300, y0 + yy), *P(780 - (yy % 3) * 60, y0 + yy + 18)], 9, fill=(196, 190, 180)) for yy in (1040, 1080, 1120)]
def page_regle(d, P, x0, y0, x1, y1):
    d.text(P(540, y0 + 110), "KUCHISAKE-ONNA", font=police(46), fill=(150, 26, 30), anchor="mm"); [d.rounded_rectangle([*P(290, y0 + yy), *P(790 - (yy % 3) * 70, y0 + yy + 18)], 9, fill=(196, 190, 180)) for yy in (180, 220, 260)]
    d.rounded_rectangle([*P(270, y0 + 330), *P(810, y0 + 1050)], 30, fill=(150, 26, 30)); d.rounded_rectangle([*P(286, y0 + 346), *P(794, y0 + 1034)], 24, outline=(255, 214, 60), width=6)
    d.text(P(540, y0 + 430), TL("RÈGLE N°1"), font=police(62), fill=(255, 214, 60), anchor="mm"); d.text(P(540, y0 + 590), TL("NI OUI"), font=police(76), fill=(255, 255, 255), anchor="mm"); d.text(P(540, y0 + 690), TL("NI NON"), font=police(76), fill=(255, 255, 255), anchor="mm")
    d.line([P(330, y0 + 770), P(750, y0 + 770)], fill=(255, 214, 60), width=4); d.text(P(540, y0 + 850), TL("DIS :"), font=police(54), fill=(255, 230, 200), anchor="mm"); d.text(P(540, y0 + 950), TL("« NORMALE »"), font=police(66), fill=(255, 214, 60), anchor="mm")
def flou_tunnel(): return une_fois("ft", lambda: assombrir(flou(vue(Cam(z=2.0, tangage=-.1), 1.0), 10), .35))

# ================= plans =================
ZF = 14.0                                    # le néon qui clignote est à 14 m
def lumiere_neon(t): return .12 if (math.sin(t * 27) * math.sin(t * 5.3) > .2) else 1.0
def v_loin(t, e, u):                         # tu marches ; au fond, sous le néon, une femme masquée
    k = vite(u, .45, .9); c = marche(Cam(z=2 + 1.4 * e, champ=74 - 30 * k, lacet=.05 * S(e * 1.3)), t, 1.0 - .8 * k, .3 * k)
    return vue(c, t, [(k_sp(), .3, ZF, HK)])
def v_penche(t, e, u):                       # son visage masqué se penche vers toi
    img = flou_tunnel(); k = E(u); lumiere(d=(-.2, -.9), rim=(214, 226, 230), sh=(10, 10, 16), ks=.7, kr=.4, cast=0)
    visage(img, 760 - 220 * k, 900 + 40 * S(e * 2), 520 + 260 * k, masque=1.0, tilt=round(.35 * k, 1), regard=(-1, 0)); return coeur(img, t, 1.4)
def v_tel_nom(t, e, u):
    img = flou_tunnel(); y = 440 + 1300 * (1 - vite(e, 0, .4)) + 8 * S(t * 3)
    def ec(d, P, x0, y0, x1, y1): page_nom(d, P, x0, y0, x1, y1)
    img = tel(img, t, y, ec); ph = portrait(); m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).rectangle([0, 0, ph.width, ph.height], fill=255)
    img.paste(ph.resize((420, 560)), (330, int(y + 270)), m); return cam(img, t, 1.0 + .3 * vite(u, .5, .7), (540, y + 520))
def v_flash(t, e, u):                        # tu cours… et elle est déjà devant toi
    k = u > .55; c = marche(Cam(z=4 + 4 * min(u, .55), champ=84, lacet=0), t, 2.2 * (not k), .8 + k)
    img = vue(c, t, [(k_sp(ciseaux=.3), .1, 4 + 4 * .55 + 1.6, HK)] if k else [], flou_avant=.3 * (not k))
    if not k: mains_course(img, t)
    return secoue(img, t, 9 + 30 * pic(u, .58, .1))
def v_tel_regle(t, e, u):
    img = flou_tunnel(); y = 440 - 40 * vite(u, .1, .5) + 8 * S(t * 3); img = tel(img, t, y, page_regle); return cam(img, t, 1.0 + .35 * vite(u, .35, .55), (540, y + 760))
def v_entree(t, e, u):                       # tu descends dans le tunnel, ton téléphone dans la poche
    img = vue(marche(Cam(z=-4.5 + 1.5 * e, tangage=-.08, lacet=.15 * S(e)), t, 1.0), t); y = 1000 + 900 * vite(u, .4, .9)
    def ec(d, P, x0, y0, x1, y1): d.rectangle([*P(x0, y0), *P(x1, y1)], fill=(16, 20, 34)); d.text(P(540, y0 + 300), "23:47", font=police(150), fill=(236, 240, 250), anchor="mm")
    if y < 1880: img = tel(img, t, y, ec)
    return img
def v_long(t, e, u): return vue(marche(Cam(z=-1 + 1.4 * e, lacet=-.3 + .3 * E(u), lampe=0), t, 1.0), t)
def v_pieds(t, e, u):                        # tes pas dans les flaques
    img = vue(marche(Cam(z=1 + 1.4 * e, tangage=-.75, lampe=0), t, 1.0), t); chaud(); ph = (t * 4.3) % 2; s = 1 if ph < 1 else -1; f = ph % 1
    ims, d, P = calque(0, 900, W, H + 300, 1.0, (30, 30, 34))
    for q, g in ((s, f), (-s, (f + .5) % 1)):
        x = 540 + q * 190; yy = 1560 + 260 * math.cos(g * math.pi * 2) - 120 * max(0, S(g * math.pi * 2))
        d.rounded_rectangle([*P(x - 105, yy - 260), *P(x + 105, yy + 260)], 80, fill=(36, 38, 44)); d.rounded_rectangle([*P(x - 92, yy - 260), *P(x + 92, yy - 200)], 26, fill=(200, 200, 196)); d.line([P(x - 60, yy - 120), P(x + 60, yy - 120)], fill=(70, 72, 80), width=8)
    relief(img, ims, 0, 900, 600, 1.0); return img
def v_bout(t, e, u): k = vite(u, .1, .6); return vue(marche(Cam(z=3 + .6 * e, champ=74 - 42 * k, lampe=0), t, .5), t)
def v_neon(t, e, u):                         # tu lèves les yeux : le néon grésille
    k = E(u); img = vue(marche(Cam(z=9.0 + .8 * e, tangage=.62 - .1 * k, lacet=.04 * S(e * 3), lampe=0), t, .3), t)
    if lumiere_neon(t) < .5: img = assombrir(img, .5)
    else: lueur(img, 540, 760, 360, (230, 240, 230), .25)
    return img
def v_femme(t, e, u):                        # sous le néon : une femme au masque blanc
    on = lumiere_neon(t) > .5 or u < .2; c = marche(Cam(z=9.8, tangage=.05, champ=56, lampe=0), t, .05, .8)
    return vue(c, t, [(k_sp(), .05, ZF, HK)] if (on or u > .5) else [])
def v_demi_tour(t, e, u):                    # tu fais demi-tour, vite
    k = vite(u, 0, .35); c = marche(Cam(z=9.8 - 1.4 * max(0, e - .5), lacet=math.pi * k, champ=74), t, 1.6 * (k > .9), .6)
    return vue(c, t, [(k_sp(), .05, ZF, HK)], flou_lacet=1.1 * pic(u, .17, .14))
def v_devant(t, e, u):                       # à l'entrée… elle est là, devant toi
    k = u > .4; z = 8.0 - 1.6 * min(u, .4); c = marche(Cam(z=z, lacet=math.pi, champ=76), t, 1.6 * (not k), .5 + k)
    img = vue(c, t, [(k_sp(), -.1, z - 2.6, HK)] if k else [])
    if not k: mains_course(img, t, 9)
    return secoue(img, t, 28 * pic(u, .44, .1))
def v_retourne(t, e, u):                     # tu te retournes encore : encore devant toi… plus près
    k = vite(u, 0, .3); c = marche(Cam(z=7.3, lacet=math.pi * (1 - k), champ=76), t, .1, 1.2); m = u > .32
    return secoue(vue(c, t, ([(k_sp(), -.1, 7.3 - 2.6, HK)] if not m else [(k_sp(ciseaux=.2), .05, 7.3 + 1.6, HK)]), flou_lacet=-1.1 * pic(u, .15, .13)), t, 26 * pic(u, .36, .1))
def v_recule(t, e, u):                       # tu baisses les yeux : ses chaussures avancent vers les tiennes
    z = 7.3 - .5 * E(u); c = marche(Cam(z=z, tangage=-.98, champ=80), t, .3, 1.2); img = vue(c, t, [(k_sp(t, 4), .05, z + 1.5 - .5 * E(u), HK)]); chaud()
    ims, d, P = calque(0, 1300, W, H + 200, 1.0); [d.rounded_rectangle([*P(540 + s * 190 - 90, 1700 + 20 * S(t * 9 + s)), *P(540 + s * 190 + 90, 2100)], 60, fill=(36, 38, 44)) for s in (-1, 1)]; relief(img, ims, 0, 1300, 600, 1.0); return secoue(img, t, 5)
def v_ciseaux(t, e, u):                      # clic… clic : de grands ciseaux s'ouvrent et se ferment
    img = flou_tunnel(); lumiere(d=(-.3, -.9), rim=(230, 236, 240), sh=(10, 10, 16), ks=.6, kr=.5, cast=0); o = abs(S(e * 5.5))
    z = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ims, d, P = calque(0, 0, W, H, 1.0, (40, 40, 44)); m = (420 + 60 * u, 1180); r0 = -1.0; L = 760
    for zz in (-1, 1):
        a = r0 + zz * (.05 + .30 * o); p1 = (m[0] + math.cos(a) * L, m[1] + math.sin(a) * L); n = (-math.sin(a) * 40, math.cos(a) * 40)
        d.polygon([(m[0] + n[0], m[1] + n[1]), p1, (m[0] - n[0], m[1] - n[1])], fill=(186, 194, 204)); d.line([m, p1], fill=(255, 255, 255), width=8)
        c2 = (m[0] - math.cos(r0 - zz * (.05 + .30 * o) * 1.8) * 160, m[1] - math.sin(r0 - zz * (.05 + .30 * o) * 1.8) * 160); d.ellipse([c2[0] - 90, c2[1] - 90, c2[0] + 90, c2[1] + 90], outline=(30, 30, 34), width=34)
    d.ellipse([m[0] - 34, m[1] - 34, m[0] + 34, m[1] + 34], fill=(90, 92, 100)); relief(img, ims, 0, 0, 900, 1.0)
    ims, d, P = calque(0, 0, W, H, 1.0, PEAU); limb(d, [(m[0] - 470, m[1] + 640), (m[0] - 250, m[1] + 330)], 190, MANT); limb(d, [(m[0] - 250, m[1] + 330), (m[0] - 150, m[1] + 200)], 120, PEAU)
    d.ellipse([m[0] - 200, m[1] + 120, m[0] - 40, m[1] + 300], fill=PEAU); [d.line([(m[0] - 190 + i * 40, m[1] + 140), (m[0] - 170 + i * 40, m[1] + 290)], fill=shade_of(PEAU, .3), width=5) for i in range(4)]; limb(d, [(m[0] - 70, m[1] + 160), (m[0] - 20, m[1] + 70)], 46, PEAU); relief(img, ims, 0, 0, 900, 1.0)
    lueur(img, *lerp(m, (m[0] + math.cos(r0) * L, m[1] + math.sin(r0) * L), .7), 120, (255, 255, 255), .5 * (o < .2)); return secoue(img, t, 14 * (o < .12))
def v_approche(t, e, u):                     # elle avance, pas à pas
    c = marche(Cam(z=7.3, champ=70, lampe=0), t, .1, 1.4); return vue(c, t, [(k_sp(t, 4, ciseaux=.2), .05 - .05 * u, 7.3 + 4.2 - 2.4 * E(u), HK)])
def v_visage(t, e, u):                       # « Suis-je belle ? »
    img = flou_tunnel(); lumiere(d=(-.2, -.9), rim=(214, 226, 230), sh=(10, 10, 16), ks=.7, kr=.4, cast=0); k = E(u)
    visage(img, 540 + 20 * S(e * 1.3), 920, 620 + 340 * k, masque=1.0, tilt=round(-.25 * k + .1 * M.PARLE, 2), regard=(0, 0)); return coeur(img, t, 1.8)
def v_murmure(t, e, u):                      # ton coeur cogne ; tu murmures « normale »
    img = flou_tunnel(); lumiere(d=(-.2, -.9), rim=(214, 226, 230), sh=(10, 10, 16), ks=.7, kr=.4, cast=0); visage(img, 540, 900, 900, masque=1.0, tilt=-.25)
    fog(img, 1250, t, 120, .45 * max(0, S(e * 3.2)), (220, 226, 236)); fog(img, 1450, t, -90, .35 * max(0, S(e * 3.2 + 1)), (220, 226, 236)); return secoue(coeur(img, t, 2.6), t, 4)
def v_fige(t, e, u):                         # elle se fige, la tête qui bascule lentement
    img = flou_tunnel(); lumiere(d=(-.2, -.9), rim=(214, 226, 230), sh=(10, 10, 16), ks=.7, kr=.4, cast=0)
    if lumiere_neon(t) < .5: img = assombrir(img, .4)
    return visage(img, 540, 930, 760, masque=1.0, tilt=round(-.25 - .55 * E(u), 1), regard=(1, 0))
def v_passe(t, e, u):                        # tu passes à côté d'elle, tout doucement
    z = 7.3 + 2.4 * u; c = marche(Cam(z=z, lacet=-1.9 * vite(u, .15, .95), champ=74, lampe=0), t, .4, 1.2); return vue(c, t, [(k_sp(tilt=-.6, ciseaux=.2), -.75, 9.2, HK)])
def v_course(t, e, u):                       # tu cours vers l'escalier
    c = marche(Cam(z=10 + 7 * e, champ=86, lampe=0), t, 2.2, .8); img = vue(c, t, flou_avant=.35); mains_course(img, t); return secoue(img, t, 9)
def v_vide(t, e, u):                         # coup d'oeil derrière : elle a disparu
    k = vite(u, 0, .3); c = marche(Cam(z=20 + 3 * e, lacet=math.pi * k, champ=80, lampe=0), t, 1.6, 1.0); return vue(c, t, flou_lacet=1.0 * pic(u, .15, .13))
def d_escalier():                            # l'escalier qui remonte vers la rue, vu d'en bas
    c = Cv(); r = np.random.default_rng(31); _carreaux(c, 0, 0, W, H, 70, (190, 188, 172), r, .7)
    c.grad((250, 0, 830, 620), (56, 70, 104), (18, 22, 32))
    for s in (-1, 1): c.p([(540 + s * 290, 0), (540 + s * 560, H), (540 + s * 620, H), (540 + s * 330, 0)], (150, 148, 136))
    for i in range(20):
        a, b = i / 20, (i + 1) / 20; f = lambda v: 620 + (H - 620) * v ** 1.7; y0, y1 = f(a), f(b); w0, w1 = 290 + 270 * a ** 1.7, 290 + 270 * b ** 1.7
        c.p([(540 - w0, y0), (540 + w0, y0), (540 + w1, y1), (540 - w1, y1)], mix((60, 60, 64), (118, 116, 108), a)); c.l([(540 - w0, y0), (540 + w0, y0)], 2 + 6 * a, (176, 172, 156))
    for s in (-1, 1): c.l([(540 + s * 250, 560), (540 + s * 500, H)], 10, (140, 146, 156)); c.l([(540 + s * 250, 560), (540 + s * 250, 620)], 8, (140, 146, 156))
    c.r((640, 120, 660, 560), (40, 44, 50)); c.e((600, 100, 720, 150), (250, 226, 170))
    c.light([(660, 160, 400, 380, (1.3, 1.1, .8), 1.0), (540, 1500, 700, 700, (.7, .74, .8), .4)], (.45, .47, .52)); c.noise(5, 3); return c
DEC = {"escalier": d_escalier}
def fond(n): return decor("kuchi_escalier", d_escalier)
def v_escalier(t, e, u):                     # tu montes… et là-haut, elle t'attend
    img = fond("escalier"); lumiere(d=(.3, .8), rim=(255, 226, 170), sh=(8, 8, 12), ks=.8, kr=.6, cast=0); k = u > .35
    if k: kuchi(img, 540, 640, 470, ciseaux=.2)
    lueur(img, 660, 125, 220, (255, 220, 160), .5); return secoue(cam(img, t, 1.25 - .15 * E(u), (540, 1150 - 500 * vite(u, 0, .6)), 6 + 6 * S(t * 9)), t, 22 * pic(u, .38, .1))
def v_masque(t, e, u):                       # elle baisse son masque, lentement
    img = flou_tunnel(); lumiere(d=(.2, -.9), rim=(255, 226, 170), sh=(10, 8, 12), ks=.75, kr=.5, cast=0); k = round(1 - vite(u, .1, .7), 1)
    visage(img, 540, 900, 860 + 120 * E(u), masque=k, tilt=.1, main_masque=1.0 if k > .05 else 0.0, gueule=.2); return coeur(img, t, 2.2)
def v_sourire(t, e, u):                      # la bouche fendue s'ouvre, elle fonce sur toi
    img = flou_tunnel(); lumiere(d=(.2, -.9), rim=(255, 226, 170), sh=(10, 8, 12), ks=.75, kr=.5, cast=0); k = E(u)
    visage(img, 540, 930 + 60 * k, 980 + 520 * vite(u, .5, .8), masque=0.0, tilt=round(.1 - .3 * k, 1), gueule=round(.3 + .7 * k, 1)); return secoue(rouge(img, .5 * k), t, 8 + 30 * pic(u, .62, .1))
def v_A(t, e, u):                            # A : tu dis oui
    img = flou_tunnel(); lumiere(d=(.2, -.9), rim=(255, 226, 170), sh=(10, 8, 12), ks=.75, kr=.5, cast=0); return visage(img, 540, 950, 900 + 200 * u, masque=0.0, tilt=round(.2 * S(e * 2), 1), gueule=.5)
def v_B(t, e, u):                            # B : tu cours dans le tunnel
    c = marche(Cam(z=19 - 7 * e, lacet=math.pi, champ=86, lampe=0), t, 2.2, .8); img = vue(c, t, flou_avant=.35); mains_course(img, t); return secoue(img, t, 9)
def v_dec(t, e, u): return secoue(coeur(v_sourire(t, e, .3 + .3 * u), t, 1 + 2 * u), t, 5)
def v_fin(t, e, u): return v_sourire(t, e, u * .6)
def v_court(t, e, u): return v_murmure(t, e, u / .55) if u < .55 else v_course(t, e, (u - .55) / .45)

SHOTS = {0: [(0, v_loin)], 1: [(0, v_penche)], 2: [(0, v_tel_nom)], 3: [(0, v_flash)], 4: [(0, v_tel_regle)], 5: [(0, v_entree)], 6: [(0, v_long), (.5, v_pieds)], 7: [(0, v_bout)],
         8: [(0, v_neon)], 9: [(0, v_femme)], 10: [(0, v_demi_tour)], 11: [(0, v_devant)], 12: [(0, v_retourne)], 13: [(0, v_recule)], 14: [(0, v_ciseaux)], 15: [(0, v_approche)],
         16: [(0, v_visage)], 17: [(0, v_murmure)], 18: [(0, v_fige)], 19: [(0, v_passe)], 20: [(0, v_course), (.6, v_vide)], 21: [(0, v_escalier)], 22: [(0, v_masque)], 23: [(0, v_sourire)],
         24: [(0, v_A), (.27, v_B), (.50, v_dec)], 25: [(0, v_fin)], 26: [(0, v_murmure), (.55, v_course)], 27: [(0, v_escalier), (.42, v_masque)]}
PLAN_CHOIX, CHOIX_ANIME, PARLANTS = 24, True, (16, 22)
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(28)}
ICONES = {"A": (24, .12), "B": (24, .38)}
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); return (f or v_loin)(t, el, ul).convert("RGB")
