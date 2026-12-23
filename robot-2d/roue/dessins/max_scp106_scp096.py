# Roues horreur « qualité max », 100 % PREMIÈRE PERSONNE : SCP-106 contre SCP-096. On ne voit JAMAIS ton personnage : seulement tes mains et ce que tu vois.
# plan(i, e, u, t) : i = scène ; n = 21 -> choix A / B, n + 1 -> appel à commenter ; 100 / 101 = portraits du duel.
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from max2d import *
from langue import L as TL
import max2d as M
from max_roue_scp096 import scp096, debris, trou
from max_scp049 import beton
from max_scp106_loup_garou import (DEC, fond, flou, vieux, tache, main_noire, fentes, froid, chaud, air, soussol,
                                   v_tache, v_gouttes, v_traverse, v_prisonniers, v_main_mur, v_beton, v_visage, v_oeil, v_pieds)
S = math.sin
ROUES = "couloir"
MANCHE = (44, 52, 66)

# ================= tes mains (première personne) =================
def bras(img, main, coude, gros=150, doigts=1.0):
    """main = (x, y) du poignet ; coude hors champ, en bas"""
    ims, d, P = calque(-200, -200, W + 200, H + 500, 1.0, MANCHE)
    mi = lerp(coude, main, .72); limb(d, [P(*coude), P(*mi)], gros * 1.25, MANCHE); limb(d, [P(*mi), P(*main)], gros * .75, SKIN)
    hand(d, P(*main), P(*coude), gros * 13, SKIN, doigts); relief(img, ims, -200, -200, 900, 1.0)
def lampe_main(img, t, cx, cy):
    """ta lampe torche, tenue en bas à droite, faisceau vers (cx, cy)"""
    j = 8 * S(t * 3.1); faisceau(img, (760, 800, 1580), (cx - 210, cx + 210, cy), (255, 240, 200), .24, 24); lueur(img, cx, cy, 280, (255, 236, 190), .32)
    bras(img, (850, 1700 + j), (1080, 2250), 130); ims, d, P = calque(500, 1350, 1080, 1900, 1.2, (40, 42, 46))
    d.line([P(890, 1760 + j), P(775, 1590 + j)], fill=(40, 42, 46), width=int(110 * 1.2)); d.line([P(800, 1628 + j), P(770, 1584 + j)], fill=(150, 156, 160), width=int(150 * 1.2))
    for k in range(3): d.line([P(838 + k * 22, 1680 + k * 26 + j), P(912 + k * 22, 1652 + k * 26 + j)], fill=SKIN, width=40)
    relief(img, ims, 500, 1350, 500, 1.2); lueur(img, 776, 1592 + j, 80, (255, 250, 220), .8)
def pas(t, f=6.5): return 16 * abs(S(t * f)), 9 * S(t * f * .5)
def marche(img, t, z=1.05, f=6.5):
    dy, dx = pas(t, f); return cam(img, t, z, (540 + dx * 3, 960 + dy * 3), shake=2)

# ---- la photo du visage de SCP-096 ----
_P = {}
def photo096(revele=False):
    k = "p" + str(revele)
    if k not in _P:
        z = Image.new("RGB", (W, H), (62, 72, 84)); froid(); scp096(z, 540, 3560, 3000, look=0, jaw=.1)
        im = Image.new("RGB", (640, 800), (232, 224, 204)); g = z.crop((200, 500, 880, 1330)).resize((560, 640), Image.LANCZOS)
        if not revele: g = g.resize((12, 14), Image.BOX).resize((560, 640), Image.NEAREST)
        im.paste(g, (40, 40)); ImageDraw.Draw(im).text((320, 740), TL("SCP-096 : VISAGE"), font=police(44), fill=(150, 30, 26), anchor="mm"); _P[k] = im.convert("RGBA")
    return _P[k]
