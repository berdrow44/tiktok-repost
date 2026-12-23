# SCP-4666, « l'Homme de Yule » (Hoonah, Alaska, la douzième nuit). 100 % PREMIÈRE PERSONNE : tu es l'agent de la Fondation, tu ne te vois jamais.
# Look original : vieillard immense (2,30 m), squelettique, peau grise et sale, longue barbe et cheveux blancs, orbites creuses avec deux points pâles,
# pieds nus et orteils trop longs, pagne de toile, grand sac de jute qui bouge tout seul. Aucun gore : on suggère (le sac, les ombres, la poupée de bois).
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.dirname(ICI))
from max2d import *
import max2d as M
import fps3d as F
import horreur_peau as HP
from max_krampus_defile import vacille, grand, ciel, montagnes, soleil_neige, pierres, neige, flou, bump, silhouette, buee, fumee, nombre, d_fen_dehors, d_fen_cadre, FEN, NEIGE, LUNE, CHAUD

S, C = math.sin, math.cos
PEAU = (172, 176, 182); BARBE = (214, 216, 222); JUTE = (132, 106, 72); PAGNE = (70, 58, 46); PARKA = (58, 70, 62); GANT = (32, 32, 36)
BLOND = (226, 190, 118); BOISP = (206, 160, 108); FROID = (190, 230, 246)
def E(u): return ease(u)
def vite(u, a, b): return ease((u - a) / (b - a))
def lum_froid(k=1.0, d=(-.4, -.8)): lumiere(d=d, rim=(176, 206, 255), sh=(8, 10, 26), ks=.72, kr=.44 * k, cast=.28, co=(10, 16))
def lum_chaud(k=1.0, d=(.4, -.6)): lumiere(d=d, rim=(255, 196, 120), sh=(22, 10, 12), ks=.68, kr=.46 * k, cast=.32, co=(-10, 14))

# ================= SCP-4666 (une seule fonction pour toute la vidéo) =================
def seg(d, p, q, w0, w1, col):           # segment effilé (os sous la peau)
    L = math.hypot(q[0] - p[0], q[1] - p[1]) + 1e-6; nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
    d.polygon([(p[0] + nx * w0 / 2, p[1] + ny * w0 / 2), (q[0] + nx * w1 / 2, q[1] + ny * w1 / 2), (q[0] - nx * w1 / 2, q[1] - ny * w1 / 2), (p[0] - nx * w0 / 2, p[1] - ny * w0 / 2)], fill=col)
    d.ellipse([p[0] - w0 / 2, p[1] - w0 / 2, p[0] + w0 / 2, p[1] + w0 / 2], fill=col); d.ellipse([q[0] - w1 / 2, q[1] - w1 / 2, q[0] + w1 / 2, q[1] + w1 / 2], fill=col)
def yule(img, x, y, h, tete=0.0, aL=(8, 4), aR=(8, 4), pas=None, sac=1.0, yeux=.8, alpha=1.0, dos=False, peau=True, bouge=1.0, penche=0.0):
    """x, y = pieds ; h = taille. tete : -1..1 incline la tête. sac : 1 = le sac de jute sur l'épaule. yeux : lueur pâle (0..1)"""
    f = 2.0 if h < 700 else 1.3 if h < 1500 else 1.0
    x0, y0, x1, y1 = max(x - h * .46, -300), max(y - h * 1.04, -300), min(x + h * .46, W + 300), min(y + h * .05, H + 300)
    if x1 - x0 < 8 or y1 - y0 < 8: return {}
    ims, d, P = calque(x0, y0, x1, y1, f, (150, 152, 158)); q = h * f; X, Y = P(x, y); NW = M.NOW; sp = S(pas) if pas is not None else 0.0
    def A(u, v): return (X + (u + penche * max(0, v - .5) * .5) * q, Y - v * q)
    w = lambda k: max(1, int(q * k)); dk, lt = shade_of(PEAU, .40), light_of(PEAU, .22); rg = np.random.default_rng(11); sw = .006 * S(NW * 1.2)
    def scr(p): return (x0 + p[0] / f, y0 + p[1] / f)
    def sacjute(bx):
        c0 = A(bx, .70); pts = []
        for k in range(30):
            a = k / 30 * 6.283; r_ = 1 + .05 * S(a * 3 + 1) + .07 * bouge * max(0, S(a)) * S(NW * 2.6 + a * 2)
            pts.append((c0[0] + C(a) * .16 * q * r_, c0[1] + S(a) * .21 * q * r_))
        d.polygon(pts, fill=JUTE)
        for k in range(70):                                                        # trame de la toile
            u, v = rg.uniform(-.9, .9), rg.uniform(-.9, .9)
            if u * u + v * v < .8: p = (c0[0] + u * .15 * q, c0[1] + v * .2 * q); d.line([p, (p[0] + rg.uniform(-.03, .03) * q, p[1] + rg.uniform(.01, .05) * q)], fill=shade_of(JUTE, rg.uniform(.15, .4)), width=w(.002))
        for k in range(3):                                                         # quelque chose bouge dedans
            ph = NW * (2.0 + k * .8) + k * 2.2; bx2 = c0[0] + (-.07 + .07 * k) * q + .02 * q * S(ph); by2 = c0[1] + (.04 + .05 * S(ph * .7 + k)) * q; r2 = q * (.03 + .012 * S(ph)) * bouge
            if r2 > 1: d.ellipse([bx2 - r2, by2 - r2 * .8, bx2 + r2, by2 + r2 * .8], fill=light_of(JUTE, .16)); d.arc([bx2 - r2, by2 - r2 * .8, bx2 + r2, by2 + r2 * .8], 20, 160, fill=shade_of(JUTE, .5), width=w(.004))
        d.rectangle([*A(bx - .07, .60), *A(bx - .02, .55)], fill=shade_of(JUTE, .25)); [d.line([A(bx - .07 + i * .01, .605), A(bx - .07 + i * .01, .545)], fill=(60, 44, 30), width=w(.002)) for i in range(6)]
        top = A(bx - .045 * (1 if bx > 0 else -1), .90); d.polygon([A(bx - .09, .86), A(bx + .02, .89), top], fill=shade_of(JUTE, .12)); d.line([A(bx - .08, .87), A(bx + .01, .885)], fill=(70, 52, 34), width=w(.008))
        return top
    if sac and not dos: sacjute(.17)
    for sg in (-1, 1):                                                             # jambes trop longues, genoux saillants, pieds nus
        lv = max(0.0, sg * sp) * .05; hip, kn, an = A(sg * .035, .50), A(sg * (.05 + .012 * sp), .27 + lv * .5), A(sg * .045 + .03 * sp * sg, .045 + lv)
        seg(d, hip, kn, q * .040, q * .024, PEAU); seg(d, kn, lerp(kn, an, .35), q * .024, q * .028, PEAU); seg(d, lerp(kn, an, .35), an, q * .028, q * .015, PEAU)
        d.ellipse([kn[0] - q * .02, kn[1] - q * .018, kn[0] + q * .02, kn[1] + q * .02], fill=lt); d.arc([kn[0] - q * .02, kn[1] - q * .018, kn[0] + q * .02, kn[1] + q * .02], 20, 160, fill=dk, width=w(.004))
        d.line([lerp(kn, an, .12), lerp(kn, an, .9)], fill=dk, width=w(.0025)); d.line([lerp(hip, kn, .1), lerp(hip, kn, .85)], fill=lt, width=w(.0025)); d.ellipse([an[0] + sg * .008 * q - .007 * q, an[1] - .006 * q, an[0] + sg * .008 * q + .007 * q, an[1] + .008 * q], fill=lt)
        fx, fy = an; d.polygon([(fx - .016 * q, fy - .004 * q), (fx + .016 * q, fy - .004 * q), (fx + .034 * q, fy + .03 * q), (fx - .034 * q, fy + .03 * q)], fill=PEAU); d.line([(fx, fy), (fx + sg * .01 * q, fy + .028 * q)], fill=dk, width=w(.003))
        for k in range(5):
            tx = fx + (-.027 + k * .0135) * q + sg * .002 * q; tl = (.034, .036, .032, .028, .024)[k if sg > 0 else 4 - k] * q
            d.ellipse([tx - .0066 * q, fy + .022 * q, tx + .0066 * q, fy + .022 * q + tl], fill=shade_of(PEAU, .06 + .04 * (k % 2))); d.ellipse([tx - .0045 * q, fy + .014 * q + tl, tx + .0045 * q, fy + .024 * q + tl], fill=(118, 108, 92))
            d.line([(tx - .0055 * q, fy + .03 * q), (tx + .0055 * q, fy + .03 * q)], fill=dk, width=w(.0018))
    T = [A(-.105, .835), A(.105, .835), A(.078, .75), A(.05, .60), A(.058, .53), A(-.058, .53), A(-.05, .60), A(-.078, .75)]; d.polygon(T, fill=PEAU)
    if not dos:
        for j, v in enumerate(np.arange(.795, .62, -.026)):                       # côtes, sternum, ventre creux
            for sg in (-1, 1): d.line([A(sg * .012, v), A(sg * .042, v + .006), A(sg * (.074 - j * .003), v - .014)], fill=dk, width=w(.0045)); d.line([A(sg * .014, v + .008), A(sg * .042, v + .013), A(sg * (.07 - j * .003), v - .004)], fill=lt, width=w(.002))
        d.line([A(0, .825), A(0, .68)], fill=dk, width=w(.005)); d.ellipse([*A(-.035, .64), *A(.035, .575)], fill=shade_of(PEAU, .16)); d.ellipse([*A(-.004, .575), *A(.004, .566)], fill=dk)
        for sg in (-1, 1): d.line([A(sg * .012, .826), A(sg * .095, .842)], fill=lt, width=w(.006)); d.line([A(sg * .014, .818), A(sg * .09, .832)], fill=dk, width=w(.003))
    else:
        for v in np.arange(.82, .55, -.022): d.ellipse([*A(-.007, v + .006), *A(.007, v - .006)], fill=lt); d.arc([*A(-.007, v + .006), *A(.007, v - .006)], 0, 180, fill=dk, width=w(.003))
        for sg in (-1, 1): d.arc([*A(sg * .085 - .035, .82), *A(sg * .085 + .035, .70)] if sg < 0 else [*A(.05, .82), *A(.12, .70)], 60, 300, fill=dk, width=w(.004))
    pg = [A(-.064, .565), A(.064, .565)] + [A(.064 - i * .016, .45 + .03 * ((i * 7) % 3) / 2) for i in range(9)]; d.polygon(pg, fill=PAGNE)
    for i in range(7): d.line([A(-.05 + i * .017, .56), A(-.052 + i * .017, .47)], fill=shade_of(PAGNE, .4), width=w(.0025))
    d.line([A(-.066, .562), A(.066, .562)], fill=(46, 36, 28), width=w(.009))
    hm = {}
    for sg, ar in ((-1, aL), (1, aR)):                                             # bras jusqu'aux genoux, doigts interminables
        S0 = A(sg * .105, .825)
        if sac and ((sg == 1 and not dos) or (sg == -1 and dos)): e, m = A(sg * .19, .73), A(sg * .125, .875)
        else: e, m = arm_pts(S0[0], S0[1], q * .30, q * .30, ar[0], ar[1], sg)
        seg(d, S0, e, q * .036, q * .022, PEAU); seg(d, e, lerp(e, m, .3), q * .022, q * .025, PEAU); seg(d, lerp(e, m, .3), m, q * .025, q * .013, PEAU); d.ellipse([e[0] - q * .017, e[1] - q * .017, e[0] + q * .017, e[1] + q * .017], fill=lt)
        d.line([lerp(S0, e, .15), lerp(S0, e, .85)], fill=dk, width=w(.003)); d.line([lerp(e, m, .1), lerp(e, m, .85)], fill=dk, width=w(.003))
        hand(d, m, e, q * .75, PEAU, 1.9); d.ellipse([S0[0] - q * .028, S0[1] - q * .02, S0[0] + q * .028, S0[1] + q * .026], fill=PEAU); hm[sg] = scr(m)
    nk0, nk1 = A(tete * .006, .83), A(tete * .02, .886); limb(d, [nk0, nk1], q * .036, PEAU); [d.line([A(sg * .012 + tete * .01, .835), A(sg * .008 + tete * .02, .88)], fill=dk, width=w(.004)) for sg in (-1, 1)]
    hc = A(tete * .035, .935); rx, ry = .047 * q, .062 * q; d.ellipse([hc[0] - rx, hc[1] - ry, hc[0] + rx, hc[1] + ry], fill=PEAU); out = {"mains": hm, "yeux": []}
    if not dos:
        for sg in (-1, 1):
            d.ellipse([hc[0] + sg * .03 * q - .012 * q, hc[1] + .008 * q, hc[0] + sg * .03 * q + .012 * q, hc[1] + .036 * q], fill=shade_of(PEAU, .22))       # joues creuses
            d.ellipse([hc[0] + sg * .043 * q - .006 * q, hc[1] - .03 * q, hc[0] + sg * .043 * q + .006 * q, hc[1] - .002 * q], fill=shade_of(PEAU, .18))
            ex, ey = hc[0] + sg * .019 * q + tete * .006 * q, hc[1] - .006 * q
            d.ellipse([ex - .017 * q, ey - .012 * q, ex + .017 * q, ey + .014 * q], fill=(24, 20, 28)); d.line([(ex - sg * .004 * q - .016 * q, ey - .016 * q), (ex + .016 * q, ey - .014 * q + sg * .002 * q)], fill=dk, width=w(.006))
            rr = .0032 * q * (.4 + .6 * yeux)
            if yeux > .05: d.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=(214, 240, 248))
            out["yeux"].append(scr((ex, ey)))
        d.line([(hc[0] + tete * .008 * q, hc[1] - .004 * q), (hc[0] + .005 * q + tete * .01 * q, hc[1] + .03 * q), (hc[0] - .004 * q, hc[1] + .034 * q)], fill=dk, width=w(.004))
        d.ellipse([hc[0] - .013 * q, hc[1] + .04 * q, hc[0] + .013 * q, hc[1] + .052 * q], fill=(30, 22, 26))
    for k in range(80 if not dos else 130):                                        # longs cheveux blancs sur les côtés, crâne presque chauve
        a = rg.uniform(-3.1, -.05); s0 = (hc[0] + C(a) * rx * .97, hc[1] + S(a) * ry * .97)
        if not dos and abs(C(a)) < .62: continue
        sd = 1 if C(a) > 0 else -1; e0 = (s0[0] + sd * rg.uniform(.012, .045) * q + sw * q, hc[1] + rg.uniform(.07, .17) * q)
        d.line([s0, ((s0[0] + e0[0]) / 2 + sd * .016 * q, (s0[1] + e0[1]) / 2), e0], fill=BARBE if rg.random() < .7 else shade_of(BARBE, .3), width=w(.0022))
    for k in range(10 if not dos else 0):                                          # quelques mèches sur le crâne
        a = rg.uniform(-2.4, -.7); s0 = (hc[0] + C(a) * rx * .6, hc[1] + S(a) * ry * .75); d.line([s0, (s0[0] + C(a) * rx * .4, s0[1] + S(a) * ry * .25)], fill=shade_of(BARBE, .2), width=w(.0018))
    if not dos:
        cy0 = hc[1] + .05 * q; bt = A(sw + tete * .02, .705); bd = [(hc[0] - .03 * q, cy0 - .004 * q), (hc[0] + .03 * q, cy0 - .004 * q), (hc[0] + .046 * q, cy0 + .05 * q), (bt[0] + .03 * q, bt[1] - .05 * q), bt, (bt[0] - .03 * q, bt[1] - .05 * q), (hc[0] - .046 * q, cy0 + .05 * q)]
        d.polygon(bd, fill=shade_of(BARBE, .1))
        for k in range(120):
            u = rg.uniform(-.042, .042); s0 = (hc[0] + u * q, cy0 + rg.uniform(-.004, .03) * q); L = rg.uniform(.08, .20) * q * (1 - abs(u) * 9); e0 = (s0[0] + u * .25 * q + sw * q * 2 + rg.uniform(-.006, .006) * q, min(bt[1], s0[1] + max(.02 * q, L)))
            d.line([s0, ((s0[0] + e0[0]) / 2 + rg.uniform(-.005, .005) * q, (s0[1] + e0[1]) / 2), e0], fill=shade_of(BARBE, rg.uniform(0, .4)) if rg.random() < .6 else light_of(BARBE, .3), width=w(.0022))
        for sg in (-1, 1): d.line([(hc[0] + sg * .004 * q, hc[1] + .036 * q), (hc[0] + sg * .022 * q, hc[1] + .046 * q), (hc[0] + sg * .03 * q, hc[1] + .07 * q)], fill=BARBE, width=w(.006))
    if sac and dos: out["sac"] = scr(sacjute(-.17))
    if peau: ims = HP.horreur(ims, 3, veines=.45, force=.72)
    relief(img, ims, x0, y0, h, f, alpha); out["tete"] = scr(hc) + (ry / f,)
    if yeux > .05 and not dos:
        for ex, ey in out["yeux"]: lueur(img, ex, ey, max(6, h * .02), FROID, .45 * yeux * alpha)
    return out

