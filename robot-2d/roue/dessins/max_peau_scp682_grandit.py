# « Et si tu te réveillais en SCP-682, dans sa cuve d'acide ? » Une seule idée : tout ce qu'ils te font te rend plus fort.
# Reprend les gestes validés de SCP-096 (gardes vivants, éclats en vraie 3D) avec TES pattes de reptile, un décor et des plans neufs.
# Poupées de dessin animé : joints gris en plastique, jamais d'organe, de colonne ni de squelette ; encre noire à peine.
import importlib.util, inspect, math, os, sys
ICI_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI_); sys.path.insert(0, os.path.dirname(ICI_))
def _charger(nom):
    s = importlib.util.spec_from_file_location("g682_" + nom, os.path.join(ICI_, nom + ".py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m); return m
D = _charger("max_peau_scp096_3d"); C_ = D.C_; B = C_.B
globals().update({k: v for k, v in vars(D).items() if not k.startswith("__")})

langue.DE.update({"PLUS D'ACIDE !": "MEHR SÄURE!", "FEU !": "FEUER!", "LES FLAMMES !": "FLAMMEN!", "GELEZ-LE !": "EINFRIEREN!", "AU SECOURS !": "HILFE!", "IL EST TROP GRAND !": "ER IST ZU GROSS!",
                  "NE BOUGE PLUS !": "KEINE BEWEGUNG!", "IL MORD !": "ER BEISST!", "CUVE 682": "BECKEN 682", "DANGER : ACIDE": "GEFAHR: SÄURE", "MINIMUM": "MINIMUM", "SORTIE": "AUSGANG"})

# ---- les moignons : des joints de poupée gris, pas d'os ----
for _nom in ("morceaux",):
    _src = inspect.getsource(getattr(B, _nom)).replace("(232, 226, 210)", "(112, 122, 134)").replace("(150, 140, 130)", "(62, 68, 80)")
    exec(compile(_src, "poupee", "exec"), B.__dict__)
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

# ---- TES pattes : écailles vertes, puis blindage, puis fourrure ----
PEAU = [0]
TEINTE = {0: (104, 134, 66), 1: (86, 104, 96), 2: (150, 140, 112)}
def _boudin(d, P, a, b, r0, r1, c):
    ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) + 1; nx, ny = -uy / L, ux / L
    d.polygon([P(a[0] + nx * r0, a[1] + ny * r0), P(b[0] + nx * r1, b[1] + ny * r1), P(b[0] - nx * r1, b[1] - ny * r1), P(a[0] - nx * r0, a[1] - ny * r0)], fill=c)
    for (x, y), r in ((a, r0), (b, r1)): X, Y = P(x, y); d.ellipse([X - r, Y - r, X + r, Y + r], fill=c)
def griffe(img, main, coude, gros=140, doigts=2.2, rouges=0.0):
    """ta patte : un gros avant-bras écailleux, une paume large, quatre doigts courts et épais à griffes courbes"""
    p = PEAU[0]; c = TEINTE[p]; g = gros * .92; dk, lt = shade_of(c, .55), light_of(c, .22); r = np.random.default_rng(int(gros) + (main[0] > 540))
    ims, d, P = calque(-300, -200, W + 300, H + 500, 1.0, c); cote = 1 if main[0] > 540 else -1
    mi = lerp(coude, main, .5); mi = (mi[0] + cote * 40, mi[1]); _boudin(d, P, coude, mi, g * .56, g * .42, c); _boudin(d, P, mi, main, g * .42, g * .34, c)
    A0 = math.atan2(main[1] - mi[1], main[0] - mi[0]); at = lambda q, a, l: (q[0] + math.cos(a) * l, q[1] + S(a) * l)
    paume = at(main, A0, g * .20); _boudin(d, P, main, paume, g * .36, g * .52, c)
    tips = []
    for i, (o, l) in enumerate(((-.66, .86), (-.22, 1.06), (.22, 1.06), (.66, .86), (-cote * 1.45, .66))):
        cr = .10 * S(M.NOW * 5 + i * 1.3); p0 = at(paume, A0 + o, g * (.34 if i < 4 else .40)); p1 = at(p0, A0 + o * .72 + cr, g * .34 * l * doigts * .62); p2 = at(p1, A0 + o * .42 + cr * 2, g * .27 * l * doigts * .62)
        _boudin(d, P, p0, p1, g * .19, g * .16, c); _boudin(d, P, p1, p2, g * .16, g * .125, c); tips.append((p2, A0 + o * .42 + cr * 2, p1))
    for (p2, a, p1) in tips:                              # griffes courbes, courtes
        courbe = -cote * .5; q1 = at(p2, a, g * .20); q2 = at(q1, a + courbe, g * .16)
        d.polygon([P(*at(p2, a - 1.57, g * .105)), P(*at(q1, a - 1.57, g * .055)), P(*q2), P(*at(q1, a + 1.57, g * .045)), P(*at(p2, a + 1.57, g * .105))], fill=(226, 218, 178), outline=ENCRE)
        for x, y in (p1,): X, Y = P(x, y); R = g * .14; d.arc([X - R, Y - R, X + R, Y + R], math.degrees(a) - 100, math.degrees(a) + 100, fill=dk, width=max(3, int(g * .035)))
    for q0, q1, r0, r1 in ((coude, mi, .56, .42), (mi, main, .42, .34), (main, paume, .34, .50)):   # écailles ou fourrure
        ux, uy = q1[0] - q0[0], q1[1] - q0[1]; L = math.hypot(ux, uy) + 1; ux, uy = ux / L, uy / L; nx, ny = -uy, ux
        for j in range(int(L / (g * .12))):
            v = (j + .5) * g * .12 / L; R = g * (r0 + (r1 - r0) * v); x, y = lerp(q0, q1, v)
            for k in (-.66, -.22, .22, .66):
                kk = k + .2 * (j % 2); X, Y = x + nx * R * kk, y + ny * R * kk; z = g * .07; XX, YY = P(X, Y)
                if p == 2:
                    for _ in range(2): o = r.uniform(-.8, .8); l = g * r.uniform(.14, .30); d.line([(XX, YY), P(X - ux * l + nx * l * o, Y - uy * l + ny * l * o)], fill=light_of(c, r.uniform(0, .35)) if r.random() < .65 else dk, width=max(3, int(g * .032)))
                else:
                    a0 = math.degrees(math.atan2(uy, ux)); d.arc([XX - z, YY - z, XX + z, YY + z], a0 - 100, a0 + 100, fill=dk, width=max(3, int(g * .026))); d.ellipse([XX - z * .35, YY - z * .35, XX + z * .15, YY + z * .15], fill=lt)
            if p == 1 and j % 2 == 0 and r0 > r1:          # pointes du blindage
                s = 1 if nx * cote > 0 else -1; X, Y = x + s * nx * R * .92, y + s * ny * R * .92
                d.polygon([P(X - ux * g * .08, Y - uy * g * .08), P(X + ux * g * .08, Y + uy * g * .08), P(X + s * nx * g * .22, Y + s * ny * g * .22)], fill=(214, 224, 220), outline=ENCRE)
    lumiere(d=(-.2, -.8), rim=(206, 250, 200), sh=(8, 18, 12), ks=.72, kr=.46, cast=.4, co=(16, 20)); relief(img, ims, -300, -200, 900, 1.0)
def poing(img, c, axe, ep, coude, gros, ferme, partie):
    """ta patte qui empoigne un membre : "fond" = le bras, "avant" = les gros doigts refermés par-dessus"""
    p = PEAU[0]; col = TEINTE[p]; g = gros * .9; dk, lt = shade_of(col, .55), light_of(col, .22); ux, uy = math.cos(axe), S(axe); vx, vy = -uy, ux
    if (coude[0] - c[0]) * vx + (coude[1] - c[1]) * vy < 0: vx, vy = -vx, -vy
    at = lambda i, v: (c[0] + ux * i + vx * v, c[1] + uy * i + vy * v); ims, d, P = calque(-300, -200, W + 300, H + 500, 1.0, col)
    if partie == "fond":
        w = at(0, ep * .5 + g * .45); _boudin(d, P, coude, w, g * .56, g * .38, col); _boudin(d, P, w, at(0, 0), g * .40, g * .44, col); r = np.random.default_rng(7)
        L = math.hypot(w[0] - coude[0], w[1] - coude[1])
        for j in range(int(L / (g * .13))):
            v = (j + .5) * g * .13 / L; x, y = lerp(coude, w, v); R = g * (.56 - .18 * v); nx, ny = -(w[1] - coude[1]) / L, (w[0] - coude[0]) / L
            for k in (-.6, -.2, .2, .6):
                X, Y = P(x + nx * R * (k + .2 * (j % 2)), y + ny * R * (k + .2 * (j % 2))); z = g * .07
                if p == 2: d.line([(X, Y), (X + r.uniform(-.2, .2) * g, Y + r.uniform(.05, .28) * g)], fill=light_of(col, r.uniform(0, .35)), width=max(3, int(g * .03)))
                else: d.arc([X - z, Y - z, X + z, Y + z], 0, 180, fill=dk, width=max(3, int(g * .028)))
    else:
        f = cl(ferme)
        for i in range(4):
            o = (i - 1.5) * g * .34; base = at(o, ep * .5 + g * .12); mil = at(o * 1.08, -ep * .15 - g * .2 * (1 - f)); bout_ = at(o * 1.1, -ep * .55 - g * (.06 + .5 * (1 - f)))
            for a, b, r0, r1 in ((base, mil, .19, .17), (mil, bout_, .17, .13)): _boudin(d, P, a, b, g * r0 * 1.14, g * r1 * 1.14, dk); _boudin(d, P, a, b, g * r0, g * r1, col)
            a = math.atan2(bout_[1] - mil[1], bout_[0] - mil[0]); A = lambda q, da, l: (q[0] + math.cos(a + da) * l, q[1] + S(a + da) * l); q = A(bout_, 0, g * .34)
            d.polygon([P(*A(bout_, -1.57, g * .10)), P(*A(q, .5, g * .04)), P(*A(bout_, 1.57, g * .10))], fill=(226, 218, 178), outline=ENCRE)
    lumiere(d=(-.2, -.8), rim=(206, 250, 200), sh=(8, 18, 12), ks=.72, kr=.46, cast=.35, co=(14, 18)); relief(img, ims, -300, -200, 900, 1.0)
for _m in (B, C_, D): _m.poing = poing
for _m in (B, C_, D): _m.griffe, _m.coupe, _m.fibres = griffe, coupe, fibres
def peau(p): PEAU[0] = p; B.OS = TEINTE[p]

# ---- le décor : la salle de la cuve d'acide ----
R682 = _charger("max_scp682")
_src = inspect.getsource(R682.reptile); _a = _src.index("    for u, v, a, b in ((-.20"); _b = _src.index("    hx, hv = ")
exec(compile((_src[:_a] + _src[_b:]).replace("(ims, 23, .8, .9)", "(ims, 23, 0.0, .9)").replace("(44, 6, 8)", "(16, 26, 14)").replace("(142, 46, 52)", "(96, 70, 92)"), "reptile", "exec"), R682.__dict__)       # pas de chair à vif ni de côtes
def _salle():
    if _TXOK: return
    M.horloge(1.0); R682._tex(); im, _ = R682.cuve2d(1.0, niv=.55, corps=False); c = Cv(870, 800); c.r((0, 0, 870, 800), (86, 92, 88)); b = c.out()
    b.paste(im.crop((20, 100, 1060, 1640)).resize((700, 790), Image.LANCZOS), (85, 8)); F._TX["fond"] = np.asarray(b); F.BROUILLARD = np.array((8, 15, 11), np.float32); _TXOK.append(1)
_TXOK = []
B._M["cabane"] = B._M["cellule"] = F
ACID = (112, 232, 74)

def hall(t, z=2.0, flou_=0.0, sp=(), champ=80, y=.42, tangage=-.03, v=.3, **o):
    img = F.vue(marche(Cam(z=z, y=y, champ=champ, tangage=tangage, lampe=.95, fond=o.pop("fond", 16)), t, v, 1.2), t, list(sp))
    return flou(img, flou_) if flou_ else img
def pattes(img, t, haut=1520, ec=300, gros=230, k=9):
    for s in (-1, 1): griffe(img, (540 + s * (ec + 70) + 8 * S(t * k + s), haut + 90 + 16 * S(t * (k - 2) + s)), (540 + s * 760, 2500), gros * .9, 1.8)
def coulee(img, t, x, larg, k=1.0, y0=-40, y1=1920, seed=1):
    """une colonne d'acide vert qui tombe"""
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); r = np.random.default_rng(seed + int(t * 15))
    pts = [(x + larg * .5 * (1 + .25 * S(t * 19 + v / 90 + seed)), v) for v in range(y0, int(y1) + 60, 60)]
    d.polygon(pts + [(2 * x - a, b) for a, b in reversed(pts)], fill=(104, 224, 66, int(205 * k)))
    for i in range(10): X = x + r.uniform(-larg * .4, larg * .4); Y = r.uniform(y0, y1); d.line([(X, Y), (X + r.uniform(-8, 8), Y + r.uniform(80, 240))], fill=(214, 255, 170, int(220 * k)), width=int(r.uniform(6, 16)))
    for i in range(26): a = r.uniform(3.35, 6.05); L = r.uniform(40, 320) * k; X, Y = x + math.cos(a) * L, y1 + math.sin(a) * L * .7; q = r.uniform(8, 22); d.ellipse([X - q, Y - q, X + q, Y + q], fill=(170, 252, 120, int(235 * k)))
    img.paste(o.convert("RGB"), (0, 0), o.getchannel("A")); lueur(img, x, y1 - 60, larg * 2.2, ACID, .5 * k); return img
