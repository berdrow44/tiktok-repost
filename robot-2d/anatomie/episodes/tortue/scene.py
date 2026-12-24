"""Épisode modèle : « Kann sie ohne Panzer leben? » (tortue), 24 déc. 2026."""
import os, sys
os.environ["EPISODE"] = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(os.environ["EPISODE"]))); from moteur import *

# ---------------- la tortue (elle regarde vers +X, la caméra est du côté -Y) ----------------
ZC, RX, RY, RZ = .62, 1.22, 1.0, .74
T = vide("tortue"); CARA = vide("carapace", (0, 0, 0), T)
def dome(s, a, k=1.0): r = math.sqrt(max(0, 1 - s * s)); return V((RX * k * s, RY * k * r * S(a), ZC + RZ * k * r * C(a)))
def plaque(nom, s0, s1, a0, a1, m, k=1.0, ep=.07, large=None, parent=None, bombe=0, ns=5, na=16, motif=False):
    def pts(s0, s1):
        out = []
        for j in range(na + 1):
            for i in range(ns + 1):
                x, y = i / ns, j / na; out.append(dome(s0 + (s1 - s0) * x, a0 + (a1 - a0) * y, k + bombe * (S(pi * x) * S(pi * y)) ** .5))
        return out
    fs = [(j * (ns + 1) + i, j * (ns + 1) + i + 1, (j + 1) * (ns + 1) + i + 1, (j + 1) * (ns + 1) + i) for j in range(na) for i in range(ns)]
    if a1 < a0: fs = [f[::-1] for f in fs]
    o = obj(nom, pts(s0, s1), fs, m, parent=parent)
    if motif:                                           # étoile dorée et anneaux de croissance, comme une vraie tortue étoilée
        at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); g_ = lambda v, a, b: min(1, max(0, (v - a) / (b - a)))
        for j in range(na + 1):
            for i in range(ns + 1):
                x, y = 2 * i / ns - 1, 2 * j / na - 1; q = max(abs(x), abs(y)); t_ = math.atan2(y, x); k_ = max(1 - g_(q, .20, .34), g_(C(t_ * 9), .30, .75) * (1 - .35 * q)); an = .72 + .28 * C(q * 34); A_, B_ = (.055, .022, .008), (.92, .56, .11); at.data[j * (ns + 1) + i].color = (*[(u_ + (v_ - u_) * k_) * an for u_, v_ in zip(A_, B_)], 1)
    if large: o.shape_key_add(name="Basis"); q = o.shape_key_add(name="large"); [setattr(q.data[i], "co", c) for i, c in enumerate(pts(*large))]
    g = o.modifiers.new("e", "SOLIDIFY"); g.thickness = ep; g.offset = 0; b = o.modifiers.new("b", "BEVEL"); b.width = ep * .42; b.segments = 3; b.limit_method = "ANGLE"
    return o
COTES = []
for i in range(8):
    c = -.80 + i * .2286
    for sg in (-1, 1):
        o = plaque(f"cote{i}{sg}", c - .032, c + .032, sg * .07, sg * 1.60, OS, large=(c - .1115, c + .1115), parent=CARA, ep=.062); o["i"] = i; o["sg"] = sg; COTES.append(o)
def anneau(nom, m, k, r, z, parent, n=22):
    L = []
    for i in range(n): a, b = 2 * pi * (i + .06) / n, 2 * pi * (i + .94) / n; L.append(fus((RX * k * C(a), RY * k * S(a), z), (RX * k * C(b), RY * k * S(b), z), [(0, r * .75), (.12, r), (.88, r), (1, r * .75)], 12))
    return joint(nom, L, m, parent)
