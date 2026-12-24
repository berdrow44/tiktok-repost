"""montage.py <nom> : images 3D + voix + sous-titres + effets + bruitages + musique -> travail/short.mp4 (1080x1920, 30 i/s).
Tout est décrit dans episode.json : "titre" (2 lignes), "phrases" (texte, forts = mots en jaune), "effets", "sons"."""
import json, os, re, sys, wave, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI) + "/roue"; E = f"{ICI}/episodes/{sys.argv[1]}"; W = E + "/travail"; FPS, SR, FIN = 30, 44100, .9
EP = json.load(open(E + "/episode.json", encoding="utf-8")); D = json.load(open(W + "/durees.json")); M = json.load(open(W + "/mots.json", encoding="utf-8")); DEB = [sum(D[:i]) for i in range(len(D))]; N = round((sum(D) + FIN) * FPS); DER = len(D) - 1
lit = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32)
net = lambda w: re.sub(r"[^\wäöüß]", "", w.lower()); FORT = [{net(w) for w in p.get("forts", [])} for p in EP["phrases"]]; duree = lambda i: D[i] + (FIN if i == DER else 0)
G, i = [], 0
while i < len(M):                                       # 1 ou 2 mots par sous-titre, jamais à cheval sur une ponctuation ni sur deux phrases
    g = [M[i]]
    if i + 1 < len(M) and M[i + 1][1] == M[i][1] and not re.search(r"[.!?:,]$", M[i][0]) and len(M[i][0]) + len(M[i + 1][0]) < 15: g.append(M[i + 1])
    G.append((g[0][2], g[0][1], [w[0] for w in g])); i += len(g)
P = lambda n: ImageFont.truetype(R + "/Montserrat-Black.ttf", max(4, int(n))); JAUNE, BLANC, ROUGE, VERT = (255, 217, 15), (255, 255, 255), (255, 58, 48), (64, 220, 96)


def ecrit(img, L, y, n, k=1.0):                         # L = [(mot, couleur)], centré
    n = n * k; f = P(n); d = ImageDraw.Draw(img); e = n * .28; w = sum(d.textlength(a, f) for a, _ in L) + e * (len(L) - 1)
    if w > 980: return ecrit(img, L, y, n * 970 / w)
    for dy, ep in ((7, .13), (0, .10)):
        x = 540 - w / 2
        for a, c in L: d.text((x, y + dy), a, font=f, fill=(0, 0, 0) if dy else c, stroke_width=int(n * ep), stroke_fill=(0, 0, 0), anchor="lm"); x += d.textlength(a, f) + e


def etoile(img, x, y, k):                               # éclat au moment du choc
    d = ImageDraw.Draw(img, "RGBA"); r = random.Random(3); r0 = 120 + 330 * k; a = int(255 * (1 - k) ** .7)
    for i in range(16): b = i * .3927 + r.uniform(-.1, .1); l = r0 * r.uniform(.7, 1.25); d.polygon([(x + math.cos(b) * l, y + math.sin(b) * l), (x + math.cos(b + .09) * l * .35, y + math.sin(b + .09) * l * .35), (x + math.cos(b - .09) * l * .35, y + math.sin(b - .09) * l * .35)], fill=(255, 250, 225, a))


def croix(img, k, ok=False):
    d = ImageDraw.Draw(img); s = 95 * min(1, k * 7) * (1 + .25 * max(0, 1 - k * 5)); L = [[(540 - s, 400), (540 - s * .25, 400 + s * .8), (540 + s * 1.1, 400 - s * .8)]] if ok else [[(540 - s, 400 - s), (540 + s, 400 + s)], [(540 + s, 400 - s), (540 - s, 400 + s)]]
    for w, c in ((62, (0, 0, 0)), (38, VERT if ok else ROUGE)): [d.line(l, fill=c, width=w, joint="curve") for l in L]


def jauge(img, v, nom, danger_haut=False):               # danger_haut : pleine = rouge (chaleur, poison) ; sinon vide = rouge (air, énergie)
    v = min(1, max(.05, v)); bon = v < .6 if danger_haut else v > .45; d = ImageDraw.Draw(img); d.rounded_rectangle([80, 330, 150, 800], 35, fill=(255, 255, 255), outline=(0, 0, 0), width=9); d.rounded_rectangle([93, 785 - 440 * v, 137, 787], 21, fill=VERT if bon else ROUGE)
    f = P(44); w = d.textlength(nom, f); d.text((max(115, w / 2 + 24), 850), nom, font=f, fill=BLANC, stroke_width=6, stroke_fill=(0, 0, 0), anchor="mm")


def vite(u, a, d): x = min(1, max(0, (u - a) / d)); return x * x * (3 - 2 * x)


