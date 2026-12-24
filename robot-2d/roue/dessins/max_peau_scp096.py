# « Et si tu te réveillais dans la peau de… » nº 1 : SCP-096. 3D + 2D, 100 % première personne : le monstre, c'est toi.
import importlib.util, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fps_outils import *
from PIL import ImageChops
import fps_foret as FF
from max_roue_scp096 import scp096, debris
from langue import L as TL
Cam, marche = F.Cam, F.marche
F.TL = lambda s: TL({"SECTEUR 106": "SECTEUR 096"}.get(s, s))
from horreur_peau import horreur
OS = (206, 198, 186)
H096 = 2.45


# ================= décors 3D : la cellule et la cabane (copies de fps3d avec d'autres murs) =================
def _module(nom):
    s = importlib.util.spec_from_file_location("fps3d_" + nom, os.path.join(os.path.dirname(ICI), "fps3d.py")); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; src = open(s.origin, encoding="utf-8").read(); exec(compile(src.replace("np.abs(px) < .6", "np.abs(px) < 0") if nom == "cabane" else src, s.origin, "exec"), m.__dict__); return m
def _bruit():
    g = np.random.default_rng(2); return np.asarray(Image.fromarray(g.integers(0, 255, (16, 16), np.uint8)).resize((256, 256), Image.BICUBIC)).astype(np.float32) / 255 - .5
def _cellule():
    m = _module("cellule"); r = np.random.default_rng(8)
    c = Cv(1024, 800); c.r((0, 0, 1024, 800), (150, 158, 160))
    for x in range(0, 1024, 256):
        for y in range(0, 800, 200): c.rr((x + 6, y + 6, x + 250, y + 194), 16, jit((172, 180, 180), r, 8)); c.l([(x + 18, y + 20), (x + 238, y + 20)], 4, (206, 212, 210)); c.e((x + 118, y + 90, x + 138, y + 110), (120, 128, 130))
    for x0, y0 in ((130, 330), (640, 260), (820, 480)): [c.l([(x0 + i * 26, y0), (x0 + i * 26 + 30, y0 + 210)], 7, (84, 74, 70)) for i in range(4)]
    c.noise(5, 7); mur = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (122, 128, 128)); [c.l([(v, 0), (v, 1024)], 5, (84, 90, 92)) or c.l([(0, v), (1024, v)], 5, (84, 90, 92)) for v in range(0, 1024, 256)]
    for _ in range(60): x, y, q = r.uniform(0, 1024), r.uniform(0, 1024), r.uniform(4, 40); c.e((x - q, y - q * .6, x + q, y + q * .6), (84, 82, 80, 60))
    c.noise(6, 8); sol = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (132, 138, 140)); c.noise(5, 9)
    m._TX.update(mur=mur, sol=sol, plaf=np.asarray(c.out()), bruit=_bruit(), fond=np.asarray(vitre(0).resize((870, 800)))); return m
def _cabane():
    m = _module("cabane"); r = np.random.default_rng(3); c = Cv(1024, 800); c.r((0, 0, 1024, 800), (70, 44, 28))
    for y in range(0, 800, 100):
        k = jit((132, 86, 52), r, 10); c.r((0, y + 5, 1024, y + 96), k); c.r((0, y + 5, 1024, y + 24), light_of(k, .25)); c.r((0, y + 78, 1024, y + 96), shade_of(k, .4)); [c.l([(x, y + 30), (x + r.uniform(60, 220), y + 30 + r.uniform(-6, 40))], 3, shade_of(k, .35)) for x in r.uniform(0, 900, 6)]
    c.rr((560, 190, 760, 430), 6, (60, 38, 24)); c.r((580, 210, 740, 410), (150, 140, 116)); c.e((625, 250, 695, 330), (220, 200, 176)); c.p([(600, 410), (630, 340), (690, 340), (720, 410)], (60, 80, 96)); c.noise(5, 7); mur = np.asarray(c.out())
    c = Cv(1024, 1024); c.r((0, 0, 1024, 1024), (54, 34, 22))
    for x in range(0, 1024, 128): c.r((x + 4, 0, x + 124, 1024), jit((116, 76, 48), r, 12)); [c.l([(x + v, 0), (x + v + r.uniform(-10, 10), 1024)], 2, (74, 46, 30)) for v in r.uniform(12, 112, 4)]
    c.noise(6, 8); sol = np.asarray(c.out()); c = Cv(870, 800)
    for y in range(0, 800, 100): c.r((0, y + 5, 870, y + 96), jit((124, 80, 50), r, 10)); c.r((0, y, 870, y + 6), (54, 34, 22))
    c.rr((270, 120, 600, 430), 8, (72, 46, 28)); c.grad((294, 144, 576, 406), (26, 40, 76), (70, 96, 146)); c.r((428, 144, 442, 406), (72, 46, 28)); c.r((294, 268, 576, 282), (72, 46, 28)); c.noise(5, 9); fond = np.asarray(c.out())
    m._TX.update(mur=mur, sol=sol, plaf=sol, fond=fond, bruit=_bruit()); m.BROUILLARD = np.array((16, 10, 8), np.float32); m._lampes = lambda z, t: np.exp(-((np.asarray(z) - 5.5) / 3.6) ** 2) * ((.95 + .07 * math.sin(t * 13)) if np.ndim(z) != 1 else 0); return m

_V = {}
def vitre(k, brise=False):
    """le mur du fond de ta cellule : une vitre blindée. k = 0 personne, 1 garde de dos/tête baissée, 2 il te regarde"""
    if k in _V: return _V[k].copy()
    img = Image.new("RGB", (W, H), (150, 158, 160)); d = ImageDraw.Draw(img); d.rectangle([0, 0, W, 260], fill=(128, 136, 138)); d.rectangle([0, 1420, W, H], fill=(118, 126, 128))
    d.rounded_rectangle([90, 330, 990, 1330], 46, fill=(70, 78, 82)); d.rounded_rectangle([130, 370, 950, 1290], 26, fill=(26, 44, 54))
    for y in range(370, 1290, 6): q = (y - 370) / 920; d.line([(132, y), (948, y)], fill=mix((20, 34, 44), (52, 80, 92), q), width=6)
    for i, x in enumerate((170, 380, 730)): d.rounded_rectangle([x, 520, x + 180, 640], 8, fill=(12, 18, 22)); d.rectangle([x + 12, 532, x + 168, 628], fill=(40, 120 + 30 * i, 110)); [d.line([(x + 20, 550 + j * 18), (x + 60 + 30 * ((i + j) % 4), 550 + j * 18)], fill=(170, 230, 210), width=5) for j in range(4)]
    d.rectangle([132, 1130, 948, 1288], fill=(38, 48, 54)); [d.ellipse([x, 1165, x + 26, 1191], fill=c) for x, c in zip(range(180, 900, 70), [(220, 60, 40), (240, 190, 60), (70, 200, 120)] * 4)]
    if k:
        lumiere(d=(.2, -.8), rim=(190, 226, 226), sh=(8, 14, 24), ks=.6, kr=.4, cast=.2, co=(8, 10)); z = Image.new("RGB", (W, H)); z.paste(img); perso(z, 540, 1720, 1120, 'garde', expr='peur' if k == 2 else 'neutre', eyek=1.35 if k == 2 else .9, look=(0, 0) if k == 2 else (-.1, .3), aL=(60, 130) if k == 2 else (24, 40), aR=(60, 130) if k == 2 else (24, 60)); img.paste(z.crop((132, 372, 948, 1288)), (132, 372))
    d = ImageDraw.Draw(img, "RGBA"); [d.polygon([(x, 372), (x + 90, 372), (x - 260, 1288), (x - 350, 1288)], fill=(220, 240, 245, 16)) for x in (520, 700, 900)]
    d.rounded_rectangle([330, 1370, 750, 1470], 12, fill=(214, 60, 44)); d.text((540, 1420), TL("NE PAS REGARDER"), font=police(38), fill=(250, 244, 236), anchor="mm")
    _V[k] = img; return img.copy()
