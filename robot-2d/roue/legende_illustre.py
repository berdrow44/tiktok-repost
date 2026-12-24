"""Shorts « Légendes / SCP » version ILLUSTRÉE (format validé le 20 déc. 2026, façon « Ton histoire du soir »).
Illustrations DESSINÉES EN CODE (SVG, jamais d'IA d'image) : un script de dessins par épisode (ex. dessins/illus173.py)
qui écrit img_00.png… (img_XX_1.png… = plan animé). Narration 3e personne, plans de 3-4 s, HUD, sous-titres jaunes.
Usage : python legende_illustre.py <episode.json> <dossier_sortie>      (env : FISH_API_KEY, FISH_VOICE, LANGUE)
"""
import os, re, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import horreur_auto as HA
import hud_legende as HL
from langue import L as TL
E = HA.E
W, H, FPS, SR = HA.W, HA.H, HA.FPS, HA.SR
VOLUMES = {"voix": 2.31, "vent": 1.0, "pleurs": 0.15, "effets": 0.24, "musique": 3.0}   # validés par l'utilisateur (20 déc. 2026) ; musique montée deux fois à sa demande le 22 déc. (+30 % puis +15 %)


def fabriquer(ep, out, INTRO=None):                       # INTRO : intro_roues.Intro (Roues horreur), None pour les Légendes
    os.makedirs(out, exist_ok=True)
    os.environ["LANGUE"] = ep.get("langue", os.environ.get("LANGUE", "fr"))   # "de" : transcription + textes des dessins en allemand
    plans = ep["plans"] + [ep["fin"]]
    # 1) illustrations : script de dessins de l'épisode (SVG -> PNG)
    MAX = None
    if os.path.basename(ep["dessins"]).startswith("max_"):  # QUALITÉ MAX (22 déc. 2026) : chaque image est dessinée et animée
        import rendu_max
        MAX = rendu_max.Rendu(ep["dessins"], out)
    elif not os.path.exists(os.path.join(out, "img_00.png")):
        subprocess.run([sys.executable, "-I", os.path.join(ICI, ep["dessins"]), out], check=True, cwd=ICI)
    # 2) voix
    CH = "choix" in ep                                     # fin A/B (comme les Légendes qui marchent) : cartes + décompte + « A OU B ? »
    lignes = (INTRO.lignes if INTRO else []) + [(f"p{i:02d}", p["texte"]) for i, p in enumerate(plans)] + ([("choix", ep["choix"]["texte"])] if CH else []) + [("cta", ep["cta"])]
    V = {}
    DE = os.environ["LANGUE"] == "de"
    if DE:
        import voix_de
    import voix_fr
    ZB = bool(ep.get("zero_blanc"))                        # aucun silence dans les phrases ; "pause": 0.4 sur une phrase = souffle après elle, rempli par un son
    DYN = os.path.basename(ep["dessins"]).startswith("max_")   # rythme serré : les silences entre les mots sont raccourcis
    for k, txt in lignes:
        f = os.path.join(out, f"v_{k}.mp3")
        if not os.path.exists(f):
            (voix_de.tts if DE else voix_fr.tts)(txt, f)            # les deux langues crient (24 déc. 2026)
        fw = f[:-4] + "_c.wav"
        if not os.path.exists(fw) and ZB and not ep.get("respire"):
            voix_fr.serrer(f, fw)
        if not os.path.exists(fw):
            sr_ = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-af", f"{sr_},areverse,{sr_},areverse" + (",silenceremove=stop_periods=-1:stop_duration=0.26:stop_threshold=-38dB:stop_silence=0.16" if DYN else ""), fw], check=True)
        V[k] = (fw, HA.duree(fw))
    DIT = {}                                               # réplique de la créature, avec sa voix effrayante : "dit": {"texte": ..., "voix": ID}
    for i, p in enumerate(plans):
        if p.get("dit"):
            import voix as VX
            import voix_monstre
            k, base = f"p{i:02d}", os.path.join(out, f"dit_p{i:02d}")
            if not os.path.exists(base + ".mp3"):
                garde, VX.VOIX = VX.VOIX, p["dit"].get("voix", "4f2a0684dd0247dda68f339738c780e6")
                try:
                    HA.tts(p["dit"]["texte"], base + ".mp3")
                finally:
                    VX.VOIX = garde
            sr_ = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", base + ".mp3", "-af", f"{sr_},areverse,{sr_},areverse", base + "_c.wav"], check=True)
            voix_monstre.monstre(base + "_c.wav", base + "_fx.wav")
            dd = HA.duree(base + "_c.wav")
            DIT[k] = (base + "_fx.wav", base + "_c.wav", V[k][1] + .18, dd)
            V[k] = (V[k][0], V[k][1] + .18 + dd + .25)
    P, t = {}, 0 if ZB else .1
    if INTRO:
        t = INTRO.planning(P, V)
    for k, _ in lignes:
        if k in P:
            continue
        P[k] = t
        t += V[k][1] + (0 if ZB else .5 if k == "cta" else 3.15 if k == "choix" else .05 if DYN else .12) + (float(plans[int(k[1:])].get("pause", 0)) if k[1:].isdigit() else 0)
    PAS = min(1.0, max(.4, (V["cta"][1] - 1.5) / 3)) if ZB else 1.0      # zéro blanc : le décompte 3-2-1 passe PENDANT la dernière phrase
    total = t + (.35 if ZB and CH else .1 if ZB else .6)
    n_mots = sum(len(re.findall(r"\w+", re.sub(r"\[.*?\]", "", x))) for _, x in lignes)
    print(f"RYTHME : {n_mots / total:.1f} mots par seconde" + ("  -> trop rapide, enlève des mots ou ajoute des pauses" if not DE and n_mots / total > 3.4 else ""), flush=True)
    mini, maxi = ep.get("duree_min", 0), ep.get("duree_max", 9999)
    if not mini <= total <= maxi:                          # vérifié sur les vraies voix, avant de dessiner
        raise SystemExit(f"DUREE REFUSEE : {total:.1f} s, il faut {mini} à {maxi} s -> change le TEXTE de l'épisode (jamais la vitesse) puis repousse. Phrases : " + ", ".join(f"{k} {V[k][1]:.1f}s" for k, _ in lignes))
    # 3) audio (mêmes volumes que le format validé)
    PI = {n: np.zeros((int((total + 1) * SR), 2), np.float32) for n in ("voix", "vent", "pleurs", "effets", "musique")}
    for k, (f, d) in V.items():
        E.poser(PI["voix"], E.wav(f), P[k], 1.0)
    VO = PI["voix"].copy()                                 # voix claires, pour la transcription
    for k, (fx, cl, dec, dd) in DIT.items():
        E.poser(PI["voix"], E.wav(fx), P[k] + dec, 1.0)
        E.poser(VO, E.wav(cl), P[k] + dec, 1.0)
    mus = os.path.join(E.SONS, "musique_horreur.wav")
    if os.path.exists(mus):
        mu = E.wav(mus)
        mu = np.tile(mu, (int(total * SR / len(mu)) + 2, 1))[: int((total + .5) * SR)].copy()
        a, b = int(1.5 * SR), int(2 * SR)
        mu[:a] *= np.linspace(0, 1, a)[:, None]
        mu[-b:] *= np.linspace(1, 0, b)[:, None]
        E.poser(PI["musique"], mu, 0, .2)
    hop = int(.01 * SR)
    env = np.abs(PI["voix"]).mean(1)
    env = env[: len(env) // hop * hop].reshape(-1, hop).max(1) > .02
    g = np.where(env, .32, 1.0)
    for i in range(1, len(g)):
        g[i] = g[i - 1] + (g[i] - g[i - 1]) * (.04 if g[i] < g[i - 1] else .0167)
    g = np.repeat(g, hop)
    PI["musique"][: len(g)] *= g[:, None]
    amb = os.path.join(HA.LIB, "vent_sombre.wav")
    if os.path.exists(amb):
        aa = E.wav(amb)
        E.poser(PI["vent"], np.tile(aa, (int(total * SR / len(aa)) + 2, 1)), 0, .056)
    S = lambda n: os.path.join(E.SONS, n + ".wav")

    def sfx(f, t_, v, piste="effets", dmax=None):
        if os.path.exists(f) and os.path.getsize(f) > 1000:
            a = E.wav(f)
            E.poser(PI[piste], a[: int(dmax * SR)] if dmax else a, t_, v)
    if INTRO:
        INTRO.sons(sfx, PI["effets"])
    else:
        sfx(S("stinger"), .05, .35)
    T = ep.get("creature", "scp173")
    for i, p in enumerate(plans):
        k, s = f"p{i:02d}", p.get("son")
        for x in p.get("sons", []):                         # "sons": [[nom, moment 0 à 1, volume, durée max (facultatif)], …]
            fs = next((f for f in (S(x[0]), os.path.join(HA.LIB, x[0] + ".wav"), os.path.join(E.SONS_R, x[0] + ".wav")) if os.path.exists(f)), None)
            assert fs, f"son inconnu : {x[0]}"
            sfx(fs, P[k] + V[k][1] * x[1], x[2], dmax=x[3] if len(x) > 3 else None)
        if s == "pierre":
            sfx(S(T + "_pleurs"), P[k], .5, "pleurs")
        elif s == "coeur":
            sfx(os.path.join(HA.LIB, "coeur.wav"), P[k], .25)
        elif s == "impact":
            sfx(S("impact"), P[k], .35)
            sfx(S(T + "_pleurs"), P[k], .6, "pleurs", 1.5)
        elif s == "whoosh":
            sfx(os.path.join(E.SONS_R, "whoosh.wav"), P[k], .2)
            sfx(S("impact"), P[k] + .4, .3)
        elif s == "nuque":
            sfx(S(T), P[k] + V[k][1] * .75, .6)
        elif s == "gresillement":
            sfx(S("gresillement"), P[k], .3, dmax=V[k][1])
        elif s == "jumpscare":
            pos = p.get("son_a", .55)                        # moment du cri dans la phrase (0 à 1)
            sfx(S("riser"), P[k] - 1.0, .12, dmax=1.0)
            sfx(S("impact"), P[k] + V[k][1] * pos, .45)
            sfx(S(T), P[k] + V[k][1] * pos, .5)
        elif s == "porte":
            sfx(S("impact"), P[k] + V[k][1] * .6, .3)
    if CH:                                                 # tic-tac du décompte 3-2-1
        t_dec = P["choix"] + V["choix"][1] + .15
        clic = os.path.join(E.SONS_R, "clic.wav")
        for i in range(3):
            sfx(clic, t_dec + i * PAS, .2, dmax=.12)
        sfx(S("impact"), t_dec + 3 * PAS, .14)
    mix = os.path.join(out, "audio.wav")
    import remix
    remix.sauver_pistes(PI, os.path.join(out, "pistes"), SR)
    remix.mixer(PI, {**VOLUMES, **ep.get("volumes", {})}, mix, SR)
    vo = os.path.join(out, "vo.wav")
    VO.astype(np.float32).tofile(vo + ".raw")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", vo + ".raw", vo], check=True)
    os.remove(vo + ".raw")
    FIX = {a.lower(): b for a, b in ep.get("corrections", {}).items()}
    mots = [(FIX.get(x[0].strip().lower(), x[0]),) + tuple(x[1:]) for x in E.mots_temps(vo)]
    if DYN:                                                # sous-titres = mots exacts du script (la transcription ne sert qu'aux temps)
        import sous_titres
        tr, mots = mots, []
        for k, txt in lignes:
            fin = P[k] + (DIT[k][2] - .1 if k in DIT else V[k][1])
            mots += sous_titres.caler(tr, txt, P[k], fin)
            if k in DIT:
                a = P[k] + DIT[k][2]
                mots += sous_titres.caler([], plans[int(k[1:])]["dit"]["texte"], a, a + DIT[k][3])
        mots.sort(key=lambda x: x[1])
        json.dump(mots, open(os.path.join(out, "mots.json"), "w", encoding="utf-8"), ensure_ascii=False)
    # 4) images
    IMG = {}                                               # plan -> liste d'images (plusieurs = plan animé)
    for i, p in enumerate(plans):
        fs = [os.path.join(out, f"img_{i:02d}.png")]
        j = 1
        while os.path.exists(os.path.join(out, f"img_{i:02d}_{j}.png")):
            fs.append(os.path.join(out, f"img_{i:02d}_{j}.png"))
            j += 1
        if os.path.exists(fs[0]):
            lst = []
            for f in fs:
                im = Image.open(f).convert("RGBA")
                k = max(W / im.width, H / im.height)
                im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
                lst.append(im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)))
            IMG[i] = lst
    CL = []
    for i, p in enumerate(plans):
        if p.get("clignement"):
            k = f"p{i:02d}"
            CL.append(next((x[1] for x in mots if P[k] <= x[1] < P[k] + V[k][1] and x[0].lower().startswith(("clign", "blinzel", "blink"))), P[k] + V[k][1] * .4))
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-W * .3, -H * .15, W * 1.3, H * 1.15], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    noir = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", os.path.join(out, "short.mp4")], stdin=subprocess.PIPE)
    cles = [f"p{i:02d}" for i in range(len(plans))]
    def ou(t):                                             # plan en cours, temps écoulé, durée du plan
        i = max((j for j, k in enumerate(cles) if P[k] <= t + .01), default=0)
        return i, t - P[cles[i]], (P[cles[i + 1]] if i + 1 < len(cles) else P["choix" if CH else "cta"]) - P[cles[i]]
    deb = P["p00"] - .005 if INTRO else -1                  # avant : les roues et le duel
    if INTRO:
        INTRO.images(MAX)
    if MAX:
        t_fin = P["choix" if CH else "cta"]
        liste, AMP = [], {}
        nd = lambda j: plans[j].get("plan", j)                # "plan" : numéro du dessin, si une phrase a été enlevée ou déplacée
        n_ch = getattr(MAX.mod, "PLAN_CHOIX", len(plans))
        for fi in range(int(total * FPS)):
            if deb <= fi / FPS < t_fin:
                i, e, d = ou(fi / FPS)
                e = max(0, e)
                dit, amp = .5, 0.0
                if cles[i] in DIT:
                    _, cl, dec, dd = DIT[cles[i]]
                    dit = dec / d
                    if cl not in AMP:
                        AMP[cl] = np.abs(E.wav(cl)).mean(1)
                    n0 = int((e - dec) * SR)
                    if 0 <= n0 < len(AMP[cl]):
                        amp = float(min(1, AMP[cl][max(0, n0 - SR // 25): n0 + SR // 25].mean() / (np.percentile(AMP[cl], 92) + 1e-6)))
                liste.append((nd(i), e, e / max(.1, d), fi / FPS, dit, amp))
        ANIM = CH and getattr(MAX.mod, "CHOIX_ANIME", False)   # le choix A/B et la fin sont animés aussi (plans n et n + 1)
        if ANIM:
            for fi in range(int(total * FPS)):
                t = fi / FPS
                if t >= t_fin:
                    q, a, b = (n_ch, P["choix"], P["cta"]) if t < P["cta"] else (n_ch + 1, P["cta"], total)
                    liste.append((q, t - a, (t - a) / (b - a), t))
        flux = MAX.images(liste)
        der = len(plans) - 1
        IMG = {der: [MAX.une((nd(der), 3.0, 1.0, t_fin))]}
        for lt, (n, u_) in MAX.mod.ICONES.items():
            MAX.une((n, u_ * 4, u_, n * 4.0)).convert("RGB").save(os.path.join(out, f"ico_{lt}.png"))
    for fi in range(int(total * FPS)):
        t = fi / FPS
        if t < deb:
            fr, sy = INTRO.image(t)
        elif CH and t >= P["choix"]:                       # CHOIX A/B sur l'image figée
            import histoire as HI
            if "gel" not in IMG:
                IMG["gel"] = Image.blend(HI.fige(IMG[max(x for x in IMG if isinstance(x, int))][-1]), noir, .35)
            fr = Image.blend(next(flux), noir, .22) if MAX and ANIM else IMG["gel"].copy()

            def carte(lt, tx, kd):
                kd0 = kd                                   # icône = un des dessins de l'épisode (ex. "img_14.png")
                if (lt, kd) not in IMG:
                    c = HI.carte_choix(lt, tx, "porte").copy()
                    kd = f"ico_{lt}.png" if MAX else kd
                    fp = os.path.join(out, kd)
                    if kd.endswith(".png") and os.path.exists(fp):
                        ic = Image.open(fp).convert("RGBA")
                        sz = min(ic.size)
                        y0 = int((ic.height - sz) * .4)
                        ic = ic.crop(((ic.width - sz) // 2, y0, (ic.width - sz) // 2 + sz, y0 + sz)).resize((250, 250))
                        m_ = Image.new("L", (250, 250), 0)
                        ImageDraw.Draw(m_).rounded_rectangle([0, 0, 249, 249], 30, fill=255)
                        bg = Image.new("RGBA", (260, 260), (20, 18, 30, 255))
                        bg.paste(ic, (5, 5), m_)
                        c.alpha_composite(bg, (c.width // 2 - 130, 160))
                    IMG[(lt, kd0)] = c
                return IMG[(lt, kd0)]
            A, B = ep["choix"]["A"], ep["choix"]["B"]
            for j_, (lt, (tx, kd)) in enumerate((("A", A), ("B", B))):
                kb = E.ease_back(min(1, (t - P["choix"] - j_ * V["choix"][1] * .4) / .35))
                if kb > .05:
                    cc = HL.scale(carte(lt, tx, kd), kb * .8 * (1 + .04 * math.sin(t * 6 + j_ * 3)))
                    fr.alpha_composite(cc, (W // 2 - 260 + j_ * 520 - cc.width // 2, 300))
            t_dec = P["choix"] + V["choix"][1] + .15
            if t_dec <= t < t_dec + 3 * PAS:
                x_ = (t - t_dec) / PAS
                i_ = min(2, int(x_))
                fr.alpha_composite(HI.decompte(3 - i_, x_ - i_), (W // 2 - 150, 900))
            elif t >= t_dec + 3 * PAS:
                kq = E.ease_back(min(1, (t - t_dec - 3 * PAS) / .4))
                q = HL.scale(E.texte_img(ep.get("choix_titre", "A OU B ?"), 150, fill=HL.JAUNE), max(.05, kq))
                fr.alpha_composite(q, (W // 2 - q.width // 2, 930))
                q2 = E.texte_img(ep.get("choix_ecran", "RÉPONDS EN COMMENTAIRE"), 62)
                fr.alpha_composite(q2, (W // 2 - q2.width // 2, 1110))
            if INTRO and t >= P["cta"]:
                ab_ok = t >= P["cta"] + V["cta"][1] - 1.2
                ab = E.bouton(TL("ABONNÉ") if ab_ok else TL("S'ABONNER"), (90, 90, 90) if ab_ok else (204, 0, 0), E.ease_back(min(1, (t - P["cta"]) / .35)), 520)
                fr.alpha_composite(ab, (W // 2 - ab.width // 2, 1690))
            sy = 1560
        elif t >= P["cta"]:
            fr = Image.blend(IMG[max(x for x in IMG if isinstance(x, int))][-1], noir, .72) if MAX else noir.copy()   # CTA : commenter le SCP du prochain épisode
            kc = E.ease_back(min(1, (t - P["cta"]) / .35))
            for j_, (tx, col, y_) in enumerate(ep.get("cta_ecran", [["QUEL SCP", (255, 255, 255), 520], ["AU PROCHAIN", (255, 215, 0), 650], ["ÉPISODE ?", (255, 215, 0), 780], ["DIS-LE EN COMMENTAIRE", (255, 255, 255), 1400]])):
                ti = HL.scale(E.texte_img(tx, 96 if j_ < 3 else 70, fill=tuple(col), stroke=10), max(.05, kc))
                fr.alpha_composite(ti, (W // 2 - ti.width // 2, y_))
            sy = 1100
        else:
            i = max((j for j, k in enumerate(cles) if P[k] <= t + .01), default=0)
            k, p = cles[i], plans[i]
            e = t - P[k]
            d = (P[cles[i + 1]] if i + 1 < len(cles) else P["choix" if CH else "cta"]) - P[k]
            if MAX:
                fr = next(flux)
            elif i in IMG:                                 # lent zoom (Ken Burns), sens alterné
                z = 1.0 + .08 * min(1, e / max(1, d))
                if i % 2:
                    z = 1.08 - .08 * min(1, e / max(1, d))
                cw, ch = W / z, H / z
                dx = (W - cw) / 2 * (1 if i % 3 == 0 else -1 if i % 3 == 1 else 0)
                src = IMG[i][min(len(IMG[i]) - 1, int(e / max(.1, d) * len(IMG[i])))]
                fr = src.crop((int((W - cw) / 2 + dx / 2), int((H - ch) / 2), int((W + cw) / 2 + dx / 2), int((H + ch) / 2))).resize((W, H))
            else:
                fr = noir.copy()
            if not MAX:
                fr = Image.composite(fr, noir, vig)
            if e < .12 and i and not MAX:                               # coupe sèche avec un petit flash
                fr = Image.blend(fr, noir, .5 * (1 - e / .12))
            fr = HL.hud(fr, {**ep.get("hud_defaut", {}), **p}, t, e)
            if i == len(plans) - 1 and not INTRO and not ep.get("sans_fondu"):           # fin : l'image s'assombrit
                fr = Image.blend(fr, noir, min(.7, e / max(1, d) * .7))
            sy = int(H * .63)
        for tb in CL:                                       # clignement d'yeux
            x = t - tb
            if 0 <= x < .45:
                f_ = min(1, x / .12) if x < .12 else (1 if x < .25 else max(0, 1 - (x - .25) / .2))
                h_ = int(H / 2 * f_) + 2
                dr = ImageDraw.Draw(fr)
                dr.rectangle([0, 0, W, h_], fill=(0, 0, 0, 255))
                dr.rectangle([0, H - h_, W, H], fill=(0, 0, 0, 255))
        cm = [x for x in mots if x[1] - .03 <= t < min(x[2] + .2, x[1] + .9)]
        if cm and sy:
            mt = cm[-1]
            kk = E.ease_back((t - mt[1]) / .12)
            im = E.mot_img(mt[0].upper().strip(",.!?:…«» "))
            if any(P[k] + v[2] - .05 <= mt[1] < P[k] + v[2] + v[3] for k, v in DIT.items()):   # mots de la créature : en rouge
                im = E.texte_img(mt[0].upper().strip(",.!?:…«» "), 104, fill=(255, 52, 44), stroke=11)
            im = HL.scale(im, min(1, 1000 / im.width) * (.7 + .3 * kk))   # mots longs (allemand) : jamais hors de l'écran
            fr.alpha_composite(im, (W // 2 - im.width // 2, sy - im.height // 2))
        proc.stdin.write(np.asarray(fr.convert("RGB")).tobytes())
    proc.stdin.close()
    proc.wait()
    if MAX:
        MAX.fin()
    # planche de contrôle (une image toutes les 3 s) : à REGARDER avant de publier
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out, "short.mp4"), "-vf", "fps=1/3,scale=180:-1,tile=8x4",
                    "-frames:v", "1", os.path.join(out, "planche.jpg")], check=False)
    return os.path.join(out, "short.mp4"), total


if __name__ == "__main__":
    print(fabriquer(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]))
