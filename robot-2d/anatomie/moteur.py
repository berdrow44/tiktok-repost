"""moteur : tout ce qui est commun aux vidéos « anatomie 3D » (matières, formes, yeux, fourrure, renard, décor, caméra, rendu).
Un épisode = episodes/<nom>/scene.py : il sculpte SON animal avec ces outils, définit plan(i, u, e, t) puis appelle lancer(plan). Repère : l'animal regarde vers +X, la caméra est du côté -Y, le sol est à z = 0."""
import bpy, math, random, json, os, sys, time, addon_utils
from mathutils import Vector as V, Euler, noise
D = os.environ["EPISODE"]; A = sys.argv[sys.argv.index("--") + 1:]; EP = json.load(open(D + "/episode.json", encoding="utf-8")); T_V = D + "/travail"
S, C, pi = math.sin, math.cos, math.pi; FPS = 30; FIN_S = .9
DUR = json.load(open(T_V + "/durees.json")) if os.path.exists(T_V + "/durees.json") else [max(1.2, len(p["texte"].split()) / 2.4) for p in EP["phrases"]]      # sans voix : durée estimée
DEB = [sum(DUR[:i]) for i in range(len(DUR))]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene; COL = sc.collection; R = random.Random(4)

# ---------------- matières ----------------
def mat(nom, c, c2=None, ech=6, rug=.55, bosse=.15, etire=None, sss=0, spec=.5, vor=False, detail=6, creux=None, motif=False):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]
    p.inputs["Roughness"].default_value = rug; p.inputs["Specular IOR Level"].default_value = spec; p.inputs["Base Color"].default_value = (*c, 1)
    if sss: p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.12, .05, .03)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); L.new(tc.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = etire or (1, 1, 1)
    n = N.new("ShaderNodeTexVoronoi" if vor else "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; L.new(mp.outputs[0], n.inputs["Vector"])
    if not vor: n.inputs["Detail"].default_value = detail
    f = n.outputs["Distance"] if vor else n.outputs[0]
    if c2:
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = (.0, .6) if vor else (.35, .65)
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*c, 1), (*c2, 1); L.new(f, r.inputs[0]); L.new(r.outputs[0], p.inputs["Base Color"])
    if motif: q = N.new("ShaderNodeAttribute"); q.attribute_name = "Col"; L.new(q.outputs["Color"], p.inputs["Base Color"])
    if creux:
        q = N.new("ShaderNodeAmbientOcclusion"); q.samples = 2; q.inputs["Distance"].default_value = .16; e = N.new("ShaderNodeMix"); e.data_type = "RGBA"; k = N.new("ShaderNodeMath"); k.operation = "POWER"; k.inputs[1].default_value = 1.6; L.new(q.outputs["AO"], k.inputs[0]); L.new(k.outputs[0], e.inputs["Factor"]); e.inputs[6].default_value = (*creux, 1)
        lk = p.inputs["Base Color"].links
        if lk: L.new(lk[0].from_socket, e.inputs[7])
        else: e.inputs[7].default_value = (*c, 1)
        L.new(e.outputs[2], p.inputs["Base Color"])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bosse; b.inputs["Distance"].default_value = .05; L.new(f, b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    return m
OS = mat("os", (.90, .86, .75), (.74, .68, .55), 9, .45, .22, creux=(.40, .27, .17), spec=.45)      # ivoire clair, comme la vidéo de référence
MUS = mat("muscle", (.70, .022, .018), (.40, .008, .010), 11, .28, .22, (.12, 5, 5), spec=.6, creux=(.20, .004, .008)); MUZ = mat("muscle_z", (.70, .022, .018), (.40, .008, .010), 11, .28, .22, (5, 5, .12), spec=.6, creux=(.20, .004, .008))      # lisse et brillant, fibres fines dans le sens du muscle
CHAIR = mat("chair", (.52, .018, .016), (.28, .006, .009), 9, .32, .22, (.12, 5, 5), spec=.55, creux=(.14, .003, .006)); CHAIZ = mat("chair_z", (.52, .018, .016), (.28, .006, .009), 9, .32, .22, (5, 5, .12), spec=.55, creux=(.14, .003, .006)); TEND = mat("tendon", (.90, .80, .68), rug=.3, bosse=.1, spec=.7)
POU = mat("poumon", (.86, .42, .42), (.72, .26, .28), 9, .35, .25, sss=.25, spec=.6)
NOIR = mat("noir", (.006, .006, .008), rug=.12, bosse=0, spec=.8)
PEAU = mat("peau", (.13, .17, .045), (.46, .47, .17), 27, .5, .55, vor=True, creux=(.05, .06, .015), spec=.45)
ECA = mat("ecaille", (.33, .17, .045), None, 14, .26, .12, spec=.7, motif=True); JOINT = mat("joint", (.10, .05, .02), (.06, .03, .012), 9, .6, .2); VPLAT = mat("vplat", (.72, .50, .19), (.45, .27, .08), 5, .45, .3, creux=(.12, .06, .02)); IRIS = mat("iris", (.34, .12, .012), (.62, .27, .03), 22, .10, .05, spec=.9)
ROUX = mat("roux", (.80, .235, .03), (.52, .12, .015), 34, .85, .8, (1, 3, 3), spec=.2); BLANC = mat("blanc", (.85, .82, .76), (.70, .66, .60), 34, .85, .7, spec=.2); BRUN = mat("brun", (.05, .03, .022), rug=.8)
DENT = mat("dent", (.93, .91, .84), rug=.25, bosse=0); LANGUE = mat("langue", (.65, .13, .15), rug=.35)
TERRE = mat("terre", (.40, .245, .115), (.29, .165, .07), 3.2, .95, .55, spec=.15, detail=12); HERBE = mat("herbe", (.13, .27, .035), (.24, .38, .06), 2, .75, 0, spec=.25)
ROCHE = mat("roche", (.36, .32, .28), (.20, .18, .16), 2.5, .9, .8, detail=10); TRONC = mat("tronc", (.17, .095, .05), (.09, .05, .03), 6, .9, .9, (4, 4, .6)); FEUIL = mat("feuil", (.07, .19, .03), (.16, .33, .055), 3.5, .8, 1.0, spec=.2, detail=12)
COLL = mat("colline", (.16, .30, .07), (.10, .22, .05), .35, .95, .2, spec=.1)

ECLAT = mat("eclat", (1, 1, 1), rug=.2, bosse=0); ECLAT.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1); ECLAT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5

# ---------------- formes ----------------
def obj(nom, verts, faces, m, lisse=True, parent=None):
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(nom, me); COL.objects.link(o); me.materials.append(m)
    if lisse: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if parent: o.parent = parent
    return o
def vide(nom, p=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None); COL.objects.link(o); o.location = p; o.parent = parent; return o
def ell(c, r, rot=(0, 0, 0), nu=22, nv=14):             # ellipsoïde
    E = Euler(rot).to_matrix(); vs = [V(c) + E @ V((0, 0, r[2]))]
    for j in range(1, nv):
        a = pi * j / nv; vs += [V(c) + E @ V((r[0] * S(a) * C(b), r[1] * S(a) * S(b), r[2] * C(a))) for b in (2 * pi * i / nu for i in range(nu))]
    vs.append(V(c) + E @ V((0, 0, -r[2]))); n = len(vs) - 1
    fs = [(0, 1 + i, 1 + (i + 1) % nu) for i in range(nu)] + [(1 + (j - 1) * nu + i, 1 + j * nu + i, 1 + j * nu + (i + 1) % nu, 1 + (j - 1) * nu + (i + 1) % nu) for j in range(1, nv - 1) for i in range(nu)] + [(n, 1 + (nv - 2) * nu + (i + 1) % nu, 1 + (nv - 2) * nu + i) for i in range(nu)]
    return vs, fs
def fus(p, q, prof, nu=16):                             # tube de p à q, prof = [(position 0-1, rayon)]
    p, q = V(p), V(q); d = (q - p); z = d.normalized(); x = z.orthogonal().normalized(); y = z.cross(x); vs, fs = [], []
    for k, r in prof: vs += [p + d * k + (x * C(b) + y * S(b)) * r for b in (2 * pi * i / nu for i in range(nu))]
    for j in range(len(prof) - 1): fs += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
    return vs, fs + [tuple(range(nu))[::-1], tuple(range((len(prof) - 1) * nu, len(prof) * nu))]
def osl(p, q, r, t=1.7):                                # un os : fin au milieu, deux bouts ronds
    return fus(p, q, [(-.03, r * .5), (0, r * t * .9), (.06, r * t), (.16, r * 1.1), (.5, r * .85), (.84, r * 1.1), (.94, r * t), (1, r * t * .9), (1.03, r * .5)])
def mus(p, q, r): return fus(p, q, [(k, max(.012, r * S(pi * min(1, max(0, k))) ** .8)) for k in [i / 14 for i in range(15)]])
def faisceau(p, q, R_, n=5, k=.62):
    p, q = V(p), V(q); z = (q - p).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); L = [mus(p, q, R_ * .8)]
    for i in range(n): b = 2 * pi * i / n + .4; o = (x * C(b) + y * S(b)) * R_; m_ = p.lerp(q, .46) + o * .62; L.append(chaine([p + o * .18, p.lerp(q, .2) + o * .52, m_, p.lerp(q, .74) + o * .48, q + o * .12], [.25 * R_, .50 * R_, k * R_, .42 * R_, .14 * R_]))
    return L
