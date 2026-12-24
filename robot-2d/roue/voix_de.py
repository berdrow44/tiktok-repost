"""voix_de : voix des versions ALLEMANDES (choix du créateur, 24 déc. 2026 : la voix française qui crie, en allemand).
Elle CRIE du début à la fin, vitesse 1.0, rien au montage. 3 prises par phrase : on garde la plus claire, puis la plus courte."""
import os, sys, re, difflib, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "robot"))
from common import http, env
import voix

VOIX_DE, PRISES = "8aff879ba6b74cc0b484b61500d99cc7", 3      # la même que voix_fr.CRIER
STYLE = "[shouting, scared] "                       # réglage de l'extrait validé : les autres émotions sont retirées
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


def _clarte(a, texte):
    global _M
    try:
        if _M is None:
            from faster_whisper import WhisperModel
            _M = WhisperModel("small", device="cpu", compute_type="int8")
        dit = " ".join(s.text for s in _M.transcribe(a, language="de", beam_size=1)[0])
        return difflib.SequenceMatcher(None, _mots(texte), _mots(dit)).ratio()
    except Exception as ex:                              # sans transcription : on garde la plus courte
        print("Contrôle de clarté indisponible :", ex)
        return 1.0


def tts(texte, f):
    def prise(n):
        g = f"{f[:-4]}_prise{n}.mp3"
        open(g, "wb").write(http("https://api.fish.audio/v1/tts", {"text": STYLE + parle(texte), "reference_id": voix.VOIX, "format": "mp3", "mp3_bitrate": 192, "prosody": {"speed": 1.0}, "temperature": .7, "top_p": .7},
                                 raw=True, timeout=300, tries=6, headers={"Authorization": f"Bearer {env('FISH_API_KEY')}", "model": "s2.1-pro-free"}))
        return g
    P, N = [], []
    for tour in range(2):                                # mal comprise (sous 0.80) : 3 prises de plus
        with ThreadPoolExecutor(PRISES) as ex:
            Q = list(ex.map(prise, range(tour * PRISES, (tour + 1) * PRISES)))
        P += Q
        N += [(round(_clarte(a, texte), 2), -len(a) / 16000, g) for g, a in ((g, _pcm(g)) for g in Q)]
        if max(N)[0] >= .8:
            break
    c, d, g = max(N)
    os.replace(g, f)
    print(f"voix DE {os.path.basename(f)} clarté {c:.2f} {-d:.1f} s", flush=True)
    for g in P:
        if os.path.exists(g):
            os.remove(g)
