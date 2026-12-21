"""Illustrations « SCP-173 : la caméra qui a cligné » dessinées en code (SVG -> PNG), même style que illus173.py
(contours épais, visages expressifs, halos, vignettage). Aucune IA d'image.
Bibliothèque reprise d'illus173.py (prisonnier, scientifique, statue, cellule, couloir, balai, seau) + statue de dos,
interphone, lampe qui grésille, regard qui « bloque » la statue, porte qui gratte, caméra qui cligne.
Usage : python illusscp173.py <dossier>   -> img_00.png ... img_24.png (1080x1920), img_XX_1.png… = plan animé
"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resvg_py
import illus173 as L
from illus173 import W, H, OL, PEAU, BETON, BETON_O, svg, g, prisonnier, balai, seau, scientifique, yeux

NOIRS = (8, 21)          # plans "NOIR" ou plans sans image propre


def statue(*a, **k):                     # mêmes armatures / fissures à chaque plan : le monstre reste reconnaissable
    L.RNG.seed(173)
    return L.statue(*a, **k)


def statue_dos():
    """SCP-173 vu de dos : pas de visage, une arête de béton dans le dos."""
    o = statue(False, "bas", False)
    o += f'<path d="M0 120 L0 460" stroke="{BETON_O}" stroke-width="8" opacity=".7"/>'
    o += f'<path d="M-60 -70 Q0 -100 60 -70" stroke="{BETON_O}" stroke-width="6" fill="none" opacity=".6"/>'
    return o


def cellule(*a, **k):                    # même béton taché d'une image à l'autre (pas de clignotement des taches)
    L.RNG.seed(19)
    return L.cellule(*a, **k)


def couloir():
    L.RNG.seed(20)
    return L.couloir()


def taches(*a, **k):
    L.RNG.seed(21)
    return L.taches(*a, **k)


def ombre_statue():
    return f'<g opacity=".9">{statue(False, "avant", False).replace(BETON, "#120606").replace(BETON_O, "#120606").replace("#fff", "#120606")}</g>'


def porte173(x=140, y=420, s=1, lumiere=True):
    p = ('<rect x="0" y="0" width="800" height="1240" rx="40" fill="url(#acier)" stroke="#141010" stroke-width="14"/>'
         '<rect x="0" y="880" width="800" height="300" fill="url(#danger)" stroke="#141010" stroke-width="10"/>'
         '<circle cx="400" cy="480" r="110" fill="#3b4045" stroke="#141010" stroke-width="12"/><path d="M320 480 h160 M400 400 v160" stroke="#141010" stroke-width="16"/>'
         '<text x="620" y="220" font-family="Arial Black,Arial" font-size="150" font-weight="900" fill="#a3161a" text-anchor="middle">173</text>')
    if lumiere:
        p += '<circle cx="400" cy="-90" r="260" fill="url(#rouge)"/><rect x="350" y="-120" width="100" height="70" rx="20" fill="#ff3020" stroke="#141010" stroke-width="8"/>'
    return g(p, x, y, s)


def lampe_plafond(x, allumee=True):
    c = "#fffbe6" if allumee else "#3a3a36"
    return (f'<rect x="{x - 90}" y="0" width="180" height="40" fill="#cfcfc4" stroke="{OL}" stroke-width="6"/>'
            f'<rect x="{x - 70}" y="40" width="140" height="22" rx="8" fill="{c}" stroke="{OL}" stroke-width="5"/>'
            + (f'<ellipse cx="{x}" cy="60" rx="220" ry="70" fill="#fff6d0" opacity=".35" filter="url(#flou)"/>' if allumee else ""))


def camera_mur(ferme=False):
    """caméra de surveillance fixée au mur ; ferme=True : la lentille « cligne » (paupière noire), voyant éteint."""
    o = ('<path d="M760 300 L1080 300 L1080 380 L860 380 Z" fill="#3a3f44" stroke="#141010" stroke-width="10"/>'
         '<rect x="800" y="360" width="60" height="140" fill="#2f3337" stroke="#141010" stroke-width="8"/>'
         + g('<rect x="-330" y="-110" width="460" height="220" rx="30" fill="#d9dbd6" stroke="#141010" stroke-width="12"/>'
             '<rect x="-330" y="-110" width="460" height="60" rx="30" fill="#b9bcb6"/>'
             '<rect x="-400" y="-130" width="110" height="260" rx="24" fill="#2a2e31" stroke="#141010" stroke-width="10"/>'
             '<circle cx="-345" cy="0" r="80" fill="#0b0d10" stroke="#141010" stroke-width="10"/>'
             + ('<path d="M-425 0 Q-345 -10 -265 0 L-265 -40 Q-345 -110 -425 -40 Z" fill="#0b0d10"/>'
                '<path d="M-425 0 Q-345 60 -265 0 Q-345 90 -425 0 Z" fill="#0b0d10"/>'
                '<path d="M-430 4 Q-345 40 -260 4" stroke="#d9dbd6" stroke-width="10" fill="none" stroke-linecap="round"/>'
                if ferme else
                '<circle cx="-345" cy="0" r="46" fill="#1b2f4a"/><circle cx="-365" cy="-22" r="16" fill="#9fc4ff" opacity=".8"/>')
             + f'<circle cx="60" cy="-40" r="20" fill="{"#3a1010" if ferme else "#ff2a1a"}" stroke="#141010" stroke-width="5"/>'
             + ('' if ferme else '<circle cx="60" cy="-40" r="60" fill="url(#rouge)"/>'), 760, 560, 1, -14))
    return o


def plans():
    P = []
    garde = g('<path d="M-110 170 L110 170 L120 900 L-120 900 Z" fill="#1d2228"/><circle cx="0" cy="40" r="90" fill="#1d2228"/>'
              '<rect x="-120" y="-40" width="240" height="40" rx="10" fill="#14181c"/><rect x="40" y="300" width="300" height="40" fill="#0e1013"/>', 0, 0, 1)
    # 0 couloir : il croit entrer à trois (deux autres classe D derrière lui), balai et seau
    P.append(svg(couloir(), g(prisonnier("calme", num="D-1129"), 300, 700, .6), g(prisonnier("calme", num="D-3302"), 790, 700, .6),
                 g(prisonnier("calme"), 540, 880, .9), balai(250, 1560, -6), seau(840, 1580)))
    # 1 ANIMÉ : vue de l'intérieur, la porte blindée se referme, les deux autres restent dehors
    def porte_ferme(gap):
        cote = (540 - gap / 2)
        return svg(couloir(), g(prisonnier("calme", num="D-1129"), 430, 760, .5), g(prisonnier("calme", num="D-3302"), 650, 760, .5),
                   f'<rect x="{cote - 520}" y="0" width="520" height="1920" fill="url(#acier)" stroke="#141010" stroke-width="12"/>'
                   f'<rect x="{1080 - cote}" y="0" width="520" height="1920" fill="url(#acier)" stroke="#141010" stroke-width="12"/>'
                   + "".join(f'<circle cx="{cote - 60}" cy="{y}" r="12" fill="#2a2e31" stroke="#141010" stroke-width="3"/>'
                             f'<circle cx="{1080 - cote + 60}" cy="{y}" r="12" fill="#2a2e31" stroke="#141010" stroke-width="3"/>' for y in range(160, 1900, 260))
                   + (f'<circle cx="540" cy="200" r="80" fill="url(#rouge)"/><circle cx="540" cy="200" r="26" fill="#ff3020" stroke="#141010" stroke-width="6"/>' if gap == 0 else ""),
                   g(prisonnier("inquiet" if gap else "peur"), 270, 1180, .75))
    P.append([porte_ferme(560), porte_ferme(340), porte_ferme(120), porte_ferme(0)])
    # 2 porte de confinement 173, horloge 3 h du matin
    P.append(svg('<rect width="1080" height="1920" fill="#1c1f21"/>' + taches(12, 0, 0, W, H, "#000", .35), porte173(140, 520, 1),
                 '<circle cx="880" cy="260" r="110" fill="#e9e4d4" stroke="#141010" stroke-width="12"/>'
                 '<path d="M880 260 L880 180 M880 260 L940 260" stroke="#141010" stroke-width="12" stroke-linecap="round"/>'
                 '<circle cx="880" cy="260" r="12" fill="#141010"/>'))
    # 3 plan large : la statue de dos dans le coin, lui au premier plan
    P.append(svg(cellule(lampe_x=760), g(statue_dos(), 830, 700, .5), g(prisonnier("inquiet"), 320, 1050, .85), seau(600, 1700), balai(120, 1720, -8)))
    # 4 l'interphone grésille au mur, il lève les yeux
    ondes = "".join(f'<path d="M{520 + i * 50} {440 - i * 40} Q{580 + i * 70} 560 {520 + i * 50} {680 + i * 40}" stroke="#ffd44a" stroke-width="10" fill="none" opacity="{.9 - i * .25}" stroke-linecap="round"/>' for i in range(3))
    P.append(svg(cellule(lumiere=.6, lampe_x=760),
                 '<rect x="150" y="340" width="340" height="440" rx="26" fill="#9aa0a2" stroke="#141010" stroke-width="12"/>'
                 + "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="#1a1c1e"/>' for x in range(215, 440, 45) for y in range(420, 640, 45))
                 + '<rect x="230" y="680" width="180" height="60" rx="12" fill="#2a2e31" stroke="#141010" stroke-width="6"/>'
                   '<circle cx="440" cy="390" r="16" fill="#ff3020"/><circle cx="440" cy="390" r="50" fill="url(#rouge)"/>' + ondes,
                 g(prisonnier("inquiet"), 720, 1000, 1.0)))
    # 5-6 gros plans du visage : il fixe / yeux rouges (+ compteur en HUD)
    P.append(svg(cellule(lumiere=.5), g(prisonnier("fixe"), 540, 820, 3.2), '<rect width="1080" height="1920" fill="#1b3a6b" opacity=".18"/>'))
    P.append(svg(cellule(lumiere=.5), g(prisonnier("rouge"), 540, 1000, 6.5)))
    # 7 ANIMÉ : la lampe grésille (allumée / éteinte / allumée / éteinte), la statue toujours de dos
    def flicker(on, op):
        return svg(cellule(lampe_x=540, lumiere=1 if on else .05), lampe_plafond(540, on), g(statue_dos(), 830, 720, .48),
                   g(prisonnier("peur"), 330, 1000, .85),
                   '' if on else f'<rect width="1080" height="1920" fill="#000" opacity="{op}"/>',
                   '' if not on else '<path d="M470 70 l-30 60 l40 -10 l-30 70" stroke="#fff6b0" stroke-width="8" fill="none"/><path d="M610 70 l30 60 l-40 -10 l30 70" stroke="#fff6b0" stroke-width="8" fill="none"/>')
    P.append([flicker(True, 0), flicker(False, .75), flicker(True, 0), flicker(False, .9)])
    # 8 noir complet : on ne voit plus que ses yeux écarquillés
    P.append(svg('<rect width="1080" height="1920" fill="#030304"/>',
                 g(f'<g opacity=".95">{yeux("peur")}</g>', 540, 900, 4.2),
                 '<rect width="1080" height="1920" fill="#000" opacity=".25"/>'))
    # 9 la lumière revient : la statue s'est retournée, elle le regarde
    P.append(svg(cellule(lampe_x=640), lampe_plafond(640, True), g(statue(), 700, 560, .75), g(prisonnier("peur"), 300, 1150, .8), balai(560, 1700, 30)))
    # 10 portrait en pied de SCP-173, éclairée par en dessous
    P.append(svg(cellule(lumiere=.35), '<ellipse cx="540" cy="1650" rx="520" ry="180" fill="#000" opacity=".55" filter="url(#flou)"/>',
                 g(statue(), 540, 420, 1.25), '<rect width="1080" height="1920" fill="url(#rouge)" opacity=".10"/>'))
    # 11 tête + torse : béton, tiges de fer rouillées, visage peint à la bombe
    P.append(svg(cellule(lumiere=.8), g(statue(), 540, 260, 2.0)))
    # 12 tant qu'on la regarde : le regard du prisonnier « cloue » la statue
    rayons = "".join(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#fff3a0" stroke-width="{w}" opacity="{op}" stroke-linecap="round"/>'
                     for x1, y1, x2, y2, w, op in ((300, 790, 760, 560, 26, .18), (300, 790, 760, 560, 8, .7), (345, 790, 790, 575, 26, .18), (345, 790, 790, 575, 8, .7)))
    P.append(svg(cellule(lampe_x=540, lumiere=.7), g(statue(), 780, 560, .62), rayons, g(prisonnier("fixe"), 320, 800, .78)))
    # 13 ANIMÉ : elle traverse la pièce en un clignement… puis deux ombres sur le mur rouge (nuque, sans gore)
    traits = ''.join(f'<path d="M{x} {y} h{w}" stroke="#d0cbbf" stroke-width="{s}" opacity=".4"/>'
                     for x, y, w, s in ((60, 700, 420, 6), (120, 900, 560, 8), (40, 1100, 300, 4), (200, 1300, 480, 9), (80, 820, 350, 3)))

    def homme_ombre(rot=0):
        return g(f'<g transform="rotate({rot} 0 120)"><circle cx="0" cy="0" r="100" fill="#120606"/></g>'
                 '<path d="M-160 130 L160 130 L150 900 L-150 900 Z" fill="#120606"/>', 720, 760, 1)
    fond_r = '<rect width="1080" height="1920" fill="#5a0c0a"/>' + taches(16, 0, 0, W, H, "#000", .3)
    lum_r = '<rect width="1080" height="1920" fill="url(#rouge)" opacity=".35"/>'
    P.append([svg(cellule(lumiere=.6), g(statue(), 200, 560, .55)),
              svg(cellule(lumiere=.6), g(statue(), 470, 560, .75, extra='filter="url(#flouX)" opacity=".75"'), traits),
              svg(cellule(lumiere=.6), g(statue(), 760, 560, .95, extra='filter="url(#flouX)" opacity=".75"'), traits),
              svg(cellule(lumiere=.6), g(statue(), 600, 330, 1.35)),
              svg(fond_r, g(ombre_statue(), 560, 650, 1.05), homme_ombre(), lum_r),
              svg(fond_r, g(ombre_statue(), 600, 650, 1.05), homme_ombre(38), lum_r, '<rect width="1080" height="1920" fill="#fff" opacity=".12"/>')])
    # 14 scientifiques derrière la vitre, écrans de contrôle
    P.append(svg('<rect width="1080" height="1920" fill="#101514"/>',
                 '<rect x="60" y="300" width="960" height="900" fill="#1f3a33" stroke="#141010" stroke-width="16"/>',
                 scientifique(260, 620, .85), scientifique(540, 560, .9), scientifique(820, 640, .85),
                 '<rect x="60" y="300" width="960" height="900" fill="#7fffd0" opacity=".10"/>'
                 '<path d="M120 340 L380 340 L160 1160 L60 1160 Z" fill="#fff" opacity=".07"/>'
                 '<rect x="0" y="1200" width="1080" height="720" fill="#151a19"/>'
                 '<rect x="160" y="1300" width="320" height="220" fill="#0c3326" stroke="#141010" stroke-width="10"/><path d="M180 1420 l40 -40 40 60 40 -90 40 70 40 -20 40 30" stroke="#5dffb0" stroke-width="6" fill="none"/>'
                 '<rect x="600" y="1300" width="320" height="220" fill="#0c3326" stroke="#141010" stroke-width="10"/>'
                 '<text x="760" y="1440" font-family="Arial Black,Arial" font-size="80" font-weight="900" fill="#5dffb0" text-anchor="middle">???</text>'))
    # 15 vieille photo sépia : la statue dans sa caisse, tampon « 1993 »
    P.append(svg(g('<rect width="1080" height="1920" fill="#3a3a36"/>' + taches(20, 0, 0, W, H, "#000", .35)
                   + '<rect x="260" y="420" width="560" height="1120" fill="#6b5236" stroke="#141010" stroke-width="12"/><rect x="300" y="460" width="480" height="1040" fill="#1c1712"/>'
                   + '<path d="M260 420 L820 1540 M820 420 L260 1540" stroke="#4a3824" stroke-width="22"/>'
                   + g(statue(), 540, 620, .82), extra='filter="url(#sepia)"'),
                 '<rect x="20" y="20" width="1040" height="1880" fill="none" stroke="#e8dcc0" stroke-width="30"/>',
                 g('<rect x="-230" y="-95" width="460" height="190" rx="18" fill="none" stroke="#c4161c" stroke-width="16"/>'
                   '<text x="0" y="50" font-family="Arial Black,Arial" font-size="140" font-weight="900" fill="#c4161c" text-anchor="middle">1993</text>', 560, 1660, 1, -8, 'opacity=".9"')))
    # 16 protocole : trois prisonniers, deux la regardent, un nettoie
    P.append(svg(cellule(), g(statue(), 540, 520, .7), g(prisonnier("fixe", num="D-1129"), 190, 1060, .62),
                 g(prisonnier("fixe", num="D-3302"), 890, 1060, .62), g(prisonnier("degout", "genoux"), 560, 1280, .55), balai(440, 1780, 28)))
    # 17 cellule vide : un garde colle l'oreille à la porte, ça gratte de l'autre côté
    zig = "".join(f'<path d="M{x} {y} l30 -24 l30 24 l30 -24 l30 24" stroke="#ffd44a" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>'
                  for x, y, op in ((520, 860, .95), (500, 960, .75), (520, 1060, .55)))
    P.append(svg('<rect width="1080" height="1920" fill="#1c1f21"/>' + taches(12, 0, 0, W, H, "#000", .35), porte173(400, 560, .8, lumiere=False),
                 '<path d="M480 1430 l60 -30 M520 1460 l70 -40 M600 1440 l50 -26" stroke="#d8d4c8" stroke-width="6" opacity=".7"/>', zig,
                 g('<path d="M-115 680 L-125 990 L-25 990 L0 720 L25 990 L125 990 L115 680 Z" fill="#1a1f25" stroke="#141010" stroke-width="6"/>'
                   '<path d="M-135 980 h115 v36 h-125 z M20 980 h115 v36 h-115 z" fill="#0e0f11" stroke="#141010" stroke-width="5"/>'
                   + scientifique(0, 0, 1).replace("#e8ecea", "#2b3540"), 350, 820, .9, 10)))
    # 18 à genoux, il frotte la flaque rouge-brun, la statue juste derrière
    P.append(svg(cellule(lampe_x=500), g(statue(), 720, 300, .95),
                 '<path d="M200 1580 q120 -80 300 -40 q220 -40 300 50 q-60 120 -300 110 q-260 10 -300 -120 z" fill="#4a160d"/>',
                 g(prisonnier("degout", "genoux"), 460, 980, .95), balai(300, 1620, 32)))
    # 19-20 vue caméra en plongée (HUD caméra)
    P.append(svg(cellule(sol_y=700, lampe_x=540), g(statue(), 820, 380, .42), g(prisonnier("fixe"), 400, 900, .5), seau(620, 1700)))
    P.append(svg(cellule(sol_y=700, lampe_x=540), g(statue(), 780, 560, .62), g(prisonnier("pleure"), 360, 900, .75)))
    P.append(None)                                            # 21 NOIR
    # 22 la statue juste sous la caméra, le visage levé vers l'objectif ; lui, figé au fond
    P.append(svg(cellule(sol_y=700, lampe_x=540, lumiere=.7), g(prisonnier("fixe"), 190, 760, .38), g(statue(), 580, 760, 1.6)))
    # 23 ANIMÉ : ses yeux grands ouverts (il n'a jamais cligné)… c'est la caméra qui a cligné
    P.append([svg(cellule(lumiere=.4), g(statue(), 850, 560, 1.4, extra='filter="url(#flou)"'), g(prisonnier("fixe"), 470, 860, 2.8)),
              svg('<rect width="1080" height="1920" fill="#202426"/>' + taches(10, 0, 0, W, H, "#000", .3), camera_mur(False),
                  g(statue(), 380, 1150, .55)),
              svg('<rect width="1080" height="1920" fill="#202426"/>' + taches(10, 0, 0, W, H, "#000", .3), camera_mur(True),
                  g(statue(), 380, 1150, .55), '<rect width="1080" height="1920" fill="#000" opacity=".25"/>')])
    # 24 fin : ta chambre, la lampe qui grésille, une silhouette de béton dans le coin
    chambre = ('<rect width="1080" height="1920" fill="#0c0f16"/>'
               '<rect x="120" y="360" width="360" height="460" fill="#1b2536" stroke="#05070b" stroke-width="14"/><circle cx="300" cy="590" r="260" fill="url(#lune)"/>'
               '<path d="M0 1350 L1080 1250 L1080 1920 L0 1920 Z" fill="#0a0c10"/><rect x="60" y="1180" width="560" height="260" rx="30" fill="#1a2030" stroke="#05070b" stroke-width="10"/>'
               + g(statue(), 790, 760, .55).replace(BETON, "#3a3d44").replace(BETON_O, "#2a2c31"))
    P.append([svg(chambre, '<rect x="520" y="0" width="40" height="200" fill="#222"/><circle cx="540" cy="230" r="44" fill="#fff4c0" stroke="#141010" stroke-width="6"/>'
                  '<circle cx="540" cy="230" r="260" fill="#fff0b0" opacity=".14" filter="url(#flou)"/>'),
              svg(chambre, '<rect x="520" y="0" width="40" height="200" fill="#222"/><circle cx="540" cy="230" r="44" fill="#3a3830" stroke="#141010" stroke-width="6"/>',
                  '<rect width="1080" height="1920" fill="#000" opacity=".55"/>')])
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
