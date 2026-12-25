# mundo.py : l'interieur du sac, la place de Dresde la nuit, le pont sur le fleuve
from kit import *
from pecas3 import prisma
def C1():
    """dans le sac : une poche de cuir plissee, une couture en haut qui laisse passer la lumiere"""
    mundo('ceu4_noite', amb='#7A4A3A', forca=.35, chao='#3A1A1E'); cu = mtex('cuir', 'terra', (4, 3), alt='lona', fb=.6, rug=.55, esp=.4, tinta='#D08A60', cor_mul=1.1)
    n, k = 96, 40; V = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for j in range(k):
        u = j / (k - 1); z = -.05 + 3.0 * u; r = 1.95 * max(.004, math.sin(math.pi * min(1., u * .92 + .08))) ** .55; pli = .055 * np.sin(a * 11 + 2.2 * math.sin(u * 5)) + .10 * u ** 3 * np.sin(a * 22) + .05 * np.sin(a * 5 + u * 9); V.append(np.c_[np.cos(a) * r * (1 + pli), .5 + np.sin(a) * r * (1 + pli), np.full(n, z)])
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; uv = [p for j in range(k - 1) for i in range(n) for p in ((i / n, j / k), ((i + 1) / n, j / k), ((i + 1) / n, (j + 1) / k), (i / n, (j + 1) / k))]
    malha('sac', np.concatenate(V), F, cu, uv, liso=True); cil('fond', 1.9, .04, (0, .5, -.02), cu, n=60)
    fil = mat('fil', '#F2D8A0', rug=.8)                  # la couture, au fond en haut
    for i in range(9):
        x = -.72 + i * .18; tubo('point', [(x - .05, 1.80, 2.03), (x, 1.75, 2.13), (x + .05, 1.80, 2.23)], .016, fil, 8)
    caixa('fente', (1.55, .02, .035), (0, 1.84, 2.13), mat('fente', '#FFC070', emi=6.), bis=0)
    luz((0, .2, 2.35), 75, '#FFB468', .25, True); luz((-1.2, -.6, 1.5), 20, '#FF6A4A', .3); luz((1.2, -.5, 1.2), 18, '#8A6AFF', .3)
def maison(x, y, w, h, c, r, face=0):
    v = vazio('m', (x, y, 0)); v.rotation_euler = (0, 0, face); mu = mat('mur' + c, c, rug=.95); bo = mat('poutre', '#4A2A22', rug=.9); to = mat('toit', '#7A3430', rug=.9); fe = mat('fen', '#FFC25A', emi=3.2); fo = mat('fenoff', '#28304E', rug=.3)
    caixa('mur', (w, 5, h), (0, 2.5, h / 2), mu, pai=v, bis=.02)
    malha('toit', [(-w / 2 - .25, -.35, h), (w / 2 + .25, -.35, h), (0, -.35, h + w * .72), (-w / 2 - .25, 5.2, h), (w / 2 + .25, 5.2, h), (0, 5.2, h + w * .72)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], to, pai=v)
    malha('pignon', [(-w / 2 + .1, -.38, h + .05), (w / 2 - .1, -.38, h + .05), (0, -.38, h + w * .62)], [(0, 1, 2)], mu, pai=v)
    et = max(2, round(h / 1.9)); dz = h / et
    for i in range(et + 1): caixa('p', (w + .1, .10, .16), (0, -.04, min(h - .08, i * dz + .08)), bo, pai=v, bis=.01)
    nb = 3; dx = w / nb
    for i in range(nb + 1): caixa('p', (.15, .10, h), (-w / 2 + i * dx, -.04, h / 2), bo, pai=v, bis=.01)
    for e in range(et):
        for i in range(nb):
            cx, cz = -w / 2 + (i + .5) * dx, (e + .55) * dz
            if (i + e) % 2 == 0 or r.random() < .35: caixa('f', (dx * .46, .05, dz * .48), (cx, -.03, cz), fe if r.random() < .6 else fo, pai=v, bis=0); caixa('c', (.05, .08, dz * .5), (cx, -.05, cz), bo, pai=v, bis=0); caixa('c', (dx * .48, .08, .05), (cx, -.05, cz), bo, pai=v, bis=0)
            else: s = 1 if i % 2 else -1; caixa('d', (.12, .08, math.hypot(dx, dz) * .92), (cx, -.03, (e + .5) * dz), bo, (0, s * math.atan2(dx, dz), 0), pai=v, bis=.01)
    caixa('pp', (w * .7, .1, .13), (0, -.40, h + w * .22), bo, pai=v, bis=.01); caixa('pv', (.13, .1, w * .6), (0, -.40, h + w * .3), bo, pai=v, bis=.01)
