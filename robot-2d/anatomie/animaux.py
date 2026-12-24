"""animaux : bibliothèque d'animaux 3D prêts à l'emploi (os + muscles + vraie peau, articulés).
  from moteur import *; from animaux import *
  g = Animal("girafe")                       # construit une fois, en dehors de plan()
  g.pose(t, couche="muscle", marche=1)       # à appeler à chaque image, voir pose()
Pièces de chaque animal : g.pieces(). Liste des animaux : sorted(FICHES)."""
from moteur import *
import numpy as np

# ---------------- petits outils ----------------
_M = {}
def _p4(P): return [(p[0], 0.0, p[1], p[2]) if len(p) == 3 else tuple(p) for p in P]      # (x, z, rayon) ou (x, y, z, rayon)
def _cat(a, b, c, d, t): return .5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
def courbe(P, sous=6):                                    # points lissés le long d'une chaîne : [(centre, rayon)]
    P = [(V(p[:3]), p[3]) for p in _p4(P)]; n = len(P); out = []
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for j in range(sous + (i == n - 2)): t = j / sous; k = t * t * (3 - 2 * t); out.append((_cat(a[0], b[0], c[0], d[0], t), b[1] + (c[1] - b[1]) * k))
    return out
def dos(Q, i, s=1):                                       # direction du dos à cet endroit (vers le haut pour un corps couché, vers l'arrière pour un corps debout)
    t = (Q[min(len(Q) - 1, i + 1)][0] - Q[max(0, i - 1)][0]).normalized(); return V((-t.z * s, 0, t.x * s)).normalized() if abs(t.y) < .9 else V((0, 0, 1))
def tube(P, sous=6, nu=20, ey=1.0, cotes=0, prof=0.0, k=1.0):      # tube fermé arrondi ; ey = largeur / hauteur ; cotes = faisceaux de muscle
    Q = courbe(P, sous); vs, fs = [], []; n = len(Q)
    for i, (c, r) in enumerate(Q):
        z = (Q[min(n - 1, i + 1)][0] - Q[max(0, i - 1)][0]).normalized(); x = V((0, 1, 0)) if abs(z.y) < .9 else V((1, 0, 0)); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
        for j in range(nu):
            b = 2 * pi * j / nu; w = r * k * (1 + (prof * (abs(C(b * cotes / 2 + .5 * S(i / n * 5))) ** .7 - .6) if cotes else 0)); vs.append(c + x * C(b) * w * ey + y * S(b) * w)
    for i in range(n - 1): fs += [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for j in range(nu)]
    for i, s in ((0, -1), (n - 1, 1)):                    # bouts ronds
        c, r = Q[i]; z = (Q[-1][0] - Q[-2][0] if s > 0 else Q[0][0] - Q[1][0]).normalized(); o = len(vs); vs.append(c + z * r * k * .55); b0 = i * nu; fs += [((b0 + j), (b0 + (j + 1) % nu), o)[::s] for j in range(nu)]
    return vs, fs
def lame(P, ep=.02):                                      # plaque épaisse à partir d'un contour (oreilles, nageoires, plumes)
    P = [V(p) for p in P]; n = len(P); c = sum(P, V()) / n; no_ = V()
    for i in range(n): no_ += (P[i] - c).cross(P[(i + 1) % n] - c)
    no_.normalize(); vs = [p + no_ * ep * .15 for p in P] + [p - no_ * ep * .15 for p in P] + [c + no_ * ep, c - no_ * ep]
    return vs, [(i, (i + 1) % n, 2 * n) for i in range(n)] + [(n + (i + 1) % n, n + i, 2 * n + 1) for i in range(n)] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
def lisse_(Q, n=5): m = len(Q); return [_cat(Q[max(0, i - 1)], Q[i], Q[i + 1], Q[min(m - 1, i + 2)], j / n) for i in range(m - 1) for j in range(n)] + [Q[-1]]
def lueur(c, f=3.0):                                     # matière qui brille (plaques du kaiju, lave, yeux)
    if ("lueur", c, f) not in _M: m = mat("lueur", c, rug=.4, bosse=0); p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (*c, 1); p.inputs["Emission Strength"].default_value = f; _M[("lueur", c, f)] = m
    return _M[("lueur", c, f)]
def plume(p, d, l, w, no_=(0, 1, 0)):                     # une plume plate, arrondie au bout
    p, d = V(p), V(d).normalized(); e = d.cross(V(no_)).normalized() * w; return lame([p - e * .35, p + d * l * .35 - e, p + d * l * .8 - e * .85, p + d * l, p + d * l * .8 + e * .85, p + d * l * .35 + e, p + e * .35], .012)
def bouge(L, R_, o): return [([R_ @ V(p) + o for p in v], f) for v, f in L]
def mc(nom, rug=.8, bosse=.25, ech=30, spec=.25, vor=False):      # matière qui lit la couleur peinte sur chaque point
    if nom not in _M: _M[nom] = mat(nom, (.5, .5, .5), None, ech, rug, bosse, spec=spec, vor=vor, motif=True)
    return _M[nom]
def uni(c, rug=.5, bosse=.15, spec=.5): return _M.setdefault((c, rug, bosse), mat("uni", c, tuple(x * .65 for x in c), 9, rug, bosse, spec=spec))
def fibre(P, m):                                         # muscle debout : les fibres montent ; muscle couché : elles vont de la tête à la queue
    P = _p4(P); d = V(P[-1][:3]) - V(P[0][:3]); return ({MUS: MUZ, CHAIR: CHAIZ}[m]) if abs(d.z) > max(abs(d.x), abs(d.y)) else m
def mel(a, b, k): k = min(1, max(0, k)); return tuple(x + (y - x) * k for x, y in zip(a, b))

# ---------------- robes ----------------
def robe(F, p, n):                                        # couleur de la peau au point p (normale n)
    c = F["couleur"]; m = F.get("motif"); q = V(p)
    if m == "girafe": d = noise.voronoi(q * 5.2)[0]; c = mel(F["couleur2"], c, (d[1] - d[0] - .10) * 9)
    elif m == "zebre": c = mel(c, F["couleur2"], .5 + 4 * S(q.x * 26 + q.z * 9 * S(q.x * 2) + 2.2 * noise.noise(q * 2.2)))
    elif m == "taches": d = noise.voronoi(q * F.get("grain", 9))[0][0]; c = mel(F["couleur2"], c, (d - .30) * 12)
    elif m == "plaques": c = mel(c, F["couleur2"], .5 + 9 * (noise.noise(q * 2.3 + V((3, 1, 0))) - .08))
    elif m == "bandes": c = mel(c, F["couleur2"], .5 + 4 * S(q.x * F.get("grain", 14) + 2.4 * noise.noise(q * 2.6)))
    else: c = mel(c, tuple(x * .72 for x in c), .5 + noise.noise(q * 3.1))
    if "dos" in F: c = mel(c, F["dos"], (n.z - .25 + .5 * noise.noise(q * 4)) * 2)
    if "ventre" in F: c = mel(c, F["ventre"], (-n.z - F.get("limite", .15)) * 3.5 if not F.get("ventre_x") else (n.x * .8 - n.z * .5 - .15) * 4)
    for x in F.get("zones", []): c = mel(c, x[3], (x[2] - (q - V((x[0][0], q.y * (1 - x[1]) + 0, x[0][1]))).length) * 14)      # ((x, z), côté, rayon, couleur)
    if "bouts" in F: c = mel(F["bouts"][1], c, (q.z - F["bouts"][0]) * 9)
    return c

