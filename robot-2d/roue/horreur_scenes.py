"""Histoire HORREUR : Shin Godzilla sort de la mer, le Predator apparaît (camouflage), face-à-face, toi au milieu.
Ambiance : brouillard, lumière qui grésille, teinte rouge/froide, grain, jump scares. Monde 1080x1920."""
import math, random, functools
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
import episode as E
import pantins_monstres as M
import monstres as MO
import scenes as SC
import combat_scenes as CS
import histoire_decor as D

W, H = 1080, 1920
MER, QUAI = CS.MER, CS.QUAI
L, ease, mettre, cam = SC.lerp, SC.ease, CS.mettre, CS.cam
GX, GY = 300, 970
TX, TP = 520, 1500
PX, PY = 960, 1150


@functools.lru_cache(maxsize=64)
def _shin(pose):
    p = dict(pose)
    vb = M.VB_GZ.split()
    return CS._png(M.svg(M.shin_svg(p), M.VB_GZ, int(float(vb[2]) * CS.GZ_S), int(float(vb[3]) * CS.GZ_S)))


@functools.lru_cache(maxsize=64)
def _pred(pose):
    vb = M.VB_HK.split()
    return CS._png(M.svg(M.predator_svg(dict(pose)), M.VB_HK, int(float(vb[2]) * CS.HK_S), int(float(vb[3]) * CS.HK_S)))


@functools.lru_cache(maxsize=12)
def _shin_face(b):
    return CS._png(M.svg(M.shin_face(b / 10), M.VB_FACE, 1300, 1300))


@functools.lru_cache(maxsize=1)
def _pred_face():
    return E.icone(MO.MONSTRES["predator"][2], 1250)


@functools.lru_cache(maxsize=1)
def _masque():
    return E.icone(MO.MONSTRES["predator"][2], 150).rotate(-20, resample=Image.BICUBIC, expand=True)


