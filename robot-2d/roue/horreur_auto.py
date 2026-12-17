"""Moteur GÉNÉRIQUE des Shorts « Roues horreur » : un épisode décrit en JSON -> short.mp4.
Usage : python horreur_auto.py <episode.json> <dossier_sortie>

Le JSON (voir episodes/exemple.json) :
{
  "tueur": "scp096", "sauveur": "michael", "gagnant": "tueur" | "sauveur", "episode": 3,
  "scenes": [ {"type": "<type>", "texte": "[émotion] phrase…"}, ... ],
  "choix": {"A": ["PLONGER", "eau"], "B": ["SON ARME", "ic:michael"], "texte": "[tendu] A : … B : …"},
  "cta": "[sombre] Choisis en commentaire…",
  "titre": "…", "description": "…"
}
Types de scènes disponibles (dans l'ordre conseillé) :
  ambiance, indice, pov (1re personne, lampe torche), apparition_tueur, approche, pov_retourne (tu te retournes : il est là), jumpscare_tueur, arrivee_sauveur, face_a_face, combat, se_tourne
(la scène « choix » est ajoutée automatiquement à la fin avec choix.texte).
Icônes de choix : "eau", "cave", "barre", "porte", "voiture", "lampe", "course", ou "ic:<cle_creature>".
"""
import os, sys, io, json, math, random, functools, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(os.path.dirname(ICI), "ville"))
sys.path.insert(0, ICI)
import resvg_py
import episode as E
import creatures as C
import horreur as HZ
import histoire as HI
import pantins_horreur as PH
import combat_scenes as CS
import horreur_scenes as HS
import scenes as SC
from voix import tts, duree

W, H, FPS, SR = E.W, E.H, E.FPS, E.SR
JAUNE = E.JAUNE
L, ease, mettre, cam = SC.lerp, SC.ease, CS.mettre, CS.cam
LIB = os.path.join(ICI, "sons_lib")
if not os.path.isdir(LIB):
    LIB = os.path.join(os.path.dirname(os.path.dirname(ICI)), "Bibliothèque animations 2D", "sfx_youtube")
RW2, CY1, CY2, SP1, SP2 = 700, 560, 1400, 3.0, 3.8
VBW = "-650 -1050 1300 1700"
ECH = .55
TX, TP = 540, HS.TP
XT, XS = 210, 880          # places du tueur / du sauveur

# créatures utilisables par le moteur (pantins humanoïdes)
TUEURS_OK = [k for k in HZ.TOUS_TUEURS if k in PH.SPECS]
SAUVEURS_OK = [k for k in HZ.SAUVEURS if k in PH.SPECS]
TOUTES = {**HZ.TOUS_TUEURS, **HZ.SAUVEURS}


# ------------------------------------------------------------------ pantins
@functools.lru_cache(maxsize=600)
def _crea(cle, pose, z=1.0):
    s = PH.svg(PH.creature_svg(cle, dict(pose)), VBW, int(1300 * ECH * z), int(1700 * ECH * z))
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s)))).convert("RGBA")


def _hy(cle):
    s = PH.SPECS[cle]
    return 2 * 165 * s.get("k", 1) * s.get("jambes", 1) + 40


def tete_box(cle):
    """position (x, y) de la tête dans la boîte du pantin (unités de la boîte)."""
    s = PH.SPECS[cle]
    th = 300 * s.get("k", 1) * s.get("torse", 1)
    return 660, 1050 - th - s.get("cou", 50) - 110 * s.get("tz", 1.2)


def poser(w, cle, x, pose, rot=0, dy=0, alpha=1.0):
    im = _crea(cle, CS.q(pose, 4))
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        mettre(w, im, x - im.width / 2, TP - _hy(cle) * ECH - im.height / 2 + dy)
    else:
        mettre(w, im, x - 650 * ECH, TP - (1050 + _hy(cle)) * ECH + dy)


def tete_monde(cle, x):
    hx, hy = tete_box(cle)
    return x + (hx - 650) * ECH, TP - (1050 + _hy(cle)) * ECH + hy * ECH


def gros_plan(cle, pose, t, z=3.0, fond=(6, 4, 4)):
    fr = Image.new("RGBA", (W, H), fond + (255,))
    im = _crea(cle, CS.q(pose, 6), round(z, 1))
    hx, hy = tete_box(cle)
    mettre(fr, im, W / 2 - hx * ECH * z, H * .45 - hy * ECH * z)
    return fr


def tremble(t, k=3):
    return random.Random(int(t * 30)).uniform(-k, k)


def marche(t, avance, g=0):
    tq = math.floor(t * 6) / 6
    a = math.sin(tq * 7 + g) * 28 if avance else 0
    tr = tremble(t + g)
    return dict(thF=a, shinF=-abs(a) * .9 - 5, thB=-a * .8, shinB=-abs(a) * .6 - 10,
                shF=-a * .6 + 15 + tr, elF=-25, shB=a * .5, elB=-20, jaw=8, body=8 + tr / 2)


def repos(t, g=0, jaw=8):
    tr = tremble(t + g)
    return dict(shF=15 + tr, elF=-30, shB=-10, elB=-20, jaw=jaw, body=6 + tr / 2, head=tr)