def vague(img, t, ya, a=200):
    """l'acide qui monte en bas de l'image"""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); pts = [(x, ya + 44 * S(t * 7 + x / 110) + 20 * S(t * 11 - x / 47)) for x in range(0, W + 40, 40)]
    d.polygon(pts + [(W, H), (0, H)], fill=a); img.paste((74, 186, 52), (0, 0), m); d = ImageDraw.Draw(img); d.line(pts, fill=(208, 255, 172), width=14); r = np.random.default_rng(5)
    for i in range(34): x = r.uniform(0, W); y = ya + 40 + ((r.uniform(0, 700) - t * 160) % max(80, H - ya)); q = r.uniform(8, 26); d.ellipse([x - q, y - q, x + q, y + q], outline=(196, 255, 160), width=5)
    return img
def etincelle(img, x, y, q, k=1.0):
    if q <= 0 or q > 1: return
    d = ImageDraw.Draw(img); L = 120 * k
    for i in range(8): a = i * .785 + .3; d.line([(x + math.cos(a) * L * q, y + S(a) * L * q), (x + math.cos(a) * L * (q + .45 * (1 - q)), y + S(a) * L * (q + .45 * (1 - q)))], fill=(255, 240, 170), width=max(2, int(14 * (1 - q) * k)))
def tete682(img, x, hy, h, jaw=.4, yeux=1.0, paup=1.0):
    froid(1.1, (0, -1)); R682.reptile(img, x, hy + .718 * h, h, jaw=jaw, yeux=yeux, paup=paup, brule=0.0, tete=.5 * S(M.NOW * 3))
