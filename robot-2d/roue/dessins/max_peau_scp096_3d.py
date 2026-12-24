# SCP-096, version validée par le créateur (24 déc. 2026 au soir) : portes qui éclatent en VRAIE 3D, gardes qui se défendent et supplient.
# Démembrements de dessin animé, encre noire discrète. Jamais d'organe, de colonne ni de squelette.
import importlib.util, os, sys
_s = importlib.util.spec_from_file_location("peau096_carnage", os.path.join(os.path.dirname(os.path.abspath(__file__)), "max_peau_scp096_carnage.py")); C_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(C_)
_g, _e = C_.B.gicle, C_.B.eclabousse                    # encre discrète : beaucoup moins de gouttes, presque rien sur l'écran
def gicle(img, x, y, e, a0, ouv=.7, n=46, v=1500, seed=1): _g(img, x, y, e, a0, ouv, max(4, int(n * .35)), v * .8, seed)
def eclabousse(img, e, seed=5, n=9): _e(img, e, seed, 1)
for _m in (C_, C_.B): _m.gicle, _m.eclabousse = gicle, eclabousse
globals().update({k: v for k, v in vars(C_).items() if not k.startswith("__")})
langue.DE.update({"À L'AIDE !": "HILFE!", "PITIÉ !": "BITTE NICHT!", "NON ! NON !": "NEIN! NEIN!", "TENEZ BON !": "HALTET STAND!", "IL ARRIVE !": "ER KOMMT!", "J'AI UNE FAMILLE !": "ICH HABE FAMILIE!"})

# ================= des éclats en vraie 3D : boîtes épaisses, perspective, lumière, face par face =================
F3 = 1000.0; LUM = np.array((-.35, .55, -.76)); LUM = LUM / np.linalg.norm(LUM)
FACES = (((0, 1, 2, 3), (0, 0, -1)), ((5, 4, 7, 6), (0, 0, 1)), ((4, 0, 3, 7), (-1, 0, 0)), ((1, 5, 6, 2), (1, 0, 0)), ((3, 2, 6, 7), (0, 1, 0)), ((4, 5, 1, 0), (0, -1, 0)))
def _rot(ax, a): ax = ax / (np.linalg.norm(ax) + 1e-9); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
_CEL = {}
def cellules(genre):
    """découpe la porte en morceaux : (centre, demi-tailles, couleur, bande jaune ?, rivet ?)"""
    if genre not in _CEL:
        r = np.random.default_rng(12); L = []
        if genre == "bois":
            for i in range(6):
                x0, y = -1.8 + i * .6, -3.4
                while y < 3.4: h = min(r.uniform(.6, 1.7), 3.4 - y + .01); L.append((np.array((x0 + .3, y + h / 2, 0.)), np.array((.29, h / 2 - .005, .07)), jit((150, 100, 60), r, 14), 0, 0)); y += h
            for y in (-1.7, 1.9): L += [(np.array((x, y, -.12)), np.array((.44, .17, .05)), jit((104, 68, 42), r, 8), 0, 1) for x in (-1.35, -.45, .45, 1.35)]
        else:
            xs = [-1.8, -1.35, -.7, -.1, .55, 1.2, 1.8]; ys = [-3.4, -2.5, -1.7, -1.0, -.35, .35, 1.0, 1.75, 2.6, 3.4]
            for a, b in zip(xs, xs[1:]):
                for c, d_ in zip(ys, ys[1:]): L.append((np.array(((a + b) / 2, (c + d_) / 2, 0.)), np.array(((b - a) / 2 - .004, (d_ - c) / 2 - .004, .10)), jit((104, 116, 124), r, 1), 1 if c in (-1.0, 1.0) else 0, 1))
        _CEL[genre] = L
    return _CEL[genre]
