"""Monstres, alliés et armes dessinés en code (SVG), chacun dans une boîte 400 x 400.
Chaque entrée : nom affiché, couleur de fond de carte, fonction de dessin, phrase de voix."""
OUT = "#1e1a17"


def st(fill, w=7):
    return f'fill="{fill}" stroke="{OUT}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


def yeux(x1, x2, y, r=16, iris="#1d1b1a", blanc="#fff", fache=False):
    s = ""
    for x in (x1, x2):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" {st(blanc, 5)}/><circle cx="{x + 3}" cy="{y + 2}" r="{r * .5}" fill="{iris}"/>'
    if fache:
        s += f'<path d="M{x1 - r - 6},{y - r - 14} L{x1 + r},{y - r + 2} M{x2 + r + 6},{y - r - 14} L{x2 - r},{y - r + 2}" stroke="{OUT}" stroke-width="10" stroke-linecap="round"/>'
    return s


def crocs(x0, x1, y, n=5, h=26, bas=False):
    w = (x1 - x0) / n
    s = ""
    for i in range(n):
        a = x0 + i * w
        s += f'<path d="M{a:.0f},{y} L{a + w / 2:.0f},{y + (-h if bas else h)} L{a + w:.0f},{y} Z" {st("#fffbea", 4)}/>'
    return s


# ------------------------------------------------------------------ monstres
def loup_garou():
    return (f'<path d="M95,150 L70,40 L150,105 Z" {st("#5b4a3f")}/><path d="M305,150 L330,40 L250,105 Z" {st("#5b4a3f")}/>'
            f'<path d="M80,170 Q80,80 200,80 Q320,80 320,170 L340,250 Q300,330 200,350 Q100,330 60,250 Z" {st("#6d5a4c")}/>'
            f'<path d="M140,215 Q200,195 260,215 L250,300 Q200,330 150,300 Z" {st("#b59a80")}/>'
            f'<ellipse cx="200" cy="222" rx="30" ry="18" fill="{OUT}"/>'
            + yeux(140, 260, 175, 18, "#1d1b1a", "#ffd21f", True)
            + f'<path d="M150,280 Q200,320 250,280 L240,300 Q200,330 160,300 Z" fill="#7a1f1f" stroke="{OUT}" stroke-width="5"/>'
            + crocs(155, 245, 282, 4, 22))


def zombie():
    return (f'<rect x="85" y="70" width="230" height="270" rx="30" {st("#7fae62")}/>'
            f'<path d="M85,120 Q140,60 200,90 Q250,55 315,110 L315,70 Q200,30 85,70 Z" {st("#3f3a2e")}/>'
            f'<circle cx="150" cy="190" r="30" {st("#fffbea", 5)}/><circle cx="155" cy="195" r="8" fill="#8a1c1c"/>'
            f'<circle cx="255" cy="195" r="20" {st("#fffbea", 5)}/><circle cx="258" cy="198" r="6" fill="#1d1b1a"/>'
            f'<path d="M140,280 L260,270 L255,300 L145,310 Z" fill="#3a1414" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M160,280 L165,298 M190,277 L192,300 M220,274 L222,298 M245,272 L246,293" stroke="#fffbea" stroke-width="7"/>'
            f'<path d="M95,240 L125,250 M100,260 L120,240 M112,262 L108,236" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M280,120 L300,150 L285,175" stroke="#8a1c1c" stroke-width="6" fill="none"/>')


def vampire():
    return (f'<path d="M40,360 L80,230 L200,300 L320,230 L360,360 Z" {st("#8a1020")}/>'
            f'<path d="M120,250 L200,330 L280,250 L280,360 L120,360 Z" {st("#1d1b1a")}/>'
            f'<path d="M110,170 Q110,70 200,70 Q290,70 290,170 L280,240 Q200,310 120,240 Z" {st("#e8e3f0")}/>'
            f'<path d="M100,170 Q95,60 200,55 Q305,60 300,170 L280,120 L200,150 L120,120 Z" {st("#1d1b1a")}/>'
            + yeux(160, 240, 180, 15, "#c4001a", "#fff", True)
            + f'<path d="M165,245 Q200,265 235,245" stroke="{OUT}" stroke-width="6" fill="none"/>'
            + f'<path d="M175,248 L182,275 L189,252 Z M211,252 L218,275 L225,248 Z" {st("#fff", 4)}/>')


