"""Icônes 400x400 : Venom (tueur) et héros / sauveurs, dessinés en code SVG."""
from monstres import st, rg, lg, rangee, dents, O


def venom():
    s = "<defs>" + rg("vn", "#3a3f55", "#05060a", ".45", ".3") + "</defs>"
    s += f'<path d="M60,180 Q60,40 200,30 Q340,40 340,180 Q345,300 260,370 Q200,395 140,370 Q55,300 60,180 Z" fill="url(#vn)" stroke="{O}" stroke-width="8"/>'
    for sx in (-1, 1):
        s += f'<path d="M{200 + sx * 20},150 Q{200 + sx * 70},70 {200 + sx * 135},105 Q{200 + sx * 130},180 {200 + sx * 60},200 Q{200 + sx * 25},190 {200 + sx * 20},150 Z" fill="#f4f6fb" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M90,230 Q200,200 310,230 Q300,330 200,350 Q100,330 90,230 Z" fill="#7a0e1e" stroke="{O}" stroke-width="6"/>'
    s += rangee(95, 305, 232, 12, 34) + rangee(110, 290, 336, 10, 30, True)
    s += f'<path d="M190,300 Q170,360 120,380 Q160,330 175,290 Z" fill="#d0283c" stroke="{O}" stroke-width="5"/>'
    s += f'<path d="M110,90 Q160,50 220,48" stroke="#8a93b8" stroke-width="9" fill="none" opacity=".5" stroke-linecap="round"/>'
    return s


def hulk():
    s = "<defs>" + rg("hk", "#7fd05a", "#2f7a26", ".45", ".35") + "</defs>"
    s += f'<path d="M20,400 Q30,300 120,280 L280,280 Q370,300 380,400 Z" fill="url(#hk)" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M130,300 L130,400 M270,300 L270,400 M150,330 Q200,350 250,330" stroke="#2a5a1e" stroke-width="6" fill="none"/>'
    s += f'<path d="M95,150 Q95,50 200,45 Q305,50 305,150 L300,250 Q260,300 200,302 Q140,300 100,250 Z" fill="url(#hk)" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M85,170 L95,70 Q140,20 200,30 Q270,20 305,70 L315,170 L290,110 L250,90 L215,110 L180,85 L140,110 L105,100 Z" fill="#1b1714" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M110,150 L185,175 M290,150 L215,175" stroke="{O}" stroke-width="14" stroke-linecap="round"/>'
    for x in (155, 245):
        s += f'<ellipse cx="{x}" cy="185" rx="16" ry="9" fill="#fff" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="186" r="5" fill="#3a8a2a"/>'
    s += f'<path d="M140,235 Q200,220 260,235 L250,275 Q200,290 150,275 Z" fill="#4a0e10" stroke="{O}" stroke-width="5"/>'
    s += f'<rect x="152" y="238" width="96" height="14" fill="#f1ecd8"/><rect x="156" y="262" width="88" height="10" fill="#f1ecd8"/>'
    return s


def superman():
    s = "<defs>" + rg("sp", "#ffd9b8", "#e0a882", ".45", ".35") + "</defs>"
    s += f'<path d="M30,400 Q40,300 200,290 Q360,300 370,400 Z" fill="#2a4fd0" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M140,310 L260,310 L290,345 L200,400 L110,345 Z" fill="#f2d24a" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M150,322 L250,322 L270,345 L200,388 L130,345 Z" fill="#d2141c"/>'
    s += f'<text x="200" y="362" font-size="56" font-family="Arial Black,Arial" font-weight="900" fill="#f2d24a" text-anchor="middle">S</text>'
    s += f'<path d="M30,330 Q20,260 60,250 L120,300 Z M370,330 Q380,260 340,250 L280,300 Z" fill="#c4141c" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M115,140 Q115,60 200,58 Q285,60 285,140 L280,240 Q200,300 120,240 Z" fill="url(#sp)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M108,150 Q100,50 200,42 Q300,50 292,150 Q280,90 230,90 Q190,70 150,100 Q120,110 108,150 Z" fill="#141826" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M190,95 Q175,120 195,135" stroke="#141826" stroke-width="12" fill="none" stroke-linecap="round"/>'
    for x in (160, 240):
        s += f'<ellipse cx="{x}" cy="170" rx="14" ry="10" fill="#fff" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="171" r="6" fill="#2a6ad8"/>'
    s += f'<path d="M140,148 L180,152 M260,148 L220,152" stroke="#141826" stroke-width="8" stroke-linecap="round"/>'
    s += f'<path d="M165,228 Q200,245 235,228" stroke="{O}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return s


