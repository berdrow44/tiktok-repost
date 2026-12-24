# Blender 4.2 (ou « pip install bpy ») : monstre d'une fiche, en images transparentes. python monstre.py -- <nom> <plan> [n,n,…]   (images : travail/<nom>/png)
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiche
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion
ICI = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index("--") + 1:]; NOM, PLAN = A[0], A[1]; K = fiche.charger(NOM); MAILLES = fiche.travail(NOM); SORTIE = MAILLES + "/png"; AP = [int(v) for v in A[2].split(",")] if len(A) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C0 = S.collection; os.makedirs(SORTIE, exist_ok=True)
S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = 720, 1280; S.render.use_persistent_data = True; S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 12
import addon_utils; addon_utils.enable("cycles"); P_ = bpy.context.preferences.addons["cycles"].preferences; S.cycles.device = "CPU"
for _g in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):      # prend la carte graphique du PC, sinon le processeur (plus lent)
    try: P_.compute_device_type = _g; P_.get_devices()
    except Exception: continue
    if any(d.type == _g for d in P_.devices): [setattr(d, "use", d.type == _g) for d in P_.devices]; S.cycles.device = "GPU"; break
print("CALCUL :", S.cycles.device, P_.compute_device_type)
if S.cycles.device == "CPU": S.cycles.samples = 12      # GitHub n'a pas de carte graphique

# ---------- matières ----------
def mat(nom, col=None, rug=.5, bump=.0, ech=60, emi=0, sss=0, spec=.5):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rug; b.inputs["Specular IOR Level"].default_value = spec
    if col is None: a = N.new("ShaderNodeVertexColor"); a.layer_name = "c"; src = a.outputs[0]
    else: a = N.new("ShaderNodeRGB"); a.outputs[0].default_value = (*col, 1); src = a.outputs[0]
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .22; ao.samples = 6; g = N.new("ShaderNodeMath"); g.operation = "POWER"; g.inputs[1].default_value = 1.7; L.new(ao.outputs["AO"], g.inputs[0]); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = 1; L.new(src, x.inputs["A"]); L.new(g.outputs[0], x.inputs["B"]); L.new(x.outputs["Result"], b.inputs["Base Color"])
    if emi: L.new(src, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emi
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.12, .03, .02); b.inputs["Subsurface Scale"].default_value = .25
    if bump: t = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = 5; L.new(t.outputs["Object"], n.inputs["Vector"]); u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .02; L.new(n.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])
    return m
encre = bpy.data.materials.new("encre"); encre.use_nodes = True; _n, _l = encre.node_tree.nodes, encre.node_tree.links; _n.clear(); _o = _n.new("ShaderNodeOutputMaterial"); _g = _n.new("ShaderNodeNewGeometry"); _x = _n.new("ShaderNodeMixShader"); _t = _n.new("ShaderNodeBsdfTransparent"); _e = _n.new("ShaderNodeEmission"); _e.inputs[0].default_value = (.004, .003, .006, 1); _lp = _n.new("ShaderNodeLightPath"); _m = _n.new("ShaderNodeMath"); _m.operation = "SUBTRACT"; _m.use_clamp = True; _l.new(_lp.outputs["Is Camera Ray"], _m.inputs[0]); _l.new(_g.outputs["Backfacing"], _m.inputs[1]); _l.new(_m.outputs[0], _x.inputs[0]); _l.new(_t.outputs[0], _x.inputs[1]); _l.new(_e.outputs[0], _x.inputs[2]); _l.new(_x.outputs[0], _o.inputs[0])
PEAU, TISSU = mat("peau", None, .58, .55, 34, sss=.12), mat("tissu", None, .95, .9, 55, spec=.1); DENT = mat("dent", None, .22, .35, 22); BLANC = mat("oeil", K["oeil"], .06); IRIS = mat("iris", K["iris"] or (0, 0, 0), .1, emi=K["iris_lueur"]); NOIR = mat("noir", (.003, .003, .003), .06); POIL, FOUR = mat("poil", K["barbe"] or K["sourcils"] or (.5, .5, .5), .7, spec=.2), mat("four", K["col"] or (.5, .5, .5), .9, spec=.1); CHEV = mat("chev", K["cheveux"] or (0, 0, 0), .45, spec=.4); SALE = mat("sale", (.30, .22, .15), .8, spec=.1); ONGLE = mat("ongle", (.05, .035, .025), .25); GENC = mat("genc", (.33, .02, .025), .2)

