"""Pantins articulés des créatures d'horreur : un squelette humanoïde réglable + une tête et des accessoires par créature.
Pose (comme Hulk/Predator) : body, head, jaw(0-30), shF/shB (épaules), elF/elB (coudes), thF/thB (hanches), shinF/shinB (genoux).
Repère : hanche en (0,0), pieds vers y≈+380 * jambes. Regarde vers la gauche (3/4)."""
import math
from pantins_monstres import st, g, dents, O, svg

VB = "-520 -760 1040 1200"


def _membre(L1, L2, w1, w2, c1, c2, a1, a2, bout):
    omb = f'<path d="M{w2 * .2},0 L{w2},0 L{w2 * .9},{L2} L{w2 * .1},{L2} Z" fill="#000" opacity=".35"/>'
    bas = g(0, L1, a2, f'<path d="M{-w2},0 L{w2},0 L{w2 * .9},{L2} L{-w2 * .9},{L2} Z" {st(c2)}/>' + omb + g(0, L2, 0, bout)
            + f'<ellipse cx="0" cy="0" rx="{w2 * 1.25}" ry="{w2 * 1.1}" {st(c2, 5)}/><ellipse cx="{w2 * .3}" cy="0" rx="{w2 * .7}" ry="{w2 * .9}" fill="#000" opacity=".3"/>')
    return g(0, 0, a1, f'<path d="M{-w1},-8 Q0,-20 {w1},-8 L{w2},{L1 + 6} L{-w2},{L1 + 6} Z" {st(c1)}/>' + f'<path d="M{w1 * .2},-8 L{w1},-8 L{w2},{L1} L{w2 * .1},{L1} Z" fill="#000" opacity=".35"/>' + bas)


def humanoide(p, s):
    """s : spec de la créature (dict)."""
    k = s.get("k", 1.0)                # taille globale des membres
    bw = s.get("larg", 1.0)            # carrure
    lb, lj = 150 * k * s.get("bras", 1), 165 * k * s.get("jambes", 1)
    peau, haut, bas_, pied = s["peau"], s.get("haut", s["peau"]), s.get("bas", s.get("haut", s["peau"])), s.get("pied", "#1a1a1a")
    ombre = s.get("ombre", "#141414")
    main = s.get("main") or LONGS_DOIGTS.replace("#d8d2c0", peau)
    main_av = s.get("main_av", main)
    pied_svg = f'<path d="M-30,0 L30,0 L34,40 L-70,46 Q-78,30 -64,20 Z" {st(pied, 5)}/>'
    th = 300 * k * s.get("torse", 1)
    # jambes, bras arrière, torse, jambe/bras avant, tête
    jB = g(30 * bw, 10, 0, _membre(lj, lj, 34 * bw, 28 * bw, ombre if s.get("sombre_arr", True) else bas_, ombre if s.get("sombre_arr", True) else bas_, p.get("thB", 0), p.get("shinB", 0), pied_svg))
    jF = g(-30 * bw, 10, 0, _membre(lj, lj, 36 * bw, 30 * bw, bas_, bas_, p.get("thF", 0), p.get("shinF", 0), pied_svg))
    bB = g(90 * bw, -th + 40, 0, _membre(lb * .85, lb * .85, 28 * bw, 22 * bw, ombre, ombre, p.get("shB", 0), p.get("elB", 0), main))
    bF = g(-90 * bw, -th + 40, 0, _membre(lb * 1.3, lb * 1.25, 30 * bw, 24 * bw, s.get("manche", haut), s.get("avbras", s.get("manche", haut)), p.get("shF", 0), p.get("elF", 0), main_av))
    torse = f'<path d="M{-110 * bw},{-th} Q0,{-th - 30} {110 * bw},{-th} Q{120 * bw},{-th / 2} {80 * bw},20 L{-80 * bw},20 Q{-120 * bw},{-th / 2} {-110 * bw},{-th} Z" {st(haut)}/>'
    torse += s.get("torse_svg", "").replace("TH", str(-th))
    torse += (f'<path d="M{20 * bw},{-th - 10} Q{120 * bw},{-th / 2} {80 * bw},20 L{10 * bw},20 Z" fill="#000" opacity=".38"/>'
              f'<path d="M{-110 * bw},{-th} Q0,{-th - 30} {110 * bw},{-th} L{100 * bw},{-th + 60} Q0,{-th + 30} {-100 * bw},{-th + 60} Z" fill="#fff" opacity=".07"/>')
    if s.get("sang", True):
        torse += "".join(f'<path d="M{x},{y} q8,24 0,{40 + i * 8} q-6,-10 -4,-30 Z" fill="#6a0a0a" opacity=".85"/><circle cx="{x + 4}" cy="{y}" r="{10 - i}" fill="#7a0a0a" opacity=".85"/>' for i, (x, y) in enumerate(((-50 * bw, -th * .6), (30 * bw, -th * .35), (-10 * bw, -th * .8))))
    cou = s.get("cou", 50)
    torse += f'<path d="M-26,{-th + 10} L26,{-th + 10} L18,{-th - cou} L-18,{-th - cou} Z" {st(peau, 5)}/><path d="M4,{-th + 10} L26,{-th + 10} L18,{-th - cou} L6,{-th - cou} Z" fill="#000" opacity=".35"/>'
    tete = g(-10, -th - cou + 10, p.get("head", 0) + s.get("penche", 14), f'<g transform="scale({s.get("tz", 1.2)})">{s["tete"](p)}</g>')
    dos = s.get("dos", "")
    corps = dos + jB + bB + torse + jF + tete + bF + s.get("devant", "")
    sol = f'<ellipse cx="0" cy="{2 * lj + 60}" rx="{150 * bw}" ry="24" fill="#000" opacity=".35"/>'
    return sol + g(0, 0, p.get("body", 0) + s.get("voute", 6), corps)