_M = {}
def salle(n):
    if n not in _M: _M[n] = {"cellule": _cellule, "cabane": _cabane}[n]()
    return _M[n]
def cellule(c, t, k=0, reflet=None, **o):
    m = salle("cellule"); v = vitre(k)
    if reflet is not None: v = refleter(v, t, *reflet)
    m._TX["fond"] = np.asarray(v.crop((0, 230, W, 1500)).resize((870, 800), Image.LANCZOS)); c.fond = 7.0; return m.vue(c, t, **o)
def refleter(v, t, jaw, a, h=1750, y=2150):
    z = Image.new("RGB", (W, H)); froid(.9); scp096(z, 540, y, h, aL=(34, 60), aR=(34, 60), jaw=jaw, tilt=.08 * S(t * 2)); b = (134, 374, 946, 1286); v.paste(ImageChops.screen(v.crop(b), z.crop(b).point(lambda p: int(p * a))), b[:2]); return v


# ================= tes mains à toi, le monstre =================
def griffe(img, main, coude, gros=140, doigts=2.2, rouges=0.0):
    ims, d, P = calque(-300, -200, W + 300, H + 500, 1.0, OS); mi = lerp(coude, main, .5); mi = (mi[0] + (46 if main[0] > 540 else -46), mi[1]); c, m, w = P(*coude), P(*mi), P(*main); dk, md, lt = shade_of(OS, .62), shade_of(OS, .30), light_of(OS, .5)
    for p, q, e0, e1 in ((c, m, .92, .62), (m, w, .66, .36)):
        for v in np.linspace(0, 1, 40): r = gros * (e0 + (e1 - e0) * v) * .5 * (1 + .10 * S(v * 9)); x, y = lerp(p, q, v); d.ellipse([x - r, y - r, x + r, y + r], fill=OS)
        for k in (-.20, .02, .22): d.line([(lerp(p, q, v)[0] + gros * k * (1 - .4 * v) + 5 * S(v * 14 + k * 9), lerp(p, q, v)[1]) for v in np.linspace(.06, .97, 14)], fill=dk if k > 0 else md, width=max(3, int(gros * .045)), joint="curve")
    r = gros * .36; d.ellipse([m[0] - r, m[1] - r, m[0] + r, m[1] + r], fill=lt); d.arc([m[0] - r, m[1] - r, m[0] + r, m[1] + r], 10, 190, fill=dk, width=7)
    A0 = math.atan2(w[1] - m[1], w[0] - m[0]); cote = 1 if main[0] > 540 else -1; L = gros * .62 * doigts; at = lambda p, a, l: (p[0] + math.cos(a) * l, p[1] + S(a) * l)
    paume = [at(w, A0 + o, gros * l) for o, l in ((-1.9, .20), (-.75, .62), (-.32, .86), (.05, .90), (.45, .80), (.95, .52), (1.9, .20))]; d.polygon(paume, fill=OS)
    for i, (o, l) in enumerate(((-.40, .92), (-.13, 1.12), (.13, 1.08), (.40, .90), (cote * -1.15, .62))):
        p0 = at(w, A0 + o * 1.25, gros * (.74 if i < 4 else .30)); cr = .10 * S(M.NOW * 5 + i * 1.3) + (.10 if i < 4 else .35) * (-o / abs(o)); a1 = A0 + o * .85; p1 = at(p0, a1, L * .52 * l); p2 = at(p1, a1 + cr, L * .44 * l); p3 = at(p2, a1 + cr * 2.4, L * .30 * l); g = gros * .165
        if i < 4: d.line([lerp(w, p0, .25), p0], fill=md, width=max(3, int(gros * .04)))
        for u_, v_, e_ in ((p0, p1, 1.0), (p1, p2, .86), (p2, p3, .70)): limb(d, [u_, v_], g * e_ * 1.22, dk); limb(d, [u_, v_], g * e_, OS)
        for q, e_ in ((p0, 1.25), (p1, 1.22), (p2, 1.02)): z = g * e_ * .56; d.ellipse([q[0] - z, q[1] - z, q[0] + z, q[1] + z], fill=lt); d.arc([q[0] - z, q[1] - z, q[0] + z, q[1] + z], 20, 200, fill=dk, width=max(2, int(gros * .022)))
        a3 = a1 + cr * 2.4; d.polygon([at(p3, a3 - 1.57, g * .34), at(p3, a3 + 1.57, g * .34), at(p3, a3 + cr, g * 2.1)], fill=(44, 36, 36))
    ims = horreur(ims, 21 if cote > 0 else 22, .75, .8); lumiere(d=(-.2, -.8), rim=(206, 224, 250), sh=(14, 14, 32), ks=.72, kr=.46, cast=.4, co=(16, 20)); relief(img, ims, -300, -200, 900, 1.0)
def course(img, t, f=13.0, haut=1240, rouges=0.0):
    for s in (-1, 1): a = S(t * f) * s; griffe(img, (540 + s * (330 - 70 * a), haut + 150 - 380 * a), (540 + s * 620, 2350), 150, 2.1, rouges)
    return img
def proj(c, x, y, z):
    rx, rz = x - c.x, z - c.z; zc = max(.2, rx * S(c.lacet) + rz * math.cos(c.lacet)); xc = rx * math.cos(c.lacet) - rz * S(c.lacet); f = 540 / math.tan(math.radians(c.champ) / 2); return 540 + f * xc / zc, 960 - f * ((y - c.y) / zc - math.tan(c.tangage)), zc
def traits(img, t, k, col=(255, 255, 255)):       # lignes de vitesse
    o = Image.new("L", (W, H), 0); d = ImageDraw.Draw(o); r = np.random.default_rng(int(t * 24))
    for a, q in zip(r.uniform(0, 6.28, 46), r.uniform(520, 900, 46)): d.line([(540 + q * math.cos(a), 900 + q * 1.35 * S(a)), (540 + 1500 * math.cos(a), 900 + 1900 * S(a))], fill=int(120 * k), width=int(r.uniform(2, 9)))
    img.paste(col, (0, 0), o.filter(ImageFilter.GaussianBlur(2))); return img


