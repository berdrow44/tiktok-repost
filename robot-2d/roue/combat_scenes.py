"""Histoire « combat » : le tueur (Godzilla) sort de la mer, le sauveur (Hulk) tombe du ciel, ils se battent, toi au milieu.
Monde 1080x1920 (x1). Plans larges = caméra sur le monde ; gros plans = compositions dédiées (têtes de face, visage du perso)."""
import math, random, functools, io
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import resvg_py
import episode as E
import pantins_monstres as M
import heros as HR
import scenes as SC
import histoire_decor as D

W, H = 1080, 1920
MER = 870          # ligne d'horizon de la mer
QUAI = 1220         # bord du quai


def _png(s):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s)))).convert("RGBA")


def _svg(b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{b}</svg>'


# ------------------------------------------------------------------ décor : port de nuit
@functools.lru_cache(maxsize=1)
def ciel():
    r = random.Random(4)
    et = "".join(f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, 900)}" r="{r.choice([1.5, 2, 2.5])}" fill="#fff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(90))
    sky = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050818"/><stop offset="1" stop-color="#26244a"/></linearGradient>'
           f'<radialGradient id="l"><stop offset="0" stop-color="#fff6d8"/><stop offset=".3" stop-color="#ffe9a8" stop-opacity=".35"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#g)"/>{et}<circle cx="860" cy="260" r="220" fill="url(#l)"/><circle cx="860" cy="260" r="75" fill="#fff3cf"/>')
    # ville lointaine sur l'autre rive
    x, b = -10, ""
    while x < W:
        w, h = r.randint(40, 90), r.randint(60, 230)
        b += f'<rect x="{x}" y="{MER - h}" width="{w}" height="{h}" fill="#141833"/>'
        for fy in range(MER - h + 10, MER - 10, 22):
            for fx in range(x + 6, x + w - 8, 16):
                if r.random() < .3:
                    b += f'<rect x="{fx}" y="{fy}" width="7" height="9" fill="#ffd77a" opacity=".8"/>'
        x += w + r.randint(0, 8)
    return _png(_svg(sky + b))


@functools.lru_cache(maxsize=1)
def mer():
    r = random.Random(6)
    s = (f'<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14264a"/><stop offset="1" stop-color="#050c1c"/></linearGradient></defs>'
         f'<rect x="0" y="{MER}" width="{W}" height="{QUAI - MER + 40}" fill="url(#m)"/>'
         f'<path d="M0,{MER} L{W},{MER}" stroke="#2c4a7a" stroke-width="4"/>')
    for i in range(14):   # reflet de lune
        y = MER + 12 + i * 22
        w = 140 - i * 6 + r.randint(-20, 20)
        s += f'<rect x="{860 - w / 2}" y="{y}" width="{w}" height="6" rx="3" fill="#fff3cf" opacity="{.5 - i * .03:.2f}"/>'
    return _png(_svg(s))


@functools.lru_cache(maxsize=1)
def bateau():
    s = ('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="300">'
         '<path d="M10,170 L410,170 L360,280 L60,280 Z" fill="#c43a2a" stroke="#05060c" stroke-width="7"/>'
         '<path d="M14,190 L406,190" stroke="#f4f1ea" stroke-width="12"/>'
         '<rect x="120" y="70" width="170" height="100" fill="#e8e4d6" stroke="#05060c" stroke-width="6"/>'
         '<rect x="140" y="90" width="40" height="34" fill="#9fd3f2" stroke="#05060c" stroke-width="4"/><rect x="200" y="90" width="40" height="34" fill="#9fd3f2" stroke="#05060c" stroke-width="4"/>'
         '<rect x="300" y="20" width="14" height="150" fill="#333"/><circle cx="307" cy="20" r="10" fill="#ff4040"/></svg>')
    return _png(s)