def gueule(img, t, ferme):
    """TES mâchoires : la rangée de crocs du haut et celle du bas, qui se referment (ferme 0 à 1)"""
    ims, d, P = calque(-60, -60, W + 60, H + 60, 1.0, TEINTE[PEAU[0]]); c = TEINTE[PEAU[0]]; dk = shade_of(c, .45); yh = 90 + 800 * ferme; yb = 1830 - 800 * ferme; r = np.random.default_rng(21)
    d.polygon([P(-60, -60), P(W + 60, -60), P(W + 60, yh - 60), P(820, yh + 30), P(540, yh + 90), P(260, yh + 30), P(-60, yh - 60)], fill=c)
    d.polygon([P(-60, H + 60), P(W + 60, H + 60), P(W + 60, yb + 60), P(820, yb - 30), P(540, yb - 90), P(260, yb - 30), P(-60, yb + 60)], fill=c)
    for i in range(70): x, q = r.uniform(0, W), r.uniform(16, 44); y = r.uniform(0, max(10, yh - 130)) if i % 2 else r.uniform(min(H - 10, yb + 150), H); d.ellipse([*P(x - q, y - q * .7), *P(x + q, y + q * .7)], fill=jit(c, r, 18)); d.arc([*P(x - q, y - q * .7), *P(x + q, y + q * .7)], 20, 160, fill=dk, width=5)
    for i in range(9):
        x = 70 + i * 118; k = 1 - abs(i - 4) / 9; e = 1.35 if i in (1, 7) else 1.0
        d.polygon([P(x - 52, yh - 30 + 90 * k), P(x + 52, yh - 30 + 90 * k), P(x + 8 * S(i), yh + 90 * k + 190 * e)], fill=(238, 232, 204), outline=ENCRE)
        d.polygon([P(x - 46, yb + 30 - 90 * k), P(x + 46, yb + 30 - 90 * k), P(x - 6 * S(i), yb - 90 * k - 160 * e)], fill=(224, 216, 186), outline=ENCRE)
    for s in (-1, 1): d.ellipse([*P(540 + s * 190 - 40, yh - 90), *P(540 + s * 190 + 40, yh - 50)], fill=ENCRE)
    lumiere(d=(-.2, -.8), rim=(206, 250, 200), sh=(8, 18, 12), ks=.7, kr=.46, cast=.3, co=(14, 20)); relief(img, ims, -60, -60, 900, 1.0)

# ================= plans =================
def v_hook(t, e, u):                                    # image 1 : un garde dans chaque patte… tu tires, il se sépare en deux
    Dur = duree(e, u); T0 = .46; q = max(0, (u - T0) * Dur); tire = vite(u, 0, T0); img = hall(t, 2.0, 2.5, [(garde(t, "peur"), -1.0, 6.4, 1.8), (garde(t + .3, "peur"), 1.05, 7.0, 1.8)])
    peau(0); coulee(img, t, 60, 80, .8, seed=3); k = 1.05; tr = (5 + 10 * tire) * (q == 0); x = 540 + tr * S(t * 43); y = 930; qq = 1 - math.exp(-6 * q)
    if not q:
        etire = 1 + .10 * tire; coller(img, C_.corps(), x, y, 3 * S(t * 19), k * etire, kx=1 / etire); haut = (x, y - 130 * k * etire); bas = (x, y + 230 * k * etire)
    else:
        coller(img, coupe("bas"), x - 40 * qq, y + 290 * qq, -14 * qq + 3 * S(t * 23), k); coller(img, coupe("haut"), x + 40 * qq, y - 190 * qq, 16 * qq + 3 * S(t * 29), k)
        haut = (x + 40 * qq, y - 130 * k - 190 * qq); bas = (x - 40 * qq, y + 230 * k + 290 * qq); gicle(img, x, y + 70, q, 0, 6.2, 34, 700, 7)
    griffe(img, (haut[0] + 190, haut[1] + 20), (1250, haut[1] + 420), 250, 1.5); griffe(img, (bas[0] - 180, bas[1] + 30), (-150, bas[1] + 620), 250, 1.5)
    bulle(img, 270, 300, "AU SECOURS !", pop(u, .0, .55), (150, 100)); q and bulle(img, 560, 300, "PITIÉ !", pop(u, .66), (0, 100), 80); return secoue(flash(img, .7 * pousse(q, 12)), t, 5 + 12 * tire * (q == 0) + 34 * pousse(q, 6))

