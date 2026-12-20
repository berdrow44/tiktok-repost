"""Shorts « DOSSIER » : on explique un SCP / un monstre de légende urbaine, avec le moteur des roues horreur.
Usage : python legende_auto.py <episode.json> <dossier_sortie>

JSON (voir episodes_legende/exemple.json) :
{
  "creature": "scp096",                     # une clé de horreur_auto.TUEURS_OK
  "fiche": {"nom": "SCP-096", "surnom": "LE TIMIDE", "classe": "EUCLIDE", "danger": 5, "origine": "FONDATION SCP"},
  "hook": "[chuchoté] Si tu croises cette chose… ne regarde surtout pas son visage.",
  "scenes": [ {"type": "fiche", "texte": "…"},
              {"type": "regle", "titre": "RÈGLE N°1", "regle": "NE REGARDE JAMAIS SON VISAGE", "texte": "…"},
              {"type": "pov" | "indice" | "ambiance" | "cachette" | "apparition_tueur" | "approche" | "pov_retourne" | "jumpscare_tueur", "texte": "…"} ],
  "question": "TU SURVIVRAIS ?",            # gros texte de fin
  "fin": "[sombre] Et toi… tu aurais tenu combien de temps ?",
  "cta": "[sombre] Dis-moi en commentaire quel monstre je t'explique demain. Abonne-toi… si t'oses.",
  "titre": "…", "description": "…", "corrections": {}
}
"""
import os, sys, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import horreur_auto as HA
E, HS, HI = HA.E, HA.HS, HA.HI
W, H, FPS, SR = HA.W, HA.H, HA.FPS, HA.SR
L, ease = HA.L, HA.ease
ROUGE, JAUNE = (200, 20, 30), E.JAUNE
HISTOIRE = ("ambiance", "indice", "pov", "cachette", "apparition_tueur", "approche", "pov_retourne", "jumpscare_tueur")


VOLUMES = {"voix": 2.31, "vent": 1.0, "pleurs": 0.15, "effets": 0.24, "musique": 1.27}   # réglés par l'utilisateur à la table de mixage (19 déc. 2026)


def _sanglot(t):
    return math.sin(t * 11) * 3 + (4 if int(t * 2.5) % 3 == 0 else 0)


# attitudes forcées par scène (« pose » dans le JSON) : remplacent la pose du moteur
ATTITUDES = {
    "pleure_dos": lambda t: dict(miroir=True, dos=True, shF=130, elF=160, shB=124, elB=160, thF=2, shinF=-4, thB=-2, shinB=-6,
                                 jaw=0, head=14 + _sanglot(t), body=6 + _sanglot(t) * .6),
    "pleure": lambda t: dict(shF=130, elF=160, shB=124, elB=160, thF=2, shinF=-4, thB=-2, shinB=-6,
                             jaw=0, head=14 + _sanglot(t), body=6 + _sanglot(t) * .6),
    # statue (SCP-173) : totalement immobile, aucune respiration ; il change de place entre deux plans
    "statue": lambda t: dict(shF=8, elF=-6, shB=-6, elB=-4, thF=2, shinF=0, thB=-2, shinB=0, jaw=0, head=0, body=0),
    "statue_bras": lambda t: dict(shF=82, elF=-12, shB=70, elB=-8, thF=14, shinF=-6, thB=-12, shinB=0, jaw=0, head=-6, body=-6),
    # Siren Head : immobile, bras le long du corps, tête haute qui guette
    "siren_guette": lambda t: dict(shF=6, elF=-4, shB=-6, elB=-4, thF=2, shinF=0, thB=-2, shinB=0, jaw=0, head=-4 + math.sin(t * .8) * 2, body=0),
    # Siren Head : tête penchée, bras tendus vers toi, il t'appelle
    "siren_penche": lambda t: dict(shF=88, elF=-8, shB=76, elB=-6, thF=10, shinF=-4, thB=-10, shinB=0, jaw=0, head=22 + math.sin(t * 2) * 3, body=8),
    # Pennywise : immobile, sourire, un bras tendu qui t'offre le ballon
    "penny_guette": lambda t: dict(shF=6, elF=-4, shB=-6, elB=-4, thF=2, shinF=0, thB=-2, shinB=0, jaw=8, head=10 + math.sin(t * 1.2) * 3, body=4),
    "penny_ballon": lambda t: dict(shF=100, elF=-6, shB=-6, elB=-4, thF=6, shinF=-2, thB=-4, shinB=0, jaw=10, head=16 + math.sin(t * 2) * 3, body=8),
    # Slenderman : immobile, bras très longs le long du corps, tête légèrement penchée qui te fixe
    "slender_guette": lambda t: dict(shF=4, elF=-3, shB=-4, elB=-3, thF=2, shinF=0, thB=-2, shinB=0, jaw=0, head=8 + math.sin(t * .6) * 1.5, body=2),
    # Slenderman : bras tendus vers toi, tête penchée, il t'invite
    "slender_tend": lambda t: dict(shF=92, elF=-6, shB=80, elB=-6, thF=6, shinF=-2, thB=-6, shinB=0, jaw=0, head=24 + math.sin(t * 1.5) * 2, body=6),
    "cri": lambda t: dict(shF=70 + HA.tremble(t, 10), elF=-20, shB=-50, elB=-20, thF=20, shinF=-20, thB=-20, shinB=-10,
                          jaw=30, head=-25 + HA.tremble(t, 6), body=-8 + HA.tremble(t, 4)),
}


