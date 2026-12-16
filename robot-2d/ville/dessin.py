"""Série « Dans cette ville » : personnages en blocs (style jeu de construction) et ville, dessinés en code (SVG).
Format vertical. Décor 1188 x 2112 (10 % de marge pour la caméra), le sol des personnages est à y = SOL."""
import math, random

DW, DH = 1188, 2112
SOL = 1560
OUT = "#2b2622"


def _sh(c, f):
    h = c.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 1:
        r, g, b = (int(v + (255 - v) * (f - 1)) for v in (r, g, b))
    else:
        r, g, b = (int(v * f) for v in (r, g, b))
    return "#%02x%02x%02x" % (r, g, b)


def _st(fill, w=5):
    return f'fill="{fill}" stroke="{OUT}" stroke-width="{w}" stroke-linejoin="round"'


# ------------------------------------------------------------------ personnage en blocs
def bloc(p, ouverts=True, bouche=0, bras="bas", emo="joie"):
    """Personnage en blocs dans une boîte 400 x 900, pieds à y=900, centre x=200."""
    peau = p.get("peau", "#f2c9a0")
    haut, bas = p.get("haut", "#24314f"), p.get("bas", "#1f2740")
    s = ""
    # jambes
    for x in (128, 206):
        s += f'<rect x="{x}" y="640" width="66" height="250" rx="6" {_st(bas)}/><rect x="{x - 2}" y="850" width="70" height="50" rx="8" {_st(p.get("chaussures", "#1b1b1f"))}/>'
    # torse
    s += f'<rect x="110" y="380" width="180" height="270" rx="12" {_st(haut)}/>'
    s += f'<rect x="110" y="380" width="30" height="270" rx="10" fill="{_sh(haut, .8)}" opacity=".6"/>'
    if p.get("veste"):
        s += f'<path d="M200,382 L160,382 L180,470 Z M200,382 L240,382 L220,470 Z" fill="#f4f1ea" stroke="{OUT}" stroke-width="3"/>'
        s += f'<path d="M196,400 L204,400 L206,470 L194,470 Z" fill="#7a2b2b"/>'
    if p.get("echarpe"):  # écharpe tricolore de maire
        s += ('<path d="M118,395 L150,385 L285,615 L255,632 Z" fill="#1f4fbf" stroke="#2b2622" stroke-width="3"/>'
              '<path d="M150,385 L178,380 L290,580 L285,615 Z" fill="#f4f4f4"/>'
              '<path d="M108,420 L118,395 L255,632 L232,640 Z" fill="#d62f2f"/>')
    if p.get("tablier"):
        s += f'<path d="M135,470 L265,470 L275,660 L125,660 Z" fill="{p["tablier"]}" stroke="{OUT}" stroke-width="4"/>'
    if p.get("bandes"):  # pompier
        s += '<rect x="112" y="560" width="176" height="18" fill="#f2d24a"/><rect x="112" y="600" width="176" height="18" fill="#f2d24a"/>'
    # bras
    for sd in (-1, 1):
        x = 52 if sd < 0 else 290
        if bras == "haut" and sd > 0:  # bras levé (salut / montre)
            s += f'<rect x="{x}" y="170" width="58" height="250" rx="8" {_st(haut)}/>'
            s += f'<rect x="{x + 2}" y="120" width="54" height="56" rx="10" {_st(peau)}/>'
        elif bras == "pointe" and sd > 0:
            s += f'<rect x="{x}" y="395" width="200" height="58" rx="8" {_st(haut)}/><rect x="{x + 190}" y="392" width="58" height="62" rx="10" {_st(peau)}/>'
        else:
            s += f'<rect x="{x}" y="390" width="58" height="230" rx="8" {_st(haut)}/><rect x="{x + 2}" y="610" width="54" height="56" rx="10" {_st(peau)}/>'
    # cou + tête carrée
    s += f'<rect x="170" y="350" width="60" height="40" {_st(peau, 4)}/>'
    s += f'<rect x="98" y="120" width="204" height="240" rx="26" {_st(peau)}/>'
    s += f'<rect x="98" y="120" width="34" height="240" rx="20" fill="{_sh(peau, .88)}" opacity=".7"/>'
    # cheveux / barbe
    ch = p.get("cheveux", "#7a7a80")
    if p.get("coiffure", "court") == "court":
        s += f'<path d="M92,200 L92,130 Q92,104 120,104 L280,104 Q308,104 308,130 L308,200 L284,200 L284,150 L116,150 L116,200 Z" {_st(ch)}/>'
    elif p["coiffure"] == "long":
        s += f'<path d="M86,330 L86,128 Q86,100 116,100 L284,100 Q314,100 314,128 L314,330 L286,330 L286,152 L114,152 L114,330 Z" {_st(ch)}/>'
    if p.get("barbe"):
        s += f'<path d="M98,280 L98,330 Q98,362 130,362 L270,362 Q302,362 302,330 L302,280 L262,280 L262,318 L138,318 L138,280 Z" {_st(p["barbe"])}/>'
    # visage
    ey = 230
    if ouverts:
        for x in (158, 242):
            s += f'<rect x="{x - 11}" y="{ey - 16}" width="22" height="32" rx="11" fill="#1d1b1a"/><circle cx="{x + 4}" cy="{ey - 7}" r="5" fill="#fff"/>'
    else:
        for x in (158, 242):
            s += f'<path d="M{x - 14},{ey} Q{x},{ey + 8} {x + 14},{ey}" stroke="#1d1b1a" stroke-width="6" fill="none" stroke-linecap="round"/>'
    by = ey - 42 + (8 if emo == "colere" else 0)
    tilt = {"colere": 10, "triste": -8, "surpris": -4}.get(emo, 0)
    for x, sg in ((158, 1), (242, -1)):
        s += f'<path d="M{x - 20},{by - tilt * sg * -1 if False else by + (tilt if sg > 0 else -tilt) * -0.5} L{x + 20},{by + (tilt if sg > 0 else -tilt) * 0.5}" stroke="{_sh(ch, .7)}" stroke-width="9" stroke-linecap="round"/>'
    my = 296 if not p.get("barbe") else 292
    if bouche == 0:
        if emo in ("triste",):
            s += f'<path d="M176,{my + 8} Q200,{my - 8} 224,{my + 8}" stroke="#1d1b1a" stroke-width="6" fill="none" stroke-linecap="round"/>'
        else:
            s += f'<path d="M172,{my - 4} Q200,{my + 18} 228,{my - 4}" stroke="#1d1b1a" stroke-width="6" fill="none" stroke-linecap="round"/>'
    else:
        h = 16 if bouche == 1 else 30
        s += f'<path d="M170,{my - 6} Q200,{my - 2} 230,{my - 6} Q226,{my + h} 200,{my + h + 4} Q174,{my + h} 170,{my - 6} Z" fill="#6b2420" stroke="#1d1b1a" stroke-width="4"/>'
    # chapeaux
    c = p.get("chapeau")
    if c == "toque":
        s += f'<rect x="120" y="70" width="160" height="60" {_st("#ffffff")}/><circle cx="140" cy="45" r="42" {_st("#ffffff")}/><circle cx="200" cy="30" r="48" {_st("#ffffff")}/><circle cx="260" cy="45" r="42" {_st("#ffffff")}/><rect x="122" y="60" width="156" height="40" fill="#fff"/>'
    elif c == "casque_pompier":
        s += f'<path d="M80,150 Q80,40 200,40 Q320,40 320,150 L345,160 L55,160 Z" {_st("#d8282b")}/><rect x="180" y="60" width="40" height="70" rx="6" fill="#f2d24a" stroke="{OUT}" stroke-width="3"/>'
    elif c == "casquette":
        s += f'<path d="M92,140 Q92,70 200,70 Q308,70 308,140 Z" {_st(p.get("couleur_chapeau", "#2f6bd0"))}/><rect x="200" y="128" width="150" height="24" rx="10" {_st(p.get("couleur_chapeau", "#2f6bd0"))}/>'
    return f'<g>{s}</g>'