def s_yule(v=0.0, t=0.0, sac=1.0, aL=(8, 4), aR=(8, 4), dos=False, tete=0.0, penche=0.0):
    k = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    def d(im): M.horloge(k * .2 + 1.0); yule(im, 540, 1650, 1300, pas=k * math.pi / 4 if v else None, sac=sac, aL=aL, aR=aR, dos=dos, tete=tete, penche=penche, yeux=.9)
    return F.sprite(("yule4666", k, sac, aL, aR, dos, tete, penche, bool(v)), d, 1300)
def s_agent(v=0.0, t=0.0, dos=True, ph=0, arme=True):
    k = (int(t * v / (2 * math.pi) * 8) + ph) % 8 if v else 0
    def d(im): M.horloge(k * .2 + ph); perso(im, 540, 1650, 1300, 'garde', back=dos, walk=k * math.pi / 4 if v else None, aL=(40, 70) if arme else (14, 6), aR=(46, 84) if arme else (14, 6), expr='inquiet')
    return F.sprite(("agent4666", k, dos, arme, bool(v), ph), d, 1300)

# ================= 3D : la plaine de neige en première personne =================
_T3 = {}
RW3, RH3, OEIL = 540, 960, 1.65
def tex_neige():
    if "n" not in _T3:
        r = np.random.default_rng(3); n = 512
        big = np.asarray(Image.fromarray(r.integers(0, 255, (18, 18), np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
        yy, xx = np.mgrid[0:n, 0:n]; st = np.sin((xx * .9 + yy * .35) / 7 + np.sin(yy / 40) * 2) * np.sin(yy / 90)
        v = 1 + (big - .5) * .26 + r.normal(0, .03, (n, n)) + .05 * st; tex = np.array((206, 218, 238), np.float32) * v[..., None]
        im = Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for k in range(16): zc = k * 32 + 8; xc = 6 + (k % 2) * 16; d.ellipse([xc - 5, zc - 10, xc + 5, zc + 10], fill=(150, 162, 192)); d.ellipse([xc - 4, zc - 9, xc + 4, zc - 2], fill=(130, 142, 176))
        for _ in range(500): a, b = r.integers(0, n, 2); d.point((int(a), int(b)), fill=(255, 255, 255))
        _T3["n"] = np.asarray(im)
    return _T3["n"]
def d_pano():          # 360° autour de toi : ciel, aurore, lune, forêt, et la ferme droit devant (colonne 1024)
    c = Cv(2048, 640); r = np.random.default_rng(21); c.grad((0, 0, 2048, 424), (4, 8, 22), (40, 56, 90))
    for _ in range(420): x, y = r.uniform(0, 2048), r.uniform(0, 380); q = r.uniform(.4, 1.6); c.e((x - q, y - q, x + q, y + q), (230, 236, 255, int(r.uniform(70, 255))))
    for k in range(5): y0 = 90 + k * 26; c.soft(lambda d: d.polygon([(x, y0 + 60 * S(x / 210 + k)) for x in range(0, 2049, 32)] + [(x, y0 + 60 * S(x / 210 + k) + 70) for x in range(2048, -1, -32)], fill=255), 22, (70, 220, 150), .16)
    x, y = 1360, 150; c.soft(lambda d: d.ellipse([x - 120, y - 120, x + 120, y + 120], fill=255), 40, (130, 160, 220), .4); c.e((x - 34, y - 34, x + 34, y + 34), (236, 238, 226))
    c.grad((0, 420, 2048, 640), (150, 166, 204), (196, 208, 232))
    pts = [(0, 420)] + [(x, 420 - 40 - 50 * abs(S(x / 300)) - 25 * S(x / 77)) for x in range(0, 2049, 40)] + [(2048, 420)]; c.p(pts, (54, 66, 100)); c.p([(a, b + 8) for a, b in pts[1:-1]][::3] + [(2048, 420), (0, 420)], (60, 74, 108))
    x = 0
    while x < 2048:
        if abs(x - 1024) > 70: pine(c, x, 428, r.uniform(36, 110), (18, 30, 36), int(r.integers(9999)))
        x += r.uniform(9, 22)
    hx = 1024; c.r((hx - 30, 398, hx + 22, 424), (60, 42, 32)); c.p([(hx - 36, 400), (hx - 4, 380), (hx + 28, 400)], NEIGE); c.r((hx - 8, 404, hx + 2, 412), (255, 200, 110)); c.r((hx + 30, 404, hx + 58, 424), (90, 34, 30)); c.p([(hx + 26, 406), (hx + 44, 394), (hx + 62, 406)], NEIGE)
    c.soft(lambda d: d.ellipse([hx - 26, 390, hx + 16, 424], fill=255), 8, (255, 190, 100), .35); c.noise(3, 21); return c.out()
def vue3d(cam, t, sprites=(), lampe=1.0, flashs=()):
    """cam = F.Cam (x, z en mètres, lacet, tangage, roulis, champ) ; sprites = [(sprite, x, z, hauteur_m)] ; flashs = [(x, z, force)] lueurs (coups de feu)"""
    if "p" not in _T3: _T3["p"] = np.asarray(fond("pano"))
    PANO, T = _T3["p"], tex_neige(); w, h = RW3, RH3; f = (w / 2) / math.tan(math.radians(cam.champ) / 2)
    xs = (np.arange(w, dtype=np.float32) + .5 - w / 2) / f; ys = -(np.arange(h, dtype=np.float32) + .5 - h / 2) / f + math.tan(cam.tangage)
    X, Y = np.meshgrid(xs, ys); ca, sa = C(cam.lacet), S(cam.lacet); dx, dz, dy = X * ca + sa, -X * sa + ca, Y; hz = np.sqrt(dx * dx + dz * dz); ey = OEIL + cam.y
    sol = dy < -.004; tg = np.where(sol, ey / np.where(sol, -dy, 1), 0); px, pz = cam.x + dx * tg, cam.z + dz * tg; dist = tg * np.sqrt(hz * hz + dy * dy)
    az, el = np.arctan2(dx, dz), np.arctan2(dy, hz); col = PANO[np.clip((420 - el * 326).astype(np.int64), 0, 639), (1024 + az * 326).astype(np.int64) % 2048].astype(np.float32)
    tc = T[(pz * 32).astype(np.int64) % 512, (px * 32).astype(np.int64) % 512].astype(np.float32)
    ang = np.sqrt((X - .03 * S(t * 2.1)) ** 2 + (Y - math.tan(cam.tangage) + .10) ** 2); torche = lampe * np.exp(-(ang / .30) ** 2) * np.exp(-dist / 22) * 1.5
    lit = tc * (np.array((.50, .58, .82), np.float32) + torche[..., None] * np.array((1.0, .92, .74), np.float32))
    for fx, fz, fk in flashs: lit = lit * (1 + fk * .6 * np.exp(-((px - fx) ** 2 + (pz - fz) ** 2) / 18))[..., None]
    k = np.exp(-dist / 70)[..., None]; im = np.where(sol[..., None], lit * k + col * (1 - k), col); fr = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    L = []
    for sp, x, z, hm in sprites:
        rx, rz = x - cam.x, z - cam.z; zc, xc = rx * sa + rz * ca, rx * ca - rz * sa
        if zc > .3: L.append((zc, xc, sp, x, z, hm))
    for zc, xc, sp, x, z, hm in sorted(L, key=lambda s: -s[0]):
        kk = f * hm / zc / sp.info["hauteur"]; sw, sh = int(sp.width * kk), int(sp.height * kk)
        if sw < 2 or sh < 2 or sw > 5000 or sh > 7000: continue
        fx_, fy_ = w / 2 + f * xc / zc, h / 2 - f * ((-ey) / zc - math.tan(cam.tangage)); sx, sy = fx_ - sp.info["axe"] * kk, fy_ - sp.info["pieds"] * kk
        m = Image.new("L", (w, h), 0); rr = .34 * hm * f / zc; ImageDraw.Draw(m).ellipse([fx_ - rr, fy_ - rr * .2, fx_ + rr, fy_ + rr * .2], fill=150); fr.paste((40, 50, 80), (0, 0), m.filter(ImageFilter.GaussianBlur(max(1, rr * .2))))
        a0, b0 = max(0, int(-sx)), max(0, int(-sy)); a1, b1 = min(sw, int(w - sx) + 1), min(sh, int(h - sy) + 1)
        if a1 <= a0 or b1 <= b0: continue
        a = np.asarray(sp.resize((a1 - a0, b1 - b0), Image.BILINEAR, box=(a0 / kk, b0 / kk, a1 / kk, b1 / kk))).astype(np.float32)
        exx = (sx + (a0 + a1) / 2 - w / 2) / f; lm = .62 + lampe * math.exp(-(exx / .40) ** 2) * math.exp(-zc / 18) * .9 + sum(fk * .8 for _, _, fk in flashs); br = math.exp(-zc / 80)
        rgb = np.clip(a[..., :3] * np.array((.86, .92, 1.08)) * min(1.4, lm) * br + np.array((40, 54, 86)) * (1 - br), 0, 255)
        o = Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA"); fr.paste(o, (int(sx + a0), int(sy + b0)), o)
    fr = fr.resize((W, H), Image.BICUBIC)
    if cam.roulis: kz = 1 + abs(S(math.radians(cam.roulis))) * 1.85; fr = fr.rotate(cam.roulis, Image.BICUBIC).resize((W, H), Image.BICUBIC, box=(W / 2 - W / 2 / kz, H / 2 - H / 2 / kz, W / 2 + W / 2 / kz, H / 2 + H / 2 / kz))
    return fr

# ================= toi : tes mains gantées, ta lampe, ta tablette thermique =================
def bras(img, main, coude, gros=140, col=GANT, doigts=1.0, manche=PARKA):
    pad = gros * 2.4; x0, y0, x1, y1 = min(main[0], coude[0]) - pad, min(main[1], coude[1]) - pad, max(main[0], coude[0]) + pad, max(main[1], coude[1]) + pad
    ims, d, P = calque(x0, y0, x1, y1, 1.0, manche); mi = lerp(coude, main, .70)
    limb(d, [P(*coude), P(*mi)], gros * 1.35, manche); limb(d, [P(*lerp(coude, main, .64)), P(*mi)], gros * 1.5, light_of(manche, .12)); limb(d, [P(*mi), P(*main)], gros * .8, col)
    hand(d, P(*main), P(*mi), gros * 13, col, doigts); relief(img, ims, x0, y0, 900, 1.0)
def lampe(img, t, cx, cy, a=.24):
    j = 8 * S(t * 3.1); faisceau(img, (770, 820, 1570), (cx - 230, cx + 230, cy), (255, 240, 200), a, 24); lueur(img, cx, cy, 280, (255, 236, 190), .28)
    bras(img, (860, 1720 + j), (1100, 2300), 130); ims, d, P = calque(500, 1350, 1080, 1900, 1.0, (40, 42, 46))
    d.line([P(895, 1765 + j), P(780, 1595 + j)], fill=(40, 42, 46), width=104); d.line([P(800, 1628 + j), P(774, 1588 + j)], fill=(150, 156, 160), width=140)
    for k in range(3): d.line([P(842 + k * 22, 1684 + k * 26 + j), P(912 + k * 22, 1654 + k * 26 + j)], fill=GANT, width=40)
    relief(img, ims, 500, 1350, 500, 1.0); lueur(img, 778, 1592 + j, 80, (255, 250, 220), .8)
TAB = (190, 760, 890, 1300)
def tablette(img, t, ecran, txt="THERMIQUE", dist=None, rouge=False):
    j = 10 * S(t * 2.3); x0, y0, x1, y1 = TAB[0], TAB[1] + j, TAB[2], TAB[3] + j; d = ImageDraw.Draw(img)
    for s_, (mx, my) in ((-1, (x0 + 10, y1 - 60)), (1, (x1 - 10, y1 - 60))): bras(img, (mx, my + 60), (540 + s_ * 640, 2350), 150)
    d.rounded_rectangle([x0 - 40, y0 - 46, x1 + 40, y1 + 46], 40, fill=(30, 32, 30)); d.rounded_rectangle([x0 - 30, y0 - 36, x1 + 30, y1 + 36], 34, fill=(56, 60, 52))
    for xx in (x0 - 20, x1 + 20): [d.ellipse([xx - 8, yy - 8, xx + 8, yy + 8], fill=(24, 24, 22)) for yy in (y0, y1)]
    e = ecran.resize((int(x1 - x0), int(y1 - y0)), Image.BILINEAR); img.paste(e, (int(x0), int(y0))); d = ImageDraw.Draw(img, "RGBA")
    for yy in range(int(y0), int(y1), 6): d.line([(x0, yy), (x1, yy)], fill=(0, 0, 0, 40))
    d.text((x0 + 20, y0 + 18), txt, font=police(30), fill=(240, 240, 240, 230)); d.text((x1 - 20, y0 + 18), "REC", font=police(30), fill=(255, 60, 50, 240 if S(t * 6) > 0 else 60), anchor="ra")
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; [d.line(p, fill=(255, 255, 255, 170), width=3) for p in ([(cx - 50, cy), (cx - 16, cy)], [(cx + 16, cy), (cx + 50, cy)], [(cx, cy - 50), (cx, cy - 16)], [(cx, cy + 16), (cx, cy + 50)])]
    if dist: d.text((x1 - 20, y1 - 20), dist, font=police(44), fill=(255, 70, 60) if rouge else (255, 255, 255), anchor="rd")
    lueur(img, cx, cy, 420, (120, 120, 255), .12)
def chaleur(h0):                       # palette thermique : du violet (froid) au jaune (chaud)
    g = np.linspace(0, 1, h0)[:, None]; a = np.array((255, 240, 120)); b = np.array((236, 70, 30)); return Image.fromarray(np.repeat((a * (1 - g) + b * g).astype(np.uint8)[:, None, :].reshape(h0, 1, 3), W, 1))
def thermo(t, fig, agents=(), glitch=0.0):
    """écran de la caméra thermique : fig = (x, y, h) de SCP-4666 (froid, presque noir), agents = [(x, y, h, dos)] (chauds)"""
    img = Image.new("RGB", (W, H)); c = ImageDraw.Draw(img); r = np.random.default_rng(4)
    for yy in range(0, H, 8): k = yy / H; c.rectangle([0, yy, W, yy + 8], fill=mixc((14, 6, 46), (64, 46, 150), k) if yy < 900 else mixc((70, 60, 170), (110, 96, 200), (yy - 900) / 1020))
    for i in range(26): x = i * 46 + r.uniform(-12, 12); hh = r.uniform(220, 420); c.polygon([(x - 40, 905), (x, 905 - hh), (x + 40, 905)], fill=(26, 14, 80))
    for _ in range(140): x, y = r.uniform(0, W), r.uniform(900, H); c.ellipse([x - 30, y - 4, x + 30, y + 4], fill=(96, 80, 190))
    for x, y, h0, dos in agents:
        m = Image.new("RGB", (W, H)); M.VIE = False; perso(m, x, y, h0, 'garde', back=dos, aL=(40, 70), aR=(46, 84)); M.VIE = True
        mk = m.convert("L").point(lambda v: 255 if v > 4 else 0).filter(ImageFilter.GaussianBlur(3)); img.paste(chaleur(H), (0, 0), mk)
    if fig:
        x, y, h0 = fig; z = Image.new("RGB", (W, H)); yule(z, x, y, h0, peau=False, yeux=0)
        mk = z.convert("L").point(lambda v: 255 if v > 4 else 0); img.paste((60, 56, 150), (0, 0), mk.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4))); img.paste((6, 4, 20), (0, 0), mk.filter(ImageFilter.GaussianBlur(2)))
    if glitch > 0:
        for k in range(int(10 * glitch)): yy = int(r.uniform(0, H)); hh = int(r.uniform(10, 80)); band = img.crop((0, yy, W, yy + hh)); img.paste(band, (int(r.uniform(-80, 80) * glitch), yy))
    return img.filter(ImageFilter.GaussianBlur(2))

# ================= décors (dessinés une fois) =================
def d_ferme():         # la ferme isolée dans la vallée enneigée, la nuit (fenêtre de Lili allumée à l'étage)
    c = Cv(); ciel(c, 41, (830, 300)); r = np.random.default_rng(42)
    for k in range(4): y0 = 380 + k * 60; c.soft(lambda d: d.polygon([(x, y0 + 80 * S(x / 260 + k)) for x in range(0, W + 1, 30)] + [(x, y0 + 80 * S(x / 260 + k) + 90) for x in range(W, -1, -30)], fill=255), 26, (70, 220, 150), .14)
    montagnes(c, 43, 1000); soleil_neige(c, 0, 1160, W, H, 44)
    for x in np.arange(-20, W + 40, 34): pine(c, x, 1180 + r.uniform(-10, 10), r.uniform(120, 220), (22, 38, 42), int(x) + 107)
    x0, x1, yb = 330, 760, 1310; wood(c, x0, 1020, x1, yb, (104, 70, 46), False, 45)
    for k in range(14): c.l([(x0, 1030 + k * 20), (x1, 1030 + k * 20)], 2, (60, 40, 28))
    c.p([(x0 - 40, 1030), (545, 800), (x1 + 40, 1030)], (54, 40, 32)); c.p([(x0 - 52, 1032), (545, 780), (x1 + 52, 1032), (x1 + 30, 1016), (545, 812), (x0 - 30, 1016)], NEIGE)
    for k in range(30): X = x0 - 40 + k * 17; c.p([(X - 3, 1030), (X + 3, 1030), (X, 1030 + 10 + (k * 13) % 26)], (210, 226, 242))
    c.r((660, 830, 700, 930), (70, 58, 54)); c.r((654, 824, 706, 836), NEIGE)
    for (a, b, on) in ((585, 900, 1), (380, 1120, 0), (480, 1120, 1), (640, 1120, 0)):
        c.r((a - 8, b - 8, a + 78, b + 98), (50, 34, 24)); c.r((a, b, a + 70, b + 90), (255, 196, 110) if on else (24, 30, 46)); c.l([(a + 35, b), (a + 35, b + 90)], 5, (50, 34, 24)); c.l([(a, b + 45), (a + 70, b + 45)], 5, (50, 34, 24)); c.r((a - 10, b + 94, a + 80, b + 104), NEIGE)
    c.r((560, 1180, 620, yb), (60, 40, 26)); c.p([(x0 - 10, 1190), (x1 + 10, 1190), (x1 + 30, 1230), (x0 - 30, 1230)], (80, 60, 44)); c.r((x0 - 30, 1226, x1 + 30, 1236), NEIGE)
    for x in (x0 - 20, 450, 670, x1 + 20): c.r((x - 6, 1230, x + 6, yb), (70, 50, 36))
    wood(c, 800, 1080, 1070, 1320, (112, 38, 30), True, 46); c.p([(780, 1090), (935, 980), (1090, 1090)], (60, 36, 30)); c.p([(770, 1094), (935, 966), (1100, 1094), (1080, 1080), (935, 990), (790, 1080)], NEIGE); c.r((880, 1180, 990, 1320), (60, 24, 20)); c.l([(880, 1180), (990, 1320)], 5, (210, 200, 190)); c.l([(990, 1180), (880, 1320)], 5, (210, 200, 190))
    c.p([(0, 1330), (W, 1300), (W, H), (0, H)], (196, 208, 232)); soleil_neige(c, 0, 1320, W, H, 47)
    for x in range(-20, W + 60, 110): c.r((x, 1500, x + 16, 1640), (64, 46, 34)); c.p([(x - 4, 1500), (x + 20, 1500), (x + 8, 1478)], NEIGE)
    c.l([(-20, 1540), (W + 20, 1520)], 4, (64, 46, 34)); c.l([(-20, 1590), (W + 20, 1570)], 4, (64, 46, 34))
    c.rr((40, 1380, 300, 1490), 20, (18, 20, 24)); c.rr((80, 1330, 260, 1400), 16, (24, 26, 30)); c.r((100, 1342, 240, 1392), (40, 56, 70)); [c.e((x - 24, 1466, x + 24, 1514), (8, 8, 10)) for x in (90, 250)]; c.r((44, 1420, 70, 1440), (255, 240, 200))
    c.light([(830, 300, 600, 600, LUNE, .5), (620, 940, 220, 200, CHAUD, .7), (515, 1160, 200, 160, CHAUD, .5), (60, 1430, 220, 120, (1, .95, .8), .7)], (.58, .62, .80)); c.noise(4, 41); return c
LW = (585, 900, 655, 990)
def d_sol():           # la neige de très près, la ferme floue au fond
    c = Cv(); c.grad((0, 0, W, 900), (8, 12, 30), (40, 52, 84)); c.soft(lambda d: d.ellipse([380, 640, 700, 900], fill=255), 50, (255, 190, 110), .45)
    for x, y, q in ((450, 760, 40), (600, 760, 34), (520, 700, 26)): c.soft(lambda d: d.ellipse([x - q, y - q, x + q, y + q], fill=255), 14, (255, 200, 120), .6)
    for x in range(-40, W + 40, 70): c.soft(lambda d: d.polygon([(x - 50, 900), (x, 600 - (x * 7) % 140), (x + 50, 900)], fill=255), 18, (14, 22, 30), .8)
    c.grad((0, 880, W, H), (150, 164, 200), (214, 224, 244)); r = np.random.default_rng(51)
    for _ in range(90): x, y = r.uniform(0, W), r.uniform(900, H); q = (y - 860) * r.uniform(.15, .5); c.soft(lambda d: d.ellipse([x - q, y - q * .14, x + q, y + q * .14], fill=255), 8, (240, 246, 255), .4)
    for _ in range(60): x, y = r.uniform(0, W), r.uniform(900, H); q = (y - 860) * r.uniform(.1, .3); c.soft(lambda d: d.ellipse([x - q, y, x + q, y + q * .16], fill=255), 8, (110, 124, 170), .3)
    for _ in range(900): x, y = r.uniform(0, W), r.uniform(900, H); c.e((x - 1, y - 1, x + 1, y + 1), (255, 255, 255))
    c.light([(540, 1500, 600, 500, (.9, .95, 1.1), .5)], (.62, .66, .82)); c.noise(3, 51); return c
def d_chambre():       # la chambre de Lili, vue de la porte : papier peint, lit, veilleuse, jouets, dessins d'enfant, fenêtre
    c = Cv(); paper(c, 0, 0, W, 1250, (150, 170, 186), (96, 112, 132), (210, 150, 140), 4, 96, 116); floor_persp(c, 1250, H, 540, 3)
    wood(c, 0, 1226, W, 1256, (200, 190, 170), False, 61)
    b = (110, 500, 430, 980); c.soft(lambda d: d.rectangle([80, 470, 460, 1020], fill=255), 20, a=.45); pane(c, b, d_fen_dehors().out().crop((240, 640, 840, 1540)))
    win_frame(c, b, (214, 210, 196), 20, 2); c.l([(270, 500), (270, 980)], 9, (214, 210, 196)); c.l([(110, 740), (430, 740)], 9, (214, 210, 196)); curtain(c, 60, 150, 470, 1060, (220, 150, 160), 1, 6); curtain(c, 390, 480, 470, 1060, (220, 150, 160), -1, 7); c.rr((50, 458, 490, 470), 6, (150, 104, 62))
    c.soft(lambda d: d.rectangle([600, 980, 1010, 1260], fill=255), 14, a=.5); wood(c, 600, 960, 1010, 1240, (170, 118, 74), True, 62); c.rr((620, 990, 990, 1200), 30, None, (110, 72, 44), 6)
    for k in range(6): x = 640 + k * 64; c.l([(x, 1000), (x, 1190)], 5, (120, 80, 50))
    c.p([(590, 1236), (1020, 1236), (1070, 1560), (540, 1560)], (236, 232, 222)); c.e((660, 1180, 900, 1290), (246, 244, 236)); c.arc((660, 1180, 900, 1290), 180, 360, (200, 196, 190), 3)
    c.r((540, 1560, 1070, 1620), (150, 100, 64)); [c.r((x, 1560, x + 30, 1700), (130, 86, 54)) for x in (550, 1030)]
    wood(c, 720, 690, 1040, 712, (160, 110, 70), seed=63); r = np.random.default_rng(64)
    for k in range(4): x = 740 + k * 70; col = [(200, 70, 60), (70, 120, 180), (230, 190, 60), (90, 160, 90)][k]; c.rr((x, 640, x + 46, 690), 6, col); c.d.text((x * 2 + 46, 1330), "ABCD"[k], font=police(60), fill=(250, 250, 240), anchor="mm")
    c.e((1000, 598, 1060, 658), (150, 100, 60)); c.e((990, 640, 1070, 700), (150, 100, 60)); [c.e((x - 13, 586, x + 13, 612), (150, 100, 60)) for x in (1004, 1056)]; [c.e((x - 4, 618, x + 4, 626), (20, 14, 10)) for x in (1020, 1040)]
    c.r((200, 1080, 380, 1200), (250, 248, 236)); stick(c, 250, 1180, 70, (60, 100, 160))
    c.l([(320, 1180), (320, 1100)], 2, (20, 20, 20)); c.e((312, 1086, 328, 1102), None, (20, 20, 20), 2); c.l([(300, 1130), (340, 1130)], 2, (20, 20, 20)); c.l([(330, 1130), (346, 1150)], 2, (20, 20, 20)); c.e((338, 1140, 368, 1176), None, (110, 80, 50), 3)
    c.r((640, 300, 840, 460), (250, 248, 236)); stick(c, 690, 440, 80, (200, 60, 60)); stick(c, 740, 440, 60, (230, 160, 40)); c.p([(770, 440), (770, 400), (800, 376), (830, 400), (830, 440)], (120, 160, 220)); [c.l([(x, 312), (x + 10, 330)], 3, (240, 200, 40)) for x in (800, 816)]
    c.r((940, 1040, 980, 1080), (230, 220, 200)); c.e((930, 1000, 990, 1050), (255, 230, 150))
    for x0_, x1_ in ((0, 60), (1020, W)): wood(c, x0_, 0, x1_, H, (110, 74, 48), True, 65 + x0_)
    c.light([(960, 1020, 360, 360, CHAUD, 1.0), (270, 740, 320, 500, LUNE, .55), (800, 1300, 500, 400, CHAUD, .35)], (.30, .30, .38)); c.noise(3, 61); return c
def d_couette():       # la couette en patchwork (RGBA), posée sur Lili
    c = Cv(col=(1, 2, 3)); r = np.random.default_rng(66); cols = [(196, 84, 70), (230, 196, 120), (90, 130, 170), (240, 236, 220), (120, 160, 110)]
    P_ = lambda u, v: (600 - 50 * v + (990 + 70 * v - (600 - 50 * v)) * u, 1236 + 320 * v)
    for i in range(7):
        for j in range(5): c.p([P_(i / 7, j / 5), P_((i + 1) / 7, j / 5), P_((i + 1) / 7, (j + 1) / 5), P_(i / 7, (j + 1) / 5)], jit(cols[(i + j * 2) % 5], r, 10))
    for i in range(8): c.l([P_(i / 7, 0), P_(i / 7, 1)], 2, (80, 60, 50))
    for j in range(6): c.l([P_(0, j / 5), P_(1, j / 5)], 2, (80, 60, 50))
    c.p([P_(0, 0), P_(1, 0), (P_(1, 0)[0], P_(1, 0)[1] + 18), (P_(0, 0)[0], P_(0, 0)[1] + 18)], (246, 240, 226)); im = c.out(); a = np.asarray(im).astype(int)
    im.putalpha(Image.fromarray(np.where(np.abs(a - [1, 2, 3]).sum(2) < 5, 0, 255).astype(np.uint8))); return im
def d_calendrier():    # le calendrier de décembre, punaisé sur les planches de la cuisine
    c = Cv(); wood(c, 0, 0, W, H, (120, 84, 56), True, 71); c.soft(lambda d: d.rectangle([140, 380, 960, 1500], fill=255), 18, a=.6); c.r((130, 360, 950, 1480), (240, 234, 216))
    c.r((130, 360, 950, 600), (170, 40, 36)); c.d.text((540 * 2, 470 * 2), "DÉCEMBRE", font=police(180), fill=(250, 244, 230), anchor="mm"); c.d.text((540 * 2, 560 * 2), "2026", font=police(70), fill=(250, 220, 200), anchor="mm")
    for k, j in enumerate("LMMJVSD"): c.d.text(((185 + k * 108) * 2, 640 * 2), j, font=police(56), fill=(120, 40, 36), anchor="mm")
    for dd in range(1, 32): x, y = cal(dd); c.r((x - 50, y - 56, x + 50, y + 56), (250, 246, 232)); c.d.text(((x + 38) * 2, (y - 40) * 2), str(dd), font=police(50), fill=(40, 34, 30), anchor="rm")
    c.d.text((((185 + 3 * 108) + 38) * 2, (1418 - 40) * 2), "1 JANV.", font=police(40), fill=(170, 40, 36), anchor="rm"); c.r((468, 1420, 582, 1424), (170, 40, 36))
    c.e((530, 330, 550, 350), (200, 40, 40)); c.light([(540, 900, 700, 800, CHAUD, .8)], (.5, .45, .42)); c.noise(3, 71); return c
def cal(dd): k = dd; return 185 + (k % 7) * 108, 720 + (k // 7) * 124
def d_bureau():        # la table de briefing dans le camion de la Fondation
    c = Cv(); c.grad((0, 0, W, H), (40, 44, 46), (20, 22, 24)); r = np.random.default_rng(81)
    for _ in range(400): x, y = r.uniform(0, W), r.uniform(0, H); c.l([(x, y), (x + r.uniform(20, 90), y + r.uniform(-2, 2))], 1, (90, 96, 100, 60))
    for x in range(0, W, 270): c.l([(x, 0), (x, H)], 3, (14, 14, 16))
    c.rr((640, 140, 980, 420), 30, (20, 20, 22)); c.e((700, 180, 920, 380), (70, 40, 26)); c.e((720, 200, 900, 360), (34, 18, 10)); c.arc((940, 200, 1040, 340), 270, 90, (20, 20, 22), 20)
    c.r((60, 1500, 420, 1880), (220, 214, 196)); [c.l([(90, 1560 + k * 40), (390, 1560 + k * 40)], 3, (120, 120, 130)) for k in range(7)]
    c.light([(540, 800, 600, 700, (1, .96, .86), 1.0)], (.4, .42, .46)); c.noise(4, 81); return c
def d_gravure():       # gravure ancienne : l'Homme de Yule traverse un village de nuit, un sac sur l'épaule
    c = Cv(); c.r((0, 0, W, H), (214, 196, 156)); r = np.random.default_rng(91)
    for _ in range(80): x, y = r.uniform(0, W), r.uniform(0, H); c.soft(lambda d: d.ellipse([x, y, x + r.uniform(60, 200), y + r.uniform(40, 140)], fill=255), 30, (150, 120, 70), .18)
    ink = (44, 32, 24); c.rr((90, 260, 990, 1560), 1, None, ink, 6); c.rr((110, 280, 970, 1540), 1, (226, 210, 172), ink, 2)
    for y in range(290, 900, 9): c.l([(115, y), (965, y + 4)], 1, (60, 46, 34, 120))
    c.e((720, 380, 860, 520), (240, 228, 196), ink, 3)
    for x, w_, h_ in ((150, 160, 180), (330, 120, 140), (760, 180, 200)):
        c.p([(x, 1200), (x, 1200 - h_), (x + w_ / 2, 1200 - h_ - w_ * .6), (x + w_, 1200 - h_), (x + w_, 1200)], (226, 210, 172)); c.l([(x, 1200), (x, 1200 - h_), (x + w_ / 2, 1200 - h_ - w_ * .6), (x + w_, 1200 - h_), (x + w_, 1200)], 3, ink)
        for k in range(int(h_ / 10)): c.l([(x + 4, 1200 - k * 10), (x + w_ - 4, 1200 - k * 10 - 3)], 1, ink); c.r((x + w_ * .4, 1200 - h_ * .6, x + w_ * .6, 1200 - h_ * .3), (30, 22, 16))
    for y in range(1200, 1540, 12): c.l([(115, y), (965, y + 3)], 1.2, (60, 46, 34, 140))
    c.rr((240, 1580, 840, 1700), 1, (226, 210, 172), ink, 3)
    c.d.text((1080, 1640 * 2), "L'HOMME DE YULE", font=police(84), fill=ink, anchor="mm")
    c.noise(6, 91); return c
def d_carte():         # carte du pôle Nord : le cercle du 40e parallèle
    c = Cv(); c.r((0, 0, W, H), (20, 26, 34)); cx, cy = 540, 960; r = np.random.default_rng(101)
    c.e((cx - 480, cy - 480, cx + 480, cy + 480), (40, 70, 96)); [c.e((cx - k, cy - k, cx + k, cy + k), None, (80, 120, 150), 1.5) for k in (120, 240, 360, 480)]
    for a in range(0, 360, 30): c.l([(cx, cy), (cx + C(math.radians(a)) * 480, cy + S(math.radians(a)) * 480)], 1.2, (80, 120, 150))
    nz = np.asarray(Image.fromarray(r.integers(0, 255, (9, 9), np.uint8)).resize((960, 960), Image.BICUBIC), np.float32); yy, xx = np.mgrid[0:960, 0:960]; rr_ = np.hypot(xx - 480, yy - 480)
    land = ((nz > 132) & (rr_ < 470) & (rr_ > 130)).astype(np.uint8) * 255; m = Image.fromarray(land).filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 128 else 0).resize((1920, 1920))
    c.im.paste((196, 184, 150), (cx * 2 - 960, cy * 2 - 960), m); c.re()
    c.e((cx - 110, cy - 110, cx + 110, cy + 110), (230, 236, 244)); c.light([(540, 960, 700, 700, (1, 1, 1), .4)], (.7, .7, .75)); c.noise(3, 101); return c
def d_plafond():       # au lit, les yeux au plafond : planches, poutre, lustre
    c = Cv(); r = np.random.default_rng(111)
    for i in range(12): wood(c, i * 92 - 10, 0, i * 92 + 82, H, jit((150, 112, 76), r, 8), True, 112 + i); c.l([(i * 92 - 10, 0), (i * 92 - 10, H)], 4, (40, 28, 20))
    wood(c, 0, 820, W, 960, (96, 64, 42), False, 130); c.l([(0, 960), (W, 960)], 6, (30, 20, 14))
    c.light([(540, 1400, 700, 800, CHAUD, .7), (540, 300, 600, 500, LUNE, .3)], (.36, .34, .40)); c.noise(4, 111); return c
def d_toit():          # le toit de la ferme, de près : neige, gouttière gelée, fenêtre de Lili, la lune
    c = Cv(); ciel(c, 121, (260, 300)); c.p([(-200, 1500), (700, 600), (1400, 1500)], (60, 44, 34)); c.p([(-220, 1480), (700, 560), (1420, 1480), (1380, 1500), (700, 620), (-180, 1500)], NEIGE)
    r = np.random.default_rng(122)
    pts = [(-200, 1500), (700, 600), (1400, 1500)]; c.p([(-160, 1500), (700, 640), (1360, 1500)], (214, 224, 244))
    for _ in range(60): x = r.uniform(0, W); y = 600 + abs(x - 700) * 1.0 + r.uniform(20, 300); c.soft(lambda d: d.ellipse([x - 60, y - 8, x + 60, y + 8], fill=255), 8, (150, 166, 210), .35)
    wood(c, 0, 1500, W, H, (98, 66, 44), False, 123); c.r((0, 1490, W, 1530), (50, 52, 58))
    for k in range(32): X = k * 34 + 10; L = 30 + (k * 37) % 90; c.p([(X - 6, 1528), (X + 6, 1528), (X, 1528 + L)], (210, 230, 246))
    c.r((380, 1600, 640, 1880), (50, 34, 24)); c.r((396, 1616, 624, 1864), (255, 196, 110)); c.l([(510, 1616), (510, 1864)], 8, (50, 34, 24)); c.l([(396, 1740), (624, 1740)], 8, (50, 34, 24))
    c.light([(260, 300, 500, 500, LUNE, .6), (510, 1740, 300, 260, CHAUD, .8)], (.52, .56, .76)); c.noise(4, 121); return c
def d_couloir():       # l'escalier de la ferme, vu d'en bas : la porte de Lili en haut, entrouverte
    c = Cv(); paper(c, 0, 0, W, H, (128, 110, 86), (80, 64, 50), (170, 110, 80), 7, 100, 120); r = np.random.default_rng(131)
    c.r((410, 380, 670, 820), (40, 28, 20)); c.r((424, 394, 656, 820), (14, 10, 10)); c.p([(424, 394), (560, 420), (560, 800), (424, 820)], (88, 60, 40)); c.l([(560, 420), (560, 800)], 4, (30, 20, 14)); c.r((560, 400, 580, 820), (255, 210, 130))
    for k in range(14):
        v0, v1 = k / 14, (k + 1) / 14; y0, y1 = H - 1080 * v0 ** .85, H - 1080 * v1 ** .85; w0, w1 = 520 - 300 * v0, 520 - 300 * v1
        c.p([(540 - w0, y0), (540 + w0, y0), (540 + w1, y1), (540 - w1, y1)], jit((120, 82, 52), r, 8)); c.l([(540 - w0, y0), (540 + w0, y0)], 6 - 4 * v0, (40, 28, 18)); c.l([(540 - w0, y0 - 6), (540 + w0, y0 - 6)], 2, (200, 150, 100))
    c.p([(540 - 220, 840), (540 + 220, 840), (540 + 230, 820), (540 - 230, 820)], (100, 70, 46))
    for k in range(10): v = k / 10; y = H - 1080 * v ** .85; x = 540 + (520 - 300 * v) + 40; c.l([(x, y), (x, y - 260 + 100 * v)], 10 - 6 * v, (90, 60, 40))
    c.l([(1040, 1900), (840, 600)], 22, (110, 74, 48)); c.l([(1040, 1880), (840, 590)], 5, (190, 140, 90))
    for x, y in ((150, 700), (180, 1100)): c.r((x - 70, y - 90, x + 70, y + 90), (70, 50, 30)); c.r((x - 56, y - 76, x + 56, y + 76), (170, 160, 140)); stick(c, x - 15, y + 60, 90, (60, 50, 40)); stick(c, x + 25, y + 60, 60, (60, 50, 40))
    c.light([(570, 600, 260, 300, CHAUD, .9), (540, 1500, 700, 600, (.8, .8, 1), .25)], (.24, .24, .30)); c.noise(4, 131); return c
def d_van():           # dans le camion de commandement : le mur d'écrans
    c = Cv(); c.r((0, 0, W, H), (24, 26, 30)); r = np.random.default_rng(141)
    for i in range(3):
        for j in range(4): x, y = 60 + i * 330, 160 + j * 300; c.rr((x, y, x + 300, y + 260), 10, (10, 10, 12), (60, 64, 70), 4); c.r((x + 14, y + 14, x + 286, y + 246), mix((20, 40, 50), (40, 60, 70), r.random()))
    c.r((0, 1380, W, 1500), (50, 52, 56)); c.l([(0, 1382), (W, 1382)], 3, (120, 124, 130)); c.r((0, 1500, W, H), (30, 30, 34))
    for k in range(30): x = r.uniform(40, 1040); c.e((x - 6, 1420, x + 6, 1432), [(255, 60, 40), (60, 255, 120), (255, 200, 60)][k % 3])
    c.light([(540, 900, 700, 800, (.7, .9, 1), .7)], (.4, .42, .48)); c.noise(4, 141); return c
def d_atelier():       # sous la terre : l'atelier, poutres, bougies, établi, jouets de bois
    c = Cv(); pierres(c, 0, 0, W, 1300, (88, 76, 66), 151, 140, 90); r = np.random.default_rng(152)
    for x in (120, 960): wood(c, x - 40, 0, x + 40, 1320, (80, 56, 36), True, int(x));
    wood(c, 0, 120, W, 200, (70, 48, 30), False, 153)
    c.grad((0, 1300, W, H), (54, 42, 32), (30, 24, 18)); wood(c, 60, 1240, 1020, 1300, (120, 84, 52), False, 154); [c.r((x, 1300, x + 40, 1600), (80, 56, 36)) for x in (100, 940)]
    for k in range(9): x = 160 + k * 92; col = jit((190, 150, 100), r, 12); c.rr((x, 1170, x + 50, 1240), 10, col); c.e((x + 5, 1120, x + 45, 1168), col); [c.e((x + 14 + j * 14, 1138, x + 20 + j * 14, 1144), (40, 30, 20)) for j in range(2)]
    wood(c, 140, 700, 940, 724, (110, 76, 46), seed=155); wood(c, 140, 940, 940, 964, (110, 76, 46), seed=156)
    for y in (700, 940):
        for k in range(11): x = 170 + k * 70; col = jit((200, 160, 110), r, 14); c.rr((x, y - 90, x + 40, y), 8, col); c.e((x - 2, y - 130, x + 42, y - 86), col); c.l([(x + 10, y - 110), (x + 16, y - 110)], 3, (30, 20, 14)); c.l([(x + 26, y - 110), (x + 32, y - 110)], 3, (30, 20, 14))
    c.light([(300, 1150, 300, 300, CHAUD, 1.0), (800, 1150, 300, 300, CHAUD, .9), (540, 600, 600, 500, CHAUD, .4)], (.20, .16, .16)); c.noise(5, 151); return c
DEC = {"ferme": d_ferme, "sol": d_sol, "chambre": d_chambre, "couette": d_couette, "calendrier": d_calendrier, "bureau": d_bureau, "gravure": d_gravure, "carte": d_carte,
       "plafond": d_plafond, "toit": d_toit, "couloir": d_couloir, "van": d_van, "atelier": d_atelier, "pano": d_pano, "fen_dehors": d_fen_dehors, "fen_cadre": d_fen_cadre, "poignee": door_macro}
def fond(n): return decor("scp4666_" + n, DEC[n])

# ================= aides =================
def secousse(img, t, k): return cam(img, t, 1.05, shake=k) if k > .5 else img
def fen_vue(t, fig=None, neige_n=170):           # par la fenêtre givrée de la ferme, la nuit
    img = fond("fen_dehors"); lum_froid(); o = yule(img, *fig) if fig else {}; neige(img, t, FEN, n=neige_n); cd = fond("fen_cadre"); img.paste(cd, (0, 0), cd); return img, o
def chambre(t):
    img = fond("chambre"); lueur(img, 960, 1030, 120, (255, 220, 150), .35 + .05 * S(t * 3)); return img
def couette(img): cd = fond("couette"); img.paste(cd, (0, 0), cd)
def lili(img, x, y, h, **k):
    k.setdefault("hair", BLOND); k.setdefault("shirt", (196, 120, 150)); col = k["hair"]; o = perso(img, x, y, h, 'pyjama', **k); hx, hy, hr = o["tete"]; d = ImageDraw.Draw(img); r = np.random.default_rng(2)
    for sd in (-1, 1):                                    # longs cheveux de fillette, de chaque côté du visage
        for j in range(26): a = hx + sd * hr * r.uniform(.78, 1.05); d.line([(a, hy - hr * .5), (a + sd * hr * .12, hy + hr * .4), (a + sd * hr * r.uniform(.1, .3), hy + hr * r.uniform(1.0, 1.5))], fill=shade_of(col, r.uniform(0, .3)), width=max(1, int(hr * .05)))
    return o
def marqueur(img, p, k=1.0):                     # ta main gantée tient un feutre rouge, la pointe en p
    d = ImageDraw.Draw(img); d.line([p, (p[0] + 60, p[1] + 110)], fill=(200, 30, 30), width=26); d.line([(p[0] + 50, p[1] + 92), (p[0] + 120, p[1] + 220)], fill=(230, 230, 226), width=30)
    bras(img, (p[0] + 120, p[1] + 230), (p[0] + 500, p[1] + 1000), 120)
def croix(img, dd, k=1.0, col=(200, 30, 30)):
    x, y = cal(dd); d = ImageDraw.Draw(img); a = min(1, k * 2); b = max(0, k * 2 - 1)
    d.line([(x - 40, y - 44), (x - 40 + 80 * a, y - 44 + 88 * a)], fill=col, width=10)
    if b > 0: d.line([(x + 40, y - 44), (x + 40 - 80 * b, y - 44 + 88 * b)], fill=col, width=10)
    return (x - 40 + 80 * a, y - 44 + 88 * a) if b == 0 else (x + 40 - 80 * b, y - 44 + 88 * b)
def empreinte(d, x, y, s, col=(104, 116, 158), ky=.5):    # trace de pied nu, immense, orteils trop longs (couchée sur le sol : ky)
    d.polygon([(x - 16 * s, y + 40 * s * ky), (x - 24 * s, y - 10 * s * ky), (x - 18 * s, y - 44 * s * ky), (x + 18 * s, y - 44 * s * ky), (x + 22 * s, y - 6 * s * ky), (x + 14 * s, y + 40 * s * ky)], fill=col)
    d.ellipse([x - 16 * s, y + 26 * s * ky, x + 14 * s, y + 52 * s * ky], fill=col)
    for k in range(5): a = x + (-20 + k * 10) * s; d.ellipse([a - 5 * s, y - (78 - abs(k - 1) * 5) * s * ky, a + 5 * s, y - 50 * s * ky], fill=col)
    d.line([(x - 18 * s, y - 40 * s * ky), (x + 18 * s, y - 40 * s * ky)], fill=mixc(col, (240, 246, 255), .5), width=max(1, int(3 * s)))
def poupee(img, cx, cy, s, t, yeux=0.0, rot=0.0, fissure=1.0, cheveux=BLOND):
    ims, d, P = calque(cx - s * 1.3, cy - s * 1.5, cx + s * 1.3, cy + s * 1.6, 1.0 if s > 300 else 2.0, BOISP); f = 1.0 if s > 300 else 2.0; X, Y = P(cx, cy); q = s * f
    d.ellipse([X - .80 * q, Y - 1.0 * q, X + .80 * q, Y + .95 * q], fill=BOISP); rg = np.random.default_rng(5)
    for k in range(26): u = rg.uniform(-.7, .7); d.line([(X + u * q, Y - .9 * q), (X + u * q * 1.05 + .03 * q * S(k), Y + .85 * q)], fill=shade_of(BOISP, rg.uniform(.08, .22)), width=max(1, int(q * .006)))
    for sg in (-1, 1):
        d.ellipse([X + sg * .46 * q - .15 * q, Y + .22 * q, X + sg * .46 * q + .15 * q, Y + .42 * q], fill=(232, 140, 130))
        ex, ey = X + sg * .30 * q, Y - .08 * q; d.ellipse([ex - .17 * q, ey - .12 * q, ex + .17 * q, ey + .12 * q], fill=(246, 240, 228))
        if yeux > .05:
            d.ellipse([ex - .09 * q, ey - .09 * q, ex + .09 * q, ey + .09 * q], fill=(60, 110, 170)); d.ellipse([ex - .045 * q, ey - .045 * q, ex + .045 * q, ey + .045 * q], fill=(10, 10, 14)); d.ellipse([ex - .06 * q, ey - .07 * q, ex - .02 * q, ey - .03 * q], fill=(255, 255, 255))
        lid = 1 - yeux; d.chord([ex - .18 * q, ey - .13 * q, ex + .18 * q, ey - .13 * q + .26 * q * max(.02, lid) + .001], 180, 360, fill=shade_of(BOISP, .1)) if lid > .02 else None
        if lid > .02: d.rectangle([ex - .18 * q, ey - .13 * q, ex + .18 * q, ey - .13 * q + .25 * q * lid], fill=shade_of(BOISP, .08)); d.line([(ex - .17 * q, ey - .13 * q + .25 * q * lid), (ex + .17 * q, ey - .13 * q + .25 * q * lid)], fill=(60, 40, 30), width=max(1, int(q * .02)))
        d.arc([ex - .2 * q, ey - .32 * q, ex + .2 * q, ey - .1 * q], 200, 340, fill=(120, 80, 50), width=max(1, int(q * .025)))
        d.line([(X + sg * .16 * q, Y + .52 * q), (X + sg * .2 * q, Y + .92 * q)], fill=shade_of(BOISP, .5), width=max(1, int(q * .012)))
    d.ellipse([X - .12 * q, Y + .44 * q, X + .12 * q, Y + .56 * q], fill=(180, 50, 50)); d.line([(X - .02 * q, Y + .05 * q), (X + .03 * q, Y + .25 * q)], fill=shade_of(BOISP, .3), width=max(1, int(q * .015)))
    if fissure: d.line([(X + .1 * q, Y - .98 * q), (X + .16 * q, Y - .7 * q), (X + .09 * q, Y - .5 * q), (X + .14 * q, Y - .32 * q)], fill=(40, 26, 18), width=max(1, int(q * .012)))
    d.chord([X - .84 * q, Y - 1.08 * q, X + .84 * q, Y - .30 * q], 180, 360, fill=cheveux)
    for k in range(14): u = -.7 + k * .1; d.polygon([(X + (u - .06) * q, Y - .70 * q), (X + (u + .06) * q, Y - .70 * q), (X + (u + .01) * q, Y - .52 * q - .05 * q * (k % 3))], fill=cheveux)
    for k in range(70):
        sd = 1 if k % 2 else -1; s0 = (X + sd * rg.uniform(.66, .84) * q, Y - rg.uniform(.2, .75) * q); e0 = (s0[0] + sd * rg.uniform(.02, .16) * q, Y + rg.uniform(.4, 1.1) * q)
        d.line([s0, ((s0[0] + e0[0]) / 2 + sd * .06 * q, (s0[1] + e0[1]) / 2), e0], fill=shade_of(cheveux, rg.uniform(0, .3)), width=max(1, int(q * .02)))
    if rot: ims = ims.rotate(rot, Image.BICUBIC, center=(X, Y))
    relief(img, ims, cx - s * 1.3, cy - s * 1.5, s * 2, f)
def nuit(img, k=.35): return assombrir(img, k, (4, 8, 22))
def vhs(img, t, txt="ENTRETIEN 12/2018"):
    g = img.convert("L"); img = Image.merge("RGB", (g.point(lambda v: int(v * .9)), g, g.point(lambda v: int(v * .95 + 10)))); d = ImageDraw.Draw(img, "RGBA")
    for yy in range(0, H, 5): d.line([(0, yy), (W, yy)], fill=(0, 0, 0, 50))
    y0 = int((t * 300) % H); band = img.crop((0, y0, W, min(H, y0 + 40))); img.paste(band, (12, y0)); d.text((60, 120), txt, font=police(44), fill=(240, 240, 240)); d.text((60, 1780), f"03:14:{int(t * 10) % 60:02d}", font=police(44), fill=(240, 240, 240))
    if S(t * 5) > 0: d.ellipse([940, 120, 980, 160], fill=(255, 40, 40))
    return img

# ================= les plans =================
def v_fen_vieux(t, e, u):            # par la fenêtre : au loin, dans la neige, un vieillard immense ne bouge pas
    img, o = fen_vue(t, (560, 1420, 300 + 30 * u, 0, (8, 4), (8, 4), None, 1, 1.0)); buee(img, 470, 1560, t, 1.4, 70); return img
def v_cal_compte(t, e, u):           # ta main barre les nuits sur le calendrier : 21, 22, 23
    img = fond("calendrier"); lum_chaud(); n = vite(u, 0, .9) * 3
    for k in range(3):
        if n > k: p = croix(img, 21 + k, min(1, n - k))
    marqueur(img, p if n > 0 else cal(21)); return img
def v_badge(t, e, u):                # tu ouvres ton badge de la Fondation
    img = fond("bureau"); lum_chaud(); k = vite(u, 0, .45); d = ImageDraw.Draw(img); x0, y0, x1, y1 = 300, 640, 780, 1260
    d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], 24, fill=(40, 26, 18)); d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(236, 232, 220))
    d.rectangle([x0, y0, x1, y0 + 130], fill=(30, 34, 40)); d.text(((x0 + x1) / 2, y0 + 65), "FONDATION SCP", font=police(50), fill=(240, 240, 240), anchor="mm")
    cx, cy = (x0 + x1) / 2, y0 + 300; d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], outline=(30, 34, 40), width=18); d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], outline=(30, 34, 40), width=12)
    for a in (0, 2.09, 4.19): d.polygon([(cx + C(a) * 150, cy + S(a) * 150), (cx + C(a + .3) * 96, cy + S(a + .3) * 96), (cx + C(a - .3) * 96, cy + S(a - .3) * 96)], fill=(30, 34, 40))
    d.text((cx, y0 + 500), "AGENT", font=police(70), fill=(30, 34, 40), anchor="mm"); d.text((cx, y0 + 570), "NIVEAU 3", font=police(40), fill=(160, 40, 36), anchor="mm")
    lw = int(480 * (1 - k)); 
    if lw > 6: d.rounded_rectangle([x0, y0, x0 + lw, y1], 20, fill=(70, 44, 28)); d.line([(x0 + lw, y0), (x0 + lw, y1)], fill=(30, 20, 12), width=6)
    bras(img, (x0 + lw + 10 if lw > 6 else x0 - 30, 980), (-200, 2100), 140); bras(img, (x1 + 30, 1000 + 10 * S(t * 3)), (1300, 2100), 140); return img
