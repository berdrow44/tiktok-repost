"""Illustrations « SCP-939 : Aux Voix Multiples » dessinées en code (SVG -> PNG), même style que illus173.py
(contours épais, visages expressifs, halos, vignettage). Aucune IA d'image.
Bibliothèque reprise d'illus173.py / illusscp106.py / illusscp049.py (garde, prisonnier, scientifique, cellule, couloir, chambre)
+ lampe torche et faisceau, bulles de voix, badge, brume rouge AMN-C227…
et SCP-939 (prédateur à quatre pattes, ~2,2 m, 250 kg : peau rouge translucide avec veines et côtes visibles,
AUCUN œil, long crâne lisse, gueule immense aux dents longues comme des doigts, griffes noires).
Usage : python illusscp939.py <dossier> [plans]   -> img_00.png ... img_24.png (1080x1920), img_XX_1.png… = plan animé
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resvg_py
import illus173 as L
from illus173 import W, H, OL, PEAU, PEAU_O, svg, g, prisonnier, tete
from illusscp106 import garde, scientifique, chambre

R9, R9_O, R9_C, R9_L = "#b3262a", "#6a1015", "#d9544c", "#ff9a86"      # peau rouge, ombre, clair, reflet translucide
VEINE = "#4a070c"
DENT, DENT_O = "#efe6cf", "#a89a78"
GRIFFE = "#1a1214"
GUEULE = "#2a0507"
ARIAL = "Arial Black,Arial,Liberation Sans,DejaVu Sans,sans-serif"
DE = os.environ.get("LANGUE", "fr") == "de"
T = (lambda fr, de: de if DE else fr)

EXTRA = """<defs>
 <radialGradient id="brume" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#e0303a" stop-opacity=".55"/><stop offset=".6" stop-color="#a01020" stop-opacity=".22"/><stop offset="1" stop-color="#600010" stop-opacity="0"/></radialGradient>
 <radialGradient id="halo9" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff8a70" stop-opacity=".5"/><stop offset="1" stop-color="#ff3020" stop-opacity="0"/></radialGradient>
 <linearGradient id="faisceau" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff6d0" stop-opacity=".75"/><stop offset=".7" stop-color="#fff0c0" stop-opacity=".22"/><stop offset="1" stop-color="#fff0c0" stop-opacity="0"/></linearGradient>
 <radialGradient id="tache_lum" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff4cc" stop-opacity=".55"/><stop offset=".7" stop-color="#fff0c0" stop-opacity=".18"/><stop offset="1" stop-color="#fff0c0" stop-opacity="0"/></radialGradient>
 <filter id="flou2"><feGaussianBlur stdDeviation="6"/></filter>
 <filter id="flou3"><feGaussianBlur stdDeviation="30"/></filter>
