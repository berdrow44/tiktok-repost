"""Façades de bâtiments (vue de face, dessinées en code) + tenues par métier.
Une façade = 900 x 1100 px, sol en bas. Le texte (enseignes) est ajouté ensuite avec Pillow (polices fournies)."""
import random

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


def _fenetre(x, y, w=110, h=120, volets=None):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#9fd3f2" stroke="{OUT}" stroke-width="4"/>'
    s += f'<path d="M{x + w / 2},{y} L{x + w / 2},{y + h} M{x},{y + h / 2} L{x + w},{y + h / 2}" stroke="#f4f1ea" stroke-width="6"/>'
    s += f'<rect x="{x - 8}" y="{y + h}" width="{w + 16}" height="16" fill="#f4f1ea" stroke="{OUT}" stroke-width="3"/>'
    if volets:
        for vx in (x - 40, x + w + 4):
            s += f'<rect x="{vx}" y="{y}" width="36" height="{h}" {_st(volets, 3)}/>'
    return s


def _jardiniere(x, y, w, rnd):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="30" fill="#7a4a2a" stroke="{OUT}" stroke-width="3"/>'
    for i in range(int(w / 26)):
        s += f'<circle cx="{x + 13 + i * 26}" cy="{y - 4}" r="12" fill="{rnd.choice(["#e94b4b", "#f2b632", "#b05ad9", "#ff8fb1"])}" stroke="{OUT}" stroke-width="2"/>'
    return s


def _auvent(y, c1, c2="#f4f1ea", x0=80, x1=820):
    n = 8
    w = (x1 - x0) / n
    s = ""
    for i in range(n):
        s += f'<path d="M{x0 + i * w},{y} L{x0 + (i + 1) * w},{y} L{x0 + (i + 1) * w + 6},{y + 110} Q{x0 + (i + .5) * w},{y + 140} {x0 + i * w - 6},{y + 110} Z" fill="{c1 if i % 2 == 0 else c2}" stroke="{OUT}" stroke-width="3"/>'
    return s


def boutique(p, rnd):
    mur, c1 = p.get("mur", "#f3d9a4"), p.get("couleur", "#d62f2f")
    s = f'<rect x="60" y="180" width="780" height="920" {_st(mur)}/>'
    s += f'<path d="M30,190 L450,20 L870,190 Z" {_st(p.get("toit", "#c0392b"))}/>'
    s += _fenetre(140, 250, volets=p.get("volets", "#3b8fe0")) + _fenetre(650, 250, volets=p.get("volets", "#3b8fe0"))
    s += _jardiniere(130, 410, 130, rnd) + _jardiniere(640, 410, 130, rnd)
    s += f'<rect x="80" y="470" width="740" height="110" rx="10" {_st(c1)}/>'  # bandeau d'enseigne (texte ajouté ensuite)
    s += _auvent(590, c1)
    s += f'<rect x="110" y="760" width="420" height="300" fill="#bfe3f5" stroke="{OUT}" stroke-width="5"/>'  # vitrine
    s += f'<rect x="110" y="1000" width="420" height="60" fill="{_sh(mur, .8)}"/>'
    s += f'<rect x="600" y="760" width="190" height="340" fill="{p.get("porte", "#2f6bd0")}" stroke="{OUT}" stroke-width="5"/><circle cx="765" cy="940" r="10" fill="#f2d24a"/>'
    s += p.get("_vitrine", "")
    return s


def caserne(p, rnd):
    s = f'<rect x="40" y="200" width="820" height="900" {_st("#d8282b")}/>'
    s += f'<path d="M20,210 L880,210 L860,150 L40,150 Z" {_st("#2a3a6b")}/>'
    s += f'<rect x="80" y="260" width="740" height="110" rx="10" {_st("#ffffff")}/>'
    for x in (90, 480):
        s += f'<rect x="{x}" y="470" width="330" height="630" fill="#e9e6df" stroke="{OUT}" stroke-width="5"/>'
        for k in range(1, 8):
            s += f'<line x1="{x}" y1="{470 + k * 80}" x2="{x + 330}" y2="{470 + k * 80}" stroke="#b8b3a8" stroke-width="4"/>'
    s += '<circle cx="450" cy="420" r="34" fill="#f2d24a" stroke="#2b2622" stroke-width="4"/>'
    return s