# ---------------------------------------------------------------- têtes (centre du cou en (0,0), visage vers le haut ~ -150)
def _yeux(x1, x2, y, r, c="#0a0a0a", pup=None):
    s = f'<ellipse cx="{x1}" cy="{y}" rx="{r}" ry="{r * .8}" fill="{c}"/><ellipse cx="{x2}" cy="{y}" rx="{r}" ry="{r * .8}" fill="{c}"/>'
    if pup:
        for x in (x1, x2):
            s += f'<circle cx="{x}" cy="{y}" r="{r * .5}" fill="{pup}" opacity=".35"/><circle cx="{x}" cy="{y}" r="{r * .18}" fill="{pup}"/>'
    else:
        for x in (x1, x2):
            s += f'<circle cx="{x}" cy="{y}" r="{r * .16}" fill="#f4f0e0"/>'
    return s


def _bouche(p, x0, x1, y, coul="#2a0606", n=6):
    o = p.get("jaw", 0) / 30
    x0, x1, n = x0 - 10, x1 + 10, n + 4
    return (f'<path d="M{x0},{y} Q{(x0 + x1) / 2},{y - 6} {x1},{y} L{x1 - 6},{y + 10 + 30 * o} Q{(x0 + x1) / 2},{y + 18 + 34 * o} {x0 + 6},{y + 10 + 30 * o} Z" fill="{coul}" stroke="{O}" stroke-width="4"/>'
            + dents(x0 + 4, x1 - 4, y, n, 12))


def t_xeno(p):
    o = p.get("jaw", 0) / 30
    return (f'<path d="M-60,-40 Q-90,-150 -10,-190 Q120,-230 230,-160 Q250,-120 200,-110 Q80,-110 30,-40 Z" {st("#1d2228")}/>'
            f'<path d="M-30,-160 Q80,-200 200,-150" stroke="#4a5866" stroke-width="8" fill="none"/>'
            + "".join(f'<path d="M{20 + i * 30},-185 Q{30 + i * 30},-150 {22 + i * 30},-120" stroke="#0a0c0e" stroke-width="5" fill="none"/>' for i in range(5))
            + g(-60, -70, 18 * o, f'<path d="M0,0 L-70,-6 L-60,30 L0,26 Z" {st("#1d2228", 5)}/>' + dents(-66, -4, 0, 5, 10))
            + f'<path d="M-70,-60 L-120,-62" stroke="#c8ccd2" stroke-width="{2 + 10 * o}"/>' + (dents(-130, -110, -68, 2, 8) if o > .3 else ""))


def t_pennywise(p):
    return (f'<circle cx="-70" cy="-120" r="50" {st("#e8641a")}/><circle cx="70" cy="-120" r="50" {st("#e8641a")}/>'
            f'<path d="M-60,-60 Q-70,-210 0,-215 Q70,-210 60,-60 Q50,10 0,14 Q-50,10 -60,-60 Z" {st("#f4f2ee")}/>'
            + _yeux(-24, 24, -115, 14, "#f2d24a", "#0a0a0a")
            + f'<path d="M-24,-150 L-30,-90 M24,-150 L30,-90" stroke="#d2141c" stroke-width="6"/>'
            + f'<circle cx="0" cy="-80" r="12" fill="#d2141c"/>'
            + f'<path d="M-50,-40 Q0,-10 50,-40 Q40,-60 30,-30" stroke="#d2141c" stroke-width="8" fill="none"/>' + _bouche(p, -30, 30, -40, "#5a0a0a", 6))


def t_freddy(p):
    return (f'<path d="M-60,-50 Q-62,-180 0,-184 Q62,-180 60,-50 Q50,10 0,12 Q-50,10 -60,-50 Z" {st("#b05a46")}/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#8a3a2a"/>' for x, y, r in ((-30, -70, 10), (30, -140, 8), (40, -60, 12), (-40, -150, 7)))
            + _yeux(-22, 22, -110, 10, "#f0e8d0", "#3a0a0a")
            + f'<path d="M-120,-160 Q0,-200 120,-160 L80,-150 Q0,-175 -80,-150 Z" {st("#5a3a20")}/><path d="M-62,-160 Q-60,-250 0,-252 Q60,-250 62,-160 Z" {st("#6a4428")}/>'
            + _bouche(p, -28, 28, -50))


def t_jason(p):
    s = (f'<path d="M-66,-40 Q-70,-190 0,-196 Q70,-190 66,-40 Q50,20 0,22 Q-50,20 -66,-40 Z" {st("#efece2")}/>'
         + _yeux(-24, 24, -110, 13)
         + f'<path d="M-30,-150 L-18,-130 L-40,-132 Z M30,-150 L18,-130 L40,-132 Z" fill="#c4141c"/>')
    for x, y in ((-20, -60), (0, -50), (20, -60), (-10, -30), (10, -30), (0, -80), (-36, -80), (36, -80)):
        s += f'<circle cx="{x}" cy="{y}" r="5" fill="#2a2a2a"/>'
    return s


