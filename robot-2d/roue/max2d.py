"""max2d : boîte à outils « qualité max » (validée le 22 déc. 2026 sur le Skinwalker). Tout est dessiné en code, jamais d'IA d'image.
Décors : Cv (toile x2) + matières. Personnages : perso(). Créatures : relief() sur un calque. Atmosphère : brume, pluie, poussière, faisceau."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
W, H = 1080, 1920
WIN = (90, 330, 990, 1180)
NOW = 0.0
PARLE = 0.0      # force de la voix de la créature sur cette image (0 à 1) : pour faire bouger sa tête et ses yeux
DIT = .5         # moment (0 à 1) où la créature parle dans la phrase
def segment(shots, i, e, u):
    """SHOTS = {phrase: [(moment, fonction ou None)]} -> (fonction, secondes depuis le début du plan, avancement 0 à 1)"""
    L = shots.get(i)
    if not L: return None, e, u
    L = sorted(((DIT if a == "dit" else a), n, f) for n, (a, f) in enumerate(L)); d = e / u if u > 0 else 4.0
    k = max((j for j, x in enumerate(L) if x[0] <= u + 1e-6), default=0); u0 = L[k][0]; u1 = L[k + 1][0] if k + 1 < len(L) else 1.0
    return L[k][2], max(0.0, (u - u0) * d), min(1.0, max(0.0, (u - u0) / max(1e-3, u1 - u0)))
def horloge(t):
    global NOW
    NOW = t
def mix(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
def jit(c, r, a): v = r.uniform(-a, a); return tuple(int(max(0, min(255, x + v))) for x in c)

class Cv:
    """toile x2, dessin en coordonnées 1x, couleurs RGB ou RGBA (alpha mélangé)"""
    def __init__(s, w=W, h=H, col=(0, 0, 0), im=None):
        s.im = im or Image.new("RGB", (w * 2, h * 2), col); s.d = ImageDraw.Draw(s.im, "RGBA"); s.w, s.h = w, h
    def re(s): s.d = ImageDraw.Draw(s.im, "RGBA")
    def r(s, a, c, **k): s.d.rectangle([v * 2 for v in a], fill=c, **k)
    def rr(s, a, rad, c, o=None, w=1): s.d.rounded_rectangle([v * 2 for v in a], radius=rad * 2, fill=c, outline=o, width=int(w * 2))
    def e(s, a, c, o=None, w=1): s.d.ellipse([v * 2 for v in a], fill=c, outline=o, width=int(w * 2))
    def p(s, a, c): s.d.polygon([(x * 2, y * 2) for x, y in a], fill=c)
    def l(s, a, w, c): s.d.line([(x * 2, y * 2) for x, y in a], width=max(1, int(w * 2)), fill=c, joint="curve")
    def arc(s, a, b, e, c, w): s.d.arc([v * 2 for v in a], b, e, fill=c, width=int(w * 2))
    def grad(s, a, c0, c1, horiz=False):
        x0, y0, x1, y1 = [int(v * 2) for v in a]; n = (x1 - x0) if horiz else (y1 - y0); g = np.linspace(0, 1, n)[:, None]
        v = (np.array(c0) * (1 - g) + np.array(c1) * g).astype(np.uint8)
        v = np.repeat(v[None, :, :], y1 - y0, 0) if horiz else np.repeat(v[:, None, :], x1 - x0, 1)
        s.im.paste(Image.fromarray(v), (x0, y0)); s.re()
    def soft(s, fn, blur, col=(0, 0, 0), a=0.5):
        """forme floue : ombre (noir) ou lueur (couleur)"""
        m = Image.new("L", (s.w, s.h), 0); fn(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(blur)).resize(s.im.size, Image.BILINEAR).point(lambda v: int(v * a))
        s.im.paste(Image.new("RGB", s.im.size, col), (0, 0), m); s.re()
    def light(s, lamps, amb, glow=0.0):
        """lamps = (x, y, rx, ry, (r,g,b), force) ; multiplie l'image par la carte de lumière"""
        yy, xx = np.mgrid[0:s.h // 4, 0:s.w // 4] * 4.0; m = np.zeros((s.h // 4, s.w // 4, 3), np.float32) + np.array(amb, np.float32)
        for x, y, rx, ry, c, f in lamps: m += (np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)) * f)[..., None] * np.array(c, np.float32)
        m = (m.clip(0, 2.0) * 127).astype(np.uint8); m = np.asarray(Image.fromarray(m).resize(s.im.size, Image.BICUBIC)).astype(np.float32) / 127
        a = np.asarray(s.im).astype(np.float32) * m; s.im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); s.re()
    def noise(s, k=6, seed=1, box=None):
        n = np.random.default_rng(seed).normal(0, k, (s.h, s.w, 1)).astype(np.float32); big = np.asarray(Image.fromarray(np.random.default_rng(seed + 1).integers(0, 255, (s.h // 60, s.w // 60), np.uint8)).resize((s.w, s.h), Image.BICUBIC)).astype(np.float32)[..., None]
        n = n + (big - 128) / 128 * k * 1.2; n = np.repeat(np.repeat(n, 2, 0), 2, 1); s.im = Image.fromarray((np.asarray(s.im).astype(np.float32) + n).clip(0, 255).astype(np.uint8)); s.re()
    def out(s): return s.im.resize((s.w, s.h), Image.LANCZOS)

# ---------- matières ----------
def wood(c, x0, y0, x1, y1, base, vert=False, seed=0, n=None, bev=True):
    r = np.random.default_rng(seed); c.r((x0, y0, x1, y1), base); L, T = (y1 - y0, x1 - x0) if vert else (x1 - x0, y1 - y0); n = n or max(4, int(T / 3.2))
    for i in range(n):
        t = r.uniform(0, T); a = r.uniform(0, L * 0.6); b = min(L, a + r.uniform(L * 0.2, L)); am = r.uniform(0.3, 2.2); ph = r.uniform(0, 6)
        col = mix(base, (0, 0, 0), r.uniform(0.08, 0.32)) if r.random() < 0.68 else mix(base, (255, 225, 170), r.uniform(0.05, 0.18))
        pts = [(u, min(T, max(0, t + am * math.sin(u / 60 + ph)))) for u in np.linspace(a, b, 9)]
        c.l([(x0 + v, y0 + u) if vert else (x0 + u, y0 + v) for u, v in pts], r.uniform(0.4, 1.3), col)
    for _ in range(int(L * T / 42000)):
        u, v = r.uniform(20, max(21, L - 20)), r.uniform(6, max(7, T - 6))
        for q in (7, 4.5, 2): X, Y = (x0 + v, y0 + u) if vert else (x0 + u, y0 + v); a, b = (q * 0.7, q * 1.5) if vert else (q * 1.5, q * 0.7); c.e((X - a, Y - b, X + a, Y + b), mix(base, (0, 0, 0), 0.5 - q * 0.04))
    if bev: c.l([(x0, y0 + 1), (x1, y0 + 1)], 1.6, mix(base, (255, 230, 180), 0.35)); c.l([(x0, y1 - 1), (x1, y1 - 1)], 1.8, mix(base, (0, 0, 0), 0.5)); c.l([(x0 + 1, y0), (x0 + 1, y1)], 1.2, mix(base, (255, 230, 180), 0.2)); c.l([(x1 - 1, y0), (x1 - 1, y1)], 1.4, mix(base, (0, 0, 0), 0.4))
def paper(c, x0, y0, x1, y1, base, ink, ink2, seed=0, gx=92, gy=112):
    r = np.random.default_rng(seed); c.r((x0, y0, x1, y1), base)
    x = x0
    while x < x1: c.r((x, y0, min(x1, x + gx / 2), y1), mix(base, ink, 0.10)); c.l([(x, y0), (x, y1)], 0.8, mix(base, ink, 0.35)); c.l([(x + 3.5, y0), (x + 3.5, y1)], 0.5, mix(base, ink, 0.25)); x += gx
    j = 0; y = y0 - 20
    while y < y1 + gy:
        x = x0 + (gx / 2 if j % 2 else 0) + gx * 0.25
        while x < x1:
            a = r.uniform(-0.12, 0.12); X, Y = x + r.uniform(-1, 1), y + r.uniform(-1, 1)
            c.l([(X, Y + 34), (X + 3 + a * 20, Y + 16), (X, Y)], 1.5, mix(base, ink, 0.75))
            for sx, yy, rr in ((-1, 26, 11), (1, 20, 12), (-1, 13, 9), (1, 8, 8)): c.p([(X, Y + yy), (X + sx * rr * 0.6, Y + yy - 8), (X + sx * rr * 1.5, Y + yy - 7), (X + sx * rr * 0.8, Y + yy + 1)], mix(base, ink, 0.6))
            for k in range(5): u = k * 1.257 + a; c.e((X + math.cos(u) * 5.5 - 4.6, Y - 6 + math.sin(u) * 5.5 - 4.6, X + math.cos(u) * 5.5 + 4.6, Y - 6 + math.sin(u) * 5.5 + 4.6), mix(base, ink2, 0.7))
            c.e((X - 3, Y - 9, X + 3, Y - 3), mix(base, (240, 210, 120), 0.6)); x += gx
        y += gy / 2; j += 1
def cloth_fold(c, pts_top, pts_bot, col, n, seed):   # tissu qui pend
    r = np.random.default_rng(seed); (a, y0), (b, _) = pts_top; (A, y1), (B, _) = pts_bot; c.p([(a, y0), (b, y0), (B, y1), (A, y1)], col)
    for i in range(n):
        u = (i + r.uniform(0.2, 0.8)) / n; w = r.uniform(5, 13); x0, x1 = a + (b - a) * u, A + (B - A) * u; dk = i % 2 == 0
        c.p([(x0 - 1, y0), (x0 + 2, y0), (x1 + w / 2, y1), (x1 - w / 2, y1)], (0, 0, 0, 62) if dk else (255, 235, 200, 34))
def pine(c, x, by, h, col, seed):
    r = np.random.default_rng(seed); c.r((x - h * 0.013, by - h * 0.9, x + h * 0.013, by), mix(col, (0, 0, 0), 0.4)); n = 26
    for i in range(n):
        u = i / n; y = by - h * (1 - u * 0.90); w = h * (0.015 + 0.20 * u) * r.uniform(0.75, 1.15); dr = h * (0.03 + 0.05 * u)
        for s in (-1, 1):
            pts = [(x, y - h * 0.02)]; m = 5 + int(u * 5)
            for k in range(1, m + 1): X = x + s * w * k / m; Y = y + dr * (k / m) ** 1.3; pts += [(X, Y), (X - s * w / m * 0.45, Y + h * r.uniform(0.014, 0.034))]
            pts.append((x, y + dr * 0.8)); c.p(pts, jit(mix(col, (0, 0, 0), r.uniform(0, 0.25)), r, 3))
def grass(c, x0, x1, y0, y1, fn, seed, dens=1.0, lean=0.0):
    r = np.random.default_rng(seed); y = y0
    while y < y1:
        k = (y - y0) / (y1 - y0); ln = 5 + 30 * k; step = (2.4 + 6.5 * k) / dens; x = x0 + r.uniform(0, step)
        while x < x1:
            b = r.uniform(-0.35, 0.35) + lean; l_ = ln * r.uniform(0.55, 1.25); co = jit(fn(x, y), r, 9)
            c.l([(x, y), (x + b * l_ * 0.4, y - l_ * 0.6), (x + b * l_, y - l_)], 0.6 + 1.1 * k, co); x += step * r.uniform(0.6, 1.4)
        y += 2.2 + 6.5 * k
def flowerpot(c, x, y, s, seed, leaf=(70, 112, 58)):
    r = np.random.default_rng(seed)
    for i in range(34):
        a = r.uniform(-2.7, -0.45); l_ = r.uniform(34, 92) * s; X, Y = x + math.cos(a) * l_, y - 44 * s + math.sin(a) * l_; c.l([(x, y - 44 * s), ((x + X) / 2 + 3, (y - 44 * s + Y) / 2 - 6), (X, Y)], 1.2, mix(leaf, (0, 0, 0), 0.4)); q = r.uniform(6, 12) * s
        c.p([(X - q, Y), (X, Y - q * 0.75), (X + q, Y), (X, Y + q * 0.75)], jit(leaf, r, 22)); c.l([(X - q, Y), (X + q, Y)], 0.7, mix(leaf, (255, 255, 200), 0.3))
    c.p([(x - 30 * s, y - 44 * s), (x + 30 * s, y - 44 * s), (x + 22 * s, y), (x - 22 * s, y)], (168, 88, 58)); c.r((x - 34 * s, y - 54 * s, x + 34 * s, y - 42 * s), (186, 102, 68)); c.p([(x + 8 * s, y - 42 * s), (x + 30 * s, y - 42 * s), (x + 22 * s, y), (x + 8 * s, y)], (0, 0, 0, 60)); c.l([(x - 22 * s, y - 38 * s), (x - 17 * s, y - 6 * s)], 2 * s, (255, 220, 190, 90))
def stick(c, x, y, h, col, w=3, bad=False):   # dessin d'enfant
    c.e((x - h * .13, y - h, x + h * .13, y - h * .74), None, col, w * .5); c.l([(x, y - h * .74), (x, y - h * .35)], w, col); c.l([(x - h * .14, y), (x, y - h * .35), (x + h * .14, y)], w, col)
    c.l([(x - h * .2, y - h * .45), (x, y - h * .64), (x + h * .2, y - h * .82 if not bad else y - h * .86)], w, col)
    if bad: c.l([(x + h * .2, y - h * .86), (x + h * .28, y - h * .5)], w, col)
def frame_photo(c, x0, y0, x1, y1, seed, kind=0):
    c.soft(lambda d: d.rectangle([x0 + 6, y0 + 9, x1 + 8, y1 + 12], fill=255), 7, a=0.55); wood(c, x0, y0, x1, y1, (112, 70, 40), seed=seed); c.r((x0 + 11, y0 + 11, x1 - 11, y1 - 11), (216, 206, 184)); c.grad((x0 + 19, y0 + 19, x1 - 19, y1 - 19), (150, 168, 160), (126, 132, 96))
    m = (x0 + x1) / 2; b = y1 - 19
    for x, h, s in ((m + 13, 72, (150, 60, 48)), (m - 19, 46, (64, 104, 120))):
        c.rr((x - h * .16, b - h * .62, x + h * .16, b), h * .1, s); c.e((x - h * .16, b - h * .96, x + h * .16, b - h * .62), (240, 240, 236)); c.d.chord([v * 2 for v in (x - h * .165, b - h * .98, x + h * .165, b - h * .66)], 180, 360, fill=(60, 44, 34) if h > 60 else (120, 84, 48))
        for s_ in (-1, 1): c.e((x + s_ * h * .055 - 1.6, b - h * .8 - 1.6, x + s_ * h * .055 + 1.6, b - h * .8 + 1.6), (12, 12, 16))
    c.p([(x0 + 19, y0 + 19), (x0 + 48, y0 + 19), (x0 + 19, y0 + 62)], (255, 255, 255, 46))

# ---------- jardin de nuit (toile 900x850, posée dans les fenêtres) ----------
_G = {}
def garden_night():
    if "n" in _G: return _G["n"]
    w, h, hz = 900, 850, 470; c = Cv(w, h); r = np.random.default_rng(7); c.grad((0, 0, w, hz + 40), (10, 20, 28), (74, 112, 108))
    for _ in range(70): x, y = r.uniform(0, w), r.uniform(0, 210); q = r.uniform(0.4, 1.3); c.e((x - q, y - q, x + q, y + q), (190, 210, 205, int(r.uniform(60, 190))))
    c.soft(lambda d: d.ellipse([640, 20, 860, 240], fill=255), 45, (150, 186, 176), 0.5); c.e((712, 92, 788, 168), (206, 216, 198))
    for a in ((728, 112, 746, 128), (752, 128, 774, 148), (736, 140, 746, 149)): c.e(a, (178, 192, 178))
    for i in range(9): x, y = r.uniform(-60, w), r.uniform(60, 230); ww = r.uniform(180, 380); c.soft(lambda d: [d.ellipse([x + k * ww / 6, y + r.uniform(-12, 12), x + k * ww / 6 + ww / 4, y + r.uniform(20, 44)], fill=255) for k in range(6)], 14, (38, 58, 62), 0.55)
    x = -40
    while x < w + 40: pine(c, x, hz, r.uniform(210, 330), (38, 66, 64), int(r.integers(9999))); x += r.uniform(38, 66)
    c.soft(lambda d: d.rectangle([0, hz - 130, w, hz], fill=255), 40, (92, 132, 124), 0.42); x = -30
    while x < w + 40: pine(c, x, hz + 8, r.uniform(260, 440), (17, 33, 34), int(r.integers(9999))); x += r.uniform(70, 125)
    c.soft(lambda d: d.rectangle([0, hz - 50, w, hz + 6], fill=255), 22, (86, 120, 112), 0.45); c.grad((0, hz, w, h), (24, 42, 34), (30, 46, 30)); x = -6; i = 0
    while x < w:       # clôture : planches de guingois, clous, une planche tombée
        bw = r.uniform(19, 25); t_ = r.uniform(-3, 3); top = hz - r.uniform(58, 70)
        if i != 27:
            co = jit((44, 58, 54), r, 7); c.p([(x, hz + 16), (x + t_, top + 9), (x + bw / 2 + t_, top), (x + bw + t_, top + 9), (x + bw, hz + 16)], co)
            for _ in range(4): u = r.uniform(2, bw - 2); c.l([(x + u, hz + 14), (x + u + t_, top + 14)], 0.6, (0, 0, 0, 70))
            c.l([(x + 1, hz + 15), (x + 1 + t_, top + 10)], 0.9, (150, 184, 170, 90)); [c.e((x + bw / 2 - 1.2, q, x + bw / 2 + 1.2, q + 2.4), (14, 18, 18)) for q in (hz - 42, hz - 8)]
        x += bw + 2.5; i += 1
    for q in (hz - 41, hz - 7): c.r((0, q, w, q + 7), (0, 0, 0, 50))
    def gc(x, y):
        k = (y - hz) / (h - hz); m = math.exp(-((x - 450) / (90 + 200 * k)) ** 2) * (0.25 + 0.75 * k); return mix(mix((30, 58, 46), (42, 70, 42), k), (176, 140, 62), m * 0.8)
    c.soft(lambda d: d.polygon([(385, hz + 90), (515, hz + 90), (690, h), (210, h)], fill=255), 26, (150, 118, 52), 0.55); grass(c, -10, w + 10, hz + 12, h + 30, gc, 3)
    # balançoire
    for a, b in (((70, 690), (118, 400)), ((158, 690), (122, 400)), ((232, 672), (264, 396)), ((306, 672), (268, 396))): c.l([a, b], 7, (40, 34, 30)); c.l([(a[0] - 2, a[1]), (b[0] - 2, b[1])], 1.4, (150, 180, 166, 120))
    c.l([(112, 400), (274, 396)], 8, (46, 38, 32)); c.l([(112, 397), (274, 393)], 1.4, (150, 180, 166, 140))
    for x in (172, 212):
        for k in range(24): y = 402 + k * 9; c.e((x + k * .35 - 1.5, y, x + k * .35 + 1.5, y + 7), None, (110, 122, 116), .6)
    c.p([(170, 618), (230, 612), (232, 622), (172, 629)], (92, 46, 38)); c.soft(lambda d: d.ellipse([90, 676, 300, 704], fill=255), 9, a=0.4)
    # brouette, ballon oublié, dalles
    c.p([(668, 560), (806, 548), (778, 622), (700, 626)], (58, 74, 78)); c.l([(668, 560), (806, 548)], 4, (112, 136, 136)); c.l([(700, 622), (690, 664)], 5, (34, 40, 40)); c.l([(790, 560), (866, 536)], 5, (70, 52, 36)); c.e((746, 604, 806, 664), (20, 24, 24), (64, 76, 74), 3); [c.e((718 + i * 21, 562 + i % 3 * 9, 724 + i * 21, 567 + i % 3 * 9), (108, 62, 40)) for i in range(4)]
    c.e((604, 706, 650, 750), (148, 60, 50)); c.arc((604, 706, 650, 750), 200, 330, (222, 190, 150), 2); c.arc((590, 716, 634, 760), 280, 20, (90, 34, 30), 2); c.soft(lambda d: d.ellipse([596, 738, 666, 758], fill=255), 5, a=0.45)
    for i, (x, y, s) in enumerate(((450, 520, .32), (444, 556, .45), (456, 602, .62), (442, 662, .84), (458, 740, 1.1))): c.e((x - 58 * s, y - 15 * s, x + 58 * s, y + 15 * s), (72, 76, 62)); c.arc((x - 58 * s, y - 15 * s, x + 58 * s, y + 15 * s), 180, 330, (176, 158, 104), 1.6 * s); c.l([(x - 20 * s, y - 6 * s), (x + 4 * s, y + 2 * s), (x + 26 * s, y - 2 * s)], .8, (30, 34, 28))
    grass(c, 330, 570, hz + 60, h, gc, 11, .12); c.noise(3, 2); _G["n"] = c.im; return c.im
def garden_day(w, h, seed=5):
    c = Cv(w, h); r = np.random.default_rng(seed); hz = int(h * .62); c.grad((0, 0, w, hz), (186, 214, 218), (246, 238, 206)); x = -20
    while x < w + 40: pine(c, x, hz, r.uniform(.3, .55) * h, (126, 158, 138), int(r.integers(999))); x += r.uniform(30, 52)
    c.soft(lambda d: d.rectangle([0, hz - 60, w, hz], fill=255), 18, (244, 240, 212), .6); c.grad((0, hz, w, h), (140, 166, 98), (108, 142, 74)); x = -4
    while x < w: b = r.uniform(17, 22); t = r.uniform(-1.5, 1.5); c.p([(x, hz + 14), (x + t, hz - 44), (x + b / 2 + t, hz - 52), (x + b + t, hz - 44), (x + b, hz + 14)], jit((198, 184, 152), r, 9)); c.l([(x + 1, hz + 13), (x + 1, hz - 42)], .8, (120, 104, 80)); x += b + 3
    grass(c, -5, w + 5, hz + 10, h + 26, lambda x, y: mix((150, 176, 98), (92, 130, 62), (y - hz) / (h - hz)), 6); return c.im
def pane(c, box, im, crop=None):
    if crop: im = im.crop([v * 2 for v in crop])
    c.im.paste(im.resize((int((box[2] - box[0]) * 2), int((box[3] - box[1]) * 2)), Image.LANCZOS), (int(box[0] * 2), int(box[1] * 2))); c.re()
def win_frame(c, b, col, t=26, seed=1):
    x0, y0, x1, y1 = b
    for a, v, s in (((x0 - t, y0 - t, x1 + t, y0), False, 1), ((x0 - t, y1, x1 + t, y1 + t * .8), False, 2), ((x0 - t, y0, x0, y1), True, 3), ((x1, y0, x1 + t, y1), True, 4)): wood(c, *a, col, v, seed + s)
    for a in ([(x0, y0), (x1, y0)], [(x0, y0), (x0, y1)]): c.l(a, 5, (0, 0, 0, 110))
    c.l([(x0, y1 - 2), (x1, y1 - 2)], 3, (255, 214, 150, 110)); wood(c, x0 - t - 20, y1 + t * .8, x1 + t + 20, y1 + t * .8 + 17, mix(col, (255, 230, 180), .12), False, seed + 9); c.soft(lambda d: d.rectangle([x0 - t - 12, y1 + t * .8 + 17, x1 + t + 12, y1 + t * .8 + 34], fill=255), 7, a=.5)
def curtain(c, x0, x1, y0, y1, col, side, seed):
    c.soft(lambda d: d.rectangle([x0 - 4, y0, x1 + 12, y1], fill=255), 12, a=.4); q = 24 * side; cloth_fold(c, ((x0, y0), (x1, y0)), ((x0 - q * .2, y1), (x1 + q * .6, y1)), col, 11, seed); r = np.random.default_rng(seed)
    for _ in range(40): x, y = r.uniform(x0 + 8, x1 - 8), r.uniform(y0 + 20, y1 - 20); [c.e((x + math.cos(k * 1.57) * 4 - 2.6, y + math.sin(k * 1.57) * 4 - 2.6, x + math.cos(k * 1.57) * 4 + 2.6, y + math.sin(k * 1.57) * 4 + 2.6), (226, 190, 128, 120)) for k in range(4)]
    c.r((min(x0, x0 - q * .2), y1 - 14, max(x1, x1 + q * .6), y1 - 9), (226, 190, 128, 130))
def tiles(c, x0, y0, x1, y1, s, col, seed):
    r = np.random.default_rng(seed); c.r((x0, y0, x1, y1), mix(col, (0, 0, 0), .45)); y = y0
    while y < y1:
        x = x0
        while x < x1:
            k = jit(col, r, 9); X, Y = min(x1, x + s - 2), min(y1, y + s - 2); c.rr((x, y, X, Y), 2, k); c.l([(x + 3, y + 3), (X - 4, y + 3)], 1.2, (255, 255, 240, 70))
            if r.random() < .14: m = ((x + X) / 2, (y + Y) / 2); [c.e((m[0] + math.cos(q) * 7 - 4, m[1] + math.sin(q) * 7 - 4, m[0] + math.cos(q) * 7 + 4, m[1] + math.sin(q) * 7 + 4), (86, 112, 124, 150)) for q in (0, 1.57, 3.14, 4.71)]
            if r.random() < .05: c.l([(x + 5, y), (x + s * .5, y + s * .5), (x + s * .4, Y)], .7, (30, 20, 16, 170))
            x += s
        y += s
WALLN, INKN = (112, 78, 54), (62, 40, 32)
WARM = (1.0, .80, .52)
def kitchen_low(c, y=1330):
    tiles(c, 0, 1226, W, y, 52, (176, 158, 126), 3); wood(c, 0, y, W, y + 32, (158, 108, 64), seed=5); c.soft(lambda d: d.rectangle([0, y + 32, W, y + 56], fill=255), 9, a=.7)
    for i, x in enumerate((-60, 215, 490, 765, 1040)):
        wood(c, x, y + 40, x + 268, H, (104, 68, 46), True, 20 + i); c.rr((x + 26, y + 74, x + 242, H + 40), 5, None, (54, 34, 24), 3); c.rr((x + 31, y + 79, x + 237, H + 40), 4, None, (156, 108, 72), 1.2); c.e((x + 224, y + 210, x + 242, y + 228), (196, 152, 84)); c.e((x + 228, y + 212, x + 235, y + 219), (255, 232, 180))
def radio(c, x, y):
    c.soft(lambda d: d.ellipse([x - 8, y - 14, x + 186, y + 12], fill=255), 9, a=.6); c.l([(x + 150, y - 100), (x + 214, y - 214)], 2.4, (176, 172, 160)); c.e((x + 211, y - 219, x + 218, y - 212), (206, 202, 190)); c.rr((x, y - 102, x + 176, y - 4), 13, (120, 44, 38)); c.rr((x + 4, y - 99, x + 172, y - 60), 10, (255, 190, 150, 34))
    for i in range(9): c.l([(x + 14, y - 88 + i * 8.6), (x + 94, y - 88 + i * 8.6)], 2.6, (48, 20, 18))
    c.rr((x + 104, y - 90, x + 164, y - 62), 4, (238, 208, 142)); [c.l([(x + 109 + i * 5.6, y - 86), (x + 109 + i * 5.6, y - 80 + (i % 5 == 0) * 6)], .8, (70, 40, 26)) for i in range(10)]; c.l([(x + 136, y - 89), (x + 136, y - 63)], 1.6, (206, 40, 34))
    for q in (118, 150): c.e((x + q - 12, y - 48, x + q + 12, y - 24), (222, 206, 172)); c.l([(x + q, y - 36), (x + q + 6, y - 44)], 2, (90, 50, 40))
    [c.r((x + q, y - 5, x + q + 14, y), (30, 18, 16)) for q in (16, 146)]
def mug(c, x, y, s=1, col=(188, 70, 50)):
    c.soft(lambda d: d.ellipse([x - 40 * s, y - 9 * s, x + 56 * s, y + 9 * s], fill=255), 6, a=.55); c.arc((x + 22 * s, y - 62 * s, x + 58 * s, y - 20 * s), 260, 100, col, 8 * s); c.rr((x - 32 * s, y - 76 * s, x + 32 * s, y), 7 * s, col); c.e((x - 32 * s, y - 83 * s, x + 32 * s, y - 68 * s), mix(col, (0, 0, 0), .35)); c.e((x - 27 * s, y - 80 * s, x + 27 * s, y - 70 * s), (54, 30, 20)); c.p([(x + 10 * s, y - 70 * s), (x + 32 * s, y - 72 * s), (x + 32 * s, y - 4 * s), (x + 12 * s, y)], (0, 0, 0, 55)); c.l([(x - 23 * s, y - 62 * s), (x - 23 * s, y - 14 * s)], 4 * s, (255, 220, 200, 110)); c.p([(x - 6 * s, y - 34 * s), (x - 14 * s, y - 44 * s), (x - 6 * s, y - 50 * s), (x, y - 44 * s), (x + 6 * s, y - 50 * s), (x + 14 * s, y - 44 * s)], (246, 226, 200))
def bg_win():
    c = Cv(); paper(c, 0, 0, W, 1240, WALLN, INKN, (158, 84, 58), 1); r = np.random.default_rng(3)
    for _ in range(6): x, y = r.uniform(0, W), r.uniform(0, 300); c.soft(lambda d: d.ellipse([x, y, x + 150, y + 90], fill=255), 26, (50, 30, 20), .22)
    c.soft(lambda d: d.rectangle([46, 300, 1040, 1240], fill=255), 24, a=.45); pane(c, WIN, garden_night()); win_frame(c, WIN, (178, 130, 80)); kitchen_low(c); c.re()
    c.rr((20, 278, 1060, 292), 7, (84, 56, 36)); c.l([(24, 281), (1056, 281)], 2, (220, 170, 110, 160)); [c.e((q - 15, 270, q + 15, 300), (176, 128, 70)) for q in (18, 1062)]
    curtain(c, 34, 164, 288, 1196, (146, 66, 50), 1, 4); curtain(c, 916, 1046, 288, 1196, (146, 66, 50), -1, 5); [c.e((q - 6, 276, q + 6, 296), None, (206, 160, 90), 2.4) for q in list(range(44, 166, 20)) + list(range(926, 1046, 20))]
    flowerpot(c, 236, 1202, .92, 6); radio(c, 372, 1336); mug(c, 640, 1336); c.rr((704, 1308, 772, 1337), 4, (214, 186, 92)); c.rr((704, 1308, 772, 1318), 4, (96, 134, 90)); [c.e((711 + i * 8, 1323 + i % 2 * 5, 714 + i * 8, 1326 + i % 2 * 5), (168, 136, 58)) for i in range(7)]
    g = c.im.crop([v * 2 for v in WIN]); c.light([(540, 120, 760, 620, WARM, .95), (540, 1420, 700, 330, WARM, .55)], (.40, .34, .36)); c.im.paste(Image.blend(c.im.crop([v * 2 for v in WIN]), g, .8), (WIN[0] * 2, WIN[1] * 2)); c.re()
    c.p([(200, 330), (330, 330), (110, 900), (90, 900), (90, 620)], (255, 214, 150, 12)); c.p([(370, 330), (410, 330), (140, 1080), (120, 1040)], (255, 214, 150, 11)); return c
def bg_two():
    c = Cv(); paper(c, 0, 0, W, H, WALLN, INKN, (158, 84, 58), 1); b = (90, 330, 530, 960); c.soft(lambda d: d.rectangle([50, 300, 570, 1010], fill=255), 22, a=.45); pane(c, b, garden_night(), (154, 0, 747, 850)); win_frame(c, b, (178, 130, 80), 20, 3)
    curtain(c, 48, 118, 292, 980, (146, 66, 50), 1, 4); curtain(c, 502, 572, 292, 980, (146, 66, 50), -1, 5); c.rr((36, 282, 584, 294), 6, (84, 56, 36)); frame_photo(c, 640, 240, 780, 420, 5); frame_photo(c, 846, 286, 986, 446, 6)
    wood(c, 0, 1240, W, 1262, (128, 84, 52), seed=8); r = np.random.default_rng(1)
    for i in range(14): wood(c, i * 80, 1262, i * 80 + 78, H, jit((92, 60, 42), r, 7), True, 40 + i)
    g = c.im.crop([v * 2 for v in b]); c.light([(700, 240, 700, 700, WARM, 1.05), (300, 1500, 700, 500, WARM, .35)], (.36, .31, .33)); c.im.paste(Image.blend(c.im.crop([v * 2 for v in b]), g, .8), (b[0] * 2, b[1] * 2)); c.re(); return c
def coat(c, x, y, w, h, col, seed):
    c.soft(lambda d: d.polygon([(x - w * .3, y + 8), (x + w * .5, y + 8), (x + w * .85, y + h + 10), (x - w * .4, y + h + 10)], fill=255), 12, a=.55); c.p([(x - w * .34, y + 34), (x - 10, y), (x + 10, y), (x + w * .34, y + 34), (x + w * .52, y + h), (x - w * .52, y + h - 8)], col); r = np.random.default_rng(seed)
    for i in range(9): u = r.uniform(-.8, .8); c.p([(x + u * 12, y + 26), (x + u * 14 + 2, y + 26), (x + u * w * .5 + 9, y + h - 4), (x + u * w * .5 - 4, y + h - 4)], (0, 0, 0, 66) if i % 2 else (255, 230, 190, 26))
    c.l([(x, y + 22), (x + 3, y + h - 4)], 1.8, mix(col, (0, 0, 0), .5)); [c.e((x + 7, y + 62 + i * 52, x + 15, y + 70 + i * 52), mix(col, (255, 230, 180), .5)) for i in range(int(h / 62))]; c.p([(x - 20, y + 16), (x, y - 5), (x + 20, y + 16), (x, y + 44)], mix(col, (0, 0, 0), .28)); c.rr((x - w * .40, y + h * .58, x - w * .12, y + h * .76), 3, mix(col, (0, 0, 0), .18), mix(col, (0, 0, 0), .5), 1)
def boot(c, x, y, s, col):
    c.p([(x, y - 52 * s), (x + 27 * s, y - 52 * s), (x + 27 * s, y - 24 * s), (x + 58 * s, y - 16 * s), (x + 63 * s, y), (x, y)], col); c.r((x, y - 5 * s, x + 63 * s, y), (20, 14, 12)); c.l([(x + 4 * s, y - 47 * s), (x + 4 * s, y - 10 * s)], 3 * s, (255, 226, 180, 60)); [c.l([(x + 14 * s, y - (44 - i * 8) * s), (x + 29 * s, y - (41 - i * 8) * s)], 1.2 * s, (220, 200, 160)) for i in range(3)]
DOORG = (62, 88, 74)
def door_panels(c, x0, y0, x1, y1, sk=0):
    """porte moulurée ; sk = fuite (porte ouverte vue de biais)"""
    w = x1 - x0; h = y1 - y0
    def Q(u, v): return (x0 + w * u, y0 + h * v + sk * (1 - u) * (v - .5) * 2)
    r = np.random.default_rng(9); c.p([Q(0, 0), Q(1, 0), Q(1, 1), Q(0, 1)], DOORG)
    for _ in range(150): u = r.uniform(.01, .99); a = r.uniform(0, .8); c.l([Q(u, a), Q(u + r.uniform(-.006, .006), min(1, a + r.uniform(.1, .5)))], r.uniform(.4, 1), (0, 0, 0, 46) if r.random() < .65 else (190, 220, 190, 34))
    for a in ((.11, .05, .46, .40), (.54, .05, .89, .40), (.11, .50, .46, .94), (.54, .50, .89, .94)):
        for q, co in ((0, (28, 44, 36)), (.022, (104, 134, 112)), (.036, (50, 72, 60))): u0, v0, u1, v1 = a[0] + q, a[1] + q * w / h, a[2] - q, a[3] - q * w / h; c.p([Q(u0, v0), Q(u1, v0), Q(u1, v1), Q(u0, v1)], co)
        c.l([Q(a[0], a[3]), Q(a[2], a[3])], 1.6, (140, 168, 140, 120))
    for _ in range(16): u, v = r.uniform(.03, .97), r.uniform(.55, .99); c.p([Q(u, v), Q(u + .02, v - .006), Q(u + .034, v + .004), Q(u + .012, v + .009)], (150, 124, 86, 170))
def floor_persp(c, y0, y1, vx, seed):
    r = np.random.default_rng(seed); c.r((0, y0, W, y1), (92, 60, 38)); n = 17; xs = [vx + (i - n / 2) * 52 for i in range(n + 1)]; k = (y1 - y0) / 230 + 1
    for i in range(n):
        a, b = xs[i], xs[i + 1]; A, B = vx + (a - vx) * k, vx + (b - vx) * k; co = jit((104, 68, 42), r, 12); c.p([(a, y0), (b, y0), (B, y1), (A, y1)], co); c.l([(a, y0), (A, y1)], 1.8, (34, 20, 14)); c.l([(a + 1.5, y0), (A + 4, y1)], .8, (214, 164, 104, 90))
        for _ in range(9): u = r.uniform(.05, .95); v0 = r.uniform(0, .7); v1 = min(1, v0 + r.uniform(.1, .4)); c.l([(a + (b - a) * u + ((A + (B - A) * u) - (a + (b - a) * u)) * v, y0 + (y1 - y0) * v) for v in (v0, v1)], .8, (40, 24, 16, 120))
        v = r.uniform(.2, .9); c.l([(a + (A - a) * v, y0 + (y1 - y0) * v), (b + (B - b) * v, y0 + (y1 - y0) * v)], 1.4, (34, 20, 14))
def rug(c, pts, seed):
    (a, y0), (b, _), (B, y1), (A, _) = pts; c.soft(lambda d: d.polygon([(x + 5, y + 7) for x, y in pts], fill=255), 7, a=.5); P = lambda u, v: (a + (A - a) * v + ((b + (B - b) * v) - (a + (A - a) * v)) * u, y0 + (y1 - y0) * v)
    c.p(pts, (134, 46, 38)); [c.p([P(q, q * .5), P(1 - q, q * .5), P(1 - q, 1 - q * .5), P(q, 1 - q * .5)], co) for q, co in ((.045, (204, 160, 96)), (.058, (70, 36, 42)), (.15, (204, 160, 96)), (.162, (146, 52, 42)))]
    for i in range(12): v = (i + .5) / 12; [c.p([P(u, v - .025), P(u + .03, v), P(u, v + .025), P(u - .03, v)], (214, 170, 104)) for u in (.105, .895)]
    for i in range(5): v = .12 + i * .19; [c.p([P(.5, v - .07 * q), P(.5 + .22 * q, v), P(.5, v + .07 * q), P(.5 - .22 * q, v)], co) for q, co in ((1, (70, 36, 42)), (.76, (210, 160, 92)), (.5, (134, 46, 38)), (.22, (226, 200, 150)))]
    for i in range(46): u = i / 45; x, y = P(u, 1); c.l([(x, y), (x + (i % 3 - 1) * 1.5, y + 11)], 1.2, (206, 178, 128)); x, y = P(u, 0); c.l([(x, y), (x, y - 5)], .9, (206, 178, 128))
def hall_base(opened):
    c = Cv(); paper(c, 0, 0, W, 1420, (126, 92, 64), (70, 46, 38), (150, 84, 62), 6, 100, 124); wood(c, 0, 80, W, 116, (128, 86, 54), seed=2); c.soft(lambda d: d.rectangle([0, 116, W, 150], fill=255), 12, a=.5); r = np.random.default_rng(2)
    for i in range(18): wood(c, i * 62 - 10, 1040, i * 62 + 50, 1396, jit((98, 66, 46), r, 6), True, 60 + i)
    wood(c, 0, 1020, W, 1044, (134, 90, 56), seed=3); wood(c, 0, 1392, W, 1424, (92, 60, 40), seed=4); floor_persp(c, 1420, H, 540, 5); c.soft(lambda d: d.rectangle([300, 490, 782, 1424], fill=255), 20, a=.55)
    for a, v, s in (((322, 500, 758, 544), False, 6), ((322, 544, 356, 1424), True, 7), ((724, 544, 758, 1424), True, 8)): wood(c, *a, (158, 110, 68), v, s)
    if opened:
        c.grad((356, 544, 724, 1424), (7, 13, 18), (28, 48, 46)); g = garden_night().crop((560, 60, 1240, 1700)).resize((736, 1760), Image.LANCZOS); g = Image.blend(g, Image.new("RGB", g.size, (4, 8, 10)), .35); c.im.paste(g, (712, 1088)); c.re()
        c.soft(lambda d: d.rectangle([356, 1000, 724, 1330], fill=255), 40, (96, 132, 126), .4); c.l([(358, 546), (358, 1420)], 5, (0, 0, 0, 160)); door_panels(c, 236, 546, 357, 1422, 44); c.soft(lambda d: d.polygon([(236, 500), (262, 500), (262, 1466), (236, 1466)], fill=255), 9, a=.6)
        c.e((258, 1010, 280, 1034), (222, 164, 84)); c.e((262, 1013, 270, 1021), (255, 236, 180))
    else:
        door_panels(c, 356, 544, 724, 1424); c.l([(357, 545), (357, 1423)], 4, (0, 0, 0, 130)); c.l([(356, 546), (724, 546)], 5, (0, 0, 0, 130)); c.e((530, 700, 550, 720), (190, 140, 74)); c.e((535, 705, 545, 715), (20, 16, 14)); c.rr((478, 950, 602, 976), 4, (178, 130, 66)); c.l([(484, 964), (596, 964)], 2, (70, 44, 22)); c.rr((664, 936, 706, 1082), 9, (166, 114, 54), (232, 186, 106), 1.4); c.e((679, 1036, 691, 1048), (24, 16, 12)); c.p([(682, 1044), (688, 1044), (692, 1064), (678, 1064)], (24, 16, 12))
        c.rr((640, 830, 706, 846), 4, (178, 130, 66)); [c.e((604 + i * 9 - 4, 838 + 12 * math.sin(i / 9 * 3.14), 604 + i * 9 + 4, 845 + 12 * math.sin(i / 9 * 3.14)), None, (206, 160, 92), 1.2) for i in range(9)]
    wood(c, 352, 1412, 728, 1432, (92, 62, 42), seed=9); rug(c, [(318, 1500), (762, 1500), (872, 1800), (208, 1800)], 1)
    c.p([(372, 1438), (708, 1438), (728, 1488), (352, 1488)], (150, 118, 74)); [c.l([(x, 1440), (x + (x - 540) * .06, 1487)], 1.1, jit((112, 84, 50), r, 16)) for x in np.linspace(374, 706, 120)]; c.p([(384, 1443), (696, 1443), (712, 1482), (368, 1482)], (80, 54, 34, 40))
    frame_photo(c, 128, 620, 268, 796, 7); wood(c, 846, 742, 1064, 774, (112, 72, 44), seed=11)
    for x in (884, 958, 1032): c.l([(x, 758), (x, 784), (x + 9, 790)], 5, (198, 150, 82)); c.e((x - 5, 752, x + 5, 762), (240, 200, 130))
    coat(c, 888, 782, 118, 330, (60, 82, 100), 1); coat(c, 1000, 782, 122, 372, (182, 134, 56), 2); [boot(c, x, y, s, co) for x, y, s, co in ((800, 1446, .85, (62, 42, 32)), (838, 1456, .9, (70, 48, 36)), (906, 1452, .62, (170, 60, 48)), (948, 1460, .64, (178, 66, 52)))]
    lx, ly = 836, 640; c.l([(lx + 34, ly + 46), (lx, ly + 52), (lx, ly + 18)], 7, (186, 138, 72)); c.e((lx + 24, ly + 26, lx + 46, ly + 68), (196, 146, 78)); c.p([(lx - 22, ly - 42), (lx + 22, ly - 42), (lx + 38, ly + 16), (lx - 38, ly + 16)], (255, 226, 160)); [c.l([(lx + q * .58, ly - 42), (lx + q, ly + 16)], 1, (206, 150, 84)) for q in range(-34, 39, 9)]
    if opened:
        c.light([(lx, ly, 420, 520, WARM, .85), (540, 1500, 330, 330, (.62, .9, 1.0), .75)], (.26, .27, .32)); c.soft(lambda d: d.polygon([(372, 1432), (708, 1432), (880, 1800), (200, 1800)], fill=255), 24, (120, 170, 176), .20); r = np.random.default_rng(4)
        for i, (x, y, s) in enumerate(((498, 1470, .85), (606, 1514, 1.0), (478, 1580, 1.25), (622, 1716, 1.6), (470, 1764, 1.75))):   # pieds nus mouillés, vers l'intérieur
            m = 1 if i % 2 else -1; col = (12, 22, 26, 225)
            out = [(-9, -40), (0, -45), (9, -40), (11, -26), (9 - m * 3, -10), (15, 4), (16, 14), (8, 20), (-8, 20), (-16, 14), (-15, 4), (-9 - m * 3, -10), (-11, -26)]
            for g, q in (((150, 196, 200, 120), 1.12), (col, 1.0)):
                c.p([(x + u * s * q, y + (v * q) * s * .72) for u, v in out], g)
                for k in range(5): u = m * (-13.5 + k * 6.6); z = (5.2, 4.2, 3.9, 3.6, 3.2)[k] * q; v = 27 - k * 1.7; c.e((x + (u - z) * s, y + (v - z) * s * .72, x + (u + z) * s, y + (v + z) * s * .72), g)
            c.l([(x - 8 * s, y - 24 * s), (x - 8 * s, y - 14 * s)], 2, (206, 236, 236, 170)); c.l([(x - 9 * s, y + 4 * s), (x + 1 * s, y + 2 * s)], 2, (206, 236, 236, 170))
    else: c.light([(lx, ly, 560, 640, WARM, 1.15), (540, 1560, 520, 260, WARM, .35)], (.34, .29, .31))
    c.soft(lambda d: d.ellipse([lx - 130, ly - 130, lx + 130, ly + 130], fill=255), 46, (255, 190, 104), .42); c.noise(3, 3); return c
def rail():     # rampe d'escalier au premier plan, bois tourné (RGBA)
    c = Cv(col=(1, 2, 3)); r = np.random.default_rng(1)
    for i, x in enumerate((6, 198, 412, 635, 880, 1068)):
        w = 25; pr = [(-50, 1.0), (210, 1.0), (226, 1.35), (244, 1.35), (258, .72), (300, .9), (560, 1.28), (800, .9), (850, .7), (866, 1.35), (884, 1.35), (898, .74), (940, .92), (1240, 1.3), (1470, .84), (1490, 1.4), (1510, 1.4), (1530, 1.0), (H, 1.0)]
        c.p([(x - w * q, y) for y, q in pr] + [(x + w * q, y) for y, q in reversed(pr)], (38, 24, 19)); c.l([(x - w * q * .55, y) for y, q in pr], 4, (92, 56, 36)); c.l([(x + w * q * .93, y) for y, q in pr], 3.4, (184, 120, 66) if i > 2 else (120, 76, 46)); [c.l([(x - w * 1.3, y), (x + w * 1.3, y)], 1.8, (12, 8, 7)) for y in (244, 884, 1500)]
        for _ in range(9): y = r.uniform(0, H); c.l([(x + r.uniform(-14, 10), y), (x + r.uniform(-14, 10), y + r.uniform(40, 160))], .8, (20, 12, 10))
    c.p([(0, 1606), (W, 1536), (W, 1640), (0, 1720)], (30, 19, 15)); c.l([(0, 1609), (W, 1539)], 5, (150, 96, 54)); c.l([(0, 1628), (W, 1558)], 2, (66, 42, 30)); im = c.out(); a = np.asarray(im).astype(int); m = Image.fromarray(np.where(np.abs(a - [1, 2, 3]).sum(2) < 5, 0, 255).astype(np.uint8)); im = im.filter(ImageFilter.GaussianBlur(2.2)); im.putalpha(m.filter(ImageFilter.GaussianBlur(2.0))); return im
def bg_out():
    c = Cv(); r = np.random.default_rng(12); c.grad((0, 0, W, 1260), (10, 19, 27), (46, 72, 74))
    for _ in range(60): x, y = r.uniform(0, W), r.uniform(0, 420); q = r.uniform(.6, 1.6); c.e((x - q, y - q, x + q, y + q), (190, 210, 206, int(r.uniform(50, 180))))
    for i in range(8): x, y = r.uniform(-100, W), r.uniform(80, 460); c.soft(lambda d: [d.ellipse([x + k * 62, y + r.uniform(-14, 14), x + k * 62 + 110, y + r.uniform(30, 60)], fill=255) for k in range(6)], 18, (40, 60, 66), .5)
    for x, h, s in ((-20, 760, 1), (1100, 820, 2), (1010, 560, 3), (70, 520, 4)): pine(c, x, 1260, h, (17, 32, 34), s)
    # toit : tuiles
    roof = [(52, 650), (250, 356), (830, 356), (1028, 650)]; c.p(roof, (44, 38, 40)); y = 366
    while y < 652:
        k = (y - 356) / 294; a, b = 250 - 198 * k, 830 + 198 * k; x = a + (int(y / 21) % 2) * 13
        while x < b: c.rr((x, y - 12, min(b, x + 25), y + 13), 7, jit((70, 56, 54), r, 9), (28, 24, 26), .8); x += 27
        y += 21
    c.r((744, 262, 826, 420), (78, 58, 52)); [c.l([(744, 276 + i * 15), (826, 276 + i * 15)], 1.2, (40, 32, 32)) for i in range(10)]; [c.l([(752 + (i % 2) * 14 + j * 28, 276 + i * 15), (752 + (i % 2) * 14 + j * 28, 291 + i * 15)], 1.2, (40, 32, 32)) for i in range(9) for j in range(3)]; c.r((734, 252, 836, 268), (96, 76, 66)); wood(c, 40, 644, 1040, 668, (92, 84, 80), seed=3)
    y = 668; i = 0                          # briques
    c.r((104, 668, 976, 1262), (46, 38, 38))
    while y < 1262:
        x = 104 - (i % 2) * 22
        while x < 976: c.r((max(104, x), y, min(976, x + 42), y + 15), jit((104, 78, 68), r, 13)); x += 45
        y += 18; i += 1
    for q in ((104, 668, 300, 860), (700, 1130, 976, 1262)): c.soft(lambda d: d.ellipse(q, fill=255), 30, (104, 102, 96), .5)
    c.r((116, 668, 130, 1262), (66, 74, 78)); c.l([(119, 668), (119, 1262)], 2, (150, 170, 172, 130)); [c.r((111, q, 135, q + 7), (50, 56, 60)) for q in (740, 940, 1140)]
    for _ in range(560):                    # lierre
        u = r.beta(1.2, 2.2); x = 976 - u * 190 + r.normal(0, 12); y = 1262 - r.uniform(0, 1) * (560 - 380 * u); q = r.uniform(5, 10); c.p([(x, y - q), (x + q, y - q * .2), (x + q * .5, y + q), (x - q * .5, y + q), (x - q, y - q * .2)], jit((42, 70, 50), r, 13)); c.l([(x, y - q * .7), (x, y + q * .8)], .6, (104, 134, 100, 130))
    b = (326, 766, 754, 1094); c.soft(lambda d: d.rectangle([270, 710, 810, 1150], fill=255), 40, (255, 178, 84), .55); c.grad(b, (255, 206, 122), (232, 158, 74)); [c.r((x, 766, x + 14, 1094), (255, 224, 150, 46)) for x in range(332, 754, 34)]; [c.e((x + (j % 2) * 17 - 4, y - 4, x + (j % 2) * 17 + 4, y + 4), (206, 130, 62, 150)) for j, y in enumerate(range(790, 1094, 26)) for x in range(344, 754, 34)]
    c.l([(664, 766), (664, 806)], 2.4, (70, 40, 24)); c.p([(646, 806), (682, 806), (712, 842), (616, 842)], (120, 56, 36)); c.e((650, 834, 678, 856), (255, 250, 220)); c.r((326, 1070, 754, 1094), (90, 54, 34)); cloth_fold(c, ((326, 766), (372, 766)), ((326, 1094), (354, 1094)), (150, 66, 44), 5, 3); cloth_fold(c, ((708, 766), (754, 766)), ((726, 1094), (754, 1094)), (150, 66, 44), 5, 4)
    for a, v, s in (((300, 740, 780, 766), False, 1), ((300, 1094, 780, 1122), False, 2), ((300, 766, 326, 1094), True, 3), ((754, 766, 780, 1094), True, 4)): wood(c, *a, (84, 68, 58), v, s)
    c.r((286, 1120, 794, 1138), (110, 102, 96)); c.l([(286, 1121), (794, 1121)], 2, (255, 206, 130, 190)); [c.p([(x, y), (x + 11, y - 26), (x + 20, y)], (54, 84, 54)) for x in range(296, 420, 16) for y in (1120,)]
    c.r((452, 690, 508, 696), (60, 60, 62)); c.grad((0, 1262, W, H), (30, 46, 38), (18, 30, 26)); gc = lambda x, y: mix(mix((38, 62, 48), (28, 46, 34), (y - 1262) / 660), (214, 160, 74), min(.9, math.exp(-((x - 540) / (230 + (y - 1262) * .55)) ** 2) * math.exp(-(y - 1262) / 430)))
    c.soft(lambda d: d.polygon([(330, 1262), (750, 1262), (1000, H), (80, H)], fill=255), 40, (150, 112, 54), .42); grass(c, -10, W + 10, 1272, H + 40, gc, 8); c.soft(lambda d: d.rectangle([0, 1210, W, 1290], fill=255), 34, (112, 142, 138), .22)
    for x, co in ((196, (54, 74, 62)), (252, (66, 58, 50))): c.rr((x, 1164, x + 50, 1268), 5, co); c.rr((x - 4, 1154, x + 54, 1172), 5, mix(co, (255, 255, 255), .16)); [c.l([(x + 9 + i * 11, 1178), (x + 9 + i * 11, 1260)], 1.6, (0, 0, 0, 90)) for i in range(4)]; c.l([(x + 47, 1174), (x + 47, 1262)], 2.4, (255, 200, 120, 120))
    c.light([(540, 930, 420, 420, WARM, 1.05), (540, 1420, 460, 260, WARM, .5), (760, 200, 600, 500, (.6, .85, .95), .32)], (.34, .38, .46)); c.im.paste(c.im.crop((652, 1532, 1508, 2188)).point(lambda v: min(255, int(v * 1.0))), (652, 1532)); c.re(); c.noise(3, 4); return c
def door_macro():
    c = Cv(); c.r((0, 0, W, H), DOORG); r = np.random.default_rng(5)
    for _ in range(620): x = r.uniform(0, W); y = r.uniform(-200, H); c.l([(x, y), (x + r.uniform(-5, 5), y + r.uniform(60, 520))], r.uniform(.5, 2.2), (0, 0, 0, int(r.uniform(18, 60))) if r.random() < .6 else (190, 222, 196, int(r.uniform(12, 38))))
    for a in ((700, -200, 1300, 760), (700, 1120, 1300, 2300)):
        for q, co in ((0, (26, 42, 34)), (16, (112, 144, 120)), (24, (54, 78, 64)), (40, (34, 52, 42)), (48, (88, 116, 98)), (54, (60, 86, 72))): c.r((a[0] + q, a[1] + q, a[2] - q, a[3] - q), co)
    for _ in range(46):          # peinture écaillée
        x, y = r.uniform(0, W), r.uniform(0, H); n = 9; s = r.uniform(5, 26); pts = [(x + math.cos(k / n * 6.28) * s * r.uniform(.5, 1.3), y + math.sin(k / n * 6.28) * s * r.uniform(.4, 1)) for k in range(n)]; c.p([(a + 2, b + 3) for a, b in pts], (20, 30, 24, 150)); c.p(pts, jit((152, 116, 78), r, 12)); [c.l([(x - s * .6, y + q), (x + s * .5, y + q + 1)], .8, (96, 66, 42)) for q in (-3, 3)]
    for _ in range(16): x, y = r.uniform(300, 900), r.uniform(700, 1200); a = r.uniform(-.5, .5); c.l([(x, y), (x + 90 * math.cos(a), y + 90 * math.sin(a))], .9, (170, 200, 176, 120))
    c.r((0, 0, 36, H), (30, 44, 37)); c.l([(38, 0), (38, H)], 4, (134, 166, 140)); cx, cy = 454, 845; c.soft(lambda d: d.rounded_rectangle([cx - 70, cy - 220, cx + 96, cy + 372], 60, fill=255), 16, a=.6)
    c.rr((cx - 82, cy - 226, cx + 82, cy + 356), 56, (160, 110, 52)); c.rr((cx - 74, cy - 218, cx + 74, cy + 348), 50, None, (240, 200, 122), 2.4); c.rr((cx - 60, cy - 204, cx + 60, cy + 334), 40, (146, 98, 44), (92, 58, 26), 2)
    for s in (-1, 1):
        for y0 in (cy - 150, cy + 292):
            for k in range(3): q = 34 - k * 10; c.arc((cx + s * 22 - q, y0 - q, cx + s * 22 + q, y0 + q), 180 if s < 0 else 270, 90 + (270 if s < 0 else 0), (226, 180, 98), 2.4)
    for _ in range(80): x, y = r.uniform(cx - 70, cx + 70), r.uniform(cy - 200, cy + 330); c.l([(x, y), (x + r.uniform(-18, 18), y + r.uniform(-8, 8))], .7, (250, 214, 140, 80) if r.random() < .5 else (70, 42, 20, 110))
    c.e((cx - 24, cy + 176, cx + 24, cy + 224), (212, 164, 86)); c.e((cx - 17, cy + 183, cx + 17, cy + 217), (14, 10, 8)); c.p([(cx - 9, cy + 206), (cx + 9, cy + 206), (cx + 16, cy + 266), (cx - 16, cy + 266)], (14, 10, 8)); [(c.e((cx - 10, y - 10, cx + 10, y + 10), (206, 158, 84)), c.l([(cx - 7, y - 4), (cx + 7, y + 4)], 2.4, (70, 44, 20))) for y in (cy - 186, cy + 318)]
    c.light([(820, 420, 900, 900, WARM, 1.0)], (.46, .42, .42)); c.noise(4, 6); return c
def void_macro():
    c = Cv(); g = garden_night().crop((500, 120, 1150, 1100)).resize((W * 2, H * 2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(13)); c.im = Image.blend(g, Image.new("RGB", g.size, (6, 12, 14)), .25); c.re(); r = np.random.default_rng(2)
    for _ in range(40): x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(8, 26); c.e((x - q, y - q, x + q, y + q), (150, 196, 186, 14), (170, 214, 204, 26), 1)
    return c
def fridge(c, x, y0, y1, bad):
    c.soft(lambda d: d.rectangle([x - 26, y0 + 8, x + 20, y1], fill=255), 16, a=.5); c.rr((x, y0, W + 60, y1 + 30), 20, (222, 214, 194)); c.rr((x, y0, x + 22, y1 + 30), 11, (188, 178, 156)); c.l([(x, y0 + 190), (W, y0 + 190)], 4, (120, 112, 96)); [c.rr((x + 30, a, x + 42, b), 5, (164, 158, 144), (110, 104, 92), 1) for a, b in ((y0 + 90, y0 + 176), (y0 + 206, y0 + 330))]
    c.p([(x + 58, y0 + 222), (x + 156, y0 + 216), (x + 160, y0 + 336), (x + 62, y0 + 342)], (250, 246, 232)); c.l([(x + 64, y0 + 326), (x + 156, y0 + 321)], 2.4, (96, 150, 80)); stick(c, x + 88, y0 + 326, 48, (60, 100, 150)); stick(c, x + 128, y0 + 323, 78, (180, 60, 50), 3, bad); c.e((x + 100, y0 + 212, x + 114, y0 + 226), (200, 60, 50)); [c.e((x + a, y0 + b, x + a + 17, y0 + b + 17), co) for a, b, co in ((70, 40, (70, 120, 150)), (110, 70, (220, 170, 60)), (78, 110, (100, 150, 90)))]
WALLD, INKD = (232, 214, 172), (176, 146, 100)
def sunbeams(c, polys, a=.26):
    for p in polys: c.soft(lambda d: d.polygon(p, fill=255), 6, (255, 244, 200), a)
def morning(kind):
    c = Cv(); paper(c, 0, 0, W, H, WALLD, INKD, (206, 120, 92), 1); wood(c, 0, 1130, W, 1152, (198, 154, 102), seed=4); r = np.random.default_rng(6); [wood(c, i * 74, 1152, i * 74 + 72, 1420, jit((206, 172, 122), r, 6), True, 80 + i) for i in range(15)]
    def jars(y, x0, n, seed):
        q = np.random.default_rng(seed); x = x0
        for i in range(n):
            w, h = q.uniform(30, 44), q.uniform(44, 74); co = [(186, 112, 62), (222, 196, 140), (146, 70, 52), (120, 134, 86)][int(q.integers(4))]; c.rr((x, y - h, x + w, y), 6, mix((236, 238, 226), co, .25)); c.rr((x + 3, y - h * q.uniform(.4, .75), x + w - 3, y - 3), 4, co); c.rr((x + 2, y - h - 9, x + w - 2, y - h + 3), 3, (170, 80, 62)); c.l([(x + 7, y - h + 7), (x + 7, y - 8)], 2.4, (255, 255, 255, 150)); c.rr((x + 9, y - h * .45, x + w - 7, y - h * .22), 2, (250, 244, 224)); x += w + q.uniform(7, 14)
    if kind == 1:
        b = (108, 330, 452, 742); c.soft(lambda d: d.rectangle([60, 300, 500, 800], fill=255), 16, (120, 90, 50), .4); pane(c, b, garden_day(344, 412)); win_frame(c, b, (240, 230, 206), 20, 2); wood(c, 274, 330, 286, 742, (240, 230, 206), True, 4); wood(c, 108, 526, 452, 537, (240, 230, 206), False, 5); curtain(c, 62, 134, 296, 776, (214, 132, 96), 1, 6); curtain(c, 426, 498, 296, 776, (214, 132, 96), -1, 7); c.rr((50, 286, 510, 298), 6, (150, 104, 62)); flowerpot(c, 330, 762, .6, 3, (92, 142, 70))
        c.soft(lambda d: d.rectangle([700, 336, 1024, 580], fill=255), 14, (120, 90, 50), .5); wood(c, 690, 330, 1020, 560, (164, 114, 68), True, 3); [(c.rr((a, 348, a + 144, 542), 3, None, (100, 64, 36), 2.4), c.rr((a + 16, 364, a + 128, 526), 3, (178, 126, 78), (112, 74, 44), 1.6), c.e((a + q, 470, a + q + 13, 483), (222, 176, 104))) for a, q in ((704, 118), (860, 12))]
        wood(c, 560, 640, 850, 656, (164, 114, 68), seed=8); jars(640, 574, 5, 3); fridge(c, 900, 640, 1400, True)
        for x in (530, 750): wood(c, x, 1010, x + 17, 1420, (138, 88, 50), True, int(x))
        wood(c, 524, 1000, 774, 1034, (150, 98, 56), seed=7); wood(c, 540, 1100, 756, 1118, (138, 88, 50), seed=6)
        sunbeams(c, [[(520, 420), (690, 380), (980, 900), (800, 960)], [(500, 640), (660, 600), (880, 1080), (720, 1130)]]); amb, lamps = (.70, .66, .62), [(280, 540, 620, 620, (1, .92, .72), .62), (760, 700, 420, 420, (1, .9, .7), .28)]
    else:
        b = (704, 564, 996, 1420); c.soft(lambda d: d.rectangle([650, 520, 1040, 1420], fill=255), 18, (120, 90, 50), .5); pane(c, b, garden_day(292, 856, 8)); win_frame(c, b, (238, 228, 204), 24, 2); door = [(996, 548), (1080, 490), (1080, 1420), (996, 1420)]; c.p(door, (150, 176, 156)); c.p([(1010, 580), (1080, 536), (1080, 880), (1010, 900)], (206, 224, 214)); c.l([(1010, 740), (1080, 716)], 3, (120, 146, 128)); c.e((1002, 960, 1020, 978), (214, 164, 90)); [c.l([(704 + i * 30, 1236), (690 + i * 34, 1420)], 2, (150, 140, 110)) for i in range(10)]
        frame_photo(c, 92, 560, 220, 720, 3); wood(c, 470, 640, 640, 655, (164, 114, 68), seed=8); jars(640, 482, 3, 5); [c.l([(500 + i * 34, 655), (500 + i * 34, 676)], 3.6, (190, 144, 84)) for i in range(4)]; mug(c, 534, 744, .72, (96, 134, 140)); c.arc((556, 668, 582, 700), 0, 360, (190, 144, 84), 2)
        for x in (226, 440): wood(c, x, 1010, x + 17, 1420, (138, 88, 50), True, int(x))
        wood(c, 220, 1000, 464, 1034, (150, 98, 56), seed=7); sunbeams(c, [[(560, 700), (680, 640), (300, 1250), (120, 1250)]], .3); amb, lamps = (.66, .62, .60), [(850, 860, 520, 720, (1, .94, .74), .66)]
    c.light(lamps, amb); c.noise(3, 7); return c
def table(kind):     # nappe à carreaux en perspective, avec le petit déjeuner (RGBA)
    c = Cv(col=(1, 2, 3)); top = lambda x: 1240 - 40 * x / W; vx = 540; r = np.random.default_rng(3); poly = [(0, 1240), (W, 1200), (W, H), (0, H)]; c.p(poly, (240, 230, 206)); k = 3.0
    for i in range(-16, 17):
        a, b = vx + i * 62, vx + (i + .5) * 62; c.p([(a, top(a)), (b, top(b)), (vx + (b - vx) * k, H), (vx + (a - vx) * k, H)], (190, 66, 54, 118))
    y = 1236.0; s = 13.0; j = 0
    while y < H:
        if j % 2 == 0: c.p([(0, y), (W, y - 40 * (1 - (y - 1236) / 684)), (W, y + s - 40 * (1 - (y - 1236) / 684)), (0, y + s)], (190, 66, 54, 118))
        y += s; s *= 1.17; j += 1
    for _ in range(700): x, y = r.uniform(0, W), r.uniform(1245, H); c.l([(x, y), (x + 7, y + r.uniform(-1, 1))], .6, (255, 255, 240, 70) if r.random() < .5 else (110, 60, 40, 60))
    c.l([(0, 1241), (W, 1201)], 4, (255, 250, 230)); c.l([(0, 1246), (W, 1206)], 3, (140, 84, 60, 120)); [c.soft(lambda d: d.polygon(p, fill=255), 9, (255, 246, 206), .22) for p in ([(80, 1300), (420, 1280), (900, H), (420, H)],)]
    def bowl(x, y):
        c.soft(lambda d: d.ellipse([x - 170, y - 24, x + 236, y + 62], fill=255), 16, (70, 30, 20), .55); c.d.chord([v * 2 for v in (x - 176, y - 210, x + 176, y + 44)], 0, 180, fill=(236, 232, 220)); c.d.pieslice([v * 2 for v in (x - 176, y - 210, x + 176, y + 44)], 0, 62, fill=(204, 196, 180)); c.arc((x - 168, y - 206, x + 168, y + 26), 20, 160, (84, 120, 140), 5); c.e((x - 176, y - 128, x + 176, y - 38), (250, 248, 238)); c.e((x - 160, y - 119, x + 160, y - 46), (246, 240, 222))
        for _ in range(95): a, q = r.uniform(0, 6.28), math.sqrt(r.uniform(0, 1)); X, Y = x + math.cos(a) * 146 * q, y - 82 + math.sin(a) * 30 * q; co = jit((204, 138, 62), r, 22); c.e((X - 14, Y - 8, X + 14, Y + 8), co, mix(co, (80, 40, 10), .5), 1.2); c.arc((X - 10, Y - 5, X + 10, Y + 5), 180, 320, (255, 220, 150, 170), 1.4)
        c.l([(x + 70, y - 90), (x + 196, y - 212)], 9, (188, 188, 184)); c.l([(x + 72, y - 94), (x + 196, y - 215)], 2.4, (255, 255, 250))
    if kind == 1:
        bowl(262, 1640); x = 890; y = 1560; c.soft(lambda d: d.ellipse([x - 60, y - 14, x + 130, y + 30], fill=255), 13, (70, 30, 20), .5); c.rr((x - 52, y - 190, x + 52, y + 12), 16, (226, 232, 226)); c.rr((x - 24, y - 268, x + 24, y - 170), 9, (226, 232, 226)); c.rr((x - 47, y - 130, x + 47, y + 7), 13, (252, 250, 242)); c.rr((x - 28, y - 280, x + 28, y - 256), 5, (190, 66, 54)); c.l([(x - 37, y - 172), (x - 37, y - 16)], 6, (255, 255, 255)); c.l([(x + 40, y - 170), (x + 40, y - 10)], 8, (190, 198, 192))
        p = [(560, 1700), (720, 1682), (752, 1772), (584, 1796)]; c.soft(lambda d: d.polygon([(a + 8, b + 14) for a, b in p], fill=255), 9, (70, 30, 20), .5); c.p([(a, b + 11) for a, b in p], (150, 92, 44)); c.p(p, (216, 158, 88)); c.p([(580, 1710), (708, 1696), (732, 1764), (600, 1782)], (236, 190, 116)); c.p([(604, 1722), (690, 1708), (706, 1746), (640, 1764)], (190, 58, 48)); c.l([(618, 1726), (676, 1716)], 4, (240, 130, 110))
        [c.e((q, w, q + 6, w + 4), (190, 134, 70)) for q, w in ((520, 1690), (540, 1720), (500, 1744), (770, 1700), (480, 1700), (790, 1740))]
    elif kind == 2: mug(c, 210, 1600, 1.5); mug(c, 860, 1640, 1.35, (96, 134, 140)); [c.e((q, w, q + 7, w + 4), (190, 134, 70)) for q, w in ((520, 1540), (560, 1570), (470, 1590), (640, 1530))]
    im = c.out(); a = np.asarray(im).astype(int); m = Image.fromarray(np.where(np.abs(a - [1, 2, 3]).sum(2) < 5, 0, 255).astype(np.uint8)); im.putalpha(m); return im
def clock():
    c = Cv(); paper(c, 0, 0, W, H, WALLD, INKD, (206, 120, 92), 1, 180, 220); x, y, R = 540, 860, 380; c.soft(lambda d: d.ellipse([x - R - 6, y - R + 26, x + R + 78, y + R + 92], fill=255), 26, (70, 44, 24), .62)
    for q, co in ((46, (92, 32, 28)), (40, (178, 66, 52)), (28, (214, 104, 82)), (20, (150, 50, 42)), (6, (80, 28, 24))): c.e((x - R - q, y - R - q, x + R + q, y + R + q), co)
    c.arc((x - R - 36, y - R - 36, x + R + 36, y + R + 36), 195, 290, (255, 214, 190), 6); c.e((x - R, y - R, x + R, y + R), (246, 238, 214)); r = np.random.default_rng(2)
    for _ in range(9): a = r.uniform(0, 6.28); q = R * r.uniform(.3, .95); pts = [(x + math.cos(a) * q, y + math.sin(a) * q)]; [pts.append((pts[-1][0] + r.uniform(-26, 26), pts[-1][1] + r.uniform(-26, 26))) for _ in range(5)]; c.l(pts, .9, (150, 120, 80, 150))
    for _ in range(16): a = r.uniform(0, 6.28); X, Y = x + math.cos(a) * (R - 12), y + math.sin(a) * (R - 12); q = r.uniform(4, 13); c.e((X - q, Y - q, X + q, Y + q), (170, 98, 46, 90))
    for i in range(60):
        a = i * math.pi / 30; q = 58 if i % 15 == 0 else 42 if i % 5 == 0 else 16; c.l([(x + math.sin(a) * (R - 18 - q), y - math.cos(a) * (R - 18 - q)), (x + math.sin(a) * (R - 18), y - math.cos(a) * (R - 18))], 15 if i % 15 == 0 else 8 if i % 5 == 0 else 2.6, (26, 22, 24))
    c.e((x - R + 128, y - R + 128, x + R - 128, y + R - 128), None, (206, 190, 154), 1.6); c.soft(lambda d: d.arc([x - R - 2, y - R - 2, x + R + 2, y + R + 2], 180, 300, fill=255, width=34), 13, (60, 40, 20), .5)
    sunbeams(c, [[(0, 300), (0, 60), (W, 700), (W, 960)], [(0, 760), (0, 540), (W, 1200), (W, 1420)], [(0, 1200), (0, 1000), (W, 1660), (W, 1860)]], .30); c.light([(200, 700, 900, 900, (1, .92, .74), .5)], (.62, .58, .54)); c.noise(3, 9); return c
def wall():
    c = Cv(); c.r((0, 0, W, H), (186, 108, 60)); r = np.random.default_rng(8)
    for _ in range(420): x, y = r.uniform(-50, W), r.uniform(-50, 1300); a, b = r.uniform(20, 110), r.uniform(10, 46); c.e((x, y, x + a, y + b), (0, 0, 0, int(r.uniform(5, 18))) if r.random() < .5 else (255, 206, 150, int(r.uniform(5, 20))))
    for _ in range(300): x, y = r.uniform(0, W), r.uniform(0, 1250); a = r.uniform(0, 3.14); l_ = r.uniform(7, 26); c.l([(x, y), (x + math.cos(a) * l_, y + math.sin(a) * l_)], 1, (236, 190, 116, 150))
    for _ in range(15):
        p = [(r.uniform(0, W), r.uniform(0, 1100))]; a = r.uniform(0, 6.28)
        for _ in range(int(r.integers(6, 15))): a += r.uniform(-.6, .6); p.append((p[-1][0] + math.cos(a) * 26, p[-1][1] + math.sin(a) * 26))
        c.l(p, 2.4, (70, 34, 20)); c.l([(u + 2, v + 2) for u, v in p], 1, (240, 170, 110, 130))
    c.grad((0, 1240, W, H), (128, 74, 44), (52, 28, 20)); c.soft(lambda d: d.rectangle([0, 1216, W, 1256], fill=255), 12, a=.5)
    for _ in range(1500): x, y = r.uniform(0, W), r.uniform(1244, H); q = r.uniform(.6, 3.4) * (y - 1100) / 500; c.e((x - q, y - q * .5, x + q, y + q * .5), jit((150, 92, 56), r, 34))
    c.light([(540, 1000, 560, 620, (1, .74, .42), 1.05)], (.30, .24, .26)); c.noise(5, 5); return c

# ================= outils =================
def cl(x): return max(0.0, min(1.0, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def mixc(a, b, k): return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

WHITE = (240, 240, 236); INK = (12, 12, 16); RED = (255, 48, 48)
def arm_pts(sx, sy, L1, L2, a1, a2, side):
    """angles en degrés depuis le bas, positifs vers l'extérieur du corps"""
    r1, r2 = math.radians(a1), math.radians(a2)
    ex, ey = sx + side * math.sin(r1) * L1, sy + math.cos(r1) * L1
    return (ex, ey), (ex + side * math.sin(r2) * L2, ey + math.cos(r2) * L2)

REST = (14, 6)
def wave_ok(t, k=1.0):    # coucou normal : coude bas, main en l'air
    a, b = 95, 172 + 24 * math.sin(t * 7.5)
    return (REST[0] + (a - REST[0]) * k, REST[1] + (b - REST[1]) * k)
def wave_bad(t, k=1.0):   # coucou raté : coude au-dessus, avant-bras qui pend et balance dans le mauvais sens
    a, b = 152, 28 + 26 * math.sin(t * 7.5)
    return (REST[0] + (a - REST[0]) * k, REST[1] + (b - REST[1]) * k)

GRAIN = [Image.fromarray((np.random.default_rng(i).normal(128, 34, (H // 2, W // 2))).clip(0, 255).astype(np.uint8)).resize((W, H)).convert("RGB") for i in range(6)]
yy, xx = np.mgrid[0:H, 0:W]
_v = (((xx - W / 2) / (W * 0.78)) ** 2 + ((yy - H / 2) / (H * 0.74)) ** 2).clip(0, 1)
VIG = Image.fromarray((255 * (1 - 0.55 * _v)).astype(np.uint8)); BLACK = Image.new("RGB", (W, H)); WHT = Image.new("RGB", (W, H), (255, 255, 255))
def cam(img, t, zoom=1.0, zc=(W / 2, H / 2), shake=0.0):
    if zoom == 1.0 and not shake: return img
    zoom = max(zoom, 1.0 + shake / 300); cw, ch = W / zoom, H / zoom
    x0 = min(max(zc[0] - cw / 2 + math.sin(t * 61) * shake, 0), W - cw); y0 = min(max(zc[1] - ch / 2 + math.cos(t * 47) * shake, 0), H - ch)
    return img.transform((W, H), Image.AFFINE, (cw / W, 0, x0, 0, ch / H, y0), Image.BICUBIC)

# ================= personnages =================
SKIN = WHITE; HAIR = (62, 46, 36)
def shade_of(c, k): return mixc(c, (20, 12, 16), k)
def light_of(c, k): return mixc(c, (255, 236, 200), k)

def limb(d, p, w, c):
    d.line(p, fill=c, width=max(1, int(w)), joint="curve")
    for q in p: d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=c)
def lerp(a, b, u): return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
def hand(d, m, e, h, c, long=1.0, claws=False):
    r = math.atan2(m[1] - e[1], m[0] - e[0]); q = h * 0.034; ln = max(1, int(h * 0.017)); dk = shade_of(c, .35)
    limb(d, [m, (m[0] + math.cos(r) * q * .5, m[1] + math.sin(r) * q * .5)], q * 2, c)
    for i, f in enumerate((-0.52, -0.17, 0.17, 0.52)):
        l_ = q * (2.2, 2.6, 2.55, 2.1)[i] * long; a = (m[0] + math.cos(r + f) * q * .9, m[1] + math.sin(r + f) * q * .9); b = (m[0] + math.cos(r + f * .9) * l_, m[1] + math.sin(r + f * .9) * l_); limb(d, [a, b], ln * 1.15, c)
        if h > 330: k = lerp(a, b, .5); d.line([(k[0] - math.sin(r) * ln * .4, k[1] + math.cos(r) * ln * .4), (k[0] + math.sin(r) * ln * .4, k[1] - math.cos(r) * ln * .4)], fill=dk, width=max(1, int(h * .002)))
        if claws: d.polygon([(b[0] - math.sin(r + f) * ln * .5, b[1] + math.cos(r + f) * ln * .5), (b[0] + math.sin(r + f) * ln * .5, b[1] - math.cos(r + f) * ln * .5), (b[0] + math.cos(r + f) * ln * 1.9, b[1] + math.sin(r + f) * ln * 1.9)], fill=(214, 206, 180))
    f = 1.15; limb(d, [m, (m[0] + math.cos(r + f) * q * 1.65 * long, m[1] + math.sin(r + f) * q * 1.65 * long)], ln * 1.25, c)
def fur(d, p, q, w, h, c, rng, n, ln, spread=1.0):
    """poils le long d'un segment p->q, pointe vers le bas et l'extérieur"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]) + 1; nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
    for _ in range(n):
        u = rng.random(); s = rng.uniform(-1, 1); s = math.copysign(abs(s) ** .5, s); x = p[0] + (q[0] - p[0]) * u + nx * s * w / 2; y = p[1] + (q[1] - p[1]) * u + ny * s * w / 2; l_ = ln * rng.uniform(.5, 1.2)
        ex = x + nx * s * l_ * .55 * spread + rng.uniform(-.2, .2) * l_; ey = y + ny * s * l_ * .35 * spread + l_ * .8; k = rng.random(); col = mixc(c, (120, 150, 142), .28 * k) if k > .55 else shade_of(c, .5 * (1 - k)); d.line([(x, y), ((x + ex) / 2 + rng.uniform(-1, 1), (y + ey) / 2), (ex, ey)], fill=col, width=max(1, int(h * .0045)))
_pol = {}
def police(px):
    px = max(6, int(px))
    if px not in _pol:
        ici = os.path.dirname(os.path.abspath(__file__)); _pol[px] = ImageFont.truetype(os.path.join(ici, "Montserrat-Black.ttf"), px)
    return _pol[px]
def habit(d, x, neck, hip, bw, h, tc, tenue, back, badge, y):
    """détails des tenues de la Fondation : combi (classe D), garde, blouse"""
    dk, lt, w1 = shade_of(tc, .34), light_of(tc, .22), max(1, int(h * .0045)); rg = np.random.default_rng(4)
    if tenue == 'combi':
        d.rectangle([x - bw * .98, hip - h * .012, x + bw * .98, hip + h * .012], fill=dk); [d.line([(x + bw * u, hip - h * .012), (x + bw * u, hip + h * .012)], fill=tc, width=w1) for u in np.linspace(-.9, .9, 11)]
        for u, v, q in zip(rng_u(rg, 9, -.8, .8), rng_u(rg, 9, .06, .30), rng_u(rg, 9, .008, .026)): d.ellipse([x + bw * u - h * q, neck + h * v - h * q * .5, x + bw * u + h * q, neck + h * v + h * q * .5], fill=shade_of(tc, .16))
        for s in (-1, 1): d.line([(x + s * bw * .93, neck + h * .15), (x + s * bw * .55, neck + h * .175)], fill=dk, width=w1); d.line([(x + s * bw * .88, hip - h * .05), (x + s * bw * .45, hip - h * .03)], fill=dk, width=w1); d.line([(x + s * bw * .60, neck + h * .02), (x + s * bw * .66, hip - h * .02)], fill=shade_of(tc, .18), width=w1)
        if back: d.text((x, neck + h * .13), "D", font=police(h * .10), fill=shade_of(tc, .6), anchor="mm")
        else:
            d.line([(x, neck + h * .03), (x, hip - h * .012)], fill=dk, width=max(2, int(h * .007))); [d.line([(x - h * .006, yy), (x + h * .006, yy)], fill=(216, 212, 200), width=w1) for yy in np.arange(neck + h * .045, hip - h * .02, h * .012)]
            for s in (-1, 1): d.polygon([(x + s * bw * .06, neck + h * .035), (x + s * bw * .52, neck - h * .004), (x + s * bw * .60, neck + h * .045), (x + s * bw * .26, neck + h * .075)], fill=lt); d.line([(x + s * bw * .06, neck + h * .035), (x + s * bw * .26, neck + h * .075), (x + s * bw * .60, neck + h * .045)], fill=dk, width=w1)
            d.rounded_rectangle([x - bw * .78, neck + h * .10, x - bw * .22, neck + h * .18], radius=int(h * .006), outline=dk, width=w1); d.line([(x - bw * .78, neck + h * .118), (x - bw * .22, neck + h * .118)], fill=dk, width=w1)
            d.rounded_rectangle([x + bw * .08, neck + h * .10, x + bw * .62, neck + h * .145], radius=int(h * .006), fill=(236, 232, 216), outline=(60, 40, 30), width=w1); d.text((x + bw * .35, neck + h * .1225), badge or "D-9341", font=police(h * .0165), fill=(28, 24, 24), anchor="mm")
    elif tenue == 'garde':
        d.rounded_rectangle([x - bw * .92, neck + h * .02, x + bw * .92, hip - h * .012], radius=int(h * .03), fill=(30, 36, 42)); d.line([(x - bw * .8, neck + h * .03), (x - bw * .86, hip - h * .03)], fill=(88, 102, 110), width=w1)
        for yy in (neck + h * .15, neck + h * .175): d.line([(x - bw * .9, yy), (x + bw * .9, yy)], fill=(18, 21, 25), width=w1 * 2)
        for u in (-.66, -.05, .56): d.rounded_rectangle([x + bw * (u - .24), neck + h * .19, x + bw * (u + .24), neck + h * .262], radius=int(h * .008), fill=(52, 60, 66), outline=(16, 18, 22), width=w1); d.line([(x + bw * (u - .24), neck + h * .212), (x + bw * (u + .24), neck + h * .212)], fill=(16, 18, 22), width=w1); d.ellipse([x + bw * u - h * .004, neck + h * .205, x + bw * u + h * .004, neck + h * .213], fill=(150, 156, 154))
        d.rounded_rectangle([x - bw * .5, neck + h * .07, x + bw * .5, neck + h * .118], radius=int(h * .005), fill=(222, 222, 214)); d.text((x, neck + h * .0945), "SCP", font=police(h * .036), fill=(24, 26, 30), anchor="mm")
        d.rectangle([x - bw * .98, hip - h * .008, x + bw * .98, hip + h * .02], fill=(20, 21, 24)); d.rounded_rectangle([x - h * .022, hip - h * .011, x + h * .022, hip + h * .023], radius=3, fill=(150, 146, 130))
    elif tenue == 'blouse':
        d.polygon([(x - bw, hip - h * .06), (x + bw, hip - h * .06), (x + bw * 1.16, y - h * .20), (x - bw * 1.16, y - h * .20)], fill=tc)
        if back: d.line([(x, hip), (x, y - h * .2)], fill=dk, width=w1); return
        d.polygon([(x - bw * .34, neck + h * .01), (x + bw * .34, neck + h * .01), (x + bw * .10, neck + h * .17), (x - bw * .10, neck + h * .17)], fill=(112, 142, 162)); d.polygon([(x - h * .010, neck + h * .02), (x + h * .010, neck + h * .02), (x + h * .017, neck + h * .13), (x, neck + h * .155), (x - h * .017, neck + h * .13)], fill=(120, 34, 38))
        for s in (-1, 1): d.polygon([(x + s * bw * .30, neck - h * .002), (x + s * bw * .62, neck + h * .02), (x + s * bw * .52, neck + h * .085), (x + s * bw * .10, neck + h * .175)], fill=light_of(tc, .5)); d.line([(x + s * bw * .62, neck + h * .02), (x + s * bw * .52, neck + h * .085), (x + s * bw * .10, neck + h * .175)], fill=dk, width=w1); d.rounded_rectangle([x + s * bw * .62 - h * .04, hip - h * .02, x + s * bw * .62 + h * .04, hip + h * .055], radius=int(h * .006), outline=dk, width=w1)
        d.line([(x, neck + h * .17), (x, y - h * .205)], fill=dk, width=w1 + 1); [d.ellipse([x + h * .012 - h * .006, yy - h * .006, x + h * .012 + h * .006, yy + h * .006], fill=dk) for yy in (neck + h * .2, neck + h * .26, neck + h * .32)]
        d.rectangle([x + bw * .34, neck + h * .12, x + bw * .78, neck + h * .185], outline=dk, width=w1); [d.line([(x + bw * u, neck + h * .10), (x + bw * u, neck + h * .13)], fill=c, width=w1 + 1) for u, c in ((.46, (40, 70, 140)), (.58, (170, 40, 40)))]
def rng_u(rg, n, a, b): return rg.uniform(a, b, n)
def body2(d, x, y, h, col, eyes=INK, aL=REST, aR=REST, talk=0.0, walk=None, back=False, hair=None, shirt=None, tilt=0.0, look=(0, 0), hands=False, blink=False, smile=False, eyek=1.0, stage=0, dead=False, tenue='pull', expr=None, barbe=False, badge=None):
    bob = math.sin(talk * 18) * h * 0.006 if talk else 0
    if not dead: bob += math.sin(NOW * 2.1 + x * .01) * h * 0.0022                 # respiration (la chose, elle, ne respire pas)
    lev = {-1: 0.0, 1: 0.0}
    if walk is not None:       # marche vue de face ou de dos : walk = phase (ex. t * 6.5) ; pieds levés, hanches et bras qui balancent
        sp = math.sin(walk); lev = {-1: max(0.0, sp) * h * .062, 1: max(0.0, -sp) * h * .062}; x += sp * h * .016; bob -= abs(math.cos(walk)) * h * .014
        aL = (aL[0] + 9 * sp, aL[1] - 22 * sp); aR = (aR[0] - 9 * sp, aR[1] + 22 * sp)
    hr = h * 0.135; lw = max(3, h * 0.058); bw = h * 0.145; hip = y - h * 0.40 + bob; neck = y - h * 0.72 + bob; sh = neck + h * 0.07; rng = np.random.default_rng(int(h) % 997 + stage)
    kid = tenue == 'pyjama'; pants = shirt if tenue in ('pyjama', 'combi') else (44, 50, 62) if tenue == 'garde' else (66, 70, 90); fine = max(1, int(h * .0035)); big = h > 330
    # jambes
    for s in (-1, 1):
        sw = s * h * 0.02; a, b = (x + s * h * .058, hip), (x + s * h * .058 + sw, y - lw * .6 - lev[s]); yp = y - lev[s]
        if shirt:
            d.polygon([(a[0] - lw * .72, a[1]), (a[0] + lw * .72, a[1]), (b[0] + lw * .66, b[1] - h * .02), (b[0] - lw * .66, b[1] - h * .02)], fill=pants); limb(d, [lerp(a, b, .9), b], lw * .62, col)
            d.ellipse([b[0] - lw * .8 + s * lw * .25, yp - lw * .85, b[0] + lw * .8 + s * lw * .25, yp + lw * .12 + lev[s] * .25], fill=(196, 120, 70) if kid else (24, 25, 28) if tenue in ('garde', 'blouse') else (214, 210, 198) if tenue == 'combi' else (122, 78, 52)); d.line([(b[0] - lw * .6 + s * lw * .25, yp - lw * .02), (b[0] + lw * .6 + s * lw * .25, yp - lw * .02)], fill=(60, 36, 26), width=max(1, int(h * .006)))
            if big: d.line([(a[0] + s * lw * .3, a[1]), (b[0] + s * lw * .3, b[1] - h * .03)], fill=shade_of(pants, .32), width=fine); [d.line([(a[0] - lw * .4, a[1] + h * v), (a[0] + lw * .3, a[1] + h * (v + .012))], fill=shade_of(pants, .4), width=fine) for v in (.13, .155, .3)]
            if kid and big: [d.line([(a[0] + q * lw, a[1]), (b[0] + q * lw * .9, b[1] - h * .025)], fill=light_of(pants, .45), width=fine) for q in (-.4, 0, .4)]
        else:
            limb(d, [a, b], lw, col); d.ellipse([b[0] - lw * .55 + s * lw * .3, y - lw * .7, b[0] + lw * .85 + s * lw * .3 - lw * .3, y + lw * .1], fill=col)
            if stage in (1, 2): fur(d, a, b, lw, h, col, rng, 90 if stage == 1 else 34, h * (.034 if stage == 1 else .024))
    # cou, torse
    limb(d, [(x, neck + h * .02), (x, neck - h * .035)], h * .075, shade_of(col, .14)); tc = shirt or col; d.rounded_rectangle([x - bw, neck, x + bw, hip + h * 0.05], radius=int(bw * 0.8), fill=tc)
    if shirt:
        dk, lt = shade_of(tc, .30), light_of(tc, .16)
        if big and tenue == 'pull':      # pull en maille, côtes en bas
            for j, yy in enumerate(np.arange(neck + h * .035, hip + h * .012, h * .0135)):
                m = bw * (.96 if neck + h * .08 < yy < hip - h * .02 else .84)
                for xx in np.arange(x - m + h * .008 + (j % 2) * h * .005, x + m - h * .008, h * .0165): d.line([(xx - h * .004, yy), (xx, yy + h * .0055), (xx + h * .004, yy)], fill=dk if (j // 4) % 2 else mixc(tc, dk, .6), width=max(1, int(h * .0024)))
            for yy in (neck + h * .105, neck + h * .125): d.line([(x - bw * .97, yy), (x + bw * .97, yy)], fill=(226, 196, 146), width=max(1, int(h * .006)))
            for k in range(9): u = x - bw * .84 + bw * 1.68 * (k + .5) / 9; d.polygon([(u, neck + h * .109), (u + h * .006, neck + h * .115), (u, neck + h * .121), (u - h * .006, neck + h * .115)], fill=(226, 196, 146))
        elif kid:                # pyjama rayé, boutons, poche
            for k in np.arange(-.8, .9, .23): d.line([(x + bw * k, neck + h * .02 + abs(k) ** 3 * h * .05), (x + bw * k, hip + h * .03)], fill=light_of(tc, .45), width=max(1, int(h * .007)))
            if not back: d.line([(x, neck + h * .03), (x, hip + h * .045)], fill=dk, width=max(1, int(h * .005))); [d.ellipse([x + h * .01 - h * .007, neck + v * h - h * .007, x + h * .01 + h * .007, neck + v * h + h * .007], fill=(244, 236, 214)) for v in (.09, .16, .23, .30)]; d.rounded_rectangle([x + bw * .3, neck + h * .1, x + bw * .78, neck + h * .175], radius=int(h * .008), outline=dk, width=max(1, int(h * .005)), fill=mixc(tc, dk, .2))
        if tenue in ('pull', 'pyjama'): d.rounded_rectangle([x - bw * .97, hip + h * .018, x + bw * .97, hip + h * .052], radius=int(h * .016), fill=dk)
        else: habit(d, x, neck, hip, bw, h, tc, tenue, back, badge, y)
        if big and tenue in ('pull', 'pyjama'): [d.line([(u, hip + h * .021), (u, hip + h * .048)], fill=mixc(tc, dk, .3), width=fine) for u in np.arange(x - bw * .9, x + bw * .92, h * .012)]
        d.chord([x - bw * .52, neck - h * .03, x + bw * .52, neck + h * .042], 0, 180, fill=dk); d.chord([x - bw * .40, neck - h * .034, x + bw * .40, neck + h * .028], 0, 180, fill=shade_of(col, .12) if not back else dk)
        for s in (-1, 1): d.line([(x + s * bw * .95, neck + h * .17), (x + s * bw * .60, neck + h * .20)], fill=dk, width=fine + 1); d.line([(x + s * bw * .92, neck + h * .25), (x + s * bw * .45, neck + h * .262)], fill=dk, width=fine + 1)
    elif stage:
        if stage >= 2:           # côtes, plis de peau, couture
            for v in range(5): [d.arc([x - bw * .9 if s < 0 else x + bw * .08, neck + h * (.07 + v * .034), x - bw * .08 if s < 0 else x + bw * .9, neck + h * (.115 + v * .034)], 200 if s < 0 else 270, 270 if s < 0 else 340, fill=shade_of(col, .22 if stage == 3 else .34), width=max(1, int(h * .005))) for s in (-1, 1)]
            sm = shade_of(col, .5); d.line([(x + math.sin(v) * h * .004, neck + h * .04 + v * h * .024) for v in range(13)], fill=sm, width=max(1, int(h * .005)))
            for v in range(12): yy = neck + h * .05 + v * h * .024; d.line([(x - h * .014, yy - h * .004), (x + h * .014, yy + h * .005)], fill=sm, width=max(1, int(h * .004)))
        if stage <= 2: fur(d, (x, neck + h * .03), (x, hip + h * .03), bw * 1.95, h, col, rng, 420 if stage == 1 else 130, h * (.05 if stage == 1 else .032))
    out = {}
    for s, a in ((-1, aL), (1, aR)):
        S0 = (x + s * bw * 0.80, sh); e, m = arm_pts(*S0, h * 0.19, h * 0.19, a[0], a[1], s); out[s] = (e, m)
        if shirt:
            cu = lerp(e, m, .80); limb(d, [e, m], lw * .66, col); dk = shade_of(tc, .30); limb(d, [S0, e, cu], lw * 1.08, tc); d.line([lerp(e, m, .72), cu], fill=dk, width=int(lw * 1.16))
            if big:
                r = math.atan2(e[1] - S0[1], e[0] - S0[0]); nx, ny = -math.sin(r) * lw * .4, math.cos(r) * lw * .4
                for u in (.70, .80, .90): q = lerp(S0, e, u); d.line([(q[0] - nx, q[1] - ny), (q[0] + nx * .2, q[1] + ny * .2)], fill=dk, width=fine + 1)
                r = math.atan2(m[1] - e[1], m[0] - e[0]); nx, ny = -math.sin(r) * lw * .4, math.cos(r) * lw * .4
                for u in (.10, .20, .45): q = lerp(e, m, u); d.line([(q[0] - nx * .3, q[1] - ny * .3), (q[0] + nx, q[1] + ny)], fill=dk, width=fine + 1)
        else:
            limb(d, [S0, e, m], lw * .9, col)
            if stage in (1, 2): [fur(d, p, q, lw * .9, h, col, rng, 80 if stage == 1 else 26, h * (.034 if stage == 1 else .024)) for p, q in ((S0, e), (e, m))]
            if stage >= 2: d.arc([e[0] - lw * .4, e[1] - lw * .4, e[0] + lw * .4, e[1] + lw * .4], 20, 200, fill=shade_of(col, .4), width=max(1, int(h * .005)))
            if stage == 3:       # couture au poignet : la main ne lui appartient pas
                q = lerp(e, m, .84); d.line([(q[0] - lw * .4, q[1] - lw * .1), (q[0] + lw * .4, q[1] + lw * .1)], fill=shade_of(col, .55), width=max(1, int(h * .005)))
        if hands or shirt or stage: hand(d, m, e, h, col, 1.0 if stage in (0, 3) else 1.3, stage in (1, 2))
    # tête
    hx, hy = x + math.sin(tilt) * hr * 1.1, neck - hr * 0.88 + (1 - math.cos(tilt)) * hr
    if shirt or stage == 3:
        for s in (-1, 1): d.ellipse([hx + s * hr * .98 - hr * .19, hy - hr * .17, hx + s * hr * .98 + hr * .19, hy + hr * .29], fill=shade_of(col, .06)); d.arc([hx + s * hr * 1.0 - hr * .10, hy - hr * .07, hx + s * hr * 1.0 + hr * .10, hy + hr * .19], 0, 360, fill=shade_of(col, .3), width=max(1, int(hr * .035)))
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
    if stage in (1, 2):
        for _ in range(230 if stage == 1 else 60):
            a = rng.uniform(0, 6.283); q = hr * math.sqrt(rng.uniform(.25 if stage == 1 else .7, 1)); px, py = hx + math.cos(a) * q, hy + math.sin(a) * q; l_ = h * .03 * rng.uniform(.5, 1.2)
            if abs(px - hx) < hr * .62 and -hr * .25 < py - hy < hr * .4: continue
            d.line([(px, py), (px + math.cos(a) * l_ * .8, py + math.sin(a) * l_ * .5 + l_ * .35)], fill=mixc(col, (120, 150, 142), .3 * rng.random()), width=max(1, int(h * .0045)))
    if hair:
        dk, lt = shade_of(hair, .45), light_of(hair, .22)
        if back:
            d.chord([hx - hr * 1.05, hy - hr * 1.07, hx + hr * 1.05, hy + hr * 1.0], 122, 418, fill=hair); cx, cy = hx + hr * .12, hy - hr * .42
            for i in range(70 if big else 26):
                a = i / (70 if big else 26) * 6.283 + rng.uniform(-.05, .05); q0, q1 = hr * rng.uniform(.06, .4), hr * rng.uniform(.6, 1.42); pts = [(cx + math.cos(a + .35 * u) * (q0 + (q1 - q0) * u), cy + math.sin(a + .35 * u) * (q0 + (q1 - q0) * u)) for u in (0, .35, .7, 1)]
                pts = [p for p in pts if math.hypot(p[0] - hx, p[1] - hy) < hr * 1.0 and p[1] < hy + hr * .82]
                if len(pts) > 1: d.line(pts, fill=dk if i % 3 else lt, width=max(1, int(hr * .022)))
            for i in range(26): u = -1 + 2 * i / 25; px = hx + u * hr * .56; py = hy + hr * .82; d.polygon([(px - hr * .045, py - hr * .06), (px + hr * .045, py - hr * .06), (px - u * hr * .05, py + hr * rng.uniform(.02, .10))], fill=hair)
        else:
            d.chord([hx - hr * 1.05, hy - hr * 1.10, hx + hr * 1.05, hy + hr * 0.42], 180, 360, fill=hair)
            for i in range(17): u = -1 + 2 * i / 16; px = hx + u * hr * 1.0; py = hy - hr * .35; d.polygon([(px - hr * .085, py), (px + hr * .085, py), (px + hr * rng.uniform(-.02, .11), py + hr * rng.uniform(.05, .20) * (1.25 - abs(u) * .4))], fill=hair)
            for i in range(40 if big else 14):
                u = rng.uniform(-.93, .93); top = -math.sqrt(max(0, 1 - u * u)) * 1.02; d.line([(hx + hr * (u * .55 + .1), hy + hr * (top * .35 - .68)), (hx + hr * u * .92, hy + hr * (top * .3 - .42)), (hx + hr * (u + .03), hy - hr * .32)], fill=dk if i % 3 else lt, width=max(1, int(hr * .022)))
    if not back:
        er = max(2, hr * 0.12) * eyek; c, sn = math.cos(tilt), math.sin(tilt)
        def P(px, py): return hx + (px * c - py * sn) * hr, hy + (px * sn + py * c) * hr
        bl = blink or (shirt is not None and not dead and (NOW * .37 + x * .013) % 1 < .035)
        for s in (-1, 1):
            ex, ey = P(s * 0.36 + look[0], 0.06 + look[1])
            if shirt or stage == 3: d.ellipse([ex - er * 1.7, ey - er * 1.5, ex + er * 1.7, ey + er * 1.9], fill=shade_of(col, .07 if not dead else .16)); d.arc([ex - er * 1.6, ey - er * .9, ex + er * 1.6, ey + er * 1.9], 35, 145, fill=shade_of(col, .32), width=max(1, int(hr * .022)))
            if expr == 'mort': d.ellipse([ex - er * 1.25, ey - er * 1.3, ex + er * 1.25, ey + er * 1.3], fill=(206, 214, 210), outline=(70, 66, 70), width=max(1, int(er * .22)))
            elif bl: d.line([(ex - er, ey), (ex + er, ey)], fill=eyes, width=max(2, int(er * 0.45)))
            else:
                d.ellipse([ex - er, ey - er * 1.1, ex + er, ey + er * 1.1], fill=eyes)
                if shirt and not dead and h > 140: q = er * .34; d.ellipse([ex - er * .35 - q, ey - er * .45 - q, ex - er * .35 + q, ey - er * .45 + q], fill=(255, 255, 250))
                if stage in (1, 2) and h > 200: d.ellipse([ex - er * .28, ey - er * .3, ex + er * .28, ey + er * .3], fill=(20, 22, 20))
            if hair: pk = .10 if expr in ('peur', 'inquiet') else 0; b0, b1 = P(s * .52 + look[0], -.19 + look[1] + (.03 if talk else 0)), P(s * .20 + look[0], -.23 + look[1] - pk - (0 if dead else .02)); d.line([b0, b1], fill=shade_of(hair, .2), width=max(2, int(hr * .06)))
        if shirt or stage == 3: n0, n1, n2 = P(look[0] * .9 + .01, .16), P(look[0] * .9 + .075, .30), P(look[0] * .9 - .02, .32); d.line([n0, n1, n2], fill=shade_of(col, .30), width=max(1, int(hr * .032)), joint="curve")
        if barbe and big: [d.point(P(q, v), fill=shade_of(col, .5)) if h < 700 else d.ellipse([P(q, v)[0] - h * .0011, P(q, v)[1] - h * .0011, P(q, v)[0] + h * .0011, P(q, v)[1] + h * .0011], fill=shade_of(col, .42)) for q, v in zip(rng.uniform(-.55, .55, 110), rng.uniform(.5, .92, 110)) if q * q + v * v < .86]
        if kid: [d.ellipse([P(s * .58, .32)[0] - hr * .13, P(s * .58, .32)[1] - hr * .08, P(s * .58, .32)[0] + hr * .13, P(s * .58, .32)[1] + hr * .08], fill=(240, 206, 194)) for s in (-1, 1)]
        mx, my = P(look[0] * 0.8, 0.5)
        if expr == 'peur':
            o = .20 + .03 * math.sin(NOW * 17); d.ellipse([mx - hr * .13, my - hr * .10, mx + hr * .13, my + hr * o], fill=(48, 16, 18)); d.arc([mx - hr * .10, my - hr * .02, mx + hr * .10, my + hr * (o + .02)], 200, 340, fill=(120, 48, 48), width=max(1, int(hr * .03)))
            for q, w_ in ((-.86, .0), (.80, .35)): sy_ = (NOW * .55 + w_) % 1; gx, gy = P(q * .86, -.42 + sy_ * .75); r_ = hr * .055 * (1 - .4 * sy_); d.polygon([(gx, gy - r_ * 2.4), (gx - r_, gy), (gx + r_, gy)], fill=(168, 206, 224)); d.ellipse([gx - r_, gy - r_ * .9, gx + r_, gy + r_ * 1.1], fill=(168, 206, 224)); d.ellipse([gx - r_ * .5, gy - r_ * .4, gx, gy + r_ * .1], fill=(240, 250, 255))
        elif expr == 'inquiet': d.arc([mx - hr * .2, my + hr * .0, mx + hr * .2, my + hr * .24], 205, 335, fill=shade_of(col, .72), width=max(2, int(hr * .05)))
        elif expr == 'mort': d.ellipse([mx - hr * .17, my - hr * .04, mx + hr * .17, my + hr * .22], fill=(22, 10, 14))
        elif expr == 'neutre': d.line([P(-.15, .52), P(.15, .52)], fill=shade_of(col, .7), width=max(2, int(hr * .045)))
        elif talk:
            o = abs(math.sin(talk * 21)) * hr * 0.17 + 2; d.ellipse([mx - hr * 0.16, my, mx + hr * 0.16, my + o], fill=(54, 18, 20)); d.rectangle([mx - hr * .09, my + 1, mx + hr * .09, my + 1 + min(o * .3, hr * .045)], fill=(244, 238, 226))
        elif smile:
            q = .42 if not dead else .56; d.arc([mx - hr * q, my - hr * .42, mx + hr * q, my + hr * 0.14], 18, 162, fill=eyes, width=max(3, int(hr * 0.05))); [d.arc([mx + s * hr * q * .96 - hr * .07, my - hr * .10, mx + s * hr * q * .96 + hr * .07, my + hr * .06], 200 if s > 0 else 220, 320 if s > 0 else 340, fill=shade_of(col, .4), width=max(1, int(hr * .025))) for s in (-1, 1)]
        elif stage == 3: d.line([P(-.2, .52), P(.2, .52)], fill=shade_of(col, .6), width=max(1, int(hr * .035)))
    if dead and shirt:       # au matin : la couture dépasse du col
        q = neck + h * .024; d.line([(x - bw * .30, q), (x + bw * .30, q + h * .003)], fill=(150, 116, 108), width=max(1, int(h * .004))); [d.line([(x + bw * k, q - h * .008), (x + bw * k + h * .003, q + h * .009)], fill=(120, 84, 80), width=max(1, int(h * .0035))) for k in np.arange(-.27, .3, .09)]
    if tenue == 'garde':       # casque + jugulaire
        d.pieslice([hx - hr * 1.14, hy - hr * 1.18, hx + hr * 1.14, hy + hr * .82], 180, 360, fill=(46, 54, 60)); d.rounded_rectangle([hx - hr * 1.2, hy - hr * .30, hx + hr * 1.2, hy - hr * .14], radius=int(hr * .07), fill=(30, 36, 41)); d.arc([hx - hr * .98, hy - hr * 1.04, hx + hr * .98, hy + hr * .7], 200, 262, fill=(104, 118, 124), width=max(1, int(hr * .05)))
        if not back: [d.line([(hx + s * hr * .97, hy - hr * .15), (hx + s * hr * .62, hy + hr * .76), (hx, hy + hr * .99)], fill=(34, 38, 42), width=max(2, int(hr * .06))) for s in (-1, 1)]
    if tenue == 'blouse' and not back:   # lunettes
        for s in (-1, 1): ex, ey = hx + (s * .36 + look[0]) * hr, hy + (.06 + look[1]) * hr; d.ellipse([ex - hr * .25, ey - hr * .25, ex + hr * .25, ey + hr * .25], outline=(40, 34, 34), width=max(2, int(hr * .045))); d.arc([ex - hr * .18, ey - hr * .18, ex + hr * .18, ey + hr * .18], 190, 250, fill=(255, 255, 255), width=max(1, int(hr * .03)))
        d.line([(hx - (.11 - look[0]) * hr, hy + (.04 + look[1]) * hr), (hx + (.11 + look[0]) * hr, hy + (.04 + look[1]) * hr)], fill=(40, 34, 34), width=max(2, int(hr * .045)))
    out["head"] = (hx, hy, hr); return out

LIGHT = {"d": (-.5, -.8), "rim": (255, 206, 140), "sh": (34, 14, 24), "ks": .62, "kr": .42, "cast": .42, "co": (14, 16)}

def calque(x0, y0, x1, y1, f=2, col=(20, 20, 24)):
    """calque transparent x f ; renvoie (image, dessin, P) où P convertit les coordonnées écran"""
    ims = Image.new("RGBA", (int((x1 - x0) * f), int((y1 - y0) * f)), col + (0,)); return ims, ImageDraw.Draw(ims), lambda u, w: ((u - x0) * f, (w - y0) * f)
def relief(img, ims, x0, y0, h, f=2, alpha=1.0):
    """pose un calque sur l'image avec ombre propre, liseré de lumière (LIGHT) et ombre portée. h = taille du sujet"""
    x0, y0 = int(x0), int(y0); w2, h2 = int(ims.width / f), int(ims.height / f); ims = ims.resize((w2, h2), Image.LANCZOS); a = ims.getchannel("A"); rgb = ims.convert("RGB")
    # volume : ombre propre côté opposé à la lumière, liseré clair côté lumière
    q = 4; s4 = (max(2, w2 // q), max(2, h2 // q)); a4 = a.resize(s4, Image.BILINEAR); r = max(1.2, h * .020 / q * 1.7); b = a4.filter(ImageFilter.GaussianBlur(r)); L = LIGHT; dx, dy = L["d"]
    off = h * .030 / q; far = ImageChops.offset(b, int(round(dx * off * 1.6)), int(round(dy * off * 1.6))); near = ImageChops.offset(b, int(round(-dx * off)), int(round(-dy * off)))
    sh = ImageChops.invert(far).point(lambda v: int(min(255, max(0, v - 26) * 1.35) * L["ks"])).resize((w2, h2), Image.BICUBIC); rm = ImageChops.invert(near).point(lambda v: int(min(255, max(0, v - 70) * 1.5) * L["kr"])).resize((w2, h2), Image.BICUBIC)
    rgb = Image.composite(ImageChops.multiply(rgb, Image.new("RGB", rgb.size, mixc(L["sh"], (255, 255, 255), .22))), rgb, sh)
    rgb = Image.composite(ImageChops.screen(rgb, Image.new("RGB", rgb.size, L["rim"])), rgb, rm)
    if L["cast"] and alpha == 1:       # ombre portée sur le décor
        cs = a4.filter(ImageFilter.GaussianBlur(4)).resize((w2, h2), Image.BICUBIC).point(lambda v: int(v * L["cast"])); img.paste((14, 7, 8), (x0 + L["co"][0], y0 + L["co"][1]), cs)
    if alpha < 1: a = a.point(lambda v: int(v * alpha))
    img.paste(rgb, (x0, y0), a)

VIE = True       # mouvements automatiques des personnages
def perso(img, x, y, h, tenue='combi', alpha=1.0, col=SKIN, incline=0, **k):
    """bonhomme complet. tenue : combi / garde / blouse / pull / pyjama ; expr : peur, inquiet, neutre, mort ; incline = degrés (tombe)"""
    k.setdefault("shirt", {'combi': (214, 104, 34), 'garde': (52, 62, 72), 'blouse': (222, 226, 224), 'pull': (150, 60, 48), 'pyjama': (64, 104, 120)}[tenue]); k.setdefault("hair", HAIR)
    if VIE and not k.get("dead"):      # personne n'est jamais figé : appui, tête, regard, bras, tremblement de peur
        ph = len(tenue) * 1.7 + (2.1 if x > 540 else 0) + (.9 if k.get("back") else 0); t = NOW; pe = 1 if k.get("expr") == "peur" else 0; s = math.sin
        k["tilt"] = k.get("tilt", 0) + .055 * s(t * 1.5 + ph) + .022 * pe * s(t * 27); lk = k.get("look", (0, 0)); k["look"] = (lk[0] + .045 * cl(4 * s(t * 1.1 + ph)) - .02, lk[1] + .015 * s(t * 1.7 + ph))
        a, b = k.get("aL", REST), k.get("aR", REST); k["aL"] = (a[0] + 3.5 * s(t * 2 + ph) + 1.6 * pe * s(t * 31), a[1] + 7 * s(t * 2.3 + ph)); k["aR"] = (b[0] + 3.5 * s(t * 1.8 + ph + 1), b[1] + 7 * s(t * 2.1 + ph + 2) + 2 * pe * s(t * 29)); incline = incline + 1.3 * s(t * 1.25 + ph)
    m = h * (1.3 if abs(incline) > 20 else .64); x0, x1, y0, y1 = int(x - m), int(x + m), int(y - h * 1.34), int(y + h * (.4 if abs(incline) > 20 else .05)); f = 2 if h < 1300 else 1.5
    ims, d, P = calque(x0, y0, x1, y1, f, mixc(col, (0, 0, 0), .2)); q = P(x, y); o = body2(d, q[0], q[1], h * f, col, tenue=tenue, **k); ia = math.radians(incline); ic, is_ = math.cos(ia), math.sin(ia)
    def im_f(p): u, v = (p[0] - q[0]) / f, (p[1] - q[1]) / f; return x + u * ic + v * is_, y - u * is_ + v * ic
    if incline: ims = ims.rotate(incline, Image.BICUBIC, center=q)
    relief(img, ims, x0, y0, h, f, alpha); return {-1: im_f(o[-1][1]), 1: im_f(o[1][1]), "tete": (*im_f(o["head"][:2]), o["head"][2] / f)}
def lumiere(**k): LIGHT.clear(); LIGHT.update({"d": (-.5, -.8), "rim": (255, 206, 140), "sh": (34, 14, 24), "ks": .62, "kr": .42, "cast": .42, "co": (14, 16), **k})
def faisceau(img, haut, bas, col=(214, 226, 214), a=.20, flou=16):
    """cône de lumière : haut = (x0, x1, y), bas = (x0, x1, y)"""
    m = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(m).polygon([(haut[0] / 4, haut[2] / 4), (haut[1] / 4, haut[2] / 4), (bas[1] / 4, bas[2] / 4), (bas[0] / 4, bas[2] / 4)], fill=255); img.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(flou / 4)).resize((W, H), Image.BICUBIC).point(lambda v: int(v * a)))
def lueur(img, x, y, r, col, a=.6):
    """halo additif"""
    r = int(r); g = Image.new("L", (64, 64), 0); ImageDraw.Draw(g).ellipse([14, 14, 50, 50], fill=255); g = g.filter(ImageFilter.GaussianBlur(9)).resize((2 * r, 2 * r), Image.BICUBIC).point(lambda v: int(v * a)); b = (int(x - r), int(y - r)); reg = img.crop((*b, b[0] + 2 * r, b[1] + 2 * r)); img.paste(ImageChops.screen(reg, Image.composite(Image.new("RGB", reg.size, col), Image.new("RGB", reg.size), g)), b)
def ombre_sol(img, x, y, rx, ry, a=.6):
    m = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(m).ellipse([(x - rx) / 4, (y - ry) / 4, (x + rx) / 4, (y + ry) / 4], fill=255); img.paste((3, 4, 6), (0, 0), m.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC).point(lambda v: int(v * a)))
def assombrir(img, k, col=(0, 0, 0)): return Image.blend(img, Image.new("RGB", img.size, col), k)
def post(img, t):
    """halo des lumières + grain + bords sombres : à appeler sur chaque image, à la fin"""
    s = img.resize((W // 6, H // 6), Image.BILINEAR); hi = s.point(lambda v: max(0, v - 150) * 2).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC); img = ImageChops.screen(img, hi.point(lambda v: int(v * .22)))
    return Image.composite(Image.blend(img, GRAIN[int(t * 15) % 6], .05), BLACK, VIG)
_dec = {}
def _pose(tmp, c):
    """met l'image en cache ; sous Windows, un autre calcul peut déjà avoir le fichier ouvert"""
    try: os.replace(tmp, c)
    except PermissionError:
        if not os.path.exists(c): raise
        try: os.remove(tmp)
        except OSError: pass
def decor(nom, fn):
    """décor dessiné une seule fois (cache disque : max_cache/<nom>.png), renvoie une copie RGB"""
    if nom not in _dec:
        c = os.path.join(os.environ.get("MAX_CACHE", "max_cache"), nom + ".png"); os.makedirs(os.path.dirname(c), exist_ok=True)
        if not os.path.exists(c): o = fn(); im = o if isinstance(o, Image.Image) else o.out(); tmp = c + f".{os.getpid()}.png"; im.save(tmp); _pose(tmp, c)
        _dec[nom] = Image.open(c); _dec[nom].load()
    return _dec[nom].copy()

# ================= atmosphère =================
_r = np.random.default_rng(5)
def _fog(w, h, seed):
    r = np.random.default_rng(seed); s = np.zeros((h, w), np.float32)
    for k, am in ((7, 1.0), (14, .6), (30, .3)): n = r.random((max(2, h * k // w + 2), k)).astype(np.float32); n = np.concatenate([n, n[:, :1]], 1); s += np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 * am
    s = ((s / 1.9 - .36) * 2.2).clip(0, 1); yy = np.linspace(0, 1, h)[:, None]; return Image.fromarray((s * np.sin(yy * math.pi) ** 1.2 * 255).astype(np.uint8))
FOG = _fog(1800, 380, 1)
def fog(img, y, t, sp, a, col=(150, 190, 180), box=(0, 0, W, H), seed=0):
    x = int(t * sp + seed * 700) % 1800; m = ImageChops.offset(FOG, -x, 0).crop((0, 0, W, 380)).point(lambda v: int(v * a)); mm = Image.new("L", (W, H), 0); mm.paste(m, (0, int(y))); k = Image.new("L", (W, H), 0); k.paste(255, box); img.paste(col, (0, 0), ImageChops.multiply(mm, k))
DROPS = [(_r.uniform(0, 1), _r.uniform(0, 1), _r.uniform(.7, 1.3), _r.uniform(.4, 1)) for _ in range(150)]
def rain(img, t, box, n=110, a=60, ln=34):
    x0, y0, x1, y1 = box; o = Image.new("L", (x1 - x0, y1 - y0), 0); d = ImageDraw.Draw(o)
    for u, v, s, q in DROPS[:n]: yy = ((v + t * 1.5 * s) % 1.1) * (y1 - y0); xx = u * (x1 - x0) - yy * .05; d.line([(xx, yy), (xx - ln * .07, yy + ln * s)], fill=int(a * q), width=2 if s > 1 else 1)
    img.paste((190, 216, 212), (x0, y0), o)
MOTES = [(_r.uniform(0, W), _r.uniform(0, H), _r.uniform(1.2, 3.4), _r.uniform(0, 6)) for _ in range(46)]
def motes(img, t, box, col, a=90):
    o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o)
    for x, y, q, p in MOTES:
        X = (x + math.sin(t * .5 + p) * 26 + t * 7) % W; Y = (y - t * 11 + math.cos(t * .4 + p) * 16) % H
        if box[0] < X < box[2] and box[1] < Y < box[3]: d.ellipse([X - q, Y - q, X + q, Y + q], fill=int(a * (.55 + .45 * math.sin(t * 1.7 + p))))
    img.paste(col, (0, 0), o.filter(ImageFilter.GaussianBlur(.8)))
