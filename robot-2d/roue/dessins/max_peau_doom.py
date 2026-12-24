# ESSAI 10 s : « Et si Docteur Doom voulait attaquer le Père Noël ? », vu par les yeux de Doom. Reprend les outils de l'épisode Hulk.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import max_peau_hulk as HK
from max_peau_hulk import *
_M = HK._M
ACIER, CAPE, FOUDRE = (134, 142, 150), (38, 92, 56), (120, 255, 150)
ROUGE, BLANC, CHAIR = (200, 34, 36), (244, 244, 240), (240, 190, 160)


# ================= tes gantelets : acier, plaques, rivets, manche verte =================
def _bras_acier(d, c, w, gros, col, e0=1.7, e1=.86):
    dk, lt = shade_of(col, .55), light_of(col, .45); L = math.hypot(w[0] - c[0], w[1] - c[1]) + 1; ux, uy = (w[0] - c[0]) / L, (w[1] - c[1]) / L; nx, ny = -uy, ux; ep = lambda v: gros * (e0 * .92 + (e1 * 1.05 - e0 * .92) * v) * .5; pt = lambda v, k: (lerp(c, w, v)[0] + nx * ep(v) * k, lerp(c, w, v)[1] + ny * ep(v) * k)
    d.polygon([pt(0, -1.15), pt(.34, -1.18), pt(.34, 1.18), pt(0, 1.15)], fill=CAPE); [d.line([pt(0, k), pt(.32, k * 1.05)], fill=shade_of(CAPE, .45), width=max(4, int(gros * .05))) for k in (-.6, -.1, .5)]
    for i in range(4):
        a, b = .30 + i * .175, .30 + (i + 1) * .175 + .02; d.polygon([pt(a, -1.12), pt(b, -1.0), pt(b, 1.0), pt(a, 1.12)], fill=mixc(col, dk, .10 * i)); d.polygon([pt(a, -.62), pt(b, -.56), pt(b, -.22), pt(a, -.26)], fill=lt); d.line([pt(a, -1.12), pt(a, 1.12)], fill=dk, width=max(5, int(gros * .055)))
        for k in (-.86, .80): x, y = pt((a + b) / 2, k); r = gros * .035; d.ellipse([x - r, y - r, x + r, y + r], fill=dk)
def _peau_acier(img, ims, x0=-300, y0=-200, col=None):
    lumiere(d=(-.4, -.8), rim=(214, 255, 226), sh=(18, 28, 44), ks=.78, kr=.75, cast=.45, co=(16, 22)); relief(img, ims, x0, y0, 900, 1.0)
HK._bras, HK._peau, HK.VERT = _bras_acier, _peau_acier, ACIER
gant = HK.griffe_h


# ================= la forêt enneigée, la nuit =================
def bois(c, t, sp=(), **o): c.lampe = max(c.lampe, .55); return FF.vue(c, t, list(sp), **o)
def lueur(img, x, y, r, col, a=.6): r = int(r); g = Image.new('L', (64, 64), 0); ImageDraw.Draw(g).ellipse([20, 20, 44, 44], fill=255); g = g.filter(ImageFilter.GaussianBlur(7)).resize((2 * r, 2 * r), Image.BICUBIC).point(lambda v: int(max(0, v - 6) * a)); b = (int(x - r), int(y - r)); reg = img.crop((*b, b[0] + 2 * r, b[1] + 2 * r)); img.paste(ImageChops.screen(reg, Image.composite(Image.new('RGB', reg.size, col), Image.new('RGB', reg.size), g)), b)
def eclair(img, a, b, t, w=16, col=FOUDRE, n=9, amp=90, seed=0):
    d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 24) * 13 + seed); L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1; nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; Q = [a]
    for i in range(1, n): v = i / n; k = r.uniform(-amp, amp) * S(v * math.pi); p = lerp(a, b, v); Q.append((p[0] + nx * k, p[1] + ny * k))
    Q.append(b); d.line(Q, fill=shade_of(col, .35), width=int(w * 2.1), joint="curve"); d.line(Q, fill=col, width=int(w), joint="curve"); d.line(Q, fill=(244, 255, 246), width=max(2, int(w * .4)), joint="curve")
    for q in Q[2:-1:2]: a_ = r.uniform(0, 6.28); d.line([q, (q[0] + math.cos(a_) * amp, q[1] + S(a_) * amp)], fill=col, width=max(2, int(w * .35)))