# ---- la rafale : tu découvres ce corps ----
def r_yeux(t, e, u):                                    # tes yeux s'ouvrent sous l'acide
    img = hall(t, 2.2, 7); img = Image.blend(img, Image.new("RGB", (W, H), (60, 170, 40)), .5 - .2 * u); d = ImageDraw.Draw(img); r = np.random.default_rng(4)
    for i in range(30): x = r.uniform(0, W); y = (r.uniform(0, H) - t * 700) % H; q = r.uniform(8, 34); d.ellipse([x - q, y - q, x + q, y + q], outline=(206, 255, 170), width=6)
    pattes(img, t, 1500, 320); return paupiere(img, .95 * (1 - vite(u, 0, .6)))
def r_vitre(t, e, u):                                   # ta patte claque contre la vitre de la cuve
    img = hall(t, 3.0, 4); k = vite(u, 0, .35); d = ImageDraw.Draw(img, "RGBA"); d.rectangle([0, 0, W, H], fill=(70, 180, 50, 60)); griffe(img, (1120 - 560 * k, 1500 - 620 * k), (1300, 2400), 330, 2.1)
    if u > .34: d = ImageDraw.Draw(img, "RGBA"); R682.fissures(d, 540, 800, min(1, (u - .34) * 4), 5, 13, 170)
    return secoue(img, t, 4 + 34 * pic(u, .38, .2))
def r_pattes(t, e, u):                                  # tes deux pattes devant toi
    img = hall(t, 2.4, 6)
    for s in (-1, 1): griffe(img, (540 + s * (260 - 50 * u) + 9 * S(t * 31 + s), 1060 + 12 * S(t * 27)), (540 + s * 640, 2350), 270, 2.0 + .3 * S(t * 12 + s))
    return secoue(img, t, 8)
def r_tete(t, e, u):                                    # ton reflet dans une flaque d'acide : une gueule de reptile
    img = hall(t, 2.0, 9, tangage=-.3); img = vague(img, t, 250, 110); tete682(img, 540, 800 + 60 * u, 2300, .2 + .5 * u); img = Image.blend(img, Image.new("RGB", (W, H), (60, 190, 60)), .22); d = ImageDraw.Draw(img, "RGBA")
    for i in range(3): q = (u + i / 3) % 1; d.ellipse([540 - 700 * q, 900 - 300 * q, 540 + 700 * q, 900 + 300 * q], outline=(214, 255, 190, int(190 * (1 - q))), width=8)
    return secoue(img, t, 7)
def r_oeil(t, e, u):
    img = hall(t, 3.0, 9); tete682(img, 540, 850, 4300 + 500 * u, .05, 1.0); return secoue(img, t, 8)
def r_queue(t, e, u):                                   # et cette queue ? elle fouette la salle
    img = hall(t, 1.2 + .8 * u, 1.0, [(garde(t, "vole"), -.6, 6.0, 1.8), (garde(t + .5, "peur"), .7, 6.6, 1.8)]); queue(img, t, vite(u, 0, .7)); pattes(img, t, 1760, 360, 180); return secoue(img, t, 14)
def r_cri(t, e, u):                                     # tu rugis
    img = hall(t, 2.4, 6); tete682(img, 540, 830, 2500 + 500 * u, .4 + .6 * vite(u, 0, .5), 1.0); return secoue(traits(img, t, .7), t, 28)
def queue(img, t, k):
    ims, d, P = calque(-500, 0, W + 500, H + 300, 1.0, TEINTE[0]); c = TEINTE[0]; dk = shade_of(c, .4); x0 = 1500 - 2000 * k
    pts = [(lerp((1300, 2100), (x0, 1150), v)[0] + 90 * S(v * 3.14), lerp((1300, 2100), (x0, 1150), v)[1] - 380 * S(v * 3.14)) for v in np.linspace(0, 1, 34)]
    for i, (x, y) in enumerate(pts): r = 190 * (1 - i / 36); d.ellipse([*P(x - r, y - r), *P(x + r, y + r)], fill=c)
    for i, (x, y) in enumerate(pts[1:-1:2]): r = 190 * (1 - (2 * i + 1) / 36); d.polygon([P(x - r * .4, y - r * .8), P(x + r * .4, y - r * .8), P(x + r * .1, y - r * 1.7)], fill=(196, 204, 150), outline=ENCRE); d.arc([*P(x - r * .7, y - r * .5), *P(x + r * .7, y + r * .9)], 20, 160, fill=dk, width=8)
    lumiere(d=(-.2, -.8), rim=(206, 250, 200), sh=(8, 18, 12), ks=.7, kr=.46, cast=.3, co=(14, 20)); relief(img, ims, -500, 0, 900, 1.0)

# ---- l'acide : ils en versent encore, ta peau s'habitue ----
def v_acide(t, e, u):
    img = hall(t, 2.0 + .4 * u, 0, [(garde(t, "peur"), -.85, 6.2, 1.8), (garde(t + .4, "peur"), .9, 6.8, 1.8)], tangage=-.02)
    k = vite(u, .02, .2); coulee(img, t, 300, 190, k, y1=1500, seed=2); coulee(img, t, 800, 160, k, y1=1420, seed=7); vague(img, t, 1760 - 220 * u, 190); pattes(img, t, 1500, 300, 240, 14)
    bulle(img, 540, 330, "PLUS D'ACIDE !", pop(u, .05, .7), (0, 100)); return secoue(img, t, 10)
def v_ecailles(t, e, u):                                # la peau verte devient un blindage
    peau(1 if u > .42 else 0); img = hall(t, 2.4, 7); k = vite(u, 0, .42); griffe(img, (560 + 10 * S(t * 37) * (u < .42), 900), (900, 2500), 420, 1.7)
    u < .6 and coulee(img, t, 470, 200, 1 - vite(u, .4, .6), y1=900, seed=4)
    if u > .42: q = (u - .42) / .3; etincelle(img, 560, 900, q, 4.0); img = flash(img, max(0, 1 - q * 1.6))
    d = ImageDraw.Draw(img); [etincelle(img, 560 + 260 * math.cos(i * 2.1), 900 + 340 * S(i * 2.1), (u * 2.4 - i * .25) % 1, .8) for i in range(5) if u > .5]
    return secoue(img, t, 6 + 24 * pic(u, .46, .2))

