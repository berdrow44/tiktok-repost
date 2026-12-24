"""MODÈLE DE SCÈNE AVEC UNE CRÉATURE DE LA BIBLIOTHÈQUE : on construit un lézard géant, un problème, une solution, un problème…"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); os.environ["EPISODE"] = ICI; sys.path.insert(0, os.path.dirname(os.path.dirname(ICI)))
from moteur import *; from animaux import *

decor("ville"); K = Animal("kaiju", 1.35); T0 = K.taille; PLAQ = ("plaques", "lueur"); MAIGRE = {"arg": (1, .62), "ard": (1, .62)}; COURTE = {"queue": (.10, .55)}

AUTO = joint("auto", [ell((0, 0, .10), (.27, .125, .075)), ell((-.03, 0, .185), (.15, .105, .075))], uni((.80, .60, .04), .25, 0, .8)); joint("auto_r", [ell((x, y, .055), (.055, .028, .055)) for x in (-.16, .16) for y in (-.11, .11)], NOIR, AUTO); AUTO.location = (.30, -.42, 0)

def plan(i, u, e, t):
    CACHE(AUTO, 1); CACHE(AUTO.children[0], i != 7)
    if i == 0:                                            # il grandit au milieu de la ville
        k = .22 + .78 * rebond(u, .30, .55); K.taille = T0 * k; K.pose(t, couche="muscle", cache=PLAQ, etire={**MAIGRE, **COURTE}, gueule=.12 + .4 * vite(u, .6, .2), tete=(-.1, -.35)); K.taille = T0
        filme((1.7, -3.6, .5), (2.3, -5.2, .6), (0, 0, .5), (0, 0, 1.75), vite(u, .25, .5), 30, .012 * (u > .3), t)
    elif i == 1:                                          # les os cassent : il s'écrase
        b = vite(u, .42, .20); K.pose(t, couche="muscle", cache=PLAQ, etire={**MAIGRE, **COURTE}, plat=1 - .42 * b, gueule=.1 + .5 * b, tete=(.35 * b, -.3), penche=(0, .10 * b), marche=0); volent(ECL, e - .42 * DUR[1], (0, -.5, .7), 1.1, 3)
        filme((2.6, -3.4, .5), (2.2, -3.0, .45), (.1, 0, 1.0), (0, 0, .8), u, 30, .03 * (b > 0) * (1 - vite(u, .7, .2)), t); marque("crac", (0, -.5, .7))
    elif i == 2:                                          # pattes énormes, il se relève
        g = rebond(u, .30, .35); q = .62 + .46 * g; K.pose(t, couche="muscle", cache=PLAQ, etire={"arg": (1, q), "ard": (1, q), **COURTE}, plat=.58 + .42 * g, gueule=.15, tete=(.35 - .35 * g, -.35))
        filme((2.0, -2.9, .35), (2.5, -4.6, .5), (0, 0, .6), (0, 0, 1.5), u, 30)
    elif i == 3:                                          # sans queue, il bascule en avant
        b = vite(u, .35, .40) ** 1.6; K.pose(t, ou=(-.3, 0, 0), couche="muscle", cache=PLAQ, etire=COURTE, penche=(0, .95 * b), gueule=.15 + .5 * b, tete=(-.4 * b, -.3))
        filme((2.9, -4.7, .6), (2.9, -4.4, .5), (.2, 0, 1.6), (1.15, 0, 1.0), u, 26, .03 * (u > .72) * (1 - vite(u, .8, .15)), t); marque("boum", (1.7, -.3, .5))
    elif i == 4:                                          # la queue pousse et le redresse
        g = rebond(u, .25, .45); K.pose(t, ou=(-.3 * (1 - g), 0, 0), couche="muscle", cache=PLAQ, etire={"queue": (.10 + .90 * g, .55 + .45 * g)}, penche=(0, .95 * (1 - g)), gueule=.15, tete=(-.4 * (1 - g), -.3), queue=(0, .5 * S(t * 3)))
        filme((-.6, -5.0, .8), (-.2, -5.4, .7), (.75, 0, 1.0), (-.4, 0, 1.4), vite(u, .2, .5), 27)
    elif i == 5:                                          # il chauffe : il halète, le corps tremble
        K.pose(t, couche="muscle", cache=PLAQ, gueule=.35 + .20 * S(t * 16), tete=(-.12, -.55), respire=2.5, cou=(0, -.25), marche=0); filme((2.1, -3.2, 1.7), (1.5, -2.3, 2.6), (.1, 0, 2.0), (.55, 0, 3.0), u, 32, .010, t)
    elif i == 6:                                          # les plaques sortent du dos et s'allument
        n = vite(u, .22, .10) > .5; l = u > .55; K.pose(t, couche="muscle", cache=() if l else ("lueur",) if n else PLAQ, gueule=.1, tete=(0, -.3), marche=0)
        filme((-2.6, -4.2, 2.2), (-1.8, -4.9, 1.2), (-.4, 0, 1.6), (-.2, 0, 1.6), u, 30, .02 * (u > .22) * (u < .34), t); marque("dos", (-.75, -.3, 2.2))
    elif i == 7:                                          # le vrai monstre lève la patte et écrase une voiture
        CACHE(AUTO, 0); f = u > .26; lev = vite(u, .10, .28) * (1 - vite(u, .56, .07) ** 2); b = u > .61; AUTO.scale = (1.12, 1.12, .16) if b else (1, 1, 1); AUTO.rotation_euler = (0, 0, .5 + (.12 if b else 0))
        K.pose(t, couche="peau" if f else "muscle", marche=0, plie={"arg": (-1.0 * lev, 0)}, penche=(0, -.05 * lev), gueule=.12 + .3 * b, tete=(.25, -.4), cou=(.1, -.2)); volent(DTS, (u - .61) * DUR[7], (.35, -.45, .15), .8, 5)
        filme((2.3, -3.6, .32), (1.9, -3.1, .26), (.1, -.1, 1.05), (.15, -.2, .75), u, 28, .055 * b * (1 - vite(u, .70, .2)), t); marque("crash", (.35, -.5, .25))
    else:                                                 # gros plan : il se tourne vers nous, rugit, puis fonce sur la caméra
        r_ = vite(u, .38, .10); fin = vite(u, .80, .20) ** 2; K.pose(t, ou=(.55 * fin, -.45 * fin, 0), couche="peau", marche=0, gueule=.08 + .62 * r_ + .05 * S(t * 40) * r_, tete=(-.12 * r_ + .1, -.55), cou=(.12 + .25 * fin, -.45), respire=1.5)
        filme((2.5, -2.5, 2.35), (1.9, -1.9, 2.55), (.55, -.15, 2.75), (.68, -.25, 2.95), vite(u, 0, .75), 38, .022 * r_, t)

lancer(plan)