# ================= le Père Noël =================
def _tete_noel(d, p, k, gueule, joie, t=0.0, vert=0.0):
    """p(u, v) : repère de la tête ; k = échelle des traits"""
    pol = lambda L, c: d.polygon([p(*q) for q in L], fill=c); el = lambda u, v, a, b, c: d.ellipse([*p(u - a, v - b), *p(u + a, v + b)], fill=c)
    pol([(-215, -90), (-190, -250), (-90, -400), (60, -450), (190, -400), (300, -250), (330, -120), (270, -140), (220, -230), (205, -90)], ROUGE); pol([(-60, -330), (60, -400), (170, -360), (120, -300)], light_of(ROUGE, .22)); [el(300 + 4 * S(t * 9), -90 + 12 * S(t * 7), 58, 58, BLANC)]
    el(0, 0, 212, 210, CHAIR); [el(s * 212, 20, 34, 48, shade_of(CHAIR, .12)) for s in (-1, 1)]
    j = 120 * gueule                                        # barbe : grosses boucles
    for u, v, r in ((-190, 90, 74), (190, 90, 74), (-196, 200, 92), (196, 200, 92), (-130, 310 + j * .5, 104), (130, 310 + j * .5, 104), (0, 370 + j * .6, 118), (-70, 240 + j * .3, 120), (70, 240 + j * .3, 120)): el(u, v, r, r, BLANC)
    for u, v in ((-150, 230), (150, 230), (-60, 370), (60, 380)): d.arc([*p(u - 56, v - 40 + j * .4), *p(u + 56, v + 60 + j * .4)], 20, 160, fill=(204, 210, 220), width=max(3, int(11 * k)))
    if gueule > .05: el(0, 150 + j * .35, 74 + 42 * gueule, 14 + j * .72, (70, 14, 22)); el(0, 160 + j * .85, 58, 10 + 28 * gueule, (206, 90, 96)); d.rectangle([*p(-46, 142 - j * .22), *p(46, 142 - j * .22 + 22 * gueule + 4)], fill=(250, 248, 236))
    if vert > 0: el(0, 150 + j * .35, 60 * vert, 40 * vert, FOUDRE)
    for s in (-1, 1): pol([(0, 92), (s * 60, 84), (s * 168, 108), (s * 196, 150), (s * 110, 158), (s * 20, 138)], (252, 252, 250)); d.line([p(s * 30, 128), p(s * 150, 136)], fill=(206, 212, 222), width=max(3, int(8 * k)))
    el(0, 62, 48, 42, (232, 130, 116)); el(-14, 48, 15, 11, (255, 214, 200)); [el(s * 132, 66, 46, 32, (244, 150, 130)) for s in (-1, 1)]
    for s in (-1, 1):
        if joie: d.arc([*p(s * 82 - 40, -34), *p(s * 82 + 40, 40)], 200, 340, fill=(30, 22, 24), width=max(5, int(15 * k)))
        else: el(s * 82, -8, 40, 46, (255, 255, 255)); el(s * 78, -4, 19, 23, (40, 92, 150)); el(s * 78, -4, 9, 12, (8, 10, 14)); el(s * 78 - 6, -12, 5, 6, (255, 255, 255))
        pol([(s * 34, -62), (s * 90, -92), (s * 146, -62), (s * 138, -44), (s * 90, -66), (s * 40, -42)], (252, 252, 250))
    d.rounded_rectangle([*p(-236, -150), *p(236, -76)], int(36 * k), fill=BLANC); [d.arc([*p(u - 40, -146), *p(u + 40, -86)], 20, 160, fill=(208, 214, 224), width=max(3, int(8 * k))) for u in (-170, -70, 40, 150)]