# ---- la cuve : tu cognes, elle éclate ----
def _verre():
    if "verre" not in D._CEL:
        r = np.random.default_rng(12); L = []; xs = [-1.8, -1.15, -.55, .05, .6, 1.2, 1.8]; ys = [-3.4, -2.3, -1.45, -.75, -.1, .55, 1.3, 2.2, 3.4]
        for a, b in zip(xs, xs[1:]):
            for c, d_ in zip(ys, ys[1:]): L.append((np.array(((a + b) / 2, (c + d_) / 2, 0.)), np.array(((b - a) / 2 - .012, (d_ - c) / 2 - .012, .05)), jit((104, 196, 150), r, 22), 0, 0))
        D._CEL["verre"] = L
def v_cuve_coups(t, e, u):                              # depuis la cuve : tu cognes la vitre, elle se fend
    peau(1); img = hall(t, 2.0, 0, [(garde(t, "peur"), -.6, 6.4, 1.8), (garde(t + .3, "peur"), .6, 6.0, 1.8)]); img = Image.blend(img, Image.new("RGB", (W, H), (60, 180, 60)), .34); d = ImageDraw.Draw(img, "RGBA")
    for x in (180, 620): d.polygon([(x, 0), (x + 130, 0), (x - 380, H), (x - 510, H)], fill=(230, 255, 240, 30))
    R682.fissures(d, 540, 820, .35 * (u > .25) + .35 * (u > .52) + .3 * (u > .8), 5, 15, 210)
    for s, a in ((-1, .22), (1, .5), (-1, .78)):
        k = vite(u, a - .14, a) - vite(u, a + .02, a + .14)
        k > 0 and griffe(img, (540 + s * (330 - 190 * k), 1600 - 800 * k), (540 + s * 700, 2450), 270, 1.6)
    k = max(pic(u, .24, .08), pic(u, .52, .08), pic(u, .80, .08)); return secoue(cam(img, t, 1 + .1 * k), t, 5 + 36 * k)
def v_cuve_eclate(t, e, u):                             # la vitre part en morceaux et tout l'acide se vide dans la salle
    peau(1); _verre(); Dur = duree(e, u); q = max(0, (u - .04) * Dur); av = 1.4 * vite(q, .05, 1.6)
    img = hall(t, .4 + av, 0, [(garde(t, "vole"), -.6, 5.4, 1.8, {"sol": F.SOL + .25}), (garde(t + .3, "vole"), .7, 6.2, 1.8)])
    D.eclats(img, "verre", q * .8 + .02, 2.6, (0, .1), 0, av * .7, 5, 1.1); vague(img, t, 1900 - 620 * vite(u, .05, .6), 200)
    pattes(img, t, 1600, 340, 230); bulle(img, 540, 330, "AU SECOURS !", pop(u, .45), (0, 110)); return secoue(flash(img, .7 * pousse(q, 9)), t, 6 + 34 * pousse(q, 3))

# ---- les balles rebondissent ----
def v_tirs(t, e, u):
    peau(1); img = hall(t, 1.6 + 1.2 * u, 0, []); rec = 14 * abs(S(t * 27))
    for x, y, k in ((230, 1300, .62), (850, 1300, .62), (540, 1350 + 60 * u, .82 + .1 * u)):
        coller(img, tireur(), x, y + rec, 3 * S(t * 21 + x), k, PIED); feu(img, x - 6, y - int(560 * k / .78) + rec, t + x, int(200 * k))
    d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30)); [d.line([(x, 760), (x + r.uniform(-300, 300), 760 + r.uniform(300, 900))], fill=(255, 236, 160), width=11) for x in (230, 540, 850)]
    bulle(img, 540, 330, "FEU !", pop(u, .04), (0, 90), 90); return secoue(vague(img, t, 1640, 150), t, 11)
def v_rebond(t, e, u):                                  # les balles s'écrasent sur ton blindage
    peau(1); img = hall(t, 2.6 + .6 * u, 3, [(garde(t, "peur"), -.6, 6.4, 1.8), (garde(t + .3, "peur"), .7, 6.0, 1.8)])
    for s in (-1, 1): griffe(img, (540 + s * (350 - 40 * u), 1350 - 80 * u + 12 * S(t * 33 + s)), (540 + s * 760, 2500), 270, 1.6)
    r = np.random.default_rng(8)
    for i in range(12):
        a = i * .075; q = (u - a) * 4.2; x, y = 540 + r.choice([-1, 1]) * r.uniform(90, 420), r.uniform(800, 1350)
        if q > 0:
            etincelle(img, x, y, q, 1.5); d = ImageDraw.Draw(img); X, Y = x + r.uniform(-260, 260) * q, y - 260 * q + 900 * q * q
            if q < 1.4: d.ellipse([X - 22, Y - 30, X + 22, Y + 30], fill=(214, 168, 70), outline=ENCRE, width=4)
    return secoue(img, t, 13)

# ---- la morsure : son bras reste dans ta gueule ----
def v_charge(t, e, u):
    peau(1); img = hall(t, 2.4, 4); k = .72 + .55 * vite(u, 0, 1.0); coller(img, C_.corps(), 540 + 30 * S(t * 14), 1000 - 40 * abs(S(t * 16)), 6 * S(t * 13), k); pattes(img, t, 1720, 400, 190)
    bulle(img, 540, 330, "NE BOUGE PLUS !", pop(u, .0), (0, 110)); return secoue(img, t, 6 + 8 * u)
def v_morsure(t, e, u):
    peau(1); Dur = duree(e, u); T0 = .34; q = max(0, (u - T0) * Dur); img = hall(t, 2.4, 4); x, y, k = 540, 960, 1.25; qq = 1 - math.exp(-6 * q)
    if not q: coller(img, C_.corps(), x + 8 * S(t * 41), y, 0, k)
    else:
        coller(img, C_.corps(("brasD",), ("brasD",)), x - 230 * qq + 6 * S(t * 25), y + 190 * qq, 24 * qq, k * (1 - .12 * qq)); bx = 540 + 190 * qq; by = 900 - 330 * qq
        coller(img, C_.piece("brasD", 3), bx, by, -14 * qq + 6 * S(t * 23), k * 1.5); gicle(img, bx - 90, by + 20, q, 1.57, .8, 16, 500, 9)
    ferme = vite(u, .08, T0) if not q else 1 - .9 * vite(q, .08, .45); gueule(img, t, ferme * .9)
    q and bulle(img, 340, 330, "IL MORD !", pop(u, .60), (90, 110)); return secoue(flash(img, .6 * pousse(q)), t, 5 + 34 * pousse(q, 6))