def hopital(p, rnd):
    s = f'<rect x="60" y="120" width="780" height="980" {_st("#f4f6f8")}/>'
    s += f'<rect x="80" y="160" width="740" height="110" rx="10" {_st("#2f8fd0")}/>'
    for y in (330, 560):
        for x in (130, 380, 630):
            s += _fenetre(x, y, 140, 140)
    s += f'<rect x="350" y="800" width="200" height="300" fill="#9fd3f2" stroke="{OUT}" stroke-width="5"/>'
    s += f'<rect x="420" y="40" width="60" height="170" fill="#e53935" stroke="{OUT}" stroke-width="4"/><rect x="365" y="95" width="170" height="60" fill="#e53935" stroke="{OUT}" stroke-width="4"/>'
    return s


def ecole(p, rnd):
    s = f'<rect x="40" y="260" width="820" height="840" {_st("#f6e7c8")}/>'
    s += f'<path d="M10,270 L450,60 L890,270 Z" {_st("#4a6fb3")}/><circle cx="450" cy="190" r="50" fill="#fff" stroke="{OUT}" stroke-width="4"/><path d="M450,190 L450,160 M450,190 L475,200" stroke="{OUT}" stroke-width="5"/>'
    s += f'<rect x="80" y="310" width="740" height="110" rx="10" {_st("#3fb37f")}/>'
    for x in (100, 330, 600):
        s += _fenetre(x, 480, 150, 150)
    s += f'<rect x="370" y="790" width="160" height="310" fill="#c0392b" stroke="{OUT}" stroke-width="5"/>'
    return s


def ferme(p, rnd):
    s = f'<path d="M80,1100 L80,420 L450,200 L820,420 L820,1100 Z" {_st("#b8322f")}/>'
    s += f'<path d="M50,430 L450,180 L850,430" fill="none" stroke="#f4f1ea" stroke-width="18"/>'
    s += f'<rect x="150" y="470" width="600" height="110" rx="10" {_st("#f4f1ea")}/>'
    s += f'<rect x="300" y="700" width="300" height="400" fill="#7a2420" stroke="#f4f1ea" stroke-width="10"/><path d="M300,700 L600,1100 M600,700 L300,1100" stroke="#f4f1ea" stroke-width="10"/>'
    return s


def chateau(p, rnd):
    c = p.get("mur", "#c9d4f2")
    s = f'<rect x="200" y="420" width="500" height="680" {_st(c)}/>'
    for x in (60, 640):
        s += f'<rect x="{x}" y="300" width="200" height="800" {_st(_sh(c, .9))}/><path d="M{x - 20},300 L{x + 100},80 L{x + 220},300 Z" {_st(p.get("toit", "#7d5aa6"))}/>'
    for x in range(200, 700, 60):
        s += f'<rect x="{x}" y="380" width="40" height="40" {_st(c, 3)}/>'
    s += f'<rect x="230" y="470" width="440" height="100" rx="10" {_st(p.get("couleur", "#7d5aa6"))}/>'
    s += f'<path d="M370,1100 L370,820 Q450,740 530,820 L530,1100 Z" fill="#4a3a2a" stroke="{OUT}" stroke-width="5"/>'
    return s


def immeuble(p, rnd):
    c = p.get("mur", "#d9d6cc")
    s = f'<rect x="120" y="40" width="660" height="1060" {_st(c)}/>'
    s += f'<rect x="140" y="70" width="620" height="100" rx="10" {_st(p.get("couleur", "#3b8fe0"))}/>'
    for y in range(210, 900, 150):
        for x in (170, 360, 550):
            s += _fenetre(x, y, 120, 100)
    s += f'<rect x="370" y="900" width="160" height="200" fill="#9fd3f2" stroke="{OUT}" stroke-width="5"/>'
    return s