def v_dossier(t, e, u):              # le dossier glisse sur la table : SCP-4666, tampon KETER
    img = fond("bureau"); lum_chaud(); k = vite(u, 0, .35); ims = Image.new("RGBA", (680, 860), (0, 0, 0, 0)); d = ImageDraw.Draw(ims)
    d.rounded_rectangle([0, 40, 680, 860], 14, fill=(214, 180, 120)); d.rounded_rectangle([40, 0, 280, 80], 14, fill=(214, 180, 120)); d.text((340, 160), "SCP-4666", font=police(90), fill=(40, 30, 20), anchor="mm")
    d.text((340, 250), "CLASSE : KETER", font=police(40), fill=(60, 44, 30), anchor="mm"); d.rectangle([150, 320, 530, 760], fill=(170, 172, 168)); M.VIE = False
    ph = Image.new("RGB", (380, 440), (120, 124, 126)); yule(ph, 190, 420, 360, peau=False, yeux=1); ph = ph.filter(ImageFilter.GaussianBlur(2)).convert("L").convert("RGB"); ims.paste(ph, (150, 320)); M.VIE = True
    s = vite(u, .45, .6)
    if s > 0:
        st = Image.new("RGBA", (420, 140), (0, 0, 0, 0)); ds = ImageDraw.Draw(st); ds.rectangle([6, 6, 414, 134], outline=(200, 30, 30), width=10); ds.text((210, 70), "KETER", font=police(90), fill=(200, 30, 30), anchor="mm")
        st = st.rotate(-14, expand=True, resample=Image.BICUBIC).resize((int(500 * (1.6 - .6 * s)), int(300 * (1.6 - .6 * s)))); ims.alpha_composite(st, (int(340 - st.width / 2), int(640 - st.height / 2)))
    r = ims.rotate(-8 + 16 * (1 - k), expand=True, resample=Image.BICUBIC); x = int(200 - 1100 * (1 - k)); ombre_sol(img, x + r.width / 2 + 30, 1000, 380, 460, .5); img.paste(r, (x, 540), r)
    bras(img, (x + r.width - 120, 1260), (x + r.width + 300, 2300), 140); return img
