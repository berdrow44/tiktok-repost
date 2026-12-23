# SCP-106 contre SCP-096 en 3D + 2D (fps3d) : tes yeux (1re personne), les yeux du SCP (2e), des plans où on te voit (3e), et des plans 2D.
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.dirname(ICI))
from max2d import *
import max2d as M
import fps3d as F
from max_roue_scp096 import scp096, debris
from max_scp106_loup_garou import vieux, main_noire, fentes, froid, chaud, v_gouttes, v_oeil
import max_scp106_scp096 as P
from max_scp106_scp096 import bras, lampe_main, paupiere, pose_photo, base

DEC, fond, ROUES = P.DEC, P.fond, P.ROUES
S = math.sin
def E(u): return ease(u)
def vite(u, a, b): return ease((u - a) / (b - a))

# ---------- créatures détourées (marche = 8 poses en boucle) ----------
def s106(t, v=4.5, pose="marche", rire=.7):
    k = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    ar = {"marche": (22, 12), "tend": (80, 96), "haut": (150, 180), "repos": (12, 8)}[pose]
    def d(im): M.horloge(k * .2); vieux(im, 540, 1650, 1300, aL=ar, aR=ar, walk=k * math.pi / 4 if v else None, rire=rire, yeux=.9)
    return F.sprite(("106", k, pose, rire, bool(v)), d, 1300)
def s096(t, v=12, pose="court", machoire=.9):
    k = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    ar = {"court": (70, 118), "ouvert": (84, 150), "repos": (10, 6), "cache": (10, 6)}[pose]
    def d(im): M.horloge(k * .2); scp096(im, 540, 1650, 1200, aL=ar, aR=ar, walk=k * math.pi / 4 if v else None, jaw=0 if pose == "cache" else machoire, mains=pose == "cache")
    return F.sprite(("096", k, pose, machoire, bool(v)), d, 1200)
H106, H096 = 2.05, 2.45

def mains_course(img, t, f=12.0, ouvert=True):
    for s in (-1, 1): a = S(t * f) * s; bras(img, (540 + s * (370 - 50 * a), 1650 - 260 * a), (540 + s * 640, 2450), 150, 1.0 if ouvert else .5)
def secoue(img, t, k): return cam(img, t, 1.06, shake=k) if k > .5 else img
def rouge(img, k):
    if k <= 0: return img
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse([-120, 80, W + 120, H - 80], fill=0); m = m.filter(ImageFilter.GaussianBlur(130)).point(lambda v: int(v * min(1, k)))
    img.paste((86, 6, 4), (0, 0), m); return img
def coeur(img, t, f=2.2): return rouge(img, .35 + .5 * max(0, S(t * f * 2 * math.pi)) ** 6)
def torche(img, t, rec=0.0):
    j = 30 * S(t * 7.3); lampe_main(img, t, 540 + j, 820 + rec); return img

# ================= plans =================
def v_descente(t, e, u):
    img = P.v_descente(t, e, u); return cam(img, t, 1.08, (540 + 30 * S(t * 4.6), 960 + 34 * abs(S(t * 4.6))), shake=3)
def v_avance(t, e, u):            # tu avances, la lampe balaie
    c = F.marche(F.Cam(z=.5 + 1.9 * e, lacet=.42 * S(e * 2.6), lampe=1.2), t, 1.1)
    return torche(F.vue(c, t), t, 50 * S(t * 5.6))
def taches_mur(r, z=7.0): return [("g", z, -.1, r, r * 1.05, 1)]
def v_tache(t, e, u):             # la tête part à gauche : la tache grandit sur le mur
    k = vite(u, 0, .28); c = F.marche(F.Cam(z=3.4 + .5 * e, lacet=-.62 * k, lampe=1.2), t, .5, .3)
    return torche(F.vue(c, t, taches=taches_mur(.25 + 1.35 * E(u), 6.4), flou_lacet=-.22 * max(0, 1 - abs(u - .14) / .14)), t)
def v_recule(t, e, u):
    c = F.marche(F.Cam(z=4.4 - 2.6 * E(u), lacet=-.34, tangage=.04, champ=74 + 12 * E(u)), t, 1.6, 1.0)
    return torche(F.vue(c, t, taches=taches_mur(1.6 + .2 * u, 6.4), flou_avant=.18), t, 60)