# ---------- mailles ----------
def objet(nom, me, par=None): o = bpy.data.objects.new(nom, me); C0.objects.link(o); o.parent = par; return o
def trait(o, e): o.data.materials.append(encre); m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = -e * 1.8; m.offset = -1; m.material_offset = 1; m.use_rim = False
def charge(nom, m, par=None, e=.012):
    if nom not in bpy.data.meshes:
        z = np.load(f"{MAILLES}/{nom}.npz"); F_ = z["f"]; t_ = z["v"][F_]; F_ = F_ if np.einsum("ij,ij->i", t_[:, 0], np.cross(t_[:, 1], t_[:, 2])).sum() > 0 else F_[:, ::-1]; me = bpy.data.meshes.new(nom); me.from_pydata(z["v"].tolist(), [], F_.tolist()); a = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[z["c"], np.ones(len(z["c"]))].astype(np.float32).ravel()); me.shade_smooth(); me.update(); me.materials.append(m)
        o = objet(nom, me, par); trait(o, e); return o
    o = objet(nom, bpy.data.meshes[nom], par); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = -e * 1.8; q.offset = -1; q.material_offset = 1; q.use_rim = False; return o
def boule(nom, r, m, par, p): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=40, ring_count=24); o = bpy.context.object; o.name = nom; o.data.shade_smooth(); o.data.materials.append(m); o.parent = par; o.location = p; return o
def tube(nom, L, m, par, bev):      # L = [(points, rayon)] : mèches effilées
    cu = bpy.data.curves.new(nom, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = bev; cu.bevel_resolution = 1; cu.resolution_u = 3
    for pts, r in L:
        s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3
        for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = r * (1 - .88 * i / (len(pts) - 1))
    o = objet(nom, cu, par); cu.materials.append(m); return o
def dent(w, h, seed):
    r = np.random.default_rng(seed); v, f, c = [], [], []; n = 10; K = 7
    for k in range(K + 1):
        q = k / K; s = (1 - .10 * q - .62 * max(0, q - .72) / .28 * .8); y0 = r.normal(0, w * .03)
        for i in range(n): a = 2 * math.pi * i / n; cx, sy = math.cos(a), math.sin(a); cx = math.copysign(abs(cx) ** .6, cx); sy = math.copysign(abs(sy) ** .7, sy); v.append((cx * w * .5 * s + y0, sy * w * .42 * s, -h * q)); d = .5 + .5 * math.sin(a * 5 + seed); t = min(1, q * 1.7); base = np.array((.20, .075, .02)) * (1 - t) + np.array((.60, .42, .15)) * t; c.append((*(base * (.72 + .28 * d)), 1))
    v.append((0, 0, -h * 1.03)); c.append((.45, .33, .15, 1)); [f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)) for k in range(K) for i in range(n)]; [f.append((K * n + i, K * n + (i + 1) % n, len(v) - 1)) for i in range(n)]
    me = bpy.data.meshes.new("dent"); me.from_pydata(v, [], [q[::-1] for q in f]); a = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.array(c, np.float32).ravel()); me.shade_smooth(); me.materials.append(DENT); return me
def zc(x, j): return -.42 + .95 * x * x - .20 * j
def hh(x, j): return (.13 + .24 * j) * math.sqrt(max(0, 1 - (x / .50) ** 2))

