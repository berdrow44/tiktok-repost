# contrôle avant rendu : python planche_rapide.py dessins/max_x.py <dossier des voix> <episode.json> -> rapide1.jpg… (3 images par plan réel, avec les vraies durées)
import json, os, sys
from multiprocessing import Pool
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from apercu import charger, prep


def un(a):
    import rendu_max
    f, x = a
    return rendu_max.image(charger(f), x).resize((180, 320), Image.LANCZOS)


if __name__ == "__main__":
    import subprocess
    f, o, ep = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
    du = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    if "scenes" in ep:                                    # Roues horreur
        ep["plans"], ep["fin"] = ep["scenes"][:-1], ep["scenes"][-1]
    m, L, t = charger(f), [], .1
    for n, p in enumerate(ep["plans"] + [ep["fin"], {"choix": 1}, {"cta": 1}]):
        k = f"p{n:02d}" if "texte" in p else "choix" if "choix" in p else "cta"
        i = p.get("plan", n) if "texte" in p else getattr(m, "PLAN_CHOIX", len(ep["plans"]) + 1) + ("cta" in p)
        d, dit = du(os.path.join(o, f"v_{k}_c.wav")) + (3.15 if k == "choix" else .5 if k == "cta" else .05), .5
        if p.get("dit"):
            c = os.path.join(o, f"dit_{k}_c.wav")
            c = c if os.path.exists(c) else c[:-6] + ".mp3"
            a = d + .13
            d += .43 + du(c)
            dit = a / d
        B = sorted((dit if s[0] == "dit" else s[0]) for s in getattr(m, "SHOTS", {}).get(i, [(0, None)])) + [1.0]
        for a, b in zip(B, B[1:]):
            print(f"plan {i} : image de {(b - a) * d:.2f} s" + ("  <- TROP COURT" if (b - a) * d < .55 else "  <- LONG" if (b - a) * d > 3.2 else ""))
            for q in (.15, .5, .88):
                u = a + (b - a) * q
                L.append((f, (i, u * d, u, t + u * d, dit, .6 if p.get("dit") and u > dit else 0.0)))
        t += d
    with Pool(min(8, os.cpu_count())) as p:
        p.starmap(prep, [(f, n) for n in m.DEC])
        R = p.map(un, L, chunksize=1)
    print(len(L) // 3, "images différentes,", round(t, 1), "s")
    for a in range(0, len(R), 40):
        sh = Image.new("RGB", (1800, 1280))
        [sh.paste(r, (i % 10 * 180, i // 10 * 320)) for i, r in enumerate(R[a:a + 40])]
        sh.save(os.path.join(ICI, f"rapide{a // 40 + 1}.jpg"), quality=88)