def v_main_nez(t, e, u):
    k = vite(u, 0, .3); c = F.marche(F.Cam(z=2.0, lacet=-.1 + .25 * S(e * 9), tangage=-.06), t, .2, 1.0)
    img = F.vue(c, t, taches=taches_mur(1.9, 6.4)); chaud(); bras(img, (520 + 20 * S(t * 31), 2300 - 640 * k), (-150, 2400), 300); return img
def v_traverse(t, e, u):          # il sort du mur et avance vers toi
    k = E(u); c = F.marche(F.Cam(z=2.2 - .5 * k, lacet=-.30 + .24 * vite(u, .3, 1), lampe=1.3), t, .7, .8)
    x, z = -1.45 + 1.2 * k, 6.4 - 1.4 * k
    return torche(secoue(F.vue(c, t, [(s106(t, 4.5), x, z, H106)], taches_mur(1.5, 6.4)), t, 14 * max(0, 1 - e * 2)), t)
def v_main_mur(t, e, u):          # une main jaillit du mur, à côté de toi
    k = vite(u, 0, .22); c = F.marche(F.Cam(z=3.0 + .3 * e, lacet=.55 * k, lampe=1.2), t, .4, 1.0)
    img = F.vue(c, t, taches=[("d", 6.0, .1, 1.2, 1.2, 1)], flou_lacet=.3 * max(0, 1 - abs(u - .1) / .1)); froid(1.2)
    main_noire(img, 1350, 700, 1050 - 520 * vite(u, .2, .75), 830 + 200 * u, 120 + 60 * u, t); return secoue(img, t, 20 * max(0, 1 - abs(u - .4) / .25))
def v_visage(t, e, u):            # il fonce sur ton visage
    k = vite(u, .05, .8) ** 2; c = F.marche(F.Cam(z=2.0 - .7 * vite(u, .4, 1), tangage=.02 + .06 * k, champ=70 + 18 * k, lampe=1.4), t, .3, 1.5)
    img = F.vue(c, t, [(s106(t, 9, "tend", 1.0), 0, 5.8 - 3.7 * k, H106)], flou_avant=.22 * (k > .2 and k < .98))
    return secoue(rouge(img, .6 * k), t, 26 * vite(u, .7, .85))
def v_course(t, e, u):            # demi-tour brutal puis sprint vers la porte
    k = vite(u, 0, .22); c = F.marche(F.Cam(z=1.0 + 6.5 * max(0, e - .25), lacet=3.0 * (1 - k), champ=76 + 18 * k, fond=15), t, 2.2, .6)
    img = F.vue(c, t, flou_lacet=-.55 * max(0, 1 - abs(u - .11) / .11), flou_avant=.45 * (u > .25)); mains_course(img, t); return secoue(img, t, 9)
def v_bloquee(t, e, u):           # tu percutes la porte, tu secoues le volant
    j = S(t * 33); c = F.marche(F.Cam(z=13.7 + .06 * j, fond=15, tangage=-.02, roulis=2.4 * j), t, .1, 2.0)
    img = F.vue(c, t); chaud()
    for s in (-1, 1): bras(img, (540 + s * 215 + 40 * j, 960 + 30 * S(t * 41 + s)), (540 + s * 620, 2350), 150, .7)
    return secoue(rouge(img, .3 + .3 * max(0, S(t * 9))), t, 30 * max(0, 1 - e * 3) + 8)
def v_coup_oeil(t, e, u):         # tu regardes derrière toi : il arrive
    k = vite(u, .05, .25); c = F.marche(F.Cam(z=13.4, lacet=math.pi * k, fond=15, lampe=1.3), t, .2, 1.6)
    img = F.vue(c, t, [(s106(t, 6), .2, 13.4 - (7.5 - 4.5 * E(u)), H106)], flou_lacet=.8 * max(0, 1 - abs(u - .15) / .1))
    return secoue(img, t, 18 * max(0, 1 - abs(u - .3) / .12))
def v_casier_entre(t, e, u):
    img = P.v_casier_entre(t, e, u); return secoue(img, t, 8 + 30 * max(0, 1 - abs(u - .72) / .1))
