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
def ecrit(s, p, t, m):
    """un texte en relief, tourne vers la camera"""
    import bpy
    c = bpy.data.curves.new('txt', 'FONT'); c.body = s; c.size = t; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .008; o = bpy.data.objects.new('txt', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new('ecrit', me); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (math.pi / 2, 0, 0); me.materials.clear(); me.materials.append(m)
def beton(n, clair='#A8A8A4', fonce='#6C6E70', bas=.50, haut=3.2, gr=1.1, rug=.8):
    """beton : grandes taches + grain, plus sombre vers le sol (bas = luminosite au ras du sol)"""
    import bpy
    m = bpy.data.materials.new(n); m.use_nodes = True; N_ = m.node_tree.nodes; l = m.node_tree.links; b = N_['Principled BSDF']; b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .25
    g = N_.new('ShaderNodeNewGeometry'); a = N_.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = gr; a.inputs['Detail'].default_value = 8.; a.inputs['Roughness'].default_value = .68; l.new(g.outputs['Position'], a.inputs['Vector'])
    r = N_.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = cor4(fonce); r.color_ramp.elements[1].color = cor4(clair); l.new(a.outputs[0], r.inputs[0])
    x = N_.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], x.inputs[0]); e = N_.new('ShaderNodeMapRange'); e.inputs[1].default_value = 0.; e.inputs[2].default_value = haut; e.inputs[3].default_value = bas; e.inputs[4].default_value = 1.; l.new(x.outputs[2], e.inputs[0])
    v = N_.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; l.new(r.outputs[0], v.inputs[0]); l.new(e.outputs[0], v.inputs['Scale']); l.new(v.outputs[0], b.inputs['Base Color']); return m
def _salle(l, y0, y1, h, pas=.62):
    """la boite commune des lieux SCP : murs de beton, carrelage clair a joints fins, plafond sombre"""
    mundo('ceu4_noite', amb='#98A0AC', forca=.26, chao='#3A3A40'); mu = beton('mur', '#A6A6A2', '#74767A'); so = beton('sol', '#BEBCB6', '#96958F', 1., gr=.8, rug=.38); jo = mat('joint', '#55565A', rug=.9); pl = mat('plaf', '#33353A', rug=.95)
    caixa('sol', (2 * l, y1 - y0, .1), (0, (y0 + y1) / 2, -.05), so, bis=0); caixa('plaf', (2 * l + .4, y1 - y0, .1), (0, (y0 + y1) / 2, h + .05), pl, bis=0); caixa('fond', (2 * l + .4, .2, h), (0, y1 + .1, h / 2), mu, bis=0); caixa('arr', (2 * l + .4, .2, h), (0, y0 - .1, h / 2), mu, bis=0); [caixa('cote', (.2, y1 - y0, h), (s * (l + .1), (y0 + y1) / 2, h / 2), mu, bis=0) for s in (-1, 1)]
    [caixa('jx', (.014, y1 - y0, .004), (x, (y0 + y1) / 2, .002), jo, bis=0) for x in np.arange(-l + pas / 2, l, pas)]; [caixa('jy', (2 * l, .014, .004), (0, y, .002), jo, bis=0) for y in np.arange(y0 + pas / 2, y1, pas)]
def _dalles(x, y0, y1, z, f=70, nx=3, ny=None):
    """le plafond lumineux quadrille"""
    no = mat('cadren', '#1C1D22', rug=.5); ny = ny or max(2, round((y1 - y0) / (2 * x / nx))); caixa('dalle', (2 * x, y1 - y0, .04), (0, (y0 + y1) / 2, z), mat('dalle', '#FFF6E2', emi=3.2), bis=0)
    [caixa('dx', (.07, y1 - y0 + .07, .10), (-x + 2 * x * k / nx, (y0 + y1) / 2, z - .03), no, bis=0) for k in range(nx + 1)]; [caixa('dy', (2 * x + .07, .07, .10), (0, y0 + (y1 - y0) * k / ny, z - .03), no, bis=0) for k in range(ny + 1)]
    [luz((0, y, z - .5), f, '#FFF2DC', .7, True) for y in np.arange(y0 + .9, y1, 3.2)]
