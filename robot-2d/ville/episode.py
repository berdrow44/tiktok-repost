"""Fabrique un épisode Short « Dans cette ville » à partir d'un contenu choisi par donnees.prochain()."""
import os, io, sys, math, json, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "robot"))
import dessin, batiments
from short import (W, H, FPS, SONS, png, fond, font, compteur, mot_img, bouton_abonne, bulle, ease_back, mots_temps)
from voix import tts, duree

# Plusieurs tournures pour ne pas répéter exactement la même vidéo
HOOK_HAB = ["[enthousiaste] Nouvel habitant dans la ville : {pseudo} !", "[enthousiaste] {pseudo} vient d'emménager dans la ville !",
            "[surpris, enthousiaste] Un nouvel habitant est arrivé : {pseudo} !", "[joyeux] Bienvenue à {pseudo}, notre nouvel habitant !"]
MILIEU_HAB = ["[amusé] Son rêve : devenir {metier}. Alors voici {batiment} !", "[enthousiaste] Son métier : {metier}. Alors j'ai construit {batiment} !",
              "[amusé] Son métier ? {metier}. Et voilà {batiment} !"]
HOOK_MAIRE = ["[mystérieux, amusé] Dans cette ville, il n'y a que {n} habitants.", "[triste, amusé] Le maire attend toujours ses habitants.",
              "[mystérieux] Cette ville est presque vide."]
HOOK_MAIRE_1 = ["[mystérieux, amusé] Dans cette ville, il n'y a qu'un seul habitant : le maire.", "[triste, amusé] Le maire est toujours tout seul dans sa ville."]
MILIEU_MAIRE = ["[amusé] Alors en attendant, il construit {batiment} tout seul.", "[amusé] Du coup, il a construit {batiment} lui-même."]
CTA = ["[enthousiaste, joyeux] Abonne-toi pour devenir habitant, et dis-moi en commentaire ce que je construis !",
       "[enthousiaste] Un abonné, c'est un habitant. Abonne-toi, et dis-moi en commentaire ton métier !",
       "[enthousiaste, joyeux] Abonne-toi, et écris en commentaire ce que tu veux construire dans la ville !"]


@functools.lru_cache(maxsize=64)
def _perso(cle_json, ouverts, bouche, bras, h):
    p = json.loads(cle_json)
    im = png(dessin.bloc_svg(p, ouverts=ouverts, bouche=bouche, bras=bras))
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)


def perso(p, *a):
    return _perso(json.dumps(p, sort_keys=True), *a)


def facade(c):
    p = {"couleur": c.get("couleur", "#d62f2f")}
    im = png(batiments.facade_svg(c["type"], p, seed=hash(c["enseigne"]) % 1000))
    x, y, w, h = batiments.BANDEAU.get(c["type"], batiments.BANDEAU["boutique"])
    d = ImageDraw.Draw(im)
    txt = c["enseigne"].upper()[:16]
    sz = 88
    while sz > 30 and d.textlength(txt, font=font(sz)) > w - 40:
        sz -= 4
    col = batiments.COULEUR_TEXTE.get(c["type"], "#ffffff")
    d.text((x + w / 2, y + h / 2 + 4), txt, font=font(sz), fill=col, anchor="mm",
           stroke_width=0 if col != "#ffffff" else 4, stroke_fill="#2b2622")
    return im