def t_chucky(p):
    return (f'<path d="M-62,-50 Q-64,-170 0,-174 Q64,-170 62,-50 Q50,10 0,12 Q-50,10 -62,-50 Z" {st("#f2c49a")}/>'
            f'<path d="M-70,-90 L-60,-180 L-30,-150 L-10,-200 L10,-160 L40,-200 L50,-150 L74,-170 L70,-90 Q50,-170 0,-165 Q-50,-170 -70,-90 Z" {st("#e8641a")}/>'
            + _yeux(-24, 24, -105, 11, "#ffffff", "#2a6ad8")
            + f'<path d="M30,-150 L50,-40" stroke="#5a1a1a" stroke-width="4"/>' + "".join(f'<path d="M{34 + i * 4},{-140 + i * 22} l12,-4" stroke="#5a1a1a" stroke-width="3"/>' for i in range(5))
            + _bouche(p, -26, 26, -48))


def t_slender(p):
    return f'<path d="M-50,-50 Q-56,-230 0,-236 Q56,-230 50,-50 Q40,0 0,4 Q-40,0 -50,-50 Z" {st("#f2f2f4")}/><path d="M-20,-200 Q-30,-140 -20,-80" stroke="#d8d8de" stroke-width="6" fill="none"/>'


def t_wendigo(p):
    s = ""
    for sx in (-1, 1):
        s += f'<path d="M{sx * 30},-170 Q{sx * 80},-260 {sx * 70},-320 M{sx * 66},-240 L{sx * 130},-270 M{sx * 76},-290 L{sx * 110},-330" stroke="#4a3a2a" stroke-width="12" fill="none" stroke-linecap="round"/>'
    return s + (f'<path d="M-56,-60 Q-60,-190 0,-196 Q60,-190 56,-60 L30,0 L-30,0 Z" {st("#e6dfcc")}/>'
                + _yeux(-24, 24, -120, 16, "#0a0808", "#d22") + f'<path d="M-6,-80 L0,-64 L6,-80 Z" fill="#0a0808"/>' + _bouche(p, -32, 32, -40, "#1a0808", 8))


def t_pyramid(p):
    return f'<path d="M0,-330 L150,-20 L-150,-20 Z" {st("#8a7a5a", 8)}/><path d="M0,-330 L0,-20 M-80,-170 L80,-170" stroke="#3a3020" stroke-width="5"/>'


def t_samara(p):
    s = f'<path d="M-70,-60 Q-72,-200 0,-206 Q72,-200 70,-60 L76,120 L-76,120 Z" fill="#0c0a0a" stroke="{O}" stroke-width="6"/>'
    for x in range(-60, 70, 14):
        s += f'<path d="M{x},-190 Q{x + 6},-40 {x - 2},110" stroke="#2a2626" stroke-width="4" fill="none"/>'
    return s + f'<path d="M-14,-110 Q0,-124 14,-110 Q0,-90 -14,-110 Z" fill="#e8e6dc"/><circle cx="0" cy="-109" r="5" fill="#0a0a0a"/>'


def t_demo(p):
    o = .3 + .7 * p.get("jaw", 0) / 30
    s = ""
    for i in range(5):
        a = -90 + (i - 2) * 38
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        a1, a2 = math.radians(a - 15), math.radians(a + 15)
        R = 70 + 90 * o
        s += f'<path d="M0,-90 L{R * math.cos(a1):.0f},{-90 + R * math.sin(a1):.0f} Q{(R + 25) * c:.0f},{-90 + (R + 25) * sn:.0f} {R * math.cos(a2):.0f},{-90 + R * math.sin(a2):.0f} Z" {st("#c25a4a", 5)}/>'
    s += f'<circle cx="0" cy="-90" r="{30 + 20 * o}" fill="#3a0a0e" stroke="{O}" stroke-width="5"/>'
    return s


def t_nonne(p):
    return (f'<path d="M-90,40 Q-90,-200 0,-230 Q90,-200 90,40 Z" {st("#0c0c10")}/>'
            f'<path d="M-50,-60 Q-50,-160 0,-164 Q50,-160 50,-60 Q40,0 0,4 Q-40,0 -50,-60 Z" {st("#e4ded2")}/>'
            + _yeux(-20, 20, -110, 14, "#1a1414", "#ffd34a") + _bouche(p, -22, 22, -50, "#3a0a0e", 6))


def t_predator_masque(p):
    return ""


def t_loup(p):
    o = p.get("jaw", 0) / 30
    return (f'<path d="M-60,-150 L-80,-250 L-20,-190 Z M60,-150 L80,-250 L20,-190 Z" {st("#5a4838")}/>'
            f'<path d="M-66,-60 Q-70,-200 0,-206 Q70,-200 66,-60 L40,0 L-40,0 Z" {st("#6a5848")}/>'
            + g(-10, -80, 0, f'<path d="M-80,-30 L20,-40 L20,10 L-70,10 Z" {st("#7a6858", 5)}/><ellipse cx="-78" cy="-26" rx="12" ry="9" fill="#0a0a0a"/>' + dents(-70, 14, 8, 6, 12))
            + g(-10, -64, 12 * o, f'<path d="M-66,0 L18,0 L14,26 L-60,22 Z" {st("#7a6858", 5)}/>' + dents(-60, 12, 0, 6, -12, True))
            + _yeux(-30, 26, -130, 10, "#ffd34a", "#0a0a0a"))


