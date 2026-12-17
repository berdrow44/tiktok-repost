"""Mini-histoire : monde dessiné en 2x, caméra (gros plans, travellings, contre-plongées), perso animé.
Coordonnées « monde » = 1080 x 1920 ; rendu interne x2 pour des gros plans nets."""
import math, random, functools
from PIL import Image, ImageDraw
import episode as E
import creatures as C
import histoire_decor as D

W, H = 1080, 1920
K = 2  # sur-échantillonnage du monde
OUT = "#1e1a17"


# ------------------------------------------------------------------ perso animé (style blocs, poses libres)
def _st(f, w=6):
    return f'fill="{f}" stroke="{OUT}" stroke-width="{w}" stroke-linejoin="round"'


def perso_svg(jg=0, jd=0, bg=0, bd=0, emo="calme", ouverts=True, regard=0):
    """Boîte 400x920, pieds à y≈900. jg/jd : angles des jambes, bg/bd : angles des bras (degrés)."""
    peau, haut, bas, ch = "#f2c9a0", "#c4302b", "#26304d", "#2b1d14"
    s = ""
    def membre(x, y, ang, w, h, col, bout, bcol):
        return (f'<g transform="rotate({ang} {x + w / 2} {y})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" {_st(col)}/>'
                f'<rect x="{x - 2}" y="{y + h - 20}" width="{w + 4}" height="{bout}" rx="9" {_st(bcol)}/></g>')
    s += membre(128, 640, jg, 66, 230, bas, 48, "#f4f1ea")
    s += membre(206, 640, jd, 66, 230, bas, 48, "#f4f1ea")
    s += membre(52, 395, bg, 58, 230, haut, 56, peau)
    s += f'<rect x="110" y="380" width="180" height="270" rx="12" {_st(haut)}/><rect x="110" y="380" width="30" height="270" rx="10" fill="#a02420" opacity=".7"/>'
    s += f'<path d="M150,385 Q200,430 250,385" stroke="#8a1c18" stroke-width="10" fill="none"/>'
    s += membre(290, 395, bd, 58, 230, haut, 56, peau)
    s += f'<rect x="170" y="350" width="60" height="40" {_st(peau, 4)}/>'
    s += f'<rect x="98" y="120" width="204" height="240" rx="26" {_st(peau)}/><rect x="98" y="120" width="34" height="240" rx="20" fill="#e0b48a" opacity=".7"/>'
    s += f'<path d="M92,200 L92,130 Q92,100 122,100 L280,100 Q308,100 308,130 L308,180 L284,170 L284,150 L200,138 L116,150 L116,200 Z" {_st(ch)}/>'
    ey = 228
    rx = regard * 8
    if emo in ("peur", "terreur"):
        for x in (158, 242):
            s += f'<ellipse cx="{x}" cy="{ey}" rx="20" ry="24" fill="#fff" stroke="{OUT}" stroke-width="4"/><circle cx="{x + rx}" cy="{ey + 2}" r="{7 if emo == "terreur" else 9}" fill="#1d1b1a"/>'
        s += f'<path d="M136,{ey - 40} L178,{ey - 50} M264,{ey - 40} L222,{ey - 50}" stroke="#3a2418" stroke-width="9" stroke-linecap="round"/>'
        oy = 300
        s += f'<ellipse cx="200" cy="{oy}" rx="{22 if emo == "peur" else 30}" ry="{26 if emo == "peur" else 38}" fill="#5a1a1a" stroke="{OUT}" stroke-width="5"/>'
        s += f'<path d="M290,170 Q302,190 292,204 Q280,196 290,170 Z" fill="#9fd8ff" stroke="{OUT}" stroke-width="3"/>'
    else:
        if ouverts:
            for x in (158, 242):
                s += f'<rect x="{x - 11 + rx}" y="{ey - 16}" width="22" height="32" rx="11" fill="#1d1b1a"/><circle cx="{x + 4 + rx}" cy="{ey - 7}" r="5" fill="#fff"/>'
        else:
            for x in (158, 242):
                s += f'<path d="M{x - 14},{ey} Q{x},{ey + 8} {x + 14},{ey}" stroke="#1d1b1a" stroke-width="6" fill="none"/>'
        s += f'<path d="M136,{ey - 38} L178,{ey - 40} M264,{ey - 38} L222,{ey - 40}" stroke="#3a2418" stroke-width="9" stroke-linecap="round"/>'
        if emo == "inquiet":
            s += f'<path d="M176,302 Q200,292 224,302" stroke="#1d1b1a" stroke-width="6" fill="none" stroke-linecap="round"/>'
        else:
            s += f'<path d="M176,294 Q200,306 224,294" stroke="#1d1b1a" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -20 520 960" width="{{w}}" height="{{h}}">{s}</svg>'


