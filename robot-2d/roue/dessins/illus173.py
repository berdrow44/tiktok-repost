"""Illustrations SCP-173 dessinées en code (SVG -> PNG), style 2D « Ton histoire du soir » : contours épais,
visages expressifs, éclairage sombre au halo, vignettage. Aucune IA d'image.
Usage : python illus173.py <dossier>   -> img_00.png ... img_24.png (1080x1920)
"""
import os, sys, math, random
import resvg_py

W, H = 1080, 1920
OL = "#141010"          # contour
PEAU, PEAU_O = "#dcae86", "#b4825e"
ORANGE, ORANGE_O = "#e2681c", "#a9460c"
BETON, BETON_O = "#cbc6b8", "#8f897a"
RNG = random.Random(173)

DEFS = f"""
<defs>
 <radialGradient id="lampe" cx="50%" cy="0%" r="75%"><stop offset="0" stop-color="#fff6d8" stop-opacity=".55"/><stop offset=".6" stop-color="#fff0c0" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
 <radialGradient id="vig" cx="50%" cy="45%" r="70%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient>
 <radialGradient id="rouge" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff2a1a" stop-opacity=".9"/><stop offset="1" stop-color="#ff0000" stop-opacity="0"/></radialGradient>
 <radialGradient id="lune" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9fb6e0" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
 <linearGradient id="mur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2e30"/><stop offset="1" stop-color="#1b1e1f"/></linearGradient>
 <linearGradient id="sol" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c2c2a"/><stop offset="1" stop-color="#121211"/></linearGradient>
 <linearGradient id="acier" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3f44"/><stop offset=".5" stop-color="#5b6166"/><stop offset="1" stop-color="#2f3337"/></linearGradient>
 <pattern id="danger" width="120" height="120" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="60" height="120" fill="#e8c21a"/><rect x="60" width="60" height="120" fill="#151515"/></pattern>
 <filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix type="saturate" values="0"/></filter>
 <filter id="flou"><feGaussianBlur stdDeviation="14"/></filter>
 <filter id="flouX"><feGaussianBlur stdDeviation="40 4"/></filter>
 <filter id="doux"><feGaussianBlur stdDeviation="3"/></filter>
 <filter id="sepia"><feColorMatrix type="matrix" values=".39 .77 .19 0 0  .35 .69 .17 0 0  .27 .53 .13 0 0  0 0 0 1 0"/></filter>
</defs>"""


def svg(*parts, vignette=True):
    v = (f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".10"/>'
         f'<rect width="{W}" height="{H}" fill="url(#vig)"/>') if vignette else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}{"".join(parts)}{v}</svg>'


def g(content, x=0, y=0, s=1, rot=0, extra=""):
    return f'<g transform="translate({x},{y}) rotate({rot}) scale({s})" {extra}>{content}</g>'


