# mundo.py : les six decors de l'episode 3
from kit import *
import plano
import sac_3d as SM, corps_3d as CM_
def GALG():
    SM.C2(); b = mtex('potence', 'dormente', (.8, .8), alt='dormente_alt', rug=.8, tinta='#A87858', cor_mul=1.2); x, y = -1.0, 5.6
    caixa('estrade', (2.4, 1.8, .5), (x, y, .25), b, eixo=0, bis=.02); caixa('mat', (.22, .22, 3.6), (x - .8, y, 2.2), b, bis=.02); caixa('bras', (2.0, .20, .20), (x + .05, y, 3.95), b, bis=.02); caixa('jambe', (.14, .14, 1.0), (x - .48, y, 3.6), b, (0, .78, 0), bis=.02)
    c = mat('corde', '#E8C88A', rug=.9); X = x + .75; tubo('corde', [(X, y, 3.9), (X + .02, y, 3.2), (X, y, 2.95)], .035, c, 12); tubo('boucle', [(X + .24 * math.sin(t), y, 2.68 + .28 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 28)], .038, c, 12); cil('noeud', .065, .22, (X, y, 3.0), c, n=16)
    luz((x + .6, 3.6, 2.8), 60, '#FFC890', .4)
def EAU():
    mundo('ceu4_noite', amb='#4AB8E8', forca=.75, chao='#123A5A'); sa = mtex('sable', 'areia', (.5, .5), alt='areia', fb=.5, rug=.95, tinta='#8AC0C8'); r = np.random.default_rng(5); n = 40
    V = [(-9 + 18 * i / n, -4 + 18 * j / n, .12 * math.sin(i * .7) * math.cos(j * .5) - .15) for j in range(n + 1) for i in range(n + 1)]; malha('fond', V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], sa, [V[k][:2] for j in range(n) for i in range(n) for k in (j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)], liso=True)
    caixa('loin', (60, .2, 40), (0, 15, 8), mat('loin', '#1C6A9A', emi=.5), bis=0); caixa('surface', (40, 30, .1), (0, 6, 7.5), mat('surface', '#7AE0FF', emi=1.1), bis=0)
    P = np.array([(r.uniform(-5, 5), r.uniform(3.4, 11), -.1) for _ in range(46)]); pedras('rochers', P, r.uniform(.12, .55, 46), 3, 2, pal=['#5A7A98', '#4A6A8A', '#7A92A8', '#3E5A78'])
    al = [mat('algue%d' % i, c, rug=.7) for i, c in enumerate(('#2E9A7A', '#4AB88A', '#1E7A6A'))]
    for i in range(34):
        x = r.choice((-1, 1)) * r.uniform(1.1, 4.5); y = r.uniform(3.6, 9.5); h = r.uniform(.9, 2.6); a = r.uniform(0, 6); tubo('algue', [(x + .14 * math.sin(a + z * 3.2), y, -.15 + h * z) for z in np.linspace(0, 1, 9)], r.uniform(.03, .06), al[i % 3], 8)
    sol((.2, .35, -.9), 2.2, '#BFF4FF', 2.); luz((-.6, .6, 3.0), 120, '#C8F8FF', .6)
_F = dict(SAC=SM.C1, PLACE=SM.C2, GALG=GALG, PONT=SM.C3, CORPS=CM_.C2, EAU=EAU)
for _n in plano.IDS: globals()['S' + _n] = _F[plano.P[_n][0]]