# ================= sprites =================
def garde(t, mode="tire"):
    n = int(t * 9) % 4
    def d(im):
        M.horloge(n * .3); perso(im, 540, 1650, 1200, 'garde', expr='peur', eyek=1.2, **({"aL": (42, 118), "aR": (42, 118)} if mode == "tire" else {"aL": (120 + 14 * n, 150), "aR": (130 - 12 * n, 160)} if mode == "vole" else {"aL": (70, 165), "aR": (70, 165), "blink": mode == "cache"}))
        if mode == "tire": q = ImageDraw.Draw(im); q.rounded_rectangle([500, 985, 580, 1100], 14, fill=(26, 28, 32)); q.ellipse([516, 1000, 564, 1048], fill=(8, 8, 10)); q.rectangle([528, 1100, 556, 1180], fill=(20, 22, 26))
    return F.sprite(("g096", mode, n), d, 1200)
_ROT = {}
def tourne(sp, a):
    a = int(a // 20) * 20; k = (id(sp), a)
    if k not in _ROT: r = sp.rotate(a, Image.BICUBIC, expand=True); r.info.update(hauteur=sp.info["hauteur"], axe=r.width / 2, pieds=r.height / 2); _ROT[k] = r
    return _ROT[k]
def tel():
    def d(im): perso(im, 540, 1650, 1200, 'pull', expr='peur', aL=(16, 10), aR=(64, 158)); q = ImageDraw.Draw(im); q.rounded_rectangle([700, 720, 790, 890], 12, fill=(16, 16, 20)); q.ellipse([722, 738, 752, 768], fill=(60, 70, 90))
    return F.sprite(("tel",), d, 1200)
def moi(img, t, jaw=.9, y=3000, h=2500, tilt=0.0): froid(1.0); scp096(img, 540, y, h, aL=(70, 118), aR=(70, 118), jaw=jaw, tilt=tilt + .05 * S(t * 23))


# ================= plans =================
def v_cri(t, e, u):                     # image 1 : ton propre visage, dans la vitre, qui hurle
    img = flou(une_fois("cri", lambda: cellule(Cam(z=4.2), 1.0, 0)), 10); img = Image.blend(img, Image.new("RGB", (W, H), (70, 8, 8)), .42)
    moi(img, t, .55 + .45 * vite(u, 0, .25), 3150 + 700 * u, 2700 + 900 * E(u)); d = ImageDraw.Draw(img, "RGBA"); r = np.random.default_rng(4)
    for a in r.uniform(0, 6.28, 15): L = [(560, 900)]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.3, .3)) * 190, L[-1][1] + S(a + r.uniform(-.3, .3)) * 230)) for _ in range(5)]; d.line(L, fill=(236, 246, 250, 190), width=5); d.line([(x + 5, y + 4) for x, y in L], fill=(10, 16, 20, 120), width=4)
    return secoue(img, t, 30 - 14 * u)
def v_reveil(t, e, u):                  # tes yeux s'ouvrent au ras du sol, tu te redresses, trop haut
    k = vite(u, .15, .9); c = marche(Cam(z=.8 + 1.2 * k, y=-1.25 + 1.65 * k, tangage=.55 * (1 - k), roulis=34 * (1 - k) + 4 * S(e * 5), lampe=.3, champ=82), t, .3, 1.2); img = cellule(c, t, 0); return paupiere(img, .9 * (1 - vite(u, 0, .22)) + .6 * pic(u, .42, .06))
def v_reflet(t, e, u):                  # tu lèves les mains : dans la vitre, le reflet fait pareil
    c = marche(Cam(z=2.4 + 1.9 * E(u), y=.35, tangage=-.06, lampe=.25, champ=70), t, .8, .6); img = cellule(c, t, 0, (.12 + .5 * vite(u, .6, 1), .85, 1500, 1900))
    for s in (-1, 1): griffe(img, (540 + s * 330 + 8 * S(t * 9 + s), 1900 - 620 * vite(u, 0, .5) + 10 * S(t * 7)), (540 + s * 560, 2450), 150)
    return img
def v_bras(t, e, u):                    # tes bras touchent le sol
    c = marche(Cam(z=2.6 + .5 * e, y=.45, tangage=-.62 + .06 * S(e * 2), lampe=.35, champ=80), t, .6, .7); img = cellule(c, t, 0)
    for s in (-1, 1): griffe(img, (540 + s * (190 + 26 * S(t * 3 + s)), 1020 + 60 * S(t * 4.2 + s * 1.5)), (540 + s * 520, 2500), 190, 2.6)
    return img
def v_vitre(t, e, u, k=None):           # derrière la vitre, un garde… il relève la tête
    k = (2 if u > .5 else 1) if k is None else k; img = refleter(vitre(k), t, .1, .14, 1500, 1980); z = 1.02 + .22 * vite(u, 0, .45) + .75 * vite(u, .5, .62)
    img = cam(img, t, z, (540, 860 - 40 * vite(u, .5, .62)), 3 + 16 * pic(u, .56, .1)); return rouge(img, .55 * vite(u, .55, .8))
def v_brule(t, e, u):                   # ton crâne brûle : tes mains se referment sur tes yeux
    img = cam(vitre(2), t, 2.0 + .5 * S(t * 17) * .15, (540, 840), 24); img = Image.blend(img, Image.new("RGB", (W, H), (190, 24, 12)), .32 + .22 * S(t * 26)); k = vite(u, .1, .6)
    for s in (-1, 1): griffe(img, (540 + s * (500 - 290 * k) + 12 * S(t * 37 + s), 1330 - 260 * k), (540 + s * 700, 2450), 250, 2.0)
    d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 15))
    for _ in range(5): x, y = r.uniform(0, W), -20; L = [(x, y)]; [L.append((L[-1][0] + r.uniform(-120, 120), L[-1][1] + r.uniform(120, 300))) for _ in range(5)]; d.line(L, fill=(255, 226, 200), width=int(r.uniform(3, 9)))
    return traits(secoue(rouge(img, .8), t, 24), t, .8, (255, 190, 160))
def v_explose(t, e, u):                 # tu traverses la vitre
    k = vite(u, .1, .55) ** 1.5; c = marche(Cam(z=2.6 + 4.0 * k, y=.35, champ=74 + 22 * k, lampe=.4), t, 2.0, 2.0)
    if u < .45: img = cellule(c, t, 2, (1.0, .7, 1500, 1900), flou_avant=.25 * (k > .05))
    else: img = F.vue(marche(Cam(z=.4 + 4.5 * (u - .45), y=.45, champ=94, lampe=.6), t, 2.2), t, [(garde(t, "vole"), .2, 3.6 + 3 * (u - .45), 1.8, {"sol": F.SOL + .3})], flou_avant=.35)
    if u >= .45: debris(img, (u - .45) * 1.7 + .13, 70, 540, 900, (206, 232, 238), 2600, 5, 1200, (12, 74)); img = Image.blend(img, Image.new("RGB", (W, H), (240, 250, 252)), .8 * max(0, 1 - (u - .45) / .10))
    return secoue(traits(course(rouge(img, .4), t, haut=1180), t, .7), t, 18 + 20 * pic(u, .48, .12))
