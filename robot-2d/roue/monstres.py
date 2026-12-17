"""Monstres détaillés (dont monstres de films), dessinés en code SVG dans une boîte 400 x 400.
Style : contours épais, dégradés pour le volume, ombres et reflets."""
O = "#120e0c"


def st(fill, w=7):
    return f'fill="{fill}" stroke="{O}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'


def rg(id_, c0, c1, cx=".4", cy=".35", r=".75"):
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></radialGradient>'


def lg(id_, c0, c1, x2="0", y2="1"):
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'


def dents(pts, h, bas=False, c="#f4efdc"):
    s = ""
    for x0, x1, y in pts:
        s += f'<path d="M{x0},{y} L{(x0 + x1) / 2},{y + (-h if bas else h)} L{x1},{y} Z" fill="{c}" stroke="{O}" stroke-width="3"/>'
    return s


def rangee(x0, x1, y, n, h, bas=False, c="#f4efdc"):
    w = (x1 - x0) / n
    return dents([(x0 + i * w, x0 + (i + 1) * w, y) for i in range(n)], h, bas, c)


# ------------------------------------------------------------------ GODZILLA (profil, gueule ouverte, plaques dorsales bleutées)
def godzilla():
    s = "<defs>" + rg("gz", "#5e6b5a", "#1d241d", ".55", ".35") + rg("gp", "#bff3ff", "#3aa0d8", ".5", ".3", ".8") + "</defs>"
    # plaques dorsales (lueur atomique)
    for x, y, k in ((40, 175, 1.0), (75, 110, 1.15), (120, 60, 1.25), (175, 30, 1.0)):
        s += (f'<path d="M{x},{y + 60} L{x + 8 * k},{y + 10} L{x + 22 * k},{y + 35} L{x + 30 * k},{y - 10} L{x + 45 * k},{y + 25} L{x + 58 * k},{y} L{x + 62 * k},{y + 70} Z" '
              f'fill="url(#gp)" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>')
    # cou + tête
    s += f'<path d="M0,400 L0,260 Q40,170 140,150 Q230,130 290,150 L380,175 Q400,190 392,215 L330,230 L360,250 Q350,280 300,282 L230,285 Q190,330 170,400 Z" fill="url(#gz)" stroke="{O}" stroke-width="8" stroke-linejoin="round"/>'
    # mâchoire inférieure ouverte
    s += f'<path d="M225,270 L345,262 Q360,300 320,318 L230,322 Z" fill="url(#gz)" stroke="{O}" stroke-width="7" stroke-linejoin="round"/>'
    s += f'<path d="M235,232 L335,228 L340,262 L232,272 Z" fill="#4a0c12" stroke="{O}" stroke-width="5"/>'
    s += rangee(240, 335, 232, 7, 16) + rangee(240, 335, 268, 7, 14, True)
    # écailles / texture
    for x, y in ((60, 280), (95, 250), (130, 215), (90, 320), (140, 290), (180, 255), (55, 360), (120, 360)):
        s += f'<path d="M{x},{y} q12,-10 24,0 q-12,8 -24,0" fill="#2a332a" stroke="#0e130e" stroke-width="3"/>'
    s += f'<path d="M250,175 Q300,160 350,180" stroke="#0e130e" stroke-width="6" fill="none"/>'
    # œil
    s += f'<path d="M262,178 Q285,166 302,180 Q284,190 262,178 Z" fill="#ffd24a" stroke="{O}" stroke-width="4"/><circle cx="283" cy="179" r="5" fill="{O}"/>'
    s += f'<path d="M255,168 L305,160" stroke="{O}" stroke-width="9" stroke-linecap="round"/>'
    s += f'<circle cx="372" cy="190" r="4" fill="{O}"/>'
    return s