def rebord(nom, m, n, r0, r1, z0, z1, ep, parent, motif=False, bombe=.012):   # plaques du bord, évasées
    out = []
    for i in range(n):
        a, b = 2 * pi * (i + .02) / n, 2 * pi * (i + .98) / n; M_ = 12 if motif else 6; P_ = []
        for v in range(M_ + 1):
            for u in range(M_ + 1): x, y = u / M_, v / M_; g = a + (b - a) * x; k = r0 + (r1 - r0) * y; h = bombe * (S(pi * x) * S(pi * y)) ** .5; P_.append((RX * (k + h) * C(g), RY * (k + h) * S(g), z0 + (z1 - z0) * y ** 1.3 + h))
        o = obj(nom, P_, [(j * (M_ + 1) + q, j * (M_ + 1) + q + 1, (j + 1) * (M_ + 1) + q + 1, (j + 1) * (M_ + 1) + q) for j in range(M_) for q in range(M_)], m, parent=parent); out.append(o)
        if motif:
            at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            for v in range(M_ + 1):
                for u in range(M_ + 1): x, y = 2 * u / M_ - 1, v / M_; k = 1 if abs(x) < .16 + .30 * y else (.7 if .62 < abs(x) < .80 else 0); q = .75 + .25 * C(y * 22); at.data[v * (M_ + 1) + u].color = (*[(p + (w_ - p) * k) * q for p, w_ in zip((.055, .022, .008), (.92, .56, .11))], 1)
        e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = ep; e.offset = 0; e = o.modifiers.new("b", "BEVEL"); e.width = ep * .4; e.segments = 3; e.limit_method = "ANGLE"
    return out
BORD = rebord("bord", OS, 24, .985, 1.075, ZC + .055, ZC - .085, .055, CARA)
SPINE = joint("colonne", [x for i in range(11) for p in [dome(-.86 + i * .172, 0, .955)] for x in (ell(p, (.085, .075, .06)), fus(p, p + V((-.03, 0, .10)), [(0, .035), (1, .02)], 10), osl(p + V((0, -.12, -.01)), p + V((0, .12, -.01)), .02))], OS, CARA)
PLAS = vide("plastron", parent=T); PLAQ = []
for i in range(4):                                      # plastron : quatre paires de plaques sous le ventre
    for sg in (-1, 1):
        x0, x1 = -.94 + i * .47 + .012, -.94 + (i + 1) * .47 - .012; P_ = []
        for v in range(9):
            for u in range(9): x = x0 + (x1 - x0) * u / 8; w_ = .84 * math.sqrt(max(.0, 1 - (x / 1.02) ** 2)); y = .012 + (w_ - .012) * v / 8; P_.append((x, sg * y, ZC - .325 + .22 * (y / .84) ** 3))
        o = obj("plaq", P_, [(j * 9 + q, j * 9 + q + 1, (j + 1) * 9 + q + 1, (j + 1) * 9 + q) for j in range(8) for q in range(8)], OS, parent=T); g = o.modifiers.new("e", "SOLIDIFY"); g.thickness = .05; g.offset = 0; g = o.modifiers.new("b", "BEVEL"); g.width = .02; g.segments = 3; g.limit_method = "ANGLE"; PLAQ.append(o)
