"""Icônes 400x400 des créatures d'horreur (code SVG) + listes des 2 roues horreur."""
import math
from monstres import rg, lg, rangee, O, MONSTRES
import heros as HR


def shin_godzilla():
    s = "<defs>" + rg("sg", "#7a3a30", "#1a0806", ".4", ".3") + "</defs>"
    s += f'<path d="M0,400 L0,250 Q40,120 150,90 Q260,60 340,110 Q400,150 400,200 L400,400 Z" fill="url(#sg)" stroke="{O}" stroke-width="8"/>'
    for i in range(9):   # fissures rouges qui brillent
        x = 30 + i * 42
        s += f'<path d="M{x},{390 - i * 8} l14,-40 l-10,-30 l18,-36" stroke="#ff3a1a" stroke-width="5" fill="none" opacity=".85"/>'
    s += f'<path d="M210,190 Q300,170 400,200 L400,250 Q300,240 210,225 Z" fill="#2a0a08" stroke="{O}" stroke-width="6"/>'
    s += rangee(220, 395, 196, 12, 30) + rangee(220, 395, 236, 12, 24, True)
    s += f'<circle cx="250" cy="140" r="12" fill="#f4f0e0" stroke="{O}" stroke-width="4"/><circle cx="250" cy="140" r="3" fill="{O}"/>'
    for x, h in ((40, 60), (90, 90), (140, 70)):
        s += f'<path d="M{x},{140 - h * .3} l20,-{h} l20,{h}" fill="#3a1410" stroke="{O}" stroke-width="5"/>'
    return s


def pyramid_head():
    s = "<defs>" + lg("ph", "#8a7a5a", "#3a3020") + "</defs>"
    s += f'<path d="M30,400 Q50,290 200,280 Q350,290 370,400 Z" fill="#5a4a38" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M200,20 L370,300 L30,300 Z" fill="url(#ph)" stroke="{O}" stroke-width="9"/>'
    s += f'<path d="M200,20 L200,300 M120,150 L280,150" stroke="#2a2418" stroke-width="5"/>'
    s += f'<path d="M40,290 Q20,360 60,400 M90,300 L80,360" stroke="#7a1a12" stroke-width="10" fill="none"/>'
    return s


def samara():
    s = f'<path d="M20,400 Q40,300 200,290 Q360,300 380,400 Z" fill="#e8e6dc" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M80,40 Q200,0 320,40 L360,400 L40,400 Z" fill="#0c0a0a" stroke="{O}" stroke-width="7"/>'
    for x in range(90, 320, 26):
        s += f'<path d="M{x},60 Q{x + 10},220 {x - 4},380" stroke="#2a2626" stroke-width="5" fill="none"/>'
    s += f'<path d="M180,190 Q200,170 218,190 Q200,230 180,190 Z" fill="#e8e6dc"/><circle cx="199" cy="192" r="7" fill="{O}"/>'
    s += f'<path d="M150,330 L170,250 M240,250 L255,330" stroke="#bcb6aa" stroke-width="14" stroke-linecap="round"/>'
    return s


def demogorgon():
    s = "<defs>" + rg("dg", "#6a5a5a", "#2a1e1e", ".45", ".4") + "</defs>"
    s += f'<path d="M80,400 Q100,300 200,290 Q300,300 320,400 Z" fill="url(#dg)" stroke="{O}" stroke-width="7"/>'
    for i in range(5):
        a = -90 - 70 + i * 35
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        a1, a2 = math.radians(a - 16), math.radians(a + 16)
        s += (f'<path d="M200,200 L{200 + 175 * math.cos(a1):.0f},{200 + 175 * math.sin(a1):.0f} Q{200 + 200 * c:.0f},{200 + 200 * s_:.0f} {200 + 175 * math.cos(a2):.0f},{200 + 175 * math.sin(a2):.0f} Z" fill="#c25a4a" stroke="{O}" stroke-width="6"/>')
    s += f'<circle cx="200" cy="200" r="70" fill="#3a0a0e" stroke="{O}" stroke-width="6"/>'
    for i in range(16):
        a = math.radians(i * 22.5)
        s += f'<path d="M{200 + 70 * math.cos(a):.0f},{200 + 70 * math.sin(a):.0f} L{200 + 46 * math.cos(a + .1):.0f},{200 + 46 * math.sin(a + .1):.0f} L{200 + 70 * math.cos(a + .2):.0f},{200 + 70 * math.sin(a + .2):.0f} Z" fill="#f1ecd8"/>'
    return s


def nonne():
    s = f'<path d="M40,400 Q40,140 200,40 Q360,140 360,400 Z" fill="#0c0c10" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M110,180 Q200,110 290,180 L280,300 Q200,360 120,300 Z" fill="#f2efe6" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M130,190 Q200,150 270,190 L265,290 Q200,340 135,290 Z" fill="#cfc8bc"/>'
    for x in (165, 235):
        s += f'<ellipse cx="{x}" cy="225" rx="24" ry="20" fill="#1a1414"/><circle cx="{x}" cy="227" r="6" fill="#ffd34a"/>'
    s += f'<path d="M160,290 Q200,270 240,290 L232,312 Q200,300 168,312 Z" fill="#3a0a0e" stroke="{O}" stroke-width="4"/>'
    s += rangee(166, 234, 290, 8, 10)
    return s