def pose_photo(img, x, y, s, a=0.0, dos=False):
    p = photo096(False).resize((int(640 * s), int(800 * s)), Image.LANCZOS)
    if dos:
        p = Image.new("RGBA", p.size, (206, 196, 172, 255)); d = ImageDraw.Draw(p); d.text((p.width // 2, p.height // 2), TL("NE PAS\nREGARDER"), font=police(70 * s), fill=(150, 30, 26), anchor="mm", align="center")
    p = p.rotate(a, Image.BICUBIC, expand=True); img.paste(p, (int(x - p.width / 2), int(y - p.height / 2)), p.getchannel("A"))
def paupiere(img, k):
    if k <= 0: return img
    h = int(980 * k); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); d.ellipse([-500, -900, W + 500, h + 60], fill=255); d.ellipse([-500, H - h - 60, W + 500, H + 900], fill=255)
    img.paste((10, 3, 4), (0, 0), m.filter(ImageFilter.GaussianBlur(34))); return img

# ================= plans =================
def marches_bas():                # tes yeux en haut de l'escalier : les marches s'enfoncent dans le noir
    if "esc" not in _P:
        c = Cv(); c.r((0, 0, W, H), (52, 56, 54)); beton(c, 0, 0, W, H, (74, 80, 78), 31); c.r((390, 520, 690, 900), (6, 8, 10))
        for i in range(12):
            k0, k1 = (i / 12) ** 1.5, ((i + 1) / 12) ** 1.5; y0, y1 = 900 + 1020 * k0, 900 + 1020 * k1; w0, w1 = 150 + 460 * k0, 150 + 460 * k1; m = y0 + (y1 - y0) * .62
            c.p([(540 - w0, y0), (540 + w0, y0), (540 + w1, m), (540 - w1, m)], mix((24, 24, 24), (140, 134, 118), min(1, i / 9))); c.p([(540 - w1, m), (540 + w1, m), (540 + w1, y1), (540 - w1, y1)], mix((10, 10, 12), (58, 54, 48), i / 11)); c.l([(540 - w1, m), (540 + w1, m)], 3 + i * .5, (176, 168, 146))
        for x in (-1, 1): c.l([(540 + x * 170, 700), (540 + x * 660, 1650)], 20, (70, 56, 42))
        c.light([(540, 1500, 520, 520, (1.0, .86, .62), .9), (540, 1000, 400, 500, FROID, .35)], (.14, .16, .19)); c.noise(4, 8); _P["esc"] = c.out()
    return _P["esc"]
FROID = (.74, .90, .92)
def v_descente(t, e, u):          # tes yeux : tu descends, tes pieds en bas de l'image
    froid(); img = cam(marches_bas(), t, 1.04 + .35 * u, (540, 1050)).copy(); air(img, t); ims, d, P = calque(0, 1300, W, H + 300, 1.0, MANCHE)
    for x in (-1, 1): a = max(0, S(t * 6.5) * x); px, py = 540 + x * 200, 1840 - 130 * a; limb(d, [P(px + x * 90, 2200), P(px, py)], 190, MANCHE); d.rounded_rectangle([*P(px - 82, py - 230), *P(px + 82, py + 80)], 80, fill=(34, 30, 30)); d.arc([*P(px - 66, py - 214), *P(px + 66, py - 60)], 180, 360, fill=(96, 88, 80), width=10); [d.line([P(px - 44, py - 90 + i * 40), P(px + 44, py - 66 + i * 40)], fill=(120, 112, 100), width=10) for i in range(3)]
    relief(img, ims, 0, 1300, 600, 1.0); lampe_main(img, t, 540 + 90 * S(t * 1.7), 900); return marche(img, t)
def v_lampe(t, e, u):
    img = soussol(t, .35); froid(); x = 250 + 580 * ease(u); lampe_main(img, t, x, 760); air(img, t); return marche(img, t)
def v_recule(t, e, u):            # tu recules : la tache prend tout le mur
    img = soussol(t); tache(img, 540, 850, 330 + 90 * u, 460 + 100 * u, t); froid(); img = cam(img, t, 1.35 - .3 * ease(u), (540, 900)); lampe_main(img, t, 540, 850); return marche(img, t, 1.02, 8)
def v_main_nez(t, e, u):          # ta manche devant ton nez
    img = assombrir(flou("soussol", 6), .2); tache(img, 540, 700, 300, 420, t); chaud(); k = ease(u * 2); bras(img, (520, 2300 - 620 * k), (-150, 2400), 300); motes(img, t, (0, 0, W, H), (190, 180, 130), 130); return img
def dossier(img, t, y, ronge=0.0):
    ims, d, P = calque(60, 100, 1020, 1900, 1.3); tx = lambda x, yy, s, z, c=(40, 34, 32): d.text(P(x, yy + y), s, font=police(z * 1.3), fill=c, anchor="mm")
    q = lambda pts, c: d.polygon([P(a, b + y) for a, b in pts], fill=c)
    q([(160, 420), (920, 400), (942, 1500), (180, 1530)], (196, 158, 96)); q([(206, 470), (880, 454), (896, 1460), (222, 1480)], (236, 230, 212)); tx(545, 550, TL("FONDATION SCP"), 40); tx(545, 660, "SCP-106", 106, (150, 30, 26)); tx(545, 770, TL("LE VIEIL HOMME"), 54)
    d.rectangle([*P(330, 850 + y), *P(760, 1270 + y)], fill=(48, 44, 38)); d.ellipse([*P(440, 900 + y), *P(650, 1170 + y)], fill=(116, 98, 76)); [d.ellipse([*P(x, 990 + y), *P(x + 44, 1030 + y)], fill=(14, 9, 8)) for x in (478, 570)]; d.arc([*P(470, 1030 + y), *P(622, 1130 + y)], 20, 160, fill=(14, 9, 8), width=18)
    tx(545, 1380, TL("DANGER : KETER"), 62, (150, 30, 26)); relief(img, ims, 60, 100, 900, 1.3)
    if ronge: tache(img, 720, 1150 + y, 300 * ronge, 320 * ronge, t, 9)
    for s in (-1, 1): bras(img, (540 + s * 440, 1500 + y), (540 + s * 640, 2400), 150)
def v_dossier(t, e, u):           # le dossier, dans tes mains
    img = assombrir(flou("soussol", 9), .3); chaud(); dossier(img, t, 900 * (1 - ease(e / .35)) + 8 * S(t * 3)); return img
def v_dossier_ronge(t, e, u):
    img = assombrir(flou("soussol", 9), .3); chaud(); dossier(img, t, 8 * S(t * 3), ease(u * 1.2)); return img
def v_course(t, e, u):            # tu cours vers la porte
    img = fond("porte"); froid(); img = cam(img, t, 1.0 + .5 * ease(u), (540, 950)).copy(); chaud()
    for s in (-1, 1): bras(img, (540 + s * 360, 1620 + 260 * S(t * 12) * s), (540 + s * 600, 2400), 140)
    dy, dx = pas(t, 13); return cam(img, t, 1.07, (540 + dx * 6, 960 + dy * 5), shake=10)
def v_bloquee(t, e, u):           # tes deux mains sur le volant : il ne bouge pas
    img = fond("porte").copy(); img = cam(img, t, 1.45, (540, 940)).copy(); chaud(); j = 16 * S(t * 34)
    for s in (-1, 1): bras(img, (540 + s * 215 + j, 940 + 6 * S(t * 41)), (540 + s * 620, 2300), 150, .7)
    lueur(img, 540, 250, 420, (255, 50, 36), .3 + .35 * max(0, S(t * 9))); return cam(img, t, 1.04, shake=6)
def v_casier_entre(t, e, u):      # tu entres dans le casier et tu tires la porte
    img = soussol(t); vieux(img, 540, 1500, 760, walk=t * 4); froid(); k = ease(u * 1.4); d = ImageDraw.Draw(img); c = (82, 104, 102)
    d.rectangle([0, 0, 170, H], fill=(52, 68, 68)); x = W - int(k * (W - 170)); d.rectangle([x, 0, W, H], fill=c)
    for y in (560, 760, 960): d.rounded_rectangle([x + 60, y, x + 700, y + 90], 40, fill=(20, 26, 28))
    chaud(); bras(img, (x + 10, 1300), (900, 2400), 150); return img
def v_fentes(t, e, u):            # par les fentes : il avance
    img = soussol(t); froid(); vieux(img, 900 - 340 * u, 1500 + 120 * u, 1000 + 200 * u, walk=t * 4, aL=(20, 8), aR=(30, 14)); return fentes(img)
def v_fentes_proche(t, e, u):     # il colle son visage aux fentes
    img = assombrir(flou("soussol", 6), .3); froid(1.4, (.3, -.8)); vieux(img, 540, 2850 + 100 * u, 2250 + 300 * u, rire=.3 + .5 * u, yeux=.9, aL=(10, 10), aR=(10, 10)); return fentes(img, (660, 900, 1140))
def v_silence(t, e, u):           # par les fentes : plus personne
    img = soussol(t, .15 + .2 * max(0, S(t * 13))); froid(); air(img, t, 1500, .35); d = ImageDraw.Draw(img)
    for i in range(7): x = 160 + i * 130; y = 1500 + 90 * S(i * 2); d.ellipse([x, y, x + 90, y + 40], fill=(16, 10, 8))
    return fentes(img, (700, 920, 1140))
def v_tes_mains(t, e, u):         # tu regardes tes mains qui tremblent
    img = assombrir(flou("vestiaire", 10), .55); chaud(); j = 9 * S(t * 37)
    for s in (-1, 1): bras(img, (540 + s * 200 + j * s, 1150 + j), (540 + s * 520, 2400), 190)
    return img
def v_bras_cote(t, e, u):         # sa main traverse le métal, à côté de toi
    c = Cv(); beton(c, 0, 0, W, H, (84, 104, 102), 91, 420, 900); img = c.out(); tache(img, 840, 700, 90 + 220 * ease(u * 2), 120 + 280 * ease(u * 2), t); froid(1.2); k = ease(u * 1.4); main_noire(img, 1000, 640, 900 - 380 * k, 800 + 300 * k, 130, t); return img
def v_face_main(t, e, u):         # ses doigts devant tes yeux
    img = assombrir(flou("vestiaire", 9), .35); froid(1.3); main_noire(img, 1250, 500, 660 - 130 * ease(u), 1000, 170 + 90 * ease(u), t); return cam(img, t, 1.05, shake=9)
def jambes(img, t, k):
    ims, d, P = calque(0, 800, W, H + 300, 1.0, MANCHE)
    for s in (-1, 1): limb(d, [P(540 + s * 250, 2150), P(540 + s * 150, 1420 + 120 * k)], 250, MANCHE); limb(d, [P(540 + s * 150, 1420 + 120 * k), P(540 + s * 120, 1100 + 150 * k)], 185, MANCHE)
    relief(img, ims, 0, 800, 900, 1.0)
def v_enfonce(t, e, u):           # tu regardes en bas : tes jambes s'enfoncent
    img = fond("soussol").crop((200, 1200, 880, 1920)).resize((W, H), Image.BICUBIC); froid(); k = ease(u); tache(img, 540, 1050, 480, 420, t); jambes(img, t, k); tache(img, 540, 1180 + 60 * k, 420 + 60 * k, 200 + 90 * k, t, 7); return cam(img, t, 1.05, shake=8)
def v_agrippe(t, e, u):           # tes mains griffent le carrelage, des mains noires te tirent
    img = fond("soussol").crop((200, 1100, 880, 1920)).resize((W, H), Image.BICUBIC); froid(); k = ease(u); tache(img, 540, 1800, 700, 380, t)
    for s in (-1, 1): main_noire(img, 540 + s * 560, 2100, 540 + s * 200, 1700 - 60 * S(t * 9 + s), 90, t + s)
    chaud()
    for s in (-1, 1): bras(img, (540 + s * 250, 800 + 320 * k + 20 * S(t * 23 + s)), (540 + s * 480, 2400), 170, 1.2)
    return cam(img, t, 1.05, shake=10)
def v_photo_sort(t, e, u):        # la photo tombe du dossier, visage caché par ton pouce
    img = fond("soussol").crop((200, 1100, 880, 1920)).resize((W, H), Image.BICUBIC); froid(); tache(img, 540, 1650, 560, 320, t); chaud(); y = 1050 + 700 * (1 - ease(u * 1.6)); pose_photo(img, 560, y, 1.0, -5 + 3 * S(t * 3)); bras(img, (880, y + 330), (1150, 2400), 150); return img
def v_photo_zoom(t, e, u):        # les pixels : surtout ne pas voir
    img = assombrir(flou("soussol", 10), .4); chaud(); pose_photo(img, 540, 960 + 6 * S(t * 4), 1.35, 2 * S(t * 2)); bras(img, (900, 1560), (1150, 2400), 160); return cam(img, t, 1.0 + .12 * u, (540, 850))
def v_ferme(t, e, u):             # tu fermes les yeux en levant la photo
    img = soussol(t); froid(); vieux(img, 540, 1800, 1300, rire=.7); chaud(); y = 1900 - 620 * ease(u * 1.3); pose_photo(img, 540, y, .82, dos=True); bras(img, (880, y + 260), (1150, 2400), 150); return paupiere(img, .9 * ease((u - .45) / .5))
def v_tend(t, e, u):              # entre tes paupières : il fixe la photo
    img = soussol(t); froid(); k = ease(u); vieux(img, 540, 2000 + 250 * k, 1500 + 300 * k, rire=.5 * (1 - k), tilt=.2 * k); chaud(); pose_photo(img, 540, 1640, .66, 3 * S(t * 7), dos=True)
    for s in (-1, 1): bras(img, (540 + s * 250, 1760), (540 + s * 560, 2400), 140)
    return paupiere(img, .48 + .06 * S(t * 3))
def v_yeux106(t, e, u):           # son œil : le visage s'y reflète
    img = assombrir(flou("soussol", 9), .35); froid(1.4, (.4, -.8)); vieux(img, 540, 4300, 3900, rire=.1, yeux=0, aL=(10, 10), aR=(10, 10))
    for x in (400, 680):
        r = photo096(True).crop((110, 100, 530, 560)).resize((int(70 + 60 * u), int(76 + 66 * u)), Image.LANCZOS); lueur(img, x, 990, 170, (200, 220, 255), .4); m = Image.new("L", r.size, 0); ImageDraw.Draw(m).ellipse([0, 0, r.width - 1, r.height - 1], fill=235); img.paste(r.convert("RGB"), (x - r.width // 2, 990 - r.height // 2), m)
    return img
def v_pleure(t, e, u):            # très loin, au fond du couloir, quelqu'un pleure
    img = assombrir(fond("couloir"), .15); froid(1.2); scp096(img, 540, 880, 300, assis=True, mains=True, ombre=.1); air(img, t); return cam(img, t, 1.1 + .7 * ease(u), (540, 760))
def v_mur(t, e, u):               # le mur explose : il arrive
    img = soussol(t); froid(1.2, (0, -.6)); trou(img, 540, 900, 400, 640, 8) if e > .08 else None; k = ease(e / .5); scp096(img, 540, 1700 + 250 * k, 1000 + 600 * k, walk=t * 14, jaw=.9, aL=(80, 130), aR=(80, 130), tilt=.1 * S(t * 15)) if e > .08 else None; debris(img, e, 60, 540, 900, (128, 130, 124), 1700, 3); fog(img, 1300, t, 120, .5 * max(0, 1 - e * .5), (190, 190, 180)); return cam(img, t, 1.05, shake=24 * math.exp(-e * 2.5))
def v_cri(t, e, u):               # il hurle
    img = assombrir(flou("soussol", 10), .4); froid(1.4, (.4, -.8)); k = ease(u * 1.6); scp096(img, 540, 3000 + 380 * k, 2500 + 420 * k, jaw=k, aL=(80, 150), aR=(80, 150), tilt=.05 * S(t * 23)); return cam(img, t, 1.05, shake=6 + 14 * k)
def v_brule(t, e, u):             # la main noire brûle son bras : il ne sent rien
    img = assombrir(flou("soussol", 7), .15); froid(1.2, (.4, -.8)); c = (214, 209, 200); ims, d, P = calque(-200, 200, W + 200, H, 1.1, c); limb(d, [P(-200, 1450), P(520, 1020)], 150, c); limb(d, [P(520, 1020), P(940, 820)], 100, c); hand(d, P(940, 820), P(520, 1020), 3200, c, 2.0); relief(img, ims, -200, 200, 900, 1.1)
    tache(img, 520, 1040, 60 + 160 * ease(u), 60 + 110 * ease(u), t, 14); main_noire(img, 1150, 1800, 520, 1050, 130, t); return cam(img, t, 1.04, shake=7)
def v_avance(t, e, u):            # il avance sur le Vieil Homme
    img = soussol(t, .08); froid(); k = ease(u); vieux(img, 800, 1760, 1000, rire=0, tilt=.15, aL=(90, 140), aR=(40, 80)); scp096(img, 150 + 300 * k, 1800, 1350, walk=t * 9, jaw=.7, aL=(70, 100), aR=(100, 110), incline=-6); return cam(img, t, 1.04, shake=8)
def v_fuit(t, e, u):              # le Vieil Homme fond dans sa flaque
    img = soussol(t); tache(img, 540, 1640, 460, 170, t); froid(); k = ease(u * 1.1); z = img.copy(); vieux(z, 540 + 10 * S(t * 30), 1680 + 960 * k, 1080, aL=(150, 180), aR=(150, 180), rire=0, yeux=0); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, 1650], fill=255); img.paste(z, (0, 0), m); tache(img, 540, 1700, 420, 90, t, 7); return cam(img, t, 1.03, shake=8)
def v_plonge(t, e, u):            # SCP-096 plonge derrière lui
    img = soussol(t); tache(img, 540, 1640, 500, 190, t); froid(1.2); k = ease(u * 1.2); z = img.copy(); scp096(z, 540, 1650 + 1500 * k ** 2, 1250, walk=t * 15, jaw=1.0, aL=(120, 170), aR=(120, 170)); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, W, 1650], fill=255); img.paste(z, (0, 0), m); tache(img, 540, 1710, 440, 100, t, 7); debris(img, e - .5, 30, 540, 1650, (30, 18, 12), 1100, 5, 1800, (10, 34)); return cam(img, t, 1.04, shake=10)
