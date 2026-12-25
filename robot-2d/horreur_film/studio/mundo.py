# mundo.py : les decors 3D. Les acteurs jouent autour de (0, 4) ; la camera est vers y = -1 a 2 et regarde vers +y. Un decor neuf pour un episode va dans episodes/<nom>_decor.py
from kit import *
import paris as PA, interior as I, natureza as N, plano, importlib.util, os
def G(n, tinta, tex='parquet', esc=(.5, .5), rug=.45): return mtex(n, tex, esc, alt=tex, rug=rug, esp=.4, tinta=tinta, cor_mul=1.1)
def piece(l=3.2, y0=-3.2, y1=8., h=3.2, sol_='#D8A080', mur='#6A5090', plaf='#2E2648', tex='parquet', plinthe=True):
    """une piece fermee : sol, plafond, quatre murs"""
    malha('sol', [(-l, y0, 0), (l, y0, 0), (l, y1, 0), (-l, y1, 0)], [(0, 1, 2, 3)], G('sol', sol_, tex), [(-l, y0), (l, y0), (l, y1), (-l, y1)]); m = mat('mur', mur, rug=.95)
    for s in (-1, 1): caixa('cote', (.2, y1 - y0, h), (s * (l + .1), (y0 + y1) / 2, h / 2), m, bis=0); plinthe and caixa('pl', (.06, y1 - y0, .16), (s * (l - .03), (y0 + y1) / 2, .08), mat('plin', '#F0E0D0', rug=.6), bis=.01)
    caixa('fond', (2 * l + .4, .2, h), (0, y1 + .1, h / 2), m, bis=0); caixa('arr', (2 * l + .4, .2, h), (0, y0 - .1, h / 2), m, bis=0); caixa('plaf', (2 * l + .4, y1 - y0, .1), (0, (y0 + y1) / 2, h + .05), mat('plaf', plaf, rug=.95), bis=0)
def bois(t='#D08850'): return mtex('bois' + t, 'dormente', (.8, .8), alt='dormente_alt', rug=.45, tinta=t, cor_mul=1.35)
def lampe(x, y, h, z=2.5, f=60, cor='#FFC88A', abat='#2FB8A8'):
    tubo('fil', [(x, y, h), (x, y, z + .2)], .010, mat('filn', '#140E1C')); torno('abat', [(.03, .20), (.06, .17), (.20, .02), (.21, 0)], (x, y, z), mat('abat' + abat, abat, rug=.4, met=.1), n=32); torno('amp', [(.001, -.06), (.05, -.035), (.06, .01), (.03, .05)], (x, y, z + .02), mat('amp', '#FFE2A0', emi=5.), n=20); luz((x, y, z - .14), f, cor, .16, True)
def neon(p, l=1.2, f=55, cor='#C8F0FF', axe=0): d = (l, .10, .05) if axe == 0 else (.10, l, .05); caixa('neon', d, p, mat('neon' + cor, cor, emi=5.), bis=.01); luz((p[0], p[1], p[2] - .15), f, cor, .4, True)
def table(x, y, l=1.2, p=.6, h=.78, b=None): b = b or bois(); caixa('tb', (l, p, .06), (x, y, h), b, eixo=0, bis=.02); [caixa('pt', (.06, .06, h), (x + s * (l / 2 - .06), y + t * (p / 2 - .06), h / 2), b, bis=.01) for s in (-1, 1) for t in (-1, 1)]
def chaise(x, y, rot=0, cor='#E8505A'): v = vazio('ch', (x, y, 0)); v.rotation_euler = (0, 0, rot); m = mat('ch' + cor, cor, rug=.6); caixa('as', (.44, .42, .05), (0, 0, .46), m, pai=v, bis=.02); caixa('do', (.44, .05, .46), (0, .20, .74), m, pai=v, bis=.03); [cil('p', .018, .46, (s * .18, t * .17, .23), mat('metal', '#3A3A4C', met=.6), pai=v) for s in (-1, 1) for t in (-1, 1)]
def face(): luz((.4, 1.2, 2.5), 46, '#FFD8B0', .5); luz((-1.6, 2.2, 1.8), 22, '#7A6AFF', .5)      # lumiere sur les visages
def couloir():
    mundo('ceu4_noite', amb='#6A58C8', forca=.28, chao='#4A2438'); piece(1.55, -3.4, 19, 2.9, '#A85A5A', '#5A4488', tex='parquet'); caixa('tapis', (1.5, 22, .012), (0, 8, .008), mat('tapis', '#B02848', rug=1.), bis=0)
    for k, y in enumerate((1.2, 4.6, 8., 11.4, 14.8)):
        for s in (-1, 1): I.porta((s * 1.50, y + 1.4, 0), .95, 2.1, cor='#C07048' if (k + s) % 3 else '#3A8A9A', rot=-s * math.pi / 2)
    for k, y in enumerate((.6, 4.2, 7.8, 11.4, 15.)): k != 2 and neon((0, y, 2.86), .9, 42, '#FFE0B0' if k % 2 else '#C8E8FF')
    I.porta((0, 18.86, 0), 1.0, 2.2, cor='#D83A4A'); luz((0, 18, 2.2), 60, '#FF3444', .3, True); face()