def bloc_svg(p, **kw):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 920" width="400" height="920">{bloc(p, **kw)}</svg>'


PERSOS = {
    "maire": dict(peau="#f2c9a0", haut="#26304d", bas="#1f2740", cheveux="#8d8d93", barbe="#8d8d93", echarpe=True, veste=True),
    "maire_boulanger": dict(peau="#f2c9a0", haut="#f4f1ea", bas="#1f2740", cheveux="#8d8d93", barbe="#8d8d93", chapeau="toque", tablier="#e8d9b8"),
    "maire_pompier": dict(peau="#f2c9a0", haut="#1d2333", bas="#1d2333", cheveux="#8d8d93", barbe="#8d8d93", chapeau="casque_pompier", bandes=True),
}


# ------------------------------------------------------------------ ville
def _nuage(x, y, k):
    return "".join(f'<circle cx="{x + dx * k}" cy="{y + dy * k}" r="{r * k}" fill="#ffffff"/>'
                   for dx, dy, r in ((0, 0, 60), (70, -30, 75), (150, 0, 60), (75, 20, 60)))


def _maison(x, y, w, h, mur, toit, rnd, enseigne=None):
    s = f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" {_st(mur, 4)}/>'
    s += f'<path d="M{x - 18},{y - h + 4} L{x + w / 2},{y - h - w * .42} L{x + w + 18},{y - h + 4} Z" {_st(toit, 4)}/>'
    for i in range(2):
        wx = x + 18 + i * (w - 72)
        s += f'<rect x="{wx}" y="{y - h + 30}" width="36" height="40" fill="#9fd3f2" stroke="{OUT}" stroke-width="3"/>'
    s += f'<rect x="{x + w / 2 - 18}" y="{y - 60}" width="36" height="60" fill="{_sh(mur, .6)}" stroke="{OUT}" stroke-width="3"/>'
    return s