# ------------------------------------------------------------------ décors
def taches(n, x0, y0, x1, y1, col="#000", op=.18):
    out = ""
    for _ in range(n):
        x, y = RNG.uniform(x0, x1), RNG.uniform(y0, y1)
        out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{RNG.uniform(20, 90):.0f}" ry="{RNG.uniform(8, 40):.0f}" fill="{col}" opacity="{op}" filter="url(#flou)"/>'
    return out


def cellule(sol_y=1250, lampe_x=540, lumiere=1.0, porte=False):
    p = f'<rect width="{W}" height="{H}" fill="url(#mur)"/>'
    for x in range(0, W, 270):                                       # dalles de béton
        p += f'<line x1="{x}" y1="0" x2="{x}" y2="{sol_y}" stroke="#151718" stroke-width="5"/>'
    for y in range(160, sol_y, 330):
        p += f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#151718" stroke-width="4"/>'
    p += taches(14, 0, 0, W, sol_y, "#5a3020", .16) + taches(10, 0, 0, W, sol_y, "#000", .25)
    p += f'<path d="M0 {sol_y} L{W} {sol_y} L{W} {H} L0 {H} Z" fill="url(#sol)"/>'
    p += f'<line x1="0" y1="{sol_y}" x2="{W}" y2="{sol_y}" stroke="#0c0c0c" stroke-width="8"/>'
    p += f'<ellipse cx="{lampe_x}" cy="{sol_y + 260}" rx="60" ry="16" fill="#0a0a0a"/>'          # bonde
    if porte:
        p += f'<rect x="760" y="{sol_y - 760}" width="260" height="760" fill="url(#acier)" stroke="{OL}" stroke-width="8"/>'
        p += f'<rect x="760" y="{sol_y - 120}" width="260" height="80" fill="url(#danger)" stroke="{OL}" stroke-width="6"/>'
    p += f'<rect x="{lampe_x - 70}" y="0" width="140" height="34" fill="#cfcfc4" stroke="{OL}" stroke-width="6"/>'
    p += f'<polygon points="{lampe_x - 60},34 {lampe_x + 60},34 {lampe_x + 520},{H} {lampe_x - 520},{H}" fill="url(#lampe)" opacity="{lumiere}"/>'
    return p


def couloir():
    p = f'<rect width="{W}" height="{H}" fill="#202426"/>'
    p += '<polygon points="0,0 380,520 380,1300 0,1920" fill="#2c3133"/><polygon points="1080,0 700,520 700,1300 1080,1920" fill="#262a2c"/>'
    p += '<polygon points="380,520 700,520 700,1300 380,1300" fill="#15181a"/>'
    p += '<polygon points="0,1920 380,1300 700,1300 1080,1920" fill="#1b1d1d"/>'
    for i, y in enumerate((120, 380, 560)):
        w = 220 - i * 70
        p += f'<rect x="{540 - w / 2}" y="{y}" width="{w}" height="{18 - i * 4}" fill="#f4f0d8"/>'
        p += f'<ellipse cx="540" cy="{y + 30}" rx="{w * 1.6}" ry="{w * .6}" fill="#fff4cf" opacity=".10" filter="url(#flou)"/>'
    p += taches(10, 0, 300, W, 1800, "#000", .3)
    return p


# ------------------------------------------------------------------ personnages
def yeux(expr):
    if expr == "ferme":
        return (f'<path d="M-62 -8 Q-38 6 -14 -8" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
                f'<path d="M14 -8 Q38 6 62 -8" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>')
    rx, ry, pr = {"calme": (20, 11, 8), "inquiet": (21, 14, 8), "peur": (25, 22, 6), "fixe": (26, 23, 7), "rouge": (25, 21, 7),
                  "pleure": (25, 21, 7), "degout": (20, 9, 7)}.get(expr, (21, 13, 8))
    o = ""
    for sx in (-1, 1):
        cx = 38 * sx
        blanc = "#f3e6dc" if expr in ("rouge", "pleure") else "#f6f2ea"
        o += f'<ellipse cx="{cx}" cy="-6" rx="{rx}" ry="{ry}" fill="{blanc}" stroke="{OL}" stroke-width="4"/>'
        if expr in ("rouge", "pleure", "fixe"):
            for a in (-30, 10, 160, 200):
                r_ = math.radians(a)
                o += (f'<path d="M{cx + rx * .95 * math.cos(r_):.0f} {-6 + ry * .9 * math.sin(r_):.0f} l{-8 * math.cos(r_):.0f} {-5 * math.sin(r_):.0f} '
                      f'l{-5:.0f} {3:.0f}" stroke="#c22" stroke-width="2.5" fill="none"/>')
            o += f'<ellipse cx="{cx}" cy="{-6 + ry + 4}" rx="{rx}" ry="6" fill="#b03030" opacity=".45"/>'
        o += f'<circle cx="{cx + (2 if expr != "peur" else 0)}" cy="-5" r="{pr}" fill="{OL}"/><circle cx="{cx + 4}" cy="-9" r="2.5" fill="#fff"/>'
        if expr in ("calme", "inquiet"):
            o += f'<path d="M{cx - rx - 2} -10 Q{cx} {-6 - ry - 8} {cx + rx + 2} -10" fill="{PEAU}" stroke="{OL}" stroke-width="4"/>'  # paupière lourde
    return o


def visage(expr):
    o = yeux(expr)
    sourc = {"calme": (-6, -4), "inquiet": (8, -8), "peur": (18, -12), "fixe": (6, -6), "rouge": (12, -10), "pleure": (16, -14),
             "degout": (-4, 10), "ferme": (4, -4)}[expr]
    for sx in (-1, 1):                                                  # sourcils
        o += f'<path d="M{sx * 14} {-40 - sourc[0] * .4} L{sx * 66} {-36 + sourc[1] * .3 - 4}" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    o += f'<path d="M-4 0 Q-10 30 4 36" fill="none" stroke="{PEAU_O}" stroke-width="5"/>'        # nez
    bouche = {"calme": "M-24 62 Q0 66 24 60", "inquiet": "M-22 66 Q0 56 22 66", "fixe": "M-20 64 L20 64",
              "rouge": "M-22 66 Q0 58 22 66", "degout": "M-26 64 Q-12 54 0 64 Q12 74 26 62", "ferme": "M-22 64 Q0 58 22 64"}.get(expr)
    if expr in ("peur", "pleure"):
        o += f'<ellipse cx="0" cy="66" rx="{22 if expr == "peur" else 18}" ry="{26 if expr == "peur" else 14}" fill="#3a0f0f" stroke="{OL}" stroke-width="5"/>'
    else:
        o += f'<path d="{bouche}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
    if expr in ("pleure", "rouge"):
        for sx in (-1, 1):
            o += f'<path d="M{sx * 40} 18 q{sx * 4} 40 {sx * -2} 70" stroke="#9fd0ff" stroke-width="7" fill="none" opacity=".85" stroke-linecap="round"/>'
    if expr in ("fixe", "peur", "inquiet"):
        o += '<path d="M70 -60 q10 18 0 26 q-10 -8 0 -26" fill="#bfe3ff" stroke="#5a8fb0" stroke-width="3"/>'  # sueur
    return o


def cheveux():
    """cheveux courts foncés, mèches dessinées une à une."""
    r = random.Random(7)
    o = (f'<path d="M-92 -24 Q-100 -140 0 -146 Q100 -140 92 -24 Q84 -70 60 -92 Q0 -112 -60 -92 Q-84 -70 -92 -24 Z" fill="#2a1d16" stroke="{OL}" stroke-width="6"/>'
         '<path d="M-60 -92 Q-20 -84 10 -100 Q40 -84 60 -92" fill="none" stroke="#1a110c" stroke-width="5"/>')
    for _ in range(46):
        x = r.uniform(-80, 80)
        y = -140 + abs(x) * .25 + r.uniform(0, 14)
        o += f'<path d="M{x:.0f} {y:.0f} q{r.uniform(-6, 6):.0f} {r.uniform(5, 9):.0f} {r.uniform(-4, 8):.0f} {r.uniform(10, 16):.0f}" stroke="#4a3426" stroke-width="3" fill="none" opacity=".8"/>'
    o += '<path d="M-40 -136 Q10 -150 54 -126" stroke="#6a5040" stroke-width="6" fill="none" opacity=".5"/>'
    return o


def peau_details(expr):
    r = random.Random(11)
    o = ('<ellipse cx="-56" cy="34" rx="26" ry="14" fill="#e0866e" opacity=".25" filter="url(#doux)"/>'      # joues
         '<ellipse cx="56" cy="34" rx="26" ry="14" fill="#e0866e" opacity=".25" filter="url(#doux)"/>'
         f'<path d="M-62 14 Q-38 26 -14 14" stroke="{PEAU_O}" stroke-width="4" fill="none" opacity=".7"/>'    # cernes
         f'<path d="M14 14 Q38 26 62 14" stroke="{PEAU_O}" stroke-width="4" fill="none" opacity=".7"/>'
         f'<path d="M-70 -2 Q-80 40 -60 70" stroke="{PEAU_O}" stroke-width="5" fill="none" opacity=".5"/>'    # pommettes
         f'<path d="M70 -2 Q80 40 60 70" stroke="{PEAU_O}" stroke-width="5" fill="none" opacity=".5"/>'
         f'<path d="M-14 36 Q0 44 14 36" stroke="{PEAU_O}" stroke-width="4" fill="none"/>'                   # narines
         f'<path d="M-30 -62 Q0 -70 30 -62" stroke="{PEAU_O}" stroke-width="3" fill="none" opacity=".5"/>')   # front
    for _ in range(70):                                                                                  # barbe de 3 jours
        a = r.uniform(.15, 2.99)
        rr = r.uniform(.72, .98)
        x, y = 84 * rr * math.cos(a), 96 * rr * math.sin(a) + 4
        if y > 40:
            o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="1.8" fill="#3a2a20" opacity=".55"/>'
    for _ in range(12):                                                                                  # grain de peau
        o += f'<circle cx="{r.uniform(-70, 70):.0f}" cy="{r.uniform(-90, 80):.0f}" r="{r.uniform(1.5, 3):.1f}" fill="{PEAU_O}" opacity=".45"/>'
    if expr not in ("peur", "pleure"):
        o += '<path d="M-20 78 Q0 86 20 78" stroke="#a5614e" stroke-width="4" fill="none" opacity=".6"/>'  # lèvre inférieure
    return o


def tete(expr):
    oreille = lambda sx: (f'<ellipse cx="{92 * sx}" cy="6" rx="16" ry="26" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>'
                          f'<path d="M{92 * sx} -10 q{8 * sx} 14 0 30" stroke="{PEAU_O}" stroke-width="4" fill="none"/>')
    return (oreille(-1) + oreille(1)
            + f'<path d="M-90 -10 Q-92 -128 0 -132 Q92 -128 90 -10 Q86 92 0 108 Q-86 92 -90 -10 Z" fill="{PEAU}" stroke="{OL}" stroke-width="6"/>'
            f'<path d="M30 -120 Q80 -100 86 -30 Q60 -70 30 -120 Z" fill="#fff" opacity=".18"/>'
            f'<path d="M-86 10 Q-80 80 0 104 Q-60 70 -66 10 Z" fill="{PEAU_O}" opacity=".45"/>'
            + peau_details(expr) + cheveux() + visage(expr))


def prisonnier(expr="calme", pose="debout", num="D-9341", tint=None):
    """origine = centre de la tête. Corps debout ~ jusqu'à y=1000."""
    o = ""
    if pose == "genoux":
        # à genoux : pieds derrière, cuisses vers l'avant, genoux posés au sol
        o += (f'<path d="M-200 700 q-60 0 -70 -30 q30 -20 80 -10 z M200 700 q60 0 70 -30 q-30 -20 -80 -10 z" fill="#1d1d1d" stroke="{OL}" stroke-width="5"/>'
              f'<path d="M-200 690 L-130 700 M200 690 L130 700" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
              f'<path d="M-200 690 L-130 700 M200 690 L130 700" stroke="{ORANGE_O}" stroke-width="52" stroke-linecap="round"/>'
              f'<path d="M-100 520 L-130 700 M100 520 L130 700" stroke="{OL}" stroke-width="112" stroke-linecap="round"/>'
              f'<path d="M-100 520 L-130 700 M100 520 L130 700" stroke="{ORANGE}" stroke-width="96" stroke-linecap="round"/>'
              f'<ellipse cx="-132" cy="712" rx="56" ry="22" fill="{ORANGE_O}" stroke="{OL}" stroke-width="5"/>'
              f'<ellipse cx="132" cy="712" rx="56" ry="22" fill="{ORANGE_O}" stroke="{OL}" stroke-width="5"/>')
    elif pose == "debout":
        o += (f'<path d="M-120 520 L-130 960 L-30 960 L-10 560 L10 560 L30 960 L130 960 L120 520 Z" fill="{ORANGE_O}" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M-140 950 h120 v40 h-130 z M20 950 h120 v40 h-120 z" fill="#1d1d1d" stroke="{OL}" stroke-width="5"/>')
    o += (f'<path d="M-30 96 L-34 150 L34 150 L30 96 Z" fill="{PEAU_O}" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M-160 170 Q-150 130 -40 128 L40 128 Q150 130 160 170 L150 560 L-150 560 Z" fill="{ORANGE}" stroke="{OL}" stroke-width="6"/>'
          f'<path d="M-40 128 L0 200 L40 128" fill="none" stroke="{ORANGE_O}" stroke-width="7"/>'
          f'<path d="M0 200 L0 540" stroke="{ORANGE_O}" stroke-width="5"/>'
          f'<path d="M60 150 Q150 150 150 300 L150 560 L100 560 Q120 300 60 150 Z" fill="{ORANGE_O}" opacity=".55"/>'
          # plis, coutures, poche, saletés de la combinaison
          f'<path d="M-120 240 q30 60 10 140 M-60 380 q20 50 -10 120 M110 230 q-20 70 0 150 M-140 470 h280" stroke="{ORANGE_O}" stroke-width="5" fill="none" opacity=".8"/>'
          f'<path d="M-150 175 Q-150 360 -146 556" stroke="#7a3008" stroke-width="3" stroke-dasharray="10 8" fill="none"/>'
          f'<path d="M150 175 Q150 360 146 556" stroke="#7a3008" stroke-width="3" stroke-dasharray="10 8" fill="none"/>'
          f'<rect x="-120" y="260" width="80" height="70" rx="6" fill="none" stroke="{ORANGE_O}" stroke-width="5"/>'
          f'<ellipse cx="-60" cy="440" rx="30" ry="16" fill="#5a2a10" opacity=".35" filter="url(#doux)"/>'
          f'<ellipse cx="90" cy="500" rx="40" ry="14" fill="#3a1a08" opacity=".3" filter="url(#doux)"/>'
          f'<path d="M-36 150 Q0 172 36 150" stroke="{PEAU_O}" stroke-width="6" fill="none" opacity=".7"/>'
          f'<rect x="20" y="300" width="110" height="44" rx="6" fill="#f0e6d0" stroke="{OL}" stroke-width="4"/>'
          f'<text x="75" y="333" font-family="Arial Black,Arial" font-weight="900" font-size="30" text-anchor="middle" fill="#1a1a1a">{num}</text>')
    if pose in ("debout", "genoux"):
        o += (f'<path d="M-160 175 Q-215 330 -190 520" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
              f'<path d="M-160 175 Q-215 330 -190 520" fill="none" stroke="{ORANGE}" stroke-width="54" stroke-linecap="round"/>'
              f'<path d="M160 175 Q215 330 190 520" fill="none" stroke="{OL}" stroke-width="66" stroke-linecap="round"/>'
              f'<path d="M160 175 Q215 330 190 520" fill="none" stroke="{ORANGE}" stroke-width="54" stroke-linecap="round"/>'
              f'<circle cx="-190" cy="540" r="32" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>'
              f'<circle cx="190" cy="540" r="32" fill="{PEAU}" stroke="{OL}" stroke-width="5"/>')
    o += tete(expr)
    if tint:
        o = f'<g>{o}<rect x="-400" y="-300" width="800" height="1400" fill="{tint}" opacity=".35" style="mix-blend-mode:multiply"/></g>'
    return o


def balai(x, y, rot=0):
    return g(f'<rect x="-9" y="-520" width="18" height="560" rx="6" fill="#7a5a36" stroke="{OL}" stroke-width="5"/>'
             f'<path d="M-60 30 L60 30 L80 120 L-80 120 Z" fill="#d8d0bd" stroke="{OL}" stroke-width="5"/>'
             + "".join(f'<path d="M{i} 120 q{RNG.uniform(-10, 10):.0f} 40 {RNG.uniform(-12, 12):.0f} 80" stroke="#b9b09b" stroke-width="10" fill="none"/>' for i in range(-70, 80, 20)),
             x, y, 1, rot)


def seau(x, y):
    return g(f'<path d="M-80 0 L80 0 L64 150 L-64 150 Z" fill="#5a636a" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M-80 0 Q0 -90 80 0" fill="none" stroke="{OL}" stroke-width="7"/>'
             f'<ellipse cx="0" cy="0" rx="80" ry="18" fill="#2a2f33" stroke="{OL}" stroke-width="5"/>', x, y)


def statue(visage_vu=True, bras="bas", taches_sang=True):
    """SCP-173 : origine = centre de la tête ; hauteur totale ~ 1000."""
    o = ""
    for a, b in (((-46, 440), (-70, 1000)), ((46, 440), (66, 1000))):          # jambes
        o += f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{OL}" stroke-width="58" stroke-linecap="round"/>'
        o += f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{BETON}" stroke-width="44" stroke-linecap="round"/>'
    if bras == "bas":
        arms = (((-110, 150), (-150, 640)), ((110, 150), (150, 640)))
    else:                                                                       # bras tendus vers l'avant
        arms = (((-110, 150), (-60, -40)), ((110, 150), (80, -60)))
    for a, b in arms:
        o += f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{OL}" stroke-width="50" stroke-linecap="round"/>'
        o += f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{BETON}" stroke-width="37" stroke-linecap="round"/>'
    o += (f'<path d="M-120 130 Q-130 110 -60 100 L60 100 Q130 110 120 130 L90 470 L-90 470 Z" fill="{BETON}" stroke="{OL}" stroke-width="7"/>'
          f'<path d="M50 120 L90 140 L70 460 L30 460 Z" fill="{BETON_O}" opacity=".55"/>')
    for _ in range(9):                                                          # armatures rouillées qui dépassent
        x, y = RNG.uniform(-100, 100), RNG.uniform(140, 460)
        a = RNG.uniform(0, 6.28)
        o += f'<path d="M{x:.0f} {y:.0f} l{50 * math.cos(a):.0f} {50 * math.sin(a):.0f}" stroke="#6b3b1f" stroke-width="8" stroke-linecap="round"/>'
    for _ in range(14):                                                         # fissures
        x, y = RNG.uniform(-90, 90), RNG.uniform(130, 460)
        o += f'<path d="M{x:.0f} {y:.0f} l{RNG.uniform(-20, 20):.0f} {RNG.uniform(10, 30):.0f} l{RNG.uniform(-15, 15):.0f} {RNG.uniform(5, 25):.0f}" stroke="#6f6a5d" stroke-width="3" fill="none"/>'
    r = random.Random(3)
    for _ in range(120):                                                        # grain et trous du béton
        x, y = r.uniform(-100, 100), r.uniform(120, 460)
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(1.5, 4.5):.1f}" fill="{"#8a8476" if r.random() < .7 else "#e6e2d6"}" opacity=".7"/>'
    for _ in range(6):                                                          # coulures de rouille
        x = r.uniform(-90, 90)
        o += f'<path d="M{x:.0f} {r.uniform(150, 300):.0f} q{r.uniform(-6, 6):.0f} 40 0 {r.uniform(60, 130):.0f}" stroke="#7a4a2a" stroke-width="{r.uniform(4, 8):.0f}" fill="none" opacity=".55"/>'
    if taches_sang:
        o += '<path d="M-60 200 q20 40 -6 90 q30 -20 36 30" stroke="#6e1410" stroke-width="16" fill="none" opacity=".8"/>'
        o += '<path d="M70 300 q-10 50 10 110" stroke="#5a1a10" stroke-width="12" fill="none" opacity=".7"/>'
    o += f'<path d="M-24 70 L-26 108 L26 108 L24 70 Z" fill="{BETON_O}" stroke="{OL}" stroke-width="5"/>'
    o += (f'<ellipse cx="0" cy="-10" rx="74" ry="96" fill="{BETON}" stroke="{OL}" stroke-width="7"/>'
          f'<path d="M30 -90 Q70 -60 70 -10 Q50 -50 30 -90 Z" fill="#fff" opacity=".22"/>'
          f'<path d="M-70 0 Q-60 70 0 84 Q-46 50 -52 0 Z" fill="{BETON_O}" opacity=".5"/>')
    for _ in range(50):
        o += f'<circle cx="{r.uniform(-60, 60):.0f}" cy="{r.uniform(-90, 70):.0f}" r="{r.uniform(1.2, 3.5):.1f}" fill="#8a8476" opacity=".7"/>'
    o += '<path d="M-30 -96 l10 24 l-8 16 M44 -70 l-12 20 l6 18" stroke="#6f6a5d" stroke-width="3" fill="none"/>'
    if visage_vu:
        o += ('<path d="M-52 -42 q20 -14 34 4 q4 22 -14 30 q-26 4 -24 -20 z" fill="#c4161c"/>'
              '<path d="M-40 -8 q-2 26 2 40" stroke="#c4161c" stroke-width="7" fill="none"/>'
              '<path d="M18 -40 q22 -14 36 6 q2 22 -16 28 q-26 2 -20 -34 z" fill="#1f9a3a"/>'
              '<path d="M36 -6 q2 30 -4 52" stroke="#1f9a3a" stroke-width="7" fill="none"/>'
              '<path d="M-40 40 Q0 70 44 36" stroke="#c4161c" stroke-width="12" fill="none" stroke-linecap="round"/>'
              '<path d="M10 58 q2 20 -2 34" stroke="#c4161c" stroke-width="6" fill="none"/>')
    return o