def stade(p, rnd):
    s = f'<rect x="0" y="500" width="900" height="600" fill="#5fb346" stroke="{OUT}" stroke-width="4"/>'
    s += '<rect x="80" y="560" width="740" height="480" fill="none" stroke="#fff" stroke-width="8"/><line x1="450" y1="560" x2="450" y2="1040" stroke="#fff" stroke-width="8"/><circle cx="450" cy="800" r="80" fill="none" stroke="#fff" stroke-width="8"/>'
    s += f'<rect x="60" y="300" width="780" height="110" rx="10" {_st(p.get("couleur", "#2f6bd0"))}/>'
    s += '<rect x="60" y="410" width="12" height="100" fill="#3b3b44"/><rect x="828" y="410" width="12" height="100" fill="#3b3b44"/>'
    return s


TYPES = {"boutique": boutique, "caserne": caserne, "hopital": hopital, "ecole": ecole, "ferme": ferme,
         "chateau": chateau, "immeuble": immeuble, "stade": stade}

# tenues par métier (chapeau, haut, tablier...)
TENUES = {
    "boulanger": dict(chapeau="toque", haut="#f4f1ea", tablier="#e8d9b8"),
    "patissier": dict(chapeau="toque", haut="#f4f1ea", tablier="#ffb3c7"),
    "cuisinier": dict(chapeau="toque", haut="#f4f1ea", tablier="#d9d9d9"),
    "pizzaiolo": dict(chapeau="toque", haut="#f4f1ea", tablier="#3fb37f"),
    "pompier": dict(chapeau="casque_pompier", haut="#1d2333", bas="#1d2333", bandes=True),
    "policier": dict(chapeau="casquette", couleur_chapeau="#1f2a55", haut="#2f4a8a", bas="#1f2a55"),
    "medecin": dict(haut="#f4f6f8", veste=False, tablier="#f4f6f8"),
    "fermier": dict(chapeau="casquette", couleur_chapeau="#c0392b", haut="#3b6fb3", bas="#3b6fb3"),
    "sportif": dict(haut="#d62f2f", bas="#f4f1ea"),
    "roi": dict(haut="#7d5aa6", veste=True),
    "mecanicien": dict(chapeau="casquette", couleur_chapeau="#e67e22", haut="#2c3e50", bas="#2c3e50"),
    "fleuriste": dict(haut="#ff8fb1", tablier="#3fb37f"),
    "professeur": dict(haut="#6b4a2f", veste=True),
}

PEAUX = ["#f2c9a0", "#e8b68f", "#d9a47c", "#a8714f", "#6e4630"]
CHEVEUX = ["#2b1d14", "#5a3a22", "#c9a06a", "#1d1410", "#8a4a2a", "#d9d0c0", "#e5b94e"]


def habitant(pseudo, metier):
    """Personnage (réglages du pantin en blocs) déterminé par le pseudo, habillé selon le métier."""
    rnd = random.Random(pseudo)
    p = dict(peau=rnd.choice(PEAUX), cheveux=rnd.choice(CHEVEUX), coiffure=rnd.choice(["court", "court", "long"]),
             haut=rnd.choice(["#3b8fe0", "#e94b4b", "#3fb37f", "#b05ad9", "#ff8a3d", "#2c3e50"]),
             bas=rnd.choice(["#1f2740", "#3a3530", "#2c3e50", "#5a4a3a"]))
    if rnd.random() < .25:
        p["barbe"] = p["cheveux"]
    m = "".join(ch for ch in (metier or "").lower() if ch.isalpha())
    m = m.replace("é", "e").replace("è", "e").replace("ç", "c")
    for k, v in TENUES.items():  # boulangère -> boulanger, pompière -> pompier...
        if m.startswith(k[:6]):
            p.update(v)
            break
    return p


def facade_svg(type_, p, seed=1):
    rnd = random.Random(seed)
    body = TYPES.get(type_, boutique)(p, rnd)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 1100" width="900" height="1100">{body}</svg>'


# position (x, y, largeur, hauteur) du bandeau d'enseigne dans chaque façade, pour y écrire le texte
BANDEAU = {"boutique": (80, 470, 740, 110), "caserne": (80, 260, 740, 110), "hopital": (80, 160, 740, 110),
           "ecole": (80, 310, 740, 110), "ferme": (150, 470, 600, 110), "chateau": (230, 470, 440, 100),
           "immeuble": (140, 70, 620, 100), "stade": (60, 300, 780, 110)}
COULEUR_TEXTE = {"caserne": "#d8282b", "ferme": "#b8322f"}
