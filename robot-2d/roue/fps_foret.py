"""fps_foret : forêt enneigée de nuit en vraie 3D, première personne (même caméra que fps3d).
image = vue(Cam(...), t, sprites=[(sprite, x, z, hauteur_m)], traces=[(x, z)])."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from max2d import *
import fps3d as F
from fps3d import Cam, marche, SOL, RW, RH
BRUME = np.array((34, 45, 68), np.float32)
_C = {}


def _tex():
    if "sol" in _C: return _C["sol"]
    r = np.random.default_rng(3)
    def b(n):                            # bruit qui se répète sans couture
        q = np.pad(r.integers(0, 255, (n, n), np.uint8), 4, mode='wrap'); return np.asarray(Image.fromarray(q).resize((1024, 1024), Image.BICUBIC, box=(4, 4, n + 4, n + 4)), np.float32) / 255 - .5
    v = .80 + .30 * b(10) + .22 * b(40) + .16 * b(200)
    _C["sol"] = np.clip(v, .3, 1.2)[..., None] * np.array((176, 192, 222), np.float32)
    az = np.zeros(2048, np.float32)
    for n, a in ((40, .10), (170, .09), (500, .07)): az += np.interp(np.arange(2048), np.linspace(0, 2048, n + 1), (lambda q: np.append(q, q[0]))(r.uniform(0, 1, n))) * a
    _C["cime"] = az + .10
    return _C["sol"]


def arbre(n):
    """tronc nu, écorce, branches, neige posée d'un côté ; 9 m de haut"""
    k = ("arbre", n)
    if k in _C: return _C[k]
    r = np.random.default_rng(100 + n); w, h = 900, 1700
    im = Image.new("RGBA", (w, h), (30, 27, 30, 0)); d = ImageDraw.Draw(im); lean = r.uniform(-50, 50)
    def tr(v): return 450 + lean * v + 12 * math.sin(v * 7 + n)
    L = [(tr(v), h - 20 - v * 1650) for v in np.linspace(0, 1, 26)]; g = r.uniform(58, 84)
    def branche(x, y, a, l, e, p):
        x1, y1 = x + math.cos(a) * l, y - math.sin(a) * l
        d.line([(x, y), (x1, y1)], fill=(38, 33, 36, 255), width=max(2, int(e))); d.line([(x, y - e * .4), (x1, y1 - e * .3)], fill=(168, 182, 208, 255), width=max(1, int(e * .30)))
        if p:
            for _ in range(int(r.integers(2, 4))): q = r.uniform(.35, 1); branche(x + (x1 - x) * q, y + (y1 - y) * q, a + r.uniform(-.8, .8), l * r.uniform(.35, .62), e * .55, p - 1)
    for _ in range(12): v = r.uniform(.30, .97); s = r.choice([-1, 1]); branche(tr(v), h - 20 - v * 1650, math.pi / 2 - s * r.uniform(.5, 1.25), r.uniform(130, 330) * (1.15 - .6 * v), 20 * (1.2 - v), 2)
    for a, b, v in zip(L, L[1:], np.linspace(0, 1, 26)):
        e = g * (1 - .86 * v); d.polygon([(a[0] - e / 2, a[1] + 2), (a[0] + e / 2, a[1] + 2), (b[0] + e / 2, b[1] - 2), (b[0] - e / 2, b[1] - 2)], fill=(46, 40, 42, 255))
        for _ in range(9): x = a[0] + r.uniform(-.45, .45) * e; d.line([(x, a[1]), (x + r.uniform(-4, 4), b[1])], fill=(24, 20, 24, 255) if r.random() > .4 else (72, 64, 66, 255), width=int(r.uniform(2, 6)))
        d.line([(a[0] - e * .44, a[1]), (b[0] - e * .44, b[1])], fill=(150, 164, 192, 255), width=max(2, int(e * .12 * r.uniform(.3, 1.6))))
    d.ellipse([L[0][0] - g * 1.3, h - 50, L[0][0] + g * 1.3, h + 14], fill=(150, 166, 196, 255))
    im.info.update(hauteur=1650, axe=L[0][0], pieds=h - 20); _C[k] = im
    return im


