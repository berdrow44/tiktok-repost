"""voix_de : voix des versions ALLEMANDES (choix du créateur, 23 déc. 2026). Le français n'est pas concerné.
Fish Audio : volume -3, vitesse 1.0, chuchoté. Puis x1,5 au MONTAGE (ffmpeg), jamais sur Fish Audio.
3 prises par phrase : on garde les plus claires, puis la plus soufflée."""
import os, sys, re, difflib, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "robot"))
from common import http, env
import voix

VOIX_DE = "13533a60000342348698dda798564e72"
VOLUME, VITESSE_MONTAGE, PRISES = -3, 1.5, 3
STYLE = "[whispering] [soft breathy whisper] "      # une émotion en plus (terrified…) fait remonter la voix : elle est retirée
CHIFFRES = "null eins zwei drei vier fünf sechs sieben acht neun".split()
_M = None


def parle(s):
    """Texte envoyé à la voix : émotion remplacée par STYLE, numéros de SCP dits chiffre par chiffre."""
    s = re.sub(r"\[[^\]]*\]\s*", "", s)
    return re.sub(r"SCP[- ]?(\d[\d-]*)", lambda m: "SCP " + ", ".join(CHIFFRES[int(c)] for c in m.group(1) if c.isdigit()), s)


def _mots(s):
    s = re.sub(r"\d", lambda m: " " + CHIFFRES[int(m.group(0))] + " ", parle(s).lower())
    return " ".join(re.sub(r"[^\wäöüß ]", " ", s).split())


def _pcm(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                        capture_output=True, check=True).stdout, np.float32)


def _voise(a):
    """Part de voix pleine : plus c'est bas, plus c'est chuchoté."""
    a, r = a / (np.abs(a).max() + 1e-9), []
    for j in range(0, len(a) - 640, 320):
        x = a[j:j + 640]
        if np.sqrt((x ** 2).mean()) >= .03:
            x = x - x.mean()
            c = np.correlate(x, x, "full")[639:]
            r.append(c[40:230].max() / (c[0] + 1e-9) > .5)
    return float(np.mean(r)) if r else 1.0


def _clarte(a, texte):
    global _M
    try:
        if _M is None:
            from faster_whisper import WhisperModel
            _M = WhisperModel("small", device="cpu", compute_type="int8")
        dit = " ".join(s.text for s in _M.transcribe(a, language="de", beam_size=1)[0])
        return difflib.SequenceMatcher(None, _mots(texte), _mots(dit)).ratio()
    except Exception as ex:                              # sans transcription : on choisit seulement la plus soufflée
        print("Contrôle de clarté indisponible :", ex)
        return 1.0


def tts(texte, f):
    def prise(n):
        g = f"{f[:-4]}_prise{n}.mp3"
        raw = http("https://api.fish.audio/v1/tts",
                   {"text": STYLE + parle(texte), "reference_id": voix.VOIX, "format": "mp3", "mp3_bitrate": 192,
                    "prosody": {"speed": 1.0, "volume": VOLUME}, "temperature": 0.85, "top_p": 0.8, "latency": "normal"},
                   raw=True, timeout=300, tries=6, headers={"Authorization": f"Bearer {env('FISH_API_KEY')}", "model": "s2.1-pro-free"})
        open(g, "wb").write(raw)
        return g
    with ThreadPoolExecutor(PRISES) as ex:
        P = list(ex.map(prise, range(PRISES)))
    N = []
    for g in P:
        a = _pcm(g)
        N.append((_clarte(a, texte), _voise(a), g))
    mieux = max(n[0] for n in N)
    c, v, g = min((n for n in N if n[0] >= mieux - .03), key=lambda n: n[1])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", g, "-af", f"atempo={VITESSE_MONTAGE}", "-b:a", "192k", f], check=True)
    print(f"voix DE {os.path.basename(f)} clarté {c:.2f} voix pleine {v:.0%}", flush=True)
    for g in P:
        os.remove(g)