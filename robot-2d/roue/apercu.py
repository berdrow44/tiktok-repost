# aperçu : python apercu.py dessins/max_x.py [plan[:u] ...]  -> apercu1.jpg…  (sans arguments : tous les plans)
import os, sys, importlib.util, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from PIL import Image
def charger(f): s = importlib.util.spec_from_file_location("dessins_ep", os.path.join(ICI, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def prep(f, n): charger(f).fond(n)
def un(a):
    f, i, u = a; import rendu_max; m = charger(f); t0 = time.time()
    try: im = rendu_max.image(m, (i, u * 4, u, i * 4 + u * 4, .55, .6 if u > .55 and i in getattr(m, 'PARLANTS', ()) else 0.0)).resize((360, 640), Image.LANCZOS); return im, f"{i}:{u} {time.time() - t0:.1f}s"
    except Exception as ex:
        import traceback; return Image.new("RGB", (360, 640), (255, 0, 255)), f"PLAN {i}:{u} ERREUR " + traceback.format_exc().strip().splitlines()[-1] + " | " + "".join(traceback.format_exc().splitlines()[-4:-1])[:300]
if __name__ == "__main__":
    from multiprocessing import Pool
    f = sys.argv[1]; P = [(f, int(x.split(":")[0]), float((x.split(":") + [".6"])[1])) for x in sys.argv[2:]] 
    if not P:                                              # tous les plans, y compris chaque image de SHOTS
        S = getattr(charger(f), "SHOTS", {})
        for i in range(max([24] + list(S)) + 1):
            m = sorted(.55 if x[0] == "dit" else x[0] for x in S.get(i, [])) + [1.0]
            P += [(f, i, round(a + (b - a) * .6, 2)) for a, b in zip(m, m[1:])] or [(f, i, .6)]
    if hasattr(charger(f), "DEC"):
        with Pool(min(8, os.cpu_count())) as p: p.starmap(prep, [(f, n) for n in charger(f).DEC])
    with Pool(min(8, os.cpu_count())) as p: R = p.map(un, P, chunksize=1)
    print(" | ".join(r[1] for r in R))
    for a in range(0, len(R), 10): sh = Image.new("RGB", (1800, 1280)); [sh.paste(r[0], (i % 5 * 360, i // 5 * 640)) for i, r in enumerate(R[a:a + 10])]; sh.save(os.path.join(ICI, f"apercu{a // 10 + 1}.jpg"), quality=90)