def eclats(img, genre, q, z0=2.7, coup=(0, .1), bosse=0.0, avance=0.0, seed=7, force=1.0):
    """q = secondes depuis l'explosion (0 = porte entière) ; bosse = la porte se plie avant de céder ; avance = la caméra traverse (mètres)"""
    r = np.random.default_rng(seed); polys = []; K = 2; lisse_ = genre == "acier" and q <= 0; bosse = 0 if lisse_ else bosse      # porte blindée entière : une seule plaque lisse
    for c, h, col, bande, rivet in cellules(genre):
        d = np.array((c[0] - coup[0], c[1] - coup[1], 0.)); n = np.linalg.norm(d); u = d / (n + .05); ax = r.normal(size=3); w = r.uniform(3, 9) * (1 if r.random() < .5 else -1); vers = r.random() < .42
        v = np.array((u[0] * r.uniform(1.4, 3.4), u[1] * r.uniform(1.2, 3.0) + r.uniform(.2, 1.4), r.uniform(-3.4, -1.6) if vers else r.uniform(1.5, 6.5))) * force; ret = .035 * n; e = max(0, q - ret)
        p = c + np.array((0, 0, z0 + bosse * .75 * math.exp(-(n / .95) ** 2))) + v * e + np.array((0, -4.2 * e * e, -avance)); R = _rot(ax, w * e) if e > 0 else _rot(np.array((-d[1], d[0], 0.)) if n > .05 else np.array((1., 0, 0)), -bosse * (.5 if genre == "bois" else .22) * math.exp(-((n - .9) / .6) ** 2))
        S8 = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float) * h @ R.T + p
        if S8[:, 2].min() < .22: continue
        pr = lambda P_: (K * (540 + F3 * P_[0] / P_[2]), K * (960 - F3 * P_[1] / P_[2]))
        for idx, no in FACES:
            N = R @ np.array(no, float); cen = S8[list(idx)].mean(0)
            if N @ cen >= 0: continue
            lum = .34 + .86 * max(0, N @ LUM) + .22 * max(0, N[1]); f = lum * (1.15 - .06 * min(9, cen[2])); k = tuple(int(min(255, x * f)) for x in col); spec = max(0, (N @ LUM)) ** 14 * (.35 if genre == "acier" else .08); k = tuple(int(x + (255 - x) * spec) for x in k); deco = []
            if no == (0, 0, -1):
                pt = lambda a, b: pr(p + R @ (np.array((a, b, -1.0)) * h))
                if genre == "bois": deco += [("l", [pt(-.95, a), pt(0, a + .05), pt(.95, a - .03)], shade_of(k, .28)) if h[0] > h[1] else ("l", [pt(a, -.96), pt(a + .08, 0), pt(a - .05, .96)], shade_of(k, .28)) for a in (-.55, -.05, .5)]; deco.append(("l", [pt(-.97, -.97), pt(-.97, .97)], light_of(k, .4)))
                elif not lisse_: deco += [("l", [pt(-.96, .96), pt(.96, .96)], light_of(k, .35)), ("l", [pt(-.96, -.96), pt(.96, -.96)], shade_of(k, .35))]
                if bande: deco += [("p", [pt(-.9, a), pt(.1, a + .28), pt(.1, a + .56), pt(-.9, a + .28)], tuple(int(min(255, x * f)) for x in (232, 186, 48))) for a in (-.95, -.35, .25)]
                if rivet and not (lisse_ and abs(c[0]) < 1.3): deco += [("e", pt(a, b), max(3, K * F3 * .035 / max(.3, cen[2])), light_of(k, .45)) for a, b in ((-.72, .72), (.72, -.72))]
            polys.append((np.linalg.norm(cen), [pr(P_) for P_ in S8[list(idx)]], k, deco, cen[2]))
    lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _, P_, k, deco, z in sorted(polys, key=lambda a: -a[0]):
        d.polygon(P_, fill=k + (255,)); d.line(P_ + P_[:1], fill=(k if lisse_ else shade_of(k, .62)) + (255,), width=max(2, int(9 / z)))
        for o in deco:
            if o[0] == "l": d.line(o[1], fill=tuple(o[2]) + (255,), width=max(2, int(10 / z)))
            elif o[0] == "p": d.polygon(o[1], fill=o[2] + (255,))
            else: (x, y), g = o[1], o[2]; d.ellipse([x - g, y - g, x + g, y + g], fill=tuple(o[3]) + (255,), outline=shade_of(k, .5) + (255,), width=2)
    lay = lay.resize((W, H), Image.LANCZOS); a = lay.getchannel("A"); om = a.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .5)); img.paste((4, 4, 8), (18, 34), om); img.paste(lay.convert("RGB"), (0, 0), a); return img
