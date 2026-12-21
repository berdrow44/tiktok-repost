"""Illustrations « La Bête du Gévaudan » (loup-garou, 1764-1767) dessinées en code (SVG -> PNG), même style que illus173.py
(contours épais, visages expressifs, halos, vignettage). Aucune IA d'image.
Bibliothèque reprise d'illus173.py (têtes, expressions, yeux, cheveux, grain, vignette) + bergère, chasseurs, roi, curé,
moutons, vaches, montagnes de Lozère, village, Versailles, registre… et la Bête (pelage roux, raie noire, queue immense).
Usage : python illusloup_garou.py <dossier>   -> img_00.png ... img_24.png (1080x1920), img_XX_1.png… = plan animé
"""
import os, sys, math, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resvg_py
from illus173 import W, H, OL, PEAU, PEAU_O, svg, g, taches, yeux, visage, cheveux, peau_details

RNG = random.Random(1764)
ROUX, ROUX_O, ROUX_C = "#a5512a", "#6e3016", "#d79a62"          # pelage de la Bête
GRIS, GRIS_O, GRIS_C = "#7d7a72", "#4c4a45", "#b9b4a8"          # loup gris d'Antoine
NOIR = "#1a0e08"
SERIF = "DejaVu Serif,serif"
SANS = "DejaVu Sans,Arial,sans-serif"

EXTRA = """<defs>
 <linearGradient id="cJour" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f97a8"/><stop offset="1" stop-color="#d2d6cc"/></linearGradient>
 <linearGradient id="cSoir" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#231c38"/><stop offset=".55" stop-color="#8a3d3a"/><stop offset="1" stop-color="#e08a46"/></linearGradient>
 <linearGradient id="cNuit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05070f"/><stop offset="1" stop-color="#1c2540"/></linearGradient>
 <radialGradient id="bougie" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffd890" stop-opacity=".75"/><stop offset=".5" stop-color="#ffb050" stop-opacity=".18"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
 <radialGradient id="oeil" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff59a" stop-opacity="1"/><stop offset=".35" stop-color="#ffb020" stop-opacity=".8"/><stop offset="1" stop-color="#ff6000" stop-opacity="0"/></radialGradient>
 <radialGradient id="flash" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fffbe0" stop-opacity="1"/><stop offset=".4" stop-color="#ffc040" stop-opacity=".7"/><stop offset="1" stop-color="#ff6000" stop-opacity="0"/></radialGradient>
 <radialGradient id="luneP" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#f4f0dc"/><stop offset="1" stop-color="#cfc8a8"/></radialGradient>
 <linearGradient id="dore" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b5226"/><stop offset="1" stop-color="#3a2a12"/></linearGradient>
</defs>"""


def S(*parts, vignette=True):
    return svg(EXTRA, *parts, vignette=vignette)


# ------------------------------------------------------------------ décors
def ciel(kind="jour"):
    o = f'<rect width="{W}" height="{H}" fill="url(#{dict(jour="cJour", soir="cSoir", nuit="cNuit")[kind]})"/>'
    if kind == "nuit":
        r = random.Random(5)
        o += "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, 900):.0f}" r="{r.uniform(1, 3):.1f}" fill="#dfe6ff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(70))
    return o


def lune(x, y, r=110):
    return (f'<circle cx="{x}" cy="{y}" r="{r * 3}" fill="url(#lune)"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#luneP)"/>'
            f'<circle cx="{x - r * .3}" cy="{y - r * .2}" r="{r * .18}" fill="#bdb593" opacity=".6"/><circle cx="{x + r * .35}" cy="{y + r * .3}" r="{r * .12}" fill="#bdb593" opacity=".6"/>')


def montagnes(y, kind="jour"):
    c = {"jour": ("#6f8290", "#56685a", "#455532"), "soir": ("#4a2c46", "#3a2434", "#2a1c22"), "nuit": ("#141a2c", "#0f1422", "#0a0d16")}[kind]
    o = f'<path d="M0 {y} Q160 {y - 260} 360 {y - 140} Q560 {y - 330} 780 {y - 170} Q940 {y - 280} 1080 {y - 120} L1080 {y + 200} L0 {y + 200} Z" fill="{c[0]}"/>'
    o += f'<path d="M0 {y + 80} Q240 {y - 120} 480 {y + 30} Q720 {y - 150} 1080 {y + 40} L1080 {y + 300} L0 {y + 300} Z" fill="{c[1]}"/>'
    for i in range(14):                                                  # sapins sur les crêtes
        x = (i * 83 + 30) % W
        yy = y + 40 + (i % 3) * 20
        o += f'<path d="M{x} {yy - 70} L{x + 22} {yy} L{x - 22} {yy} Z" fill="{c[2]}"/>'
    return o


def prairie(y, kind="jour"):
    c = {"jour": ("#58693a", "#3e4c26", "#7d8a4a"), "soir": ("#3a3224", "#2a2418", "#6a5634"), "nuit": ("#141a16", "#0c100c", "#22281e")}[kind]
    r = random.Random(y)
    o = f'<path d="M0 {y} Q540 {y - 60} 1080 {y} L1080 {H} L0 {H} Z" fill="{c[0]}"/>'
    o += f'<path d="M0 {y + 300} Q540 {y + 220} 1080 {y + 320} L1080 {H} L0 {H} Z" fill="{c[1]}" opacity=".6"/>'
    for _ in range(140):
        x, yy = r.uniform(0, W), r.uniform(y + 10, H)
        hh = 10 + (yy - y) * .05
        o += f'<path d="M{x:.0f} {yy:.0f} q{r.uniform(-6, 6):.0f} {-hh:.0f} {r.uniform(-10, 10):.0f} {-hh * 1.6:.0f}" stroke="{c[2]}" stroke-width="3" fill="none" opacity=".7"/>'
    for _ in range(4):                                                   # blocs de granite
        x, yy = r.uniform(40, W - 40), r.uniform(y + 40, y + 260)
        s = r.uniform(.6, 1.3)
        o += g(f'<path d="M-60 0 Q-70 -50 -20 -60 Q40 -70 60 -30 Q70 0 60 0 Z" fill="{"#8a877c" if kind == "jour" else "#3a3630"}" stroke="{OL}" stroke-width="5"/>'
               f'<path d="M-30 -50 Q0 -56 30 -44" stroke="#fff" stroke-width="4" opacity=".2" fill="none"/>', x, yy, s)
    return o


def herbes(y0, n=60, col="#2c3a1a", col2="#46582a", h=520, seed=1):
    r = random.Random(seed)
    o = ""
    for i in range(n):
        x = r.uniform(-40, W + 40)
        hh = r.uniform(.5, 1) * h
        b = r.uniform(-120, 120)
        w = r.uniform(14, 28)
        cc = col if i % 2 else col2
        o += (f'<path d="M{x - w:.0f} {y0} Q{x + b * .3:.0f} {y0 - hh * .6:.0f} {x + b:.0f} {y0 - hh:.0f} Q{x + b * .3 + w * .4:.0f} {y0 - hh * .55:.0f} {x + w:.0f} {y0} Z" '
              f'fill="{cc}" stroke="{OL}" stroke-width="3"/>')
    return o + f'<rect x="0" y="{y0}" width="{W}" height="{H - y0}" fill="{col}"/>'


def maison(x, y, s=1, nuit=False, fenetre=True):
    pierre = "#6d6a62" if not nuit else "#2a2a30"
    toit = "#3c3f44" if not nuit else "#16181e"
    o = (f'<rect x="-120" y="-160" width="240" height="160" fill="{pierre}" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M-145 -150 L0 -270 L145 -150 Z" fill="{toit}" stroke="{OL}" stroke-width="6"/>'
         '<path d="M-110 -170 L110 -170 M-80 -200 L80 -200 M-45 -230 L45 -230" stroke="#000" stroke-width="3" opacity=".4"/>'
         f'<rect x="-30" y="-90" width="60" height="90" fill="#3a2414" stroke="{OL}" stroke-width="5"/>')
    o += "".join(f'<rect x="{-110 + (i % 4) * 60}" y="{-150 + (i // 4) * 40}" width="54" height="34" fill="none" stroke="#000" stroke-width="2" opacity=".25"/>' for i in range(12))
    if fenetre:
        o += f'<rect x="50" y="-120" width="44" height="44" fill="{"#ffcf6a" if nuit else "#2a2e30"}" stroke="{OL}" stroke-width="5"/>'
        if nuit:
            o += '<circle cx="72" cy="-98" r="70" fill="url(#bougie)"/>'
    return g(o, x, y, s)