def requin():
    return (f'<rect x="0" y="290" width="400" height="110" fill="#2a6fb5"/>'
            f'<path d="M30,300 Q120,60 260,70 Q360,80 380,300 Z" {st("#7d93a6")}/>'
            f'<path d="M90,300 Q170,210 300,225 Q350,240 365,300 Z" {st("#e8eef2")}/>'
            f'<path d="M150,250 Q240,190 340,250 Q250,320 150,250 Z" fill="#5a1418" stroke="{OUT}" stroke-width="6"/>'
            + crocs(165, 330, 236, 7, 24) + crocs(175, 320, 268, 6, 22, True)
            + yeux(230, 230, 150, 13, "#1d1b1a", "#1d1b1a")
            + f'<path d="M0,300 Q50,280 100,300 T200,300 T300,300 T400,300 L400,320 L0,320 Z" fill="#cfe8ff"/>')


def araignee():
    s = ""
    for i, (a, b) in enumerate([(-1, 60), (-1, 130), (-1, 200), (-1, 260), (1, 60), (1, 130), (1, 200), (1, 260)]):
        x0 = 200 + a * 70
        s += f'<path d="M{x0},{b + 90} L{200 + a * 150},{b + 20} L{200 + a * 190},{b + 120}" stroke="{OUT}" stroke-width="22" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        s += f'<path d="M{x0},{b + 90} L{200 + a * 150},{b + 20} L{200 + a * 190},{b + 120}" stroke="#3a2a3a" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<ellipse cx="200" cy="230" rx="110" ry="100" {st("#2e2230")}/><ellipse cx="200" cy="230" rx="50" ry="40" fill="#7a1f3a" opacity=".7"/>'
    s += f'<ellipse cx="200" cy="130" rx="75" ry="60" {st("#3a2a3a")}/>'
    for x, y, r in ((170, 125, 13), (230, 125, 13), (150, 100, 8), (250, 100, 8), (185, 95, 7), (215, 95, 7)):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ff2a2a"/><circle cx="{x + 3}" cy="{y - 3}" r="{r * .3}" fill="#fff"/>'
    s += f'<path d="M180,175 L172,200 M220,175 L228,200" stroke="#fffbea" stroke-width="8" stroke-linecap="round"/>'
    return s


def momie():
    s = f'<rect x="95" y="60" width="210" height="290" rx="60" {st("#d9ceb2")}/>'
    for y, a in ((100, -8), (135, 6), (230, 5), (265, -6), (300, 7), (330, -5)):
        s += f'<path d="M95,{y} L305,{y + a}" stroke="#a8997a" stroke-width="6"/>'
    s += f'<rect x="100" y="160" width="200" height="56" fill="#1d1b1a"/>'
    s += f'<circle cx="160" cy="188" r="14" fill="#7dff6a"/><circle cx="240" cy="188" r="14" fill="#7dff6a"/>'
    s += f'<path d="M290,280 Q330,300 320,350" stroke="#d9ceb2" stroke-width="22" fill="none" stroke-linecap="round"/>'
    return s


def clown():
    s = ""
    for cx, cy in ((90, 140), (75, 200), (100, 90), (310, 140), (325, 200), (300, 90)):
        s += f'<circle cx="{cx}" cy="{cy}" r="45" {st("#e8381c")}/>'
    s += f'<ellipse cx="200" cy="200" rx="120" ry="140" {st("#f7f4ee")}/>'
    s += f'<path d="M135,140 L160,180 L185,140 Z M215,140 L240,180 L265,140 Z" fill="#2a59c9"/>'
    s += yeux(160, 240, 165, 14, "#1d1b1a", "#fffbea", True)
    s += f'<circle cx="200" cy="225" r="26" {st("#e8381c")}/>'
    s += f'<path d="M110,250 Q200,360 290,250 Q200,300 110,250 Z" fill="#b8001f" stroke="{OUT}" stroke-width="6"/>'
    s += crocs(140, 260, 272, 6, 18)
    return s


def fantome():
    return (f'<path d="M90,360 L90,170 Q90,60 200,60 Q310,60 310,170 L310,360 L275,325 L240,360 L200,325 L160,360 L125,325 Z" {st("#f3f1fa")}/>'
            f'<ellipse cx="160" cy="170" rx="24" ry="38" fill="#1d1b1a"/><ellipse cx="240" cy="170" rx="24" ry="38" fill="#1d1b1a"/>'
            f'<ellipse cx="200" cy="260" rx="26" ry="38" fill="#1d1b1a"/>'
            f'<path d="M110,120 Q140,80 175,78" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".8"/>')