@functools.lru_cache(maxsize=256)
def perso(h, jg=0, jd=0, bg=0, bd=0, emo="calme", ouverts=True, regard=0):
    sv = perso_svg(jg, jd, bg, bd, emo, ouverts, regard)
    w = int(h * 520 / 960)
    return E.png(sv.replace("{w}", str(w)).replace("{h}", str(h)))


def pose_marche(t, v=7):
    a = math.sin(t * v) * 22
    return dict(jg=round(a / 4) * 4, jd=round(-a / 4) * 4, bg=round(-a / 4) * 4, bd=round(a / 4) * 4)


def pose_course(t, v=14):
    a = math.sin(t * v) * 42
    return dict(jg=round(a / 6) * 6, jd=round(-a / 6) * 6, bg=round(-a * 1.3 / 6) * 6, bd=round(a * 1.3 / 6) * 6)


# ------------------------------------------------------------------ caméra
def cam(img, z, cx, cy):
    """img : monde x2. Zoom z, centre (cx, cy) en coordonnées monde."""
    w, h = W / z, H / z
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    box = tuple(int(v * K) for v in (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    return img.crop(box).resize((W, H), Image.BILINEAR)


def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ rendu d'une image de l'histoire
RND = random.Random(2)
ECLATS = [(RND.uniform(0, W), RND.uniform(700, 1400), RND.uniform(-300, 300), RND.uniform(-500, -100), RND.uniform(8, 22)) for _ in range(80)]
POUSS = [(RND.uniform(0, W), RND.uniform(-200, 1400), RND.uniform(2, 6), RND.uniform(80, 220)) for _ in range(90)]


def image(m, sc, e, d, t, P):
    """sc : clé de scène, e : temps dans la scène, d : durée de la scène. Renvoie (image 1080x1920, secousse)."""
    u = e / max(.1, d)
    G = 1250  # taille du monstre géant (monde)
    shake = 0
    # --- positions du monstre et du perso (monde)
    gy = None
    if sc == "apparait":
        gy = 1500 - 1480 * E.ease_out(min(1, u / .55), 2)
    elif sc in ("rugit", "court", "choix"):
        gy = (-30 if sc == "rugit" else 10) + math.sin(t * 2) * 10
    gx = -170
    px, ph, pose, emo, regard = 430, 430, {}, "calme", 0
    if sc == "rue":
        px = lerp(-100, 470, min(1, u))
        pose = pose_marche(t)
    elif sc == "tremble":
        emo, regard = ("inquiet" if u < .5 else "peur"), (-1 if u < .5 else 1)
    elif sc == "apparait":
        emo, regard = "peur", 1
        pose = dict(bg=-10, bd=10)
    elif sc == "rugit":
        emo = "terreur"
        pose = dict(bg=150, bd=-150)  # bras sur la tête
    elif sc == "court":
        px = lerp(380, 820, u)
        emo = "terreur"
        pose = pose_course(t)
    elif sc == "choix":
        px, emo = 560, "terreur"
        pose = pose_course(t, 6)
    # --- monde x2
    world = D.ciel2().copy()
    if gy is not None:
        gz = D.geant2(m, G)
        world.alpha_composite(gz, (int(gx * K), int(gy * K)))
        if sc == "rugit" and u > .1:
            dr = ImageDraw.Draw(world)
            a = min(1, (u - .1) / .2)
            mx, my = (gx + G * .82) * K, (gy + G * .63) * K
            dr.polygon([(mx, my), (W * K + 400, my - 700 * a), (W * K + 400, my + 500 * a)], fill=(170, 225, 255, int(90 * a)))
    world.alpha_composite(D.loin2(), (0, 0))
    world.alpha_composite(D.pres2(), (0, 0))
    bob = abs(math.sin(t * (14 if sc in ("court", "choix") else 7))) * (20 if sc in ("court", "choix") else 8)
    p = perso(ph * K, **pose, emo=emo, regard=regard)
    if sc in ("court", "choix"):
        p = p.rotate(-7, resample=Image.BICUBIC, expand=True)
    world.alpha_composite(p, (int((px - ph * 260 / 960) * K), int((1600 - ph - bob) * K)))
    # poussière qui tombe (séisme)
    if sc in ("tremble", "apparait"):
        dr = ImageDraw.Draw(world)
        for x0, y0, r, v in POUSS:
            y = (y0 + v * e) % 1500
            dr.ellipse([(x0 - r) * K, (y - r) * K, (x0 + r) * K, (y + r) * K], fill=(200, 190, 170, 140))
    # éclats de vitres
    if sc in ("rugit", "court") and t - P["rugit"] > .5:
        er = t - P["rugit"] - .5
        dr = ImageDraw.Draw(world)
        for x0, y0, vx, vy, sz in ECLATS:
            xx, yy = x0 + vx * er, y0 + vy * er + 900 * er * er
            if yy < H:
                dr.polygon([(xx * K, yy * K), ((xx + sz) * K, (yy + sz * .4) * K), ((xx + sz * .3) * K, (yy + sz) * K)], fill=(220, 240, 255, 230))
    # --- plans (caméra) selon la scène
    eye = (gx + G * 283 / 400, (gy or 0) + G * 179 / 400)
    mouth = (gx + G * 290 / 400, (gy or 0) + G * 255 / 400)
    face = (px, 1600 - ph * .78)
    if sc == "rue":
        if u < .45:
            z, cx, cy = lerp(1.0, 1.15, u / .45), 540, lerp(960, 1100, u / .45)       # plan large
        else:
            z, cx, cy = 2.1, face[0], face[1] + 120                                   # suivi serré
    elif sc == "tremble":
        if u < .4:
            z, cx, cy = 2.8, face[0], face[1]                                         # gros plan visage
            shake = 5
        elif u < .7:
            z, cx, cy = 1.9, 820, 1100                                                # lampadaire / vitres qui tremblent
            shake = 12
        else:
            z, cx, cy = 1.0, 540, 960
            shake = 16
    elif sc == "apparait":
        if u < .55:
            z, cx, cy = 1.15, 540, lerp(1250, 700, ease(u / .55))                     # contre-plongée qui suit la tête
            shake = 8
        elif u < .8:
            z, cx, cy = 3.2, eye[0], eye[1]                                           # gros plan sur l'œil
        else:
            z, cx, cy = 2.4, face[0], face[1]                                         # réaction du perso
    elif sc == "rugit":
        if u < .45:
            z, cx, cy = lerp(2.0, 2.6, u / .45), mouth[0], mouth[1]                   # la gueule
            shake = 22
        else:
            z, cx, cy = lerp(1.25, 1.0, (u - .45) / .55), 540, 1000                   # vitres qui explosent
            shake = max(0, 26 * (1 - (u - .45) / .4))
    elif sc == "court":
        if u < .5:
            z, cx, cy = 1.7, px + 120, 1320                                           # travelling latéral
            shake = 3
        else:
            z, cx, cy = lerp(1.0, 1.12, (u - .5) / .5), 540, 980                      # plan large : le monstre derrière
            shake = 5
    else:  # choix
        z, cx, cy = lerp(1.2, 1.8, ease(u)), face[0], face[1] + 80
        shake = 3
    fr = cam(world, z, cx, cy)
    # vitesse : lignes de mouvement pendant le cri et la course
    if (sc == "rugit" and u < .45) or (sc == "court" and u < .5):
        dr = ImageDraw.Draw(fr)
        rr = random.Random(int(t * 30))
        for _ in range(18):
            y = rr.uniform(0, H)
            x = rr.uniform(-200, W)
            dr.line([(x, y), (x + rr.uniform(180, 420), y)], fill=(255, 255, 255, 90), width=rr.choice([3, 5]))
    if sc in ("court", "choix"):
        c = (255, 30, 30, 45) if int(t * 4) % 2 else (40, 80, 255, 45)
        fr.alpha_composite(Image.new("RGBA", (W, H), c))
    if sc == "rugit" and e < .25:
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .55 * (1 - e / .25))
    # vignette sombre
    fr.alpha_composite(D.vignette())
    return fr, shake