GX = (-1.05, .05, 1.12)
def v_balles(t, e, u):                  # les gardes tirent, tu avances quand même
    c = marche(Cam(z=1.6 + 3.6 * E(u), y=.5, champ=84, lampe=.4, roulis=3 * S(e * 4)), t, 1.9, .7); sp = [(garde(t + i * .2), x, 7.6 + .5 * (i % 2), 1.8) for i, x in enumerate(GX)]; img = F.vue(c, t, sp, flou_avant=.14); d = ImageDraw.Draw(img); r = np.random.default_rng(int(t * 30))
    for i, x in enumerate(GX):
        X, Y, zc = proj(c, x, F.SOL + 1.0, 7.6 + .5 * (i % 2))
        if (int(t * 30) + i) % 3: lueur(img, X, Y, 620 / zc, (255, 214, 120), .9); d.polygon([(X + (330 if j % 2 else 100) / zc * math.cos(j * .628 + t * 9), Y + (330 if j % 2 else 100) / zc * S(j * .628 + t * 9)) for j in range(10)], fill=(255, 240, 190)); a = r.uniform(-.9, .9); q = r.uniform(.2, .7); x1, y1 = X + 900 * a, Y + 900 * r.uniform(-.5, .9); d.line([lerp((X, Y), (x1, y1), q), lerp((X, Y), (x1, y1), q + .4)], fill=(255, 236, 160), width=11)
    course(img, t, 10, 1300)
    for _ in range(3): x, y = 540 + r.choice([-1, 1]) * r.uniform(250, 420), r.uniform(1150, 1700); lueur(img, x, y, 90, (255, 200, 110), .8)
    return secoue(img, t, 13)
def v_revers(t, e, u):                  # un revers de main : ils s'envolent
    q = vite(u, .10, .46); v = max(0, u - .27); c = marche(Cam(z=5.3 + 1.2 * u, y=.5, lacet=-.30 + .62 * q, champ=88, lampe=.4), t, 1.2, 1.4); sp = []
    for i, x in enumerate(GX):
        w = max(0, v - .05 * i)
        if w <= 0: sp.append((garde(t + i * .2), x, 7.6, 1.8))
        else: sp.append((tourne(garde(t + i, "vole"), -(w * 900) % 360), min(1.45, x + 2.4 * w), 7.6 + 5 * w, 1.8, {"sol": F.SOL + .9 + 2.6 * w - 3.4 * w * w}))
    img = F.vue(c, t, sp, flou_lacet=.42 * pic(u, .23, .10)); a = -1.05 + 2.5 * q; griffe(img, (540 + 640 * S(a), 1230 - 430 * math.cos(a)), (820, 2450), 250, 2.4)
    if .24 < u < .42: debris(img, (u - .24) * 3, 50, 620, 880, (60, 66, 72), 2200, 6, 1500, (12, 60))
    return secoue(traits(img, t, .6 * pic(u, .28, .25)), t, 34 * pic(u, .28, .12) + 6)
def v_sortie(t, e, u):                  # tu fonces vers la porte du bunker
    c = marche(Cam(z=5 + 8.2 * u ** 1.4, y=.5, fond=15, champ=98, lampe=.4), t, 2.2); return secoue(traits(course(F.vue(c, t, flou_avant=.55), t, 15), t, .9), t, 12)
def cible(img, c, t, x, z, k=1.0):      # tu le sens à travers tout : sa silhouette rouge, son cœur qui cogne
    X, Y, zc = proj(c, x, F.SOL + .95, z); b = max(0, S(t * 7.5)) ** 3; h = max(330, 2600 / zc); sp = garde(t, "vole"); q = h / sp.info["hauteur"]; a = sp.getchannel("A").resize((max(1, int(sp.width * q)), max(1, int(sp.height * q))), Image.BILINEAR); p = (int(X - a.width / 2), int(Y - a.height / 2))
    lueur(img, X, Y, h * (.95 + .2 * b), (200, 20, 14), .62 * k); img.paste((150, 14, 12), p, a.point(lambda v: int(v * .80 * k))); bord = ImageChops.subtract(a, ImageOps.expand(a.crop((4, 4, a.width - 4, a.height - 4)).resize((a.width - 8, a.height - 8)), 4).filter(ImageFilter.MinFilter(7))); img.paste((255, 96, 66), p, bord)
    lueur(img, X, Y - h * .02, h * (.16 + .14 * b), (255, 236, 200), 1.0); d = ImageDraw.Draw(img); q = (t * 1.19) % 1; d.ellipse([X - 460 * q, Y - 460 * q, X + 460 * q, Y + 460 * q], outline=(255, 70, 50), width=max(1, int(10 * (1 - q)))); return img
def v_foret(t, e, u):                   # sprint dans la neige : les arbres défilent
    c = marche(Cam(z=-4 + 15 * e / 1.4, x=.5 * S(e * 2.2), y=.5, champ=98, lampe=.15, lacet=.10 * S(e * 2.6), roulis=5 * S(e * 2.6)), t, 2.2); img = FF.vue(c, t, flou_avant=.55); cible(img, c, t, 0, c.z + 30); FF.neige(img, t, avance=2.0); return secoue(course(rouge(img, .35), t, 15), t, 12)
def v_quatre(t, e, u):                  # à quatre pattes, au ras de la neige : la cabane au loin
    c = marche(Cam(z=6 + 12 * u, y=-.75, tangage=.06, champ=100, lampe=.15), t, 2.2); img = FF.vue(c, t, flou_avant=.6, sans=(0, 30, 9)); X, Y, zc = proj(c, 0, F.SOL, 32); q = 3900 / zc
    lumiere(cast=0); ims, d, P = calque(X - q, Y - q * 1.2, X + q, Y + 40, 1.0, (60, 40, 30)); d.rectangle([*P(X - q * .62, Y - q * .55), *P(X + q * .62, Y)], fill=(74, 50, 36)); d.polygon([P(X - q * .8, Y - q * .52), P(X, Y - q * 1.05), P(X + q * .8, Y - q * .52)], fill=(176, 190, 216)); d.rectangle([*P(X - q * .13, Y - q * .40), *P(X + q * .13, Y)], fill=(34, 22, 18)); [d.rectangle([*P(X + s * q * .38 - q * .12, Y - q * .38), *P(X + s * q * .38 + q * .12, Y - q * .16)], fill=(255, 196, 96)) for s in (-1, 1)]; relief(img, ims, X - q, Y - q * 1.2, 300, 1.0); lueur(img, X, Y - q * .25, q * .9, (255, 170, 80), .5)
    cible(img, c, t, 0, 32, .6); FF.neige(img, t, avance=2.0)
    for s in (-1, 1): a = max(0, S(t * 15 + (s > 0) * math.pi)); griffe(img, (540 + s * 300, 1650 - 420 * a), (540 + s * 640, 2400), 170, 2.0)
    return secoue(img, t, 16)