def poussiere(img, q, col, seed=3, n=16):
    if not 0 < q < 1.3: return img
    o = Image.new("L", (W // 4, H // 4), 0); d = ImageDraw.Draw(o); r = np.random.default_rng(seed)
    for _ in range(n): a, s, z = r.uniform(0, 6.28), r.uniform(80, 760) * (1 - math.exp(-3 * q)), r.uniform(90, 260) * (.5 + q); x, y = 540 + s * math.cos(a), 960 + 1.3 * s * S(a) - 60 * q; d.ellipse([(x - z) / 4, (y - z) / 4, (x + z) / 4, (y + z) / 4], fill=int(120 * max(0, 1 - q / 1.3)))
    img.paste(col, (0, 0), o.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BICUBIC)); return img

# ================= gardes vivants : poses, bouclier, bulles =================
_GA = {}
def gars(cle, **kw):                                    # sprite 1800 × 1800, pieds en (890, 1500)
    if cle not in _GA:
        g = dict(M.LIGHT); vie, now = M.VIE, M.NOW; M.VIE = False; M.horloge(.37)
        def des(bg): im = Image.new("RGB", (1800, 1800), bg); lumiere(d=(-.3, -.8), rim=(214, 232, 240), sh=(10, 12, 24), ks=.6, kr=.46, cast=0); perso(im, 890, 1500, GH, 'garde', **kw); return np.asarray(im, np.float32)
        try: n, b = des((0, 0, 0)), des((255, 255, 255))
        finally: M.VIE = vie; M.horloge(now); M.LIGHT.clear(); M.LIGHT.update(g)
        al = np.clip(1 - (b - n).mean(2) / 255, 0, 1); _GA[cle] = Image.fromarray(np.dstack([np.clip(n / np.maximum(al, .02)[..., None], 0, 255), al * 255]).astype(np.uint8), "RGBA")
    return _GA[cle]
PIED = (-10, 600)
def supplie(n=0): return gars(("sup", n), expr='peur', eyek=1.5, aL=(58 + 6 * n, 158), aR=(58 + 6 * n, 158))
def bras_haut(n=0): return gars(("haut", n), expr='peur', eyek=1.4, aL=(142 + 10 * n, 168), aR=(142 + 10 * n, 168))
def tireur(): return gars("tir", expr='peur', eyek=1.2, aL=(50, 112), aR=(50, 112))
def genoux(n=0):                                        # à genoux : les tibias passent derrière
    k = ("gen", n)
    if k not in _GA:
        sp = supplie(n).copy(); sp.paste((0, 0, 0, 0), (0, 1290, 1800, 1800)); d = ImageDraw.Draw(sp); [d.ellipse([890 + s * 62 - 78, 1240, 890 + s * 62 + 78, 1330], fill=(38, 44, 54, 255), outline=ENCRE + (255,), width=6) for s in (-1, 1)]; _GA[k] = sp
    return _GA[k]
def bulle(img, x, y, txt, k, pointe=(0, 1), fs=66):     # ce que crient les gardes
    if k <= .05: return img
    k = min(1, k); f = police(max(8, int(fs * (1.2 - .2 * k) * k))); tx = TL(txt); d = ImageDraw.Draw(img); bb = d.textbbox((0, 0), tx, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]; w2, h2 = w / 2 + 38 * k, h / 2 + 34 * k; x = min(max(x, w2 + 100), W - w2 - 100); px, py = pointe
    for m, c in ((8, (16, 14, 22)), (0, (250, 248, 240))): d.polygon([(x - 34 - m, y + h2 - 14), (x + 34 + m, y + h2 - 14), (x + px * (1 + m * .02), y + h2 + py + m * 1.6)], fill=c); d.rounded_rectangle([x - w2 - m, y - h2 - m, x + w2 + m, y + h2 + m], int(34 * k), fill=c)
    d.text((x, y), tx, font=f, fill=(20, 16, 28), anchor="mm"); return img
def pop(u, a, b=1.1): return 0 if u < a or u > b else min(1.0, (u - a) / .05)
def bouclier():
    if "bou" not in _GA:
        sp = Image.new("RGBA", (1800, 1800), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); d.rounded_rectangle([640, 560, 1160, 1330], 60, fill=(24, 28, 34, 255)); d.rounded_rectangle([660, 580, 1140, 1310], 48, fill=(58, 68, 78, 255)); d.rounded_rectangle([700, 640, 1100, 830], 22, fill=(150, 186, 200, 120), outline=(24, 28, 34, 255), width=12); d.polygon([(740, 650), (800, 650), (740, 820), (710, 820)], fill=(220, 240, 246, 150)); d.rectangle([660, 920, 1140, 1040], fill=(226, 184, 52, 255)); d.text((900, 980), "SCP", font=police(96), fill=(24, 24, 28), anchor="mm"); d.line([(676, 610), (676, 1290)], fill=(130, 146, 158, 255), width=12)
        [d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=(150, 164, 174, 255)) for x in (700, 1100) for y in (1090, 1270)]; [d.line([(x, y), (x + 60, y + 90)], fill=(120, 134, 144, 255), width=7) for x, y in ((760, 1110), (960, 1150), (1010, 870))]; _GA["bou"] = sp
    return _GA["bou"]