def chambre():
    mundo('ceu4_noite', amb='#5A68D8', forca=.30, chao='#4A2438'); piece(3.0, -3., 7.2, 3., '#D8A080', '#4A5A98'); I.cama((-1.9, 5.8, 0), 0, '#D85A78'); b = bois(); caixa('arm', (1.3, .6, 2.2), (2.0, 6.8, 1.1), b, eixo=2, bis=.03); [caixa('pa', (.58, .03, 2.0), (2.0 + s * .31, 6.48, 1.1), bois('#E8A060'), eixo=2, bis=.02) for s in (-1, 1)]
    caixa('fen', (1.3, .06, 1.2), (.2, 7.16, 1.75), mat('fen', '#5A7AE8', emi=.9), bis=.01); [caixa('cr', d, p, mat('cadre', '#F0E4E0'), bis=.01) for d, p in (((1.44, .1, .08), (.2, 7.12, 2.38)), ((1.44, .1, .08), (.2, 7.12, 1.12)), ((.08, .1, 1.3), (-.46, 7.12, 1.75)), ((.08, .1, 1.3), (.86, 7.12, 1.75)), ((.05, .1, 1.2), (.2, 7.12, 1.75)))]; luz((.2, 6.6, 1.8), 50, '#7A9AFF', .5)
    caixa('che', (.5, .45, .5), (-1.0, 6.7, .25), b, bis=.02); torno('la', [(.07, 0), (.03, .05), (.03, .22), (.14, .24), (.09, .42), (.001, .42)], (-1.0, 6.7, .5), mat('la', '#FFC060', emi=2.5)); luz((-1.0, 6.5, 1.1), 42, '#FFB060', .2, True); caixa('tap', (2.4, 1.8, .015), (0, 4., .01), mat('tap', '#3AA89A', rug=1.), bis=.005); face()
def salon():
    mundo('ceu4_noite', amb='#6A58C8', forca=.30, chao='#4A2438'); piece(3.4, -3., 7.4, 3.1, '#D8A080', '#7A4A68'); m = mat('canape', '#2A9A8A', rug=.9); caixa('ca', (2.4, .9, .45), (-1.2, 6.2, .32), m, bis=.10); caixa('cd', (2.4, .3, .9), (-1.2, 6.65, .6), m, bis=.10); [caixa('cb', (.28, .9, .65), (-1.2 + s * 1.2, 6.2, .42), m, bis=.09) for s in (-1, 1)]
    caixa('tv', (1.5, .08, .88), (1.9, 7.3, 1.5), mat('tvc', '#15121C'), bis=.02); caixa('tvd', (1.4, .02, .78), (1.9, 7.25, 1.5), mat('tvd', '#8AC8FF', emi=2.2), bis=0); luz((1.9, 6.6, 1.5), 55, '#8AC0FF', .5); table(1.9, 6.95, 1.6, .5, .6); table(0, 5.0, 1.0, .6, .42); lampe(0, 5.4, 3.1); I.quadros([(-1.2, 1.9, .9, .6, ('estratos_fogo', (0, 0, 1, 1)))], y=7.36); face()