def ombre_statue():
    return f'<g opacity=".9">{statue(False, "avant", False).replace(BETON, "#120606").replace(BETON_O, "#120606").replace("#fff", "#120606")}</g>'


def scientifique(x, y, s=1):
    return g(f'<path d="M-130 170 Q-120 120 0 118 Q120 120 130 170 L140 700 L-140 700 Z" fill="#e8ecea" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M-40 120 L0 260 L40 120" fill="#2d3b45" stroke="{OL}" stroke-width="5"/>'
             f'<rect x="-14" y="200" width="28" height="140" fill="#7a1a1a"/>' + tete("fixe").replace(PEAU, "#d9b28f"), x, y, s)


# ------------------------------------------------------------------ plans
def plans():
    P = []
    # 0 couloir : prisonnier calme avec balai et seau, garde derrière
    garde = g(f'<path d="M-110 170 L110 170 L120 900 L-120 900 Z" fill="#1d2228"/><circle cx="0" cy="40" r="90" fill="#1d2228"/>'
              f'<rect x="-120" y="-40" width="240" height="40" rx="10" fill="#14181c"/><rect x="40" y="300" width="300" height="40" fill="#0e1013"/>', 250, 560, .8)
    P.append(svg(couloir(), garde, g(prisonnier("calme"), 560, 760, .95), balai(360, 1500, -4), seau(790, 1500)))
    # 1 porte blindée qui se referme, il regarde derrière lui
    P.append(svg(cellule(lumiere=.5), g(prisonnier("inquiet"), 540, 900, .9),
                 '<rect x="0" y="0" width="420" height="1920" fill="url(#acier)" stroke="#141010" stroke-width="10"/>'
                 '<rect x="660" y="0" width="420" height="1920" fill="url(#acier)" stroke="#141010" stroke-width="10"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="12" fill="#2a2e31" stroke="#141010" stroke-width="3"/>' for x in (60, 360, 720, 1020) for y in range(120, 1900, 240))
                 + '<circle cx="540" cy="160" r="50" fill="url(#rouge)"/><circle cx="540" cy="160" r="18" fill="#ff3020"/>'))
    # 2 porte de confinement 173
    P.append(svg('<rect width="1080" height="1920" fill="#1c1f21"/>' + taches(12, 0, 0, W, H, "#000", .35)
                 + '<rect x="140" y="420" width="800" height="1240" rx="40" fill="url(#acier)" stroke="#141010" stroke-width="14"/>'
                 '<rect x="140" y="1300" width="800" height="300" fill="url(#danger)" stroke="#141010" stroke-width="10"/>'
                 '<circle cx="540" cy="900" r="110" fill="#3b4045" stroke="#141010" stroke-width="12"/><path d="M460 900 h160 M540 820 v160" stroke="#141010" stroke-width="16"/>'
                 '<text x="760" y="640" font-family="Arial Black,Arial" font-size="150" font-weight="900" fill="#a3161a" text-anchor="middle">173</text>'
                 '<circle cx="540" cy="330" r="260" fill="url(#rouge)"/><rect x="490" y="300" width="100" height="70" rx="20" fill="#ff3020" stroke="#141010" stroke-width="8"/>'))
    # 3 plan large : lui au premier plan, la statue au fond
    P.append(svg(cellule(lampe_x=760), g(statue(), 780, 760, .55), g(prisonnier("inquiet"), 330, 1050, .85), seau(560, 1690)))
    # 4 torse de la statue
    P.append(svg(cellule(lumiere=.8), g(statue(), 540, 200, 2.1)))
    # 5 tête de la statue en très gros plan
    P.append(svg(cellule(lumiere=.6), g(statue(), 540, 900, 5.2)))
    # 6-8 gros plans du visage : fixe / yeux rouges / yeux fermés (+ compteur en HUD)
    P.append(svg(cellule(lumiere=.5), g(prisonnier("fixe"), 540, 820, 3.2), '<rect width="1080" height="1920" fill="#1b3a6b" opacity=".18"/>'))
    P.append(svg(cellule(lumiere=.5), g(prisonnier("rouge"), 540, 1000, 6.5)))
    P.append(svg(cellule(lumiere=.4), g(prisonnier("ferme"), 540, 820, 3.2)))
    # 9 la statue juste devant lui
    P.append(svg(cellule(), g(statue(), 600, 420, 1.15), g(prisonnier("peur"), 330, 1150, .8), balai(560, 1700, 38)))
    # 10 dossier sur le bureau
    photo = g(f'<rect x="-160" y="-210" width="320" height="420" fill="#ddd8cc" stroke="{OL}" stroke-width="6"/>'
              f'<rect x="-140" y="-190" width="280" height="300" fill="#2b2b2b"/>' + g(statue(), 0, -120, .26).replace(BETON, "#bdbdbd"), 0, 0)
    P.append(svg('<rect width="1080" height="1920" fill="#15120f"/><path d="M0 1050 L1080 900 L1080 1920 L0 1920 Z" fill="#3b2a1d"/>'
                 '<ellipse cx="850" cy="700" rx="420" ry="420" fill="#ffe2a0" opacity=".16" filter="url(#flou)"/>'
                 '<path d="M820 420 L900 600 L980 600 Z" fill="#2f3a2a" stroke="#141010" stroke-width="6"/>'
                 + g('<rect x="-330" y="-430" width="660" height="860" fill="#d9c79f" stroke="#141010" stroke-width="8"/>'
                     + g(photo.replace('transform="translate(0,0)', 'transform="translate(-60,-120)'), 0, 0)
                     + '<rect x="40" y="200" width="250" height="90" fill="none" stroke="#b3121a" stroke-width="12" transform="rotate(-12 160 245)"/>'
                     + ''.join(f'<rect x="-260" y="{y}" width="{RNG.randint(300, 520)}" height="16" fill="#7a6a4a" opacity=".6"/>' for y in range(330, 420, 36)), 500, 1250, 1, -6)))
    # 11 elle traverse la pièce : 4 images (nette au fond -> traînée floue -> traînée -> juste devant)
    traits = ''.join(f'<path d="M{x} {y} h{RNG.randint(250, 600)}" stroke="#d0cbbf" stroke-width="{RNG.randint(3, 9)}" opacity=".4"/>' for x, y in ((60, 700), (120, 900), (40, 1100), (200, 1300), (80, 820)))
    P.append([svg(cellule(lumiere=.6), g(statue(), 200, 560, .55)),
              svg(cellule(lumiere=.6), g(statue(), 470, 560, .75, extra='filter="url(#flouX)" opacity=".75"'), traits),
              svg(cellule(lumiere=.6), g(statue(), 760, 560, .95, extra='filter="url(#flouX)" opacity=".75"'), traits),
              svg(cellule(lumiere=.6), g(statue(), 600, 330, 1.35))])
    # 12 mur rouge, deux ombres : la statue s'approche, ses mains sur la nuque, la tête bascule (sans gore)
    def homme_ombre(rot=0):
        return g(f'<g transform="rotate({rot} 0 120)"><circle cx="0" cy="0" r="100" fill="#120606"/></g>'
                 '<path d="M-160 130 L160 130 L150 900 L-150 900 Z" fill="#120606"/>', 720, 760, 1)
    fond_r = '<rect width="1080" height="1920" fill="#5a0c0a"/>' + taches(16, 0, 0, W, H, "#000", .3)
    lum_r = '<rect width="1080" height="1920" fill="url(#rouge)" opacity=".35"/>'
    P.append([svg(fond_r, g(ombre_statue(), 180, 640, .9), homme_ombre(), lum_r),
              svg(fond_r, g(ombre_statue(), 430, 640, 1.0), homme_ombre(), lum_r),
              svg(fond_r, g(ombre_statue(), 590, 650, 1.05), homme_ombre(), lum_r),
              svg(fond_r, g(ombre_statue(), 600, 650, 1.05), homme_ombre(38), lum_r,
                  '<rect width="1080" height="1920" fill="#fff" opacity=".12"/>')])
    # 13 la flaque par terre, pieds de la statue
    P.append(svg('<rect width="1080" height="1920" fill="#191917"/><path d="M0 500 L1080 500 L1080 1920 L0 1920 Z" fill="url(#sol)"/>'
                 '<path d="M180 1180 q120 -120 330 -60 q200 -80 330 70 q40 160 -160 200 q-140 80 -300 10 q-240 -20 -200 -220 z" fill="#4a160d" stroke="#2a0805" stroke-width="8"/>'
                 '<path d="M300 1180 q90 -40 200 -10" stroke="#7a2a1a" stroke-width="10" fill="none" opacity=".7"/>'
                 '<ellipse cx="540" cy="1640" rx="80" ry="22" fill="#060606"/>'
                 + g(statue(), 540, -520, 1.4) + '<ellipse cx="540" cy="-80" rx="900" ry="600" fill="#000" opacity=".55" filter="url(#flou)"/>'))
    # 14 à genoux, il nettoie, la statue juste derrière
    P.append(svg(cellule(lampe_x=500), g(statue(), 720, 300, .95),
                 '<path d="M200 1580 q120 -80 300 -40 q220 -40 300 50 q-60 120 -300 110 q-260 10 -300 -120 z" fill="#4a160d"/>',
                 g(prisonnier("degout", "genoux"), 460, 980, .95), balai(300, 1620, 32)))
    # 15 scientifiques derrière la vitre
    P.append(svg('<rect width="1080" height="1920" fill="#101514"/>',
                 '<rect x="60" y="300" width="960" height="900" fill="#1f3a33" stroke="#141010" stroke-width="16"/>',
                 scientifique(260, 620, .85), scientifique(540, 560, .9), scientifique(820, 640, .85),
                 '<rect x="60" y="300" width="960" height="900" fill="#7fffd0" opacity=".10"/>'
                 '<path d="M120 340 L380 340 L160 1160 L60 1160 Z" fill="#fff" opacity=".07"/>'
                 '<rect x="0" y="1200" width="1080" height="720" fill="#151a19"/>'
                 '<rect x="160" y="1300" width="320" height="220" fill="#0c3326" stroke="#141010" stroke-width="10"/><path d="M180 1420 l40 -40 40 60 40 -90 40 70 40 -20 40 30" stroke="#5dffb0" stroke-width="6" fill="none"/>'
                 '<rect x="600" y="1300" width="320" height="220" fill="#0c3326" stroke="#141010" stroke-width="10"/>'))
    # 16 vieille photo sépia : la statue dans une caisse
    P.append(svg(g('<rect width="1080" height="1920" fill="#3a3a36"/>' + taches(20, 0, 0, W, H, "#000", .35)
                   + '<rect x="260" y="420" width="560" height="1120" fill="#6b5236" stroke="#141010" stroke-width="12"/><rect x="300" y="460" width="480" height="1040" fill="#1c1712"/>'
                   + g(statue(), 540, 620, .82) + g(prisonnier("fixe").replace(ORANGE, "#555").replace(ORANGE_O, "#444"), 110, 1100, .6)
                   + g(prisonnier("calme").replace(ORANGE, "#555").replace(ORANGE_O, "#444"), 960, 1140, .55), extra='filter="url(#sepia)"'),
                 '<rect x="20" y="20" width="1040" height="1880" fill="none" stroke="#e8dcc0" stroke-width="30"/>'))
    # 17 protocole : trois prisonniers
    P.append(svg(cellule(), g(statue(), 540, 520, .7), g(prisonnier("fixe", num="D-1129"), 190, 1060, .62),
                 g(prisonnier("fixe", num="D-3302"), 890, 1060, .62), g(prisonnier("degout", "genoux"), 560, 1280, .55), balai(440, 1780, 28)))
    # 18 seul, il regarde la porte fermée
    P.append(svg(cellule(porte=True), g(prisonnier("peur"), 430, 960, .95)))
    # 19-20 vue caméra en plongée
    P.append(svg(cellule(sol_y=700, lampe_x=540), g(statue(), 820, 380, .42), g(prisonnier("fixe"), 400, 900, .5)))
    P.append(svg(cellule(sol_y=700, lampe_x=540), g(statue(), 780, 560, .62), g(prisonnier("pleure"), 360, 900, .75)))
    P.append(svg('<rect width="1080" height="1920" fill="#000"/>', vignette=False))
    # 22 la statue sous la caméra, le visage levé vers l'objectif
    P.append(svg(cellule(sol_y=700, lampe_x=540, lumiere=.7), g(statue(), 540, 760, 1.6)))
    # 23 gros plan en larmes, la statue floue juste derrière l'épaule
    P.append(svg(cellule(lumiere=.4), g(statue(), 830, 560, 1.4, extra='filter="url(#flou)"'), g(prisonnier("rouge"), 470, 860, 2.8)))
    # 24 chambre la nuit : main sur l'interrupteur, silhouette dans le coin
    P.append(svg('<rect width="1080" height="1920" fill="#0c0f16"/>'
                 '<rect x="120" y="360" width="360" height="460" fill="#1b2536" stroke="#05070b" stroke-width="14"/><circle cx="300" cy="590" r="260" fill="url(#lune)"/>'
                 '<path d="M0 1350 L1080 1250 L1080 1920 L0 1920 Z" fill="#0a0c10"/><rect x="60" y="1180" width="560" height="260" rx="30" fill="#1a2030" stroke="#05070b" stroke-width="10"/>'
                 + g(statue(), 760, 760, .55).replace(BETON, "#3a3d44").replace(BETON_O, "#2a2c31")
                 + '<rect x="900" y="900" width="110" height="170" rx="12" fill="#c9c4b6" stroke="#141010" stroke-width="8"/><rect x="935" y="950" width="40" height="70" rx="6" fill="#8b867a"/>'
                 + g(f'<path d="M0 0 Q-60 20 -200 60 L-200 200 Q-40 140 30 60 Z" fill="{PEAU}" stroke="{OL}" stroke-width="7"/>', 990, 990, 1)))
    return P


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, s in enumerate(plans()):
        if i == 21:
            continue                                          # plan NOIR
        for j, s_ in enumerate(s if isinstance(s, list) else [s]):   # plan animé : img_XX.png, img_XX_1.png, img_XX_2.png…
            nom = f"img_{i:02d}" + (f"_{j}" if j else "")
            open(os.path.join(out, nom + ".png"), "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s_)))
    print("ok")