def t_venom(p):
    o = p.get("jaw", 0) / 30
    s = f'<path d="M-80,-60 Q-84,-220 0,-226 Q84,-220 80,-60 Q60,20 0,26 Q-60,20 -80,-60 Z" {st("#14161f")}/>'
    for sx in (-1, 1):
        s += f'<path d="M{sx * 8},-120 Q{sx * 40},-190 {sx * 78},-160 Q{sx * 74},-110 {sx * 30},-96 Z" fill="#f4f6fb" stroke="{O}" stroke-width="5"/>'
    s += f'<path d="M-64,-60 Q0,-80 64,-60 Q56,{-10 + 40 * o} 0,{0 + 44 * o} Q-56,{-10 + 40 * o} -64,-60 Z" fill="#7a0e1e" stroke="{O}" stroke-width="5"/>'
    s += dents(-60, 60, -64, 10, 20) + dents(-50, 50, -8 + 42 * o, 8, 16, True)
    s += f'<path d="M0,{-20 + 40 * o} Q-20,{40 + 60 * o} -60,{60 + 60 * o}" stroke="#d0283c" stroke-width="14" fill="none" stroke-linecap="round"/>'
    return s


def t_michael(p):
    return (f'<path d="M-60,-50 Q-62,-190 0,-194 Q62,-190 60,-50 Q50,10 0,12 Q-50,10 -60,-50 Z" {st("#f4f1ea")}/>'
            f'<path d="M-66,-90 Q-70,-200 0,-206 Q70,-200 66,-90 Q50,-170 0,-170 Q-50,-170 -66,-90 Z" {st("#4a3a2a")}/>'
            + _yeux(-22, 22, -112, 12) + f'<path d="M-14,-50 L14,-50" stroke="#8a8478" stroke-width="4"/>')


def t_leather(p):
    return (f'<path d="M-62,-50 Q-64,-190 0,-194 Q64,-190 62,-50 Q50,10 0,12 Q-50,10 -62,-50 Z" {st("#d4b48a")}/>'
            f'<path d="M-60,-120 L-40,-90 M60,-130 L40,-96 M0,-190 L0,-160 M-30,-40 L-14,-56 M30,-40 L14,-56" stroke="#7a4a2a" stroke-width="5"/>'
            f'<path d="M-70,-130 Q-60,-210 0,-212 Q60,-210 70,-130 Q50,-180 0,-176 Q-50,-180 -70,-130 Z" {st("#3a2a1a")}/>'
            + _yeux(-22, 22, -110, 10, "#1a0e0a") + _bouche(p, -26, 26, -52, "#2a0e0a", 6))


def t_ghost(p):
    return (f'<path d="M-90,30 Q-96,-210 0,-240 Q96,-210 90,30 Z" {st("#0c0c10")}/>'
            f'<path d="M-50,-90 Q0,-190 50,-90 Q60,-20 30,20 Q0,40 -30,20 Q-60,-20 -50,-90 Z" {st("#f4f4f6", 5)}/>'
            + "".join(f'<path d="M{sx * 8},-110 Q{sx * 34},-150 {sx * 40},-90 Q{sx * 28},-74 {sx * 8},-110 Z" fill="#0a0a0a"/>' for sx in (-1, 1))
            + f'<path d="M-14,-50 Q-22,{0 + p.get("jaw", 0)} 0,{14 + p.get("jaw", 0)} Q22,{0 + p.get("jaw", 0)} 14,-50 Q0,-58 -14,-50 Z" fill="#0a0a0a"/>')


def t_pinhead(p):
    s = f'<path d="M-60,-50 Q-62,-200 0,-204 Q62,-200 60,-50 Q50,10 0,12 Q-50,10 -60,-50 Z" {st("#d8d0c8")}/>'
    for i in range(5):
        y = -180 + i * 30
        s += f'<path d="M-56,{y} L56,{y}" stroke="#9a8a80" stroke-width="3"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#c8ccd4" stroke="{O}" stroke-width="1.5"/>' for x in range(-45, 50, 22))
    return s + _yeux(-22, 22, -100, 10)


def t_thing(p):
    return ""


