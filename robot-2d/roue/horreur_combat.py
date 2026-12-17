"""Short « 2 roues » : en haut le monstre qui veut te tuer, en bas celui qui vient te sauver -> VS -> combat 2D -> choix A/B figé.
Usage : python -I combat.py <dossier_sortie> [tueur] [sauveur]"""
import os, sys, math, random, functools, subprocess
import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(os.path.dirname(ICI), "ville"))
sys.path.insert(0, ICI)
import episode as E
import creatures as C
import monstres as MO
import histoire as HI
import horreur as HZ
import horreur_scenes as CS
from voix import tts, duree

W, H, FPS, SR = E.W, E.H, E.FPS, E.SR
JAUNE = E.JAUNE
C.ALLIES = HZ.SAUVEURS
C.MONSTRES = HZ.TUEURS
TUEURS = HZ.TUEURS
RW2 = 700
CY1, CY2 = 560, 1400
SP1, SP2 = 3.0, 3.8

COMBATS = {
    ("shin_godzilla", "predator"): dict(
        scenes=[
            ("port", "[chuchoté, inquiétant] Trois heures du matin. Le port est plongé dans le noir."),
            ("eau", "[angoissé, à voix basse] Sous l'eau… quelque chose respire."),
            ("sort", "[terrifié] Shin Godzilla sort lentement de l'eau… et il te fixe."),
            ("souffle", "[horrifié] Son dos s'illumine… sa gueule s'ouvre en deux."),
            ("arrive", "[chuchoté, tendu] Puis trois points rouges apparaissent sur sa tête… Le Predator est là."),
            ("face", "[tendu, lent] Les deux monstres se fixent…"),
            ("combat", "[intense] Le Predator bondit et lui plante ses lames dans le cou !"),
            ("rayon", "[horrifié] Mais Shin Godzilla ouvre la gueule… et le désintègre d'un seul rayon."),
            ("tour", "[chuchoté, terrifié] Il ne reste que son masque et son arme… Et maintenant, il se tourne vers toi."),
            ("choix", "[tendu] A : tu plonges dans l'eau pour te cacher. B : tu prends l'équipement du Predator pour te battre."),
        ],
        A=("PLONGER", "eau"), B=("SON ARMURE", "ic:predator"),
        cta="[sombre, inquiétant] Choisis en commentaire : le plus voté décide de la suite. Abonne-toi… si t'oses.",
    ),
}

_ic0 = HI._icone_choix