def studio():
    mundo('ceu4_noite', amb='#6A58C8', forca=.30, chao='#4A2438'); piece(3.05, -3., 7.4, 3.5, '#E8B894', '#5A4488'); br = mtex('brique', 'tijolo', (.42, .42), alt='tijolo', fb=.5, rug=.85, tinta='#B87CA8', cor_mul=1.15); caixa('fondb', (6.1, .1, 3.5), (0, 7.36, 1.75), br, eixo=0, bis=0); I.painel(-3.05, 3.05, 7.30, h=1.0)
    for x, y in ((-1.7, 5.6), (1.7, 5.6)): table(x, y, 1.2, .6); caixa('ordi', (.46, .03, .30), (x, y - .05, 1.0), mat('ordi', '#CFCBE0', rug=.4, met=.3), (.18, 0, 0), bis=.012); chaise(x, y + .7)
    pal = ['#FF5A4A', '#FFC23A', '#3AC8B8', '#5A8CFF', '#FF8AB0', '#F2EAD8', '#8AD85A']; r = np.random.default_rng(7); b = bois()
    for z in (1.35, 1.92, 2.49):
        caixa('et', (3.4, .30, .045), (0, 7.12, z), b, eixo=0, bis=.01); x = -1.66
        while x < 1.6: w = r.uniform(.03, .08); h = r.uniform(.28, .40); c = pal[r.integers(7)]; caixa('vin', (w, .24, h), (x + w / 2, 7.10, z + .025 + h / 2), mat('v' + c, c, rug=.6), (0, r.uniform(-.05, .05), 0), bis=.004); x += w + .006
    [lampe(x, y, 3.5) for x, y in ((-1.5, 5.), (0, 6.), (1.5, 5.))]; face()
def classe():
    mundo('ceu4_noite', amb='#5A68D8', forca=.34, chao='#4A2438'); piece(3.8, -3., 10., 3.2, '#D8B088', '#4A8A8A'); caixa('tab', (4.2, .06, 1.3), (0, 9.94, 1.7), mat('tableau', '#1E4A3A', rug=.8), bis=.01); caixa('tac', (4.36, .04, 1.46), (0, 9.96, 1.7), bois(), bis=.01)
    for y in (5.6, 7.2):
        for x in (-2.4, -.9, .9, 2.4): table(x, y, .9, .5, .72); chaise(x, y + .55, 0, '#F2B63A')
    [neon((x, y, 3.14), 1.3, 40) for x in (-1.6, 1.6) for y in (1.5, 5., 8.)]; caixa('pend', (.5, .06, .5), (0, 9.92, 2.75), mat('pend', '#F4F0E6'), bis=.05); face()
def hopital():
    mundo('ceu4_noite', amb='#6A98D8', forca=.34, chao='#3A4A58'); piece(2.1, -3.4, 17, 2.9, '#A8D0D0', '#5AA0A0', plaf='#3A5A68', tex='xadrez')
    for y in (2.5, 6.5, 10.5, 14.5): neon((0, y - 1, 2.84), 1.3, 40, '#D8FFF4'); I.porta((-2.02, y + 1, 0), 1.0, 2.1, cor='#E8F0F0', rot=math.pi / 2); caixa('lit', (.8, 1.9, .14), (1.55, y + 1, .7), mat('mat', '#F4F4F8', rug=.95), bis=.05); [cil('pl', .02, .64, (1.55 + s * .34, y + 1 + t * .85, .32), mat('metal', '#8A8AA0', met=.7)) for s in (-1, 1) for t in (-1, 1)]; caixa('dr', (.82, 1.2, .16), (1.55, y + .8, .73), mat('drap', '#5AC0C8', rug=.95), bis=.05)
    luz((0, 16, 2.), 60, '#FF3444', .3, True); face()
