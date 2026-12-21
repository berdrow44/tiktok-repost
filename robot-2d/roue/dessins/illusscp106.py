"""Illustrations « SCP-106 : le Vieil Homme » dessinées en code (SVG -> PNG), même style que illus173.py
(contours épais, visages expressifs, halos, vignettage). Aucune IA d'image.
Bibliothèque reprise d'illus173.py (prisonnier, scientifique, cellule, couloir, chambre) + garde en uniforme et casque,
chaise d'appât à sangles, flaque noire corrosive, mains qui sortent du sol, dimension de poche, haut-parleurs, micro…
et SCP-106 (vieillard décharné, peau noire pourrie, goudron qui coule, yeux blancs au fond des orbites, sourire figé).
Usage : python illusscp106.py <dossier>   -> img_00.png ... img_24.png (1080x1920), img_XX_1.png… = plan animé
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resvg_py
import illus173 as L
from illus173 import W, H, OL, PEAU, PEAU_O, ORANGE, ORANGE_O, svg, g, prisonnier, tete

P106, P106_O, P106_C = "#3a3029", "#1c1612", "#6b5a4a"        # peau du Vieil Homme
GOO, GOO_C = "#0a0807", "#5a5248"                               # goudron noir + reflet
ROUILLE = "#5a3a1e"
U, U_O = "#2c3742", "#1a222b"                                   # uniforme des gardes
ARIAL = "Arial Black,Arial"
DE = os.environ.get("LANGUE", "fr") == "de"                    # version allemande : textes des dessins traduits
T = (lambda fr, de: de if DE else fr)

EXTRA = """<defs>
 <radialGradient id="oeil106" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#f6fbe6" stop-opacity="1"/><stop offset=".35" stop-color="#d8e8b0" stop-opacity=".55"/><stop offset="1" stop-color="#90a060" stop-opacity="0"/></radialGradient>
 <radialGradient id="poche" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="#2c3622"/><stop offset=".6" stop-color="#141a10"/><stop offset="1" stop-color="#050604"/></radialGradient>
 <radialGradient id="vert" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9fd070" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
 <linearGradient id="carrelage" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f9c9a"/><stop offset="1" stop-color="#5f6b6a"/></linearGradient>
 <clipPath id="haut1500"><rect x="0" y="0" width="1080" height="1500"/></clipPath>
</defs>"""


def S(*parts, vignette=True):
    return svg(EXTRA, *parts, vignette=vignette)


def clip_haut(nom, y):
    return f'<defs><clipPath id="{nom}"><rect x="-2000" y="-2000" width="5000" height="{y + 2000}"/></clipPath></defs>'


def cellule(*a, **k):
    L.RNG.seed(19)
    return L.cellule(*a, **k)


def couloir():
    L.RNG.seed(20)
    return L.couloir()


def taches(*a, **k):
    L.RNG.seed(21)
    return L.taches(*a, **k)


# ------------------------------------------------------------------ goudron / corrosion
def goutte(x, y, long=60, w=12):
    return (f'<path d="M{x - w / 2} {y} Q{x - w / 2} {y + long * .7} {x} {y + long} Q{x + w / 2} {y + long * .7} {x + w / 2} {y} Z" fill="{GOO}"/>'
            f'<circle cx="{x}" cy="{y + long}" r="{w * .8:.1f}" fill="{GOO}"/>'
            f'<circle cx="{x - w * .25:.1f}" cy="{y + long - w * .3:.1f}" r="{w * .22:.1f}" fill="{GOO_C}" opacity=".8"/>')


def flaque(cx, cy, rx, ry, seed=6, fissures=True, bulles=True):
    """flaque de goudron corrosif : bord irrégulier, auréole de rouille, fissures, bulles, reflets."""
    r = random.Random(seed)
    pts = []
    for i in range(28):
        a = i / 28 * 2 * math.pi
        k = r.uniform(.82, 1.12)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    d = "M" + " ".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " Z"
    o = f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * 1.35:.0f}" ry="{ry * 1.4:.0f}" fill="{ROUILLE}" opacity=".55" filter="url(#flou)"/>'
    if fissures:
        for i in range(10):
            a = r.uniform(0, 2 * math.pi)
            x0, y0 = cx + rx * math.cos(a), cy + ry * math.sin(a)
            x1, y1 = cx + rx * 1.55 * math.cos(a + r.uniform(-.2, .2)), cy + ry * 1.6 * math.sin(a + r.uniform(-.2, .2))
            o += f'<path d="M{x0:.0f} {y0:.0f} L{(x0 + x1) / 2 + r.uniform(-12, 12):.0f} {(y0 + y1) / 2:.0f} L{x1:.0f} {y1:.0f}" stroke="#0c0a08" stroke-width="{r.uniform(3, 7):.0f}" fill="none"/>'
    o += f'<path d="{d}" fill="{GOO}" stroke="#2a1e14" stroke-width="6" stroke-linejoin="round"/>'
    o += f'<path d="M{cx - rx * .6:.0f} {cy - ry * .35:.0f} Q{cx - rx * .1:.0f} {cy - ry * .7:.0f} {cx + rx * .45:.0f} {cy - ry * .4:.0f}" stroke="{GOO_C}" stroke-width="{max(3, ry * .08):.0f}" fill="none" opacity=".7" stroke-linecap="round"/>'
    if bulles:
        for _ in range(6):
            bx, by = cx + r.uniform(-.6, .6) * rx, cy + r.uniform(-.5, .5) * ry
            br = r.uniform(.04, .08) * rx
            o += f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{br:.0f}" fill="none" stroke="{GOO_C}" stroke-width="3" opacity=".7"/>'
    return o


def tache_mur(cx, cy, rx, ry, seed=8):
    """tache noire qui s'ouvre sur un mur : comme la flaque, avec coulures vers le bas."""
    o = flaque(cx, cy, rx, ry, seed, bulles=False)
    r = random.Random(seed + 1)
    for _ in range(7):
        x = cx + r.uniform(-.7, .7) * rx
        o += goutte(x, cy + ry * .6, r.uniform(.5, 1.3) * ry, r.uniform(10, 20))
    return o


