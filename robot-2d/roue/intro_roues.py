"""intro_roues : intro des « Roues horreur » en qualité max. Les 2 roues tournent sur le décor de l'épisode, puis duel VS avec les VRAIS dessins.
Le script de dessins fournit : ROUES = "nom d'un décor" ; plan(100, …) = portrait du tueur, plan(101, …) = portrait du sauveur (visage vers x 540, y 960).
Toute la suite (plans, voix, créature qui parle, musique, sous-titres, fin A/B animée) est faite par legende_illustre."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import horreur_auto as HA
from langue import L as TL

E, W, H, FPS, SR = HA.E, HA.W, HA.H, HA.FPS, HA.SR
SPIN = .1


class Intro:
    def __init__(self, ep):
        self.T, self.S = T, S = ep["tueur"], ep["sauveur"]
        import roue_scp
        roue_scp.inscrire(HA.TOUTES)
        tous = list(roue_scp.MODELES)
        scp = T in tous and S in tous and T != S             # SCP contre SCP (23 déc. 2026)
        assert scp or (T in HA.TUEURS_OK and S in HA.SAUVEURS_OK), f"duel inconnu : {T} / {S} (SCP possibles : {tous})"
        num = int(ep.get("episode", 0))
        self.roues = {}
        ct = [] if scp else [k for k in HA.HZ.selection_tueurs(num) if k in HA.TUEURS_OK and k != T]
        ct = ([T] + ct)[:8]
        random.Random(num).shuffle(ct)
        random.seed(num * 31 + 7)
        self.ct, self.cs = tuple(ct), tuple(HA.SAUVEURS_OK)
        if scp:                                          # uniquement des SCP : 8 cases par roue, tirées dans tout le catalogue
            for nom_, cle in (("ct", T), ("cs", S)):
                l = [cle] + random.sample([k for k in tous if k != cle], 7)
                random.shuffle(l)
                setattr(self, nom_, tuple(l))
        self.f1, self.f2 = HA.fin_angle(list(self.ct), T, 4), HA.fin_angle(list(self.cs), S, 3)
        de = ep.get("langue") == "de"
        self.lignes = [("hook", "[chuchoté, inquiétant] Wer will dich töten… und wer rettet dich?" if de else "[chuchoté, inquiétant] Qui veut te tuer… et qui va te sauver ?"),
                       ("rv", f"[effrayé] {HA.TOUTES[T][4]} will dich töten… {HA.TOUTES[S][4]} will dich beschützen." if de else f"[effrayé] {HA.TOUTES[T][4]} veut te tuer… {HA.TOUTES[S][4]} veut te protéger.")]

    def roue(self, cles):
        """roue avec les vrais dessins quand tous les personnages en ont un (roue_scp.MODELES), sinon les icônes"""
        import roue_scp
        if cles not in self.roues:
            self.roues[cles] = roue_scp.roue(cles, HA.RW2) if all(k in roue_scp.MODELES for k in cles) else HA.roue(cles)
        return self.roues[cles]

    def planning(self, P, V):
        P["hook"] = .12
        self.sp1 = max(1.9, P["hook"] + V["hook"][1] - SPIN - .15)
        self.sp2 = self.sp1 + .4
        P["rv"] = SPIN + self.sp1 + .08
        self.vs = SPIN + self.sp2 + .55                      # duel plein écran
        self.fin = max(self.vs + 1.3, P["rv"] + V["rv"][1] + .1)
        return self.fin

    def sons(self, sfx, buf):
        S = lambda n: os.path.join(E.SONS, n + ".wav")
        clic = E.wav(os.path.join(E.SONS_R, "clic.wav"))[: int(.12 * SR)]
        sfx(S("tonnerre"), 0, .5)
        for fin, sp, n in ((self.f1, self.sp1, len(self.ct)), (self.f2, self.sp2, len(self.cs))):
            seg, prev = 360 / n, 0
            for fi in range(int(sp * 200)):
                k = int((HA.ang(fi / 200, fin, sp) + seg / 2) // seg)
                if k != prev:
                    E.poser(buf, clic, SPIN + fi / 200, .3)
                    prev = k
            sfx(S("impact"), SPIN + sp, .6)
        sfx(S("riser"), SPIN, .25, dmax=self.sp2)
        sfx(S("impact"), self.vs + .12, .6)
        sfx(S("impact"), self.vs + .5, .6)

    def images(self, MAX):
        """à appeler une fois, avant les images de l'histoire"""
        self.MAX = MAX
        fd = MAX.mod.fond(MAX.mod.ROUES).filter(ImageFilter.GaussianBlur(5)).convert("RGBA")
        self.bg = Image.blend(fd, Image.new("RGBA", (W, H), (10, 4, 8, 255)), .45)
        self.fl, self.mo = E.fleche().resize((100, 107)), E.moyeu().resize((110, 110))
        self.b1, self.b2 = E.bandeau(TL("QUI VEUT TE TUER ?"), (170, 20, 40)), E.bandeau(TL("QUI VIENT TE SAUVER ?"), (30, 140, 50))
        L, d = [], self.fin - self.vs
        for fi in range(int(self.fin * FPS) + 2):
            t = fi / FPS
            if self.vs <= t < self.fin:
                L += [(n, t - self.vs, (t - self.vs) / d, t) for n in (100, 101)]
        self.flux = MAX.images(L)
        self.cartes = {self.T: self.portrait(MAX, 100, self.T), self.S: self.portrait(MAX, 101, self.S)}

    def portrait(self, MAX, n, cle):
        c = HA.carte(cle, 62).convert("RGBA")
        w, h = c.size
        b, l, k = int(w * .035), int(w * .93), int(h * .73)
        im = MAX.mod.plan(n, 1.0, .75, 1.0).convert("RGB")
        lw = 640
        lh = int(lw * k / l)
        y = 1000 - lh // 2
        im = im.crop((540 - lw // 2, y, 540 + lw // 2, y + lh)).resize((l, k), Image.LANCZOS)
        m = Image.new("L", (l, k), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, l - 1, k + 40], radius=int(w * .05), fill=255)
        c.paste(im, (b, b), m)
        return c

    def image(self, t):
        """-> (image, hauteur des sous-titres ou None)"""
        import max2d as M
        if t >= self.vs:
            return self.duel(t - self.vs, next(self.flux), next(self.flux)), None
        z = 1.04 + .05 * t / self.vs
        fr = self.bg.resize((W, H), Image.BICUBIC, box=(W / 2 - W / 2 / z, H / 2 - H / 2 / z, W / 2 + W / 2 / z, H / 2 + H / 2 / z)).convert("RGB")
        M.fog(fr, 900, t, 60, .35)
        M.motes(fr, t * 3, (0, 0, W, H), (240, 230, 220), 120)
        fr, shake = fr.convert("RGBA"), 0
        for n, cy, cles, cle, sp, fin, bn in ((1, HA.CY1, self.ct, self.T, self.sp1, self.f1, self.b1), (2, HA.CY2, self.cs, self.S, self.sp2, self.f2, self.b2)):
            k = max(.05, E.ease_back(t / .4 - (0 if n == 1 else .15))) if t < .4 else 1.0
            r = self.roue(cles).rotate(-HA.ang(t - SPIN, fin, sp) if t >= SPIN else 0, resample=Image.BICUBIC)
            if k != 1:
                r = r.resize((max(1, int(HA.RW2 * k)),) * 2)
            fr.alpha_composite(r, (W // 2 - r.width // 2, cy - r.height // 2))
            fr.alpha_composite(self.mo, (W // 2 - 55, cy - 55))
            fr.alpha_composite(self.fl, (W // 2 - 50, cy - int(HA.RW2 * k) // 2 - 55))
            fr.alpha_composite(bn, (W // 2 - bn.width // 2, cy - HA.RW2 // 2 - (150 if n == 1 else 135)))
            st = SPIN + sp
            if t >= st:
                kk = E.ease_back((t - st) / .3)
                if kk > .05:
                    c = self.cartes[cle]
                    c = c.resize((max(1, int(c.width * kk)), max(1, int(c.height * kk))))
                    fr.alpha_composite(c, (W // 2 - c.width // 2, cy - c.height // 2))
                if t < st + .35:
                    shake = (1 - (t - st) / .35) * 20
                if t < st + .12:
                    fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), .35)
        if shake:
            fr = fr.transform((W, H), Image.AFFINE, (1, 0, shake * math.sin(t * 90), 0, 1, shake * math.cos(t * 70)))
        return fr, 1835

    def duel(self, e, a, b):
        fr = Image.new("RGBA", (W, H), (4, 4, 6, 255))
        for j, (im, poly, dy) in enumerate(((a, [(0, 0), (W, 0), (W, 850), (0, 1070)], -440), (b, [(0, 1070), (W, 850), (W, H), (0, H)], 460))):
            k = E.ease_out(min(1, max(0, (e - j * .22) / .25)), 3)
            dx = int((1 - k) * (-W if j == 0 else W))
            m = Image.new("L", (W, H), 0)
            ImageDraw.Draw(m).polygon([(x + dx, y) for x, y in poly], fill=255)
            c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            c.paste(im, (dx, dy))
            fr.paste(c, (0, 0), m)
        d = ImageDraw.Draw(fr)
        d.line([(0, 1070), (W, 850)], fill=(255, 210, 40, 255), width=12)
        for j, (cle, col, y, al) in enumerate(((self.T, (255, 60, 50), 70, 0), (self.S, (90, 230, 110), H - 330, 1))):
            k = E.ease_back(min(1, max(0, (e - .2 - j * .22) / .3)))
            if k > .05:
                im = E.texte_img(HA.TOUTES[cle][0], 120, fill=col, stroke=13)
                z = min(1, 960 / im.width) * k
                im = im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))))
                fr.alpha_composite(im, (W // 2 - im.width // 2, y))
        if e > .5:
            k = E.ease_back(min(1, (e - .5) / .3))
            v = E.texte_img("VS", 230, fill=E.JAUNE, stroke=16)
            v = v.resize((max(1, int(v.width * max(.05, k))), max(1, int(v.height * max(.05, k)))))
            fr.alpha_composite(v, (W // 2 - v.width // 2, 960 - v.height // 2))
        s = 18 * max(0, 1 - (e - .22) / .3) if .22 < e < .52 else 0
        if s:
            fr = fr.transform((W, H), Image.AFFINE, (1, 0, s * math.sin(e * 90), 0, 1, s * math.cos(e * 70)))
        return fr