def v_referme(t, e, u):           # la flaque se referme
    img = fond("soussol").crop((200, 1100, 880, 1920)).resize((W, H), Image.BICUBIC); froid(); k = 1 - ease(u * 1.15); tache(img, 540, 1100, 520 * k, 330 * k, t); air(img, t); return img
def v_libre(t, e, u):             # l'échelle et la lumière : libre
    img = assombrir(fond("soussol"), .2); d = ImageDraw.Draw(img); d.ellipse([330, 30, 750, 250], fill=(150, 176, 204)); lueur(img, 540, 140, 420, (200, 224, 255), .7)
    for x in (430, 650): d.line([(x, 140), (x, 1800)], fill=(150, 144, 130), width=30)
    for y in range(260, 1800, 120): d.line([(430, y), (650, y)], fill=(120, 116, 106), width=22)
    froid(); air(img, t); return cam(img, t, 1.25 - .2 * ease(u), (540, 900 - 400 * ease(u)))
def v_doigts(t, e, u):            # une main blanche sort du sol
    img = fond("soussol").crop((200, 1100, 880, 1920)).resize((W, H), Image.BICUBIC); froid(1.2); tache(img, 540, 1250, 500, 320, t); k = ease(u * 1.3); c = (214, 209, 200); ims, d, P = calque(0, 0, W, H, 1.0, c); limb(d, [P(540, 1500), P(560 + 10 * S(t * 7), 1200 - 420 * k)], 90, c); hand(d, P(560, 1200 - 420 * k), P(540, 1500), 2600, c, 2.4); relief(img, ims, 0, 0, 800, 1.0); tache(img, 540, 1500, 340, 150, t, 7); return img