# ------------------------------------------------------------------ KING KONG
def king_kong():
    s = "<defs>" + rg("kf", "#3b3433", "#0f0c0c", ".5", ".4") + rg("ks", "#8a7a70", "#4a3e38", ".5", ".4") + "</defs>"
    s += f'<path d="M20,400 Q10,250 60,170 Q90,60 200,50 Q310,60 340,170 Q390,250 380,400 Z" fill="url(#kf)" stroke="{O}" stroke-width="8"/>'
    for x, y in ((70, 150), (110, 95), (290, 95), (330, 150), (45, 240), (355, 240), (60, 330), (340, 330)):
        s += f'<path d="M{x},{y} l-14,18 M{x + 10},{y} l-10,22" stroke="#5a5050" stroke-width="5" stroke-linecap="round"/>'
    # visage
    s += f'<path d="M110,150 Q200,110 290,150 Q330,230 300,300 Q260,360 200,362 Q140,360 100,300 Q70,230 110,150 Z" fill="url(#ks)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M105,165 Q200,120 295,165 L290,190 Q200,160 110,190 Z" fill="#2a2222" stroke="{O}" stroke-width="5"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="205" rx="20" ry="13" fill="#d8a020" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="206" r="7" fill="{O}"/>'
    s += f'<path d="M140,182 L185,200 M260,182 L215,200" stroke="{O}" stroke-width="9" stroke-linecap="round"/>'
    s += f'<path d="M165,240 Q200,225 235,240 Q232,262 200,262 Q168,262 165,240 Z" fill="#3a302c" stroke="{O}" stroke-width="5"/>'
    s += f'<ellipse cx="185" cy="248" rx="8" ry="6" fill="{O}"/><ellipse cx="215" cy="248" rx="8" ry="6" fill="{O}"/>'
    s += f'<path d="M135,285 Q200,270 265,285 Q260,340 200,345 Q140,340 135,285 Z" fill="#5a0e14" stroke="{O}" stroke-width="6"/>'
    s += rangee(145, 255, 284, 6, 14) + rangee(150, 250, 338, 5, 12, True)
    s += dents([(148, 166, 284), (234, 252, 284)], 30)
    return s


# ------------------------------------------------------------------ XÉNOMORPHE
def xenomorphe():
    s = "<defs>" + lg("xh", "#4a5560", "#0b0e12", "1", "1") + "</defs>"
    s += f'<path d="M400,40 Q260,10 150,90 Q90,140 95,215 Q100,270 150,300 L230,300 Q250,250 300,215 Q380,150 400,140 Z" fill="url(#xh)" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M390,70 Q270,45 175,110 Q130,145 128,195" stroke="#8a98a6" stroke-width="7" fill="none" opacity=".7"/>'
    for i in range(6):
        x = 230 + i * 26
        s += f'<path d="M{x},{75 + i * 4} Q{x + 8},{120 + i * 6} {x - 6},{160 + i * 5}" stroke="#0b0e12" stroke-width="5" fill="none"/>'
    # mâchoires
    s += f'<path d="M110,215 Q120,270 160,300 L235,300 L245,330 Q190,360 140,330 Q95,295 110,215 Z" fill="#20262c" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M135,250 L230,262 L232,300 L150,300 Z" fill="#3a0a10" stroke="{O}" stroke-width="5"/>'
    s += rangee(140, 230, 254, 8, 16, False, "#d9dee6") + rangee(150, 232, 300, 7, 14, True, "#d9dee6")
    # mâchoire interne
    s += f'<rect x="180" y="268" width="60" height="22" rx="8" fill="#2f363d" stroke="{O}" stroke-width="4"/>'
    s += rangee(236, 256, 268, 2, 10, False, "#d9dee6")
    s += f'<path d="M160,300 Q162,330 155,350 M205,302 Q210,335 202,365" stroke="#c9ff9a" stroke-width="5" fill="none" opacity=".8"/>'
    s += f'<path d="M140,160 Q200,130 260,150" stroke="#cfd8e2" stroke-width="10" fill="none" opacity=".35" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ PREDATOR
