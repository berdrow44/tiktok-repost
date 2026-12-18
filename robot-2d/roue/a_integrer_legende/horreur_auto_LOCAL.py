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
  ambiance, indice, pov (lampe torche), cachette (tu te caches, il passe tout près), apparition_tueur, approche, pov_retourne (tu te retournes : il est là), jumpscare_tueur, arrivee_sauveur, face_a_face, combat, se_tourne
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
RW2, CY1, CY2, SP1, SP2 = 700, 560, 1400, 2.2, 2.7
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


POSE_HOOK = None          # fonction (cle, pose, t) -> pose : permet de forcer une attitude (ex. pleure de dos)
_T = [0.0]


def _pose(cle, pose):
    if POSE_HOOK:
        pose = POSE_HOOK(cle, dict(pose), _T[0])
    mir = bool(pose.pop("miroir", False))
    return pose, mir


def poser(w, cle, x, pose, rot=0, dy=0, alpha=1.0):
    pose, mir = _pose(cle, pose)
    im = _crea(cle, CS.q(pose, 4))
    if mir:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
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
    pose, mir = _pose(cle, pose)
    im = _crea(cle, CS.q(pose, 6), round(z, 1))
    if mir:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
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
    _T[0] = t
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
    elif typ == "cachette":                       # il passe devant ta cachette sans te voir
        p = marche(t, True)
        p["head"] = (-80 if .45 < u < .7 else 0) + tremble(t, 3)
        tueur = (L(80, 980, u), p, 0, 0, 1)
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
    if ep.get("decor") == "maison":
        return _scene_maison(ep, typ, e, u, t, etat, tueur, sauveur, flash, shake, dark, rouge, G)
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
    fp = ep.get("vue", "fps") == "fps"           # tout en première personne (par défaut)
    if not fp and typ not in ("jumpscare_tueur", "pov", "pov_retourne"):
        CS.toi(w, toi["x"], TP, 380, toi["pose"], toi["emo"], toi["reg"])
    bf = HS.brouillard()
    mettre(w, bf, -((t * 25) % W), CS.MER - 380)
    mettre(w, bf, -((t * 40 + 500) % W), CS.QUAI - 200)

    # ---------- plans
    face = (toi["x"], TP - 300)
    if fp and typ != "pov":
        fr, shake2, flash2, dark2 = vue_fps(ep, w, typ, u, e, t, tueur, sauveur, etat, G)
        fr = HS.horreur(fr, t, dark2, rouge)
        fr = camera_fx(fr, "pov" if typ in ("ambiance", "indice") else typ, e, u, t)
        f_ = max(flash, flash2)
        if f_:
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), max(0, min(1, f_)) * .8)
        return fr, max(shake, shake2)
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


# ------------------------------------------------------------------ décor « maison » (salon la nuit)
_MAISON = {}


