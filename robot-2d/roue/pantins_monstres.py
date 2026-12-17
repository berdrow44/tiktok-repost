"""Pantins articulés de monstres (corps entier), dessinés en code SVG.
Chaque pantin = arbre de pièces ; une pose = dict d'angles (degrés). Repère : hanche en (0,0), sol vers y≈+340.
Aussi des têtes de face (gros plans), bouche réglable."""
O = "#0f0c0a"


def st(f, w=7):
    return f'fill="{f}" stroke="{O}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


def g(x, y, ang, inner):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">{inner}</g>'


def dents(x0, x1, y, n, h, bas=False, c="#f1ecd8"):
    w = (x1 - x0) / n
    s = ""
    for i in range(n):
        a = x0 + i * w
        s += f'<path d="M{a:.1f},{y} L{a + w / 2:.1f},{y + (-h if bas else h)} L{a + w:.1f},{y} Z" fill="{c}" stroke="{O}" stroke-width="2.5"/>'
    return s


# ====================================================================== GODZILLA (profil, regarde à droite)
GZ_DEFS = ('<defs><linearGradient id="gzb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#55634f"/><stop offset="1" stop-color="#1b221a"/></linearGradient>'
           '<linearGradient id="gzp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8fbff"/><stop offset="1" stop-color="#3a9bd6"/></linearGradient></defs>')


def _gz_plaque(x, y, k, ang):
    return g(x, y, ang, f'<path d="M-18,0 L-10,{-40 * k} L0,{-22 * k} L8,{-62 * k} L18,{-30 * k} L26,{-48 * k} L30,0 Z" fill="url(#gzp)" stroke="{O}" stroke-width="5"/>')


def _gz_jambe(p, cote):
    col = "url(#gzb)" if cote == "F" else "#1a2119"
    tibia = g(0, 150, p.get("shin" + cote, 0),
              f'<path d="M-48,0 L48,0 L52,130 L120,150 Q132,170 118,182 L-62,184 L-58,130 Z" {st(col)}/>'
              f'<path d="M118,182 l16,-8 l-4,18 Z M90,182 l14,-10 l0,18 Z" fill="#e8e2cc" stroke="{O}" stroke-width="3"/>')
    return g(0, 0, p.get("thigh" + cote, 0), f'<path d="M-85,-50 Q-110,80 -48,160 L48,160 Q78,60 64,-40 Z" {st(col)}/>' + tibia)


def _gz_bras(p, cote):
    col = "url(#gzb)" if cote == "F" else "#1a2119"
    main = f'<path d="M-6,92 l-10,26 M8,95 l2,28 M20,90 l12,22" stroke="#e8e2cc" stroke-width="7" stroke-linecap="round"/>'
    return g(0, 0, p.get("arm" + cote, 0), f'<path d="M-20,0 L20,0 L26,96 L-14,100 Z" {st(col, 6)}/>' + main)


def _gz_tete(p):
    jaw = p.get("jaw", 0)
    s = g(40, 18, jaw, f'<path d="M0,0 L152,-4 Q166,22 136,40 L12,46 Z" {st("url(#gzb)")}/>'
                       f'<path d="M14,4 L148,0 L140,14 L18,16 Z" fill="#5a0c14"/>' + dents(18, 146, 2, 8, -14, True))
    s += (f'<path d="M-40,40 Q-50,-40 20,-70 Q100,-88 172,-62 L218,-46 Q230,-30 214,-20 L150,0 L152,12 L44,22 Z" {st("url(#gzb)")}/>'
          + dents(48, 150, 10, 7, 16)
          + f'<path d="M86,-56 Q104,-66 122,-54 Q104,-46 86,-56 Z" fill="#ffd34a" stroke="{O}" stroke-width="4"/><circle cx="104" cy="-55" r="5" fill="{O}"/>'
          + f'<path d="M78,-68 L130,-74" stroke="{O}" stroke-width="10" stroke-linecap="round"/>'
          + f'<circle cx="206" cy="-36" r="4" fill="{O}"/>'
          + f'<path d="M20,-40 q14,-8 26,0 M0,0 q14,-8 26,0 M40,-10 q14,-8 26,0" stroke="#0e130e" stroke-width="4" fill="none"/>')
    if p.get("souffle"):
        s += f'<path d="M210,-10 L700,-120 L700,140 Z" fill="#9fe2ff" opacity=".55"/><path d="M210,-10 L700,-50 L700,70 Z" fill="#effcff" opacity=".8"/>'
    return s