def attaque(t, g=0):
    return dict(shF=random.Random(int(t * 6) + g).choice([60, 110, 150]), elF=-40, shB=40, elB=-30, thF=30, shinF=-30, thB=-20, jaw=30,
                body=random.Random(int(t * 6) + g + 1).choice([-12, 0, 10]))


# ------------------------------------------------------------------ une image d'une scène
def scene(ep, typ, e, d, t, etat):
    """etat : dict persistant entre les scènes (positions finales, perdant éjecté…)."""
    u = e / max(.1, d)
    T, S, gagnant = ep["tueur"], ep["sauveur"], ep.get("gagnant", "tueur")
    G, P = (T, S) if gagnant == "tueur" else (S, T)
    shake, flash, dark, rouge = 0, 0, 0.0, 0.0
    tueur = sauveur = None        # (x, pose, rot, dy, alpha)
    toi = dict(x=TX, pose={}, emo="calme", reg=0)
    if typ == "ambiance":
        toi.update(x=L(200, TX, min(1, u * 1.1)), pose=SC.pose_marche(t, 5), emo="calme" if u < .6 else "inquiet", reg=0 if u < .6 else -1)
        dark = HS.scintille(t, .05)
    elif typ == "indice":
        toi.update(emo="inquiet" if u < .5 else "peur", reg=-1)
        tueur = (XT - 60, repos(t), 0, 0, .25 + .15 * math.sin(t * 3))
        dark = HS.scintille(t, .15)
    elif typ == "apparition_tueur":
        p = repos(t, jaw=4)
        p["head"] = 0 if u < .5 else 95 + tremble(t)
        tueur = (XT, p, 0, 0, 1)
        toi.update(emo="peur", reg=-1, pose=dict(bg=-20, bd=20))
        dark = HS.scintille(t, .1)
    elif typ == "approche":
        x0 = etat.get("xt", XT)
        av = int(e * 1.4) % 2 == 0
        x = x0 + min(150, e * 60) if av else x0 + min(150, e * 60)
        p = marche(t, av)
        if not av:
            p["head"] = -60 + tremble(t)
        tueur = (x, p, 0, 0, 1)
        etat["xt_fin"] = x
        toi.update(emo="terreur", reg=-1, pose=dict(bg=-25, bd=25))
    elif typ == "jumpscare_tueur":
        pass
    elif typ == "arrivee_sauveur":
        xt = etat.get("xt_fin", XT)
        tueur = (xt, repos(t), 0, 0, 1)
        if u < .3:
            f = u / .3
            sauveur = (XS, dict(shF=160, elF=-20, shB=-160, thF=-30, thB=30, jaw=20), 0, L(-1500, 0, f * f), 1)
        else:
            sauveur = (XS, dict(shF=40, elF=-60, shB=-30, elB=-40, thF=40, shinF=-50, thB=-30, jaw=25), 0, 0, 1)
            if u < .4:
                shake = 22
        toi.update(emo="terreur", reg=1, pose=dict(bg=150, bd=-150))
    elif typ == "face_a_face":
        tueur = (etat.get("xt_fin", XT), repos(t, 1, 20), 0, 0, 1)
        sauveur = (XS, repos(t, 5, 20), 0, 0, 1)
        toi.update(emo="terreur", reg=1 if int(t * 1.6) % 2 else -1, pose=dict(bg=-30, bd=30))
        dark = HS.scintille(t, .1)
        rouge = .25
    elif typ == "combat":
        xt = etat.get("xt_fin", XT)
        toi.update(emo="terreur", reg=-1, pose=dict(bg=150, bd=-150))
        xg0, xp0 = (xt, XS) if G == T else (XS, xt)
        if u < .3:
            f = ease(u / .3)
            xm = (xt + XS) / 2
            tueur = (L(xt, xm - 70, f), attaque(t, 1), 0, -200 * math.sin(f * math.pi), 1)
            sauveur = (L(XS, xm + 70, f), attaque(t, 2), 0, -200 * math.sin(f * math.pi), 1)
            shake = 4
        elif u < .65:
            xm = (xt + XS) / 2
            tueur = (xm - 70 + tremble(t, 12), attaque(t, 1), tremble(t, 8), 0, 1)
            sauveur = (xm + 70 + tremble(t, 12), attaque(t, 2), tremble(t, 8), 0, 1)
            shake, rouge = 16, .5
            flash = .5 if int(t * 5) % 3 == 0 else 0
        else:
            f = (u - .65) / .35
            xm = (xt + XS) / 2
            gx = xm - 70 if G == T else xm + 70
            px = xm + 70 if G == T else xm - 70
            sens = 1 if G == T else -1             # le perdant est éjecté vers la mer (côté opposé)
            gp = dict(shF=150, elF=-20, shB=60, jaw=30, body=-10 * sens)
            pp = dict(shF=160, shB=-160, thF=40, thB=-40, jaw=30)
            pr = (px + sens * 900 * f, pp, -sens * 500 * f, -700 * math.sin(f * math.pi * .8), 1)
            gw = (gx, gp, 0, 0, 1)
            tueur, sauveur = (gw, pr) if G == T else (pr, gw)
            shake = 14 * (1 - f)
            etat["xg"] = gx
    elif typ == "se_tourne":
        gx = etat.get("xg", (TX - 250) if G == T else (TX + 300))
        p = repos(t, 3, 12 + 10 * math.sin(t * 4))
        p["head"] = L(0, 40, ease(u / .5)) if u < .7 else 120 + tremble(t, 5)
        w_ = (gx, p, 0, 0, 1)
        tueur, sauveur = (w_, None) if G == T else (None, w_)
        toi.update(emo="terreur", reg=-1 if gx < TX else 1, pose=dict(bg=-30, bd=30))
        dark = HS.scintille(t, .15)
        rouge = .35
    elif typ in ("pov", "pov_retourne"):
        p = repos(t, 2, 6 if u < .7 else 30)
        p["head"] = tremble(t, 4) + (100 if typ == "pov" and .5 < u < .7 else 0)
        tueur = (etat.get("xt_fin", XT + 150), p, 0, 0, 1)
    elif typ == "choix":
        gx = etat.get("xg", (TX - 250) if G == T else (TX + 300))
        w_ = (gx, repos(t, 3, 10 + 8 * math.sin(t * 4)), 0, 0, 1)
        tueur, sauveur = (w_, None) if G == T else (None, w_)
        toi.update(emo="terreur", reg=1 if int(t * 1.2) % 2 else -1, pose=dict(bg=-30, bd=30))
        rouge = .35

    # ---------- monde
    w = CS.ciel().copy()
    w.alpha_composite(CS.mer())
    CS.vagues(w, t, .2)
    mettre(w, CS.bateau(), 700, CS.MER - 110)
    w.alpha_composite(CS.quai())
    dr = ImageDraw.Draw(w)
    dr.rectangle([960, 840, 975, CS.QUAI + 10], fill=(18, 18, 22))
    if dark < .5:
        dr.ellipse([900, 825, 1040, 855], fill=(255, 230, 170, 220))
        lum = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lum).polygon([(905, 845), (1035, 845), (1180, 1900), (720, 1900)], fill=(255, 230, 170, 30))
        w.alpha_composite(lum)
    if etat.get("relique") and typ in ("se_tourne", "choix"):
        mettre(w, _relique(etat["relique"]), etat.get("xg", TX) + (260 if etat.get("xg", TX) < TX else -400), TP - 80)
    for (cle, v) in ((T, tueur), (S, sauveur)):
        if v:
            poser(w, cle, v[0], v[1], v[2], v[3], v[4])
    if typ not in ("jumpscare_tueur", "pov", "pov_retourne"):
        CS.toi(w, toi["x"], TP, 380, toi["pose"], toi["emo"], toi["reg"])
    bf = HS.brouillard()
    mettre(w, bf, -((t * 25) % W), CS.MER - 380)
    mettre(w, bf, -((t * 40 + 500) % W), CS.QUAI - 200)

    # ---------- plans
    face = (toi["x"], TP - 300)
    if typ == "ambiance":
        fr = cam(w, L(1.0, 1.06, u / .5), 540, L(650, 960, ease(u / .5))) if u < .5 else cam(w, L(1.6, 1.8, (u - .5) / .5), toi["x"] + 60, 1240)
    elif typ == "indice":
        fr = HS.CS.gp_toi(t, toi["emo"], -1, w, L(1.0, 1.1, u / .4)) if u < .4 else cam(w, L(1.3, 1.6, (u - .4) / .6), XT + 80, 1150)
    elif typ == "apparition_tueur":
        hx, hy = tete_monde(T, XT)
        if u < .4:
            fr = cam(w, L(1.0, 1.2, u / .4), 400, 1000)
        elif u < .8:
            fr = cam(w, 2.4, hx, hy)
            if u < .5:
                shake = 4
        else:
            fr = HS.CS.gp_toi(t, "peur", -1, w, 1.1)
    elif typ == "approche":
        fr = cam(w, L(1.1, 1.35, u), (tueur[0] + toi["x"]) / 2, 1150) if u < .55 else HS.CS.gp_toi(t, "terreur", -1, w, L(1.05, 1.2, (u - .55) / .45))
        shake = 2
    elif typ == "jumpscare_tueur":
        p = attaque(t, 1)
        p.update(jaw=30, head=tremble(t, 6))
        fr = gros_plan(T, p, t, L(2.6, 3.0, u))
        shake = 20 * max(0, 1 - u * 2.5)
        flash = max(0, 1 - e / .08)
    elif typ == "arrivee_sauveur":
        if u < .4:
            fr = cam(w, 1.05, 620, 980)
            if u < .3:
                CS.lignes_vitesse(fr, t, 24, vert=True)
        elif u < .75:
            p = dict(jaw=25, head=tremble(t, 4))
            fr = gros_plan(S, p, t, L(2.2, 2.5, (u - .4) / .35), (4, 6, 10))
            if u < .45:
                flash = .7
        else:
            fr = cam(w, L(1.0, 1.1, (u - .75) / .25), 540, 1000)
    elif typ == "face_a_face":
        if u < .33:
            fr = gros_plan(T, repos(t, 1, 22), t, 2.3)
        elif u < .66:
            fr = gros_plan(S, repos(t, 5, 22), t, 2.3, (4, 6, 10))
        else:
            fr = cam(w, L(1.0, 1.4, ease((u - .66) / .34)), L(540, face[0], (u - .66) / .34), L(1000, face[1] + 60, (u - .66) / .34))
    elif typ == "combat":
        if u < .3:
            fr = cam(w, 1.1, 560, 1000)
            CS.lignes_vitesse(fr, t, 18)
        elif u < .65:
            fr = cam(w, 1.8, (etat.get("xt_fin", XT) + XS) / 2, 1100)
        else:
            fr = cam(w, L(1.15, 1.0, (u - .65) / .35), 540, 980)
    elif typ == "se_tourne":
        gx = etat.get("xg", TX)
        hx, hy = tete_monde(G, gx)
        if u < .5:
            fr = cam(w, L(1.4, 1.9, u / .5), hx, hy + 80)
        elif u < .8:
            fr = HS.CS.gp_toi(t, "terreur", -1, w, L(1.05, 1.2, (u - .5) / .3))
            shake = 3
        else:
            p = repos(t, 3, 30)
            p["head"] = tremble(t, 6)
            fr = gros_plan(G, p, t, L(2.8, 3.2, (u - .8) / .2))
            flash = max(0, 1 - (u - .8) / .05)
            shake = 16
    elif typ in ("pov", "pov_retourne"):
        fr, shake, flash = vue_pov(w, typ, u, e, t, tete_monde(T, tueur[0]))
        dark = 0
    else:  # choix
        fr = cam(w, L(1.0, 1.3, ease(u)), L(540, face[0], u), L(1000, face[1] + 120, u))
        shake = 2
    fr = HS.horreur(fr, t, dark, rouge)
    fr = camera_fx(fr, typ, e, u, t)
    if flash:
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), max(0, min(1, flash)) * .8)
    return fr, shake