def cache(img, t, hs=(700, 920, 1140)): return fentes(img, tuple(y + int(14 * S(t * 2.6)) for y in hs))
def v_fentes(t, e, u):
    k = E(u); c = F.marche(F.Cam(z=2.0, lacet=.05 * S(t * 1.9), lampe=.35), t, .15, .5)
    return coeur(cache(F.vue(c, t, [(s106(t, 4), 1.1 - 1.1 * k, 8.0 - 4.2 * k, H106)]), t), t, 1.6)
def v_pieds(t, e, u):             # accroupi : ses pieds passent devant toi
    c = F.marche(F.Cam(y=-1.05, z=2.0, tangage=-.12, lacet=-.35 + .7 * E(u), lampe=.6), t, .1, .8)
    img = F.vue(c, t, [(s106(t, 5), -1.0 + 2.0 * E(u), 3.3, H106)], [("sol", -1.0 + 1.7 * E(u), 3.3, .5, .35, 1)]); return secoue(cache(img, t, (760, 1000, 1240)), t, 9 * abs(S(t * 5)))
def v_silence(t, e, u):           # tes yeux fouillent : gauche, droite
    l = -.5 * vite(u, .08, .3) + 1.0 * vite(u, .55, .75); c = F.marche(F.Cam(z=2.0, lacet=l, lampe=.45), t, .1, .6)
    return coeur(cache(F.vue(c, t, flou_lacet=.12 * (vite(u, .08, .3) % 1 > 0) + .2 * (vite(u, .55, .75) % 1 > 0)), t), t, 1.3)
def v_tes_mains(t, e, u):
    c = F.marche(F.Cam(z=2.0, tangage=-.55, lampe=.5), t, .1, 1.4); img = F.vue(c, t); chaud(); j = 24 * S(t * 39)
    for s in (-1, 1): bras(img, (540 + s * 200 + j * s, 1150 + j), (540 + s * 520, 2400), 190)
    return coeur(img, t, 2.6)
def v_bras_cote(t, e, u):         # la main traverse, tête qui sursaute à droite
    k = vite(u, .1, .28); c = F.marche(F.Cam(z=2.0, lacet=.75 * k, roulis=-9 * k, lampe=1.0), t, .2, 1.8)
    img = F.vue(c, t, taches=[("d", 3.6, 0, 1.1, 1.2, 1)], flou_lacet=.45 * max(0, 1 - abs(u - .18) / .09)); froid(1.2); q = vite(u, .2, .6)
    main_noire(img, 1350, 560, 1100 - 600 * q, 820 + 260 * q, 130 + 50 * q, t); return secoue(rouge(img, .5 * q), t, 28 * max(0, 1 - abs(u - .35) / .2))
def v_face_main(t, e, u):
    c = F.marche(F.Cam(z=2.0 - .8 * E(u), lacet=.3, roulis=-12 * E(u)), t, 1.2, 2.0); img = F.vue(c, t); froid(1.3)
    main_noire(img, 1300, 460, 700 - 190 * E(u), 960, 180 + 130 * E(u), t); return secoue(rouge(img, .7), t, 22)
def v_enfonce(t, e, u):           # tu tombes : le sol monte vers tes yeux
    k = vite(u, 0, .4); c = F.marche(F.Cam(z=2.0 + .4 * k, y=-.85 * k, tangage=-.72 * k, roulis=15 * S(e * 5) * (1 - u), champ=80), t, .2, 1.6)
    img = F.vue(c, t, taches=[("sol", 0, 3.3, .3 + 1.4 * u, .3 + 1.4 * u, 1)]); froid(); P.jambes(img, t, E(u)); return secoue(img, t, 34 * max(0, 1 - abs(u - .42) / .12) + 5)
def v_agrippe(t, e, u):           # aspiré : tu griffes le sol
    k = E(u); c = F.marche(F.Cam(z=2.6 - .9 * k, y=-.9 - .25 * k, tangage=-.5, champ=84), t, .4, 2.0)
    img = F.vue(c, t, taches=[("sol", 0, 1.7, 1.6, 1.6, 1)], flou_avant=.14); chaud()
    for s in (-1, 1): bras(img, (540 + s * (260 + 30 * S(t * 19 + s)), 850 + 330 * k + 90 * max(0, S(t * 9 + s * 1.6))), (540 + s * 480, 2450), 170, 1.2)
    return secoue(coeur(img, t, 3), t, 14)