def godzilla_svg(p):
    """p : body, neck, jaw, armF, armB, thighF/B, shinF/B, tail1, tail2, souffle(bool), glow(0-1)."""
    queue2 = g(-320, 40, p.get("tail2", 0),
               f'<path d="M0,-34 Q-180,-20 -300,40 Q-170,22 0,30 Z" {st("url(#gzb)")}/>' +
               "".join(_gz_plaque(-40 - i * 60, -30 + i * 8, .7 - i * .12, -8) for i in range(4)))
    queue1 = g(-100, 30, p.get("tail1", 0),
               f'<path d="M0,-70 Q-200,-70 -330,-30 L-330,70 Q-200,70 0,80 Z" {st("url(#gzb)")}/>' +
               "".join(_gz_plaque(-60 - i * 70, -66 + i * 9, 1 - i * .1, -6) for i in range(4)) + queue2)
    plaques = "".join(_gz_plaque(x, y, k, a) for x, y, k, a in
                      ((-120, -60, 1.1, -30), (-130, -140, 1.5, -22), (-118, -225, 1.8, -12), (-90, -300, 1.7, 0), (-50, -360, 1.4, 12), (-10, -400, 1.0, 22)))
    if p.get("glow"):
        plaques = f'<g opacity="{.5 + .5 * p["glow"]}" filter="url(#bl)">{plaques}</g>' + plaques
    corps = (f'<path d="M-130,40 Q-175,-150 -70,-340 Q-10,-430 90,-410 Q160,-340 140,-180 Q128,-40 70,70 Z" {st("url(#gzb)")}/>'
             f'<path d="M50,-340 Q140,-300 122,-150 Q110,-20 62,52 Q70,-150 50,-340 Z" fill="#6f7a62" opacity=".8"/>'
             + "".join(f'<path d="M{70 + i * 4},{-290 + i * 60} q22,6 40,0" stroke="#3c4636" stroke-width="5" fill="none"/>' for i in range(5)))
    tete = g(70, -390, p.get("neck", 0), _gz_tete(p))
    s = (g(0, 0, 0, _gz_jambe(p, "B")) + g(50, -250, 0, _gz_bras(p, "B")) + queue1 + plaques + corps
         + g(0, 0, 0, _gz_jambe(p, "F")) + tete + g(100, -240, 0, _gz_bras(p, "F")))
    return GZ_DEFS.replace("</defs>", '<filter id="bl"><feGaussianBlur stdDeviation="14"/></filter></defs>') + g(0, 0, p.get("body", 0), s)


# ====================================================================== KING KONG (profil, regarde à gauche)
KK_DEFS = ('<defs><linearGradient id="kkf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a3e3a"/><stop offset="1" stop-color="#151010"/></linearGradient>'
           '<linearGradient id="kks" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f7f74"/><stop offset="1" stop-color="#4a3e38"/></linearGradient></defs>')


def _kk_bras(p, cote):
    col = "url(#kkf)" if cote == "F" else "#120d0c"
    poing = f'<path d="M-50,0 L50,0 Q62,40 46,66 Q0,88 -48,66 Q-62,40 -50,0 Z" {st("url(#kks)" if cote == "F" else "#3a302c")}/>' + \
            f'<path d="M-30,30 L-30,60 M-8,34 L-8,68 M14,34 L14,66" stroke="{O}" stroke-width="4"/>'
    avant = g(0, 210, p.get("el" + cote, 0), f'<path d="M-36,0 L36,0 L40,200 L-40,200 Z" {st(col)}/>' + g(0, 196, 0, poing))
    return g(0, 0, p.get("sh" + cote, 0), f'<path d="M-46,-10 Q0,-30 46,-10 L38,222 L-38,222 Z" {st(col)}/>'
             + f'<path d="M-30,40 l-12,20 M20,60 l-10,22 M-20,140 l-12,18" stroke="#6a5a52" stroke-width="5" stroke-linecap="round"/>' + avant)