# ---------------------------------------------------------------- accessoires
GRIFFES = f'<path d="M-22,0 L22,0 Q28,30 14,46 L-16,46 Q-28,30 -22,0 Z" {st("#6a4a2a", 5)}/>' + "".join(f'<path d="M{-16 + i * 10},40 L{-20 + i * 10},130" stroke="#d8dce4" stroke-width="6" stroke-linecap="round"/>' for i in range(4))
MACHETTE = f'<path d="M-22,0 L22,0 Q28,30 14,46 L-16,46 Q-28,30 -22,0 Z" {st("#efe0c8", 5)}/><path d="M-6,30 L-6,60 L-40,240 Q-10,250 10,60 Z" fill="#c8ccd4" stroke="{O}" stroke-width="4"/>'
COUTEAU = f'<path d="M-22,0 L22,0 Q28,30 14,46 L-16,46 Q-28,30 -22,0 Z" {st("#f2c49a", 5)}/><path d="M-4,30 L-4,50 L-24,150 Q0,150 8,50 Z" fill="#d8dce4" stroke="{O}" stroke-width="3"/>'
COUTEAU_PALE = COUTEAU.replace("#f2c49a", "#e8e2d8")
COUTEAU_NOIR = COUTEAU.replace("#f2c49a", "#14141a")
TRONCO = f'<path d="M-22,0 L22,0 Q28,30 14,46 L-16,46 Q-28,30 -22,0 Z" {st("#d4b48a", 5)}/><rect x="-40" y="30" width="80" height="70" rx="10" fill="#d8a020" stroke="{O}" stroke-width="5"/><path d="M-20,100 L-20,280 L30,290 L30,100 Z" fill="#c8ccd4" stroke="{O}" stroke-width="4"/>' + "".join(f'<path d="M-20,{110 + i * 20} l-10,8 M30,{110 + i * 20} l10,8" stroke="{O}" stroke-width="3"/>' for i in range(9))
GRAND_COUTEAU = f'<path d="M-22,0 L22,0 Q28,30 14,46 L-16,46 Q-28,30 -22,0 Z" {st("#5a4a38", 5)}/><path d="M-10,30 L10,30 L40,420 L-60,420 Z" fill="#7a7a80" stroke="{O}" stroke-width="5"/>'
GRIFFES_NOIRES = f'<path d="M-22,0 L22,0 Q28,30 14,46 L-16,46 Q-28,30 -22,0 Z" {st("#5a4838", 5)}/>' + "".join(f'<path d="M{-16 + i * 10},40 L{-22 + i * 10},84" stroke="#0a0a0a" stroke-width="7" stroke-linecap="round"/>' for i in range(4))
LONGS_DOIGTS = f'<path d="M-20,0 L20,0 L14,40 L-14,40 Z" {st("#d8d2c0", 5)}/>' + "".join(f'<path d="M{-12 + i * 8},36 L{-18 + i * 9},120" stroke="#d8d2c0" stroke-width="7" stroke-linecap="round"/><path d="M{-18 + i * 9},120 l-4,16" stroke="#1a0a0a" stroke-width="5"/>' for i in range(4))

TENTACULES = "".join(f'<path d="M{40 + i * 10},-460 Q{200 + i * 40},{-600 + i * 70} {360 + i * 30},{-520 + i * 120}" stroke="#0a0a0a" stroke-width="{14 - i * 2}" fill="none" stroke-linecap="round"/>' for i in range(5))
QUEUE_XENO = f'<path d="M60,0 Q300,60 420,-120" stroke="#1d2228" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M420,-120 l40,-50 l-10,60 Z" fill="#1d2228" stroke="{O}" stroke-width="4"/>'
TUYAUX_XENO = "".join(f'<path d="M{40 + i * 30},TH Q{90 + i * 40},{-520 - i * 20} {120 + i * 40},{-600 - i * 10}" stroke="#1d2228" stroke-width="18" fill="none" stroke-linecap="round"/>' for i in range(3))

