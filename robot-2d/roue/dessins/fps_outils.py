# Aides communes des Légendes en 2D/3D première personne : mains, dossier, secousses, battements.
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.dirname(ICI))
from max2d import *
import max2d as M
import fps3d as F
import monstres_fps as Z
from max_scp106_scp096 import bras, lampe_main, paupiere
from max_scp106_loup_garou import froid, chaud
S = math.sin
def E(u): return ease(u)
def vite(u, a, b): return ease((u - a) / (b - a))
def pic(u, a, w): return max(0, 1 - abs(u - a) / w)
def secoue(img, t, k): return cam(img, t, 1.06, shake=k) if k > .5 else img
def rouge(img, k):
    if k <= 0: return img
    m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).ellipse([-120, 80, W + 120, H - 80], fill=0); img.paste((86, 6, 4), (0, 0), m.filter(ImageFilter.GaussianBlur(130)).point(lambda v: int(v * min(1, k)))); return img
def coeur(img, t, f=2.2): return rouge(img, .35 + .5 * max(0, S(t * f * 2 * math.pi)) ** 6)
def torche(img, t, rec=0.0): chaud(); lampe_main(img, t, 540 + 30 * S(t * 7.3), 820 + rec); return img
def mains_course(img, t, f=12.0):
    chaud()
    for s in (-1, 1): a = S(t * f) * s; bras(img, (540 + s * (370 - 50 * a), 1650 - 260 * a), (540 + s * 640, 2450), 150, 1.0)
def flou(img, r): return img.filter(ImageFilter.GaussianBlur(r))
_K = {}
def une_fois(cle, fn):
    if cle not in _K: _K[cle] = fn()
    return _K[cle].copy()