# ------------------------------------------------------------------ SCP-106
def main106(x, y, rot=0, s=1, ouverte=True):
    """main de SCP-106 qui sort d'en bas (origine = poignet dans le goudron), doigts trop longs."""
    o = (f'<path d="M0 60 L0 -230" stroke="{OL}" stroke-width="74" stroke-linecap="round"/>'
         f'<path d="M0 60 L0 -230" stroke="{P106}" stroke-width="58" stroke-linecap="round"/>'
         f'<path d="M14 40 L16 -220" stroke="{P106_C}" stroke-width="8" opacity=".5"/>'
         f'<path d="M-18 -60 q10 -30 0 -70 M10 -120 q-8 -20 4 -50" stroke="{P106_O}" stroke-width="5" fill="none"/>'
         f'<ellipse cx="0" cy="-290" rx="62" ry="70" fill="{P106}" stroke="{OL}" stroke-width="7"/>')
    angs = (-150, -115, -90, -65) if ouverte else (-110, -98, -86, -74)
    for i, a in enumerate(angs):
        ra = math.radians(a)
        ln = (150, 175, 165, 135)[i]
        x1, y1 = 40 * math.cos(ra), -290 + 55 * math.sin(ra)
        xk, yk = x1 + ln * .55 * math.cos(ra), y1 + ln * .55 * math.sin(ra)
        ra2 = ra + (.35 if a > -90 else -.35) * (1 if ouverte else .3)
        x2, y2 = xk + ln * .5 * math.cos(ra2), yk + ln * .5 * math.sin(ra2)
        for sw, col in ((26, OL), (16, P106)):
            o += f'<path d="M{x1:.0f} {y1:.0f} L{xk:.0f} {yk:.0f} L{x2:.0f} {y2:.0f}" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        o += f'<circle cx="{xk:.0f}" cy="{yk:.0f}" r="10" fill="{P106_O}"/>'
        o += f'<path d="M{x2:.0f} {y2:.0f} l{14 * math.cos(ra2):.0f} {14 * math.sin(ra2):.0f}" stroke="#cbbf98" stroke-width="9" stroke-linecap="round"/>'
    for sw, col in ((26, OL), (16, P106)):                                       # pouce
        o += f'<path d="M50 -260 L110 -230 L150 -270" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o += goutte(-30, -240, 70, 14) + goutte(26, -200, 110, 16) + goutte(-6, -30, 60, 12)
    return g(o, x, y, s, rot)


def vieil_homme(bras="bas", bouche="sourire", flaque_pieds=True, regard=True):
    """SCP-106 : origine = centre de la tête ; pieds vers y=990. bras : bas / tend (vers l'avant) / haut."""
    r = random.Random(106)
    o = flaque(0, 990, 300, 60, 61) if flaque_pieds else ""
    # jambes maigres, genoux pliés
    for sx in (-1, 1):
        for sw, col in ((54, OL), (40, P106)):
            o += f'<path d="M{40 * sx} 460 Q{100 * sx} 600 {72 * sx} 720 L{52 * sx} 970" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        o += f'<ellipse cx="{76 * sx}" cy="720" rx="30" ry="24" fill="{P106}" stroke="{OL}" stroke-width="6"/>'
        o += f'<path d="M{52 * sx - 26} 990 Q{52 * sx} 960 {52 * sx + 30 * sx} 966 L{52 * sx + 110 * sx} 984 L{52 * sx + 110 * sx} 1000 L{52 * sx - 30 * sx} 1000 Z" fill="{P106}" stroke="{OL}" stroke-width="6"/>'
        o += f'<path d="M{60 * sx} 560 q{8 * sx} 60 0 120" stroke="{P106_C}" stroke-width="6" fill="none" opacity=".45"/>'
    # haillons autour des hanches
    o += (f'<path d="M-104 420 L104 420 L112 560 L92 520 L76 585 L52 530 L30 600 L8 535 L-14 590 L-36 528 L-58 596 L-80 526 L-100 570 Z" '
          f'fill="#1e1915" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
          '<path d="M-70 440 L-60 540 M10 440 L14 560 M70 440 L60 520" stroke="#2c241e" stroke-width="5"/>')
    # torse décharné, voûté
    o += (f'<path d="M-132 178 Q-126 98 0 108 Q126 98 132 178 Q112 320 96 440 L-96 440 Q-112 320 -132 178 Z" fill="{P106}" stroke="{OL}" stroke-width="7"/>'
          f'<path d="M60 120 Q126 130 122 200 Q104 320 92 430 L66 430 Q86 300 60 120 Z" fill="{P106_C}" opacity=".25"/>'
          f'<path d="M-122 190 Q-104 320 -92 430 L-70 430 Q-90 300 -100 180 Z" fill="{P106_O}" opacity=".55"/>')
    for y in range(205, 375, 34):                                                   # côtes
        o += f'<path d="M-96 {y} Q-56 {y + 16} -16 {y + 6}" stroke="{P106_O}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M96 {y} Q56 {y + 16} 16 {y + 6}" stroke="{P106_O}" stroke-width="7" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M90 {y - 6} Q56 {y + 8} 20 {y}" stroke="{P106_C}" stroke-width="3" fill="none" opacity=".5"/>'
    o += f'<path d="M0 150 L0 380" stroke="{P106_O}" stroke-width="6"/><ellipse cx="0" cy="410" rx="60" ry="22" fill="{P106_O}" opacity=".6"/>'
    for _ in range(40):                                                             # peau pourrie : lésions, cloques
        x, y = r.uniform(-95, 95), r.uniform(140, 430)
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(2, 7):.1f}" fill="{"#120d0a" if r.random() < .6 else "#7a6656"}" opacity=".75"/>'
    # bras
    if bras == "bas":
        arms = (((-128, 175), (-178, 420), (-160, 650)), ((128, 175), (178, 420), (160, 650)))
    elif bras == "tend":
        arms = (((-128, 175), (-250, 260), (-300, 120)), ((128, 175), (250, 250), (300, 100)))
    else:                                                                           # haut : bras levés, griffes en avant
        arms = (((-128, 175), (-230, 40), (-200, -160)), ((128, 175), (230, 40), (200, -160)))
    mains = ""
    for sh, el, ha in arms:
        for sw, col in ((46, OL), (32, P106)):
            o += f'<path d="M{sh[0]} {sh[1]} L{el[0]} {el[1]} L{ha[0]} {ha[1]}" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        o += f'<circle cx="{el[0]}" cy="{el[1]}" r="22" fill="{P106}" stroke="{OL}" stroke-width="5"/>'
        ang = math.degrees(math.atan2(ha[1] - el[1], ha[0] - el[0])) + 90
        mains += main106(ha[0], ha[1], ang, .42)
    o += mains
    # cou + tête
    o += (f'<path d="M-30 70 L-36 124 L36 124 L30 70 Z" fill="{P106_O}" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M-14 80 L-20 120 M14 80 L20 120" stroke="{P106}" stroke-width="5"/>'
          f'<ellipse cx="-84" cy="-4" rx="12" ry="24" fill="{P106_O}" stroke="{OL}" stroke-width="5"/>'
          f'<ellipse cx="84" cy="-4" rx="12" ry="24" fill="{P106_O}" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M-82 -20 Q-88 -142 0 -148 Q88 -142 82 -20 Q80 58 42 96 Q0 118 -42 96 Q-80 58 -82 -20 Z" fill="{P106}" stroke="{OL}" stroke-width="7"/>'
          f'<path d="M24 -136 Q72 -116 76 -50 Q52 -92 24 -136 Z" fill="#fff" opacity=".13"/>'
          f'<path d="M-78 0 Q-72 70 -20 100 Q-60 60 -62 0 Z" fill="{P106_O}" opacity=".6"/>')
    for i, y in enumerate((-112, -94, -76)):                                       # rides du front
        o += f'<path d="M{-50 + i * 6} {y} Q0 {y - 10} {50 - i * 6} {y}" stroke="{P106_O}" stroke-width="5" fill="none"/>'
    o += (f'<path d="M-70 10 Q-60 40 -66 70 M70 10 Q60 40 66 70 M-58 30 Q-48 60 -40 80 M58 30 Q48 60 40 80" stroke="{P106_O}" stroke-width="5" fill="none"/>'
          f'<path d="M-62 22 Q-36 34 -12 22 M12 22 Q36 34 62 22" stroke="{P106_O}" stroke-width="5" fill="none"/>')
    for _ in range(26):
        o += f'<circle cx="{r.uniform(-64, 64):.0f}" cy="{r.uniform(-130, 80):.0f}" r="{r.uniform(1.5, 5):.1f}" fill="{"#120d0a" if r.random() < .6 else "#7a6656"}" opacity=".8"/>'
    # orbites creuses, petits yeux blancs qui brillent
    for sx in (-1, 1):
        o += f'<ellipse cx="{34 * sx}" cy="-16" rx="27" ry="21" fill="#050403" stroke="{P106_O}" stroke-width="5"/>'
        if regard:
            o += f'<circle cx="{34 * sx}" cy="-14" r="24" fill="url(#oeil106)"/><circle cx="{34 * sx}" cy="-14" r="7" fill="#f6fbe6"/>'
    o += (f'<path d="M0 -6 L-8 30 L8 30 Z" fill="{P106_O}"/><ellipse cx="-7" cy="31" rx="5" ry="4" fill="#050403"/><ellipse cx="7" cy="31" rx="5" ry="4" fill="#050403"/>')
    if bouche == "sourire":                                                         # sourire figé, dents jaunies
        o += f'<path d="M-52 50 Q0 104 52 50 Q0 72 -52 50 Z" fill="#060404" stroke="{OL}" stroke-width="4"/>'
        for i, x in enumerate(range(-40, 44, 12)):
            if i in (2, 6):
                continue
            yy = 56 + abs(x) * -.05 + 8
            o += f'<rect x="{x - 4}" y="{yy:.0f}" width="9" height="{12 if i % 2 else 15}" fill="#b6a676" stroke="#2a2016" stroke-width="2"/>'
    else:                                                                           # bouche grande ouverte
        o += f'<ellipse cx="0" cy="66" rx="34" ry="34" fill="#060404" stroke="{OL}" stroke-width="5"/>'
        for x in (-22, -8, 8, 22):
            o += f'<rect x="{x - 4}" y="36" width="9" height="13" fill="#b6a676" stroke="#2a2016" stroke-width="2"/>'
    o += goutte(-46, 64, 70, 12) + goutte(18, 96, 90, 14) + goutte(60, 150, 120, 14) + goutte(-70, 260, 90, 12) + goutte(84, 330, 70, 12)
    return o