def _danger(y, l, e=.42):
    """bande de danger au sol, rayures en biais"""
    caixa('dj', (2 * l, e, .012), (0, y, .010), mat('jaune', '#EDB21C', rug=.6), bis=0); no = mat('noir', '#17161A', rug=.7); X = np.arange(-l, l - .3, .40); malha('dn', [q for x in X for q in ((x, y - e / 2, .018), (x + .20, y - e / 2, .018), (x + .20 + .24, y + e / 2, .018), (x + .24, y + e / 2, .018))], [(4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3) for k in range(len(X))], no)
def _embleme(x, y, z, r, m):
    """embleme de confinement : un anneau, trois fleches vers le centre"""
    A = np.linspace(0, 2 * math.pi, 49); tubo('ann', [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in A], r * .075, m); tubo('ann2', [(x + r * .62 * math.cos(a), y, z + r * .62 * math.sin(a)) for a in A], r * .055, m)
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3; u, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); P = lambda p, q: (x + r * (p * u[0] + q * w[0]), y - .02, z + r * (p * u[1] + q * w[1])); malha('fl', [P(1.12, .09), P(1.12, -.09), P(.50, -.09), P(.50, -.24), P(.12, 0), P(.50, .24), P(.50, .09)], [tuple(range(7))], m)
def _numero(p, t, l, d=0):
    """le panneau jaune et noir avec le numero du SCP"""
    x, y, z = p; caixa('pa', (l + .12, .06, t * 1.9 + .12), (x, y + .02, z), mat('jaune', '#EDB21C', rug=.6, emi=.25), bis=.02); caixa('pb', (l, .07, t * 1.9), (x, y, z), mat('noir', '#17161A', rug=.7), bis=.02); ecrit(plano.D.get('panneau', 'SCP'), (x, y - .045, z + .01), t, mat('txtb', '#FFF4DC', emi=2.2))
def _portique(y, x, z, lar, s_=.40):
    """deux piliers, une poutre qui depasse, des spots dessous et une plaque lumineuse sur chaque pilier"""
    be = beton('pil', '#B4B1A8', '#8A8880', .55); la = mat('spot', '#FFF6E0', emi=7.)
    for s in (-1, 1): caixa('pi', (s_, s_, z + .5), (s * x, y, (z + .5) / 2), be, bis=.03); caixa('pi2', (s_ * .5, s_ * .6, z + .2), (s * (x + s_ * .7), y + .1, (z + .2) / 2), be, bis=.02); caixa('pla', (.26, .05, .34), (s * (x - .02), y - s_ / 2 - .06, 1.95), la, (.25, 0, s * .25), bis=.01); luz((s * (x - .15), y - .7, 1.95), 9, '#FFF0D4', .15); [cil('sp', .085, .05, (s * u, y - .02, z - .22), la, n=18) for u in (x + .55, x + .98) if u < lar / 2 - .1]
    caixa('po', (lar, .34, .40), (0, y - .05, z), be, bis=.03); caixa('po2', (lar - .5, .30, .14), (0, y - .02, z - .26), be, bis=.02)
def _tuyaux(l, y0, y1, h):
    m = beton('tuy', '#9A9C9E', '#7C7E82', 1.); no = mat('bague', '#4A4C52', rug=.5, met=.5)
    for s in (-1, 1): [(tubo('tu', [(s * (l - a), y0 + .1, h - b), (s * (l - a), y1 - .1, h - b)], r, m), [cil('bg', r * 1.22, .14, (s * (l - a), y, h - b), no, (math.pi / 2, 0, 0), 18) for y in np.arange(y0 + 1, y1, 2.4)]) for a, b, r in ((.30, .42, .15), (.66, .26, .11))]