def v_gravure(t, e, u):              # la gravure ancienne se déroule : l'Homme de Yule et son sac traversent le village
    img = fond("gravure"); k = vite(u, 0, .4); M.VIE = False
    silhouette(img, lambda z: yule(z, 560 + 160 * u, 1222, 640, pas=t * 3, peau=False, yeux=0), (44, 32, 24)); M.VIE = True; d = ImageDraw.Draw(img)
    for sg in (-1, 1): d.ellipse([560 + 160 * u + sg * 12 - 4, 1222 - 600 - 4, 560 + 160 * u + sg * 12 + 4, 1222 - 600 + 4], fill=(240, 230, 200))
    yr = int(260 + 1500 * k)
    if yr < H: d.rectangle([0, yr, W, H], fill=(40, 28, 20)); d.rounded_rectangle([60, yr - 40, 1020, yr + 50], 44, fill=(200, 180, 140)); d.line([(70, yr + 30), (1010, yr + 30)], fill=(120, 96, 60), width=8)
    lum_chaud(); return vacille(img, t, .12)
def v_cal12(t, e, u):                # les douze nuits s'allument, du 21 décembre au 1er janvier
    img = fond("calendrier"); n = 1 + int(11.99 * vite(u, 0, .85)); d = ImageDraw.Draw(img, "RGBA")
    for k in range(n):
        if k < 11: x, y = cal(21 + k); d.rectangle([x - 50, y - 56, x + 50, y + 56], outline=(220, 30, 30), width=8); d.rectangle([x - 46, y - 52, x + 46, y + 52], fill=(255, 210, 60, 70))
        else: d.ellipse([440, 1380, 640, 1460], outline=(220, 30, 30), width=8)
    nombre(img, 540, 250, f"NUIT {n} / 12", (255, 255, 255), 100); return img