@functools.lru_cache(maxsize=1)
def brouillard():
    im = Image.new("RGBA", (W * 2, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    for _ in range(60):
        x, y = r.uniform(0, W * 2), r.uniform(150, 550)
        d.ellipse([x - 260, y - 70, x + 260, y + 70], fill=(150, 160, 185, 26))
    return im.filter(ImageFilter.GaussianBlur(30))


@functools.lru_cache(maxsize=8)
def grain(i):
    r = random.Random(i)
    g = Image.effect_noise((W // 2, H // 2), 60).resize((W, H))
    a = g.point(lambda v: 22)
    return Image.merge("RGBA", (g, g, g, a))


def horreur(fr, t, dark=0.0, rouge=0.0):
    """étalonnage horreur : désaturé, froid, assombri, grain."""
    rgb = ImageEnhance.Color(fr.convert("RGB")).enhance(.55)
    rgb = ImageEnhance.Brightness(rgb).enhance(.82 - .5 * dark)
    fr = rgb.convert("RGBA")
    fr.alpha_composite(Image.new("RGBA", (W, H), (20, 40, 70, 40) if not rouge else (160, 10, 10, int(70 * rouge))))
    fr.alpha_composite(grain(int(t * 24) % 8))
    fr.alpha_composite(D.vignette())
    fr.alpha_composite(D.vignette())
    return fr


def scintille(t, base=0.0):
    """lampe qui grésille : renvoie 0 (allumé) .. 1 (noir)."""
    r = random.Random(int(t * 12))
    return base + (.75 if r.random() < .18 else 0)


def image(sc, e, d, t, P):
    u = e / max(.1, d)
    shake, flash, dark, rouge = 0, 0, 0.0, 0.0
    gy, gp, souffle = None, dict(tail1=math.sin(t * 1.2) * 5, tail2=math.sin(t * 1.5) * 8, neck=math.sin(t) * 2), 0.0
    pr, pr_alpha, prpos = None, 1.0, None
    tpose, temo, treg, tx = {}, "calme", 0, TX

    if sc == "port":
        tx = L(220, TX, min(1, u * 1.1))
        tpose = SC.pose_marche(t, 5)
        temo, treg = ("calme" if u < .6 else "inquiet"), (0 if u < .6 else -1)
        dark = scintille(t, .05)
    elif sc == "eau":
        temo, treg = "inquiet" if u < .5 else "peur", -1
        dark = .15
    elif sc == "sort":
        k = min(1, u / .65)
        gy = L(2070, GY, k * k * (3 - 2 * k))
        gp.update(neck=-8 + 10 * k, jaw=4 * k, armF=-15)
        temo, treg = "terreur", -1
        tpose = dict(bg=-20, bd=20)
        shake = 5 * (1 - k) + 2
        dark = .1
    elif sc == "souffle":
        gy = GY
        souffle = min(1, u / .9)
        gp.update(neck=8, jaw=6 + 30 * souffle, glow=souffle, armF=-25)
        temo, treg = "terreur", -1
        tpose = dict(bg=150, bd=-150)
        shake = 2 + 8 * souffle
    elif sc == "arrive":
        gy = GY
        gp.update(neck=4, jaw=20, glow=.6)
        temo, treg = "terreur", 1
        tpose = dict(bg=150, bd=-150)
        pr = dict(shF=-10, elF=-40, shB=10, elB=-30, laser=0)
        pr_alpha = min(1, max(.08, (u - .45) / .4))     # il sort du camouflage
        dark = scintille(t, .1)
    elif sc == "face":
        gy = GY
        gp.update(neck=-6, jaw=14 + math.sin(t * 5) * 8, glow=.4 + .3 * math.sin(t * 3), armF=-40)
        pr = dict(shF=L(-10, 60, ease(u / .3)), elF=L(-40, -90, ease(u / .3)), shB=20, elB=-40, thF=15, thB=-10, lames=1, head=-6)
        temo, treg = "terreur", (1 if int(t * 1.6) % 2 else -1)
        tpose = dict(bg=-30, bd=30)
        dark = scintille(t, .1)
        rouge = .3
    elif sc == "combat":
        gy = GY
        temo, treg = "terreur", -1
        tpose = dict(bg=150, bd=-150)
        prpos = None
        if u < .4:
            f = ease(u / .4)
            prpos = (L(PX, GX + 330, f), L(PY, GY - 430, f) - 260 * math.sin(f * math.pi), -25 * f)
            pr = dict(shF=120, elF=-20, shB=100, elB=-20, thF=40, thB=-30, lames=1)
            gp.update(jaw=10, neck=-4)
            shake = 4
        elif u < .65:
            prpos = (GX + 330 + math.sin(t * 30) * 8, GY - 430, -25)
            pr = dict(shF=L(150, 60, ((u - .4) / .25 * 4) % 1), elF=-30, shB=110, elB=-20, thF=40, thB=-30, lames=1)
            gp.update(jaw=34, neck=-24, glow=.7, armF=-60)
            shake = 18
            rouge = .6
        else:
            f = (u - .65) / .35
            prpos = (L(GX + 330, PX, f), L(GY - 430, PY, f) - 200 * math.sin(f * math.pi), L(-25, -380, f))
            pr = dict(shF=160, shB=-160, thF=40, thB=-40)
            gp.update(jaw=20, neck=10, armF=-70)
            shake = 14 * (1 - f)
    elif sc == "rayon":
        gy = GY
        souffle = 1.0
        gp.update(jaw=34, neck=8, glow=1, armF=-30)
        temo, treg = "terreur", 1
        tpose = dict(bg=150, bd=-150)
        pr = dict(shF=20, elF=-60, shB=10, elB=-40, jaw=30, head=-10)
        pr_alpha = 1 if u < .38 else max(0, 1 - (u - .38) / .25)
        shake = 6 if u < .38 else 20 * max(0, 1 - (u - .38) / .4)
    elif sc == "tour":
        gy = GY
        gp.update(jaw=12 + math.sin(t * 3) * 6, neck=L(0, 26, ease(u / .5)), glow=.6)
        temo, treg = "terreur", -1
        tpose = dict(bg=-30, bd=30)
        dark = scintille(t, .15)
        rouge = .4
    else:  # choix
        gy = GY
        gp.update(neck=26, jaw=10 + math.sin(t * 4) * 6, glow=.5 + .3 * math.sin(t * 3))
        temo, treg = "terreur", (1 if int(t * 1.2) % 2 else -1)
        tpose = dict(bg=-30, bd=30)
        rouge = .4

    # ---------- monde
    w = CS.ciel().copy()
    if gy is not None:
        im = _shin(CS.q(gp))
        mettre(w, im, GX - 760 * CS.GZ_S, gy + math.sin(t * 1.3) * 5 - 560 * CS.GZ_S)
        if souffle > .1:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            mx, my = GX + 230 * CS.GZ_S, gy - 400 * CS.GZ_S
            r = 50 + 100 * souffle + math.sin(t * 30) * 10
            ImageDraw.Draw(g).ellipse([mx - r, my - r, mx + r, my + r], fill=(190, 120, 255, int(210 * souffle)))
            ImageDraw.Draw(g).ellipse([GX - 260, gy - 700, GX + 80, gy - 100], fill=(170, 80, 255, int(90 * souffle)))
            w.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    w.alpha_composite(CS.mer())
    if sc == "eau" or (sc == "sort" and u < .3):
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        k = u if sc == "eau" else 1
        ImageDraw.Draw(g).ellipse([GX - 250, MER + 20, GX + 300, QUAI - 20], fill=(255, 40, 20, int(110 * k)))
        w.alpha_composite(g.filter(ImageFilter.GaussianBlur(50)))
    CS.vagues(w, t, .6 if sc == "sort" else .15)
    mettre(w, CS.bateau(), 700, MER - 110)
    if sc == "eau":
        dr = ImageDraw.Draw(w)
        for x0, ph, r in CS.BULLES:
            kk = (ph + e * .5) % 1
            y = QUAI - 40 - kk * (QUAI - MER - 60)
            dr.ellipse([x0 - r, y - r, x0 + r, y + r], outline=(200, 120, 120, 200), width=3)
    if sc == "sort" and u < .9:
        CS.eclabousse(w, GX + 100, MER + 20, e * .7, 1.0)
    w.alpha_composite(CS.quai())
    # lampadaire qui grésille sur le quai
    dr = ImageDraw.Draw(w)
    dr.rectangle([960, 840, 975, QUAI + 10], fill=(18, 18, 22))
    if dark < .5:
        dr.ellipse([900, 825, 1040, 855], fill=(255, 230, 170, 220))
        lum = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lum).polygon([(905, 845), (1035, 845), (1180, 1900), (720, 1900)], fill=(255, 230, 170, 30))
        w.alpha_composite(lum)
    if pr:
        p_im = _pred(CS.q(pr))
        if pr_alpha < 1:
            a = p_im.getchannel("A").point(lambda v: v * pr_alpha)
            p_im = p_im.copy()
            p_im.putalpha(a)
            # distorsion du camouflage
            p_im = p_im.transform(p_im.size, Image.AFFINE, (1, .06 * math.sin(t * 9), 0, 0, 1, 0))
        if prpos:
            p_im = p_im.rotate(prpos[2], resample=Image.BICUBIC, expand=True)
            mettre(w, p_im, prpos[0] - p_im.width / 2, prpos[1] - p_im.height / 2)
        else:
            mettre(w, p_im, PX - 460 * CS.HK_S, PY - 560 * CS.HK_S)
    if sc == "rayon" and .3 < u < .75:
        mx, my = GX + 235 * CS.GZ_S, GY - 395 * CS.GZ_S
        k = min(1, (u - .3) / .08)
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(g)
        tx2, ty2 = PX - 30, PY - 120
        for wd, col in ((120, (150, 70, 255, 150)), (60, (210, 160, 255, 230)), (22, (255, 245, 255, 255))):
            dg.line([(mx, my), (mx + (tx2 - mx) * k, my + (ty2 - my) * k)], fill=col, width=wd)
        w.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
        w.alpha_composite(g)
        if u > .4:
            rr = random.Random(int(t * 20))
            dd = ImageDraw.Draw(w)
            for _ in range(40):
                x, y = PX + rr.uniform(-160, 160), PY - rr.uniform(0, 500) - (u - .4) * 300
                dd.rectangle([x, y, x + 8, y + 8], fill=(255, 170, 120, 200))
    if sc in ("rayon", "tour", "choix") and (sc != "rayon" or u > .55):
        mk = _masque()
        mettre(w, mk, PX - 110, PY + 150)
        dd = ImageDraw.Draw(w)
        dd.ellipse([PX - 190, PY + 230, PX + 160, PY + 270], fill=(30, 30, 30, 150))
    CS.toi(w, tx, TP, 380, tpose, temo, treg)
    bf = brouillard()
    mettre(w, bf, -((t * 25) % W), MER - 380)
    mettre(w, bf, -((t * 40 + 500) % W), QUAI - 200)

    # ---------- plans
    face = (tx, TP - 260)
    tete = (GX + 150 * CS.GZ_S, GY - 420 * CS.GZ_S)
    if sc == "port":
        if u < .5:
            fr = cam(w, L(1.0, 1.06, u / .5), 540, L(650, 960, ease(u / .5)))
        else:
            fr = cam(w, L(1.6, 1.8, (u - .5) / .5), tx + 60, 1240)
    elif sc == "eau":
        if u < .4:
            fr = cam(w, L(1.5, 1.8, u / .4), 380, 1040)
        elif u < .7:
            fr = CS.gp_toi(t, temo, -1, w, L(1.0, 1.1, (u - .4) / .3))
        else:
            fr = cam(w, L(1.3, 1.6, (u - .7) / .3), 420, 1020)
            shake = 3
    elif sc == "sort":
        if u < .55:
            fr = cam(w, L(1.3, 1.0, ease(u / .55)), 500, L(1070, 960, ease(u / .55)))
        elif u < .78:
            # JUMP SCARE : gros plan brutal sur la tête
            fr = Image.new("RGBA", (W, H), (8, 4, 4, 255))
            f = _shin_face(4)
            z = 1.35 + .25 * (u - .55) / .23
            f = f.resize((int(f.width * z), int(f.height * z)))
            mettre(fr, f, W / 2 - f.width / 2, 900 - f.height / 2)
            if u < .6:
                flash = 1 - (u - .55) / .05
            shake = 16
        else:
            fr = CS.gp_toi(t, "terreur", -1, w, 1.12)
            shake = 5
    elif sc == "souffle":
        if u < .35:
            fr = cam(w, 1.9, GX - 40, tete[1] + 220)
        elif u < .7:
            fr = Image.new("RGBA", (W, H), (10, 4, 14, 255))
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(gl).ellipse([240, 1100, 840, 1650], fill=(190, 110, 255, int(230 * souffle)))
            fr.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
            f = _shin_face(int(round(L(3, 10, (u - .35) / .35))))
            z = L(1.3, 1.6, (u - .35) / .35)
            f = f.resize((int(f.width * z), int(f.height * z)))
            mettre(fr, f, W / 2 - f.width / 2, 960 - f.height / 2)
        else:
            fr = cam(w, L(1.0, 1.45, ease((u - .7) / .3)), L(540, face[0], (u - .7) / .3), L(1000, 1100, (u - .7) / .3))
    elif sc == "arrive":
        if u < .4:
            fr = cam(w, 2.2, tete[0], tete[1] + 40)            # 3 points rouges sur sa tête
            dr2 = ImageDraw.Draw(fr)
            k = min(1, u / .15)
            for j in range(3):
                x = W / 2 - 60 + j * 55 + math.sin(t * 7 + j) * 6
                y = H / 2 - 30 + (j % 2) * 45
                dr2.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 20, 20, int(255 * k)))
                dr2.ellipse([x - 30, y - 30, x + 30, y + 30], outline=(255, 40, 40, int(120 * k)), width=4)
        elif u < .75:
            fr = cam(w, L(1.6, 1.3, (u - .4) / .35), PX - 40, PY - 260)   # le Predator se dévoile
        else:
            fr = Image.new("RGBA", (W, H), (6, 10, 6, 255))
            f = _pred_face()
            z = L(1.05, 1.2, (u - .75) / .25)
            f = f.resize((int(f.width * z), int(f.height * z)))
            mettre(fr, f, W / 2 - f.width / 2, 960 - f.height / 2)
            if u < .8:
                flash = (1 - (u - .75) / .05) * .8
            shake = 8
    elif sc == "face":
        if u < .3:
            fr = cam(w, 1.7, PX - 60, PY - 160)                       # les lames sortent
        elif u < .55:
            fr = cam(w, 1.8, tete[0] + 40, tete[1] + 120)              # Godzilla grogne
            shake = 4
        else:
            fr = cam(w, L(1.0, 1.5, ease((u - .55) / .45)), L(540, face[0], (u - .55) / .45), L(1000, face[1] + 40, (u - .55) / .45))
    elif sc == "combat":
        if u < .4:
            fr = cam(w, 1.1, 620, 820)
            CS.lignes_vitesse(fr, t, 18)
        elif u < .65:
            fr = cam(w, 2.0, GX + 330, GY - 430)
        else:
            fr = cam(w, L(1.15, 1.0, (u - .65) / .35), 600, 960)
    elif sc == "rayon":
        if u < .3:
            fr = Image.new("RGBA", (W, H), (10, 4, 14, 255))
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(gl).ellipse([240, 1100, 840, 1650], fill=(190, 110, 255, int(255 * min(1, u / .25))))
            fr.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))
            f = _shin_face(10)
            z = L(1.4, 1.7, u / .3)
            f = f.resize((int(f.width * z), int(f.height * z)))
            mettre(fr, f, W / 2 - f.width / 2, 960 - f.height / 2)
            shake = 8
        elif u < .75:
            fr = cam(w, 1.0, 540, 960)
            if u < .42:
                flash = .9 * (1 - (u - .3) / .12)
        else:
            fr = cam(w, L(1.5, 1.9, (u - .75) / .25), PX - 40, PY + 200)          # il ne reste que le masque
    elif sc == "tour":
        if u < .5:
            fr = cam(w, L(1.3, 1.6, u / .5), tete[0], tete[1] + 60)
        elif u < .8:
            fr = CS.gp_toi(t, "terreur", -1, w, L(1.05, 1.2, (u - .5) / .3))
            shake = 3
        else:
            fr = Image.new("RGBA", (W, H), (8, 4, 4, 255))
            f = _shin_face(6)
            z = L(1.5, 1.8, (u - .8) / .2)
            f = f.resize((int(f.width * z), int(f.height * z)))
            mettre(fr, f, W / 2 - f.width / 2, 860 - f.height / 2)
            if u < .85:
                flash = 1 - (u - .8) / .05
            shake = 14
    else:
        fr = cam(w, L(1.0, 1.3, ease(u)), L(540, (face[0] + PX) / 2, u), L(1000, face[1] + 120, u))
        shake = 2
    fr = horreur(fr, t, dark, rouge)
    if flash:
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), max(0, min(1, flash)) * .8)
    return fr, shake
