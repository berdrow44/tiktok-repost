"""voix.py <nom> : la voix qui crie (la même que l'horreur, choix du créateur), 3 à 6 prises par phrase, la plus claire est gardée, aucun blanc.
Écrit episodes/<nom>/travail/ : v00.wav…, durees.json, mots.json."""
import json, os, subprocess, sys, importlib.util
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI)
sys.path = [p for p in sys.path if os.path.abspath(p or ".") != ICI]      # ce fichier s'appelle aussi voix.py : on laisse la place à celui du robot
sys.path[:0] = [RACINE + "/roue", RACINE + "/robot"]
import numpy as np
import voix as V0, voix_de as V
V0.VOIX = V.VOIX_DE; E = f"{ICI}/episodes/{sys.argv[1]}"; W = E + "/travail"; os.makedirs(W, exist_ok=True)
P = [p["texte"] for p in json.load(open(E + "/episode.json", encoding="utf-8"))["phrases"]]
V._clarte(np.zeros(16000, "float32"), "x")                                # charge le modèle une seule fois


def un(a):
    i, x = a; f = f"{W}/b{i:02d}.mp3"; w = f"{W}/v{i:02d}.wav"
    if not os.path.exists(f): V.tts(x, f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", "silenceremove=start_periods=1:start_threshold=-38dB:start_silence=0.02,silenceremove=stop_periods=-1:stop_duration=0.14:stop_threshold=-38dB:stop_silence=0.07", "-ar", "44100", "-ac", "1", w], check=True)
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w], capture_output=True, text=True, check=True).stdout)


with ThreadPoolExecutor(2) as ex: D = list(ex.map(un, enumerate(P)))
M, t = [], 0
for i, x in enumerate(P):                                                 # moment de chaque mot
    m = [w for s in V._M.transcribe(V._pcm(f"{W}/v{i:02d}.wav"), language="de", word_timestamps=True)[0] for w in s.words]; mots = x.split(); print(i, "dit :", " ".join(w.word.strip() for w in m), flush=True)
    c = np.cumsum([0] + [len(w) + 1.5 for w in mots]); d = [w.start for w in m] if len(m) == len(mots) else list(c[:-1] / c[-1] * D[i]); M += [[w, i, t + max(0, float(q))] for w, q in zip(mots, d)]; t += D[i]
json.dump(M, open(W + "/mots.json", "w", encoding="utf-8"), ensure_ascii=False); json.dump(D, open(W + "/durees.json", "w")); print("DUREE", round(sum(D) + .9, 1), "s", [round(x, 1) for x in D])
