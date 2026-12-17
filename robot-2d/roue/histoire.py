"""Short complet : roue (1 monstre) -> mini-histoire 2D -> choix A/B figé (réponse en commentaire).
Usage : python -I histoire.py <dossier_sortie> [monstre]"""
import os, sys, math, random, functools, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageOps

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(os.path.dirname(ICI), "ville"))
sys.path.insert(0, ICI)
import episode as E
import creatures as C
import dessin
import scenes as SC
from voix import tts, duree

W, H, FPS, SR = E.W, E.H, E.FPS, E.SR
JAUNE = E.JAUNE

# ------------------------------------------------------------------ histoires (une par monstre)
HISTOIRES = {
    "godzilla": dict(
        scenes=[
            ("rue", "[calme, mystérieux] Il est minuit. Tu rentres chez toi, la rue est vide."),
            ("tremble", "[tendu] Puis le sol se met à trembler. Une fois… deux fois…"),
            ("apparait", "[effrayé] Derrière les immeubles, une tête gigantesque se lève."),
            ("rugit", "[intense, crié] Godzilla rugit, et toutes les vitres de la rue explosent !"),
            ("court", "[paniqué] Tu cours. Il est juste derrière toi. Il te reste deux options."),
            ("choix", "[tendu] A : tu fonces dans le métro. B : tu te caches dans la cave d'un immeuble."),
        ],
        A=("LE MÉTRO", "metro"), B=("LA CAVE", "cave"),
        cta="[enthousiaste] Alors, A ou B ? Réponds en commentaire, et dis-moi quel monstre tu veux dans la prochaine roue. Abonne-toi pour savoir s'il va tomber !",
    ),
}
TOI = dict(peau="#f2c9a0", haut="#c4302b", bas="#26304d", cheveux="#2b1d14", chaussures="#f4f1ea")


# ------------------------------------------------------------------ décor ville de nuit (3 couches)
def _svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">{body}</svg>'


@functools.lru_cache(maxsize=1)
def ciel():
    r = random.Random(3)
    et = "".join(f'<circle cx="{r.randint(0, 1080)}" cy="{r.randint(0, 900)}" r="{r.choice([1.5, 2, 2.5])}" fill="#fff" opacity="{r.uniform(.3, .9):.2f}"/>' for _ in range(80))
    return E.png(_svg(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a1c"/><stop offset="1" stop-color="#2a1d3e"/></linearGradient>'
                      f'<radialGradient id="l"><stop offset="0" stop-color="#fff6d8"/><stop offset=".3" stop-color="#ffe9a8" stop-opacity=".35"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient></defs>'
                      f'<rect width="1080" height="1920" fill="url(#g)"/>{et}<circle cx="820" cy="300" r="230" fill="url(#l)"/><circle cx="820" cy="300" r="80" fill="#fff3cf"/>'))


def _immeuble(x, y, w, h, col, r, fen=True, lum=.45):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h + 40}" fill="{col}" stroke="#05060c" stroke-width="5"/>'
    if fen:
        for fy in range(y + 30, y + h - 20, 62):
            for fx in range(x + 20, x + w - 40, 54):
                on = r.random() < lum
                s += f'<rect x="{fx}" y="{fy}" width="30" height="38" fill="{"#ffd77a" if on else "#141a30"}" opacity="{.95 if on else 1}"/>'
    return s


@functools.lru_cache(maxsize=1)
def loin():
    r = random.Random(5)
    s, x = "", -20
    while x < 1080:
        w = r.randint(130, 220)
        h = r.randint(420, 760)
        s += _immeuble(x, 1450 - h, w, h, r.choice(["#1a2140", "#1d1f38", "#222a4a"]), r, lum=.35)
        x += w + r.randint(-10, 6)
    return E.png(_svg(s))