def alien():
    return (f'<path d="M200,40 Q330,40 330,170 Q330,280 200,360 Q70,280 70,170 Q70,40 200,40 Z" {st("#8fe06a")}/>'
            f'<path d="M100,170 Q120,120 185,175 Q160,250 110,215 Z" fill="#111" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M300,170 Q280,120 215,175 Q240,250 290,215 Z" fill="#111" stroke="{OUT}" stroke-width="5"/>'
            f'<circle cx="135" cy="170" r="10" fill="#fff"/><circle cx="265" cy="170" r="10" fill="#fff"/>'
            f'<path d="M180,300 Q200,310 220,300" stroke="{OUT}" stroke-width="6" fill="none"/>'
            f'<path d="M200,40 L200,5 M200,5 m-12,0 a12,12 0 1,0 24,0 a12,12 0 1,0 -24,0" stroke="{OUT}" stroke-width="6" fill="#ff5ad1"/>')


def yeti():
    s = f'<path d="M60,250 Q40,120 120,80 Q200,30 280,80 Q360,120 340,250 Q330,340 200,365 Q70,340 60,250 Z" {st("#f2f5fa")}/>'
    for x, y in ((90, 120), (150, 70), (250, 70), (310, 120), (70, 220), (330, 220)):
        s += f'<path d="M{x},{y} l-18,-14 M{x},{y} l14,-20" stroke="#c9d3e0" stroke-width="7" stroke-linecap="round"/>'
    s += f'<path d="M120,160 Q200,120 280,160 L270,300 Q200,330 130,300 Z" {st("#7aa7d9")}/>'
    s += yeux(165, 235, 185, 15, "#1d1b1a", "#fff", True)
    s += f'<path d="M150,240 Q200,225 250,240 L240,300 Q200,320 160,300 Z" fill="#5a1418" stroke="{OUT}" stroke-width="5"/>'
    s += crocs(155, 245, 242, 5, 20) + crocs(165, 235, 302, 3, 18, True)
    return s