def v_regarde_pas(t, e, u):       # il se redresse, les mains sur le visage
    img = soussol(t, .15); froid(1.3, (.4, -.8)); k = ease(u * 1.3); scp096(img, 540, 3100 - 300 * k, 2000, mains=u < .7, aL=(30, 150), aR=(30, 150), tilt=.06 * S(t * 19)); return paupiere(img, .92 * ease((u - .7) / .3))
def v_optA(t, e, u):              # A : les yeux fermés, tu attends
    img = soussol(t, .2); froid(); scp096(img, 540 + 60 * S(t * 2), 2350, 1500, jaw=.3, walk=t * 4); chaud()
    for s in (-1, 1): bras(img, (540 + s * 170, 1500 - 250 * ease(u * 2)), (540 + s * 560, 2400), 170)
    return paupiere(img, .62 + .06 * S(t * 5))
def v_optB(t, e, u):              # B : tu cours vers l'échelle
    img = v_libre(t, e, 1 - u).copy(); chaud()
    for s in (-1, 1): bras(img, (540 + s * 180, 1350 + 300 * S(t * 11) * s), (540 + s * 560, 2400), 140)
    dy, dx = pas(t, 11); return cam(img, t, 1.06, (540 + dx * 4, 960 + dy * 4), shake=8)