def tete106(**k):
    """tête + épaules seulement (pour sortir d'un mur / gros plans)."""
    return vieil_homme(**k)


# ------------------------------------------------------------------ humains
def garde(expr="calme", lampe=False, arme=False, recule=False):
    """garde du Site-19 : uniforme, gilet, casque. origine = centre de la tête ; pieds vers y=1000."""
    o = (f'<path d="M-120 520 L-130 950 L-30 950 L-10 560 L10 560 L30 950 L130 950 L120 520 Z" fill="{U_O}" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M-145 930 h125 v70 h-140 z M20 930 h125 v70 h-125 z" fill="#0e0f11" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M-100 640 l60 0 M40 700 l60 0" stroke="#11161c" stroke-width="5"/>'
         f'<path d="M-30 96 L-34 150 L34 150 L30 96 Z" fill="{PEAU_O}" stroke="{OL}" stroke-width="5"/>'
         f'<path d="M-160 170 Q-150 130 -40 128 L40 128 Q150 130 160 170 L150 560 L-150 560 Z" fill="{U}" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M-120 190 L120 190 L116 470 L-116 470 Z" fill="#1b232b" stroke="{OL}" stroke-width="5"/>'
         f'<rect x="-100" y="300" width="70" height="60" rx="6" fill="#141a20" stroke="{OL}" stroke-width="4"/>'
         f'<rect x="30" y="300" width="70" height="60" rx="6" fill="#141a20" stroke="{OL}" stroke-width="4"/>'
         f'<rect x="-150" y="490" width="300" height="34" fill="#0f1215" stroke="{OL}" stroke-width="4"/><rect x="-20" y="492" width="40" height="30" fill="#8a8f94"/>'
         f'<rect x="-70" y="210" width="140" height="44" rx="6" fill="#e8e4d8" stroke="{OL}" stroke-width="4"/>'
         f'<text x="0" y="243" font-family="{ARIAL}" font-weight="900" font-size="30" text-anchor="middle" fill="#1a1a1a">SCP</text>')
    if lampe:       # bras droit tendu vers l'avant avec la lampe torche
        o += (f'<path d="M-160 175 Q-215 330 -190 520" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
              f'<path d="M-160 175 Q-215 330 -190 520" fill="none" stroke="{U}" stroke-width="54" stroke-linecap="round"/>'
              f'<circle cx="-190" cy="540" r="32" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>'
              f'<path d="M160 175 Q250 300 300 360" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
              f'<path d="M160 175 Q250 300 300 360" fill="none" stroke="{U}" stroke-width="54" stroke-linecap="round"/>'
              f'<circle cx="310" cy="372" r="32" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>'
              f'<rect x="300" y="340" width="120" height="50" rx="10" fill="#2a2e31" stroke="{OL}" stroke-width="6" transform="rotate(30 310 372)"/>')
    elif recule:    # mains levées devant lui
        for sx in (-1, 1):
            o += (f'<path d="M{160 * sx} 175 Q{240 * sx} 240 {200 * sx} 40" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
                  f'<path d="M{160 * sx} 175 Q{240 * sx} 240 {200 * sx} 40" fill="none" stroke="{U}" stroke-width="54" stroke-linecap="round"/>'
                  f'<ellipse cx="{200 * sx}" cy="20" rx="34" ry="40" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>')
    else:
        for sx in (-1, 1):
            o += (f'<path d="M{160 * sx} 175 Q{215 * sx} 330 {190 * sx} 520" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
                  f'<path d="M{160 * sx} 175 Q{215 * sx} 330 {190 * sx} 520" fill="none" stroke="{U}" stroke-width="54" stroke-linecap="round"/>'
                  f'<circle cx="{190 * sx}" cy="540" r="32" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>')
    if arme:        # fusil tenu en travers
        o += (f'<path d="M-230 470 L330 150" stroke="{OL}" stroke-width="46" stroke-linecap="round"/>'
              f'<path d="M-230 470 L330 150" stroke="#2b2b2b" stroke-width="32" stroke-linecap="round"/>'
              f'<rect x="-40" y="330" width="40" height="90" fill="#2b2b2b" stroke="{OL}" stroke-width="5" transform="rotate(-30 -20 375)"/>')
    o += tete(expr)
    o += (f'<path d="M-104 -26 Q-108 -156 0 -162 Q108 -156 104 -26 L124 -18 L-124 -18 Z" fill="#20282f" stroke="{OL}" stroke-width="7"/>'
          f'<path d="M-60 -140 Q0 -158 60 -140" stroke="#3a4651" stroke-width="10" fill="none" opacity=".8"/>'
          f'<path d="M-96 -20 Q-104 60 -70 92 M96 -20 Q104 60 70 92" stroke="{OL}" stroke-width="6" fill="none"/>')
    return o