def eglise(x, y, s=1, nuit=False):
    pierre = "#76726a" if not nuit else "#2c2c32"
    return g(f'<rect x="-70" y="-420" width="140" height="420" fill="{pierre}" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M-85 -410 L0 -560 L85 -410 Z" fill="#3c3f44" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M0 -600 L0 -540 M-18 -582 L18 -582" stroke="{OL}" stroke-width="8"/>'
             f'<path d="M-30 -330 Q0 -370 30 -330 L30 -260 L-30 -260 Z" fill="#1a1a1e" stroke="{OL}" stroke-width="5"/>'
             f'<rect x="-200" y="-180" width="160" height="180" fill="{pierre}" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M-215 -170 L-120 -250 L-25 -170 Z" fill="#3c3f44" stroke="{OL}" stroke-width="6"/>', x, y, s)


def village(y, kind="jour"):
    n = kind == "nuit"
    return (maison(170, y, .7, n) + eglise(420, y + 10, .75, n) + maison(640, y + 20, .8, n) + maison(880, y, .65, n))


def versailles():
    o = '<rect width="1080" height="1920" fill="#3a2a14"/>'
    for i, x in enumerate((-60, 300, 660, 1020)):                       # arcades à miroirs dorées
        o += (f'<path d="M{x} 1250 L{x} 520 Q{x + 120} 360 {x + 240} 520 L{x + 240} 1250 Z" fill="#6f6650" stroke="#c9a23a" stroke-width="18"/>'
              f'<path d="M{x + 20} 1230 L{x + 20} 540 Q{x + 120} 400 {x + 220} 540 L{x + 220} 1230 Z" fill="#8f8a78" opacity=".55"/>'
              f'<path d="M{x + 40} 1200 L{x + 120} 560" stroke="#fff" stroke-width="10" opacity=".18"/>')
    o += '<rect x="0" y="0" width="1080" height="380" fill="#5a4620"/>'
    o += "".join(f'<circle cx="{x}" cy="300" r="40" fill="none" stroke="#c9a23a" stroke-width="8"/>' for x in range(60, 1080, 160))
    o += g('<path d="M-120 0 Q0 80 120 0" stroke="#c9a23a" stroke-width="10" fill="none"/>'                       # lustre
           + "".join(f'<path d="M{x} {abs(x) * .3:.0f} l0 -40" stroke="#fff3c0" stroke-width="10"/><circle cx="{x}" cy="{abs(x) * .3 - 44:.0f}" r="40" fill="url(#bougie)"/>' for x in range(-120, 121, 60))
           + '<path d="M0 -180 L0 40" stroke="#c9a23a" stroke-width="8"/>', 540, 200)
    o += '<path d="M0 1250 L1080 1250 L1080 1920 L0 1920 Z" fill="#6a4a26"/>'
    for i in range(0, 1080, 90):                                        # parquet
        o += f'<path d="M{i} 1250 L{i * 1.6 - 324:.0f} 1920" stroke="#3a2612" stroke-width="4"/>'
    for y in (1330, 1450, 1600, 1780):
        o += f'<path d="M0 {y} L1080 {y}" stroke="#3a2612" stroke-width="4"/>'
    return o