# ---- le lance-flammes, puis c'est toi qui craches le feu ----
def jetfeu(img, t, a, b, k, larg=240, seed=4):
    if k <= 0: return img
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); r = np.random.default_rng(seed + int(t * 20))
    for col, e, n in (((214, 70, 24, 235), 1.0, 46), ((255, 160, 30, 245), .66, 40), ((255, 240, 150, 255), .34, 30)):
        for i in range(n):
            v = (i / n + t * 1.7) % 1 * k; x, y = lerp(a, b, v); R = larg * e * (.14 + .86 * v) * r.uniform(.6, 1.1); x += r.uniform(-.4, .4) * larg * v; y += r.uniform(-.4, .4) * larg * v
            d.polygon([(x + R * r.uniform(.6, 1.35) * math.cos(j * .7), y + R * r.uniform(.6, 1.35) * S(j * .7)) for j in range(9)], fill=col)
    o = o.filter(ImageFilter.GaussianBlur(4)); img.paste(o.convert("RGB"), (0, 0), o.getchannel("A")); lueur(img, *lerp(a, b, .7 * k), 700, (255, 140, 40), .5 * k); return img
def v_flamme(t, e, u):
    peau(1); img = hall(t, 2.2, 1.5); coller(img, tireur(), 540 + 8 * S(t * 33), 1240, 0, .8, PIED); d = ImageDraw.Draw(img)
    d.rounded_rectangle([440, 640, 640, 760], 30, fill=(70, 78, 70), outline=ENCRE, width=8); d.ellipse([496, 660, 584, 748], fill=(30, 28, 28), outline=(190, 190, 180), width=8)
    bulle(img, 540, 330, "LES FLAMMES !", pop(u, .0, .42), (0, 100)); jetfeu(img, t, (540, 704), (540, 1560), vite(u, .22, .55), 420); pattes(img, t, 1560 - 180 * vite(u, .2, .5), 330, 250, 25); return secoue(img, t, 6 + 20 * vite(u, .3, .6))
def v_crache(t, e, u):                                  # et maintenant c'est toi qui craches
    peau(1); img = hall(t, 1.6 + 1.0 * u, 0, [(garde(t, "vole"), -.8, 5.6 + 2 * u, 1.8), (garde(t + .4, "vole"), .85, 6.4 + 2 * u, 1.8)])
    k = vite(u, 0, .25); jetfeu(img, t, (540, 1900), (540, 820), k, 330, 11); gueule(img, t, .06)
    bulle(img, 540, 330, "AU SECOURS !", pop(u, .4), (0, 110)); return secoue(flash(img, .5 * pic(u, .05, .1)), t, 18)

# ---- la queue : trois casques et trois têtes s'envolent ----
def v_queue(t, e, u):
    peau(1); Dur = duree(e, u); T0 = .30; img = hall(t, 2.0, 0, []); X = (215, 540, 865)
    for i in (0, 2, 1):
        q = max(0, (u - T0 - .04 * i) * Dur); y = 960 + 60 * (i == 1); k = .74 + .10 * (i == 1); c = 1900 * max(0, q - .9 - .12 * i) ** 2
        if q <= 0: coller(img, C_.corps(), X[i] + 4 * S(t * 33 + i), y, 0, k)
        else: coller(img, C_.corps(("tete",), ("tete",)), X[i] + 4 * S(t * 20 + i), y + c, 5 * S(q * 9 + i) - 25 * (c > 0) * (1 - i), k); gicle(img, X[i], y - .172 * GH * k + c, q, -1.57, .6, 20, 700, 60 + i)
    for i in range(3):
        q = max(0, (u - T0 - .04 * i) * Dur)
        if q > 0: C_.bout(img, "tete", X[i] + (150 - 130 * i) * q, 800 - (820 - 130 * i) * q + (560 + 60 * i) * q * q, (330 - 90 * i) * q * (1 if i % 2 else -1), .84 + (1.5 * q if i == 1 else .25 * q))
    a = vite(u, T0 - .16, T0 + .14)
    if 0 < a < 1: queue(img, t, a)
    pattes(img, t, 1800, 400, 180); bulle(img, 540, 330, "AU SECOURS !", pop(u, .02, T0), (0, 110)); q = max(0, (u - T0) * Dur); return secoue(flash(img, .7 * math.exp(-q * 16) if q else 0), t, 5 + 32 * (math.exp(-q * 6) if q else 0))

# ---- le gel : tu te fais pousser une fourrure ----
def givre(img, k, seed=5):
    if k <= .02: return img
    img = Image.blend(img, Image.new("RGB", (W, H), (176, 222, 255)), .42 * k); d = ImageDraw.Draw(img); r = np.random.default_rng(seed)
    for i in range(90):
        x = r.choice([r.uniform(0, 260), r.uniform(820, W)]) if i % 2 else r.uniform(0, W); y = r.uniform(0, H) if i % 2 else r.choice([r.uniform(0, 340), r.uniform(1600, H)]); L = r.uniform(40, 150) * k
        for a in (0, 1.047, 2.094): d.line([(x - math.cos(a) * L, y - S(a) * L), (x + math.cos(a) * L, y + S(a) * L)], fill=(236, 250, 255), width=7)
    return img
def v_gele(t, e, u):
    peau(1); img = hall(t, 2.0, 0, []); coller(img, tireur(), 300, 1230, 0, .7, PIED); coller(img, tireur(), 790, 1260, 0, .74, PIED); o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o); r = np.random.default_rng(int(t * 24)); k = vite(u, .1, .4)
    for x, y in ((300, 760), (790, 760)):
        for i in range(34):
            v = (i / 34 + t * 2.2) % 1 * k; X, Y = lerp((x, y), (540, 1800), v); R = 30 + 230 * v; d.ellipse([X + r.uniform(-60, 60) - R, Y - R, X + r.uniform(-60, 60) + R, Y + R], fill=int(130 * k))
    img.paste((226, 244, 255), (0, 0), o.filter(ImageFilter.GaussianBlur(20))); pattes(img, t, 1520, 310, 250, 4 + 30 * (1 - u)); img = givre(img, vite(u, .3, .95)); bulle(img, 540, 330, "GELEZ-LE !", pop(u, .02, .75), (0, 100)); return secoue(img, t, 7)