def feu(img, x, y, t, r=170):
    if int(t * 24) % 3: lueur(img, x, y, r * 1.5, (255, 214, 120), .9); ImageDraw.Draw(img).polygon([(x + (r * .62 if j % 2 else r * .22) * math.cos(j * .628 + t * 9), y + (r * .62 if j % 2 else r * .22) * S(j * .628 + t * 9)) for j in range(10)], fill=(255, 240, 190))
def pousse(q, v=16): return math.exp(-q * v) if q > 0 else 0

# ================= plans =================
def v_hook(t, e, u):
    img = v_demembre(t, e, u); bulle(img, 250, 330, "À L'AIDE !", pop(u, .05, .42), (120, 90)); return img
def habille(img, t, coups):                             # hublot avec un garde terrifié, volant, et les bosses de tes poings
    d = ImageDraw.Draw(img); d.ellipse([340, 330, 740, 730], fill=(48, 54, 60)); d.arc([344, 334, 736, 726], 190, 300, fill=(170, 186, 194), width=10); h = Image.new("RGB", (W, H), (30, 46, 56)); coller(h, piece("tete"), 540 + 8 * S(t * 31), 690, 8 * S(t * 21), 1.25, ombre=False); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([376, 366, 704, 694], fill=255); img.paste(h, (0, 0), m)
    a0 = .5 * S(t * 13) * (sum(coups) > .1)
    for w_, c in ((44, (40, 46, 52)), (26, (150, 162, 170))): d.ellipse([400, 1000, 680, 1280], outline=c, width=w_); [d.line([(540, 1140), (540 + 128 * math.cos(a0 + k), 1140 + 128 * S(a0 + k))], fill=c, width=w_ - 6) for k in (0, 2.094, 4.189)]
    d.ellipse([505, 1105, 575, 1175], fill=(70, 78, 86), outline=(170, 182, 190), width=6)
    for (x, y), f in zip(((300, 900), (770, 860), (540, 900)), coups):
        if f > .02:
            o = Image.new("L", (W, H), 0); z = 190 * f; ImageDraw.Draw(o).ellipse([x - z, y - z * .9, x + z, y + z * .9], fill=int(190 * f)); img.paste((26, 30, 36), (0, 0), o.filter(ImageFilter.GaussianBlur(26))); o = Image.new("L", (W, H), 0); ImageDraw.Draw(o).arc([x - z, y - z * .9, x + z, y + z * .9], 20, 160, fill=int(230 * f), width=16); img.paste((214, 226, 232), (0, 0), o.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(img); r = np.random.default_rng(int(x))
            for a in r.uniform(0, 6.28, 6): L_ = [(x, y)]; [L_.append((L_[-1][0] + math.cos(a + r.uniform(-.5, .5)) * 62 * f, L_[-1][1] + S(a + r.uniform(-.5, .5)) * 62 * f)) for _ in range(4)]; d.line(L_, fill=(24, 28, 32), width=7, joint="curve")
    return img
def v_acier3d(t, e, u):                                 # trois coups dans la porte blindée : elle se plie… puis éclate vers toi
    D = duree(e, u); T0 = .50; q = max(0, (u - T0) * D); av = 1.5 * vite(q, .1, 1.3); img = F.vue(marche(Cam(z=.2 + av, y=.42, champ=80, lampe=.9), t, .6, 1.4), t, [(garde(t, "peur"), -.75, 6.4, 1.8), (garde(t + .3, "peur"), .1, 7.2, 1.8), (garde(t + .5, "peur"), .85, 6.8, 1.8)])
    b = .45 * vite(u, .10, .14) + .55 * vite(u, .27, .31); cp = pic(u, .12, .05) + pic(u, .29, .05) + pic(u, .48, .05); eclats(img, "acier", q, 2.75, (0, .2), b + .25 * vite(u, .44, T0), av * .9)
    q or habille(img, t, (vite(u, .11, .13), vite(u, .28, .30), .6 * vite(u, .44, T0)))
    poussiere(img, q, (200, 206, 210)); q and bulle(img, 540, 330, "IL ARRIVE !", pop(u, .66), (0, 110))
    f = lambda a: vite(u, a - .10, a) - .75 * vite(u, a + .02, a + .10)
    if q < .5:
        for s, a in ((-1, .12), (1, .29)): g = max(f(a), f(.49)) if q == 0 else 1 - vite(q, 0, .4); poing(img, (540 + s * (250 - 90 * g), 1560 - 560 * g), 1.57 + s * .3, 90, (540 + s * 660, 2350), 250, 1.0, "fond"); poing(img, (540 + s * (250 - 90 * g), 1560 - 560 * g), 1.57 + s * .3, 90, (540 + s * 660, 2350), 250, 1.0, "avant")
    return secoue(flash(img, .8 * pousse(q)), t, 4 + 26 * min(1, cp) + 38 * pousse(q, 4))
def v_bouclier(t, e, u):                                # ils tiennent la ligne : tirs, bouclier… tu l'arraches et tu le lances
    D = duree(e, u); T0 = .60; q = max(0, (u - T0) * D); img = F.vue(marche(Cam(z=2.0 + .5 * E(u), y=.42, champ=80, lampe=.8), t, .4, 1.6), t, []); rec = 26 * abs(S(t * 23)) * (q == 0)
    for s in (-1, 1): coller(img, tireur() if not q else bras_haut(int(t * 8) % 2), 540 + s * 330, 1330, 3 * S(t * 19 + s), .78, PIED); q == 0 and feu(img, 540 + s * 330 - s * 8, 880, t + s * .07, 170)
    coller(img, supplie() if q else tireur(), 540 + 5 * S(t * 31), 1470, 0, 1.0, PIED); d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30)); q == 0 and [d.line([(540 + s * 330, 880), (540 + s * r.uniform(500, 900), 880 + r.uniform(200, 900))], fill=(255, 236, 160), width=10) for s in (-1, 1)]
    pr = vite(u, .28, .42); ti = vite(u, .42, T0); bx, by, ba, bk = 540 - 30 * ti, 1010 - rec + 6 * S(t * 47) * ti, 5 * S(t * 33) * ti, 1.0
    if q: bx, by, ba, bk = 510 - 900 * q, 1010 - 620 * q + 500 * q * q, 420 * q, 1.0 + 1.1 * q
    cd = (1200, 2250); C = (bx + 235 + 380 * (1 - pr), by - 60 + 460 * (1 - pr)); cd2 = (-120, 2250); C2 = (bx - 235 - 380 * (1 - pr), by + 60 + 460 * (1 - pr))
    if q < .25:
        for c, k_ in ((C, cd), (C2, cd2)): pr > 0 and poing(img, c, 1.57, 90, k_, 230, pr, "fond")
    coller(img, bouclier(), bx, by, ba, bk, (0, 45))
    if q < .25:
        for c, k_ in ((C, cd), (C2, cd2)): pr > 0 and poing(img, c, 1.57, 90, k_, 230, pr, "avant")
    bulle(img, 540, 330, "TENEZ BON !", pop(u, .06, .50), (0, 90)); bulle(img, 560, 330, "NON ! NON !", pop(u, .68), (0, 110)); return secoue(flash(img, .5 * pousse(q)), t, 7 + 9 * ti * (q == 0) + 28 * pousse(q, 6))