def _attitude(T, nom):
    if not nom:
        return None
    f = ATTITUDES[nom]
    return lambda cle, p, t: (f(t) if cle == T else p)


def _lignes(txt, n=15):
    mots, out, cur = txt.split(), [], ""
    for m in mots:
        if cur and len(cur) + 1 + len(m) > n:
            out.append(cur)
            cur = m
        else:
            cur = (cur + " " + m).strip()
    return out + ([cur] if cur else [])


def fiche_img(ep):
    """dossier classé : photo du monstre, nom, classe, danger, tampon (rendu une fois)."""
    f, T = ep["fiche"], ep["creature"]
    im = Image.new("RGBA", (900, 1100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 40, 900, 1100], 24, fill=(196, 176, 130), outline=(40, 30, 20), width=10)
    d.rounded_rectangle([40, 0, 360, 80], 18, fill=(196, 176, 130), outline=(40, 30, 20), width=10)
    d.rectangle([60, 130, 420, 560], fill=(20, 20, 24), outline=(40, 30, 20), width=8)
    ph = E.icone(HA.TOUTES[T][2], 330)
    im.alpha_composite(ph, (75, 180))
    d.rectangle([180, 110, 300, 150], fill=(150, 150, 160))           # trombone
    y = 140
    for txt, sz, col in (("DOSSIER", 52, (60, 40, 25)), (f["nom"], 78, (20, 10, 10)), (f.get("surnom", ""), 44, ROUGE)):
        if txt:
            t_ = E.texte_img(txt, sz, fill=col, stroke=0)
            im.alpha_composite(t_, (450, y))
            y += t_.height + 14
    y = 620
    for lab, val in (("CLASSE", f.get("classe", "?")), ("ORIGINE", f.get("origine", "?"))):
        a = E.texte_img(lab + " :", 50, fill=(60, 40, 25), stroke=0)
        b = E.texte_img(val, 58, fill=(20, 10, 10), stroke=0)
        im.alpha_composite(a, (70, y))
        im.alpha_composite(b, (90 + a.width, y - 4))
        y += 95
    a = E.texte_img("DANGER :", 50, fill=(60, 40, 25), stroke=0)
    im.alpha_composite(a, (70, y))
    n = int(f.get("danger", 5))
    for i in range(5):
        x = 90 + a.width + i * 90
        d.rounded_rectangle([x, y + 4, x + 70, y + 60], 10, fill=ROUGE if i < n else (120, 105, 80), outline=(40, 30, 20), width=6)
    return im


def tampon_img():
    t_ = E.texte_img("CONFIDENTIEL", 110, fill=ROUGE, stroke=0)
    c = Image.new("RGBA", (t_.width + 60, t_.height + 50), (0, 0, 0, 0))
    ImageDraw.Draw(c).rectangle([5, 5, c.width - 5, c.height - 5], outline=ROUGE, width=12)
    c.alpha_composite(t_, (30, 25))
    return c.rotate(-14, expand=True, resample=Image.BICUBIC)