def interieur(lum_x=780, lum_y=760):
    o = '<rect width="1080" height="1920" fill="#1c1712"/>'
    for y in range(0, 1300, 110):                                       # mur de pierre
        for x in range(-((y // 110) % 2) * 90, 1080, 180):
            o += f'<rect x="{x + 4}" y="{y + 4}" width="172" height="102" rx="12" fill="#2b241c" stroke="#120e0a" stroke-width="6"/>'
    o += f'<circle cx="{lum_x}" cy="{lum_y}" r="700" fill="url(#bougie)"/>'
    return o


def bougie(x, y, s=1):
    return g('<circle cx="0" cy="-130" r="300" fill="url(#bougie)"/>'
             f'<rect x="-26" y="-110" width="52" height="150" fill="#efe6cc" stroke="{OL}" stroke-width="5"/>'
             '<path d="M-26 -100 q10 20 0 40" stroke="#d8ceb0" stroke-width="6" fill="none"/>'
             f'<path d="M0 -110 Q-22 -150 0 -200 Q22 -150 0 -110 Z" fill="#ffcf4a" stroke="#ff8a1a" stroke-width="4"/>'
             f'<ellipse cx="0" cy="44" rx="70" ry="18" fill="#6b5a3a" stroke="{OL}" stroke-width="5"/>', x, y, s)


# ------------------------------------------------------------------ personnages
def _sans_barbe(svg_):
    return re.sub(r'<circle cx="[-\d.]+" cy="[-\d.]+" r="1.8" fill="#3a2a20" opacity=".55"/>', "", svg_)


def oreilles():
    return "".join(f'<ellipse cx="{92 * sx}" cy="6" rx="16" ry="26" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>'
                   f'<path d="M{92 * sx} -10 q{8 * sx} 14 0 30" stroke="{PEAU_O}" stroke-width="4" fill="none"/>' for sx in (-1, 1))


def visage_face(expr, barbe=True):
    pd = peau_details(expr)
    return (f'<path d="M-90 -10 Q-92 -128 0 -132 Q92 -128 90 -10 Q86 92 0 108 Q-86 92 -90 -10 Z" fill="{PEAU}" stroke="{OL}" stroke-width="6"/>'
            '<path d="M30 -120 Q80 -100 86 -30 Q60 -70 30 -120 Z" fill="#fff" opacity=".18"/>'
            f'<path d="M-86 10 Q-80 80 0 104 Q-60 70 -66 10 Z" fill="{PEAU_O}" opacity=".45"/>'
            + (pd if barbe else _sans_barbe(pd)))


def tete_homme(expr, chapeau="tricorne", barbe=True, gris=False):
    o = oreilles() + visage_face(expr, barbe)
    ch = cheveux()
    if gris:
        ch = ch.replace("#2a1d16", "#8c8780").replace("#4a3426", "#b0aaa0").replace("#1a110c", "#6a655e")
    o += ch + visage(expr)
    if barbe == "longue":                                               # barbe grise de Jean Chastel
        o += ('<path d="M-84 20 Q-90 120 -40 150 Q0 175 40 150 Q90 120 84 20 Q70 70 30 80 Q0 70 -30 80 Q-70 70 -84 20 Z" fill="#7a746c" stroke="#141010" stroke-width="5"/>'
              + "".join(f'<path d="M{x} {90 + abs(x) * .2:.0f} q4 20 0 40" stroke="#5a554e" stroke-width="3" fill="none"/>' for x in range(-60, 61, 15))
              + '<path d="M-22 64 Q0 58 22 64" stroke="#141010" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if chapeau == "tricorne":
        o += (f'<path d="M-150 -96 Q-120 -130 0 -126 Q120 -130 150 -96 Q110 -110 70 -100 Q40 -200 0 -196 Q-40 -200 -70 -100 Q-110 -110 -150 -96 Z" fill="#1c1a1e" stroke="{OL}" stroke-width="6"/>'
              '<path d="M-150 -96 Q-160 -170 -100 -170 Q-40 -120 0 -196 Q40 -120 100 -170 Q160 -170 150 -96 Q80 -140 0 -134 Q-80 -140 -150 -96 Z" fill="#26232a" stroke="#141010" stroke-width="6"/>'
              '<path d="M-130 -110 Q0 -150 130 -110" stroke="#c9a23a" stroke-width="5" fill="none"/>')
    elif chapeau == "perruque":                                         # perruque poudrée du roi
        o += ('<path d="M-96 -30 Q-112 -150 0 -150 Q112 -150 96 -30 Q80 -100 0 -104 Q-80 -100 -96 -30 Z" fill="#efeae0" stroke="#141010" stroke-width="5"/>'
              + "".join(f'<ellipse cx="{sx * 112}" cy="{y}" rx="34" ry="24" fill="#efeae0" stroke="#141010" stroke-width="4"/>' for sx in (-1, 1) for y in (-40, 0, 40))
              + '<path d="M-60 -120 Q0 -140 60 -120" stroke="#c8c2b6" stroke-width="5" fill="none"/>')
    elif chapeau == "calotte":
        o += '<path d="M-60 -122 Q0 -150 60 -122 Q0 -112 -60 -122 Z" fill="#111" stroke="#141010" stroke-width="5"/>'
    return o


def tete_fille(expr):
    r = random.Random(3)
    o = ('<path d="M-100 -40 Q-130 140 -90 230 L90 230 Q130 140 100 -40 Z" fill="#5a3420" stroke="#141010" stroke-width="6"/>'   # cheveux dans le dos
         + oreilles() + visage_face(expr, barbe=False)
         + '<ellipse cx="-56" cy="34" rx="26" ry="14" fill="#e0706e" opacity=".35" filter="url(#doux)"/><ellipse cx="56" cy="34" rx="26" ry="14" fill="#e0706e" opacity=".35" filter="url(#doux)"/>'
         + '<path d="M-92 -30 Q-96 -120 0 -128 Q96 -120 92 -30 Q70 -90 30 -76 Q0 -100 -40 -74 Q-80 -86 -92 -30 Z" fill="#6a3e24" stroke="#141010" stroke-width="6"/>')
    for _ in range(26):
        x = r.uniform(-80, 80)
        o += f'<path d="M{x:.0f} {-120 + abs(x) * .3:.0f} q{r.uniform(-6, 6):.0f} 20 {r.uniform(-8, 8):.0f} 34" stroke="#8a5634" stroke-width="3" fill="none" opacity=".8"/>'
    o += visage(expr).replace('stroke-width="7" stroke-linecap', 'stroke-width="5" stroke-linecap')
    o += ('<path d="M-104 -64 Q-114 -176 0 -180 Q114 -176 104 -64 Q60 -122 0 -124 Q-60 -122 -104 -64 Z" fill="#ece6d6" stroke="#141010" stroke-width="6"/>'  # coiffe
          + "".join(f'<circle cx="{x}" cy="{-62 - (104 - abs(x)) * .55:.0f}" r="10" fill="#ece6d6" stroke="#141010" stroke-width="3"/>' for x in range(-100, 101, 25))
          + '<path d="M-60 -160 Q0 -176 60 -160" stroke="#c9c2b0" stroke-width="5" fill="none"/>')
    for i in range(6):                                                  # natte sur l'épaule
        o += f'<ellipse cx="{84 + i * 3}" cy="{120 + i * 38}" rx="22" ry="24" fill="#5a3420" stroke="#141010" stroke-width="4"/>'
    o += '<path d="M80 340 q10 14 30 8" stroke="#a3161a" stroke-width="8" fill="none"/>'
    return o


def bras(a, b, c, w=50, col="#e8e2d4", main=True):
    o = (f'<path d="M{a[0]} {a[1]} Q{b[0]} {b[1]} {c[0]} {c[1]}" fill="none" stroke="{OL}" stroke-width="{w + 12}" stroke-linecap="round"/>'
         f'<path d="M{a[0]} {a[1]} Q{b[0]} {b[1]} {c[0]} {c[1]}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
    if main:
        o += f'<circle cx="{c[0]}" cy="{c[1]}" r="30" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>'
    return o


def baton(x1, y1, x2, y2, lame=False):
    o = (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{OL}" stroke-width="24" stroke-linecap="round"/>'
         f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#8a6238" stroke-width="14" stroke-linecap="round"/>')
    if lame:
        a = math.atan2(y2 - y1, x2 - x1)
        ca, sa = math.cos(a), math.sin(a)
        p = lambda d, n: f"{x2 + ca * d - sa * n:.0f},{y2 + sa * d + ca * n:.0f}"
        o += f'<polygon points="{p(-10, -16)} {p(110, 0)} {p(-10, 16)}" fill="#d8dde2" stroke="{OL}" stroke-width="5"/>'
        o += f'<path d="M{p(-20, -20).replace(",", " ")} L{p(-20, 20).replace(",", " ")}" stroke="#5a3a1a" stroke-width="10"/>'
    return o


def bergere(expr="calme", pose="debout"):
    """origine = centre de la tête ; pieds vers y=990 (comme le prisonnier d'illus173)."""
    o = ""
    jupe, tablier, chale, corsage = "#6b4a2e", "#d8ccb0", "#9e2a22", "#3a2a22"
    if pose == "court":                                                 # jambes en pleine course
        o += (f'<path d="M-40 760 L-170 930" stroke="{OL}" stroke-width="58" stroke-linecap="round"/><path d="M-40 760 L-170 930" stroke="#e8e0cc" stroke-width="44" stroke-linecap="round"/>'
              f'<path d="M40 760 L120 960" stroke="{OL}" stroke-width="58" stroke-linecap="round"/><path d="M40 760 L120 960" stroke="#e8e0cc" stroke-width="44" stroke-linecap="round"/>'
              f'<path d="M-230 940 q-20 -40 50 -50 l40 30 z" fill="#7a5230" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M100 950 h90 q20 30 -10 40 h-90 z" fill="#7a5230" stroke="{OL}" stroke-width="6"/>')
        o += (f'<path d="M-140 400 Q-200 650 -300 820 Q0 880 260 800 Q170 600 140 400 Z" fill="{jupe}" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M-90 420 Q-140 640 -170 800 Q0 830 150 790 Q110 600 90 420 Z" fill="{tablier}" stroke="{OL}" stroke-width="5"/>')
    else:
        o += (f'<path d="M-70 880 L-70 960 M70 880 L70 960" stroke="{OL}" stroke-width="50" stroke-linecap="round"/>'
              f'<path d="M-70 880 L-70 960 M70 880 L70 960" stroke="#e8e0cc" stroke-width="38" stroke-linecap="round"/>'
              f'<path d="M-130 950 h110 q10 40 -10 44 h-110 q-14 -30 10 -44 z M20 950 h110 q24 14 10 44 h-110 q-20 -4 -10 -44 z" fill="#7a5230" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M-140 400 Q-200 650 -220 900 Q0 930 220 900 Q200 650 140 400 Z" fill="{jupe}" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M-90 420 Q-120 640 -130 880 Q0 900 130 880 Q120 640 90 420 Z" fill="{tablier}" stroke="{OL}" stroke-width="5"/>')
    o += ('<path d="M-60 600 q20 120 0 260 M40 620 q-10 120 10 250 M-160 700 q-20 80 -30 180 M170 700 q10 80 30 180" stroke="#4a301c" stroke-width="5" fill="none" opacity=".7"/>'
          '<path d="M-90 470 h180" stroke="#b8ab8c" stroke-width="5"/><ellipse cx="30" cy="700" rx="30" ry="14" fill="#7a6a4a" opacity=".3" filter="url(#doux)"/>')
    o += (f'<path d="M-30 96 L-34 150 L34 150 L30 96 Z" fill="{PEAU_O}" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M-130 170 Q-120 130 -40 128 L40 128 Q120 130 130 170 L140 430 L-140 430 Z" fill="{corsage}" stroke="{OL}" stroke-width="6"/>'
          '<path d="M-20 180 L20 200 M-20 230 L20 250 M-20 280 L20 300 M20 180 L-20 200 M20 230 L-20 250 M20 280 L-20 300" stroke="#d8ccb0" stroke-width="4"/>'
          f'<path d="M-150 160 Q-140 120 -40 126 L0 300 L40 126 Q140 120 150 160 L120 260 Q60 230 0 330 Q-60 230 -120 260 Z" fill="{chale}" stroke="{OL}" stroke-width="6"/>'
          '<path d="M-120 250 l-10 30 M-90 240 l-8 30 M90 240 l8 30 M120 250 l10 30" stroke="#6e1a14" stroke-width="5"/>')
    if pose == "court":
        o += bras((-130, 180), (-220, 300), (-150, 400)) + bras((130, 180), (240, 250), (300, 140))
    elif pose == "baton":                                               # bâton à lame tenu à deux mains, face à la menace
        o += baton(-260, 760, 360, -120, lame=True)
        o += bras((-130, 180), (-170, 400), (-70, 480)) + bras((130, 180), (200, 260), (150, 300))
    elif pose == "baton_bas":                                           # bergère qui tient son bâton de berger
        o += baton(240, 980, 240, 160)
        o += bras((-130, 180), (-170, 330), (-160, 470)) + bras((130, 180), (190, 300), (240, 380))
    else:
        o += bras((-130, 180), (-170, 330), (-160, 470)) + bras((130, 180), (170, 330), (160, 470))
    return o + tete_fille(expr)


def homme(expr="fixe", habit="#2b4a7a", habit_o="#1b3050", pose="debout", chapeau="tricorne", barbe=True, gris=False, culotte="#3a2f26"):
    """chasseur / dragon / roi : origine = centre de la tête, pieds vers y=990."""
    o = (f'<path d="M-70 760 L-74 950 M70 760 L74 950" stroke="{OL}" stroke-width="56" stroke-linecap="round"/>'
         f'<path d="M-70 760 L-74 950 M70 760 L74 950" stroke="#e6e0d2" stroke-width="42" stroke-linecap="round"/>'
         f'<path d="M-140 950 h110 v40 h-120 z M30 950 h110 v40 h-110 z" fill="#1a1716" stroke="{OL}" stroke-width="5"/>'
         f'<rect x="-120" y="560" width="240" height="220" rx="20" fill="{culotte}" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M0 600 L0 780" stroke="{OL}" stroke-width="5"/>')
    o += (f'<path d="M-30 96 L-34 150 L34 150 L30 96 Z" fill="{PEAU_O}" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M-160 170 Q-150 130 -40 128 L40 128 Q150 130 160 170 L190 760 L40 760 L20 300 L-20 300 L-40 760 L-190 760 Z" fill="{habit}" stroke="{OL}" stroke-width="6"/>'
          f'<path d="M-40 128 L-20 300 L20 300 L40 128 Z" fill="#c9b896" stroke="{OL}" stroke-width="5"/>'
          + "".join(f'<circle cx="{sx * 44}" cy="{y}" r="9" fill="#d8b040" stroke="{OL}" stroke-width="3"/>' for sx in (-1, 1) for y in range(330, 720, 70))
          + f'<path d="M-150 180 Q-160 450 -180 750 M150 180 Q160 450 180 750" stroke="{habit_o}" stroke-width="8" fill="none"/>'
          '<path d="M-12 140 Q0 220 12 140 Z" fill="#f4f0e4" stroke="#141010" stroke-width="4"/>')
    if pose == "vise":                                                  # mousquet à l'épaule, il vise vers la droite
        o += fusil(-80, 270, 560, 230)
        o += bras((-150, 190), (-110, 330), (-40, 270), col=habit) + bras((150, 190), (240, 300), (300, 250), col=habit)
    elif pose == "porte":                                               # mousquet sur l'épaule
        o += fusil(160, 600, 120, -360)
        o += bras((-150, 190), (-200, 360), (-180, 520), col=habit) + bras((150, 190), (210, 300), (150, 260), col=habit)
    elif pose == "montre":                                              # le roi montre le loup empaillé
        o += bras((-150, 190), (-200, 360), (-180, 520), col=habit) + bras((150, 190), (300, 200), (420, 140), col=habit)
    elif pose == "lit":                                                 # le roi lit une lettre
        o += (bras((-150, 190), (-150, 330), (-60, 330), col=habit) + bras((150, 190), (150, 330), (60, 330), col=habit)
              + '<rect x="-110" y="250" width="220" height="150" fill="#efe6cc" stroke="#141010" stroke-width="5" transform="rotate(-6)"/>'
              + "".join(f'<path d="M-80 {280 + i * 26} h{150 - (i % 2) * 40}" stroke="#7a6a4a" stroke-width="5" transform="rotate(-6)"/>' for i in range(4))
              + '<circle cx="-60" cy="380" r="18" fill="#a3161a" transform="rotate(-6)"/>')
    elif pose == "pelle":                                               # il creuse
        o += baton(-200, 60, 140, 700) + '<path d="M120 690 L200 760 L160 830 L80 760 Z" fill="#6a6a6a" stroke="#141010" stroke-width="6"/>'
        o += bras((-150, 190), (-200, 250), (-120, 200), col=habit) + bras((150, 190), (120, 400), (40, 470), col=habit)
    else:
        o += bras((-150, 190), (-200, 360), (-180, 520), col=habit) + bras((150, 190), (200, 360), (180, 520), col=habit)
    return o + tete_homme(expr, chapeau, barbe, gris)


def fusil(x1, y1, x2, y2):
    return (f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{OL}" stroke-width="34" stroke-linecap="round"/>'
            f'<path d="M{x1} {y1} L{(x1 + x2) / 2:.0f} {(y1 + y2) / 2:.0f}" stroke="#6a4424" stroke-width="24" stroke-linecap="round"/>'
            f'<path d="M{(x1 + x2) / 2:.0f} {(y1 + y2) / 2:.0f} L{x2} {y2}" stroke="#7d848a" stroke-width="14" stroke-linecap="round"/>')


def flash(x, y, s=1):
    return g('<circle r="160" fill="url(#flash)"/><path d="M0 0 L120 -40 L60 0 L140 30 L50 20 L60 80 Z" fill="#fff3b0"/>'
             '<circle cx="-140" cy="-40" r="60" fill="#d8d4cc" opacity=".6"/><circle cx="-220" cy="-90" r="80" fill="#c8c4bc" opacity=".45"/>'
             '<circle cx="-320" cy="-150" r="100" fill="#b8b4ac" opacity=".3"/>', x, y, s)


def cure():
    o = (f'<path d="M-160 170 Q-150 130 -40 128 L40 128 Q150 130 160 170 L200 990 L-200 990 Z" fill="#141416" stroke="{OL}" stroke-width="6"/>'
         '<rect x="-30" y="128" width="60" height="70" fill="#f4f0e4" stroke="#141010" stroke-width="4"/>'
         + "".join(f'<circle cx="0" cy="{y}" r="7" fill="#3a3a40"/>' for y in range(240, 960, 60))
         + f'<path d="M-30 96 L-34 150 L34 150 L30 96 Z" fill="{PEAU_O}" stroke="{OL}" stroke-width="5"/>')
    o += bras((-150, 190), (-120, 380), (40, 440), col="#141416") + bras((150, 190), (200, 380), (150, 470), col="#141416")
    return o + tete_homme("inquiet", "calotte", barbe=False, gris=True)


def mouton(x, y, s=1, flip=False):
    r = random.Random(int(x * 7 + y))
    o = "".join(f'<path d="M{lx} 20 L{lx} 90" stroke="{OL}" stroke-width="20" stroke-linecap="round"/>' for lx in (-60, -30, 40, 70))
    o += '<ellipse cx="0" cy="-10" rx="120" ry="80" fill="#e6e1d2" stroke="#141010" stroke-width="6"/>'
    for _ in range(18):
        o += f'<circle cx="{r.uniform(-100, 100):.0f}" cy="{r.uniform(-70, 40):.0f}" r="{r.uniform(18, 30):.0f}" fill="#efeadc" stroke="#c4bea9" stroke-width="3"/>'
    o += '<path d="M-90 30 Q0 70 90 30" stroke="#b8b29c" stroke-width="6" fill="none"/>'
    o += ('<ellipse cx="120" cy="-30" rx="40" ry="50" fill="#262220" stroke="#141010" stroke-width="5"/>'
          '<ellipse cx="96" cy="-60" rx="26" ry="12" fill="#262220" stroke="#141010" stroke-width="4" transform="rotate(-30 96 -60)"/>'
          '<circle cx="134" cy="-40" r="7" fill="#fff"/><circle cx="136" cy="-40" r="3.5" fill="#000"/>')
    return f'<g transform="translate({x},{y}) scale({-s if flip else s},{s})">{o}</g>'


def vache(x, y, s=1):
    o = "".join(f'<path d="M{lx} 40 L{lx} 200" stroke="{OL}" stroke-width="34" stroke-linecap="round"/><path d="M{lx} 40 L{lx} 196" stroke="#a87a4a" stroke-width="22" stroke-linecap="round"/>' for lx in (-150, -100, 110, 150))
    o += ('<path d="M-200 -60 Q-200 -110 -120 -110 L140 -110 Q210 -110 210 -40 L200 60 Q180 90 120 90 L-140 90 Q-200 90 -205 40 Z" fill="#b5844f" stroke="#141010" stroke-width="7"/>'
          '<path d="M-80 -110 Q-30 -60 -90 -10 Q-140 -40 -130 -110 Z M60 -20 Q120 -40 140 30 Q90 60 50 30 Z" fill="#f0e8d8"/>'
          '<path d="M-200 -60 q-40 40 -30 120" stroke="#141010" stroke-width="8" fill="none"/>'
          '<path d="M190 -90 Q300 -140 320 -40 Q330 30 280 40 Q220 30 200 -20 Z" fill="#b5844f" stroke="#141010" stroke-width="7"/>'
          '<ellipse cx="300" cy="20" rx="36" ry="26" fill="#d8a890" stroke="#141010" stroke-width="5"/>'
          '<path d="M230 -110 q-20 -40 10 -60 M290 -120 q20 -40 -6 -60" stroke="#efe6cc" stroke-width="12" fill="none" stroke-linecap="round"/>'
          '<circle cx="280" cy="-50" r="8" fill="#000"/>')
    return g(o, x, y, s)


def croix(x, y, s=1):
    return g(f'<path d="M0 0 L0 -160 M-50 -110 L50 -110" stroke="{OL}" stroke-width="26" stroke-linecap="round"/>'
             '<path d="M0 0 L0 -160 M-50 -110 L50 -110" stroke="#6a4a2a" stroke-width="14" stroke-linecap="round"/>'
             '<ellipse cx="0" cy="6" rx="60" ry="14" fill="#2a2418"/>', x, y, s)


# ------------------------------------------------------------------ LA BÊTE
def _leg(hip, segs, ws, col):
    pts = [hip]
    a_tot = 0
    for L, a in segs:
        x, y = pts[-1]
        r_ = math.radians(a)
        pts.append((x + L * math.sin(r_), y + L * math.cos(r_)))
    ol = fil = ""
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        ol += f'<path d="M{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}" stroke="{OL}" stroke-width="{ws[i] + 14}" stroke-linecap="round"/>'
        fil += f'<path d="M{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}" stroke="{col}" stroke-width="{ws[i]}" stroke-linecap="round"/>'
    x, y = pts[-1]
    a = math.radians(segs[-1][1])
    ca, sa = math.sin(a), math.cos(a)                                   # direction du pied
    griffes = "".join(f'<path d="M{x + ca * 24 - sa * k:.0f} {y + sa * 24 + ca * k * .3:.0f} l{ca * 22:.0f} {sa * 22 + 6:.0f}" stroke="#e8e0d0" stroke-width="7" stroke-linecap="round"/>' for k in (-12, 0, 12))
    patte = f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="34" ry="22" fill="{col}" stroke="{OL}" stroke-width="6" transform="rotate({90 - segs[-1][1]:.0f} {x:.0f} {y:.0f})"/>'
    return ol + fil + patte + griffes


POSES = {   # pattes : (avant loin, avant près, arrière loin, arrière près) -> angles (°, 0 = vers le bas, + = vers l'avant)
    "debout": ([5, -3, 70], [-6, 4, 70], [20, -45, 8, 70], [28, -38, 2, 70]),
    "marche": ([22, 6, 80], [-18, -6, 60], [36, -30, 14, 75], [6, -55, -4, 60]),
    "court": ([70, 50, 100], [48, 30, 95], [-55, -80, -60, -30], [-40, -70, -50, -20]),
    "couche": ([80, 88, 95], [76, 86, 95], [80, -95, 95, 100], [86, -90, 95, 100]),
    "dresse": ([70, 40, 30], [95, 60, 50], [0, -30, 6, 70], [10, -24, 0, 70]),
}


def bete(pose="debout", bouche="ouverte", yeux_="jaune", pal=None, raie=True, queue=1.0):
    """La Bête du Gévaudan, de profil tournée vers la droite. Origine = sol sous le milieu du corps ; longueur ~1300, garrot ~ -560."""
    F, FO, FC = pal or (ROUX, ROUX_O, ROUX_C)
    r = random.Random(17)
    P = POSES[pose]
    corps = ""
    # queue immense et touffue
    qt = (f'<path d="M-290 -110 Q-{430 + 120 * queue:.0f} -130 -{560 + 140 * queue:.0f} 10 Q-{620 + 150 * queue:.0f} 130 -{560 + 120 * queue:.0f} 230 '
          f'Q-{580 + 110 * queue:.0f} 100 -{470 + 90 * queue:.0f} 20 Q-400 -40 -290 -30 Z" fill="{F}" stroke="{OL}" stroke-width="7"/>'
          f'<path d="M-{560 + 120 * queue:.0f} 230 Q-{620 + 150 * queue:.0f} 160 -{600 + 140 * queue:.0f} 90 Q-{560 + 130 * queue:.0f} 150 -{560 + 120 * queue:.0f} 230 Z" fill="{NOIR}"/>')
    for i in range(14):
        t = i / 13
        x = -300 - t * (280 + 300 * queue)
        y = -110 + t * t * 260
        qt += f'<path d="M{x:.0f} {y - 10:.0f} l{-20 - r.uniform(0, 20):.0f} {-18 + r.uniform(-8, 8):.0f}" stroke="{FO}" stroke-width="5" fill="none"/>'
    pattes_loin = (_leg((210, -60), list(zip([200, 170, 46], P[0][:3])), [72, 54, 40], FO)
                   + _leg((-250, -40), list(zip([160, 150, 120, 46], P[2])), [96, 64, 48, 40], FO))
    pattes_pres = (_leg((160, -40), list(zip([200, 170, 46], P[1][:3])), [76, 56, 42], F)
                   + _leg((-210, -20), list(zip([160, 150, 120, 46], P[3])), [104, 68, 50, 42], F))
    torse = (f'<path d="M-310 -60 Q-330 -160 -220 -176 Q-40 -196 110 -240 Q240 -270 300 -170 Q340 -70 270 30 Q150 120 -60 96 Q-260 110 -310 -60 Z" fill="{F}" stroke="{OL}" stroke-width="8"/>'
             f'<path d="M-200 64 Q-40 112 210 44 Q120 120 -60 108 Q-180 110 -200 64 Z" fill="{FC}" opacity=".8"/>'
             f'<path d="M-300 -50 Q-280 40 -120 80 Q-250 60 -270 -40 Z" fill="{FO}" opacity=".6"/>'
             f'<path d="M180 -200 Q280 -150 260 -20 Q300 -140 220 -230 Z" fill="{FO}" opacity=".55"/>')
    for _ in range(46):                                                 # poils du pelage
        x, y = r.uniform(-280, 260), r.uniform(-170, 70)
        torse += f'<path d="M{x:.0f} {y:.0f} q{r.uniform(-4, 4):.0f} 12 {-6 + r.uniform(-4, 4):.0f} 24" stroke="{FO}" stroke-width="4" fill="none" opacity=".7"/>'
    for x, y, rx_ in ((-150, -60, 30), (-60, -20, 24), (40, -90, 28), (-210, 10, 20), (120, -40, 22)):     # taches sombres sur les flancs
        torse += f'<ellipse cx="{x}" cy="{y}" rx="{rx_}" ry="{rx_ * .7:.0f}" fill="{NOIR}" opacity=".35"/>'
    for i in range(20):                                                 # bord ébouriffé du ventre
        x = -240 + i * 24
        torse += f'<path d="M{x} {88 + math.sin(i) * 10:.0f} l8 22 l10 -20" fill="{F}" stroke="{OL}" stroke-width="4"/>'
    if raie:                                                            # la raie noire sur le dos (témoins)
        torse += (f'<path d="M-300 -130 Q-40 -200 110 -246 Q230 -276 290 -190" stroke="{NOIR}" stroke-width="30" fill="none" stroke-linecap="round"/>'
                  + "".join(f'<path d="M{-280 + i * 30} {-140 - i * 5.5:.0f} l{6} {-26}" stroke="{NOIR}" stroke-width="7"/>' for i in range(19)))
    # cou + crinière hérissée
    cou = f'<path d="M180 -250 Q330 -300 400 -230 L420 -100 Q320 -10 250 20 Z" fill="{F}" stroke="{OL}" stroke-width="8"/>'
    cou += "".join(f'<path d="M{200 + i * 22} {-262 - i * 3} l{10} {-30 - (i % 2) * 14} l{12} {28}" fill="{F if not raie else NOIR}" stroke="{OL}" stroke-width="4"/>' for i in range(9))
    # tête : grosse, museau long
    tete = (f'<path d="M350 -300 Q440 -350 510 -290 L660 -220 Q690 -190 664 -160 L520 -130 Q420 -100 360 -160 Q330 -240 350 -300 Z" fill="{F}" stroke="{OL}" stroke-width="8"/>'
            f'<path d="M370 -150 Q420 -110 520 -132 L660 -162 Q600 -130 520 -112 Q430 -90 370 -150 Z" fill="{FC}"/>'
            f'<path d="M380 -296 L392 -400 L450 -300 Z" fill="{F}" stroke="{OL}" stroke-width="7"/><path d="M394 -306 L400 -370 L432 -306 Z" fill="{FO}"/>'
            f'<path d="M340 -270 L320 -360 L392 -296 Z" fill="{FO}" stroke="{OL}" stroke-width="6"/>'
            f'<path d="M420 -260 Q470 -284 520 -262" stroke="{NOIR}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            f'<path d="M560 -246 Q610 -230 650 -214" stroke="{FO}" stroke-width="6" fill="none"/>'
            f'<ellipse cx="668" cy="-196" rx="22" ry="18" fill="#101010" stroke="{OL}" stroke-width="4"/><circle cx="662" cy="-202" r="5" fill="#fff" opacity=".7"/>'
            + "".join(f'<circle cx="{600 + k * 16}" cy="{-178 + (k % 2) * 8}" r="3" fill="{NOIR}"/>' for k in range(3))
            + "".join(f'<path d="M{360 + k * 14} {-190 + k * 10} l-24 6" stroke="{FO}" stroke-width="5"/>' for k in range(4)))
    if yeux_ == "ferme":
        tete += f'<path d="M448 -236 Q470 -228 492 -238" stroke="{OL}" stroke-width="7" fill="none" stroke-linecap="round"/>'
    else:
        tete += ('<circle cx="472" cy="-238" r="54" fill="url(#oeil)" opacity=".8"/>'
                 f'<path d="M444 -240 Q470 -262 498 -236 Q472 -222 444 -240 Z" fill="#ffd23a" stroke="{OL}" stroke-width="5"/>'
                 '<ellipse cx="474" cy="-240" rx="5" ry="10" fill="#1a0800"/><circle cx="480" cy="-246" r="3" fill="#fff"/>')
    if bouche == "ouverte":                                             # gueule ouverte, crocs (aucun sang)
        tete += (f'<path d="M430 -130 Q520 -150 648 -162 L640 -150 Q560 -70 470 -66 Q420 -80 430 -130 Z" fill="#3a0c0c" stroke="{OL}" stroke-width="6"/>'
                 f'<path d="M440 -118 Q520 -60 470 -50 Q580 -40 640 -150 Q620 -90 560 -62 Q500 -40 440 -76 Z" fill="{F}" stroke="{OL}" stroke-width="7"/>'
                 '<path d="M470 -100 Q540 -96 610 -130" stroke="#b04050" stroke-width="10" fill="none"/>')
        for k in range(7):                                              # crocs du haut
            x = 470 + k * 24
            L = 34 if k in (5, 6) else 20
            tete += f'<path d="M{x} {-140 - k * 2} l8 {L} l8 {-L - 2} Z" fill="#f2ead6" stroke="{OL}" stroke-width="3"/>'
        for k in range(6):                                              # crocs du bas
            x = 480 + k * 22
            L = 30 if k == 5 else 16
            tete += f'<path d="M{x} {-70 - k * 10} l8 {-L} l8 {L - 2} Z" fill="#f2ead6" stroke="{OL}" stroke-width="3"/>'
    else:
        tete += (f'<path d="M430 -140 Q540 -128 656 -160" stroke="{OL}" stroke-width="7" fill="none"/>'
                 '<path d="M610 -152 l6 34 l10 -36 Z M580 -146 l5 24 l8 -26 Z" fill="#f2ead6" stroke="#141010" stroke-width="3"/>')
    cou_f = f'<path d="M180 -250 Q330 -300 400 -230 L420 -100 Q320 -10 250 20 Z" fill="{F}"/>'
    p_av = f'<ellipse cx="170" cy="-60" rx="62" ry="86" fill="{F}"/><path d="M120 -110 Q170 -150 220 -100" stroke="{FO}" stroke-width="6" fill="none" opacity=".7"/>'
    p_ar = f'<ellipse cx="-205" cy="-40" rx="80" ry="92" fill="{F}"/><path d="M-270 -60 Q-210 -130 -140 -70" stroke="{FO}" stroke-width="6" fill="none" opacity=".7"/>'
    body = pattes_loin + qt + cou + torse + cou_f + tete + pattes_pres + p_av + p_ar
    if pose == "dresse":                                                # dressée sur les pattes arrière, comme un homme
        body = (f'<g transform="rotate(-62 -230 -20)">{pattes_loin.split("<path")[0]}{_leg((210, -60), list(zip([200, 170, 46], P[0][:3])), [72, 54, 40], FO)}{cou}{torse}{cou_f}{tete}'
                f'{_leg((160, -40), list(zip([200, 170, 46], P[1][:3])), [76, 56, 42], F)}{p_av}</g>')
        body = qt.replace('<path d="M-290', '<path transform="rotate(-20 -290 -60)" d="M-290') + body
        body = _leg((-250, -40), list(zip([160, 150, 120, 46], P[2])), [96, 64, 48, 40], FO) + body + _leg((-210, -20), list(zip([160, 150, 120, 46], P[3])), [104, 68, 50, 42], F) + f'<g transform="rotate(-62 -230 -20)">{p_ar}</g>'
    oy = {"couche": -190, "dresse": -360}.get(pose, -360)
    return f'<ellipse cx="0" cy="-10" rx="520" ry="40" fill="#000" opacity=".35" filter="url(#flou)"/><g transform="translate(0,{oy})">{body}</g>'


def tete_bete(bouche="ouverte"):
    """gros plan : uniquement la tête de la Bête (pour cadrage serré), mêmes formes que bete()."""
    return bete("debout", bouche)


def yeux_herbe(x, y, s=1):
    return g('<circle cx="-60" cy="0" r="90" fill="url(#oeil)" opacity=".7"/><circle cx="60" cy="0" r="90" fill="url(#oeil)" opacity=".7"/>'
             '<path d="M-92 0 Q-60 -26 -28 0 Q-60 14 -92 0 Z M28 0 Q60 -26 92 0 Q60 14 28 0 Z" fill="#ffd23a" stroke="#141010" stroke-width="5"/>'
             '<ellipse cx="-58" cy="-2" rx="5" ry="11" fill="#1a0800"/><ellipse cx="62" cy="-2" rx="5" ry="11" fill="#1a0800"/>', x, y, s)


def registre(lignes, page_vide=False, plume=None):
    """registre paroissial ouvert, vu de dessus ; lignes = [(texte, opacité)]."""
    o = ('<rect x="-470" y="-620" width="940" height="1240" rx="20" fill="#4a2a18" stroke="#141010" stroke-width="10"/>'
         '<rect x="-440" y="-600" width="430" height="1200" fill="#e8dcbc" stroke="#141010" stroke-width="5"/>'
         '<rect x="10" y="-600" width="430" height="1200" fill="#ece1c4" stroke="#141010" stroke-width="5"/>'
         '<path d="M0 -600 L0 600" stroke="#8a7650" stroke-width="10"/>'
         '<rect x="-440" y="-600" width="880" height="1200" fill="#7a5a2a" opacity=".08"/>')
    for i in range(16):                                                  # lignes d'écriture serrées (page gauche, déjà remplie)
        y = -540 + i * 70
        o += f'<path d="M-410 {y} q40 -14 80 0 t80 0 t80 0 t80 0" stroke="#3a2a1a" stroke-width="4" fill="none" opacity=".75"/>'
    for i, (t, op) in enumerate(lignes):                                 # page droite
        o += f'<text x="40" y="{-500 + i * 90}" font-family="{SERIF}" font-size="44" fill="#2a1a0e" opacity="{op}">{t}</text>'
    if plume:
        x, y = plume
        o += g('<path d="M0 0 L260 -300" stroke="#141010" stroke-width="10"/><path d="M60 -60 Q200 -330 300 -360 Q260 -200 80 -40 Z" fill="#f2ede0" stroke="#141010" stroke-width="5"/>'
               '<path d="M90 -80 L280 -340" stroke="#b8b09c" stroke-width="3"/>', x, y)
    return o


# ------------------------------------------------------------------ plans
def plans():
    P = []
    # 0 bergère tranquille avec ses moutons, l'affiche du roi : « LA BÊTE EST MORTE »
    affiche = g('<path d="M0 0 L0 520" stroke="#141010" stroke-width="30"/><path d="M0 0 L0 520" stroke="#6a4a2a" stroke-width="18"/>'
                '<rect x="-210" y="-40" width="420" height="260" fill="#efe6cc" stroke="#141010" stroke-width="7"/>'
                
                f'<text x="0" y="110" font-family="{SANS}" font-weight="bold" font-size="56" text-anchor="middle" fill="#1a1a1a">LA BÊTE</text>'
                f'<text x="0" y="180" font-family="{SANS}" font-weight="bold" font-size="52" text-anchor="middle" fill="#a3161a">EST MORTE</text>', 850, 820)
    P.append(S(ciel("soir"), montagnes(900, "soir"), prairie(1080, "soir"), affiche,
               mouton(180, 1600, .8), mouton(900, 1700, .9, True), g(bergere("calme", "baton_bas"), 380, 820, .82),
               herbes(1920, 30, "#241c12", "#3a2c18", 260, 4)))
    # 1 dans les hautes herbes, des yeux la fixent ; la bergère au loin (2 images : les yeux s'ouvrent)
    fond1 = ciel("soir") + montagnes(820, "soir") + prairie(980, "soir") + g(bergere("calme", "baton_bas"), 540, 900, .3) + mouton(400, 1170, .3) + mouton(690, 1180, .3, True)
    P.append([S(fond1, herbes(1920, 90, "#1c160e", "#2e2414", 1100, 9)),
              S(fond1, herbes(1920, 50, "#1c160e", "#2e2414", 1100, 9), '<rect x="200" y="1180" width="680" height="300" fill="#0e0a06" opacity=".7" filter="url(#flou)"/>',
                yeux_herbe(540, 1320, 1.3), herbes(1920, 40, "#1c160e", "#2e2414", 900, 12))])
    # 2 le Gévaudan, 1764 : montagnes, village, panneau
    panneau = g('<path d="M0 0 L0 360" stroke="#141010" stroke-width="34"/><path d="M0 0 L0 360" stroke="#6a4a2a" stroke-width="22"/>'
                '<path d="M-260 -40 L240 -40 L300 60 L240 160 L-260 160 Z" fill="#8a6238" stroke="#141010" stroke-width="8"/>'
                '<path d="M-240 -10 L230 -10 M-240 130 L230 130" stroke="#6a4424" stroke-width="5"/>'
                f'<text x="0" y="50" font-family="{SANS}" font-weight="bold" font-size="66" text-anchor="middle" fill="#f4ead0">GÉVAUDAN</text>'
                f'<text x="0" y="130" font-family="{SANS}" font-weight="bold" font-size="60" text-anchor="middle" fill="#f4ead0">1764</text>', 540, 1340)
    P.append(S(ciel("jour"), montagnes(820, "jour"), prairie(1000, "jour"), village(1080, "jour"), panneau))
    # 3 Jeanne, 14 ans, garde ses vaches près du village
    P.append(S(ciel("jour"), montagnes(760, "jour"), prairie(940, "jour"), village(1000, "jour"),
               vache(240, 1420, .9), vache(760, 1560, .75), g(bergere("calme", "baton_bas"), 560, 1000, .72)))
    # 4 le soir : les villageois avec leurs lanternes, un sabot dans l'herbe couchée
    def villageois(x, y, s, expr):
        return g(homme(expr, "#4a3a2a", "#2e241a", "debout", None, True), x, y, s) + g('<path d="M0 -80 L0 0" stroke="#141010" stroke-width="6"/><rect x="-30" y="0" width="60" height="80" rx="10" fill="#ffcf6a" stroke="#141010" stroke-width="6"/><circle cx="0" cy="40" r="140" fill="url(#bougie)"/>', x + 160 * s, y + 520 * s, s)
    P.append(S(ciel("soir"), montagnes(760, "soir"), prairie(900, "soir"),
               villageois(240, 760, .55, "inquiet"), villageois(820, 740, .5, "peur"),
               '<path d="M160 1500 Q540 1380 920 1520 Q900 1700 540 1720 Q200 1700 160 1500 Z" fill="#2e2618" opacity=".8"/>'
               + "".join(f'<path d="M{x} {1560 + (x % 3) * 30} l{120} {-30}" stroke="#4a3c24" stroke-width="8"/>' for x in range(200, 860, 50)),
               g('<path d="M-150 40 Q-160 -40 -110 -60 L20 -70 Q120 -70 170 10 Q180 50 130 56 L-130 56 Q-150 56 -150 40 Z" fill="#6a4426" stroke="#141010" stroke-width="8"/>'
                 '<ellipse cx="-70" cy="-58" rx="62" ry="20" fill="#1a0e06" stroke="#141010" stroke-width="6"/>'
                 '<path d="M-150 30 L170 30" stroke="#3a2412" stroke-width="6"/><path d="M0 -60 Q80 -50 150 0" stroke="#a87a4a" stroke-width="8" fill="none" opacity=".6"/>', 560, 1590, 1.3, -10),
               '<circle cx="560" cy="1580" r="300" fill="url(#bougie)" opacity=".6"/>'))
    # 5 puis cinq, puis vingt : les petites croix se multiplient (3 images)
    def cimetiere(n):
        pos = [(x, y) for y in (1250, 1420, 1600, 1780) for x in range(120, 1000, 170)]
        return S(ciel("soir"), montagnes(900, "soir"), prairie(1040, "soir"), eglise(880, 1080, .8),
                 *[croix(x + (i % 2) * 40, y, .55 + (y - 1250) / 1600) for i, (x, y) in enumerate(pos[:n])])
    P.append([cimetiere(1), cimetiere(5), cimetiere(20)])
    # 6 un enfant survivant raconte : « grosse comme un veau » (bulle : silhouette de la Bête à côté d'un veau)
    bulle = ('<ellipse cx="540" cy="560" rx="470" ry="330" fill="#efe9dc" stroke="#141010" stroke-width="10"/>'
             '<path d="M400 860 L340 1010 L520 880 Z" fill="#efe9dc" stroke="#141010" stroke-width="10"/><path d="M405 850 L520 870" stroke="#efe9dc" stroke-width="16"/>'
             + g(vache(0, 0, 1).replace("#b5844f", "#3a3a3a").replace("#f0e8d8", "#3a3a3a").replace("#d8a890", "#3a3a3a").replace("#a87a4a", "#3a3a3a"), 330, 640, .55)
             + g(bete("debout", "fermee", pal=("#1a1414", "#1a1414", "#1a1414"), raie=False), 700, 800, .33))
    P.append(S(interieur(540, 1300), bulle,
               g(homme("peur", "#5a4a3a", "#3a2e22", "debout", None, False), 300, 1380, .62),
               g(bergere("inquiet"), 790, 1400, .6)))
    # 7 RÉVÉLATION : la Bête de profil, pelage roux, raie noire, queue immense
    P.append(S(ciel("soir"), montagnes(820, "soir"), prairie(1020, "soir"), g(bete("marche", "fermee"), 540, 1500, .68),
               herbes(1920, 26, "#1c160e", "#2e2414", 220, 3)))
    # 8 elle se dresse sur ses pattes arrière, comme un homme (3 images)
    fond8 = ciel("nuit") + lune(760, 520, 150) + montagnes(1000, "nuit") + prairie(1180, "nuit")
    P.append([S(fond8, g(bete("debout", "fermee"), 470, 1580, .6)),
              S(fond8, g(bete("dresse", "fermee"), 470, 1580, .6)),
              S(fond8, g(bete("dresse", "ouverte"), 430, 1600, .66))])
    # 9 « Ça, c'est la Bête du Gévaudan » : gros plan de la tête, crocs, yeux jaunes
    P.append(S(ciel("nuit"), lune(260, 300, 90), g(bete("debout", "ouverte"), -280, 2480, 2.05)))
    # 10 les balles ne l'arrêtent pas : tir, elle tombe, se relève, repart (4 images)
    def tir(pose_b, xb, fl=False, bo="fermee", yx="jaune", rot=0):
        return S(ciel("soir"), montagnes(860, "soir"), prairie(1020, "soir"),
                 g(homme("fixe", "#2b4a7a", "#1b3050", "vise"), 200, 1000, .55),
                 flash(200 + 560 * .55, 1000 + 230 * .55, .7) if fl else "",
                 g(bete(pose_b, bo, yx), xb, 1620, .5, rot))
    P.append([tir("debout", 780, True), tir("couche", 660, False, "ouverte", "ferme", 8), tir("debout", 780, False, "ouverte"), tir("court", 900)])
    # 11 elle passe à côté des moutons : c'est le berger qu'elle veut (3 images)
    def moutons_b(xb):
        return S(ciel("soir"), montagnes(800, "soir"), prairie(980, "soir"),
                 mouton(260, 1250, .6), mouton(480, 1330, .55, True), mouton(330, 1440, .6),
                 g(bete("marche", "fermee"), xb, 1560, .42),
                 g(bergere("peur", "baton_bas").replace("#ece6d6", "#3a2a22"), 880, 1020, .45),
                 herbes(1920, 24, "#1c160e", "#2e2414", 200, 6))
    P.append([moutons_b(-120), moutons_b(220), moutons_b(500)])
    # 12 le roi, inquiet, lit la lettre du Gévaudan
    P.append(S(versailles(), g(homme("inquiet", "#2a3f8a", "#1a2a60", "lit", "perruque", False, culotte="#2a3f8a"), 540, 840, .9),
               '<path d="M420 990 L680 1160" stroke="#3a6ad8" stroke-width="26" opacity=".85"/>'))
    # 13 cinquante-sept dragons, puis les chasseurs du roi
    rangs = ""
    for row, (yy, s) in enumerate(((900, .32), (1080, .4), (1300, .5))):
        n = 7 - row
        for i in range(n):
            x = 1080 / (n + 1) * (i + 1)
            rangs += g(homme("fixe", "#2a4a8a", "#1a3060", "porte", culotte="#c8b48a"), x, yy, s)
    P.append(S(ciel("jour"), montagnes(760, "jour"), prairie(900, "jour"), rangs))
    # 14 septembre 1765 : François Antoine abat un loup énorme (3 images)
    loupg = lambda pose, bo="fermee", yx="jaune": bete(pose, bo, yx, pal=(GRIS, GRIS_O, GRIS_C), raie=False, queue=.4)
    def antoine(fl, pose, yx="jaune"):
        return S(ciel("jour"), montagnes(820, "jour"), prairie(980, "jour"),
                 g(homme("fixe", "#3a5a3a", "#24402a", "vise", gris=True), 230, 980, .58),
                 flash(230 + 560 * .58, 980 + 230 * .58, .7) if fl else "", g(loupg(pose, "fermee", yx), 790, 1640, .42))
    P.append([antoine(False, "marche"), antoine(True, "marche"), antoine(False, "couche", "ferme")])
    # 15 Versailles : le loup empaillé, le roi déclare la Bête morte
    socle = '<rect x="460" y="1380" width="560" height="120" fill="#4a2a18" stroke="#141010" stroke-width="8"/><rect x="480" y="1400" width="520" height="20" fill="#c9a23a"/>'
    P.append(S(versailles(), socle, g(loupg("debout", "ouverte"), 760, 1390, .4),
               g(homme("calme", "#2a3f8a", "#1a2a60", "montre", "perruque", False, culotte="#2a3f8a"), 250, 860, .72)))
    # 16 tout le monde repart ; la bergère retourne seule aux champs
    partent = "".join(g(homme("calme", "#2a4a8a", "#1a3060", "porte", culotte="#c8b48a"), x, 1000, .2) for x in (700, 790, 880, 970))
    P.append(S(ciel("soir"), montagnes(860, "soir"), prairie(1000, "soir"), partent,
               mouton(260, 1500, .6), mouton(800, 1620, .65, True), g(bergere("calme", "baton_bas"), 480, 1000, .62),
               herbes(1920, 40, "#1c160e", "#2e2414", 300, 8)))
    # 17 le curé écrit chaque victime dans le registre de la paroisse
    P.append(S(interieur(700, 900), g(cure(), 400, 760, .8),
               '<path d="M0 1350 L1080 1250 L1080 1920 L0 1920 Z" fill="#3b2414" stroke="#141010" stroke-width="8"/>',
               g(registre([("Jeanne Boulet", 1), ("1764", .9)], plume=(140, -380)), 540, 1560, .42, -4), bougie(900, 1380, 1.1)))
    # 18 deux mois de pages blanches (3 images : les pages tournent)
    def pages(k):
        tourne = ('<path d="M540 960 Q800 {y} 980 {y2} L980 {y3} Q800 {y4} 540 2160 Z" fill="#f2e8cc" stroke="#141010" stroke-width="5"/>'
                  .format(y=900 - k * 60, y2=1000 - k * 80, y3=2000, y4=2100)) if k else ""
        return S('<rect width="1080" height="1920" fill="#1c1712"/>', g(registre([]), 540, 1560, 1.0), tourne, bougie(140, 500, 1.2),
                 '<rect width="1080" height="1920" fill="#000" opacity=".15"/>')
    P.append([pages(0), pages(1), pages(2)])
    # 19 le 2 décembre : une nouvelle ligne s'écrit (3 images)
    lig = ["2 décembre", "1765 :", "deux enfants", "attaqués par", "la Bête."]
    def ecrit(n):
        return S('<rect width="1080" height="1920" fill="#1c1712"/>', g(registre([(l, 1) for l in lig[:n]], plume=(40 + (len(lig[n - 1]) * 22 if n else 0), -500 + (n - 1) * 90 + 10)), 540, 1560, 1.0),
                 bougie(140, 500, 1.2))
    P.append([ecrit(1), ecrit(3), ecrit(5)])
    # 20 JUMPSCARE : la Bête jaillit des herbes (3 images)
    fond20 = ciel("nuit") + lune(820, 380, 120) + montagnes(980, "nuit") + prairie(1120, "nuit")
    P.append([S(fond20, herbes(1920, 70, "#10140c", "#1a2214", 900, 21)),
              S(fond20, g(bete("court", "ouverte"), 420, 1760, .7, -12), herbes(1920, 50, "#10140c", "#1a2214", 600, 21)),
              S(fond20, g(bete("court", "ouverte"), 160, 2700, 1.75, -16))])
    # 21 dix-huit mois de plus, une centaine de victimes : la Bête sur la crête au-dessus du village
    P.append(S(ciel("nuit"), lune(540, 560, 230), g(bete("debout", "fermee", pal=("#1a1210", "#0e0a08", "#2a1e18")), 520, 960, .5),
               '<path d="M0 960 Q300 900 540 960 Q800 1010 1080 940 L1080 1920 L0 1920 Z" fill="#0a0c12"/>', village(1500, "nuit"),
               prairie(1600, "nuit")))
    # 22 19 juin 1767, mont Mouchet : Jean Chastel ferme son livre, vise, tire la balle d'argent (3 images)
    def chastel(etape):
        fond = ciel("soir") + montagnes(760, "soir") + prairie(940, "soir")
        if etape == 0:
            livre = '<rect x="-70" y="240" width="140" height="110" fill="#2a1a10" stroke="#141010" stroke-width="5"/><path d="M-50 262 h100" stroke="#c9a23a" stroke-width="4"/>'
            ch = g(homme("ferme", "#5a4430", "#3a2a1c", "debout", barbe="longue", gris=True) + livre, 260, 940, .6) + g(fusil(0, 0, 0, -620), 420, 1500)
        else:
            ch = g(homme("fixe", "#5a4430", "#3a2a1c", "vise", barbe="longue", gris=True), 210, 940, .6)
        b = g(bete("debout", "fermee"), 790, 1560, .5) if etape < 2 else g(bete("couche", "fermee", "ferme"), 700, 1560, .5)
        fx = flash(210 + 560 * .6, 940 + 230 * .6, .8) + '<circle cx="600" cy="1060" r="16" fill="#e8eef4" stroke="#fff" stroke-width="6"/><path d="M600 1060 l-90 6" stroke="#fff" stroke-width="6" opacity=".6"/>' if etape == 1 else ""
        return S(fond, b, ch, fx)
    P.append([chastel(0), chastel(1), chastel(2)])
    # 23 le corps pourrit en route ; on l'enterre de nuit, on ne sait où
    P.append(S(ciel("nuit"), lune(800, 380, 100), montagnes(940, "nuit"), prairie(1100, "nuit"),
               g('<rect x="-260" y="-160" width="460" height="180" fill="#3a2a1a" stroke="#141010" stroke-width="8"/><circle cx="-160" cy="40" r="80" fill="#2a1a10" stroke="#141010" stroke-width="8"/><circle cx="120" cy="40" r="80" fill="#2a1a10" stroke="#141010" stroke-width="8"/>'
                 '<path d="M200 -60 L420 -10" stroke="#141010" stroke-width="16"/><rect x="-220" y="-240" width="360" height="90" fill="#4a3a26" stroke="#141010" stroke-width="6"/>', 300, 1280, .9),
               '<ellipse cx="640" cy="1640" rx="260" ry="70" fill="#0a0806" stroke="#2a2014" stroke-width="10"/><path d="M380 1640 Q640 1500 900 1640" fill="#2a2014"/>',
               g(homme("degout", "#4a3a2a", "#2e241a", "pelle", None), 820, 1030, .55),
               g('<path d="M0 -80 L0 0" stroke="#141010" stroke-width="6"/><rect x="-30" y="0" width="60" height="80" rx="10" fill="#ffcf6a" stroke="#141010" stroke-width="6"/><circle cx="0" cy="40" r="200" fill="url(#bougie)"/>', 520, 1440, .9)))
    # 24 fin : un vieux berger rentre avant la nuit ; deux yeux sur la crête
    P.append(S(ciel("soir"), montagnes(820, "soir"), '<rect x="0" y="820" width="1080" height="400" fill="#140c14" opacity=".4"/>', prairie(1000, "soir"),
               yeux_herbe(860, 900, .35), village(1300, "nuit"),
               g(homme("inquiet", "#4a3a2a", "#2e241a", "debout", None, "longue", True), 380, 1120, .55),
               mouton(620, 1700, .55), mouton(170, 1760, .5, True)))
    return P


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, s in enumerate(plans()):
        for j, s_ in enumerate(s if isinstance(s, list) else [s]):   # plan animé : img_XX.png, img_XX_1.png, img_XX_2.png…
            nom = f"img_{i:02d}" + (f"_{j}" if j else "")
            open(os.path.join(out, nom + ".png"), "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s_)))
    print("ok")