def _kk_jambe(p, cote):
    col = "url(#kkf)" if cote == "F" else "#120d0c"
    pied = g(0, 140, p.get("ft" + cote, 0), f'<path d="M-42,0 L42,0 L44,80 L-96,92 Q-110,70 -92,58 Z" {st("url(#kks)" if cote == "F" else "#3a302c")}/>')
    return g(0, 0, p.get("th" + cote, 0), f'<path d="M-50,-10 L50,-10 L44,150 L-44,150 Z" {st(col)}/>' + pied)


def _kk_tete(p):
    s = g(-62, 30, p.get("jaw", 0), f'<path d="M-6,0 Q-24,44 22,52 L70,36 L62,0 Z" {st("url(#kks)")}/>' + dents(-2, 56, 4, 4, -12, True))
    s += (f'<path d="M40,-40 Q40,-118 -36,-124 Q-112,-120 -126,-44 Q-132,16 -86,40 L28,44 Q52,10 40,-40 Z" {st("url(#kkf)")}/>'
          f'<path d="M-120,-44 Q-108,-80 -54,-76 Q-64,-26 -44,34 L-92,38 Q-132,14 -120,-44 Z" {st("url(#kks)", 5)}/>'
          f'<path d="M-124,-60 Q-80,-96 -30,-74" stroke="{O}" stroke-width="14" fill="none" stroke-linecap="round"/>'
          f'<ellipse cx="-80" cy="-50" rx="12" ry="8" fill="#e0a020" stroke="{O}" stroke-width="3"/><circle cx="-84" cy="-50" r="4" fill="{O}"/>'
          f'<ellipse cx="-118" cy="-6" rx="7" ry="5" fill="{O}"/>'
          + dents(-100, -50, 30, 4, 12) +
          f'<path d="M-60,28 L-52,52 L-46,28 Z" fill="#f1ecd8" stroke="{O}" stroke-width="2"/>')
    return s


def kong_svg(p):
    """p : body, head, jaw, shF/B, elF/B, thF/B, ftF/B."""
    corps = (f'<path d="M-40,40 Q-240,20 -268,-220 Q-262,-380 -120,-410 Q30,-410 76,-260 Q104,-120 60,40 Z" {st("url(#kkf)")}/>'
             f'<path d="M-212,-200 Q-200,-80 -84,-30 Q-140,-150 -160,-270 Z" fill="url(#kks)" opacity=".9"/>'
             + "".join(f'<path d="M{-60 + i * 30},{-330 + i * 50} l-14,22 M{-20 + i * 24},{-300 + i * 60} l-10,24" stroke="#5a4a44" stroke-width="5" stroke-linecap="round"/>' for i in range(5)))
    s = (g(-150, -285, 0, _kk_bras(p, "B")) + g(-10, 20, 0, _kk_jambe(p, "B")) + corps + g(30, 20, 0, _kk_jambe(p, "F"))
         + g(-215, -310, p.get("head", 0), f'<g transform="scale(1.45)">{_kk_tete(p)}</g>') + g(-120, -275, 0, f'<g transform="scale(1.15)">{_kk_bras(p, "F")}</g>'))
    return KK_DEFS + g(0, 0, p.get("body", 0), s)