def porte_bois(img, t, casse=0.0):
    ims, d, P = calque(0, 0, W, H, 1.0, (120, 78, 46)); r = np.random.default_rng(6)
    for i in range(6): x = 40 + i * 168; c = jit((128, 84, 50), r, 10); d.rectangle([x, 0, x + 160, H], fill=c); d.rectangle([x, 0, x + 14, H], fill=light_of(c, .3)); [d.line([(x + v, 0), (x + v + r.uniform(-14, 14), H)], fill=shade_of(c, .35), width=4) for v in r.uniform(20, 150, 4)]
    for y in (380, 1420): d.rectangle([0, y, W, y + 110], fill=(96, 62, 38)); [d.ellipse([x, y + 40, x + 30, y + 70], fill=(180, 184, 190)) for x in range(100, 1000, 168)]
    d.ellipse([880, 940, 960, 1020], fill=(196, 160, 80)); relief(img, ims, 0, 0, 900, 1.0); return img
def v_porte(t, e, u):                   # sa porte : un coup… et tu passes à travers
    if u < .5:
        k = pic(u, .30, .07); img = porte_bois(Image.new("RGB", (W, H), (20, 14, 12)), t); lueur(img, 540, 1880, 500, (255, 170, 80), .4); q = vite(u, .05, .28) - vite(u, .32, .45)
        for s in (-1, 1): griffe(img, (540 + s * 230, 1500 - 560 * q), (540 + s * 600, 2450), 230, 1.9)
        if u > .30:
            d = ImageDraw.Draw(img); r = np.random.default_rng(2)
            for a in np.arange(0, 6.28, .5): L = [(540, 900)]; [L.append((L[-1][0] + math.cos(a + r.uniform(-.3, .3)) * 130, L[-1][1] + S(a + r.uniform(-.3, .3)) * 170)) for _ in range(4)]; d.line(L, fill=(30, 16, 10), width=16); d.line(L, fill=(255, 190, 100), width=5)
        return secoue(cam(img, t, 1 + .16 * k), t, 40 * k + 4)
    k = (u - .5) * 2; m = salle("cabane"); c = marche(Cam(z=.3 + 1.6 * k, y=.45, champ=92, lampe=.5), t, 1.8, 1.0); img = m.vue(c, t, [(garde(t, "peur"), .3, 7.2, 1.8, {"sol": F.SOL - .5, "coupe": True})], flou_avant=.3 * (k < .6)); debris(img, k * .9 + .13, 55, 540, 900, (124, 80, 48), 2300, 8, 1500, (30, 190)); img = Image.blend(img, Image.new("RGB", (W, H), (255, 210, 150)), .5 * max(0, 1 - k * 5)); return secoue(course(img, t, 9, 1300), t, 24 * (1 - k) + 5)
def v_la(t, e, u, ferme=True):          # il est là, recroquevillé, les yeux fermés
    m = salle("cabane"); m_ = "cache" if u > .4 else "peur"; c = marche(Cam(z=2.6 + 2.7 * E(u), y=.5, tangage=-.10 - .10 * u, champ=74 - 8 * u, lampe=.7, fond=9), t, .8, .5); c.fond = 9; img = m.vue(c, t, [(garde(t, m_), .1, 7.6, 1.8, {"sol": F.SOL - .45, "coupe": True})]); return secoue(coeur(img, t, 2.4), t, 4)
def v_trop(t, e, u):                    # trop tard : tes mains se referment, noir
    img = v_la(t, 1.0, 1.0); k = vite(u, 0, .5) ** 2
    for s in (-1, 1): griffe(img, (540 + s * (560 - 430 * k), 1250 - 300 * k), (540 + s * 760, 2450), 230 + 190 * k, 2.4)
    return assombrir(secoue(rouge(img, .5 + .5 * k), t, 30 * k), vite(u, .48, .62))
def v_calme(t, e, u):                   # dehors : plus un bruit ; tes larmes tombent dans la neige
    c = marche(Cam(z=0, y=.1 - .7 * vite(u, 0, .5), tangage=-.78 + .05 * S(e * 1.5), champ=78, lampe=.5), t, .1, .9); img = FF.vue(c, t); j = 9 * S(t * 27)
    for s in (-1, 1): griffe(img, (540 + s * 180 + j, 1060 + 20 * S(t * 2 + s)), (540 + s * 520, 2500), 200, 2.3)
    d = ImageDraw.Draw(img)
    for i in range(3): q = (e * 1.3 + i * .33) % 1; x, y = 540 + (i - 1) * 170, 260 + 1050 * q * q; d.polygon([(x, y - 90), (x + 19, y), (x, y + 24), (x - 19, y)], fill=(196, 226, 252)); d.ellipse([x - 20, y - 14, x + 20, y + 28], fill=(210, 234, 255)); lueur(img, x, y, 80, (190, 220, 255), .6)
    FF.neige(img, t); return assombrir(flou(img, 1 + 5 * max(0, S(e * 2.4)) ** 2), .85 * (1 - vite(u, 0, .16)))
def v_led(t, e, u):                     # tu relèves la tête : une lumière rouge, quelqu'un te filme
    k = vite(u, .05, .4); c = marche(Cam(z=0, y=-.6 + .8 * k, lacet=.55 * (1 - k), tangage=-.7 * (1 - k), champ=74 - 38 * vite(u, .55, .75), lampe=.9), t, .3, .8); img = FF.vue(c, t, [(tel(), 0, 6.4, 1.7, {"amb": 1.25})], flou_lacet=.25 * pic(u, .2, .12), sans=(0, 5, 4)); X, Y, zc = proj(c, .285, F.SOL + 1.24, 6.4)
    if int(t * 5) % 3: lueur(img, X, Y, 1500 / zc, (255, 30, 20), 1.0); q = 34 / zc * 2.0; ImageDraw.Draw(img).ellipse([X - q, Y - q, X + q, Y + q], fill=(255, 90, 70))
    return FF.neige(img, t)
COM = [("lea_07", "c'est quoi ce visage ??"), ("max.jr", "IL PLEURE ???"), ("noa", "attends… c'est SCP-096"), ("tom_b", "FERMEZ LES YEUX"), ("ines", "il me regarde là"), ("sam", "j'entends des pas chez moi")]
def v_direct(t, e, u, fin=False):       # l'écran du téléphone : ton visage, en direct
    fo = une_fois("dir", lambda: flou(FF.vue(Cam(z=-2, tangage=.05), 1.0), 5)); jw = 1.0 if fin else .05 + .95 * vite(u, .72, .84); moi(fo, t, jw, 2900 + 500 * vite(u, .7, .85), 2250 + 700 * vite(u, .7, .85), .1 * S(e * 2)); img = secoue(fo, t, 4 + 26 * (jw > .5)); d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, 400], fill=(0, 0, 0, 90)); d.rectangle([0, 1280, W, H], fill=(0, 0, 0, 80)); d.rounded_rectangle([150, 270, 390, 356], 18, fill=(232, 30, 44)); d.text((270, 313), TL("EN DIRECT"), font=police(36), fill=(255, 255, 255), anchor="mm"); n = 12408 if fin else int(37 + 12371 * vite(u, .12, .8)); d.rounded_rectangle([420, 270, 790, 356], 18, fill=(20, 20, 26, 200)); d.ellipse([446, 296, 494, 330], outline=(255, 255, 255), width=5); d.ellipse([462, 304, 478, 320], fill=(255, 255, 255)); d.text((520, 313), f"{n:,}".replace(",", " "), font=police(50), fill=(255, 255, 255), anchor="lm")
    v = min(len(COM), 1 + int((1 if fin else u) * 7))
    for j, (a, b) in enumerate(COM[max(0, v - 4):v]): y = 1320 + j * 88 + (0 if v > 0 else 0); d.ellipse([150, y, 210, y + 60], fill=[(230, 120, 60), (90, 160, 230), (120, 200, 120), (200, 110, 210)][(j + v) % 4]); d.text((230, y + 2), a, font=police(24), fill=(190, 196, 206)); d.text((230, y + 28), TL(b), font=police(33), fill=(255, 255, 255))
    if not fin and .72 < u < .80: img = Image.blend(img, Image.new("RGB", (W, H), (255, 240, 240)), .5 * (1 - (u - .72) / .08))
    return img

