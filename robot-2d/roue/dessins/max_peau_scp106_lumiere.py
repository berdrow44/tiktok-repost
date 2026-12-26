# « Et si tu te réveillais en SCP-106 ? » Une seule idée : aucun mur ne t'arrête, leur seule arme, c'est la lumière.
# Reprend les gestes validés de SCP-096 (gardes vivants, éclats en vraie 3D) avec TES mains noires et gluantes, et des plans neufs.
# Poupées de dessin animé : joints gris en plastique, jamais d'organe, de colonne ni de squelette ; encre noire à peine.
import importlib.util, inspect, math, os, sys
from PIL import ImageEnhance
ICI_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI_); sys.path.insert(0, os.path.dirname(ICI_))
def _charger(nom):
    s = importlib.util.spec_from_file_location("g106_" + nom, os.path.join(ICI_, nom + ".py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m); return m
D = _charger("max_peau_scp096_3d"); C_ = D.C_; B = C_.B
globals().update({k: v for k, v in vars(D).items() if not k.startswith("__")})
B.F.TL = lambda s: TL(s)                                # le panneau du couloir dit bien SECTEUR 106

langue.DE.update({"AU SECOURS !": "HILFE!", "FEU !": "FEUER!", "IL TRAVERSE !": "ER GEHT DURCH!", "LÂCHE-MOI !": "LASS MICH LOS!", "LA LUMIÈRE !": "DAS LICHT!", "ALLUMEZ TOUT !": "ALLES AN!",
                  "IL EST OÙ ?!": "WO IST ER?!", "DERRIÈRE !": "HINTER DIR!", "PAS LE DERNIER !": "NICHT DIE LETZTE!", "JOYEUX NOËL": "FROHE WEIHNACHTEN", "SECTEUR 106": "SEKTOR 106", "SORTIE": "AUSGANG"})

# ---- les moignons : des joints de poupée gris, pas d'os ----
exec(compile(inspect.getsource(B.morceaux).replace("(232, 226, 210)", "(112, 122, 134)").replace("(150, 140, 130)", "(62, 68, 80)"), "poupee", "exec"), B.__dict__)
def moignon(d, x, y, w, h, seed=1):
    d.ellipse([x - w, y - h, x + w, y + h], fill=ENCRE); d.ellipse([x - w * .72, y - h * .72, x + w * .72, y + h * .72], fill=(112, 122, 134)); d.ellipse([x - w * .3, y - h * .3, x + w * .3, y + h * .3], fill=(62, 68, 80))
C_.moignon = moignon
_CPX = {}
def coupe(sens):                                        # la poupée se sépare en deux : bord noir net, rien dedans
    if sens not in _CPX:
        sp = np.asarray(C_.corps()).copy(); yy, xx = np.mgrid[0:1800, 0:1800]; r = np.random.default_rng(3); z = np.interp(np.arange(1800), np.arange(0, 1801, 22), r.uniform(-9, 9, 82))
        ec = (yy - 985 - z[None, :] - (xx - 900) * .12) if sens in ("haut", "bas") else (xx - 900 - z[:, None]); ec = -ec if sens in ("haut", "gauche") else ec
        al = sp[..., 3] * (ec > 0); sp[(ec > 0) & (ec < 46), :3] = ENCRE; sp[(ec > 12) & (ec < 30), :3] = (112, 122, 134); sp[..., 3] = al; _CPX[sens] = Image.fromarray(sp, "RGBA")
    return _CPX[sens]
def fibres(*a, **k): pass                               # rien ne pend entre les deux morceaux

# ---- TES mains : noires, gluantes, très longues ----
PEAU = (82, 66, 52)
def _boudin(d, P, a, b, r0, r1, c):
    ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) + 1; nx, ny = -uy / L, ux / L
    d.polygon([P(a[0] + nx * r0, a[1] + ny * r0), P(b[0] + nx * r1, b[1] + ny * r1), P(b[0] - nx * r1, b[1] - ny * r1), P(a[0] - nx * r0, a[1] - ny * r0)], fill=c)
    for (x, y), r in ((a, r0), (b, r1)): X, Y = P(x, y); d.ellipse([X - r, Y - r, X + r, Y + r], fill=c)
def _croute(d, P, a, b, r0, r1, seed, n=26):            # plaques luisantes et croûtes sombres sur la peau
    r = np.random.default_rng(seed)
    for _ in range(n):
        v = r.random(); x, y = lerp(a, b, v); R = r0 + (r1 - r0) * v; x += r.uniform(-.6, .6) * R; y += r.uniform(-.3, .3) * R; q = R * r.uniform(.07, .2); X, Y = P(x, y)
        d.ellipse([X - q, Y - q * .75, X + q, Y + q * .75], fill=(36, 27, 21) if r.random() < .6 else (128, 106, 82))
def _bave(d, P, x, y, L, g):                             # un fil noir qui pend
    d.line([P(x, y), P(x + 3, y + L)], fill=(14, 10, 8), width=max(3, int(g * .05))); X, Y = P(x + 3, y + L); q = g * .045; d.ellipse([X - q, Y - q, X + q, Y + q * 1.7], fill=(14, 10, 8))
def griffe(img, main, coude, gros=140, doigts=2.2, rouges=0.0):
    g = gros * .9; c = PEAU; dk = (30, 22, 18); ims, d, P = calque(-300, -200, W + 300, H + 500, 1.0, c); cote = 1 if main[0] > 540 else -1
    mi = lerp(coude, main, .5); mi = (mi[0] + cote * 46, mi[1]); _boudin(d, P, coude, mi, g * .50, g * .30, c); _boudin(d, P, mi, main, g * .30, g * .22, c); _croute(d, P, coude, mi, g * .5, g * .3, 5); _croute(d, P, mi, main, g * .3, g * .22, 6)
    A0 = math.atan2(main[1] - mi[1], main[0] - mi[0]); at = lambda q, a, l: (q[0] + math.cos(a) * l, q[1] + S(a) * l)
    paume = at(main, A0, g * .24); _boudin(d, P, main, paume, g * .24, g * .38, c); _croute(d, P, main, paume, g * .26, g * .38, 7, 16)
    for i, (o, l) in enumerate(((-.62, .9), (-.21, 1.12), (.2, 1.08), (.6, .86), (-cote * 1.4, .66))):
        cr = .12 * S(M.NOW * 5 + i * 1.3); p0 = at(paume, A0 + o, g * .30); p1 = at(p0, A0 + o * .75 + cr, g * .42 * l * doigts * .62); p2 = at(p1, A0 + o * .4 + cr * 2, g * .36 * l * doigts * .62); p3 = at(p2, A0 + o * .2 + cr * 3, g * .24 * l * doigts * .62)
        for a_, b_, r0, r1 in ((p0, p1, .125, .10), (p1, p2, .10, .075), (p2, p3, .075, .022)): _boudin(d, P, a_, b_, g * r0 * 1.2, g * r1 * 1.2, dk); _boudin(d, P, a_, b_, g * r0, g * r1, c)
        for q in (p1, p2): X, Y = P(*q); z = g * .095; d.ellipse([X - z, Y - z, X + z, Y + z], fill=(106, 86, 68), outline=dk, width=max(2, int(g * .02)))
        if i in (1, 3): _bave(d, P, p2[0], p2[1], g * (.35 + .25 * ((M.NOW * .9 + i * .3) % 1)), g)
    _bave(d, P, mi[0], mi[1] + g * .22, g * .55, g)
    lumiere(d=(-.2, -.8), rim=(236, 214, 180), sh=(10, 6, 12), ks=.7, kr=.6, cast=.4, co=(16, 20)); relief(img, ims, -300, -200, 900, 1.0)
def poing(img, c, axe, ep, coude, gros, ferme, partie):
    """ta main noire qui empoigne un membre : "fond" = le bras, "avant" = les longs doigts refermés par-dessus"""
    col = PEAU; g = gros * .9; dk = (30, 22, 18); ux, uy = math.cos(axe), S(axe); vx, vy = -uy, ux
    if (coude[0] - c[0]) * vx + (coude[1] - c[1]) * vy < 0: vx, vy = -vx, -vy
    at = lambda i, v: (c[0] + ux * i + vx * v, c[1] + uy * i + vy * v); ims, d, P = calque(-300, -200, W + 300, H + 500, 1.0, col)
    if partie == "fond":
        w = at(0, ep * .5 + g * .45); _boudin(d, P, coude, w, g * .50, g * .24, col); _boudin(d, P, w, at(0, 0), g * .26, g * .34, col); _croute(d, P, coude, w, g * .5, g * .25, 5)
    else:
        f = cl(ferme)
        for i in range(4):
            o = (i - 1.5) * g * .27; base = at(o, ep * .5 + g * .12); mil = at(o * 1.08, -ep * .2 - g * .2 * (1 - f)); bout_ = at(o * 1.15, -ep * .72 - g * (.1 + .55 * (1 - f)))
            for a, b, r0, r1 in ((base, mil, .12, .10), (mil, bout_, .10, .035)): _boudin(d, P, a, b, g * r0 * 1.2, g * r1 * 1.2, dk); _boudin(d, P, a, b, g * r0, g * r1, col)
            X, Y = P(*mil); z = g * .095; d.ellipse([X - z, Y - z, X + z, Y + z], fill=(106, 86, 68), outline=dk, width=max(2, int(g * .02)))
    lumiere(d=(-.2, -.8), rim=(236, 214, 180), sh=(10, 6, 12), ks=.7, kr=.6, cast=.35, co=(14, 18)); relief(img, ims, -300, -200, 900, 1.0)
for _m in (B, C_, D): _m.griffe, _m.poing, _m.coupe, _m.fibres, _m.OS = griffe, poing, coupe, fibres, PEAU
def mains(img, t, haut=1500, ec=300, gros=230, k=9, d_=2.0):
    for s in (-1, 1): griffe(img, (540 + s * ec + 8 * S(t * k + s), haut + 16 * S(t * (k - 2) + s)), (540 + s * 720, 2500), gros, d_)

# ---- ton visage : le Vieil Homme (sans les traits en forme de côtes) ----
G = _charger("max_scp106_loup_garou")
_src = inspect.getsource(G.vieux); _a = _src.index("    for i in range(6):"); _b = _src.index("\n", _src.index("d.line([A(s * .012, v)", _a)) + 1
exec(compile((_src[:_a] + _src[_b:]).replace("horreur(ims, 106, .8, .85)", "horreur(ims, 106, .2, .7)").replace("(30, 8, 6)", "(10, 8, 9)"), "vieux", "exec"), G.__dict__)
tache, vieux = G.tache, G.vieux
def visage(img, t, h=3400, y=930, rire=.6, tilt=0.0):
    froid(1.0, (0, -1)); vieux(img, 540, y + .80 * h, h, rire=rire, aL=(30, 30), aR=(30, 30), tilt=tilt + .06 * S(t * 3), yeux=.9)
    img.paste(ImageEnhance.Color(img).enhance(.45))
def reflet(img):                                        # des traînées claires : c'est une vitre, c'est TON reflet
    d = ImageDraw.Draw(img, "RGBA"); [d.polygon([(x, 0), (x + 120, 0), (x - 420, H), (x - 540, H)], fill=(220, 240, 245, 24)) for x in (620, 900)]; return img

# ---- décors ----
def hall(t, z=2.0, flou_=0.0, sp=(), champ=80, y=.42, tangage=-.03, v=.3, **o):
    img = F.vue(marche(Cam(z=z, y=y, champ=champ, tangage=tangage, lampe=.95), t, v, 1.2), t, list(sp)); return flou(img, flou_) if flou_ else img
def _mur(seed=6, col=(126, 138, 144)):
    img = Image.new("RGB", (W, H), shade_of(col, .5)); d = ImageDraw.Draw(img); r = np.random.default_rng(seed)
    for j, y in enumerate(range(0, H, 320)):
        for x in range(-270 * (j % 2), W, 540):
            k = jit(col, r, 9); d.rounded_rectangle([x + 8, y + 8, x + 532, y + 312], 26, fill=k); d.line([(x + 30, y + 24), (x + 510, y + 24)], fill=light_of(k, .35), width=8)
            for a, b in ((40, 40), (500, 40), (40, 280), (500, 280)): d.ellipse([x + a - 14, y + b - 14, x + a + 14, y + b + 14], fill=light_of(k, .25), outline=shade_of(k, .5), width=4)
    lueur(img, 540, 620, 900, (255, 236, 200), .25); return img
def mur(): return une_fois("mur106", _mur).copy()
def ronds(img, x, y, q, k=1.0, col=(20, 12, 8)):        # la surface avale : des ronds noirs qui s'écartent
    d = ImageDraw.Draw(img)
    for j in range(3):
        v = q - j * .18
        if 0 < v < 1: rx = 60 + 620 * v * k; d.ellipse([x - rx, y - rx * .8, x + rx, y + rx * .8], outline=col, width=max(3, int(30 * (1 - v))))
def bille(img, x, y, q=30): d = ImageDraw.Draw(img); d.ellipse([x - q * .7, y - q, x + q * .7, y + q], fill=(214, 168, 70), outline=ENCRE, width=4)
def flaque_sol(img, t, x, y, rx, ry, seed=5): return tache(img, x, y, rx, ry, t, seed)

# ================= plans =================
def v_hook(t, e, u):                                    # image 1 : un garde dans tes deux mains… tu tires, il se sépare en deux
    Dur = duree(e, u); T0 = .46; q = max(0, (u - T0) * Dur); tire = vite(u, 0, T0); img = hall(t, 2.0, 2.0, [(garde(t, "peur"), -1.0, 6.4, 1.8), (garde(t + .3, "peur"), 1.05, 7.0, 1.8)])
    flaque_sol(img, t, 540, 1760, 420, 130); k = 1.05; tr = (5 + 10 * tire) * (q == 0); x = 540 + tr * S(t * 43); y = 930; qq = 1 - math.exp(-6 * q)
    if not q:
        etire = 1 + .10 * tire; coller(img, C_.corps(), x, y, 3 * S(t * 19), k * etire, kx=1 / etire); haut = (x, y - 130 * k * etire); bas = (x, y + 230 * k * etire)
    else:
        coller(img, coupe("bas"), x - 40 * qq, y + 290 * qq, -14 * qq + 3 * S(t * 23), k); coller(img, coupe("haut"), x + 40 * qq, y - 190 * qq, 16 * qq + 3 * S(t * 29), k)
        haut = (x + 40 * qq, y - 130 * k - 190 * qq); bas = (x - 40 * qq, y + 230 * k + 290 * qq); gicle(img, x, y + 70, q, 0, 6.2, 34, 700, 7)
    griffe(img, (haut[0] + 250, haut[1] + 110), (1300, haut[1] + 520), 250, 1.7); griffe(img, (bas[0] - 180, bas[1] + 30), (-150, bas[1] + 620), 260, 1.7)
    bulle(img, 290, 300, "AU SECOURS !", pop(u, .0, .55), (150, 100)); q and bulle(img, 560, 300, "PITIÉ !", pop(u, .66), (0, 100), 80); return secoue(flash(img, .7 * pousse(q, 12)), t, 5 + 12 * tire * (q == 0) + 34 * pousse(q, 6))

# ---- la rafale : tu découvres ce corps ----
def r_yeux(t, e, u): img = hall(t, 2.2, 7); mains(img, t, 1500, 320); return paupiere(img, .95 * (1 - vite(u, 0, .6)))
def r_mur(t, e, u):                                     # ta main claque sur le mur : une tache noire
    img = mur(); k = vite(u, 0, .35); u > .34 and tache(img, 540, 760, 320 * vite(u, .34, 1), 380 * vite(u, .34, 1), t, 9); griffe(img, (1120 - 580 * k, 1500 - 640 * k), (1300, 2400), 330, 1.9); return secoue(img, t, 4 + 34 * pic(u, .38, .2))
def r_paumes(t, e, u):
    img = hall(t, 2.4, 6)
    for s in (-1, 1): griffe(img, (540 + s * (270 - 60 * u) + 9 * S(t * 31 + s), 1100 + 12 * S(t * 27)), (540 + s * 640, 2350), 300, 1.8 + .3 * S(t * 12 + s))
    return secoue(img, t, 8)
def r_doigts(t, e, u):                                  # gros plan : des fils noirs entre tes doigts
    img = flou(mur(), 9); griffe(img, (330 - 30 * u, 1150), (-160, 2300), 430, 1.6); griffe(img, (760 + 30 * u, 1080), (1250, 2300), 430, 1.6); d = ImageDraw.Draw(img)
    for i in range(5):
        y = 640 + 110 * i; pts = [(330 + 440 * v, y - 60 * i * v + (130 + 40 * i) * math.sin(v * 3.14) * (.5 + .5 * u)) for v in np.linspace(0, 1, 18)]; d.line(pts, fill=(14, 10, 8), width=max(4, int(22 - 14 * u)), joint="curve")
    return secoue(img, t, 8)
def r_visage(t, e, u): img = flou(mur(), 12); visage(img, t, 2900 + 500 * u, 920, .3 + .3 * u); return secoue(reflet(img), t, 8)
def r_oeil(t, e, u): img = flou(mur(), 14); visage(img, t, 6200 + 600 * u, 1050, .6); return secoue(reflet(img), t, 9)
def r_pieds(t, e, u):                                   # tes pieds : le sol fond sous toi
    img = hall(t, 1.8, 2, tangage=-.55); tache(img, 540, 1280, 200 + 320 * u, 90 + 150 * u, t, 12); d = ImageDraw.Draw(img)
    for s in (-1, 1): griffe(img, (540 + s * 150, 1330 + 70 * u + 14 * S(t * 19 + s)), (540 + s * 400, 2500), 300, .9)
    return secoue(img, t, 9)
def r_cri(t, e, u): img = flou(mur(), 10); visage(img, t, 3200 + 900 * u, 900, 1.0); return secoue(traits(img, t, .7), t, 28)

# ---- tu traverses le mur ----
def v_traverse(t, e, u):
    if u < .58:
        img = mur(); k = vite(u, .06, .5); tache(img, 540, 900, 90 + 470 * k, 130 + 620 * k, t, 6); ronds(img, 540, 900, vite(u, .1, .58))
        for s in (-1, 1): griffe(img, (540 + s * (300 - 190 * k), 1560 - 620 * k), (540 + s * 720, 2500), 300 - 60 * k, 1.7)
        k2 = vite(u, .46, .58); img = cam(img, t, 1 + 1.0 * k2, (540, 900), 4); return Image.blend(img, Image.new("RGB", (W, H), (10, 7, 5)), k2)
    q = (u - .58) / .42; img = hall(t, .6 + 1.6 * vite(q, 0, 1), 0, [(garde(t, "peur"), -.7, 6.0, 1.8), (garde(t + .3, "peur"), .2, 7.0, 1.8), (garde(t + .5, "peur"), .9, 6.4, 1.8)])
    if q < .55:
        o = vite(q, 0, .55); m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse([540 - 1300 * o, 900 - 1700 * o, 540 + 1300 * o, 900 + 1700 * o], fill=0); img.paste((10, 7, 5), (0, 0), m.filter(ImageFilter.GaussianBlur(20)))
    mains(img, t, 1640, 340, 210); bulle(img, 540, 330, "IL TRAVERSE !", pop(q, .25), (0, 110)); return secoue(img, t, 8)

# ---- ils tirent : les balles s'enfoncent en toi ----
def v_tirs(t, e, u):
    img = hall(t, 1.6 + 1.0 * u, 0, []); rec = 14 * abs(S(t * 27))
    for x, y, k in ((230, 1300, .62), (850, 1300, .62), (540, 1350 + 60 * u, .82 + .1 * u)):
        coller(img, tireur(), x, y + rec, 3 * S(t * 21 + x), k, PIED); feu(img, x - 6, y - int(560 * k / .78) + rec, t + x, int(200 * k))
    d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30)); [d.line([(x, 760), (x + r.uniform(-300, 300), 760 + r.uniform(300, 900))], fill=(255, 236, 160), width=11) for x in (230, 540, 850)]
    mains(img, t, 1680, 360, 200, 17); bulle(img, 540, 330, "FEU !", pop(u, .04), (0, 90), 90); return secoue(img, t, 11)