def v_photo_sort(t, e, u):
    c = F.marche(F.Cam(z=2.0, y=-.8, tangage=-.6 + .08 * E(u)), t, .2, 1.4); img = F.vue(c, t, taches=[("sol", 0, 3.0, 1.4, 1.4, 1)]); chaud()
    y = 1050 + 750 * (1 - vite(u, 0, .55)); pose_photo(img, 560, y, 1.0, -5 + 40 * (1 - vite(u, 0, .55)) + 4 * S(t * 7)); bras(img, (880 + 14 * S(t * 33), y + 330), (1150, 2400), 150); return img
def v_photo_zoom(t, e, u):
    img = P.v_photo_zoom(t, e, u); return secoue(coeur(img, t, 3), t, 6 + 6 * u)
def v_ferme(t, e, u):             # tu te redresses, il est là ; tes paupières se ferment
    k = vite(u, 0, .35); c = F.marche(F.Cam(z=2.0, y=-.8 * (1 - k), tangage=-.5 * (1 - k), lampe=1.2), t, .3, 1.4)
    img = F.vue(c, t, [(s106(t, 4, "tend"), 0, 5.0 - 1.4 * u, H106)]); chaud(); y = 1900 - 640 * vite(u, .2, .7); pose_photo(img, 540 + 16 * S(t * 29), y, .82, dos=True); bras(img, (880, y + 260), (1150, 2400), 150); return paupiere(img, .9 * vite(u, .5, .95))
def v_tend(t, e, u):
    c = F.marche(F.Cam(z=2.0, tangage=.04, champ=74 - 10 * E(u), lampe=1.2), t, .2, 1.8)
    img = F.vue(c, t, [(s106(t, 0, "repos", .7 - .6 * E(u)), 0, 3.7 - .5 * u, H106)]); chaud(); pose_photo(img, 540 + 18 * S(t * 31), 1640, .66, 5 * S(t * 11), dos=True)
    for s in (-1, 1): bras(img, (540 + s * 250 + 16 * S(t * 31), 1760), (540 + s * 560, 2400), 140)
    return paupiere(img, .45 + .14 * S(t * 4.4))
def v_yeux106(t, e, u): return secoue(P.v_yeux106(t, e, u), t, 6 + 10 * u)
def v_pleure(t, e, u):            # demi-tour : au loin, 096 pleure ; la vision se rapproche d'un coup
    k = vite(u, 0, .25); c = F.marche(F.Cam(z=4.0, lacet=math.pi * (1 - k), champ=74 - 46 * vite(u, .45, .7), lampe=1.2), t, .1, .8)
    img = F.vue(c, t, [(s096(t, 0, "cache"), 0, 17.0, H096 * .62)], flou_lacet=-.6 * max(0, 1 - abs(u - .12) / .12)); return secoue(img, t, 12 * max(0, 1 - abs(u - .72) / .1))
def v_mur(t, e, u):               # il jaillit et sprinte sur toi
    k = vite(u, .06, .95); c = F.marche(F.Cam(z=2.0 - .6 * k, champ=74 + 14 * k, lampe=1.3), t, 1.2, 2.0)
    img = F.vue(c, t, [(s096(t, 17), 1.2 * (1 - vite(u, 0, .4)), 15.0 - 11.4 * k ** 1.3, H096)], [("d", 15.0, 0, 2.0, 2.0, 1)], flou_avant=.12)
    debris(img, e, 50, 540, 800, (128, 130, 124), 1700, 3); return secoue(img, t, 8 + 34 * vite(u, .5, .95))
def v_cri(t, e, u):
    k = vite(u, 0, .3); c = F.marche(F.Cam(z=2.0, tangage=.16 * k, champ=82, lampe=1.3), t, .3, 2.4)
    img = F.vue(c, t, [(s096(t, 0, "ouvert", 1.0), 0, 3.5 - .9 * E(u), H096)]); return secoue(rouge(img, .55 * k), t, 24 + 14 * S(t * 13))
def v_brule(t, e, u): return secoue(P.v_brule(t, e, u), t, 16)
def v_duel(t, e, u):              # ils se rentrent dedans, tu tournes autour
    k = E(u); c = F.marche(F.Cam(x=.9 - 1.8 * k, z=1.6, lacet=-.24 + .48 * k, champ=80), t, 1.4, 1.6)
    img = F.vue(c, t, [(s106(t, 8, "haut"), .55 + .15 * S(t * 11), 4.6, H106), (s096(t, 14), -.55 + .5 * vite(u, .1, .4), 4.5, H096)], [("sol", .3, 4.6, 1.1, .9, 1)], flou_lacet=.02)
    return secoue(img, t, 16 + 14 * abs(S(t * 9)))
