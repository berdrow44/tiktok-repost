"""Décors des Shorts « Roues horreur ». Champ JSON : "decor": "port" | "neige" | "foret" | "maison" | "cimetiere" | "fondation" (cellule SCP).
Le sol commence à CS.QUAI (les personnages sont posés à TP) ; le fond est fixe (cache), les particules sont animées."""
import math, random, functools
from PIL import Image, ImageDraw
import combat_scenes as CS

W, H, SOL = CS.W, CS.H, CS.QUAI
DECORS = ("port", "neige", "foret", "maison", "cimetiere", "fondation")


def _svg(b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{b}</svg>'


def _ciel(haut, bas, etoiles=60, lune=True, seed=1):
    r = random.Random(seed)
    s = (f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{haut}"/><stop offset="1" stop-color="{bas}"/></linearGradient>'
         f'<radialGradient id="l"><stop offset="0" stop-color="#fff6d8"/><stop offset=".3" stop-color="#ffe9a8" stop-opacity=".3"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#g)"/>')
    s += "".join(f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, 800)}" r="{r.choice([1.5, 2])}" fill="#fff" opacity="{r.uniform(.2, .8):.2f}"/>' for _ in range(etoiles))
    if lune:
        s += '<circle cx="820" cy="300" r="200" fill="url(#l)"/><circle cx="820" cy="300" r="70" fill="#f2efe0"/>'
    return s


def _sapin(x, y, h, c, neige=False):
    s, w = "", h * .45
    for i in range(4):
        yy, ww = y - h + i * h * .22, w * (.4 + i * .2)
        s += f'<path d="M{x},{yy} L{x + ww},{yy + h * .32} L{x - ww},{yy + h * .32} Z" fill="{c}"/>'
        if neige:
            s += f'<path d="M{x},{yy} L{x + ww * .55},{yy + h * .17} L{x - ww * .55},{yy + h * .17} Z" fill="#dfe8f2" opacity=".85"/>'
    return s + f'<rect x="{x - 10}" y="{y - h * .1}" width="20" height="{h * .12}" fill="#1a120c"/>'


def _arbre_mort(x, y, h, c, r):
    s = f'<path d="M{x - 14},{y} L{x - 6},{y - h} L{x + 6},{y - h} L{x + 14},{y} Z" fill="{c}"/>'
    for i in range(5):
        yy = y - h * (.45 + i * .11)
        d = r.choice([-1, 1])
        s += f'<path d="M{x},{yy} L{x + d * r.randint(60, 140)},{yy - r.randint(40, 110)}" stroke="{c}" stroke-width="{10 - i}" stroke-linecap="round"/>'
    return s