def predator():
    s = "<defs>" + rg("pf", "#c9b56a", "#6e5f2a", ".5", ".4") + "</defs>"
    # dreadlocks
    for x in (70, 95, 120, 280, 305, 330, 60, 340):
        s += f'<path d="M{x},120 Q{x - 10 if x < 200 else x + 10},260 {x - 5 if x < 200 else x + 5},380" stroke="{O}" stroke-width="30" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x},120 Q{x - 10 if x < 200 else x + 10},260 {x - 5 if x < 200 else x + 5},380" stroke="#2a2622" stroke-width="20" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M95,150 Q95,60 200,55 Q305,60 305,150 L310,250 Q200,300 90,250 Z" fill="url(#pf)" stroke="{O}" stroke-width="8"/>'
    for x, y, r in ((140, 100, 9), (175, 80, 6), (250, 95, 10), (280, 130, 7), (120, 140, 6), (230, 70, 5)):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#4a3f1a" opacity=".8"/>'
    s += f'<path d="M110,170 Q200,135 290,170" stroke="#4a3f1a" stroke-width="18" fill="none" stroke-linecap="round"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="192" rx="17" ry="11" fill="#ffcf2a" stroke="{O}" stroke-width="4"/><ellipse cx="{x}" cy="192" rx="5" ry="9" fill="{O}"/>'
    # bouche + mandibules
    s += f'<path d="M150,235 Q200,225 250,235 L240,300 Q200,320 160,300 Z" fill="#7a1a2a" stroke="{O}" stroke-width="6"/>'
    s += rangee(160, 240, 236, 6, 12)
    for sg in (-1, 1):
        x = 200 + sg * 60
        s += f'<path d="M{x},230 Q{x + sg * 55},250 {x + sg * 45},320 Q{x + sg * 20},290 {x},270 Z" fill="url(#pf)" stroke="{O}" stroke-width="6"/>'
        s += f'<path d="M{x + sg * 45},320 L{x + sg * 30},350 L{x + sg * 32},312 Z" fill="#f4efdc" stroke="{O}" stroke-width="4"/>'
        s += f'<path d="M{x + sg * 10},300 Q{x - sg * 5},330 {x - sg * 15},340 Q{x},310 {x},290 Z" fill="url(#pf)" stroke="{O}" stroke-width="5"/>'
        s += f'<path d="M{x - sg * 15},340 L{x - sg * 25},360 L{x - sg * 8},338 Z" fill="#f4efdc" stroke="{O}" stroke-width="3"/>'
    return s


# ------------------------------------------------------------------ CLOWN DE ÇA (Pennywise)
def pennywise():
    s = "<defs>" + rg("pw", "#ffffff", "#cfd2d8", ".5", ".35") + "</defs>"
    # collerette
    for i in range(9):
        x = 40 + i * 40
        s += f'<path d="M{x},330 Q{x + 20},300 {x + 40},330 Q{x + 20},400 {x},330 Z" fill="#e9e4da" stroke="{O}" stroke-width="5"/>'
    # cheveux orange sur les côtés
    for sg in (-1, 1):
        cx = 200 + sg * 120
        for dy, r in ((-40, 38), (0, 46), (40, 36)):
            s += f'<circle cx="{cx + sg * 12}" cy="{170 + dy}" r="{r}" fill="#e2541c" stroke="{O}" stroke-width="5"/>'
    # tête : grand front
    s += f'<path d="M110,140 Q110,30 200,28 Q290,30 290,140 Q300,240 260,295 Q200,330 140,295 Q100,240 110,140 Z" fill="url(#pw)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M150,60 Q200,45 250,60" stroke="#b9bcc4" stroke-width="5" fill="none"/>'
    # traits rouges au-dessus des yeux
    s += f'<path d="M150,190 L135,120 L165,175 Z M250,190 L265,120 L235,175 Z" fill="#d2141c"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="190" rx="20" ry="16" fill="#fff6c0" stroke="{O}" stroke-width="4"/><circle cx="{x + (5 if x < 200 else -5)}" cy="192" r="8" fill="#e0a010"/><circle cx="{x + (5 if x < 200 else -5)}" cy="192" r="3" fill="{O}"/>'
    s += f'<path d="M135,165 Q160,150 182,170 M265,165 Q240,150 218,170" stroke="{O}" stroke-width="6" fill="none"/>'
    s += f'<circle cx="200" cy="228" r="14" fill="#d2141c" stroke="{O}" stroke-width="4"/>'
    # bouche rouge qui remonte
    s += f'<path d="M140,250 Q170,240 200,252 Q230,240 260,250 L268,228 Q275,260 250,285 Q200,310 150,285 Q125,260 132,228 Z" fill="#d2141c"/>'
    s += f'<path d="M160,262 Q200,290 240,262 Q235,282 200,288 Q165,282 160,262 Z" fill="#3a0a0a" stroke="{O}" stroke-width="4"/>'
    s += f'<rect x="185" y="260" width="14" height="18" fill="#f4efdc" stroke="{O}" stroke-width="3"/><rect x="201" y="260" width="14" height="18" fill="#f4efdc" stroke="{O}" stroke-width="3"/>'
    return s


