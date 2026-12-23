# SCP-966 en 2D + 3D, 100 % PREMIÈRE PERSONNE : invisible à l'oeil nu, visible seulement dans l'écran d'une caméra infrarouge.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fps_outils import *
from langue import L as TL
F.TL = lambda s: TL({"SECTEUR 106": "SECTEUR 966"}.get(s, s))
H9 = 1.95
def m966(t, v=0, **k): return Z.sprite(Z.scp966, "966", t, v, **k)
ECRAN = (150, 560, 930, 1130)

def infra(img, t, k=1.0):
    """image thermique verte, bruit, lignes"""
    g = ImageOps.colorize(ImageOps.autocontrast(img.convert("L"), cutoff=(1, .2)), (2, 16, 8), (214, 255, 214), (54, 156, 84)); g = Image.blend(g, M.GRAIN[int(t * 24) % 6].resize(g.size), .13)
    d = ImageDraw.Draw(g, "RGBA"); [d.line([(0, y), (g.width, y)], fill=(0, 0, 0, 60), width=2) for y in range(0, g.height, 7)]
    y = int((t * 420) % (g.height + 200)) - 100; d.rectangle([0, y, g.width, y + 60], fill=(200, 255, 210, 20)); return g
def texte_cam(d, t, x0, y0, x1, y1, bat, z=1.0):
    p = police(34 * z)
    if int(t * 2) % 2 == 0: d.ellipse([x0 + 28, y0 + 30, x0 + 54, y0 + 56], fill=(236, 40, 40))
    d.text((x0 + 66, y0 + 22), "REC  IR", font=p, fill=(236, 250, 236)); d.rectangle([x1 - 130, y0 + 28, x1 - 44, y0 + 62], outline=(236, 250, 236), width=4); d.rectangle([x1 - 44, y0 + 38, x1 - 36, y0 + 52], fill=(236, 250, 236))
    if bat > .25 or int(t * 7) % 2: d.rectangle([x1 - 124, y0 + 34, x1 - 124 + 74 * bat, y0 + 56], fill=(236, 250, 236) if bat > .25 else (240, 50, 40))
def double(c, t, sprites, dy=0, bat=.7, allume=1.0):
    """le vrai couloir, vide ; dans l'écran de la caméra, le même couloir… habité"""
    a, f = F._rend(c, t, (), F.RW, F.RH); vide = Image.fromarray(a); ir = vide.copy(); F._colle(ir, c, f, t, sprites)
    img = assombrir(vide.resize((W, H), Image.BICUBIC), .25); x0, y0, x1, y1 = ECRAN
    ims, d, P = calque(0, 300, W, 2800, 1.0, (30, 32, 36)); chaud()
    d.rounded_rectangle([*P(x0 - 46, y0 - 50 + dy), *P(x1 + 46, y1 + 60 + dy)], 40, fill=(34, 36, 41)); d.rounded_rectangle([*P(x0 - 14, y0 - 14 + dy), *P(x1 + 14, y1 + 14 + dy)], 14, fill=(8, 9, 11)); d.text(P(540, y1 + 37 + dy), TL("INFRAROUGE"), font=police(26), fill=(150, 156, 160), anchor="mm"); relief(img, ims, 0, 300, 600, 1.0)
    e = infra(ir.resize((W, H), Image.BICUBIC).crop((x0, y0, x1, y1)), t); e = Image.blend(Image.new("RGB", e.size, (4, 8, 6)), e, allume); texte_cam(ImageDraw.Draw(e), t, 0, 0, x1 - x0, y1 - y0, bat); img.paste(e, (x0, int(y0 + dy))); lueur(img, 540, 850 + dy, 620, (90, 220, 130), .13 * allume)
    for s in (-1, 1): bras(img, (540 + s * 455, 1130 + dy + 6 * S(t * 23 + s)), (540 + s * 640, 2350), 165, .8)
    return img
def plein(c, t, sprites, bat=.4, k=0, txt=True):       # l'oeil collé à la caméra
    g = secoue(infra(F.vue(c, t, sprites), t), t, k)
    if txt: texte_cam(ImageDraw.Draw(g), t, 60, 130, W - 60, H, bat, 1.5)
    return g