LUT = [min(255, int(255 * (v / 255) ** .74)) for v in range(256)] * 3

# ================= LE HOOK : tu démembres un garde (encre noire, jamais de sang rouge) =================
ENCRE = (15, 11, 24); GH = 1000                       # GH = taille du garde à l'écran
def morceaux(etat):
    """le garde découpé : tête, deux bras, deux jambes, torse ; chaque morceau est centré sur son articulation, avec un moignon noir"""
    out = {}; a = Image.new("RGB", (W + 700, 1800), (0, 0, 0)); g = dict(M.LIGHT)
    def dessin(bg):
        im = Image.new("RGB", (W + 700, 1800), bg); lumiere(d=(-.3, -.8), rim=(214, 232, 240), sh=(10, 12, 24), ks=.6, kr=.46, cast=0); garde_vie, M.VIE = M.VIE, False; now = M.NOW; M.horloge(.37)
        try: perso(im, 890, 1500, GH, 'garde', expr='peur', eyek=1.45, aL=(88, 92), aR=(88, 92))
        finally: M.VIE = garde_vie; M.horloge(now)
        return np.asarray(im, np.float32)
    n, b = dessin((0, 0, 0)), dessin((255, 255, 255)); al = np.clip(1 - (b - n).mean(2) / 255, 0, 1); rgb = np.clip(n / np.maximum(al, .02)[..., None], 0, 255); yy_, xx_ = np.mgrid[0:1800, 0:W + 700]; u, v = (xx_ - 890) / GH, (1500 - yy_) / GH
    bras_ = (np.abs(u) > .142) & (v < .735) & (v > .50); zones = {"brasG": (bras_ & (u < 0), -.142, .650), "brasD": (bras_ & (u > 0), .142, .650), "tete": ((v >= .722) & ~bras_, 0, .722), "jambeG": ((v < .385) & (u < 0) & ~bras_, -.058, .385), "jambeD": ((v < .385) & (u >= 0) & ~bras_, .058, .385), "torse": ((v >= .385) & (v < .722) & ~bras_, 0, .55)}
    for nom, (z, px, py) in zones.items():
        m = (al * z * 255).astype(np.uint8); im = Image.fromarray(np.dstack([rgb, m]).astype(np.uint8), "RGBA"); R_ = 900; q = Image.new("RGBA", (2 * R_, 2 * R_), ENCRE + (0,)); q.paste(im, (int(R_ - 890 - px * GH), int(R_ - 1500 + py * GH))); d = ImageDraw.Draw(q); r = np.random.default_rng(len(nom) + ord(nom[-1]))
        def moignon(x, y, w, h):
            w, h = w * GH / 1250, h * GH / 1250
            d.polygon([(x + w * (1 + r.uniform(-.1, .28)) * math.cos(k), y + h * (1 + r.uniform(-.1, .28)) * S(k)) for k in np.arange(0, 6.28, .35)], fill=ENCRE); d.ellipse([x - w * .42, y - h * .42, x + w * .42, y + h * .42], fill=(232, 226, 210)); d.ellipse([x - w * .2, y - h * .2, x + w * .2, y + h * .2], fill=(150, 140, 130))
        if nom == "torse":
            for p in ((-.142, .65), (.142, .65)) if etat >= 1 else (): moignon(R_ + p[0] * GH, R_ - (p[1] - .55) * GH, 34, 50)
            if etat >= 2: moignon(R_, R_ - (.722 - .55) * GH, 62, 26)
            if etat >= 3: [moignon(R_ + k * .058 * GH, R_ + (.55 - .385) * GH, 44, 26) for k in (-1, 1)]
        elif etat >= (1 if 'bras' in nom else 2 if nom == 'tete' else 3): moignon(R_, R_, 34 if "bras" in nom else 60 if nom == "tete" else 44, 50 if "bras" in nom else 28)
        out[nom] = q
    M.LIGHT.clear(); M.LIGHT.update(g); return out
_MX = {}; ETAT = [0]                                 # 0 entier, 1 sans bras, 2 sans tête, 3 en morceaux
def poser(img, nom, x, y, a=0.0, k=1.0, kx=1.0):
    if ETAT[0] not in _MX: _MX[ETAT[0]] = morceaux(ETAT[0])
    sp = _MX[ETAT[0]][nom]; q = max(8, int(1800 * k)); im = sp.resize((q, q), Image.BILINEAR)
    if kx != 1.0: im = im.transform((q, q), Image.AFFINE, (1 / kx, 0, q / 2 - q / 2 / kx, 0, 1, 0), Image.BILINEAR)
    if a: im = im.rotate(a, Image.BICUBIC)
    m = im.getchannel("A"); img.paste((4, 4, 10), (int(x - q / 2 + 22), int(y - q / 2 + 30)), m.point(lambda v: int(v * .35))); img.paste(im.convert("RGB"), (int(x - q / 2), int(y - q / 2)), m)
def gicle(img, x, y, e, a0, ouv=.7, n=46, v=1500, seed=1):
    """jet d'encre noire balistique, avec reflets violets"""
    if e <= 0: return
    d = ImageDraw.Draw(img); r = np.random.default_rng(seed)
    for a, s, z, dt in zip(r.normal(a0, ouv * .5, n), r.uniform(.25, 1, n), r.uniform(8, 34, n), r.uniform(0, .22, n)):
        q = e - dt
        if q <= 0 or q > 1.1: continue
        f = lambda w: (x + math.cos(a) * v * s * w, y + S(a) * v * s * w + 1500 * w * w); p, o = f(q), f(max(0, q - .035)); d.line([o, p], fill=ENCRE, width=int(z)); d.ellipse([p[0] - z * .62, p[1] - z * .62, p[0] + z * .62, p[1] + z * .62], fill=ENCRE); d.ellipse([p[0] - z * .34, p[1] - z * .40, p[0] - z * .02, p[1] - z * .10], fill=(112, 96, 160))
def eclabousse(img, e, seed=5, n=9):                    # l'encre arrive sur tes yeux, puis coule
    if e <= 0: return
    d = ImageDraw.Draw(img); r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, z = r.uniform(40, W - 40), r.choice([r.uniform(60, 620), r.uniform(1250, 1850)]), r.uniform(26, 78); c = min(1, e / .06); d.polygon([(x + z * c * r.uniform(.75, 1.5) * math.cos(k), y + z * c * r.uniform(.75, 1.5) * S(k)) for k in np.arange(0, 6.28, .4)], fill=ENCRE); l = 260 * e * r.uniform(.3, 1); d.line([(x, y), (x, y + l)], fill=ENCRE, width=int(z * .34)); d.ellipse([x - z * .22, y + l - z * .2, x + z * .22, y + l + z * .3], fill=ENCRE); d.ellipse([x - z * .4, y - z * .45, x - z * .1, y - z * .2], fill=(104, 90, 150))