# ------------------------------------------------------------------ FREDDY
def freddy():
    s = "<defs>" + rg("fb", "#c46a5a", "#6a2a22", ".45", ".4") + "</defs>"
    # pull rayé
    s += f'<path d="M40,400 Q60,320 200,315 Q340,320 360,400 Z" fill="#a01818" stroke="{O}" stroke-width="7"/>'
    for i in range(4):
        y = 335 + i * 18
        s += f'<path d="M{55 + i * 4},{y} Q200,{y - 12} {345 - i * 4},{y}" stroke="#2f5a26" stroke-width="10" fill="none"/>'
    # visage brûlé
    s += f'<path d="M115,140 L285,140 Q300,230 265,300 Q200,335 135,300 Q100,230 115,140 Z" fill="url(#fb)" stroke="{O}" stroke-width="7"/>'
    for x, y, r in ((150, 170, 12), (250, 180, 14), (140, 250, 16), (260, 260, 12), (200, 230, 8), (180, 290, 10), (230, 160, 9)):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#8a3a30" opacity=".85"/><circle cx="{x - 3}" cy="{y - 3}" r="{r * .4}" fill="#e09080" opacity=".6"/>'
    for x in (165, 235):
        s += f'<ellipse cx="{x}" cy="200" rx="15" ry="10" fill="#f4efdc" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="201" r="5" fill="{O}"/>'
    s += f'<path d="M145,182 L185,190 M255,182 L215,190" stroke="{O}" stroke-width="7" stroke-linecap="round"/>'
    s += f'<path d="M155,270 Q200,300 245,268" stroke="{O}" stroke-width="7" fill="none"/>'
    s += rangee(170, 230, 276, 5, 10, False, "#d9c890")
    # chapeau
    s += f'<path d="M60,150 Q200,120 340,150 Q330,170 200,165 Q70,170 60,150 Z" fill="#5a3a22" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M110,145 Q110,50 200,48 Q290,50 290,145 Z" fill="#6e4a2c" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M110,128 Q200,110 290,128 L290,145 Q200,128 110,145 Z" fill="#2a1a10"/>'
    # gant à lames
    for i in range(4):
        x = 300 + i * 22
        s += f'<path d="M{x},300 L{x + 8},170 L{x + 16},300 Z" fill="#dfe6ee" stroke="{O}" stroke-width="4"/>'
    s += f'<rect x="292" y="292" width="100" height="70" rx="18" fill="#6a4a2a" stroke="{O}" stroke-width="6"/>'
    return s


# ------------------------------------------------------------------ JASON
def jason():
    s = "<defs>" + rg("jm", "#ffffff", "#c9c4b4", ".45", ".35") + "</defs>"
    s += f'<path d="M40,400 Q50,300 200,290 Q350,300 360,400 Z" fill="#3a4a30" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M95,140 Q95,40 200,35 Q305,40 305,140 L300,280 Q200,320 100,280 Z" fill="#4a3a30" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M120,120 Q120,50 200,48 Q280,50 280,120 L272,250 Q240,300 200,302 Q160,300 128,250 Z" fill="url(#jm)" stroke="{O}" stroke-width="7"/>'
    # chevrons rouges
    s += f'<path d="M200,62 L178,88 L200,80 L222,88 Z" fill="#c4141c"/><path d="M150,105 L135,135 L158,118 Z" fill="#c4141c"/><path d="M250,105 L265,135 L242,118 Z" fill="#c4141c"/>'
    for x in (165, 235):
        s += f'<path d="M{x - 22},165 Q{x},150 {x + 22},165 Q{x},188 {x - 22},165 Z" fill="#0b0b0b" stroke="{O}" stroke-width="4"/>'
    for x, y in ((180, 210), (200, 215), (220, 210), (170, 235), (190, 240), (210, 240), (230, 235), (185, 262), (200, 268), (215, 262), (150, 120), (250, 120), (200, 125)):
        s += f'<circle cx="{x}" cy="{y}" r="5" fill="#1b1b1b"/>'
    s += f'<path d="M135,90 Q140,250 180,290" stroke="#e8e2d0" stroke-width="5" fill="none" opacity=".7"/>'
    return s