def chaine(P_, r_, nu=12, sous=5):                       # tube souple le long de plusieurs points
    vs, fs, c_, rr = [], [], [], []; n = len(P_)
    for i in range(n - 1):
        a, b, c, d = P_[max(0, i - 1)], P_[i], P_[i + 1], P_[min(n - 1, i + 2)]
        for j in range(sous + (i == n - 2)): t = j / sous; c_.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); rr.append(r_[i] + (r_[i + 1] - r_[i]) * (t * t * (3 - 2 * t)))
    for i, c in enumerate(c_):
        z = (c_[min(len(c_) - 1, i + 1)] - c_[max(0, i - 1)]).normalized(); x = z.cross(V((.13, .97, .21))).normalized(); y = z.cross(x); vs += [c + (x * C(b) + y * S(b)) * rr[i] for b in (2 * pi * k / nu for k in range(nu))]
    for j in range(len(c_) - 1): fs += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
    return vs, fs + [tuple(range(nu))[::-1], tuple(range((len(c_) - 1) * nu, len(c_) * nu))]
def cotele(c, r, n, prof, nu=120, nv=40):                # volume de chair en longs faisceaux qui vont de la tête à la queue
    vs, fs = [], []
    for j in range(nv + 1):
        a = pi * (j + .02) / (nv + .04); k = S(a)
        for i in range(nu): b = 2 * pi * i / nu; w = 1 + prof * (abs(C(b * n / 2 + .35 * S(a * 3))) ** .7 - .6); vs.append(V((c[0] - r[0] * C(a), c[1] + r[1] * k * S(b) * w, c[2] + r[2] * k * C(b) * w)))
    return vs, [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
def joint(nom, L, m, parent=None, voxel=0, lisse=0):
    vs, fs = [], []
    for v, f in L: o = len(vs); vs += v; fs += [tuple(i + o for i in x) for x in f]
    o = obj(nom, vs, fs, m, parent=parent)
    if voxel:
        g = o.modifiers.new("r", "REMESH"); g.mode = "VOXEL"; g.voxel_size = voxel; g.use_smooth_shade = True
        if lisse: h = o.modifiers.new("s", "SMOOTH"); h.iterations = lisse; h.factor = .5
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if not me.materials: me.materials.append(m)
    return o

def oeil(par, c, r, q, nom):                            # œil vivant : iris doré, pupille, deux reflets
    c = V(c); d = V((.42, q * .90, .10)).normalized(); joint(nom, [ell(c, (r, r, r), nu=30, nv=20)], BRUN, par)
    for n_, m_, k0, k1 in (("i", IRIS, .20, .885), ("p", NOIR, .42, .71)): joint(nom + n_, [ell(c + d * r * k0, (r * k1,) * 3, nu=30, nv=20)] if n_ == "i" else [ell(c + d * r * k0, (r * k1,) * 3, nu=30, nv=20)], m_, par)
    for a_, b_, g_ in ((.34, .42, .21), (-.34, -.30, .10)): x_ = d.cross(V((0, 0, 1))).normalized() * -q; p_ = c + (d + x_ * a_ * .6 + V((0, 0, b_ * .8))).normalized() * r * 1.12; joint(nom + "r", [ell(p_, (r * g_,) * 3, nu=12, nv=8)], ECLAT, par)

# ---------------- le renard (il regarde vers +X, origine au sol sous le poitrail) ----------------
AMBRE = mat("ambre", (.85, .38, .02), (.60, .20, .01), 30, .12, .05, spec=.8); GUEULE = mat("gueule", (.16, .015, .02), rug=.35)
def poils(nom, o, m, n, l, arr=(-1, 0, -.25), fr=.5, ep=.007):      # vraie fourrure : des milliers de mèches couchées vers l'arrière
    me = o.data; me.calc_loop_triangles(); T_ = me.loop_triangles; P_ = [t.area for t in T_]; vs, fs = [], []
    for t in R.choices(T_, P_, k=n):
        a, b = R.random(), R.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        A_, B_, C_ = (me.vertices[i].co for i in t.vertices); p = A_ + (B_ - A_) * a + (C_ - A_) * b; no_ = t.normal; d = (no_ * fr + V(arr) * (1 - fr) + V((R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(-.2, .2)))); d -= no_ * min(0, d.dot(no_) - .12); d.normalize()
        e = d.cross(no_).normalized() * ep * R.uniform(.7, 1.5); h = l * R.uniform(.6, 1.25); i = len(vs); vs += [p - e - no_ * .008, p + e - no_ * .008, p + d * h * .6 + e * .6, p + d * h * .6 - e * .6, p + d * h - no_ * h * .12]; fs += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    return obj(nom, vs, fs, m, parent=o.parent)
F = vide("renard"); FN = vide("fnuque", (.12, 0, 1.05), F); FT = vide("ftete", (.50, 0, .23), FN); FM = vide("fmach", (.06, 0, -.075), FT)
def poilu(nom, L, m, par, vox, li, n, l, **k): o = joint(nom, L, m, par, vox, li); poils(nom + "p", o, m, n, l, **k); return o
poilu("fcorps", [ell((.02, 0, .93), (.33, .20, .28)), fus((.05, 0, .97), (-.95, 0, .99), [(0, .24), (.3, .22), (.7, .175), (1, .19)]), ell((-.92, 0, .92), (.25, .19, .25))], ROUX, F, .03, 8, 30000, .058, fr=.30, ep=.0045)
poilu("fcou", [fus((-.10, 0, -.06), (.50, 0, .22), [(0, .21), (.5, .165), (1, .15)])], ROUX, FN, .03, 5, 11000, .062, arr=(-.9, 0, -.5), fr=.30, ep=.0045); poilu("fpoit", [fus((.02, 0, -.16), (.42, 0, .09), [(0, .15), (.6, .12), (1, .08)])], BLANC, FN, .03, 5, 7000, .085, arr=(-.5, 0, -1), fr=.35, ep=.0045)
FP = []
for x, y in ((.10, -.14), (.10, .14), (-.93, -.14), (-.93, .14)):
    h = vide("fp", (x, y, .85), F); FP.append(h); av = x > 0
    poilu("fj", [fus((0, 0, .06), (-.02 if av else .06, 0, -.40), [(0, .12 if av else .17), (.5, .07 if av else .11), (1, .045)])] + ([] if av else [fus((.06, 0, -.38), (-.10, 0, -.52), [(0, .05), (1, .038)])]), ROUX, h, .02, 5, 4500, .036, arr=(-.4, 0, -1), fr=.28, ep=.0040)
    joint("fc", [fus((-.02 if av else -.10, 0, -.38 if av else -.50), (0, 0, -.80), [(0, .046), (.5, .036), (1, .042)]), ell((.05, 0, -.805), (.095, .055, .042))] + [ell((.125, q * .032, -.815), (.035, .018, .026), nu=10, nv=8) for q in (-1, 0, 1)], BRUN, h, .014, 3)
FQ = vide("fq", (-1.12, 0, 1.05), F); poilu("fq1", [fus((0, 0, 0), (-.85, 0, -.36), [(0, .05), (.3, .11), (.7, .14), (1, .12)])], ROUX, FQ, .03, 3, 14000, .13, arr=(-1, 0, -.42), fr=.4, ep=.0055); poilu("fq2", [fus((-.80, 0, -.34), (-1.08, 0, -.46), [(0, .12), (.5, .09), (1, .01)])], BLANC, FQ, .03, 3, 6000, .13, arr=(-1, 0, -.42), fr=.4, ep=.0055)
poilu("fcrane", [ell((0, 0, .04), (.20, .165, .155)), fus((.08, 0, .02), (.585, 0, -.045), [(0, .13), (.3, .085), (.7, .055), (1, .040)])] + [ell((.13, q * .085, .115), (.085, .040, .030), (0, .35, 0)) for q in (-1, 1)], ROUX, FT, .016, 7, 15000, .026, arr=(-1, 0, .15), fr=.28, ep=.0032)
for q in (-1, 1):
    poilu("fjoue", [ell((.0, q * .125, -.055), (.15, .065, .105)), fus((.10, q * .055, -.045), (.565, q * .024, -.085), [(0, .055), (.5, .038), (1, .024)])], BLANC, FT, .014, 4, 7000, .042, arr=(-1, q * .35, -.3), fr=.35, ep=.0032)
    v_, f_ = fus((-.05, q * .105, .14), (-.10, q * .155, .44), [(0, .10), (.35, .088), (.7, .05), (1, .008)]); w_, g_ = fus((-.02, q * .107, .17), (-.075, q * .152, .39), [(0, .070), (.4, .058), (1, .006)])
    joint("foreille", [([V((-.06 + (p.x + .06) * .5, p.y, p.z)) for p in v_], f_)], BRUN, FT); joint("fore2", [([V((-.045 + (p.x + .045) * .42 + .022, p.y, p.z)) for p in w_], g_)], BLANC, FT)
    joint("fcerne", [ell((.150, q * .118, .070), (.066, .027, .038), (0, .30, q * -.25))], NOIR, FT); joint("foeil", [ell((.153, q * .127, .071), (.046, .026, .031), (0, .30, q * -.25))], AMBRE, FT); joint("fpup", [ell((.157, q * .143, .071), (.014, .013, .027))], NOIR, FT); joint("fref", [ell((.166, q * .152, .082), (.009, .007, .009))], ECLAT, FT)
joint("fnez", [ell((.600, 0, -.040), (.036, .040, .030))], NOIR, FT); joint("fpalais", [fus((.05, 0, -.075), (.55, 0, -.098), [(0, .06), (.5, .036), (1, .02)])], GUEULE, FT)
FD = joint("fdents", [fus((x, q * y, -.095), (x + .012, q * y * 1.03, -.095 - l), [(0, .5 * l ** .5 * .16), (.5, .5 * l ** .5 * .10), (1, .001)], 8) for q in (-1, 1) for x, y, l in ((.505, .034, .105), (.555, .018, .032), (.44, .040, .042), (.385, .045, .046), (.33, .050, .050), (.27, .056, .048))], DENT, FT)
poilu("fmacho", [fus((0, 0, 0), (.485, 0, -.030), [(0, .075), (.5, .046), (1, .028)])], BLANC, FM, .014, 3, 3500, .024, arr=(-1, 0, -.4), fr=.3, ep=.0032); joint("fgu2", [fus((.03, 0, .035), (.45, 0, -.004), [(0, .05), (1, .018)])], GUEULE, FM); joint("flang", [ell((.26, 0, .048), (.17, .030, .013), (0, .06, 0))], LANGUE, FM); joint("fdb", [fus((x, q * y, .0), (x + .008, q * y, l), [(0, .5 * l ** .5 * .15), (1, .001)], 8) for q in (-1, 1) for x, y, l in ((.455, .024, .085), (.38, .034, .046), (.32, .040, .046), (.26, .045, .046))], DENT, FM)
RENARD = [o for o in bpy.data.objects if o.name.startswith(("f", "renard")) and o.type == "MESH" and not o.name.startswith("fond")]

# éclats d'os et dents qui volent
ECL = [joint(f"ecl{i}", [osl((-.17, 0, 0), (.17, 0, 0), .020 + .006 * (i % 3), 1.55)], OS) for i in range(16)]; DTS = [joint(f"dts{i}", [fus((0, 0, -.05), (0, 0, .06), [(0, .034), (1, .004)], 8)], DENT) for i in range(9)]

# ---------------- le décor ----------------
vs, fs, n = [], [], 150
for j in range(n + 1):
    for i in range(n + 1): x, y = -22 + 44 * i / n, -14 + 62 * j / n; h = .10 * noise.noise(V((x * .5, y * .5, 0))) * min(1, max(0, (abs(y) - 1.6) / 2)) + .02 * noise.noise(V((x * 3, y * 3, 1))); vs.append((x, y, h))
fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
SOL = obj("sol", vs, fs, TERRE); m = TERRE; N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; anc = p.inputs["Base Color"].links[0].from_socket    # chemin de terre bordé d'herbe
g = N.new("ShaderNodeNewGeometry"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"], sx.inputs[0]); nn = N.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = .9; L.new(g.outputs["Position"], nn.inputs["Vector"])
def mth(op, a, b=None):
    q = N.new("ShaderNodeMath"); q.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: L.new(v, q.inputs[i])
    return q.outputs[0]
k = mth("ADD", mth("SUBTRACT", mth("ABSOLUTE", mth("SUBTRACT", sx.outputs[1], .2)), 2.5), mth("MULTIPLY", mth("SUBTRACT", nn.outputs[0], .5), 3.0)); k = N.new("ShaderNodeClamp") and mth("MINIMUM", mth("MAXIMUM", mth("MULTIPLY", k, 1.4), 0.0), 1.0)
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(k, mx.inputs["Factor"]); L.new(anc, mx.inputs[6]); mx.inputs[7].default_value = (.12, .23, .035, 1); L.new(mx.outputs[2], p.inputs["Base Color"])
GV, GF = [], []
def touffe(k):
    vs, fs = [], []
    for b in range(11):
        a, h, w = R.uniform(0, 6.28), R.uniform(.16, .36), .014; c = V((R.uniform(-.10, .10), R.uniform(-.10, .10), 0)); d = V((C(a), S(a), 0)); e = V((-S(a), C(a), 0)); o = len(vs)
        for q in (0, .5, 1): pt = c + d * (.16 * q * q) * (h / .25) + V((0, 0, h * (q - .15 * q * q))); vs += [pt - e * w * (1 - q * .93), pt + e * w * (1 - q * .93)]
        fs += [(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4)]
    return vs, fs
TO = [touffe(k) for k in range(6)]
def pose_(me, x, y, e, z=0, rz=None): o = bpy.data.objects.new("i", me); COL.objects.link(o); o.location = (x, y, z); o.scale = (e, e, e) if isinstance(e, (int, float)) else e; o.rotation_euler = (0, 0, R.uniform(0, 6.28) if rz is None else rz); return o
for _ in range(9000):
    y = 2.3 + 20 * R.random() ** 1.7 if R.random() < .93 else -2.8 - 3 * R.random(); x = R.uniform(-1, 1) * (5 + abs(y) * .75)
    if abs(y - .2) - 2.3 + 1.2 * noise.noise(V((x * .9, y * .9, 3))) > 0:
        e, a = R.uniform(.7, 1.45), R.uniform(0, 6.28); v_, f_ = R.choice(TO); o_ = len(GV); GV += [(x + (q.x * C(a) - q.y * S(a)) * e, y + (q.x * S(a) + q.y * C(a)) * e, q.z * e) for q in v_]; GF += [tuple(i + o_ for i in q) for q in f_]
obj("herbe", GV, GF, HERBE)
def caillou(k):
    v, f = ell((0, 0, 0), (1, 1, .7), nu=20, nv=12); v = [q * (1 + .35 * noise.noise(q * 1.3 + V((k * 7, 0, 0))) + .1 * noise.noise(q * 4)) for q in v]; o = obj(f"cail{k}", v, f, ROCHE); o.location = (0, 0, -50); return o.data
CA = [caillou(k) for k in range(4)]
R = random.Random(77)
for _ in range(90): e = R.uniform(.015, .055); pose_(R.choice(CA), R.uniform(-6, 6), R.uniform(-2.3, -1.3) if R.random() < .45 else R.uniform(1.3, 2.8), e, e * .3)
for x, y, e in ((-2.9, 3.6, .55), (3.4, 4.2, .7), (4.4, 3.4, .35), (-6, 7, 1.0), (.4, 6.4, .45)): pose_(R.choice(CA), x, y, e, e * .2)
def houppe(k):
    vs, fs = [], []
    for _ in range(9):
        c = V((R.uniform(-.75, .75), R.uniform(-.75, .75), R.uniform(-.45, .6))); r = R.uniform(.55, .85); v, f = ell(c, (r, r, r * .85), nu=26, nv=18); v = [q + (q - c).normalized() * (.16 * noise.noise(q * 4.0) + .08 * noise.noise(q * 10)) for q in v]; o = len(vs); vs += v; fs += [tuple(i + o for i in x) for x in f]
    o = obj(f"houppe{k}", vs, fs, FEUIL); q = poils("feuilles", o, FEUIL, 9000, .13, arr=(0, 0, -.6), fr=.75, ep=.042); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); q.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.location = (0, 0, -50); return o.data
HO = [houppe(k) for k in range(3)]; tr = joint("tr", [fus((0, 0, -.2), (.1, 0, 2.6), [(0, .30), (.15, .20), (1, .12)])], TRONC); tr.location = (0, 0, -50)
for x, y, e in ((-3.6, 9.5, 1.25), (2.9, 10.5, 1.45), (6.8, 13, 1.7), (-8, 14, 1.8), (-.6, 17, 1.5), (4.0, 19, 1.7), (-4.5, 20, 1.9), (10, 20, 2.0), (-12, 21, 2.0)): pose_(tr.data, x, y, e); pose_(R.choice(HO), x, y, e * 1.25, 3.1 * e)
for x, y, rx, h in ((-14, 46, 22, 6), (12, 50, 26, 8.5), (0, 62, 40, 10), (34, 56, 24, 9), (-38, 58, 26, 10)): joint("col", [ell((x, y, -1), (rx, 12, h), nu=48, nv=24)], COLL)
# ciel : dégradé + nuages
w = bpy.data.worlds.new("ciel"); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N["Background"]; tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sx.inputs[0])
r1 = N.new("ShaderNodeValToRGB"); L.new(sx.outputs[2], r1.inputs[0]); E = r1.color_ramp.elements; E[0].position, E[0].color = 0, (.62, .78, .92, 1); E[1].position, E[1].color = .5, (.07, .22, .58, 1)
mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 5.5); L.new(tc.outputs["Generated"], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.7; no.inputs["Detail"].default_value = 9; no.inputs["Roughness"].default_value = .56; L.new(mp.outputs[0], no.inputs["Vector"])
r2 = N.new("ShaderNodeValToRGB"); L.new(no.outputs[0], r2.inputs[0]); r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = .50, .68
mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(r2.outputs[0], mx.inputs["Factor"]); L.new(r1.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.97, .97, .98, 1); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .85
su = bpy.data.lights.new("soleil", "SUN"); su.energy = 4.6; su.angle = .03; su.color = (1, .93, .80); so = bpy.data.objects.new("soleil", su); COL.objects.link(so); so.rotation_euler = (.72, .28, .35)
l2 = bpy.data.lights.new("contre", "SUN"); l2.energy = 1.3; l2.angle = .2; l2.color = (.80, .90, 1); l2.use_shadow = False; o2 = bpy.data.objects.new("contre", l2); COL.objects.link(o2); o2.rotation_euler = (-1.05, .2, -.5)
cd = bpy.data.cameras.new("cam"); CAM = bpy.data.objects.new("cam", cd); COL.objects.link(CAM); sc.camera = CAM; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.clip_end = 300; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.6

# ---------------- mise en scène ----------------
def vite(u, a, d): x = min(1, max(0, (u - a) / d)); return x * x * (3 - 2 * x)
def rebond(u, a, d): x = min(1, max(0, (u - a) / d)); return 1 - math.exp(-6 * x) * C(9 * x) if x < 1 else 1
def CACHE(o, c):
    if o.hide_render != bool(c): o.hide_render = bool(c)
def filme(p0, p1, c0, c1, u, foc=50, sec=0, t=0):
    k = vite(u, 0, 1); p = V(p0).lerp(V(p1), k); c = V(c0).lerp(V(c1), k); p += V((S(t * 61), S(t * 47), S(t * 53))) * sec; CAM.location = p; CAM.rotation_euler = (c - p).to_track_quat("-Z", "Y").to_euler(); cd.lens = foc; cd.dof.focus_distance = (c - p).length
def volent(L, e, orig, force=1.0, seed=1):              # éclats en vol libre depuis « orig »
    r = random.Random(seed)
    for o in L:
        CACHE(o, e < 0); v = V((r.uniform(-1.6, 1.6), r.uniform(-1.9, .5), r.uniform(1.5, 4.2))) * force; e_ = max(0, e); p = V(orig) + v * e_ + V((0, 0, -4.6)) * e_ * e_; p.z = max(.03, p.z); o.location = p; a = e_ if p.z > .031 else .8; o.rotation_euler = (r.uniform(-9, 9) * a, r.uniform(-9, 9) * a, r.uniform(-9, 9) * a)
def renard(nez=None, recul=0, cap=0, jaw=.1, tete=0.0, course=0.0, t=0, bas=0.0, sec=0.0, z=0):     # nez = point visé au sol (x, y), recul = distance qui reste
    for o in RENARD: CACHE(o, nez is None)
    if nez is None: return
    p = bas * 1.9; F.location = (nez[0] - C(cap) * (1.25 + recul), nez[1] - S(cap) * (1.25 + recul), z + .06 * abs(S(t * 11)) * course); F.rotation_euler = (0, .05 * S(t * 11) * course, cap); FN.rotation_euler = (0, p, 0); FT.rotation_euler = (sec * .5, tete - p, sec); FM.rotation_euler = (0, jaw, 0); FQ.rotation_euler = (0, .25 * S(t * 5) - .35 * course, .35 * S(t * 4))
    for i, h in enumerate(FP): h.rotation_euler = (0, (.62 * S(t * 11 + (0, .5, pi, pi + .5)[i])) * course + (.12 if i < 2 else -.16) * (1 - course), 0)
MARQ = {}
def marque(nom, p):                                     # position à l'écran, pour les étoiles et textes posés ensuite
    from bpy_extras.object_utils import world_to_camera_view as w2; bpy.context.view_layer.update(); q = w2(sc, CAM, V(p)); MARQ[nom] = (round(q.x, 4), round(1 - q.y, 4))

# ---------------- rendu ----------------
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = int(os.environ.get("SPP", 6)); cy.use_adaptive_sampling = False; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_prefilter = "FAST"; cy.denoising_quality = "BALANCED"
cy.max_bounces = 2; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_light_tree = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, int(os.environ.get("PCT", 67)); sc.render.use_motion_blur = False; sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = -.02; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
def lancer(plan):                                       # plan(i, u, e, t) : i = numéro de phrase, u = 0 à 1 dans la phrase, e = secondes depuis son début, t = temps total
    def image(i, u, t, f): MARQ.clear(); [CACHE(o, 1) for o in ECL + DTS]; renard(); plan(i, u, u * (DUR[i] + (FIN_S if i == len(DUR) - 1 else 0)), t); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    if A[0] == "apercu":                                # apercu "0:.5,3:.8" [part parts]
        os.makedirs(T_V + "/ap", exist_ok=True); q, n = (int(A[2]), int(A[3])) if len(A) > 3 else (0, 1)
        for x in A[1].split(",")[q::n]: i, u = x.split(":"); i, u = int(i), float(u); z = time.time(); image(i, u, DEB[i] + u * DUR[i], f"{T_V}/ap/{i:02d}_{round(u * 100):03d}.jpg"); print("IMG", x, round(time.time() - z, 1), flush=True)
        return
    os.makedirs(T_V + "/img", exist_ok=True); q, n = int(A[1]), int(A[2]); TOT = round((sum(DUR) + FIN_S) * FPS); z = time.time()
    for f in range(q, TOT, n):
        g = f"{T_V}/img/{f:04d}.jpg"; t = f / FPS; i = max(k for k in range(len(DUR)) if DEB[k] <= t + 1e-6)
        if os.path.exists(g) and os.path.exists(g[:-3] + "json"): continue
        image(i, min(1, (t - DEB[i]) / (DUR[i] + (FIN_S if i == len(DUR) - 1 else 0))), t, g); json.dump(MARQ, open(g[:-3] + "json", "w")); print("IMG", f, TOT, round(time.time() - z), flush=True)