def v_fuit(t, e, u):              # 106 fond dans sa flaque
    k = E(u); c = F.marche(F.Cam(z=1.8 + .5 * k, tangage=-.14 * k, lampe=1.3), t, .8, 1.0)
    img = F.vue(c, t, [(s106(t, 0, "haut"), 0, 4.2, H106, {"sol": F.SOL - 2.2 * k, "coupe": True})], [("sol", 0, 4.2, 1.4, 1.2, 1)]); return secoue(img, t, 12)
def v_plonge(t, e, u):
    k = vite(u, 0, .9); c = F.marche(F.Cam(z=2.0 + .9 * k, tangage=-.14 - .2 * k, champ=82), t, 1.2, 1.4)
    z = 2.0 + 2.2 * vite(u, 0, .45); d = vite(u, .45, .9)
    img = F.vue(c, t, [(s096(t, 16), -.9 * (1 - vite(u, 0, .45)), z + .4, H096, {"sol": F.SOL - 3.0 * d, "coupe": True})], [("sol", 0, 4.4, 1.5, 1.3, 1)])
    debris(img, e - .7, 34, 540, 1300, (30, 18, 12), 1100, 5, 1800, (10, 34)); return secoue(img, t, 28 * max(0, 1 - abs(u - .72) / .18) + 6)
def v_referme(t, e, u):
    r = 1.5 * (1 - vite(u, 0, .85)); c = F.marche(F.Cam(z=2.7, tangage=-.5 + .05 * u, lampe=1.3), t, .3, .6)
    return torche(F.vue(c, t, taches=[("sol", 0, 4.4, r, r, 1)]), t, 250)
def v_libre(t, e, u):             # tu lèves la tête, tu cours vers la sortie
    c = F.marche(F.Cam(z=8.0 + 4.6 * E(u), fond=15, champ=82, lampe=1.3), t, 1.9)
    img = F.vue(c, t, flou_avant=.2); mains_course(img, t, 11); return img
def v_doigts(t, e, u):            # quelque chose racle derrière : tu te retournes
    k = vite(u, .15, .45); c = F.marche(F.Cam(z=12.0, lacet=math.pi * k, tangage=-.34 * k, fond=15, lampe=1.3), t, .2, 1.2)
    img = F.vue(c, t, taches=[("sol", 0, 9.4, 1.0, 1.0, 1)], flou_lacet=.8 * max(0, 1 - abs(u - .3) / .14)); q = vite(u, .5, .9)
    if q > 0:
        col = (214, 209, 200); ims, d, Pt = calque(0, 0, W, H, 1.0, col); limb(d, [Pt(540, 1500), Pt(560 + 24 * S(t * 17), 1350 - 420 * q)], 80, col); hand(d, Pt(560, 1350 - 420 * q), Pt(540, 1500), 2300, col, 2.4); relief(img, ims, 0, 0, 800, 1.0)
    return secoue(img, t, 22 * max(0, 1 - abs(u - .6) / .12))
def v_regarde_pas(t, e, u):       # il est devant toi, les mains sur le visage… puis il les baisse
    k = u > .62; c = F.marche(F.Cam(z=2.0, tangage=.05 - .5 * vite(u, .72, .95), lampe=1.2), t, .2, 1.0 + 1.6 * k)
    img = F.vue(c, t, [(s096(t, 0, "ouvert" if k else "cache", 1.0), 0, 4.6 - 1.6 * vite(u, 0, .6), H096)])
    return paupiere(secoue(img, t, 30 * max(0, 1 - abs(u - .66) / .08)), .93 * vite(u, .76, .96))
def v_optA(t, e, u):
    c = F.marche(F.Cam(z=2.0, lampe=1.0), t, .1, 1.2); img = F.vue(c, t, [(s096(t, 5, "court", .4), .9 - 1.6 * u, 4.0, H096)]); chaud()
    for s in (-1, 1): bras(img, (540 + s * 170, 1500 - 250 * vite(u, 0, .5)), (540 + s * 560, 2400), 170)
    return paupiere(img, .55 + .12 * S(t * 5))