TRONC_ = vide("tronc", (0, 0, 0), T)
VENTRE = joint("ventre", [cotele((0, 0, ZC - .12), (1.04, .80, .17), 26, .10)], MUS, TRONC_)
HAUT = joint("haut", [cotele((0, 0, ZC - .02), (1.09, .90, .665), 38, .075, 200, 48)], CHAIR, TRONC_)
FOND = joint("fond", [cotele((0, .22, ZC - .02), (1.08, .66, .64), 32, .07, 180, 44)], CHAIR, TRONC_)     # vue en coupe : la moitié du fond
POUM = [joint(f"poumon{i}", [ell((x, -.38, ZC + .30), (.40, .24, .23), nu=30, nv=18)], POU, TRONC_) for i, x in enumerate((-.42, .34))]
for o in POUM: c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices); [setattr(v, "co", v.co - c) for v in o.data.vertices]; o.location = c; o["c"] = tuple(c)
POMPE = [joint(f"pompe{i}", faisceau((-.92 + i * .29, -.60, ZC - .06), (-.46 + i * .29, -.60, ZC - .02), .105, 5), MUS, TRONC_) for i in range(6)]
PATTES = []
for i, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, -1), (-1, 1))):
    h = vide(f"hanche{i}", (sx * .74, sy * .60, ZC - .13), T); k, f = V((sx * .20, sy * .30, -.10)), V((sx * .26, sy * .34, -.41)); O = [osl((0, 0, 0), k, .045), osl(k, f, .038)]
    for d in range(4): a = -.75 + d * .5; u_ = V((C(a), S(a) * .9, 0)) * .20 + f; O += [osl(f, u_ + V((0, 0, -.045)), .02, 1.4), fus(u_ + V((0, 0, -.045)), u_ + V((C(a) * .09, S(a) * .07, -.075)), [(0, .024), (1, .004)], 8)]
    a_, b_ = joint(f"os{i}", O, OS, h), joint(f"mu{i}", faisceau((-sx * .05, -sy * .06, .05), k + V((0, 0, .0)), .125, 6) + faisceau(k + V((0, 0, .035)), f + V((0, 0, .075)), .088, 5), MUS, h); te_ = joint(f"te{i}", [chaine([k.lerp(f, .62) + V((C(a) * .035, S(a) * .035, 0)), f + V((C(a) * .05, S(a) * .045, .045)), f + V((C(a) * .16, S(a) * .14, -.012))], [.010, .013, .008], 8) for a in (-.75, -.25, .25, .75)] + [chaine([k + V((C(a) * .055, S(a) * .055, .07)), k + V((C(a) * .066, S(a) * .066, 0)), k + V((C(a) * .05, S(a) * .05, -.07))], [.010, .017, .010], 8) for a in (-1.2, 0, 1.2, 3.1)], TEND, h)
    c_ = joint(f"pe{i}", [fus((-sx * .1, -sy * .1, .05), k, [(0, .17), (.5, .19), (1, .175)]), ell(k, (.18, .18, .18)), fus(k, f + V((0, 0, -.02)), [(0, .175), (.55, .14), (1, .15)]), ell(f + V((.03, 0, -.02)), (.175, .155, .075))] + [ell(f + V((C(a) * .15, S(a) * .13, -.04)), (.055, .045, .045)) for a in (-.75, -.25, .25, .75)], PEAU, h, .025, 8)
    g_ = joint(f"gr{i}", [fus(f + V((C(a) * .17, S(a) * .15, -.03)), f + V((C(a) * .29, S(a) * .25, -.075)), [(0, .032), (1, .006)], 8) for a in (-.75, -.25, .25, .75)], BRUN, h); PATTES.append((h, a_, b_, c_, g_)); te_.parent = b_