def v_noie(t, e, u):                                    # ta poitrine noire : les balles s'y noient
    img = flou(hall(t, 2.6, 0, [(garde(t, "peur"), -.6, 6.4, 1.8)]), 8); tache(img, 540, 1500, 640, 760, t, 14); r = np.random.default_rng(8)
    for i in range(11):
        a = i * .08; q = (u - a) * 3.6; x, y = 540 + r.uniform(-340, 340), r.uniform(1050, 1650)
        if 0 < q < .35: bille(img, x + (1 - q / .35) * r.uniform(-80, 80), y - 500 * (1 - q / .35), 34)
        elif q >= .35: ronds(img, x, y, (q - .35) * 1.3, .34, (132, 104, 82)); q < .9 and bille(img, x, y + 24 * (q - .35), max(3, 34 * (1 - (q - .35) * 1.8)))
    for s in (-1, 1): griffe(img, (540 + s * 420, 1180 - 90 * u + 12 * S(t * 33 + s)), (540 + s * 800, 2500), 250, 1.6)
    return secoue(img, t, 9)

# ---- ta main sort du mur et lui prend le bras ----
def v_bras_mur(t, e, u):
    Dur = duree(e, u); T0 = .66; q = max(0, (u - T0) * Dur); qq = 1 - math.exp(-6 * q); img = mur(); k = .92
    fuite = vite(u, 0, .28); x = 960 - 300 * fuite + 7 * S(t * 41) * (q == 0); y = 930 - 30 * abs(S(t * 17)) * (u < .3)
    tx, ty = 90, 760; sort = vite(u, .2, .4); tire = vite(u, .42, T0); tache(img, tx, ty, 90 + 190 * vite(u, .1, .3), 140 + 260 * vite(u, .1, .3), t, 8)
    ep = (x - .142 * GH * k, y - .10 * GH * k)
    if not q:
        coller(img, C_.corps(), x + 60 * tire, y, 4 * S(t * 19) - 8 * tire, k)
        if sort > 0: griffe(img, (lerp((tx, ty), (ep[0] - 60, ep[1] + 150), sort)[0], lerp((tx, ty), (ep[0] - 60, ep[1] + 150), sort)[1]), (-420, ty - 60), 250, 1.6)
    else:
        coller(img, C_.corps(("brasG",), ("brasG",)), x + 110 * qq, y + 20 * qq + 5 * S(t * 23), 12 * qq, k)
        bx, by = ep[0] - 330 * qq, ep[1] + 160 * qq; coller(img, C_.piece("brasG", 3), bx, by, -34 * qq + 5 * S(t * 27), k * 1.35); griffe(img, (bx - 50, by + 150), (-420, ty - 60), 250, 1.6); gicle(img, ep[0] + 40, ep[1], q, 3.14, .8, 20, 600, 9)
    bulle(img, 560, 330, "LÂCHE-MOI !", pop(u, .34, T0), (90, 110)); q and bulle(img, 560, 330, "AU SECOURS !", pop(u, .78), (90, 110)); return secoue(flash(img, .6 * pousse(q)), t, 5 + 8 * tire * (q == 0) + 32 * pousse(q, 6))