# ------------------------------------------------------------------ CHUCKY
def chucky():
    s = "<defs>" + rg("cf", "#ffe2c8", "#e0a882", ".45", ".35") + "</defs>"
    # salopette + pull rayé
    s += f'<path d="M50,400 Q60,320 200,315 Q340,320 350,400 Z" fill="#3a6ad0" stroke="{O}" stroke-width="7"/>'
    for i in range(5):
        s += f'<rect x="{80 + i * 50}" y="318" width="25" height="40" fill="#d2141c" opacity=".9"/>'
    s += f'<path d="M120,340 L120,400 M280,340 L280,400" stroke="#2a4a9a" stroke-width="24"/>'
    # cheveux roux
    s += f'<path d="M80,190 Q60,60 200,45 Q340,60 320,190 Q330,120 280,95 Q250,70 200,80 Q140,70 110,110 Q80,140 80,190 Z" fill="#e2541c" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M115,140 Q115,85 200,82 Q285,85 285,140 L282,240 Q200,320 118,240 Z" fill="url(#cf)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M110,120 L140,80 L160,115 L185,70 L205,110 L235,72 L250,112 L280,85 L292,125 Q200,100 110,120 Z" fill="#e2541c" stroke="{O}" stroke-width="5"/>'
    for x in (162, 238):
        s += f'<ellipse cx="{x}" cy="175" rx="20" ry="17" fill="#fff" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="177" r="10" fill="#2a7ad8"/><circle cx="{x}" cy="177" r="5" fill="{O}"/>'
    s += f'<path d="M138,150 L185,165 M262,150 L215,165" stroke="#a0400e" stroke-width="8" stroke-linecap="round"/>'
    for x, y in ((140, 215), (150, 225), (130, 228), (255, 212), (265, 226), (248, 226), (200, 200)):
        s += f'<circle cx="{x}" cy="{y}" r="3.5" fill="#b8642a"/>'
    # cicatrices
    s += f'<path d="M230,110 L280,220" stroke="#8a2a2a" stroke-width="5"/>'
    for i in range(6):
        y = 120 + i * 18
        x = 235 + i * 8.5
        s += f'<path d="M{x - 9},{y + 4} L{x + 9},{y - 4}" stroke="#2a1a1a" stroke-width="3"/>'
    s += f'<path d="M150,255 Q200,285 250,255 Q240,275 200,280 Q160,275 150,255 Z" fill="#5a0e14" stroke="{O}" stroke-width="4"/>'
    s += rangee(165, 235, 257, 6, 9)
    return s


# ------------------------------------------------------------------ SLENDER MAN
def slenderman():
    s = "<defs>" + rg("sh", "#ffffff", "#c8c8cc", ".45", ".35") + "</defs>"
    for i, (x0, x1, y1) in enumerate(((150, 20, 60), (140, 30, 230), (250, 380, 80), (260, 370, 250), (170, 60, 380), (230, 340, 380))):
        s += f'<path d="M{x0},250 Q{(x0 + x1) / 2 + (40 if i % 2 else -40)},{(250 + y1) / 2} {x1},{y1}" stroke="#0a0a0a" stroke-width="14" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M80,400 L110,260 Q200,230 290,260 L320,400 Z" fill="#141416" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M180,250 L200,310 L220,250 Z" fill="#ffffff" stroke="{O}" stroke-width="4"/><path d="M193,262 L200,400 L207,262 Z" fill="#b8101a" stroke="{O}" stroke-width="3"/>'
    s += f'<path d="M150,250 L200,330 L250,250" stroke="#2a2a2e" stroke-width="6" fill="none"/>'
    s += f'<ellipse cx="200" cy="140" rx="78" ry="105" fill="url(#sh)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M165,120 Q170,140 165,165 M235,120 Q230,140 235,165" stroke="#b0b0b6" stroke-width="5" fill="none" opacity=".6"/>'
    return s