def v_carte(t, e, u):                # au nord du 40e parallèle, les points rouges s'allument
    img = fond("carte"); d = ImageDraw.Draw(img, "RGBA"); cx, cy, R = 540, 960, 267; r = np.random.default_rng(7)
    for k in range(60): a0 = k / 60 * 6.283; d.arc([cx - R, cy - R, cx + R, cy + R], math.degrees(a0), math.degrees(a0) + 3.5, fill=(255, 60, 50), width=8)
    d.text((cx + R + 20, cy), "40° N", font=police(54), fill=(255, 90, 70), anchor="lm")
    for k in range(int(26 * vite(u, .05, .95))):
        a, q = r.uniform(0, 6.28), math.sqrt(r.uniform(0, 1)) * R * .95; x, y = cx + C(a) * q, cy + S(a) * q; z = ((u * 26 - k) * .5) % 1
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 40, 40)); d.ellipse([x - 12 - 40 * z, y - 12 - 40 * z, x + 12 + 40 * z, y + 12 + 40 * z], outline=(255, 80, 60, int(200 * (1 - z))), width=4)
    nombre(img, 540, 300, "AU NORD", (255, 255, 255), 96); return img
def v_ferme_large(t, e, u):          # la ferme isolée : la fumée monte, quelqu'un tire le rideau de la fenêtre du haut
    img = fond("ferme"); lum_froid(); fumee(img, 680, 820, t, 1.0, 60); d = ImageDraw.Draw(img); k = vite(u, .3, .8)
    if k > 0: d.rectangle([LW[0], LW[1], LW[0] + (LW[2] - LW[0]) * k, LW[3]], fill=(180, 80, 90)); [d.line([(LW[0] + 8 * j, LW[1]), (LW[0] + 8 * j, LW[3])], fill=(130, 50, 60), width=2) for j in range(int(9 * k))]
    lueur(img, 620, 945, 120, (255, 200, 120), .3 * (1 - .5 * k)); neige(img, t, n=200); return img