def regle_img(titre, regle):
    lig = _lignes(regle.upper(), 15)
    ims = [E.texte_img(titre, 90, fill=JAUNE, stroke=12)] + [E.texte_img(l, 96, fill=(255, 255, 255), stroke=12) for l in lig]
    h = sum(i.height + 10 for i in ims) + 60
    c = Image.new("RGBA", (W - 80, h), (0, 0, 0, 0))
    ImageDraw.Draw(c).rounded_rectangle([0, 0, c.width, h], 30, fill=(10, 0, 0, 200), outline=ROUGE, width=10)
    y = 30
    for i in ims:
        c.alpha_composite(i, (c.width // 2 - i.width // 2, y))
        y += i.height + 10
    return c


def scale(im, k):
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))


def fabriquer(ep, out):
    os.makedirs(out, exist_ok=True)
    T = ep["creature"]
    assert T in HA.TUEURS_OK, f"créature inconnue : {T} (possibles : {HA.TUEURS_OK})"
    ep_h = {"tueur": T, "sauveur": T, "gagnant": "tueur", "vue": ep.get("vue", "fps"), "decor": ep.get("decor", "port")}
    random.seed(hash(T) % 1000)
    sc = [(f"s{i}", s) for i, s in enumerate(ep["scenes"])]
    phrases = [("hook", ep["hook"])] + [(k, s["texte"]) for k, s in sc] + [("fin", ep["choix"]["texte"]), ("cta", ep["cta"])]
    A, B = ep["choix"]["A"], ep["choix"]["B"]
    V = {}
    for k, txt in phrases:
        f = os.path.join(out, f"v_{k}.mp3")
        if not os.path.exists(f):
            HA.tts(txt, f)
        fw = f[:-4] + "_c.wav"
        if not os.path.exists(fw):
            sr_ = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-af", f"{sr_},areverse,{sr_},areverse", fw], check=True)
        V[k] = (fw, HA.duree(fw))
    # planning
    P, t = {"hook": .1}, .1 + V["hook"][1] + .1
    for k, s in sc:
        P[k] = t
        t += V[k][1] + (.6 if s["type"] == "jumpscare_tueur" else .3 if s["type"] in ("fiche", "regle") else .08)
    t_fin = t                                   # scène du choix : les cartes A/B arrivent pendant la phrase
    P["fin"] = t_fin + .1
    t_dec = P["fin"] + V["fin"][1] + .15        # puis image figée + décompte 3-2-1
    P["cta"] = t_dec + 3.0
    total = P["cta"] + V["cta"][1] + .8
    ordre = [k for k, _ in sc]
    SD = dict(sc)
    typ = {k: s["type"] for k, s in sc}
    nxt = {k: (ordre[i + 1] if i + 1 < len(ordre) else None) for i, k in enumerate(ordre)}
    dur = lambda k: (P[nxt[k]] if nxt[k] else t_fin) - P[k]

    # audio
    PISTES = {n_: np.zeros((int((total + 1) * SR), 2), np.float32) for n_ in ("voix", "vent", "pleurs", "effets", "musique")}
    MUS = os.path.join(E.SONS, ep.get("musique", "musique_horreur") + ".wav")
    if os.path.exists(MUS):                        # musique horreur (celle de la vidéo longue), en fond tout du long
        mu = E.wav(MUS)
        mu = np.tile(mu, (int(total * SR / len(mu)) + 2, 1))[: int((total + .5) * SR)].copy()
        fi_, fo_ = int(1.5 * SR), int(2 * SR)
        mu[:fi_] *= np.linspace(0, 1, fi_)[:, None]
        mu[-fo_:] *= np.linspace(1, 0, fo_)[:, None]
        E.poser(PISTES["musique"], mu, 0, .2)
    buf = PISTES["effets"]
    for k, (f, d) in V.items():
        E.poser(PISTES["voix"], E.wav(f), P[k], 1.0)
    # ducking (comme les TikTok horreur allemands) : la musique descend à 32 % quand la voix parle
    hop = int(.01 * SR)
    env = np.abs(PISTES["voix"]).mean(1)
    env = env[: len(env) // hop * hop].reshape(-1, hop).max(1) > .02
    g = np.where(env, .32, 1.0)
    for i in range(1, len(g)):                    # descente 0,25 s, remontée 0,6 s
        a_ = .04 if g[i] < g[i - 1] else .0167
        g[i] = g[i - 1] + (g[i] - g[i - 1]) * a_ if abs(g[i] - g[i - 1]) > 1e-4 else g[i]
    g = np.repeat(g, hop)
    m_ = PISTES["musique"]
    m_[: len(g)] *= g[:, None]
    S = lambda n_: os.path.join(E.SONS, n_ + ".wav")
    R = lambda n_: os.path.join(E.SONS_R, n_ + ".wav")

    def sfx(f, t_, v, dmax=None):
        if os.path.exists(f) and os.path.getsize(f) > 1000:
            a = E.wav(f)
            if dmax:
                a = a[: int(dmax * SR)]
            E.poser(buf, a, t_, v)
    amb = os.path.join(HA.LIB, "vent_sombre.wav")
    if os.path.exists(amb):
        aa = E.wav(amb)
        E.poser(PISTES["vent"], np.tile(aa, (int(total * SR / len(aa)) + 2, 1)), 0, .056)
    PLEURS = S(T + "_pleurs")
    pl = E.wav(PLEURS) if os.path.exists(PLEURS) else None

    def pleurs(t0, d, v=.4):                     # ses vrais pleurs, en boucle sur toute la scène
        if pl is None:
            return
        n, i = int(d * SR), 0
        while i < n:
            m = min(len(pl), n - i)
            a = pl[:m].copy()
            fo = min(m, int(.3 * SR))
            if i + m >= n:
                a[-fo:] *= np.linspace(1, 0, fo)[:, None]
            E.poser(PISTES["pleurs"], a, t0 + i / SR, v)
            i += m
    calme = lambda s: s.get("pose", "").startswith("pleure") or s.get("son") == "pleurs"
    if ep.get("hook_son") == "pleurs" or (sc and calme(sc[0][1])):
        pleurs(0, P[ordre[0]], .5)
        sfx(S("gresillement"), 0, .07, 1.0)
    else:
        sfx(S("stinger"), 0.05, .35)
        sfx(S("gresillement"), 0, .15, 1.2)
    for k, s_ in sc:
        ty = typ[k]
        if calme(s_):                             # il pleure : pas de cri ni de stinger, juste ses pleurs + ton cœur
            pleurs(P[k], dur(k) + .05)
            sfx(os.path.join(HA.LIB, "coeur.wav"), P[k], .18)
            continue
        if s_.get("pose") == "cri" and ty != "jumpscare_tueur":
            sfx(S(T), P[k], .3)
        if ty == "fiche":
            sfx(R("whoosh"), P[k], .2)
            sfx(S("impact"), P[k] + .9, .35)
        elif ty == "regle":
            sfx(S("riser"), P[k], .08, 1.0)
            sfx(S("impact"), P[k] + .25, .3)
            sfx(os.path.join(HA.LIB, "coeur.wav"), P[k] + .3, .2)
        else:
            HA.sons_scene(sfx, S, R, ty, P[k], dur(k), ep_h)
    sfx(S("riser"), t_fin - 1.2, .1, 1.3)
    sfx(S("impact"), t_fin + .05, .3)
    sfx(os.path.join(HA.LIB, "coeur.wav"), t_fin, .25)
    clic = E.wav(R("clic"))[: int(.12 * SR)]
    for i in range(3):
        E.poser(buf, clic, t_dec + i, .2)
    sfx(S("impact"), t_dec + 3, .14)
    mix = os.path.join(out, "audio.wav")
    import remix
    remix.sauver_pistes(PISTES, os.path.join(out, "pistes"), SR)   # pour régler les volumes sans tout refaire
    remix.mixer(PISTES, {**VOLUMES, **ep.get("volumes", {})}, mix, SR)
    vo = np.zeros_like(buf)
    for k, (f, d) in V.items():
        E.poser(vo, E.wav(f), P[k], 1.0)
    vo.astype(np.float32).tofile(os.path.join(out, "vo.raw"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", os.path.join(out, "vo.raw"),
                    os.path.join(out, "vo.wav")], check=True)
    os.remove(os.path.join(out, "vo.raw"))
    mots = E.mots_temps(os.path.join(out, "vo.wav"))
    FIX = {k.lower(): v for k, v in ep.get("corrections", {}).items()}
    mots = [(FIX.get(x[0].strip().lower(), x[0]),) + tuple(x[1:]) for x in mots]

    # images
    FI, TA = fiche_img(ep), tampon_img()
    RG = {k: regle_img(s.get("titre", ""), s.get("regle", "")) for k, s in sc if s["type"] == "regle"}
    nom = E.texte_img(ep["fiche"]["nom"], 150, fill=ROUGE, stroke=14)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                             "-shortest", os.path.join(out, "short.mp4")], stdin=subprocess.PIPE)
    # CLIGNEMENT D'YEUX (scène avec "clignement": true) : paupières qui se ferment sur le mot « cligne… »,
    # et quand les yeux se rouvrent la créature a DISPARU jusqu'à la fin de la scène
    CLIGNE = []
    for k, s_ in sc:
        if s_.get("clignement"):
            fin_k = P[nxt[k]] if nxt[k] else t_fin
            tb = next((x[1] for x in mots if P[k] - .05 <= x[1] < fin_k and x[0].lower().startswith(("clign", "cligne"))), P[k] + dur(k) * .4)
            CLIGNE.append((tb, fin_k))

    def paupieres(fr, t):
        for tb, _ in CLIGNE:
            e = t - tb
            if 0 <= e < .45:
                f = min(1, e / .12) if e < .12 else (1 if e < .25 else max(0, 1 - (e - .25) / .2))
                h_ = int(H / 2 * f) + 2
                d_ = ImageDraw.Draw(fr)
                d_.rectangle([0, 0, W, h_], fill=(0, 0, 0, 255))
                d_.rectangle([0, H - h_, W, H], fill=(0, 0, 0, 255))
        return fr

    def cachee(t):
        return any(tb + .25 <= t < fin_ for tb, fin_ in CLIGNE)
    etat, gel = {}, None
    for fi in range(int(total * FPS)):
        t = fi / FPS
        shake, sub_y = 0, 1330
        if t < P[ordre[0]]:
            hp = ep.get("hook_pose", SD[ordre[0]].get("pose"))
            if ep.get("hook_retourne") and t > P[ordre[0]] * ep["hook_retourne"]:
                hp = "pleure"                     # il se retourne vers toi, mains sur le visage
            HA.POSE_HOOK = _attitude(T, hp)
        elif t < t_fin:
            kk_ = max((k for k in ordre if P[k] <= t + .01), key=lambda k: P[k])
            HA.POSE_HOOK = _attitude(T, SD[kk_].get("pose"))
            if cachee(t):
                HA.POSE_HOOK = lambda cle, p_, t_: (dict(cache=True) if cle == T else p_)
        else:
            HA.POSE_HOOK = _attitude(T, ep.get("pose_fin"))
        if t < P[ordre[0]] and ep.get("hook_vue", "situation") == "situation":   # HOOK : la situation, à la 1re personne, sans nom
            fr, shake = HA.scene(ep_h, "pov", t, P[ordre[0]], t, etat)
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), max(0, 1 - t / .1) * .8)
        elif t < P[ordre[0]]:                                 # HOOK (variante) : gros plan qui tremble + nom en rouge
            p = HA.repos(t, 2, 10 + 15 * abs(math.sin(t * 3)))
            p["head"] = HA.tremble(t, 6)
            fr = HA.gros_plan(T, p, t, L(2.4, 3.0, t / max(.5, P[ordre[0]])))
            fr = HS.horreur(fr, t, HS.scintille(t, .1), .3)
            if int(t * 14) % 9 == 0:                          # glitch
                a = np.asarray(fr.convert("RGB")).copy()
                a[:, :, 0] = np.roll(a[:, :, 0], 18, axis=1)
                fr = Image.fromarray(a).convert("RGBA")
            k_ = E.ease_back(min(1, t / .35))
            n_ = scale(nom, max(.05, k_))
            fr.alpha_composite(n_, (W // 2 - n_.width // 2, 260))
            shake = 14 * max(0, 1 - t / .4)
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), max(0, 1 - t / .1) * .8)
        elif t < t_fin:
            k = max((k for k in ordre if P[k] <= t + .01), key=lambda k: P[k])
            e, d, ty = t - P[k], dur(k), typ[k]
            if ty == "fiche":
                fond = HA.scene(ep_h, "indice", e + 3, d, t, etat)[0]
                fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fond, .35)
                kf = E.ease_out(min(1, e / .35))
                ang = L(-25, -4, kf) + math.sin(t * 1.3) * .6
                f_ = FI.rotate(ang, expand=True, resample=Image.BICUBIC)
                fr.alpha_composite(f_, (int(W // 2 - f_.width // 2 + (1 - kf) * -900), 250))
                if e > .9:
                    kt = min(1, (e - .9) / .12)
                    ta = scale(TA, L(2.2, 1.0, kt))
                    fr.alpha_composite(ta, (W // 2 - ta.width // 2 + 60, 1330 - ta.height // 2))
                    if e < 1.15:
                        shake = 16
                sub_y = 1500
            elif ty == "regle":
                fond = HA.scene(ep_h, "pov" if int(k[1:]) % 2 else "indice", e + 1, max(d, 2), t, etat)[0]
                fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fond, .8)
                kr = E.ease_back(min(1, e / .3))
                rg = scale(RG[k], max(.05, kr))
                fr.alpha_composite(rg, (W // 2 - rg.width // 2, 420))
                if e < .3:
                    shake = 12
                sub_y = 1450
            else:
                fr, shake = HA.scene(ep_h, ty, e, d, t, etat)
            fr = paupieres(fr, t)
            gel = fr
        elif t < t_dec:                                     # CHOIX : la scène continue, les cartes A/B arrivent
            e = t - t_fin
            fr, shake = HA.scene(ep_h, "choix", e, t_dec - t_fin, t, etat)
            for j, (lt, (tx, kd)) in enumerate((("A", A), ("B", B))):
                kb = E.ease_back((e - j * V["fin"][1] * .4) / .35)
                if kb > .05:
                    cc = scale(HI.carte_choix(lt, tx, kd), kb * .8)
                    fr.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 300))
            gel = fr
        else:                                               # FIN : image figée + décompte + A OU B ? + abonne-toi
            if not isinstance(gel, tuple):
                gel = (HI.fige(gel),)
            fr = gel[0].copy()
            for j, (lt, (tx, kd)) in enumerate((("A", A), ("B", B))):
                pul = 1 + .04 * math.sin(t * 6 + j * 3)
                cc = scale(HI.carte_choix(lt, tx, kd), .8 * pul)
                fr.alpha_composite(cc, (W // 2 - 260 + j * 520 - cc.width // 2, 300))
            if t < t_dec + 3:
                i_ = int(t - t_dec)
                fr.alpha_composite(HI.decompte(3 - i_, (t - t_dec) - i_), (W // 2 - 150, 900))
            else:
                kq = E.ease_back(min(1, (t - t_dec - 3) / .4))
                q = scale(E.texte_img("A OU B ?", 150, fill=JAUNE), max(.05, kq))
                fr.alpha_composite(q, (W // 2 - q.width // 2, 930))
                q2 = E.texte_img("RÉPONDS EN COMMENTAIRE", 62)
                fr.alpha_composite(q2, (W // 2 - q2.width // 2, 1110))
            sub_y = 1560
            if t >= P["cta"]:
                ok = t >= P["cta"] + V["cta"][1] - 1.4
                ab = E.bouton("ABONNÉ" if ok else "S'ABONNER", (90, 90, 90) if ok else (204, 0, 0), E.ease_back((t - P["cta"]) / .35), 520)
                fr.alpha_composite(ab, (W // 2 - ab.width // 2, 1720))
        if shake:
            fr = fr.transform((W, H), Image.AFFINE, (1, 0, shake * math.sin(t * 90), 0, 1, shake * math.cos(t * 70)))
        cm = [x for x in mots if x[1] - .03 <= t < min(x[2] + .2, x[1] + .9)]
        if cm:
            mt = cm[-1]
            kk = E.ease_back((t - mt[1]) / .12)
            im = scale(E.mot_img(mt[0].upper().strip(",.!?:…")), .7 + .3 * kk)
            fr.alpha_composite(im, (W // 2 - im.width // 2, sub_y - im.height // 2))
        proc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()
    return os.path.join(out, "short.mp4"), total


if __name__ == "__main__":
    ep = json.load(open(sys.argv[1], encoding="utf-8"))
    print(fabriquer(ep, sys.argv[2]))
