# Sculpture d'un monstre (fiches/<nom>.json) par champs de distance -> travail/<nom>/*.npz (x droite, -y vers la caméra, z haut). python sculpte.py <nom>
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiche
NOM = sys.argv[1] if len(sys.argv) > 1 else os.environ["MONSTRE"]; os.environ["MONSTRE"] = NOM; K = fiche.charger(NOM); OUT = fiche.travail(NOM)
from multiprocessing import Pool
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
def sm(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)      # union douce
def sub(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a * (1 - h) - b * h + k * h * (1 - h)     # creuser b dans a
def ell(P, c, r): q = [(P[i] - c[i]) / r[i] for i in range(3)]; n = np.sqrt(sum(v * v for v in q)) + 1e-6; g = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))) + 1e-6; return n * (n - 1) / g
def cap(P, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1; a, b = np.array(a, float), np.array(b, float); d = b - a; h = np.clip(sum((P[i] - a[i]) * d[i] for i in range(3)) / (d @ d), 0, 1); return np.sqrt(sum((P[i] - a[i] - d[i] * h) ** 2 for i in range(3))) - (r0 + (r1 - r0) * h)
def grille(lo, hi, pas): ax = [np.arange(lo[i], hi[i], pas, np.float32) for i in range(3)]; return np.meshgrid(*ax, indexing="ij")
def bruit(sh, s, seed): g = gaussian_filter(np.random.default_rng(seed).normal(0, 1, sh).astype(np.float32), s); return g / g.std()
def maille(D, lo, pas, nom, col=None):
    v, f, n, _ = marching_cubes(D, 0.0); i = np.clip(np.round(v).astype(int), 0, np.array(D.shape) - 1); o = dict(v=(v * pas + np.array(lo)).astype(np.float32), f=f[:, ::-1])
    if col is not None: o["c"] = col[i[:, 0], i[:, 1], i[:, 2]]
    np.savez(f"{OUT}/{nom}", **o); print(nom, len(v), flush=True)
def zc(x, j): return -.42 + .95 * x * x - .20 * j
def hh(x, j): return (.13 + .24 * j) * np.sqrt(np.clip(1 - (x / .50) ** 2, 0, 1))
def mel(a, b, k): k = np.clip(k, 0, 1)[..., None]; return a * (1 - k) + np.array(b, np.float32) * k
def tete(j):
    pas = .0125; lo, hi = (-.85, -1.15, -1.45), (.85, .95, 1.1); P = grille(lo, hi, pas); x, y, z = P; ax = np.abs(x); A = (ax, y, z); dj = .34 * j
    D = ell(P, (0, .12, .35), (.60, .70, .66)); D = sm(D, ell(P, (0, -.18, -.08), (.47, .44, .62)), .18); D = sm(D, ell(P, (0, -.26, -.70 - dj), (.33, .33, .22)), .16); D = sm(D, cap(A, (.45, 0, -.1), (.27, -.24, -.66 - dj), .10, .10), .12)
    D = sm(D, cap(A, (.50, -.26, -.02), (.30, -.56, -.10), .10, .09), .10); D = sm(D, cap(A, (.47, -.44, .37), (.07, -.60, .19), .10, .085), .07)          # pommettes, sourcils
    D = sub(D, ell(A, (.235, -.70, .10), (.165, .30, .135)), .06); D = sub(D, ell(A, (.44, -.40, -.32), (.09, .12, .20)), .16)        # orbites, joues creuses
    if K["nez"]: D = sm(D, cap(P, (0, -.56, .16), (0, -.84, -.06), .065, .085), .06); D = sm(D, cap(P, (0, -.84, -.06), (0, -.88, -.17), .085, .04), .05); D = sm(D, ell(A, (.085, -.70, -.11), (.06, .09, .055)), .05); D = sub(D, ell(A, (.05, -.80, -.17), (.03, .05, .035)), .02)
    D = sm(D, ell(A, (.63, .10, .12), (.07, .16, .22)), .06); D = sm(D, cap(A, (.62, .14, .2), (.80, .24, .50), .06, .015), .06)
    H = hh(x, j); u = np.sqrt((x / .50) ** 2 + ((z - zc(x, j)) / (.13 + .24 * j)) ** 2); b = (u - 1) * (.13 + .24 * j) * .9; b = np.minimum(b, .3); lev = np.sqrt(b ** 2 + np.maximum(0, y + .30) ** 2)
    D = np.where(y < -.2, D - .035 * np.exp(-((b - .035) / .045) ** 2), D); D = sub(D, np.maximum(b, y + .22), .03)          # lèvres puis bouche
    for k, d in ((.13, .020), (.21, .013), (.29, .009)): D = D + d * np.exp(-((b - k) / .014) ** 2) * (ax > .16) * (y < -.05)        # plis du sourire
    e = np.sqrt(((ax - .235) / 1.15) ** 2 + (z - .09) ** 2); D = D + sum(d * np.exp(-((e - r) / .011) ** 2) for r, d in ((.185, .016), (.225, .011), (.265, .007))) * (y < -.3) * (z < .12)
    fr = np.clip((z - .33) / .08, 0, 1) * np.clip((.75 - z) / .1, 0, 1) * (y < 0); D = D + .010 * fr * np.maximum(0, np.sin(z * 62 + 2.2 * np.sin(x * 5) + 1.2 * np.sin(ax * 11))) ** 3
    n1, n2 = bruit(D.shape, 1.6, 1), bruit(D.shape, 7, 2); D = D + .0045 * n1 + .010 * n2; n3 = bruit(D.shape, (1, 1, 7), 5)
    C = np.empty(D.shape + (3,), np.float32); C[:] = K["peau"]; C = mel(C, K["peau2"], .5 + .4 * n2); C = mel(C, (.16, .07, .10), 1.15 - e / .27 - (y > -.3) * 2); C = mel(C, K["bouche"], 1.25 - np.maximum(b, 0) / .13 - (y > -.05) * 2 + .16 * n3); C = mel(C, (.10, .01, .015), (b < .0) * 1.0); C = mel(C, (.55, .16, .12), (.75 if K["nez"] else -9) - np.sqrt(x ** 2 + (y + .86) ** 2 + (z + .1) ** 2) / .22); C = mel(C, (.10, .08, .06), .55 * (n3 > 1.35)); C = mel(C, (.35, .03, .05), .6 * ((n1 > 1.9) & (n2 > .4)))
    maille(D, lo, pas, f"tete_{int(round(j * 10)):02d}.npz", C)
def bonnet(_):
    pas = .016; lo, hi = (-1.0, -1.0, .2), (1.5, 1.1, 1.95); P = grille(lo, hi, pas); x, y, z = P; Q = [(0, .10, .62, .66), (.04, .14, .92, .54), (.16, .20, 1.24, .39), (.40, .22, 1.50, .27), (.72, .14, 1.58, .18), (1.0, .02, 1.40, .12), (1.12, -.06, 1.12, .07)]; D = None
    for a, b in zip(Q, Q[1:]): d = cap(P, a[:3], b[:3], a[3], b[3]); D = d if D is None else sm(D, d, .08)
    n = bruit(D.shape, 6, 3); m = bruit(D.shape, 1.2, 4); D = np.maximum(D, .5 - z); D = D + .022 * np.sin(z * 17 + 3 * x + 1.6 * n) * np.clip((z - .75) * 3, 0, 1) + .012 * n + .003 * m; C = np.empty(D.shape + (3,), np.float32); C[:] = K["bonnet"]; C = mel(C, np.array(K["bonnet"]) * .3, .35 + .45 * n); C = mel(C, (.05, .02, .02), .8 * (m > 1.9)); maille(D, lo, pas, "bonnet.npz", C)
def corps(_):
    pas = .03; lo, hi = (-1.6, -1.1, -2.6), (1.6, 1.3, .9); P = grille(lo, hi, pas); x, y, z = P; ax = np.abs(x); A = (ax, y, z)      # origine = base du cou
    D = ell(P, (0, .1, -.55), (.92, .62, .80)); D = sm(D, ell(P, (0, .15, -1.75), (.62, .48, .75)), .4); D = sm(D, cap(A, (.2, .1, .0), (1.12, .12, -.18), .30, .27), .2); D = sm(D, cap(P, (0, .1, -.1), (0, -.1, .75), .26, .22), .15); n, m = bruit(D.shape, 3.5, 6), bruit(D.shape, 1.1, 7); an = np.arctan2(y, x); ourlet = z + 2.3 + .16 * np.sin(an * 9) + .1 * np.sin(an * 23)
    fente = np.exp(-(x / (.10 + .05 * n)) ** 2) * (y < 0); cote = np.sin(z * 26 + 5 * ax); D = D + .05 * np.sin(an * 7 + 2 * z + n) * (z < -.9) + .03 * n + .07 * fente * (z < 0) + .03 * fente * cote; D = np.maximum(D, -ourlet); C = np.empty(D.shape + (3,), np.float32); C[:] = K["habit"]; C = mel(C, K["habit2"], .3 + .4 * n); C = mel(C, np.array(K["peau"]) * .96, 1.6 * fente - .5 + .4 * cote * fente); C = mel(C, np.array(K["peau"]) * .95, (z > .06) * 1.0)
    if K["col"]: C = mel(C, K["col"], 1.2 * (np.abs(z + 2.16) < .12))
    if K["ceinture"]: C = mel(C, (.03, .025, .025), 1.0 * (np.abs(z + 1.35 + .03 * n) < .10))
    maille(D, lo, pas, "corps.npz", C)
def os_(a):       # os de longueur 1 le long de z : (nom, rayon haut, milieu, bas, renflement)
    nom, L, r0, r1, r2, kn = a; pas = min(.016, r1 / 5); R = max(r0, r1, r2, kn) * 1.5; lo, hi = (-R, -R, -kn * 1.7), (R, R, L + kn * 1.7); P = grille(lo, hi, pas); x, y, z = P; D = cap(P, (0, 0, 0), (0, 0, L * .45), r0, r1); D = sm(D, cap(P, (0, 0, L * .4), (0, 0, L), r1, r2), r1 * .8); D = sm(D, ell(P, (0, 0, L), (kn, kn, kn * 1.1)), kn * .7); D = sm(D, ell(P, (0, 0, 0), (r0 * 1.1,) * 3), r0 * .5); an = np.arctan2(y, x); n, m, f = bruit(D.shape, 5, 8), bruit(D.shape, 1.2, 9), bruit(D.shape, (1, 1, 9), 10)
    D = D + r1 * (.13 * np.abs(np.sin(an * 2.5 + 1.5 * z)) + .05 * n + .035 * f + .02 * m); C = np.empty(D.shape + (3,), np.float32); C[:] = np.array(K["peau"]) * .96; C = mel(C, np.array(K["peau2"]) * .88, .45 + .4 * n); C = mel(C, (.40, .10, .09), .9 - np.abs(z - L) / (kn * 2.2)); C = mel(C, (.09, .06, .06), .65 * (f > 1.25)); C = mel(C, (.33, .03, .04), .6 * ((m > 1.7) & (n > .3))); maille(D, lo, pas, nom + ".npz", C)
def cornes(_):         # deux cornes annelées, courbées vers l'arrière puis l'avant
    pas = .02; k = float(K["cornes"]); lo, hi = (-1.7, -1.3, .3), (1.7, 1.5, 1.0 + 1.5 * k); P = grille(lo, hi, pas); x, y, z = P; A = (np.abs(x), y, z); Q = [(.30, -.12, .72, .17), (.52, .10, .72 + .42 * k, .145), (.86, .22, .72 + .78 * k, .11), (1.14, .06, .72 + 1.06 * k, .07), (1.20, -.18, .72 + 1.30 * k, .02)]; D = None
    for a, b in zip(Q, Q[1:]): d = cap(A, a[:3], b[:3], a[3], b[3]); D = d if D is None else sm(D, d, .06)
    n = bruit(D.shape, 3, 21); D = D + .007 * np.sin(z * 46 + 9 * A[0]) + .006 * n; c = np.array(K["cornes_couleur"]); C = np.empty(D.shape + (3,), np.float32); C[:] = c; C = mel(C, c * .35, .4 + .4 * np.sin(z * 46 + 9 * A[0])); C = mel(C, np.minimum(1, c * 2.4 + .08), (z - .72 - .8 * k) / .5); maille(D, lo, pas, "cornes.npz", C)
def T(a): return a[0](a[1])
if __name__ == "__main__":
    L = [(tete, j / 10) for j in (0, 2, 4, 6, 8, 10)] + [(bonnet, 0)] * bool(K["bonnet"]) + [(cornes, 0)] * bool(K["cornes"]) + [(corps, 0)] + [(os_, a) for a in (("bras", 1.9, .15, .12, .12, .17), ("avant", 2.0, .15, .105, .08, .11), ("paume", .5, .11, .17, .19, .20), ("phal", .34, .055, .042, .042, .058))]
    with Pool(min(5, os.cpu_count() or 2)) as p: p.map(T, L, 1)