def scientifique(expr="fixe", dossier=False):
    """scientifique en blouse, AVEC jambes. origine = centre de la tête ; pieds vers y=1000."""
    o = (f'<path d="M-100 640 L-110 960 L-20 960 L-6 680 L6 680 L20 960 L110 960 L100 640 Z" fill="#2d3b45" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M-125 950 h110 v40 h-120 z M15 950 h110 v40 h-110 z" fill="#1a1414" stroke="{OL}" stroke-width="5"/>'
         f'<path d="M-30 96 L-34 150 L34 150 L30 96 Z" fill="#b88e6a" stroke="{OL}" stroke-width="5"/>'
         f'<path d="M-140 170 Q-130 120 0 118 Q130 120 140 170 L150 720 L-150 720 Z" fill="#e8ecea" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M-40 120 L0 260 L40 120" fill="#2d3b45" stroke="{OL}" stroke-width="5"/>'
         f'<rect x="-12" y="200" width="24" height="130" fill="#7a1a1a"/>'
         f'<path d="M0 260 L0 720 M70 200 q20 200 10 500" stroke="#b8bfbc" stroke-width="5" fill="none"/>'
         f'<rect x="50" y="360" width="70" height="50" rx="4" fill="none" stroke="#b8bfbc" stroke-width="4"/>')
    for sx in (-1, 1):
        if dossier and sx == 1:
            o += (f'<path d="M140 175 Q200 300 120 420" fill="none" stroke="{OL}" stroke-width="62" stroke-linecap="round"/>'
                  f'<path d="M140 175 Q200 300 120 420" fill="none" stroke="#e8ecea" stroke-width="50" stroke-linecap="round"/>'
                  f'<rect x="20" y="300" width="170" height="230" rx="8" fill="#c8a76a" stroke="{OL}" stroke-width="6" transform="rotate(-8 100 410)"/>'
                  f'<rect x="40" y="330" width="130" height="10" fill="#7a6a4a" transform="rotate(-8 100 410)"/><rect x="40" y="360" width="100" height="10" fill="#7a6a4a" transform="rotate(-8 100 410)"/>'
                  f'<circle cx="110" cy="430" r="30" fill="#d9b28f" stroke="{OL}" stroke-width="5"/>')
        else:
            o += (f'<path d="M{140 * sx} 175 Q{200 * sx} 340 {176 * sx} 540" fill="none" stroke="{OL}" stroke-width="62" stroke-linecap="round"/>'
                  f'<path d="M{140 * sx} 175 Q{200 * sx} 340 {176 * sx} 540" fill="none" stroke="#e8ecea" stroke-width="50" stroke-linecap="round"/>'
                  f'<circle cx="{176 * sx}" cy="560" r="30" fill="#d9b28f" stroke="{OL}" stroke-width="5"/>')
    o += tete(expr).replace(PEAU, "#d9b28f")
    o += '<rect x="-74" y="-30" width="62" height="40" rx="10" fill="none" stroke="#141010" stroke-width="6"/><rect x="12" y="-30" width="62" height="40" rx="10" fill="none" stroke="#141010" stroke-width="6"/><path d="M-12 -12 L12 -12" stroke="#141010" stroke-width="6"/>'
    return o


def prisonnier_assis(expr="calme", attache=True, bouche_cri=False):
    """classe D assis sur la chaise de la Procédure 106, sangles aux poignets et aux chevilles. origine = tête."""
    o = (f'<rect x="-190" y="40" width="380" height="560" rx="30" fill="#3a4048" stroke="{OL}" stroke-width="8"/>'      # dossier
         f'<rect x="-170" y="60" width="340" height="40" fill="#2a2e33"/>'
         f'<rect x="-230" y="560" width="460" height="70" rx="14" fill="#4a5058" stroke="{OL}" stroke-width="7"/>'     # assise
         f'<path d="M-200 630 L-210 990 M200 630 L210 990" stroke="#2a2e33" stroke-width="30"/>'
         f'<path d="M-200 630 L-210 990 M200 630 L210 990" stroke="{OL}" stroke-width="6" fill="none" opacity=".6"/>')
    for sx in (-1, 1):                                                                                                # jambes assises (vue de face)
        o += (f'<path d="M{-30 * sx - 90 * sx + 0} 560 L{-120 * sx} 560 L{-130 * sx} 660 L{-30 * sx} 660 Z" fill="{ORANGE}" stroke="{OL}" stroke-width="6"/>'
              f'<ellipse cx="{-80 * sx}" cy="660" rx="62" ry="42" fill="{ORANGE}" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M{-130 * sx} 670 L{-124 * sx} 930 L{-36 * sx} 930 L{-32 * sx} 670 Z" fill="{ORANGE_O}" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M{-140 * sx} 920 h{100 * sx} v46 h{-110 * sx} z" fill="#1d1d1d" stroke="{OL}" stroke-width="5"/>')
        if attache:
            o += f'<rect x="{-80 * sx - 56}" y="860" width="112" height="30" rx="6" fill="#4a2e1a" stroke="{OL}" stroke-width="5"/><rect x="{-80 * sx - 10}" y="862" width="20" height="26" fill="#b0a890"/>'
    p = prisonnier(expr, "assis")
    o += p
    if bouche_cri:
        o += f'<ellipse cx="0" cy="70" rx="30" ry="38" fill="#3a0f0f" stroke="{OL}" stroke-width="6"/>'
    for sx in (-1, 1):                                                                                                # bras sur les accoudoirs
        o += (f'<rect x="{220 * sx - 40}" y="520" width="80" height="44" rx="10" fill="#4a5058" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M{160 * sx} 175 Q{215 * sx} 330 {200 * sx} 510" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
              f'<path d="M{160 * sx} 175 Q{215 * sx} 330 {200 * sx} 510" fill="none" stroke="{ORANGE}" stroke-width="54" stroke-linecap="round"/>'
              f'<circle cx="{204 * sx}" cy="520" r="32" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>')
        if attache:
            o += f'<rect x="{204 * sx - 46}" y="470" width="92" height="30" rx="6" fill="#4a2e1a" stroke="{OL}" stroke-width="5"/><rect x="{204 * sx - 10}" y="472" width="20" height="26" fill="#b0a890"/>'
    return o