def tir_fond(t):                                         # couloir + deux collègues terrifiés derrière
    return F.vue(marche(Cam(z=2.0, y=.42, champ=80, lampe=.8), t, .25, 1.6), t, [(garde(t, "peur"), -1.05, 6.6, 1.8), (garde(t + .3, "peur"), 1.15, 7.3, 1.8)])
def poing(img, c, axe, ep, coude, gros, ferme, partie):
    """ta main qui se referme sur un membre. c = centre de la prise, axe = direction du membre (radians), ep = épaisseur, ferme 0..1.
    partie "fond" : avant-bras et paume, derrière le membre ; "avant" : les quatre doigts repliés par-dessus"""
    ux, uy = math.cos(axe), S(axe); vx, vy = -uy, ux
    if (coude[0] - c[0]) * vx + (coude[1] - c[1]) * vy < 0: vx, vy = -vx, -vy            # v = côté d'où vient la main
    at = lambda i, v: (c[0] + ux * i + vx * v, c[1] + uy * i + vy * v); ims, d, P = calque(-300, -200, W + 300, H + 500, 1.0, OS); dk, md, lt = shade_of(OS, .66), shade_of(OS, .32), light_of(OS, .5); g = gros * .20
    if partie == "fond":
        w = at(0, ep * .5 + gros * .72); m = lerp(coude, w, .45); m = (m[0] + (60 if coude[0] > 540 else -60), m[1])
        for p, q, e0, e1 in ((coude, m, .95, .66), (m, w, .70, .46)):
            for v in np.linspace(0, 1, 40): r = gros * (e0 + (e1 - e0) * v) * .5; x, y = P(*lerp(p, q, v)); d.ellipse([x - r, y - r, x + r, y + r], fill=OS)
            for k in (-.2, .02, .22): d.line([(P(*lerp(p, q, v))[0] + gros * k * (1 - .4 * v) + 5 * S(v * 14 + k * 9), P(*lerp(p, q, v))[1]) for v in np.linspace(.05, .97, 14)], fill=dk if k > 0 else md, width=max(3, int(gros * .045)), joint="curve")
        d.polygon([P(*q) for q in (at(-gros * .24, ep * .5 + gros * .78), at(-gros * .42, ep * .5 + gros * .2), at(-gros * .34, ep * .1), at(gros * .34, ep * .1), at(gros * .42, ep * .5 + gros * .2), at(gros * .24, ep * .5 + gros * .78))], fill=OS)
        p0, p1, p2 = at(-gros * .40, ep * .5 + gros * .45), at(-gros * .72, ep * .1), at(-gros * (.62 - .2 * ferme), -ep * .5 - gros * .12); [limb(d, [P(*x), P(*y)], g * z, OS) for x, y, z in ((p0, p1, 1.15), (p1, p2, .95))]
    else:
        o = Image.new("L", (W // 4, H // 4), 0); od = ImageDraw.Draw(o)
        for i in range(4):
            k = (i - 1.5) / 1.5; f = cl(ferme * 1.35 - i * .10); base = at(k * gros * .42, ep * .5 + gros * .10); j1 = at(k * gros * (.62 - .16 * f), ep * (.5 - .55 * f) - gros * .34 * (1 - f)); j2 = at(k * gros * (.80 - .36 * f), -ep * (.5 + .02 * f) - gros * (.80 * (1 - f) - .02)); j3 = at(k * gros * (.92 - .50 * f), lerp((0, -ep * .5 - gros * 1.25), (0, -ep * .16), f)[1])
            bosse = gros * .11 * f; j1 = (j1[0], j1[1] - bosse); od.line([(q[0] / 4 + 5, q[1] / 4 + 7) for q in (base, j1, j2, j3)], fill=190, width=max(2, int(g * 1.5 / 4)))
            for x, y, z in ((base, j1, 1.12), (j1, j2, 1.0), (j2, j3, .84)): limb(d, [P(*x), P(*y)], g * z * 1.24, dk); limb(d, [P(*x), P(*y)], g * z, OS); d.line([P(*lerp(x, y, .15)), P(*lerp(x, y, .85))], fill=md, width=max(2, int(g * .13)))
            for q, z in ((base, 1.2), (j1, 1.34), (j2, 1.14)): X, Y = P(*q); r = g * z * .56; d.ellipse([X - r, Y - r, X + r, Y + r], fill=lt); d.arc([X - r, Y - r, X + r, Y + r], 20, 200, fill=dk, width=max(3, int(g * .14)))
            L = math.hypot(j3[0] - j2[0], j3[1] - j2[1]) + 1e-6; ex, ey = (j3[0] - j2[0]) / L, (j3[1] - j2[1]) / L; X, Y = P(*j3); d.polygon([(X - ey * g * .42, Y + ex * g * .42), (X + ey * g * .42, Y - ex * g * .42), (X + ex * g * 1.7, Y + ey * g * 1.7)], fill=(40, 32, 34))
        img.paste((6, 5, 12), (0, 0), o.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC).point(lambda v: int(v * .7)))
    ims = horreur(ims, 23, .7, .8); lumiere(d=(-.2, -.8), rim=(206, 224, 250), sh=(14, 14, 32), ks=.72, kr=.46, cast=.3, co=(12, 16)); relief(img, ims, -300, -200, 900, 1.0)
def fibres(img, p, q, k, l, t, n=9):                     # tissu, tendons et encre qui s'étirent entre les deux moignons, puis cassent
    d = ImageDraw.Draw(img); r = np.random.default_rng(31); L = math.hypot(q[0] - p[0], q[1] - p[1]) + 1; nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
    for i in range(n):
        o = (i / (n - 1) - .5) * l; o2 = o * r.uniform(.5, 1.1); a, b = (p[0] + nx * o, p[1] + ny * o), (q[0] + nx * o2, q[1] + ny * o2); casse = cl((k - r.uniform(.25, 1)) * 5); c = ((70, 84, 96), ENCRE, (196, 186, 170))[i % 3]; w = int(16 * (1 - .55 * k)) if i % 3 else 10; pli = lambda v: 14 * S(v * 3.1) * S(t * 30 + i)
        for u0, u1 in ((0, .5 - .42 * casse), (.5 + .42 * casse, 1)): d.line([(lerp(a, b, v)[0] + nx * pli(v), lerp(a, b, v)[1] + ny * pli(v) + 40 * casse * abs(v - (0 if u0 == 0 else 1))) for v in np.linspace(u0, u1, 6)], fill=c, width=max(3, w), joint="curve")
U1, U2, U3 = .24, .62, .86                               # les bras cèdent, la tête cède, le corps s'écroule
def v_demembre(t, e, u):
    D = e / u if u > .02 else 3.3; e1, e2, e3 = (u - U1) * D, (u - U2) * D, (u - U3) * D; serre = vite(u, 0, .075); tire = vite(u, .08, U1); lache = max(0, u - .43) * D; tetep = vite(u, .43, .51); cou = vite(u, .52, U2); q1, q2 = max(0, e1), max(0, e2); tombe = max(0, u - .70) * D
    ETAT[0] = 0 if tire < .45 else 1 if cou < .4 else 2 if tombe <= 0 else 3; img = tir_fond(t); trem = (5 + 9 * tire) * (e1 < 0) + (4 + 9 * cou) * (e2 < 0) * (tetep > 0) + 3; sx, sy = 540 + trem * S(t * 43), 830 + trem * .6 * S(t * 37) + 10 * tire * (e1 < 0); J = lambda px, py: (sx + px * GH, sy - (py - .55) * GH); ch = 1900 * tombe * tombe
    for s, nom in ((-1, "jambeG"), (1, "jambeD")): x, y = J(s * .058, .385); poser(img, nom, x + s * 420 * tombe, y + ch * .8 - 120 * tombe, 15 * S(t * 15 + s * 1.4) * (e2 < 0) + s * 200 * tombe)
    tx0, ty0 = J(-.125, .60); prise = tetep * (1 - vite(tombe, 0, .12))                   # main gauche : elle bloque le torse
    if prise > .02: poing(img, (tx0 - 340 * (1 - tetep), ty0 + 500 * (1 - tetep)), 1.45, 120, (-120, 2050), 215, prise, "fond")
    poser(img, "torse", sx, sy + ch, (4 * S(t * 19) if e2 < 0 else -50 * tombe))
    if prise > .02: poing(img, (tx0 - 340 * (1 - tetep), ty0 + 500 * (1 - tetep)), 1.45, 120, (-120, 2050), 215, prise, "avant")
    # ---- les bras : le poing se ferme, ça s'étire, ça craque, le bras pend dans ta main ----
    w = GH * .185
    for s, nom in ((-1, "brasG"), (1, "brasD")):
        X, Y = J(s * .142, .650); etire = 1 + .20 * tire * (e1 < 0); ecart = 46 * vite(tire, .4, 1); k = 1 - math.exp(-5 * q1); pend = (90 * k + 26 * math.exp(-2.2 * q1) * S(q1 * 9) * (q1 > 0)); a = s * pend; G0 = (X + s * (w * etire + ecart), Y); G = (G0[0] - s * 14 * k, G0[1] - 120 * k + 7 * S(t * 33)); r = math.radians(a); lo = w * etire; vec = (s * lo * math.cos(r), -s * lo * S(r)); jx, jy = (X + s * ecart, Y) if e1 < 0 else (G[0] - vec[0], G[1] - vec[1])
        if lache > 0: jy += 2100 * lache * lache; jx += s * 160 * lache
        if lache < .85:
            axe = math.atan2(vec[1], vec[0]) if e1 >= 0 else 0; vis = lache < .16; dy = 1200 * (1 - vite(lache, .16, 0)) if lache > 0 else 0; C = (G[0], G[1] + 190 * (1 - serre)); cd = (540 + s * 640, 2050)
            if vis: poing(img, C, axe if abs(axe) > .01 else 0, GH * .075, cd, 205, serre * (1 - vite(lache, 0, .1)), "fond")
            poser(img, nom, jx, jy, a + s * 220 * lache, 1.0, etire)
            if vis: poing(img, C, axe if abs(axe) > .01 else 0, GH * .075, cd, 205, serre * (1 - vite(lache, 0, .1)), "avant")
        if tire > .45 and q1 < .30: fibres(img, (X, Y), (jx, jy), .5 * vite(tire, .45, 1) + 2.2 * q1, 78, t)
        if e1 > 0: gicle(img, X, Y, e1, .9 if s > 0 else 2.24, .8, 26, 760, 3 + s); gicle(img, jx, jy, e1, 1.57, .5, 16, 420, 8 + s)
    # ---- la tête : la main la prend par le côté, le cou s'étire, puis elle vient jusqu'à tes yeux ----
    hx, hy = J(0, .722); lev = 1 - math.exp(-4.2 * q2); jet = vite(u, .88, 1.0); z = 1 + .75 * lev + 2.4 * jet ** 2; hx2, hy2 = hx + 6 * S(t * 27), hy - 54 * cou * (e2 < 0) - (54 + 20 * lev) * (e2 >= 0) + 330 * lev + 300 * jet; ang = (7 * S(t * 25) * (e2 < 0) + 9 * S(q2 * 7) * (e2 >= 0) - 40 * jet); C = (hx2 + (.105 * GH) * z + 420 * (1 - tetep), hy2 - .115 * GH * z + 420 * (1 - tetep)); cd = (1240, 2150); fe = vite(tetep, .55, 1) * (1 - vite(jet, 0, .25)); main_ = tetep > .02 and jet < .3
    if e2 >= 0: gicle(img, hx, hy + 14, e2, -1.57, .7, 40, 950, 21)
    if main_: poing(img, C, 1.40, .15 * GH * z, cd, 215 + 60 * lev, fe, "fond")
    poser(img, "tete", hx2, hy2, ang, z)
    if cou > .35 and q2 < .3: fibres(img, (hx, hy + 6), (hx2, hy2), .5 * cou + 2.2 * q2, 104, t, 11)
    if e2 > .05 and jet < .5:                            # l'encre goutte du cou
        d = ImageDraw.Draw(img); [d.line([(hx2 + o * z, hy2 + 14 * z), (hx2 + o * z, hy2 + (40 + 260 * ((q2 * 1.4 + abs(o) * .013) % 1)) * z)], fill=ENCRE, width=int(15 * z)) for o in (-44, -12, 20, 48)]
    if main_: poing(img, C, 1.40, .15 * GH * z, cd, 215 + 60 * lev, fe, "avant")
    d = max(math.exp(-e1 * 8) if e1 > 0 else 0, math.exp(-e2 * 8) if e2 > 0 else 0)
    if e2 > .12: eclabousse(img, e2 - .12, 9, 4)
    return secoue(img, t, 5 + 7 * max(tire * (e1 < 0), cou * (e2 < 0)) + 30 * d)

SHOTS = {0: [(0, v_demembre), (.64, v_reveil), (.80, v_reflet)], 1: [(0, v_bras)], 2: [(0, v_vitre)], 3: [(0, v_brule)], 4: [(0, v_explose)], 5: [(0, v_balles)], 6: [(0, v_revers), (.62, v_sortie)],
         7: [(0, v_foret), (.55, v_quatre)], 8: [(0, v_porte)], 9: [(0, v_la)], 10: [(0, v_trop)], 11: [(0, v_calme)], 12: [(0, v_led), (.30, v_direct)]}
DEC, PARLANTS, ICONES, CHOIX_ANIME = {}, (), {}, False
CAMERA = {n: [(0, 1.03, 540, 960, "c")] for n in range(14)}
def fond(n): return Image.new("RGB", (W, H))
def plan(i, e, u, t):
    M.horloge(t); f, el, ul = M.segment(SHOTS, i, e, u); im = (f or v_direct)(t, el, ul).convert("RGB"); return im.point(LUT)
