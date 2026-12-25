# « Et si un loup-garou s'invitait au réveillon du roi ? » Une seule idée : tu veux LA dinde du roi, rien ne t'arrête… jusqu'à ce que la lune se cache.
# Reprend les gestes validés de SCP-096 (mains, poings, éclats en vraie 3D, bulles) ; château, chevaliers et pattes neufs.
# Chevaliers = poupées de dessin animé en armure : joints gris, jamais d'organe ni d'os, encre noire à peine.
import importlib.util, math, os, sys
ICI_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI_); sys.path.insert(0, os.path.dirname(ICI_))
def _charger(nom):
    s = importlib.util.spec_from_file_location("glg_" + nom, os.path.join(ICI_, nom + ".py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m); return m
D = _charger("max_peau_scp096_3d"); C_ = D.C_; B = C_.B
globals().update({k: v for k, v in vars(D).items() if not k.startswith("__")})

langue.DE.update({"À L'AIDE !": "HILFE!", "PITIÉ !": "BITTE NICHT!", "GARDES !": "WACHEN!", "MA DINDE !": "MEIN BRATEN!", "TENEZ BON !": "HALTET STAND!", "TIREZ !": "SCHIESST!",
                  "FERMEZ LA PORTE !": "TOR ZU!", "NON ! NON !": "NEIN! NEIN!", "C'EST UN HOMME ?!": "EIN MENSCH?!", "IL ARRIVE !": "ER KOMMT!", "QUI ES-TU ?!": "WER BIST DU?!", "MA JAMBE !": "MEIN BEIN!"})

# ================= tes pattes : les mains du modèle, en fourrure =================
FUR = (112, 78, 52); B.OS = FUR
_griffe0 = B.griffe
def touffes(img, a, b, gros, seed=4, n=46):
    d = ImageDraw.Draw(img); r = np.random.default_rng(seed); ax, ay = b[0] - a[0], b[1] - a[1]; L = math.hypot(ax, ay) + 1; ax, ay = ax / L, ay / L; nx, ny = -ay, ax
    for i in range(n):
        v = r.uniform(.04, .92); s = 1 if i % 2 else -1; e = gros * (.44 - .12 * v); x, y = a[0] + (b[0] - a[0]) * v + nx * s * e, a[1] + (b[1] - a[1]) * v + ny * s * e; l = gros * r.uniform(.18, .34)
        d.polygon([(x - ax * l * .5, y - ay * l * .5), (x + ax * l * .5, y + ay * l * .5), (x + nx * s * l * .7 - ax * l * .8, y + ny * s * l * .7 - ay * l * .8)], fill=jit((92, 62, 42), r, 16))
def griffe(img, main, coude, gros=140, doigts=2.2, rouges=0.0):
    touffes(img, coude, main, gros * 1.15); _griffe0(img, main, coude, gros * 1.08, doigts * .88)
def patte(img, c, axe, ep, coude, gros, k=1.0):          # la patte qui se referme sur quelqu'un
    poing(img, c, axe, ep, coude, gros, k, "fond"); poing(img, c, axe, ep, coude, gros, k, "avant")

# ================= la grande salle du château, en vraie 3D =================
def _chateau():
    s = importlib.util.spec_from_file_location("fps3d_chateau", os.path.join(os.path.dirname(ICI_), "fps3d.py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m
    exec(compile(open(s.origin, encoding="utf-8").read().replace("np.abs(px) < .6", "np.abs(px) < 0"), s.origin, "exec"), m.__dict__)
    r = np.random.default_rng(6); c = Cv(1024, 800); c.r((0, 0, 1024, 800), (50, 44, 46))
    for j, y in enumerate(range(0, 800, 100)):
        for x in range(-128 * (j % 2), 1024, 256): k = jit((128, 116, 108), r, 12); c.rr((x + 5, y + 5, x + 250, y + 95), 10, k); c.l([(x + 14, y + 14), (x + 236, y + 14)], 5, light_of(k, .3))
    for x, col in ((150, (168, 34, 40)), (662, (30, 104, 62))):
        c.r((x - 12, 96, x + 204, 116), (196, 158, 70)); c.p([(x, 112), (x + 192, 112), (x + 192, 520), (x + 96, 450), (x, 520)], col); c.p([(x + 40, 280), (x + 56, 210), (x + 76, 260), (x + 96, 190), (x + 116, 260), (x + 136, 210), (x + 152, 280)], (232, 190, 70)); c.r((x + 40, 290, x + 152, 320), (232, 190, 70))
    for x in (470, 980): c.r((x - 14, 300, x + 14, 430), (72, 46, 28)); c.p([(x - 34, 300), (x - 10, 200), (x, 250), (x + 16, 180), (x + 34, 300)], (255, 150, 40)); c.p([(x - 16, 300), (x, 236), (x + 18, 300)], (255, 226, 110))
    for x in range(0, 1024, 64): c.e((x, 40 + 26 * math.sin(x * .05), x + 76, 92 + 26 * math.sin(x * .05)), (38, 92, 52))
    for x in range(30, 1024, 128): c.e((x, 62, x + 22, 84), (220, 40, 44))
    c.noise(5, 7); mur = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (60, 54, 52))
    for i in range(4):
        for j in range(4): c.rr((i * 256 + 6, j * 256 + 6, i * 256 + 250, j * 256 + 250), 14, jit((112, 102, 94), r, 14))
    c.r((200, 0, 690, 1024), (138, 24, 34)); c.r((214, 0, 240, 1024), (206, 164, 66)); c.r((650, 0, 676, 1024), (206, 164, 66)); c.noise(6, 8); sol = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (46, 30, 22))
    for y in range(0, 1024, 256): c.r((0, y, 1024, y + 70), (96, 62, 38)); c.r((0, y, 1024, y + 16), (134, 92, 56))
    c.noise(5, 9); plaf = np.asarray(c.out())
    c = Cv(870, 800); c.r((0, 0, 870, 800), (92, 82, 80))
    for j, y in enumerate(range(0, 800, 90)):
        for x in range(-100 * (j % 2), 870, 200): c.rr((x + 4, y + 4, x + 196, y + 86), 8, jit((108, 96, 92), r, 10))
    for x0 in (60, 600):
        c.rr((x0, 90, x0 + 210, 480), 105, (60, 48, 40)); c.rr((x0 + 16, 106, x0 + 194, 464), 90, (34, 48, 100)); c.e((x0 + 70, 150, x0 + 150, 230), (246, 240, 204)); c.r((x0 + 100, 106, x0 + 112, 464), (60, 48, 40)); c.r((x0 + 16, 300, x0 + 194, 312), (60, 48, 40))
        for q in range(40): a, b = r.uniform(x0 + 30, x0 + 180), r.uniform(120, 450); c.e((a, b, a + 7, b + 7), (236, 240, 250))
    for i in range(5): w, y = 64 + i * 30, 230 + i * 92; c.p([(435 - w, y + 130), (435, y - 40), (435 + w, y + 130)], (30, 96 + i * 6, 54)); [c.e((x, y + 82, x + 24, y + 106), col) for x, col in ((435 - w * .5, (226, 40, 44)), (435 + w * .34, (240, 196, 60)))]
    c.p([(410, 150), (435, 100), (460, 150), (415, 120), (455, 120)], (255, 220, 90)); c.r((405, 720, 465, 800), (90, 60, 34)); c.noise(5, 3)
    m._TX.update(mur=mur, sol=sol, plaf=plaf, fond=np.asarray(c.out()), bruit=D.C_.B._bruit() if hasattr(D.C_.B, "_bruit") else np.zeros((256, 256), np.float32))
    m.BROUILLARD = np.array((26, 14, 10), np.float32); m._lampes = lambda z, t: (.55 + .45 * np.exp(-((((np.asarray(z) + 2) % 4.0) - 2.0) / 1.5) ** 2)) * (.94 + .06 * math.sin(t * 11))
    return m
_M2 = {}
def chateau():
    if not _M2: _M2[0] = _chateau()
    return _M2[0]
def hall(t, z=1.0, v=.3, peur=1.2, sprites=(), y=.42, champ=80, **o):
    m = chateau(); c = marche(Cam(z=z, y=y, champ=champ, lampe=.75, fond=13, **o), t, v, peur); c.fond = 13
    return m.vue(c, t, list(sprites))

# ================= les chevaliers : des poupées en armure, pièce par pièce =================
ENC = (22, 16, 26); ACIER = (168, 178, 192); CUIR = (58, 48, 52); PEAU = (238, 196, 164)
JT = {"jambeG": (835, 1190), "jambeD": (965, 1190), "torse": (900, 960), "brasG": (750, 760), "brasD": (1050, 760), "tete": (900, 690)}
def _toile(): im = Image.new("RGBA", (3600, 3600), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def _q(*p): return [(x * 2, y * 2) for x, y in p]
def _boudin(d, p, w, c):
    for (a, b) in zip(p, p[1:]): d.line(_q(a, b), fill=ENC, width=int((w + 16) * 2))
    for x, y in p: d.ellipse(_q((x - w / 2 - 8, y - w / 2 - 8), (x + w / 2 + 8, y + w / 2 + 8)), fill=ENC)
    for (a, b) in zip(p, p[1:]): d.line(_q(a, b), fill=c, width=int(w * 2))
    for x, y in p: d.ellipse(_q((x - w / 2, y - w / 2), (x + w / 2, y + w / 2)), fill=c)
def _boite(d, a, r, c, w=8): d.rounded_rectangle(_q((a[0], a[1]), (a[2], a[3])), r * 2, fill=c, outline=ENC, width=w * 2)
_PC = {}
def pieces(expr="peur", bg=(16, 28), bd=(16, 28), tab=(170, 34, 42), epee=True, roi=False):
    """bras = (angle depuis le bas, vers l'extérieur ; angle de l'avant-bras)"""
    k = (expr, bg, bd, tab, epee, roi)
    if k not in _PC:
        out = {}
        for nom, s in (("jambeG", -1), ("jambeD", 1)):
            im, d = _toile(); x = 900 + s * 65; _boudin(d, [(x, 1185), (x + s * 8, 1400), (x + s * 12, 1590)], 86, ACIER); d.ellipse(_q((x + s * 8 - 52, 1355), (x + s * 8 + 52, 1445)), fill=(196, 206, 218), outline=ENC, width=14); _boite(d, (x + s * 12 - 62, 1570, x + s * 12 + 62, 1650), 30, (92, 100, 114)); out[nom] = im
        im, d = _toile()
        d.polygon(_q((762, 725), (1038, 725), (1010, 1000), (1024, 1220), (776, 1220), (790, 1000)), fill=ACIER, outline=ENC, width=18)
        d.polygon(_q((825, 730), (975, 730), (975, 1270), (900, 1220), (825, 1270)), fill=tab, outline=ENC, width=12)
        d.polygon(_q((862, 920), (868, 850), (888, 890), (900, 830), (912, 890), (932, 850), (938, 920)), fill=(236, 196, 72))
        _boite(d, (782, 990, 1018, 1050), 12, (104, 70, 42)); _boite(d, (874, 986, 926, 1054), 8, (236, 196, 72), 5)
        for s in (-1, 1): d.ellipse(_q((900 + s * 150 - 74, 708), (900 + s * 150 + 74, 836)), fill=(196, 206, 218), outline=ENC, width=16)
        if roi: d.polygon(_q((748, 730), (700, 1280), (800, 1250), (806, 760)), fill=(150, 20, 40), outline=ENC, width=14); d.polygon(_q((1052, 730), (1100, 1280), (1000, 1250), (994, 760)), fill=(150, 20, 40), outline=ENC, width=14); [d.ellipse(_q((x - 26, 715), (x + 26, 767)), fill=(244, 240, 234), outline=ENC, width=8) for x in range(780, 1040, 48)]
        out["torse"] = im
        for nom, s, (a1, a2) in (("brasG", -1, bg), ("brasD", 1, bd)):
            im, d = _toile(); e = (900 + s * 150, 770); r1, r2 = math.radians(a1), math.radians(a2); co = (e[0] + s * 190 * math.sin(r1), e[1] + 190 * math.cos(r1)); ma = (co[0] + s * 180 * math.sin(r2), co[1] + 180 * math.cos(r2))
            if nom == "brasD" and epee:
                ex, ey = math.sin(r2) * s * .35 + .1 * s, -1.0; n = math.hypot(ex, ey); ex, ey = ex / n, ey / n; p = lambda l, o: (ma[0] + ex * l - ey * o, ma[1] + ey * l + ex * o)
                d.polygon(_q(p(20, -30), p(330, -24), p(390, 0), p(330, 24), p(20, 30)), fill=(222, 232, 244), outline=ENC, width=12); d.line(_q(p(40, 0), p(330, 0)), fill=(150, 166, 186), width=12); d.line(_q(p(12, -76), p(12, 76)), fill=ENC, width=52); d.line(_q(p(12, -70), p(12, 70)), fill=(236, 196, 72), width=30)
            _boudin(d, [e, co, ma], 72, ACIER); d.ellipse(_q((co[0] - 44, co[1] - 44), (co[0] + 44, co[1] + 44)), fill=(196, 206, 218), outline=ENC, width=12); d.ellipse(_q((ma[0] - 52, ma[1] - 52), (ma[0] + 52, ma[1] + 52)), fill=(92, 100, 114), outline=ENC, width=14); out[nom] = im
        im, d = _toile()
        if not roi: d.polygon(_q((900, 430), (1000, 310), (1110, 350), (1160, 450), (1075, 420), (1010, 430), (950, 490)), fill=tab, outline=ENC, width=14)
        d.ellipse(_q((765, 420), (1035, 720)), fill=(244, 236, 220) if roi else ACIER, outline=ENC, width=18)
        d.rounded_rectangle(_q((808, 500), (992, 690)), 140, fill=PEAU, outline=ENC, width=14)
        for s in (-1, 1):
            x = 900 + s * 44; o = 34 if expr != "plat" else 22; d.ellipse(_q((x - o, 560 - o), (x + o, 560 + o)), fill=(255, 255, 255), outline=ENC, width=9); d.ellipse(_q((x - 11, 560 - 11), (x + 11, 560 + 11)), fill=ENC)
            d.line(_q((x - 36, 522 - (16 if s > 0 else -2)), (x + 36, 522 - (-2 if s > 0 else 16))), fill=ENC, width=18)
        if expr in ("crie", "peur"):
            h = 46 if expr == "crie" else 24; d.ellipse(_q((868, 630 - h * .4), (932, 630 + h)), fill=(70, 24, 34), outline=ENC, width=10)
        else: d.arc(_q((860, 632), (940, 682)), 190, 350, fill=ENC, width=14)
        if roi:
            d.polygon(_q((800, 690), (850, 660), (900, 678), (950, 660), (1000, 690), (960, 800), (900, 850), (840, 800)), fill=(244, 240, 234), outline=ENC, width=12); d.ellipse(_q((868, 660), (932, 700)), fill=(70, 24, 34), outline=ENC, width=8)
            d.polygon(_q((778, 470), (772, 330), (835, 400), (900, 300), (965, 400), (1028, 330), (1022, 470)), fill=(240, 198, 70), outline=ENC, width=16); [d.ellipse(_q((x - 20, 420), (x + 20, 458)), fill=(214, 36, 60), outline=ENC, width=6) for x in (835, 900, 965)]
        else:
            d.arc(_q((784, 440), (1016, 640)), 180, 360, fill=(218, 228, 240), width=44); _boite(d, (772, 470, 1028, 512), 16, (120, 130, 146))
        out["tete"] = im
        _PC[k] = {n: v.resize((1800, 1800), Image.LANCZOS) for n, v in out.items()}
    return _PC[k]
ORDRE = ("jambeG", "jambeD", "torse", "brasG", "brasD", "tete")
def joint(d, x, y, w, h): d.ellipse([x - w - 7, y - h - 7, x + w + 7, y + h + 7], fill=ENC); d.ellipse([x - w, y - h, x + w, y + h], fill=(112, 122, 134)); d.ellipse([x - w * .4, y - h * .4, x + w * .4, y + h * .4], fill=(62, 68, 80))
TAILLE = {"jambeG": (44, 24), "jambeD": (44, 24), "torse": (80, 30), "brasG": (36, 40), "brasD": (36, 40), "tete": (50, 24)}
_KN = {}
def chevalier(noms=ORDRE, moig=(), **kw):
    """sprite 1800 × 1800, pieds en (900, 1650) ; moig = joints gris visibles"""
    k = (tuple(noms), tuple(moig), tuple(sorted(kw.items())))
    if k not in _KN:
        q = Image.new("RGBA", (1800, 1800), (0, 0, 0, 0)); P = pieces(**kw)
        for n in ORDRE:
            if n in noms: q = Image.alpha_composite(q, P[n])
        d = ImageDraw.Draw(q)
        for n, haut in moig: x, y = JT[n] if n != "torse" else (900, 1190 if haut == "bas" else 1190); joint(d, x, y, *TAILLE[n])
        _KN[k] = q
    return _KN[k]
PD = (0, 750)                                             # le point des pieds dans le sprite
def poser_c(img, sp, x, y, k=1.0, a=0.0, piv=PD, kx=1.0): coller(img, sp, x, y, a, k, piv, kx, ombre=False) if a or k != 1 or kx != 1 else coller(img, sp, x, y, 0, k, piv, kx, ombre=False)
def sp3(cle, **kw):                                       # le même chevalier, posé dans le décor 3D
    if ("sp3", cle) not in _KN:
        s = chevalier(**kw); bb = s.getchannel("A").getbbox(); c = s.crop(bb); c.info.update(hauteur=1250, axe=900 - bb[0], pieds=1650 - bb[1]); _KN[("sp3", cle)] = c
    return _KN[("sp3", cle)]
def fond_salle(t, z=1.4, flo=4, gardes=True):
    sp = [(sp3("a", expr="peur", bg=(40, 90), bd=(30, 60)), -1.05, z + 5.2, 1.75), (sp3("b", expr="crie", bg=(150, 170), tab=(30, 104, 62)), 1.1, z + 6.0, 1.75)] if gardes else []
    im = hall(t, z, .2, 1.0, sp); return flou(im, flo) if flo else im

# ================= objets =================
def dinde(img, x, y, k=1.0, t=0.0, croc=0.0):
    ims, d, P = calque(x - 360 * k, y - 330 * k, x + 360 * k, y + 220 * k, 1.5, (120, 70, 30))
    Q = lambda a, b: P(x + a * k, y + b * k); E_ = lambda a, b, c, e, col, w=8: d.ellipse([*Q(a, b), *Q(c, e)], fill=col, outline=ENC, width=max(2, int(w * k * 1.5)))
    E_(-350, 50, 350, 200, (214, 220, 228)); E_(-310, 62, 310, 160, (166, 174, 188), 5)
    for s in (-1, 1): d.line([Q(s * 120, -10), Q(s * 250, -170)], fill=ENC, width=int(96 * k * 1.5)); d.line([Q(s * 120, -10), Q(s * 250, -170)], fill=(188, 104, 38), width=int(78 * k * 1.5)); E_(s * 250 - 38, -222, s * 250 + 38, -146, (246, 240, 226)); 
    E_(-230, -200, 230, 130, (184, 100, 36)); E_(-160, -170, 100, 0, (222, 138, 52), 0); E_(-120, -156, -10, -90, (250, 192, 110), 0)
    for a in (-250, -170, 170, 250): E_(a - 36, 60, a + 36, 126, (206, 40, 52) if abs(a) > 200 else (78, 140, 60), 5)
    if croc > 0:
        for a, b, r_ in ((150, -150, 90), (210, -80, 70), (100, -200, 60)): d.ellipse([*Q(a - r_ * croc, b - r_ * croc), *Q(a + r_ * croc, b + r_ * croc)], fill=(96, 44, 18))
    relief(img, ims, x - 360 * k, y - 330 * k, 500 * k, 1.5)
    o = ImageDraw.Draw(img)
    for i, a in enumerate((-110, 10, 120)):
        P_ = [(x + a * k + 26 * k * S(v * 7 + t * 4 + i), y - (230 + v * 190) * k) for v in np.linspace(0, 1, 12)]; o.line(P_, fill=(246, 236, 220), width=max(2, int(11 * k)), joint="curve")
    return img
def table(img, y=1330):
    d = ImageDraw.Draw(img); d.polygon([(90, y), (990, y), (1130, y + 130), (-50, y + 130)], fill=(236, 232, 224), outline=ENC, width=8); d.rectangle([-50, y + 130, 1130, H], fill=(150, 30, 40)); d.line([(-50, y + 130), (1130, y + 130)], fill=(230, 190, 80), width=22)
    for x in range(40, 1100, 180): d.line([(x, y + 150), (x + 20, H)], fill=(112, 20, 30), width=26)
    for x in (130, 950): d.rectangle([x - 14, y - 110, x + 14, y + 40], fill=(244, 240, 228), outline=ENC, width=5); d.polygon([(x - 18, y - 112), (x, y - 176), (x + 18, y - 112)], fill=(255, 190, 60)); lueur(img, x, y - 140, 90, (255, 190, 100), .7)
    return img
def bouclier_c(k="b"):
    if ("bou", k) not in _KN:
        sp = Image.new("RGBA", (1800, 1800), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); P_ = [(660, 620), (1140, 620), (1140, 970), (900, 1280), (660, 970)]; d.polygon(P_, fill=(60, 66, 80, 255)); d.line(P_ + P_[:1], fill=ENC + (255,), width=30, joint="curve"); Q = [(700, 660), (1100, 660), (1100, 955), (900, 1215), (700, 955)]; d.polygon(Q, fill=(168, 34, 42, 255) if k == "b" else (30, 104, 62, 255)); d.line(Q + Q[:1], fill=(236, 196, 72, 255), width=22); d.polygon([(806, 920), (820, 790), (862, 860), (900, 750), (938, 860), (980, 790), (994, 920)], fill=(236, 196, 72, 255)); d.polygon([(720, 675), (800, 675), (720, 860)], fill=(255, 255, 255, 80)); [d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(210, 218, 228, 255)) for x, y in ((700, 650), (1100, 650), (900, 1240))]; _KN[("bou", k)] = sp
    return _KN[("bou", k)]
def fleche(img, p, ang, L=230, ecr=1.0):
    d = ImageDraw.Draw(img); ux, uy = math.cos(ang), math.sin(ang); q = (p[0] - ux * L * ecr, p[1] - uy * L * ecr); d.line([p, q], fill=ENC, width=int(24 * ecr)); d.line([p, q], fill=(178, 128, 76), width=int(13 * ecr))
    for s in (-1, 1): d.polygon([q, (q[0] - ux * 40 * ecr - uy * s * 34 * ecr, q[1] - uy * 40 * ecr + ux * s * 34 * ecr), (q[0] + ux * 60 * ecr - uy * s * 34 * ecr, q[1] + uy * 60 * ecr + ux * s * 34 * ecr), (q[0] + ux * 90 * ecr, q[1] + uy * 90 * ecr)], fill=(226, 50, 56), outline=ENC)
def tete_loup(img, x, y, s, jaw=.3, t=0.0, gueule=True):
    """ta propre tête, vue dans un reflet"""
    ims, d, P = calque(x - 460 * s, y - 560 * s, x + 460 * s, y + 520 * s, 1.5, FUR); Q = lambda a, b: P(x + a * s, y + b * s); po = lambda pts, c, w=10: d.polygon([Q(*p) for p in pts], fill=c, outline=ENC, width=max(2, int(w * s * 1.5)))
    for k_ in (-1, 1): po([(k_ * 110, -250), (k_ * 330, -520), (k_ * 330, -150)], FUR); po([(k_ * 170, -250), (k_ * 300, -440), (k_ * 290, -190)], (170, 104, 104), 4)
    po([(0, -340), (130, -320), (300, -200), (330, -40), (420, 40), (320, 60), (390, 180), (270, 170), (300, 300), (150, 260), (0, 300), (-150, 260), (-300, 300), (-270, 170), (-390, 180), (-320, 60), (-420, 40), (-330, -40), (-300, -200), (-130, -320)], FUR)
    for k_ in (-1, 1):
        po([(k_ * 50, -110), (k_ * 230, -190), (k_ * 215, -80), (k_ * 90, -55)], (255, 206, 40)); d.ellipse([*Q(k_ * 135 - 16, -130), *Q(k_ * 135 + 16, -78)], fill=ENC); po([(k_ * 30, -130), (k_ * 260, -240), (k_ * 250, -190), (k_ * 50, -96)], (66, 44, 30), 3)
    po([(-90, -40), (90, -40), (150, 190), (0, 260), (-150, 190)], (162, 122, 86))
    j = 40 + 230 * jaw
    if gueule:
        po([(-140, 190), (0, 230), (140, 190), (110, 190 + j), (0, 230 + j), (-110, 190 + j)], (86, 24, 38))
        for i in range(-3, 4): po([(i * 40 - 18, 196 + 8 * (3 - abs(i))), (i * 40 + 18, 196 + 8 * (3 - abs(i))), (i * 40, 252 + (22 if abs(i) == 2 else 0))], (248, 244, 230), 4)
        for i in range(-2, 3): po([(i * 40 - 16, 196 + j), (i * 40 + 16, 196 + j), (i * 40, 150 + j)], (248, 244, 230), 4)
    po([(-70, 60), (70, 60), (40, 135), (0, 150), (-40, 135)], ENC); d.ellipse([*Q(-36, 70), *Q(-6, 90)], fill=(120, 110, 130))
    relief(img, ims, x - 460 * s, y - 560 * s, 700 * s, 1.5)
    r = np.random.default_rng(9); o = ImageDraw.Draw(img)
    for _ in range(int(130)):
        a, b = r.uniform(-290, 290), r.uniform(-300, -150); o.line([(x + a * s, y + b * s), (x + (a * 1.08) * s, y + (b - 44) * s)], fill=(78, 52, 36), width=max(1, int(7 * s)))
    return img

# ================= plans =================
def v_coupe_h(t, e, u):                                   # image 1 : tu arraches un chevalier en deux à la taille
    T0 = .36; D_ = e / u if u > .02 else 3.0; q = max(0, (u - T0) * D_); tire = vite(u, .04, T0); img = fond_salle(t); tr = 6 + 12 * tire * (q == 0); x = 540 + tr * S(t * 41); y = 1780; k = 1.12
    ET = dict(expr="crie", bg=(130, 160), bd=(130, 160), epee=False); HAUT = ("torse", "brasG", "brasD", "tete"); BAS = ("jambeG", "jambeD")
    hy = y - (1650 - 1190) * k                              # la taille à l'écran
    if not q:
        ec = 46 * tire
        poser_c(img, chevalier(BAS, **ET), x, y + ec, k); poser_c(img, chevalier(HAUT, **ET), x, y - ec, k)
        if tire > .6: fibres(img, (x, hy - ec), (x, hy + ec), .5 * tire, 130, t)
    else:
        f = 1 - math.exp(-5 * q); poser_c(img, chevalier(BAS, moig=(("torse", "bas"),), **ET), x + 20 * S(q * 13) * math.exp(-q), y + 70 * f, k, 5 * S(q * 8) * math.exp(-q)); coller(img, chevalier(HAUT, moig=(("torse", "haut"),), **ET), x + 90 * f + 30 * q, y - 750 * k - 190 * f + 70 * q * q, -22 * f - 14 * q, k, (0, 0), ombre=False); gicle(img, x, hy, q, -1.57, 1.2, 30, 800, 5)
    g = vite(u, 0, .08)
    patte(img, (x - 150 * k * .9 - 200 * (1 - g), y - 900 * k - (46 * tire if not q else 230 * (1 - math.exp(-5 * q))) + (190 * q * q) + 400 * (1 - g)), 1.5, 120, (-160, 2150), 230)
    patte(img, (x + 90 * k + 200 * (1 - g), y - 340 * k + (46 * tire if not q else 70) + 400 * (1 - g)), 1.5, 100, (1260, 2150), 230)
    bulle(img, 540, 300, "À L'AIDE !", pop(u, .06, .95), (0, 110), 84)
    return secoue(flash(img, .7 * pousse(q)), t, 5 + 30 * pousse(q, 6))
def mur_(t, z=2.4, lacet=1.2, champ=64, fl=0): m = hall(t, z, .2, .6, lacet=lacet, champ=champ, x=.5); return flou(m, fl) if fl else m
def r_pattes(t, e, u):                                    # tes pattes devant toi
    img = flou(hall(t, 2.0, .3, 1.5, tangage=-.3), 5)
    for s in (-1, 1): griffe(img, (540 + s * (250 - 40 * u) + 9 * S(t * 31 + s), 1060 + 12 * S(t * 27)), (540 + s * 620, 2350), 260, 2.2)
    return secoue(img, t, 8)
def r_mur(t, e, u):
    img = mur_(t); k = vite(u, 0, .4); griffe(img, (1150 - 650 * k, 1500 - 700 * k), (1300, 2300), 280, 2.2); u > .4 and poussiere(img, (u - .4) * .8, (190, 176, 160), 2, 8); return secoue(img, t, 4 + 34 * pic(u, .42, .2))
def r_raye(t, e, u):
    img = mur_(t, champ=46); y = 620 + 620 * u; d = ImageDraw.Draw(img)
    for o in (-190, -65, 60, 180): P_ = [(560 + o + 9 * S(v * 23 + o), 420 + (y - 420) * v) for v in np.linspace(0, 1, 16)]; d.line([(a + 6, b_ + 4) for a, b_ in P_], fill=(224, 214, 200), width=22, joint="curve"); d.line(P_, fill=(34, 28, 30), width=15, joint="curve")
    griffe(img, (560, y + 330), (900, 2500), 320, 1.8); return secoue(img, t, 12)
def plateau(t, jaw=.15, z=1.0):                            # un plateau d'argent : ton reflet
    img = flou(hall(t, 2.0, 0, 0), 9); d = ImageDraw.Draw(img); d.ellipse([60, 300, 1020, 1400], fill=(120, 128, 142), outline=ENC, width=12); d.ellipse([110, 350, 970, 1350], fill=(196, 206, 220), outline=(236, 242, 250), width=14); d.ellipse([150, 390, 930, 1310], fill=(150, 164, 186))
    tete_loup(img, 540 + 8 * S(t * 9), 860, 1.0 * z, jaw, t); d = ImageDraw.Draw(img, "RGBA"); [d.polygon([(x, 380), (x + 70, 380), (x - 320, 1320), (x - 390, 1320)], fill=(255, 255, 255, 34)) for x in (620, 860)]; return img
def r_reflet(t, e, u):
    img = plateau(t, .1 + .2 * u)
    for s in (-1, 1): patte(img, (540 + s * 450, 1180 + 10 * S(t * 9)), 1.57, 70, (540 + s * 660, 2400), 210)
    return secoue(img, t, 8)
def r_oeil(t, e, u): return secoue(cam(plateau(t, .1), t, 2.3 + .4 * u, (610, 760), 2), t, 9)
def r_museau(t, e, u):                                    # tes griffes sur ton museau
    img = plateau(t, .3)
    a = .5 + .5 * S(t * 17)
    for s in (-1, 1): v = a if s > 0 else 1 - a; griffe(img, (540 + s * (270 - 30 * v), 1020 + 190 * v), (540 + s * 660, 2350), 210, 1.7)
    return secoue(img, t, 10)
def r_hurle(t, e, u): img = plateau(t, .35 + .65 * vite(u, 0, .4), 1.08); return secoue(cam(img, t, 1.12 + .1 * u, (540, 880), 3), t, 26)
def lune_(img, t, cache=0.0, x=540, y=560, r=250):
    lueur(img, x, y, r * 2.2, (200, 214, 255), .6 * (1 - cache)); d = ImageDraw.Draw(img); d.ellipse([x - r, y - r, x + r, y + r], fill=(246, 240, 210))
    for a, b, q in ((-90, -60, 50), (70, 40, 70), (-30, 110, 36), (110, -110, 30)): d.ellipse([x + a - q, y + b - q, x + a + q, y + b + q], fill=(216, 208, 182))
    if cache > 0:
        cx = -560 + (x + 560) * cache
        for a, b, q in ((-200, 30, 190), (0, -40, 250), (220, 40, 200), (40, 90, 220)): d.ellipse([cx + a - q, y + b - q * .7, cx + a + q, y + b + q * .7], fill=(62, 66, 100))
    return img
def fenetre(t, cache=0.0):
    img = Image.new("RGB", (W, H), (20, 26, 62)); d = ImageDraw.Draw(img); r = np.random.default_rng(2)
    for a, b in zip(r.uniform(0, W, 90), r.uniform(0, 1500, 90)): y = (b + t * 60) % 1500; d.ellipse([a - 4, y - 4, a + 4, y + 4], fill=(224, 232, 250))
    lune_(img, t, cache); d = ImageDraw.Draw(img); d.rectangle([0, 1420, W, H], fill=(84, 72, 70))
    for x in (0, 1000): d.rectangle([x, 0, x + 80, H], fill=(92, 80, 76), outline=ENC, width=6)
    d.arc([40, 40, 1040, 1040], 180, 360, fill=(92, 80, 76), width=80); d.rectangle([525, 130, 555, 1420], fill=(66, 54, 50)); d.rectangle([60, 900, 1020, 928], fill=(66, 54, 50))
    return img
def r_lune(t, e, u):
    img = fenetre(t)
    for s in (-1, 1): griffe(img, (540 + s * 300, 1500 - 320 * vite(u, 0, .4)), (540 + s * 620, 2450), 220, 2.0)
    return secoue(img, t, 6 + 16 * u)
RAFALE = [r_pattes, r_mur, r_raye, r_reflet, r_oeil, r_museau, r_hurle, r_lune]

def v_nez(t, e, u):                                       # tu renifles : une odeur arrive
    img = flou(hall(t, 1.0 + 2.2 * u, 1.4, .8), 3); d = ImageDraw.Draw(img)
    for i in range(5):
        v = (t * .9 + i * .2) % 1; P_ = [(540 + (i - 2) * 60 * (1 + 3 * v) + 60 * S(w * 8 + t * 5 + i), 760 + w * 260 + 800 * v) for w in np.linspace(0, 1, 14)]; d.line(P_, fill=(248, 206, 130), width=int(20 * (1 - v) + 4), joint="curve")
    po = [(540 - 230, 1920), (540 - 190, 1650), (540 - 110, 1520), (540 + 110, 1520), (540 + 190, 1650), (540 + 230, 1920)]; dy = 30 * abs(S(t * 13)); po = [(x, y - dy) for x, y in po]
    d.polygon(po, fill=(130, 94, 66), outline=ENC, width=10); d.ellipse([430, 1500 - dy, 650, 1650 - dy], fill=ENC); d.ellipse([470, 1520 - dy, 530, 1555 - dy], fill=(130, 120, 140))
    for s in (-1, 1): d.ellipse([540 + s * 60 - 28, 1570 - dy, 540 + s * 60 + 28, 1622 - dy], fill=(48, 34, 42))
    return secoue(img, t, 5)
def v_festin(t, e, u):                                    # la plus grosse dinde du monde, sur la table du roi
    img = flou(hall(t, 2.0, 0, 0), 3); poser_c(img, chevalier(expr="crie", bg=(100, 150), bd=(20, 30), roi=True, epee=False), 840 + 8 * S(t * 7), 1600, .80); table(img, 1340); dinde(img, 470, 1190, .9 + .3 * vite(u, 0, 1), t); return secoue(img, t, 3)
def v_ferme(t, e, u):                                     # les gardes poussent la porte
    img = hall(t, 1.6, .5, 1.0); k = vite(u, .05, .75); d = ImageDraw.Draw(img)
    for s in (-1, 1):
        bx = 540 + s * (12 + 430 * (1 - k)); x0, x1 = sorted((bx, bx + s * 700)); d.rectangle([x0, 240, x1, 1560], fill=(116, 74, 44), outline=ENC, width=12)
        for x in range(int(x0) + 20, int(x1), 110): d.line([(x, 250), (x, 1550)], fill=(82, 50, 30), width=12)
        for y in (480, 1200): d.rectangle([x0, y, x1, y + 70], fill=(70, 74, 84)); [d.ellipse([x, y + 20, x + 30, y + 50], fill=(170, 176, 188)) for x in range(int(x0) + 30, int(x1), 120)]
        poser_c(img, chevalier(expr="peur", bg=(80, 100), bd=(80, 100), epee=False, tab=(30, 104, 62) if s > 0 else (170, 34, 42)), bx + s * 180, 1780, .9, s * 14); d = ImageDraw.Draw(img)
    bulle(img, 540, 330, "FERMEZ LA PORTE !", pop(u, .08), (0, 100), 64); return secoue(img, t, 4 + 30 * pic(u, .78, .12))
def v_porte(t, e, u):                                     # deux coups… la porte en chêne éclate en vraie 3D vers toi
    D_ = e / u if u > .02 else 3.0; T0 = .42; q = max(0, (u - T0) * D_); av = 1.6 * vite(q, .1, 1.4); img = hall(t, 1.0 + av, .5, 1.2, [(sp3("c", expr="crie", bg=(140, 170), bd=(140, 170), epee=False), -.8, 6.6, 1.7), (sp3("b", expr="crie", bg=(150, 170), tab=(30, 104, 62)), .9, 7.2, 1.7)])
    b = .5 * vite(u, .12, .16) + .5 * vite(u, .28, .32); eclats(img, "bois", q, 2.7, (0, .2), b, av * .8, 9, 1.05); poussiere(img, q, (206, 176, 136), 4)
    if q < .5:
        for s, a in ((-1, .14), (1, .30)): g = max(pic(u, a, .09), pic(u, .41, .07)) if not q else 1 - vite(q, 0, .4); patte(img, (540 + s * (250 - 90 * g), 1620 - 620 * g), 1.57 + s * .3, 90, (540 + s * 660, 2350), 260)
    q and bulle(img, 540, 330, "IL ARRIVE !", pop(u, .62), (0, 110)); return secoue(flash(img, .7 * pousse(q, 10)), t, 4 + 30 * (pic(u, .14, .05) + pic(u, .30, .05)) + 40 * pousse(q, 4))
def v_boucliers(t, e, u):                                 # trois boucliers ; tu en arraches un et tu le lances
    D_ = e / u if u > .02 else 3.0; T0 = .56; q = max(0, (u - T0) * D_); img = fond_salle(t, 1.6, 4, False)
    for i, s in enumerate((-1, 1, 0)):
        x = 540 + s * 340 + 6 * S(t * 27 + i); y = 1650 + 80 * (s == 0); k = .86 + .14 * (s == 0); poser_c(img, chevalier(expr="crie" if q and s == 0 else "peur", bg=(150, 170) if q and s == 0 else (30, 100), bd=(150, 170) if q and s == 0 else (40, 90), tab=(30, 104, 62) if s else (170, 34, 42), epee=bool(s)), x, y, k)
        if s: coller(img, bouclier_c("v"), x, y - 560 * k, 3 * S(t * 19 + s), .62 * k, (0, 50), ombre=False)
    pr = vite(u, .20, .36); ti = vite(u, .38, T0); bx, by, ba, bk = 540 + 8 * S(t * 45) * ti, 1150 - 60 * ti, 7 * S(t * 33) * ti, .9
    if q: bx, by, ba, bk = 540 - 820 * q, 1090 - 900 * q + 500 * q * q, 460 * q, .9 + 1.2 * q
    if pr > 0 and q < .2:
        for s in (-1, 1): patte(img, (bx + s * (215 + 400 * (1 - pr)), by - s * 40 + 500 * (1 - pr)), 1.57, 80, (540 + s * 720, 2250), 220)
    coller(img, bouclier_c(), bx, by, ba, bk, (0, 45), ombre=False)
    bulle(img, 540, 330, "TENEZ BON !", pop(u, .05, .52), (0, 90)); bulle(img, 560, 330, "NON ! NON !", pop(u, .66), (0, 110)); return secoue(flash(img, .5 * pousse(q)), t, 6 + 9 * ti * (q == 0) + 26 * pousse(q, 6))
def v_fleches(t, e, u):                                   # les flèches ne font que se planter dans ta fourrure
    img = fond_salle(t, 1.8, 2, False)
    for i, x in enumerate((220, 540, 860)):
        rec = 20 * abs(S(t * 17 + i)); poser_c(img, chevalier(expr="peur", bg=(60, 110), bd=(60, 110), epee=False, tab=(30, 104, 62) if i % 2 else (170, 34, 42)), x, 1420 - rec, .62 - .04 * (i == 1)); d = ImageDraw.Draw(img); cy = 1420 - rec - int(.58 * 560); d.arc([x - 110, cy - 40, x + 110, cy + 90], 190, 350, fill=(92, 60, 36), width=22); d.line([(x - 100, cy), (x + 100, cy)], fill=(230, 230, 230), width=5); d.rectangle([x - 18, cy - 30, x + 18, cy + 90], fill=(70, 46, 30), outline=ENC, width=4)
    for s in (-1, 1): griffe(img, (540 + s * 260 + 8 * S(t * 23 + s), 1400 + 14 * S(t * 19)), (540 + s * 620, 2450), 270, 1.9)
    r = np.random.default_rng(3)
    for i in range(16):
        dep = i / 20; v = (u - dep) / .12; x, y = r.uniform(120, 960), r.uniform(1150, 1760); x = x if abs(x - 540) > 60 else x + 160; ang = math.atan2(y - 850, x - 540)
        if 0 < v < 1: fleche(img, (540 + (x - 540) * v, 850 + (y - 850) * v), ang, 240, .3 + .9 * v)
        elif v >= 1: fleche(img, (x, y), ang + .08 * S(t * 30 + i) * math.exp(-(v - 1) * 2), 230, 1.0)
    bulle(img, 540, 300, "TIREZ !", pop(u, .05, .5), (0, 110), 84); return secoue(img, t, 9)
def v_bras_c(t, e, u):                                    # il lève son épée : tu attrapes son bras, il reste dans ta patte
    D_ = e / u if u > .02 else 3.0; T0 = .52; q = max(0, (u - T0) * D_); av = vite(u, 0, .2); tire = vite(u, .24, T0); img = fond_salle(t, 2.0); x = 480 + (5 + 10 * tire * (q == 0)) * S(t * 39); y = 1800; k = .92 + .12 * av
    KW = dict(expr="crie", bg=(40, 100), bd=(118, 150))
    reste = ("jambeG", "jambeD", "torse", "brasG", "tete"); sx, sy = x + 150 * k, y - 890 * k; f = 1 - math.exp(-5 * q)
    poser_c(img, chevalier(reste, moig=(("brasD", ""),) if q else (), **KW), x - 140 * f, y + 30 * f, k, 10 * f * (1 + .3 * S(q * 12)))
    ox, oy = 46 * tire * (q == 0) + 250 * f, -20 * tire * (q == 0) - 60 * f + 60 * q * q
    bras_ = chevalier(("brasD",), moig=(("brasD", ""),) if q else (), **KW)
    poser_c(img, bras_, sx + ox, sy + oy, k, 25 * f + 10 * q, (150, -130))
    if tire > .6 and not q: fibres(img, (sx - 20, sy), (sx + ox, sy + oy), .5 * tire, 60, t)
    g = vite(u, .10, .24); patte(img, (sx + ox + 110 * k + 300 * (1 - g), sy + oy + 40 + 500 * (1 - g)), 1.0, 90, (1240, 2150), 240)
    if q: gicle(img, sx - 30, sy, q, -.4, .8, 24, 700, 8)
    bulle(img, 500, 300, "GARDES !", pop(u, .05, .46), (60, 110), 76); bulle(img, 420, 300, "NON ! NON !", pop(u, .62), (40, 110), 76); return secoue(flash(img, .6 * pousse(q)), t, 5 + 30 * pousse(q, 6))
def v_genoux_c(t, e, u):                                  # à genoux, il supplie ; tes pattes avancent
    a = E(u); img = fond_salle(t, 2.0 + .5 * a); k = 1.1 + .45 * a; x = 540 + 7 * S(t * 37); y = 1800 + 340 * a; KW = dict(expr="crie" if int(t * 3) % 2 else "peur", bg=(30, 150), bd=(30, 150), epee=False)
    poser_c(img, chevalier(("torse", "brasG", "brasD", "tete"), **KW), x, y, k, 2 * S(t * 9)); d = ImageDraw.Draw(img); [d.ellipse([x + s * 100 * k - 90 * k, y - 450 * k, x + s * 100 * k + 90 * k, y - 340 * k], fill=(150, 160, 176), outline=ENC, width=8) for s in (-1, 1)]
    for s in (-1, 1): q = (t * 1.4 + .5 * (s > 0)) % 1; px, py = x + s * (60 + 50 * q) * k, y - (1650 - 570) * k + 300 * q * k; d.ellipse([px - 16, py - 22, px + 16, py + 22], fill=(150, 200, 240), outline=(60, 90, 130), width=3)
    om = vite(u, .35, 1.0); img = assombrir(img, .25 * om)
    for s in (-1, 1): griffe(img, (540 + s * (470 - 110 * om) + 8 * S(t * 9 + s), 1980 - 640 * om), (540 + s * 700, 2550), 210, 2.0)
    bulle(img, 540, 310, "PITIÉ !", pop(u, .05, .5), (0, 110), 84); bulle(img, 540, 310, "À L'AIDE !", pop(u, .54), (0, 110), 90); return secoue(img, t, 3 + 4 * om)
def epice(sp):                                            # le chevalier devient un bonhomme en pain d'épices
    if "epi" not in _KN:
        a = sp.getchannel("A").point(lambda v: 255 if v > 128 else 0); q = Image.new("RGBA", sp.size, (0, 0, 0, 0)); q.paste((60, 30, 14, 255), (0, 0), a.filter(ImageFilter.MaxFilter(17))); q.paste((186, 112, 52, 255), (0, 0), a)
        bord = ImageChops.subtract(a.filter(ImageFilter.MinFilter(21)), a.filter(ImageFilter.MinFilter(41))); q.paste((250, 246, 236, 255), (0, 0), bord); d = ImageDraw.Draw(q)
        for s in (-1, 1): d.ellipse([900 + s * 46 - 24, 536, 900 + s * 46 + 24, 584], fill=(250, 246, 236, 255)); d.ellipse([900 + s * 46 - 11, 550, 900 + s * 46 + 11, 572], fill=(40, 20, 10, 255))
        d.arc([848, 610, 952, 680], 200, 340, fill=(250, 246, 236, 255), width=16); [d.ellipse([874, v, 926, v + 52], fill=(214, 40, 50, 255) if i % 2 == 0 else (40, 130, 70, 255)) for i, v in enumerate((800, 900, 1000))]; _KN["epi"] = q
    return _KN["epi"]
def v_epice(t, e, u):                                     # tu t'assois dessus : plat comme un pain d'épices
    D_ = e / u if u > .02 else 3.0; T0 = .48; q = max(0, (u - T0) * D_); img = fond_salle(t, 2.0); sol = 1700; desc = vite(u, .06, .22); lutte = vite(u, .22, T0) ** 2
    KW = dict(expr="crie", bg=(160, 175), bd=(160, 175), epee=False)
    if not q: sq = 1 - .24 * lutte; poser_c(img, chevalier(**KW), 540 + 9 * S(t * 43) * lutte, sol, 1.0 * sq, 0, PD, 1 / sq)
    else:
        sq = .46 + .20 * abs(S(q * 11)) * math.exp(-q * 3.4); poser_c(img, epice(chevalier(**KW)), 540, sol + 40, sq * 1.5, 0, PD, .9)
    top = sol - 1000 * (1 - .24 * lutte); my = top - 700 * (1 - desc) if not q else (760 - 500 * vite(q, .15, .7))
    griffe(img, (540, my + 40), (900, -560), 330, 1.5)
    if q: poussiere(img, q, (206, 180, 150), 5, 12); d = ImageDraw.Draw(img); [d.line([(540 + math.cos(a) * (360 + 800 * q), sol + .25 * S(a) * (360 + 800 * q)), (540 + math.cos(a) * (480 + 1200 * q), sol + .25 * S(a) * (480 + 1200 * q))], fill=(250, 238, 220), width=14) for a in np.arange(.2, 6.28, .52) if q < .35]
    bulle(img, 260, 330, "PITIÉ !", pop(u, .08, T0), (150, 120), 70); return secoue(flash(img, .6 * pousse(q)), t, 4 + 9 * lutte * (q == 0) + 40 * pousse(q, 5))
def v_casques(t, e, u):                                   # un coup de patte : trois casques sautent comme des bouchons
    D_ = e / u if u > .02 else 3.0; T0 = .36; img = fond_salle(t, 2.2, 4, False); a = vite(u, T0 - .12, T0 + .14); X = (215, 540, 865); Y = 1750; k = .80; corps_ = ("jambeG", "jambeD", "torse", "brasG", "brasD")
    KW = lambda i: dict(expr="crie", bg=(150, 172), bd=(150, 172), epee=False, tab=(30, 104, 62) if i % 2 else (170, 34, 42))
    for i, x in enumerate(X):
        q = max(0, (u - T0 - .04 * i) * D_)
        if not q: poser_c(img, chevalier(**KW(i)), x + 5 * S(t * 33 + i), Y, k)
        else:
            poser_c(img, chevalier(corps_, moig=(("tete", ""),), **KW(i)), x + 40 * S(q * 9 + i), Y, k, 6 * S(q * 11 + i))
    for i, x in enumerate(X):
        q = max(0, (u - T0 - .04 * i) * D_)
        if q: kk = k + (.9 * q if i == 1 else .2 * q); poser_c(img, chevalier(("tete",), moig=(("tete", ""),), **KW(i)), x + (170 - 150 * i) * q, Y - (1650 - 690) * k - (900 - 120 * i) * q + (520 + 60 * i) * q * q, kk, (300 - 90 * i) * q * (1 if i % 2 else -1), (0, -210)); gicle(img, x, Y - 770, q, -1.57, .7, 18, 700, 30 + i)
    if 0 < a < 1: griffe(img, (-260 + 1620 * a, 1000 - 260 * S(a * 3.14)), (540, 2450), 300, 2.3)
    q = max(0, (u - T0) * D_); bulle(img, 540, 300, "À L'AIDE !", pop(u, .62), (0, 110), 84); return secoue(flash(img, .8 * pousse(q)), t, 5 + 30 * pousse(q, 6))
def v_roi(t, e, u):                                       # le roi, debout sur la table, serre la dinde contre lui
    a = E(u); img = flou(hall(t, 2.0 + .6 * a, .3, 1.0), 3); x = 540 + 8 * S(t * 31); k = .92 + .22 * a
    KW = dict(expr="crie", bg=(36, -70), bd=(36, -70), epee=False, roi=True)
    poser_c(img, chevalier(("jambeG", "jambeD", "torse", "tete"), **KW), x, 1520 + 60 * a, k, 3 * S(t * 13)); dinde(img, x, 1520 + 60 * a - 640 * k, .55 * k, t); poser_c(img, chevalier(("brasG", "brasD"), **KW), x, 1520 + 60 * a, k, 3 * S(t * 13)); table(img, 1520 + 60 * a)
    bulle(img, 540, 290, "MA DINDE !", pop(u, .05, .55), (0, 100), 84); bulle(img, 540, 290, "GARDES !", pop(u, .6), (0, 100), 84); return secoue(img, t, 5)
def cheminee(t):
    img = flou(hall(t, 2.0, 0, 0), 4); d = ImageDraw.Draw(img); d.rectangle([120, 260, 960, 1640], fill=(132, 118, 110), outline=ENC, width=12)
    for j, y in enumerate(range(270, 1640, 100)):
        for x in range(120 - 90 * (j % 2), 960, 180): d.rectangle([max(124, x), y, min(956, x + 180), y + 100], outline=(92, 80, 76), width=6)
    d.rounded_rectangle([250, 600, 830, 1660], 200, fill=(22, 14, 18), outline=ENC, width=14); d.rectangle([60, 470, 1020, 570], fill=(112, 72, 44), outline=ENC, width=10)
    for x, c in zip(range(170, 960, 190), ((196, 36, 46), (40, 120, 70), (196, 36, 46), (40, 120, 70), (196, 36, 46))): d.polygon([(x - 40, 570), (x + 40, 570), (x + 40, 700), (x + 82, 720), (x + 70, 780), (x - 40, 750)], fill=c, outline=ENC); d.rectangle([x - 46, 566, x + 46, 600], fill=(244, 240, 232))
    d.rectangle([0, 1640, W, H], fill=(70, 56, 52)); return img
def v_cheminee(t, e, u):                                  # il grimpe dans la cheminée : tu tires, seule la jambe vient
    D_ = e / u if u > .02 else 3.0; T0 = .58; q = max(0, (u - T0) * D_); monte = vite(u, 0, .22); tire = vite(u, .30, T0); img = cheminee(t); k = .90; x = 540 + (4 + 10 * tire * (q == 0)) * S(t * 41); y = 1800 - 340 * monte
    KW = dict(expr="crie", bg=(150, 172), bd=(150, 172), epee=False)
    haut = y - 900 * q ** 1.0 * 1.6 if q else y
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([250, 600, 830, 1920], 200, fill=255); c = img.copy()
    poser_c(c, chevalier(("jambeG", "torse", "brasG", "brasD", "tete"), moig=(("jambeD", ""),) if q else (), **KW), x, haut - 40 * tire * (q == 0), k, 5 * S(t * 19) * (q == 0)); img.paste(c, (0, 0), m)
    f = 1 - math.exp(-5 * q); jx, jy = x + 65 * k, y - 460 * k + 40 * tire * (q == 0) + 120 * f + 40 * q * q
    poser_c(img, chevalier(("jambeD",), moig=(("jambeD", ""),) if q else (), **KW), jx + 90 * f, jy, k, 34 * f + 16 * q, (65, 290))
    if tire > .6 and not q: fibres(img, (jx, jy - 60), (jx, jy + 10), .5 * tire, 80, t)
    g = vite(u, .16, .30); patte(img, (jx + 90 * f + 90 * math.sin(math.radians(34 * f)) + 300 * (1 - g), jy + 330 * k + 500 * (1 - g)), 1.57, 90, (1200, 2250), 250)
    if q: gicle(img, x + 60, haut - 460 * k, q, 1.57, .7, 20, 500, 9)
    bulle(img, 540, 300, "À L'AIDE !", pop(u, .05, .52), (0, 110), 84); bulle(img, 540, 300, "MA JAMBE !", pop(u, .64), (0, 110), 84); return secoue(flash(img, .6 * pousse(q)), t, 5 + 30 * pousse(q, 6))
def v_prise(t, e, u):                                     # enfin : la dinde est à toi
    img = flou(hall(t, 2.0, 0, 0), 5); table(img, 1500); g = vite(u, 0, .4); y = 1330 - 320 * g + 12 * S(t * 13)
    for s in (-1, 1): touffes(img, (540 + s * 680, 2450), (540 + s * (340 + 200 * (1 - g)), y + 80), 300)
    dinde(img, 540, y, 1.15, t)
    for s in (-1, 1): griffe(img, (540 + s * (360 + 200 * (1 - g)), y + 120), (540 + s * 680, 2450), 230, 1.8)
    return secoue(img, t, 5)
def v_croc(t, e, u):                                      # et tu mords dedans
    img = flou(hall(t, 2.0, 0, 0), 6); croc = vite(u, .2, .3) * .6 + vite(u, .6, .7) * .4; dinde(img, 540, 1360, 1.35, t, croc)
    h = max(pic(u, .22, .22), pic(u, .62, .22)); d = ImageDraw.Draw(img)
    for s, base in ((-1, -40), (1, H + 40)):                # tes mâchoires, en haut et en bas de l'écran
        lim = 960 + s * (760 - 440 * h); d.polygon([(-20, base), (-20, lim + s * 130), (200, lim + s * 40), (880, lim + s * 40), (1100, lim + s * 130), (1100, base)], fill=(100, 70, 48), outline=ENC, width=12)
        for i, x in enumerate(range(90, 1000, 120)): L = 190 if i in (1, 6) else 100; y0 = lim + s * 70; d.polygon([(x - 52, y0), (x + 52, y0), (x, y0 - s * L)], fill=(250, 246, 230), outline=ENC, width=7)
    if u > .24: debris(img, (u - .24) * 1.2 + .1, 26, 660, 1100, (190, 108, 40), 1500, 4, 1700, (14, 46))
    return secoue(img, t, 6 + 26 * h)
def v_lune(t, e, u):                                      # un nuage passe devant la lune
    img = fenetre(t, vite(u, .05, .8)); img = assombrir(img, .3 * vite(u, .5, 1))
    for s in (-1, 1): griffe(img, (540 + s * 300 + 8 * S(t * 27 + s), 1420 + 10 * S(t * 23)), (540 + s * 620, 2450), 220, 2.0)
    return secoue(img, t, 4 + 14 * vite(u, .7, 1))
def main_h(img, x, y, s, a=0.0):                          # ta main d'humain
    ims, d, P = calque(x - 330, y - 360, x + 330, y + 1100, 1.5, PEAU); Q = lambda a_, b_: P(x + a_, y + b_)
    def boud(p, w): d.line([Q(*p[0]), Q(*p[1])], fill=ENC, width=int((w + 16) * 1.5)); [d.ellipse([*Q(px - w / 2 - 8, py - w / 2 - 8), *Q(px + w / 2 + 8, py + w / 2 + 8)], fill=ENC) for px, py in p]; d.line([Q(*p[0]), Q(*p[1])], fill=PEAU, width=int(w * 1.5)); [d.ellipse([*Q(px - w / 2, py - w / 2), *Q(px + w / 2, py + w / 2)], fill=PEAU) for px, py in p]
    boud([(s * 40, 140), (s * 300, 1000)], 190)
    for i, (bx, L) in enumerate(((-90, 190), (-30, 250), (32, 260), (92, 215))): boud([(bx, 30), (bx * 1.5 + 8 * S(M.NOW * 9 + i), 30 - L)], 56)
    boud([(-s * 80, 110), (-s * 220, -20)], 66); d.rounded_rectangle([*Q(-120, -10), *Q(120, 190)], 100, fill=PEAU); d.line([Q(-80, 60), Q(70, 90)], fill=(190, 140, 116), width=9)
    relief(img, ims, x - 330, y - 360, 700, 1.5)
def v_humain(t, e, u):                                    # tes pattes redeviennent des mains
    img = flou(hall(t, 2.0, .3, 1.2, tangage=-.25), 5); k = vite(u, .15, .6); a = img.copy(); b = img.copy()
    for s in (-1, 1): griffe(a, (540 + s * 250 + 9 * S(t * 31 + s), 1070), (540 + s * 620, 2350), 250, 2.1); main_h(b, 540 + s * 250 + 9 * S(t * 31 + s), 1070, s)
    img = Image.blend(a, b, k); return secoue(flash(img, .8 * pic(u, .38, .16)), t, 8 + 20 * pic(u, .38, .25))
def encercle(t, u, mains=True, zoom=0.0):
    img = hall(t, 2.0 + .5 * zoom, .3, 1.0)
    for i, (x, y, k, s) in enumerate(((150, 1500, .66, -1), (930, 1500, .66, 1), (380, 1620, .80, -1), (730, 1640, .82, 1))):
        poser_c(img, chevalier(expr="colere", bg=(30, 60), bd=(96, 100), tab=(30, 104, 62) if i % 2 else (170, 34, 42)), x + 6 * S(t * 13 + i) - s * 40 * zoom, y + 120 * zoom, k * (1 + .16 * zoom), s * 3)
    if mains:
        for s in (-1, 1): main_h(img, 540 + s * 330 + 10 * S(t * 33 + s), 1630 + 10 * S(t * 29), s)
    return img
def v_entoure(t, e, u): img = encercle(t, u, True, E(u)); bulle(img, 540, 300, "QUI ES-TU ?!", pop(u, .1), (0, 100), 84); return secoue(img, t, 5)
def c_a(t, e, u):                                         # A : tu files avec la dinde
    img = hall(t, 1.0 + 6 * u, 2.4, .6, champ=96); traits(img, t, .8); y = 1330 + 60 * abs(S(t * 13)); dinde(img, 540, y, .95, t)
    for s in (-1, 1): main_h(img, 540 + s * 320, y + 120, s)
    return secoue(img, t, 14)
def c_b(t, e, u):                                         # B : tu hurles pour faire revenir la lune
    img = fenetre(t, 1 - vite(u, 0, .8)); tete_loup(img, 540, 1500, .9, .5 + .5 * vite(u, 0, .4), t); return secoue(img, t, 10 + 14 * u)
def c_fin(t, e, u): img = encercle(t, u, True, .7 + .3 * u); return secoue(assombrir(img, .12), t, 6)
def c_cta(t, e, u): img = encercle(t, u, True, 1.0 - .3 * u); bulle(img, 540, 300, "C'EST UN HOMME ?!", pop(u, .1), (0, 100), 60); return secoue(img, t, 4)

SHOTS = {0: [(0, v_coupe_h)], 1: [(j / 8, g) for j, g in enumerate(RAFALE)], 2: [(0, v_nez), (.42, v_festin)], 3: [(0, v_ferme), (.45, v_porte)], 4: [(0, v_boucliers)], 5: [(0, v_fleches)], 6: [(0, v_bras_c)], 7: [(0, v_genoux_c)],
         8: [(0, v_epice)], 9: [(0, v_casques)], 10: [(0, v_roi)], 11: [(0, v_cheminee)], 12: [(0, v_prise), (.5, v_croc)], 13: [(0, v_lune), (.40, v_humain), (.72, v_entoure)],
         14: [(0, c_a), (.36, c_b), (.72, c_fin)], 15: [(0, c_cta), (.5, v_humain)]}
PLAN_CHOIX, CHOIX_ANIME, ICONES = 14, True, {"A": (12, .1), "B": (13, .1)}
DEC, PARLANTS = {}, ()
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(18)}
CAMERA.update({"v_genoux_c": [(0, 1.03, 540, 960, "c"), (.3, 1.3, 540, 820, "c"), (.62, 1.03, 540, 1000, "c")], "v_roi": [(0, 1.03, 540, 960, "c"), (.34, 1.4, 540, 760, "c"), (.66, 1.08, 540, 960, "choc")],
               "v_bras_c": [(0, 1.03, 540, 960, "c"), (.22, 1.3, 680, 900, "c"), (.48, 1.05, 540, 960, "c")], "v_entoure": [(0, 1.03, 540, 960, "c")]})
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or c_fin)(t, el, ul).convert("RGB"); return im.point(LUT)