# ------------------------------------------------------------------ décors
def salle_medicale():
    o = '<rect width="1080" height="1920" fill="url(#carrelage)"/>'
    for x in range(0, W, 120):
        o += f'<line x1="{x}" y1="0" x2="{x}" y2="1300" stroke="#6a7674" stroke-width="3"/>'
    for y in range(0, 1300, 120):
        o += f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#6a7674" stroke-width="3"/>'
    o += taches(8, 0, 0, W, 1300, "#2a3030", .18)
    o += '<path d="M0 1300 L1080 1300 L1080 1920 L0 1920 Z" fill="#3c4444"/><line x1="0" y1="1300" x2="1080" y2="1300" stroke="#141010" stroke-width="8"/>'
    o += ('<rect x="760" y="420" width="260" height="380" rx="10" fill="#d8dcd8" stroke="#141010" stroke-width="8"/>'
          '<rect x="855" y="500" width="70" height="200" fill="#c4161c"/><rect x="790" y="565" width="200" height="70" fill="#c4161c"/>')
    o += '<rect x="470" y="0" width="140" height="34" fill="#efefe6" stroke="#141010" stroke-width="6"/><polygon points="480,34 600,34 1080,1920 0,1920" fill="url(#lampe)"/>'
    return o


def salle_appat(lumiere=.6):
    o = cellule(sol_y=1350, lampe_x=540, lumiere=lumiere)
    o += '<circle cx="900" cy="200" r="34" fill="#ff3020" stroke="#141010" stroke-width="6"/><circle cx="900" cy="200" r="120" fill="url(#rouge)" opacity=".7"/>'
    return o


def haut_parleur(x, y, s=1, son=False, rot=0):
    o = ('<rect x="-30" y="-40" width="60" height="80" fill="#2a2e31" stroke="#141010" stroke-width="6"/>'
         '<path d="M30 -30 L190 -110 L190 110 L30 30 Z" fill="#c9c4b6" stroke="#141010" stroke-width="8" stroke-linejoin="round"/>'
         '<ellipse cx="190" cy="0" rx="30" ry="110" fill="#3a3d40" stroke="#141010" stroke-width="8"/>')
    if son:
        o += "".join(f'<path d="M{240 + i * 60} -{90 + i * 40} Q{290 + i * 70} 0 {240 + i * 60} {90 + i * 40}" stroke="#ffd44a" stroke-width="14" fill="none" opacity="{.95 - i * .25}" stroke-linecap="round"/>' for i in range(3))
    return g(o, x, y, s, rot)


def micro(x, y, s=1):
    return g('<path d="M0 0 L0 600" stroke="#141010" stroke-width="22"/><path d="M0 0 L0 600" stroke="#5a5f64" stroke-width="12"/>'
             '<ellipse cx="0" cy="610" rx="110" ry="24" fill="#2a2e31" stroke="#141010" stroke-width="6"/>'
             '<rect x="-38" y="-130" width="76" height="140" rx="38" fill="#2a2e31" stroke="#141010" stroke-width="8"/>'
             + "".join(f'<line x1="-30" y1="{y_}" x2="30" y2="{y_}" stroke="#5a5f64" stroke-width="4"/>' for y_ in range(-110, -10, 16)), x, y, s)


def poche(oeil=False):
    """dimension de poche : couloirs de pierre pourrie qui partent dans tous les sens, sol de goudron, lueur verdâtre."""
    o = '<rect width="1080" height="1920" fill="url(#poche)"/>'
    r = random.Random(4)
    for x0, y0, w_, h_, rot in ((-60, 300, 300, 1100, -12), (820, 200, 320, 1200, 14), (300, 120, 220, 700, 32), (580, 420, 200, 640, -28),
                               (120, 1100, 360, 260, 8), (640, 1000, 380, 300, -10)):
        o += g(f'<rect x="0" y="0" width="{w_}" height="{h_}" fill="#232a1c" stroke="#0a0c08" stroke-width="10"/>'
               + "".join(f'<rect x="{r.uniform(10, w_ - 60):.0f}" y="{r.uniform(10, h_ - 120):.0f}" width="{r.uniform(40, 80):.0f}" height="{r.uniform(80, 160):.0f}" fill="#070806" stroke="#0a0c08" stroke-width="5"/>' for _ in range(2))
               + f'<rect x="0" y="0" width="{w_ * .3:.0f}" height="{h_}" fill="#3a4a2a" opacity=".35"/>', x0, y0, 1, rot)
    o += '<ellipse cx="540" cy="760" rx="520" ry="520" fill="url(#vert)"/>'
    o += flaque(540, 1700, 640, 200, 41)
    if oeil:
        o += '<ellipse cx="540" cy="520" rx="600" ry="420" fill="#000" opacity=".6" filter="url(#flou)"/>'
        for sx in (-1, 1):
            o += f'<circle cx="{540 + 150 * sx}" cy="480" r="80" fill="url(#oeil106)"/><circle cx="{540 + 150 * sx}" cy="480" r="20" fill="#f6fbe6"/>'
        o += '<path d="M330 640 Q540 800 750 640 Q540 700 330 640 Z" fill="#050303" stroke="#2a221a" stroke-width="5"/>'
        for x in range(380, 720, 34):
            o += f'<rect x="{x}" y="{652 + (abs(x - 540) * -.12) + 18:.0f}" width="18" height="26" fill="#a89a6c" opacity=".85"/>'
    return o