def image(f):
    t = f / FPS; i = max(k for k in range(len(D)) if DEB[k] <= t + 1e-6); d_ = duree(i); u = min(1, (t - DEB[i]) / d_); img = Image.open(f"{W}/img/{f:04d}.jpg").convert("RGB"); mq = json.load(open(f"{W}/img/{f:04d}.json"))
    if img.size != (1080, 1920): img = img.resize((1080, 1920), Image.LANCZOS)
    if t < 3.0 and i == 0 or t < 1.8: L = EP["titre"]; ecrit(img, [(L[0], BLANC)], 195, 74); ecrit(img, [(L[1], JAUNE)], 285, 78)
    for x in EP.get("effets", []):
        if x["phrase"] != i: continue
        y, a, z = x["type"], x.get("u", 0), x.get("fin", 1); e = (u - a) * d_
        if y == "etoile" and x["marque"] in mq and 0 <= e < .26: p = mq[x["marque"]]; etoile(img, p[0] * 1080, p[1] * 1920, e / .26)
        elif y in ("croix", "ok") and a < u <= z: croix(img, e, y == "ok")
        elif y == "compteur": ecrit(img, [(f"{round(x['de'] + (x['a'] - x['de']) * vite(u, a, z - a))} {x['mot']}", JAUNE if u > z else BLANC)], 400 if sum(D[:x["phrase"]]) < 3.0 else 300, 88, 1 + .25 * max(0, 1 - abs(u - z) * 14))
        elif y == "texte" and a < u <= z: ecrit(img, [(x["texte"], JAUNE)], 500 if sum(D[:x["phrase"]]) < 3.0 else 330, 150, min(1, (u - a) * 9) * (1 + .06 * math.sin(t * 40) * (e < .5)))
        elif y == "jauge": q = x["points"]; jauge(img, float(np.interp(u, [b[0] for b in q], [b[1] for b in q])), x["nom"], x.get("danger") == "haut" or x["nom"].upper() in ("HITZE", "GIFT", "DRUCK", "GEWICHT"))
        elif y == "flash" and abs(u - a) < .10: img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), .95 * (1 - abs(u - a) / .10))
    g = [x for x in G if x[0] <= t + .02]
    if g and t < sum(D) + .35: t0, j, mots = g[-1]; ecrit(img, [(w.upper().strip(".,:"), JAUNE if net(w) in FORT[j] else BLANC) for w in mots], 1400, 86, .86 + .14 * min(1, (t - t0 + .034) / .09))
    return img.tobytes()


def son():
    n = int(N / FPS * SR); A = np.zeros(n + SR * 30); Vx = np.zeros(n + SR * 30); r = np.random.default_rng(1)
    for i in range(len(D)): v = lit(f"{W}/v{i:02d}.wav"); a = int(DEB[i] * SR); Vx[a:a + len(v)] += v
    Vx *= .82 / np.abs(Vx).max()
    def pose(x, t, v): a = max(0, int(t * SR)); x = x[:max(0, len(A) - a)]; A[a:a + len(x)] += x * v
    def souffle(d=.35): q = np.arange(int(d * SR)) / SR; z = np.convolve(r.standard_normal(len(q)), np.ones(14) / 14, "same"); return z * np.sin(np.pi * q / d) ** 2
    def ton(f, d, k=9): q = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * q) + .35 * np.sin(2 * np.pi * f * 2.76 * q) * np.exp(-q * 20)) * np.exp(-q * k)
    def lib(x, d):
        L = [p for p in (f"{R}/sons_lib/{x}.wav", f"{R}/sons/{x}.wav") if os.path.exists(p)]
        if not L: print("SON ABSENT :", x); return np.zeros(10)
        v = lit(L[0])[:int(d * SR)].copy();
        if not len(v): print("SON VIDE :", x); return np.zeros(10)                 # un fichier vide ne doit jamais bloquer une vidéo
        v /= max(.01, np.abs(v).max()); k = min(len(v), 2000); v[-k:] *= np.linspace(1, 0, k); return v
    for i in range(1, len(D)): pose(souffle(), DEB[i] - .12, .38)      # petit souffle à chaque changement de plan
    for nom, i, u, v, *d in EP.get("sons", []):
        t = DEB[i] + u * duree(i); d = d[0] if d else 1.0
        if nom == "souffle": pose(souffle(d), t, v)
        elif nom == "pop": pose(ton(520 + 380 * u, .18, 24), t, v)
        elif nom == "ding": pose(ton(988, .8, 6), t, v)
        elif nom == "cloche": pose(ton(415, 1.4, 4), t, v); pose(ton(1130, .9, 7), t, v * .45)
        elif nom == "boum": pose(ton(90, .3, 13), t, v)
        elif nom == "bravo": [pose(ton(f, 1.0, 4), t + j * .07, v) for j, f in enumerate((523, 659, 784, 1047))]
        else: pose(lib(nom, d), t, v)
    B = np.zeros(len(A)); b = 60 / 112; ACC = [(196, 247, 294), (220, 262, 330), (175, 220, 262), (147, 185, 220)]      # petite musique pincée, très basse
    for j in range(int(N / FPS / (b / 2))): x = ton(ACC[(j // 16) % 4][(0, 1, 2, 1, 0, 2, 1, 2)[j % 8]] * (2 if j % 8 in (3, 7) else 1), .5, 11); k = int(j * b / 2 * SR); B[k:k + len(x)] += x * (.10 if j % 4 else .15)
    S_ = (Vx + A * .55 + B * .55)[:n]; S_[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR)); S_ = np.tanh(S_ * 1.05); S_ *= .86 / np.abs(S_).max()
    with wave.open(W + "/mix.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((S_ * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    from multiprocessing import Pool
    mq = [f for f in range(N) if not os.path.exists(f"{W}/img/{f:04d}.json")]; assert not mq, f"{len(mq)} images manquent : {mq[:5]}"
    son(); e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", W + "/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", W + "/short.mp4"], stdin=subprocess.PIPE)
    with Pool(min(6, os.cpu_count())) as p:
        for x in p.imap(image, range(N), 8): e.stdin.write(x)
    e.stdin.close(); assert e.wait() == 0; print("FINI", round(N / FPS, 1), "s", os.path.getsize(W + "/short.mp4") // 1048576, "Mo")
