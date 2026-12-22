"""Illustrations « SCP-049 : le Médecin de la Peste » dessinées en code (SVG -> PNG), même style que illus173.py
(contours épais, visages expressifs, halos, vignettage). Aucune IA d'image.
Bibliothèque reprise d'illus173.py / illusscp106.py (prisonnier, garde, scientifique, cellule, couloir, chambre) + sacoche de médecin,
table d'opération, radiographie, SCP-049-2 (morts relevés), brume de « Pestilence »…
et SCP-049 (grand médecin de la peste : capuche, longue robe noire boutonnée, pèlerine, gants de cuir, masque blanc en porcelaine
au long bec courbe, verres ronds cerclés de laiton).
Usage : python illusscp049.py <dossier>   -> img_00.png ... img_24.png (1080x1920), img_XX_1.png… = plan animé
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resvg_py
import illus173 as L
import illusscp106 as M
from illus173 import W, H, OL, PEAU, PEAU_O, ORANGE, ORANGE_O, svg, g, prisonnier, tete
from illusscp106 import garde, scientifique, chambre, salle_medicale

ROBE, ROBE_O, ROBE_C, ROBE_L = "#1f1c26", "#0d0c11", "#3b3746", "#6a6480"    # robe noire + reflet + liseré de lumière
MASQ, MASQ_O, MASQ_C = "#ece3cc", "#ad9f80", "#fffaf0"                      # masque en porcelaine
LAITON = "#a07a32"
GANT, GANT_C = "#25202a", "#6a6274"
CUIR, CUIR_C = "#2a1a12", "#5a3a26"
ZPEAU, ZPEAU_O = "#a3ad92", "#748066"                                       # SCP-049-2
ARIAL = "Arial Black,Arial"
DE = os.environ.get("LANGUE", "fr") == "de"
T = (lambda fr, de: de if DE else fr)

EXTRA = """<defs>
 <radialGradient id="verre" cx="35%" cy="35%" r="70%"><stop offset="0" stop-color="#6a8a86"/><stop offset=".5" stop-color="#1d2a2a"/><stop offset="1" stop-color="#050808"/></radialGradient>
 <radialGradient id="peste" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#9adf5a" stop-opacity=".55"/><stop offset="1" stop-color="#3a6a10" stop-opacity="0"/></radialGradient>
 <radialGradient id="spot" cx="50%" cy="30%" r="60%"><stop offset="0" stop-color="#fff2d0" stop-opacity=".35"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
 <linearGradient id="rx" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1e2c"/><stop offset="1" stop-color="#06101a"/></linearGradient>
 <filter id="flou2"><feGaussianBlur stdDeviation="6"/></filter>