_r = np.random.default_rng(12)
ARBRES = []
while len(ARBRES) < 150:
    x, z = _r.uniform(-15, 15), _r.uniform(-24, 44)
    if abs(x) > 1.5 and all((x - a[1]) ** 2 + (z - a[2]) ** 2 > 1.5 for a in ARBRES): ARBRES.append((int(_r.integers(0, 6)), x, z, _r.uniform(7.5, 11)))
FLOC = _r.uniform(0, 1, (240, 4))


def neige(img, t, vx=0.0, avance=0.0):
    """flocons ; avance = tu cours : ils foncent vers toi"""
    o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o)
    for u, v, s, p in FLOC:
        if avance:
            k = (p + t * (.5 + avance * .5)) % 1; a = u * 6.283; q = 60 + 1300 * k ** 2 * (.4 + v); x, y = W / 2 + math.cos(a) * q, H * .47 + math.sin(a) * q; l = 1 + .07 * avance * k
            d.line([(x, y), (W / 2 + (x - W / 2) * l, H * .47 + (y - H * .47) * l)], fill=int(190 * k), width=int(2 + 6 * k * s))
        else:
            x = ((u + .05 * math.sin(t * .9 + p * 6) - vx * t) % 1) * W; y = ((v + t * (.10 + .16 * s)) % 1) * H; q = 1.5 + 5 * s * s; d.ellipse([x - q, y - q, x + q, y + q], fill=int(70 + 130 * s))
    img.paste((214, 226, 246), (0, 0), o.filter(ImageFilter.GaussianBlur(1.2))); return img


def _sol(c, t, traces, w, h):
    T = _tex(); f = (w / 2) / math.tan(math.radians(c.champ) / 2)
    X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5 - w / 2) / f, -(np.arange(h, dtype=np.float32) + .5 - h / 2) / f + math.tan(c.tangage))
    ca, sa = math.cos(c.lacet), math.sin(c.lacet); dx, dz = X * ca + sa, -X * sa + ca
    sol = Y < -1e-3; tm = np.where(sol, (SOL - c.y) / np.minimum(Y, -1e-3), 1e4); px, pz = c.x + dx * tm, c.z + dz * tm
    ang = np.sqrt((X - .02 * math.sin(t * 2.1)) ** 2 + (Y - math.tan(c.tangage) + .10) ** 2); torche = c.lampe * np.exp(-(ang / .38) ** 2)
    s = T[(np.clip(pz, -900, 900) * 128).astype(np.int64) % 1024, (np.clip(px, -900, 900) * 128).astype(np.int64) % 1024]
    k = np.ones(X.shape, np.float32)
    for x, z in traces:
        q = ((px - x) / .085) ** 2 + ((pz - z) / .17) ** 2; k = np.where(q < 1, .30, np.where(q < 1.7, 1.18, k))
    l = np.array((.34, .41, .58), np.float32) + (torche * np.exp(-tm / 9) * 1.15)[..., None] * np.array((1, .92, .74), np.float32)
    br = np.exp(-tm / 13)[..., None]; g = s * k[..., None] * l * br + BRUME * (1 - br)
    el = Y / np.sqrt(dx ** 2 + dz ** 2); az = np.arctan2(dx, dz)
    ciel = np.array((38, 50, 80), np.float32) * np.clip(1.15 - el * .9, .25, 1.2)[..., None]
    lune = np.sqrt(((az - .55 + math.pi) % (2 * math.pi) - math.pi) ** 2 + (el - .62) ** 2); ciel += (np.exp(-(lune / .22) ** 2) * 70)[..., None] * np.array((.8, .9, 1.1), np.float32); ciel[lune < .062] = (226, 232, 240)
    cime = _C["cime"][((az / (2 * math.pi) + .5) * 2047).astype(np.int64) % 2048]; ciel[el < cime] = (17, 23, 37)
    return np.clip(np.where(sol[..., None], g, ciel), 0, 255).astype(np.uint8), f


