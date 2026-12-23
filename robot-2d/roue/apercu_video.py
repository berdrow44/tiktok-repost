"""aperçu VIDÉO muet des images (sans voix ni clé) : python apercu_video.py <episode.json> <sortie.mp4> ; durées estimées d'après le texte."""
import os, sys, json, subprocess
from multiprocessing import get_context
import rendu_max

def un(a):
    f, n, e, u, t = a
    global _m
    if "_m" not in globals(): _m = rendu_max.charger(f)
    return rendu_max.image(_m, (n, e, u, t)).resize((720, 1280)).convert("RGB").tobytes()

if __name__ == "__main__":
    ep = json.load(open(sys.argv[1])); FPS = 30
    L, t = [], 0.0
    textes = [(s.get("plan", i), s["texte"]) for i, s in enumerate(ep["scenes"])] + [(len(ep["scenes"]), ep["choix"]["texte"])]
    for n, tx in textes:
        d = max(1.8, len(tx.split("]", 1)[-1].split()) / 2.9 + .25)
        L += [(ep["dessins"], n, i / FPS, i / FPS / d, t + i / FPS) for i in range(int(d * FPS))]; t += d
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-maxrate", "2800k", "-bufsize", "5600k", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
    with get_context("spawn").Pool(os.cpu_count()) as pool:
        for b in pool.imap(un, L, chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait(); print(len(L), "images,", round(t, 1), "s")