# ---- ta chambre, vue depuis ton lit ----
def d_chambre():
    c = Cv(); r = np.random.default_rng(4); c.grad((0, 0, W, 330), (40, 44, 58), (62, 68, 86)); c.r((0, 330, W, 1330), (92, 100, 122))
    for i in range(0, W, 72): c.r((i, 330, i + 34, 1330), (86, 94, 116))
    c.r((0, 322, W, 344), (150, 154, 168)); c.r((0, 1270, W, 1330), (132, 136, 150)); c.r((0, 1330, W, H), (66, 50, 44))
    c.soft(lambda d: d.rectangle([400, 480, 700, 1330], fill=255), 24, (0, 0, 0), .6); c.r((412, 492, 688, 1330), (140, 142, 152)); c.r((434, 514, 668, 1330), (6, 6, 10))
    c.p([(434, 514), (560, 560), (560, 1330), (434, 1330)], (112, 86, 66)); [c.p([(452, a), (544, a + 26), (544, b), (452, b)], (94, 70, 54)) for a, b in ((580, 860), (920, 1260))]; c.e((528, 930, 550, 952), (206, 176, 104))
    c.r((60, 520, 320, 930), (196, 200, 212)); c.grad((80, 540, 300, 910), (36, 52, 96), (96, 122, 176)); c.e((190, 580, 250, 640), (236, 240, 246)); c.r((184, 540, 196, 910), (196, 200, 212)); c.r((80, 716, 300, 728), (196, 200, 212))
    for x0, x1 in ((20, 96), (286, 362)): c.p([(x0, 490), (x1, 490), (x1 + 8, 1080), (x0 - 8, 1080)], (74, 60, 92)); [c.l([(q, 492), (q + 3, 1076)], 5, (54, 42, 70)) for q in range(x0 + 12, x1, 20)]
    c.r((770, 960, 1080, 1330), (104, 74, 54)); [(c.r((790, y, 1080, y + 96), (122, 90, 66)), c.e((900, y + 38, 924, y + 62), (206, 176, 104))) for y in (985, 1100, 1215)]; c.rr((810, 868, 1010, 962), 14, (24, 24, 30)); c.r((826, 884, 994, 946), (10, 8, 10))
    c.rr((800, 520, 980, 740), 6, (70, 52, 40)); c.r((818, 538, 962, 722), (150, 140, 120)); c.p([(818, 722), (880, 620), (962, 722)], (92, 104, 92))
    c.light([(200, 740, 420, 520, (.62, .78, 1.15), 1.0), (300, 1300, 460, 420, (.55, .70, 1.05), .6), (910, 900, 170, 130, (1.2, .30, .22), .7)], (.24, .27, .38)); c.noise(5, 9); return c
def couette(img, t, e):                 # ta couette et tes pieds, devant tout le reste
    o = 10 * S(e * 1.9); ims, d, P = calque(0, 1050, W, H + 60, 1.0, (70, 84, 128)); c = (84, 100, 150)
    L = [(0, 1500)] + [(q, 1470 - 120 * math.exp(-((q - 370) / 95) ** 2) - 130 * math.exp(-((q - 690) / 95) ** 2) + o * .5) for q in range(0, W + 1, 20)] + [(W, H + 60), (0, H + 60)]; d.polygon([P(*p) for p in L], fill=c)
    for q in (120, 260, 372, 540, 690, 830, 980): d.line([P(q + (q - 540) * .75 * v, 1480 + 420 * v + 16 * S(v * 5 + q)) for v in np.linspace(.12, 1, 9)], fill=shade_of(c, .32), width=9, joint="curve"); d.line([P(q + 14 + (q - 540) * .75 * v, 1480 + 420 * v + 16 * S(v * 5 + q)) for v in np.linspace(.12, 1, 9)], fill=light_of(c, .16), width=5, joint="curve")
    lumiere(d=(-.6, -.7), rim=(150, 180, 240), sh=(10, 12, 30), ks=.6, kr=.4, cast=.3); relief(img, ims, 0, 1050, 700, 1.0)
    for s in (-1, 1): bras(img, (540 + s * 330, 1740 + o + 4 * S(t * 31 + s)), (540 + s * 660, 2300), 150, .7)
    return img
def chambre(t, e, monstre=False):
    img = decor("966_chambre", d_chambre)
    if int(e * 2) % 2 == 0 or True: ImageDraw.Draw(img).text((910, 915), "03:17", font=police(52), fill=(255, 70, 52), anchor="mm"); lueur(img, 910, 915, 130, (255, 60, 40), .35)
    if monstre: froid(1.2); Z.scp966(img, 540, 1640, 1180, gueule=1.0, tilt=.16)
    motes(img, t, (0, 300, W, 1400), (150, 176, 220), 70); return couette(img, t, e)
