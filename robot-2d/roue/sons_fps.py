"""sons_fps : fabrique (une fois) les bruitages de la première personne, 100 % synthétisés, dans sons_lib/. python sons_fps.py"""
import os, wave
import numpy as np
SR = 44100
ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sons_lib")
r = np.random.default_rng(23)

def t_(d): return np.arange(int(d * SR)) / SR
def bande(x, bas, haut):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (bas / np.maximum(fr, 1)) ** 4) / (1 + (fr / haut) ** 4)
    return np.fft.irfft(f, len(x))
def bruit(d, bas, haut): x = bande(r.standard_normal(int(d * SR)), bas, haut); return x / (np.abs(x).max() + 1e-9)
def cloche(t, c, l): return np.exp(-((t - c) / l) ** 2)
def ecrit(nom, x, pic=.85):
    x = x / (np.abs(x).max() + 1e-9) * pic
    q = min(len(x), int(.02 * SR)); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q)
    with wave.open(os.path.join(ICI, nom + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
def place(d, sons):
    x = np.zeros(int(d * SR))
    for a, s, v in sons:
        i = int(a * SR); n = min(len(s), len(x) - i)
        if n > 0: x[i:i + n] += s[:n] * v
    return x

def souffle(d, grave, aigu, dur=.5): t = t_(dur); return bruit(dur, grave, aigu) * np.sin(np.pi * t / dur) ** 2
# respiration lente et tremblante, puis halètement de course
ecrit("respiration", place(4.0, [(a, souffle(0, 350, 2200, .75), 1.0 if i % 2 == 0 else .7) for i, a in enumerate((0, .95, 2.0, 2.95))]), .7)
ecrit("haletement", place(3.0, [(i * .34, souffle(0, 500, 3800, .27), 1.0 if i % 2 == 0 else .65) for i in range(9)]), .8)
def pas(): t = t_(.16); return bruit(.16, 60, 900) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 26)
ecrit("course_pas", place(3.0, [(i * .27, pas(), .75 + .25 * r.random()) for i in range(11)]))
t = t_(1.2)
ecrit("porte_claque", bruit(1.2, 80, 5000) * np.exp(-t * 14) + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * .35 for f, k in ((96, 5), (212, 6), (517, 9), (1130, 12))))
def mouille(d):
    t = t_(d); e = sum(cloche(t, r.uniform(0, d), r.uniform(.012, .05)) * r.uniform(.3, 1) for _ in range(int(d * 26)))
    return bruit(d, 150, 1800) * e + .3 * bruit(d, 40, 200) * e
ecrit("chair", mouille(1.6))
t = t_(.3)
def goutte(f): return np.sin(2 * np.pi * (f + 900 * t / .3) * t) * np.exp(-t * 28)
ecrit("gouttes", place(3.0, [(a, goutte(f), v) for a, f, v in ((.1, 700, 1), (.75, 940, .6), (1.6, 620, .9), (2.3, 820, .7))]), .6)
t = t_(1.8); f = 300 + 180 * np.sin(2 * np.pi * .6 * t) + 40 * bruit(1.8, 1, 30)
ecrit("grincement", bande(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.4 + .6 * np.abs(bruit(1.8, 5, 40))), 250, 3000) * np.sin(np.pi * t / 1.8), .6)
t = t_(3.5)
ecrit("acouphene", (np.sin(2 * np.pi * 3900 * t) + .5 * np.sin(2 * np.pi * 5200 * t)) * np.minimum(1, t * 4) * np.exp(-t * .8), .35)
t = t_(2.2)
ecrit("grondement", (bruit(2.2, 25, 110) + .6 * np.sin(2 * np.pi * 42 * t)) * np.minimum(1, t * 2) * np.minimum(1, (2.2 - t) * 2))
ecrit("griffes", place(1.6, [(a, bruit(.35, 1500, 6500) * np.sin(np.pi * t_(.35) / .35) * (.5 + .5 * np.abs(bruit(.35, 20, 90))), 1) for a in (0, .42, .9, 1.2)]), .65)
print("ok")