# ---- la porte d'acier : la rouille noire, puis elle éclate ----
def v_porte_eclate(t, e, u):
    img = D.v_acier3d(t, e, u)
    if u < .50:
        k = vite(u, .06, .48)
        for x, y, s, z in ((330, 880, 1.0, 3), (760, 1180, .8, 5), (560, 520, .7, 7)): k > .08 and tache(img, x, y, 190 * k * s, 230 * k * s, t, z)
    return img

# ---- les projecteurs : la seule chose qui te fait mal ----
def projo(img, x, y, t, on, r=120):
    d = ImageDraw.Draw(img); d.line([(x, y), (x, y + r * 3.2)], fill=(30, 32, 36), width=26); d.ellipse([x - r - 22, y - r - 22, x + r + 22, y + r + 22], fill=(40, 44, 50))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 226) if on else (92, 104, 112))
    if on: lueur(img, x, y, r * 4.2, (255, 246, 210), .95)
    else: d.arc([x - r * .7, y - r * .7, x + r * .7, y + r * .7], 180, 270, fill=(190, 204, 212), width=14)
PROJ = ((230, 760), (850, 760), (540, 620))
def v_projecteurs(t, e, u):
    img = assombrir(hall(t, 2.0, 2, []), .45); on = [u > a for a in (.14, .28, .42)]
    for (x, y), o in zip(PROJ, on): projo(img, x, y, t, o)
    coller(img, bras_haut(int(t * 9) % 2), 540, 1500, 0, .62, PIED)
    k = vite(u, .45, .7)
    for s in (-1, 1): griffe(img, (540 + s * (420 - 270 * k) + 12 * S(t * 37 + s) * k, 1800 - 620 * k), (540 + s * 760, 2500), 270, 1.7)
    img = flash(img, .55 * vite(u, .42, .6) * (.75 + .25 * S(t * 24))); d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(int(t * 8))
    for i in range(16 if u > .55 else 0): x, y = r.uniform(160, 920), r.uniform(880, 1500); q = r.uniform(30, 90); d.ellipse([x - q, y - q - 200 * ((t + i * .1) % 1), x + q, y + q - 200 * ((t + i * .1) % 1)], fill=(230, 230, 226, 70))
    bulle(img, 540, 330, "ALLUMEZ TOUT !", pop(u, .04), (0, 110)); return secoue(img, t, 5 + 16 * vite(u, .45, .7))