def v_reveil(t, e, u):                  # tes yeux s'ouvrent, tu regardes la fenêtre, puis la porte
    x = 540 - 230 * vite(u, .12, .38) + 420 * vite(u, .5, .72); return paupiere(cam(chambre(t, e), t, 1.5 - .12 * u, (x, 930), 4).copy(), 1 - vite(u, 0, .16) + .55 * pic(u, .45, .05))
def v_pied_lit(t, e, u):                # rien au pied du lit… flash : il est là
    if .58 < u < .82: return secoue(infra(cam(chambre(t, e, True), t, 1.28, (540, 900)), t), t, 26)
    return secoue(coeur(cam(chambre(t, e), t, 1.08 + .2 * vite(u, 0, .5), (540, 930), 3).copy(), t, 2), t, 14 * pic(u, .86, .08))
# ---- plans ----
def v_couloir(t, e, u): return paupiere(torche(F.vue(F.marche(F.Cam(z=.5 + 1.2 * e, lacet=.2 * S(e * 1.7), roulis=5 * S(e * 1.4)), t, .8), t), t), .30 + .42 * max(0, S(e * 2.3)) ** 3)
def v_entre(t, e, u): return secoue(torche(F.vue(F.marche(F.Cam(z=.4 + 1.9 * E(u), lacet=.55 * (1 - vite(u, 0, .4)), roulis=3 * S(e * 5), lampe=1.3), t, 1.6, .8), t, flou_lacet=.3 * pic(u, .18, .15)), t), t, 6)
def v_buee(t, e, u):
    if .56 < u < .70: return plein(F.Cam(z=2.3, champ=60), t, [(m966(0, gueule=1.0, tilt=.2), 0, 4.55, H9)], .5, 30, False)
    k = vite(u, 0, .25); img = F.vue(F.marche(F.Cam(z=2.3, champ=74 - 24 * k, lampe=1.3), t, .1, 1.4), t); b = max(0, S(e * 4.2 + .4)) ** .5
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for i in range(16): q = (i / 16 + e * .35) % 1; r = 40 + 150 * q; x, y = 540 + 190 * q * S(i * 2.4), 800 + 130 * q + 40 * S(i * 1.7); d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=int(255 * b * (1 - q) ** .6))
    img.paste((214, 226, 232), (0, 0), m.filter(ImageFilter.GaussianBlur(38))); return secoue(torche(img, t), t, 18 * pic(u, .1, .1))
def v_montre(t, e, u):                  # ta montre : 03:17
    c = F.marche(F.Cam(z=2.4, tangage=-.42), t, .3, .6); img = flou(F.vue(c, t), 7); chaud(); y = 1080 + 700 * (1 - vite(u, 0, .3)) + 10 * S(t * 3); bras(img, (170, y - 40), (1500, y + 620), 330); ims, d, P = calque(0, 300, W, H, 1.0, (26, 28, 32))
    q = [(430, y - 130), (730, y - 10), (640, y + 250), (330, y + 120)]; d.polygon([P(*p) for p in ((380, y - 330), (560, y - 260), (300, y + 420), (130, y + 330))], fill=(28, 28, 32)); d.rounded_rectangle([*P(180, y - 110), *P(560, y + 170)], 50, fill=(52, 54, 60)); d.rounded_rectangle([*P(212, y - 78), *P(528, y + 138)], 28, fill=(8, 26, 18)); d.text(P(370, y + 14), "03:17", font=police(92), fill=(120, 255, 160), anchor="mm"); d.text(P(370, y + 96), TL("JOUR 5"), font=police(34), fill=(80, 190, 120), anchor="mm"); relief(img, ims, 0, 300, 500, 1.0); lueur(img, 370, y + 20, 260, (90, 230, 140), .3); return paupiere(img, .25 + .5 * vite(u, .7, 1))
def v_vide(t, e, u):                    # tu balaies à gauche, à droite : personne
    l = -.9 * vite(u, .05, .3) + 1.7 * vite(u, .5, .75); return torche(F.vue(F.marche(F.Cam(z=3.0 + .6 * e, lacet=l), t, .6, .5), t, flou_lacet=.3 * (pic(u, .17, .1) + pic(u, .62, .1))), t)
def griffures(img, t, k):               # quatre entailles s'ouvrent toutes seules dans le sol
    d = ImageDraw.Draw(img)
    for j in range(2):
        q = cl(k * 2 - j); 
        for i in range(4):
            if q > 0: x0, y0 = 300 + j * 230 + i * 62, 700 + j * 260; x1, y1 = x0 + (90 - i * 22) * q, y0 + 420 * q; L = [lerp((x0, y0), (x1, y1), v) for v in np.linspace(0, 1, 9)]; L = [(x + 3 * S(n * 1.3 + i), y) for n, (x, y) in enumerate(L)]; d.line(L, fill=(150, 146, 128), width=26, joint="curve"); d.line(L, fill=(12, 10, 10), width=15, joint="curve")
    return img
