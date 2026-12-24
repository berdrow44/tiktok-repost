"""voix_fr : voix des versions FRANÇAISES (24 déc. 2026). 3 prises par phrase, on garde la plus claire ; serrer() enlève tous les blancs.
CRIER = voix qui crie (format « Et si… », validée : « elle est nickel, on garde celle-là »). RACONTE = narrateur calme (histoires où un personnage raconte)."""
import os, re, sys, difflib, subprocess, unicodedata, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "robot"))
from common import http, env
import voix

CRIER, RACONTE, PRISES = "8aff879ba6b74cc0b484b61500d99cc7", "b268730efffc42a89fa4eaccdde1af48", 3
_M = None


def _pcm(f, sr=16000):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout, np.float32)


def _mots(s):
    return re.findall(r"[a-z0-9]+", unicodedata.normalize("NFD", re.sub(r"\[[^\]]*\]", "", s).lower()).encode("ascii", "ignore").decode())


def _clarte(a, texte):
    global _M
    try:
        if _M is None:
            from faster_whisper import WhisperModel
            _M = WhisperModel("small", device="cpu", compute_type="int8")
        dit = "".join(s.text for s in _M.transcribe(a, language="fr", beam_size=1)[0])
        return difflib.SequenceMatcher(None, _mots(texte), _mots(dit)).ratio()
    except Exception as ex:
        print("Contrôle de clarté indisponible :", ex)
        return 1.0


def tts(texte, f):
    def prise(n):
        g = f"{f[:-4]}_prise{n}.mp3"
        open(g, "wb").write(http("https://api.fish.audio/v1/tts", {"text": texte, "reference_id": voix.VOIX, "format": "mp3", "mp3_bitrate": 192, "prosody": {"speed": 1.0}, "temperature": .7, "top_p": .7},
                                 raw=True, timeout=300, tries=6, headers={"Authorization": f"Bearer {env('FISH_API_KEY')}", "model": "s2.1-pro-free"}))
        return g
    with ThreadPoolExecutor(PRISES) as ex:
        P = list(ex.map(prise, range(PRISES)))
    N = [(round(_clarte(a, texte), 2), -len(a) / 16000, g) for g, a in ((g, _pcm(g)) for g in P)]
    c, d, g = max(N)                                     # la plus claire, puis la plus courte
    os.replace(g, f)
    print(f"voix FR {os.path.basename(f)} clarté {c:.2f} {-d:.1f} s", flush=True)
    for g in P:
        if os.path.exists(g):
            os.remove(g)


def serrer(f, fw):
    """zéro blanc : tout ce qui est 20 dB sous la voix pendant plus de 45 ms est coupé"""
    SR = 44100; h = SR // 200; x = int(.008 * SR)
    a = _pcm(f, SR); e = np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, np.ones(3) / 3, "same")
    S = []
    for i in np.flatnonzero(e > np.percentile(e, 85) * .1):
        if S and i - S[-1][1] <= 9:
            S[-1][1] = i + 1
        else:
            S.append([i, i + 1])
    out = np.zeros(0, np.float32); r = np.linspace(0, 1, x, dtype=np.float32)
    for s in (s for s in S if s[1] - s[0] >= 5):
        p = a[max(0, s[0] * h - int(.018 * SR)): s[1] * h + int(.022 * SR)].copy(); p[:x] *= r; p[-x:] *= r[::-1]
        out = np.concatenate([out[:-x], out[-x:] + p[:x], p[x:]]) if len(out) else p
    with wave.open(fw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