# ---------- tête ----------
random.seed(4); R = random.uniform; TETE = objet("TETE", None); JEUX = [charge(f"tete_{j:02d}", PEAU, TETE) for j in (0, 2, 4, 6, 8, 10)]; HAUT, BAS = objet("haut", None, TETE), objet("bas", None, TETE)
front = lambda x: -.565 + .95 * x * x; DENTS = []
for s, par in ((1, HAUT), (-1, BAS)):
    x = -.40
    while x < .41:
        w = R(.074, .108); xm = x + w / 2; o = objet("d", dent(w * 1.02, K["dents"] * R(.21, .30) * (1 - .45 * abs(xm) / .45), len(DENTS) + 3), par); trait(o, .006); o.rotation_euler = (R(-.10, .10) + (math.pi if s < 0 else 0), R(-.10, .10), math.atan(1.9 * xm) * s); DENTS.append((o, xm, s, R(-.02, .02))); x += w * R(.90, 1.02)
def machoire(j):
    i = min(5, max(0, round(j * 5))); jq = i / 5
    for k, o in enumerate(JEUX): o.hide_render = k != i
    for o, x, s, dz in DENTS: h = max(.05, hh(x, jq)); o.location = (x, front(x) + .02, zc(x, jq) + s * (h + .035) + dz)
    BARBE.location = (0, 0, -.30 * jq); BARBE.scale = (1, 1, 1 + .1 * jq)
YEUX = []
for s in (-1, 1): e = boule("oeil", .158, BLANC, TETE, (s * .235, -.485, .10)); e.scale = (1.06 * K["oeil_taille"], K["oeil_taille"], K["oeil_taille"]); trait(e, .010); a = objet("vise", None, e); q = boule("iris", .058, IRIS, a, (0, -.118, 0)); _i = K["iris_taille"]; q.scale = (_i * .75, .5, _i * .75); q.location.y = -.158; q.hide_render = not K["iris"]; p = boule("pup", .026, NOIR, a, (0, -.158, 0)); p.scale = (_i * .75, .4, _i * .75); p.location.y = -.184; p.hide_render = not K["iris"]; L = [([(math.cos(b) * r_ * .158, -math.sqrt(max(0, 1 - r_ * r_)) * .1595, math.sin(b) * r_ * .158) for r_, b in ((.95, t), (.78, t + R(-.2, .2)), (.60, t + R(-.35, .35)))], 1) for t in [R(0, 6.28) for _ in range(20)]]; tube("veines", L, GENC, a, .0028); YEUX.append(a)
TETE.scale = K["tete"]
if K["bonnet"]: charge("bonnet", TISSU, TETE, .014)
if K["cornes"]: charge("cornes", mat("corne", None, .55, .5, 40), TETE, .014)
def touffe(n, base, dirf, lg, m, bev, par, seg=4, chute=.5, fris=.03):
    L = []
    for _ in range(n):
        p = V(base()); d = V(dirf(p)).normalized(); l = lg() if callable(lg) else lg; pts = [p.copy()]; q = p.copy()
        for i in range(seg): d = (d + V((R(-1, 1) * fris * 6, R(-1, 1) * fris * 6, -chute / seg * 2))).normalized(); q = q + d * l / seg; pts.append(q.copy())
        L.append((pts, R(.6, 1.5)))
    return tube("t", L, m, par, bev)
def b_four(): a = R(0, 6.28); b = R(0, 6.28); r = .115; return ((.655 + r * math.cos(b)) * math.cos(a), .10 + (.72 + r * math.cos(b)) * math.sin(a), .54 + r * 1.1 * math.sin(b) - .10 * math.sin(a) * -1 * .6)
d_four = lambda p: (p.x + R(-.5, .5), (p.y - .1) + R(-.5, .5), (p.z - .54) * 5 + R(-.6, .6))
if K["bonnet"]:
    bpy.ops.mesh.primitive_torus_add(major_radius=.68, minor_radius=.105, major_segments=60, minor_segments=20); o = bpy.context.object; o.parent = TETE; o.location = (0, .10, .54); o.scale = (.97, 1.05, 1.15); o.data.materials.append(FOUR); trait(o, .012)
    touffe(3200, b_four, d_four, lambda: R(.07, .17), FOUR, .006, TETE, 3, .5, .05); touffe(260, b_four, d_four, lambda: R(.1, .2), SALE, .007, TETE, 3, .6, .05); touffe(420, lambda: V((1.13, -.07, 1.0)) + V((R(-1, 1), R(-1, 1), R(-1, 1))).normalized() * .07, lambda p: p - V((1.13, -.07, 1.0)), lambda: R(.08, .16), FOUR, .008, TETE, 3, .3, .04)
