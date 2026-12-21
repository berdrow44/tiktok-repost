"""Short « Est-ce que tu survivrais ? » : 3 roues (monstre, sauveur, arme), tout dessiné en code.
Usage : python -I episode.py <dossier_sortie> [extrait_secondes]"""
import os, io, sys, math, json, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import resvg_py

ICI = os.path.dirname(os.path.abspath(__file__))
ROBOT = os.path.join(os.path.dirname(ICI), "robot")
sys.path.insert(0, ICI)
sys.path.insert(0, ROBOT)
os.environ.setdefault("FISH_VOICE", "4f2a0684dd0247dda68f339738c780e6")  # « Le narrateur », voix FR grave
import creatures as C
from voix import tts, duree

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(ROBOT, "fonts", "Poppins-Black.ttf")
SONS = os.path.join(ICI, "sons")
SONS_R = os.path.join(ROBOT, "sons")
JAUNE = (255, 214, 10)
SR = 48000
SPIN = 4.6          # durée d'un tour de roue
RW = 980            # diamètre de la roue
CY = 930            # centre vertical de la roue


def font(sz):
    return ImageFont.truetype(FONT, sz)


def png(svg):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGBA")


@functools.lru_cache(maxsize=64)
def icone(fn, taille):
    return png(C.svg(fn, taille))


def ease_back(t):
    t = max(0, min(1, t))
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def ease_out(t, p=3.2):
    t = max(0, min(1, t))
    return 1 - (1 - t) ** p