# ------------------------------------------------------------------ caméra « à l'épaule » + première personne
def lisse(t, f, g=0):
    """bruit doux (somme de sinus) : caméra tenue à la main."""
    return math.sin(t * f + g) * .6 + math.sin(t * f * 2.3 + g * 1.7) * .3 + math.sin(t * f * 5.1 + g * .3) * .1


TENSION = {"approche": 2.5, "face_a_face": 4, "se_tourne": 3, "indice": 1.5, "apparition_tueur": 2, "choix": 1.5, "pov": 0, "pov_retourne": 0}


def camera_fx(fr, typ, e, u, t):
    """caméra à l'épaule (toujours), plan penché dans la tension, panoramique filé à chaque début de plan."""
    k = 1.0 + (2.5 if typ in ("combat", "arrivee_sauveur") else 0)
    dx, dy = lisse(t, 1.3) * 9 * k, lisse(t, 1.1, 2) * 7 * k
    ang_ = TENSION.get(typ, 0) * (1 if int(t / 3) % 2 else -1) + lisse(t, .7, 5) * .8
    fr = fr.rotate(ang_, resample=Image.BICUBIC, center=(W / 2 - dx, H / 2 - dy), translate=(dx, dy))
    fr = fr.resize((int(W * 1.06), int(H * 1.06))).crop((int(W * .03), int(H * .03), int(W * .03) + W, int(H * .03) + H))
    if e < .14 and typ not in ("jumpscare_tueur",):          # panoramique filé : flou de mouvement horizontal
        f = 1 - e / .14
        dec = int(140 * f)
        acc = np.zeros((H, W, 3), np.float32)
        base = np.asarray(fr.convert("RGB"), np.float32)
        n = 6
        for i in range(n):
            acc += np.roll(base, int(dec * (i / (n - 1) - .5)) + int(-300 * f * f), axis=1)
        fr = Image.fromarray((acc / n).astype(np.uint8)).convert("RGBA")
    return fr