def chambre():
    return ('<rect width="1080" height="1920" fill="#0c0f16"/>'
            '<rect x="120" y="360" width="360" height="460" fill="#1b2536" stroke="#05070b" stroke-width="14"/><circle cx="300" cy="590" r="260" fill="url(#lune)"/>'
            '<path d="M300 360 L300 820 M120 590 L480 590" stroke="#05070b" stroke-width="12"/>'
            '<path d="M0 1350 L1080 1250 L1080 1920 L0 1920 Z" fill="#14161c"/>'
            '<rect x="40" y="1100" width="620" height="300" rx="30" fill="#1f2638" stroke="#05070b" stroke-width="10"/>'
            '<rect x="60" y="1060" width="220" height="110" rx="40" fill="#cfd4e0" stroke="#05070b" stroke-width="8" opacity=".85"/>'
            '<path d="M40 1240 Q350 1180 660 1240 L660 1400 L40 1400 Z" fill="#2c3a5a" stroke="#05070b" stroke-width="8"/>')


def odeur(x, y, n=3, col="#8fbf5a"):
    return "".join(f'<path d="M{x + i * 70} {y} q-30 -60 0 -120 q30 -60 0 -120 q-30 -60 0 -120" stroke="{col}" stroke-width="12" fill="none" opacity=".55" stroke-linecap="round"/>' for i in range(n))


def secteur():
    o = couloir()
    o += ('<rect x="30" y="560" width="330" height="100" fill="#e8c21a" stroke="#141010" stroke-width="8" transform="skewY(18)"/>'
          f'<text x="195" y="628" font-family="{ARIAL}" font-weight="900" font-size="42" text-anchor="middle" fill="#141010" transform="skewY(18)">{T("SECTEUR 6", "SEKTOR 6")}</text>')
    return o


def neons(on=True):
    if on:
        return ""
    return '<rect width="1080" height="1920" fill="#000" opacity=".7"/>'