@functools.lru_cache(maxsize=8)
def fond(nom):
    if nom == "port" or nom not in DECORS:
        w = CS.ciel().copy()
        w.alpha_composite(CS.mer())
        CS.mettre(w, CS.bateau(), 700, CS.MER - 110)
        w.alpha_composite(CS.quai())
        dr = ImageDraw.Draw(w)
        dr.rectangle([960, 840, 975, SOL + 10], fill=(18, 18, 22))
        return w
    r = random.Random(11)
    if nom == "neige":
        s = _ciel("#0a1024", "#3a4a6e", 70, True, 2)
        s += f'<path d="M0,{SOL - 260} Q270,{SOL - 420} 540,{SOL - 280} T1080,{SOL - 300} L1080,{SOL} L0,{SOL} Z" fill="#8a9cbc"/>'
        for x in range(-40, W + 60, 70):
            s += _sapin(x + r.randint(-20, 20), SOL - 120 + r.randint(-30, 30), r.randint(240, 380), "#0e1a24", True)
        # chalet avec fenêtre allumée
        s += (f'<rect x="640" y="{SOL - 300}" width="340" height="250" fill="#3a2418" stroke="#05060c" stroke-width="6"/>'
              f'<path d="M610,{SOL - 290} L810,{SOL - 470} L1010,{SOL - 290} Z" fill="#2a1a12" stroke="#05060c" stroke-width="6"/>'
              f'<path d="M620,{SOL - 300} L810,{SOL - 465} L1000,{SOL - 300} L980,{SOL - 315} L810,{SOL - 440} L640,{SOL - 315} Z" fill="#eef3fa"/>'
              f'<rect x="690" y="{SOL - 230}" width="90" height="80" fill="#ffc861" stroke="#05060c" stroke-width="5"/>'
              f'<path d="M735,{SOL - 230} L735,{SOL - 150} M690,{SOL - 190} L780,{SOL - 190}" stroke="#05060c" stroke-width="5"/>'
              f'<rect x="850" y="{SOL - 190}" width="80" height="140" fill="#1c100a" stroke="#05060c" stroke-width="5"/>')
        s += f'<rect x="0" y="{SOL - 60}" width="{W}" height="{H - SOL + 60}" fill="#d6e0ec"/>'
        s += f'<path d="M0,{SOL - 60} Q300,{SOL - 90} 600,{SOL - 55} T1080,{SOL - 70} L1080,{SOL - 40} L0,{SOL - 40} Z" fill="#f2f6fb"/>'
        for _ in range(25):   # traces de pas
            x, y = r.randint(0, W), r.randint(SOL, H)
            s += f'<ellipse cx="{x}" cy="{y}" rx="14" ry="7" fill="#a9b8cc"/>'
    elif nom == "foret":
        s = _ciel("#050a08", "#1c2a22", 20, True, 3)
        for x in range(-60, W + 80, 55):
            s += _arbre_mort(x + r.randint(-20, 20), SOL - 40, r.randint(500, 800), "#0c1410", r)
        for x in range(-30, W + 40, 90):
            s += _arbre_mort(x + r.randint(-30, 30), SOL + 10, r.randint(700, 1000), "#050806", r)
        s += f'<rect x="0" y="{SOL - 20}" width="{W}" height="{H - SOL + 20}" fill="#1e1a12"/>'
        for _ in range(60):
            x, y = r.randint(0, W), r.randint(SOL, H)
            s += f'<ellipse cx="{x}" cy="{y}" rx="{r.randint(15, 40)}" ry="6" fill="#2c2618"/>'
    elif nom == "maison":
        s = f'<rect width="{W}" height="{H}" fill="#2a1e1c"/>'
        for x in range(0, W, 90):   # papier peint
            s += f'<rect x="{x}" y="0" width="45" height="{SOL}" fill="#33241f"/>'
        s += (f'<rect x="120" y="{SOL - 600}" width="300" height="360" fill="#0c1022" stroke="#140c08" stroke-width="22"/>'
              f'<circle cx="320" cy="{SOL - 500}" r="40" fill="#e8e4cf"/>'
              f'<path d="M270,{SOL - 600} L270,{SOL - 240} M120,{SOL - 420} L420,{SOL - 420}" stroke="#140c08" stroke-width="14"/>'
              f'<rect x="650" y="{SOL - 620}" width="250" height="600" fill="#1a0f0a" stroke="#0a0604" stroke-width="10"/>'
              f'<rect x="650" y="{SOL - 620}" width="70" height="600" fill="#000"/>'
              f'<circle cx="870" cy="{SOL - 320}" r="12" fill="#b08a3a"/>'
              f'<rect x="470" y="{SOL - 780}" width="120" height="150" fill="#3c2a1a" stroke="#120a06" stroke-width="8" transform="rotate(-6 530 {SOL - 700})"/>'
              f'<rect x="0" y="{SOL - 40}" width="{W}" height="40" fill="#160e0a"/>'
              f'<rect x="0" y="{SOL}" width="{W}" height="{H - SOL}" fill="#3a2414"/>')
        for y in range(SOL + 50, H, 60):
            s += f'<path d="M0,{y} L{W},{y}" stroke="#24160c" stroke-width="4"/>'
        s += f'<ellipse cx="300" cy="{SOL + 300}" rx="90" ry="25" fill="#4a0808" opacity=".8"/>'
    elif nom == "fondation":   # cellule de confinement de la Fondation SCP (béton, porte blindée, alarme)
        s = f'<rect width="{W}" height="{H}" fill="#2c3230"/>'
        for x in range(0, W, 180):   # dalles de béton
            for y in range(0, SOL, 140):
                s += f'<rect x="{x + 4}" y="{y + 4}" width="172" height="132" fill="#343b38" stroke="#262b29" stroke-width="4"/>'
        for _ in range(14):           # traînées rouge-brun au mur
            x = r.randint(40, W - 40)
            s += f'<path d="M{x},{SOL - r.randint(200, 700)} q{r.randint(-8, 8)},60 0,{r.randint(80, 220)}" stroke="#4a1a10" stroke-width="{r.randint(6, 14)}" opacity=".55"/>'
        # porte blindée avec bandes de danger
        s += (f'<rect x="560" y="{SOL - 700}" width="420" height="700" fill="#4a4e52" stroke="#0c0e10" stroke-width="12"/>'
              f'<rect x="600" y="{SOL - 650}" width="340" height="600" fill="#3a3e42" stroke="#0c0e10" stroke-width="6"/>'
              f'<path d="M770,{SOL - 650} L770,{SOL - 50}" stroke="#0c0e10" stroke-width="10"/>')
        for i in range(9):
            s += f'<path d="M{560 + i * 50},{SOL - 760} l40,0 l-30,50 l-40,0 Z" fill="{"#e8c21a" if i % 2 else "#111"}"/>'
        s += (f'<rect x="560" y="{SOL - 760}" width="420" height="50" fill="none" stroke="#0c0e10" stroke-width="6"/>'
              f'<text x="770" y="{SOL - 400}" font-family="Arial Black,Arial" font-weight="900" font-size="62" fill="#d8d2c0" text-anchor="middle" opacity=".85">SCP</text>'
              f'<text x="770" y="{SOL - 330}" font-family="Arial Black,Arial" font-weight="900" font-size="38" fill="#e8c21a" text-anchor="middle">DANGER</text>'
              # vitre d'observation + logo
              f'<rect x="90" y="{SOL - 640}" width="340" height="200" fill="#0a1418" stroke="#0c0e10" stroke-width="14"/>'
              f'<path d="M110,{SOL - 620} L200,{SOL - 460}" stroke="#2a4a52" stroke-width="6" opacity=".6"/>'
              f'<circle cx="260" cy="{SOL - 300}" r="70" fill="none" stroke="#d8d2c0" stroke-width="10" opacity=".7"/>'
              f'<circle cx="260" cy="{SOL - 300}" r="28" fill="#d8d2c0" opacity=".7"/>'
              f'<text x="260" y="{SOL - 190}" font-family="Arial Black,Arial" font-weight="900" font-size="34" fill="#d8d2c0" text-anchor="middle" opacity=".7">SITE-19</text>'
              # néons
              f'<rect x="200" y="40" width="260" height="22" rx="10" fill="#e8f0e0"/><rect x="640" y="40" width="260" height="22" rx="10" fill="#e8f0e0"/>'
              # sol béton
              f'<rect x="0" y="{SOL - 30}" width="{W}" height="30" fill="#1c201e"/>'
              f'<rect x="0" y="{SOL}" width="{W}" height="{H - SOL}" fill="#3e4240"/>')
        for y in range(SOL + 80, H, 130):
            s += f'<path d="M0,{y} L{W},{y}" stroke="#2e3230" stroke-width="5"/>'
        s += (f'<ellipse cx="540" cy="{SOL + 340}" rx="70" ry="22" fill="#1a1c1a" stroke="#101210" stroke-width="5"/>'
              f'<ellipse cx="300" cy="{SOL + 220}" rx="110" ry="28" fill="#4a1a10" opacity=".6"/>')
    else:  # cimetiere
        s = _ciel("#0a0812", "#2e2440", 50, True, 4)
        s += (f'<path d="M560,{SOL - 120} L560,{SOL - 520} L640,{SOL - 600} L720,{SOL - 520} L720,{SOL - 120} Z" fill="#120e18"/>'
              f'<path d="M640,{SOL - 600} L640,{SOL - 690} M610,{SOL - 660} L670,{SOL - 660}" stroke="#120e18" stroke-width="12"/>')
        s += f'<rect x="0" y="{SOL - 120}" width="{W}" height="{H - SOL + 120}" fill="#1a1c16"/>'
        for x in range(-20, W + 40, 40):  # grille
            s += f'<path d="M{x},{SOL - 120} L{x},{SOL - 260}" stroke="#08080a" stroke-width="7"/><path d="M{x - 8},{SOL - 255} L{x},{SOL - 275} L{x + 8},{SOL - 255}" fill="#08080a"/>'
        s += f'<path d="M0,{SOL - 230} L{W},{SOL - 230}" stroke="#08080a" stroke-width="7"/>'
        for x, y, k in ((80, SOL - 40, 1.0), (330, SOL - 70, .8), (760, SOL - 60, .85), (980, SOL - 30, 1.0), (200, SOL + 260, 1.3), (900, SOL + 300, 1.3)):
            w_, h_ = 110 * k, 150 * k
            s += (f'<path d="M{x - w_ / 2},{y} L{x - w_ / 2},{y - h_ + w_ / 2} A{w_ / 2},{w_ / 2} 0 0 1 {x + w_ / 2},{y - h_ + w_ / 2} L{x + w_ / 2},{y} Z" '
                  f'fill="#5a5c60" stroke="#05060c" stroke-width="5" transform="rotate({r.randint(-8, 8)} {x} {y})"/>'
                  f'<path d="M{x},{y - h_ + 30 * k} L{x},{y - h_ + 80 * k} M{x - 20 * k},{y - h_ + 48 * k} L{x + 20 * k},{y - h_ + 48 * k}" stroke="#2a2c30" stroke-width="{6 * k}"/>')
    return CS._png(_svg(s))