def v_luge(t, e, u):                 # la luge de l'enfant dans la neige… et une empreinte de pied nu, immense, qui s'enfonce à côté
    img = fond("sol"); lum_froid(); d = ImageDraw.Draw(img)
    for k in range(6): x, y = 300 + k * 18, 1000 + k * 70; d.ellipse([x - 8 - k, y - 14 - k, x + 8 + k, y + 14 + k], fill=(140, 152, 190))
    d.polygon([(380, 1420), (760, 1380), (790, 1470), (400, 1520)], fill=(180, 40, 36)); d.line([(370, 1528), (800, 1480), (840, 1440)], fill=(120, 120, 130), width=12); d.line([(380, 1430), (300, 1300), (240, 1290)], fill=(200, 190, 160), width=6)
    d.ellipse([800, 1040, 980, 1220], fill=(236, 240, 250)); d.ellipse([830, 940, 950, 1060], fill=(236, 240, 250)); d.rectangle([830, 1050, 950, 1080], fill=(60, 120, 80)); d.polygon([(930, 1060), (990 + 20 * S(t * 4), 1110), (960, 1130)], fill=(60, 120, 80))
    [d.ellipse([x - 7, 980, x + 7, 994], fill=(20, 20, 20)) for x in (870, 910)]; d.polygon([(890, 1000), (940, 1012), (890, 1020)], fill=(230, 120, 40))
    k = vite(u, .45, .6)
    if k > 0: empreinte(d, 640, 1720, 2.4 * k + .01, (100, 112, 156), .42); neige(img, t * 2, (380, 1450, 900, 1900), n=int(80 * (1 - vite(u, .6, 1))), a=240, taille=1.6)
    neige(img, t, n=160); return secousse(img, t, 22 * bump(u, .52, .05))
def v_lili_fen(t, e, u):             # Lili, de dos, colle sa main à la vitre : il est là, au loin
    img, o = fen_vue(t, (600, 1400, 320, 0, (8, 4), (8, 4), None, 1, 1.0)); lum_chaud(.8, (0, -1))
    lili(img, 520, 2240, 1300, back=True, aR=(30 + 120 * vite(u, .1, .6), 40 + 120 * vite(u, .1, .6)), aL=(10, 6)); return img
def v_sept(t, e, u):                 # sur la vitre givrée, un petit doigt trace sept traits
    bg = fond("fen_dehors"); lum_froid(); yule(bg, 560, 1460, 360, yeux=1); clair = bg.filter(ImageFilter.GaussianBlur(5)); img = Image.blend(clair.filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", (W, H), (214, 228, 240)), .55)
    n = 7 * vite(u, 0, .92); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); tip = (300, 700)
    for k in range(7):
        if n <= k: break
        a = min(1, n - k); x = 300 + k * 70
        if k < 6: p0, p1 = (x, 700), (x, 700 + 420 * a)
        else: p0, p1 = (260, 1000), (260 + 420 * a, 860 - 40 * a)
        d.line([p0, p1], fill=255, width=34); tip = p1
    img.paste(clair, (0, 0), m.filter(ImageFilter.GaussianBlur(4)))
    bras(img, (tip[0] + 30, tip[1] + 60), (tip[0] + 380, 2200), 80, col=SKIN, manche=(196, 120, 150)); return img
def v_plafond(t, e, u):              # des pas lourds sur le toit : le lustre se balance, la poussière tombe
    img = fond("plafond"); lum_chaud(); pas_ = [.12, .42, .72]; amp = sum(bump(u, a, .12) for a in pas_); d = ImageDraw.Draw(img)
    sw = 90 * S(t * 3.4) * min(1, amp); bx, by = 540 + sw, 1300; d.line([(540, 960), (bx, by)], fill=(30, 26, 22), width=6); d.polygon([(bx - 110, by + 120), (bx - 40, by), (bx + 40, by), (bx + 110, by + 120)], fill=(170, 120, 70)); lueur(img, bx, by + 150, 260, (255, 210, 140), .55)
    r = np.random.default_rng(int(t * 8))
    for a in pas_:
        z = u - a
        if 0 < z < .3:
            for k in range(40): x = 120 + (k * 97) % 840; y = 960 + z * 3000 * (.5 + (k % 7) / 7); q = 2 + k % 3; d.ellipse([x - q, y - q, x + q, y + q], fill=(230, 220, 200))
    fog(img, 1300, t, 20, .14, (120, 140, 90)); return secousse(img, t, 26 * amp)
def v_toit_traces(t, e, u):          # sur la neige du toit, des empreintes immenses apparaissent une à une
    img = fond("toit"); lum_froid(); d = ImageDraw.Draw(img); n = 6 * vite(u, 0, .95)
    for k in range(int(n) + 1):
        if k > 5: break
        v = k / 5; x, y = 640 - 360 * v + (k % 2) * 70, 760 + 620 * v; s = 1.0 + 1.0 * v; empreinte(d, x, y, s, (92, 104, 150), .6)
        if k == int(n): neige(img, t * 3, (int(x - 120 * s), int(y - 140 * s), int(x + 120 * s), int(y + 80 * s)), n=50, a=230, taille=1.4)
    neige(img, t, n=150); return img
def v_sac_part(t, e, u):             # 3D : sous la lune, il s'éloigne dans la plaine avec un sac qui bouge
    c = F.marche(F.Cam(z=0, lacet=.05, tangage=.04, champ=70), t, 0, .3); img = vue3d(c, t, [(s_yule(4.5, t, dos=True), .4, 3.6 + 2.5 * u, 2.3)], lampe=.0)
    neige(img, t, n=200); return img
def v_lit_vide(t, e, u):             # la chambre : le lit est vide, la fenêtre ouverte, le rideau claque
    img = chambre(t); lum_chaud(.7); couette(img); d = ImageDraw.Draw(img); d.rectangle([118, 508, 422, 972], fill=(12, 18, 36)); neige(img, t * 2, (118, 508, 900, 1600), n=120, a=230, vent=3)
    k = .5 + .5 * S(t * 5.3) * S(t * 2.1); d.polygon([(150, 470), (150 + 260 * k, 640), (100 + 300 * k, 1040), (150, 1060)], fill=(220, 150, 160)); d.line([(150, 470), (100 + 300 * k, 1040)], fill=(180, 110, 120), width=4)
    x = 300 + 120 * vite(u, .2, .7); d.ellipse([x - 60, 1640, x + 60, 1750], fill=(150, 100, 60)); d.ellipse([x - 44, 1560, x + 44, 1650], fill=(150, 100, 60)); [d.ellipse([x + s_ * 36 - 18, 1550, x + s_ * 36 + 18, 1586], fill=(150, 100, 60)) for s_ in (-1, 1)]
    return vacille(img, t, .08)
def v_arrivee(t, e, u):              # 3D : tu marches dans la neige derrière ton équipe, vers la ferme
    z = e * 1.3; c = F.marche(F.Cam(z=z, lacet=.06 * S(t * .8), champ=74), t, 1.0, .2)
    img = vue3d(c, t, [(s_agent(4, t, True, 0), -1.3, z + 5.0, 1.8), (s_agent(4, t, True, 3), 1.1, z + 7.5, 1.8)], lampe=1.0); neige(img, t, n=220, vent=.6); lampe(img, t, 540 + 40 * S(t * 1.7), 1150); return img
def v_panneau(t, e, u):              # ta main balaie la neige du panneau : HOONAH, ALASKA
    img = nuit(fond("sol"), .2); lum_froid(); d = ImageDraw.Draw(img); d.rectangle([520, 900, 560, 1700], fill=(70, 50, 34)); d.rounded_rectangle([160, 640, 920, 1000], 20, fill=(30, 90, 60)); d.rounded_rectangle([176, 656, 904, 984], 14, outline=(236, 236, 226), width=8)
    d.text((540, 760), "HOONAH", font=police(130), fill=(240, 240, 230), anchor="mm"); d.text((540, 900), "ALASKA", font=police(70), fill=(240, 240, 230), anchor="mm"); k = vite(u, .05, .75); xs = 160 + 760 * k
    d.rounded_rectangle([max(160, xs), 640, 920, 1000], 20, fill=(226, 234, 246)) if xs < 900 else None; d.rectangle([160, 610, 920, 650], fill=(226, 234, 246))
    neige(img, t * 2, (int(xs) - 60, 700, int(xs) + 200, 1100), n=60, a=240, taille=1.5); bras(img, (xs + 40, 840 + 20 * S(t * 9)), (xs + 450, 2200), 130)
    faisceau(img, (760, 820, 1580), (300 + 400 * u, 800 + 400 * u, 820), (255, 240, 200), .2, 24); neige(img, t, n=160); return img
def v_porte_lili(t, e, u):           # tu pousses la porte : Lili dort, la veilleuse allumée
    img = chambre(t); lum_chaud(); lili(img, 780, 1500, 380, blink=True, expr='neutre'); couette(img); xd = int(1010 - 760 * vite(u, 0, .8)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, xd, H], fill=(70, 46, 30)); [d.rectangle([xd - 260, y, xd - 60, y + 500], outline=(46, 30, 20), width=8) for y in (200, 900)] if xd > 300 else None; d.line([(xd, 0), (xd, H)], fill=(130, 90, 60), width=8)
    bras(img, (xd - 30, 1000), (xd - 400, 2300), 130); return img
def v_photo(t, e, u):                # tes doigts tiennent sa photo : LILI, 6 ANS
    img = nuit(flou(fond("chambre"), 10), .3); lum_chaud(); ph = Image.new("RGB", (560, 680), (246, 244, 236)); M.VIE = False; z = Image.new("RGB", (W, H), (180, 200, 220))
    lili(z, 540, 1500, 900, smile=True); ph.paste(z.crop((290, 520, 790, 1120)).resize((500, 520)), (30, 30)); M.VIE = True; dp = ImageDraw.Draw(ph); dp.text((280, 615), "LILI, 6 ANS", font=police(54), fill=(40, 40, 70), anchor="mm")
    k = vite(u, 0, .5); r = ph.convert("RGBA").rotate(-6 + 14 * (1 - k) + 2 * S(t * 3), expand=True, resample=Image.BICUBIC); y = int(560 + 1200 * (1 - k)); img.paste(r, (250, y), r)
    bras(img, (300, y + 600), (-200, y + 1500), 140); bras(img, (790, y + 620), (1300, y + 1500), 140); return img
def v_thermo_loin(t, e, u):          # la caméra thermique balaie la plaine : à un kilomètre, une silhouette immense
    bg = nuit(fond("sol"), .5); ec = thermo(t, (540 + 320 * (1 - E(u)), 930, 230), [(200 + 320 * (1 - E(u)), 1900, 900, True)]); tablette(bg, t, ec, "THERMIQUE", "1 KM"); return bg
def v_jumelles(t, e, u):             # aux jumelles : il est là, entre les sapins ; sa tête se penche vers toi
    img = fond("fen_dehors"); lum_froid(); yule(img, 560, 1420, 560, tete=.6 * vite(u, .45, .85), yeux=.4 + .6 * vite(u, .5, .9)); neige(img, t, n=120)
    img = img.filter(ImageFilter.GaussianBlur(9 * (1 - vite(u, 0, .35)))); m = Image.new("L", (W, H), 255); d = ImageDraw.Draw(m); d.ellipse([-60, 560, 600, 1220], fill=0); d.ellipse([480, 560, 1140, 1220], fill=0)
    img = cam(img, t, 1.6, (560, 1050)); img.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(10))); return img
def v_thermo_froid(t, e, u):         # l'écran : ton collègue est rouge, lui est noir. Aucune chaleur
    bg = nuit(fond("sol"), .5); ec = thermo(t, (640, 1750, 1350), [(170, 1950, 1150, False)]); d = ImageDraw.Draw(ec); k = vite(u, .2, .6)
    d.text((170, 560), "36,8°C", font=police(90), fill=(255, 255, 255), anchor="mm"); v = 36.8 - 67.8 * k; d.text((700, 380), f"{v:,.1f}°C".replace(".", ","), font=police(120), fill=(140, 200, 255) if k > .9 else (255, 255, 255), anchor="mm")
    tablette(bg, t, ec, "THERMIQUE"); return bg
def v_buee_agent(t, e, u):           # ton collègue souffle de la buée, terrifié ; il tourne la tête vers lui
    img = nuit(fond("sol"), .3); lum_froid(); grand(img, lambda im, x, y, h, **k: perso(im, x, y, h, 'garde', **k), 540, 3000, 2600, .4, expr='peur', look=(.25 * vite(u, .3, .7), 0)); buee(img, 560, 1120, t, 2.4, 110, -1 if u > .5 else 1); neige(img, t, n=200); return img