# ====================================================================== têtes de face (gros plans)
def godzilla_face(bouche=0.0):
    """bouche 0..1"""
    b = bouche
    s = GZ_DEFS
    for x, y, k, a in ((-200, -90, 1.6, -40), (-130, -150, 2.0, -20), (130, -150, 2.0, 20), (200, -90, 1.6, 40), (-50, -180, 1.8, -6), (60, -180, 1.8, 6)):
        s += _gz_plaque(x, y, k * 1.6, a)
    s += f'<path d="M-230,250 Q-260,0 -170,-150 Q0,-240 170,-150 Q260,0 230,250 Z" {st("url(#gzb)", 9)}/>'
    s += f'<path d="M-150,{40 + b * 20} Q0,{0 + b * 10} 150,{40 + b * 20} L130,{120 + b * 170} Q0,{170 + b * 200} -130,{120 + b * 170} Z" fill="#4a0a10" stroke="{O}" stroke-width="7"/>'
    s += dents(-140, 140, 40 + b * 18, 10, 30) + dents(-120, 120, 120 + b * 170, 9, 26, True)
    for sx in (-1, 1):
        s += f'<path d="M{sx * 60},-60 Q{sx * 110},-90 {sx * 150},-50 Q{sx * 110},-30 {sx * 60},-60 Z" fill="#ffd34a" stroke="{O}" stroke-width="5"/><ellipse cx="{sx * 105}" cy="-58" rx="6" ry="13" fill="{O}"/>'
        s += f'<path d="M{sx * 40},-90 L{sx * 160},-70" stroke="{O}" stroke-width="16" stroke-linecap="round"/>'
        s += f'<ellipse cx="{sx * 34}" cy="10" rx="9" ry="6" fill="{O}"/>'
    for x, y in ((-170, 60), (170, 60), (-150, 150), (150, 150), (-120, -110), (120, -110)):
        s += f'<path d="M{x},{y} q16,-10 32,0 q-16,10 -32,0" fill="#283126" stroke="#0e130e" stroke-width="3"/>'
    return s


def kong_face(bouche=0.0):
    b = bouche
    s = KK_DEFS
    s += f'<path d="M-260,260 Q-280,40 -200,-110 Q-120,-240 0,-240 Q120,-240 200,-110 Q280,40 260,260 Z" {st("url(#kkf)", 9)}/>'
    s += f'<path d="M-150,-60 Q0,-130 150,-60 Q200,60 160,160 Q90,{240 + b * 50} 0,{246 + b * 50} Q-90,{240 + b * 50} -160,160 Q-200,60 -150,-60 Z" {st("url(#kks)", 7)}/>'
    s += f'<path d="M-160,-50 Q0,-130 160,-50 L150,-10 Q0,-80 -150,-10 Z" fill="#2a2222" stroke="{O}" stroke-width="5"/>'
    for sx in (-1, 1):
        s += f'<ellipse cx="{sx * 70}" cy="10" rx="26" ry="16" fill="#e0a020" stroke="{O}" stroke-width="4"/><circle cx="{sx * 66}" cy="12" r="9" fill="{O}"/>'
        s += f'<path d="M{sx * 30},-10 L{sx * 110},-30" stroke="{O}" stroke-width="12" stroke-linecap="round"/>'
    s += f'<path d="M-50,60 Q0,40 50,60 Q48,96 0,96 Q-48,96 -50,60 Z" fill="#3a302c" stroke="{O}" stroke-width="5"/><ellipse cx="-20" cy="74" rx="10" ry="8" fill="{O}"/><ellipse cx="20" cy="74" rx="10" ry="8" fill="{O}"/>'
    s += f'<path d="M-100,{130} Q0,{112} 100,{130} Q90,{170 + b * 90} 0,{180 + b * 100} Q-90,{170 + b * 90} -100,{130} Z" fill="#5a0e14" stroke="{O}" stroke-width="6"/>'
    s += dents(-92, 92, 128, 8, 18) + dents(-80, 80, 170 + b * 95, 7, 16, True)
    s += f'<path d="M-88,128 l10,44 l12,-44 Z M88,128 l-10,44 l-12,-44 Z" fill="#f1ecd8" stroke="{O}" stroke-width="3"/>'
    return s