def scp():
    """la Fondation SCP : le grand hall de confinement. Portiques de beton, plafond lumineux, porte CAUTION au fond, bandes de danger, panneau (champ `panneau` de l'episode)"""
    l, y1, h = 3.1, 17., 5.3; _salle(l, -3.4, y1, h); _dalles(1.15, -2.6, y1 - 1.2, h - .06, 62); _tuyaux(l, -3.4, y1, h); [_portique(y, 1.95, 4.1, 5.6) for y in (1.0, 6.6, 11.6)]; _danger(5.2, l); _danger(9.6, l); no = mat('noir', '#17161A', rug=.7); ja = mat('jaune', '#EDB21C', rug=.6); po = beton('por', '#C6C4BC', '#A6A49C', .8, 2.4); ro = mat('rouge', '#FF3040', emi=4.)
    _numero((0, 6.25, 3.36), .29, 1.55); [tubo('ch', [(s * .6, 6.27, 3.6), (s * .6, 6.27, 3.95)], .015, no) for s in (-1, 1)]; _embleme(0, y1 - .03, 3.75, .62, mat('embl', '#3E4046', rug=.8))
    caixa('cad', (2.5, .16, 2.75), (0, y1 - .06, 1.37), beton('cadb', '#8C8C8A', '#6E6E70', .7), bis=.03)
    for s in (-1, 1): caixa('van', (1.08, .10, 2.45), (s * .56, y1 - .16, 1.23), po, bis=.03); caixa('vit', (.62, .04, .95), (s * .62, y1 - .22, 1.58), mat('vitn', '#1C2026', rug=.15, esp=.8), bis=.01); caixa('voy', (.14, .08, .14), (s * 1.55, y1 - .10, 2.3), ro, bis=.02)
    caixa('cau', (1.9, .03, .30), (0, y1 - .24, .82), ja, bis=0); ecrit('CAUTION', (0, y1 - .27, .82), .25, no); luz((0, y1 - 1.6, 2.6), 40, '#FFF0D8', .4, True)
    for s in (-1, 1):
        for y in (4.0, 9.4): y += .5 * (s > 0); caixa('pc', (.12, 1.7, 2.7), (s * (l - .04), y, 1.35), beton('cadb2', '#7E8082', '#626468', .7), bis=.03); caixa('pp', (.12, 1.4, 2.45), (s * (l - .10), y, 1.22), po, bis=.03); caixa('sig', (.02, .46, .46), (s * (l - .17), y, 1.72), ja, bis=0); caixa('sig2', (.022, .24, .24), (s * (l - .172), y, 1.72), no, (math.pi / 4, 0, 0), bis=0); caixa('dg', (.03, 1.4, .16), (s * (l - .17), y, .95), ja, bis=0); caixa('led', (.05, .10, .10), (s * (l - .08), y - 1.05, 1.5), ro, bis=.01)
    [caixa('cai', d, p, mat('caisse', '#5A4636', rug=.8), (0, 0, a), bis=.03) for d, p, a in (((.8, .7, .7), (2.35, 15.2, .35), .1), ((.6, .6, .5), (2.4, 15.2, .95), -.2), ((.7, .7, .6), (-2.4, 14.6, .3), .3))]; face()
def scp_cellule():
    """la cellule de confinement : beton nu, vitre d'observation, numero du SCP, portique et plafond lumineux"""
    l, y1, h = 3.2, 7.8, 4.4; _salle(l, -3.2, y1, h); _dalles(1.15, -2.2, y1 - .9, h - .06, 60); _tuyaux(l, -3.2, y1, h); no = mat('noir', '#17161A', rug=.7); ja = mat('jaune', '#EDB21C', rug=.6); fo = beton('cadb', '#7E8082', '#626468', .8); ro = mat('rouge', '#FF3040', emi=4.); jo = mat('jointm', '#4E5054', rug=.9)
    [caixa('jh', (2 * l, .02, .022), (0, y1 - .005, z), jo, bis=0) for z in (.95, 1.9, 2.85, 3.8)]; [caixa('jv', (.022, .02, h), (x, y1 - .005, h / 2), jo, bis=0) for x in (-1.9, 1.9)]; [caixa('jc', (.02, .022, h), (s * (l - .005), y, h / 2), jo, bis=0) for s in (-1, 1) for y in (-.6, 1.6, 3.8, 6.)]
    _portique(y1 - .5, 2.35, 3.75, 6.2); caixa('vc', (3.0, .14, 1.02), (0, y1 - .06, 1.52), fo, bis=.04); caixa('vi', (2.74, .06, .78), (0, y1 - .13, 1.52), mat('vit', '#28424E', rug=.12, esp=.9, emi=.35), bis=.01); [caixa('mo', (.07, .10, .80), (x, y1 - .16, 1.52), fo, bis=.01) for x in (-.68, .68)]; luz((0, y1 - 1., 1.6), 14, '#9AD8F0', .5)
    _numero((0, y1 - .06, 2.66), .52, 2.7); caixa('bj', (3.9, .04, .18), (0, y1 - .02, .72), ja, bis=0); [caixa('bn', (.16, .05, .18), (x, y1 - .025, .72), no, bis=0) for x in np.arange(-1.85, 1.9, .34)]; _danger(6.4, l)
    for s in (-1, 1): caixa('pc', (.12, 1.7, 2.7), (s * (l - .04), 4.4, 1.35), fo, bis=.03); caixa('pp', (.12, 1.4, 2.45), (s * (l - .10), 4.4, 1.22), beton('por', '#C6C4BC', '#A6A49C', .8, 2.4), bis=.03); caixa('sig', (.02, .46, .46), (s * (l - .17), 4.4, 1.72), ja, bis=0); caixa('sig2', (.022, .24, .24), (s * (l - .172), 4.4, 1.72), no, (math.pi / 4, 0, 0), bis=0); caixa('voy', (.12, .16, .14), (s * (l - .06), 4.4, 2.95), ro, bis=.03); luz((s * (l - .5), 4.4, 2.9), 7, '#FF3444', .2); caixa('cam', (.16, .30, .16), (s * 1.55, y1 - .5, 3.42), no, (.3, 0, 0), bis=.03)
    face()
