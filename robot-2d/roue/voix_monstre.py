"""voix_monstre : transforme une voix Fish en voix de créature (plusieurs graves superposés, souffle chuchoté, écho de couloir).
La durée des mots ne change pas : les sous-titres restent calés."""
import os
import re
import subprocess

FILTRE = ("[0:a]aresample=44100,aformat=channel_layouts=mono,highpass=f=60,dynaudnorm=f=120:g=5:p=0.9:m=12,asplit=4[a][b][c][d];"
          "[a]rubberband=pitch=0.84,treble=g=4:f=3000,volume=1.25[a1];"
          "[b]rubberband=pitch=0.55,lowpass=f=1300,volume=0.60,adelay=22[b1];"
          "[c]rubberband=pitch=0.86,vibrato=f=5.5:d=0.35,volume=0.25,adelay=26[c1];"
          "[d]afftfilt=real='hypot(re,im)*cos((random(0)*2-1)*2*3.14)':imag='hypot(re,im)*sin((random(1)*2-1)*2*3.14)':win_size=512:overlap=0.75,highpass=f=900,volume=0.45,adelay=8[d1];"
          "[a1][b1][c1][d1]amix=inputs=4:duration=longest:normalize=0,apad=pad_dur=0.7,"
          "aecho=0.85:0.75:60|130|290:0.20|0.15|0.10,bass=g=5:f=95,acompressor=threshold=0.12:ratio=4:attack=5:release=120,"
          "loudnorm=I=-15:TP=-1.5,aresample=44100")


def monstre(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter_complex", FILTRE, dst], check=True)
    # loudnorm rate les répliques très courtes : on remonte celles qui restent trop basses
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", dst, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, errors="ignore").stderr
    m = re.search(r"mean_volume: (-?[\d.]+)", r)
    if m and float(m.group(1)) < -21.5:
        t = dst[:-4] + "_t.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", dst, "-af", f"acompressor=threshold=0.05:ratio=4:attack=3:release=90,volume={min(16, -20 - float(m.group(1))):.1f}dB,alimiter=limit=0.84:level=0", t], check=True)
        os.replace(t, dst)