def v_coupe2(t, e, u): return bulle(v_coupe(t, e, u), 780, 330, "NON ! NON !", pop(u, .04, .36), (-90, 90))
def v_genoux(t, e, u):                                  # à genoux, mains jointes, il supplie ; tu avances, tes mains entrent dans l'image
    a = E(u); c = marche(Cam(z=1.4 + 1.5 * a, y=.42 + .1 * a, tangage=-.10 * a, champ=78, lampe=.95), t, .8, .5); img = F.vue(c, t, []); n = int(t * 7) % 2; k = .86 + .38 * a; coller(img, genoux(n), 540 + 5 * S(t * 37), 1290 + 60 * a, 3 * S(t * 9), k, (-10, 420)); d = ImageDraw.Draw(img); hy = 1290 + 60 * a - (1320 - 1500 + .80 * GH + 0) * k
    for s in (-1, 1): q = (t * 1.4 + .5 * (s > 0)) % 1; x, y = 540 + s * (74 + 26 * q) * k, 1290 + 60 * a - (.62 * GH - 300 * q) * k; d.ellipse([x - 13, y - 17, x + 13, y + 17], fill=(150, 200, 240), outline=(60, 90, 130), width=3)
    om = vite(u, .3, 1.0); img = assombrir(img, .30 * om)
    for s in (-1, 1): griffe(img, (540 + s * (430 - 120 * om) + 8 * S(t * 9 + s), 1900 - 640 * om), (540 + s * 680, 2500), 190, 2.0)
    bulle(img, 540, 330, "PITIÉ !", pop(u, .08, .52), (0, 120), 78); bulle(img, 540, 330, "À L'AIDE !", pop(u, .56), (0, 120), 86); return secoue(img, t, 3 + 4 * om)