def svg(inner, vb, w, h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{inner}</svg>'


# boîtes d'affichage (viewBox) : pantin entier et têtes de face
VB_GZ = "-760 -560 1500 960"     # godzilla entier
VB_KK = "-640 -620 900 900"      # kong entier
VB_FACE = "-330 -330 660 660"


# ====================================================================== HULK (3/4, regarde à gauche)
HK_DEFS = ('<defs><linearGradient id="hkp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#86d65e"/><stop offset="1" stop-color="#2c6e22"/></linearGradient>'
           '<linearGradient id="hkt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7a4ab0"/><stop offset="1" stop-color="#3a1f5a"/></linearGradient></defs>')


def _hk_bras(p, c):
    col = "url(#hkp)" if c == "F" else "#2a5a20"
    poing = f'<path d="M-52,0 L52,0 Q66,46 48,74 Q0,96 -50,74 Q-66,46 -52,0 Z" {st(col)}/><path d="M-30,34 L-30,70 M-6,38 L-6,76 M18,36 L18,72" stroke="{O}" stroke-width="4"/>'
    avant = g(0, 170, p.get("el" + c, 0), f'<path d="M-44,0 L44,0 Q52,90 42,170 L-42,170 Q-52,90 -44,0 Z" {st(col)}/>' + g(0, 164, 0, poing))
    return g(0, 0, p.get("sh" + c, 0), f'<path d="M-62,-20 Q0,-50 62,-20 Q66,90 48,182 L-48,182 Q-66,90 -62,-20 Z" {st(col)}/>'
             + f'<path d="M-30,30 Q0,60 30,30" stroke="#1e4a18" stroke-width="5" fill="none"/>' + avant)


def _hk_jambe(p, c):
    col = "url(#hkt)" if c == "F" else "#2a1840"
    bas = g(0, 160, p.get("shin" + c, 0), f'<path d="M-44,0 L44,0 L40,140 L-40,140 Z" {st(col)}/>'
            f'<path d="M-40,130 L40,130 L46,180 L-86,186 Q-96,166 -80,152 Z" {st("url(#hkp)" if c == "F" else "#2a5a20")}/>')
    return g(0, 0, p.get("th" + c, 0), f'<path d="M-58,-10 L58,-10 L48,170 L-48,170 Z" {st(col)}/>' + bas)


def _hk_tete(p):
    b = p.get("jaw", 0) / 30
    return (f'<path d="M-70,-40 Q-72,-130 0,-134 Q72,-130 70,-40 L64,40 Q30,{74 + b * 20} 0,{76 + b * 22} Q-30,{74 + b * 20} -64,40 Z" {st("url(#hkp)")}/>'
            f'<path d="M-76,-30 L-70,-110 Q-30,-160 10,-150 Q60,-150 76,-100 L74,-40 L56,-90 L30,-100 L6,-86 L-20,-104 L-46,-90 Z" fill="#1b1714" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-62,-40 L-12,-22 M46,-40 L8,-22" stroke="{O}" stroke-width="11" stroke-linecap="round"/>'
            f'<ellipse cx="-36" cy="-12" rx="12" ry="7" fill="#fff" stroke="{O}" stroke-width="3"/><ellipse cx="26" cy="-12" rx="11" ry="7" fill="#fff" stroke="{O}" stroke-width="3"/>'
            f'<path d="M-40,{30} Q-6,{22} 30,{30} L24,{44 + b * 26} Q-6,{52 + b * 30} -36,{44 + b * 26} Z" fill="#4a0e10" stroke="{O}" stroke-width="4"/>'
            f'<rect x="-34" y="31" width="58" height="9" fill="#f1ecd8"/>')


def hulk_svg(p):
    corps = (f'<path d="M-150,-330 Q-20,-380 130,-330 Q160,-200 90,-60 L70,20 L-80,20 L-100,-60 Q-170,-200 -150,-330 Z" {st("url(#hkp)")}/>'
             f'<path d="M-80,-240 Q-30,-210 -10,-250 M10,-250 Q40,-210 90,-240 M-60,-160 L60,-160 M-50,-110 L50,-110 M0,-230 L0,-60" stroke="#2a6a20" stroke-width="6" fill="none"/>'
             f'<path d="M-86,-10 L76,-10 L84,40 L-94,40 Z" {st("url(#hkt)")}/>')
    s = (g(100, -300, 0, _hk_bras(p, "B")) + g(40, 30, 0, _hk_jambe(p, "B")) + corps + g(-40, 30, 0, _hk_jambe(p, "F"))
         + g(-10, -360, p.get("head", 0), _hk_tete(p)) + g(-130, -300, 0, _hk_bras(p, "F")))
    return HK_DEFS + g(0, 0, p.get("body", 0), s)


VB_HK = "-460 -560 920 960"


# ====================================================================== SHIN GODZILLA (recolorisation + fissures rouges, yeux morts)
_SHIN = (("#55634f", "#6a2a22"), ("#1b221a", "#140504"), ("#e8fbff", "#ffcfae"), ("#3a9bd6", "#b8200f"), ("#1a2119", "#1a0806"),
         ("#6f7a62", "#3c1610"), ("#ffd34a", "#f4f0e0"), ("#9fe2ff", "#c58cff"), ("#effcff", "#f2e4ff"), ("#3c4636", "#ff3a1a"),
         ("#283126", "#ff3a1a"), ("#0e130e", "#2a0604"))


def _shin(s):
    for a, b in _SHIN:
        s = s.replace(a, b)
    return s


def shin_svg(p):
    return _shin(godzilla_svg(p))


def shin_face(bouche=0.0):
    s = _shin(godzilla_face(bouche))
    for x, y in ((-200, 40), (190, 60), (-150, 180), (160, 170), (-90, -140), (100, -150)):
        s += f'<path d="M{x},{y} l14,-30 l-10,-24 l16,-30" stroke="#ff3a1a" stroke-width="6" fill="none"/>'
    return s


# ====================================================================== PREDATOR (même squelette que Hulk, regarde à gauche)
PR_DEFS = ('<defs><linearGradient id="hkp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9a9a5a"/><stop offset="1" stop-color="#4a4a26"/></linearGradient>'
           '<linearGradient id="hkt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a3a3a"/><stop offset="1" stop-color="#121212"/></linearGradient>'
           '<linearGradient id="prm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8d4c0"/><stop offset="1" stop-color="#7a7466"/></linearGradient></defs>')


def _pr_tete(p):
    s = ""
    for i in range(9):   # dreadlocks
        x = -10 + i * 10
        s += f'<path d="M{x},-110 Q{x + 50},{-20} {x + 40 + i * 6},{90 + (i % 3) * 25}" stroke="#141410" stroke-width="16" fill="none" stroke-linecap="round"/>'
    s += (f'<path d="M-70,-50 Q-72,-130 0,-134 Q72,-130 70,-50 L60,40 Q0,70 -60,40 Z" {st("url(#prm)")}/>'
          f'<path d="M-66,-40 L-10,-20 L-6,10 L-60,0 Z M58,-40 L10,-20 L6,10 L54,0 Z" fill="#1a1a1a" stroke="{O}" stroke-width="4"/>'
          f'<path d="M-30,30 L30,30 M0,-130 L0,-30" stroke="#5a5446" stroke-width="5"/>')
    if p.get("masque") is False:
        s = s.replace('url(#prm)', '#8a8a4a')
    if p.get("laser"):
        s += f'<g opacity="{p["laser"]}"><path d="M-40,-60 l8,-14 l8,14 Z" fill="#ff2020"/><circle cx="-32" cy="-66" r="18" fill="#ff2020" opacity=".3"/></g>'
    return s


def predator_svg(p):
    s = hulk_svg(p).replace(HK_DEFS, PR_DEFS)
    # filet sur le torse + remplace la tête de Hulk
    tete_hulk = g(-10, -360, p.get("head", 0), _hk_tete(p))
    s = s.replace(tete_hulk, g(-10, -360, p.get("head", 0), _pr_tete(p)))
    filet = "".join(f'<path d="M{-140 + i * 40},-330 L{-60 + i * 40},-40 M{140 - i * 40},-330 L{60 - i * 40},-40" stroke="#1a1a10" stroke-width="3" opacity=".7"/>' for i in range(7))
    s = s.replace('<path d="M-86,-10', filet + '<path d="M-86,-10', 1)
    s = s.replace('stroke="#2a6a20"', 'stroke="#20200e"').replace('#2a5a20', '#3a3a1c').replace('#1e4a18', '#20200e').replace('#2a1840', '#0e0e0e')
    if p.get("lames"):
        s = s.replace("</g></g></g>", f'<path d="M-30,140 L-60,{140 + 120 * p["lames"]} M-10,140 L-36,{140 + 130 * p["lames"]}" stroke="#d8dce4" stroke-width="7" stroke-linecap="round"/></g></g></g>', 1)
    return s