def v_optB(t, e, u):
    c = F.marche(F.Cam(z=6.0 + 6.0 * u, fond=15, champ=90), t, 2.2, .5); img = F.vue(c, t, flou_avant=.4); mains_course(img, t); return secoue(img, t, 8)
def v_decompte(t, e, u):
    c = F.marche(F.Cam(z=2.0 - .5 * u, tangage=.05, lampe=1.1), t, .8, 1.2); img = F.vue(c, t, [(s096(t, 4, "cache"), 0, 6.0 - 3.4 * u, H096)])
    return paupiere(coeur(img, t, 1 + 2 * u), .1 + .3 * u + .1 * max(0, S(t * 5)))
def v_yeux_noir(t, e, u):
    k = u > .55; c = F.marche(F.Cam(z=2.0, lampe=.35 + .9 * k), t, .2, 1.2)
    img = F.vue(c, t, [(s096(t, 0, "ouvert" if k else "cache", 1.0), 0, 2.6 if k else 7.0, H096)]); return secoue(rouge(img, .7 * k), t, 34 * max(0, 1 - abs(u - .6) / .1))

# ---------- « toi », vu par les autres (2D posé dans la 3D) ----------
def toi3d(t, v=13, dos=True, expr=None, bras_=None):
    k = int(t * v / (2 * math.pi) * 8) % 8 if v else 0
    def d(im):
        M.horloge(k * .2); kw = dict(back=dos, walk=k * math.pi / 4 if v else None)
        if expr: kw["expr"] = expr
        if bras_: kw.update(aL=bras_, aR=bras_)
        perso(im, 540, 1650, 1200, 'garde', **kw)
    return F.sprite(("toi", k, dos, expr, bras_, bool(v)), d, 1200)