def v_crepe(t, e, u):                                   # il retient ta main de toutes ses forces… puis plat comme une crêpe
    D = duree(e, u); T0 = .56; q = max(0, (u - T0) * D); img = tir_fond(t); sol = 1430; desc = vite(u, .02, .16); lutte = vite(u, .16, T0) ** 3 * .42; sq = 1 - .20 * lutte / .42 * (q == 0)
    if q: sq = .23 + .16 * abs(S(q * 13)) * math.exp(-q * 4) + .05 * abs(S(q * 5)) * (q > .8)
    h = GH * .98; coller(img, bras_haut(int(t * 12) % 2) if not q else bras_haut(0), 540 + 7 * S(t * 43) * lutte / .42, sol, 0, sq, PIED, kx=(1 + .40 * (1 - sq)) / sq)
    top = sol - h * sq; my = (top - 700 * (1 - desc) + 16 * S(t * 39) * lutte / .42) if not q else top - 900 * vite(q, .28, .8)
    griffe(img, (540, my + 60), (840, -520), 300, 1.5)
    if q: poussiere(img, q, (190, 196, 190), 5, 12); d = ImageDraw.Draw(img); [d.line([(540 + math.cos(a) * (260 + 900 * q), sol - 40 + .3 * S(a) * (260 + 900 * q)), (540 + math.cos(a) * (380 + 1300 * q), sol - 40 + .3 * S(a) * (380 + 1300 * q))], fill=(240, 244, 236), width=12) for a in np.arange(.2, 6.28, .52) if q < .35]
    bulle(img, 250, 330, "J'AI UNE FAMILLE !", pop(u, .14, T0), (150, 100), 54); return secoue(flash(img, .6 * pousse(q)), t, 4 + 10 * lutte / .42 * (q == 0) + 40 * pousse(q, 5))
def v_porte_tenue(t, e, u):                             # derrière la porte de la cabane, il pousse de toutes ses forces
    c = .5 + .5 * S(t * 19); img = Image.new("RGB", (W, H), (30, 20, 14)); lueur(img, 540, 1000, 900, (255, 170, 80), .6); eclats(img, "bois", 0, 2.75, (0, .1), .16 * c + .35 * vite(u, .5, 1)); k = pic(u, .30, .06) + pic(u, .62, .06) + pic(u, .92, .06)
    for s in (-1, 1): griffe(img, (540 + s * 230, 1500 - 420 * min(1, k + .3)), (540 + s * 620, 2450), 220, 1.9)
    bulle(img, 540, 330, "À L'AIDE !", pop(u, .10), (0, 120), 82); return secoue(img, t, 5 + 24 * min(1, k))
def v_bois3d(t, e, u):                                  # et la porte explose en vraie 3D
    D = duree(e, u); T0 = .22; q = max(0, (u - T0) * D); av = 2.1 * vite(q, .05, 1.8); m = salle("cabane"); img = m.vue(marche(Cam(z=.2 + av, y=.45, champ=84, lampe=.7), t, .9, 1.0), t, [(garde(t, "peur"), .1, 6.6, 1.8, {"sol": F.SOL - .35, "coupe": True})]); b = .4 + .6 * vite(u, .06, T0)
    lent = q if q < .22 else .22 + (q - .22) * .55                     # ralenti juste après le choc : on voit les planches tourner
    eclats(img, "bois", lent, 2.75, (0, .1), b, av * .7, 9, 1.05); poussiere(img, q, (206, 176, 136), 4); q and lueur(img, 540, 900, 700, (255, 210, 140), .7 * pousse(q, 5))
    if q < .8: g = vite(u, .04, T0) if not q else 1 - vite(q, .1, .7); [griffe(img, (540 + s * 250, 1700 - 640 * g), (540 + s * 640, 2450), 230, 1.9) for s in (-1, 1)]
    q and bulle(img, 540, 330, "PITIÉ !", pop(u, .62), (0, 120), 78); return secoue(flash(img, .7 * pousse(q, 10)), t, 5 + 40 * pousse(q, 4))
def v_chasse(t, e, u): return v_foret(t, e, u)

# ---- la rafale : un plan toutes les 0,5 s, tu découvres ce corps et tu n'y crois pas ----
def r_yeux(t, e, u): c = marche(Cam(z=1.0, y=-1.0 + .9 * u, tangage=.5 * (1 - u), roulis=26 * (1 - u), lampe=.4, champ=84), t, .4, 1.4); return paupiere(cellule(c, t, 0), .95 * (1 - vite(u, 0, .5)))
def r_mur(t, e, u):                                     # ta main claque sur le mur et s'accroche
    img = cellule(marche(Cam(z=2.2, x=.5, y=.2, lacet=1.12, lampe=.8, champ=70), t, .3, .8), t, 0); k = vite(u, 0, .28); griffe(img, (1150 - 640 * k, 1500 - 640 * k), (1300, 2300), 260, 2.2); u > .28 and poussiere(img, (u - .28) * .5, (190, 196, 192), 2, 7); return secoue(img, t, 4 + 34 * pic(u, .30, .2))