@functools.lru_cache(maxsize=1)
def pres():
    r = random.Random(9)
    s = _immeuble(-40, 760, 300, 700, "#2c2f4a", r, lum=.5) + _immeuble(860, 700, 280, 760, "#33294a", r, lum=.5)
    s += '<rect x="0" y="1450" width="1080" height="120" fill="#3a3a48" stroke="#05060c" stroke-width="5"/>'
    s += '<rect x="0" y="1570" width="1080" height="350" fill="#22222b"/>'
    for x in range(-40, 1080, 200):
        s += f'<rect x="{x}" y="1735" width="110" height="18" fill="#d9d2a0" opacity=".7"/>'
    for x in (300, 780):
        s += (f'<rect x="{x}" y="1080" width="16" height="380" fill="#15161c"/><rect x="{x - 40}" y="1068" width="96" height="22" rx="8" fill="#15161c"/>'
              f'<ellipse cx="{x + 8}" cy="1100" rx="60" ry="16" fill="#ffe9a0" opacity=".85"/>'
              f'<path d="M{x - 52},1100 L{x + 68},1100 L{x + 160},1450 L{x - 144},1450 Z" fill="#ffe9a0" opacity=".08"/>')
    # voiture garée
    s += ('<g transform="translate(790,1470)"><path d="M0,70 L20,20 Q30,0 60,0 L190,0 Q215,0 230,25 L270,40 Q290,45 290,70 L290,95 L0,95 Z" fill="#2a6fd0" stroke="#05060c" stroke-width="6"/>'
          '<path d="M50,12 L120,12 L120,40 L36,40 Z M132,12 L190,12 Q205,12 215,40 L132,40 Z" fill="#9fd3f2" stroke="#05060c" stroke-width="4"/>'
          '<circle cx="60" cy="95" r="26" fill="#15161c" stroke="#05060c" stroke-width="5"/><circle cx="230" cy="95" r="26" fill="#15161c" stroke="#05060c" stroke-width="5"/>'
          '<circle cx="60" cy="95" r="10" fill="#888"/><circle cx="230" cy="95" r="10" fill="#888"/></g>')
    return E.png(_svg(s))


@functools.lru_cache(maxsize=32)
def toi(ouverts=True, bouche=0, bras="bas", emo="joie", h=430):
    im = E.png(dessin.bloc_svg(TOI, ouverts=ouverts, bouche=bouche, bras=bras, emo=emo))
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


@functools.lru_cache(maxsize=4)
def geant(cle, taille):
    return E.icone(C.MONSTRES[cle][2], taille)


# ------------------------------------------------------------------ cartes de choix + décompte
def _icone_choix(kind, s=260):
    if kind == "metro":
        b = (f'<rect x="20" y="20" width="220" height="220" rx="30" fill="#1f5fd0" stroke="#05060c" stroke-width="8"/>'
             f'<text x="130" y="175" font-size="170" font-family="Arial Black,Arial" font-weight="900" fill="#fff" text-anchor="middle">M</text>')
    else:
        b = (f'<rect x="40" y="20" width="180" height="230" rx="10" fill="#6b4a2a" stroke="#05060c" stroke-width="8"/>'
             f'<rect x="65" y="45" width="130" height="80" fill="#5a3a20" stroke="#05060c" stroke-width="4"/><rect x="65" y="140" width="130" height="90" fill="#5a3a20" stroke="#05060c" stroke-width="4"/>'
             f'<circle cx="185" cy="135" r="10" fill="#f2d24a"/>'
             f'<path d="M20,250 L60,250 L60,225 L100,225" stroke="#c9c9d6" stroke-width="10" fill="none"/>')
    return E.png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260" width="{s}" height="{s}">{b}</svg>')