def b_cote(): a = R(.10, .62) * R(.95, 1.02); s = random.choice((-1, 1)); t = R(0, 1); return (s * (.55 - .10 * t), -.02 - .22 * t + R(-.03, .1), .0 - .62 * t)
if K["cheveux"]:           # crâne -> mèches qui tombent sur les côtés et le dos, devant le visage si demandé
    CL = K["cheveux_long"]
    def b_cr(): a = R(0, 6.28); b = R(.30, 1.52); n = V((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); return V((n.x * .625, .12 + n.y * .73, .35 + n.z * .70))
    def b_ok():
        while True:
            p = b_cr()
            if p.y > -.30 or p.z > .74: return p
    def d_cr(p): c = 1 if p.x > 0 else -1; return ((p.x + c * .16) * 2.6, (p.y - .12) * 1.5 + (.35 if p.y < -.1 else 0), .15 - .9 * (p.z < .7))
    touffe(2600, b_ok, d_cr, lambda: CL * R(.65, 1.1), CHEV, .0075, TETE, 8, 2.4, .022); touffe(500, b_ok, d_cr, lambda: CL * R(.5, .9), CHEV, .0075, TETE, 8, 1.8, .05)
    if K["cheveux_devant"]: touffe(210, lambda: (lambda x: (x, -.50 - .10 * math.cos(x * 2.4) + R(-.04, .02), .80 - .25 * x * x))(random.choice((-1, 1)) * R(.0, 1) ** .6 * .50), lambda p: (p.x * 1.5, -.55, -.35), lambda: CL * R(.45, 1.0), CHEV, .0075, TETE, 8, 2.6, .02)
if K["barbe"]: touffe(620, b_cote, lambda p: (p.x * .55, -.12, -1), lambda: R(.7, 1.5), POIL, .0055, TETE, 6, .5, .035); touffe(60, b_cote, lambda p: (p.x * .5, -.12, -1), lambda: R(.7, 1.5), SALE, .008, TETE, 6, .5, .035)
BARBE = objet("barbe", None, TETE); b_men = lambda: (lambda x: (x, -.50 + 1.15 * x * x + R(-.05, .14), -.70 + .75 * x * x + R(-.10, .02)))(R(-.33, .33))
if K["barbe"]: touffe(1100, b_men, lambda p: (p.x * .9, -.35, -1), lambda: R(.5, 1.7), POIL, .0055, BARBE, 7, .5, .035); touffe(300, b_men, lambda p: (p.x * .9, -.3, -1), lambda: R(.6, 1.5), SALE, .0055, BARBE, 7, .5, .035)
if K["barbe"]: touffe(90, lambda: (lambda x: (x, -.63 + .7 * x * x, -.205 + .5 * x * x))(random.choice((-1, 1)) * R(.05, .40)), lambda p: (p.x * 3 + math.copysign(.6, p.x), -.35, .25), lambda: R(.18, .55), POIL, .008, TETE, 5, 1.0, .03)
if K["sourcils"] or K["barbe"]: touffe(110, lambda: (lambda x: (x, -.665 + .55 * x * x, .245 + .36 * abs(x)))(random.choice((-1, 1)) * R(.08, .44)), lambda p: (p.x * 1.6, -.8, .75), lambda: R(.10, .24), POIL, .0085, TETE, 4, .5, .03)

# ---------- corps et bras ----------
CORPS = charge("corps", TISSU, None, .020)
if K["col"]: touffe(900, lambda: (lambda a: (math.cos(a) * R(.42, .55), .08 + math.sin(a) * R(.40, .5), R(.02, .16)))(R(0, 6.28)), lambda p: (p.x + R(-.4, .4), p.y - .08 + R(-.4, .4), .25 + R(-.4, .4)), lambda: R(.12, .26), FOUR, .010, CORPS, 3, .6, .05)
def os_(nom, e=.010): o = charge(nom, PEAU, None, e); o.rotation_mode = "QUATERNION"; return o
def pose(o, a, b, ref=V((0, 0, 1))): d = (b - a).normalized(); o.location = a; o.rotation_quaternion = d.to_track_quat("Z", "Y")
MAINS = {}
for s in (-1, 1):
    b, a = os_("bras"), os_("avant"); pm = os_("paume"); D = []
    for k in range(5):
        ph = [os_("phal", .007) for _ in range(3)]; bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=.040, radius2=.002, depth=.34); g = bpy.context.object; g.data.shade_smooth(); g.data.materials.append(ONGLE); g.rotation_mode = "QUATERNION"; D.append((ph, g))
    m = objet("manche", None); m.rotation_mode = "QUATERNION"; K["col"] and touffe(420, lambda: (lambda t: (math.cos(t) * .20, math.sin(t) * .20, R(-.05, .08)))(R(0, 6.28)), lambda p: (p.x * 4 + R(-.5, .5), p.y * 4 + R(-.5, .5), R(-.4, .8)), lambda: R(.09, .2), FOUR, .009, m, 3, .1, .05); bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=.30, radius2=.21, depth=.9); c = bpy.context.object; c.data.shade_smooth(); r_ = mat("m", [v * .78 for v in K["habit"]], .95, .9, 9, spec=.1); c.data.materials.append(r_); trait(c, .014); c.parent = m; c.location = (0, 0, -.45); MAINS[s] = (b, a, pm, D, m)
