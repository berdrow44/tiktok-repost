"""fabrique.py <nom> [--ranger] : sculpte + calcule toutes les images d'un monstre, puis les range en rendus/<nom>/*.webp + planche.jpg.
Sur GitHub, le workflow monstre3d.yml le fait tout seul dès qu'une fiche est poussée. PLANS (facultatif) = plans séparés par des virgules. BLENDER = chemin de Blender (sinon : pip install bpy)."""
import glob, os, subprocess, sys
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fiche
PLANS = (os.environ.get("PLANS") or "debout,vitre,derriere,gros,charge").split(",")
def calculer(nom):
    subprocess.run([sys.executable, f"{ICI}/sculpte.py", nom], check=True); b = os.environ.get("BLENDER")
    for p in PLANS: subprocess.run(([b, "-b", "--factory-startup", "-P", f"{ICI}/monstre.py"] if b else [sys.executable, f"{ICI}/monstre.py"]) + ["--", nom, p], check=True)
def ranger(nom):
    L = sorted(glob.glob(f"{fiche.travail(nom)}/png/*.png")); assert L, "aucune image"; R = f"{ICI}/rendus/{nom}"; os.makedirs(R, exist_ok=True)
    for f in L: Image.open(f).convert("RGBA").save(f"{R}/{os.path.basename(f)[:-4]}.webp", quality=84, method=4)
    T = []
    for p in sorted({os.path.basename(f).rsplit("_", 1)[0] for f in L}): q = [f for f in L if os.path.basename(f).rsplit("_", 1)[0] == p]; T += [q[0], q[len(q) // 2], q[-1]]
    sh = Image.new("RGB", (300 * 6, 400 * ((len(T) + 5) // 6)), (70, 84, 120))
    for i, f in enumerate(T): im = Image.open(f).convert("RGBA"); im.thumbnail((300, 400)); x, y = i % 6 * 300, i // 6 * 400; sh.paste(im, (x + (300 - im.width) // 2, y), im); ImageDraw.Draw(sh).text((x + 8, y + 6), os.path.basename(f)[:-4], fill=(255, 255, 255))
    sh.save(f"{R}/planche.jpg", quality=88); print(nom, len(L), "images rangées,", sum(os.path.getsize(f) for f in glob.glob(R + "/*.webp")) // 1024, "Ko")
if __name__ == "__main__":
    n = sys.argv[1]
    if "--ranger" not in sys.argv: calculer(n)
    ranger(n)