# ---- tu plonges dans le sol… et tu ressors derrière eux ----
def dos(img, x, y, h, t, peur=False):
    froid(1.0, (0, -1)); ombre_sol(img, x, y, h * .2, h * .035, .6); perso(img, x, y, h, 'garde', back=True, aL=(52, 110), aR=(52, 110))
def v_sol(t, e, u):
    if u < .46:
        k = vite(u, 0, .4); img = hall(t, 2.0, 1, tangage=-.55 - .2 * k); tache(img, 540, 1150, 220 + 560 * k, 130 + 420 * k, t, 12); ronds(img, 540, 1150, vite(u, .05, .46), 1.0, (130, 100, 80))
        for s in (-1, 1): griffe(img, (540 + s * (330 - 90 * k), 1150 + 500 * k), (540 + s * 740, 2500), 260 * (1 - .3 * k), 1.6)
        return secoue(Image.blend(img, Image.new("RGB", (W, H), (8, 5, 4)), vite(u, .34, .46)), t, 8)
    q = (u - .46) / .54; y0 = 260 * (1 - vite(q, 0, .5)); img = hall(t, 2.4, 1.5, tangage=-.02, y=.42 - .9 * (1 - vite(q, 0, .5)))
    for x, y in PROJ: projo(img, x, y - 80, t, True, 80)
    for x, k in ((250, 1.0), (830, .94), (540, .86)): dos(img, x + 6 * S(t * 23 + x), 1560 + y0, 760 * k, t)
    flaque_sol(img, t, 540, 1860, 520, 160, 16); mains(img, t, 2000 - 420 * vite(q, .2, .8), 360, 240)
    bulle(img, 340, 330, "IL EST OÙ ?!", pop(q, .06, .55), (60, 110)); bulle(img, 700, 330, "DERRIÈRE !", pop(q, .6), (-60, 110)); return secoue(Image.blend(img, Image.new("RGB", (W, H), (8, 5, 4)), 1 - vite(q, 0, .3)), t, 8)