@functools.lru_cache(maxsize=1)
def _mains():
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 700" width="1080" height="700">'
         '<path d="M330,700 L420,420 Q440,380 500,380 L560,380 Q600,390 590,440 L540,700 Z" fill="#c69a74" stroke="#0a0a0a" stroke-width="10"/>'
         '<rect x="440" y="250" width="110" height="230" rx="20" fill="#2a2a30" stroke="#0a0a0a" stroke-width="10"/>'
         '<path d="M425,250 L565,250 L585,180 L405,180 Z" fill="#3a3a44" stroke="#0a0a0a" stroke-width="10"/>'
         '<ellipse cx="495" cy="180" rx="88" ry="18" fill="#fff6c8"/>'
         '<path d="M420,470 Q470,440 520,470 M425,520 Q475,490 525,520" stroke="#8a6448" stroke-width="10" fill="none"/>'
         '<path d="M700,700 L760,520 Q790,470 840,500 L880,560 L860,700 Z" fill="#c69a74" stroke="#0a0a0a" stroke-width="10"/>'
         '<path d="M150,700 Q170,600 320,610 L330,700 Z M860,700 Q880,610 1000,620 L1080,700 Z" fill="#7a1c1c" stroke="#0a0a0a" stroke-width="10"/>'
         '</svg>')
    return E.png(s)