def _fanions(y, x0, x1, rnd, creux=60):
    cols = ["#e94b4b", "#f2b632", "#3fb37f", "#3b8fe0", "#b05ad9", "#ff8a3d"]
    s = f'<path d="M{x0},{y} Q{(x0 + x1) / 2},{y + creux * 2} {x1},{y}" stroke="#5a4a3a" stroke-width="3" fill="none"/>'
    n = int((x1 - x0) / 46)
    for i in range(1, n):
        t = i / n
        x = x0 + (x1 - x0) * t
        yy = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + creux * 2) + t * t * y
        s += f'<path d="M{x - 15},{yy} L{x + 15},{yy} L{x},{yy + 34} Z" fill="{cols[i % len(cols)]}"/>'
    return s


def ville(rnd=None, vide=True):
    """Rue de la ville en vue de face (format vertical)."""
    rnd = rnd or random.Random(3)
    d = ('<linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fb4f0"/><stop offset="1" stop-color="#cfeaff"/></linearGradient>'
         '<linearGradient id="herbe" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7ccf5a"/><stop offset="1" stop-color="#58b346"/></linearGradient>')
    s = f'<rect width="{DW}" height="{DH}" fill="url(#ciel)"/>'
    s += _nuage(120, 260, 1.1) + _nuage(760, 180, .9) + _nuage(520, 480, .7)
    # maisons lointaines (petites, pastel)
    hy = 1180
    for x in range(-40, DW, 150):
        s += _maison(x + rnd.uniform(-10, 10), hy, 120, rnd.uniform(90, 140),
                     rnd.choice(["#f3d9a4", "#f2b8b0", "#bfe0c9", "#c9d4f2", "#f6e7c8"]), rnd.choice(["#d9534f", "#4a6fb3", "#7d5aa6"]), rnd)
    s += f'<rect x="0" y="{hy}" width="{DW}" height="{DH - hy}" fill="url(#herbe)"/>'
    # route en perspective
    s += f'<path d="M{DW / 2 - 70},{hy} L{DW / 2 + 70},{hy} L{DW / 2 + 520},{DH} L{DW / 2 - 520},{DH} Z" fill="#5d6068"/>'
    s += f'<path d="M{DW / 2 - 95},{hy} L{DW / 2 - 70},{hy} L{DW / 2 - 520},{DH} L{DW / 2 - 600},{DH} Z" fill="#d9d4c8"/>'
    s += f'<path d="M{DW / 2 + 95},{hy} L{DW / 2 + 70},{hy} L{DW / 2 + 520},{DH} L{DW / 2 + 600},{DH} Z" fill="#d9d4c8"/>'
    for i in range(7):
        t0, t1 = (i / 7) ** 1.6, ((i + .5) / 7) ** 1.6
        y0, y1 = hy + (DH - hy) * t0, hy + (DH - hy) * t1
        w0, w1 = 4 + 18 * t0, 4 + 18 * t1
        s += f'<path d="M{DW / 2 - w0},{y0} L{DW / 2 + w0},{y0} L{DW / 2 + w1},{y1} L{DW / 2 - w1},{y1} Z" fill="#f4f1ea"/>'
    # place du maire (cercle orange) et lampadaires
    s += f'<ellipse cx="{DW / 2}" cy="{SOL + 10}" rx="330" ry="70" fill="#e9d9b4" stroke="#e07a2f" stroke-width="16"/>'
    for x in (150, DW - 150):
        s += f'<rect x="{x - 7}" y="{1150}" width="14" height="430" fill="#3b3b44"/><circle cx="{x}" cy="1150" r="22" fill="#fff6c8" stroke="{OUT}" stroke-width="3"/>'
    s += _fanions(900, -20, DW + 20, rnd, 70) + _fanions(1010, -20, DW + 20, rnd, 50)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{DW}" height="{DH}" viewBox="0 0 {DW} {DH}"><defs>{d}</defs>{s}</svg>'


def panneau_svg(lignes=("BIENVENUE !", "1 ABONNÉ", "=", "1 HABITANT")):
    s = (f'<rect x="150" y="560" width="34" height="380" fill="#6b4a2f" stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="616" y="560" width="34" height="380" fill="#6b4a2f" stroke="{OUT}" stroke-width="5"/>'
         f'<rect x="40" y="60" width="720" height="540" rx="24" fill="#6b4a2f" stroke="{OUT}" stroke-width="6"/>'
         f'<rect x="66" y="86" width="668" height="488" rx="14" fill="#1f6b3a" stroke="#f4f1ea" stroke-width="6"/>')
    ys = (200, 320, 400, 510)
    tailles = (78, 104, 70, 104)
    for t, y, sz in zip(lignes, ys, tailles):
        s += f'<text x="400" y="{y}" font-family="Arial Black, Arial" font-weight="900" font-size="{sz}" fill="#f4f1ea" text-anchor="middle">{t}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 960" width="800" height="960">{s}</svg>'