# ---- tu le tires dans ta flaque : seule la jambe vient ----
def v_jambe(t, e, u):
    Dur = duree(e, u); T0 = .60; q = max(0, (u - T0) * Dur); qq = 1 - math.exp(-6 * q); img = hall(t, 2.2, 2.5); k = .95; tire = vite(u, .2, T0)
    flaque_sol(img, t, 540, 1650, 520, 230, 5); d = ImageDraw.Draw(img); d.rounded_rectangle([60, 420, 1020, 462], 18, fill=(150, 160, 170), outline=ENCRE, width=6)
    x = 540 + 8 * S(t * 41) * (q == 0); y = 850 + 120 * tire * (q == 0) - 130 * qq
    hx, hy = x - .058 * GH * k, y + .165 * GH * k
    if not q:
        coller(img, C_.corps(), x, y, 3 * S(t * 17), k)
        g = vite(u, .06, .2); px, py = hx - 10, lerp((0, 1700), (0, hy + 160), g)[1]; griffe(img, (px - 40, py + 40), (-200, 2450), 250, 1.5); griffe(img, (px + 150, py + 110), (1280, 2450), 220, 1.4)
    else:
        coller(img, C_.corps(("jambeG",), ("jambeG",)), x + 70 * qq, y + 6 * S(t * 25), 14 * qq + 6 * S(q * 9) * math.exp(-q), k)
        jy = hy + 340 * min(1, q * 2.2); coller(img, C_.piece("jambeG", 3), hx - 130 * qq, jy, 18 * qq + 5 * S(t * 23), k * 1.2); griffe(img, (hx - 150 * qq - 30, jy + 110), (-200, 2450), 250, 1.5); gicle(img, hx + 30, hy, q, 1.57, .7, 18, 500, 71)
        flaque_sol(img, t, 540, 1900, 560, 150, 7)
    bulle(img, 540, 260, "LÂCHE-MOI !", pop(u, .08, T0), (0, 80), 60); q and bulle(img, 540, 260, "AU SECOURS !", pop(u, .70), (0, 80), 60); return secoue(flash(img, .6 * pousse(q)), t, 5 + 9 * tire * (q == 0) + 32 * pousse(q, 6))