def v_decompte(t, e, u):          # il approche, tes yeux se ferment
    img = assombrir(flou("soussol", 3), .2); froid(1.3, (.4, -.8)); scp096(img, 540, 2300 + 700 * u, 1400 + 700 * u, walk=t * 4, mains=True, tilt=.05 * S(t * 6)); return paupiere(img, .12 + .3 * u + .1 * max(0, S(t * 5)))
def v_yeux_noir(t, e, u):         # dans le noir… il a baissé les mains
    img = assombrir(fond("couloir"), .75); froid(1.6, (.4, -.8)); scp096(img, 540, 2700, 1900, mains=u < .55, jaw=.6 * ease((u - .6) / .2), ombre=.3, aL=(30, 120), aR=(30, 120)); return img

def base(i, e, u, t):
    if i == 100:      # portrait du tueur
        img = assombrir(flou("soussol", 7), .2); tache(img, 540, 900, 560, 760, t); froid(1.4, (.5, -.8)); vieux(img, 540, 2750 + 60 * u, 2100 + 80 * u, yeux=.9, rire=.5 + .4 * u, aL=(10, 10), aR=(10, 10)); return img
    img = assombrir(flou("couloir", 7), .15); froid(1.4, (.5, -.8)); scp096(img, 540, 2740 + 60 * u, 2050 + 120 * u, jaw=.25 + .5 * ease((u - .3) / .3), tilt=.06 * S(t * 15), aL=(70, 130), aR=(70, 130)); motes(img, t, (0, 0, W, H), (220, 214, 190), 90); return img