</defs>"""


def S(*parts, vignette=True):
    return svg(EXTRA, *parts, vignette=vignette)


def clip_haut(nom, y):
    return f'<defs><clipPath id="{nom}"><rect x="-2000" y="-2000" width="5000" height="{y + 2000}"/></clipPath></defs>'


def cellule(*a, **k):
    L.RNG.seed(49)
    return L.cellule(*a, **k)


def couloir():
    L.RNG.seed(50)
    return L.couloir()


def taches(*a, **k):
    L.RNG.seed(51)
    return L.taches(*a, **k)


# ------------------------------------------------------------------ objets
def sacoche(x, y, s=1, ouverte=False, rot=0):
    """sacoche noire de médecin en cuir (origine = centre du fond)."""
    o = ""
    if ouverte:                                                     # outils qui dépassent
        for i, (dx, h, col) in enumerate(((-120, 170, "#c8ccd0"), (-60, 210, "#d8dce0"), (0, 150, "#b8bcc0"), (60, 230, "#c8ccd0"), (120, 180, "#d0d4d8"))):
            if i == 2:      # seringue
                o += (f'<rect x="{dx - 14}" y="{-200 - h}" width="28" height="{h}" rx="6" fill="#d6eef8" stroke="{OL}" stroke-width="5"/>'
                      f'<rect x="{dx - 10}" y="{-200 - h * .5}" width="20" height="{h * .5 - 6}" fill="#7fb8d0" opacity=".7"/>'
                      f'<path d="M{dx} {-200 - h} l0 -60" stroke="#e0e4e8" stroke-width="5"/>')
            elif i == 1:    # pince
                o += (f'<path d="M{dx - 16} -190 L{dx - 4} {-190 - h} M{dx + 16} -190 L{dx + 4} {-190 - h}" stroke="{OL}" stroke-width="16" stroke-linecap="round"/>'
                      f'<path d="M{dx - 16} -190 L{dx - 4} {-190 - h} M{dx + 16} -190 L{dx + 4} {-190 - h}" stroke="{col}" stroke-width="8" stroke-linecap="round"/>'
                      f'<circle cx="{dx - 20}" cy="-170" r="16" fill="none" stroke="{col}" stroke-width="7"/><circle cx="{dx + 20}" cy="-170" r="16" fill="none" stroke="{col}" stroke-width="7"/>')
            else:           # scalpels et scies
                o += (f'<rect x="{dx - 9}" y="{-200 - h}" width="18" height="{h}" rx="4" fill="#6a5a4a" stroke="{OL}" stroke-width="5"/>'
                      f'<path d="M{dx - 9} {-200 - h} L{dx} {-260 - h} L{dx + 12} {-200 - h} Z" fill="{col}" stroke="{OL}" stroke-width="5"/>'
                      f'<path d="M{dx + 2} {-250 - h} L{dx + 6} {-206 - h}" stroke="#fff" stroke-width="3"/>')
    o += (f'<path d="M-230 0 L-250 -200 Q-250 -240 -200 -250 L200 -250 Q250 -240 250 -200 L230 0 Z" fill="{CUIR}" stroke="{OL}" stroke-width="10" stroke-linejoin="round"/>'
          f'<path d="M-250 -200 Q0 -150 250 -200" fill="none" stroke="{OL}" stroke-width="8"/>'
          f'<path d="M-200 -230 Q0 -200 200 -230" fill="none" stroke="{CUIR_C}" stroke-width="6" opacity=".7"/>'
          f'<path d="M-220 -30 L220 -30" stroke="#1a0f0a" stroke-width="6" stroke-dasharray="14 10"/>'
          f'<path d="M-180 -120 q40 50 20 110 M150 -150 q-30 60 0 130" stroke="{CUIR_C}" stroke-width="5" fill="none" opacity=".6"/>'
          f'<path d="M-110 -250 Q-110 -380 0 -380 Q110 -380 110 -250" fill="none" stroke="{OL}" stroke-width="34"/>'
          f'<path d="M-110 -250 Q-110 -380 0 -380 Q110 -380 110 -250" fill="none" stroke="{CUIR}" stroke-width="22"/>'
          f'<rect x="-40" y="-226" width="80" height="50" rx="8" fill="{LAITON}" stroke="{OL}" stroke-width="6"/><circle cx="0" cy="-200" r="9" fill="#5a3a10"/>'
          f'<rect x="-216" y="-250" width="24" height="40" fill="{LAITON}" stroke="{OL}" stroke-width="4"/><rect x="192" y="-250" width="24" height="40" fill="{LAITON}" stroke="{OL}" stroke-width="4"/>')
    return g(o, x, y, s, rot)


def gant(x, y, rot=0, s=1, ouverte=True):
    """main gantée de cuir noir, doigts longs et fins (origine = poignet, doigts vers le haut)."""
    o = (f'<path d="M-46 60 L-40 -40 L40 -40 L46 60 Z" fill="{GANT}" stroke="{OL}" stroke-width="7"/>'
         f'<path d="M-44 20 L44 20" stroke="{GANT_C}" stroke-width="5"/>'
         f'<ellipse cx="0" cy="-90" rx="58" ry="64" fill="{GANT}" stroke="{OL}" stroke-width="7"/>')
    angs = (-128, -104, -82, -60) if ouverte else (-104, -96, -86, -78)
    for i, a in enumerate(angs):
        ra = math.radians(a)
        ln = (120, 150, 145, 110)[i]
        x1, y1 = 34 * math.cos(ra), -100 + 50 * math.sin(ra)
        x2, y2 = x1 + ln * math.cos(ra), y1 + ln * math.sin(ra)
        for sw, col in ((30, OL), (20, GANT)):
            o += f'<path d="M{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
        o += f'<path d="M{x1 + 6:.0f} {y1:.0f} L{x2 + 4:.0f} {y2 + 6:.0f}" stroke="{GANT_C}" stroke-width="4" opacity=".7"/>'
        o += f'<path d="M{(x1 + x2) / 2 - 8:.0f} {(y1 + y2) / 2:.0f} l16 4" stroke="{GANT_C}" stroke-width="3"/>'
    for sw, col in ((30, OL), (20, GANT)):                                       # pouce
        o += f'<path d="M-46 -70 L-100 -110 L-120 -160" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o += f'<path d="M20 -140 Q40 -110 30 -60" stroke="{GANT_C}" stroke-width="5" fill="none" opacity=".7"/>'
    return g(o, x, y, s, rot)


def masque(cote=1, lumiere=True):
    """masque en porcelaine au long bec courbe, verres ronds. origine = centre du visage. cote = sens du bec (1 = vers la droite)."""
    c = cote
    o = (f'<path d="M-78 -40 Q-82 -128 0 -132 Q82 -128 78 -40 Q76 40 40 70 Q0 86 -40 70 Q-76 40 -78 -40 Z" fill="{MASQ}" stroke="{OL}" stroke-width="7"/>'
         f'<path d="M{-60 * c} -110 Q{-76 * c} -40 {-50 * c} 50 Q{-70 * c} -30 {-60 * c} -110 Z" fill="{MASQ_O}" opacity=".55"/>'
         f'<path d="M{20 * c} -122 Q{64 * c} -110 {70 * c} -60" stroke="{MASQ_C}" stroke-width="10" fill="none" opacity=".8" stroke-linecap="round"/>'
         f'<path d="M-50 -100 l14 20 l-8 14 M46 60 l-10 -14 l6 -10" stroke="#8a7d60" stroke-width="3" fill="none"/>')
    # bec : long, conique, courbé vers le bas, côté c
    bx = 330 * c
    o += (f'<path d="M{-22 * c} -16 Q{120 * c} -40 {bx} 150 Q{150 * c} 90 {-10 * c} 66 Z" fill="{MASQ}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
          f'<path d="M{10 * c} 50 Q{150 * c} 80 {bx} 150 Q{170 * c} 110 {-6 * c} 64 Z" fill="{MASQ_O}" opacity=".65"/>'
          f'<path d="M{0 * c} -20 Q{120 * c} -30 {bx - 20 * c} 132" stroke="{MASQ_C}" stroke-width="8" fill="none" opacity=".7" stroke-linecap="round"/>')
    for k in (.22, .42, .62):                                                       # coutures du bec
        px, py = -10 * c + (bx + 10 * c) * k, -20 + 170 * k * k + 40 * k
        o += f'<path d="M{px:.0f} {py - 18:.0f} q{6 * c} 24 {2 * c} 48" stroke="#7a6d52" stroke-width="5" fill="none"/>'
        o += "".join(f'<path d="M{px - 8 * c:.0f} {py - 12 + j * 14:.0f} l{16 * c} 0" stroke="#5a4e38" stroke-width="3"/>' for j in range(3))
    o += f'<ellipse cx="{70 * c}" cy="10" rx="8" ry="5" fill="#3a3020" transform="rotate({30 * c} {70 * c} 10)"/>'      # narine
    # verres ronds cerclés de laiton
    for sx in (-1, 1):
        cx = 36 * sx - 8 * c
        o += (f'<circle cx="{cx}" cy="-46" r="30" fill="{LAITON}" stroke="{OL}" stroke-width="6"/>'
              f'<circle cx="{cx}" cy="-46" r="21" fill="url(#verre)" stroke="#5a4010" stroke-width="3"/>'
              f'<path d="M{cx - 10} -56 q6 -6 14 -4" stroke="#d8f0ee" stroke-width="5" fill="none" opacity=".9" stroke-linecap="round"/>'
              f'<circle cx="{cx + 9}" cy="-36" r="3" fill="#d8f0ee" opacity=".6"/>')
        for a in range(0, 360, 60):
            ra = math.radians(a)
            o += f'<circle cx="{cx + 26 * math.cos(ra):.0f}" cy="{-46 + 26 * math.sin(ra):.0f}" r="3" fill="#e0c070"/>'
    o += f'<path d="M-14 -46 Q{-8 * c} -58 14 -46" stroke="{LAITON}" stroke-width="7" fill="none"/>'
    if not lumiere:
        o = f'<g opacity=".9">{o}</g>'
    return o


def capuche(dos=True):
    """capuche autour du masque (dos = partie arrière, dessinée avant le masque)."""
    if dos:
        return (f'<path d="M-118 120 Q-150 -40 -110 -150 Q-40 -220 0 -218 Q40 -220 110 -150 Q150 -40 118 120 Z" fill="{ROBE}" stroke="{OL}" stroke-width="8"/>'
                f'<path d="M-96 -150 Q0 -210 96 -150 Q40 -186 0 -186 Q-40 -186 -96 -150 Z" fill="{ROBE_L}" opacity=".35"/>'
                f'<path d="M-104 100 Q-128 -20 -96 -130" stroke="{ROBE_C}" stroke-width="7" fill="none" opacity=".8"/>')
    return (f'<path d="M-100 -130 Q-120 -30 -96 80 Q-120 -10 -112 -110 Z" fill="{ROBE_O}"/>'
            f'<path d="M100 -130 Q120 -30 96 80 Q120 -10 112 -110 Z" fill="{ROBE_O}"/>'
            f'<path d="M-92 -136 Q0 -188 92 -136" stroke="{ROBE_O}" stroke-width="16" fill="none"/>')


def bras049(sh, el, ha, cote):
    o = ""
    for sw, col in ((84, OL), (70, ROBE)):
        o += f'<path d="M{sh[0]} {sh[1]} Q{el[0]} {el[1]} {ha[0]} {ha[1]}" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M{sh[0] + 14 * cote} {sh[1]} Q{el[0] + 16 * cote} {el[1]} {ha[0] + 10 * cote} {ha[1] - 20}" stroke="{ROBE_L}" stroke-width="6" fill="none" opacity=".5"/>'
    o += f'<path d="M{ha[0] - 46} {ha[1] - 30} L{ha[0] + 46} {ha[1] - 30}" stroke="{ROBE_O}" stroke-width="12"/>'   # revers de manche
    return o


def medecin(bras="bas", cote=1, sac=False, silhouette=False, s_tete=1.0):
    """SCP-049 : origine = centre du masque ; pieds vers y=1060 (il dépasse les humains d'une tête).
    bras : bas / tend (main droite tendue vers l'avant-côté) / joint (mains jointes) / touche (main tendue à l'horizontale)."""
    r = random.Random(49)
    o = ""
    # bottes pointues
    for sx in (-1, 1):
        o += f'<path d="M{70 * sx - 50} 1030 Q{70 * sx} 1000 {70 * sx + 50} 1020 L{70 * sx + 70 * sx} 1060 L{70 * sx - 60 * sx} 1064 Z" fill="#0a090c" stroke="{OL}" stroke-width="6"/>'
    # robe longue, évasée
    o += (f'<path d="M-150 160 Q-190 600 -250 1040 Q0 1070 250 1040 Q190 600 150 160 Z" fill="{ROBE}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
          f'<path d="M120 200 Q160 600 220 1030 L170 1036 Q130 620 96 210 Z" fill="{ROBE_L}" opacity=".18"/>'
          f'<path d="M-130 200 Q-170 600 -228 1032 L-190 1036 Q-140 620 -104 210 Z" fill="#000" opacity=".35"/>')
    for x0, x1 in ((-80, -150), (-30, -60), (40, 70), (90, 160)):                  # grands plis
        o += f'<path d="M{x0} 470 Q{(x0 + x1) / 2 - 10} 760 {x1} 1046" stroke="{ROBE_O}" stroke-width="9" fill="none"/>'
        o += f'<path d="M{x0 + 10} 480 Q{(x0 + x1) / 2} 760 {x1 + 12} 1040" stroke="{ROBE_C}" stroke-width="4" fill="none" opacity=".7"/>'
    o += f'<path d="M0 160 L0 1050" stroke="{ROBE_O}" stroke-width="8"/>'
    for y in range(200, 1000, 58):                                                  # boutons de la soutane
        o += f'<circle cx="0" cy="{y}" r="11" fill="#2e2a36" stroke="{OL}" stroke-width="4"/><circle cx="-3" cy="{y - 3}" r="3" fill="{ROBE_L}"/>'
    o += (f'<path d="M-150 440 L150 440 L148 486 L-148 486 Z" fill="{CUIR}" stroke="{OL}" stroke-width="6"/>'                 # ceinture
          f'<rect x="-30" y="434" width="60" height="58" rx="6" fill="none" stroke="{LAITON}" stroke-width="9"/>')
    for _ in range(26):                                                             # usure, poussière sur le tissu
        x, y = r.uniform(-160, 160), r.uniform(520, 1010)
        o += f'<path d="M{x:.0f} {y:.0f} l{r.uniform(-8, 8):.0f} {r.uniform(6, 18):.0f}" stroke="{ROBE_C}" stroke-width="2.5" opacity=".6"/>'
    o += f'<path d="M-240 1030 L-200 1010 L-160 1036 L-110 1012 L-60 1040 L0 1016 L60 1040 L110 1012 L160 1036 L200 1010 L240 1030" stroke="{ROBE_O}" stroke-width="6" fill="none"/>'
    # bras + mains
    if bras == "bas":
        arms = (((-150, 200), (-220, 420), (-196, 640)), ((150, 200), (220, 420), (196, 640)))
    elif bras == "joint":
        arms = (((-150, 200), (-200, 420), (-40, 480)), ((150, 200), (200, 420), (40, 480)))
    elif bras == "tend":
        arms = (((-150, 200), (-220, 420), (-196, 640)), ((150, 200), (300, 260), (360, 80)))
    else:   # touche : bras tendu à l'horizontale
        arms = (((-150, 200), (-220, 420), (-196, 640)), ((150, 200), (270, 300), (360, 330)))
    mains = ""
    for (sh, el, ha), cs in zip(arms, (-1, 1)):
        o += bras049(sh, el, ha, cs)
        if bras == "joint":
            continue
        if bras == "tend" and cs == 1:
            mains += gant(ha[0], ha[1] - 20, 10, .62)
        elif bras == "touche" and cs == 1:
            mains += gant(ha[0] + 20, ha[1] + 10, 110, .62)
        elif cs == -1 and sac:
            mains += gant(ha[0], ha[1] + 40, 180, .55, ouverte=False)
        else:
            mains += gant(ha[0], ha[1] + 40, 180, .55, ouverte=False)
    if bras == "joint":
        mains += gant(-20, 500, -60, .52, False) + gant(20, 500, 60, .52, False)
    o += mains
    if sac:
        o += sacoche(-200, 900, .45)
    # pèlerine (petite cape sur les épaules), bord festonné
    o += (f'<path d="M-180 190 Q-170 120 0 112 Q170 120 180 190 L196 330 Q150 350 110 322 Q60 360 0 330 Q-60 360 -110 322 Q-150 350 -196 330 Z" fill="{ROBE}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
          f'<path d="M80 140 Q160 160 172 300" stroke="{ROBE_L}" stroke-width="8" fill="none" opacity=".45" stroke-linecap="round"/>'
          f'<path d="M-160 300 Q-100 330 -60 316 M60 316 Q100 330 160 300" stroke="{ROBE_O}" stroke-width="6" fill="none"/>')
    # tête : capuche + masque
    o += g(capuche(True) + masque(cote) + capuche(False), 0, 0, s_tete)
    if silhouette:                                                                  # dans l'ombre : tout noir, bec à peine visible
        o = f'<g>{o}</g>'.replace(MASQ, "#2a2830").replace(MASQ_O, "#1a1820").replace(MASQ_C, "#3a3844").replace(LAITON, "#1a1820").replace('url(#verre)', '#0a0a0c').replace("#d8f0ee", "#1a1820").replace("#e0c070", "#1a1820").replace(CUIR, "#121014")
    return o


def ombre049(cote=1, bras="bas"):
    """silhouette noire de profil approximatif (pour les plans d'ombre / chambre)."""
    return medecin(bras, cote, silhouette=True).replace(ROBE, "#07070a").replace(ROBE_L, "#07070a").replace(ROBE_C, "#07070a").replace(ROBE_O, "#07070a")


def manche(x0, y0, x1, y1):
    """manche noire de la robe, de (x0,y0) hors champ jusqu'au poignet (x1,y1)."""
    return (f'<path d="M{x0} {y0} L{x1} {y1 + 40}" stroke="{OL}" stroke-width="150" stroke-linecap="round"/>'
            f'<path d="M{x0} {y0} L{x1} {y1 + 40}" stroke="{ROBE}" stroke-width="132" stroke-linecap="round"/>'
            f'<path d="M{x0 - 40} {y0} L{x1 - 40} {y1 + 60}" stroke="{ROBE_L}" stroke-width="8" opacity=".5"/>')


# ------------------------------------------------------------------ SCP-049-2 (morts relevés, sans gore)
def zombie(num="D-7203", bras="tend"):
    """mort relevé : peau grise, yeux blancs vides, combinaison salie, couture sur la combinaison. origine = tête."""
    p = prisonnier("ferme", num=num)
    p = p.replace(PEAU, ZPEAU).replace(PEAU_O, ZPEAU_O).replace(ORANGE, "#b0622a").replace(ORANGE_O, "#7a4220")
    if bras == "tend":                                                    # bras tendus vers l'avant (recouvrent les bras le long du corps)
        p += "".join(f'<path d="M{150 * sx} 190 Q{200 * sx} 260 {150 * sx} 330" stroke="{OL}" stroke-width="66" fill="none" stroke-linecap="round"/>'
                     f'<path d="M{150 * sx} 190 Q{200 * sx} 260 {150 * sx} 330" stroke="#b0622a" stroke-width="54" fill="none" stroke-linecap="round"/>'
                     f'<circle cx="{140 * sx}" cy="350" r="34" fill="{ZPEAU}" stroke="{OL}" stroke-width="5"/>' for sx in (-1, 1))
    for sx in (-1, 1):                                                    # yeux blancs, vides
        p += f'<ellipse cx="{38 * sx}" cy="-6" rx="22" ry="14" fill="#eef0e4" stroke="{OL}" stroke-width="4"/>'
        p += f'<ellipse cx="{38 * sx}" cy="2" rx="22" ry="8" fill="#c8ccc0" opacity=".6"/>'
    p += (f'<path d="M-60 -70 Q-10 -90 50 -64" stroke="#4a5240" stroke-width="5" fill="none"/>'
          + "".join(f'<path d="M{x} -86 l4 22" stroke="#3a4232" stroke-width="4"/>' for x in range(-50, 50, 16))     # cicatrice cousue
          + '<path d="M-130 380 L130 380" stroke="#5a2a10" stroke-width="6" stroke-dasharray="12 8"/>'
          + '<ellipse cx="0" cy="70" rx="18" ry="10" fill="#2a2a20"/>')
    return p


# ------------------------------------------------------------------ décors
def porte_049(lumiere=True):
    o = '<rect width="1080" height="1920" fill="#1c1f21"/>' + taches(12, 0, 0, W, H, "#000", .35)
    o += ('<rect x="140" y="420" width="800" height="1240" rx="40" fill="url(#acier)" stroke="#141010" stroke-width="14"/>'
          '<rect x="140" y="1300" width="800" height="300" fill="url(#danger)" stroke="#141010" stroke-width="10"/>'
          '<circle cx="540" cy="900" r="110" fill="#3b4045" stroke="#141010" stroke-width="12"/><path d="M460 900 h160 M540 820 v160" stroke="#141010" stroke-width="16"/>'
          f'<text x="760" y="640" font-family="{ARIAL}" font-size="150" font-weight="900" fill="#a3161a" text-anchor="middle">049</text>'
          '<rect x="200" y="500" width="300" height="160" fill="#e8e4d8" stroke="#141010" stroke-width="6"/>'
          '<path d="M350 520 L410 620 L290 620 Z" fill="#e8c21a" stroke="#141010" stroke-width="6"/><rect x="345" y="560" width="10" height="34" fill="#141010"/><circle cx="350" cy="606" r="6" fill="#141010"/>'
          '<path d="M220 640 h60 M420 640 h60" stroke="#141010" stroke-width="6"/>')
    if lumiere:
        o += '<circle cx="540" cy="330" r="260" fill="url(#rouge)"/><rect x="490" y="300" width="100" height="70" rx="20" fill="#ff3020" stroke="#141010" stroke-width="8"/>'
    return o


def table_op(x, y, s=1):
    return g('<rect x="-420" y="-30" width="840" height="60" rx="10" fill="#9aa2a6" stroke="#141010" stroke-width="8"/>'
             '<path d="M-340 30 L-360 330 M340 30 L360 330 M-340 30 L340 30" stroke="#5a6064" stroke-width="22"/>'
             '<circle cx="-360" cy="340" r="20" fill="#2a2e31"/><circle cx="360" cy="340" r="20" fill="#2a2e31"/>', x, y, s)


def drap(x, y, s=1, main=0):
    """corps sous un drap blanc (tête à gauche). main = 0 rien, 1 doigts qui dépassent, 2 main levée."""
    o = ('<path d="M-400 0 Q-410 -150 -320 -170 Q-230 -190 -220 -110 Q-150 -130 -60 -120 Q60 -126 150 -100 Q220 -110 250 -90 Q290 -170 320 -160 Q350 -170 360 -90 Q400 -60 400 0 Z" fill="#e6e8e2" stroke="#141010" stroke-width="8"/>'
         '<path d="M-60 -120 Q-40 -60 -70 -10 M60 -120 Q90 -70 60 -10" stroke="#c4c8c0" stroke-width="6" fill="none"/>'
         '<path d="M-150 -100 Q-140 -40 -160 0 M150 -80 Q170 -30 150 0 M-300 -110 Q-280 -60 -300 0" stroke="#b8bcb4" stroke-width="6" fill="none"/>'
         '<path d="M-400 0 L-410 120 L410 120 L400 0" fill="#d6d8d0" stroke="#141010" stroke-width="7"/>'
         '<path d="M-300 30 L-306 110 M-60 30 L-64 110 M200 30 L206 110" stroke="#a8aca4" stroke-width="5"/>')
    if main == 1:
        o += ''.join(f'<path d="M{-30 + i * 22} 100 l{i - 2} 50" stroke="#141010" stroke-width="22" stroke-linecap="round"/><path d="M{-30 + i * 22} 100 l{i - 2} 50" stroke="{ZPEAU}" stroke-width="14" stroke-linecap="round"/>' for i in range(4))
    elif main == 2:
        o += (f'<path d="M0 -90 Q20 -260 -20 -380" stroke="#141010" stroke-width="66" fill="none" stroke-linecap="round"/>'
              f'<path d="M0 -90 Q20 -260 -20 -380" stroke="#b0622a" stroke-width="52" fill="none" stroke-linecap="round"/>'
              f'<circle cx="-22" cy="-410" r="38" fill="{ZPEAU}" stroke="#141010" stroke-width="6"/>'
              + ''.join(f'<path d="M{-50 + i * 18} -430 l{(i - 1.5) * 6:.0f} -50" stroke="#141010" stroke-width="20" stroke-linecap="round"/><path d="M{-50 + i * 18} -430 l{(i - 1.5) * 6:.0f} -50" stroke="{ZPEAU}" stroke-width="12" stroke-linecap="round"/>' for i in range(4)))
    return g(o, x, y, s)


def bloc_op(lumiere=1.0):
    o = '<rect width="1080" height="1920" fill="#1a2422"/>' + taches(10, 0, 0, W, 1200, "#000", .35)
    o += '<path d="M0 1200 L1080 1200 L1080 1920 L0 1920 Z" fill="#202826"/><line x1="0" y1="1200" x2="1080" y2="1200" stroke="#0c0c0c" stroke-width="8"/>'
    o += ('<ellipse cx="540" cy="140" rx="260" ry="70" fill="#d8dcd4" stroke="#141010" stroke-width="10"/>'
          '<circle cx="440" cy="140" r="36" fill="#fff8e0"/><circle cx="540" cy="150" r="36" fill="#fff8e0"/><circle cx="640" cy="140" r="36" fill="#fff8e0"/>'
          f'<polygon points="300,190 780,190 1080,1500 0,1500" fill="url(#lampe)" opacity="{lumiere}"/>')
    return o


def peste_brume(x, y, rx=220, ry=320):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#peste)"/>'


def plateau_outils(x, y, s=1):
    o = '<rect x="-150" y="-12" width="300" height="24" fill="#b8bcc0" stroke="#141010" stroke-width="6"/><path d="M0 12 L0 300" stroke="#5a6064" stroke-width="16"/>'
    for i, dx in enumerate((-110, -60, -10, 40, 90)):
        o += f'<path d="M{dx} -14 l40 -10" stroke="#141010" stroke-width="12" stroke-linecap="round"/><path d="M{dx} -14 l40 -10" stroke="#dde0e4" stroke-width="6" stroke-linecap="round"/>'
    return g(o, x, y, s)


# ------------------------------------------------------------------ plans
def plans():
    P = []
    # 0 couloir : le prisonnier, calme, porte la sacoche ; un garde derrière lui
    P.append(S(couloir(), g(garde("calme", arme=True), 230, 640, .62), g(prisonnier("calme"), 600, 760, .95), sacoche(810, 1320, .5)))
    # 1 ANIMÉ : la porte blindée se referme derrière lui, il se retourne
    def ferme(k, expr):
        o = cellule(lumiere=.45) + g(prisonnier(expr), 540, 860, .9) + sacoche(780, 1430, .42)
        larg = 120 + k * 150
        o += (f'<rect x="0" y="0" width="{larg}" height="1920" fill="url(#acier)" stroke="#141010" stroke-width="10"/>'
              f'<rect x="{1080 - larg}" y="0" width="{larg}" height="1920" fill="url(#acier)" stroke="#141010" stroke-width="10"/>'
              + "".join(f'<circle cx="{x}" cy="{y}" r="12" fill="#2a2e31" stroke="#141010" stroke-width="3"/>' for x in (larg - 50, 1080 - larg + 50) for y in range(120, 1900, 240))
              + '<circle cx="540" cy="160" r="50" fill="url(#rouge)"/><circle cx="540" cy="160" r="18" fill="#ff3020"/>')
        return S(o)
    P.append([ferme(0, "calme"), ferme(1, "inquiet"), ferme(2, "inquiet")])
    # 2 porte de confinement 049
    P.append(S(porte_049()))
    # 3 la sacoche ouverte : outils de chirurgie, ses mains sur les poignées
    P.append(S('<rect width="1080" height="1920" fill="#15120f"/>', taches(10, 0, 0, W, H, "#000", .4),
               '<ellipse cx="540" cy="900" rx="520" ry="520" fill="#ffe2a0" opacity=".14" filter="url(#flou)"/>',
               sacoche(540, 1420, 1.55, ouverte=True),
               f'<path d="M455 850 L240 -40 M625 850 L840 -40" stroke="{OL}" stroke-width="96" stroke-linecap="round"/><path d="M455 850 L240 -40 M625 850 L840 -40" stroke="{ORANGE}" stroke-width="80" stroke-linecap="round"/>'
               f'<path d="M300 300 l60 30 M780 300 l-60 30" stroke="{ORANGE_O}" stroke-width="8"/>'
               f'<ellipse cx="462" cy="868" rx="50" ry="44" fill="{PEAU}" stroke="{OL}" stroke-width="7"/><ellipse cx="618" cy="868" rx="50" ry="44" fill="{PEAU}" stroke="{OL}" stroke-width="7"/>'
               f'<path d="M430 880 q30 14 64 0 M586 880 q30 14 64 0" stroke="{PEAU_O}" stroke-width="6" fill="none"/>'))
    # 4 plan large : dans le coin sombre, une grande silhouette immobile
    P.append(S(cellule(lampe_x=330, lumiere=.7), '<ellipse cx="860" cy="760" rx="380" ry="900" fill="#000" opacity=".55" filter="url(#flou)"/>',
               g(ombre049(-1), 820, 420, .78), g(prisonnier("inquiet"), 330, 1000, .82), sacoche(560, 1720, .4)))
    # 5 gros plan dans l'ombre : capuche, robe… et le masque blanc au long bec
    P.append(S('<rect width="1080" height="1920" fill="#08080a"/>', g(medecin("bas", -1), 600, 760, 2.6),
               '<rect width="1080" height="1920" fill="#000" opacity=".25"/>',
               '<path d="M0 0 L1080 0 L1080 1920 L0 1920 Z" fill="none"/><ellipse cx="420" cy="760" rx="520" ry="480" fill="#fff2d0" opacity=".06" filter="url(#flou)"/>'))
    # 6 trois mètres : il se tourne vers lui (HUD distance)
    P.append(S(cellule(lampe_x=540, lumiere=.65), g(medecin("bas", -1), 790, 700, .62), g(prisonnier("inquiet"), 280, 1040, .82), sacoche(520, 1740, .4)))
    # 7 deux mètres : il penche la tête et parle, doucement
    P.append(S(cellule(lampe_x=600, lumiere=.7), g(medecin("joint", -1), 700, 640, .9), g(prisonnier("peur"), 260, 1080, .8)))
    # 8 ANIMÉ : un mètre, la main gantée se lève vers son visage
    def main_leve(k):
        return S(cellule(lumiere=.5), g(medecin("bas", -1), 860, 520, 1.25, extra='filter="url(#flou2)"'),
                 g(prisonnier("peur"), 400, 900, 2.1),
                 manche(1150, 2050, 930 - k * 80, 1720 - k * 275),
                 gant(930 - k * 80, 1720 - k * 275, -15 - k * 5, 1.4))
    P.append([main_leve(0), main_leve(1), main_leve(2)])
    # 9 « Ça, c'est SCP-049 » : portrait en pied, éclairé d'en haut, la sacoche à la main
    P.append(S('<rect width="1080" height="1920" fill="#0e0f12"/>', taches(10, 0, 0, W, H, "#000", .4),
               '<polygon points="470,0 610,0 1000,1920 80,1920" fill="url(#lampe)"/>',
               '<ellipse cx="540" cy="1640" rx="360" ry="60" fill="#000" opacity=".6"/>',
               g(medecin("bas", 1, sac=True), 540, 560, 1.03)))
    # 10 la radiographie : la robe et le masque ont poussé dans sa peau
    film = ('<rect x="-330" y="-560" width="660" height="1120" fill="url(#rx)" stroke="#9fb8c8" stroke-width="10"/>'
            + g(medecin("bas", 1).replace(ROBE, "#2a4a5e").replace(ROBE_O, "#5a8aa0").replace(ROBE_C, "#7fb0c8").replace(ROBE_L, "#7fb0c8")
                .replace(MASQ, "#cfe8f4").replace(MASQ_O, "#9fc4d8").replace(GANT, "#2a4a5e").replace(CUIR, "#2a4a5e"), 0, -360, .5)
            + ''.join(f'<path d="M-60 {y} Q0 {y + 14} 60 {y}" stroke="#dff4ff" stroke-width="7" fill="none" opacity=".85"/>' for y in range(-250, -110, 26))
            + '<path d="M0 -270 L0 -90" stroke="#dff4ff" stroke-width="9" opacity=".85"/>'
            + '<circle cx="0" cy="-365" r="38" fill="none" stroke="#dff4ff" stroke-width="7" opacity=".8"/>'
            + '<path d="M-40 -365 Q-60 -330 -30 -320 M40 -365 Q60 -330 30 -320" stroke="#dff4ff" stroke-width="5" fill="none" opacity=".7"/>'
            + f'<text x="-300" y="520" font-family="{ARIAL}" font-weight="900" font-size="44" fill="#dff4ff">SCP-049</text>'
            + '<circle cx="250" cy="500" r="16" fill="#dff4ff"/>')
    P.append(S('<rect width="1080" height="1920" fill="#0d1216"/>', '<rect x="140" y="260" width="800" height="1320" rx="20" fill="#e8f4ff" stroke="#141010" stroke-width="14"/>',
               g(film, 540, 920, 1), '<ellipse cx="540" cy="920" rx="600" ry="760" fill="#bfe6ff" opacity=".1" filter="url(#flou)"/>',
               g(scientifique("fixe"), 940, 1420, .55)))
    # 11 ANIMÉ : un seul contact… le garde s'effondre (sans gore)
    def contact(k):
        o = cellule(lumiere=.55)
        if k < 2:
            o += g(garde("peur" if k == 0 else "ferme", recule=(k == 0)), 700, 760, .82, 0 if k == 0 else 6)
            o += g(medecin("touche" if k == 1 else "bas", 1), 260, 620, .82)
        else:
            o += g(medecin("bas", 1), 260, 620, .82)
            o += g(garde("ferme"), 760, 1560, .7, 84)
        return S(o)
    P.append([contact(0), contact(1), contact(2)])
    # 12 il ne se prend pas pour un monstre : calme, mains jointes, presque bienveillant
    P.append(S(cellule(lumiere=.9), '<ellipse cx="540" cy="900" rx="420" ry="700" fill="#fff2d0" opacity=".08" filter="url(#flou)"/>',
               g(medecin("joint", 1), 540, 560, 1.08)))
    # 13 la « Pestilence » : ce qu'il voit, une brume verte autour de chaque humain
    P.append(S(couloir(), peste_brume(230, 1000), peste_brume(820, 1040), peste_brume(530, 880, 200, 300),
               g(prisonnier("inquiet", num="D-1104"), 230, 820, .55), g(scientifique("fixe"), 820, 860, .55), g(garde("calme"), 530, 700, .48),
               g(medecin("bas", 1), 540, 1500, 1.4, extra='opacity=".97"'),
               '<rect width="1080" height="1920" fill="#5a9a20" opacity=".08"/>'))
    # 14 ANIMÉ : il opère le corps sous le drap… les doigts bougent… le mort se relève
    def opere(k):
        o = bloc_op(.8) + g(medecin("joint" if k == 0 else "bas", 1), 800, 560, .75) + table_op(480, 1300, .9)
        if k == 3:                                   # le mort s'assoit sur la table, le drap glisse sur ses jambes
            o += clip_haut("c14", 1250) + f'<g clip-path="url(#c14)">{g(zombie("D-4410", "bas"), 360, 800, .62, -6)}</g>'
            o += g('<path d="M-300 0 Q-300 -90 -200 -100 L300 -90 Q400 -60 400 0 Z" fill="#e6e8e2" stroke="#141010" stroke-width="8"/>'
                   '<path d="M-100 -96 Q-80 -50 -100 0 M120 -90 Q140 -40 120 0" stroke="#b8bcb4" stroke-width="6" fill="none"/>'
                   '<path d="M-300 0 L-310 120 L410 120 L400 0" fill="#d6d8d0" stroke="#141010" stroke-width="7"/>', 480, 1240, .9)
        else:
            o += drap(480, 1240, .9, main=k)
        o += plateau_outils(160, 1180, .8)
        return S(o)
    P.append([opere(0), opere(1), opere(2), opere(3)])
    # 15 SCP-049-2 : des morts qui marchent, sans âme, dans le couloir
    P.append(S(couloir(), g(zombie("D-5521", "bas"), 300, 720, .6, -4), g(zombie("D-0937", "bas"), 780, 760, .62, 5), g(zombie("D-7203", "bas"), 540, 900, .82, -2),
               '<rect width="1080" height="1920" fill="#3a5a20" opacity=".12"/>'))
    # 16 « pourquoi la Fondation le garde en vie ? » : scientifiques derrière la vitre, sa silhouette sur l'écran
    sil = g(ombre049(1).replace("#07070a", "#0b1a12").replace("#2a2830", "#0b1a12"), 0, 0, 1)
    P.append(S('<rect width="1080" height="1920" fill="#101514"/>',
               '<rect x="60" y="300" width="960" height="900" fill="#1f3a33" stroke="#141010" stroke-width="16"/>',
               g(scientifique("inquiet"), 260, 620, .7), g(scientifique("fixe"), 540, 560, .75), g(scientifique("inquiet"), 820, 640, .7),
               '<rect x="60" y="300" width="960" height="900" fill="#7fffd0" opacity=".10"/>'
               '<rect x="0" y="1200" width="1080" height="720" fill="#151a19"/>'
               '<rect x="300" y="1280" width="480" height="380" fill="#0c3326" stroke="#141010" stroke-width="12"/>',
               '<rect x="300" y="1280" width="480" height="380" fill="#5dffb0" opacity=".25"/>', g(sil, 540, 1350, .27),
               f'<text x="540" y="1740" font-family="{ARIAL}" font-weight="900" font-size="70" text-anchor="middle" fill="#5dffb0">SCP-049</text>'))
    # 17 il coopère… tant qu'on lui apporte des corps : brancard avec housse mortuaire, scientifique qui note
    housse = ('<path d="M-380 0 Q-390 -100 -280 -110 L300 -100 Q390 -90 380 0 Z" fill="#141416" stroke="#000" stroke-width="8"/>'
              '<path d="M-300 -70 L320 -64" stroke="#5a5a60" stroke-width="8" stroke-dasharray="6 6"/><rect x="300" y="-82" width="30" height="24" fill="#a8a8b0"/>'
              '<path d="M-200 -100 Q-180 -60 -200 -10 M100 -96 Q120 -50 100 -8" stroke="#2a2a30" stroke-width="5" fill="none"/>')
    P.append(S(cellule(lumiere=.8), g(medecin("tend", -1), 620, 560, .9), table_op(400, 1440, .7), g(housse, 400, 1420, .7),
               g(scientifique("fixe", dossier=True), 130, 1050, .55),
               '<rect x="0" y="760" width="260" height="1160" fill="#7fffd0" opacity=".06"/>'))
    # 18 aujourd'hui, le corps qu'il attend… c'est peut-être lui
    P.append(S(cellule(porte=True, lumiere=.6), g(medecin("tend", -1), 760, 520, .85), g(prisonnier("peur"), 300, 1000, .85), sacoche(520, 1760, .4),
               '<ellipse cx="300" cy="1300" rx="260" ry="420" fill="url(#peste)" opacity=".7"/>'))
    # 19-20 caméra 2 en plongée : le prisonnier précédent pose la sacoche… puis recule, vivant
    P.append(S(cellule(sol_y=700, lampe_x=540, lumiere=.7), g(medecin("bas", -1), 820, 360, .42), g(prisonnier("inquiet", "genoux", num="D-7203"), 380, 900, .55), sacoche(530, 1420, .36)))
    P.append(S(cellule(sol_y=700, lampe_x=540, lumiere=.7), g(medecin("joint", -1), 760, 380, .45), g(prisonnier("calme", num="D-7203"), 260, 960, .55), sacoche(700, 1120, .3)))
    P.append(None)                                            # 21 NOIR
    # 22 l'image revient : le prisonnier est debout sous la caméra, les yeux vides ; le Médecin ferme sa sacoche derrière lui
    P.append(S(cellule(sol_y=700, lampe_x=540, lumiere=.6), g(medecin("joint", 1), 820, 420, .5), sacoche(700, 1010, .26),
               g(zombie("D-7203", bras="bas"), 470, 760, 1.65)))
    # 23 retour dans la cellule : cinquante centimètres, la main gantée frôle sa joue
    P.append(S(cellule(lumiere=.4), g(medecin("bas", -1), 880, 640, 1.7, extra='filter="url(#flou2)"'),
               g(prisonnier("rouge"), 400, 880, 2.6), manche(1200, 1500, 960, 1180), gant(960, 1180, -58, 1.15)))
    # 24 fin : ta chambre la nuit… la silhouette au long bec au pied du lit
    P.append(S(chambre(), g(ombre049(-1), 830, 900, .62), '<rect width="1080" height="1920" fill="#0a1420" opacity=".15"/>'))
    return P


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    seuls = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None    # contrôle : ne refaire que ces plans
    for i, s in enumerate(plans()):
        if s is None or (seuls and i not in seuls):
            continue                                          # plan NOIR
        for j, s_ in enumerate(s if isinstance(s, list) else [s]):   # plan animé : img_XX.png, img_XX_1.png, img_XX_2.png…
            nom = f"img_{i:02d}" + (f"_{j}" if j else "")
            open(os.path.join(out, nom + ".png"), "wb").write(bytes(resvg_py.svg_to_bytes(svg_string=s_)))
    print("ok")