def bras(s, ep, main, dirm, plat, ferme=0.0, coude=V((0, .3, 1)), ecart=1.0):
    """ep épaule, main poignet, dirm direction des doigts, plat = normale du dos de la main"""
    b, a, pm, D, m = MAINS[s]; L1, L2 = 1.9, 2.0; d = main - ep; l = min(d.length, L1 + L2 - .02); u = d.normalized(); main = ep + u * l; x = (L1 * L1 - L2 * L2 + l * l) / (2 * l); h = math.sqrt(max(0, L1 * L1 - x * x)); q = coude - u * coude.dot(u); co = ep + u * x + q.normalized() * h; pose(b, ep, co); pose(a, co, main); pose(m, ep.lerp(co, .0), co); m.location = ep.lerp(co, .42)
    dirm = dirm.normalized(); plat = (plat - dirm * plat.dot(dirm)).normalized(); lat = plat.cross(dirm); pose(pm, main, main + dirm); M = Matrix((lat, plat, dirm)).transposed(); pm.rotation_quaternion = M.to_quaternion(); pm.scale = (1, .55, 1)
    for k, (ph, g) in enumerate(D):
        if k < 4: o = (k - 1.5); p = main + dirm * (.50 - .035 * o * o) + lat * o * .105; dd = (dirm + lat * o * .17 * ecart).normalized(); f0, e = .12 + ferme * 1.0, (1.12, 1.25, 1.18, 1.0)[k]
        else: p = main + dirm * .16 - lat * s * .16; dd = (dirm * .75 - lat * s * .95 * ecart).normalized(); f0, e = .05 + ferme * .75, .95
        ax_ = dd.cross(plat).normalized(); an = 0
        for i in range(3):
            an = (f0 if i == 0 else f0 * 1.15 + .14); dd = (Quaternion(ax_, -an) @ dd).normalized(); n = p + dd * .34 * e * (1 - .1 * i); pose(ph[i], p, n); ph[i].scale = (1, 1, e * (1 - .1 * i)); p = n
        dd = (Quaternion(ax_, .25) @ dd).normalized(); g.rotation_quaternion = dd.to_track_quat("Z", "Y"); g.location = p + dd * .16