SHOTS = {
 0: [(0, v_descente), (.52, v_lampe)],
 1: [(0, v_tache), (.55, v_recule)],
 2: [(0, v_gouttes), (.52, v_main_nez)],
 3: [(0, v_dossier), (.55, v_dossier_ronge)],
 4: [(0, v_traverse), (.48, v_prisonniers)],
 5: [(0, v_main_mur), (.55, v_beton)],
 6: [(0, v_visage), (.55, v_oeil)],
 7: [(0, v_course), (.48, v_bloquee)],
 8: [(0, v_casier_entre)],
 9: [(0, v_fentes), (.52, v_pieds)],
 10: [(0, v_silence), (.55, v_tes_mains)],
 11: [(0, v_bras_cote), (.52, v_face_main)],
 12: [(0, v_enfonce), (.52, v_agrippe)],
 13: [(0, v_photo_sort), (.55, v_photo_zoom)],
 14: [(0, v_ferme), (.62, v_tend)],
 15: [(0, v_yeux106), (.50, v_pleure)],
 16: [(0, v_mur), (.55, v_cri)],
 17: [(0, v_brule), (.55, v_avance)],
 18: [(0, v_fuit), (.52, v_plonge)],
 19: [(0, v_referme), (.55, v_libre)],
 20: [(0, v_doigts), (.45, v_regarde_pas)],
 21: [(0, v_optA), (.27, v_optB), (.50, v_decompte)],
 22: [(0, v_fentes_proche), (.55, v_yeux_noir)],
}
PLAN_CHOIX = 21
CHOIX_ANIME = True
PARLANTS = ()
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u)
    return base(i, e, u, t) if f is None else f(t, el, ul)
CAMERA = {
 "v_traverse": [(0, 1.04, 540, 900, "choc")], "v_visage": [(0, 1.04, 540, 900, "choc")], "v_bras_cote": [(0, 1.04, 600, 1000, "choc")], "v_face_main": [(0, 1.05, 540, 1000, "choc")],
 "v_mur": [(0, 1.03, 540, 960, "choc")], "v_cri": [(0, 1.05, 540, 960, "choc")], 100: [(0, 1.03, 540, 960, "c")], 101: [(0, 1.03, 540, 960, "c")],
}
ICONES = {"A": (21, .12), "B": (21, .38)}