# ---------------- l'animal ----------------
class Animal:
    def __init__(self, nom, taille=1.0, **modif):
        self.nom = nom; F = self.F = {**FICHES[nom], **modif}; self.r = vide(nom); self.taille = taille * F.get("taille", 1); self.O = {}; self.C = {}; self.par = {}; self._os = []
        ch = self.chaines = {"corps": F["corps"]}; b = [("corps", None)]
        if "cou" in F: ch["cou"] = F["cou"]; b.append(("cou", "corps"))
        for k in ("av", "ar"):
            if k in F:
                y, P = F[k]
                for s, l in ((-1, "g"), (1, "d")): ch[k + l] = [(p[0], s * (y + (p[3] if len(p) > 3 else 0)), p[1], p[2]) for p in P]; b.append((k + l, "corps"))
        for k, P in F.get("chaines", {}).items(): ch[k] = P; b.append((k, F.get("attache", {}).get(k, "corps")))
        if "queue" in F: c0, q0 = F["corps"][0], F["queue"][0]; ch["queue"] = [(q0[0] + (c0[0] - q0[0]) * .45, q0[1] + (c0[1] - q0[1]) * .3, q0[2])] + list(F["queue"][1:]); b.append(("queue", "corps"))
        self._squelette(b); self._corps(); self._membres(); self._tete(); self._peau()
        for f in F.get("extra", []): f(self)
        self._pret = {}
    def pieces(self): return sorted(self.O)

    # -- armature
    def _squelette(self, b):
        ar = bpy.data.armatures.new("arm"); self.A = bpy.data.objects.new("arm", ar); COL.objects.link(self.A); self.A.parent = self.r; bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = self.A; self.A.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); E = ar.edit_bones
        def pose_os(n, p, q, par, lie=False): e = E.new(n); e.head, e.tail = p, q; e.parent = par; e.inherit_scale = "NONE"; self._os.append(n); return e
        def chaines_(b):
            for k, att in b:
                P = [V(p[:3]) for p in _p4(self.chaines[k])]
                if att is None: par = None
                else: par = min((e for e in E if e.name.rstrip("0123456789") == att), key=lambda e: min(((e.head.lerp(e.tail, t) - P[0]).length for t in (0, .5, 1))))
                self.C[k] = []
                for i in range(len(P) - 1): par = pose_os(f"{k}{i}", P[i], P[i + 1], par); self.C[k].append(par.name)
        chaines_([x for x in b if x[1] != "tete"])
        T_ = self.F.get("tete")
        if T_:
            self.surs = T_.get("surs") or [T_.get("sur", "cou" if "cou" in self.chaines else "corps")]; self.nuques = []; self.RT = Euler((0, T_.get("pente", .3), 0)).to_matrix(); L = T_["R"] * 1.6 + T_["museau"][0]
            for i, su in enumerate(self.surs):
                q = str(i) if i else ""; nu_ = V(_p4(self.chaines[su])[-1][:3]); self.nuques.append(nu_); h = pose_os("tete" + q, nu_, nu_ + self.RT @ V((L, 0, 0)), E[self.C[su][-1]]); m = nu_ + self.RT @ V((T_["R"] * .7, 0, -T_["R"] * .45)); pose_os("mach" + q, m, m + self.RT @ V((L * .6, 0, 0)), h); self.C["tete" + q] = ["tete" + q]; self.C["mach" + q] = ["mach" + q]
            self.nuque = self.nuques[0]
        chaines_([x for x in b if x[1] == "tete"])
        seg = [(e.name, tuple(e.head), tuple(e.tail)) for e in E]; bpy.ops.object.mode_set(mode="OBJECT")
        ray = {f"{k}{i}": (p[3] + q[3]) / 2 for k, P in self.chaines.items() for i, (p, q) in enumerate(zip(_p4(P), _p4(P)[1:]))}
        for i in range(len(self.surs) if T_ else 0): q = str(i) if i else ""; ray["tete" + q] = T_["R"]; ray["mach" + q] = .001
        self.nb = [s[0] for s in seg]; self.sh = np.array([s[1] for s in seg]); self.st = np.array([s[2] for s in seg]); self.sr = np.array([max(.02, ray[s[0]]) for s in seg])
        for q in self.A.pose.bones: q.rotation_mode = "QUATERNION"
    def _poids(self, X, seuls=None):                       # poids lissés de chaque point sur les os les plus proches
        d = self.st - self.sh; k = np.clip(((X[:, None] - self.sh) * d).sum(2) / np.maximum(1e-9, (d * d).sum(1)), 0, 1); q = np.linalg.norm(X[:, None] - (self.sh + d * k[..., None]), axis=2) / self.sr; w = 1 / (q + .12) ** 5
        for j, n in enumerate(self.nb):
            if n.startswith("mach") or (seuls and n.rstrip("0123456789") not in seuls): w[:, j] = 0
        i = np.argsort(-w, 1)[:, :3]; w = np.take_along_axis(w, i, 1); return i, w / w.sum(1, keepdims=True)
    def _lie(self, o, piece, couche, os_=None, poids=None, seuls=None):
        o.parent = self.r; self.O.setdefault(piece, {}).setdefault(couche, []).append(o); g = o.modifiers.new("arm", "ARMATURE"); g.object = self.A; n = len(o.data.vertices)
        if os_: o.vertex_groups.new(name=os_).add(range(n), 1, "REPLACE"); return o
        if poids is None: X = np.empty(n * 3); o.data.vertices.foreach_get("co", X); poids = self._poids(X.reshape(-1, 3), seuls)
        G = {}
        for v, (I, W) in enumerate(zip(*poids)):
            for i, w in zip(I, W):
                if w > .02: G.setdefault(int(i), []).append((v, float(w)))
        for i, L in G.items():
            g = o.vertex_groups.new(name=self.nb[i])
            for v, w in L: g.add((v,), w, "REPLACE")
        return o
    def ajoute(self, piece, couche, L, m, os_=None, voxel=0, lisse=0, seuls=None):      # L = [(points, faces)] ; couche = os, muscle, peau ou commun
        return self._lie(joint(piece, L, m, None, voxel, lisse), piece, couche, os_, None, seuls)

    # -- tronc et cou
    def _corps(self):
        F = self.F; ey = F.get("large", .85); Q = courbe(F["corps"], 8); n = len(Q)
        self.ajoute("chair", "muscle", [tube(F["corps"], 8, 110, ey, F.get("faisceaux", 30), .085, .90)], fibre(F["corps"], CHAIR), seuls=["corps"])
        mou = F.get("sans_os"); L = []; dv = max(1, n // F.get("vertebres", 15)); r_ = max(r for _, r in Q)
        for i in range(0, n, dv): c, r = Q[i]; h = dos(Q, i); p = c + h * r * .90; e = .10 * r_ + .02; L += [ell(p, (e, e, e), nu=14, nv=10), fus(p, p + h * e * 1.9, [(0, e * .5), (1, e * .28)], 10), osl(p + V((0, -e * 2, 0)), p + V((0, e * 2, 0)), e * .28)]
        if not mou: self.ajoute("colonne", "os", L, OS, seuls=["corps"])
        a, b = F.get("cotes", (.38, .92)); nc = 0 if mou else F.get("nb_cotes", 9); L = []
        for j in range(nc):
            c, r = Q[min(n - 1, int((a + (b - a) * j / max(1, nc - 1)) * (n - 1)))]; fin = 2.25 - .5 * abs(j / max(1, nc - 1) - .6)
            iq = min(n - 1, int((a + (b - a) * j / max(1, nc - 1)) * (n - 1))); h = dos(Q, iq); av_ = V((h.z, 0, -h.x))
            for s in (-1, 1): L.append(chaine([c + h * C(g) * r * .95 - av_ * .10 * r * (g / fin) + V((0, s * S(g) * r * ey * .95, 0)) for g in (.12, .5, 1.0, 1.5, fin)], [.055 * r_ + .008] * 4 + [.03 * r_ + .005], 10, 5))
        if nc: self.ajoute("cotes", "os", L, OS, seuls=["corps"])
        for k in ("cou", "queue") + tuple(F.get("chaines", {})):
            if k not in self.chaines: continue
            P = self.chaines[k]; Q = courbe(P, 6); self.ajoute(k, "muscle", [tube(P, 6, 60, 1, 14, .11, .80)], fibre(P, MUS), seuls=[k])
            if mou or k in F.get("mous", ()): continue
            L = []; pas = 0; prec = None
            for iq, (c, r) in enumerate(Q):
                h = dos(Q, iq, -1 if k == "queue" else 1); e = r * .34 + .008; pas += (c - prec).length if prec else 9; prec = c
                if pas < e * 2.1: continue
                pas = 0; q = c + h * r * .74; L += [ell(q, (e, e * 1.05, e * .9), nu=14, nv=10), fus(q, q + h * e * 1.35, [(0, e * .45), (1, e * .22)], 8), osl(q + V((0, -e * 1.7, 0)), q + V((0, e * 1.7, 0)), e * .26)]
            self.ajoute(k, "os", L, OS, seuls=[k])

    # -- pattes
    def _membres(self):
        F = self.F
        for k in ("avg", "avd", "arg", "ard"):
            if k not in self.chaines: continue
            P = _p4(self.chaines[k]); B = self.C[k]; n = len(B); L = []; av = k[0:2] == "av"
            for i in range(n):
                p, q = V(P[i][:3]), V(P[i + 1][:3]); r = (P[i][3] + P[i + 1][3]) / 2; self.ajoute(k, "os", [osl(p, q, r * .40 + .008)], OS, B[i])
                if i < n - 1 or n < 3: self.ajoute(k, "muscle", faisceau(p.lerp(q, -.12), p.lerp(q, .96), max(P[i][3], r) * .78, 6), fibre([P[i], P[i + 1]], MUS), B[i])
                else: self.ajoute(k, "muscle", [chaine([p + V((x * r * .45, y * r * .45, 0)), p.lerp(q, .5) + V((x * r * .5, y * r * .5, 0)), q + V((x * r * .4, y * r * .4, 0))], [r * .10, r * .17, r * .10], 8) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))], TEND, B[i])
            s = -1 if k[2] == "g" else 1; c = V(P[0][:3]); r = P[0][3]
            self.ajoute(k, "os", [ell(c + V((-.1 * r, -s * r * .35, r * .45)), (r * .75, r * .20, r * .80), (0, -.35 if av else .5, 0))], OS, self._pres(c)); self._pied(k, V(P[-1][:3]), P[-1][3], B[-1], s)
    def _pres(self, p): return min(self.C["corps"], key=lambda b: ((self.sh[self.nb.index(b)] + self.st[self.nb.index(b)]) / 2 - np.array(p)).__abs__().sum())
    def _pied(self, k, p, r, b, s):
        F = self.F; t = F.get("pieds", "patte"); t = t if isinstance(t, str) else t[k[:2]]; p = V((p.x, p.y, 0 if F.get("sol", True) and p.z < .15 else p.z)); g = F.get("griffes", (.05, .035, .028)); G = uni(g, .4, .05); doigts = (-.6, 0, .6) if t != "patte" else (-.75, -.25, .25, .75)
        if t == "sabot": self.ajoute(k, "commun", [fus(p + V((.25 * r, y, r * 1.5)), p + V((.55 * r, y * 1.15, .01)), [(0, r * .78), (.6, r * .92), (1, r * 1.0)], 18) for y in (-.42 * r, .42 * r)], G, b)
        elif t == "sabot1": self.ajoute(k, "commun", [fus(p + V((.2 * r, 0, r * 1.7)), p + V((.5 * r, 0, .01)), [(0, r * .95), (.6, r * 1.2), (1, r * 1.32)], 20)], G, b)
        elif t == "colonne": self.ajoute(k, "commun", [ell(p + V((C(a) * r * .95, S(a) * r * .95, r * .16)), (r * .24, r * .24, r * .22)) for a in (-.9, -.3, .3, .9)], uni(F.get("ongles", (.30, .25, .19)), .5, .05), b)
        elif t in ("patte", "serre", "palme", "plat"):
            lo = {"patte": 1.5, "serre": 3.0, "palme": 3.0, "plat": 4.2}[t]; bo = [(C(a) * lo * r, S(a) * lo * r * (.8 if t != "plat" else .30), 0) for a in doigts]
            self.ajoute(k, "os", [osl(p + V((0, 0, r * .8)), p + V(q) * .82 + V((0, 0, r * .30)), r * .20, 1.4) for q in bo], OS, b); self.ajoute(k, "commun", [chaine([p + V(q) * .86 + V((0, 0, r * .42)), p + V(q) * 1.10 + V((0, 0, r * .42)), p + V(q) * 1.28 + V((0, 0, r * .06))], [r * .20, r * .15, r * .02], 10) for q in bo], G, b)
            c = F.get("couleur_pattes") or (F["bouts"][1] if "bouts" in F else F["couleur"]); m = uni(c, .6, .2)
            if t == "patte": self.ajoute(k, "peau", [ell(p + V((.45 * r, 0, r * .55)), (r * 1.45, r * 1.15, r * .62))] + [ell(p + V(q) * .92 + V((0, 0, r * .42)), (r * .48, r * .40, r * .42)) for q in bo], m, b, r * .16, 4)
            elif t == "plat": self.ajoute(k, "peau", [tube([(p.x - r, p.y, r * .7, r * .7), (p.x + 2 * r, p.y, r * .55, r * .62), (p.x + 4.4 * r, p.y, r * .4, r * .45)], 4, 14, 1.2)], m, b)
            else:
                self.ajoute(k, "peau", [chaine([p + V((0, 0, r * .7)), p + V(q) * .5 + V((0, 0, r * .5)), p + V(q) * .95 + V((0, 0, r * .35))], [r * .55, r * .42, r * .30], 10) for q in bo + [(-lo * r * .55, 0, 0)]], m, b)
                if t == "palme": self.ajoute(k, "peau", [lame([p + V((0, 0, r * .4))] + [p + V((C(a) * lo * r * w, S(a) * lo * r * .8 * w, r * .2)) for a, w in zip((-.6, -.3, 0, .3, .6), (.98, .84, 1, .84, .98))], r * .12)], m, b)

    # -- tête : crâne, mâchoire, yeux, oreilles, bec
    def _tete(self):
        T_ = self.F.get("tete")
        if not T_: return
        for i, nu_ in enumerate(self.nuques): self.nuque = nu_; self._une_tete(T_, str(i) if i else "")
        self.nuque = self.nuques[0]
    def _une_tete(self, T_, suf):
        R_, (l, m0, m1) = T_["R"], T_["museau"]; c = V((R_ * .62, 0, R_ * .15)); x1 = R_ * 1.1 + l; F = self.F; B = lambda L: bouge(L, self.RT, self.nuque); lg = T_.get("large", .9); zm = R_ * T_.get("hm", -.12); A_ = lambda p, co, L, m, b="tete", **k: self.ajoute(p, co, B(L), m, b + suf, **k)
        dents = T_.get("dents", 0); bec = T_.get("bec"); ox, oy, oz, or_ = T_["oeil"]; ox, oy, oz, or_ = ox * R_, oy * R_, oz * R_, or_ * R_
        A_("tete", "os", [ell(c, (R_ * .92, R_ * .80 * lg, R_ * .80)), osl((R_ * .1, -R_ * .72 * lg, -.1 * R_), (R_ * 1.3, -R_ * .60 * lg, -.12 * R_), R_ * .11), osl((R_ * .1, R_ * .72 * lg, -.1 * R_), (R_ * 1.3, R_ * .60 * lg, -.12 * R_), R_ * .11)] + ([] if bec else [fus((R_ * .8, 0, zm + .1 * R_), (x1, 0, zm), [(0, m0 * .92), (.5, (m0 + m1) * .40), (.92, m1 * .80), (1, m1 * .45)], 20)]), CHAIR if F.get("sans_os") else OS, voxel=R_ * .07, lisse=4)
        for s in (-1, 1):
            o = V((ox, s * oy, oz)); cp = V((R_ * .62, 0, R_ * .12)); q = o - cp; v = math.sqrt((q.x / 1.02) ** 2 + (q.y / (.95 * lg)) ** 2 + (q.z / .95) ** 2) / R_; o = cp + q * (.95 / v if v < .95 else 1); d = V((T_.get("regard", .40), s * .90, .10)).normalized(); A_("yeux", "commun", [ell(o - d * or_ * .15, (or_ * 1.12,) * 3)], BRUN); A_("yeux", "commun", [ell(o + d * or_ * .24, (or_ * .93,) * 3, nu=30, nv=20)], uni(T_["iris"], .1, .02, .9) if "iris" in T_ else IRIS); A_("yeux", "commun", [ell(o + d * or_ * .46, (or_ * .75,) * 3, nu=30, nv=20)], NOIR)
            A_("tete", "os", [ell(o + d * or_ * .10, (or_ * 1.42,) * 3, nu=30, nv=20)], NOIR); A_("tete", "os", [ell(o + (d + V((.10, 0, .55))).normalized() * or_ * 1.50, (or_ * .20,) * 3, nu=12, nv=8)], ECLAT)      # squelette : gros œil noir brillant
            u_ = d.cross(V((0, 0, 1))).normalized() * -s; A_("yeux", "commun", [ell(o + (d + u_ * a * .6 + V((0, 0, b * .8))).normalized() * or_ * 1.19, (or_ * g,) * 3, nu=12, nv=8) for a, b, g in ((.34, .42, .21), (-.34, -.30, .10))], ECLAT)
            if T_.get("mechant"): A_("tete", "peau", [ell(o + V((.10 * or_, -s * .10 * or_, or_ * .95)), (or_ * 1.9, or_ * .95, or_ * .55), (0, .38, s * -.25))], uni(T_.get("paupiere", mel(F["couleur"], (0, 0, 0), .35)), .7, .4))
            if not T_.get("sans_paupiere"): A_("tete", "peau", [ell(o + V((-.02 * R_, 0, or_ * .50)), (or_ * 1.28, or_ * .86, or_ * .72), (s * -.30, .12, 0))], uni(T_.get("paupiere", mel(F["couleur"], (0, 0, 0), .25)), .7, .2))
            A_("tete", "muscle", faisceau((R_ * .25, s * R_ * .74 * lg, R_ * .35), (R_ * .85, s * R_ * .60 * lg, -R_ * .55), R_ * .22, 5), MUZ)
            if not bec: A_("tete", "commun", [ell((x1 * .985 - .02 * R_, s * m1 * .42, zm + m1 * .42), (m1 * .16, m1 * .17, m1 * .15))], NOIR)
        if bec:
            bl, br, cb, bc = bec; mb = uni(bc, .35, .05, .6); q = [V((R_ * 1.15, 0, zm + .1 * R_)), V((R_ * 1.15 + bl * .5, 0, zm + .1 * R_ + cb * bl * .12)), V((R_ * 1.15 + bl, 0, zm + .1 * R_ - cb * bl * .35))]; A_("bec", "commun", [([V((p.x, p.y * .8, p.z if p.z > zm + .02 * R_ - cb * bl else p.z)) for p in v], f) for v, f in [chaine(q, [br, br * .62, br * .06], 18, 8)]], mb); q = [p + V((0, 0, -br * .75)) for p in q[:2]] + [V((R_ * 1.15 + bl * .86, 0, zm - br * .6 - cb * bl * .18))]; A_("bec", "commun", [chaine(q, [br * .62, br * .42, br * .05], 16, 8)], mb, "mach")
        else:
            yj = zm - m0 * .75; ln = x1 * .97; A_("mach", "os", [fus((R_ * .55, s * R_ * .52 * lg, yj + .1 * R_), (ln, s * m1 * .45, zm - m1 * .85), [(0, m0 * .24), (1, m1 * .30)]) for s in (-1, 1)] + [ell((ln - m1 * .3, 0, zm - m1 * .85), (m1 * .7, m1 * .62, m1 * .28))], OS, "mach", voxel=R_ * .06, lisse=3)
            zc = lambda x: yj + .05 * R_ + (zm - m1 * .80 - yj - .05 * R_) * min(1, max(0, (x - R_ * .45) / (ln * .985 - R_ * .45))); A_("mach", "peau", [([V((p.x, p.y * 1.42, zc(p.x) + (p.z - zc(p.x)) * .72)) for p in v], f) for v, f in [fus((R_ * .45, 0, yj + .05 * R_), (ln * .985, 0, zm - m1 * .80), [(0, m0 * .62), (.5, (m0 + m1) * .32), (.85, m1 * .62), (.96, m1 * .46), (1, m1 * .22)], 20)]], uni(T_.get("menton", F.get("ventre", F["couleur"])), .7, .2), "mach"); A_("langue", "commun", [ell((R_ * .7 + l * .5, 0, zm - m1 * .52), (l * .52 + R_ * .1, m1 * .42, m1 * .13))], LANGUE, "mach"); A_("tete", "commun", [fus((R_ * .6, 0, zm - m0 * .30), (x1 * .95, 0, zm - m1 * .40), [(0, m0 * .60), (1, m1 * .42)])], GUEULE)
            if dents:
                X = [R_ * 1.15 + (x1 * .95 - R_ * 1.15) * i / 7 for i in range(8)]; H = [(1.45 if i == 6 and dents > 1 else .8) * m1 * .42 * min(1, dents) for i in range(8)]; W = [m0 * .80 + (m1 * .62 - m0 * .80) * i / 7 for i in range(8)]
                for b, sg, dy in (("tete", -1, -.55), ("mach", 1, -.50)): A_("dents", "commun", [fus((x, s * w, zm + dy * m1), (x + .1 * h, s * w, zm + dy * m1 + sg * h), [(0, h * .30), (.5, h * .22), (1, h * .02)], 8) for s in (-1, 1) for x, h, w in zip(X, H, W)], DENT, b)
        if T_.get("truffe"): A_("tete", "peau", [ell((x1 + m1 * .02, 0, zm + m1 * .38), (m1 * .34, m1 * .50, m1 * .36))], NOIR)
        for ty, *z in T_.get("sus", []): _SUS[ty](self, A_, R_, z)

    # -- la vraie peau : une seule surface souple, puis poils ou plumes
    def _peau(self):
        F = self.F; ey = F.get("large", .85); L = [tube(F["corps"], 6, 32, ey)]; T_ = F.get("tete")
        for k, P in self.chaines.items():
            if k == "corps" or k in F.get("sans_peau", ()): continue
            L.append(tube(P, 5, 20, F.get("large_" + k, 1)))
        if T_:
            R_, (l, m0, m1) = T_["R"], T_["museau"]; zm = R_ * T_.get("hm", -.12); lg = T_.get("large", .9); q = [ell((R_ * .62, 0, R_ * .12), (R_ * 1.02, R_ * .95 * lg, R_ * .95))]
            if not T_.get("bec"): q.append(fus((R_ * .75, 0, zm + .12 * R_), (R_ * 1.1 + l, 0, zm + m1 * .10), [(0, m0 * 1.02), (.5, (m0 + m1) * .50), (.88, m1 * .98), (1, m1 * .62)], 20))
            for nu_ in self.nuques: L += bouge(q, self.RT, nu_)
        for f in F.get("volumes", []): L += f
        o = joint("peau", L, mc("peau_" + self.nom, F.get("rug", .75), F.get("relief", .25), F.get("grain_peau", 30), F.get("brillant", .25), F.get("ecailles", False)), None, F.get("voxel", .026), F.get("lisse", 7)); me = o.data; X = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", X); W = self._poids(X.reshape(-1, 3)); co = [robe(F, v.co, v.normal) for v in me.vertices]; at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", [y for c in co for y in (*c, 1)]); self._lie(o, "peau", "peau", None, W); self.peau = o
        if F.get("poil"):
            n, l, ep = F["poil"]; me.calc_loop_triangles(); T3 = me.loop_triangles; vs, fs, src = [], [], []; r = random.Random(5); arr = V(F.get("sens", (-1, 0, -.35))); fr = F.get("herisse", .28); coupe = F.get("poil_mini", 0)
            for t in r.choices(T3, [t.area for t in T3], k=n):
                a, b = r.random(), r.random()
                if a + b > 1: a, b = 1 - a, 1 - b
                A_, B_, C_ = (me.vertices[i].co for i in t.vertices); p = A_ + (B_ - A_) * a + (C_ - A_) * b
                if p.z < coupe: continue
                no_ = t.normal; d = no_ * fr + arr * (1 - fr) + V((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.2, .2))); d -= no_ * min(0, d.dot(no_) - .12); d.normalize(); h = l * r.uniform(.6, 1.25) * (.25 if p.x > F.get("court_x", 9) else 1) * (.45 if T_ and (p - self.nuque).length < T_["R"] * 2.2 and p.x > self.nuque.x and not F.get("poil_tete") else 1)
                if d.cross(no_).length < .05: d = (d + V((0, .2, .1))).normalized()
                e = d.cross(no_).normalized() * ep * r.uniform(.7, 1.5); i = len(vs); vs += [p - e - no_ * .006, p + e - no_ * .006, p + d * h * .6 + e * .7, p + d * h * .6 - e * .7, p + d * h - no_ * h * .12]; fs += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]; src += [t.vertices[0]] * 5
            q = obj("poils", vs, fs, mc("poil_" + self.nom, .8, 0, 30, .2)); at = q.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); k = [r.uniform(.78, 1.18) for _ in range(len(src) // 5)]; at.data.foreach_set("color", [y for j, s in enumerate(src) for y in (*(x * k[j // 5] for x in co[s]), 1)]); s = np.array(src); self._lie(q, "peau", "peau", None, (W[0][s], W[1][s]))

    # -- mise en scène
    def _tourne(self, b, rx=0, ry=0, rz=0, l=1, g=1):
        q = self.A.pose.bones[b]; B = q.bone.matrix_local.to_3x3(); M = (B.inverted() @ Euler((rx, ry, rz)).to_matrix() @ B); D_ = V((g, l, g)); q.matrix_basis = __import__("mathutils").Matrix([[M[i][j] * D_[j] for j in range(3)] for i in range(3)]).to_4x4()
    def pose(self, t=0, ou=(0, 0, 0), cap=0, couche="peau", couches=None, cache=(), marche=0.0, vitesse=7.0, gueule=.05, tete=(0, 0), cou=(0, 0), queue=(0, 0), nage=0.0, aile=0.0, respire=1.0, etire=None, plie=None, penche=(0, 0), plat=1.0):
        """couche : "os", "muscle" (muscles + os) ou "peau". couches : {"cou": "os"} pour une pièce à part. cache : pièces enlevées.
        gueule : ouverture. tete / cou / queue : (haut-bas, gauche-droite), + = vers le bas. nage : ondulation (poissons, serpents). aile : -1 à 1.
        etire : {"cou": (longueur, grosseur)} change la taille d'une chaîne, peau comprise ; (.01, .01) la fait disparaître. plie : {"trompe": (haut-bas, gauche-droite)}.
        ou : position au sol ; cap : direction ; penche : (roulis, tangage) ; plat : écrasement vertical."""
        etire = etire or {}; plie = plie or {}; k = self.taille; self.r.location = (ou[0], ou[1], ou[2] + .02 * k * abs(S(t * vitesse)) * marche); self.r.rotation_euler = (penche[0], penche[1], cap); self.r.scale = (k, k, k * plat)
        for p, L in self.O.items():
            c = (couches or {}).get(p, couche); vu = {"os": ("os", "commun"), "muscle": ("os", "muscle", "commun"), "peau": ("peau", "commun")}[c]
            for co, X in L.items():
                for o in X: CACHE(o, p in cache or co not in vu)
        for n, B in self.C.items():
            l, g = etire.get(n, (1, 1)); a, b = plie.get(n, (0, 0)); m = len(B)
            for i, x in enumerate(B):
                rx = ry = rz = 0
                if n == "corps": rz = nage * .22 * S(t * 5 - i * .9) if m > 2 else 0; g *= 1 + .012 * S(t * 2.4) * respire
                elif n == "cou": ry = cou[0] / m + .02 * S(t * 2 + i); rz = cou[1] / m
                elif n.rstrip("12345") == "tete": v = len(n) * 1.3 + ord(n[-1]); ry = tete[0] + .04 * S(t * 2.3 + v) * respire; rz = tete[1] + .03 * S(t * 1.7 + v) * respire
                elif n.rstrip("12345") == "mach": ry = gueule
                elif n == "queue": ry = queue[0] / m; rz = queue[1] / m + .16 * S(t * 3 - i * .8) * respire * (1 if not nage else 0) + nage * .34 * S(t * 5 - (i + 4) * .9)
                elif n[:2] in ("av", "ar") and len(n) == 3:
                    ph = t * vitesse + {"avg": 0, "ard": .4, "avd": pi, "arg": pi + .4}[n]
                    if i == 0: ry = .42 * S(ph) * marche
                    elif i == 1: ry = (.55 if n[1] == "v" else -.45) * max(0, C(ph)) * marche * (1 if m > 2 else .6)
                    elif i == 2: ry = (-.30 if n[1] == "v" else .55) * max(0, C(ph)) * marche
                elif n.startswith("aile"): s = -1 if n.endswith("g") else 1; rx = s * aile * (.9 if i == 0 else .35)
                else: ry = .10 * S(t * 2.2 - i * .7) * respire
                self._tourne(x, rx, ry + a / m, rz + b / m, l, g)
    def point(self, nom, k=1.0):                           # position dans le monde du bout d'un os, pour marque() ou pour viser avec la caméra : point("tete"), point("queue3")
        bpy.context.view_layer.update(); q = self.A.pose.bones[nom]; return self.A.matrix_world @ q.head.lerp(q.tail, k)

# ---------------- choses posées sur la tête ----------------
def _oreilles(an, A_, R_, z):                             # forme, longueur, largeur, écart vers l'arrière
    f, l, w, inc = z[:4]; l, w = l * R_, w * R_; c = an.F.get("oreille", an.F["couleur"]); m = uni(c, .8, .2); mi = uni(mel(c, (.75, .45, .38), .6), .7, .1)
    for s in (-1, 1):
        o = V((R_ * .28, s * R_ * .62, R_ * .72)); h = V((-inc, s * (.35 if f != "cote" else 1.6), .9)).normalized(); e = h.cross(V((1, 0, 0))).normalized(); e = e if f != "cote" else V((-1, 0, 0)); prof_ = {"pointe": (.55, 1.0, .72, .0), "ronde": (.7, 1.15, 1.0, .45), "longue": (.5, .85, .8, .1), "cote": (.5, 1.0, .7, .05)}[f]
        for k, ma, dec in ((1, m, 0), (.70, mi, .018 * (l + w) + .008)):
            G_, D_ = [], []
            for t, q in zip((0, .35, .7, .96), prof_): p = o + h * l * (t * k + (1 - k) * .3); G_.append(p - e * w * q * k); D_.append(p + e * w * q * k)
            A_("oreilles", "peau", [([v + V((dec, 0, 0)) for v in v_], f_) for v_, f_ in [lame(G_ + D_[::-1], .02 * l + .008)]], ma)
def _cornes(an, A_, R_, z):                               # points du côté droit (en rayons de tête), rayon, couleur
    P, r, c = z; [A_("cornes", "commun", [chaine([V((x, s * y, h)) * R_ for x, y, h in P], [r * R_ * (1 - .92 * i / (len(P) - 1)) for i in range(len(P))], 14, 8)], uni(c, .45, .3)) for s in (-1, 1)]
def _nez(an, A_, R_, z): P, r, c = z; A_("corne", "commun", [chaine([V((x, 0, h)) * R_ for x, h in P], [r * R_ * (1 - .95 * i / (len(P) - 1)) for i in range(len(P))], 18, 8)], uni(c, .5, .3))
def _defenses(an, A_, R_, z): _cornes(an, lambda p, co, L, m: A_("defenses", co, L, m), R_, z)
def _boules(an, A_, R_, z): h, r, c = z; [A_("cornes", "commun", [fus((R_ * .35, s * R_ * .35, R_ * .7), (R_ * .20, s * R_ * .42, R_ * (.8 + h)), [(0, r * R_), (.8, r * R_ * .8), (1, r * R_)]), ell((R_ * .18, s * R_ * .42, R_ * (.85 + h)), (r * R_ * 1.35,) * 3)], uni(c, .7, .2)) for s in (-1, 1)]
def _crete(an, A_, R_, z): n, l, c = z; A_("crete", "peau", [plume((R_ * (.9 - i * .22), 0, R_ * .85), (-.5 - i * .15, (i % 2 - .5) * .2, 1), l * R_, .16 * R_) for i in range(n)], uni(c, .6, .1))
def _collerette(an, A_, R_, z):                           # grand bouclier du tricératops, avec ses pointes
    h, w, c, cp = z; P = [V((.15 - .75 * max(0, C(a)) - .25, w * S(a), .15 + h * C(a))) * R_ for a in [-2.0 + 4.0 * i / 24 for i in range(25)]]; A_("collerette", "peau", [lame(P, .10 * R_)], uni(c, .6, .5)); A_("collerette", "os", [lame([p * .94 for p in P], .07 * R_)], OS)
    A_("collerette", "commun", [fus(p, p + (p - V((0, 0, .15 * R_))).normalized() * .24 * R_, [(0, .10 * R_), (1, .012 * R_)], 8) for p in P[1:-1:2]], uni(cp, .5, .2))
def _cretes(an, A_, R_, z):                               # deux crêtes de dilophosaure
    h, c = z
    for s in (-1, 1): P = [V((x, s * (.34 + .22 * k), .62 + h * k)) * R_ for x, k in ((-.15, .0), (-.25, .55), (.10, .95), (.65, 1.0), (1.15, .72), (1.55, .10))]; A_("cretes", "peau", [lame(lisse_(P), .05 * R_)], uni(c, .5, .2)); A_("cretes", "os", [lame(lisse_([p * .96 for p in P]), .04 * R_)], OS)
def _oreilles_elephant(an, A_, R_, z):
    k, c = z
    for s in (-1, 1): P = [V((.3 + (x - .3) * k, s * (.86 + (y - .8) * k), .3 + (h - .3) * k)) * R_ for x, y, h in ((.35, .80, .75), (-.25, 1.25, 1.05), (-.95, 1.45, .60), (-1.05, 1.45, -.25), (-.55, 1.25, -1.0), (.10, .95, -.75), (.40, .82, -.1))]; A_("oreilles", "peau", [lame(lisse_(P), .05 * R_)], uni(c, .85, .5))
def _yeux_plus(an, A_, R_, z):                            # yeux en plus (araignée)
    c, L = z; [(A_("yeux", "commun", [ell((x * R_, s * y * R_, h * R_), (r * R_,) * 3)], lueur(c, 1.2)), A_("yeux", "commun", [ell(((x + r * .75) * R_, s * (y + r * .3) * R_, (h + r * .1) * R_), (r * .5 * R_,) * 3)], NOIR)) for s in (-1, 1) for x, y, h, r in L]
_SUS = {"collerette": _collerette, "cretes": _cretes, "elephant": _oreilles_elephant, "yeux": _yeux_plus, "oreilles": _oreilles, "cornes": _cornes, "corne": _nez, "defenses": _defenses, "boules": _boules, "crete": _crete}

# ---------------- pièces en plus ----------------
def criniere(l, n, c, debut=0, fin=1.0, collier=False):   # crinière de cheval (sur la nuque) ou de lion (tout autour)
    def f(a):
        Q = courbe(a.F["cou"], 14); r = random.Random(8); L = []
        for _ in range(n):
            p, q = r.choice(Q[int(debut * len(Q)):max(1, int(fin * len(Q)))]); b = r.uniform(-pi, pi) if collier else r.uniform(-.18, .18); d = V((-.25, S(b), C(b))); o = p + d * q * .92; w = V((-.7, S(b) * .9 + r.uniform(-.3, .3), C(b) * .7 - .35 + r.uniform(-.3, .3))).normalized() if collier else V((-.5, r.uniform(-.25, .25), 1)).normalized(); L.append(chaine([o, o + w * l * .5, o + w * l * r.uniform(.8, 1.2) + V((0, 0, -l * .30 if collier else 0))], [.013, .011, .002], 5, 3) if collier or l < .15 else (lambda c_: chaine([o, o + V((-.10 * l, c_ * l * .30, l * .16)), o + V((-.16 * l, c_ * l * .55, -l * .35)), o + V((-.20 * l, c_ * l * .55, -l * r.uniform(.8, 1.15)))], [.016, .017, .013, .003], 5, 3))(r.choice((-1, -1, -.7, .8))))
        a.ajoute("criniere", "peau", L, uni(c, .85, .2), seuls=["cou", "corps"])
    return f
def toupet(l, n, c):                                      # touffe au bout de la queue
    def f(a):
        P = _p4(a.F["queue"]); p = V(P[-1][:3]); d = (p - V(P[-2][:3])).normalized(); r = random.Random(3); a.ajoute("queue", "peau", [chaine([p - d * .04, p + (d + V((r.uniform(-.3, .3), r.uniform(-.3, .3), 0))) * l * .5, p + (d + V((r.uniform(-.25, .25), r.uniform(-.25, .25), -.2))) * l * r.uniform(.8, 1.1)], [.012, .013, .002], 5, 3) for _ in range(n)], uni(c, .85, .2), a.C["queue"][-1])
    return f
def nageoire(piece, P, c, os_=None, ep=.03, miroir=False, chaine_=None, rayons=5):      # contour 3D ; miroir = une de chaque côté
    def f(a):
        for s in ((-1, 1) if miroir else (1,)):
            Q = [V((x, y * s, z)) for x, y, z in P]; b = (os_ or min(a.nb, key=lambda n: np.linalg.norm((a.sh[a.nb.index(n)] + a.st[a.nb.index(n)]) / 2 - np.array(Q[0]))))
            a.ajoute(piece, "peau", [lame(lisse_(Q), ep)], uni(c, .45, .1), b); k = len(Q); A0, B0 = Q[0], Q[-1]; a.ajoute(piece, "os", [chaine([A0.lerp(B0, (i + .5) / rayons), Q[1 + round(i * (k - 3) / max(1, rayons - 1))] * .94 + A0.lerp(B0, (i + .5) / rayons) * .06], [ep * .55, ep * .16], 8, 5) for i in range(rayons)], OS, b); a.ajoute(piece, "muscle", [lame([A0.lerp(q, .55) if q is not A0 else q for q in Q], ep * .9)], MUS, b)
    return f
def ailes(P, l, c, c2=None, n=16, w=.05, d0=(-.55, 0, -.85), d1=(-.95, 0, -.30)):      # P = épaule, coude, poignet, main du côté droit (x, y, z, r) ; plumes en 2 rangs
    def f(a):
        for s, k in ((-1, "aileg"), (1, "ailed")):
            Q = courbe([(x, y * s, z, r) for x, y, z, r in P], 8); B = a.C[k]
            for rang, (lo, co, dy) in enumerate(((1, c, 0), (.55, c2 or mel(c, (1, 1, 1), .12), .018))):
                for i in range(n):
                    u = i / (n - 1); p, r = Q[int(u * (len(Q) - 1))]; d = V(d0).lerp(V(d1), u); d.y = d.y * s + .02 * s; a.ajoute(k, "peau", [plume(p + V((0, dy * s, 0)), d, l * lo * (.75 + .45 * S(pi * min(1, u + .25))), w, (0, 1, .25))], uni(co, .7, .15), B[min(len(B) - 1, int(u * len(B)))])
    return f
def eventail(p, l, n, c, ouv=.5, w=.06, haut=0.0):        # queue d'oiseau
    def f(a): a.ajoute("queue_plumes", "peau", [plume(p, (-1, S((i / (n - 1) - .5) * 2 * ouv), haut - .02 * abs(i - n / 2)), l * (1 - .12 * abs(i / (n - 1) - .5)), w, (0, 0, 1)) for i in range(n)], uni(c, .7, .15), (a.C.get("queue") or a.C["corps"][:1])[-1])
    return f
def bosses(L, c):                                         # bosses de chameau : (x, z, rx, rz) ; graisse jaune sous la peau
    def f(a):
        for i, (x, z, rx, rz) in enumerate(L): a.ajoute("bosses", "muscle", [cotele((x, 0, z), (rx * .9, rx * .62, rz * .92), 16, .05, 60, 24)], uni((.90, .66, .25), .35, .3), a._pres(V((x, 0, z))))
    return f
def piquants(n, l, r, c, c2, zmin):                       # hérisson
    def f(a):
        me = a.peau.data; g = random.Random(6); T3 = [t for t in me.loop_triangles if t.normal.z > -.15 and t.center.z > zmin and t.center.x < a.nuque.x + .02]; L, L2 = [], []
        for t in g.choices(T3, [t.area for t in T3], k=n): p = V(t.center); d = (t.normal * .8 + V((-.55, g.uniform(-.3, .3), g.uniform(-.1, .4)))).normalized(); q = p + d * l * g.uniform(.75, 1.15); L.append(fus(p, p.lerp(q, .72), [(0, r), (1, r * .75)], 6)); L2.append(fus(p.lerp(q, .70), q, [(0, r * .77), (1, r * .05)], 6))
        a.ajoute("piquants", "peau", L, uni(c, .5, .1), seuls=["corps", "cou"]); a.ajoute("piquants", "peau", L2, uni(c2, .5, .1), seuls=["corps", "cou"])
    return f
def crocodile_dos(c):
    def f(a):
        Q = courbe(a.F["corps"], 8) ; T_ = courbe(a.F["queue"], 6); L = [fus(p + V((0, y, r * .82)), p + V((-.035, y * 1.1, r * .82 + h)), [(0, .036), (1, .004)], 6) for p, r in Q for y, h in ((-.13, .07), (0, .06), (.13, .07))]; a.ajoute("ecailles", "peau", L, uni(c, .6, .3), seuls=["corps"]); a.ajoute("ecailles", "peau", [fus(p + V((0, y, r * .8)), p + V((-.05, y, r * .8 + .09)), [(0, .035), (1, .004)], 6) for p, r in T_ for y in ((-.04, .04) if r > .07 else (0,))], uni(c, .6, .3), seuls=["queue"])
    return f
def coquille(p, r, tours, c, c2):                         # escargot
    def f(a):
        P, Ra = [], []
        for i in range(46): u = i / 45; g = u * tours * 2 * pi; k = r * math.exp(-1.9 * (1 - u)) ; P.append(V((p[0] + C(g + 2.6) * k, .30 * r * (1 - u) * -1, p[1] + S(g + 2.6) * k))); Ra.append(max(.012, k * .52))
        o = a.ajoute("coquille", "commun", [chaine(P, Ra, 28, 4)], mc("coquille", .28, .25, 12, .7), a.C["corps"][min(1, len(a.C["corps"]) - 1)]); at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); nr = len(o.data.vertices) // 28
        for v in range(len(o.data.vertices)): j, i = divmod(v, 28); b = .5 + .5 * S(i / 28 * 2 * pi * 3); at.data[v].color = (*(x * (.86 + .14 * S(j * 1.7)) for x in mel(c, c2, (b - .35) * 3)), 1)
    return f
def ventouses(n):
    def f(a):
        for k in a.C:
            if k.startswith("bras"): Q = courbe(a.chaines[k], 8); a.ajoute(k, "peau", [ell(p + V((0, 0, -r * .85)) + V((0, 1, 0)).cross((Q[min(len(Q) - 1, i + 1)][0] - Q[i - 1][0])).normalized() * 0, (r * .34, r * .34, r * .22), nu=10, nv=8) for i, (p, r) in enumerate(Q) if i and i % 2 == 0], uni((.92, .66, .62), .4, .05), seuls=[k])
    return f
def membrane(c, e=1.0):                                          # ailes de chauve-souris : doigts longs + peau tendue
    def f(a):
        for s, k in ((-1, "aileg"), (1, "ailed")):
            P = [V((x, y * s, z)) for x, y, z, r in a.F["chaines"]["ailed"]]; m = P[2]; D = [m + V((x, y * s, z)) * e for x, y, z in ((.10, .75, .20), (-.22, .72, -.12), (-.45, .48, -.36), (-.50, .18, -.48))]; co = P[0] + V((-.62, .03 * s, -.42)) * e; B = a.C[k][-1]
            a.ajoute(k, "os", [chaine([m, m.lerp(d, .5) + V((0, 0, .03)), d], [.020 * e, .013 * e, .006 * e], 8, 6) for d in D], OS, B); a.ajoute(k, "peau", [chaine([m, m.lerp(d, .5) + V((0, 0, .03)), d], [.026 * e, .019 * e, .008 * e], 8, 6) for d in D], uni(mel(c, (0, 0, 0), .3), .6, .1), B)
            def toile(A0, B0, C0, cr=.12, n=8):
                vs = [];
                for i in range(n + 1):
                    u = i / n; e = B0.lerp(C0, u) + (A0 - (B0 + C0) / 2) * cr * S(pi * u)
                    for j in range(n + 1): vs.append(A0.lerp(e, j / n) + V((0, .015 * s, .02 * S(pi * u) * S(pi * j / n))))
                return vs, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]
            a.ajoute(k, "peau", [toile(m, D[i], D[i + 1]) for i in range(3)], uni(c, .55, .2), B); a.ajoute(k, "peau", [toile(m, D[3], co), toile(m, co, P[0], .02), toile(P[1], P[0], m, .02)], uni(c, .55, .2), seuls=[k, "corps"])
    return f