SPECS = {
    "xenomorphe": dict(peau="#1d2228", ombre="#0c0e10", k=1.05, larg=.75, bras=1.2, jambes=1.15, tete=t_xeno, main=GRIFFES_NOIRES.replace("#5a4838", "#1d2228"),
                       dos=QUEUE_XENO + TUYAUX_XENO.replace("TH", "-330"), torse_svg="".join(f'<path d="M{-50 + i * 4},{-260 + i * 50} Q0,{-240 + i * 50} {50 - i * 4},{-260 + i * 50}" stroke="#4a5866" stroke-width="6" fill="none"/>' for i in range(5))),
    "pennywise": dict(tz=1.6, peau="#f4f2ee", haut="#d8d2c8", bas="#d8d2c8", pied="#d8a020", ombre="#a8a298", larg=.9, tete=t_pennywise,
                      torse_svg='<path d="M-110,TH Q0,-260 110,TH" stroke="#e8641a" stroke-width="22" fill="none"/>' + "".join(f'<circle cx="0" cy="{-220 + i * 60}" r="12" fill="#d2141c" stroke="#0f0c0a" stroke-width="3"/>' for i in range(4))),
    "freddy": dict(peau="#b05a46", haut="#a8141c", bas="#4a3a2a", ombre="#3a1a14", larg=.85, tete=t_freddy, main_av=GRIFFES,
                   torse_svg="".join(f'<rect x="-108" y="{-280 + i * 50}" width="200" height="22" fill="#2a6a2a"/>' for i in range(5))),
    "jason": dict(tz=.95, peau="#d8c8b0", haut="#4a5a3a", bas="#2a3020", ombre="#1a2014", larg=1.2, k=1.05, tete=t_jason, main_av=MACHETTE),
    "chucky": dict(tz=1.7, peau="#f2c49a", haut="#3a6ad8", bas="#3a6ad8", pied="#f4f4f4", ombre="#2a4aa8", larg=.75, k=.8, jambes=.8, tete=t_chucky, main_av=COUTEAU,
                   torse_svg="".join(f'<rect x="{-90 + i * 40}" y="-300" width="18" height="60" fill="#d2141c"/>' for i in range(5))),
    "slenderman": dict(peau="#f2f2f4", haut="#14141a", bas="#14141a", ombre="#0a0a0e", larg=.65, k=1.3, bras=1.35, jambes=1.3, tete=t_slender, main=LONGS_DOIGTS.replace("#d8d2c0", "#f2f2f4"),
                       dos=TENTACULES, torse_svg='<path d="M-30,TH L0,-200 L30,TH" fill="#f4f4f4"/><path d="M-8,-380 L0,-200 L8,-380 Z" fill="#a8141c"/>'),
    "wendigo": dict(peau="#cfc6b0", haut="#cfc6b0", bas="#cfc6b0", pied="#cfc6b0", ombre="#8a826e", larg=.7, k=1.2, bras=1.4, jambes=1.15, tete=t_wendigo, main=LONGS_DOIGTS,
                    torse_svg="".join(f'<path d="M-70,{-300 + i * 40} Q0,{-280 + i * 40} 70,{-300 + i * 40}" stroke="#7a705a" stroke-width="7" fill="none"/>' for i in range(6))),
    "pyramid_head": dict(peau="#8a7a6a", haut="#7a6a58", bas="#4a3a2a", ombre="#3a2c20", larg=1.15, k=1.05, tete=t_pyramid, tz=1.0, main_av=GRAND_COUTEAU,
                         torse_svg='<path d="M-110,TH L110,TH L90,-20 L-90,-20 Z" fill="#6a5a48" opacity=".5"/>'),
    "samara": dict(peau="#bcb6aa", haut="#e8e6dc", bas="#e8e6dc", pied="#bcb6aa", ombre="#a8a498", larg=.6, k=.85, tete=t_samara,
                   torse_svg='<path d="M-110,-20 L110,-20 L130,140 L-130,140 Z" fill="#e8e6dc" stroke="#0f0c0a" stroke-width="6"/>'),
    "demogorgon": dict(peau="#7a6a64", ombre="#3a2e2a", larg=.8, k=1.15, bras=1.3, jambes=1.1, tete=t_demo, main=LONGS_DOIGTS.replace("#d8d2c0", "#7a6a64")),
    "nonne": dict(tz=1.5, peau="#e4ded2", haut="#0c0c10", bas="#0c0c10", pied="#0c0c10", ombre="#050508", larg=.85, tete=t_nonne, main=GRIFFES_NOIRES.replace("#5a4838", "#e4ded2"),
                  torse_svg='<path d="M-110,-20 L110,-20 L150,250 L-150,250 Z" fill="#0c0c10" stroke="#0f0c0a" stroke-width="6"/><path d="M-12,-260 L12,-260 L12,-150 L40,-150 L40,-126 L12,-126 L12,-60 L-12,-60 L-12,-126 L-40,-126 L-40,-150 L-12,-150 Z" fill="#c8a040"/>'),
    "loup_garou": dict(peau="#6a5848", haut="#6a5848", bas="#3a3a5a", pied="#6a5848", ombre="#3a2e24", larg=1.15, k=1.1, tete=t_loup, main=GRIFFES_NOIRES,
                       torse_svg='<path d="M-60,-260 Q0,-220 60,-260 L40,-80 L-40,-80 Z" fill="#8a7a68"/>'),
    "venom": dict(peau="#14161f", ombre="#05060a", larg=1.3, k=1.1, tete=t_venom, main=GRIFFES_NOIRES.replace("#5a4838", "#14161f"),
                  torse_svg='<path d="M-20,-300 L-90,-260 L-60,-220 L0,-250 L60,-220 L90,-260 L20,-300 Z" fill="#f4f6fb" stroke="#0f0c0a" stroke-width="4"/>'),
    "michael": dict(tz=.95, peau="#f4f1ea", haut="#2a3a4a", bas="#2a3a4a", ombre="#141e28", larg=1.05, k=1.05, tete=t_michael, main_av=COUTEAU_PALE,
                    torse_svg='<path d="M-6,TH L-6,-30 M6,TH L6,-30" stroke="#1a2430" stroke-width="5"/>'),
    "leatherface": dict(peau="#d4b48a", haut="#c8b890", bas="#5a4a3a", ombre="#3a3020", larg=1.3, k=1.05, tete=t_leather, main_av=TRONCO,
                        torse_svg='<path d="M-80,-280 L80,-280 L70,0 L-70,0 Z" fill="#7a3a2a" stroke="#0f0c0a" stroke-width="5"/><path d="M-60,-200 l20,20 l-10,30 M40,-120 l-16,24" stroke="#4a0a0a" stroke-width="6"/>'),
    "ghostface": dict(peau="#14141a", haut="#0c0c10", bas="#0c0c10", ombre="#050508", larg=.95, tete=t_ghost, main_av=COUTEAU_NOIR,
                      torse_svg='<path d="M-110,-20 L110,-20 L140,240 L-140,240 Z" fill="#0c0c10" stroke="#0f0c0a" stroke-width="6"/><path d="M-120,TH L-180,-60 L-110,-20 Z M120,TH L180,-60 L110,-20 Z" fill="#0c0c10"/>'),
    "pinhead": dict(peau="#d8d0c8", haut="#141414", bas="#141414", ombre="#050505", larg=.95, k=1.05, tete=t_pinhead,
                    torse_svg='<path d="M-110,-20 L110,-20 L130,250 L-130,250 Z" fill="#141414" stroke="#0f0c0a" stroke-width="6"/><path d="M-60,-300 L-20,-200 L60,-300 M-60,-200 L60,-200" stroke="#5a5a60" stroke-width="5" fill="none"/>'),
}


