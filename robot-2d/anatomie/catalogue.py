"""catalogue.py -- <noms séparés par des virgules ou "tous"> : une image « muscles + os » et une image « vraie peau » de chaque animal, dans catalogue/<nom>_1.jpg et _2.jpg."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); os.environ["EPISODE"] = ICI + "/episodes/tortue"; sys.path.insert(0, ICI)
import animaux
from animaux import *
import traceback
Q = A[0]; L = sorted(FICHES) if Q == "tous" else Q.split(","); os.makedirs(ICI + "/catalogue", exist_ok=True); renard(); [CACHE(o, 1) for o in ECL + DTS]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 720, 900, int(os.environ.get("PCT", 60))
H_ = bpy.data.objects["herbe"].data; b_ = __import__("bmesh").new(); b_.from_mesh(H_); __import__("bmesh").ops.delete(b_, geom=[v for v in b_.verts if v.co.y < 0], context="VERTS"); b_.to_mesh(H_)
if os.environ.get("DECOR"): decor(os.environ["DECOR"])
for n in L:
    a = None
    try:
        z = time.time(); a = Animal(n); d = time.time() - z; F = a.F; P = [V(p[:3]) for c in a.chaines.values() for p in animaux._p4(c)] + ([a.nuque + a.RT @ V((F["tete"]["R"] * 1.4 + F["tete"]["museau"][0], 0, 0))] if "tete" in F else []); x0, x1 = min(p.x for p in P) * a.taille, max(p.x for p in P) * a.taille; h = max(p.z for p in P) * a.taille + .15; m = (x0 + x1) / 2; k = max(x1 - x0 + .3, h * .95, (max(p.y for p in P) * 2 + .4) * a.taille)
        for j, co in enumerate(("muscle", "peau")):
            a.pose(.6, couche=co, marche=.6, gueule=F.get("gueule", .30), nage=.8, aile=.35, tete=(0, -.45)); f = "_".join((n, str(j + 1))); d = (k * 1.1 + .1) * 2.05; z0 = h * .62 + .15 + (.35 if h < 1 else 0)
            filme((m + d * .45, -d * .89, z0), (m + d * .45, -d * .89, z0), (m, 0, h * .50), (m, 0, h * .50), 0, 58); cd.dof.aperture_fstop = 5; sc.render.filepath = f"{ICI}/catalogue/{f}.jpg"; bpy.ops.render.render(write_still=True)
        print("ANIMAL", n, "construit en", round(d, 1), "s, images", round(time.time() - z - d, 1), "s", flush=True)
    except Exception: print("ERREUR", n, traceback.format_exc()[-700:], flush=True)
    for o in [] if a is None else [a.r, a.A] + [o for X in a.O.values() for L_ in X.values() for o in L_]: bpy.data.objects.remove(o)