def tete(p, rot, regard=(0, 0), j=.2, tr=0):
    TETE.location = p; TETE.rotation_euler = rot; machoire(j)
    for a in YEUX: a.rotation_euler = (regard[1], 0, regard[0])
def corps(p, rot): CORPS.location = p; CORPS.rotation_euler = rot; bpy.context.view_layer.update(); return {s: CORPS.matrix_world @ V((s * 1.12, .10, -.20)) for s in (-1, 1)}

# ---------- caméra, lumières ----------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C0.objects.link(cam); S.camera = cam
def camera(p, v, f): cam.location = p; cam.rotation_euler = (V(v) - V(p)).to_track_quat("-Z", "Y").to_euler(); cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(f)
def lampe(p, v, e, c, t): l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.color = c; l.size = t; o = bpy.data.objects.new("l", l); C0.objects.link(o); o.location = p; o.rotation_euler = (V(v) - V(p)).to_track_quat("-Z", "Y").to_euler(); return o
W_ = bpy.data.worlds.new("w"); S.world = W_; W_.use_nodes = True; W_.node_tree.nodes["Background"].inputs[0].default_value = (.10, .15, .30, 1); W_.node_tree.nodes["Background"].inputs[1].default_value = .30
lampe((-3.2, -4.2, 2.6), (0, 0, -.2), 330, (1, .80, .56), 1.4); lampe((3.5, 2.6, 3.0), (0, 0, 0), 800, (.42, .62, 1), 1.6); lampe((-3.5, 3, 1.2), (0, 0, -.3), 420, (.45, .6, 1), 1.5); VERTE = lampe((.4, -3.6, -3.4), (0, 0, -.4), K["lueur_force"], K["lueur"], 1.2)
E = lambda x: max(0, min(1, x)); lisse = lambda x: E(x) ** 2 * (3 - 2 * E(x)); si = math.sin

JAMBES = {s: (os_("bras"), os_("avant")) for s in (-1, 1)}
def jambes_pliees():       # derrière quelqu'un, penché : les jambes continuent sous le corps
    for s, (a, b) in JAMBES.items(): a.hide_render = b.hide_render = False; k = V((s * .44, 1.35, -3.55)); pose(a, V((s * .30, 1.45, -1.95)), k); pose(b, k, V((s * .48, 1.6, -5.2)))
def jambes(on, h=-4.75):
    for s, (a, b) in JAMBES.items():
        a.hide_render = b.hide_render = not on; k = V((s * .42, -.12, -3.35)); pose(a, V((s * .30, .15, -1.75)), k); pose(b, k, V((s * .46, .1, h))); b.scale = (1, 1, .72)
def nuit(k=1.0): [setattr(o.data, "energy", o.data.energy * e) for o, e in zip([o for o in bpy.data.objects if o.type == "LIGHT"], k)]
# ---------- plans (images à 15 i/s) ----------
def gros(i, n):           # gros plan : il croque, il fixe, puis son sourire s'ouvre trop grand
    u = i / (n - 1); t = i / 15; mache = .30 * abs(si(t * 15)) * (u < .45); g = lisse((u - .48) / .22); j = mache + .9 * g - .12 * abs(si(t * 40)) * (u > .75); tr = .012 * (u > .5); camera((0, -5.6 + 1.25 * lisse(u), -.12), (0, 0, -.12 - .1 * g), 34)
    tete(V((R(-tr, tr), 0, R(-tr, tr))), (.16 - .20 * g, .10 + .22 * lisse((u - .4) / .3), -.10 + .10 * u), (.0, -.05), j); e = corps(V((0, .75, -.85)), (.35, 0, 0)); bras(-1, e[-1], V((-1.35, -.9, -2.0)), V((.3, -.5, 1)), V((-.3, 1, .4)), .5); bras(1, e[1], V((1.35, -.9, -2.0)), V((-.3, -.5, 1)), V((.3, 1, .4)), .5)
