"""Mixage des pistes séparées d'un short (voix, vent, pleurs, effets).
Remixer un short déjà rendu SANS refaire les images :
  python remix.py <dossier_du_short> voix=1.3 vent=0.7 pleurs=1 effets=0.8
-> réécrit audio.wav et short.mp4 (la vidéo est copiée telle quelle)."""
import os, sys, subprocess
import numpy as np


def sauver_pistes(pistes, dossier, sr):
    os.makedirs(dossier, exist_ok=True)
    for n, b in pistes.items():
        raw = os.path.join(dossier, n + ".raw")
        b.astype(np.float32).tofile(raw)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", raw,
                        "-c:a", "pcm_f32le", os.path.join(dossier, n + ".wav")], check=True)
        os.remove(raw)


def mixer(pistes, vol, sortie, sr):
    buf = sum(b * float(vol.get(n, 1.0)) for n, b in pistes.items())
    pk = np.abs(buf).max() or 1
    raw = sortie + ".raw"
    (buf / max(1, pk / .95)).astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", raw,
                    "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(sr), sortie], check=True)
    os.remove(raw)


def lire(f):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "2", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2)


if __name__ == "__main__":
    d = sys.argv[1]
    vol = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[2:]}
    pis = {n[:-4]: lire(os.path.join(d, "pistes", n)) for n in os.listdir(os.path.join(d, "pistes")) if n.endswith(".wav")}
    sr = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate", "-of", "csv=p=0",
                             os.path.join(d, "pistes", "voix.wav")], capture_output=True, text=True).stdout.strip())
    mixer(pis, vol, os.path.join(d, "audio.wav"), sr)
    v = os.path.join(d, "short.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-i", os.path.join(d, "audio.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", v + ".tmp.mp4"], check=True)
    os.replace(v + ".tmp.mp4", v)
    print("remix ok", vol)