def v_thermo_saut(t, e, u):          # l'écran saute : il n'est plus à un kilomètre. Cent mètres
    bg = nuit(fond("sol"), .5); loin = u < .45; g = bump(u, .5, .06)
    ec = thermo(t, (560, 930, 230) if loin else (560, 1420, 900), [(200, 1900, 900, True)], glitch=2 * g); tablette(bg, t, ec, "THERMIQUE", "1 KM" if loin else "100 M", not loin); return secousse(bg, t, 30 * g)
def v_3d_cent(t, e, u):              # 3D : tu baisses la tablette… il est là, devant toi ; tu recules
    rec = vite(u, .55, .8); c = F.marche(F.Cam(z=-1.2 * rec, tangage=.05, champ=72), t, .3 + 1.4 * rec, .8)
    img = vue3d(c, t, [(s_yule(0, t, tete=0 if u < .5 else .5), .2, 5.2, 2.3), (s_agent(0, t, True, 2), -1.6, 4.5, 1.8)], lampe=1.2); neige(img, t, n=200)
    k = vite(u, 0, .3)
    if k < 1: d = ImageDraw.Draw(img); y = int(760 + 1300 * k); d.rounded_rectangle([150, y, 930, y + 620], 40, fill=(30, 32, 30)); d.rectangle([190, y + 40, 890, y + 580], fill=(40, 30, 110))
    lampe(img, t, 560, 900); return secousse(img, t, 20 * bump(u, .62, .08))
def v_portrait(t, e, u):             # ta lampe remonte le long de son corps : les côtes, la barbe, les orbites vides
    img = nuit(fond("sol"), .55); lum_froid(); o = yule(img, 540, 1850, 1750, yeux=.4 + .6 * u, tete=.25 * S(t * .7)); y = 1850 - 1500 * E(u)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([540 - 330, y - 330, 540 + 330, y + 330], fill=255); dark = assombrir(img, .62); img = Image.composite(img, dark, m.filter(ImageFilter.GaussianBlur(80)))
    faisceau(img, (760, 820, 1600), (540 - 260, 540 + 260, y), (255, 240, 200), .12, 30); neige(img, t, n=160); return img
def v_pieds(t, e, u):                # ses pieds nus s'enfoncent dans la neige, les orteils trop longs
    img = fond("sol"); lum_froid(); yule(img, 540, 1760, 4200, pas=t * 2.4, yeux=0); neige(img, t * 2, (100, 1500, 1000, 1920), n=60, a=220, taille=1.5); neige(img, t, n=150); return img
def v_tir(t, e, u):                  # 3D : ton équipe tire… il est là, puis plus rien
    fl = [(-1.3, 5, max(0, S(t * 40)) * (u < .55)), (1.1, 6, max(0, S(t * 37 + 1)) * (u < .55))]
    c = F.marche(F.Cam(z=0, champ=74), t, .1, 1.0); sp = [(s_agent(0, t, True, 1), -1.3, 4, 1.8), (s_agent(0, t, True, 5), 1.1, 5, 1.8)] + ([(s_yule(0, t), 0, 6.5, 2.3)] if u < .5 else [])
    img = vue3d(c, t, sp, 1.0, [f for f in fl if f[2] > .2]); d = ImageDraw.Draw(img)
    for (x_, y_), f_ in (((450, 960), fl[0][2]), ((640, 965), fl[1][2])):
        if f_ > .2: lueur(img, x_, y_, 90, (255, 220, 120), .8 * f_); d.polygon([(x_ - 14, y_), (x_, y_ - 34 * f_), (x_ + 14, y_), (x_, y_ + 14)], fill=(255, 240, 180))
    neige(img, t, n=200); return secousse(img, t, 14 * (u < .55) + 30 * bump(u, .5, .04))
def v_traces_fin(t, e, u):           # ta lampe suit ses traces dans la neige… elles s'arrêtent net
    img = nuit(fond("sol"), .2); lum_froid(); d = ImageDraw.Draw(img)
    for k in range(7): v = k / 6; s = .5 + 1.6 * v; empreinte(d, 540 + (k % 2 * 2 - 1) * 60 * s, 1000 + 800 * v ** 1.3, s, ky=.42)
    y = 1850 - 900 * E(u); lampe(img, t, 540, y); neige(img, t, n=180); return img
def v_van(t, e, u):                  # dans le camion : ton doigt lance la vidéo de 2018
    img = fond("van"); lum_froid(); d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 12))
    for i in range(3):
        for j in range(4):
            x, y = 60 + i * 330, 160 + j * 300
            if (i, j) == (1, 1): continue
            for _ in range(30): a, b = r.uniform(x + 14, x + 280), r.uniform(y + 14, y + 240); d.line([(a, b), (a + 30, b)], fill=(int(r.uniform(40, 120)),) * 3, width=2)
    x, y = 390, 460; d.rectangle([x + 14, y + 14, x + 286, y + 246], fill=(20, 30, 40)); d.text((x + 150, y + 70), "ENTRETIEN", font=police(34), fill=(230, 230, 230), anchor="mm"); d.text((x + 150, y + 110), "2018", font=police(34), fill=(230, 230, 230), anchor="mm")
    p = vite(u, .35, .95); d.rectangle([x + 40, y + 170, x + 260, y + 196], outline=(230, 230, 230), width=3); d.rectangle([x + 44, y + 174, x + 44 + 212 * p, y + 192], fill=(255, 70, 60))
    k = vite(u, 0, .3) - vite(u, .3, .45); bras(img, (560, 1520 - 120 * k), (760, 2400), 140, doigts=.8); return img
def v_ecran_fille(t, e, u):          # la vidéo : une petite fille, enroulée dans une couverture, se balance
    img = Image.new("RGB", (W, H), (150, 156, 150)); d = ImageDraw.Draw(img); d.rectangle([0, 1300, W, H], fill=(200, 200, 196)); d.rectangle([600, 300, 1000, 1000], fill=(170, 176, 172)); lum_froid()
    lili(img, 520, 1700, 1300, hair=(120, 90, 60), shirt=(140, 150, 160), incline=6 * S(t * 1.6), look=(.2 * vite(u, .5, .9), 0), expr='inquiet'); d = ImageDraw.Draw(img)
    d.polygon([(200, 1000), (840, 1000), (900, 1720), (140, 1720)], fill=(120, 116, 110)); [d.line([(220 + k * 70, 1000), (180 + k * 80, 1720)], fill=(96, 92, 88), width=4) for k in range(9)]
    return vhs(img, t)
def v_ecran_bouche(t, e, u):         # elle chuchote, les yeux dans la caméra
    img = Image.new("RGB", (W, H), (150, 156, 150)); lum_froid(); grand(img, lili, 540, 3300, 3000, .4, hair=(120, 90, 60), shirt=(140, 150, 160), talk=t * .6, look=(0, .05)); return vhs(img, t)
def v_atelier(t, e, u):              # sous la terre, des enfants fabriquent des jouets ; une ombre immense passe sur le mur
    img = vacille(fond("atelier"), t, .15); lum_chaud(); M.VIE = False
    silhouette(img, lambda z: yule(z, -200 + 1500 * u, 1500, 1600, pas=t * 2.5, peau=False, yeux=0), (10, 8, 8), .55); M.VIE = True
    for k, x in enumerate((260, 520, 780)):
        lili(img, x, 1720, 560, back=True, hair=(90 + 40 * k, 70, 50), shirt=(110, 100, 90), aR=(60 + 40 * abs(S(t * 6 + k)), 120))
    for x in (300, 800): feu_bougie(img, x, 1160, t)
    return img
def feu_bougie(img, x, y, t):
    d = ImageDraw.Draw(img); d.rectangle([x - 14, y, x + 14, y + 70], fill=(230, 220, 190)); fh = 34 + 6 * S(t * 13 + x); d.polygon([(x - 9, y), (x, y - fh), (x + 9, y)], fill=(255, 200, 80)); lueur(img, x, y - 20, 140, (255, 170, 70), .5)
def v_etagere(t, e, u):              # l'étagère des poupées de bois ; l'une tourne la tête vers toi
    img = vacille(flou(fond("atelier"), 8), t, .15); lum_chaud(); d = ImageDraw.Draw(img)
    d.rectangle([0, 1380, W, 1440], fill=(110, 76, 46)); d.line([(0, 1382), (W, 1382)], fill=(180, 130, 80), width=4)
    for k, x in enumerate((210, 540, 870)): poupee(img, x, 1080, 210, t, yeux=1.0 if k != 1 else 0, rot=(-28 * vite(u, .4, .7) if k == 1 else 6 * (k - 1)), cheveux=[BLOND, (110, 70, 40), (60, 40, 30)][k]); d = ImageDraw.Draw(img); d.rectangle([x - 90, 1280, x + 90, 1384], fill=jit((200, 150, 110), np.random.default_rng(k), 10))
    feu_bougie(img, 980, 1310, t); return img
def v_poupees_yeux(t, e, u):         # très gros plan : leurs yeux de bois s'ouvrent, un par un
    img = Image.new("RGB", (W, H), (30, 20, 14)); lum_chaud()
    for k, (x, y) in enumerate(((300, 640), (780, 980), (360, 1420))): poupee(img, x, y, 330, t, yeux=vite(u, .15 + k * .2, .25 + k * .2), rot=8 * (k - 1), cheveux=[(110, 70, 40), BLOND, (60, 40, 30)][k])
    return vacille(img, t, .2)
def v_thermo_toit(t, e, u):          # la tablette vers la ferme : sur le toit, une forme noire rampe vers la fenêtre de Lili
    bg = nuit(fond("ferme"), .5); ec = Image.new("RGB", (W, H)); d = ImageDraw.Draw(ec)
    for yy in range(0, H, 8): d.rectangle([0, yy, W, yy + 8], fill=mixc((14, 6, 46), (70, 60, 170), yy / H))
    d.polygon([(200, 1500), (200, 1000), (540, 700), (880, 1000), (880, 1500)], fill=(80, 40, 150)); d.rectangle([600, 1050, 720, 1180], fill=(255, 220, 90)); d.rectangle([250, 1250, 380, 1380], fill=(230, 120, 50))
    x, y = 760 - 160 * E(u), 930 + 120 * E(u); M.VIE = False; z = Image.new("RGB", (W, H)); yule(z, x, y, 420, penche=1.2, peau=False, yeux=0, aL=(60, 60), aR=(60, 60)); M.VIE = True
    ec.paste((6, 4, 20), (0, 0), z.convert("L").point(lambda v: 255 if v > 4 else 0)); tablette(bg, t, ec.filter(ImageFilter.GaussianBlur(2)), "THERMIQUE", "10 M", True); return bg
def v_toit_lui(t, e, u):             # sur le toit, il descend vers la fenêtre allumée, à quatre pattes
    img = fond("toit"); lum_froid(); k = E(u); yule(img, 820 - 220 * k, 1180 + 300 * k, 900, penche=1.3, aL=(70 + 20 * S(t * 4), 70), aR=(70 - 20 * S(t * 4), 70), pas=t * 3, yeux=1, sac=1); neige(img, t, n=180); return img
def v_escalier(t, e, u):             # tu montes l'escalier, la lampe vers la porte entrouverte
    img = fond("couloir"); lum_chaud(); img = cam(img, t, 1.0 + .45 * E(u), (540, 900 - 200 * E(u) + 30 * abs(S(t * 6)))); lampe(img, t, 540, 700); return img
def v_poignee(t, e, u):              # ta main tourne la poignée ; la porte s'entrouvre sur la lumière
    img = fond("poignee"); lum_chaud(); k = vite(u, .1, .45); o = vite(u, .5, .95); d = ImageDraw.Draw(img)
    if o > 0: g = int(280 * o); d.rectangle([0, 0, g, H], fill=(255, 210, 140)); lueur(img, g / 2, 960, 500, (255, 200, 120), .5 * o)
    bras(img, (470, 1110 + 60 * k), (900, 2400), 150); return secousse(img, t, 8 * bump(u, .45, .05))
def v_lit_bras(t, e, u):             # tes bras se tendent vers Lili qui dort
    img = chambre(t); lum_chaud(); lili(img, 780, 1500, 380, blink=True, expr='neutre'); couette(img); k = E(u)
    bras(img, (620 + 60 * k, 1700 - 380 * k), (200, 2400), 150); bras(img, (980 - 40 * k, 1720 - 380 * k), (1300, 2400), 150); return img
def v_epaule(t, e, u):               # contre ton épaule, sa tête blonde ; ta main lui tapote le dos
    img = nuit(flou(fond("chambre"), 12), .2); lum_chaud(); d = ImageDraw.Draw(img); d.ellipse([-500, 900, 500, 2600], fill=PARKA); d.ellipse([-480, 920, 470, 2560], fill=light_of(PARKA, .08))
    grand(img, lili, 620, 2700, 2300, .45, blink=True, tilt=-.35, expr='neutre'); bras(img, (700 + 30 * S(t * 4), 1650 + 40 * abs(S(t * 4))), (1300, 2400), 160); buee(img, 400, 1850, t, 2.0, 80, 1); return img
def v_souffle(t, e, u):              # ta buée passe sur son visage. Elle, rien. Elle ne respire pas
    img = nuit(flou(fond("chambre"), 14), .3); lum_chaud(); grand(img, lili, 560, 3500, 3200, .4, blink=True, expr='neutre', tilt=-.2); buee(img, 200, 1400, t, 3.0, 110, 1)
    if u > .55: d = ImageDraw.Draw(img); a = vite(u, .55, .9); d.line([(430, 900), (470, 990), (450, 1060)], fill=(120, 80, 50), width=int(2 + 4 * a))
    return img
def v_main_bois(t, e, u):            # sa petite main pend : des doigts de bois, des chevilles aux jointures
    img = nuit(flou(fond("chambre"), 14), .35); lum_chaud(); d = ImageDraw.Draw(img); d.ellipse([-400, 1100, 600, 2600], fill=PARKA)
    d.polygon([(200, -40), (900, -40), (860, 640), (300, 700)], fill=(196, 120, 150)); [d.line([(260 + k * 70, -40), (300 + k * 64, 680)], fill=(220, 160, 180), width=6) for k in range(9)]
    a = .12 * S(t * 2.2); cx, cy = 560, 700
    def R(x, y): return (cx + (x - cx) * C(a) - (y - cy) * S(a), cy + (x - cx) * S(a) + (y - cy) * C(a))
    d.polygon([R(470, 600), R(650, 600), R(640, 1000), R(480, 1000)], fill=(196, 120, 150)); d.polygon([R(500, 1000), R(620, 1000), R(630, 1220), R(490, 1220)], fill=BOISP)
    for k in range(4):
        x = 500 + k * 38; d.line([R(x, 1220), R(x + 4, 1420 - (k == 0) * 40)], fill=shade_of(BOISP, .05), width=30)
        for j in (1300, 1370): d.ellipse([R(x - 6, j)[0] - 6, R(x, j)[1] - 6, R(x, j)[0] + 10, R(x, j)[1] + 6], fill=(90, 60, 40))
    d.line([R(500, 1230), R(470, 1330)], fill=shade_of(BOISP, .05), width=30); [d.line([R(500, 1000 + k * 40), R(620, 1004 + k * 40)], fill=shade_of(BOISP, .2), width=2) for k in range(6)]
    d.ellipse([R(552, 1110)[0] - 12, R(552, 1110)[1] - 12, R(552, 1110)[0] + 12, R(552, 1110)[1] + 12], fill=(80, 54, 36)); return img