QUEUE = joint("queue", [osl(V((-1.05 - i * .1, 0, ZC - .16 - i * .035)), V((-1.14 - i * .1, 0, ZC - .195 - i * .035)), .035 - i * .006) for i in range(4)], OS, T); QUEUEP = joint("queuep", [fus((-1.0, 0, ZC - .13), (-1.5, 0, ZC - .34), [(0, .13), (.5, .07), (1, .012)])], PEAU, T)
# la tête : origine à la nuque
TETE = vide("tete", parent=T); MACH = vide("machoire", (.06, 0, -.07), TETE); TP = vide("tetep", parent=TETE); TETE.scale = (1.2, 1.2, 1.2); MP = vide("machp", (.06, 0, -.07), TP)
joint("crane", [ell((.20, 0, .07), (.25, .175, .15)), ell((.40, 0, .03), (.16, .12, .105)), fus((.44, 0, .02), (.60, 0, -.055), [(0, .10), (.6, .07), (1, .02)]), fus((-.12, 0, .13), (.15, 0, .16), [(0, .025), (1, .08)]), osl((.02, -.17, .0), (.36, -.15, -.02), .035), osl((.02, .17, .0), (.36, .15, -.02), .035), ell((.30, -.108, .085), (.115, .045, .115)), ell((.30, .108, .085), (.115, .045, .115))], OS, TETE, .012, 4)
for s in (-1, 1): joint("orbite", [ell((.300, s * .126, .085), (.076, .034, .075))], BRUN, TETE); oeil(TETE, (.300, s * .118, .085), .066, s, "oeilo"); joint("narine", [ell((.565, s * .035, .012), (.016, .016, .013))], NOIR, TETE); joint("joue", faisceau((.02, s * .160, .09), (.17, s * .155, -.11), .052, 5), MUZ, TETE)
joint("macho", [fus((0, s * .13, 0), (.36, s * .07, -.045), [(0, .045), (.5, .042), (1, .045)]) for s in (-1, 1)] + [ell((.40, 0, -.04), (.11, .085, .045))], OS, MACH, .014, 4)
joint("langue", [ell((.22, 0, .015), (.17, .055, .028))], LANGUE, MACH)
joint("cranep", [ell((.18, 0, .05), (.27, .20, .185)), ell((.40, 0, .015), (.17, .135, .125)), fus((.44, 0, .01), (.58, 0, -.045), [(0, .115), (.6, .08), (1, .03)])], PEAU, TP, .016, 8); joint("machp_", [ell((.20, 0, -.02), (.27, .155, .07)), ell((.40, 0, -.02), (.12, .10, .05))], PEAU, MP, .016, 6)
for s in (-1, 1): oeil(TP, (.315, s * .118, .088), .074, s, "oeilv"); joint("paup", [ell((.312, s * .122, .118), (.092, .062, .058), (s * -.30, .10, 0))], PEAU, TP); joint("paup2", [ell((.312, s * .120, .042), (.086, .058, .036), (s * .25, 0, 0))], PEAU, TP); joint("nar", [ell((.548, s * .040, .020), (.013, .012, .010))], NOIR, TP)
joint("bec", [chaine([V((.26, -.165, -.045)), V((.42, -.128, -.052)), V((.545, -.05, -.058)), V((.560, 0, -.066)), V((.545, .05, -.058)), V((.42, .128, -.052)), V((.26, .165, -.045))], [.006, .014, .017, .020, .017, .014, .006], 8)], VPLAT, TP)
cu = bpy.data.curves.new("cou", "CURVE"); cu.dimensions = "3D"; pr = bpy.data.curves.new("profil", "CURVE"); pr.dimensions = "2D"; q_ = pr.splines.new("POLY"); q_.points.add(63); q_.use_cyclic_u = True
for i, z_ in enumerate(q_.points): w_ = .128 * (1 + .13 * (abs(C(i * pi / 64 * 9)) ** .7 - .5)); z_.co = (w_ * C(i * pi / 32), w_ * S(i * pi / 32), 0, 1)
PRO = bpy.data.objects.new("profil", pr); COL.objects.link(PRO); cu.bevel_mode = "OBJECT"; cu.bevel_object = PRO; sp = cu.splines.new("NURBS"); sp.points.add(8); sp.use_endpoint_u = True; sp.order_u = 4; COU = bpy.data.objects.new("cou", cu); COL.objects.link(COU); COU.parent = T; cu.materials.append(MUS); cu.use_fill_caps = True
VERT = [joint(f"v{i}", [ell((0, 0, 0), (.075, .075, .05)), fus((0, 0, 0), (-.02, 0, .075), [(0, .035), (1, .018)], 10), osl((0, -.10, 0), (0, .10, 0), .018)], OS, T) for i in range(9)]
DROIT = [(.30, .26), (.52, .22), (.74, .14), (.95, .07), (1.14, .06), (1.30, .10), (1.45, .17), (1.58, .25), (1.70, .31)]
PLIE = [(.30, .26), (.52, .40), (.74, .34), (.76, .16), (.52, .06), (.30, -.02), (.34, -.13), (.52, -.14), (.66, -.10)]
def cou(r, haut=0, cote=0, bas=0):
    P = [V((a[0] + (b[0] - a[0]) * r, cote * (i / 8) ** 2 * (1 - r), ZC + a[1] + (b[1] - a[1]) * r + haut * (i / 8) ** 2 * (1 - r) - bas)) for i, (a, b) in enumerate(zip(DROIT, PLIE))]
    for q, p in zip(sp.points, P): q.co = (*p, 1)
    for i, o in enumerate(VERT):
        d = (P[min(8, i + 1)] - P[max(0, i - 1)]).normalized(); n = V((-d.z, 0, d.x)); o.location = P[i] + n * .10; o.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
    TETE.location = P[8] + V((.02, 0, .02)); return P
# la vraie tortue
VRAIE = []
VRAIE.append(joint("dessous", [ell((0, 0, ZC + .0), (RX * 1.0, RY * 1.0, RZ * 1.0), nu=48, nv=28)], JOINT, CARA))
for i in range(5): c = -.74 + i * .37; VRAIE.append(plaque(f"ev{i}", c - .175, c + .175, -.42, .42, ECA, 1.035, .06, parent=CARA, bombe=.055, ns=28, na=28, motif=True))
for i in range(4):
    c = -.60 + i * .40
    for sg in (-1, 1): VRAIE.append(plaque(f"ec{i}{sg}", c - .19, c + .19, sg * .47, sg * 1.28, ECA, 1.035, .06, parent=CARA, bombe=.055, ns=28, na=28, motif=True))