def thing_svg(p):
    """The Thing : masse de chair avec bouches, tentacules qui bougent (p['t'] = temps)."""
    t = p.get("t", 0)
    o = p.get("jaw", 0) / 30
    s = "<defs><radialGradient id='thg' cx='.5' cy='.4' r='.7'><stop offset='0' stop-color='#d88a7a'/><stop offset='1' stop-color='#4a1a14'/></radialGradient></defs>"
    for i in range(7):
        a = -150 + i * 20 + math.sin(t * 3 + i) * 12
        x2, y2 = 380 * math.cos(math.radians(a)), -200 + 380 * math.sin(math.radians(a))
        s += f'<path d="M0,-200 Q{x2 * .5 + math.sin(t * 4 + i) * 60:.0f},{-200 + (y2 + 200) * .3:.0f} {x2:.0f},{y2:.0f}" stroke="#7a2a20" stroke-width="{26 - i}" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M-260,360 Q-300,40 -170,-150 Q-120,-380 20,-380 Q190,-380 210,-160 Q330,20 280,360 Z" fill="url(#thg)" stroke="{O}" stroke-width="8"/>'
    for x, y, r in ((-110, -200, 30), (60, -260, 22), (140, -120, 18), (-170, 60, 20), (170, 140, 24)):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f2e8d0" stroke="{O}" stroke-width="4"/><circle cx="{x - 6}" cy="{y}" r="{r * .45}" fill="#1a0a0a"/>'
    s += f'<path d="M-140,-40 Q-20,-80 100,-40 Q90,{40 + 120 * o} -20,{60 + 130 * o} Q-130,{40 + 120 * o} -140,-40 Z" fill="#2a0808" stroke="{O}" stroke-width="6"/>'
    s += dents(-130, 94, -46, 10, 28) + dents(-110, 80, 40 + 124 * o, 8, 22, True)
    return s


def creature_svg(cle, p):
    if cle == "thing":
        return thing_svg(p)
    return humanoide(p, SPECS[cle])


TOUS = list(SPECS) + ["thing"]


# ---------------------------------------------------------------- SCP, Skinwalker, Siren Head, Cartoon Cat
def t_scp096(p):
    o = p.get("jaw", 0) / 30
    if p.get("dos"):              # vu de dos : crâne lisse, pas de visage
        return (f'<path d="M-56,-40 Q-60,-200 0,-206 Q60,-200 56,-40 Q40,20 0,24 Q-40,20 -56,-40 Z" {st("#efeae4")}/>'
            + _yeux(-20, 20, -130, 9, "#0a0a0a")
            + f'<path d="M-40,-90 Q0,-110 40,-90 Q46,{0 + 90 * o} 0,{20 + 110 * o} Q-46,{0 + 90 * o} -40,-90 Z" fill="#1a0606" stroke="{O}" stroke-width="4"/>'
            + dents(-36, 36, -92, 7, 12))


def t_scp173(p):
    return (f'<path d="M-60,-40 Q-64,-180 0,-186 Q64,-180 60,-40 Q50,10 0,14 Q-50,10 -60,-40 Z" {st("#c8b89a")}/>'
            + _yeux(-22, 22, -110, 14, "#2a7a3a") + f'<path d="M-30,-60 Q0,-40 30,-60" stroke="#c4141c" stroke-width="10" fill="none"/>'
            + f'<path d="M-40,-160 l20,10 M30,-170 l-10,14 M-46,-120 l14,-4" stroke="#7a2a12" stroke-width="7"/>')


def t_scp049(p):
    return (f'<path d="M-90,-120 Q0,-160 90,-120 L70,-100 L-70,-100 Z" {st("#14141a")}/><path d="M-50,-110 Q-50,-200 0,-204 Q50,-200 50,-110 Z" {st("#14141a")}/>'
            f'<path d="M-50,-110 Q-54,-20 0,-10 Q54,-20 50,-110 Z" {st("#e8e2d0")}/>'
            f'<path d="M-30,-60 Q-140,-40 -160,10 Q-90,0 -20,-30 Z" {st("#e8e2d0")}/>'
            + _yeux(-22, 22, -80, 13, "#1a1a1a", "#7affb0"))


def t_scp106(p):
    return (f'<path d="M-60,-50 Q-62,-190 0,-194 Q62,-190 60,-50 Q50,10 0,12 Q-50,10 -60,-50 Z" {st("#2a2420")}/>'
            + "".join(f'<path d="M{x},{y} q6,20 -2,40" stroke="#0a0806" stroke-width="7" fill="none"/>' for x, y in ((-40, -140), (30, -150), (-10, -90), (44, -80)))
            + _yeux(-22, 22, -110, 12, "#f0e0a0", "#0a0a0a") + _bouche(p, -28, 28, -46, "#0a0606", 5))


def t_skinwalker(p):
    s = ""
    for sx in (-1, 1):
        s += f'<path d="M{sx * 20},-190 Q{sx * 60},-280 {sx * 40},-340 M{sx * 46},-280 L{sx * 100},-310" stroke="#3a2a1a" stroke-width="12" fill="none" stroke-linecap="round"/>'
    return s + (f'<path d="M-50,-70 L-40,-200 Q0,-230 40,-200 L50,-70 L20,-20 L-20,-20 Z" {st("#c8bca4")}/>'
                f'<path d="M-30,-200 L-60,-90 L-30,-50 M30,-200 L60,-90 L30,-50" stroke="#2a1e14" stroke-width="5" fill="none"/>'
                + _yeux(-20, 20, -140, 13, "#0a0808", "#fff6c0") + f'<path d="M-24,-60 L24,-60" stroke="#0a0808" stroke-width="5"/>' + dents(-22, 22, -60, 5, 10))