# ---------------- pièces de dinosaures et de monstres ----------------
def _suite(a, L, sous=8):                                 # points du dos, de la queue vers le cou : (centre, rayon, direction du dos, tangente, chaîne)
    out = []
    for k in L:
        Q = courbe(a.chaines[k], sous); g = -1 if k == "queue" else 1; T = [(c, r_, dos(Q, i, g), k) for i, (c, r_) in enumerate(Q)]; out += T[::-1] if k == "queue" else T
    return out
def plaques(L, n, h, w, c, brille=None, debut=.05, fin=.95, y=.05, forme=0, os_c=None):      # plaques du stégosaure (forme 0) ou en flammes (forme 1), en deux rangs
    def f(a):
        Q = _suite(a, L); m = len(Q)
        for i in range(n):
            u = i / max(1, n - 1); p, r_, d, k = Q[int((debut + (fin - debut) * u) * (m - 1))]; t = V((d.z, 0, -d.x)); e = .22 + .78 * S(pi * min(1, max(0, u * .92 + .04))) ** 1.2; H, W = h * e, w * e; b = p + d * r_ * .82; q = V((0, y * (1 if i % 2 else -1), 0))
            C_ = [(-.5, 0), (-.62, .38), (-.30, .78), (0, 1), (.34, .74), (.58, .34), (.5, 0)] if not forme else [(-.5, 0), (-.80, .42), (-.52, .50), (-.62, .80), (-.30, .74), (-.18, 1.05), (.10, .72), (.34, .62), (.30, .42), (.52, .26), (.5, 0)]
            P = [b + q * (1 + z) + t * x * W + d * z * H for x, z in C_]; G = [b + q * (1 + z) + t * x * W * 1.10 + d * z * H * 1.07 for x, z in C_]
            a.ajoute("plaques", "peau", [lame(P if forme else lisse_(P, 3), .035 * H + .012)], uni(c, .55, .6), seuls=[k]); a.ajoute("plaques", "os", [lame([b + (x - b) * .92 for x in P], .03 * H + .008)], OS, seuls=[k])
            if brille: a.ajoute("lueur", "commun", [lame(G, .012)], lueur(brille, 3.2), seuls=[k])
    return f
