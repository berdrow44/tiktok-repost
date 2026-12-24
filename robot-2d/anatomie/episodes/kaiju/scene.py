"""MODÈLE DE SCÈNE AVEC UNE CRÉATURE DE LA BIBLIOTHÈQUE (plus d'une minute) : on construit un lézard géant, un problème, une solution, un problème…"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); os.environ["EPISODE"] = ICI; sys.path.insert(0, os.path.dirname(os.path.dirname(ICI)))
from moteur import *; from animaux import *

decor("ville"); K = Animal("kaiju", 1.35); T0 = K.taille; MAIGRE = {"arg": (1, .62), "ard": (1, .62)}; COURTE = {"queue": (.10, .55)}
# pièces ajoutées à la créature : larges pieds, cœur, artère, sacs d'air (repère de la fiche, avant la taille)
for s, k in ((-1, "arg"), (1, "ard")): K.ajoute("semelle", "os", [ell((-.02, s * .28, .06), (.40, .25, .075))] + [ell((.30 + .05 * C(a * 2), s * .28 + a * .17, .06), (.10, .07, .07)) for a in (-1, 0, 1)], OS, K.C[k][-1])
C_C = V((.12, -.27, 1.80)); ROUGE = uni((.85, .02, .03), .18, .05, .8); COEUR = K.ajoute("coeur", "commun", [ell(C_C + V((0, 0, .05)), (.23, .22, .22)), ell(C_C + V((.05, 0, -.13)), (.15, .17, .21)), ell(C_C + V((-.10, 0, .24)), (.10, .11, .11))], ROUGE, seuls=["corps"], voxel=.02, lisse=5)
K.ajoute("artere", "commun", [chaine([C_C + V((.02, 0, .15)), V((.20, -.20, 2.25)), V((.33, -.15, 2.45)), V((.44, -.10, 2.66))], [.065, .060, .055, .045], 14, 8)], ROUGE, seuls=["corps", "cou"])
SAC = [V((-.30, -.27, 1.22)), V((-.24, -.27, 1.58)), V((-.12, -.25, 1.95)), V((.06, -.20, 2.26))]; SACS = [K.ajoute("sacs", "commun", [ell(c, r)], POU, seuls=["corps"]) for c, r in zip(SAC, ((.22, .24, .20), (.25, .26, .22), (.20, .22, .18), (.24, .26, .19)))]
K.ajoute("nuque", "commun", [chaine([V((-.08, 0, 2.12)), V((.02, 0, 2.32)), V((.18, 0, 2.56)), V((.36, 0, 2.74))], [.10, .085, .075, .07], 12, 6)], OS, seuls=["corps", "cou"])      # colonne du cou, quand la chair est cachée
DEDANS = ("coeur", "artere", "sacs", "nuque"); PLAQ = ("plaques", "lueur", "semelle") + DEDANS; NU = ("plaques", "lueur") + DEDANS; FINI = DEDANS
def gonfle(o, c, k): o.scale = (k, k, k); o.location = c * (1 - k)      # grossit une pièce autour de son centre
OUVERT = {"cou": "os"}                                    # cou transparent ; avec "chair" cachée, on voit dans le ventre
SIG = joint("signal", [ell((0, 0, 0), (.085, .085, .085))], lueur((1.0, .75, .05), 5)); CHEMIN = [f"queue{i}" for i in (3, 2, 1, 0)] + ["corps0", "corps1", "corps2", "cou0", "cou1", "tete"]
def signal(u):                                            # boule jaune qui remonte du bout de la queue à la tête (u de 0 à 1)
    CACHE(SIG, not 0 <= u < 1)
    if 0 <= u < 1: q = u * (len(CHEMIN) - 1); a = int(q); SIG.location = K.point(CHEMIN[a], .5).lerp(K.point(CHEMIN[a + 1], .5), q - a) + V((0, -.16 - .40 * S(pi * min(1, u * 1.15)), 0))

AUTO = joint("auto", [ell((0, 0, .10), (.27, .125, .075)), ell((-.03, 0, .185), (.15, .105, .075))], uni((.80, .60, .04), .25, 0, .8)); joint("auto_r", [ell((x, y, .055), (.055, .028, .055)) for x in (-.16, .16) for y in (-.11, .11)], NOIR, AUTO)
def auto(x, y, z=0, rot=(0, 0, 0)): CACHE(AUTO, 0); CACHE(AUTO.children[0], 0); AUTO.location = (x, y, z); AUTO.rotation_euler = rot; AUTO.scale = (1, 1, 1)

# GROS PLANS : numéro du plan -> [(début, fin, caméra départ, caméra arrivée, visée départ, visée arrivée, focale)] ; on zoome toujours sur la pièce qui casse ou qui se transforme
ZOOMS = {1: [(.36, .64, (1.1, -2.1, .75), (1.0, -1.8, .65), (0, -.2, .75), (0, -.2, .55), 32)],
 2: [(.16, .56, (1.2, -2.3, .7), (1.4, -2.6, .8), (0, -.2, .65), (0, -.1, .85), 32)],
 3: [(.18, .52, (1.1, -2.2, .55), (1.0, -2.0, .5), (0, -.2, .40), (0, -.2, .25), 32)],
 4: [(.14, .54, (1.2, -2.3, .7), (1.3, -2.5, .6), (0, -.2, .15), (.05, -.2, .30), 32)],
 7: [(0, .42, (.75, -1.9, 2.05), (.6, -1.55, 2.0), (.10, -.2, 1.98), (.12, -.25, 1.95), 32)],
 8: [(.16, .74, (.75, -1.9, 2.0), (.85, -2.0, 2.05), (.12, -.25, 1.95), (.12, -.25, 1.95), 32)],
 9: [(.08, .66, (.85, -1.9, 1.95), (1.25, -1.9, 2.95), (.15, -.2, 2.0), (.50, -.1, 2.85), 32)],
 10: [(.34, .74, (.2, -2.2, 1.8), (.1, -1.9, 1.8), (-.10, -.2, 1.85), (-.12, -.2, 1.80), 32)],
 11: [(.14, .78, (0, -1.9, 1.35), (.25, -2.0, 2.4), (-.25, -.2, 1.40), (-.05, -.2, 2.25), 32)],
 13: [(.12, .46, (-1.5, -2.1, 2.6), (-1.7, -2.3, 2.4), (-.5, 0, 2.0), (-.7, 0, 1.9), 30)],
 15: [(.12, .44, (-2.3, -2.7, .85), (-2.4, -2.4, .75), (-2.55, 0, .42), (-2.5, 0, .40), 30)],
 18: [(.30, .62, (1.0, -1.9, 1.9), (1.1, -2.1, 2.0), (.1, -.2, 1.8), (.15, -.2, 1.9), 32)]}
_filme = filme; ICI_ = [0, 0]
def filme(p0, p1, c0, c1, u, foc=50, sec=0, t=0):
    for a, b, *z in ZOOMS.get(ICI_[0], []):
        if a <= ICI_[1] < b: return _filme(*z[:4], (ICI_[1] - a) / (b - a), z[4], min(sec, .015), t)
    _filme(p0, p1, c0, c1, u, foc, sec, t)

def plan(i, u, e, t):
    ICI_[:] = [i, u]; CACHE(AUTO, 1); CACHE(AUTO.children[0], 1); CACHE(SIG, 1)
    if i == 0:                                            # il grandit au milieu de la ville
        k = .38 + .62 * rebond(u, .03, .75); K.taille = T0 * k; K.pose(t, couche="muscle", cache=PLAQ, etire={**MAIGRE, **COURTE}, gueule=.12 + .4 * vite(u, .6, .2), tete=(-.1, -.35)); K.taille = T0
        filme((2.2, -4.6, .45), (2.5, -5.1, .6), (0, 0, 1.95), (0, 0, 2.12), vite(u, .0, .55), 34, .014, t)
    elif i == 1:                                          # les os cassent : il s'écrase
        b = vite(u, .42, .20); K.pose(t, couche="muscle", cache=PLAQ, etire={**MAIGRE, **COURTE}, plat=1 - .42 * b, gueule=.1 + .5 * b, tete=(.35 * b, -.3), penche=(0, .10 * b), marche=0); volent(ECL, e - .42 * DUR[1], (0, -.5, .7), 1.1, 3)
        filme((2.6, -3.4, .5), (2.2, -3.0, .45), (.1, 0, 1.25), (0, 0, 1.0), u, 32, .03 * (b > 0) * (1 - vite(u, .7, .2)), t); marque("crac", (0, -.5, .7))
    elif i == 2:                                          # pattes énormes, il se relève
        g = min(1.03, rebond(u, .30, .35)); q = .62 + .46 * g; K.pose(t, couche="muscle", cache=PLAQ, etire={"arg": (1, q), "ard": (1, q), **COURTE}, plat=.58 + .42 * g, gueule=.15, tete=(.35 - .35 * g, -.35))
        filme((2.0, -2.9, .35), (2.5, -4.5, .5), (0, 0, .8), (0, 0, 1.9), vite(u, .1, .45), 32)
    elif i == 3:                                          # trop lourd : il s'enfonce dans le sol
        b = vite(u, .22, .55); K.pose(t, ou=(0, 0, -.85 * b), couche="muscle", cache=PLAQ, etire=COURTE, marche=0, gueule=.12 + .45 * b, tete=(-.25 * b, -.35), penche=(.05 * S(t * 9) * b, 0))
        filme((2.4, -4.3, .6), (2.1, -3.9, .55), (0, 0, 1.6), (0, 0, 1.15), u, 32, .02 * (.2 < u < .8), t)
    elif i == 4:                                          # larges pieds : il ressort du sable
        g = min(1.04, rebond(u, .25, .40)); K.pose(t, ou=(0, 0, -.85 * (1 - g)), couche="muscle", cache=NU, etire=COURTE, marche=0, gueule=.12, tete=(0, -.35))
        filme((1.9, -3.3, .75), (2.6, -5.0, .6), (0, 0, .7), (0, 0, 1.85), vite(u, .15, .40), 32, .03 * (.40 < u < .55), t); marque("pied", (0, -.4, .15))
    elif i == 5:                                          # sans queue, il bascule en avant
        b = vite(u, .35, .40) ** 1.6; K.pose(t, ou=(-.3, 0, 0), couche="muscle", cache=NU, etire=COURTE, penche=(0, .95 * b), gueule=.15 + .5 * b, tete=(-.4 * b, -.3))
        filme((2.9, -4.7, .6), (2.9, -4.4, .5), (.2, 0, 1.4), (1.3, 0, .9), u, 26, .03 * (u > .72) * (1 - vite(u, .8, .15)), t); marque("boum", (1.7, -.3, .5))
    elif i == 6:                                          # la queue pousse et le redresse
        g = rebond(u, .25, .45); K.pose(t, ou=(-.3 * (1 - g), 0, 0), couche="muscle", cache=NU, etire={"queue": (.10 + .90 * g, .55 + .45 * g)}, penche=(0, .95 * (1 - g)), gueule=.15, tete=(-.4 * (1 - g), -.3), queue=(0, .5 * S(t * 3)))
        filme((-.6, -5.0, .8), (-.2, -5.4, .7), (.75, 0, 1.0), (-.45, 0, 1.35), vite(u, .2, .5), 29)
    elif i == 7:                                          # petit cœur, pas de sang dans la tête : il s'évanouit
        b = vite(u, .45, .35); gonfle(COEUR, C_C, .42 * (1 + .10 * S(t * 7))); K.pose(t, couche="muscle", couches=OUVERT, cache=("plaques", "lueur", "chair", "avg", "artere", "sacs"), marche=0, gueule=.10 + .35 * b, tete=(.75 * b, -.3 - .2 * S(t * 4) * b), cou=(.55 * b, 0), penche=(.06 * S(t * 3) * b, .10 * b))
        filme((1.7, -3.4, 2.0), (2.0, -3.9, 1.9), (.15, 0, 2.05), (.25, 0, 1.95), u, 34)
    elif i == 8:                                          # le cœur devient énorme
        g = rebond(u, .30, .35); gonfle(COEUR, C_C, (.42 + .68 * g) * (1 + .07 * S(t * 9))); K.pose(t, couche="muscle", couches=OUVERT, cache=("plaques", "lueur", "chair", "avg", "artere", "sacs"), marche=0, gueule=.12, tete=(.45 * (1 - g), -.3), cou=(.35 * (1 - g), 0))
        filme((1.0, -3.2, 2.0), (1.25, -2.9, 2.0), (.10, 0, 2.0), (.18, 0, 2.12), u, 36, .012 * (u > .3), t)
    elif i == 9:                                          # le sang monte jusqu'à la tête, il se redresse
        gonfle(COEUR, C_C, 1.08 * (1 + .09 * S(t * 11))); g = vite(u, .15, .4); K.pose(t, couche="muscle", couches=OUVERT, cache=("plaques", "lueur", "chair", "avg", "sacs"), marche=0, gueule=.10 + .45 * vite(u, .65, .15), tete=(-.25 * g, -.45))
        filme((1.3, -2.9, 1.9), (1.9, -3.3, 2.7), (.15, 0, 2.0), (.45, 0, 2.75), vite(u, .05, .75), 36)
    elif i == 10:                                         # il étouffe
        gonfle(COEUR, C_C, 1.0 + .07 * S(t * 9)); [gonfle(o, c, .42 + .05 * S(t * 11)) for o, c in zip(SACS, SAC)]; K.pose(t, couche="muscle", couches=OUVERT, cache=("plaques", "lueur", "chair", "avg"), marche=0, gueule=.40 + .22 * S(t * 11), tete=(-.45 + .12 * S(t * 5), -.45), cou=(-.15, .12 * S(t * 4)), respire=3)
        filme((2.3, -4.0, 1.5), (1.9, -3.2, 2.2), (.05, 0, 1.9), (.25, 0, 2.3), u, 32, .008, t)
    elif i == 11:                                         # les sacs d'air se gonflent l'un après l'autre
        gonfle(COEUR, C_C, .95 + .06 * S(t * 9)); [gonfle(o, c, .42 + .60 * rebond(u, .22 + .13 * k, .30) + .06 * S(t * 3 + k)) for k, (o, c) in enumerate(zip(SACS, SAC))]; K.pose(t, couche="muscle", couches=OUVERT, cache=("plaques", "lueur", "chair", "avg"), marche=0, gueule=.25, tete=(-.15, -.35), respire=2)
        filme((.7, -3.2, 1.6), (1.5, -4.0, 1.7), (0, 0, 1.6), (.1, 0, 1.85), u, 32)
    elif i == 12:                                          # il chauffe : il halète, le corps tremble
        K.pose(t, couche="muscle", cache=NU, gueule=.35 + .20 * S(t * 16), tete=(-.12, -.55), respire=2.5, cou=(0, -.25), marche=0); filme((2.1, -3.2, 1.7), (1.5, -2.3, 2.6), (.1, 0, 2.0), (.55, 0, 3.0), u, 32, .010, t)
    elif i == 13:                                          # les plaques sortent du dos et s'allument
        n = vite(u, .22, .10) > .5; l = u > .55; K.pose(t, couche="muscle", cache=FINI if l else ("lueur",) + FINI if n else NU, gueule=.1, tete=(0, -.3), marche=0)
        filme((-2.6, -4.2, 2.2), (-1.8, -4.9, 1.2), (-.4, 0, 1.6), (-.2, 0, 1.6), u, 30, .02 * (u > .22) * (u < .34), t); marque("dos", (-.75, -.3, 2.2))
    elif i == 14:                                         # le signal nerveux rampe le long du dos
        K.pose(t, couche="muscle", cache=FINI, marche=0, gueule=.1, tete=(0, -.3)); signal(.02 + .55 * u); filme((-1.6, -4.6, 1.3), (-1.0, -5.0, 1.5), (-1.0, 0, 1.2), (-.75, 0, 1.5), u, 24)
    elif i == 15:                                         # une voiture roule sur la queue, il ne réagit qu'à la fin
        a = vite(u, .84, .06); x = K.point("queue3")
        K.pose(t, couche="muscle", cache=FINI, marche=0, gueule=.08 + .62 * a, tete=(-.45 * a, -.3 + .5 * a), cou=(-.25 * a, 0)); q = K.point("queue3", .7); r = min(1, u / .30); auto(q.x, q.y - 2.2 * (1 - r) ** 1.0 - .12 * (r >= 1), .22 * vite(r, .75, .25), (.18 * vite(r, .7, .3), 0, 1.57)); signal((u - .32) / .52)
        filme((-1.1, -5.6, 1.1), (-.9, -5.4, 1.4), (-1.0, 0, 1.15), (-.95, 0, 1.4), u, 24); marque("queue", (q.x, q.y - .2, .35))
        if u > .82: filme((2.1, -2.6, 2.5), (1.8, -2.2, 2.6), (.5, -.1, 2.75), (.5, -.1, 2.85), (u - .82) / .18, 32, .03, t)      # gros plan : ça y est, il a mal
    elif i == 16:                                         # réflexe : la queue claque toute seule, la voiture s'envole
        c = vite(u, .30, .12) * (1 - vite(u, .55, .25)); K.pose(t, couche="muscle", cache=FINI, marche=0, gueule=.1, tete=(0, -.3 - .4 * vite(u, .6, .2)), queue=(0, 1.1 * c)); v = max(0, u - .42) * DUR[16]
        auto(-2.0 + 1.5 * v, -1.35 + .2 * v, max(0, 5.4 * v - 3.0 * v * v), (v * 5, v * 7, 1.2 + v * 3)); filme((-.6, -5.9, 1.3), (-.4, -5.9, 1.6), (-.9, 0, 1.3), (-.8, 0, 1.6), u, 27, .04 * (.42 < u < .6), t); marque("coup", (-2.0, -1.35, .3))
    elif i == 17:                                         # sans peau, il sèche au soleil
        b = vite(u, .15, .7); K.pose(t, couche="muscle", cache=FINI, marche=0, gueule=.30 + .14 * S(t * 12), tete=(.40 * b, -.4), cou=(.45 * b, 0), penche=(0, .08 * b), respire=3)
        filme((2.4, -3.9, .7), (1.8, -3.0, 1.0), (.1, 0, 1.75), (.45, 0, 2.0), u, 32, .006, t)
    elif i == 18:                                         # les écailles arrivent
        f = u > .40; K.pose(t, couche="peau" if f else "muscle", cache=FINI, marche=0, gueule=.10 + .35 * vite(u, .5, .2), tete=(.3 - .45 * vite(u, .42, .25), -.4), cou=(.25 * (1 - vite(u, .42, .25)), 0))
        filme((1.6, -2.9, 1.3), (2.6, -4.7, .7), (.1, 0, 1.6), (0, 0, 1.75), vite(u, .30, .6), 31, .03 * (.40 < u < .55), t)
    elif i == 19:                                          # le vrai monstre lève la patte et écrase une voiture
        auto(.30, -.42); lev = vite(u, .10, .28) * (1 - vite(u, .56, .07) ** 2); b = u > .61; AUTO.scale = (1.12, 1.12, .16) if b else (1, 1, 1); AUTO.rotation_euler = (0, 0, .5 + (.12 if b else 0))
        K.pose(t, couche="peau", cache=FINI, marche=0, plie={"arg": (-1.0 * lev, 0)}, penche=(0, -.05 * lev), gueule=.12 + .3 * b, tete=(.25, -.4), cou=(.1, -.2)); volent(DTS, (u - .61) * DUR[19], (.35, -.45, .15), .8, 5)
        filme((2.3, -3.6, .32), (1.9, -3.1, .26), (.1, -.1, 1.05), (.15, -.2, .75), u, 28, .055 * b * (1 - vite(u, .70, .2)), t); marque("crash", (.35, -.5, .25))
    else:                                                 # gros plan : il se tourne vers nous, rugit, puis fonce sur la caméra
        r_ = vite(u, .38, .10); fin = vite(u, .80, .20) ** 2; K.pose(t, ou=(.55 * fin, -.45 * fin, 0), couche="peau", cache=FINI, marche=0, gueule=.08 + .62 * r_ + .05 * S(t * 40) * r_, tete=(-.12 * r_ + .1, -.55), cou=(.12 + .25 * fin, -.45), respire=1.5)
        filme((2.5, -2.5, 2.35), (1.9, -1.9, 2.55), (.55, -.15, 2.70), (.68, -.25, 2.62), vite(u, 0, .75), 38, .022 * r_, t)

lancer(plan)