def scp_labo():
    """la salle de controle : mur d'ecrans avec le numero du SCP, pupitres, armoires de serveurs qui clignotent"""
    l, y1, h = 3.1, 7.6, 4.2; _salle(l, -3.2, y1, h); _dalles(.95, -2.2, 5.6, h - .06, 34); _tuyaux(l, -3.2, y1, h); fo = beton('cadb', '#74777C', '#585B62', .8); no = mat('noir', '#16141C', rug=.6); C_ = ['#5AF0C0', '#5AB8FF', '#FFB040', '#FF5A6A']; r = np.random.default_rng(4)
    caixa('mur', (5.4, .12, 2.3), (0, 7.5, 2.0), no, bis=.04); caixa('grand', (2.5, .05, 1.05), (0, 7.42, 2.42), mat('gecr', '#10283A', emi=.8), bis=.02); ecrit(plano.D.get('panneau', 'SCP'), (0, 7.38, 2.44), .50, mat('txtb', '#FFF4DC', emi=2.6)); luz((0, 6.7, 2.2), 34, '#8ACCF0', .7); _embleme(0, 7.5, 3.62, .36, mat('embl', '#3E4046', rug=.8))
    for k, (x, z) in enumerate([(s * u, v) for s in (-1, 1) for u in (1.62, 2.30) for v in (1.42, 2.0, 2.58)] + [(x, 1.42) for x in (-.84, 0, .84)]):
        c = C_[k % 4]; w = .56 if abs(x) > 1 else .74; caixa('ecr', (w, .05, .44), (x, 7.42, z), mat('fe' + c, '#0E1620', rug=.3, emi=.3), bis=.02); [caixa('lig', (w * r.uniform(.3, .8), .02, .03), (x, 7.385, z - .13 + j * .09), mat('l' + c, c, emi=1.6), bis=0) for j in range(4)]
    for s in (-1, 1):
        caixa('pup', (1.5, .62, .86), (s * 1.95, 5.9, .43), fo, bis=.05); caixa('plan', (1.5, .50, .06), (s * 1.95, 5.72, .92), no, (.30, 0, 0), bis=.02); [caixa('bou', (.08, .06, .04), (s * 1.95 - .55 + j * .16, 5.66, .97), mat('b' + C_[j % 4], C_[j % 4], emi=2.2), (.30, 0, 0), bis=.01) for j in range(8)]
        for y in (1.6, 2.8, 4.0): caixa('serv', (.55, 1.0, 2.3), (s * 2.80, y, 1.15), no, bis=.03); [caixa('led', (.03, .05, .04), (s * 2.51, y - .36 + .18 * j, .5 + .28 * k), mat('b' + C_[(j * 3 + k * 5) % 4], C_[(j * 3 + k * 5) % 4], emi=2.2), bis=0) for j in range(5) for k in range(6)]
    face()
def rue(): _rue()
def rue_feu(): _rue(True)
def rue_jour(): _rue(False, True)
if os.path.exists(plano.EP + '/extra_decor.py'): s_ = importlib.util.spec_from_file_location('extra_decor', plano.EP + '/extra_decor.py'); m_ = importlib.util.module_from_spec(s_); vars(m_).update({k: v for k, v in globals().items() if not k.startswith('__')}); s_.loader.exec_module(m_); globals().update({k: v for k, v in vars(m_).items() if callable(v) and not k.startswith('_')})
for i_, p_ in enumerate(plano.D['plans']): globals()['C%d' % (i_ + 1)] = globals()[p_['decor']]