def wendigo():
    s = "<defs>" + lg("wd", "#e6dfcc", "#9a8e74") + "</defs>"
    for sx in (-1, 1):
        s += f'<path d="M{200 + sx * 60},110 Q{200 + sx * 120},40 {200 + sx * 110},5 M{200 + sx * 100},60 L{200 + sx * 170},40 M{200 + sx * 115},28 L{200 + sx * 150},0" stroke="#5a4a38" stroke-width="12" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M110,120 Q200,70 290,120 L270,290 Q200,360 130,290 Z" fill="url(#wd)" stroke="{O}" stroke-width="8"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="185" rx="26" ry="30" fill="#0a0808"/><circle cx="{x}" cy="190" r="5" fill="#d22"/>'
    s += f'<path d="M188,230 L200,250 L212,230 Z" fill="#0a0808"/>'
    s += f'<path d="M140,280 L260,280 L250,310 L150,310 Z" fill="#1a0808"/>' + rangee(142, 258, 280, 9, 18) + rangee(152, 248, 310, 8, 16, True)
    return s


def michael():
    s = f'<path d="M30,400 Q40,290 200,280 Q360,290 370,400 Z" fill="#2a3a4a" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M100,140 Q100,40 200,36 Q300,40 300,140 L290,260 Q200,330 110,260 Z" fill="#f4f1ea" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M92,150 Q80,40 200,28 Q320,40 308,150 Q290,80 200,74 Q110,80 92,150 Z" fill="#4a3a2a" stroke="{O}" stroke-width="6"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="175" rx="22" ry="14" fill="#0a0a0a"/>'
    s += f'<path d="M180,250 L220,250" stroke="#8a8478" stroke-width="5"/>'
    s += f'<path d="M330,400 L360,150 L380,150 L370,400 Z" fill="#c8ccd4" stroke="{O}" stroke-width="5"/>'
    return s


def leatherface():
    s = f'<path d="M30,400 Q40,290 200,280 Q360,290 370,400 Z" fill="#c8b890" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M150,300 L250,300 L240,400 L160,400 Z" fill="#6a3a2a"/>'
    s += f'<path d="M100,150 Q100,50 200,46 Q300,50 300,150 L290,260 Q200,320 110,260 Z" fill="#d4b48a" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M100,140 L130,200 M300,140 L270,190 M200,60 L200,110 M150,260 L180,240 M250,260 L220,240" stroke="#7a4a2a" stroke-width="6"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="170" rx="18" ry="14" fill="#1a0e0a"/>'
    s += f'<path d="M160,250 Q200,230 240,250 L230,270 Q200,260 170,270 Z" fill="#2a0e0a"/>'
    s += f'<path d="M88,90 Q60,40 110,40 Q150,20 200,30 Q260,20 300,40 Q340,50 312,100 Q290,60 200,60 Q110,60 88,90 Z" fill="#3a2a1a" stroke="{O}" stroke-width="5"/>'
    return s


def ghostface():
    s = f'<path d="M20,400 Q30,140 200,30 Q370,140 380,400 Z" fill="#0c0c10" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M120,140 Q200,60 280,140 Q300,260 250,340 Q200,380 150,340 Q100,260 120,140 Z" fill="#f4f4f6" stroke="{O}" stroke-width="7"/>'
    for sx in (-1, 1):
        s += f'<path d="M{200 + sx * 20},170 Q{200 + sx * 60},120 {200 + sx * 70},200 Q{200 + sx * 50},230 {200 + sx * 20},170 Z" fill="#0a0a0a"/>'
    s += f'<path d="M175,250 Q160,320 200,345 Q240,320 225,250 Q200,235 175,250 Z" fill="#0a0a0a"/>'
    return s


def pinhead():
    s = f'<path d="M30,400 Q40,290 200,280 Q360,290 370,400 Z" fill="#141414" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M110,120 Q110,40 200,36 Q290,40 290,120 L282,260 Q200,330 118,260 Z" fill="#d8d0c8" stroke="{O}" stroke-width="8"/>'
    for i in range(6):
        y = 60 + i * 36
        s += f'<path d="M{114 + (i == 0) * 20},{y} L{286 - (i == 0) * 20},{y}" stroke="#9a8a80" stroke-width="3"/>'
        for x in range(130, 280, 30):
            s += f'<circle cx="{x}" cy="{y}" r="5" fill="#c8ccd4" stroke="{O}" stroke-width="2"/>'
    for i in range(5):
        x = 140 + i * 30
        s += f'<path d="M{x},50 L{x},280" stroke="#9a8a80" stroke-width="3"/>'
    s += f'<ellipse cx="165" cy="175" rx="14" ry="10" fill="#0a0a0a"/><ellipse cx="235" cy="175" rx="14" ry="10" fill="#0a0a0a"/>'
    return s