def voile(L, h, c, c2, debut=.05, fin=.95, n=60):         # voile du spinosaure : peau tendue sur de longues épines
    def f(a):
        Q = _suite(a, L, 14); m = len(Q); B = [Q[int((debut + (fin - debut) * i / n) * (m - 1))] for i in range(n + 1)]; H = [h * S(pi * (.03 + .94 * i / n)) ** .75 * (1 + .035 * C(i * pi / 2)) for i in range(n + 1)]
        for s in (-1, 1):
            vs, fs = [], []
            for (p, r_, d, k), e in zip(B, H): vs += [p + d * (r_ * .75 + e * j / 6) + V((0, s * .035 * (1 - j / 6) + s * .004, 0)) for j in range(7)]
            fs = [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7)[::s] for i in range(n) for j in range(6)]; o = a.ajoute("voile", "peau", [(vs, fs)], mc("voile", .55, .3, 26, .4), seuls=list(L)); at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            for v in range(len(vs)): i, j = divmod(v, 7); at.data[v].color = (*mel(c, c2, j / 6 * 1.1 - .1 + .35 * S(i * .55)), 1)
        a.ajoute("voile", "os", [chaine([p + d * r_ * .7, p + d * (r_ * .7 + e * .5), p + d * (r_ * .7 + e)], [.026, .018, .007], 8, 5) for (p, r_, d, k), e in list(zip(B, H))[::4]], OS, seuls=list(L))
    return f
