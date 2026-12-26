# publier.py <episode> <short.mp4> : met la version francaise sur YouTube (une seule fois) et la note dans etat.json. Jamais l'allemand, jamais un test.
import datetime, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(ICI), "robot")); EP, VIDEO = sys.argv[1:3]
D = json.load(open(f"{ICI}/episodes/{EP}.json", encoding="utf-8")); F = ICI + "/etat.json"; E = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {"videos": []}
if D["langue"] != "fr" or D.get("test", True): print("Pas de publication (allemand ou test)"); sys.exit()
if any(v["episode"] == EP for v in E["videos"]): print("Déjà publié"); sys.exit()
import youtube
os.environ["LANGUE"] = "fr"; vid = youtube.envoyer(VIDEO, D["titre"], D["description"], D.get("tags", ["horreur", "histoire", "animation", "shorts"]), statut=D.get("statut", "public"))   # "statut": "unlisted" dans l'episode = essai non repertorie
E["videos"].append({"id": vid, "episode": EP, "titre": D["titre"], "concept": D.get("concept", ""), "choix": D.get("choix"), "date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes")})
json.dump(E, open(F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
