"""Voix Fish Audio (modèle gratuit s2.1-pro-free) : un fichier par scène, puis durées."""
import os, sys, json, subprocess, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http, env

VOIX = os.environ.get("FISH_VOICE", "b268730efffc42a89fa4eaccdde1af48")  # Narrateur Français Clair


def tts(texte, f):
    body = {"text": texte, "reference_id": VOIX, "format": "mp3", "mp3_bitrate": 192,
            "prosody": {"speed": 1.0}, "temperature": 0.85, "top_p": 0.8, "latency": "normal"}
    raw = http("https://api.fish.audio/v1/tts", body, raw=True, timeout=300, tries=6,
               headers={"Authorization": f"Bearer {env('FISH_API_KEY')}", "model": "s2.1-pro-free"})
    open(f, "wb").write(raw)


def duree(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).decode().strip())


def toutes(data, out, workers=3):
    jobs = []
    i = 0
    for c in data["chapitres"]:
        for s in c["scenes"]:
            i += 1
            s["voix"] = os.path.join(out, f"voix_{i:03d}.mp3")
            if not os.path.exists(s["voix"]):
                jobs.append((s["narration"], s["voix"]))

    def run(j):
        tts(*j)
        return j[1]
    with cf.ThreadPoolExecutor(workers) as ex:
        for f in ex.map(run, jobs):
            print("voix", os.path.basename(f))
    for c in data["chapitres"]:
        for s in c["scenes"]:
            s["duree"] = duree(s["voix"])
