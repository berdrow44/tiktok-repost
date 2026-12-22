"""rendu_max : calcule en parallèle les images animées du format « qualité max » (dessins/max_<creature>.py, fonction plan(i, e, u, t))."""
import os, sys, io, importlib.util
from collections import deque
from multiprocessing import get_context
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
N = max(2, min(10, (os.cpu_count() or 2)))
_m = None


def charger(f):
    s = importlib.util.spec_from_file_location("dessins_ep", os.path.join(ICI, f))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _init(f, cache):
    global _m
    os.environ["MAX_CACHE"] = cache
    _m = charger(f)


def _decor(n):
    _m.fond(n)


def regie(mod, im, i, e, u, t, dit=.5, voix=0.0):
    """caméra nerveuse : CAMERA = {plan: [(u, zoom, x, y, genre)]}. u = moment (0 à 1, ou "dit" = quand la créature parle).
    genre : "c" coupe sèche, "z" zoom éclair, "choc" coupe + secousse. Sans CAMERA : un resserrement au milieu du plan."""
    import math
    W, H = im.size
    L = getattr(mod, "CAMERA", {}).get(i) or [(0, 1, 540, 960, "c"), (.5, 1.28, 540, 860, "z")]
    L = sorted(((dit if s[0] == "dit" else s[0]), *s[1:]) for s in L)
    d = e / u if u > 0 else 4.0
    import max2d as M
    f, el, ul = M.segment(getattr(mod, "SHOTS", {}), i, e, u)
    if f is not None:                                      # vrai plan supplémentaire : son propre cadrage
        L = getattr(mod, "CAMERA", {}).get(f.__name__) or [(0, 1.03, 540, 960, "c")]
        e, u = el, ul
        d = e / u if u > 0 else 4.0
    if f is None:                                          # le plan de base ne montre que sa part de la phrase : cadrage de départ = celui du moment
        bornes = sorted((dit if x[0] == "dit" else x[0]) for x in getattr(mod, "SHOTS", {}).get(i, []))
        a = max((b for b in bornes if b <= u + 1e-6), default=0)
        av = [s for s in L if s[0] <= a + 1e-6]
        L = ([(a, *av[-1][1:4], "choc" if av[-1][0] == a and av[-1][4] == "choc" else "c")] if av else []) + [s for s in L if s[0] > a + 1e-6]
    G = L[:1]                                              # jamais deux cadrages à moins de 0,7 s
    for s in L[1:]:
        if (s[0] - G[-1][0]) * d >= .7 and ((1 - s[0]) * d >= .35 or s[4] == "choc"):
            G.append(s)
    L = G
    n = max((j for j, s in enumerate(L) if s[0] <= u + 1e-6), default=0)
    u0, z, x, y, g = L[n]
    s = max(0.0, e - u0 * d)
    dx = dy = 0.0
    flou = 0
    if g == "z" and n:
        k = 1 - (1 - min(1, s / .22)) ** 3
        _, z0, x0, y0, _ = L[n - 1]
        z, x, y = z0 + (z - z0) * k, x0 + (x - x0) * k, y0 + (y - y0) * k
        flou = 14 if s < .04 else 7 if s < .10 else 0
    if g == "choc":
        a = 34 * math.exp(-s * 6)
        dx, dy = a * math.sin(t * 95), a * math.cos(t * 78)
        z *= 1 + .10 * math.exp(-s * 8)
    z *= 1 + (.05 if f is not None else .04) * s                                      # poussée lente continue
    ec = el if getattr(mod, 'SHOTS', None) else e
    if (i or ec != e) and ec < .18:
        z *= 1 + .16 * (1 - ec / .18) ** 2                  # chaque plan arrive avec un petit coup
    if voix > 0:                                           # la créature parle : l'image tremble avec sa voix
        dx += 7 * voix * math.sin(t * 61)
        dy += 7 * voix * math.cos(t * 53)
        z *= 1 + .03 * voix
    dx += 8 * math.sin(t * 1.9) + 4 * math.sin(t * 4.3)       # caméra portée à la main
    dy += 7 * math.cos(t * 2.3) + 4 * math.sin(t * 3.7)
    z = max(z, 1.03)
    w, h = W / z, H / z
    x0 = min(max(0, x + dx - w / 2), W - w)
    y0 = min(max(0, y + dy - h / 2), H - h)
    im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
    if flou:
        im = im.resize((W // flou, H // flou), Image.BILINEAR).resize((W, H), Image.BICUBIC)
    return im


def image(mod, a):
    import max2d as M
    i, e, u, t = a[:4]
    dit, voix = a[4:] if len(a) > 4 else (.5, 0.0)
    u = min(1.0, u)
    M.lumiere()
    M.PARLE = voix
    M.DIT = dit
    return M.post(regie(mod, mod.plan(i, e, u, t), i, e, u, t, dit, voix), t)


def _image(a):
    im = image(_m, a)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=95, subsampling=0)
    return b.getvalue()


class Rendu:
    """images(liste de (plan, e, u, t)) : rend dans l'ordre, sans jamais garder plus de quelques secondes en mémoire"""
    def __init__(self, dessins, out):
        cache = os.path.join(out, "max_cache")
        self.mod = charger(dessins)
        self.pool = get_context("spawn").Pool(N, _init, (dessins, cache))
        self.pool.map(_decor, list(self.mod.DEC), chunksize=1)

    def images(self, liste):
        file, it = deque(), iter(liste)
        for a in it:
            file.append(self.pool.apply_async(_image, (a,)))
            if len(file) >= 8 * N:
                yield self._lire(file.popleft())
        while file:
            yield self._lire(file.popleft())

    def une(self, a):
        return self._lire(self.pool.apply_async(_image, (a,)))

    def _lire(self, r):
        return Image.open(io.BytesIO(r.get(300))).convert("RGBA")

    def fin(self):
        self.pool.close()
        self.pool.join()