# ------------------------------------------------------------------ décor
@functools.lru_cache(maxsize=1)
def fond():
    r = random.Random(4)
    arbres = ""
    for i in range(14):
        x = i * 90 - 40 + r.randint(-20, 20)
        h = r.randint(380, 620)
        arbres += f'<path d="M{x},1920 L{x + 45},{1920 - h} L{x + 90},1920 Z" fill="#0b0f1c"/>'
    etoiles = "".join(f'<circle cx="{r.randint(0, 1080)}" cy="{r.randint(0, 1100)}" r="{r.choice([1.5, 2, 3])}" fill="#fff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(90))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920"><defs>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d0820"/><stop offset=".6" stop-color="#2a0f2e"/><stop offset="1" stop-color="#4a0f1a"/></linearGradient>
<radialGradient id="l"><stop offset="0" stop-color="#fff6d8"/><stop offset=".25" stop-color="#ffe9a8" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>
<rect width="1080" height="1920" fill="url(#g)"/>{etoiles}<circle cx="860" cy="260" r="260" fill="url(#l)"/><circle cx="860" cy="260" r="90" fill="#fff3cf"/>
{arbres}</svg>'''
    return png(svg)


def texte_img(txt, sz, fill=(255, 255, 255), stroke=10, sfill=(15, 10, 20)):
    f = font(sz)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im


@functools.lru_cache(maxsize=8)
def bandeau(txt, col):
    t = texte_img(txt, 66, stroke=0)
    im = Image.new("RGBA", (t.width + 80, t.height + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 30, fill=col, outline=(255, 255, 255), width=6)
    im.alpha_composite(t, (40, 20))
    return im


# ------------------------------------------------------------------ roue
@functools.lru_cache(maxsize=4)
def roue_img(cat):
    items = list(cat.values())
    n = len(items)
    S = RW
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    seg = 360 / n
    for i, (nom, col, fn, *_) in enumerate(items):
        a0 = -90 - seg / 2 + i * seg
        d.pieslice([10, 10, S - 10, S - 10], a0, a0 + seg, fill=col, outline=(255, 255, 255), width=6)
    d.ellipse([10, 10, S - 10, S - 10], outline=(255, 214, 10), width=16)
    for i in range(n):  # clous
        a = math.radians(-90 - seg / 2 + i * seg)
        x, y = S / 2 + (S / 2 - 30) * math.cos(a), S / 2 + (S / 2 - 30) * math.sin(a)
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(255, 255, 255), outline=(40, 30, 10), width=3)
    ic = int(S * .19)
    for i, (nom, col, fn, *_) in enumerate(items):
        ang = i * seg  # angle depuis le haut, sens horaire
        a = math.radians(ang - 90)
        rr = S / 2 * .66
        x, y = S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)
        p = icone(fn, ic).rotate(-ang, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(p, (int(x - p.width / 2), int(y - p.height / 2)))
    return im


@functools.lru_cache(maxsize=1)
def moyeu():
    im = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, 146, 146], fill=(255, 214, 10), outline=(40, 30, 10), width=8)
    d.text((75, 78), "?", font=font(90), fill=(40, 30, 10), anchor="mm")
    return im


def fleche():
    im = Image.new("RGBA", (140, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(10, 10), (130, 10), (70, 140)], fill=(255, 255, 255), outline=(20, 10, 10))
    d.polygon([(28, 22), (112, 22), (70, 112)], fill=(230, 30, 40))
    return im


def angle_roue(t, fin):
    """angle (degrés, sens horaire) à l'instant t depuis le départ du tour."""
    if t <= 0:
        return 0.0
    return fin * ease_out(t / SPIN)


@functools.lru_cache(maxsize=8)
def carte(cat_key, cle, taille=760):
    cat = {"m": C.MONSTRES, "a": C.ALLIES, "w": C.ARMES}[cat_key]
    nom, col, fn = cat[cle][:3]
    im = Image.new("RGBA", (taille, int(taille * 1.22)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, taille - 8, im.height - 8], 50, fill=col, outline=(255, 214, 10), width=14)
    ic = icone(fn, int(taille * .82))
    im.alpha_composite(ic, ((taille - ic.width) // 2, int(taille * .06)))
    t = texte_img(nom, 76 if len(nom) < 13 else 60, fill=JAUNE)
    im.alpha_composite(t, ((taille - t.width) // 2, int(taille * .93)))
    return im


@functools.lru_cache(maxsize=1)
def rayons():
    im = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(16):
        a = math.radians(i * 22.5)
        b = math.radians(i * 22.5 + 9)
        d.polygon([(800, 800), (800 + 1100 * math.cos(a), 800 + 1100 * math.sin(a)), (800 + 1100 * math.cos(b), 800 + 1100 * math.sin(b))], fill=(255, 214, 10, 60))
    return im


# ------------------------------------------------------------------ audio
@functools.lru_cache(maxsize=64)
def wav(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def poser(buf, a, t, vol):
    i = int(t * SR)
    if i >= len(buf):
        return
    n = min(len(a), len(buf) - i)
    buf[i:i + n] += a[:n] * vol


def mots_temps(voix_path):
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", voix_path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language=os.environ.get("LANGUE", "fr"), word_timestamps=True)
    out = []
    for s in segs:
        for w in s.words:
            mot = w.word.strip()
            if not mot:
                continue
            if out and (mot.startswith(("'", "-")) or out[-1][0].endswith("'")):  # recoller qu'il, d'aujourd'hui…
                out[-1] = (out[-1][0] + mot, out[-1][1], w.end)
            else:
                out.append((mot, w.start, w.end))
    return out


@functools.lru_cache(maxsize=64)
def mot_img(mot):
    return texte_img(mot, 92, fill=JAUNE, stroke=11)


# ------------------------------------------------------------------ épisode
ART = {"loup_garou": "un loup-garou", "zombie": "un zombie", "vampire": "un vampire", "requin": "un requin géant",
       "araignee": "une araignée géante", "momie": "une momie", "clown": "un clown tueur", "fantome": "un fantôme",
       "alien": "un alien", "yeti": "un yéti"}


def fabriquer(out, choix, extrait=None):
    os.makedirs(out, exist_ok=True)
    m, a, w = choix
    phrases = [
        ("hook", "[mystérieux, tendu] Cette roue va choisir le monstre qui vient te tuer cette nuit."),
        ("r1", "[tendu, à voix basse] Voyons qui vient pour toi…"),
        ("m", "[choqué] " + C.MONSTRES[m][3]),
        ("fin", f"[tendu, à voix basse] Il est minuit, et {C.MONSTRES[m][4]} est devant ta porte. Est-ce que tu survis ?"),
        ("cta", "[enthousiaste] Réponds oui ou non en commentaire, et dis-moi quel monstre tu veux dans la prochaine roue. Abonne-toi pour savoir s'il va tomber !"),
    ]
    if extrait:
        phrases = phrases[:3]
    # 1. voix
    V = {}
    for i, (k, txt) in enumerate(phrases):
        f = os.path.join(out, f"v_{k}.mp3")
        if not os.path.exists(f):
            tts(txt, f)
        V[k] = (f, duree(f))
    # 2. planning : chaque roue tourne pendant que la voix l'annonce, la révélation suit l'arrêt
    P, T = {}, 0.15
    P["hook"] = T
    T += V["hook"][1] + .2
    rounds = []
    for rk, ik, cat, cle in (("r1", "m", C.MONSTRES, m),):
        if rk not in V:
            break
        P[rk] = T
        t_spin = T + .5
        t_stop = t_spin + SPIN
        P[ik] = t_stop + .75
        idx = list(cat).index(cle)
        n = len(cat)
        fin = 360 * 4 + (360 - idx * 360 / n) % 360 + random.uniform(-.3, .3) * 360 / n
        rounds.append(dict(debut=T, spin=t_spin, stop=t_stop, rev=P[ik], cat=cat, catk=ik, cle=cle, fin=fin,
                           titre={"m": "QUI VEUT TE TUER ?", "a": "QUI VIENT TE SAUVER ?", "w": "TON ARME ?"}[ik],
                           col={"m": (170, 20, 40), "a": (30, 110, 200), "w": (200, 110, 20)}[ik]))
        T = P[ik] + V[ik][1] + .35
    if "fin" in V:
        P["fin"] = T + .2
        T = P["fin"] + V["fin"][1] + .5
        P["cta"] = T
        T += V["cta"][1] + .6
    total = min(T, extrait) if extrait else T

    # 3. audio
    buf = np.zeros((int((total + 1) * SR), 2), np.float32)
    for k, (f, d) in V.items():
        poser(buf, wav(f), P[k], 1.0)
    amb = os.path.join(os.path.dirname(os.path.dirname(ICI)), "Bibliothèque animations 2D", "sfx_youtube", "vent_sombre.wav")
    if os.path.exists(amb):
        aa = wav(amb)
        poser(buf, np.tile(aa, (int(total * SR / len(aa)) + 2, 1)), 0, .05)
    poser(buf, wav(os.path.join(SONS, "tonnerre.wav")), 0, .15)
    clic = wav(os.path.join(SONS_R, "clic.wav"))[: int(.12 * SR)]
    for r in rounds:
        poser(buf, wav(os.path.join(SONS_R, "whoosh.wav")), r["debut"], .14)
        n = len(r["cat"])
        seg = 360 / n
        prev = 0
        for fi in range(int(SPIN * 200)):
            t = fi / 200
            k = int((angle_roue(t, r["fin"]) + seg / 2) // seg)
            if k != prev:
                poser(buf, clic, r["spin"] + t, .14)
                prev = k
        poser(buf, wav(os.path.join(SONS, "riser.wav"))[: int(SPIN * SR)], r["spin"], .09)
        poser(buf, wav(os.path.join(SONS, "impact.wav")), r["stop"], .22)
        cri = os.path.join(SONS, r["cle"] + ".wav")
        if os.path.exists(cri):
            poser(buf, wav(cri), r["stop"] + .05, .22)
    voix_mix = os.path.join(out, "audio.wav")
    pk = np.abs(buf).max() or 1
    (buf / max(1, pk / .95)).astype(np.float32).tofile(voix_mix + ".raw")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", voix_mix + ".raw",
                    "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), voix_mix], check=True)
    os.remove(voix_mix + ".raw")
    # sous-titres : voix seule
    vo = np.zeros_like(buf)
    for k, (f, d) in V.items():
        poser(vo, wav(f), P[k], 1.0)
    vo.astype(np.float32).tofile(os.path.join(out, "vo.raw"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", os.path.join(out, "vo.raw"),
                    os.path.join(out, "vo.wav")], check=True)
    os.remove(os.path.join(out, "vo.raw"))
    mots = mots_temps(os.path.join(out, "vo.wav"))

    # 4. images
    bg = fond()
    fl = fleche()
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", voix_mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", os.path.join(out, "short.mp4")], stdin=subprocess.PIPE)
    tous = list(C.MONSTRES.values())
    for fi in range(int(total * FPS)):
        t = fi / FPS
        frame = bg.copy()
        shake = 0
        cur = None
        for r in rounds:
            if r["debut"] <= t:
                cur = r
        if cur is None:  # ---- accroche : titre + défilé de tous les monstres
            k = ease_back(t / .45)
            ti = texte_img("EST-CE QUE TU", 92, fill=(255, 255, 255))
            ti2 = texte_img("SURVIVRAIS ?", 150, fill=(255, 40, 50))
            for im, y in ((ti, 470), (ti2, 590)):
                s = max(.05, k)
                im = im.resize((int(im.width * s), int(im.height * s)))
                frame.alpha_composite(im, (W // 2 - im.width // 2, y))
            off = (t * 260) % (len(tous) * 300)
            for i, (nom, col, fn, *_) in enumerate(tous * 3):
                x = int(i * 300 - off - 300)
                if -300 < x < W:
                    c = Image.new("RGBA", (270, 270), (0, 0, 0, 0))
                    ImageDraw.Draw(c).rounded_rectangle([0, 0, 269, 269], 36, fill=col, outline=(255, 255, 255), width=6)
                    c.alpha_composite(icone(fn, 240), (15, 15))
                    frame.alpha_composite(c, (x, 1000 + int(25 * math.sin(t * 4 + i))))
            if t < .25:
                frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), (1 - t / .25) * .8)
        else:
            r = cur
            n = len(r["cat"])
            seg = 360 / n
            ang = angle_roue(t - r["spin"], r["fin"])
            if t < r["rev"]:  # ---- la roue
                k = ease_back((t - r["debut"]) / .45)
                wim = roue_img(id(r["cat"]) and tuple(r["cat"].items()) and r["catk"]) if False else roue_img_cat(r["catk"])
                rot = wim.rotate(-ang, resample=Image.BICUBIC)
                s = max(.05, k)
                if s != 1:
                    rot = rot.resize((int(RW * s), int(RW * s)))
                frame.alpha_composite(rot, (W // 2 - rot.width // 2, CY - rot.height // 2))
                mo = moyeu() if s == 1 else moyeu().resize((max(1, int(150 * s)),) * 2)
                frame.alpha_composite(mo, (W // 2 - mo.width // 2, CY - mo.height // 2))
                frame.alpha_composite(fl, (W // 2 - 70, CY - RW // 2 - 70))
                b = bandeau(r["titre"], r["col"])
                frame.alpha_composite(b, (W // 2 - b.width // 2, 150))
                # nom de la case sous la flèche, en direct
                idx = int(((-ang) % 360 + seg / 2) // seg) % n
                nom = list(r["cat"].values())[idx][0]
                if t >= r["spin"]:
                    ni = texte_img(nom, 80, fill=JAUNE if t >= r["stop"] else (255, 255, 255))
                    frame.alpha_composite(ni, (W // 2 - ni.width // 2, CY + RW // 2 + 20))
                if r["stop"] <= t < r["stop"] + .35:
                    shake = (1 - (t - r["stop"]) / .35) * 22
            else:  # ---- révélation : carte géante + rayons
                e = t - r["rev"]
                ry = rayons().rotate(t * 25, resample=Image.BICUBIC)
                frame.alpha_composite(ry, (W // 2 - 800, 900 - 800))
                k = ease_back(e / .4)
                cd = carte(r["catk"], r["cle"])
                s = max(.05, .4 + .6 * k) * (1 + .03 * min(e, 3))
                cyc = 880
                if "fin" in P and t >= P["fin"] - .3:
                    kk = ease_out((t - P["fin"] + .3) / .5)
                    s *= 1 - .3 * kk
                    cyc = 880 - 160 * kk
                cd = cd.resize((int(cd.width * s), int(cd.height * s)))
                frame.alpha_composite(cd, (W // 2 - cd.width // 2, int(cyc - cd.height // 2)))
                b = bandeau(r["titre"], r["col"])
                frame.alpha_composite(b, (W // 2 - b.width // 2, 150))
                if "fin" in P and t >= P["fin"]:
                    k2 = ease_back((t - P["fin"]) / .4)
                    q = texte_img("TU SURVIS ?", 130, fill=(255, 40, 50))
                    q = q.resize((max(1, int(q.width * max(.05, k2))), max(1, int(q.height * max(.05, k2)))))
                    frame.alpha_composite(q, (W // 2 - q.width // 2, 1130))
                    for j, (lab, colb) in enumerate((("OUI", (40, 170, 70)), ("NON", (200, 30, 40)))):
                        kb = ease_back((t - P["fin"] - .3 - j * .15) / .35)
                        if kb > .05:
                            bt = bouton(lab, colb, kb)
                            frame.alpha_composite(bt, (W // 2 - 220 + j * 440 - bt.width // 2, 1340))
                if "cta" in P and t >= P["cta"]:
                    kc = ease_back((t - P["cta"]) / .35)
                    ab = bouton("S'ABONNER" if t < P["cta"] + V["cta"][1] - 1.6 else "ABONNÉ", (204, 0, 0) if t < P["cta"] + V["cta"][1] - 1.6 else (90, 90, 90), kc, 520)
                    frame.alpha_composite(ab, (W // 2 - ab.width // 2, 1720))
            if r["rev"] - .75 <= t < r["rev"] - .55:  # flash blanc à l'arrêt
                frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .45)
        if shake:
            frame = frame.transform((W, H), Image.AFFINE, (1, 0, shake * math.sin(t * 90), 0, 1, shake * math.cos(t * 70)))
        # sous-titres
        cm = [x for x in mots if x[1] - .03 <= t < x[2] + .2]
        if cm:
            mt = cm[-1]
            k = ease_back((t - mt[1]) / .12)
            mot = mt[0].upper().strip(",.!?:…")
            mot = {"LOUGAROU": "LOUP-GAROU", "LOUP-GAROUS": "LOUP-GAROU", "2": "DEUX", "3": "TROIS"}.get(mot, mot)
            im = mot_img(mot)
            im = im.resize((max(1, int(im.width * (.7 + .3 * k))), max(1, int(im.height * (.7 + .3 * k)))))
            frame.alpha_composite(im, (W // 2 - im.width // 2, 1590 - im.height // 2))
        proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()
    return os.path.join(out, "short.mp4")


def bouton(lab, col, k, w=360):
    im = Image.new("RGBA", (w, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 6, 124], 60, fill=col, outline=(255, 255, 255), width=6)
    d.text((w // 2, 66), lab, font=font(64), fill="white", anchor="mm")
    k = max(.05, k)
    return im.resize((int(w * k), int(130 * k)))


@functools.lru_cache(maxsize=4)
def roue_img_cat(k):
    return roue_img.__wrapped__({"m": C.MONSTRES, "a": C.ALLIES, "w": C.ARMES}[k])


if __name__ == "__main__":
    random.seed(7)
    ex = float(sys.argv[2]) if len(sys.argv) > 2 else None
    print(fabriquer(sys.argv[1], ("godzilla", "mamie", "tong"), ex))