@functools.lru_cache(maxsize=1)
def quai():
    r = random.Random(8)
    s = f'<rect x="0" y="{QUAI}" width="{W}" height="{H - QUAI}" fill="#3b3630" stroke="#05060c" stroke-width="6"/>'
    s += f'<rect x="0" y="{QUAI}" width="{W}" height="26" fill="#5a524a" stroke="#05060c" stroke-width="5"/>'
    for y in range(QUAI + 70, H, 70):
        s += f'<path d="M0,{y} L{W},{y}" stroke="#2a2622" stroke-width="4"/>'
    for x in (90, 990):
        s += f'<path d="M{x - 26},{QUAI + 8} L{x + 26},{QUAI + 8} L{x + 20},{QUAI - 40} Q{x},{QUAI - 60} {x - 20},{QUAI - 40} Z" fill="#20242c" stroke="#05060c" stroke-width="5"/>'
    # caisses
    for x, y, c in ((40, 1360, "#a0642a"), (130, 1320, "#8a5422"), (60, 1260, "#b07030")):
        s += f'<rect x="{x}" y="{y}" width="110" height="100" fill="{c}" stroke="#05060c" stroke-width="6"/><path d="M{x},{y} L{x + 110},{y + 100} M{x + 110},{y} L{x},{y + 100}" stroke="#5a3410" stroke-width="5"/>'
    # barre de fer au sol
    s += f'<rect x="300" y="1530" width="260" height="20" rx="8" fill="#8a8f99" stroke="#05060c" stroke-width="5" transform="rotate(-8 430 1540)"/>'
    return _png(_svg(s))


def mettre(fond, im, x, y):
    x, y = int(x), int(y)
    sx, sy = max(0, -x), max(0, -y)
    if sx >= im.width or sy >= im.height or x >= fond.width or y >= fond.height:
        return
    fond.alpha_composite(im, (max(0, x), max(0, y)), (sx, sy))


# ------------------------------------------------------------------ pantins (rendus en cache)
GZ_S = 1.55
HK_S = .72


@functools.lru_cache(maxsize=64)
def _gz(pose, souffle=False):
    p = dict(pose)
    p["souffle"] = souffle
    vb = M.VB_GZ.split()
    return _png(M.svg(M.godzilla_svg(p), M.VB_GZ, int(float(vb[2]) * GZ_S), int(float(vb[3]) * GZ_S)))


@functools.lru_cache(maxsize=64)
def _hk(pose):
    vb = M.VB_HK.split()
    return _png(M.svg(M.hulk_svg(dict(pose)), M.VB_HK, int(float(vb[2]) * HK_S), int(float(vb[3]) * HK_S)))


def q(p, pas=3):
    return tuple(sorted((k, round(v / pas) * pas if isinstance(v, (int, float)) and not isinstance(v, bool) else v) for k, v in p.items()))


def godzilla(fond, hx, hy, pose, miroir=False):
    im = _gz(q(pose))
    if miroir:
        im = ImageOps.mirror(im)
        mettre(fond, im, hx - (1500 - 760) * GZ_S, hy - 560 * GZ_S)
    else:
        mettre(fond, im, hx - 760 * GZ_S, hy - 560 * GZ_S)


def hulk(fond, hx, hy, pose, rot=0):
    im = _hk(q(pose))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        mettre(fond, im, hx - im.width / 2, hy - im.height / 2)
    else:
        mettre(fond, im, hx - 460 * HK_S, hy - 560 * HK_S)


def toi(fond, x, pieds, h, pose, emo, regard=0, rot=0):
    p = SC.perso(h, **pose, emo=emo, regard=regard)
    if rot:
        p = p.rotate(rot, resample=Image.BICUBIC, expand=True)
    mettre(fond, p, x - p.width / 2, pieds - p.height * .958)


# ------------------------------------------------------------------ gros plans dédiés
@functools.lru_cache(maxsize=16)
def _gz_face(b):
    return _png(M.svg(M.godzilla_face(b / 10), M.VB_FACE, 1300, 1300))


@functools.lru_cache(maxsize=8)
def _toi_tete(emo, regard):
    return SC.perso(3400, emo=emo, regard=regard)


@functools.lru_cache(maxsize=2)
def _hulk_face():
    return E.icone(HR.hulk, 1250)