def monde_maison(t):
    """salon la nuit : mur, fenêtre avec lune, canapé, escalier, porte du couloir. Le sol est à TP."""
    if "base" not in _MAISON:
        s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">'
             '<rect width="1080" height="1920" fill="#0b0d14"/>'
             '<rect x="0" y="300" width="1080" height="1060" fill="#232733"/>'
             + "".join(f'<rect x="{x}" y="300" width="6" height="1060" fill="#1d212b"/>' for x in range(0, 1080, 90))
             + '<rect x="0" y="1330" width="1080" height="30" fill="#151820"/>'
             '<path d="M0,1360 L1080,1360 L1080,1920 L0,1920 Z" fill="#2b221b"/>'
             + "".join(f'<path d="M{x},1360 L{x * 1.6 - 324},1920" stroke="#211a14" stroke-width="5"/>' for x in range(0, 1081, 120))
             + '<rect x="610" y="520" width="300" height="380" fill="#0e1830" stroke="#3a3326" stroke-width="18"/>'
             '<circle cx="820" cy="610" r="48" fill="#dfe6f5"/>'
             '<path d="M760,520 L760,900 M610,710 L910,710" stroke="#3a3326" stroke-width="12"/>'
             '<path d="M590,500 Q620,760 600,960 L640,960 Q660,720 640,500 Z M930,500 Q900,760 920,960 L880,960 Q860,720 880,500 Z" fill="#4a1e22"/>'
             '<rect x="100" y="560" width="190" height="150" fill="#3a3326"/><rect x="115" y="575" width="160" height="120" fill="#1c2230"/>'
             '<rect x="360" y="640" width="120" height="90" fill="#3a3326"/><rect x="372" y="652" width="96" height="66" fill="#26303f"/>'
             '<path d="M0,1360 L0,520 L160,520 L160,600 L80,600 L80,680 L0,680" fill="none"/>'
             + "".join(f'<rect x="{-40 + i * 45}" y="{1360 - i * 70}" width="120" height="70" fill="#3b3027" stroke="#1a140f" stroke-width="6"/>' for i in range(7))
             + '<rect x="560" y="1110" width="430" height="190" rx="30" fill="#3d3a4a" stroke="#0a0a0a" stroke-width="10"/>'
             '<rect x="540" y="1040" width="470" height="110" rx="40" fill="#46435a" stroke="#0a0a0a" stroke-width="10"/>'
             '<rect x="560" y="1290" width="30" height="60" fill="#111"/><rect x="960" y="1290" width="30" height="60" fill="#111"/>'
             '<rect x="440" y="1250" width="20" height="110" fill="#111"/><path d="M400,1250 L500,1250 L470,1170 L430,1170 Z" fill="#6b5a3a" stroke="#0a0a0a" stroke-width="6"/>'
             '</svg>')
        _MAISON["base"] = E.png(s)
    im = _MAISON["base"].copy()
    lum = Image.new("RGBA", (W, H), (0, 0, 0, 0))                          # clair de lune par la fenêtre
    ImageDraw.Draw(lum).polygon([(610, 900), (910, 900), (1080, 1700), (420, 1700)], fill=(170, 190, 255, 28))
    im.alpha_composite(lum)
    return im


@functools.lru_cache(maxsize=1)
def _canape_devant():
    """premier plan de la cachette en maison : le dossier du canapé et un meuble."""
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">'
         '<g stroke="#07060a" stroke-width="14">'
         '<rect x="-60" y="1180" width="1200" height="800" rx="80" fill="#3d3a4a"/>'
         '<rect x="-60" y="1120" width="1200" height="170" rx="70" fill="#46435a"/>'
         '<rect x="-40" y="-40" width="230" height="1200" fill="#2a2018"/>'
         '<rect x="920" y="-40" width="200" height="1260" fill="#2a2018"/></g></svg>')
    return E.png(s)


@functools.lru_cache(maxsize=1)
def _couloir():
    """derrière toi en maison : le couloir, une porte entrouverte."""
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">'
         '<rect width="1080" height="1920" fill="#07080d"/>'
         '<path d="M0,300 L380,620 L700,620 L1080,300 L1080,1920 L0,1920 Z" fill="#1f222b"/>'
         '<path d="M380,620 L700,620 L700,1300 L380,1300 Z" fill="#14161c"/>'
         '<path d="M0,1920 L380,1300 L700,1300 L1080,1920 Z" fill="#2b221b"/>'
         '<rect x="470" y="760" width="140" height="540" fill="#0a0a0d" stroke="#3a3326" stroke-width="10"/>'
         '<rect x="130" y="700" width="150" height="200" fill="#3a3326"/><rect x="145" y="715" width="120" height="170" fill="#1c2230"/>'
         '</svg>')
    return E.png(s)