def accroche(i, n):       # image 1 : penché en avant, au-dessus de Doom, les mains qui descendent
    u = i / (n - 1); t = i / 15; camera((0, -7.6 + .9 * u, -.55), (0, 0, -.75), 38); tete(V((0, -.2, .15 + .03 * si(t * 5))), (.30, -.30 + .12 * si(t * 2.2), .06), (0, .10), .35 + .35 * lisse(u * 2) + .08 * si(t * 30)); e = corps(V((.1, .75, -.35)), (.55, 0, 0))
    for s in (-1, 1): bras(s, e[s], V((s * (1.42 - .15 * u), -1.5, -2.0 - .2 * u + .05 * si(t * 6 + s))), V((-s * .25, -.35, -1)), V((0, -1, .3)), .16 + .10 * si(t * 9 + s), V((s * 1.4, .1, 1.1)), 1.25)
def charge_(i, n):        # à quatre pattes, il fonce sur toi
    u = i / (n - 1); t = i / 15; ph = t * 13; y = 11.5 * (1 - u ** 1.15); b = .18 * abs(si(ph)); camera((0, -5.2, -1.0), (0, 0, -1.0), 48); c = V((.10 * si(ph), y + .9, -.75 + b)); tete(c + V((0, -1.15, .22)), (.12 + .08 * si(ph * 2), .22 * si(ph), 0), (0, 0), .25 + .75 * lisse(u * 1.5)); e = corps(c, (1.15, .10 * si(ph), 0))
    for s in (-1, 1): p = ph + (0 if s > 0 else math.pi); f = si(p); up = max(0, math.cos(p)); g = lisse((u - .72) / .28); q = V((s * 1.35, y - 1.1 - 1.2 * f, -3.05 + 1.3 * up)).lerp(V((s * 1.25, y - 2.0, -1.2)), g); bras(s, e[s], q, V((-s * .1, -1, -.15 + .9 * up + .8 * g)), V((0, .3, 1)).lerp(V((0, 1, .3)), g), .12 + .25 * up, V((s * 1.5, .3, 1)), 1.2)
def tire(i, n):           # face à toi, il a attrapé tes deux bras, il tire, ils cèdent, il hurle de rire
    u = i / (n - 1); t = i / 15; T = .46; k = lisse(u / .12); q = lisse((u - .12) / (T - .12)); o = max(0, u - T); l = 1 - math.exp(-o * 14); tr = .02 * q * (o <= 0) + .03 * (o > 0) * math.exp(-o * 9); camera((0, -6.4, -.55), (0, 0, -.75), 40); tete(V((R(-tr, tr), -.35 + .25 * q - .55 * l, .42 + .05 * si(t * 5))), (.24 - .16 * q + .10 * l, .14 * si(t * 3) + .24 * l, 0), (0, .06), .12 + .22 * q + .66 * l - .14 * abs(si(t * 22)) * l); e = corps(V((0, .85, -.32)), (.35, 0, 0))
    for s in (-1, 1): p = V((s * (1.36 + .22 * q + .28 * l), -1.55 + .1 * q, -1.28 + .12 * q + .75 * l + .05 * si(t * 17 + s) * q)); bras(s, e[s], p.lerp(V((s * 1.6, -.6, -.6)), 1 - k), V((-s * 1, -.45, .10)), V((-s * .12, -1, .12)), .30 + .42 * k, V((s * 1.5, .3, .35 + .5 * l)), 1.0)