def lignes_vitesse(fr, t, n=22, col=(255, 255, 255, 110), vert=False):
    dr = ImageDraw.Draw(fr)
    rr = random.Random(int(t * 30))
    for _ in range(n):
        if vert:
            x = rr.uniform(0, W)
            y = rr.uniform(-300, H)
            dr.line([(x, y), (x, y + rr.uniform(250, 600))], fill=col, width=rr.choice([3, 5, 7]))
        else:
            y = rr.uniform(0, H)
            x = rr.uniform(-200, W)
            dr.line([(x, y), (x + rr.uniform(180, 420), y)], fill=col, width=rr.choice([3, 5]))


def gp_godzilla(t, b, z=1.0, lueur=0.0, fond_col=(10, 14, 30)):
    fr = Image.new("RGBA", (W, H), fond_col + (255,))
    if lueur:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([140, 1000, 940, 1700], fill=(120, 210, 255, int(220 * lueur)))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(80)))
    f = _gz_face(int(round(b * 10)))
    s = 1.3 * z
    f = f.resize((int(f.width * s), int(f.height * s)), Image.BILINEAR)
    mettre(fr, f, W / 2 - f.width / 2, 980 - f.height / 2)
    if lueur:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([340, 1180, 740, 1520], fill=(200, 240, 255, int(255 * lueur)))
        fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    return fr


def gp_toi(t, emo, regard=0, fond=None, z=1.0, dy=0):
    fr = fond.filter(ImageFilter.GaussianBlur(14)) if fond is not None else Image.new("RGBA", (W, H), (20, 20, 40, 255))
    p = _toi_tete(emo, regard)
    if z != 1:
        p = p.resize((int(p.width * z), int(p.height * z)), Image.BILINEAR)
    # tête : centre à ~ (0.5 w, 0.25 h) de la boîte du perso
    mettre(fr, p, W / 2 - p.width / 2, 900 + dy - p.height * .255)
    return fr


def gp_hulk(t, z=1.0):
    fr = Image.new("RGBA", (W, H), (20, 60, 20, 255))
    rr = Image.new("RGBA", (1800, 1800), (0, 0, 0, 0))
    d = ImageDraw.Draw(rr)
    for i in range(16):
        a = math.radians(i * 22.5 + t * 40)
        d.polygon([(900, 900), (900 + 1300 * math.cos(a - .09), 900 + 1300 * math.sin(a - .09)), (900 + 1300 * math.cos(a + .09), 900 + 1300 * math.sin(a + .09))], fill=(90, 200, 70, 120))
    mettre(fr, rr, W / 2 - 900, 960 - 900)
    f = _hulk_face()
    if z != 1:
        f = f.resize((int(f.width * z), int(f.height * z)), Image.BILINEAR)
    mettre(fr, f, W / 2 - f.width / 2, 960 - f.height / 2)
    return fr


def cam(img, z, cx, cy):
    w, h = W / z, H / z
    cx = min(max(cx, w / 2), W - w / 2)
    cy = min(max(cy, h / 2), H - h / 2)
    return img.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BILINEAR)


L, ease = SC.lerp, SC.ease
RND = random.Random(11)
GOUTTES = [(RND.uniform(-260, 260), RND.uniform(-1500, -500), RND.uniform(8, 22)) for _ in range(90)]
BULLES = [(RND.uniform(150, 650), RND.uniform(0, 1), RND.uniform(6, 18)) for _ in range(40)]
DEBRIS = [(RND.uniform(-500, 500), RND.uniform(-900, -300), RND.uniform(10, 26)) for _ in range(50)]


def eclabousse(fr, x0, y0, e, k=1.0):
    dr = ImageDraw.Draw(fr)
    for vx, vy, r in GOUTTES:
        x, y = x0 + vx * k * e * 2.2, y0 + vy * k * e + 1600 * e * e
        if y < y0 + 50:
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(190, 225, 255, 220))