def noel_plein(im, x, y, h, bras=0.0, gueule=.12, joie=True, t=0.0):
    """en pied ; bras 0 = mains sur le ventre, 1 = grand coucou"""
    lumiere(d=(-.4, -.8), rim=(220, 236, 255), sh=(22, 18, 44), ks=.6, kr=.55, cast=0); ims, d, _ = calque(0, 0, W, H, 1.0, ROUGE); k = h / 1500; q = lambda u, v: (x + u * k, y + v * k); pol = lambda L, c: d.polygon([q(*a) for a in L], fill=c)
    for s in (-1, 1): d.rounded_rectangle([*q(s * 130 - 95, -330), *q(s * 130 + 95, -60)], int(30 * k), fill=shade_of(ROUGE, .2)); d.rounded_rectangle([*q(s * 140 - 115, -170), *q(s * 140 + 115, 0)], int(46 * k), fill=(34, 30, 34)); d.rounded_rectangle([*q(s * 140 - 118, -200), *q(s * 140 + 118, -140)], int(28 * k), fill=BLANC)
    d.ellipse([*q(-370, -1010), *q(370, -250)], fill=ROUGE); d.ellipse([*q(-250, -960), *q(60, -640)], fill=light_of(ROUGE, .12)); d.rectangle([*q(-46, -960), *q(46, -270)], fill=BLANC); d.rounded_rectangle([*q(-366, -590), *q(366, -490)], int(20 * k), fill=(34, 30, 34)); d.rounded_rectangle([*q(-90, -610), *q(90, -470)], int(18 * k), fill=(240, 190, 60)); d.rounded_rectangle([*q(-52, -576), *q(52, -504)], int(10 * k), fill=(34, 30, 34)); d.rounded_rectangle([*q(-350, -350), *q(350, -262)], int(40 * k), fill=BLANC)
    for s in (-1, 1):
        b = bras if s > 0 else 0; ep, co, ma = (s * 300, -880), lerp((s * 440, -680), (s * 520, -900), b), lerp((s * 210, -540), (s * 560 + 60 * S(t * 11), -1230), b); limb(d, [q(*ep), q(*co), q(*ma)], 170 * k, ROUGE); m = q(*ma); c0 = q(*lerp(co, ma, .74)); r = 104 * k; d.ellipse([c0[0] - r, c0[1] - r, c0[0] + r, c0[1] + r], fill=BLANC); r = 88 * k; d.ellipse([m[0] - r, m[1] - r, m[0] + r, m[1] + r], fill=(46, 110, 62))
    _tete_noel(d, lambda u, v: q(u * 1.12, -1160 + v * 1.12), k, gueule, joie, t); relief(im, ims, 0, 0, h, 1.0)
def noel(t, mode="coucou"):
    n = int(t * 9) % 4; a = {"coucou": (1.0, .16, True), "calme": (0.0, .05, False), "mange": (0.0, 1.0, False)}[mode]
    return F.sprite(("noel", mode, n), lambda im: noel_plein(im, 540, 1650, 1100, a[0], a[1], a[2], n * .19), 1200)
def noel_gros(img, x, y, k, gueule, joie, t, vert=0.0):
    ims, d, _ = calque(0, 0, W, H, 1.0, ROUGE); p = lambda u, v: (x + u * k, y + v * k); d.ellipse([*p(-620, 330), *p(620, 1500)], fill=ROUGE); d.rectangle([*p(-70, 400), *p(70, 1500)], fill=BLANC); _tete_noel(d, p, k, gueule, joie, t, vert); lumiere(d=(-.4, -.8), rim=(214, 255, 226) if vert or gueule > .5 else (220, 236, 255), sh=(22, 18, 44), ks=.6, kr=.55, cast=.4, co=(18, 24)); relief(img, ims, 0, 0, 1000 * k, 1.0)