# ---- tu casses les projecteurs un par un ----
def v_casse(t, e, u):
    T = (.18, .40, .62); noir = sum(u > a for a in T); img = assombrir(hall(t, 2.2, 3), .18 + .2 * noir)
    for (x, y), a in zip(PROJ, T):
        projo(img, x, y + 180, t, u < a, 130)
        if u > a: q = (u - a) * 4; debris(img, q * .5 + .05, 26, x, y + 180, (206, 232, 238), 1500, int(x), 1400, (10, 40)); etincelle(img, x, y + 180, q, 3.0)
    k = [vite(u, a - .13, a) - vite(u, a + .02, a + .13) for a in T]
    for (x, y), v in zip(PROJ, k):
        s = 1 if x > 540 else -1; v > 0 and griffe(img, lerp((540 + s * 360, 1900), (x, y + 260), v), (540 + s * 760, 2600), 270, 1.6)
    mains(img, t, 1900 - 80 * noir, 420, 170) if max(k) <= 0 else None; q = (u - .72) / .28; img = assombrir(img, .45 * vite(u, .7, .95)); return secoue(flash(img, .5 * max(pic(u, a, .05) for a in T)), t, 6 + 30 * max(pic(u, a + .02, .07) for a in T))
def etincelle(img, x, y, q, k=1.0):
    if q <= 0 or q > 1: return
    d = ImageDraw.Draw(img); L = 120 * k
    for i in range(8): a = i * .785 + .3; d.line([(x + math.cos(a) * L * q, y + S(a) * L * q), (x + math.cos(a) * L * (q + .45 * (1 - q)), y + S(a) * L * (q + .45 * (1 - q)))], fill=(255, 240, 170), width=max(2, int(14 * (1 - q) * k)))