def v_griffes(t, e, u):
    c = F.marche(F.Cam(z=2.6, tangage=-.95, lampe=1.5), t, .1, 1.0); img = griffures(F.vue(c, t), t, vite(u, .05, .85)); r = np.random.default_rng(int(t * 20)); d = ImageDraw.Draw(img); k = vite(u, .05, .85)
    for _ in range(12): x, y = 420 + 230 * (k > .5) + r.uniform(-140, 180), 700 + 520 * ((k * 2) % 1) + r.uniform(-60, 60); d.line([(x, y), (x + r.uniform(-50, 50), y - r.uniform(10, 70))], fill=(255, 220, 150), width=4)
    return secoue(torche(img, t, 260), t, 10 + 10 * abs(S(t * 13)))
def v_recule_sol(t, e, u): return secoue(torche(F.vue(F.marche(F.Cam(z=4.0 - 2.4 * E(u), tangage=-.45 + .4 * vite(u, .2, .6), champ=74 + 12 * u), t, 1.8, 1.4), t, flou_avant=.15), t), t, 9)
def v_leve_cam(t, e, u): return double(F.marche(F.Cam(z=2.0), t, .1, .8), t, [], 1500 * (1 - vite(u, 0, .4)), .7, vite(u, .55, .75) * (.7 + .3 * S(t * 60) if u < .75 else 1))
def v_devant(t, e, u):                  # LE plan : dans l'écran, il est là ; en vrai, rien
    k = vite(u, .35, .5); return secoue(double(F.marche(F.Cam(z=2.0, lacet=-.32 * (1 - vite(u, 0, .35))), t, .15, 1.0 + k), t, [(m966(t, gueule=.8 if u > .5 else .1, tilt=.25 * k), 0, 5.2 - .3 * k, H9)]), t, 26 * pic(u, .42, .12))
def v_baisse(t, e, u):                  # tu baisses la caméra : le couloir est vide
    return (double(F.marche(F.Cam(z=2.0), t, .1, 1.4), t, [(m966(t, gueule=.8), 0, 4.6, H9)], 1500 * vite(u, .1, .45))) if u < .45 else torche(F.vue(F.marche(F.Cam(z=2.0, lacet=.25 * S(e * 6)), t, .1, 1.6), t), t)
def portrait():
    z = Image.new("RGB", (W, H), (70, 74, 70)); froid(); Z.scp966(z, 540, 3500, 2900, gueule=.6); return z.crop((180, 420, 900, 1290)).resize((430, 520), Image.LANCZOS)
def v_dossier(t, e, u):
    img = assombrir(flou(une_fois("dos", lambda: F.vue(F.Cam(z=2.0, tangage=-.3), 1.0)), 9), .3); chaud(); y = 900 * (1 - vite(e, 0, .35)) + 8 * S(t * 3); ims, d, P = calque(60, 100, 1020, 1900, 1.0); q = lambda pts, c: d.polygon([P(a, b + y) for a, b in pts], fill=c); tx = lambda yy, s, z, c=(40, 34, 32): d.text(P(545, yy + y), s, font=police(z), fill=c, anchor="mm")
    q([(160, 420), (920, 400), (942, 1500), (180, 1530)], (196, 158, 96)); q([(206, 470), (880, 454), (896, 1460), (222, 1480)], (236, 230, 212)); tx(550, TL("FONDATION SCP"), 40); tx(655, "SCP-966", 106, (150, 30, 26)); tx(755, TL("VOLEUR DE SOMMEIL"), 42); ph = ImageOps.colorize(une_fois("p966", portrait).convert("L"), (4, 12, 8), (220, 250, 222)); ims.paste(ph, tuple(int(v) for v in P(330, 805 + y))); tx(1390, TL("INVISIBLE"), 62, (150, 30, 26)); relief(img, ims, 60, 100, 900, 1.0)
    for s in (-1, 1): bras(img, (540 + s * 440, 1500 + y), (540 + s * 640, 2400), 150)
    return cam(img, t, 1.0 + .35 * vite(u, .45, .62), (545, 1080))
def v_sommeil(t, e, u):                 # il te regarde lutter : tes paupières tombent
    k = max(0, S(e * 3.0)) ** 2; return paupiere(double(F.marche(F.Cam(z=2.0, roulis=0, tangage=-.10 * k), t, .1, .6), t, [(m966(t, gueule=.3, tilt=.4), 0, 4.6 - 1.0 * u, H9)], 90 * k, .45), .15 + .55 * k)