def v_fourrure(t, e, u):
    g = u > .38; peau(2 if g else 1); img = hall(t, 2.4 + .6 * u, 5); k = vite(u, .38, .9)
    for s in (-1, 1): griffe(img, (540 + s * (260 - 30 * k) + 14 * S(t * 41) * (not g), 1150 - 130 * k), (540 + s * 660, 2450), 270 + 120 * k, 1.7)
    img = givre(img, 1 - vite(u, .36, .5))
    if g: D.eclats and None; debris(img, (u - .38) * 2.2 + .05, 60, 540, 1100, (206, 238, 255), 2300, 4, 1600, (10, 54)); img = flash(img, max(0, 1 - (u - .38) * 9))
    bulle(img, 540, 330, "AU SECOURS !", pop(u, .62), (0, 110)); return secoue(img, t, 6 + 28 * pic(u, .42, .14))

# ---- la porte se ferme : seule la jambe vient ----
def v_porte_jambe(t, e, u):
    peau(2); Dur = duree(e, u); T0 = .60; q = max(0, (u - T0) * Dur); ferme = vite(u, .02, .16); tire = vite(u, .28, T0); img = hall(1.0, 2.0, 5); bx = 500 + 420 * (1 - ferme) + 5 * S(t * 40) * (tire > 0) * (q == 0); hub = (bx + 340, 620); qq = 1 - math.exp(-5 * q)
    k = 1.35; x = bx + 90 - 60 * tire * (q == 0) - 130 * qq; y = 1000 + 6 * S(t * 35) + 40 * qq; a = -86 + 5 * S(t * 27) * (q == 0) - 26 * qq; g = vite(u, .14, .28); dx, dy = D.C_.tourner(0, 1, a); C = (x + dx * 170, y + dy * 170); axe = math.atan2(dy, dx); C2 = (C[0] - 260 * (1 - g), C[1] + 520 * (1 - g))
    if g > 0: poing(img, C2, axe,  90, (330, 2250), 180, g, "fond")
    coller(img, C_.piece("jambeG", 3 if q else 0), x, y, a, k)
    if g > 0: poing(img, C2, axe,  90, (330, 2250), 180, g, "avant")
    C_.acier(img, bx); d = ImageDraw.Draw(img); d.ellipse([hub[0] - 200, hub[1] - 200, hub[0] + 200, hub[1] + 200], fill=(56, 62, 68)); h = Image.new("RGB", (W, H), (26, 40, 50)); coller(h, C_.piece("tete"), hub[0] + 9 * S(t * 31), hub[1] + 170, 10 * S(t * 21), 1.35, ombre=False); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([hub[0] - 165, hub[1] - 165, hub[0] + 165, hub[1] + 165], fill=255); img.paste(h, (0, 0), m)
    d = ImageDraw.Draw(img); d.arc([hub[0] - 166, hub[1] - 166, hub[0] + 166, hub[1] + 166], 200, 300, fill=(190, 210, 216), width=8)
    q and gicle(img, bx + 6, 1100, q, 3.14, .8, 24, 700, 90)
    bulle(img, 540, 330, "PITIÉ !", pop(u, .30), (60, 110), 80); return secoue(flash(img, .6 * pousse(q)), t, 4 + 26 * pic(u, .16, .05) + 9 * tire * (q == 0) + 26 * pousse(q, 7))
def v_porte_eclate(t, e, u): peau(2); return D.v_acier3d(t, e, u)

# ---- tu grandis : d'en haut, les gardes sont minuscules, le plafond craque ----
def sol_vu_d_en_haut(t):
    img = Image.new("RGB", (W, H), (34, 44, 38)); d = ImageDraw.Draw(img); vx, vy = 540, -700
    for i in range(-9, 10): d.line([(vx + i * 40, 300), (vx + i * 300, H)], fill=(62, 78, 66), width=8)
    for i in range(14): y = 340 + (i ** 1.75) * 16; d.line([(0, y), (W, y)], fill=(62, 78, 66), width=8)
    r = np.random.default_rng(4)
    for i in range(12): x, y, q = r.uniform(0, W), r.uniform(700, 1800), r.uniform(50, 150); d.ellipse([x - q, y - q * .4, x + q, y + q * .4], fill=(70, 160, 52), outline=(170, 240, 130), width=6)
    return img
def v_monte(t, e, u):                                   # le sol s'éloigne : tu grandis, grandis
    peau(2); img = sol_vu_d_en_haut(t); k = vite(u, 0, .9); s = .62 - .40 * k
    for i, (x, y) in enumerate(((-260, -60), (240, -10), (-40, 160), (60, -220), (-200, 260))):
        sp = bras_haut((int(t * 9) + i) % 2); X, Y = 540 + x * (1.3 - .7 * k), 1000 + y * (1.2 - .6 * k); coller(img, sp, X, Y, 6 * S(t * 13 + i), s, PIED)
    for s_ in (-1, 1): griffe(img, (540 + s_ * (330 + 100 * k), 1680 - 40 * k), (540 + s_ * 820, 2500), 150 + 190 * k, 1.7)
    bulle(img, 540, 330, "IL EST TROP GRAND !", pop(u, .12), (0, 120), 62); return secoue(traits(img, t, .7), t, 8 + 14 * u)
def plafond(t, k, q=0.0):
    img = Image.new("RGB", (W, H), (58, 66, 62)); d = ImageDraw.Draw(img)
    for i in range(-6, 7): d.line([(540 + i * 90, 760), (540 + i * 420, -300)], fill=(36, 42, 40), width=26)
    for y in (90, 330, 540, 700): d.rectangle([0, y, W, y + 26], fill=(36, 42, 40))
    for x, y, r in ((200, 210, 60), (880, 210, 60), (330, 620, 34), (750, 620, 34)): lueur(img, x, y, r * 4, (255, 236, 180), .8); ImageDraw.Draw(img).ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(255, 244, 210))
    d = ImageDraw.Draw(img, "RGBA"); R682.fissures(d, 540, 560, k, 6, 15, 210); return img