</defs>"""


def S(*parts, vignette=True):
    return svg(EXTRA, *parts, vignette=vignette)


def cellule(*a, **k):
    L.RNG.seed(939)
    return L.cellule(*a, **k)


def couloir():
    L.RNG.seed(940)
    return L.couloir()


def taches(*a, **k):
    L.RNG.seed(941)
    return L.taches(*a, **k)


def noir(op=.72):
    return f'<rect width="1080" height="1920" fill="#000" opacity="{op}"/>'


def faisceau(x0, y0, x1, y1, larg=260):
    """cône de lampe torche de (x0,y0) vers (x1,y1), tache de lumière au bout."""
    a = math.atan2(y1 - y0, x1 - x0)
    d = math.hypot(x1 - x0, y1 - y0)
    deg = math.degrees(a)
    return (f'<g transform="translate({x0},{y0}) rotate({deg:.1f})"><polygon points="0,-14 0,14 {d:.0f},{larg} {d:.0f},{-larg}" fill="url(#faisceau)"/></g>'
            f'<ellipse cx="{x1}" cy="{y1}" rx="{larg * 1.1:.0f}" ry="{larg * .8:.0f}" fill="url(#tache_lum)"/>')


def brume(x, y, rx=320, ry=260, op=1.0):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#brume)" opacity="{op}"/>'


def brumes(op=1.0, y=900):
    return "".join(brume(x, y + dy, 380, 300, op) for x, dy in ((160, -300), (560, 0), (920, -200), (300, 420), (800, 380), (540, 800)))


def bulle(x, y, txt, fs=78, queue=(0, 1), col="#f4efe2", txtcol="#1a1010", trem=True):
    """bulle de voix (texte ≤ 14 caractères par ligne). queue = direction de la pointe."""
    lignes = txt.split("\n")
    w = max(len(l) for l in lignes) * fs * .68 + 80
    h = len(lignes) * fs * 1.12 + 60
    qx, qy = queue
    o = (f'<rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h / 2.4:.0f}" fill="{col}" stroke="{OL}" stroke-width="8"/>'
         f'<path d="M{-40 + qx * 60:.0f} {qy * h / 2 - qy * 6:.0f} L{qx * 160:.0f} {qy * (h / 2 + 110):.0f} L{40 + qx * 60:.0f} {qy * h / 2 - qy * 6:.0f} Z" fill="{col}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
         f'<rect x="{-40 + qx * 60 + 6:.0f}" y="{qy * h / 2 - 14 * (1 if qy > 0 else -1) - (0 if qy > 0 else 0):.0f}" width="68" height="20" fill="{col}"/>')
    for i, l in enumerate(lignes):
        yy = -h / 2 + 30 + fs * .9 + i * fs * 1.12
        o += f'<text x="0" y="{yy:.0f}" font-family="{ARIAL}" font-weight="900" font-size="{fs}" text-anchor="middle" fill="{txtcol}">{l}</text>'
    if trem:                                                       # ondes sonores
        for k in (1, 2):
            o += f'<path d="M{w / 2 + 20 * k:.0f} {-h / 3:.0f} q{18 * k} {h / 3:.0f} 0 {h * 2 / 3:.0f}" stroke="{col}" stroke-width="7" fill="none" opacity="{.8 / k:.2f}" stroke-linecap="round"/>'
            o += f'<path d="M{-w / 2 - 20 * k:.0f} {-h / 3:.0f} q{-18 * k} {h / 3:.0f} 0 {h * 2 / 3:.0f}" stroke="{col}" stroke-width="7" fill="none" opacity="{.8 / k:.2f}" stroke-linecap="round"/>'
    return g(o, x, y)


# ------------------------------------------------------------------ SCP-939
def tete939(ouv=0, bave=True):
    """tête de profil tournée vers la droite (origine = charnière de la mâchoire). ouv = ouverture en degrés (0-55).
    Pas d'yeux : crâne lisse et bombé, juste des creux d'ombre là où ils devraient être."""
    r = random.Random(9)
    o = ""
    # mâchoire inférieure (pivote autour de 0,0)
    mach = (f'<path d="M-30 -10 Q120 20 330 6 Q350 30 320 52 Q170 80 10 64 Q-50 40 -30 -10 Z" fill="{R9}" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M0 54 Q160 70 310 44" stroke="{R9_O}" stroke-width="10" fill="none" opacity=".8"/>')
    dents_bas = ""
    for i, x in enumerate(range(40, 320, 34)):
        hd = 34 + (i % 3) * 16 + (24 if i in (6, 7) else 0)
        dents_bas += (f'<path d="M{x - 11} 10 L{x + 2} {10 - hd} L{x + 13} 10 Z" fill="{DENT}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
                      f'<path d="M{x - 3} 6 L{x + 2} {14 - hd}" stroke="{DENT_O}" stroke-width="3"/>')
    interieur = ""
    if ouv > 2:                                                   # intérieur de la gueule : sombre, langue
        a = math.radians(ouv)
        tx, ty = 320 * math.cos(a) - 10 * math.sin(a), 320 * math.sin(a) + 10 * math.cos(a)
        interieur = (f'<path d="M-20 -6 L330 -4 L{tx:.0f} {ty:.0f} Z" fill="{GUEULE}" stroke="{OL}" stroke-width="6"/>'
                     f'<path d="M20 4 Q{tx * .5:.0f} {ty * .5 + 10:.0f} {tx * .8:.0f} {ty * .8:.0f}" stroke="#7a1a22" stroke-width="34" fill="none" stroke-linecap="round"/>'
                     f'<path d="M30 0 Q{tx * .5:.0f} {ty * .5 + 4:.0f} {tx * .78:.0f} {ty * .78 - 6:.0f}" stroke="#a03038" stroke-width="8" fill="none" stroke-linecap="round" opacity=".7"/>')
        if bave:
            for k in (.35, .6):
                bx = 330 * k
                interieur += f'<path d="M{bx:.0f} 0 q6 {ty * k * .6:.0f} {tx * k - bx:.0f} {ty * k:.0f}" stroke="#e8d0c8" stroke-width="5" fill="none" opacity=".55"/>'
    o += interieur
    o += f'<g transform="rotate({ouv})">{mach}{dents_bas}</g>'
    # crâne + museau (fixe)
    o += (f'<path d="M-150 -40 Q-140 -160 -20 -176 Q120 -190 230 -120 Q300 -76 350 -30 Q362 -10 340 0 Q180 6 -10 2 Q-120 10 -150 -40 Z" fill="{R9}" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
          f'<path d="M-120 -60 Q-110 -150 -10 -160 Q110 -170 210 -112" stroke="{R9_C}" stroke-width="16" fill="none" opacity=".7" stroke-linecap="round"/>'
          f'<path d="M-60 -150 Q40 -176 150 -140" stroke="{R9_L}" stroke-width="7" fill="none" opacity=".8" stroke-linecap="round"/>'
          f'<path d="M-140 -40 Q-60 -14 60 -6" stroke="{R9_O}" stroke-width="14" fill="none" opacity=".7"/>')
    # creux d'orbites VIDES (pas d'yeux) : peau lisse tendue
    o += (f'<path d="M-30 -96 Q40 -70 120 -92 Q60 -84 -30 -96 Z" fill="{R9_O}" opacity=".6"/>'
          f'<path d="M-20 -126 Q50 -150 130 -118" stroke="{R9_L}" stroke-width="6" fill="none" opacity=".55" stroke-linecap="round"/>')
    o += (f'<path d="M-40 -6 Q120 -40 340 -14 L340 -2 Q150 -16 -30 6 Z" fill="#8a2a3a" stroke="{OL}" stroke-width="4"/>'      # gencives retroussées
          f'<path d="M-10 -12 Q130 -36 320 -16" stroke="#c05a6a" stroke-width="4" fill="none"/>')
    # rides du museau, narines, veines
    for k in range(4):
        x = 180 + k * 30
        o += f'<path d="M{x} {-104 + k * 14} q10 18 4 40" stroke="{R9_O}" stroke-width="5" fill="none"/>'
    o += f'<path d="M318 -34 q14 4 18 18" stroke="{VEINE}" stroke-width="6" fill="none"/><path d="M296 -48 q10 4 12 14" stroke="{VEINE}" stroke-width="5" fill="none"/>'
    for _ in range(9):
        x, y = r.uniform(-120, 200), r.uniform(-150, -30)
        o += f'<path d="M{x:.0f} {y:.0f} q{r.uniform(-20, 20):.0f} {r.uniform(-14, 14):.0f} {r.uniform(20, 46):.0f} {r.uniform(-10, 10):.0f} l{r.uniform(6, 16):.0f} {r.uniform(-12, 12):.0f}" stroke="{VEINE}" stroke-width="3" fill="none" opacity=".6"/>'
    # dents du haut (longues comme des doigts)
    for i, x in enumerate(range(30, 340, 30)):
        hd = 40 + (i % 3) * 14 + (36 if i in (7, 8) else 0)
        o += (f'<path d="M{x - 11} -4 L{x + 3} {hd} L{x + 13} -4 Z" fill="{DENT}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
              f'<path d="M{x - 3} 0 L{x + 2} {hd - 8}" stroke="{DENT_O}" stroke-width="3"/>')
    o += f'<path d="M-150 -40 Q-30 -6 340 -4" stroke="{OL}" stroke-width="6" fill="none"/>'
    return o


def patte(pts, ws, near=True):
    """membre maigre et noueux : cuisse/épaule musclée en fuseau, puis os longs et fins, griffes noires au bout."""
    col, col_l, col_o = (R9, R9_C, R9_O) if near else ("#781419", "#8e2228", "#4a0a0e")
    o = ""
    bas = pts[1:]
    d = " ".join(f"{'M' if i == 0 else 'L'}{x} {y}" for i, (x, y) in enumerate(bas))
    o += f'<path d="{d}" stroke="{OL}" stroke-width="{ws[1] + 16}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o += f'<path d="{d}" stroke="{col}" stroke-width="{ws[1]}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o += f'<path d="{d}" stroke="{col_l}" stroke-width="{max(3, ws[1] * .18):.0f}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity=".6" transform="translate(6,-4)"/>'
    for p_ in bas[1:-1]:                                           # articulations noueuses
        o += f'<ellipse cx="{p_[0]}" cy="{p_[1]}" rx="{ws[1] * .62:.0f}" ry="{ws[1] * .5:.0f}" fill="{col}" stroke="{OL}" stroke-width="5"/>'
        o += f'<path d="M{p_[0] - 10} {p_[1] - 4} q10 -10 20 0" stroke="{col_o}" stroke-width="4" fill="none"/>'
    (ax, ay), (bx, by) = pts[0], pts[1]                             # cuisse en fuseau
    ln = math.hypot(bx - ax, by - ay)
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    o += (f'<g transform="translate({(ax + bx) / 2:.0f},{(ay + by) / 2:.0f}) rotate({ang:.1f})">'
          f'<path d="M{-ln / 2 - 20:.0f} 0 Q{-ln / 4:.0f} {-ws[0] * .7:.0f} {ln / 2 + 10:.0f} {-ws[1] * .4:.0f} Q{ln / 2 + 30:.0f} 0 {ln / 2 + 10:.0f} {ws[1] * .4:.0f} '
          f'Q{-ln / 4:.0f} {ws[0] * .7:.0f} {-ln / 2 - 20:.0f} 0 Z" fill="{col}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
          f'<path d="M{-ln / 2:.0f} {-ws[0] * .22:.0f} Q0 {-ws[0] * .45:.0f} {ln / 2:.0f} {-ws[1] * .2:.0f}" stroke="{col_l}" stroke-width="6" fill="none" opacity=".7"/>'
          f'<path d="M{-ln / 3:.0f} {ws[0] * .25:.0f} Q0 {ws[0] * .4:.0f} {ln / 2.5:.0f} {ws[1] * .2:.0f}" stroke="{col_o}" stroke-width="6" fill="none" opacity=".8"/></g>')
    if near:                                                        # la cuisse se fond dans le corps
        o += f'<ellipse cx="{ax}" cy="{ay}" rx="{ws[0] * .55:.0f}" ry="{ws[0] * .45:.0f}" fill="{col}" filter="url(#flou2)"/>'
    fx, fy = pts[-1]
    for dx in (-22, 2, 26):                                         # longues griffes noires recourbées
        o += (f'<path d="M{fx + dx - 10} {fy - 6} Q{fx + dx + 26} {fy - 2} {fx + dx + 44} {fy + 34} Q{fx + dx + 12} {fy + 20} {fx + dx - 8} {fy + 14} Z" fill="{GRIFFE}" stroke="{OL}" stroke-width="4"/>'
              f'<path d="M{fx + dx + 4} {fy - 2} Q{fx + dx + 24} {fy + 4} {fx + dx + 36} {fy + 24}" stroke="#5a4a4c" stroke-width="3" fill="none"/>')
    return o


def scp939(k=0, ouv=0, cote=1, tete_y=0, sombre=False, halo=True):
    """SCP-939 de profil, à quatre pattes (origine = milieu du dos ; pattes au sol vers y=440 ; ~1150 px de long).
    k = phase de marche (0-3), ouv = gueule ouverte (degrés), tete_y = tête plus basse (traque)."""
    r = random.Random(939)
    ph = k * math.pi / 2
    sw = lambda d: 55 * math.sin(ph + d)
    o = ""
    if halo:
        o += '<ellipse cx="0" cy="60" rx="560" ry="300" fill="url(#halo9)" opacity=".35"/>'
    o += '<ellipse cx="-20" cy="452" rx="560" ry="34" fill="#000" opacity=".5"/>'
    # pattes du côté éloigné (plus sombres)
    o += patte([(-350, 10), (-250 + sw(1), 210), (-420 + sw(1), 330), (-390 + sw(1), 430)], (70, 40, 28), False)
    o += patte([(170, 0), (100 + sw(0), 220), (200 + sw(0), 400), (226 + sw(0), 430)], (64, 34, 26), False)
    # long cou maigre -> tête basse, tendue vers l'avant
    hx, hy = 520, 40 + tete_y
    o += f'<path d="M150 -120 Q360 -190 {hx - 30} {hy - 70}" stroke="{OL}" stroke-width="150" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M150 -120 Q360 -190 {hx - 30} {hy - 70}" stroke="{R9}" stroke-width="134" fill="none" stroke-linecap="round"/>'
    o += f'<path d="M170 -170 Q360 -240 {hx - 20} {hy - 128}" stroke="{R9_C}" stroke-width="14" fill="none" opacity=".7" stroke-linecap="round"/>'
    o += f'<path d="M180 -60 Q340 -120 {hx - 50} {hy - 14}" stroke="{R9_O}" stroke-width="16" fill="none" opacity=".7" stroke-linecap="round"/>'
    for i in range(6):                                             # plis / anneaux du cou
        t = .25 + i * .12
        x = (1 - t) ** 2 * 150 + 2 * t * (1 - t) * 360 + t * t * (hx - 30)
        y = (1 - t) ** 2 * -120 + 2 * t * (1 - t) * -190 + t * t * (hy - 70)
        o += f'<path d="M{x - 20:.0f} {y - 56:.0f} q30 56 6 112" stroke="{R9_O}" stroke-width="6" fill="none" opacity=".8"/>'
    # torse : croupe, taille creusée, dos voûté en bosse aux épaules, cage thoracique profonde
    o += (f'<path d="M-480 0 Q-490 -96 -400 -104 Q-250 -110 -100 -150 Q60 -236 170 -206 Q270 -176 290 -80 Q280 70 180 150 Q70 190 -30 120 '
          f'Q-150 50 -250 70 Q-340 80 -390 150 Q-480 120 -480 0 Z" fill="{R9}" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
          f'<path d="M-450 -50 Q-430 -90 -360 -94 Q-230 -96 -100 -134 Q60 -214 170 -186" stroke="{R9_C}" stroke-width="20" fill="none" opacity=".6" stroke-linecap="round"/>'
          f'<path d="M-380 -92 Q-220 -92 -60 -160" stroke="{R9_L}" stroke-width="8" fill="none" opacity=".8" stroke-linecap="round"/>'
          f'<path d="M-240 80 Q-150 60 -40 120 Q80 180 200 130" stroke="{R9_O}" stroke-width="24" fill="none" opacity=".75"/>'
          f'<ellipse cx="60" cy="-30" rx="170" ry="110" fill="{R9_L}" opacity=".18" filter="url(#flou)"/>'      # translucide
          f'<ellipse cx="-380" cy="20" rx="90" ry="70" fill="{R9_L}" opacity=".12" filter="url(#flou)"/>')
    for i in range(7):                                             # côtes visibles sous la peau
        x = -10 + i * 36
        y0 = -170 - (24 if i in (3, 4, 5) else 10)
        o += f'<path d="M{x} {y0 + 20} Q{x - 40} -10 {x - 20} {110 + i * 4}" stroke="{R9_O}" stroke-width="9" fill="none" opacity=".75"/>'
        o += f'<path d="M{x + 9} {y0 + 30} Q{x - 30} -10 {x - 10} {100 + i * 4}" stroke="{R9_L}" stroke-width="4" fill="none" opacity=".45"/>'
    for i in range(14):                                            # vertèbres pointues le long du dos
        t = i / 13
        x = (1 - t) ** 2 * -400 + 2 * t * (1 - t) * -40 + t * t * 180
        y = (1 - t) ** 2 * -104 + 2 * t * (1 - t) * -175 + t * t * -208
        hgt = 18 + 14 * math.sin(t * math.pi)
        o += f'<path d="M{x - 13:.0f} {y + 10:.0f} L{x + 6:.0f} {y - hgt:.0f} L{x + 15:.0f} {y + 10:.0f} Z" fill="{R9_C}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
    for _ in range(14):                                            # veines sombres
        x, y = r.uniform(-420, 200), r.uniform(-90, 60)
        o += (f'<path d="M{x:.0f} {y:.0f} q{r.uniform(-30, 30):.0f} {r.uniform(-20, 20):.0f} {r.uniform(30, 70):.0f} {r.uniform(-14, 14):.0f} '
              f'l{r.uniform(10, 26):.0f} {r.uniform(-18, 18):.0f}" stroke="{VEINE}" stroke-width="{r.uniform(2.5, 4.5):.1f}" fill="none" opacity=".6"/>')
    for _ in range(22):                                            # taches et reflets humides
        x, y = r.uniform(-430, 220), r.uniform(-110, 60)
        o += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r.uniform(5, 16):.0f}" ry="{r.uniform(3, 8):.0f}" fill="{R9_O if r.random() < .6 else R9_L}" opacity=".5"/>'
    # pattes du côté proche : grosse cuisse musclée, jarret, avant-bras maigre
    o += patte([(-360, 10), (-240 - sw(0), 230), (-440 - sw(0), 340), (-410 - sw(0), 430)], (120, 48, 32))
    o += patte([(150, 0), (80 - sw(1), 240), (180 - sw(1), 404), (206 - sw(1), 430)], (96, 40, 30))
    o += f'<path d="M-420 -20 Q-330 40 -300 140" stroke="{R9_L}" stroke-width="8" fill="none" opacity=".5"/>'    # muscle de la cuisse
    # tête (légèrement inclinée vers le bas)
    o += g(tete939(ouv), hx, hy, 1.0, 22)
    if sombre:
        o = f'<g>{o}</g>'.replace(R9_L, "#3a0a0c").replace(R9_C, "#2a0608").replace(R9, "#1c0406").replace(R9_O, "#100203").replace(DENT, "#5a4a44").replace(DENT_O, "#3a2a24").replace("#8a2a3a", "#1c0406").replace("#c05a6a", "#2a0608").replace("url(#halo9)", "none")
    if cote == -1:
        o = f'<g transform="scale(-1,1)">{o}</g>'
    return o


def grosplan939(ouv=0, cote=1):
    """gros plan de la tête et du cou (origine = charnière)."""
    o = (f'<path d="M-700 300 Q-400 120 -120 -20" stroke="{OL}" stroke-width="300" fill="none" stroke-linecap="round"/>'
         f'<path d="M-700 300 Q-400 120 -120 -20" stroke="{R9}" stroke-width="280" fill="none" stroke-linecap="round"/>'
         f'<path d="M-680 160 Q-400 -10 -150 -130" stroke="{R9_C}" stroke-width="20" fill="none" opacity=".7" stroke-linecap="round"/>')
    for i in range(6):
        x = -640 + i * 90
        o += f'<path d="M{x} {230 - i * 60} q30 90 10 200" stroke="{R9_O}" stroke-width="8" fill="none" opacity=".8"/>'
    o += tete939(ouv)
    if cote == -1:
        o = f'<g transform="scale(-1,1)">{o}</g>'
    return o


# ------------------------------------------------------------------ objets / décors
def lampe_sol(x, y, rot=0):
    return g(f'<rect x="-70" y="-24" width="140" height="48" rx="12" fill="#2a2e31" stroke="{OL}" stroke-width="6"/>'
             f'<rect x="60" y="-34" width="40" height="68" rx="8" fill="#4a5056" stroke="{OL}" stroke-width="6"/>'
             f'<ellipse cx="100" cy="0" rx="10" ry="30" fill="#fff6d0"/>', x, y, 1, rot)


def badge(x, y, s=1, nom="MARC", efface=0.0):
    """badge du garde avec photo (efface = 0..1 : la photo et le nom s'effacent)."""
    photo = g(tete("calme") + '<path d="M-104 -26 Q-108 -156 0 -162 Q108 -156 104 -26 L124 -18 L-124 -18 Z" fill="#20282f" stroke="#141010" stroke-width="7"/>', 0, 0, .9)
    o = ('<rect x="-260" y="-170" width="520" height="340" rx="24" fill="#e8e4d8" stroke="#141010" stroke-width="10"/>'
         '<rect x="-260" y="-170" width="520" height="70" rx="24" fill="#2c3742"/><rect x="-260" y="-130" width="520" height="30" fill="#2c3742"/>'
         f'<text x="0" y="-118" font-family="{ARIAL}" font-weight="900" font-size="42" fill="#e8e4d8" text-anchor="middle">SITE-19</text>'
         '<rect x="-230" y="-80" width="190" height="220" fill="#9aa6ae" stroke="#141010" stroke-width="6"/>'
         f'<g clip-path="url(#photo)"><defs><clipPath id="photo"><rect x="-230" y="-80" width="190" height="220"/></clipPath></defs>{g(photo, -135, 40, .7)}</g>'
         f'<text x="110" y="10" font-family="{ARIAL}" font-weight="900" font-size="66" fill="#1a1a1a" text-anchor="middle">{nom}</text>'
         f'<text x="110" y="70" font-family="{ARIAL}" font-weight="900" font-size="34" fill="#5a5a5a" text-anchor="middle">{T("GARDE", "WACHE")}</text>'
         '<rect x="20" y="100" width="180" height="24" fill="#1a1a1a"/><rect x="40" y="100" width="12" height="24" fill="#e8e4d8"/><rect x="90" y="100" width="8" height="24" fill="#e8e4d8"/><rect x="140" y="100" width="16" height="24" fill="#e8e4d8"/>')
    if efface > 0:
        o += f'<rect x="-262" y="-90" width="524" height="262" fill="#e8e4d8" opacity="{efface}"/>'
    return g(o, x, y, s)


def porte_939():
    o = '<rect width="1080" height="1920" fill="#16181a"/>' + taches(12, 0, 0, W, H, "#000", .35)
    o += ('<rect x="140" y="420" width="800" height="1240" rx="40" fill="url(#acier)" stroke="#141010" stroke-width="14"/>'
          '<rect x="140" y="1300" width="800" height="300" fill="url(#danger)" stroke="#141010" stroke-width="10"/>'
          '<circle cx="540" cy="900" r="110" fill="#3b4045" stroke="#141010" stroke-width="12"/><path d="M460 900 h160 M540 820 v160" stroke="#141010" stroke-width="16"/>'
          f'<text x="760" y="640" font-family="{ARIAL}" font-size="150" font-weight="900" fill="#a3161a" text-anchor="middle">939</text>'
          '<rect x="200" y="500" width="300" height="160" fill="#e8e4d8" stroke="#141010" stroke-width="6"/>'
          '<path d="M350 520 L410 620 L290 620 Z" fill="#e8c21a" stroke="#141010" stroke-width="6"/><rect x="345" y="560" width="10" height="34" fill="#141010"/><circle cx="350" cy="606" r="6" fill="#141010"/>'
          '<path d="M220 640 h60 M420 640 h60" stroke="#141010" stroke-width="6"/>')
    o += noir(.55)
    o += ('<circle cx="540" cy="330" r="300" fill="url(#rouge)" opacity=".9"/><rect x="490" y="300" width="100" height="70" rx="20" fill="#ff3020" stroke="#141010" stroke-width="8"/>'
          '<rect x="140" y="420" width="800" height="1240" fill="#ff2010" opacity=".08"/>'
          f'<text x="540" y="1800" font-family="{ARIAL}" font-size="74" font-weight="900" fill="#e8c21a" text-anchor="middle">{T("PANNE", "STROMAUSFALL")}</text>')
    return o


def couloir_noir(op=.74):
    return couloir() + noir(op)


def garde_lampe(expr, x, y, s, cible=None, larg=260):
    """garde qui tient sa lampe torche (main à (310,372) en local) + faisceau vers cible (coord. écran)."""
    hx, hy = x + 380 * s, y + 400 * s
    o = ""
    if cible:
        o += faisceau(hx, hy, cible[0], cible[1], larg)
    return o + g(garde(expr, lampe=True), x, y, s)


# ------------------------------------------------------------------ plans
def plans():
    P = []
    # 0 couloir dans le noir : le garde et sa lampe ; au bout, une voix appelle à l'aide
    P.append(S(couloir_noir(), garde_lampe("inquiet", 260, 760, .78, (620, 1000), 200), bulle(700, 560, T("AIDE-MOI…", "HILF MIR…"), 74)))
    # 1 ANIMÉ : la lampe descend… le casque et le badge de Marc par terre
    def trouve(k):
        o = couloir_noir(.8)
        cx, cy = 600, 1280 + k * 120
        o += faisceau(120, 2000, cx, cy, 260)
        o += g('<path d="M-104 -26 Q-108 -156 0 -162 Q108 -156 104 -26 L124 -18 L-124 -18 Z" fill="#20282f" stroke="#141010" stroke-width="7"/>', 640, 1460, .9, 20)
        o += badge(560, 1520, .55)
        o += '<rect width="1080" height="1920" fill="#000" opacity="' + str(.55 - k * .25) + '"/>'
        if k == 2:
            o += bulle(540, 520, T("AIDE-MOI…", "HILF MIR…"), 74)
        return S(o)
    P.append([trouve(0), trouve(1), trouve(2)])
    # 2 porte du secteur 939, panne de courant, gyrophare rouge
    P.append(S(porte_939()))
    # 3 une seule lampe torche ; tout au bout, la voix
    P.append(S(couloir_noir(.78), garde_lampe("peur", 250, 720, .92, (760, 1040), 180), bulle(640, 420, T("AIDE-MOI…\nS'IL TE PLAÎT", "HILF MIR…\nBITTE"), 62)))
    # 4 le badge : c'est bien Marc, son ami, qui l'a remplacé ce matin
    P.append(S('<rect width="1080" height="1920" fill="#101214"/>', faisceau(-100, 1900, 540, 900, 420), badge(540, 900, 1.6),
               f'<text x="540" y="1440" font-family="{ARIAL}" font-size="64" font-weight="900" fill="#e8e4d8" text-anchor="middle">{T("SERVICE 06H00", "DIENST 06:00")}</text>'))
    # 5 toujours la même phrase, exactement pareille
    P.append(S(couloir_noir(.8), bulle(540, 420, T("AIDE-MOI…", "HILF MIR…"), 74), bulle(540, 780, T("AIDE-MOI…", "HILF MIR…"), 74),
               bulle(540, 1140, T("AIDE-MOI…", "HILF MIR…"), 74), garde_lampe("fixe", 700, 1300, .5, None)))
    # 6 vingt mètres : long couloir, la voix se rapproche
    P.append(S(couloir_noir(.7), garde_lampe("inquiet", 80, 1000, .72, (560, 1160), 160), bulle(560, 700, T("AIDE-MOI…", "HILF MIR…"), 60)))
    # 7 dix mètres : odeur sucrée, brume rouge qui flotte
    P.append(S(couloir_noir(.7), brumes(.8, 800), garde_lampe("degout", 180, 760, .95, (760, 1100), 200)))
    # 8 ANIMÉ cinq mètres : la lampe découvre quelque chose de rouge… à quatre pattes
    def decouvre(k):
        o = couloir_noir(.84) + brumes(.5, 900)
        cx, cy, rr = ((330, 1560, 150), (300, 1430, 230), (420, 1300, 330), (560, 1200, 560))[k]
        o += g(scp939(k=1, sombre=True, halo=False), 400, 1110, .72) + noir(.45)
        o += faisceau(-40, 1950, cx, cy, rr * .8)
        o += (f'<defs><clipPath id="lum{k}"><ellipse cx="{cx}" cy="{cy}" rx="{rr}" ry="{rr * .8:.0f}"/></clipPath></defs>'
              f'<g clip-path="url(#lum{k})">{g(scp939(k=1, halo=False), 400, 1110, .72)}</g>')
        return S(o)
    P.append([decouvre(0), decouvre(1), decouvre(2), decouvre(3)])
    # 9 « Ça, c'est SCP-939 » : portrait en pied, éclairé d'en haut
    P.append(S('<rect width="1080" height="1920" fill="#0e0a0b"/>', taches(10, 0, 0, W, H, "#000", .4),
               '<polygon points="470,0 610,0 1000,1920 80,1920" fill="url(#lampe)"/>',
               g(scp939(k=0, ouv=12), 400, 1000, .74)))
    # 10 fiche : 2,2 mètres, 250 kilos, peau rouge translucide, pas d'yeux
    P.append(S('<rect width="1080" height="1920" fill="#14100f"/>', taches(10, 0, 0, W, H, "#000", .4),
               g(scp939(k=0), 330, 1060, .6),
               '<path d="M980 900 L980 1345" stroke="#e8c21a" stroke-width="8"/><path d="M950 900 h60 M950 1345 h60" stroke="#e8c21a" stroke-width="8"/>',
               f'<text x="1010" y="860" font-family="{ARIAL}" font-size="80" font-weight="900" fill="#e8c21a" text-anchor="end">2,2 M</text>',
               f'<text x="540" y="1640" font-family="{ARIAL}" font-size="110" font-weight="900" fill="#fff" text-anchor="middle">250 KG</text>',
               g(bulle(0, 0, T("0 ŒIL", "0 AUGEN"), 70, (1, 1), trem=False), 560, 700)))
    # 11 ANIMÉ : la gueule s'ouvre, dents longues comme des doigts ; ils chassent en meute
    def gueule(k):
        if k < 3:
            return S('<rect width="1080" height="1920" fill="#0c0808"/>', '<ellipse cx="540" cy="900" rx="600" ry="700" fill="url(#halo9)" opacity=".4"/>',
                     g(grosplan939((0, 25, 50)[k]), 300, 820, 1.9))
        return S('<rect width="1080" height="1920" fill="#070505"/>', brumes(.5, 900),
                 g(scp939(k=2, sombre=True, halo=False), 300, 700, .45), g(scp939(k=0, sombre=True, halo=False, cote=-1), 820, 900, .5),
                 g(scp939(k=3, ouv=30), 520, 1300, .62))
    P.append([gueule(0), gueule(1), gueule(2), gueule(3)])
    # 12 le pire : comment il trouve ces voix (gros plan du garde, la voix dans le noir)
    P.append(S(couloir_noir(.85), g(garde("inquiet"), 640, 820, 2.0),
               bulle(280, 420, T("AIDE-MOI…", "HILF MIR…"), 64, (1, 1))))
    # 13 chaque victime : il garde sa voix pour attirer la suivante
    def mini(qui):
        t_ = {"g": garde("calme"), "s": scientifique("fixe"), "p": prisonnier("calme")}[qui]
        return g(f'<circle cx="0" cy="0" r="170" fill="#e8e4d8" stroke="#141010" stroke-width="12"/>'
                 f'<g clip-path="url(#rond{qui})"><defs><clipPath id="rond{qui}"><circle cx="0" cy="0" r="160"/></clipPath></defs>{g(t_, 0, 20, 1.15)}</g>', 0, 0, 1)
    ondes = "".join(f'<path d="M{790 + i * 44} {1330 - i * 20} q40 -60 0 -120" stroke="#f4efe2" stroke-width="10" fill="none" opacity="{.9 - i * .2:.1f}" stroke-linecap="round"/>' for i in range(4))
    P.append(S('<rect width="1080" height="1920" fill="#0c0909"/>', taches(10, 0, 0, W, H, "#000", .4),
               g(mini("g"), 200, 400, .9), g(mini("s"), 540, 330, .9), g(mini("p"), 880, 400, .9),
               '<path d="M200 560 Q420 900 790 1290 M540 490 Q640 860 790 1290 M880 560 Q860 900 790 1290" stroke="#f4efe2" stroke-width="10" fill="none" stroke-dasharray="26 18" opacity=".8"/>',
               g(scp939(k=0, ouv=35), 360, 1350, .68), ondes))
    # 14 il recrache des bouts de phrases sans les comprendre
    P.append(S('<rect width="1080" height="1920" fill="#0b0707"/>', '<ellipse cx="400" cy="1200" rx="600" ry="600" fill="url(#halo9)" opacity=".35"/>',
               g(grosplan939(30), 180, 1300, 1.25),
               bulle(700, 380, T("AI… AIDE", "HIL… HILF"), 64, (-1, 1)), bulle(330, 680, T("…MOI", "…MIR"), 60, (1, 1)),
               bulle(780, 880, T("J'AR… RIVE", "ICH KOM…"), 58, (-1, 1))))
    # 15 ANIMÉ : la brume rouge, c'est son souffle : l'AMN-C227 (elle efface la mémoire)
    def souffle(k):
        o = couloir_noir(.7)
        if k == 2:
            o += g(garde("fixe"), 900, 1060, .45)
        o += g(scp939(k=0, ouv=26, halo=False, tete_y=20), 290, 1250, .55)
        o += "".join(brume(720 + i * 110, 1330 - i * 150, 170 + k * 110, 150 + k * 90, .95) for i in range(k + 2))
        o += f'<text x="540" y="380" font-family="{ARIAL}" font-size="110" font-weight="900" fill="#ff4a40" text-anchor="middle">AMN-C227</text>'
        return S(o)
    P.append([souffle(0), souffle(1), souffle(2)])
    # 16 pourquoi personne ne se méfie ? (scientifiques devant l'écran, sa silhouette rouge)
    P.append(S('<rect width="1080" height="1920" fill="#101514"/>',
               '<rect x="60" y="300" width="960" height="900" fill="#1f3a33" stroke="#141010" stroke-width="16"/>',
               g(scientifique("inquiet"), 260, 620, .7), g(scientifique("fixe"), 540, 560, .75), g(scientifique("inquiet"), 820, 640, .7),
               '<rect x="60" y="300" width="960" height="900" fill="#7fffd0" opacity=".10"/>'
               '<rect x="0" y="1200" width="1080" height="720" fill="#151a19"/>'
               '<rect x="260" y="1270" width="560" height="400" fill="#2a0a0a" stroke="#141010" stroke-width="12"/>',
               g(scp939(k=0, halo=False), 470, 1460, .36),
               '<rect x="260" y="1270" width="560" height="400" fill="#ff5040" opacity=".12"/>',
               f'<text x="540" y="1770" font-family="{ARIAL}" font-weight="900" font-size="70" text-anchor="middle" fill="#ff6a5a">SCP-939</text>'))
    # 17 la brume fait oublier qu'on a déjà entendu la voix… et que son ami est mort
    P.append(S(couloir_noir(.7), brumes(1, 900), g(garde("fixe"), 540, 1100, 1.6),
               g('<ellipse cx="0" cy="0" rx="330" ry="230" fill="#f4efe2" stroke="#141010" stroke-width="10"/>'
                 '<circle cx="-250" cy="270" r="34" fill="#f4efe2" stroke="#141010" stroke-width="8"/><circle cx="-300" cy="340" r="20" fill="#f4efe2" stroke="#141010" stroke-width="7"/>'
                 + badge(0, 0, .95, efface=.72), 600, 400), brumes(.5, 700)))
    # 18 il ne se souvient plus pourquoi il a peur : il baisse sa lampe, calme ; derrière, la chose rouge
    P.append(S(couloir_noir(.72), g(scp939(k=1, tete_y=40, sombre=True, halo=False), 560, 940, .55), brumes(1, 1000),
               faisceau(560, 1220, 640, 1820, 160), g(garde("calme", lampe=True), 260, 820, 1.0, 12)))
    # 19 caméra 7 : le dernier garde envoyé dans ce couloir
    P.append(S(couloir_noir(.5), garde_lampe("inquiet", 470, 900, .5, (620, 1500), 150)))
    # 20 caméra 7 : il appelle à l'aide ; une voix lui répond « Je suis là, j'arrive »
    P.append(S(couloir_noir(.5), g(garde("peur", recule=True), 500, 960, .5), lampe_sol(560, 1500, 160),
               bulle(560, 300, T("JE SUIS LÀ,\nJ'ARRIVE !", "ICH BIN DA,\nICH KOMME!"), 62), bulle(300, 760, T("À L'AIDE !", "HILFE!"), 60, (1, 1))))
    P.append(None)                                            # 21 NOIR
    # 22 l'image revient : le couloir est vide, la lampe par terre… et sa voix continue d'appeler
    P.append(S(couloir_noir(.55), faisceau(560, 1500, 900, 1900, 200), lampe_sol(560, 1500, 60),
               bulle(540, 560, T("À L'AIDE !", "HILFE!"), 90), '<ellipse cx="540" cy="1000" rx="90" ry="40" fill="#ff3020" opacity=".0"/>'))
    # 23 retour dans le couloir : deux mètres, la gueule dans la brume… une 2e voix l'appelle par son prénom
    P.append(S(couloir_noir(.7), brumes(.8, 800), g(grosplan939(20, -1), 1010, 820, 1.15),
               g(garde("rouge"), 360, 1020, 2.0), bulle(300, 330, "THOMAS…", 68, (1, 1))))
    # 24 fin : ta chambre la nuit… la porte entrouverte, une voix familière dans le noir
    P.append(S(chambre(), '<rect x="700" y="500" width="300" height="820" fill="#05060a" stroke="#05070b" stroke-width="12"/>',
               '<path d="M700 500 L820 540 L820 1290 L700 1320 Z" fill="#2a3040" stroke="#05070b" stroke-width="8"/>',
               g('<g transform="scale(-1,1)">' + tete939(8).replace(R9_L, "#7a1a1e").replace(R9_C, "#6a1418").replace(R9_O, "#300608").replace(R9, "#5a0e12") + '</g>', 900, 1000, .62),
               bulle(700, 300, T("VIENS VOIR…", "KOMM MAL…"), 70, (1, 1)),
               '<rect width="1080" height="1920" fill="#0a1420" opacity=".15"/>'))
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