def _colle(fr, c, f, sprites):
    w, h = fr.size; ca, sa = math.cos(c.lacet), math.sin(c.lacet); L = []
    for sp, x, z, hm, *o in sprites:
        rx, rz = x - c.x, z - c.z; zc = rx * sa + rz * ca; xc = rx * ca - rz * sa
        if zc > .45 and zc < 27 and abs(xc) < zc * 1.2 + 3: L.append((zc, xc, sp, hm, o[0] if o else {}))
    for zc, xc, sp, hm, o in sorted(L, key=lambda s: -s[0]):
        k = f * hm / zc / sp.info["hauteur"]; sw, sh = sp.width * k, sp.height * k
        sx = w / 2 + f * xc / zc - sp.info["axe"] * k; sy = h / 2 - f * ((SOL + o.get("haut", 0) - c.y) / zc - math.tan(c.tangage)) - sp.info["pieds"] * k
        x0, y0 = max(0, int(-sx)), max(0, int(-sy)); x1, y1 = int(min(sw, w - sx + 1)), int(min(sh, h - sy + 1))
        if x1 <= x0 or y1 <= y0: continue
        a = np.asarray(sp.resize((x1 - x0, y1 - y0), Image.BILINEAR, box=(x0 / k, y0 / k, min(sp.width, x1 / k), min(sp.height, y1 / k)))).astype(np.float32)
        gx = (np.arange(x1 - x0) + sx + x0 - w / 2) / f; gy = -(np.arange(y1 - y0) + sy + y0 - h / 2) / f + .10
        tor = c.lampe * np.exp(-(gx[None, :] ** 2 + gy[:, None] ** 2) / .38 ** 2) * math.exp(-zc / 9) * 1.2
        lum = np.array((.52, .60, .78), np.float32) * o.get("amb", 1) + tor[..., None] * np.array((1, .92, .76), np.float32); br = math.exp(-zc / 13)
        if o.get("lum"): lum = lum * 0 + o["lum"]; br = math.exp(-zc / 30)
        rgb = np.clip(a[..., :3] * lum * br + BRUME * (1 - br), 0, 255); out = Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
        fr.paste(out, (int(sx + x0), int(sy + y0)), out)


def vue(c, t, sprites=(), traces=(), flou_lacet=0.0, flou_avant=0.0, sans=None):
    """sans = (x, z, rayon) : clairière sans arbres"""
    A = [(arbre(n), x, z, hm) for n, x, z, hm in ARBRES if not (sans and (x - sans[0]) ** 2 + (z - sans[1]) ** 2 < sans[2] ** 2)]
    def une(dl=0.0, dz=0.0, w=RW, h=RH):
        cc = Cam(**{**c.__dict__, "lacet": c.lacet + dl, "z": c.z + dz}); a, f = _sol(cc, t, traces, w, h); fr = Image.fromarray(a); _colle(fr, cc, f, A + list(sprites)); return fr
    if abs(flou_lacet) > .025: fr = Image.fromarray((sum(np.asarray(une(flou_lacet * (i / 3 - .5), 0, 432, 768), np.float32) for i in range(4)) / 4).astype(np.uint8))
    elif flou_avant > .05: fr = Image.fromarray((sum(np.asarray(une(0, -flou_avant * i / 2, 504, 896), np.float32) for i in range(3)) / 3).astype(np.uint8))
    else: fr = une()
    fr = fr.resize((W, H), Image.BICUBIC)
    if c.roulis:
        k = 1 + abs(math.sin(math.radians(c.roulis))) * 1.85; fr = fr.rotate(c.roulis, Image.BICUBIC).resize((W, H), Image.BICUBIC, box=(W / 2 - W / 2 / k, H / 2 - H / 2 / k, W / 2 + W / 2 / k, H / 2 + H / 2 / k))
    return fr