def thing():
    s = "<defs>" + rg("th", "#c47a6a", "#4a1a14", ".5", ".5") + "</defs>"
    s += f'<path d="M40,400 Q20,260 90,180 Q60,90 150,80 Q200,30 260,90 Q350,90 330,190 Q390,280 360,400 Z" fill="url(#th)" stroke="{O}" stroke-width="8"/>'
    for x, y, r in ((150, 170, 22), (250, 150, 16), (210, 240, 28), (120, 290, 14), (290, 280, 18)):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f2e8d0" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="{y}" r="{r * .45}" fill="#1a0a0a"/>'
    s += f'<path d="M160,320 Q210,300 260,330 L250,370 Q205,350 165,365 Z" fill="#2a0808" stroke="{O}" stroke-width="5"/>' + rangee(165, 255, 325, 7, 16)
    s += f'<path d="M60,200 Q10,170 20,110 M340,200 Q395,160 380,100 M100,360 Q40,380 30,340" stroke="#7a2a20" stroke-width="10" fill="none" stroke-linecap="round"/>'
    return s


M_ = MONSTRES
TUEURS = {
    "shin_godzilla": ("SHIN GODZILLA", "#2a0a08", shin_godzilla, "", "Shin Godzilla"),
    "xenomorphe": M_["xenomorphe"], "pennywise": M_["pennywise"], "freddy": M_["freddy"], "jason": M_["jason"],
    "chucky": M_["chucky"], "slenderman": M_["slenderman"],
    "wendigo": ("WENDIGO", "#2a2218", wendigo, "", "le Wendigo"),
    "pyramid_head": ("PYRAMID HEAD", "#3a2a18", pyramid_head, "", "Pyramid Head"),
    "samara": ("SAMARA", "#101418", samara, "", "Samara"),
    "demogorgon": ("DÉMOGORGON", "#2a1414", demogorgon, "", "le Démogorgon"),
    "nonne": ("LA NONNE", "#141418", nonne, "", "la Nonne"),
}
SAUVEURS = {
    "predator": M_["predator"][:4] + ("le Predator",), "loup_garou": M_["loup_garou"], "venom": M_["venom"],
    "michael": ("MICHAEL MYERS", "#1a2430", michael, "", "Michael Myers"),
    "leatherface": ("LEATHERFACE", "#3a2a1a", leatherface, "", "Leatherface"),
    "ghostface": ("GHOSTFACE", "#141418", ghostface, "", "Ghostface"),
    "pinhead": ("PINHEAD", "#1a1418", pinhead, "", "Pinhead"),
    "thing": ("THE THING", "#3a1410", thing, "", "The Thing"),
}


# ---------------------------------------------------------------- icônes des 7 nouveaux (tête du pantin + épaules)
import pantins_horreur as _PH


def _icone_de(cle, haut="#1a1a1a", ech=1.45):
    def f():
        s = _PH.SPECS[cle]
        tete = s["tete"](dict(jaw=18))
        ep = f'<path d="M30,400 Q40,300 200,290 Q360,300 370,400 Z" fill="{s.get("haut", s["peau"])}" stroke="{O}" stroke-width="7"/>'
        return ep + f'<g transform="translate(200,{330 if cle != "siren_head" else 360}) scale({ech})">{tete}</g>'
    return f


NOUVEAUX = {
    "scp096": ("SCP-096", "#1a1a20", _icone_de("scp096", ech=1.4), "", "SCP-096"),
    "scp173": ("SCP-173", "#2a2418", _icone_de("scp173", ech=1.55), "", "SCP-173"),
    "scp049": ("SCP-049", "#101418", _icone_de("scp049", ech=1.5), "", "SCP-049"),
    "scp106": ("SCP-106", "#140e0a", _icone_de("scp106", ech=1.55), "", "SCP-106"),
    "skinwalker": ("SKINWALKER", "#1a1410", _icone_de("skinwalker", ech=1.05), "", "le Skinwalker"),
    "siren_head": ("SIREN HEAD", "#14161a", _icone_de("siren_head", ech=1.25), "", "Siren Head"),
    "cartoon_cat": ("CARTOON CAT", "#2a2a2a", _icone_de("cartoon_cat", ech=1.3), "", "Cartoon Cat"),
}
# réserve : la sélection de 12 cases tourne d'un épisode à l'autre
TOUS_TUEURS = {**TUEURS, **NOUVEAUX}


def selection_tueurs(episode, n=12):
    """12 tueurs différents à chaque épisode (rotation régulière dans la réserve)."""
    cles = list(TOUS_TUEURS)
    d = (episode * 5) % len(cles)
    return {k: TOUS_TUEURS[k] for k in (cles[d:] + cles[:d])[:n]}