def v_gros(t, e, u): return (plein(F.marche(F.Cam(z=2.0, y=.12, champ=52), t, .1, 1.2), t, [(m966(t, gueule=round(.2 + .8 * E(u), 1), tilt=.3 * S(e * 2)), 0, 3.6 - .5 * u, H9)], k=5))
def v_trois(t, e, u, txt=True):                   # l'oeil collé : trois silhouettes avancent
    c = F.marche(F.Cam(z=3.2 - 1.6 * E(u), lacet=.10 * S(e * 3)), t, 1.3, 1.4); return (plein(c, t, [(m966(t, 6, gueule=.6), 0, 7.6 - 2.0 * u, H9), (m966(t + .4, 6, gueule=.6), -1.0, 9.4 - 2.4 * u, H9), (m966(t + .8, 6, gueule=.6), 1.0, 11.0 - 2.6 * u, H9)], .2, 7, txt))
def v_bond(t, e, u):                    # il bondit, puis l'écran meurt
    if u > .66: return assombrir(Image.new("RGB", (W, H), (3, 5, 4)), 0)
    k = vite(u, 0, .6) ** 1.6; return (plein(F.marche(F.Cam(z=2.0, tangage=.10 * k, champ=74 + 16 * k), t, .4, 2.5), t, [(m966(t, aL=(100, 150), aR=(100, 150), gueule=1.0), 0, 6.4 - 4.35 * k, H9)], .08, 12 + 36 * k))
def v_noir(t, e, u):                    # noir : tu tapes sur la caméra, sa buée arrive sur ton cou
    img = Image.new("RGB", (W, H), (5, 7, 9)); froid(.7); j = 60 * max(0, S(e * 11)); [bras(img, (540 + s * 260, 1180 + j * (s > 0)), (540 + s * 600, 2400), 170, .7) for s in (-1, 1)]; img = assombrir(img, .74); fog(img, 640 + 60 * S(e * 2), t, 160, .55 * max(0, S(e * 2.6)), (150, 160, 170)); return coeur(img, t, 2.4)
def v_souffle(t, e, u):                 # flash : il est contre toi
    k = u > .62; img = F.vue(F.marche(F.Cam(z=2.0, tangage=.16, lampe=1.5), t, .1, 2.0), t) if k else v_noir(t, e, u)
    if k: froid(1.3); Z.scp966(img, 540, 2850, 2300, aL=(60, 150), aR=(60, 150), gueule=.9, tilt=.12 * S(t * 9)); img = infra(img, t)
    return secoue(img, t, 40 * pic(u, .66, .1))
def v_A(t, e, u): img = F.vue(F.marche(F.Cam(z=2 + 8 * u, fond=15, champ=90), t, 2.2, .6), t, flou_avant=.4); mains_course(img, t); return secoue(img, t, 8)
def v_B(t, e, u): return paupiere(double(F.marche(F.Cam(z=2.0), t, .05, .8), t, [(m966(t, 4, gueule=.3), -1.1 + 2.0 * u, 4.6, H9)], 0, .1), .35)
def v_dec(t, e, u): return coeur(double(F.marche(F.Cam(z=2.0), t, .05, 1.4), t, [(m966(t, 4, gueule=.8), 0, 7.4 - 3.4 * u, H9)], 60, .08), t, 1 + 2 * u)
def v_fin(t, e, u): return v_trois(t, e, u * .8, False)

SHOTS = {0: [(0, v_reveil)], 1: [(0, v_pied_lit)], 12: [(0, v_entre), (.55, v_vide)], 2: [(0, v_griffes), (.62, v_recule_sol)], 3: [(0, v_leve_cam)], 4: [(0, v_devant)], 5: [(0, v_dossier), (.68, v_baisse)],
         6: [(0, v_montre), (.42, v_gros)], 7: [(0, v_trois)], 8: [(0, v_bond)], 9: [(0, v_noir), (.45, v_souffle)], 10: [(0, v_A), (.27, v_B), (.50, v_dec)], 11: [(0, v_fin)]}
DEC = {"chambre": 1}
def fond(n): return decor("966_chambre", d_chambre)
PLAN_CHOIX, CHOIX_ANIME, PARLANTS, CAMERA = 10, True, (), {}
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(13)}
ICONES = {"A": (10, .12), "B": (10, .38)}
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); return (f or v_trois)(t, el, ul).convert("RGB")