def _icone(kind, s=260):
    if kind == "eau":
        b = "".join(f'<path d="M10,{90 + i * 50} q30,-26 60,0 t60,0 t60,0 t60,0" stroke="#5ab0ff" stroke-width="16" fill="none" stroke-linecap="round"/>' for i in range(3))
        b += '<path d="M120,30 l-14,40 l28,0 Z" fill="#cfe8ff"/>'
        return E.png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260" width="{s}" height="{s}">{b}</svg>')
    if kind.startswith("ic:"):
        return E.icone({**HZ.TUEURS, **HZ.SAUVEURS}[kind[3:]][2], s)
    if kind == "barre":
        b = ('<rect x="30" y="115" width="200" height="30" rx="12" fill="#9aa0aa" stroke="#05060c" stroke-width="8" transform="rotate(-35 130 130)"/>'
             '<path d="M150,190 Q170,150 210,160 Q240,180 220,220 Q190,250 150,230 Z" fill="#7fd05a" stroke="#05060c" stroke-width="7"/>')
        return E.png(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 260" width="{s}" height="{s}">{b}</svg>')
    return _ic0(kind, s)


HI._icone_choix = _icone


@functools.lru_cache(maxsize=2)
def roue(cat_key):
    cat = TUEURS if cat_key == "m" else HZ.SAUVEURS
    return E.roue_img.__wrapped__(cat).resize((RW2, RW2), Image.LANCZOS)


@functools.lru_cache(maxsize=4)
def carte(cat_key, cle, s):
    c = E.carte(cat_key, cle)
    return c.resize((int(c.width * s / 100), int(c.height * s / 100)), Image.LANCZOS)


def ang(t, fin, sp):
    u = max(0, min(1, t / sp))
    return fin * (1 - (1 - u) ** 3)


def fin_angle(cat, cle, tours):
    n = len(cat)
    idx = list(cat).index(cle)
    return 360 * tours + (360 - idx * 360 / n) % 360 + random.uniform(-.3, .3) * 360 / n


def fabriquer(out, m, s):
    os.makedirs(out, exist_ok=True)
    hist = COMBATS[(m, s)]
    phrases = [("hook", "[chuchoté, inquiétant] Celle-là choisit qui veut te tuer… celle-là, qui vient te sauver."),
               ("rv", f"[effrayé] {TUEURS[m][4]} veut te tuer… {HZ.SAUVEURS[s][4]} veut te protéger.")] + hist["scenes"] + [("cta", hist["cta"])]
    V = {}
    for k, txt in phrases:
        f = os.path.join(out, f"v_{k}.mp3")
        if not os.path.exists(f):
            tts(txt, f)
        fw = f[:-4] + "_c.wav"   # blancs retirés au début et à la fin
        if not os.path.exists(fw):
            sr_ = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-af", f"{sr_},areverse,{sr_},areverse", fw], check=True)
        V[k] = (fw, duree(fw))
    # ---------------- planning
    P = {"hook": .15}
    spin1 = spin2 = P["hook"] + V["hook"][1] * .3
    stop1, stop2 = spin1 + SP1, spin2 + SP2
    P["rv"] = stop1 + .1
    t_vs = max(stop2 + .4, P["rv"] + V["rv"][1] + .05)
    T = t_vs + .9
    ordre = [k for k, _ in hist["scenes"]]
    for k in ordre:
        P[k] = T
        T += V[k][1] + (.25 if k in ("sort", "hulk", "combat") else .08)
    t_dec = T
    T += 3.0
    P["cta"] = T
    total = T + V["cta"][1] + .4
    fin_scene = {k: (ordre[i + 1] if i + 1 < len(ordre) else None) for i, k in enumerate(ordre)}
    fin1 = fin_angle(TUEURS, m, 4)
    fin2 = fin_angle(HZ.SAUVEURS, s, 3)

    d_ = lambda k: P[fin_scene[k]] - P[k] if fin_scene[k] else t_dec - P[k]
    # ---------------- audio
    buf = np.zeros((int((total + 1) * SR), 2), np.float32)
    for k, (f, d) in V.items():
        E.poser(buf, E.wav(f), P[k], 1.0)
    S = lambda n_: os.path.join(E.SONS, n_ + ".wav")
    R = lambda n_: os.path.join(E.SONS_R, n_ + ".wav")

    def sfx(f, t, v, dmax=None):
        if os.path.exists(f):
            a = E.wav(f)
            if dmax:
                a = a[: int(dmax * SR)]
            E.poser(buf, a, t, v)
    LIB = os.path.join(os.path.dirname(os.path.dirname(ICI)), "Bibliothèque animations 2D", "sfx_youtube")
    amb = os.path.join(LIB, "vent_sombre.wav")
    if os.path.exists(amb):
        aa = E.wav(amb)
        E.poser(buf, np.tile(aa, (int(total * SR / len(aa)) + 2, 1)), 0, .09)
    sfx(S("tonnerre"), 0, .15)
    clic = E.wav(R("clic"))[: int(.12 * SR)]
    for t0, fin, sp, n in ((spin1, fin1, SP1, len(TUEURS)), (spin2, fin2, SP2, len(HZ.SAUVEURS))):
        seg, prev = 360 / n, 0
        for fi in range(int(sp * 200)):
            k = int((ang(fi / 200, fin, sp) + seg / 2) // seg)
            if k != prev:
                E.poser(buf, clic, t0 + fi / 200, .13)
                prev = k
        sfx(S("riser"), t0, .08, sp)
        sfx(R("whoosh"), t0 - .2, .12)
        sfx(S("impact"), t0 + sp, .2)
    sfx(S(m), stop1 + .05, .2)
    sfx(S(s), stop2 + .05, .2)
    sfx(S("riser"), t_vs - 1.2, .1, 1.3)
    sfx(S("impact"), t_vs + .15, .22)
    sfx(S("impact"), t_vs + .45, .22)
    sfx(S("riser"), P["souffle"], .1)
    sfx(S("riser"), P["face"], .1)
    sfx(S("riser"), P["choix"], .1)
    sfx(S("gresillement"), P["port"], .1)
    sfx(os.path.join(LIB, "coeur.wav"), P["eau"], .2)
    sfx(os.path.join(LIB, "parasites_tel.wav"), P["eau"] + d_("eau") * .5, .05)
    sfx(S("seisme"), P["sort"], .12)
    sfx(S("plouf"), P["sort"], .14)
    sfx(S("stinger"), P["sort"] + d_("sort") * .55, .3)
    sfx(S(m), P["sort"] + d_("sort") * .56, .22)
    sfx(S("charge"), P["souffle"], .14)
    sfx(S("predator_clic"), P["arrive"] + d_("arrive") * .1, .25)
    sfx(S("stinger"), P["arrive"] + d_("arrive") * .75, .25)
    sfx(S(s), P["arrive"] + d_("arrive") * .76, .2)
    sfx(S("lame"), P["face"] + d_("face") * .1, .25)
    sfx(S("gresillement"), P["face"], .1)
    sfx(S(m), P["face"] + d_("face") * .35, .14)
    sfx(R("whoosh"), P["combat"], .18)
    sfx(S("lame"), P["combat"] + d_("combat") * .4, .28)
    sfx(S("coup_poing"), P["combat"] + d_("combat") * .42, .25)
    sfx(S(m), P["combat"] + d_("combat") * .5, .25)
    sfx(S("crash_metal"), P["combat"] + d_("combat") * .9, .2)
    sfx(S("charge"), P["rayon"], .2)
    sfx(S("riser"), P["rayon"], .1)
    sfx(S("impact"), P["rayon"] + d_("rayon") * .38, .3)
    sfx(S("stinger"), P["rayon"] + d_("rayon") * .38, .22)
    sfx(S("seisme"), P["tour"] + d_("tour") * .4, .12)
    sfx(S("stinger"), P["tour"] + d_("tour") * .7, .22)
    sfx(S("predator_clic"), P["choix"], .12)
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
    FIX = {"porc": "port", "porc.": "port.", "prédateur": "Predator", "prédateur.": "Predator."}
    mots = [(FIX.get(x[0].strip().lower(), x[0]),) + tuple(x[1:]) for x in mots]

    # ---------------- images
    bg, fl, mo = E.fond(), E.fleche(), E.moyeu().resize((110, 110))
    fl = fl.resize((100, 107))
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", os.path.join(out, "short.mp4")], stdin=subprocess.PIPE)
    b1 = E.bandeau("QUI VEUT TE TUER ?", (170, 20, 40))
    b2 = E.bandeau("QUI VIENT TE SAUVER ?", (30, 140, 50))
    gel = None
    for fi in range(int(total * FPS)):
        t = fi / FPS
        shake = 0
        sub_y = 790
        if t < t_vs:  # ===== les 2 roues
            frame = bg.copy()
            actif = 0
            for num, cy, ck, cle, sp0, sp, fin, bn in ((1, CY1, "m", m, spin1, SP1, fin1, b1), (2, CY2, "a", s, spin2, SP2, fin2, b2)):
                a_ = ang(t - sp0, fin, sp) if t >= sp0 else 0
                k = 1.0
                if t < .45:
                    k *= max(.05, E.ease_back(t / .45 + (.0 if num == 1 else -.15)))
                if sp0 <= t < sp0 + sp:
                    k *= 1 + .04 * math.sin((t - sp0) / sp * math.pi)
                r = roue(ck).rotate(-a_, resample=Image.BICUBIC)
                if k != 1:
                    r = r.resize((max(1, int(RW2 * k)),) * 2)
                if False:
                    sh = Image.new("RGBA", r.size, (0, 0, 0, 0))
                    sh.putalpha(r.getchannel("A").point(lambda v: v * .45))
                    r.alpha_composite(sh)
                frame.alpha_composite(r, (W // 2 - r.width // 2, cy - r.height // 2))
                frame.alpha_composite(mo, (W // 2 - 55, cy - 55))
                frame.alpha_composite(fl, (W // 2 - 50, cy - int(RW2 * k) // 2 - 55))
                frame.alpha_composite(bn, (W // 2 - bn.width // 2, cy - RW2 // 2 - 150 if num == 1 else cy - RW2 // 2 - 135))
                st_ = sp0 + sp
                if t >= st_:
                    kk = E.ease_back((t - st_) / .35)
                    if kk > .05:
                        c = carte(ck, cle, 62)
                        c = c.resize((max(1, int(c.width * kk)), max(1, int(c.height * kk))))
                        frame.alpha_composite(c, (W // 2 - c.width // 2, cy - c.height // 2))
                if st_ <= t < st_ + .35:
                    shake = (1 - (t - st_) / .35) * 20
            for st_ in (stop1, stop2):
                if st_ <= t < st_ + .2:
                    frame = Image.blend(frame, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .4)
            sub_y = 1835
        elif t < P[ordre[0]]:  # ===== VS
            e = t - t_vs
            frame = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            d = ImageDraw.Draw(frame)
            d.polygon([(0, 0), (W, 0), (W, 820), (0, 1100)], fill=(150, 20, 35))
            d.polygon([(0, 1100), (W, 820), (W, H), (0, H)], fill=(25, 120, 45))
            for j, (ck, cle, x0, y0) in enumerate((("m", m, 300, 560), ("a", s, 780, 1380))):
                kk = E.ease_out(min(1, max(0, (e - j * .3) / .25)), 3)
                c = carte(ck, cle, 70)
                x = (-600 if j == 0 else W + 600) + ((x0 - (-600 if j == 0 else W + 600)) * kk)
                frame.alpha_composite(c, (int(x - c.width / 2), int(y0 - c.height / 2)))
                if 0 < e - j * .3 - .25 < .2:
                    shake = 18
            if e > .55:
                kv = E.ease_back((e - .55) / .3)
                v = E.texte_img("VS", 260, fill=JAUNE, stroke=14)
                v = v.resize((max(1, int(v.width * kv)), max(1, int(v.height * kv))))
                frame.alpha_composite(v, (W // 2 - v.width // 2, 960 - v.height // 2))
        elif t < t_dec:  # ===== combat
            sc = max((k for k in ordre if P[k] <= t + .01), key=lambda k: P[k])
            e = t - P[sc]
            nx = fin_scene[sc]
            frame, shake = CS.image(sc, e, (P[nx] if nx else t_dec) - P[sc], t, P)
            if sc == "choix":
                for j, (lt, (tx, kd)) in enumerate((("A", hist["A"]), ("B", hist["B"]))):
                    kb = E.ease_back((e - j * V["choix"][1] * .4) / .35)
                    if kb > .05:
                        cc = HI.carte_choix(lt, tx, kd)
                        cc = cc.resize((int(cc.width * kb * .8), int(cc.height * kb * .8)))
                        frame.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 300))
            gel = frame
        else:  # ===== figé + décompte
            if not isinstance(gel, tuple):
                gel = (HI.fige(gel), gel)
            sub_y = 1560
            frame = gel[0].copy()
            for j, (lt, (tx, kd)) in enumerate((("A", hist["A"]), ("B", hist["B"]))):
                cc = HI.carte_choix(lt, tx, kd)
                pul = 1 + .04 * math.sin(t * 6 + j * 3)
                cc = cc.resize((int(cc.width * .8 * pul), int(cc.height * .8 * pul)))
                frame.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 300))
            if t < t_dec + 3:
                i_ = int(t - t_dec)
                dc = HI.decompte(3 - i_, (t - t_dec) - i_)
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
        if cm and not (t_vs <= t < P[ordre[0]]):
            mt = cm[-1]
            k = E.ease_back((t - mt[1]) / .12)
            im = E.mot_img(mt[0].upper().strip(",.!?:…"))
            im = im.resize((max(1, int(im.width * (.7 + .3 * k))), max(1, int(im.height * (.7 + .3 * k)))))
            frame.alpha_composite(im, (W // 2 - im.width // 2, sub_y - im.height // 2))
        proc.stdin.write(np.asarray(frame.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()
    return os.path.join(out, "short.mp4"), total


if __name__ == "__main__":
    random.seed(7)
    a = sys.argv
    print(fabriquer(a[1], a[2] if len(a) > 2 else "shin_godzilla", a[3] if len(a) > 3 else "predator"))