def _scene_maison(ep, typ, e, u, t, etat, tueur, sauveur, flash, shake, dark, rouge, G):
    """même mise en scène à la 1re personne, mais dans une maison."""
    w = monde_maison(t)
    for (cle, v) in ((ep["tueur"], tueur), (ep["sauveur"], sauveur)):
        if v and not (cle == ep["tueur"] and cle == ep["sauveur"] and v is sauveur):
            poser(w, cle, v[0], v[1], v[2], v[3], v[4])
    global _caisses_devant, monde_dos
    c0, d0 = _caisses_devant, monde_dos
    _caisses_devant, monde_dos = _canape_devant, (lambda t_: _couloir().copy())
    try:
        if typ == "pov":
            fr, shake2, flash2 = vue_pov(w, typ, u, e, t, tete_monde(ep["tueur"], tueur[0]))
            dark2 = 0
        else:
            fr, shake2, flash2, dark2 = vue_fps(ep, w, typ, u, e, t, tueur, sauveur, etat, G)
    finally:
        _caisses_devant, monde_dos = c0, d0
    fr = HS.horreur(fr, t, max(dark, dark2) * .6, rouge)
    fr = camera_fx(fr, "pov" if typ in ("ambiance", "indice") else typ, e, u, t)
    f_ = max(flash, flash2)
    if f_:
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), max(0, min(1, f_)) * .8)
    return fr, max(shake, shake2)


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
    if False:          # (transitions floues retirées à la demande du créateur) : flou de mouvement horizontal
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


@functools.lru_cache(maxsize=1)
def _caisses_devant():
    """premier plan : les caisses derrière lesquelles tu te caches (bords de l'image)."""
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">'
         '<g stroke="#0a0705" stroke-width="14">'
         '<rect x="-40" y="1150" width="520" height="820" fill="#4a3220"/><path d="M-40,1150 L480,1970 M480,1150 L-40,1970" fill="none"/>'
         '<rect x="560" y="1250" width="560" height="720" fill="#3e2a1a"/><path d="M560,1250 L1120,1970 M1120,1250 L560,1970" fill="none"/>'
         '<rect x="-40" y="-40" width="260" height="1250" fill="#2e2014"/>'
         '<rect x="900" y="-40" width="220" height="1340" fill="#35241a"/></g>'
         '<path d="M480,1150 L560,1250 L560,1920 L480,1920 Z" fill="#000"/></svg>')
    return E.png(s)


_DOS = {}


def monde_dos(t):
    """l'autre côté du quai (derrière toi) : mur d'entrepôt, porte, lampe qui grésille."""
    if "base" not in _DOS:
        s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" width="1080" height="1920">'
             '<rect width="1080" height="1920" fill="#07080d"/>'
             '<rect x="0" y="420" width="1080" height="900" fill="#1b1f26"/>'
             + "".join(f'<rect x="{x}" y="420" width="10" height="900" fill="#12151b"/>' for x in range(0, 1080, 45))
             + '<rect x="380" y="760" width="320" height="560" fill="#0c0d10" stroke="#2a2e36" stroke-width="12"/>'
             '<rect x="60" y="1000" width="230" height="320" fill="#2c3a2e" stroke="#0a0a0a" stroke-width="8"/>'
             '<rect x="0" y="1320" width="1080" height="600" fill="#24262b"/>'
             '<rect x="0" y="1320" width="1080" height="14" fill="#3a3d44"/>'
             '<rect x="520" y="640" width="40" height="30" fill="#333"/></svg>')
        _DOS["base"] = E.png(s)
    im = _DOS["base"].copy()
    if int(t * 11) % 7:                       # lampe au-dessus de la porte
        lum = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lum)
        dr.polygon([(520, 670), (560, 670), (760, 1320), (320, 1320)], fill=(255, 220, 150, 40))
        dr.ellipse([515, 662, 565, 682], fill=(255, 235, 180, 230))
        im.alpha_composite(lum)
    return im