def oeil_monstre(img, t, teinte, k=1.0):
    """vision du SCP : bords rongés, couleur, battement, double image"""
    d = img.transform((W, H), Image.AFFINE, (1, 0, 16 + 8 * S(t * 7), 0, 1, 0), Image.BILINEAR); img = Image.blend(img, d, .30)
    g = img.convert("L"); img = Image.merge("RGB", tuple(g.point(lambda v, c=c: min(255, int(v * c))) for c in teinte))
    m = Image.new("L", (W // 4, H // 4), 255); dm = ImageDraw.Draw(m); j = 6 * S(t * 6)
    dm.ellipse([8 - j, 60, W // 4 - 8 + j, H // 4 - 60], fill=0); m = m.filter(ImageFilter.GaussianBlur(16)).resize((W, H), Image.BILINEAR)
    img.paste((8, 0, 2), (0, 0), m); return img
def v_3e_couloir(t, e, u):        # 3e personne : on te suit dans le couloir
    z = .5 + 1.5 * e; c = F.marche(F.Cam(x=.5 - .9 * u, y=.25, z=z, lacet=-.12 + .2 * u, tangage=-.08, lampe=1.1), t, .7)
    return F.vue(c, t, [(toi3d(t, 7), .1, z + 2.6, 1.75)])
def v_3e_recule(t, e, u):         # 3e personne : tu recules devant la tache
    c = F.marche(F.Cam(x=.9, y=.3, z=2.2, lacet=-.34, tangage=-.1, champ=80), t, .5, .8)
    return F.vue(c, t, [(toi3d(t, 9, True, "peur", (46, 60)), -.1, 5.2 - 1.3 * E(u), 1.75)], taches_mur(1.0 + .7 * u, 6.8))
def v_3e_course(t, e, u):         # 3e personne : tu fonces vers la caméra, lui derrière
    z = 9.0 - 4.2 * e; c = F.marche(F.Cam(z=z - 2.3, y=.05, roulis=4 * S(t * 3), champ=86, lampe=1.2), t, 2.0, .6)
    img = F.vue(c, t, [(toi3d(t, 15, False, "peur"), .25 * S(t * 4), z, 1.75), (s106(t, 7), -.3, z + 3.6 - .8 * u, H106)], flou_avant=-.2); return secoue(img, t, 12)
def v_2e_casier(t, e, u):         # 2e personne : LUI te regarde t'enfuir dans le casier
    c = F.marche(F.Cam(y=.25, z=1.0 + 1.6 * u, tangage=-.1, champ=88), t, 1.0, 1.0)
    img = F.vue(c, t, [(toi3d(t, 13, True, "peur"), .2 + 1.2 * E(u), 4.4 + 1.6 * u, 1.75)]); return oeil_monstre(img, t, (1.25, .85, .55))
def v_3e_aspire(t, e, u):         # 3e personne : le sol t'avale
    k = E(u); c = F.marche(F.Cam(x=-.7 + .5 * k, y=.5, z=1.2 + .6 * k, lacet=.2 - .12 * k, tangage=-.3), t, .3, 1.4)
    img = F.vue(c, t, [(toi3d(t, 16, False, "peur", (140, 170)), .05 * S(t * 23), 4.0, 1.75, {"sol": F.SOL - 1.1 * k, "coupe": True})], [("sol", 0, 4.0, .9 + .5 * k, .8 + .4 * k, 1)]); return secoue(img, t, 16)
def v_2e_photo(t, e, u):          # 2e personne : par ses yeux, toi, paupières serrées, la photo tendue
    k = E(u); c = F.marche(F.Cam(y=.3, z=1.0 + 1.0 * k, tangage=-.1, champ=74 - 8 * k), t, .5, 1.2)
    img = F.vue(c, t, [(toi3d(t, 0, False, "peur", (60, 100)), .05 * S(t * 29), 4.2, 1.75)])
    x, y = 540 + 14 * S(t * 31), 1180 + 60 * S(t * 2); pose_photo(img, x, y, .34 + .1 * k, 4 * S(t * 13)); return oeil_monstre(img, t, (1.25, .85, .55))
def v_2e_charge(t, e, u):         # 2e personne : 096 fonce, c'est sa vision
    k = u ** 1.4; c = F.marche(F.Cam(y=.55, z=1.0 + 9.0 * k, champ=92, tangage=-.14), t, 2.2, 2.0)
    img = F.vue(c, t, [(s106(t, 9, "tend"), .2 * S(t * 9), 13.0, H106)], flou_avant=.5); return oeil_monstre(secoue(img, t, 22), t, (1.3, 1.15, 1.2))
def v_3e_libre(t, e, u):          # 3e personne : tu cours vers la sortie
    z = 7.0 + 4.0 * e; c = F.marche(F.Cam(y=-.55, x=.55, z=z - 2.0, tangage=.04, fond=15, champ=80, lampe=1.3), t, 1.6)
    return F.vue(c, t, [(toi3d(t, 15), 0, min(14.4, z + .4), 1.75)], flou_avant=.14)

SHOTS = {
 0: [(0, v_descente), (.34, v_3e_couloir), (.66, v_avance)],
 1: [(0, v_tache), (.55, v_3e_recule)],
 2: [(0, v_gouttes), (.45, v_main_nez)],
 3: [(0, P.v_dossier), (.55, P.v_dossier_ronge)],
 4: [(0, v_traverse), (.62, P.v_prisonniers)],
 5: [(0, v_main_mur)],
 6: [(0, v_visage), (.72, v_oeil)],
 7: [(0, v_course), (.3, v_3e_course), (.62, v_bloquee)],
 8: [(0, v_coup_oeil), (.34, v_2e_casier), (.66, v_casier_entre)],
 9: [(0, v_fentes), (.55, v_pieds)],
 10: [(0, v_silence), (.6, v_tes_mains)],
 11: [(0, v_bras_cote), (.55, v_face_main)],
 12: [(0, v_enfonce), (.36, v_3e_aspire), (.68, v_agrippe)],
 13: [(0, v_photo_sort), (.55, v_photo_zoom)],
 14: [(0, v_ferme), (.45, v_2e_photo), (.74, v_tend)],
 15: [(0, v_yeux106), (.42, v_pleure)],
 16: [(0, v_mur), (.34, v_2e_charge), (.62, v_cri)],
 17: [(0, v_brule), (.45, v_duel)],
 18: [(0, v_fuit), (.45, v_plonge)],
 19: [(0, v_referme), (.4, v_libre), (.7, v_3e_libre)],
 20: [(0, v_doigts), (.45, v_regarde_pas)],
 21: [(0, v_optA), (.27, v_optB), (.50, v_decompte)],
 22: [(0, P.v_fentes_proche), (.45, v_yeux_noir)],
}
PLAN_CHOIX = 21
CHOIX_ANIME = True
PARLANTS = ()
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")]}
ICONES = {"A": (21, .12), "B": (21, .38)}
