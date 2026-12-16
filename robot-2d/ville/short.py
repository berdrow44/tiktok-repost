"""Short « Dans cette ville » (épisode 0 : le maire seul). Tout est dessiné en code.
Usage : python short.py <dossier_sortie>   (FISH_API_KEY dans l'environnement)"""
import os, io, sys, math, json, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import resvg_py
ICI = os.path.dirname(os.path.abspath(__file__))
ROBOT = os.path.join(os.path.dirname(ICI), "robot")
sys.path.insert(0, ICI)
sys.path.insert(0, ROBOT)
import dessin
from voix import tts, duree

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(ROBOT, "fonts", "Poppins-Black.ttf")
SONS = os.path.join(ROBOT, "sons")
JAUNE = (255, 214, 10)

PHRASES = [
    ("intro", "[mystérieux, amusé] Dans cette ville, il n'y a qu'un seul habitant : le maire."),
    ("metiers", "[amusé] Alors il fait tout lui-même."),
    ("panneau", "[enthousiaste] Mais à partir d'aujourd'hui, un abonné égale un habitant."),
    ("cta", "[enthousiaste, joyeux] Alors abonne-toi, et dis-moi en commentaire ce que je construis dans la ville !"),
]


def png(svg):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGBA")


@functools.lru_cache(maxsize=64)
def perso(cle, ouverts, bouche, bras, h):
    im = png(dessin.bloc_svg(dessin.PERSOS[cle], ouverts=ouverts, bouche=bouche, bras=bras))
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


@functools.lru_cache(maxsize=1)
def fond():
    return png(dessin.ville())


@functools.lru_cache(maxsize=1)
def panneau():
    return png(dessin.panneau_svg())


def font(sz):
    return ImageFont.truetype(FONT, sz)


@functools.lru_cache(maxsize=8)
def compteur(n):
    im = Image.new("RGBA", (300, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, 294, 144], 22, fill=(31, 107, 58), outline=(244, 241, 234), width=6)
    d.text((150, 34), "HABITANTS", font=font(26), fill=(244, 241, 234), anchor="mm")
    d.text((180, 92), str(n), font=font(64), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle([40, 66, 100, 120], 8, fill=(244, 241, 234))
    d.polygon([(34, 74), (70, 50), (106, 74)], fill=(214, 47, 47))
    return im


def mot_img(mot, sz=96):
    f = font(sz)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), mot, font=f, stroke_width=10)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), mot, font=f, fill=JAUNE, stroke_width=10, stroke_fill=(20, 16, 12))
    return im