def panneau_nom(metier, pseudo):
    im = Image.new("RGBA", (560, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([90, 230, 120, 520], fill="#6b4a2f", outline="#2b2622", width=4)
    d.rectangle([440, 230, 470, 520], fill="#6b4a2f", outline="#2b2622", width=4)
    d.rounded_rectangle([10, 10, 550, 260], 18, fill="#6b4a2f", outline="#2b2622", width=6)
    d.rounded_rectangle([28, 28, 532, 242], 12, fill="#f4f1ea")
    d.rounded_rectangle([28, 28, 532, 100], 12, fill="#e67e22")
    m = metier.upper()[:18]
    sz = 46
    while sz > 24 and d.textlength(m, font=font(sz)) > 480:
        sz -= 2
    d.text((280, 66), m, font=font(sz), fill="white", anchor="mm")
    p = pseudo if pseudo.startswith("@") else "@" + pseudo
    sz = 52
    while sz > 22 and d.textlength(p, font=font(sz)) > 480:
        sz -= 2
    d.text((280, 172), p, font=font(sz), fill="#2b2622", anchor="mm")
    return im


@functools.lru_cache(maxsize=1)
def panneau_bienvenue():
    im = Image.new("RGBA", (800, 960), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in (150, 616):
        d.rectangle([x, 560, x + 34, 940], fill="#6b4a2f", outline="#2b2622", width=5)
    d.rounded_rectangle([40, 60, 760, 600], 24, fill="#6b4a2f", outline="#2b2622", width=6)
    d.rounded_rectangle([66, 86, 734, 574], 14, fill="#1f6b3a", outline="#f4f1ea", width=6)
    for t, y, sz in (("BIENVENUE !", 180, 74), ("1 ABONNÉ", 300, 100), ("=", 380, 70), ("1 HABITANT", 480, 100)):
        d.text((400, y), t, font=font(sz), fill="#f4f1ea", anchor="mm")
    return im


def script(c, n):
    r = random.Random(n * 7 + 1)
    if c["genre"] == "habitant":
        l1 = r.choice(HOOK_HAB).format(pseudo=c["pseudo_lu"])
        l2 = r.choice(MILIEU_HAB).format(metier=c["metier"], batiment=c["batiment"])
    else:
        l1 = r.choice(HOOK_MAIRE_1 if n <= 1 else HOOK_MAIRE).format(n=n)
        l2 = r.choice(MILIEU_MAIRE).format(batiment=c["batiment"])
    return [("arrivee", l1), ("construction", l2), ("cta", r.choice(CTA))]


def fabriquer(c, n_avant, out):
    """c : contenu (donnees.prochain). n_avant : habitants avant l'épisode. Renvoie le chemin du MP4."""
    os.makedirs(out, exist_ok=True)
    n_apres = n_avant + (1 if c["genre"] == "habitant" else 0)
    phrases = script(c, n_avant)
    pistes, t = [], 0.0
    for i, (cle, txt) in enumerate(phrases):
        f = os.path.join(out, f"v{i}.mp3")
        tts(txt, f)
        d = duree(f)
        pistes.append((cle, f, t, d))
        t += d + 0.1
    total = t + 0.5
    voix = os.path.join(out, "voix.wav")
    ins, mix = [], ""
    for i, (_, f, t0, _) in enumerate(pistes):
        ins += ["-i", f]
        mix += f"[{i}:a]adelay={int(t0 * 1000)}|{int(t0 * 1000)},aresample=48000[a{i}];"
    mix += "".join(f"[a{i}]" for i in range(len(pistes))) + f"amix=inputs={len(pistes)}:normalize=0,apad,atrim=0:{total:.2f}[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", mix, "-map", "[v]", "-ac", "2", voix], check=True)
    mots = mots_temps(voix, "")
    P = {k: (t0, d) for k, _, t0, d in pistes}

    maire = dessin.PERSOS["maire"]
    hab = batiments.habitant(c.get("auteur", "maire"), c.get("metier", "")) if c["genre"] == "habitant" else maire
    fac = facade(c)
    pan_nom = panneau_nom(c["metier"], c.get("auteur", "")) if c["genre"] == "habitant" else None
    t_cpt = P["arrivee"][0] + P["arrivee"][1] * .55
    t_fac = P["construction"][0] + .15
    t_cta = P["cta"][0]
    t_clic = t_cta + 1.0
    sfx = [("whoosh", 0.0, .4), ("whoosh", P["construction"][0] - .05, .45), ("riser", t_fac - 1.4, .45),
           ("boom", t_fac + .35, .6), ("shine", t_fac + .5, .4), ("whoosh", t_cta - .05, .4),
           ("clic", t_clic, .9), ("pop", t_clic + .9, .6)]
    if c["genre"] == "habitant":
        sfx += [("pop", t_cpt, .7), ("pop", t_fac + .9, .6)]

    bg = fond()
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                             "-pix_fmt", "yuv420p", os.path.join(out, "images.mp4")], stdin=subprocess.PIPE)
    rnd = random.Random(n_avant)
    blinks = sorted(rnd.uniform(0, total) for _ in range(int(total / 2.5) + 1))
    for fi in range(int(total * FPS)):
        t = fi / FPS
        img = bg.copy()
        ouv = not any(b <= t < b + .12 for b in blinks)
        parle = int(abs(math.sin(t * 13)) * 2.4) if any(P[k][0] <= t < P[k][0] + P[k][1] for k in P) else 0
        cx = dessin.DW / 2
        if t < P["construction"][0]:  # arrivée dans la rue
            e = t / P["construction"][0]
            z = 1.3 + .15 * e
            if c["genre"] == "habitant":
                sm = perso(maire, ouv, 0, "haut" if (t % 1.0) < .5 else "bas", 620)
                img.alpha_composite(sm, (170, dessin.SOL - sm.height + 10))
                k = min(1, t / 1.2)
                x = int(1300 - (1300 - 640) * (1 - (1 - k) ** 3))
                sh = perso(hab, ouv, parle, "haut" if k >= 1 else "bas", 640)
                img.alpha_composite(sh, (x - sh.width // 2 + 90, dessin.SOL - sh.height + 10 - int(abs(math.sin(t * 9)) * 18 * (1 - k))))
            else:
                sm = perso(maire, ouv, parle, "bas", 760)
                img.alpha_composite(sm, (int(dessin.DW / 2 - sm.width / 2), dessin.SOL - sm.height + 10))
            cy = dessin.SOL - .3 * dessin.DH / z
        elif t < t_cta:  # le bâtiment tombe, le personnage devant, le panneau à son nom
            k = ease_back((t - t_fac) / .5)
            fw = 960
            fh = int(fac.height * fw / fac.width)
            fy = int(dessin.SOL - fh + 60 - (1 - min(1, k)) * 1400 + (k - 1) * 40)
            img.alpha_composite(fac.resize((fw, fh)), (int(dessin.DW / 2 - fw / 2), fy))
            sp = perso(hab, ouv, parle, "haut" if (t - t_fac) % 1.4 < .7 else "bas", 600)
            img.alpha_composite(sp, (150, dessin.SOL - sp.height + 120))
            if pan_nom is not None and t >= t_fac + .9:
                kk = ease_back((t - t_fac - .9) / .35)
                pn = pan_nom.resize((max(1, int(400 * kk)), max(1, int(371 * kk))))
                img.alpha_composite(pn, (int(760 - pn.width / 2), dessin.SOL - pn.height + 110))
            z = 1.05 + .06 * min(1, max(0, (t - t_fac) / 2))
            cy = dessin.SOL - .36 * dessin.DH / z
        else:  # appel à l'action devant le panneau BIENVENUE
            pb = panneau_bienvenue().resize((470, 564))
            img.alpha_composite(pb, (560, dessin.SOL - 564 + 40))
            sp = perso(maire, ouv, parle, "pointe" if t < t_clic + .9 else "haut", 700)
            img.alpha_composite(sp, (190, dessin.SOL - sp.height + 10))
            z = 1.35
            cy = dessin.SOL - .3 * dessin.DH / z
        cw, ch = dessin.DW / 1.1 / z, dessin.DH / 1.1 / z
        frame = img.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)
        if t_fac + .35 <= t < t_fac + .65:
            a = (1 - (t - t_fac - .35) / .3) * 14
            frame = frame.transform((W, H), Image.AFFINE, (1, 0, a * math.sin(t * 90), 0, 1, a * math.cos(t * 70)))
        n_aff = n_apres if t >= t_cpt else n_avant
        cp = compteur(max(1, n_aff))
        if c["genre"] == "habitant" and t_cpt <= t < t_cpt + .3:
            k = 1 + .25 * math.sin((t - t_cpt) / .3 * math.pi)
            cp = cp.resize((int(300 * k), int(150 * k)))
        frame.alpha_composite(cp, (W // 2 - cp.width // 2, 120))
        if t >= t_cta:
            k = ease_back((t - t_cta) / .35)
            b = bouton_abonne(t >= t_clic, max(.05, k))
            frame.alpha_composite(b, (W // 2 - b.width // 2, 1560))
        if t >= t_clic + .9:
            k = ease_back((t - t_clic - .9) / .35)
            bl = bulle().resize((int(760 * max(.05, k)), int(230 * max(.05, k))))
            frame.alpha_composite(bl, (W // 2 - bl.width // 2 + 60, 330))
        cur = [m for m in mots if m[1] - .03 <= t < m[2] + .25]
        if cur:
            mt = cur[-1]
            w = mt[0].upper().strip(",.!?:;")
            if w:
                k = ease_back((t - mt[1]) / .12)
                im = mot_img(w)
                im = im.resize((max(1, int(im.width * (.7 + .3 * k))), max(1, int(im.height * (.7 + .3 * k)))))
                frame.alpha_composite(im, (W // 2 - im.width // 2, 1380 - im.height // 2))
        proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()

    ins, mix = ["-i", voix], "[0:a]volume=1.6[v0];"
    for j, (nom, t0, vol) in enumerate(sfx, 1):
        ins += ["-i", os.path.join(SONS, nom + ".wav")]
        ms = max(0, int(t0 * 1000))
        mix += f"[{j}:a]aresample=48000,volume={vol},adelay={ms}|{ms}[s{j}];"
    musique = os.path.join(SONS, "musique.wav")
    nb = len(sfx) + 1
    if os.path.exists(musique):
        ins += ["-stream_loop", "-1", "-i", musique]
        mix += f"[{nb}:a]aresample=48000,volume=0.07,atrim=0:{total:.2f}[m];"
        nb += 1
    mix += "[v0]" + "".join(f"[s{j}]" for j in range(1, len(sfx) + 1)) + ("[m]" if nb > len(sfx) + 1 else "") + \
        f"amix=inputs={nb}:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]"
    final = os.path.join(out, "short.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-i", os.path.join(out, "images.mp4"),
                    "-filter_complex", mix, "-map", f"{nb}:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    return final, phrases
