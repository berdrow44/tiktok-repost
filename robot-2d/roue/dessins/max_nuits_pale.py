# MODÈLE « Monstre 3D » : le père raconte, les nuits sont comptées, le spectateur voit ce que le père ne voit pas. Monstre 3D : fiche « pale ».
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import max_nuits as MN
from max_nuits import *
from max_nuits import _M
MN.MONSTRE = "pale"
def _n(t): return 6 - abs(int(t * 8) % 12 - 6)                                             # il respire, au loin
def n1(t, e, u): return zoomer(fenetre(t, 1, e, "debout", _n(t), 270, 660, 890, (.50, .56, .74)), 1 + .10 * u, 820)
def n2(t, e, u): return zoomer(fenetre(t, 2, e, "debout", _n(t), 640, 640, 1130, (.66, .72, .88), 5), 1 + .08 * u, 860)
def n3(t, e, u): return secoue(zoomer(fenetre(t, 3, e, "vitre", e * 13, 1330, 560, 1440), 1 + .16 * u, 760), t, 4 * u)
def n4(t, e, u): return zoomer(fenetre(t, 4, e, pas=12), 1 + .12 * E(u), 900)              # plus personne : seulement ses traces, vers la maison
def fin_(t, e, u): return v_derriere(t, e, u)
def choix_(t, e, u): return zoomer(v_derriere(t, 9.0, 1.0), 1.03 + .04 * E(u), 780)
PLANS = [v_toit, n1, n2, n3, n4, fin_, choix_, choix_]
SHOTS = {i: [(0, f)] for i, f in enumerate(PLANS)}
PLAN_CHOIX, CHOIX_ANIME, PARLANTS, CAMERA, DEC = 6, True, (), {}, {}
ICONES = {"A": (5, .9), "B": (3, .7)}
def plan(i, e, u, t):
    _M.horloge(t); f, el, ul = _M.segment(SHOTS, i, e, u); return (f or choix_)(t, el, ul).convert("RGB").point(LUTD)