def _beton():
    if "beton" not in D._CEL:
        r = np.random.default_rng(9); L = []; xs = [-1.9, -1.2, -.5, .2, .9, 1.9]; ys = [-3.4, -2.4, -1.5, -.6, .3, 1.2, 2.2, 3.4]
        for a, b in zip(xs, xs[1:]):
            for c, d_ in zip(ys, ys[1:]): L.append((np.array(((a + b) / 2, (c + d_) / 2, 0.)), np.array(((b - a) / 2 - .02, (d_ - c) / 2 - .02, .16)), jit((132, 138, 132), r, 12), 0, 0))
        D._CEL["beton"] = L
def v_plafond(t, e, u):                                 # ta tête cogne le plafond
    peau(2); _beton(); Dur = duree(e, u); T0 = .55; q = max(0, (u - T0) * Dur); a = vite(u, .05, .18) + vite(u, .24, .36) + vite(u, .42, .52)
    if not q: img = plafond(t, .25 * a); img = cam(img, t, 1 + .06 * a + .14 * u, (540, 600), 0)
    else:
        img = D.v_acier3d.__globals__["Image"].new("RGB", (W, H), (20, 30, 62)); d = ImageDraw.Draw(img); r = np.random.default_rng(3)
        for i in range(90): x, y = r.uniform(0, W), r.uniform(0, 1500); s = r.uniform(2, 7); d.ellipse([x - s, y - s, x + s, y + s], fill=(240, 244, 255))
        d.ellipse([730, 330, 930, 530], fill=(250, 244, 214)); D.eclats(img, "beton", q * .7 + .03, 2.6, (0, .3), 0, 0, 11, 1.1); poussiere(img, q, (170, 176, 170), 4)
    for s in (-1, 1): griffe(img, (540 + s * (410 - 40 * a), 1600 - 120 * a), (540 + s * 820, 2500), 330, 1.5)
    k = max(pic(u, .14, .07), pic(u, .32, .07), pic(u, .50, .07)); return secoue(flash(img, .7 * pousse(q, 9)), t, 6 + 34 * k + 34 * pousse(q, 4))

# ---- le dernier : leur chef et son canon ----
def canon(img, t, x, y, k):
    d = ImageDraw.Draw(img)
    for s in (-1, 1): d.ellipse([x + s * 190 * k - 80 * k, y + 20 * k, x + s * 190 * k + 80 * k, y + 180 * k], fill=(40, 42, 46), outline=ENCRE, width=8)
    d.rounded_rectangle([x - 190 * k, y - 70 * k, x + 190 * k, y + 90 * k], int(40 * k), fill=(82, 96, 72), outline=ENCRE, width=10)
    d.ellipse([x - 150 * k, y - 190 * k, x + 150 * k, y + 70 * k], fill=(110, 124, 130), outline=ENCRE, width=12); d.ellipse([x - 96 * k, y - 144 * k, x + 96 * k, y + 24 * k], fill=(14, 12, 16), outline=(190, 200, 206), width=10)
    lueur(img, x, y - 60 * k, 150 * k * (.8 + .2 * S(t * 13)), (120, 230, 255), .9)
def v_canon(t, e, u):                                   # tout petit en bas : le chef vise avec son dernier canon
    peau(2); img = sol_vu_d_en_haut(t); coller(img, supplie(int(t * 9) % 2), 540 + 9 * S(t * 37), 1030, 0, .48, PIED); canon(img, t, 540, 1060, 1.0 + .2 * u)
    for s in (-1, 1): griffe(img, (540 + s * (460 - 60 * u), 1620 - 70 * u), (540 + s * 820, 2500), 260, 1.6)
    bulle(img, 540, 330, "NE BOUGE PLUS !", pop(u, .0, .8), (0, 110)); return secoue(img, t, 6)
def v_canon_gros(t, e, u):                              # tu te penches : il tremble, le canon sous ton nez
    peau(2); img = sol_vu_d_en_haut(t); coller(img, supplie(int(t * 11) % 2), 540 + 14 * S(t * 41), 1330 + 40 * u, 0, .95 + .1 * u, PIED); canon(img, t, 540, 1360, 1.35 + .15 * u)
    gueule(img, t, .10 + .10 * vite(u, .3, 1.0)); bulle(img, 540, 330, "PITIÉ !", pop(u, .05), (0, 110), 80); return secoue(img, t, 5 + 6 * u)
def v_toit(t, e, u): return v_plafond(t, e * 2, .1 + .42 * u)

SHOTS = {0: [(0, v_hook)], 1: [(j / 7, g) for j, g in enumerate((r_yeux, r_vitre, r_pattes, r_tete, r_oeil, r_queue, r_cri))], 2: [(0, v_acide), (.52, v_ecailles)], 3: [(0, v_cuve_coups), (.48, v_cuve_eclate)],
         4: [(0, v_tirs), (.46, v_rebond)], 5: [(0, v_charge), (.34, v_morsure)], 6: [(0, D.v_genoux)], 7: [(0, D.v_crepe)], 8: [(0, v_flamme), (.50, v_crache)], 9: [(0, v_queue)],
         10: [(0, v_gele), (.46, v_fourrure)], 11: [(0, v_porte_jambe)], 12: [(0, v_porte_eclate)], 13: [(0, v_monte), (.48, v_plafond)], 14: [(0, v_canon), (.46, v_canon_gros)], 15: [(0, v_canon_gros), (.50, v_toit)]}
PEAUX = {0: 0, 1: 0, 6: 1, 7: 1}
PLAN_CHOIX, CHOIX_ANIME, ICONES = 15, True, {"A": (14, .75), "B": (13, .8)}
DEC, PARLANTS = {}, ()
def _cam(*c): return [(a, z, 540, y, m) for a, z, y, m in c]
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(20)}
CAMERA.update({"v_genoux": _cam((0, 1.03, 960, "c"), (.22, 1.28, 800, "c"), (.45, 1.03, 1000, "c"), (.68, 1.25, 780, "choc")),
               "v_crepe": _cam((0, 1.03, 960, "c"), (.56, 1.08, 1000, "choc")), "v_queue": _cam((0, 1.25, 820, "c"), (.26, 1.03, 960, "choc"), (.66, 1.3, 800, "c")),
               "v_porte_jambe": _cam((0, 1.03, 960, "c"), (.22, 1.3, 800, "c"), (.44, 1.1, 1000, "c"), (.62, 1.03, 960, "choc")), "v_dechire": _cam((0, 1.03, 960, "c"))})
def plan(i, e, u, t):
    M.horloge(t); _salle(); peau(PEAUX.get(i, 1 if i < 10 else 2)); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or v_canon_gros)(t, el, ul).convert("RGB"); return im.point(LUT)