def bouton_abonne(clique, k):
    im = Image.new("RGBA", (520, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (204, 0, 0) if not clique else (90, 90, 90)
    d.rounded_rectangle([10, 10, 510, 140], 65, fill=col)
    d.text((260, 75), "ABONNÉ" if clique else "S'ABONNER", font=font(58), fill="white", anchor="mm")
    return im.resize((int(520 * k), int(150 * k))) if k != 1 else im


def bulle():
    im = Image.new("RGBA", (760, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 750, 190], 40, fill="white", outline=(20, 16, 12), width=6)
    d.polygon([(120, 186), (180, 186), (110, 225)], fill="white", outline=(20, 16, 12))
    d.text((380, 100), "TU CONSTRUIS QUOI ?", font=font(54), fill=(20, 16, 12), anchor="mm")
    return im


def ease_back(t):  # rebond
    t = max(0, min(1, t))
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def mots_temps(voix_path, texte_sans_emotions):
    """Horodatage des mots avec faster-whisper (CPU)."""
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", voix_path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="fr", word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if w.word.strip()]


def main(out):
    os.makedirs(out, exist_ok=True)
    # 1. voix, phrase par phrase, collées avec 0,12 s
    pistes, t = [], 0.0
    for i, (cle, txt) in enumerate(PHRASES):
        f = os.path.join(out, f"v{i}.mp3")
        if not os.path.exists(f):
            tts(txt, f)
        d = duree(f)
        pistes.append((cle, f, t, d))
        t += d + 0.12
    total = t + 0.6
    voix = os.path.join(out, "voix.wav")
    inputs, mix = [], ""
    for i, (_, f, t0, _) in enumerate(pistes):
        inputs += ["-i", f]
        mix += f"[{i}:a]adelay={int(t0 * 1000)}|{int(t0 * 1000)},aresample=48000[a{i}];"
    mix += "".join(f"[a{i}]" for i in range(len(pistes))) + f"amix=inputs={len(pistes)}:normalize=0,apad,atrim=0:{total:.2f}[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", mix, "-map", "[v]", "-ac", "2", voix], check=True)
    mots = mots_temps(voix, "")
    json.dump(mots, open(os.path.join(out, "mots.json"), "w", encoding="utf-8"), ensure_ascii=False)
    P = {c: (t0, d) for c, _, t0, d in pistes}

    # 2. bruitages calés sur les plans
    t_pan = P["panneau"][0] + 0.35
    t_cta = P["cta"][0]
    t_clic = t_cta + 1.1
    sfx = [("whoosh", P["metiers"][0], .5), ("pop", P["metiers"][0] + P["metiers"][1] / 2, .6),
           ("riser", t_pan - 1.5, .55), ("boom", t_pan, .7), ("whoosh", t_cta - .05, .45),
           ("clic", t_clic, .9), ("shine", t_clic + .9, .5), ("pop", t_clic + .9, .6)]

    # 3. images
    bg = fond()
    pan = panneau()
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                             "-pix_fmt", "yuv420p", os.path.join(out, "images.mp4")], stdin=subprocess.PIPE)
    blinks = [1.3, 4.1, 7.0, 9.6, 12.4, 15.0]
    n = int(total * FPS)
    for fi in range(n):
        t = fi / FPS
        img = bg.copy()
        ouverts = not any(b <= t < b + .12 for b in blinks)
        parle = int(abs(math.sin(t * 13)) * 2.4) if any(P[c][0] <= t < P[c][0] + P[c][1] for c in P) else 0
        cx, cy, z = dessin.DW / 2, dessin.DH / 2 + 60, 1.0
        if t < P["metiers"][0]:  # plan large, le maire salue, la caméra s'approche
            e = t / P["metiers"][0]
            z = 1.3 + .25 * e
            sp = perso("maire", ouverts, parle, "haut" if (t % 1.2) < .6 else "bas", 760)
            img.alpha_composite(sp, (int(dessin.DW / 2 - sp.width / 2), dessin.SOL - sp.height + 10))
            cy = dessin.SOL - .3 * dessin.DH / z
        elif t < P["panneau"][0]:  # métiers : coupes rapides boulanger / pompier en gros plan
            t0, d = P["metiers"]
            cle = "maire_boulanger" if t < t0 + d / 2 else "maire_pompier"
            k = ease_back((t - (t0 if cle == "maire_boulanger" else t0 + d / 2)) / .25)
            sp = perso(cle, ouverts, parle, "bas", int(1250 * (.85 + .15 * k)))
            img.alpha_composite(sp, (int(dessin.DW / 2 - sp.width / 2), dessin.SOL - sp.height + 420))
            z, cy = 1.25, dessin.SOL - .1 * dessin.DH / 1.25
        elif t < P["cta"][0]:  # le panneau tombe et rebondit
            sp = perso("maire", ouverts, parle, "pointe", 620)
            img.alpha_composite(sp, (230, dessin.SOL - sp.height + 10))
            k = ease_back((t - t_pan + .35) / .45)
            y = int(-900 + (dessin.SOL - 960 + 40 + 900) * min(1, k) + (k - 1) * 60)
            ps = pan.resize((470, 564))
            img.alpha_composite(ps, (490, y + 400))
            e = max(0, (t - t_pan) / 1.5)
            z = 1.3 + .12 * min(1, e)
            cx, cy = dessin.DW / 2 + 40 * min(1, e), dessin.SOL - .3 * dessin.DH / z
        else:  # appel à l'action
            sp = perso("maire", ouverts, parle, "pointe" if t < t_clic + .9 else "haut", 900)
            img.alpha_composite(sp, (int(dessin.DW / 2 - sp.width / 2 - 120), dessin.SOL - sp.height + 120))
            z, cy = 1.4, dessin.SOL - .28 * dessin.DH / 1.4
        cw, ch = W / z * (dessin.DW / W) / 1.1, H / z * (dessin.DH / H) / 1.1
        frame = img.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)
        # secousse à l'impact du panneau
        if t_pan <= t < t_pan + .3:
            a = (1 - (t - t_pan) / .3) * 14
            frame = frame.transform((W, H), Image.AFFINE, (1, 0, a * math.sin(t * 90), 0, 1, a * math.cos(t * 70)))
        # interface : compteur, bouton, bulle
        frame.alpha_composite(compteur(1), (W // 2 - 150, 120))
        if t >= t_cta:
            k = ease_back((t - t_cta) / .35)
            b = bouton_abonne(t >= t_clic, max(.05, k))
            frame.alpha_composite(b, (W // 2 - b.width // 2, 1560))
            if t_clic <= t < t_clic + .35:  # main qui clique
                ImageDraw.Draw(frame).ellipse([W // 2 + 90, 1610, W // 2 + 170, 1690], fill=(255, 255, 255, 200))
        if t >= t_clic + .9:
            k = ease_back((t - t_clic - .9) / .35)
            bl = bulle().resize((int(760 * max(.05, k)), int(230 * max(.05, k))))
            frame.alpha_composite(bl, (W // 2 - bl.width // 2 + 60, 330))
        # sous-titre mot par mot
        cur = [m for m in mots if m[1] - .03 <= t < m[2] + .25]
        if cur:
            mt = cur[-1]
            k = ease_back((t - mt[1]) / .12)
            im = mot_img(mt[0].upper().strip(",.!?:"))
            im = im.resize((max(1, int(im.width * (.7 + .3 * k))), max(1, int(im.height * (.7 + .3 * k)))))
            frame.alpha_composite(im, (W // 2 - im.width // 2, 1380 - im.height // 2))
        proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()

    # 4. son final : voix + bruitages, puis vidéo
    inputs, mix = ["-i", voix], "[0:a]volume=1.6[v0];"
    for j, (nom, t0, vol) in enumerate(sfx, 1):
        inputs += ["-i", os.path.join(SONS, nom + ".wav")]
        ms = max(0, int(t0 * 1000))
        mix += f"[{j}:a]aresample=48000,volume={vol},adelay={ms}|{ms}[s{j}];"
    mix += "[v0]" + "".join(f"[s{j}]" for j in range(1, len(sfx) + 1)) + \
        f"amix=inputs={len(sfx) + 1}:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]"
    final = os.path.join(out, "short.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out, "images.mp4"), *inputs,
                    "-filter_complex", mix.replace("[0:a]", "[1:a]").replace("-i", "-i") if False else mix,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final]
                   if False else
                   ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", os.path.join(out, "images.mp4"),
                    "-filter_complex", mix, "-map", f"{len(sfx) + 1}:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print("OK", final, f"{total:.1f} s")


if __name__ == "__main__":
    main(sys.argv[1])