def pointes(L, n, l, r, c, angles=(0,), debut=0, fin=1.0, arr=.35, piece="pointes"):      # rangées de pointes ; angles = 0 sur le dos, 1.57 sur les côtés
    def f(a):
        Q = _suite(a, L); m = len(Q); G = {}
        for i in range(n):
            u = i / max(1, n - 1); p, r_, d, k = Q[int((debut + (fin - debut) * u) * (m - 1))]; t = V((d.z, 0, -d.x)); e = .45 + .55 * S(pi * (.1 + .8 * u))
            for g in angles:
                for s in ((1,) if g == 0 else (-1, 1)): x = d * C(g) + V((0, s * S(g), 0)); b = p + x * r_ * .82; G.setdefault(k, []).append(fus(b, b + (x - t * arr).normalized() * (l * e + r_ * .1), [(0, r * e), (.5, r * e * .62), (1, r * .05)], 9))
        for k, X in G.items(): a.ajoute(piece, "commun", X, uni(c, .5, .3), seuls=[k])
    return f
def massue(r, c):                                         # queue-marteau de l'ankylosaure
    def f(a): P = _p4(a.F["queue"]); p = V(P[-1][:3]); a.ajoute("massue", "commun", [ell(p + V((-r * .5, s * r * .55, 0)), (r, r * .75, r * .62)) for s in (-1, 1)] + [ell(p + V((-r * 1.2, 0, 0)), (r * .7, r * .65, r * .5))], uni(c, .6, .7), a.C["queue"][-1], r * .10, 5)
    return f