# ------------------------------------------------------------------ alliés
def _tete(peau="#f2c9a0", ch="#3a2a20"):
    return (f'<rect x="100" y="90" width="200" height="230" rx="30" {st(peau)}/>'
            f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#4a6fd0")}/>')


def mamie():
    return (f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#9b5fc0")}/>'
            f'<circle cx="200" cy="60" r="45" {st("#e4e4ea")}/>'
            f'<rect x="100" y="90" width="200" height="230" rx="30" {st("#f2c9a0")}/>'
            f'<path d="M92,190 L92,120 Q92,82 130,82 L270,82 Q308,82 308,120 L308,190 L285,190 L285,130 L115,130 L115,190 Z" {st("#e4e4ea")}/>'
            f'<circle cx="160" cy="200" r="26" fill="#fff" fill-opacity=".5" stroke="{OUT}" stroke-width="6"/><circle cx="240" cy="200" r="26" fill="#fff" fill-opacity=".5" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M186,200 L214,200" stroke="{OUT}" stroke-width="6"/>'
            f'<circle cx="162" cy="202" r="8" fill="{OUT}"/><circle cx="242" cy="202" r="8" fill="{OUT}"/>'
            f'<path d="M165,265 Q200,290 235,265" stroke="{OUT}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<circle cx="135" cy="250" r="14" fill="#f08a8a" opacity=".6"/><circle cx="265" cy="250" r="14" fill="#f08a8a" opacity=".6"/>')


def chien():
    return (f'<path d="M80,110 Q40,200 90,260 L130,150 Z" {st("#8a5a33")}/><path d="M320,110 Q360,200 310,260 L270,150 Z" {st("#8a5a33")}/>'
            f'<path d="M110,150 Q110,70 200,70 Q290,70 290,150 L295,260 Q200,340 105,260 Z" {st("#d9a066")}/>'
            f'<ellipse cx="200" cy="255" rx="70" ry="55" {st("#f3dcc0", 5)}/>'
            + yeux(160, 240, 175, 15)
            + f'<ellipse cx="200" cy="225" rx="24" ry="16" fill="{OUT}"/>'
            f'<path d="M200,240 L200,262 M175,262 Q200,282 225,262" stroke="{OUT}" stroke-width="6" fill="none"/>'
            f'<path d="M190,272 Q200,310 215,275 Z" fill="#ff7a8a" stroke="{OUT}" stroke-width="4"/>')


def pompier():
    return (_tete() + f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#1d2333")}/>'
            f'<rect x="62" y="340" width="276" height="16" fill="#f2d24a"/>'
            f'<path d="M70,150 Q70,30 200,30 Q330,30 330,150 L360,165 L40,165 Z" {st("#d8282b")}/>'
            f'<rect x="178" y="48" width="44" height="80" rx="6" {st("#f2d24a", 4)}/>'
            + yeux(160, 240, 215, 14)
            + f'<path d="M165,270 Q200,292 235,270" stroke="{OUT}" stroke-width="7" fill="none" stroke-linecap="round"/>')


def ninja():
    return (f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#1d1d24")}/>'
            f'<rect x="100" y="70" width="200" height="250" rx="40" {st("#24242c")}/>'
            f'<rect x="105" y="165" width="190" height="62" rx="20" {st("#f2c9a0", 5)}/>'
            f'<path d="M95,140 L305,140 L305,165 L95,165 Z" fill="#c4001a"/><path d="M300,150 Q350,140 370,180 M300,155 Q340,170 345,210" stroke="#c4001a" stroke-width="12" fill="none" stroke-linecap="round"/>'
            + yeux(160, 240, 196, 13, "#1d1b1a", "#fff", True))


def prof_sport():
    return (_tete("#e8b68f") + f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#1f8a4c")}/>'
            f'<path d="M140,300 L200,360 L260,300" stroke="#fff" stroke-width="10" fill="none"/>'
            f'<path d="M92,170 L92,110 Q92,82 125,82 L275,82 Q308,82 308,110 L308,170 L285,170 L285,125 L115,125 L115,170 Z" {st("#3a2a20")}/>'
            f'<rect x="95" y="128" width="210" height="28" fill="#e8381c" stroke="{OUT}" stroke-width="5"/>'
            + yeux(160, 240, 205, 14, "#1d1b1a", "#fff", True)
            + f'<path d="M185,270 L200,280 L215,270" stroke="{OUT}" stroke-width="6" fill="none"/>'
            f'<rect x="200" y="270" width="60" height="26" rx="8" {st("#c9ced6", 4)}/><path d="M255,295 Q280,330 240,345" stroke="{OUT}" stroke-width="4" fill="none"/>')


def bebe():
    return (f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#9fd3f2")}/>'
            f'<circle cx="200" cy="190" r="130" {st("#f5d1b0")}/>'
            f'<path d="M200,60 Q230,40 220,90" stroke="{OUT}" stroke-width="6" fill="none"/>'
            + yeux(150, 250, 180, 22)
            + f'<circle cx="200" cy="270" r="30" {st("#ff9ec2", 5)}/><rect x="170" y="260" width="60" height="20" rx="8" {st("#7ad0ff", 4)}/>'
            f'<circle cx="120" cy="235" r="16" fill="#f08a8a" opacity=".6"/><circle cx="280" cy="235" r="16" fill="#f08a8a" opacity=".6"/>')


def chat():
    return (f'<path d="M95,170 L90,50 L180,110 Z" {st("#e88a2f")}/><path d="M305,170 L310,50 L220,110 Z" {st("#e88a2f")}/>'
            f'<ellipse cx="200" cy="215" rx="130" ry="120" {st("#f0a24a")}/>'
            f'<path d="M150,110 L160,150 M200,100 L200,145 M250,110 L240,150" stroke="#c46a1a" stroke-width="10" stroke-linecap="round"/>'
            + yeux(150, 250, 200, 22, "#1d1b1a", "#bff06a", True)
            + f'<path d="M188,250 L212,250 L200,262 Z" fill="#ff7a8a" stroke="{OUT}" stroke-width="4"/>'
            f'<path d="M200,262 Q185,285 165,275 M200,262 Q215,285 235,275" stroke="{OUT}" stroke-width="5" fill="none"/>'
            f'<path d="M110,250 L40,240 M110,265 L45,280 M290,250 L360,240 M290,265 L355,280" stroke="{OUT}" stroke-width="4"/>')


def chevalier():
    return (f'<rect x="60" y="300" width="280" height="100" rx="30" {st("#9aa5b5")}/>'
            f'<path d="M100,330 L100,140 Q100,60 200,60 Q300,60 300,140 L300,330 Z" {st("#b8c2cf")}/>'
            f'<path d="M200,40 Q240,10 280,30 Q240,40 215,70 Z" fill="#c4001a" stroke="{OUT}" stroke-width="5"/>'
            f'<rect x="125" y="170" width="150" height="26" rx="8" fill="#1d1b1a"/>'
            f'<path d="M140,225 L260,225 M140,250 L260,250 M140,275 L260,275" stroke="#1d1b1a" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M200,70 L200,330" stroke="#8792a3" stroke-width="8"/>')


# ------------------------------------------------------------------ armes
def tong():
    return (f'<g transform="rotate(-25 200 200)"><path d="M140,40 Q200,20 260,40 Q300,180 270,340 Q200,380 130,340 Q100,180 140,40 Z" {st("#ff5aa5")}/>'
            f'<path d="M150,60 Q200,45 250,60 Q280,180 255,320 Q200,345 145,320 Q120,180 150,60 Z" fill="#ffc2dd"/>'
            f'<path d="M200,95 L150,170 M200,95 L255,165" stroke="#2a59c9" stroke-width="16" stroke-linecap="round"/><circle cx="200" cy="95" r="12" fill="#2a59c9"/></g>')


def poele():
    return (f'<rect x="230" y="185" width="170" height="40" rx="18" transform="rotate(-30 230 205)" {st("#3a2a20")}/>'
            f'<circle cx="160" cy="230" r="125" {st("#3b3f47")}/><circle cx="160" cy="230" r="95" fill="#2a2d33"/>'
            f'<path d="M100,180 Q130,150 170,150" stroke="#6a707a" stroke-width="10" fill="none" stroke-linecap="round"/>')


def lampe():
    return (f'<path d="M210,170 L400,40 L400,300 Z" fill="#fff6a8" opacity=".75"/>'
            f'<rect x="40" y="165" width="150" height="70" rx="14" {st("#2f3a4a")}/>'
            f'<path d="M190,150 L240,130 L240,270 L190,250 Z" {st("#4a5a70")}/><ellipse cx="240" cy="200" rx="14" ry="70" fill="#fffbd0" stroke="{OUT}" stroke-width="5"/>'
            f'<rect x="90" y="155" width="30" height="16" rx="5" fill="#e8381c" stroke="{OUT}" stroke-width="4"/>')


def sabre():
    return (f'<g transform="rotate(-40 200 200)"><path d="M190,20 Q215,60 210,300 L190,300 Q195,60 190,20 Z" {st("#dfe6ee", 5)}/>'
            f'<rect x="160" y="295" width="80" height="20" rx="8" {st("#c9a24a", 5)}/><rect x="185" y="315" width="30" height="80" rx="8" {st("#1d1d24")}/>'
            f'<path d="M188,330 L212,345 M188,350 L212,365 M188,370 L212,385" stroke="#c4001a" stroke-width="5"/></g>')


def batte():
    return (f'<g transform="rotate(35 200 200)"><path d="M170,30 Q200,15 230,30 L222,300 L178,300 Z" {st("#d9a066")}/>'
            f'<rect x="178" y="300" width="44" height="80" rx="10" {st("#1d1d24")}/><ellipse cx="200" cy="385" rx="32" ry="12" {st("#1d1d24")}/>'
            f'<path d="M190,60 L195,250" stroke="#b98048" stroke-width="6"/></g>')


def parapluie():
    return (f'<path d="M40,200 Q200,0 360,200 Q320,170 280,200 Q240,170 200,200 Q160,170 120,200 Q80,170 40,200 Z" {st("#2a59c9")}/>'
            f'<path d="M200,50 L120,200 M200,50 L280,200" stroke="#1d3f99" stroke-width="5"/>'
            f'<path d="M200,200 L200,330 Q200,370 240,370 Q270,370 270,340" stroke="{OUT}" stroke-width="14" fill="none" stroke-linecap="round"/>'
            f'<path d="M200,200 L200,330 Q200,370 240,370 Q270,370 270,340" stroke="#7a4a2a" stroke-width="7" fill="none" stroke-linecap="round"/>')


def baguette():
    s = f'<g transform="rotate(-35 200 200)"><rect x="160" y="10" width="80" height="380" rx="40" {st("#e0a54a")}/>'
    for y in (70, 140, 210, 280):
        s += f'<path d="M180,{y} Q200,{y - 25} 222,{y + 5}" stroke="#a8692a" stroke-width="9" fill="none" stroke-linecap="round"/>'
    return s + '</g>'


def lance_flammes():
    return (f'<path d="M240,150 Q330,90 395,150 Q350,170 395,200 Q330,250 240,230 Z" fill="#ff8a1a" stroke="#c4001a" stroke-width="6"/>'
            f'<path d="M240,170 Q300,140 340,175 Q300,210 240,210 Z" fill="#ffe14a"/>'
            f'<rect x="40" y="160" width="210" height="60" rx="14" {st("#556070")}/><rect x="60" y="220" width="40" height="80" rx="10" {st("#3a2a20")}/>'
            f'<rect x="120" y="215" width="70" height="110" rx="20" {st("#c4001a")}/><circle cx="155" cy="250" r="12" fill="#f2d24a"/>')


MONSTRES = {
    "loup_garou": ("LOUP-GAROU", "#3a2350", loup_garou, "Le loup-garou ! Deux mètres de muscles, et il court plus vite que toi."),
    "zombie": ("ZOMBIE", "#2d4a2a", zombie, "Un zombie. Il est lent, mais il ne s'arrête jamais. Jamais."),
    "vampire": ("VAMPIRE", "#4a0f1a", vampire, "Un vampire. Il voit dans le noir, et il a soif."),
    "requin": ("REQUIN GÉANT", "#0f3a5a", requin, "Un requin géant ! Il sent une goutte de sang à un kilomètre."),
    "araignee": ("ARAIGNÉE GÉANTE", "#3a1f2a", araignee, "Une araignée géante. Huit pattes, huit yeux, et elle t'a déjà vu."),
    "momie": ("MOMIE", "#5a4520", momie, "Une momie. Trois mille ans qu'elle attend de sortir."),
    "clown": ("CLOWN TUEUR", "#5a0f2a", clown, "Un clown tueur. Il rigole, mais c'est pas pour toi qu'il rigole."),
    "fantome": ("FANTÔME", "#1f2a4a", fantome, "Un fantôme. Il traverse les murs. Te cacher ne sert à rien."),
    "alien": ("ALIEN", "#14402a", alien, "Un alien. Il vient de très loin, et il a faim."),
    "yeti": ("YÉTI", "#1f3a5a", yeti, "Le yéti ! Trois cents kilos de poils et de rage."),
}
ALLIES = {
    "mamie": ("TA GRAND-MÈRE", "#5a2a6a", mamie, "Ta grand-mère. Bon… elle a déjà survécu à pire."),
    "chien": ("UN CHIEN", "#6a4a20", chien, "Un chien ! Fidèle, courageux… et il a peur du noir."),
    "pompier": ("UN POMPIER", "#6a1515", pompier, "Un pompier ! Enfin un vrai héros."),
    "ninja": ("UN NINJA", "#1d1d24", ninja, "Un ninja. Silencieux, rapide, mortel."),
    "prof_sport": ("TON PROF DE SPORT", "#1f5a33", prof_sport, "Ton prof de sport. Il va surtout te faire courir."),
    "bebe": ("UN BÉBÉ", "#2a5a7a", bebe, "Un bébé. Oui. Un bébé."),
    "chat": ("UN CHAT", "#7a4a15", chat, "Un chat. Il t'aide… s'il en a envie."),
    "chevalier": ("UN CHEVALIER", "#3a4250", chevalier, "Un chevalier en armure ! Ça, c'est du renfort."),
}
ARMES = {
    "tong": ("UNE TONG", "#7a1f4a", tong, "Une tong. Une seule."),
    "poele": ("UNE POÊLE", "#3a3f47", poele, "Une poêle. Classique, mais efficace."),
    "lampe": ("UNE LAMPE TORCHE", "#2a3a5a", lampe, "Une lampe torche. Au moins, tu le verras arriver."),
    "sabre": ("UN SABRE", "#4a1a1a", sabre, "Un sabre ! Là, on commence à parler."),
    "batte": ("UNE BATTE", "#5a3a1a", batte, "Une batte de baseball. Vise bien."),
    "parapluie": ("UN PARAPLUIE", "#1a3a7a", parapluie, "Un parapluie. Bonne chance."),
    "baguette": ("UNE BAGUETTE", "#7a5a1a", baguette, "Une baguette de pain. Bien cuite, au moins."),
    "lance_flammes": ("UN LANCE-FLAMMES", "#7a2a0a", lance_flammes, "Un lance-flammes ! Là, ça devient sérieux."),
}


def svg(fn, taille=400):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="{taille}" height="{taille}">{fn()}</svg>'


import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from monstres import MONSTRES  # monstres détaillés + monstres de films