def metro():
    mundo('ceu4_noite', amb='#6A58C8', forca=.26, chao='#3A2438'); piece(1.45, -4., 20., 2.5, '#8A8AA8', '#D8D4E8', plaf='#E8E4F0', tex='xadrez', plinthe=False); ro = mat('siege', '#E8405A', rug=.7); me = mat('barre', '#F2C23A', rug=.3, met=.4); vi = mat('nuitv', '#10142C', rug=.1, esp=.9)
    for y in np.arange(-2.2, 19, 2.6):
        for s in (-1, 1): caixa('vit', (.04, 1.5, .95), (s * 1.44, y, 1.6), vi, bis=.02); caixa('cad', (.05, 1.62, 1.07), (s * 1.46, y, 1.6), mat('cadm', '#7A7A96', met=.4), bis=.02); caixa('si', (.48, 1.7, .12), (s * 1.18, y, .45), ro, bis=.05); caixa('sd', (.12, 1.7, .55), (s * 1.38, y, .76), ro, bis=.05)
        cil('bar', .022, 2.5, (.72 * (-1) ** int(y), y + 1.3, 1.25), me)
    for y in (0., 3.5, 7., 10.5, 14., 17.5): [caixa('ne', (.10, 1.6, .04), (s * .55, y, 2.47), mat('nem', '#E8F4FF', emi=1.8), bis=.01) for s in (-1, 1)]; luz((0, y, 2.1), 26, '#DCECFF', .4, True)
    face()
def foret():
    mundo('ceu4_noite', amb='#5A6AD8', forca=.40, chao='#2A3A48'); PA.chao(tex='terra', esc=.25, neb=('#3A3A68', 18, 120, 1.), tinta='#8A98B8'); sol((-.5, .45, -.6), 1.5, '#A8B8FF', 3.); r = np.random.default_rng(5)
    for k in range(34):
        y = 5.5 + k * .95 + r.uniform(-.4, .4); s = (-1) ** k; x = s * (1.9 + r.uniform(0, 1.) + max(0, y - 9) * r.uniform(.0, .30)); N.arvore((x, y, 0), r.uniform(1.1, 1.7), k, pal=('#2E5A58', '#3A7068', '#1E4048', '#4A8878'), tr='#8A7AA0')
    pedras('cailloux', np.array([(r.uniform(-5, 5), r.uniform(1, 26), .04) for _ in range(120)]), r.uniform(.05, .22, 120), 4, 1, mat_=mat('cail', '#5A5A7A', rug=.95)); luz((.6, 1.4, 2.7), 85, '#FFD0A0', .6); luz((-2.5, 9, 2.), 160, '#8A5AFF', .9); luz((1.5, 15, 1.5), 200, '#5A8AFF', 1.)
def voiture(p, rot, cor, roul=0., cabre=0.):
    v = vazio('voit', p); v.rotation_euler = (cabre, roul, rot); m = mat('car' + cor, cor, rug=.32, esp=.6); no = mat('pneu', '#17141C', rug=.8); vi = mat('vitre', '#28304A', rug=.12, esp=.9); ch = mat('chrome', '#C8C8D4', rug=.25, met=.8); ph = mat('phare', '#FFF0B0', emi=5.); fe = mat('feu', '#FF2A3A', emi=3.); L, Y, r, z, fy = .82, 1.25, .34, .62, 2.
    caixa('bas', (1.75, 4.0, .62), (0, 0, .62), m, pai=v, bis=.17); caixa('cab', (1.50, 2.0, .58), (0, .22, 1.18), vi, pai=v, bis=.20); caixa('toit', (1.38, 1.45, .10), (0, .25, 1.47), m, pai=v, bis=.05); [caixa('pc', (1.80, .16, .20), (0, s * 1.98, .46), ch, pai=v, bis=.05) for s in (-1, 1)]
    for s in (-1, 1): cil('ph', .14, .05, (s * L * .72, -fy - .02, z + .10), ph, (math.pi / 2, 0, 0), 20, pai=v); caixa('fe', (.30, .05, .13), (s * L * .72, fy + .02, z + .12), fe, pai=v, bis=.02)
    for x in (-L, L):
        for y in (-Y, Y): cil('roue', r, .22, (x, y, r), no, (0, math.pi / 2, 0), 26, pai=v, bis=.03); cil('jante', r * .55, .235, (x, y, r), ch, (0, math.pi / 2, 0), 18, pai=v)