def goku():
    s = "<defs>" + rg("gk", "#ffe0c0", "#e8b68f", ".45", ".35") + "</defs>"
    s += f'<path d="M30,400 Q40,300 200,290 Q360,300 370,400 Z" fill="#f07a1a" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M150,290 L200,350 L250,290" fill="#2a4fd0" stroke="{O}" stroke-width="6"/>'
    pics = [(60, 200), (20, 120), (90, 130), (60, 40), (140, 80), (170, 0), (220, 70), (280, 10), (290, 90), (370, 60), (330, 140), (390, 170), (330, 200)]
    d = "M110,190 " + " ".join(f"L{x},{y}" for x, y in pics) + " L300,190 Z"
    s += f'<path d="{d}" fill="#141210" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M115,150 Q115,90 200,88 Q285,90 285,150 L280,240 Q200,300 120,240 Z" fill="url(#gk)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M110,170 L140,110 L160,150 L185,100 L205,150 L235,105 L250,150 L280,115 L292,170 Q200,120 110,170 Z" fill="#141210" stroke="{O}" stroke-width="5"/>'
    for x in (160, 240):
        s += f'<path d="M{x - 20},186 Q{x},170 {x + 20},186 Q{x},200 {x - 20},186 Z" fill="#fff" stroke="{O}" stroke-width="4"/><circle cx="{x}" cy="186" r="6" fill="{O}"/>'
    s += f'<path d="M138,168 L182,176 M262,168 L218,176" stroke="{O}" stroke-width="8" stroke-linecap="round"/>'
    s += f'<path d="M170,236 Q200,250 232,232" stroke="{O}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return s


def spiderman():
    s = "<defs>" + rg("sm", "#ff4a4a", "#a0101a", ".45", ".35") + "</defs>"
    s += f'<path d="M30,400 Q40,300 200,290 Q360,300 370,400 Z" fill="url(#sm)" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M80,140 Q80,30 200,28 Q320,30 320,140 Q325,260 250,320 Q200,345 150,320 Q75,260 80,140 Z" fill="url(#sm)" stroke="{O}" stroke-width="8"/>'
    for i in range(7):
        a = -90 + i * 30
        import math
        x2, y2 = 200 + 200 * math.cos(math.radians(a + 90)), 180 + 200 * math.sin(math.radians(a + 90))
    web = ""
    for x2, y2 in ((200, 20), (90, 60), (310, 60), (60, 190), (340, 190), (110, 320), (290, 320), (200, 345)):
        web += f'<path d="M200,190 L{x2},{y2}" stroke="#4a0a0e" stroke-width="3"/>'
    for r in (50, 95, 140):
        web += f'<ellipse cx="200" cy="190" rx="{r}" ry="{r * 1.1}" stroke="#4a0a0e" stroke-width="3" fill="none"/>'
    s += f'<g clip-path="url(#c)">{web}</g>'
    s = s.replace("<defs>", '<defs><clipPath id="c"><path d="M80,140 Q80,30 200,28 Q320,30 320,140 Q325,260 250,320 Q200,345 150,320 Q75,260 80,140 Z"/></clipPath>')
    for sx in (-1, 1):
        s += f'<path d="M{200 + sx * 25},170 Q{200 + sx * 70},100 {200 + sx * 120},130 Q{200 + sx * 110},210 {200 + sx * 40},215 Z" fill="#f4f6fb" stroke="{O}" stroke-width="9"/>'
    return s


def batman():
    s = f'<path d="M20,400 Q30,280 200,270 Q370,280 380,400 Z" fill="#2a2a32" stroke="{O}" stroke-width="7"/>'
    s += f'<path d="M150,330 Q200,300 250,330 Q230,345 200,338 Q170,345 150,330 Z" fill="#f2d24a" stroke="{O}" stroke-width="4"/><path d="M165,330 Q200,315 235,330 Q215,338 200,333 Q185,338 165,330 Z" fill="{O}"/>'
    s += f'<path d="M110,60 L130,10 L160,70 Q200,60 240,70 L270,10 L290,60 Q300,160 290,210 L110,210 Q100,160 110,60 Z" fill="#22222a" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M110,200 L290,200 L280,260 Q200,300 120,260 Z" fill="#f2c9a0" stroke="{O}" stroke-width="7"/>'
    for sx in (-1, 1):
        s += f'<path d="M{200 + sx * 20},150 L{200 + sx * 75},138 L{200 + sx * 70},165 Z" fill="#fff" stroke="{O}" stroke-width="4"/>'
    s += f'<path d="M165,240 L235,240" stroke="{O}" stroke-width="6" stroke-linecap="round"/>'
    return s


def ironman():
    s = "<defs>" + lg("im", "#e0242c", "#7a0a10") + lg("ig", "#ffe27a", "#d0a020") + "</defs>"
    s += f'<path d="M30,400 Q40,300 200,290 Q360,300 370,400 Z" fill="url(#im)" stroke="{O}" stroke-width="7"/>'
    s += f'<circle cx="200" cy="360" r="26" fill="#bff8ff" stroke="{O}" stroke-width="6"/>'
    s += f'<path d="M100,130 Q100,40 200,35 Q300,40 300,130 L290,240 Q250,300 200,305 Q150,300 110,240 Z" fill="url(#im)" stroke="{O}" stroke-width="8"/>'
    s += f'<path d="M130,140 L270,140 L262,220 L240,270 L160,270 L138,220 Z" fill="url(#ig)" stroke="{O}" stroke-width="6"/>'
    for sx in (-1, 1):
        s += f'<path d="M{200 + sx * 22},168 L{200 + sx * 62},162 L{200 + sx * 58},180 L{200 + sx * 24},182 Z" fill="#dffbff" stroke="{O}" stroke-width="4"/>'
    s += f'<path d="M170,240 L230,240" stroke="{O}" stroke-width="5"/><path d="M200,140 L200,90" stroke="#7a0a10" stroke-width="6"/>'
    return s