# ================= les rennes =================
BRUN = (132, 86, 52)
def _tete_renne(d, p, k, g, nez=False, fou=True):       # de face
    pol = lambda L, c: d.polygon([p(*q) for q in L], fill=c); el = lambda u, v, a, b, c: d.ellipse([*p(u - a, v - b), *p(u + a, v + b)], fill=c); dk = shade_of(BRUN, .45)
    for s in (-1, 1):
        for a, b, w in (((s * 70, -190), (s * 170, -400), 44), ((s * 170, -400), (s * 150, -600), 36), ((s * 150, -330), (s * 310, -430), 34), ((s * 310, -430), (s * 350, -590), 28), ((s * 165, -470), (s * 60, -580), 28)): limb(d, [p(*a), p(*b)], w * k, (206, 176, 128))
        pol([(s * 130, -120), (s * 320, -190), (s * 270, -60), (s * 150, -40)], BRUN); pol([(s * 170, -110), (s * 282, -152), (s * 246, -78)], (206, 150, 126))
    pol([(-170, -170), (0, -230), (170, -170), (180, 0), (130, 170), (-130, 170), (-180, 0)], BRUN); pol([(-60, -200), (60, -200), (40, 100), (-40, 100)], light_of(BRUN, .16)); j = 130 * g
    pol([(-120, 210), (120, 210), (92, 300 + j), (-92, 300 + j)], (74, 16, 24)); el(0, 280 + j * .8, 64, 24 + 20 * g, (204, 84, 92)); pol([(-104, 270 + j), (104, 270 + j), (66, 350 + j), (-66, 350 + j)], light_of(BRUN, .2))
    el(0, 160, 158, 100, light_of(BRUN, .26))
    if g > .1:
        for i in range(6): u = -100 + i * 34; pol([(u, 226), (u + 31, 226), (u + 16, 226 + 60 * g)], BLANC); pol([(u + 3, 278 + j), (u + 27, 278 + j), (u + 15, 278 + j - 46 * g)], BLANC)
    if nez: el(0, 110, 72, 60, (240, 30, 30)); el(-22, 90, 20, 15, (255, 190, 180))
    else: el(0, 106, 66, 44, (38, 28, 28)); [el(s * 28, 112, 11, 9, (14, 8, 8)) for s in (-1, 1)]
    for s in (-1, 1): el(s * 92, -52, 50, 50, (255, 250, 220)); el(s * 84, -44, 22, 24, (220, 30, 20) if fou else (20, 14, 14)); el(s * 84, -44, 8, 14, (20, 4, 4)); pol([(s * 26, -84), (s * 160, -138), (s * 164, -106), (s * 34, -48)], dk)
def renne(t, i=0):
    n = (int(t * 14) + i) % 4
    def f(im):
        lumiere(d=(-.4, -.8), rim=(220, 236, 255), sh=(22, 18, 44), ks=.6, kr=.5, cast=0); ims, d, _ = calque(0, 0, W, H, 1.0, BRUN); b = 40 * abs(S(n * math.pi / 2)); y = 900 - b
        for s, ph in ((-1, 0), (1, 2)): lv = 170 * max(0, S((n + ph) * math.pi / 2)); limb(d, [(540 + s * 110, y + 260), (540 + s * 130, y + 480 - lv * .5), (540 + s * 110, 1600 - lv)], 74, shade_of(BRUN, .25)); d.polygon([(540 + s * 110 - 52, 1650 - lv), (540 + s * 110 + 52, 1650 - lv), (540 + s * 110 + 36, 1570 - lv), (540 + s * 110 - 36, 1570 - lv)], fill=(34, 26, 26))
        d.ellipse([340, y - 60, 740, y + 420], fill=BRUN); d.arc([360, y - 40, 720, y + 210], 10, 170, fill=ROUGE, width=52); [d.ellipse([540 + u - 24, y + 172 - abs(u) * .4, 540 + u + 24, y + 220 - abs(u) * .4], fill=(244, 200, 70)) for u in (-110, 0, 110)]
        _tete_renne(d, lambda u, v: (540 + u * .82, y - 40 + v * .82), .82, .75, i == 0); relief(im, ims, 0, 0, 1200, 1.0)
    return F.sprite(("renne", i == 0, n), f, 1200)