def t_siren(p):
    s = f'<rect x="-14" y="-80" width="28" height="90" {st("#5a4a3a")}/><rect x="-24" y="-110" width="48" height="40" {st("#6a6a70")}/>'
    for sx in (-1, 1):
        s += g(sx * 70, -140, sx * 8, f'<path d="M{-sx * 40},-20 L{sx * 60},-60 L{sx * 60},60 L{-sx * 40},20 Z" {st("#8a8a90")}/><ellipse cx="{sx * 60}" cy="0" rx="18" ry="60" fill="#1a1a1a" stroke="{O}" stroke-width="5"/>')
    return s


def t_cartoon_cat(p):
    o = p.get("jaw", 0) / 30
    return (f'<path d="M-70,-110 L-80,-230 L-20,-170 Z M70,-110 L80,-230 L20,-170 Z" {st("#141414")}/>'
            f'<path d="M-90,-80 Q-96,-210 0,-214 Q96,-210 90,-80 Q80,10 0,14 Q-80,10 -90,-80 Z" {st("#141414")}/>'
            + _yeux(-34, 34, -120, 26, "#f4f4f4", "#0a0a0a")
            + f'<path d="M-80,-60 Q0,{-20 + 40 * o} 80,-60 Q60,{20 + 50 * o} 0,{30 + 60 * o} Q-60,{20 + 50 * o} -80,-60 Z" fill="#f4f4f4" stroke="{O}" stroke-width="5"/>'
            + "".join(f'<path d="M{x},-58 L{x},{10 + 50 * o}" stroke="#0a0a0a" stroke-width="3"/>' for x in range(-60, 70, 15)))


SPECS.update({
    "scp096": dict(tz=1.5, peau="#efeae4", ombre="#a8a49e", larg=.6, k=1.2, bras=1.55, jambes=1.15, tete=t_scp096, main=LONGS_DOIGTS.replace("#d8d2c0", "#efeae4"),
                   torse_svg="".join(f'<path d="M-50,{-300 + i * 45} Q0,{-285 + i * 45} 50,{-300 + i * 45}" stroke="#c8c2b8" stroke-width="5" fill="none"/>' for i in range(5))),
    "scp173": dict(peau="#c8b89a", haut="#b8a888", bas="#b8a888", pied="#b8a888", ombre="#8a7a5e", larg=.95, k=.95, tete=t_scp173,
                   torse_svg='<path d="M-60,-240 l30,40 l-20,40 M50,-200 l-24,30" stroke="#5a4a2e" stroke-width="6" fill="none"/>'),
    "scp049": dict(peau="#e8e2d0", haut="#14141a", bas="#14141a", ombre="#050508", larg=.9, k=1.05, tete=t_scp049,
                   torse_svg='<path d="M-110,-20 L110,-20 L150,260 L-150,260 Z" fill="#14141a" stroke="#0f0c0a" stroke-width="6"/>'),
    "scp106": dict(peau="#2a2420", haut="#2a2420", bas="#2a2420", pied="#2a2420", ombre="#0a0806", larg=.8, k=1.1, bras=1.2, tete=t_scp106, main=GRIFFES_NOIRES.replace("#5a4838", "#2a2420"),
                   torse_svg="".join(f'<path d="M{x},{y} q8,30 -2,60" stroke="#0a0806" stroke-width="9" fill="none"/>' for x, y in ((-60, -280), (20, -250), (-20, -160), (60, -120)))),
    "skinwalker": dict(peau="#8a7a64", haut="#7a6a54", bas="#5a4a38", pied="#5a4a38", ombre="#3a2e22", larg=.7, k=1.25, bras=1.5, jambes=1.2, tete=t_skinwalker, main=LONGS_DOIGTS.replace("#d8d2c0", "#8a7a64"),
                       torse_svg="".join(f'<path d="M-60,{-320 + i * 40} Q0,{-300 + i * 40} 60,{-320 + i * 40}" stroke="#4a3e2e" stroke-width="6" fill="none"/>' for i in range(6))),
    "siren_head": dict(peau="#7a6a58", ombre="#3a2e24", larg=.55, k=1.6, bras=1.4, jambes=1.5, tete=t_siren, tz=1.3, main=LONGS_DOIGTS.replace("#d8d2c0", "#7a6a58"),
                       torse_svg="".join(f'<path d="M-40,{-420 + i * 60} L40,{-400 + i * 60}" stroke="#3a2e24" stroke-width="6"/>' for i in range(7))),
    "cartoon_cat": dict(tz=1.6, peau="#141414", ombre="#050505", larg=.6, k=1.35, bras=1.6, jambes=1.4, tete=t_cartoon_cat, main=f'<circle cx="0" cy="30" r="34" {st("#f4f4f4", 5)}/>',
                        pied=f'#f4f4f4'),
})
TOUS = list(SPECS) + ["thing"]


def pose_saccadee(t, graine=0):
    """Mouvement par à-coups : la pose change brusquement (~5 fois/s), longues pauses, tête qui tourne trop loin."""
    import random as _r
    pas = int(t * 5)
    r = _r.Random(pas * 7 + graine)
    tremb = _r.Random(int(t * 30) + graine).uniform(-2, 2)
    p = dict(shF=r.choice([20, 70, 110, 150]), elF=r.choice([-10, -60, -100]), shB=r.choice([-20, 10, 40]), elB=r.choice([-20, -50]),
             thF=r.choice([-10, 15, 30]), shinF=r.choice([0, -25]), thB=r.choice([-15, 10]), jaw=r.choice([0, 10, 30]),
             head=r.choice([0, 0, 0, -50, 70, 110]) + tremb, body=r.choice([0, -8, 10]) + tremb / 2)
    return p