def r_griffes(t, e, u):                                 # gros plan : les griffes glissent et rayent le béton
    img = cellule(marche(Cam(z=2.2, x=.9, y=.0, lacet=1.35, lampe=.9, champ=52), t, .2, .5), t, 0); y = 620 + 620 * u; d = ImageDraw.Draw(img)
    for j, o in enumerate((-190, -65, 60, 180)): P_ = [(560 + o + 9 * S(v * 23 + j), 420 + (y - 420) * v) for v in np.linspace(0, 1, 16)]; d.line([(a + 6, b_ + 4) for a, b_ in P_], fill=(206, 212, 208), width=20, joint="curve"); d.line(P_, fill=(34, 32, 34), width=14, joint="curve")
    griffe(img, (560, y + 330), (900, 2500), 300, 1.8); return secoue(img, t, 12)
def r_paumes(t, e, u):                                  # tes deux mains devant toi, tu les retournes
    img = flou(cellule(Cam(z=2.4, y=.35, lampe=.35, champ=70), t, 0), 6)
    for s in (-1, 1): griffe(img, (540 + s * (250 - 40 * u) + 9 * S(t * 31 + s), 1080 + 10 * S(t * 27)), (540 + s * 620, 2350), 250, 2.1 + .3 * S(t * 12 + s))
    return secoue(img, t, 7)
def r_visage(t, e, u, jaw=.15, mains=True, zoom=1.0):   # ton reflet : tu grattes ce visage qui n'est pas le tien
    img = flou(une_fois("rfond", lambda: cellule(Cam(z=4.0), 1.0, 0)), 8); moi(img, t, jaw, 930 + .84 * 2350 * zoom + 90 * u, 2350 * zoom, .10 * S(t * 11))
    if mains:
        a = .5 + .5 * S(t * 17)
        for s in (-1, 1): v = a if s > 0 else 1 - a; griffe(img, (540 + s * (250 - 20 * v), 1010 + 200 * v), (540 + s * 640, 2300), 215, 1.7)
    d = ImageDraw.Draw(img, "RGBA"); [d.polygon([(x, 0), (x + 120, 0), (x - 420, H), (x - 540, H)], fill=(220, 240, 245, 20)) for x in (620, 900)]; return secoue(img, t, 9)
def r_oeil(t, e, u): return r_visage(t, e, u, .05, False, 1.75)
def r_doigts(t, e, u):                                  # tes propres griffes te passent sur les yeux
    img = flou(cellule(Cam(z=2.4, y=.3, lampe=.5, champ=70), t, 0), 9)
    for s in (-1, 1): griffe(img, (540 + s * 170, 900 + 760 * u + 60 * S(t * 23 + s)), (540 + s * 520, 2600), 420, 1.7)
    return secoue(rouge(img, .35), t, 12)
def r_cri(t, e, u): return secoue(r_visage(t, e, u, .3 + .7 * vite(u, 0, .4), False, 1.15), t, 26)
def r_coup(t, e, u):                                    # tu tapes sur la vitre
    k = max(pic(u, .25, .2), pic(u, .75, .2)); img = refleter(vitre(1), t, .5, .5, 1700, 2150); img = cam(img, t, 1.1 + .1 * k, (540, 840), 4)
    for s in (-1, 1): poing(img, (540 + s * 260, 1420 - 380 * k), 1.57, 90, (540 + s * 660, 2400), 240, 1.0, "fond"); poing(img, (540 + s * 260, 1420 - 380 * k), 1.57, 90, (540 + s * 660, 2400), 240, 1.0, "avant")
    return secoue(img, t, 6 + 24 * k)
# ---- la rafale du calme : plus un bruit, tu pleures dans la neige ----
def neige_(t, **o): return FF.vue(Cam(z=0, **{"y": .1, "champ": 78, "lampe": .5, **o}), t)
def larmes(img, t, xs, y0, y1, g=1.0):
    d = ImageDraw.Draw(img)
    for i, x in enumerate(xs): q = (t * 1.5 + i * .37) % 1; y = y0 + (y1 - y0) * q * q; d.polygon([(x, y - 80 * g), (x + 18 * g, y), (x, y + 24 * g), (x - 18 * g, y)], fill=(196, 226, 252)); d.ellipse([x - 19 * g, y - 13 * g, x + 19 * g, y + 27 * g], fill=(210, 234, 255)); lueur(img, x, y, 70 * g, (190, 220, 255), .5)
    return img
