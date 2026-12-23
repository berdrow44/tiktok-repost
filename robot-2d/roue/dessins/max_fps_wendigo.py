# LE WENDIGO en 2D + 3D, 100 % PREMIÈRE PERSONNE : forêt enneigée en vraie 3D (fps_foret).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fps_outils import *
import fps_foret as G
Cam, marche, vue, neige = F.Cam, F.marche, G.vue, G.neige
HW = 3.0
def wen(t, v=0, **k): return Z.sprite(Z.wendigo, "wen", t, v, 1080, **k)
def lune(k=1.0): lumiere(d=(-.4, -.8), rim=(176, 200, 255), sh=(8, 10, 26), ks=.70, kr=.42 * k, cast=.30, co=(10, 16))
def tor(img, t, rec=0): lune(); g = img.copy(); lampe_main(g, t, 540 + 30 * S(t * 7.3), 960 + rec * .7); m = Image.new('L', (1, H)); m.putdata([int(255 * (.5 + .5 * cl((y - 1380) / 190))) for y in range(H)]); img.paste(g, (0, 0), m.resize((W, H))); return img
PAS = [((-1) ** i * .16, 2.6 + i * .62) for i in range(8)]
def d_cabane():
    im = Image.new("RGBA", (1300, 900), (40, 30, 26, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    for i in range(11): y = 330 + i * 48; d.rounded_rectangle([150, y, 1150, y + 46], 20, fill=jit((78, 56, 42), r, 10) + (255,)); d.line([(160, y + 44), (1140, y + 44)], fill=(30, 20, 18, 255), width=6); d.ellipse([128, y, 174, y + 46], fill=(120, 92, 66, 255)); d.ellipse([1126, y, 1172, y + 46], fill=(120, 92, 66, 255))
    d.polygon([(60, 350), (650, 40), (1240, 350)], fill=(64, 46, 38, 255)); d.polygon([(30, 360), (650, 20), (1270, 360), (1230, 372), (650, 96), (70, 372)], fill=(214, 224, 240, 255)); d.rectangle([540, 470, 760, 860], fill=(46, 32, 26, 255)); [d.line([(x, 474), (x, 858)], fill=(28, 18, 16, 255), width=5) for x in (595, 650, 705)]; d.ellipse([726, 660, 746, 680], fill=(190, 160, 90, 255))
    for x in (250, 860): d.rectangle([x, 500, x + 190, 680], fill=(255, 196, 96, 255)); d.line([(x + 95, 500), (x + 95, 680)], fill=(50, 34, 26, 255), width=10); d.line([(x, 590), (x + 190, 590)], fill=(50, 34, 26, 255), width=10); d.rectangle([x - 8, 492, x + 198, 688], outline=(50, 34, 26, 255), width=14)
    im.info.update(hauteur=850, axe=650, pieds=858); return im
_cab = []
def cabane():
    if not _cab: _cab.append(d_cabane())
    return _cab[0]
def d_dedans():                         # intérieur : la porte en planches, la fenêtre givrée
    c = Cv(); r = np.random.default_rng(6)
    for i in range(17): wood(c, 0, i * 114, W, i * 114 + 110, (104, 74, 52), seed=i)
    c.soft(lambda d: d.rectangle([215, 330, 865, 1920], fill=255), 26, (0, 0, 0), .7); c.r((235, 350, 845, 1920), (50, 34, 26))
    for i in range(5): wood(c, 255 + i * 116, 372, 255 + i * 116 + 110, 1920, (126, 90, 60), True, seed=30 + i)
    for y in (560, 1420): c.r((255, y, 825, y + 70), (92, 62, 42)); [c.e((x, y + 24, x + 20, y + 44), (44, 40, 40)) for x in (290, 420, 540, 660, 780)]
    c.rr((730, 1010, 800, 1160), 16, (60, 56, 54)); c.e((742, 1050, 788, 1096), (170, 150, 100))
    c.light([(200, 1500, 800, 900, (1, .66, .34), 1.0), (540, 900, 500, 700, (.5, .6, .9), .25)], (.16, .14, .18)); c.noise(5, 4); return c
def d_lit():                            # accroupi : sous le lit
    c = Cv(); [wood(c, 0, y, W, y + 100, (96, 68, 48), seed=y) for y in range(0, 1000, 104)]; floor_persp(c, 1000, 1920, 540, 5); c.r((40, 420, 1040, 640), (120, 48, 44)); [c.p([(40 + i * 125, 620), (165 + i * 125, 620), (150 + i * 125, 700 + 26 * (i % 2)), (60 + i * 125, 716)], jit((132, 54, 48), np.random.default_rng(i), 12)) for i in range(8)]
    c.r((60, 690, 1020, 1180), (7, 6, 8)); [c.r((x, 640, x + 56, 1230), (70, 46, 32)) for x in (40, 984)]; c.light([(540, 1300, 620, 640, (1, .76, .46), 1.0)], (.12, .11, .15)); c.noise(5, 7); return c
DEC = {"dedans": d_dedans, "lit": d_lit}
def dec(n): return decor("wendigo_" + n, DEC[n])
fond = dec

def v_marche(t, e, u): return neige(tor(vue(marche(Cam(z=-4 + 1.3 * e, lacet=.22 * S(e * 1.9), lampe=1.2), t, 1.0), t), t), t)
def v_lune(t, e, u): return neige(vue(marche(Cam(z=-1 + .7 * e, lacet=.55 - .25 * u, tangage=.40 - .28 * E(u), lampe=.8), t, .6), t), t)
def v_souffle(t, e, u):                 # tu mets tes mains autour de ta bouche, ta buée
    img = vue(marche(Cam(z=1.0, lacet=-.4 + .8 * E(u), lampe=.9), t, .3), t); lune(); [bras(img, (540 + s * (330 - 90 * vite(u, 0, .3)), 1480), (540 + s * 600, 2400), 165) for s in (-1, 1)]; fog(img, 900, t, 200, .5 * max(0, S(e * 3)), (200, 214, 236)); return neige(img, t)
def v_pas(t, e, u): return neige(tor(vue(marche(Cam(z=.2 + 1.5 * e, tangage=-.62, lampe=1.5), t, .8), t, traces=PAS), t, 200), t)
def v_stop(t, e, u):                    # les traces s'arrêtent net : tu relèves la tête
    return neige(tor(vue(marche(Cam(z=5.0, tangage=-.60 + .62 * vite(u, .45, .75), lacet=.5 * vite(u, .6, .95), lampe=1.4), t, .15, .8), t, traces=PAS), t, 160), t)
def v_retourne(t, e, u): k = vite(u, .25, .5); return secoue(neige(tor(vue(marche(Cam(z=6.0, lacet=math.pi * k, lampe=1.3), t, .1, 1.2), t, flou_lacet=.9 * pic(u, .37, .11)), t), t), t, 16 * pic(u, .5, .1))
def v_bois(t, e, u):                    # entre les troncs, deux points de lumière… et des bois
    k = vite(u, .30, .42); c = marche(Cam(z=6.0, lacet=math.pi, champ=74 - 34 * vite(u, .5, .62), tangage=.05, lampe=.5 + .5 * k), t, .1, 1.2); return secoue(neige(vue(c, t, [(wen(t, tilt=.3 * vite(u, .6, .9)), .5 - .5 * u, -2.6, HW, {"amb": .5 + .8 * k})]), t), t, 6 + 14 * pic(u, .56, .1))
def portrait():
    z = Image.new("RGB", (W, H), (178, 160, 126)); lune(); Z.wendigo(z, 540, 2700, 2050, gueule=.6); return z.crop((90, 120, 990, 1300)).resize((560, 734), Image.LANCZOS)
def v_carnet(t, e, u):                  # le carnet de ton frère : un dessin griffonné
    img = assombrir(flou(une_fois("bg", lambda: vue(Cam(z=6.0, tangage=-.35), 1.0)), 8), .25); lune(); y = 900 * (1 - vite(e, 0, .35)) + 8 * S(t * 3); ims, d, P = calque(40, 100, 1040, 1900, 1.0); d.rounded_rectangle([*P(150, 420 + y), *P(930, 1530 + y)], 26, fill=(74, 46, 34)); d.rectangle([*P(182, 446 + y), *P(902, 1500 + y)], fill=(226, 212, 178)); [d.line([P(182, yy + y), P(902, yy + y)], fill=(188, 178, 160), width=2) for yy in range(520, 1500, 52)]
    im = ImageOps.colorize(une_fois("pw", portrait).convert("L").filter(ImageFilter.CONTOUR).filter(ImageFilter.GaussianBlur(.8)), (44, 30, 28), (226, 212, 178)); ims.paste(im, tuple(int(v) for v in P(262, 600 + y))); d.text(P(542, 530 + y), "WENDIGO", font=police(96), fill=(128, 26, 22), anchor="mm"); d.text(P(542, 1410 + y), __import__("langue").L("IL A TOUJOURS FAIM"), font=police(50), fill=(60, 40, 36), anchor="mm"); relief(img, ims, 40, 100, 900, 1.0)
    [bras(img, (540 + s * 440, 1500 + y), (540 + s * 640, 2400), 150) for s in (-1, 1)]; return neige(cam(img, t, 1.0 + .4 * vite(u, .5, .68), (542, 800)), t)
def v_leve(t, e, u):                    # il se redresse : tu dois lever la tête
    k = E(u); return secoue(neige(vue(marche(Cam(z=6.0, lacet=math.pi, tangage=.05 + .26 * k, lampe=1.4, champ=80), t, .2, 1.8), t, [(wen(t, aL=(40, 20), aR=(40, 20), gueule=round(.2 + .6 * k, 1)), 0, 2.4 + .3 * k, HW * (.62 + .38 * k))]), t), t, 6 + 14 * k)
def v_cri(t, e, u): k = E(u); return secoue(rouge(neige(vue(marche(Cam(z=6.0, lacet=math.pi, tangage=.34, lampe=1.5, champ=78), t, .2, 2.4), t, [(wen(t, aL=(62, 130), aR=(62, 130), gueule=1.0), 0, 3.3 + .7 * k, HW)]), t), .5 * k), t, 26)
def v_course(t, e, u):                  # demi-tour, sprint
    k = vite(u, 0, .2); img = vue(marche(Cam(z=6 + 7.5 * max(0, e - .2), lacet=math.pi * (1 - k), champ=78 + 14 * k, lampe=1.2), t, 2.2, .8), t, [(cabane(), 0, 34, 4.2, {"amb": 1.3})], flou_lacet=-.6 * pic(u, .1, .1), flou_avant=.4 * (u > .22), sans=(0, 34, 5)); mains_course(img, t); return secoue(neige(img, t, avance=1), t, 9)
def v_derriere(t, e, u):                # coup d'oeil en arrière : il galope
    img = vue(marche(Cam(z=20 + 5 * e, lacet=math.pi + .1 * S(e * 5), champ=84, lampe=1.4), t, 2.2, 1.2), t, [(wen(t, 15, aL=(70, 110), aR=(70, 110), gueule=.9), .3 * S(t * 5), 20 + 5 * e - 7.5 + 4.2 * E(u), HW)], flou_avant=-.12); return secoue(neige(img, t, avance=.6), t, 16)
def v_cabane(t, e, u): img = vue(marche(Cam(z=25.5 + 7 * u, champ=84, lampe=1.2), t, 2.2, .8), t, [(cabane(), 0, 34, 4.2, {"amb": 1.4})], flou_avant=.3, sans=(0, 34, 5)); mains_course(img, t); return secoue(neige(img, t, avance=1), t, 9)
def v_claque(t, e, u):                  # tu claques la porte et tu pousses le verrou ; elle tremble
    k = vite(u, 0, .18); j = sum(pic(u, a, .05) for a in (.5, .66, .82)); img = dec("dedans"); d = ImageDraw.Draw(img)
    if k < 1: g = vue(Cam(z=24, lacet=math.pi), t).crop((0, 300, int(610 * (1 - k)) + 2, 1870)); img.paste(g, (235, 350)); d.rectangle([235 + g.width, 350, 255 + g.width, H], fill=(40, 26, 20))
    img = cam(img, t, 1.1 + .04 * j, (540, 1000), 30 * j + 20 * pic(u, .2, .06)).copy(); chaud(); [bras(img, (540 + s * 200 + 6 * S(t * 37), 1120 - 60 * k + 26 * j), (540 + s * 560, 2350), 170) for s in (-1, 1)]
    rd = np.random.default_rng(8); d = ImageDraw.Draw(img, "RGBA"); [d.ellipse([x, y, x + q, y + q], fill=(210, 190, 160, 130)) for x, y, q in ((rd.uniform(100, 980), (rd.uniform(0, 1900) + e * 700) % 1900, rd.uniform(3, 9)) for _ in range(int(40 * min(1, u * 2))))]; return img
def v_silence(t, e, u):                 # l'oeil à la fente des planches : le sien, de l'autre côté
    img = Image.new("RGB", (W, H), (14, 9, 8)); k = vite(u, .55, .7); g = vue(marche(Cam(z=24, lacet=math.pi, lampe=.7, champ=60), t, .05, .8), t)
    if k > 0: lune(1.4); Z.wendigo(g, 540, 2500 + 260 * (1 - k), 1800, gueule=.5, tilt=.15 * S(t * 2))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(330, 0), (720, 0), (780, H), (300, H)], fill=255); img.paste(neige(g, t), (0, 0), m.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(img, "RGBA"); [d.line([(x, 0), (x + 20 * S(x), H)], fill=(48, 32, 24, 150), width=5) for x in (60, 140, 230, 860, 930, 1010)]; return secoue(coeur(img, t, 2), t, 22 * pic(u, .62, .08))
def v_lit(t, e, u):                     # tu te baisses : ton frère est sous le lit, un doigt sur la bouche
    img = dec("lit"); lumiere(d=(0, .7), rim=(255, 206, 140), sh=(20, 10, 8), ks=.72, kr=.4, cast=.2); k = vite(u, .15, .5); g = img.copy(); perso(g, 560, 1770, 1000, 'pull', expr="peur", shirt=(70, 92, 66), look=(0, -.04), aL=(30, 160), aR=(8, 4), hair=(92, 60, 40)); box = (100, 696, 980, 1176); f = Image.blend(img.crop(box), g.crop(box), k); img.paste(f, box[:2])
    img = cam(img, t, 1.0 + .45 * E(u), (550, 960), 3).copy(); return coeur(img, t, 2.2)
def v_A(t, e, u): img = cam(dec("dedans"), t, 1.15 + .25 * u, (640, 1060), 3).copy(); chaud(); bras(img, (760, 1240 - 90 * E(u)), (1050, 2350), 180, .8); return img
def v_B(t, e, u):                       # sous le lit : ses sabots passent
    img = Image.new("RGB", (W, H), (8, 6, 7)); g = cam(dec("lit"), t, 1.5, (540, 1500)).copy(); lune(); x = 1150 - 900 * u
    for s in (0, 1): q = max(0, S(t * 5 + s * 3.14)); Xs = x + s * 210; ims, d, P = calque(0, 0, W, H, 1.0, (30, 24, 24)); limb(d, [P(Xs, 200), P(Xs - 30, 700 - 90 * q)], 84, (52, 44, 44)); limb(d, [P(Xs - 30, 700 - 90 * q), P(Xs, 1080 - 90 * q)], 56, (52, 44, 44)); d.polygon([P(Xs - 40, 1060 - 90 * q), P(Xs + 40, 1060 - 90 * q), P(Xs + 66, 1170 - 90 * q), P(Xs - 66, 1170 - 90 * q)], fill=(20, 16, 16)); relief(g, ims, 0, 0, 900, 1.0)
    img.paste(g.crop((0, 560, W, 1300)), (0, 700)); return secoue(coeur(img, t, 2), t, 6)
def v_dec(t, e, u): return secoue(coeur(v_silence(t, e, .7 + .3 * u), t, 1 + 2 * u), t, 5)
def v_fin(t, e, u): return v_cri(t, e, u * .7)

SHOTS = {0: [(0, v_marche), (.5, v_lune)], 1: [(0, v_souffle), (.5, v_pas)], 2: [(0, v_stop)], 3: [(0, v_retourne)], 4: [(0, v_bois)], 5: [(0, v_carnet)], 6: [(0, v_leve), (.58, v_cri)],
         7: [(0, v_course), (.42, v_derriere), (.72, v_cabane)], 8: [(0, v_claque), (.55, v_silence)], 9: [(0, v_lit)], 10: [(0, v_A), (.27, v_B), (.50, v_dec)], 11: [(0, v_fin)]}
PLAN_CHOIX, CHOIX_ANIME, PARLANTS = 10, True, ()
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(12)}
ICONES = {"A": (10, .12), "B": (10, .38)}
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); return (f or v_marche)(t, el, ul).convert("RGB")