def _rue(feu=False, jour=False):
    if jour: mundo('ceu4_paris', amb='#FFC8A8', forca=.62, chao='#B87A6A'); PA.chao(neb=('#E8A890', 80, 620, 1.), tinta='#E8CFC8'); sol((.55, .50, -.62), 3.0, '#FFC080', 2.)
    else: mundo('ceu4_noite', amb='#7A4AA8' if feu else '#5A5AC8', forca=.42, chao='#7A2A30' if feu else '#3A2A58'); PA.chao(neb=('#5A2238' if feu else '#3A2A58', 60, 520, 1.), tinta='#B898B0'); sol((-.5, .45, -.6), 1.1, '#FF9A7A' if feu else '#9AA8FF', 3.)
    r = np.random.default_rng(3); asf = mat('trot', '#B8A0A8' if jour else '#6A5A78', rug=.9)
    for s in (-1, 1):
        caixa('trot', (3.0, 260, .16), (s * 8.2, 120, .08), asf, bis=.02); y = 4.
        while y < 230: d = r.uniform(17, 23); PA.predio((s * 15.6, y + d / 2, 0), 11.5, d - .3, r.uniform(15, 20), 0, 1 + int(r.integers(2)), 0 if y < 110 else 1); y += d
        for y in range(9, 150, 15): PA.poste((s * 7.1, y, .16), 4.2); y < 60 and luz((s * 6.8, y, 4.3), 60 if jour else 110, '#FFD090', .2, True)
    caixa('ligne', (.16, 200, .012), (0, 100, .012), mat('lig', '#E8DCE8', rug=.8), bis=0)
    for k, (p, a, c) in enumerate((((-3.3, 15.5, 0), .5, '#E8404A'), ((4.4, 14.0, 0), -.15, '#F2C230'), ((4.2, 23, 0), .1, '#4A9AE8'), ((-4.6, 28, 0), .05, '#48B87A'), ((4.8, 36, 0), .3, '#F0F0F4'), ((-5, 48, 0), -.1, '#8A5AE0'))): voiture(p, a if feu else a * .2, c, math.pi if feu and k == 2 else 0) if not (feu and k == 2) else voiture((p[0], p[1], 1.55), 1.2, c, math.pi)
    if feu:
        for x, y, z, t in ((-3.4, 15.5, .9, 1.5), (3.9, 21, .8, 1.9), (-1.2, 33, 1.2, 2.4), (5.6, 41, .4, 2.4), (-6, 50, .3, 3.0), (1.5, 66, .4, 3.6)): luz((x, y - .6, z + 1.2 + t * .3), 260 * t, '#FF7A28', .5, True)
    luz((.4, 1.0, 3.4), 190, '#FFC8A0' if feu or jour else '#FFD8C0', .8); luz((-2., 2., 3.), 70, '#8A7AFF', .8)
def rue(): _rue()
def rue_feu(): _rue(True)
def rue_jour(): _rue(False, True)
if os.path.exists(plano.EP + '/extra_decor.py'): s_ = importlib.util.spec_from_file_location('extra_decor', plano.EP + '/extra_decor.py'); m_ = importlib.util.module_from_spec(s_); vars(m_).update({k: v for k, v in globals().items() if not k.startswith('__')}); s_.loader.exec_module(m_); globals().update({k: v for k, v in vars(m_).items() if callable(v) and not k.startswith('_')})
for i_, p_ in enumerate(plano.D['plans']): globals()['C%d' % (i_ + 1)] = globals()[p_['decor']]