def c_visage(t, e, u, z=1.35):                          # ton visage, de près, plein de larmes
    img = flou(une_fois("cfond", lambda: neige_(1.0)), 7); moi(img, t, .12 + .06 * S(t * 9), 930 + .84 * 2350 * z + 40 * u, 2350 * z, .06 * S(t * 5)); larmes(img, t, (425, 655, 440, 640), 960, 1750, 1.1); return FF.neige(img, t)
def c_casque(t, e, u):                                  # un casque vide, posé dans la neige
    img = neige_(t, tangage=-.42, y=-.3); o = Image.new("L", (W, H), 0); ImageDraw.Draw(o).ellipse([250, 1090, 830, 1240], fill=130); img.paste((10, 14, 30), (0, 0), o.filter(ImageFilter.GaussianBlur(22))); d = ImageDraw.Draw(img); d.pieslice([300, 760, 780, 1300], 180, 360, fill=ENCRE); d.pieslice([312, 772, 768, 1288], 180, 360, fill=(74, 86, 98)); d.arc([350, 806, 640, 1180], 195, 262, fill=(176, 192, 204), width=16); d.rounded_rectangle([276, 1010, 804, 1070], 28, fill=(46, 54, 64), outline=ENCRE, width=8); d.line([(340, 1068), (400, 1180), (520, 1196)], fill=(40, 46, 54), width=14, joint="curve"); d.ellipse([462, 752, 618, 786], fill=(226, 236, 250)); return FF.neige(img, t)
def c_mains(t, e, u):                                   # tu caches ton visage dans tes mains
    img = flou(neige_(t, tangage=-.2), 5)
    for s in (-1, 1): griffe(img, (540 + s * (300 - 130 * vite(u, 0, .5)) + 7 * S(t * 27), 1330 - 220 * vite(u, 0, .5)), (540 + s * 620, 2500), 330, 1.7)
    return FF.neige(larmes(img, t, (420, 660), 300, 1500), t)
def c_ciel(t, e, u): return FF.neige(neige_(t, tangage=.55 + .1 * u, roulis=4 * S(t)), t, avance=1.2)
def c_oeil(t, e, u): return c_visage(t, e, u, 2.3)
CALME = [v_calme, c_visage, c_casque, c_mains, c_ciel, c_oeil]
RAFALE = [r_yeux, r_mur, r_paumes, r_griffes, r_visage, r_oeil, r_doigts, r_coup, r_cri]
SHOTS = {0: [(0, v_hook)], 16: [(j / 9, g) for j, g in enumerate(RAFALE)], 1: [(0, lambda t, e, u: v_vitre(t, e, u, 2 if u > .3 else 1)), (.55, v_brule)], 2: [(0, v_acier3d)], 3: [(0, v_bouclier)], 4: [(0, v_coupe2)], 5: [(0, v_tetes)], 6: [(0, v_genoux)], 7: [(0, v_crepe)], 8: [(0, v_porte_bras)],
         9: [(0, v_chasse), (.44, v_porte_tenue)], 10: [(0, v_bois3d)], 11: [(0, v_dechire)], 12: [(j / 6, g) for j, g in enumerate(CALME)], 13: [(0, v_led), (.30, v_direct)], 14: [(0, v_gel)], 15: [(0, v_gel)]}
PLAN_CHOIX, CHOIX_ANIME, ICONES = 14, True, {"A": (9, .3), "B": (1, .95)}
DEC, PARLANTS = {}, ()
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(18)}
CAMERA.update({"v_genoux": [(0, 1.03, 540, 960, "c"), (.22, 1.28, 540, 800, "c"), (.45, 1.03, 540, 1000, "c"), (.68, 1.25, 540, 780, "choc")], "v_porte_bras": [(0, 1.03, 540, 960, "c"), (.20, 1.45, 760, 700, "c"), (.40, 1.12, 500, 960, "c")], "v_calme": [(0, 1.03, 540, 960, "c"), (.25, 1.5, 540, 1050, "c"), (.5, 1.1, 540, 900, "c"), (.75, 1.6, 540, 700, "c")],
               "v_balles": [(0, 1.03, 540, 960, "c")], "v_chasse": [(0, 1.03, 540, 960, "c"), (.5, 1.35, 540, 860, "choc")], "v_bouclier": [(0, 1.03, 540, 960, "c"), (.22, 1.25, 540, 800, "c"), (.42, 1.05, 540, 960, "c")], "v_direct": [(0, 1.03, 540, 960, "c"), (.35, 1.35, 540, 860, "c"), (.68, 1.05, 540, 960, "choc")]})
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or v_gel)(t, el, ul).convert("RGB"); return im.point(LUT)