def debout(i, n):         # au loin dans le jardin, immobile, les bras trop longs
    t = i / n * 2 * math.pi; camera((0, -21, -.6), (0, 0, -1.45), 20.5); jambes(True); tete(V((0, -.25, .55 + .02 * si(t))), (.10, .16 + .05 * si(t), 0), (0, 0), .12); e = corps(V((0, .1, 0)), (.10, 0, 0))
    for s in (-1, 1): bras(s, e[s], V((s * 1.45, -.25, -3.55 + .03 * si(t))), V((-s * .06, -.1, -1)), V((s * .4, -1, 0)), .22, V((s * 1, .5, .0)), .8)
def vitre(i, n):          # collé à la vitre, une main à plat, le sourire s'ouvre
    u = i / (n - 1); t = i / 15; g = lisse((u - .25) / .5); camera((.36, -6.1, -.15), (.36, 0, -.25), 39); tete(V((-.12, -.1, 0)), (.05, -.20 - .16 * g, .10), (.10, 0), .0 + .24 * g + .04 * si(t * 21) * g); e = corps(V((-.15, .75, -.75)), (.3, 0, 0))
    bras(1, e[1], V((1.36, -1.05, -1.18)), V((.05, 0, 1)), V((0, 1, 0)), -.10 + .10 * abs(si(t * 7)), V((1, .5, -.6)), .8); bras(-1, e[-1], V((-1.6, -.3, -3)), V((0, -.2, -1)), V((0, -1, 0)), .2)
def derriere(i, n):       # sort du noir derrière le père, ses mains descendent vers ses épaules
    u = i / (n - 1); t = i / 15; g = lisse((u - .45) / .35); v = lisse(u / .5); camera((0, -8.6, -.75), (0, 0, -.95), 38); tete(V((0, -.2 - .35 * v, .28 - .10 * v + .02 * si(t * 4))), (.30 - .12 * g, -.12 - .22 * v, .0), (0, .14 * (1 - g)), .04 + .86 * g - .10 * abs(si(t * 24)) * (u > .8)); e = corps(V((.05, .75, -.30)), (.5, 0, 0)); jambes_pliees()
    for s in (-1, 1): bras(s, e[s], V((s * (1.50 - .16 * v), -1.5, -1.25 - .75 * v + .03 * si(t * 5 + s))), V((-s * .30, -.35, -1)), V((0, -1, .3)), .12 + .35 * v + .06 * si(t * 9 + s), V((s * 1.4, .1, 1.1)), 1.25)
F = {"debout": (debout, 12), "vitre": (vitre, 26), "derriere": (derriere, 44), "gros": (gros, 30), "accroche": (accroche, 22), "charge": (charge_, 22), "tire": (tire, 32)}
f, n = F[PLAN]; jambes(False)
if PLAN in ("debout", "vitre"): VERTE.data.energy = 60; VERTE.data.color = (.5, .65, 1); L_ = [o for o in bpy.data.objects if o.type == "LIGHT"]; [(setattr(o.data, "color", (.62, .74, 1)), setattr(o.data, "energy", 210)) for o in L_ if o.data.color[2] < .7]
if PLAN == "derriere": S.render.resolution_x = 1080; VERTE.data.color = (1, .55, .22); VERTE.data.energy = 330
if PLAN == "debout": S.render.resolution_x = 540; S.render.resolution_y = 960; W_.node_tree.nodes["Background"].inputs[1].default_value = .8; [setattr(o.data, "energy", o.data.energy * 2.6) for o in bpy.data.objects if o.type == "LIGHT"]
if AP is None and os.environ.get("PART"): a_, b_ = map(int, os.environ["PART"].split("/")); AP = [i for i in range(n) if i % b_ == a_]      # PART=0/4 : partage du travail entre machines
for i in (range(n) if AP is None else AP):
    random.seed(i); f(i, n); S.frame_set(i); S.render.filepath = f"{SORTIE}/{PLAN}_{i:03d}.png"
    if os.path.exists(S.render.filepath) and len(A) < 3: continue
    bpy.ops.render.render(write_still=True)