def lumiere(nom):
    """y a-t-il un lampadaire (port) ? (les autres décors ont leur propre source de lumière dessinée)."""
    return nom in ("port",) or nom not in DECORS


def anime(w, nom, t):
    """parties animées du décor."""
    if nom == "port" or nom not in DECORS:
        CS.vagues(w, t, .2)
    elif nom == "neige":
        dr = ImageDraw.Draw(w)
        r = random.Random(9)
        for _ in range(170):
            v, sz = r.uniform(80, 220), r.uniform(2.5, 7)
            x = (r.uniform(0, W) + math.sin(t * 1.5 + r.random() * 6) * 30 + t * 40) % W
            y = (r.uniform(0, H) + t * v) % H
            dr.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(240, 245, 255, 210))
    elif nom == "maison":
        if int(t * 7) % 23 == 0:   # l'ampoule grésille
            ImageDraw.Draw(w).rectangle([0, 0, W, H], fill=(0, 0, 0, 120))
    elif nom == "fondation":   # gyrophare d'alarme rouge qui balaie + néon qui clignote
        a = (math.sin(t * 5) + 1) / 2
        lay = Image.new("RGBA", (W, H), (200, 0, 0, int(70 * a)))
        w.alpha_composite(lay)
        dr = ImageDraw.Draw(w)
        dr.ellipse([1000, 60, 1060, 120], fill=(255, 40, 30, int(120 + 135 * a)))
        if int(t * 6) % 17 == 0:
            dr.rectangle([0, 0, W, H], fill=(0, 0, 0, 110))
    elif nom in ("foret", "cimetiere"):
        dr = ImageDraw.Draw(w)
        r = random.Random(7)
        for _ in range(14):   # lucioles / feux follets
            x = (r.uniform(0, W) + math.sin(t + r.random() * 6) * 40) % W
            y = r.uniform(SOL - 500, SOL + 300) + math.cos(t * 1.3 + r.random() * 6) * 30
            a = int(120 + 120 * math.sin(t * 3 + r.random() * 6))
            dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(170, 255, 190, max(0, a)) if nom == "foret" else (150, 200, 255, max(0, a)))