# ---- leur chef : tu le soulèves… et tu l'envoies dans le mur ----
def v_lance(t, e, u):
    Dur = duree(e, u); T0 = .42; q = max(0, (u - T0) * Dur); v = vite(u, T0, .62); img = mur(); mont = vite(u, 0, .22)
    if v < 1:
        x = 540 + 14 * S(t * 41) * (q == 0) + 60 * v; y = 1150 - 220 * mont - 260 * v; k = 1.0 - .5 * v
        coller(img, bras_haut(int(t * 12) % 2), x, y + 330 * k, 6 * S(t * 19) + 260 * v, k, (-10, 120))
        if v < .25:
            for s in (-1, 1): griffe(img, (x + s * 230, y + 310), (540 + s * 720, 2500), 250, 1.6)
    else:
        imp = (600, 670); qq = q - (.62 - T0) * Dur; tache(img, imp[0], imp[1], 270, 340, t, 17)
        d = ImageDraw.Draw(img); r = np.random.default_rng(9)
        for a in np.arange(.1, 6.28, .55): L = [(imp[0] + 230 * math.cos(a), imp[1] + 290 * S(a))]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.6, .6)) * 90, L[-1][1] + S(a + r.uniform(-.6, .6)) * 90)) for _ in range(3)]; d.line(L, fill=(50, 56, 62), width=10)
        sq = .80 + .2 * math.exp(-qq * 3) * S(qq * 22); gl = 260 * max(0, qq - .7) ** 2; coller(img, bras_haut(0), imp[0], imp[1] + 260 + gl, 8, .5, (-10, 120), kx=1 / sq)
        for i in range(4):
            a = t * 6 + i * 1.57; sx, sy = imp[0] + 170 * math.cos(a), imp[1] - 260 + gl + 45 * S(a); d = ImageDraw.Draw(img); d.polygon([(sx + (34 if j % 2 == 0 else 14) * math.cos(j * .628), sy + (34 if j % 2 == 0 else 14) * S(j * .628)) for j in range(10)], fill=(255, 224, 90), outline=ENCRE)
        mains(img, t, 1620, 360, 230, 7)
    bulle(img, 540, 330, "PITIÉ !", pop(u, .04, T0), (0, 100), 74)
    k = pic(u, .63, .09); return secoue(flash(img, .6 * pic(u, .63, .05)), t, 5 + 36 * k)

# ---- la ville au-dessus ----
def ville_(t, monte=0.0):
    img = Image.new("RGB", (W, H), (16, 24, 52)); d = ImageDraw.Draw(img); r = np.random.default_rng(3)
    for i in range(80): x, y = r.uniform(0, W), r.uniform(0, 900); s = r.uniform(2, 6); d.ellipse([x - s, y - s, x + s, y + s], fill=(240, 244, 255))
    d.ellipse([770, 200, 940, 370], fill=(250, 244, 214)); lueur(img, 855, 285, 360, (250, 244, 214), .5); d = ImageDraw.Draw(img)
    for x, w_, h_ in ((-40, 260, 700), (220, 200, 520), (420, 250, 880), (670, 190, 600), (850, 280, 760)):
        y = 1420 - h_; d.rectangle([x, y, x + w_, 1420], fill=(30, 34, 54)); d.polygon([(x - 14, y), (x + w_ / 2, y - 110), (x + w_ + 14, y)], fill=(236, 242, 252))
        for i in range(x + 30, x + w_ - 50, 76):
            for j in range(int(y) + 40, 1380, 108): d.rectangle([i, j, i + 40, j + 54], fill=(255, 208, 112) if r.random() < .6 else (50, 58, 84))
    d.rectangle([0, 1420, W, H], fill=(206, 218, 236)); pts = [(x, 640 + 90 * math.sin(x / 170)) for x in range(0, W + 40, 40)]; d.line(pts, fill=(20, 30, 24), width=10)
    for i, (x, y) in enumerate(pts[::2]): c = ((240, 80, 60), (250, 200, 70), (90, 210, 120), (100, 170, 250))[(i + int(t * 4)) % 4]; d.ellipse([x - 18, y, x + 18, y + 44], fill=c); lueur(img, x, y + 22, 60, c, .5); d = ImageDraw.Draw(img)
    d.text((540, 540), TL("JOYEUX NOËL"), font=police(58), fill=(255, 236, 190), anchor="mm"); d = ImageDraw.Draw(img)
    for i in range(70): x, y = (r.uniform(0, W) + 30 * S(t + i)) % W, (r.uniform(0, H) + t * 190) % H; d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(236, 242, 255))
    return img