def vagues(fr, t, fort=0.0):
    dr = ImageDraw.Draw(fr)
    rr = random.Random(5)
    for i in range(40):
        y = MER + 20 + rr.uniform(0, QUAI - MER - 40)
        x = (rr.uniform(0, W) + t * rr.uniform(20, 60)) % (W + 200) - 100
        w = rr.uniform(40, 120) * (1 + fort)
        dy = math.sin(t * 3 + i) * (3 + 14 * fort)
        dr.arc([x, y + dy, x + w, y + dy + 20], 200, 340, fill=(120, 170, 230, 160), width=4)


# ------------------------------------------------------------------ une image de l'histoire
GZX = 300       # hanche de Godzilla (x)
GZY = 1250      # hanche quand il est sorti
TOIX, TOIP = 560, 1780
HKX, HKY = 860, 1470


def image(sc, e, d, t, P):
    u = e / max(.1, d)
    shake = 0
    gzy, gzp, gz_mir, souffle = None, dict(tail1=math.sin(t * 2) * 6, tail2=math.sin(t * 2.4) * 10, neck=math.sin(t * 1.7) * 3), False, 0.0
    hk = None          # (x, y, pose, rot)
    ty, tpose, temo, tregard, trot = TOIP, {}, "calme", 0, 0
    tx = TOIX
    bat_rot, bat_dy = 0, 0
    flash = 0
    world_extra = []

    if sc == "port":
        tx = L(200, TOIX, min(1, u * 1.1))
        tpose = SC.pose_marche(t)
    elif sc == "eau":
        temo, tregard = ("inquiet" if u < .6 else "peur"), -1
    elif sc == "sort":
        k = E.ease_out(min(1, u / .6), 2) if hasattr(E, "ease_out") else min(1, u / .6)
        gzy = L(2350, GZY, k)
        gzp.update(neck=-10 + 14 * k, jaw=8 * k, armF=-20, armB=-10)
        temo, tregard = "terreur", -1
        tpose = dict(bg=-20, bd=20)
        shake = 14 * (1 - k) + 4
    elif sc == "souffle":
        gzy = GZY
        souffle = min(1, u / .9)
        gzp.update(neck=6, jaw=6 + 24 * souffle, glow=souffle, armF=-30, armB=-20)
        temo, tregard = "terreur", -1
        tpose = dict(bg=150, bd=-150)
        shake = 4 + 10 * souffle
    elif sc == "hulk":
        gzy = GZY
        temo = "terreur"
        tpose = dict(bg=150, bd=-150)
        if u < .3:   # chute
            f = u / .3
            hk = (HKX - 40, L(-700, 620, f * f), dict(shF=170, elF=-10, shB=-170, elB=10, thF=-20, thB=20, jaw=20), 0)
            gzp.update(neck=6, jaw=30, glow=1)
            souffle = 1
        elif u < .6:  # coup de poing
            f = (u - .3) / .3
            hk = (L(760, 640, ease(f)), 640, dict(shF=L(40, 100, ease(f * 2)), elF=L(-80, 0, ease(f * 2)), shB=-30, elB=-40, thF=30, shinF=-40, thB=-20, jaw=30, body=-12), 0)
            gzp.update(neck=-28 * ease(f * 2), jaw=10, body=-6 * ease(f * 2), armF=-60, armB=-40)
            if .1 < f < .3:
                flash = 1 - (f - .1) / .2
            shake = 22 if f > .1 else 0
        else:        # face à face
            hk = (HKX, HKY, dict(shF=-20 + math.sin(t * 9) * 10, elF=-70, shB=20, elB=-60, jaw=30, head=-6, thF=10, thB=-10), 0)
            gzp.update(neck=-4, jaw=18 + math.sin(t * 8) * 6, armF=-40)
            tregard = 1 if int(t * 2) % 2 else -1
    elif sc == "combat":
        gzy = GZY
        temo = "terreur"
        if u < .35:     # Godzilla se retourne : coup de queue
            f = u / .35
            gz_mir = f > .15
            gzp.update(tail1=L(-30, 25, ease(f)), tail2=L(-20, 30, ease(f)), neck=0, jaw=20)
            hit = f > .55
            if not hit:
                hk = (HKX, HKY, dict(shF=-20, elF=-70, shB=20, elB=-60, jaw=30), 0)
            else:
                g_ = (f - .55) / .45
                hk = (L(HKX, 960, g_), L(1150, 1050, g_) - 300 * math.sin(g_ * math.pi), dict(shF=120, shB=-120, thF=40, thB=-40, jaw=30), L(0, -260, g_))
                shake = 18 * (1 - g_)
            tpose = dict(bg=150, bd=-150)
        elif u < .55:   # Hulk s'écrase dans le bateau
            f = (u - .35) / .2
            hk = (960, 1190, dict(shF=160, shB=-160, thF=50, thB=-50, jaw=30), -200)
            bat_rot, bat_dy = 14 * min(1, f * 3), 40 * min(1, f * 3)
            shake = 20 * (1 - f)
            flash = max(0, 1 - f * 4) * .6
            world_extra.append(("plouf", 960, MER + 60, f))
        elif u < .78:   # Godzilla rugit, plaques allumées
            f = (u - .55) / .23
            gzp.update(neck=-14, jaw=30, glow=.5 + .5 * math.sin(t * 10), armF=-50, armB=-40)
            hk = (960, 1190, dict(shF=160, shB=-160, thF=50, thB=-50, jaw=30), -200)
            bat_rot, bat_dy = 14, 40
            shake = 10
        else:           # toi, coincé au milieu
            hk = (HKX - 60, HKY - 40, dict(shF=-30, elF=-80, shB=30, elB=-60, jaw=30, thF=10), 0)
            bat_rot, bat_dy = 14, 40
            gzp.update(neck=-4, jaw=14)
            tregard = 1 if int(t * 2.5) % 2 else -1
    elif sc == "choix":
        gzy = GZY
        gzp.update(neck=-4, jaw=12 + math.sin(t * 6) * 8, glow=.4 + .4 * math.sin(t * 5), armF=-40)
        hk = (HKX - 60, HKY - 40, dict(shF=-30 + math.sin(t * 7) * 10, elF=-80, shB=30, elB=-60, jaw=30, thF=10), 0)
        bat_rot, bat_dy = 14, 40
        temo, tregard = "terreur", (1 if int(t * 1.5) % 2 else -1)
        tpose = dict(bg=-30, bd=30)

    # ---------- monde
    w = ciel().copy()
    if gzy is not None:
        godzilla(w, GZX, gzy + math.sin(t * 2) * 6, gzp, gz_mir)
        if souffle > .1 and not gz_mir:
            mx, my = GZX + 230 * GZ_S, gzy - 400 * GZ_S
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            r = 40 + 90 * souffle + math.sin(t * 30) * 10
            ImageDraw.Draw(g).ellipse([mx - r, my - r, mx + r, my + r], fill=(160, 230, 255, int(200 * souffle)))
            w.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
    w.alpha_composite(mer())
    vagues(w, t, 1.0 if sc in ("sort", "combat") else .2)
    b = bateau()
    if bat_rot:
        b = b.rotate(bat_rot, resample=Image.BICUBIC, expand=True)
    mettre(w, b, 700, MER - 110 + bat_dy)
    if sc == "eau":
        dr = ImageDraw.Draw(w)
        for x0, ph, r in BULLES:
            k = (ph + e * .7) % 1
            y = QUAI - 40 - k * (QUAI - MER - 60)
            rr_ = r * (1 + u * 1.5)
            dr.ellipse([x0 - rr_, y - rr_, x0 + rr_, y + rr_], outline=(170, 210, 255, 220), width=3)
        if u > .5:
            dr.ellipse([GZX - 260 * u, MER + 10, GZX + 260 * u, MER + 80], fill=(170, 210, 255, 90))
    if sc == "sort" and u < .9:
        eclabousse(w, GZX + 100, MER + 20, e, 1.3)
    for kind, x, y, f in world_extra:
        if kind == "plouf":
            eclabousse(w, x, y, f * .9, 1.0)
    w.alpha_composite(quai())
    if hk:
        hulk(w, hk[0], hk[1], hk[2], hk[3])
    if sc == "hulk" and .3 <= u < .45:
        dr = ImageDraw.Draw(w)
        for vx, vy, r in DEBRIS:
            f = (u - .3) / .15
            x, y = 560 + vx * f, 640 + vy * f * .3
            dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 180, 200))
    toi(w, tx, ty - abs(math.sin(t * 7)) * (6 if sc == "port" else 0), 300, tpose, temo, tregard, trot)

    # ---------- plans
    face = (tx, ty - 260)
    gz_tete = (GZX + 150 * GZ_S, (gzy or GZY) - 420 * GZ_S)
    fr = None
    if sc == "port":
        if u < .45:
            fr = cam(w, L(1.0, 1.08, u / .45), 540, L(700, 960, ease(u / .45)))          # descend du ciel au port
        else:
            fr = cam(w, 1.7, tx + 80, 1500)                                              # suivi du perso
    elif sc == "eau":
        if u < .35:
            fr = cam(w, 1.6, 380, 1320)                                                  # la mer qui bouillonne
            shake = 3
        elif u < .65:
            fr = gp_toi(t, temo, -1, w, L(1.0, 1.08, (u - .35) / .3))                    # gros plan visage
        else:
            fr = cam(w, L(1.0, 1.1, (u - .65) / .35), 540, 1100)
            shake = 8
    elif sc == "sort":
        if u < .6:
            fr = cam(w, L(1.25, 1.0, ease(u / .6)), 500, L(1350, 960, ease(u / .6)))     # contre-plongée qui monte
        elif u < .82:
            fr = gp_godzilla(t, .35, L(1.0, 1.15, (u - .6) / .22))                       # face à face
            shake = 10
        else:
            fr = gp_toi(t, "terreur", -1, w, 1.1)
            shake = 6
    elif sc == "souffle":
        if u < .3:
            fr = cam(w, 2.0, GZX - 40, gz_tete[1] + 200)                                 # plaques qui s'allument
        elif u < .65:
            fr = gp_godzilla(t, L(.3, 1, (u - .3) / .35), L(1.0, 1.25, (u - .3) / .35), lueur=souffle)
        else:
            fr = cam(w, L(1.05, 1.4, ease((u - .65) / .35)), L(540, face[0] - 60, (u - .65) / .35), L(1000, 1350, (u - .65) / .35))
    elif sc == "hulk":
        if u < .3:
            fr = cam(w, 1.15, 700, L(700, 900, u / .3))                                 # il tombe du ciel
            lignes_vitesse(fr, t, 26, vert=True)
        elif u < .6:
            fr = cam(w, L(1.6, 1.35, (u - .3) / .3), 600, 720)                            # le coup de poing
            if (u - .3) / .3 < .25:
                lignes_vitesse(fr, t, 20)
        elif u < .78:
            fr = gp_hulk(t, L(1.0, 1.12, (u - .6) / .18))                                 # Hulk rugit
            shake = 12
        else:
            fr = cam(w, L(1.0, 1.08, (u - .78) / .22), 540, 980)                          # face à face
    elif sc == "combat":
        if u < .35:
            fr = cam(w, 1.05, 560, 1000)
            if u > .1:
                lignes_vitesse(fr, t, 16)
        elif u < .55:
            fr = cam(w, L(1.9, 1.6, (u - .35) / .2), 880, 1150)                           # crash dans le bateau
        elif u < .78:
            fr = gp_godzilla(t, 1.0, L(1.15, 1.0, (u - .55) / .23), lueur=.7)
            shake = 16
        else:
            fr = cam(w, L(1.3, 1.6, ease((u - .78) / .22)), face[0], face[1] + 60)        # toi au milieu
    else:  # choix
        fr = cam(w, L(1.0, 1.35, ease(u)), L(540, face[0], u), L(1000, face[1] + 100, u))
        shake = 3
    if flash:
        fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .7 * flash)
    if sc in ("souffle", "choix") or (sc == "hulk" and u < .3):
        fr.alpha_composite(Image.new("RGBA", (W, H), (60, 150, 255, int(30 * (souffle or .5)))))
    fr.alpha_composite(D.vignette())
    return fr, shake