def longues_griffes(l, r, c, chaine_="av", courbe_=-.25, ec=.045):      # faux du thérizinosaure
    def f(a):
        for s in "gd": k = chaine_ + s; P = _p4(a.chaines[k]); p = V(P[-1][:3]); a.ajoute("griffes", "commun", [chaine([p + V((0, y, 0)), p + V((l * .5, y * 1.6, l * .04)), p + V((l, y * 1.9, courbe_ * l))], [r, r * .75, r * .06], 10, 6) for y in (-ec, 0, ec)], uni(c, .35, .15), a.C[k][-1])
    return f
def gueule_ronde(c):                                      # bouche du ver géant : gouffre noir et anneaux de dents
    def f(a):
        Q = courbe(a.F["corps"], 8); p, r_ = Q[-1]; d = (p - Q[-3][0]).normalized(); u = d.cross(V((0, 1, 0))).normalized(); w = V((0, 1, 0)); b = a.C["corps"][-1]; B = lambda g: u * C(g) + w * S(g)
        for co, m_ in (("peau", uni(c, .85, .8)), ("muscle", CHAIR)): a.ajoute("gueule", co, [chaine([p - d * r_ * .5, p, p + d * r_ * .3, p + d * r_ * .52], [r_ * .98, r_ * 1.0, r_ * 1.0, r_ * .95], 40, 4)], m_, b)
        a.ajoute("gueule", "commun", [tube([(*(p + d * r_ * z), r_ * k) for z, k in ((.20, .5), (.50, .84))], 5, 40)], GUEULE, b); a.ajoute("gueule", "peau", [chaine([p + d * r_ * .50 + B(2 * pi * i / 20) * r_ * .92 for i in range(21)], [r_ * .20] * 21, 12, 3)], uni(c, .6, .6), b)
        for z, k, l, n in ((.62, .86, .55, 22), (.74, .60, .40, 16), (.80, .36, .28, 11)): a.ajoute("dents", "commun", [chaine([p + d * r_ * z + B(g) * r_ * k, p + d * r_ * (z + l * .6) + B(g) * r_ * k * .92, p + d * r_ * (z + l) + B(g) * r_ * k * .55], [r_ * .075, r_ * .05, r_ * .004], 8, 4) for g in (2 * pi * (i + z) / n for i in range(n))], DENT, b)
    return f