def v_poupee(t, e, u):               # tu la retournes : une poupée de bois, avec son visage. Ses yeux s'ouvrent
    img = nuit(flou(fond("chambre"), 16), .4); lum_chaud(); d = ImageDraw.Draw(img); d.polygon([(260, 1700), (820, 1700), (900, H), (180, H)], fill=(196, 120, 150))
    poupee(img, 540, 1050 + 40 * (1 - E(u)), 420, t, yeux=vite(u, .5, .62), rot=30 * (1 - vite(u, 0, .4)) + 4 * S(t * 2)); bras(img, (200, 1760), (-300, 2400), 160); bras(img, (880, 1760), (1400, 2400), 160)
    return secousse(img, t, 18 * bump(u, .58, .05))
def v_fen_ouverte(t, e, u):          # par la fenêtre ouverte : il s'éloigne dans la neige, le sac sur l'épaule
    img = fond("fen_dehors"); lum_froid(); yule(img, 520 + 160 * u, 1560 - 120 * u, 520 - 160 * u, dos=True, pas=t * 3, yeux=0); neige(img, t, FEN, n=150, vent=3)
    cd = fond("fen_cadre"); img.paste(cd, (0, 0), cd); return img
def v_sac_gp(t, e, u):               # très gros plan du sac de jute : une petite main pousse la toile de l'intérieur
    img = nuit(fond("sol"), .4); lum_froid(); ims, d, P = calque(-100, 0, W + 100, H, 1.0, JUTE); r = np.random.default_rng(3)
    pts = [P(540 + C(a) * 520 * (1 + .04 * S(a * 5)), 1200 + S(a) * 820 * (1 + .03 * S(a * 7))) for a in np.linspace(0, 6.283, 60)]; d.polygon(pts, fill=JUTE)
    for _ in range(2600): x, y = r.uniform(40, 1040), r.uniform(400, 2000); d.line([P(x, y), P(x + r.uniform(-3, 3), y + r.uniform(8, 18))], fill=shade_of(JUTE, r.uniform(.05, .35)) if r.random() < .7 else light_of(JUTE, .12), width=2)
    for k in range(7): x0 = 160 + k * 120; d.line([P(x0 + 30 * S(y / 200 + k), y) for y in range(420, 1980, 60)], fill=shade_of(JUTE, .4), width=6)
    k = .5 + .5 * S(t * 3.2); hx, hy = 560 + 40 * S(t * 1.3), 1200
    for j in range(4):
        fx = hx - 75 * k + j * 50 * k; d.ellipse([*P(fx - 24 * k, hy - 300 * k), *P(fx + 24 * k, hy - 120 * k)], fill=light_of(JUTE, .30)); d.arc([*P(fx - 24 * k, hy - 300 * k), *P(fx + 24 * k, hy - 120 * k)], 0, 180, fill=shade_of(JUTE, .55), width=6)
    d.ellipse([*P(hx - 150 * k, hy - 170 * k), *P(hx + 150 * k, hy + 190 * k)], fill=light_of(JUTE, .24)); d.arc([*P(hx - 150 * k, hy - 170 * k), *P(hx + 150 * k, hy + 190 * k)], 10, 170, fill=shade_of(JUTE, .55), width=12)
    relief(img, ims, -100, 0, 1400, 1.0); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([140, 520, 940, 1880], fill=255); img = Image.composite(img, assombrir(img, .5), m.filter(ImageFilter.GaussianBlur(160)))
    bd = ImageDraw.Draw(img); bd.polygon([(380, 330), (700, 330), (640, 440), (440, 440)], fill=shade_of(JUTE, .25)); bd.line([(420, 420), (660, 420)], fill=(70, 52, 34), width=28)
    ims2, d2, P2 = calque(150, -250, 950, 520, 1.0, PEAU); hand(d2, P2(560, 380), P2(560, -200), 2600, PEAU, 1.7); relief(img, ims2, 150, -250, 600, 1.0); return img
def v_fen_proche(t, e, u):           # à ta fenêtre, ses mains se posent sur la vitre ; ses yeux te trouvent
    img = fond("fen_dehors"); lum_froid(); k = E(u); o = yule(img, 540, 3000 - 200 * k, 2700, aL=(150, 200), aR=(150, 200), yeux=.5 + .5 * k, tete=.2 * S(t * .8)); neige(img, t, FEN, n=140)
    cd = fond("fen_cadre"); img.paste(cd, (0, 0), cd); buee(img, 540, 1600, t, 1.6, 60); return img
def v_cal_fin(t, e, u):              # sur le calendrier, la nuit d'aujourd'hui : ta main l'entoure
    img = fond("calendrier"); lum_chaud(); [croix(img, dd) for dd in (21, 22)]; x, y = cal(23); d = ImageDraw.Draw(img); k = vite(u, 0, .8)
    pts = [(x + 70 * C(a), y + 76 * S(a)) for a in np.linspace(-1.6, -1.6 + 6.5 * k, 40)]
    if len(pts) > 1 and k > 0: d.line(pts, fill=(200, 30, 30), width=11)
    marqueur(img, pts[-1] if k > 0 else (x, y - 76)); nombre(img, 540, 250, "NUIT 3 / 12", (255, 255, 255), 100); return img
def v_A(t, e, u):                    # A : tu cours après le sac, dans la neige
    z = e * 5.5; c = F.marche(F.Cam(z=z, champ=86), t, 2.2, .8); img = vue3d(c, t, [(s_yule(5, t, dos=True), .3, z + 3.6 + 1.0 * u, 2.3)], 1.3); neige(img, t, n=220, vent=1)
    for s_ in (-1, 1): a = S(t * 12) * s_; bras(img, (540 + s_ * (370 - 50 * a), 1650 - 260 * a), (540 + s_ * 640, 2450), 150)
    return secousse(img, t, 9)
def v_B(t, e, u):                    # B : tu appelles l'équipe à la radio… derrière la vitre, il te regarde
    img, o = fen_vue(t, (700, 2100, 1500, 0, (8, 4), (8, 4), None, 1, 1.0)); img = flou(img, 6); lum_chaud(); d = ImageDraw.Draw(img)
    x0, y0 = 300, 900 + int(10 * S(t * 3)); d.rounded_rectangle([x0, y0, x0 + 300, y0 + 700], 40, fill=(30, 32, 34)); d.rectangle([x0 + 220, y0 - 220, x0 + 260, y0], fill=(30, 32, 34)); d.rectangle([x0 + 40, y0 + 60, x0 + 260, y0 + 220], fill=(110, 170, 120))
    d.text((x0 + 150, y0 + 140), "ÉQUIPE ?", font=police(44), fill=(20, 40, 24), anchor="mm"); [d.line([(x0 + 50, y0 + 300 + k * 30), (x0 + 250, y0 + 300 + k * 30)], fill=(16, 16, 18), width=10) for k in range(8)]
    if S(t * 8) > 0: d.ellipse([x0 + 230, y0 + 20, x0 + 260, y0 + 50], fill=(255, 50, 40))
    bras(img, (x0 + 320, y0 + 500), (1200, 2300), 150); return img
def v_decompte(t, e, u):             # dans le noir, il s'approche ; deux points pâles
    img = Image.new("RGB", (W, H), (4, 6, 12)); lum_froid(.6); yule(img, 540, 1900 + 900 * E(u), 1400 + 1300 * E(u), yeux=1, alpha=.85); return assombrir(img, .3)
def v_sac_noir(t, e, u):             # le sac posé dans la neige bouge encore
    img = nuit(fond("sol"), .45); lum_froid(); ims, d, P = calque(200, 900, 900, 1800, 1.0, JUTE); k = .5 + .5 * S(t * 3)
    d.ellipse([*P(260, 1000), *P(840, 1780)], fill=JUTE); [d.line([P(300, y), P(800, y + 8)], fill=shade_of(JUTE, .2), width=3) for y in range(1040, 1760, 22)]
    d.ellipse([*P(480 - 80 * k, 1200 - 60 * k), *P(600 + 80 * k, 1320 + 60 * k)], fill=light_of(JUTE, .2)); d.polygon([P(470, 1010), P(630, 1010), P(590, 900), P(510, 900)], fill=shade_of(JUTE, .2)); relief(img, ims, 200, 900, 800, 1.0)
    ombre_sol(img, 550, 1780, 320, 40, .6); neige(img, t, n=180); return img
def v_colline(t, e, u):              # l'appel à commenter : il se tient sous l'aurore, le sac sur l'épaule
    img = fond("ferme"); lum_froid(); img = img.crop((0, 0, 900, 1600)).resize((W, H), Image.BICUBIC); yule(img, 800, 1700, 1000, yeux=1, tete=.3 * S(t * .7), aL=(20 + 10 * S(t * 2), 10)); neige(img, t, n=200); return img
def v_fen_vide(t, e, u):             # la fenêtre : il n'y a plus personne… seulement ses traces
    img = fond("fen_dehors"); lum_froid(); d = ImageDraw.Draw(img)
    for k in range(6): v = k / 5; empreinte(d, 520 + (k % 2) * 50, 1290 + 200 * v, .7 + .8 * v, (80, 94, 140), .45)
    neige(img, t, FEN, n=170); cd = fond("fen_cadre"); img.paste(cd, (0, 0), cd); return img

SHOTS = {        # phrase -> [(moment, plan)] : une nouvelle image toutes les 1,5 à 3 s
 0: [(0, v_fen_vieux), (.55, v_cal_compte)],
 1: [(0, v_badge), (.45, v_dossier)],
 2: [(0, v_gravure)],
 3: [(0, v_cal12), (.5, v_carte)],
 4: [(0, v_ferme_large), (.55, v_luge)],
 5: [(0, v_lili_fen), (.5, v_sept)],
 6: [(0, v_plafond), (.5, v_toit_traces)],
 7: [(0, v_sac_part), (.55, v_lit_vide)],
 8: [(0, v_arrivee), (.55, v_panneau)],
 9: [(0, v_porte_lili), (.55, v_photo)],
 10: [(0, v_thermo_loin), (.55, v_jumelles)],
 11: [(0, v_thermo_froid), (.5, v_buee_agent)],
 12: [(0, v_thermo_saut), (.5, v_3d_cent)],
 13: [(0, v_portrait), (.55, v_pieds)],
 14: [(0, v_tir), (.6, v_traces_fin)],
 15: [(0, v_van), (.5, v_ecran_fille)],
 16: [(0, v_ecran_bouche)],
 17: [(0, v_atelier), (.38, v_etagere), (.7, v_poupees_yeux)],
 18: [(0, v_thermo_toit), (.5, v_toit_lui)],
 19: [(0, v_escalier), (.55, v_poignee)],
 20: [(0, v_lit_bras), (.5, v_epaule)],
 21: [(0, v_souffle), (.5, v_main_bois)],
 22: [(0, v_poupee)],
 23: [(0, v_fen_ouverte), (.5, v_sac_gp)],
 24: [(0, v_fen_proche), (.5, v_cal_fin)],
 25: [(0, v_A), (.27, v_B), (.52, v_decompte), (.76, v_sac_noir)],     # le choix A / B
 26: [(0, v_colline), (.5, v_fen_vide)],                               # appel à commenter
}
PLAN_CHOIX = 25
CHOIX_ANIME = True
PARLANTS = ()
def base(i, e, u, t): return v_fen_vide(t, e, u)
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {   # (moment, zoom, x, y, genre) : par image ajoutée, 1 ou 2 cadrages
 "v_fen_vieux": [(0, 1.03, 540, 960, "c"), (.45, 1.4, 560, 1200, "z")],
 "v_cal_compte": [(0, 1.05, 540, 1000, "c")],
 "v_badge": [(0, 1.03, 540, 960, "c"), (.5, 1.25, 540, 1050, "z")],
 "v_dossier": [(0, 1.03, 540, 960, "c"), (.5, 1.3, 540, 1100, "choc")],
 "v_gravure": [(0, 1.03, 540, 960, "c"), (.55, 1.35, 600, 900, "z")],
 "v_carte": [(0, 1.05, 540, 960, "c")],
 "v_luge": [(0, 1.05, 540, 1300, "c"), (.5, 1.3, 620, 1600, "choc")],
 "v_sept": [(0, 1.05, 540, 900, "c")],
 "v_plafond": [(0, 1.03, 540, 1200, "c")],
 "v_toit_traces": [(0, 1.05, 760, 1000, "c")],
 "v_sac_part": [(0, 1.05, 540, 960, "c"), (.5, 1.35, 560, 900, "z")],
 "v_jumelles": [(0, 1.03, 540, 960, "c")],
 "v_buee_agent": [(0, 1.05, 540, 900, "c")],
 "v_thermo_saut": [(0, 1.03, 540, 960, "c"), (.5, 1.2, 540, 1000, "choc")],
 "v_3d_cent": [(0, 1.03, 540, 960, "c"), (.62, 1.25, 560, 860, "choc")],
 "v_portrait": [(0, 1.05, 540, 1500, "c"), (.5, 1.2, 540, 800, "z")],
 "v_pieds": [(0, 1.05, 540, 1500, "c")],
 "v_tir": [(0, 1.04, 540, 960, "c"), (.5, 1.15, 540, 920, "choc")],
 "v_ecran_fille": [(0, 1.04, 540, 960, "c"), (.5, 1.3, 520, 800, "z")],
 "v_ecran_bouche": [(0, 1.05, 540, 900, "c")],
 "v_atelier": [(0, 1.03, 540, 1200, "c")],
 "v_etagere": [(0, 1.03, 540, 1100, "c"), (.4, 1.4, 540, 1050, "z")],
 "v_poupees_yeux": [(0, 1.04, 540, 960, "c")],
 "v_toit_lui": [(0, 1.05, 700, 1200, "c")],
 "v_poignee": [(0, 1.05, 480, 1100, "c")],
 "v_epaule": [(0, 1.04, 600, 1000, "c")],
 "v_souffle": [(0, 1.04, 540, 900, "c")],
 "v_main_bois": [(0, 1.05, 560, 1100, "c")],
 "v_poupee": [(0, 1.03, 540, 1050, "c"), (.55, 1.3, 540, 1000, "choc")],
 "v_fen_ouverte": [(0, 1.05, 560, 1300, "c")],
 "v_fen_proche": [(0, 1.03, 540, 960, "c"), (.6, 1.2, 540, 800, "z")],
 "v_cal_fin": [(0, 1.05, 540, 1000, "c")],
 "v_decompte": [(0, 1.03, 540, 960, "c")],
 "v_colline": [(0, 1.03, 540, 960, "c")],
}
ICONES = {"A": (25, .12), "B": (25, .38)}     # cartes du choix : plan et moment