VRAIE += rebord("eb", ECA, 24, .99, 1.13, ZC + .10, ZC - .10, .06, CARA, True, .02); VRAIE.append(joint("plp", [ell((0, 0, ZC - .20), (1.08, .86, .15), nu=48, nv=24)], VPLAT, T)); VRAIE += [QUEUEP] + [x for p in PATTES for x in p[3:]]
COUP = COU.copy(); COUP.data = COU.data.copy(); COUP.data.materials.clear(); COUP.data.materials.append(PEAU); COUP.data.bevel_mode = "ROUND"; COUP.data.bevel_object = None; COUP.data.bevel_resolution = 8; COUP.data.bevel_depth = .15; COL.objects.link(COUP); VRAIE.append(COUP)

# ---------------- mise en scène : un plan par phrase ----------------
def tortue(t, marche=1.0, large=1.0, cotes=8.0, coupe=False, leve=0.0, colonne=True, plat=0.0, retrait=0.0, gueule=.0, poum=None, pompe=0.0, vraie=False, avance=0.0, haut=0.0, cote=0.0, rim=True, hors=(), plastron=True, chair=True, incl=0.0, fondv=True):
    T.location = (avance, 0, .02 * abs(S(t * 7)) * marche - .20 * plat); T.rotation_euler = (.025 * S(t * 7) * marche, 0, 0); CARA.location = (0, 0, leve); CARA.rotation_euler = (.12 * leve * S(t * 5) + incl, -.10 * leve, 0)
    for o in COTES:
        i = o["i"]; q = min(1, max(0, cotes - i)); CACHE(o, vraie or q <= 0 or (coupe and o["sg"] < 0) or (i, o["sg"]) in hors); o.data.shape_keys.key_blocks["large"].value = large if isinstance(large, float) else large(i); k = .001 + rebond(q, 0, 1) if q < 1 else 1; o.scale = (1, k, 1) if q < 1 else (1, 1, 1)
    [CACHE(o, vraie or not rim or large == 0.0) for o in BORD]; CACHE(SPINE, vraie or not colonne); [CACHE(o, vraie or not plastron or plat > 0) for o in PLAQ]; CACHE(VENTRE, vraie); CACHE(HAUT, vraie or coupe or not chair); CACHE(FOND, vraie or not coupe or not fondv); CACHE(QUEUE, vraie)
    TRONC_.scale = (1 + .06 * plat, 1 + .12 * plat, 1 - .55 * plat); TRONC_.location = (0, 0, .13 * plat)
    for o in POUM: CACHE(o, poum is None); g = poum or 1; o.scale = (g ** .5, g ** .5, g); o.location = V(o["c"]) - V((0, 0, .10 * (1 - g)))
    for i, o in enumerate(POMPE): CACHE(o, pompe <= i / 6 + .01); q = .5 + .5 * S(t * 6.2); o.scale = (1, 1, 1); o.location = (0, 0, .05 * q)
    for i, (h, a, b, c, g) in enumerate(PATTES):
        ph = t * 7 + (0, pi, pi, 0)[i]; h.rotation_euler = ((-1 if i % 2 == 0 else 1) * .5 * plat, .20 * S(ph) * marche + .10 * plat, .28 * C(ph) * marche); h.location.z = ZC - .13 + .05 * max(0, S(ph)) * marche; CACHE(a, vraie); CACHE(b, vraie); CACHE(b.children[0], vraie)
    P = cou(retrait, haut - .12 * plat, cote, 0 if chair or vraie or coupe else .26 + .20 * plat); TETE.rotation_euler = (0, .12 * S(t * 3.1) * (1 - retrait) + .5 * plat, .10 * S(t * 2.3) * (1 - retrait) + cote * .8); MACH.rotation_euler = MP.rotation_euler = (0, gueule, 0)
    for o in VRAIE: CACHE(o, not vraie)
    for q, p in zip(COUP.data.splines[0].points, P): q.co = (*p, 1)
    COUP.parent = T; CACHE(COU, vraie); [CACHE(o, vraie) for o in VERT]
    for o in TETE.children_recursive:
        if o.type == "MESH": CACHE(o, (o.parent in (TP, MP)) != vraie)