def anneaux(c, n=22):                                     # plis du ver
    def f(a): Q = courbe(a.F["corps"], 8); m = len(Q); a.ajoute("anneaux", "peau", [chaine([p + (dos(Q, i) * C(g) + V((0, S(g), 0))) * r_ * .97 for g in [2 * pi * j / 18 for j in range(19)]], [r_ * .11] * 19, 8, 2) for i, (p, r_) in enumerate(Q) if i % max(1, m // n) == 0 and i < m - 2], uni(c, .85, .8), seuls=["corps"])
    return f

# ---------------- décors : decor("ville"), à appeler une seule fois, en dehors de plan() ----------------
def _teint(m, c, c2=None):
    p = m.node_tree.nodes["Principled BSDF"]
    for n in m.node_tree.nodes:
        if n.type == "VALTORGB": n.color_ramp.elements[0].color = (*c, 1); n.color_ramp.elements[1].color = (*(c2 or c), 1)
def _ciel(haut, bas, force=.85, nuage=(.97, .97, .98)):
    N = sc.world.node_tree.nodes; r1.color_ramp.elements[0].color = (*bas, 1); r1.color_ramp.elements[1].color = (*haut, 1); mx.inputs[7].default_value = (*nuage, 1); N["Background"].inputs[1].default_value = force
def _soleil(c, f): su.color = c; su.energy = f
def _bord(c): next(n for n in TERRE.node_tree.nodes if n.type == "MIX").inputs[7].default_value = (*c, 1)
def _retire(*q):                                          # "herbe", "arbres", "collines"
    noms = {"herbe": ("herbe",), "arbres": ("tr", "houppe", "feuilles"), "collines": ("col",)}
    for o in COL.objects:
        d = o.data.name if o.data else ""
        if o.type == "MESH" and any(d.split(".")[0].rstrip("0123456789") == x for k in q for x in noms[k]) and not o.parent: CACHE(o, True)
def decor(nom):
    """foret (par défaut), jurassique, volcan, ville (plein jour), ville_nuit, mer, neige, desert"""
    g = random.Random(11)
    if nom == "jurassique":
        _ciel((.16, .34, .50), (.86, .74, .50)); _soleil((1, .86, .62), 4.8); _retire("arbres"); m = uni((.055, .20, .03), .7, .2); t = uni((.16, .09, .045), .9, .9)
        for x, y, e in ((-3.4, 7, 1.0), (3.0, 8, 1.15), (6.2, 11, 1.4), (-7, 12, 1.5), (.2, 14, 1.3), (-12, 18, 1.8), (11, 18, 1.8), (4, 20, 1.7), (-4, 21, 1.7)):
            h = 3.4 * e; z = V((x + .3 * e, y, h)); joint("palmier", [chaine([V((x, y, -.2)), V((x + .10 * e, y, h * .5)), z], [.17 * e, .13 * e, .10 * e], 12, 8)], t); L = []
            for i in range(15):
                a = 2 * pi * i / 15 + g.random() * .3; d = V((C(a), S(a), 0)); P = [z + d * q * 1.7 * e + V((0, 0, (.75 * S(q * 2.6) - .75 * q * q) * e)) for q in (0, .2, .4, .6, .8, 1)]; L.append(chaine(P, [.03 * e, .025 * e, .02 * e, .015 * e, .01 * e, .004 * e], 5, 3))
                for p, q in zip(P[1:], P): w = (p - q).normalized(); v = w.cross(V((0, 0, 1))).normalized(); L += [plume(q.lerp(p, k), v * s + w * .55 + V((0, 0, -.35)), .42 * e, .045 * e, (0, 0, 1)) for k in (0, .33, .66) for s in (-1, 1)]
            joint("palmes", L, m)
        _montagne(((-9, 40, 11, 13, False), (14, 48, 15, 11, False)), (.13, .16, .12))
    elif nom == "volcan":
        _ciel((.05, .02, .03), (.75, .20, .05), .75, (.16, .07, .06)); _soleil((1, .55, .30), 4.2); _teint(TERRE, (.075, .055, .05), (.03, .024, .024)); _bord((.045, .032, .03)); _retire("herbe", "arbres"); _teint(COLL, (.05, .035, .035), (.03, .02, .022)); _montagne(((-3, 34, 15, 15, True), (17, 44, 14, 10, True)), (.055, .040, .040)); L = []
        for x, y, l in ((-4, 5.5, 5), (3, 7, 6), (-1, 10, 9), (7, 13, 8)): L.append(chaine([V((x + l * (i / 5 - .5), y + .8 * S(i * 1.9 + x), .06)) for i in range(6)], [.05, .20, .14, .24, .16, .04], 8, 6))
        joint("lave", L, lueur((1.0, .20, .015), 5))
    elif nom in ("ville", "ville_nuit"):
        nuit = nom == "ville_nuit"; _retire("herbe", "arbres", "collines")
        if nuit: _ciel((.05, .09, .22), (.85, .42, .22), .8, (.55, .32, .30)); _soleil((1, .72, .50), 4.2); _teint(TERRE, (.085, .085, .09), (.055, .055, .06)); _bord((.12, .12, .125))
        else: _ciel((.055, .21, .58), (.50, .70, .90), .85); _soleil((1, .92, .78), 4.8); _teint(TERRE, (.60, .35, .145), (.48, .265, .10)); _bord((.55, .315, .125)); _rides()
        V_ = lueur((1.0, .66, .28), 1.8) if nuit else uni((.16, .34, .50), .12, 0, .9)
        for i in range(46):
            rang = i % 4; x = -15 + 30 * ((i // 4) + g.uniform(.1, .7)) / 11.5; y = (5.5, 9, 14, 20)[rang] + g.uniform(-.5, .5); w, p, h = g.uniform(.8, 1.3) * (1 + rang * .25), g.uniform(.8, 1.2) * (1 + rang * .25), g.uniform(1.4, 3.0) * (1 + rang * .65); c = g.choice(((.20, .19, .20), (.26, .20, .17), (.13, .16, .20), (.30, .28, .25)) if nuit else ((.58, .42, .27), (.52, .27, .17), (.62, .52, .38), (.36, .40, .44))); B = lambda x, y, z, a, b, c_: ([V((x + a * u, y + b * v, z + c_ * k)) for k in (0, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
            o = joint("immeuble", [B(x, y, -.1, w, p, h), B(x + w * .2, y, h - .1, w * .45, p * .45, .22)], uni(c, .7, .1)); o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons)); L, L2 = [], []; nx = max(3, int(w * 5))
            for b in range(int(h / .24) - 1):
                for a in range(nx): (L if g.random() < .55 else L2).append(([V((x - w + 2 * w * (a + u) / nx, y - p - .012, .18 + b * .24 + v)) for u, v in ((.22, 0), (.78, 0), (.78, .14), (.22, .14))], [(0, 1, 2, 3)]))
            joint("fenetres", L, V_); joint("vitres", L2, uni((.03, .045, .07) if nuit else (.09, .20, .31), .15, 0, .9))
        for i in range(12):
            x = -6.6 + 1.2 * i; c = g.choice(((.55, .05, .04), (.75, .60, .08), (.10, .22, .48), (.62, .62, .62))); joint("voiture", [ell((x, 2.6, .10), (.21, .095, .055)), ell((x - .02, 2.6, .155), (.115, .080, .055))], uni(c, .25, 0, .8)); joint("roue", [ell((x + a, 2.6 + b, .05), (.042, .02, .042)) for a in (-.12, .12) for b in (-.085, .085)], NOIR)
        joint("ligne", [([V((-9 + i * .9 + a, 1.75 + b, .035)) for a, b in ((0, 0), (.5, 0), (.5, .06), (0, .06))], [(0, 1, 2, 3)]) for i in range(20)], uni((.80, .78, .70), .7, 0))
    elif nom == "mer":
        _ciel((.05, .32, .50), (.010, .085, .17), .95, (.10, .42, .55)); _soleil((.60, .90, 1), 3.8); _teint(TERRE, (.32, .33, .24), (.20, .24, .20)); _bord((.10, .17, .16)); _retire("herbe", "arbres"); _teint(COLL, (.018, .095, .15), (.012, .07, .12)); L = []
        for _ in range(60): x, y = g.uniform(-8, 8), g.uniform(3.0, 11); h = g.uniform(.6, 2.2); L.append(chaine([V((x + .10 * S(k * 2 + x), y, h * k / 4)) for k in range(5)], [.035, .05, .045, .03, .004], 6, 4))
        joint("algues", L, uni((.03, .17, .07), .5, .2)); Co = ((.80, .16, .12), (.85, .42, .10), (.62, .14, .42))
        for i in range(16): x, y = g.uniform(-7, 7), g.uniform(2.6, 7); joint("corail", [chaine([V((x, y, 0)), V((x + .12 * C(a), y + .08 * S(a), .22)), V((x + .32 * C(a), y + .2 * S(a), g.uniform(.35, .7)))], [.06, .045, .025], 8, 4) for a in [2 * pi * k / 7 for k in range(7)]], uni(Co[i % 3], .6, .4))
        joint("bulles", [ell((g.uniform(-3, 3), g.uniform(-.8, 5), g.uniform(.2, 3.6)), (e,) * 3, nu=10, nv=8) for e in [g.uniform(.008, .028) for _ in range(90)]], uni((.65, .88, .95), .05, 0, 1))
    elif nom == "neige":
        _ciel((.20, .36, .58), (.80, .86, .92)); _soleil((1, .95, .90), 3.6); _teint(TERRE, (.74, .78, .84), (.62, .68, .78)); _bord((.76, .80, .86)); _retire("herbe"); _teint(COLL, (.72, .77, .84), (.58, .65, .76)); _teint(FEUIL, (.10, .17, .13), (.62, .68, .74)); joint("flocons", [ell((g.uniform(-3, 3), g.uniform(-2, 6), g.uniform(.1, 4)), (e,) * 3, nu=6, nv=5) for e in [g.uniform(.007, .018) for _ in range(260)]], ECLAT)
    elif nom == "desert":
        _ciel((.09, .28, .60), (.90, .78, .58)); _soleil((1, .88, .66), 5.0); _teint(TERRE, (.66, .40, .17), (.54, .30, .12)); _bord((.62, .37, .15)); _retire("herbe", "arbres"); _teint(COLL, (.62, .36, .15), (.50, .27, .10)); _rides()
def _rides():                                            # vagues de sable, comme la vidéo de référence
    p = TERRE.node_tree.nodes["Principled BSDF"]; N, L = TERRE.node_tree.nodes, TERRE.node_tree.links; b0 = p.inputs["Normal"].links[0].from_node; q = N.new("ShaderNodeNewGeometry"); w_ = N.new("ShaderNodeTexWave"); w_.bands_direction = "Y"; w_.inputs["Scale"].default_value = 1.1; w_.inputs["Distortion"].default_value = 3.0; w_.inputs["Detail"].default_value = 1.5; w_.inputs["Detail Scale"].default_value = .6
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .55; b.inputs["Distance"].default_value = .10; L.new(q.outputs["Position"], w_.inputs["Vector"]); L.new(w_.outputs[1], b.inputs["Height"]); L.new(b0.outputs[0], b.inputs["Normal"]); L.new(b.outputs[0], p.inputs["Normal"])
def _montagne(L, c):
    for x, y, r, h, feu in L:
        vs, fs = [], []; n, k = 72, 20
        for j in range(k + 1):
            for i in range(n): a, q = 2 * pi * i / n, j / k; w = r * (1 - q * (.86 if feu else .99)) ** 1.25 * (1 + .16 * noise.noise(V((C(a) * 2.5, S(a) * 2.5, q * 2 + x)))); vs.append(V((x + C(a) * w, y + S(a) * w, -1 + h * q + .5 * noise.noise(V((C(a) * 5, S(a) * 5, q * 5))))))
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]; obj("montagne", vs, fs, uni(c, .95, .8))
        if feu:
            w = r * .14 ** 1.25; z = -1 + h; F_ = lueur((1.0, .18, .012), 6); joint("cratere", [ell((x, y, z), (w * .98, w * .98, .35))], F_); joint("coulee", [chaine([V((x + S(a) * r * (1 - q * .86) ** 1.25 * 1.02, y - C(a) * r * (1 - q * .86) ** 1.25 * 1.02, -1 + h * q + .1)) for q, a in ((1, b), (.8, b + .10), (.6, b - .06), (.38, b + .12), (.2, b))], [.35, .30, .24, .20, .04], 8, 6) for b in (-.7, .05, .65)], F_)
            joint("fumee", [ell((x + g * .8, y, z + 1 + g * 1.3), (1.1 + g * .5, 1.0 + g * .4, .9 + g * .35)) for g in range(6)], uni((.07, .05, .05), 1, .9))

from fiches_animaux import FICHES