@functools.lru_cache(maxsize=4)
def carte_choix(lettre, texte, kind):
    w, h = 470, 560
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (40, 120, 220) if lettre == "A" else (220, 60, 50)
    d.rounded_rectangle([6, 6, w - 6, h - 6], 40, fill=(20, 18, 30, 235), outline=col, width=12)
    d.ellipse([w // 2 - 60, 24, w // 2 + 60, 144], fill=col, outline=(255, 255, 255), width=6)
    d.text((w // 2, 86), lettre, font=E.font(90), fill="white", anchor="mm")
    ic = _icone_choix(kind, 240)
    im.alpha_composite(ic, (w // 2 - 120, 165))
    t = E.texte_img(texte, 58, fill=JAUNE, stroke=8)
    im.alpha_composite(t, (w // 2 - t.width // 2, 430))
    return im


def decompte(n, frac):
    s = 300
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, s - 10, s - 10], fill=(10, 8, 20, 200))
    col = (255, int(214 * (1 - frac)), int(10 * (1 - frac)))
    d.arc([22, 22, s - 22, s - 22], -90, -90 + 360 * (1 - frac), fill=col, width=26)
    k = E.ease_back(min(1, frac * 4))
    t = E.texte_img(str(n), int(150 * (.6 + .4 * k)), fill=(255, 255, 255))
    im.alpha_composite(t, (s // 2 - t.width // 2, s // 2 - t.height // 2))
    return im


def fige(img):
    g = ImageOps.grayscale(img.convert("RGB"))
    return ImageOps.colorize(g, (8, 10, 30), (190, 205, 240)).convert("RGBA")


# ------------------------------------------------------------------ fabrication
def fabriquer(out, m):
    os.makedirs(out, exist_ok=True)
    hist = HISTOIRES[m]
    nom = C.MONSTRES[m][0]
    phrases = [("hook", "[mystérieux, tendu] Cette roue choisit le monstre qui va te tuer."),
               ("r1", "[tendu, à voix basse] Voyons qui vient pour toi…"),
               ("m", "[choqué] " + C.MONSTRES[m][3])] + hist["scenes"] + [("cta", hist["cta"])]
    V = {}
    for k, txt in phrases:
        f = os.path.join(out, f"v_{k}.mp3")
        if not os.path.exists(f):
            tts(txt, f)
        V[k] = (f, duree(f))
    # planning
    P, T = {}, .3
    P["hook"] = T
    T += V["hook"][1] + .1
    P["r1"] = T + .4
    t_spin = T
    t_stop = t_spin + E.SPIN
    P["m"] = t_stop + .75
    n = len(C.MONSTRES)
    idx = list(C.MONSTRES).index(m)
    fin = 360 * 4 + (360 - idx * 360 / n) % 360 + random.uniform(-.3, .3) * 360 / n
    T = P["m"] + V["m"][1] + .4
    ordre = [k for k, _ in hist["scenes"]]
    for k in ordre:
        P[k] = T
        T += V[k][1] + (.6 if k in ("rugit", "apparait") else .25)
    t_dec = T  # décompte 3-2-1 (3 s de silence tendu)
    T += 3.2
    P["cta"] = T
    total = T + V["cta"][1] + .8
    fin_scene = {k: (ordre[i + 1] if i + 1 < len(ordre) else None) for i, k in enumerate(ordre)}

    # ---------------- audio (bruitages bas)
    buf = np.zeros((int((total + 1) * SR), 2), np.float32)
    for k, (f, d) in V.items():
        E.poser(buf, E.wav(f), P[k], 1.0)
    S = lambda nom_: os.path.join(E.SONS, nom_ + ".wav")
    R = lambda nom_: os.path.join(E.SONS_R, nom_ + ".wav")
    def sfx(f, t, v):
        if os.path.exists(f):
            E.poser(buf, E.wav(f), t, v)
    amb = os.path.join(os.path.dirname(os.path.dirname(ICI)), "Bibliothèque animations 2D", "sfx_youtube", "vent_sombre.wav")
    if os.path.exists(amb):
        aa = E.wav(amb)
        E.poser(buf, np.tile(aa, (int(total * SR / len(aa)) + 2, 1)), 0, .05)
    sfx(S("tonnerre"), 0, .15)
    sfx(R("whoosh"), P["r1"], .14)
    clic = E.wav(R("clic"))[: int(.12 * SR)]
    seg, prev = 360 / n, 0
    for fi in range(int(E.SPIN * 200)):
        t = fi / 200
        k = int((E.angle_roue(t, fin) + seg / 2) // seg)
        if k != prev:
            E.poser(buf, clic, t_spin + t, .14)
            prev = k
    sfx(S("riser"), t_spin, .09)
    sfx(S("impact"), t_stop, .22)
    sfx(S(m), t_stop + .05, .22)
    # histoire
    sfx(S("seisme"), P["tremble"], .22)
    sfx(S("seisme"), P["apparait"], .18)
    sfx(S(m), P["rugit"] + .1, .3)
    sfx(S("vitres"), P["rugit"] + .5, .22)
    sfx(S("alarme_voiture"), P["rugit"] + 1.0, .08)
    sfx(S("sirenes"), P["court"], .08)
    sfx(S("course"), P["court"], .16)
    sfx(R("whoosh"), t_dec - .3, .14)
    coeur = os.path.join(os.path.dirname(os.path.dirname(ICI)), "Bibliothèque animations 2D", "sfx_youtube", "coeur.wav")
    sfx(coeur, P["choix"], .22)
    for i in range(3):
        E.poser(buf, clic, t_dec + i, .2)
    sfx(S("impact"), t_dec + 3, .14)
    mix = os.path.join(out, "audio.wav")
    pk = np.abs(buf).max() or 1
    (buf / max(1, pk / .95)).astype(np.float32).tofile(mix + ".raw")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", mix + ".raw",
                    "-af", "loudnorm=I=-14:TP=-1.5", "-ar", str(SR), mix], check=True)
    os.remove(mix + ".raw")
    vo = np.zeros_like(buf)
    for k, (f, d) in V.items():
        E.poser(vo, E.wav(f), P[k], 1.0)
    vo.astype(np.float32).tofile(os.path.join(out, "vo.raw"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", os.path.join(out, "vo.raw"),
                    os.path.join(out, "vo.wav")], check=True)
    os.remove(os.path.join(out, "vo.raw"))
    mots = E.mots_temps(os.path.join(out, "vo.wav"))

    # ---------------- images
    bg, fl = E.fond(), E.fleche()
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", os.path.join(out, "short.mp4")], stdin=subprocess.PIPE)
    tous = list(C.MONSTRES.values())
    gel = None
    rnd = random.Random(2)
    eclats = [(rnd.uniform(0, W), rnd.uniform(700, 1400), rnd.uniform(-300, 300), rnd.uniform(-500, -100), rnd.uniform(8, 22)) for _ in range(70)]
    blinks = [1.1, 3.7, 6.2, 8.9]
    for fi in range(int(total * FPS)):
        t = fi / FPS
        shake = 0
        if t < P["m"] + V["m"][1] + .4:  # ===== partie roue (identique à la version validée)
            frame = bg.copy()
            if t < P["m"]:
                ang = E.angle_roue(t - t_spin, fin)
                s = max(.05, E.ease_back(t / .45))
                rot = E.roue_img_cat("m").rotate(-ang, resample=Image.BICUBIC)
                if s != 1:
                    rot = rot.resize((int(E.RW * s), int(E.RW * s)))
                frame.alpha_composite(rot, (W // 2 - rot.width // 2, E.CY - rot.height // 2))
                mo = E.moyeu() if s == 1 else E.moyeu().resize((max(1, int(150 * s)),) * 2)
                frame.alpha_composite(mo, (W // 2 - mo.width // 2, E.CY - mo.height // 2))
                frame.alpha_composite(fl, (W // 2 - 70, E.CY - E.RW // 2 - 70))
                b = E.bandeau("QUI VEUT TE TUER ?", (170, 20, 40))
                frame.alpha_composite(b, (W // 2 - b.width // 2, 150))
                if t >= t_spin:
                    i2 = int(((-ang) % 360 + seg / 2) // seg) % n
                    ni = E.texte_img(tous[i2][0], 80, fill=JAUNE if t >= t_stop else (255, 255, 255))
                    frame.alpha_composite(ni, (W // 2 - ni.width // 2, E.CY + E.RW // 2 + 20))
                if t_stop <= t < t_stop + .35:
                    shake = (1 - (t - t_stop) / .35) * 22
                if t_stop <= t < t_stop + .2:
                    frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .45)
            else:
                e = t - P["m"]
                frame.alpha_composite(E.rayons().rotate(t * 25, resample=Image.BICUBIC), (W // 2 - 800, 100))
                cd = E.carte("m", m)
                s = max(.05, .4 + .6 * E.ease_back(e / .4)) * (1 + .03 * e)
                cd = cd.resize((int(cd.width * s), int(cd.height * s)))
                frame.alpha_composite(cd, (W // 2 - cd.width // 2, 880 - cd.height // 2))
                b = E.bandeau("QUI VEUT TE TUER ?", (170, 20, 40))
                frame.alpha_composite(b, (W // 2 - b.width // 2, 150))
        elif t < t_dec:  # ===== mini-histoire
            sc = max((k for k in ordre if P[k] <= t + .01), key=lambda k: P[k], default=ordre[0])
            e = t - P[sc]
            nx = fin_scene[sc]
            frame, shake = SC.image(m, sc, e, (P[nx] if nx else t_dec) - P[sc], t, P)
            # étiquette A/B pendant la phrase du choix
            if sc == "choix":
                for j, (lt, (tx, kd)) in enumerate((("A", hist["A"]), ("B", hist["B"]))):
                    kb = E.ease_back((e - j * V["choix"][1] * .48) / .35)
                    if kb > .05:
                        cc = carte_choix(lt, tx, kd)
                        cc = cc.resize((int(cc.width * kb * .8), int(cc.height * kb * .8)))
                        frame.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 330))
            gel = frame
        else:  # ===== image figée + décompte + appel à commenter
            if not isinstance(gel, tuple):
                gel = (fige(gel), gel)
            frame = gel[0].copy()
            for j, (lt, (tx, kd)) in enumerate((("A", hist["A"]), ("B", hist["B"]))):
                cc = carte_choix(lt, tx, kd)
                pul = 1 + .04 * math.sin(t * 6 + j * 3)
                cc = cc.resize((int(cc.width * .8 * pul), int(cc.height * .8 * pul)))
                frame.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 330))
            if t < t_dec + 3:
                i_ = int(t - t_dec)
                dc = decompte(3 - i_, (t - t_dec) - i_)
                frame.alpha_composite(dc, (W // 2 - 150, 900))
            else:
                k = E.ease_back((t - t_dec - 3) / .4)
                q = E.texte_img("A OU B ?", 150, fill=JAUNE)
                q = q.resize((max(1, int(q.width * max(.05, k))), max(1, int(q.height * max(.05, k)))))
                frame.alpha_composite(q, (W // 2 - q.width // 2, 930))
                q2 = E.texte_img("RÉPONDS EN COMMENTAIRE", 62, fill=(255, 255, 255))
                frame.alpha_composite(q2, (W // 2 - q2.width // 2, 1110))
                if t >= P["cta"]:
                    ab_ok = t >= P["cta"] + V["cta"][1] - 1.6
                    ab = E.bouton("ABONNÉ" if ab_ok else "S'ABONNER", (90, 90, 90) if ab_ok else (204, 0, 0), E.ease_back((t - P["cta"]) / .35), 520)
                    frame.alpha_composite(ab, (W // 2 - ab.width // 2, 1720))
        if shake:
            frame = frame.transform((W, H), Image.AFFINE, (1, 0, shake * math.sin(t * 90), 0, 1, shake * math.cos(t * 70)))
        cm = [x for x in mots if x[1] - .03 <= t < x[2] + .2]
        if cm:
            mt = cm[-1]
            k = E.ease_back((t - mt[1]) / .12)
            mot = mt[0].upper().strip(",.!?:…")
            im = E.mot_img(mot)
            im = im.resize((max(1, int(im.width * (.7 + .3 * k))), max(1, int(im.height * (.7 + .3 * k)))))
            frame.alpha_composite(im, (W // 2 - im.width // 2, 1590 - im.height // 2))
        proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()
    return os.path.join(out, "short.mp4"), total


if __name__ == "__main__":
    random.seed(7)
    print(fabriquer(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "godzilla"))