@functools.lru_cache(maxsize=1)
def _mains_defense():
    """tes deux mains levées devant toi (peur / protection)."""
    main = ('<path d="M{x},760 L{x2},470 Q{x3},430 {x4},445 L{x5},330 Q{x6},300 {x7},335 L{x8},300 Q{x9},275 {x10},310 '
            'L{x11},300 Q{x12},280 {x13},320 L{x14},350 Q{x15},330 {x16},370 L{x17},520 L{x18},760 Z" fill="#c69a74" stroke="#0a0a0a" stroke-width="10"/>')
    def m(o, s):
        xs = [100, 130, 150, 175, 180, 200, 215, 225, 245, 260, 270, 290, 300, 305, 320, 335, 330, 300]
        v = {f"x{'' if i == 0 else i + 1}": o + s * (x - 200) for i, x in enumerate(xs)}
        return main.format(**v)
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 800" width="1080" height="800">'
         + m(250, 1) + m(830, -1)
         + '<path d="M60,800 L120,660 L330,660 L360,800 Z M720,800 L750,660 L960,660 L1020,800 Z" fill="#7a1c1c" stroke="#0a0a0a" stroke-width="10"/></svg>')
    return E.png(s)


def _masque_lampe(fr, mx, my, r, coupe=False):
    m = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(m).ellipse([mx / 4 - r / 4, my / 4 - r * 1.1 / 4, mx / 4 + r / 4, my / 4 + r * 1.1 / 4], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14)).resize((W, H))
    if coupe:
        m = m.point(lambda v: v // 8)
    noir = Image.new("RGBA", (W, H), (2, 2, 6, 255))
    return Image.composite(fr, Image.blend(noir, fr, .2), m)


def vue_fps(ep, w, typ, u, e, t, tueur, sauveur, etat, G):
    """Toute l'histoire vue par tes yeux : lampe torche dans le noir, mains levées quand ça tourne mal."""
    T, S_ = ep["tueur"], ep["sauveur"]
    pas = math.sin(t * 7)                           # balancement de la marche
    lampe, mains, shake, flash, dark = True, "lampe", 0, 0, 0.0
    cy = TP - 470
    xt = tueur[0] if tueur else etat.get("xt_fin", XT)
    xs = sauveur[0] if sauveur else XS
    if typ == "ambiance":                           # tu avances, le faisceau balaie
        cx, z = L(300, 780, ease(u)), L(1.25, 1.45, u)
        cy += pas * 18
        bx, by = cx + math.sin(t * 1.3) * 120, cy + 120
    elif typ == "indice":                           # une forme au loin…
        cx, z = L(700, xt + 40, ease(min(1, u * 1.3))), 1.5
        bx, by = L(cx + 250, xt, ease(u)), cy + 80
    elif typ == "apparition_tueur":
        hx, hy = tete_monde(T, xt)
        cx, z = hx, L(1.6, 2.2, ease(u))
        cy = hy + 140
        bx, by = hx + lisse(t, 8) * 14, hy + 120
        if 0 < u - .45 < .04:
            flash = 1
    elif typ == "approche":                         # il avance, la lampe grésille
        hx, hy = tete_monde(T, xt)
        cx, z, cy = hx, L(1.6, 2.6, u), hy + 160
        bx, by = hx + lisse(t, 12) * 25, hy + 130
        shake = 3
    elif typ == "jumpscare_tueur":
        p = attaque(t, 1)
        p.update(jaw=30, head=tremble(t, 6))
        fr = gros_plan(T, p, t, L(2.8, 3.3, u))
        fr.alpha_composite(_mains_defense(), (int(lisse(t, 9) * 30), H - 760 + int(abs(lisse(t, 11)) * 40)))
        return fr, 20 * max(0, 1 - u * 2.5), max(0, 1 - e / .08), 0
    elif typ == "pov_retourne":                     # tu regardes la mer… tu te retournes : il est derrière toi
        av = cam(w, 1.3, 600 + lisse(t, 1.5) * 40, TP - 470)
        av = _masque_lampe(av, W / 2 + lisse(t, 2) * 60, H / 2 + 60, 380)
        p = repos(t, 2, 30 if u > .45 else 8)
        p["head"] = tremble(t, 5)
        d_ = monde_dos(t).copy()
        poser(d_, T, 540, p)
        hx, hy = tete_monde(T, 540)
        ar = cam(d_, L(1.9, 2.6, ease(min(1, max(0, (u - .45) / .4)))), hx, hy + 120)
        ar = _masque_lampe(ar, W / 2, H / 2 - 120, 520)
        if u < .25:
            fr = av
        elif u < .45:                               # le corps pivote : le décor défile, l'autre côté arrive
            k = ease((u - .25) / .2)
            fr = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            fr.alpha_composite(av, (int(-k * W), 0))
            fr.alpha_composite(ar, (int(W - k * W), 0))
        else:
            fr = ar
        mn = _mains() if u < .45 else _mains_defense()
        fr.alpha_composite(mn, (int(lisse(t, 4) * 20), H - mn.height + (60 if u < .45 else 120)))
        return fr, (18 if .45 <= u < .6 else 2), (1 if 0 <= u - .45 < .03 else 0), 0
    elif typ == "cachette":                         # accroupi derrière les caisses, il passe tout près
        lampe = False
        cx, z, cy = 540, 1.5, TP - 260
        fr = cam(w, z, cx, cy)
        fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, .55 + .1 * math.sin(t * 2.2))   # tu retiens ton souffle
        fr.alpha_composite(_caisses_devant(), (int(lisse(t, 1.2) * 10), int(lisse(t, 1.1, 2) * 8)))
        return fr, 0, 0, 0
    elif typ == "arrivee_sauveur":                  # tu tournes la tête : il tombe du ciel
        lampe, mains = False, "defense"
        cx, z = (xs, 1.2) if u < .55 else (L(xs, (xt + xs) / 2, ease((u - .55) / .45)), L(1.2, 1.05, (u - .55) / .45))
        if .25 < u < .3:
            shake, flash = 24, .6
    elif typ == "face_a_face":
        lampe, mains = False, "defense"
        cx = L(xt, xs, ease(u * 1.2)) if u < .8 else (xt + xs) / 2
        z, dark = (1.7 if u < .8 else 1.15), HS.scintille(t, .1)
    elif typ == "combat":
        lampe, mains = False, "defense"
        cx, z = (xt + xs) / 2 + lisse(t, 6) * 60, 1.25
        shake = 10
    elif typ == "se_tourne":
        lampe, mains = False, "defense"
        gx = etat.get("xg", xt)
        hx, hy = tete_monde(G, gx)
        if u > .82:
            p = repos(t, 3, 30)
            p["head"] = tremble(t, 6)
            fr = gros_plan(G, p, t, L(3.0, 3.4, (u - .82) / .18))
            fr.alpha_composite(_mains_defense(), (0, H - 700))
            return fr, 16, max(0, 1 - (u - .82) / .05), 0
        cx, z, cy = hx, L(1.3, 2.4, ease(u / .82)), hy + 200
    else:  # choix
        lampe, mains = False, "defense"
        gx = etat.get("xg", xt)
        hx, hy = tete_monde(G, gx)
        cx, z, cy = hx, L(1.6, 1.9, u), hy + 260
    # plusieurs plans par scène : large / gros plan sur la tête / ses pieds (coupe sèche toutes les ~1,1 s)
    plan = int(e / 1.1) % 3 if typ in ("ambiance", "approche", "face_a_face", "combat", "choix", "indice") else 0
    cible = sauveur if (typ in ("face_a_face",) and int(e / 1.1) % 2) else tueur
    if plan and cible:
        hx, hy = tete_monde(T if cible is tueur else S_, cible[0])
        if plan == 1:
            cx, cy, z = hx, hy + 60, max(z, 1.9) * 1.3
        else:
            cx, cy, z = cible[0], TP - 120, max(z, 1.6) * 1.2
        if lampe:
            bx, by = cx, cy
    fr = cam(w, z, cx, cy)
    if lampe:
        mx, my = (bx - cx) * z + W / 2, (by - cy) * z + H / 2
        coupe = typ == "approche" and int(t * 16) % 5 == 0
        fr = _masque_lampe(fr, mx, my, 210 * min(z, 2.2), coupe)
        mn = _mains()
        fr.alpha_composite(mn, (int((mx - W / 2) * .25 + lisse(t, 2.2) * 14), int(H - mn.height + 60 + pas * 14 + lisse(t, 1.6, 3) * 18)))
    else:
        mn = _mains_defense()
        fr.alpha_composite(mn, (int(lisse(t, 5) * 18), int(H - mn.height + 120 + abs(lisse(t, 7)) * 30)))
    return fr, shake, flash, dark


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
    "lit": '<rect x="20" y="120" width="220" height="70" rx="10" fill="#6a7bb0" stroke="#05060c" stroke-width="8"/><rect x="30" y="95" width="70" height="40" rx="12" fill="#eee" stroke="#05060c" stroke-width="6"/><rect x="20" y="190" width="18" height="50" fill="#3a2a1a"/><rect x="222" y="190" width="18" height="50" fill="#3a2a1a"/><rect x="40" y="200" width="180" height="40" fill="#05060c"/><circle cx="110" cy="222" r="7" fill="#ff3030"/><circle cx="140" cy="222" r="7" fill="#ff3030"/>',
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
    elif typ == "cachette":
        sfx(os.path.join(LIB, "coeur.wav"), t0, .35)
        k = t0
        while k < t0 + d:
            sfx(os.path.join(LIB, "pas_asphalte.wav"), k, .25, .35)
            k += 1 / 3
    elif typ == "pov_retourne":
        sfx(R("whoosh"), t0 + d * .25, .25)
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
    cles_t = ([T] + [k for k in cles_t if k != T])[:8]      # 8 cases : plus lisible, plus rapide
    random.Random(num).shuffle(cles_t)
    cles_s = SAUVEURS_OK
    random.seed(num * 31 + 7)
    scenes_ = [(f"s{i}", sc["type"], sc["texte"]) for i, sc in enumerate(ep["scenes"])] + [("choix", "choix", ep["choix"]["texte"])]
    perdant = S_ if ep.get("gagnant", "tueur") == "tueur" else T
    etat = {"relique": perdant}
    phrases = [("hook", "[chuchoté, inquiétant] Qui veut te tuer… et qui va te sauver ?"),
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
    spin = .1                                   # les roues tournent dès la 1re image
    global SP1, SP2                             # elles tournent pendant tout le hook, sans temps mort
    SP1 = max(2.2, P["hook"] + V["hook"][1] - spin - .1)
    SP2 = SP1 + .45
    stop1, stop2 = spin + SP1, spin + SP2
    P["rv"] = max(stop1 + .1, P["hook"] + V["hook"][1] + .05)
    t_vs = max(stop2 + .4, P["rv"] + V["rv"][1] + .05)
    Tm = t_vs + .7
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
            for cy_, st_ in ((CY1, spin + SP1), (CY2, spin + SP2)):     # coup de zoom sur chaque résultat
                if st_ <= t < st_ + .45:
                    kz = 1 + .14 * math.sin(math.pi * (t - st_) / .45)
                    big = frame.resize((int(W * kz), int(H * kz)))
                    l_, h_ = int(W / 2 * kz - W / 2), int(cy_ * kz - cy_)
                    frame = big.crop((l_, h_, l_ + W, h_ + H))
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
        cm = [x for x in mots if x[1] - .03 <= t < min(x[2] + .2, x[1] + .9)]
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