def plan(i, u, e, t):
    if i == 0: tortue(t, avance=-.35 + .5 * u, gueule=.15 + .12 * S(t * 5)); filme((2.8, -5.0, .95), (1.9, -4.8, 1.0), (.62, 0, .72), (.68, 0, .74), u, 26, .004, t)
    elif i == 1:                                        # on arrache la carapace, la colonne part avec
        A_ = .46; k = vite(u, A_, .34); tr_ = .03 * S(t * 60) * (.2 < u < A_); tortue(t, marche=.3 * (u < .2), leve=1.15 * k + tr_, rim=True, chair=u < A_, gueule=.1 + .55 * vite(u, .2, .2), haut=.1 * vite(u, .2, .2), plat=.25 * vite(u, A_ + .1, .3)); volent(ECL[:12], (u - A_) * DUR[1], (0, -.4, 1.0), .9)
        filme((1.0, -5.3, 1.35), (.5, -5.9, 1.25), (.1, 0, .85), (.1, 0, 1.15), u, 30, .012 + .05 * max(0, 1 - abs(u - A_) * 9), t); marque("pan", (0, -.8, 1.0))
    elif i == 2:                                        # la colonne pend sous la carapace, le corps s'effondre
        k = vite(u, .55, .16); tortue(t, marche=0, incl=-.75 if u < .55 else 0, leve=1.15 + .06 * S(t * 4), chair=False, plat=.25 + .75 * k, gueule=.35 + .3 * k)
        if u < .55: filme((-.6, -2.6, 1.0), (.6, -2.5, 1.0), (-.12, .6, 1.62), (.12, .6, 1.62), u / .55, 27, .004, t)
        else: filme((2.2, -4.0, .75), (1.9, -3.7, .7), (.45, 0, .55), (.45, 0, .50), (u - .55) / .45, 28, .03 * (1 - vite(u, .62, .2)), t)
    elif i == 3: tortue(t, marche=.2, large=0.0, cotes=vite(u, .22, .55) * 8.01, rim=False, gueule=.05, colonne=True); filme((-.9, -4.2, 2.0), (.8, -4.2, 1.7), (0, 0, .85), (.05, 0, .8), u, 30, .004, t)
    elif i == 4:                                        # il bondit sur le flanc, plante ses crocs dans les côtes, secoue la tête : elles cassent
        K, M_ = .70, .42; H = tuple((j, -1) for j in (2, 3, 4)) if u > K else (); g = u > M_; tire = vite(u, K, .14); tortue(t, marche=0, large=0.0, rim=False, hors=H, gueule=.1 + .5 * vite(u, M_, .08), haut=.12 * vite(u, M_, .1)); T.rotation_euler = (.05 * S(t * 38) * (M_ < u < K), 0, 0)
        renard((-.28, -.88), 2.3 * (1 - vite(u, -.12, .52)) + .30 * tire, .62, .15 + .72 * vite(u, .12, .18) * (1 - .52 * vite(u, M_ - .05, .06)) - .22 * tire, .22, 1 - vite(u, .28, .12), t, bas=.30 * vite(u, .15, .22) - .10 * tire, sec=.20 * S(t * 38) * (M_ < u < K + .05)); volent(ECL[:14], (u - K) * DUR[4], (-.15, -.95, 1.0), .8, 5)
        filme((1.7, -4.7, 1.45), (.9, -3.9, 1.30), (-.95, -.45, .92), (-.85, -.55, .95), u, 30, .005 + .05 * max(0, 1 - abs(u - K) * 9) + .02 * max(0, 1 - abs(u - M_) * 9), t); marque("crac", (-.15, -1.0, 1.05))
    elif i == 5: tortue(t, marche=0, large=lambda j: vite(u, .20 + j * .055, .26), gueule=.05, rim=u > .72); filme((-1.2, -3.4, 2.4), (1.0, -3.7, 2.2), (-.05, 0, .85), (.05, 0, .85), u, 30, .003, t)
    elif i == 6:                                        # même morsure sur la carapace : ses crocs cassent, il recule la tête
        K = .46; rec = vite(u, K + .02, .30); tortue(t, marche=0, gueule=.1); T.rotation_euler = (.03 * S(t * 45) * max(0, 1 - abs(u - K) * 7), 0, 0)
        renard((-.30, -1.06), 1.7 * (1 - vite(u, -.12, .50)) + .50 * rec, .62, .15 + .78 * vite(u, .08, .18) * (1 - .55 * vite(u, K - .06, .06)) + .28 * rec, .20 - .55 * rec, 1 - vite(u, .28, .10), t, bas=.30 * vite(u, .10, .22) - .22 * rec, sec=.22 * S(t * 34) * (u > K) * (1 - vite(u, K + .1, .4))); CACHE(FD, u > K); volent(DTS, (u - K) * DUR[6], (-.30, -1.12, 1.0), .75, 8)
        filme((1.7, -4.6, 1.40), (1.2, -4.1, 1.35), (-1.0, -.45, .95), (-1.15, -.60, 1.0), u, 30, .005 + .05 * max(0, 1 - abs(u - K) * 9), t); marque("tong", (-.30, -1.12, 1.05))
    elif i == 7: tortue(t, marche=0, coupe=True, poum=1 - .62 * vite(u, .45, .45) + .012 * S(t * 40) * (u > .5), gueule=.1 + .5 * vite(u, .4, .3)); filme((.5, -4.4, 1.35), (.15, -3.3, 1.2), (.1, 0, .85), (0, 0, .85), u, 30, .004 + .008 * (u > .5), t)
    elif i == 8: b = .5 + .5 * S(t * 6.2); k = vite(u, .5, .1); tortue(t, marche=0, coupe=True, poum=.38 + (.62 + .22 * b - .1) * k, pompe=vite(u, .10, .38) * 1.02, gueule=.12); filme((-.3, -3.0, .95), (.2, -3.5, 1.15), (-.1, 0, .72), (.05, 0, .82), u, 31, .003, t)
    elif i == 9: tortue(t, marche=0, gueule=.12 + .25 * vite(u, .5, .2), haut=.05); renard((2.52, 0), 1.7 * (1 - vite(u, 0, .6)), pi, .12 + .34 * vite(u, .5, .3), .10, 1 - vite(u, .45, .15), t, bas=.22 * vite(u, .3, .3)); filme((1.9, -4.4, 1.05), (2.0, -3.8, 1.0), (1.95, 0, .95), (2.05, 0, .95), u, 29, .004, t)
    elif i == 10:                                       # le cou se plie en S (vue en coupe), puis il mord dans le vide
        r = vite(u, .12, .40)
        if u < .60: tortue(t, marche=0, coupe=True, retrait=r, gueule=.05, fondv=False); renard(); filme((1.3, -3.6, 1.35), (.8, -3.1, 1.25), (.95, 0, .85), (.62, 0, .78), u / .6, 30, .003, t)
        else:
            v = (u - .60) / .40; tortue(t, marche=0, retrait=1.0, gueule=0); renard((1.50, 0), .75 * (1 - vite(v, .05, .22)), pi, .75 * (1 - vite(v, .22, .07)) + .04, .12, 0, t, bas=.30, sec=.18 * S(t * 9) * (v > .45)); filme((2.3, -4.2, 1.0), (2.0, -3.9, 1.0), (1.55, 0, .85), (1.55, 0, .85), v, 30, .004 + .04 * max(0, 1 - abs(v - .29) * 8), t); marque("clac", (2.05, -.3, .85))
    elif i == 11: vr = u > .34; tortue(t, vraie=vr, avance=-.3 + .45 * u, gueule=.08); filme((2.7, -4.8, .9), (2.3, -4.6, 1.05), (.45, 0, .74), (.55, 0, .74), u, 27, .003, t)
    else: k = vite(u, .30, .5); tortue(t, vraie=True, avance=.15 + .25 * u, gueule=.06 + .10 * max(0, S(t * 5)), cote=-.25 * k, haut=.08 * k); filme((3.1, -3.3, .75), (3.6, -2.7, .85), (1.35, 0, .84), (1.75, -.15, .98), u, 32, .003, t)

lancer(plan)