def vue_pov(w, typ, u, e, t, tete):
    """première personne : lampe torche, le faisceau cherche… et trouve le monstre."""
    hx, hy = tete
    flash = 0
    if typ == "pov":            # le faisceau balaie, trouve le monstre, la lampe grésille, il est plus près
        if u < .45:
            bx = L(150, hx - 120, ease(u / .45)) + lisse(t, 3) * 30
            z, cx = 1.5, L(350, hx, ease(u / .45))
        elif u < .7:
            bx, z, cx = hx + lisse(t, 9) * 12, 1.7, hx
        else:
            bx, z, cx = hx + lisse(t, 14) * 20, 2.6, hx
        by = hy + 120 + lisse(t, 2.5, 1) * 25
        coupe = .55 < u < .68 and int(t * 18) % 3 == 0          # grésillement
        if 0 < u - .7 < .03:
            flash = 1
    else:                        # pov_retourne : on se retourne d'un coup, il est juste là
        f = min(1, u / .3)
        cx = L(hx - 700, hx, ease(f))
        z = L(1.6, 2.8, ease(min(1, u / .5)))
        bx, by = cx + lisse(t, 4) * 20, hy + 100
        coupe = False
        if 0 < u - .3 < .03:
            flash = 1
    cy = hy + 120
    fr = cam(w, z, cx, cy)
    # masque du faisceau
    mx = (bx - cx) * z + W / 2
    my = (by - cy) * z + H / 2
    m = Image.new("L", (W // 4, H // 4), 0)
    r = 210 * min(z, 2.2) / 4
    ImageDraw.Draw(m).ellipse([mx / 4 - r, my / 4 - r * 1.1, mx / 4 + r, my / 4 + r * 1.1], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14)).resize((W, H))
    if coupe:
        m = m.point(lambda v: v // 8)
    noir = Image.new("RGBA", (W, H), (2, 2, 6, 255))
    fr = Image.composite(fr, Image.blend(noir, fr, .08), m)
    # mains + lampe, qui suivent le faisceau et respirent
    mains = _mains()
    ox = (mx - W / 2) * .25 + lisse(t, 2.2) * 14
    oy = H - mains.height + 60 + lisse(t, 1.6, 3) * 18 + (40 if typ == "pov_retourne" and u < .3 else 0)
    fr.alpha_composite(mains, (int(ox), int(oy)))
    return fr, (10 if flash else 0), flash


@functools.lru_cache(maxsize=4)
def _relique(cle):
    return E.icone(TOUTES[cle][2], 150).rotate(-20, resample=Image.BICUBIC, expand=True)


# ------------------------------------------------------------------ icônes de choix
_ic0 = HI._icone_choix
ICONES = {
    "eau": "".join(f'<path d="M10,{90 + i * 50} q30,-26 60,0 t60,0 t60,0 t60,0" stroke="#5ab0ff" stroke-width="16" fill="none" stroke-linecap="round"/>' for i in range(3)),
    "barre": '<rect x="30" y="115" width="200" height="30" rx="12" fill="#9aa0aa" stroke="#05060c" stroke-width="8" transform="rotate(-35 130 130)"/>',
    "porte": '<rect x="60" y="20" width="140" height="220" fill="#3a2a1a" stroke="#05060c" stroke-width="8"/><circle cx="175" cy="135" r="10" fill="#f2d24a"/>',
    "voiture": '<path d="M20,170 L50,100 L200,100 L240,170 L240,210 L20,210 Z" fill="#2a6fd0" stroke="#05060c" stroke-width="8"/><circle cx="70" cy="210" r="26" fill="#15161c"/><circle cx="190" cy="210" r="26" fill="#15161c"/>',
    "lampe": '<rect x="100" y="140" width="60" height="100" fill="#444" stroke="#05060c" stroke-width="8"/><path d="M60,140 L200,140 L160,40 L100,40 Z" fill="#ffe27a" stroke="#05060c" stroke-width="8"/>',
    "course": '<circle cx="150" cy="50" r="26" fill="#f2c9a0" stroke="#05060c" stroke-width="6"/><path d="M140,80 L110,160 L60,220 M110,160 L170,220 M130,110 L80,120 M130,110 L200,90" stroke="#c4302b" stroke-width="18" fill="none" stroke-linecap="round"/>',
}


def _icone(kind, s=260):
    if kind.startswith("ic:"):
        return E.icone(TOUTES[kind[3:]][2], s)
    if kind in ICONES:
        return E.png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260" width="{s}" height="{s}">{ICONES[kind]}</svg>')
    return _ic0(kind, s)


HI._icone_choix = _icone


# ------------------------------------------------------------------ roues
@functools.lru_cache(maxsize=4)
def roue(cles):
    cat = {k: TOUTES[k] for k in cles}
    return E.roue_img.__wrapped__(cat).resize((RW2, RW2), Image.LANCZOS)


@functools.lru_cache(maxsize=8)
def carte(cle, s):
    C.MONSTRES = TOUTES
    c = E.carte("m", cle)
    return c.resize((int(c.width * s / 100), int(c.height * s / 100)), Image.LANCZOS)


def ang(t, fin, sp):
    u = max(0, min(1, t / sp))
    return fin * (1 - (1 - u) ** 3)


def fin_angle(cles, cle, tours):
    n = len(cles)
    return 360 * tours + (360 - cles.index(cle) * 360 / n) % 360 + random.uniform(-.3, .3) * 360 / n


# ------------------------------------------------------------------ sons par type de scène
def sons_scene(sfx, S, R, typ, t0, d, ep):
    T, Sv = ep["tueur"], ep["sauveur"]
    cri = lambda k: S(k) if os.path.exists(S(k)) else S("stinger")
    if typ == "ambiance":
        sfx(S("gresillement"), t0, .12)
    elif typ == "indice":
        sfx(os.path.join(LIB, "coeur.wav"), t0, .25)
        sfx(os.path.join(LIB, "parasites_tel.wav"), t0 + d * .5, .05)
    elif typ == "apparition_tueur":
        sfx(S("lame"), t0 + d * .5, .14)
        sfx(S("riser"), t0, .1)
    elif typ == "approche":
        k = t0
        while k < t0 + d * .55:
            if int((k - t0) * 1.4) % 2 == 0:
                sfx(os.path.join(LIB, "pas_asphalte.wav"), k, .3, .35)
            k += 1 / 3
        sfx(os.path.join(LIB, "coeur.wav"), t0 + d * .5, .25)
    elif typ == "jumpscare_tueur":
        sfx(S("stinger"), t0, .5)
        sfx(cri(T), t0 + .05, .25)
    elif typ == "arrivee_sauveur":
        sfx(R("whoosh"), t0, .18)
        sfx(S("impact"), t0 + d * .3, .3)
        sfx(S("seisme"), t0 + d * .3, .14)
        sfx(S("stinger"), t0 + d * .4, .22)
        sfx(cri(Sv), t0 + d * .42, .2)
    elif typ == "face_a_face":
        sfx(S("riser"), t0, .1)
        sfx(os.path.join(LIB, "coeur.wav"), t0, .2)
    elif typ == "combat":
        sfx(R("whoosh"), t0, .18)
        for i in range(4):
            sfx(S("coup_poing"), t0 + d * (.3 + i * .08), .25)
        sfx(S("lame"), t0 + d * .45, .25)
        sfx(S("crash_metal"), t0 + d * .7, .2)
        sfx(S("plouf"), t0 + d * .95, .2)
    elif typ == "se_tourne":
        sfx(S("riser"), t0, .1)
        sfx(S("stinger"), t0 + d * .8, .4)
    elif typ == "pov":
        sfx(os.path.join(LIB, "coeur.wav"), t0, .3)
        sfx(S("gresillement"), t0 + d * .55, .2, .5)
        sfx(S("stinger"), t0 + d * .7, .35)
    elif typ == "pov_retourne":
        sfx(R("whoosh"), t0, .25)
        sfx(S("stinger"), t0 + d * .3, .45)
    elif typ == "choix":
        sfx(os.path.join(LIB, "coeur.wav"), t0, .25)
        sfx(S("riser"), t0, .08)


# ------------------------------------------------------------------ fabrication
def fabriquer(ep, out):
    os.makedirs(out, exist_ok=True)
    T, S_ = ep["tueur"], ep["sauveur"]
    assert T in TUEURS_OK, f"tueur inconnu : {T} (possibles : {TUEURS_OK})"
    assert S_ in SAUVEURS_OK, f"sauveur inconnu : {S_} (possibles : {SAUVEURS_OK})"
    num = int(ep.get("episode", 0))
    sel = HZ.selection_tueurs(num)
    cles_t = [k for k in sel if k in TUEURS_OK]
    if T not in cles_t:
        cles_t = [T] + cles_t[:11]
    cles_s = SAUVEURS_OK
    random.seed(num * 31 + 7)
    scenes_ = [(f"s{i}", sc["type"], sc["texte"]) for i, sc in enumerate(ep["scenes"])] + [("choix", "choix", ep["choix"]["texte"])]
    perdant = S_ if ep.get("gagnant", "tueur") == "tueur" else T
    etat = {"relique": perdant}
    phrases = [("hook", "[chuchoté, inquiétant] Celle-là choisit qui veut te tuer… celle-là, qui vient te sauver."),
               ("rv", f"[effrayé] {TOUTES[T][4]} veut te tuer… {TOUTES[S_][4]} veut te protéger.")] + [(k, tx) for k, _, tx in scenes_] + [("cta", ep["cta"])]
    V = {}
    for k, txt in phrases:
        f = os.path.join(out, f"v_{k}.mp3")
        if not os.path.exists(f):
            tts(txt, f)
        fw = f[:-4] + "_c.wav"
        if not os.path.exists(fw):
            sr_ = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-af", f"{sr_},areverse,{sr_},areverse", fw], check=True)
        V[k] = (fw, duree(fw))
    # planning
    P = {"hook": .15}
    spin = P["hook"] + V["hook"][1] * .3
    stop1, stop2 = spin + SP1, spin + SP2
    P["rv"] = stop1 + .1
    t_vs = max(stop2 + .4, P["rv"] + V["rv"][1] + .05)
    Tm = t_vs + .9
    ordre = [k for k, _, _ in scenes_]
    typ_de = {k: ty for k, ty, _ in scenes_}
    for k in ordre:
        P[k] = Tm
        Tm += V[k][1] + (.25 if typ_de[k] in ("jumpscare_tueur", "combat", "arrivee_sauveur", "se_tourne") else .08)
        if typ_de[k] == "jumpscare_tueur":
            Tm += .6
    t_dec = Tm
    Tm += 3.0
    P["cta"] = Tm
    total = Tm + V["cta"][1] + .4
    fin_ = {k: (ordre[i + 1] if i + 1 < len(ordre) else None) for i, k in enumerate(ordre)}
    d_ = lambda k: (P[fin_[k]] if fin_[k] else t_dec) - P[k]
    fin1, fin2 = fin_angle(cles_t, T, 4), fin_angle(cles_s, S_, 3)

    # audio
    buf = np.zeros((int((total + 1) * SR), 2), np.float32)
    for k, (f, d) in V.items():
        E.poser(buf, E.wav(f), P[k], 1.0)
    S = lambda n_: os.path.join(E.SONS, n_ + ".wav")
    R = lambda n_: os.path.join(E.SONS_R, n_ + ".wav")

    def sfx(f, t, v, dmax=None):
        if os.path.exists(f) and os.path.getsize(f) > 1000:
            a = E.wav(f)
            if dmax:
                a = a[: int(dmax * SR)]
            E.poser(buf, a, t, v)
    amb = os.path.join(LIB, "vent_sombre.wav")
    if os.path.exists(amb):
        aa = E.wav(amb)
        E.poser(buf, np.tile(aa, (int(total * SR / len(aa)) + 2, 1)), 0, .09)
    sfx(S("tonnerre"), 0, .15)
    clic = E.wav(R("clic"))[: int(.12 * SR)]
    for fin, sp, n in ((fin1, SP1, len(cles_t)), (fin2, SP2, len(cles_s))):
        seg, prev = 360 / n, 0
        for fi in range(int(sp * 200)):
            kk = int((ang(fi / 200, fin, sp) + seg / 2) // seg)
            if kk != prev:
                E.poser(buf, clic, spin + fi / 200, .1)
                prev = kk
        sfx(S("impact"), spin + sp, .2)
    sfx(S("riser"), spin, .08, SP2)
    sfx(S("riser"), t_vs - 1.2, .1, 1.3)
    sfx(S("impact"), t_vs + .15, .22)
    sfx(S("impact"), t_vs + .45, .22)
    for k in ordre:
        sons_scene(sfx, S, R, typ_de[k], P[k], d_(k), ep)
    for i in range(3):
        E.poser(buf, clic, t_dec + i, .2)
    sfx(S("impact"), t_dec + 3, .14)
    mix = os.path.join(out, "audio.wav")
    pk = np.abs(buf).max() or 1
    (buf / max(1, pk / .95)).astype(np.float32).tofile(mix + ".raw")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", mix + ".raw",
                    "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), mix], check=True)
    os.remove(mix + ".raw")
    vo = np.zeros_like(buf)
    for k, (f, d) in V.items():
        E.poser(vo, E.wav(f), P[k], 1.0)
    vo.astype(np.float32).tofile(os.path.join(out, "vo.raw"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", os.path.join(out, "vo.raw"),
                    os.path.join(out, "vo.wav")], check=True)
    os.remove(os.path.join(out, "vo.raw"))
    mots = E.mots_temps(os.path.join(out, "vo.wav"))
    FIX = {k.lower(): v for k, v in ep.get("corrections", {}).items()}
    FIX.update({"porc": "port", "prédateur": "Predator"})
    mots = [(FIX.get(x[0].strip().lower(), x[0]),) + tuple(x[1:]) for x in mots]

    # images
    bg, fl, mo = E.fond(), E.fleche().resize((100, 107)), E.moyeu().resize((110, 110))
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", os.path.join(out, "short.mp4")], stdin=subprocess.PIPE)
    b1 = E.bandeau("QUI VEUT TE TUER ?", (170, 20, 40))
    b2 = E.bandeau("QUI VIENT TE SAUVER ?", (30, 140, 50))
    gel = None
    A, B = ep["choix"]["A"], ep["choix"]["B"]
    for fi in range(int(total * FPS)):
        t = fi / FPS
        shake, sub_y = 0, 1120
        if t < t_vs:
            frame = bg.copy()
            for num_, cy, cles, cle, sp, fin, bn in ((1, CY1, tuple(cles_t), T, SP1, fin1, b1), (2, CY2, tuple(cles_s), S_, SP2, fin2, b2)):
                a_ = ang(t - spin, fin, sp) if t >= spin else 0
                k = 1.0
                if t < .45:
                    k *= max(.05, E.ease_back(t / .45 - (0 if num_ == 1 else .15)))
                r = roue(cles).rotate(-a_, resample=Image.BICUBIC)
                if k != 1:
                    r = r.resize((max(1, int(RW2 * k)),) * 2)
                frame.alpha_composite(r, (W // 2 - r.width // 2, cy - r.height // 2))
                frame.alpha_composite(mo, (W // 2 - 55, cy - 55))
                frame.alpha_composite(fl, (W // 2 - 50, cy - int(RW2 * k) // 2 - 55))
                frame.alpha_composite(bn, (W // 2 - bn.width // 2, cy - RW2 // 2 - (150 if num_ == 1 else 135)))
                st_ = spin + sp
                if t >= st_:
                    kk = E.ease_back((t - st_) / .35)
                    if kk > .05:
                        c = carte(cle, 62)
                        c = c.resize((max(1, int(c.width * kk)), max(1, int(c.height * kk))))
                        frame.alpha_composite(c, (W // 2 - c.width // 2, cy - c.height // 2))
                if st_ <= t < st_ + .35:
                    shake = (1 - (t - st_) / .35) * 20
                if st_ <= t < st_ + .2:
                    frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .4)
            sub_y = 1835
        elif t < P[ordre[0]]:
            e = t - t_vs
            frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            d = ImageDraw.Draw(frame)
            d.polygon([(0, 0), (W, 0), (W, 820), (0, 1100)], fill=(90, 10, 18))
            d.polygon([(0, 1100), (W, 820), (W, H), (0, H)], fill=(12, 50, 20))
            for j, (cle, x0, y0) in enumerate(((T, 300, 560), (S_, 780, 1380))):
                kk = E.ease_out(min(1, max(0, (e - j * .3) / .25)), 3)
                c = carte(cle, 70)
                x = (-600 if j == 0 else W + 600) + ((x0 - (-600 if j == 0 else W + 600)) * kk)
                frame.alpha_composite(c, (int(x - c.width / 2), int(y0 - c.height / 2)))
                if 0 < e - j * .3 - .25 < .2:
                    shake = 18
            if e > .55:
                kv = E.ease_back((e - .55) / .3)
                v = E.texte_img("VS", 260, fill=JAUNE, stroke=14)
                v = v.resize((max(1, int(v.width * kv)), max(1, int(v.height * kv))))
                frame.alpha_composite(v, (W // 2 - v.width // 2, 960 - v.height // 2))
            frame = HS.horreur(frame, t)
        elif t < t_dec:
            sc = max((k for k in ordre if P[k] <= t + .01), key=lambda k: P[k])
            e = t - P[sc]
            frame, shake = scene(ep, typ_de[sc], e, d_(sc), t, etat)
            if typ_de[sc] == "choix":
                for j, (lt, (tx, kd)) in enumerate((("A", A), ("B", B))):
                    kb = E.ease_back((e - j * V["choix"][1] * .4) / .35)
                    if kb > .05:
                        cc = HI.carte_choix(lt, tx, kd)
                        cc = cc.resize((int(cc.width * kb * .8), int(cc.height * kb * .8)))
                        frame.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 300))
            sub_y = 1330
            gel = frame
        else:
            if not isinstance(gel, tuple):
                gel = (HI.fige(gel), gel)
            sub_y = 1560
            frame = gel[0].copy()
            for j, (lt, (tx, kd)) in enumerate((("A", A), ("B", B))):
                cc = HI.carte_choix(lt, tx, kd)
                pul = 1 + .04 * math.sin(t * 6 + j * 3)
                cc = cc.resize((int(cc.width * .8 * pul), int(cc.height * .8 * pul)))
                frame.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 300))
            if t < t_dec + 3:
                i_ = int(t - t_dec)
                frame.alpha_composite(HI.decompte(3 - i_, (t - t_dec) - i_), (W // 2 - 150, 900))
            else:
                k = E.ease_back((t - t_dec - 3) / .4)
                q = E.texte_img("A OU B ?", 150, fill=JAUNE)
                q = q.resize((max(1, int(q.width * max(.05, k))), max(1, int(q.height * max(.05, k)))))
                frame.alpha_composite(q, (W // 2 - q.width // 2, 930))
                q2 = E.texte_img("RÉPONDS EN COMMENTAIRE", 62, fill=(255, 255, 255))
                frame.alpha_composite(q2, (W // 2 - q2.width // 2, 1110))
                if t >= P["cta"]:
                    ab_ok = t >= P["cta"] + V["cta"][1] - 1.6
                    ab = E.bouton("ABONNÉ" if ab_ok else "S'ABONNER", (90, 90, 90) if ab_ok else (204, 0, 0), E.ease_back((t - P["cta"]) / .35), 520)
                    frame.alpha_composite(ab, (W // 2 - ab.width // 2, 1720))
        if shake:
            frame = frame.transform((W, H), Image.AFFINE, (1, 0, shake * math.sin(t * 90), 0, 1, shake * math.cos(t * 70)))
        cm = [x for x in mots if x[1] - .03 <= t < x[2] + .2]
        if cm and not (t_vs <= t < P[ordre[0]]):
            mt = cm[-1]
            k = E.ease_back((t - mt[1]) / .12)
            im = E.mot_img(mt[0].upper().strip(",.!?:…"))
            im = im.resize((max(1, int(im.width * (.7 + .3 * k))), max(1, int(im.height * (.7 + .3 * k)))))
            frame.alpha_composite(im, (W // 2 - im.width // 2, sub_y - im.height // 2))
        proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()
    return os.path.join(out, "short.mp4"), total


if __name__ == "__main__":
    ep = json.load(open(sys.argv[1], encoding="utf-8"))
    print(fabriquer(ep, sys.argv[2]))
