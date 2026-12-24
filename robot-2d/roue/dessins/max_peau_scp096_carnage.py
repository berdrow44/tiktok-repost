# « Et si tu te réveillais dans la peau de SCP-096 ? » version longue : sept démembrements, sept gestes différents.
# Reprend tous les plans de max_peau_scp096.py ; ici seulement les nouveaux gestes. Encre noire, jamais de rouge.
import importlib.util, os, sys
_s = importlib.util.spec_from_file_location("peau096_base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "max_peau_scp096.py")); B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
globals().update({k: v for k, v in vars(B).items() if not k.startswith("__")})
import langue
langue.DE.update({"NE PAS REGARDER": "NICHT HINSEHEN", "EN DIRECT": "LIVE", "c'est quoi ce visage ??": "was ist das für ein gesicht??", "IL PLEURE ???": "WEINT ER???", "attends… c'est SCP-096": "warte… das ist SCP-096",
                  "FERMEZ LES YEUX": "AUGEN ZU!!", "il me regarde là": "er schaut mich an", "j'entends des pas chez moi": "ich höre schritte bei mir", "SECTEUR 096": "SEKTOR 096"})

# ================= le corps en morceaux, à n'importe quel angle =================
JO = {"jambeG": (-.058, .385), "jambeD": (.058, .385), "torse": (0, .55), "brasG": (-.142, .65), "brasD": (.142, .65), "tete": (0, .722)}
def tourner(x, y, a): r = math.radians(a); return x * math.cos(r) + y * S(r), -x * S(r) + y * math.cos(r)
def piece(nom, etat=0):
    if etat not in _MX:
        _MX[etat] = morceaux(etat)
        for n, c in (("brasG", (886, 965, 1800, 1800)), ("brasD", (0, 965, 914, 1800))): _MX[etat][n].paste(ENCRE + (0,), c)   # pas de bout de gilet accroché au bras
    return _MX[etat][nom]
def moignon(d, x, y, w, h, seed=1):
    r = np.random.default_rng(seed); d.polygon([(x + w * r.uniform(.95, 1.3) * math.cos(k), y + h * r.uniform(.95, 1.3) * S(k)) for k in np.arange(0, 6.28, .35)], fill=ENCRE); d.ellipse([x - w * .42, y - h * .42, x + w * .42, y + h * .42], fill=(232, 226, 210)); d.ellipse([x - w * .2, y - h * .2, x + w * .2, y + h * .2], fill=(150, 140, 130))
_CO = {}
def corps(sans=(), moig=()):                            # sprite 1800×1800, centre du torse au milieu
    k = (tuple(sans), tuple(moig))
    if k not in _CO:
        q = Image.new("RGBA", (1800, 1800), ENCRE + (0,))
        for nom, (px, py) in JO.items():
            if nom not in sans: z = Image.new("RGBA", (1800, 1800), ENCRE + (0,)); z.paste(piece(nom), (int(px * GH), int(-(py - .55) * GH))); q = Image.alpha_composite(q, z)
        d = ImageDraw.Draw(q)
        for nom in moig: px, py = JO[nom]; moignon(d, 900 + px * GH, 900 - (py - .55) * GH, *((26, 38) if "bras" in nom else (50, 22) if nom == "tete" else (36, 24)), seed=len(nom))
        _CO[k] = q
    return _CO[k]
_BB = {}
def coller(img, sp, x, y, a=0.0, k=1.0, piv=(0, 0), kx=1.0, ombre=True):
    """colle un sprite ; piv = point du sprite (écart au centre) qui tombe en (x, y)"""
    if id(sp) not in _BB: _BB[id(sp)] = (sp, sp.getchannel("A").getbbox() or (0, 0, 1800, 1800))        # seulement la partie dessinée : bien plus rapide
    x0, y0, x1, y1 = _BB[id(sp)][1]; piv = (piv[0] + 900 - (x0 + x1) / 2, piv[1] + 900 - (y0 + y1) / 2); im = sp.crop((x0, y0, x1, y1)).resize((max(2, int((x1 - x0) * k * kx)), max(2, int((y1 - y0) * k))), Image.BILINEAR)
    if a: im = im.rotate(a, Image.BICUBIC, expand=True)
    ox, oy = tourner(piv[0] * k * kx, piv[1] * k, a); X, Y = int(x - ox - im.width / 2), int(y - oy - im.height / 2); m = im.getchannel("A")
    if ombre: img.paste((4, 4, 10), (X + 22, Y + 30), m.point(lambda v: int(v * .35)))
    img.paste(im.convert("RGB"), (X, Y), m)
def bout(img, nom, x, y, a=0.0, k=1.0): coller(img, piece(nom, 3), x, y, a, k)
_CP = {}
def coupe(sens):                                        # le corps tranché : "haut"/"bas" (taille) ou "gauche"/"droite" (de haut en bas)
    if sens not in _CP:
        sp = np.asarray(corps()).copy(); yy, xx = np.mgrid[0:1800, 0:1800]; r = np.random.default_rng(3); z = np.interp(np.arange(1800), np.arange(0, 1801, 22), r.uniform(-15, 15, 82))
        ec = (yy - 985 - z[None, :] - (xx - 900) * .12) if sens in ("haut", "bas") else (xx - 900 - z[:, None]); ec = -ec if sens in ("haut", "gauche") else ec; al = sp[..., 3] * (ec > 0); bord = (ec > 0) & (ec < 34); sp[bord, :3] = ENCRE
        os_ = (ec > 6) & (ec < 24) & (((np.abs(xx - 900) < 20) | (np.abs(np.abs(xx - 900) - 62) < 11)) if sens in ("haut", "bas") else ((yy % 74 < 26) & (yy > 640) & (yy < 1090))); sp[os_, :3] = (232, 226, 210); sp[..., 3] = al; _CP[sens] = Image.fromarray(sp, "RGBA")
    return _CP[sens]
def jet(img, x, y, e, a0=-1.57, ouv=.6, n=26, v=900, seed=1, fois=5):   # fontaine d'encre par saccades
    for j in range(fois): gicle(img, x, y, e - j * .34, a0, ouv, n if j == 0 else max(8, n // 2), v * (.85 ** j), seed + j)
def flash(img, k): return Image.blend(img, Image.new("RGB", (W, H), (245, 248, 255)), .75 * k) if k > .02 else img
def duree(e, u): return e / u if u > .02 else 3.0


# ================= les six nouveaux gestes =================
def v_coupe(t, e, u):                                   # 1 coup de griffes : coupé en deux à la taille, les jambes restent debout
    D = duree(e, u); T0 = .46; q = max(0, (u - T0) * D); img = tir_fond(t); px, py = 540 + 5 * S(t * 31), 850
    if u < T0:
        coller(img, corps(), px, py, 3 * S(t * 17), 1.05)
        if int(t * 22) % 3: X, Y = 330, 760; lueur(img, X, Y, 230, (255, 214, 120), .95); ImageDraw.Draw(img).polygon([(X + (120 if j % 2 else 42) * math.cos(j * .628 + t * 9), Y + (120 if j % 2 else 42) * S(j * .628 + t * 9)) for j in range(10)], fill=(255, 240, 190))
    else:
        tb = max(0, u - .88) * D; coller(img, coupe("bas"), px + 4 * S(t * 24), 1330, 7 * S(q * 7) * math.exp(-q * .8) - 95 * vite(tb, 0, .4), 1.05, (0, 460)); jet(img, px, 960 + 260 * vite(tb, 0, .4), q, -1.57, .8, 34, 1000, 40)
        coller(img, coupe("haut"), px + 120 * q, py - 430 * q + 430 * q * q, -120 * q, 1.05 + .35 * q); gicle(img, px + 120 * q, py + 110 - 430 * q + 430 * q * q, q, 1.57, .9, 26, 600, 47)
    a = vite(u, T0 - .10, T0 + .08)
    if a < 1: griffe(img, (1230 - 1500 * a, 640 + 420 * a), (1250 - 500 * a, 2350), 250, 2.4)
    if 0 < a < 1:
        d = ImageDraw.Draw(img); [d.line([(1150, 770 + j * 62), (1150 - 1500 * a, 820 + j * 62 + 190 * a)], fill=(240, 246, 255), width=9) for j in range(4)]
    if q > .08: eclabousse(img, q - .08, 14, 4)
    return secoue(flash(img, math.exp(-q * 16) if q else 0), t, 5 + 34 * (math.exp(-q * 7) if q else 0))
def v_tetes(t, e, u):                                   # 2 un revers : trois têtes s'envolent
    D = duree(e, u); T0 = .34; a = vite(u, T0 - .10, T0 + .12); img = F.vue(marche(Cam(z=2.0, y=.42, champ=80, lampe=.8, lacet=-.10 + .2 * a), t, .25, 1.6), t, []); X = (215, 540, 865)
    for i in (0, 2, 1):
        q = max(0, (u - T0 - .035 * i) * D); y = 960 + 60 * (i == 1); k = .74 + .10 * (i == 1); c = 1900 * max(0, q - 1.0 - .12 * i) ** 2; yc = y - .172 * GH * k
        if q <= 0: coller(img, corps(), X[i] + 4 * S(t * 33 + i), y, 0, k)
        else:
            coller(img, corps(("tete",), ("tete",)), X[i] + 4 * S(t * 20 + i), y + c, 5 * S(q * 9 + i) - (25 * (c > 0)) * (1 - i), k); jet(img, X[i], yc + c, q, -1.57, .45, 26, 900, 60 + 9 * i)
    for i in range(3):
        q = max(0, (u - T0 - .035 * i) * D)
        if q > 0: k = .84 + (1.5 * q if i == 1 else .25 * q); bout(img, "tete", X[i] + (150 - 130 * i) * q, 800 - (820 - 130 * i) * q + (560 + 60 * i) * q * q, (330 - 90 * i) * q * (1 if i % 2 else -1), k)
    if 0 < a < 1: griffe(img, (-260 + 1620 * a, 900 - 260 * S(a * 3.14)), (540, 2450), 270, 2.4)
    q = max(0, (u - T0) * D); return secoue(flash(img, .8 * math.exp(-q * 16) if q else 0), t, 5 + 30 * (math.exp(-q * 6) if q else 0))
def v_jambes(t, e, u):                                  # 3 la tête en bas, une jambe dans chaque main : tu écartes
    D = duree(e, u); T0 = .62; q = max(0, (u - T0) * D); img = tir_fond(t); mont = vite(u, 0, .16); tire = vite(u, .22, T0); y0 = 1080 + 900 * (1 - mont); tr = 4 + 9 * tire * (q == 0); cx = 540 + tr * S(t * 41); ch = 750 * q * q; sp = 16 + 34 * tire + 26 * (1 - math.exp(-6 * q)) * (q > 0)
    coller(img, corps(("jambeG", "jambeD"), ("jambeG", "jambeD") if q else ()), cx, y0 + ch, 180 + 7 * S(t * 16) * (q == 0) + 60 * q, 1.0)
    for s, nom in ((1, "jambeG"), (-1, "jambeD")):
        hx, hy = cx + s * 58, y0 - 165; a = 180 - s * sp; ec = 40 * tire * (q == 0) + 230 * (1 - math.exp(-6 * q)); dx, dy = tourner(0, 1, a); jx, jy = hx + dx * ec * .6, hy + dy * ec * .6 - 40 * q; kk = 1 + .16 * tire * (q == 0); C = (jx + dx * 300 * kk, jy + dy * 300 * kk); cd = (540 + s * 700, 2050); axe = math.atan2(dy, dx)
        poing(img, C, axe, GH * .10, cd, 215, vite(u, .04, .16), "fond"); (coller(img, piece(nom, 3 if tire > .5 else 0), jx, jy, a, kk)); poing(img, C, axe, GH * .10, cd, 215, vite(u, .04, .16), "avant")
        if tire > .4 and q < .3: fibres(img, (hx, hy), (jx, jy), .5 * vite(tire, .4, 1) + 2.2 * q, 84, t)
        if q: gicle(img, jx, jy, q, 1.57, .7, 24, 500, 70 + s); gicle(img, hx, hy + ch, q, -1.57 + s * .5, .8, 26, 800, 74 + s); jet(img, jx, jy, q - .2, 1.57, .3, 12, 260, 78 + s)
    if q > .1: eclabousse(img, q - .1, 21, 4)
    return secoue(flash(img, .7 * math.exp(-q * 16) if q else 0), t, 4 + 8 * tire * (q == 0) + 30 * (math.exp(-q * 7) if q else 0))
def acier(img, bx):                                     # la porte blindée, presque fermée : elle couvre tout à droite de bx
    ims, d, P = calque(0, 0, W + 400, H, 1.0, (92, 102, 108)); d.rectangle([bx, 0, W + 200, H], fill=(92, 102, 108)); d.rectangle([bx, 0, bx + 46, H], fill=(60, 68, 74))
    for y in range(120, H, 190): d.ellipse([bx + 66, y, bx + 96, y + 30], fill=(150, 160, 164))
    for i in range(-1, 14): d.polygon([(bx, i * 150), (bx + 46, i * 150 + 46), (bx + 46, i * 150 + 121), (bx, i * 150 + 75)], fill=(226, 184, 52))
    d.rounded_rectangle([bx + 130, 1180, W + 100, 1290], 14, fill=(64, 72, 78)); relief(img, ims, 0, 0, 900, 1.0)
def v_porte_bras(t, e, u):                              # 4 la porte se ferme sur son bras : tu tires, seul le bras vient
    D = duree(e, u); T0 = .64; q = max(0, (u - T0) * D); ferme = vite(u, .02, .16); tire = vite(u, .30, T0); img = flou(tir_fond(1.0), 5); bx = 500 + 420 * (1 - ferme) + 5 * S(t * 40) * (tire > 0) * (q == 0); hub = (bx + 340, 620)
    k = 1.75; x = bx + 60 - 70 * tire * (q == 0) - 190 * (1 - math.exp(-5 * q)); y = 960 + 6 * S(t * 35) + 60 * (1 - math.exp(-5 * q)); a = 6 * S(t * 27) * (q == 0) - 34 * (1 - math.exp(-4 * q)); dx, dy = tourner(-1, 0, a); C = (x + dx * 262 * k * .72, y + dy * 262 * k * .72); g = vite(u, .16, .30); cd = (-60, 2150); axe = math.atan2(dy, dx); C2 = (C[0] - 260 * (1 - g), C[1] + 520 * (1 - g))
    if g > 0: poing(img, C2, axe, GH * .075 * k, cd, 250, g, "fond")
    coller(img, piece("brasG", 3 if q else 0), x, y, a, k)
    if g > 0: poing(img, C2, axe, GH * .075 * k, cd, 250, g, "avant")
    acier(img, bx); d = ImageDraw.Draw(img); d.ellipse([hub[0] - 200, hub[1] - 200, hub[0] + 200, hub[1] + 200], fill=(56, 62, 68)); h = Image.new("RGB", (W, H), (26, 40, 50)); coller(h, piece("tete"), hub[0] + 9 * S(t * 31), hub[1] + 170, 10 * S(t * 21), 1.35, ombre=False); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([hub[0] - 165, hub[1] - 165, hub[0] + 165, hub[1] + 165], fill=255); img.paste(h, (0, 0), m)
    d = ImageDraw.Draw(img); d.polygon([(hub[0] - 20, hub[1] - 160), (hub[0] + 60, hub[1] - 150), (hub[0] - 60, hub[1] + 155), (hub[0] - 130, hub[1] + 95)], fill=None, outline=(150, 176, 186)); d.arc([hub[0] - 166, hub[1] - 166, hub[0] + 166, hub[1] + 166], 200, 300, fill=(190, 210, 216), width=8)
    if q: gicle(img, bx + 6, 960, q, 3.14, .8, 44, 900, 90); jet(img, bx + 6, 960, q - .2, 2.6, .6, 16, 480, 96); jet(img, x, y, q, .6, .5, 18, 420, 93); q > .1 and eclabousse(img, q - .1, 33, 4)
    elif tire > .5: fibres(img, (bx + 30, 960), (x, y), .5 * tire, 100, t)
    return secoue(flash(img, .6 * math.exp(-q * 16) if q else 0), t, 4 + 26 * pic(u, .16, .05) + 9 * tire * (q == 0) + 26 * (math.exp(-q * 7) if q else 0))
def v_casque(t, e, u):                                  # 5 tes deux mains se referment sur le casque
    D = duree(e, u); T0 = .66; q = max(0, (u - T0) * D); k = 1.75; img = tir_fond(t); serre = vite(u, .16, .36); ecr = vite(u, .40, T0); x, y = 540 + (4 + 9 * ecr) * S(t * 43) * (q == 0), 1370 + 240 * vite(q, .5, 1.3); cy = y - .172 * GH * k
    coller(img, corps(("tete",), ("tete",) if q else ()), x, y, 0, k)
    if not q: coller(img, piece("tete"), x, cy, 4 * S(t * 26), k * (1 + .10 * ecr), kx=1 - .48 * ecr)
    else:
        jet(img, x, cy, q, -1.57, .7, 60, 1300, 110); gicle(img, 540, cy - 190, q, -1.57, 5.5, 70, 1100, 118); debris(img, q * .8 + .05, 34, 540, int(cy - 190), (60, 66, 72), 2100, 7, 1500, (24, 110)); debris(img, q * .8 + .05, 14, 540, int(cy - 190), (232, 226, 210), 1900, 9, 1500, (14, 46))
    b = 430 * (1 - serre) + 96 * (1 - ecr) - 60 * (q > 0) + 300 * vite(q, .15, .7)
    for s in (-1, 1): griffe(img, (540 + s * (150 + b), cy - 90 + 30 * (1 - serre)), (540 + s * 700, 2150), 235, 1.7)
    if q > .06: eclabousse(img, q - .06, 41, 9)
    return secoue(flash(img, .8 * math.exp(-q * 14) if q else 0), t, 4 + 12 * ecr * (q == 0) + 38 * (math.exp(-q * 6) if q else 0))
def v_dechire(t, e, u):                                 # 6 celui qui t'a vu : ouvert en deux, de haut en bas
    D = duree(e, u); T0 = .48; q = max(0, (u - T0) * D); m = salle("cabane"); c = marche(Cam(z=2.2, y=.45, champ=78, lampe=.7), t, .2, .8); img = flou(m.vue(c, t, []), 3); k = .92; tire = vite(u, .14, T0); ouv = 9 * tire * (q == 0) + (9 + 17 * (1 - math.exp(-4.5 * q)) + 4 * q) * (q > 0); tr = (4 + 9 * tire) * (q == 0); x, y = 540 + tr * S(t * 43), 900; ch = 0
    if ouv < .6: coller(img, corps(), x, y, 0, k)
    pied = 420 - 300 * tire * (q == 0) - 0 * q
    for s, sens in ((-1, "gauche"), (1, "droite")):
        a = -s * ouv; bas = (x + s * 50 * (1 - math.exp(-4 * q)), y + pied * k + ch); ep = tourner(s * 118 * k, (-120 - pied) * k, a); C = (bas[0] + ep[0], bas[1] + ep[1]); cd = (540 + s * 680, 2100); g = vite(u, .02, .14); C2 = (C[0] + s * 240 * (1 - g), C[1] + 420 * (1 - g))
        poing(img, C2, 1.57 + s * .25, 150, cd, 230, g, "fond")
        if ouv >= .6: coller(img, coupe(sens), bas[0], bas[1], a, k, (0, pied))
        poing(img, C2, 1.57 + s * .25, 150, cd, 230, g, "avant")
    if ouv >= .6 and q < .16:
        for h in (-300, -170, -40, 90):
            if h < pied: l, r_ = ((x + tourner(0, (h - pied) * k, -s * ouv)[0], y + pied * k + tourner(0, (h - pied) * k, -s * ouv)[1]) for s in (-1, 1)); fibres(img, l, r_, .45 * tire + 2.0 * q, 70, t + h, 5)
    if q: gicle(img, 540, 700, q, -1.57, 1.4, 60, 1200, 130); gicle(img, 540, 1000, q, -1.57, 2.2, 44, 900, 134); jet(img, 540, 1250, q - .15, -1.57, .8, 22, 900, 138); eclabousse(img, max(0, q - .06), 52, 9)
    return secoue(flash(img, .7 * math.exp(-q * 14) if q else 0), t, 4 + 9 * tire * (q == 0) + 36 * (math.exp(-q * 6) if q else 0))
def v_gel(t, e, u): return v_direct(t, e, 1.0, fin=True)

SHOTS = {0: [(0, v_demembre)], 1: [(0, v_bras)], 2: [(0, v_vitre)], 3: [(0, v_brule), (.45, v_explose)], 4: [(0, v_coupe)], 5: [(0, v_balles)], 6: [(0, v_tetes)], 7: [(0, v_jambes)], 8: [(0, v_porte_bras)],
         9: [(0, v_casque)], 10: [(0, v_foret), (.5, v_quatre)], 11: [(0, v_porte)], 12: [(0, v_la)], 13: [(0, v_dechire)], 14: [(0, v_calme)], 15: [(0, v_led), (.30, v_direct)], 16: [(0, v_gel)], 17: [(0, v_gel)]}
PLAN_CHOIX, CHOIX_ANIME, ICONES = 16, True, {"A": (10, .8), "B": (3, .3)}
DEC, PARLANTS = {}, ()
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(18)}
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or v_gel)(t, el, ul).convert("RGB"); return im.point(LUT)