def tete_renne(img, x, y, k, a, g, nez=False):
    r = math.radians(a); p = lambda u, v: (x + (u * math.cos(r) - v * S(r)) * k, y + (u * S(r) + v * math.cos(r)) * k); ims, d, _ = calque(0, 0, W, H, 1.0, BRUN); L = [p(*q) for q in ((-190, -200), (190, -200), (330, -900), (-330, -900))]; d.polygon(L, fill=shade_of(BRUN, .15))
    class D:                                             # ellipses penchées : on les trace en polygones
        def __init__(s, d): s.d = d
        def polygon(s, *q, **o): s.d.polygon(*q, **o)
        def line(s, *q, **o): s.d.line(*q, **o)
        def ellipse(s, b, fill=None, **o):
            x0, y0, x1, y1 = b; s.d.ellipse([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=fill)
    class Ptete:
        pass
    q = D(d); vrai = lambda u, v: p(u, v)
    def el(b, fill=None, **o): s0, s1 = b[:2], b[2:]; cx, cy = (s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2; dx, dy = s1[0] - s0[0], s1[1] - s0[1]; A = abs(dx * math.cos(r) + dy * S(r)) / 2; B = abs(-dx * S(r) + dy * math.cos(r)) / 2; d.polygon([(cx + A * math.cos(z) * math.cos(r) - B * S(z) * S(r), cy + A * math.cos(z) * S(r) + B * S(z) * math.cos(r)) for z in np.arange(0, 6.28, .2)], fill=fill)
    q.ellipse = lambda b, fill=None, **o: el([b[0], b[1], b[2], b[3]], fill) if abs(b[2] - b[0]) + abs(b[3] - b[1]) > 0 else None
    HK_limb = globals()["limb"]
    try: globals()["limb"] = lambda dd, pts, w, c: HK_limb(d, pts, w, c); _tete_renne(q, vrai, k, g, nez)
    finally: globals()["limb"] = HK_limb
    lumiere(d=(-.4, -.8), rim=(220, 236, 255), sh=(22, 18, 44), ks=.6, kr=.5, cast=.4, co=(16, 20)); relief(img, ims, 0, 0, 900, 1.0)


# ================= le masque de Doom =================
def masque(img, x, y, k, t, oeil_=1.0):
    ims, d, _ = calque(0, 0, W, H, 1.0, ACIER); p = lambda u, v: (x + u * k, y + v * k); pol = lambda L, c: d.polygon([p(*q) for q in L], fill=c); dk, md, lt = shade_of(ACIER, .72), shade_of(ACIER, .32), light_of(ACIER, .5)
    pol([(-420, 900), (-430, -120), (-300, -400), (0, -520), (300, -400), (430, -120), (420, 900)], CAPE); pol([(-300, 640), (-320, -110), (-220, -320), (0, -400), (220, -320), (320, -110), (300, 640)], shade_of(CAPE, .62)); [pol([(s * 330, -120), (s * 420, -100), (s * 410, 880), (s * 330, 700)], light_of(CAPE, .12)) for s in (-1, 1)]
    pol([(-236, -160), (-190, -290), (0, -340), (190, -290), (236, -160), (232, 130), (170, 330), (70, 400), (-70, 400), (-170, 330), (-232, 130)], ACIER); pol([(-190, -270), (0, -326), (0, -170), (-206, -150)], lt); [d.line([p(s * 226, 40), p(s * 150, 120), p(s * 130, 330)], fill=md, width=int(14 * k)) for s in (-1, 1)]
    for s in (-1, 1): pol([(s * 34, -96), (s * 196, -132), (s * 186, -28), (s * 60, -10)], (10, 12, 12)); pol([(s * 20, -120), (s * 212, -168), (s * 206, -132), (s * 30, -86)], md); [d.ellipse([*p(s * a - 13, b - 13), *p(s * a + 13, b + 13)], fill=md) for a, b in ((196, -220), (204, 80), (150, 290))]
    pol([(-26, -90), (26, -90), (50, 80), (0, 104), (-50, 80)], lt); pol([(6, -90), (26, -90), (50, 80), (6, 100)], md); d.rounded_rectangle([*p(-124, 170), *p(124, 262)], int(16 * k), fill=(14, 16, 16)); [d.rectangle([*p(u - 8, 170), *p(u + 8, 262)], fill=md) for u in (-84, -42, 0, 42, 84)]
    [(d.ellipse([*p(s * 300 - 60, 560), *p(s * 300 + 60, 680)], fill=(236, 190, 70)), d.ellipse([*p(s * 300 - 34, 586), *p(s * 300 + 34, 654)], fill=(180, 130, 40))) for s in (-1, 1)]; _peau_acier(img, ims, 0, 0)
    for s in (-1, 1): X, Y = p(s * 118, -66); lueur(img, X, Y, 190 * k * oeil_, FOUDRE, 1.0); q = 20 * k; ImageDraw.Draw(img).ellipse([X - q * 1.6, Y - q * .7, X + q * 1.6, Y + q * .7], fill=(236, 255, 240))


# ================= plans =================
def v_masque(t, e, u):                   # image 1 : le masque de Doom, la foudre autour
    img = une_fois("fm", lambda: assombrir(flou(bois(Cam(z=0), 1.0), 9), .35)); masque(img, 540, 930, 1.18 + .5 * E(u), t, 1 + .3 * S(t * 30)); [eclair(img, (x, -40), (540 + (x - 540) * .55, 620 + 160 * i), t, 15, n=8, amp=110, seed=i) for i, x in enumerate((60, 1020, 200, 900))]; return secoue(traits(img, t, .5, (160, 255, 190)), t, 20 - 8 * u)
def v_face(t, e, u):                     # au bout de tes gantelets : un petit vieux qui te fait coucou
    k = vite(u, .45, .75); c = marche(Cam(z=.6 + 1.2 * u, y=.35, champ=80 - 34 * k, tangage=-.03), t, .5, .4); img = bois(c, t, [(noel(t), 0, 5.4, 2.0, {"amb": 1.3})]); FF.neige(img, t); P_ = [(540 + s * (395 + 60 * k), 1520 + 200 * k + 12 * S(t * 9 + s)) for s in (-1, 1)]
    for s, p in zip((-1, 1), P_): gant(img, p, (540 + s * 660, 2450), 165, ferme=.15); lueur(img, p[0], p[1] - 210, 260, FOUDRE, .5)
    eclair(img, (P_[0][0], P_[0][1] - 230), (P_[1][0], P_[1][1] - 230), t, 11, amp=80); return secoue(img, t, 6)
def v_foudre(t, e, u):                   # tu lances toute ta foudre sur lui
    c = marche(Cam(z=1.4 + .8 * u, y=.35, champ=70, tangage=-.03), t, .4, 1.0); img = bois(c, t, [(noel(t, "calme"), 0, 5.0, 2.0, {"amb": 1.4})]); FF.neige(img, t); X, Y, zc = proj(c, 0, F.SOL + 1.35, 5.0); kk = vite(u, .06, .2); P_ = [(540 + s * (385 + 10 * S(t * 31 + s)), 1600 - 90 * kk) for s in (-1, 1)]
    for s, p in zip((-1, 1), P_): gant(img, p, (540 + s * 660, 2450), 178, ferme=0)
    if kk > 0:
        for s, p in zip((-1, 1), P_): a = (p[0], p[1] - 240); [eclair(img, a, lerp(a, (X + 40 * j, Y + 30 * j), kk), t, 20 - 6 * abs(j), amp=120, seed=j * 7 + s) for j in (-1, 0, 1)]; lueur(img, *a, 330, FOUDRE, .55)
        lueur(img, X, Y, 470 * kk + 10, FOUDRE, .6)
    return secoue(img, t, 8 + 16 * kk)
def v_biscuit(t, e, u):                  # gros plan : il ouvre la bouche, aspire l'éclair, le croque… et sourit
    img = une_fois("fb", lambda: flou(bois(Cam(z=1.5, y=.3), 1.0), 7)); asp = vite(u, 0, .10) * (1 - vite(u, .44, .52)); m = max(0, u - .52); mach = (abs(S(m * 34)) * .32 if m > 0 and u < .86 else 0); g = max(asp, mach); joie = u > .54; k = 1.22 + .18 * vite(u, 0, .45); y = 900 + (14 * S(m * 68) if 0 < m < .34 else 0); noel_gros(img, 540, y, k, g, joie, t, asp); b = (540, y + (150 + 42 * g) * k)
    if asp > .1:
        for i, s in enumerate((-1, 1, -1, 1)): eclair(img, (540 + s * (430 + 60 * i), 1960), b, t, 26 - 4 * i, amp=150, seed=i * 5); lueur(img, *b, 400 * asp, FOUDRE, .5)
    d = ImageDraw.Draw(img); r = np.random.default_rng(8)
    if m > 0:                                            # miettes d'éclair
        for a, v, z, dt in zip(r.uniform(-2.9, -.2, 30), r.uniform(250, 900, 30), r.uniform(9, 26, 30), r.uniform(0, .26, 30)):
            w = (m - dt) * 1.6
            if 0 < w < .6: X, Y = b[0] + math.cos(a) * v * w, b[1] + S(a) * v * w + 1500 * w * w; d.polygon([(X, Y - z), (X + z * .8, Y), (X + z * .1, Y + z * .9), (X - z * .8, Y + z * .2)], fill=(170, 255, 180)); d.polygon([(X, Y - z * .5), (X + z * .4, Y), (X, Y + z * .4)], fill=(246, 255, 246))
    return secoue(img, t, 16 * asp + 7 * (m > 0))
def v_rennes(t, e, u):                   # ses rennes te chargent
    c = marche(Cam(z=1.0, y=.25, champ=82, tangage=-.02), t, .3, 1.6); z = 10.5 - 8.3 * u ** 1.1; sp = [(renne(t, i), x, z + dz, 2.1, {"amb": 1.35}) for i, (x, dz) in enumerate(((0, 0), (-1.5, 1.3), (1.5, 1.4), (-2.9, 2.7), (2.9, 2.8), (-.8, 3.6), (.9, 3.7)))]; img = bois(c, t, sp); FF.neige(img, t, avance=1.2); X, Y, zc = proj(c, 0, F.SOL + 1.35, z); lueur(img, X, Y + 90 / zc, min(420, 520 / zc), (255, 50, 40), .7); debris(img, (t * 1.6) % .5 + .05, 34, 540, 1300, (214, 226, 244), 1300, 7, 1700, (4, 13))
    for s in (-1, 1): gant(img, (540 + s * 430, 1700 - 160 * vite(u, .5, .85) + 10 * S(t * 25)), (540 + s * 680, 2450), 165, ferme=0)
    return secoue(traits(img, t, .55 * u), t, 8 + 16 * u)
def v_arrache(t, e, u):                  # deux rennes mordent tes bras, tirent… et les arrachent
    T = .46; D = e / u if u > .02 else 1.6; o = max(0, (u - T) * D); q = 1 - math.exp(-4.5 * o); mord = vite(u, 0, .10); tire = vite(u, .11, T); c = marche(Cam(z=3, y=.2, champ=84), t, .3, 1.5); img = bois(c, t, [(noel(t), 0, 8.0, 2.0, {"amb": 1.4})]); FF.neige(img, t); tr = (4 + 13 * tire) * (o <= 0)
    for s in (-1, 1):
        ep = (540 + s * 250, 1760); co = (540 + s * (175 + 45 * tire * (o <= 0)), 1540 - 20 * tire); dep = (s * 130 * q, -330 * q + 60 * S(min(3.14, o * 5))); sec = 26 * S(o * 17) * (o > 0) * math.exp(-o); C = (co[0] + dep[0] + s * 12 * (o > 0), co[1] + dep[1] - 30 * tire * (o <= 0)); mn = (540 + s * (165 + 90 * tire) + dep[0] * 1.3 + tr * S(t * 43 + s) + sec, 1030 - 60 * tire + dep[1] * .8 + tr * S(t * 37))
        ims, d, _ = calque(0, 0, W, H, 1.0, CAPE); limb(d, [(540 + s * 420, 2150), ep, co], 230, CAPE); [d.line([(540 + s * (380 + v), 2100), (co[0] + s * v * .6, co[1] + 20)], fill=shade_of(CAPE, .45), width=12) for v in (-70, 0, 60)]; _peau_acier(img, ims, 0, 0)
        if o > 0:
            d = ImageDraw.Draw(img); r = np.random.default_rng(3 + s); d.polygon([(co[0] + 124 * r.uniform(.82, 1.2) * math.cos(a), co[1] + 84 * r.uniform(.8, 1.25) * S(a)) for a in np.arange(0, 6.28, .33)], fill=ENCRE); d.ellipse([co[0] - 62, co[1] - 36, co[0] + 62, co[1] + 36], fill=(150, 158, 166)); d.ellipse([co[0] - 30, co[1] - 17, co[0] + 30, co[1] + 17], fill=(70, 80, 88))
        if tire > .35 and o < .3: fibres(img, (co[0], co[1] - 14), (C[0], C[1] + 24), .5 * vite(tire, .35, 1) + 2.4 * o, 190, t, 13)
        if o < 1.3: gant(img, mn, C, 122, ferme=.1 if o <= 0 else .5 + .4 * S(o * 14))
        if o > 0: d = ImageDraw.Draw(img); d.ellipse([C[0] - 98, C[1] - 54, C[0] + 98, C[1] + 54], fill=ENCRE); d.ellipse([C[0] - 46, C[1] - 25, C[0] + 46, C[1] + 25], fill=(150, 158, 166)); gicle(img, co[0], co[1], o, -1.57, .9, 34, 900, 5 + s); gicle(img, C[0], C[1], o, 1.57, .6, 20, 420, 11 + s); eclair(img, co, (co[0] + s * 60 * S(t * 40), co[1] - 190), t, 9, amp=60, seed=s)
        w = lerp(C, mn, .55); tete_renne(img, w[0] + s * (150 + 520 * (1 - mord)), w[1] - 70, .74, s * (54 + 9 * S(t * 31) * tire), .62 * (1 - .55 * mord) + .06 * S(t * 40), s < 0)
    if .05 < tire and o < .25: [etincelles(img, 540 + s * 215, 1520, t, 9, 40, 200, s + 2) for s in (-1, 1)]
    if o > .08: eclabousse(img, o - .08, 12, 4)
    if o > 0: img = Image.blend(img, Image.new("RGB", (W, H), (214, 255, 226)), .75 * max(0, 1 - o / .09))
    return secoue(img, t, 6 + 13 * tire * (o <= 0) + 44 * math.exp(-o * 7) * (o > 0))
def v_cta(t, e, u): return v_face(t, e, .95)

SHOTS = {0: [(0, v_masque), (.36, v_face)], 1: [(0, v_foudre), (.42, v_biscuit)], 2: [(0, v_rennes), (.40, v_arrache)]}
DEC, PARLANTS, ICONES, CHOIX_ANIME = {}, (), {}, False
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(14)}
LUTD = [min(255, int(255 * (v / 255) ** .72)) for v in range(256)] * 3
def fond(n): return Image.new("RGB", (W, H))
def plan(i, e, u, t):
    _M.horloge(t); f, el, ul = _M.segment(SHOTS, i, e, u); im = (f or v_cta)(t, el, ul).convert("RGB"); return im.point(LUTD)
