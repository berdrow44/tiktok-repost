# mundo.py : le sac (repris de l'essai) et la cage thoracique
import importlib.util
from kit import *
import sac_3d as SM
def C1(): SM.C1()
def C2():
    mundo('ceu4_noite', amb='#8A3A78', forca=.45, chao='#4A1240'); ch = mtex('chair', 'terra', (3, 4), alt='lona', fb=.5, rug=.35, esp=.6, tinta='#E8709A', cor_mul=1.2); n, k = 90, 44; a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []
    for j in range(k):
        u = j / (k - 1); r = 1.95 * max(.004, math.sin(math.pi * min(1., u * .94 + .06))) ** .5; p = .05 * np.sin(a * 7 + u * 6) + .035 * np.sin(u * 40) + .03 * np.sin(a * 15 - u * 11); V.append(np.c_[np.cos(a) * r * (1 + p), .3 + np.sin(a) * r * 1.35 * (1 + p), np.full(n, -.5 + 3.9 * u)])
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; uv = [q for j in range(k - 1) for i in range(n) for q in ((i / n, j / k), ((i + 1) / n, j / k), ((i + 1) / n, (j + 1) / k), (i / n, (j + 1) / k))]; malha('chair', np.concatenate(V), F, ch, uv, liso=True)
    cil('bas', 1.9, .06, (0, .3, -.38), ch, n=60)
    os_ = mat('os', '#F6E8CC', rug=.45, esp=.5)
    for i in range(7):                                   # les cotes, puis les vertebres
        z = .15 + i * .40; R = 1.62 * math.sin(math.pi * (.24 + .085 * i)) ** .5
        for s in (-1, 1): tubo('cote', [(s * R * math.sin(t), .35 + 1.75 * math.cos(t), z - .30 * math.sin(t * .75)) for t in np.linspace(.08, 1.95, 26)], .062, os_, 14)
    for i in range(12): z = -.1 + i * .27; cil('vert', .15, .19, (0, 2.06, z), os_, n=24, bis=.04); caixa('ap', (.46, .10, .07), (0, 2.02, z), os_, bis=.03)
    luz((-.8, .3, 1.9), 48, '#FF8A48', .35, True); luz((.8, .3, 1.9), 48, '#FF8A48', .35, True); luz((0, -.6, .6), 34, '#C86AFF', .4)