# ------------------------------------------------------------------ LOUP-GAROU (détaillé)
def loup_garou():
    s = "<defs>" + rg("lw", "#8a7462", "#2e241e", ".5", ".35") + rg("lm", "#c9ae92", "#7a6048", ".5", ".3") + "</defs>"
    for sg in (-1, 1):
        s += f'<path d="M{200 + sg * 95},170 L{200 + sg * 140},25 L{200 + sg * 30},110 Z" fill="url(#lw)" stroke="{O}" stroke-width="7"/>'
        s += f'<path d="M{200 + sg * 92},150 L{200 + sg * 122},60 L{200 + sg * 55},118 Z" fill="#5a3a3a"/>'
    # touffes de poils
    s += f'<path d="M50,260 L20,235 L55,225 L25,190 L70,190 L60,150 L110,130 Q200,70 290,130 L340,150 L330,190 L375,190 L345,225 L380,235 L350,260 Q330,340 200,370 Q70,340 50,260 Z" fill="url(#lw)" stroke="{O}" stroke-width="8"/>'
    # museau
    s += f'<path d="M130,215 Q200,180 270,215 L262,320 Q200,355 138,320 Z" fill="url(#lm)" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M172,215 Q200,200 228,215 Q225,240 200,244 Q175,240 172,215 Z" fill="{O}"/><circle cx="190" cy="214" r="5" fill="#6a6a6a"/>'
    s += f'<path d="M200,244 L200,262" stroke="{O}" stroke-width="5"/>'
    s += f'<path d="M145,265 Q200,250 255,265 L245,318 Q200,345 155,318 Z" fill="#5a0e14" stroke="{O}" stroke-width="5"/>'
    s += rangee(150, 250, 266, 7, 14) + rangee(158, 242, 318, 6, 12, True)
    s += dents([(150, 166, 266), (234, 250, 266)], 32)
    for x in (148, 252):
        s += f'<path d="M{x - 26},172 Q{x},158 {x + 26},172 Q{x},188 {x - 26},172 Z" fill="#ffd21f" stroke="{O}" stroke-width="4"/><ellipse cx="{x}" cy="173" rx="4" ry="9" fill="{O}"/>'
    s += f'<path d="M115,150 L180,170 M285,150 L220,170" stroke="{O}" stroke-width="10" stroke-linecap="round"/>'
    return s


MONSTRES = {
    "godzilla": ("GODZILLA", "#14303a", godzilla, "Godzilla ! Cent mètres de haut, et il crache du feu atomique.", "Godzilla"),
    "venom": ("VENOM", "#14161f", None, "Venom. Des crocs partout, et il a toujours faim.", "Venom"),
    "xenomorphe": ("XÉNOMORPHE", "#0f1a20", xenomorphe, "Le xénomorphe d'Alien. Il a du sang acide… et une deuxième mâchoire.", "le xénomorphe"),
    "predator": ("PREDATOR", "#1a3a20", predator, "Le Predator. Il est invisible, et il chasse pour le plaisir.", "le Predator"),
    "pennywise": ("GRIPPE-SOU", "#4a0f14", pennywise, "Grippe-Sou, le clown de Ça. Il connaît toutes tes peurs.", "Grippe-Sou"),
    "freddy": ("FREDDY", "#3a1010", freddy, "Freddy Krueger. Il t'attaque dans tes rêves… alors ne t'endors pas.", "Freddy Krueger"),
    "jason": ("JASON", "#1a2418", jason, "Jason. Il ne court jamais… mais il te rattrape toujours.", "Jason"),
    "chucky": ("CHUCKY", "#1a2a5a", chucky, "Chucky ! Une poupée… avec un couteau.", "Chucky"),
    "slenderman": ("SLENDER MAN", "#1a1a24", slenderman, "Slender Man. Si tu le vois, c'est déjà trop tard.", "Slender Man"),
    "loup_garou": ("LOUP-GAROU", "#3a2350", loup_garou, "Un loup-garou ! Deux mètres de muscles, et il court plus vite que toi.", "un loup-garou"),
}


import heros as _H
MONSTRES["venom"] = ("VENOM", "#14161f", _H.venom, MONSTRES["venom"][3], "Venom")

# roue du bas : ceux qui viennent te sauver (héros + monstres mélangés)
SAUVEURS = {
    "hulk": ("HULK", "#1f4a1a", _H.hulk, "Hulk ! Plus il est en colère, plus il est fort.", "Hulk"),
    "superman": ("SUPERMAN", "#13235a", _H.superman, "Superman ! Il vole, et rien ne peut le blesser.", "Superman"),
    "goku": ("GOKU", "#5a2a0a", _H.goku, "Goku ! Il peut détruire une planète d'un seul coup.", "Goku"),
    "spiderman": ("SPIDER-MAN", "#4a0a10", _H.spiderman, "Spider-Man ! Rapide, agile, et il te tire de là avec sa toile.", "Spider-Man"),
    "batman": ("BATMAN", "#1a1a22", _H.batman, "Batman. Pas de super-pouvoirs… mais toujours un plan.", "Batman"),
    "ironman": ("IRON MAN", "#5a0a10", _H.ironman, "Iron Man ! Une armure pleine de missiles.", "Iron Man"),
    "godzilla": MONSTRES["godzilla"],
    "predator": MONSTRES["predator"],
    "loup_garou": MONSTRES["loup_garou"],
    "venom": MONSTRES["venom"],
}