def grille(img, k):                                      # la bouche d'égout : tu la soulèves pour voir
    o = Image.new("L", (W, H), 255); ImageDraw.Draw(o).ellipse([540 - 420 - 700 * k, 900 - 520 - 900 * k, 540 + 420 + 700 * k, 900 + 520 + 900 * k], fill=0); img.paste((14, 12, 12), (0, 0), o.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(img)
    for i in (-1.8, 1.8): x = 540 + i * 170 * (1 + 2.4 * k); k < .8 and d.line([(x, 380 - 900 * k), (x, 1420 + 900 * k)], fill=(48, 40, 36), width=44)
    return img
def v_ville(t, e, u):
    k = vite(u, .5, .9); img = grille(ville_(t), k)
    for s in (-1, 1): griffe(img, (540 + s * (300 + 120 * k), 1560 - 200 * vite(u, 0, .35) + 120 * k), (540 + s * 700, 2500), 290, 1.7)
    return secoue(img, t, 4 + 8 * k)
def v_noir(t, e, u):                                    # le site plongé dans le noir : des casques partout
    img = assombrir(hall(t, 2.0 + .8 * u, 0, tangage=-.18), .55); d = ImageDraw.Draw(img)
    for x, y, a in ((270, 1420, 1.0), (780, 1300, .8), (560, 1180, .55)):
        d.ellipse([x - 170 * a, y - 12 * a, x + 170 * a, y + 52 * a], fill=(8, 8, 12)); d.pieslice([x - 130 * a, y - 130 * a, x + 130 * a, y + 130 * a], 180, 360, fill=(74, 86, 98), outline=ENCRE, width=6); d.rounded_rectangle([x - 148 * a, y - 14 * a, x + 148 * a, y + 24 * a], int(16 * a), fill=(46, 54, 64), outline=ENCRE, width=5); d.arc([x - 100 * a, y - 100 * a, x + 40 * a, y + 40 * a], 195, 262, fill=(176, 192, 204), width=int(12 * a))
    tache(img, 540, 1760, 420, 150, t, 21); mains(img, t, 1620, 370, 220, 5); return secoue(img, t, 5)
def v_sourire(t, e, u): img = assombrir(flou(mur(), 12), .5); visage(img, t, 3000 + 700 * u, 1120, .5 + .5 * u); return secoue(img, t, 6 + 8 * u)
def v_plafond_ville(t, e, u):                           # tu lèves la tête : de la musique, au-dessus de toi
    img = assombrir(hall(t, 2.4, 1, tangage=.45 + .1 * u), .4); d = ImageDraw.Draw(img); d.ellipse([330, 420, 750, 840], fill=(52, 46, 42), outline=(120, 108, 96), width=18)
    for i in range(-2, 3): d.line([(540 + i * 74, 450 + abs(i) * 24), (540 + i * 74, 810 - abs(i) * 24)], fill=(255, 214, 130), width=20)
    lueur(img, 540, 630, 460, (255, 214, 140), .5 + .2 * S(t * 11)); d = ImageDraw.Draw(img)
    for i in range(6): q = (t * .8 + i / 6) % 1; x = 540 + 320 * S(i * 2.3) * q; y = 700 + 600 * q; d.ellipse([x - 24, y - 16, x + 14, y + 16], fill=(255, 236, 180)); d.line([(x + 12, y), (x + 12, y - 90), (x + 44, y - 66)], fill=(255, 236, 180), width=9)
    mains(img, t, 1700, 350, 200, 6); return secoue(img, t, 5)

def v_tetes2(t, e, u): return bulle(C_.v_tetes(t, e, u), 540, 330, "AU SECOURS !", pop(u, .02, .32), (0, 110))

SHOTS = {0: [(0, v_hook)], 1: [(j / 8, g) for j, g in enumerate((r_yeux, r_mur, r_paumes, r_doigts, r_visage, r_oeil, r_pieds, r_cri))], 2: [(0, v_traverse)], 3: [(0, v_tirs), (.48, v_noie)],
         4: [(0, v_bras_mur)], 5: [(0, D.v_genoux)], 6: [(0, D.v_crepe)], 7: [(0, v_porte_eclate)], 8: [(0, v_projecteurs)], 9: [(0, v_sol)], 10: [(0, v_jambe)], 11: [(0, v_tetes2)], 12: [(0, v_casse)],
         13: [(0, D.v_porte_tenue)], 14: [(0, D.v_bois3d)], 15: [(0, v_lance)], 16: [(0, v_plafond_ville), (.42, v_ville)], 17: [(0, v_ville), (.45, v_noir), (.80, v_sourire)], 18: [(0, v_sourire), (.55, v_noir)]}
PLAN_CHOIX, CHOIX_ANIME, ICONES = 17, True, {"A": (16, .75), "B": (12, .95)}
DEC, PARLANTS = {}, ()
def _cam(*c): return [(a, z, 540, y, m) for a, z, y, m in c]
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(20)}
CAMERA.update({"v_genoux": _cam((0, 1.03, 960, "c"), (.22, 1.28, 800, "c"), (.45, 1.03, 1000, "c"), (.68, 1.25, 780, "choc")),
               "v_crepe": _cam((0, 1.03, 960, "c"), (.56, 1.08, 1000, "choc")), "v_projecteurs": _cam((0, 1.03, 960, "c"), (.45, 1.22, 1000, "choc"))})
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or v_sourire)(t, el, ul).convert("RGB"); return im.point(LUT)