# ------------------------------------------------------------------ plans
def plans():
    P = []
    # 0 « examen médical » : il s'assoit tranquillement, un scientifique avec son dossier
    P.append(S(salle_medicale(), g(prisonnier_assis("calme", attache=False), 420, 760, .85), g(scientifique("calme", dossier=True), 830, 900, .7),
               '<rect x="40" y="1520" width="260" height="30" fill="#c8ccd0" stroke="#141010" stroke-width="6"/><path d="M70 1550 L60 1800 M270 1550 L280 1800" stroke="#5a5f64" stroke-width="14"/>'
               '<rect x="80" y="1490" width="60" height="30" fill="#e8ecea" stroke="#141010" stroke-width="4"/><rect x="170" y="1480" width="90" height="40" rx="8" fill="#9fc4ff" stroke="#141010" stroke-width="4"/>'))
    # 1 ANIMÉ : on l'attache, le scientifique s'en va, la lumière devient rouge
    P.append([S(salle_appat(.8), g(prisonnier_assis("inquiet", attache=False), 540, 700, .95), g(scientifique("fixe"), 880, 820, .7)),
              S(salle_appat(.6), g(prisonnier_assis("inquiet"), 540, 700, .95), g(scientifique("fixe"), 960, 820, .7)),
              S(salle_appat(.3), g(prisonnier_assis("peur"), 540, 700, .95), '<rect width="1080" height="1920" fill="url(#rouge)" opacity=".35"/>')])
    # 2 une heure plus tôt : couloir du secteur 6, horloge
    P.append(S(secteur(), '<circle cx="860" cy="300" r="100" fill="#e9e4d4" stroke="#141010" stroke-width="12"/>'
               '<path d="M860 300 L860 220 M860 300 L800 300" stroke="#141010" stroke-width="12" stroke-linecap="round"/><circle cx="860" cy="300" r="12" fill="#141010"/>'))
    # 3 le garde fait sa ronde ; sous ses bottes, une petite tache noire
    P.append(S(couloir(), g(garde("calme", lampe=True), 470, 720, .78), flaque(470, 1520, 90, 24, 3, fissures=False, bulles=False)))
    # 4 ANIMÉ : gros plan du sol, la tache grandit, le béton fond (bottes en haut)
    def sol(k):
        return S('<rect width="1080" height="1920" fill="#2a2c2c"/>' + taches(18, 0, 0, W, H, "#000", .3)
                 + "".join(f'<line x1="0" y1="{y}" x2="1080" y2="{y + 60}" stroke="#1a1b1b" stroke-width="6"/>' for y in range(200, 1900, 360)),
                 flaque(540, 1250, 120 + k * 150, 70 + k * 80, 12),
                 g('<path d="M-145 930 h125 v70 h-140 z M20 930 h125 v70 h-125 z" fill="#0e0f11" stroke="#141010" stroke-width="6"/>'
                   f'<path d="M-120 520 L-130 950 L-30 950 L-10 560 L10 560 L30 950 L130 950 L120 520 Z" fill="{U_O}" stroke="#141010" stroke-width="6"/>', 540, -300, 1.05))
    P.append([sol(0), sol(1), sol(2)])
    # 5 ANIMÉ : odeur de pourriture, les néons grésillent
    def gres(on):
        return S(couloir(), flaque(470, 1540, 300, 80, 12), odeur(330, 1450), g(garde("degout"), 470, 760, .78), neons(on),
                 '' if not on else '<path d="M470 120 l-30 60 l40 -10 l-30 70" stroke="#fff6b0" stroke-width="8" fill="none"/><path d="M610 120 l30 60 l-40 -10 l30 70" stroke="#fff6b0" stroke-width="8" fill="none"/>')
    P.append([gres(True), gres(False), gres(True), gres(False)])
    # 6 ANIMÉ : deux mains noires sortent du sol devant lui
    def mains(k):
        c = clip_haut("c6", 1560)
        m = (main106(380, 1560 + 300 - k * 150, -12, .9) + main106(700, 1560 + 300 - k * 150, 14, .9))
        return S(couloir(), g(garde("peur"), 540, 520, .62), c, flaque(540, 1600, 380, 110, 12), f'<g clip-path="url(#c6)">{m}</g>')
    P.append([mains(0), mains(1), mains(2)])
    # 7 ANIMÉ : il recule, trop tard, sa botte s'enfonce dans la flaque
    def enfonce(dy, mains_on):
        c = clip_haut("c7", 1580)
        gr = g(garde("peur", recule=True), 540, 600 + dy, .9, -6)
        o = flaque(540, 1580, 400, 120, 12) + c + f'<g clip-path="url(#c7)">{gr}</g>'
        o += f'<path d="M{540 - 320} 1580 Q540 {1680} {540 + 320} 1580 Q540 1720 {540 - 320} 1580 Z" fill="{GOO}"/>'
        if mains_on:
            o += main106(360, 1700, 40, .55) + main106(720, 1700, -40, .55)
        return S(couloir(), o)
    P.append([enfonce(0, False), enfonce(110, True), enfonce(260, True)])
    # 8 ANIMÉ : il est aspiré à travers le sol (jusqu'au casque qui reste dans le goudron)
    def aspire(dy, casque=False):
        c = clip_haut("c8", 1560)
        o = flaque(540, 1560, 440, 130, 12) + c
        if not casque:
            o += f'<g clip-path="url(#c8)">{g(garde("peur", recule=True), 540, 700 + dy, .9)}</g>'
            o += f'<path d="M220 1560 Q540 1660 860 1560 Q540 1700 220 1560 Z" fill="{GOO}"/>'
        else:
            o += ('<path d="M440 1560 Q450 1460 540 1456 Q630 1460 640 1560 Z" fill="#20282f" stroke="#141010" stroke-width="8"/>'
                  '<circle cx="540" cy="1560" r="150" fill="none" stroke="#5a5248" stroke-width="6" opacity=".6"/><circle cx="540" cy="1560" r="240" fill="none" stroke="#5a5248" stroke-width="4" opacity=".4"/>')
        return S(couloir(), o)
    P.append([aspire(300), aspire(620), aspire(0, True)])
    # 9 « Ça, c'est SCP-106 » : il sort du goudron, éclairé par en dessous
    P.append(S(couloir(), '<rect width="1080" height="1920" fill="#000" opacity=".45"/>', flaque(540, 1700, 520, 140, 12),
               clip_haut("c9", 1700), f'<g clip-path="url(#c9)">{g(vieil_homme("tend"), 540, 640, 1.25)}</g>',
               f'<path d="M80 1700 Q540 1800 1000 1700 Q540 1860 80 1700 Z" fill="{GOO}"/>'))
    # 10 portrait en pied : vieillard pourri, noir comme du goudron, sourire figé
    P.append(S(cellule(lumiere=.35), '<ellipse cx="540" cy="1600" rx="520" ry="180" fill="#000" opacity=".5" filter="url(#flou)"/>',
               g(vieil_homme("bas"), 540, 440, 1.2), '<rect width="1080" height="1920" fill="#3a5020" opacity=".08"/>'))
    # 11 tout ce qu'il touche pourrit : il pose la main sur une porte blindée, qui rouille et fond autour de ses doigts
    P.append(S('<rect width="1080" height="1920" fill="#1c1f21"/>' + taches(12, 0, 0, W, H, "#000", .35),
               '<rect x="40" y="300" width="560" height="1300" rx="30" fill="url(#acier)" stroke="#141010" stroke-width="14"/>'
               '<rect x="40" y="1300" width="560" height="200" fill="url(#danger)" stroke="#141010" stroke-width="10"/>'
               + "".join(f'<circle cx="{x}" cy="{y}" r="14" fill="#2a2e31" stroke="#141010" stroke-width="4"/>' for x in (90, 550) for y in range(380, 1600, 220)),
               '<ellipse cx="380" cy="880" rx="240" ry="300" fill="#6b3b1f" opacity=".85" filter="url(#flou)"/>',
               tache_mur(380, 880, 150, 190, 9),
               '<path d="M220 700 l-60 -40 M520 720 l60 -40 M230 1060 l-60 50 M520 1050 l70 40" stroke="#3a2412" stroke-width="10"/>',
               flaque(760, 1640, 300, 70, 33), g(vieil_homme("tend", flaque_pieds=False), 740, 800, 1.0)))
    # 12 ANIMÉ : il passe à travers le mur
    mur = (f'<rect width="1080" height="1920" fill="#3a3e40"/>' + "".join(f'<line x1="0" y1="{y}" x2="1080" y2="{y}" stroke="#262a2c" stroke-width="6"/>' for y in range(120, 1500, 150))
           + "".join(f'<line x1="{x + (y // 150 % 2) * 135}" y1="{y}" x2="{x + (y // 150 % 2) * 135}" y2="{y + 150}" stroke="#262a2c" stroke-width="6"/>' for x in range(0, 1080, 270) for y in range(120, 1500, 150))
           + '<path d="M0 1500 L1080 1500 L1080 1920 L0 1920 Z" fill="url(#sol)"/>')
    P.append([S(mur, tache_mur(540, 900, 260, 380, 21)),
              S(mur, tache_mur(540, 900, 300, 420, 21), clip_haut("c12", 1240), f'<g clip-path="url(#c12)">{g(vieil_homme("tend", flaque_pieds=False), 540, 820, .85)}</g>'),
              S(mur, tache_mur(540, 900, 300, 420, 21), flaque(560, 1660, 300, 70, 33), g(vieil_homme("bas", flaque_pieds=False), 560, 740, .9))])
    # 13 trois gardes disparus : trois casques dans trois flaques (compteur en HUD)
    casque = lambda x, y, s: g('<path d="M-100 0 Q-96 -110 0 -116 Q96 -110 100 0 Z" fill="#20282f" stroke="#141010" stroke-width="8"/><path d="M-60 -90 Q0 -106 60 -90" stroke="#3a4651" stroke-width="10" fill="none"/>', x, y, s)
    P.append(S(couloir(), flaque(260, 1480, 180, 50, 1), casque(260, 1485, .8), flaque(780, 1560, 200, 56, 2), casque(780, 1565, .9),
               flaque(520, 1760, 260, 70, 3), casque(520, 1770, 1.1)))
    # 14 la dimension de poche : un labyrinthe noir
    P.append(S(poche()))
    # 15 ANIMÉ : un garde court dans le labyrinthe… et les yeux de 106 dans le noir au-dessus de lui
    P.append([S(poche(), g(garde("peur", recule=True), 520, 1100, .45)),
              S(poche(oeil=True), g(garde("peur", recule=True), 600, 1150, .45))])
    # 16 « pourquoi ne pas le tuer ? » : scientifiques derrière la vitre, écran avec sa silhouette
    sil = g(vieil_homme("bas", flaque_pieds=False).replace(P106, "#0b1a12").replace(P106_O, "#0b1a12").replace(P106_C, "#0b1a12"), 0, 0, 1)
    P.append(S('<rect width="1080" height="1920" fill="#101514"/>',
               '<rect x="60" y="300" width="960" height="900" fill="#1f3a33" stroke="#141010" stroke-width="16"/>',
               g(scientifique("inquiet"), 260, 620, .7), g(scientifique("fixe"), 540, 560, .75), g(scientifique("inquiet"), 820, 640, .7),
               '<rect x="60" y="300" width="960" height="900" fill="#7fffd0" opacity=".10"/>'
               '<rect x="0" y="1200" width="1080" height="720" fill="#151a19"/>'
               '<rect x="300" y="1280" width="480" height="380" fill="#0c3326" stroke="#141010" stroke-width="12"/>',
               g(sil, 540, 1370, .25), '<rect x="300" y="1280" width="480" height="380" fill="#5dffb0" opacity=".12"/>',
               f'<text x="540" y="1740" font-family="{ARIAL}" font-weight="900" font-size="70" text-anchor="middle" fill="#5dffb0">SCP-106</text>'))
    # 17 ANIMÉ : balles, lance-flammes… rien, il continue d'avancer
    traceurs = "".join(f'<path d="M{x} {y} L{x + 220} {y - 60}" stroke="#ffe080" stroke-width="7" opacity=".9" stroke-linecap="round"/>' for x, y in ((320, 1150), (380, 1020), (300, 1260)))
    def tir(x106, flamme=False):
        o = cellule(lumiere=.5) + g(vieil_homme("tend"), x106, 600, .8)
        o += "".join(f'<circle cx="{x106 + dx}" cy="{600 + dy}" r="9" fill="#050403" stroke="{GOO_C}" stroke-width="3"/>' for dx, dy in ((-40, 220), (30, 300), (-10, 380), (50, 180)))
        o += g(garde("peur", arme=True), 200, 1000, .7)
        o += traceurs if not flamme else ('<path d="M360 1120 Q520 900 760 820 Q900 900 860 1060 Q700 1160 380 1190 Z" fill="#d83a10" opacity=".85"/>'
                                          '<path d="M370 1135 Q540 980 740 900 Q820 960 800 1040 Q640 1120 390 1175 Z" fill="#ff8a20" opacity=".9"/>'
                                          '<path d="M380 1150 Q560 1050 720 980 Q740 1020 700 1050 Q560 1110 400 1165 Z" fill="#ffe060"/>'
                                          '<ellipse cx="720" cy="960" rx="260" ry="200" fill="#ff8a20" opacity=".25" filter="url(#flou)"/>')
        return S(o)
    P.append([tir(860), tir(760, True), tir(660)])
    # 18 dossier « PROCÉDURE 106 » sur le bureau
    photo = g('<rect x="-160" y="-210" width="320" height="420" fill="#ddd8cc" stroke="#141010" stroke-width="6"/><rect x="-140" y="-190" width="280" height="300" fill="#2b2b2b"/>'
              + g(vieil_homme("bas", flaque_pieds=False), 0, -150, .26).replace(P106, "#8a8a8a").replace(P106_O, "#555").replace(P106_C, "#aaa"), -120, -100)
    P.append(S('<rect width="1080" height="1920" fill="#15120f"/><path d="M0 1050 L1080 900 L1080 1920 L0 1920 Z" fill="#3b2a1d"/>'
               '<ellipse cx="850" cy="700" rx="420" ry="420" fill="#ffe2a0" opacity=".16" filter="url(#flou)"/>',
               g('<rect x="-360" y="-460" width="720" height="920" fill="#d9c79f" stroke="#141010" stroke-width="8"/>' + photo
                 + f'<text x="0" y="250" font-family="{ARIAL}" font-weight="900" font-size="74" text-anchor="middle" fill="#141010">{T("PROCÉDURE", "PROZEDUR")}</text>'
                 + f'<text x="0" y="350" font-family="{ARIAL}" font-weight="900" font-size="96" text-anchor="middle" fill="#b3121a">106</text>'
                 + '<rect x="70" y="-330" width="250" height="90" fill="none" stroke="#b3121a" stroke-width="10" transform="rotate(-12 195 -285)"/>'
                 + f'<text x="195" y="-268" font-family="{ARIAL}" font-weight="900" font-size="40" text-anchor="middle" fill="#b3121a" transform="rotate(-12 195 -285)">{T("SECRET", "GEHEIM")}</text>'
                 + ''.join(f'<rect x="-280" y="{y}" width="{w_}" height="16" fill="#7a6a4a" opacity=".6"/>' for y, w_ in ((385, 520), (420, 380))), 540, 1240, 1, -5)))
    # 19 la salle de l'appât : un prisonnier attaché, un micro, des haut-parleurs
    P.append(S(salle_appat(.55), haut_parleur(60, 340, .9), haut_parleur(1020, 340, .9, rot=180).replace('rotate(180)', 'rotate(180) scale(1,-1)'),
               g(prisonnier_assis("fixe"), 540, 740, .9), micro(780, 1100, .9)))
    # 20 ANIMÉ : « le prisonnier, c'est lui » : il hurle dans le micro… les haut-parleurs hurlent dans tout le site
    P.append([S(salle_appat(.4), g(prisonnier_assis("peur", bouche_cri=True), 540, 520, 1.8), '<rect width="1080" height="1920" fill="url(#rouge)" opacity=".25"/>'),
              S(couloir(), haut_parleur(80, 600, 1.4, son=True), haut_parleur(1000, 1000, 1.4, son=True, rot=180), '<rect width="1080" height="1920" fill="url(#rouge)" opacity=".2"/>')])
    # 21 caméra 3 : le Vieil Homme rentre dans sa cellule (HUD caméra)
    P.append(S(cellule(sol_y=760, lampe_x=540, lumiere=.6), tache_mur(300, 420, 120, 160, 5), flaque(620, 1260, 260, 60, 7),
               g(vieil_homme("bas", flaque_pieds=False), 620, 640, .6),
               '<rect x="40" y="760" width="200" height="500" fill="#3a3f44" stroke="#141010" stroke-width="8"/>'))
    P.append(None)                                            # 22 NOIR
    # 23 caméra 9, même seconde : une tache noire s'ouvre sur le mur, juste derrière sa chaise
    P.append(S(salle_appat(.5), tache_mur(540, 520, 330, 330, 23), g(vieil_homme("haut", flaque_pieds=False), 540, 560, .9),
               '<rect x="0" y="0" width="1080" height="1920" fill="none"/>',
               g(prisonnier_assis("peur"), 540, 900, .75), micro(840, 1250, .7)))
    # 24 fin : ta chambre la nuit, odeur de pourriture, tache noire au pied du lit
    P.append(S(chambre(), flaque(760, 1600, 300, 80, 55), odeur(620, 1420, 4), clip_haut("c24", 1600),
               f'<g clip-path="url(#c24)">{main106(660, 1800, -14, .8) + main106(870, 1800, 16, .8)}</g>'))
    return P


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, s in enumerate(plans()):
        if s is None:
            continue                                          # plan NOIR
        for j, s_ in enumerate(s if isinstance(s, list) else [s]):   # plan animé : img_XX.png, img_XX_1.png, img_XX_2.png…
            nom = f"img_{i:02d}" + (f"_{j}" if j else "")
            open(os.path.join(out, nom + ".png"), "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s_)))
    print("ok")