def torche(p, f=130):
    x, y, z = p; cil('mat', .035, z, (x, y, z / 2), mat('perche', '#5A3626'), n=12); torno('coupe', [(.05, -.12), (.13, .02), (.12, .06)], p, mat('fer', '#30303C', met=.4), n=20); luz((x, y - .05, z + .22), f, '#FF9A48', .14, True)
def C2():
    mundo('ceu4_noite', amb='#5A62C8', forca=.42, chao='#4A2A3E'); r = np.random.default_rng(6); pv = mtex('pave', 'paver', (.45, .45), alt='paver', fb=.5, rug=.75, tinta='#A89AC0', cor_mul=1.1)
    malha('sol', [(-20, -6, 0), (20, -6, 0), (20, 40, 0), (-20, 40, 0)], [(0, 1, 2, 3)], pv, [(-20, -6), (20, -6), (20, 40), (-20, 40)])
    for x, y, w, h, c in ((-6.6, 13.5, 4.0, 5.6, '#E8C8A0'), (-2.3, 14.5, 4.2, 6.8, '#D8A888'), (2.2, 14.2, 4.3, 6.0, '#F0DCB8'), (6.7, 13.4, 4.2, 7.0, '#C8B8A8')): maison(x, y, w, h, c, r)
    for s in (-1, 1): maison(s * 7.6, 7.5 if s < 0 else 8.2, 4.4, 5.8, '#E0B890' if s < 0 else '#D8C8B0', r, -s * 1.25)
    caixa('tour', (3.2, 3.2, 17), (-.2, 24, 8.5), mat('pierre', '#8A86A8', rug=.95), bis=.05); cil('fleche', 2.4, 8, (-.2, 24, 21), mat('ardoise', '#3A4A6A', rug=.8), n=8, r2=.02)
    for p in ((-1.95, 5.2, 2.25), (1.95, 5.4, 2.25), (-3.4, 8.8, 2.6), (3.4, 9.2, 2.6)): torche(p)
    luz((-.9, 1.6, 3.0), 95, '#FFC890', .5); luz((2.2, 2.2, 1.6), 30, '#7A6AFF', .5)
def C3():
    mundo('ceu4_noite', amb='#5A74D8', forca=.55, chao='#1E2C50'); sol((-.35, .55, -.62), 1.5, '#B8CCFF', 1.5); r = np.random.default_rng(9)
    eau = mtex('eau', 'verde_ond', (.12, .12), alt='verde_ond_alt', fb=.6, rug=.12, esp=.7, tinta='#5A86D8'); malha('eau', [(-90, -10, 0), (90, -10, 0), (90, 160, 0), (-90, 160, 0)], [(0, 1, 2, 3)], eau, [(-90, -10), (90, -10), (90, 160), (-90, 160)])
    pi = mtex('pont', 'paralele', (.35, .35), alt='paralele', fb=.5, rug=.9, tinta='#B8A8B8', cor_mul=1.1); P = [(-30, 6.1), (-30, -1)]                         # le pont : un contour perce d'arches
    for c in (-20, -10, 0, 10, 20): P += [(c - 3.9, -1)] + [(c - 3.9 * math.cos(t), .4 + 4.3 * math.sin(t)) for t in np.linspace(0, math.pi, 22)] + [(c + 3.9, -1)]
    P += [(30, -1), (30, 6.1)]; V, F = prisma(P, 3.4, (0, 15.7, 0)); uv = [(V[i][0] + V[i][1], V[i][2]) for f in F for i in f]; malha('pont', V, F, pi, uv)
    for y in (14.15, 17.25): caixa('parapet', (60, .30, .75), (0, y, 6.45), pi, bis=.03, eixo=0)
    for c in (-15, -5, 5, 15): malha('bec', [(c - 1.1, 14.0, -1), (c + 1.1, 14.0, -1), (c, 12.4, -1), (c - 1.1, 14.0, 3.4), (c + 1.1, 14.0, 3.4), (c, 12.4, 3.0), (c, 14.0, 4.3)], [(0, 2, 5, 3), (2, 1, 4, 5), (3, 5, 6), (5, 4, 6)], pi)
    x = -34.
    while x < 34: w = r.uniform(3.6, 5.); maison(x + w / 2, 44 + r.uniform(-2, 2), w - .1, r.uniform(6, 10), ('#D8B898', '#C8A088', '#E0D0B8')[r.integers(3)], r); x += w
    caixa('quai', (90, 8, 2.2), (0, 46, .9), pi, bis=0); caixa('tour', (4, 4, 24), (7, 56, 12), mat('pierre', '#8A86A8', rug=.95), bis=0); cil('fleche', 3., 11, (7, 56, 29), mat('ardoise', '#3A4A6A', rug=.8), n=8, r2=.02)
    for x in (-4.6, 3.9): cil('mat', .05, 1.6, (x, 14.4, 7.5), mat('perche', '#5A3626'), n=12); luz((x, 13.8, 8.6), 420, '#FF9A48', .3, True)
