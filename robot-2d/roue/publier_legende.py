"""GitHub Actions : rend chaque épisode « Légendes / SCP » en attente (episodes_legende/a_publier/*.json),
le publie sur YouTube, le range dans episodes_legende/publies/, relève les votes A/B (etat_legende.json).
Épisode avec "test": true -> rendu seulement (vidéo dans Actions > Artifacts), ni publié ni noté, JSON rangé dans tests/.
NO_UPLOAD=1 : rend sans publier."""
import os, sys, json, glob, re, shutil, datetime, urllib.parse
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "robot"))
from common import http
os.environ["FISH_VOICE"] = "77d793491fe74652927f5e278cb1decd"   # « Ma voix (clone) », voix de la 1re vidéo longue (choix du créateur, 23 déc. 2026)

import voix_fr
os.environ["FISH_VOICE"] = voix_fr.RACONTE      # voix française de ce format (choix du créateur, 24 déc. 2026)
from voix_de import VOIX_DE   # voix allemande choisie par le créateur (réglages dans voix_de.py) : jamais son clone en allemand

ETAT = os.path.join(ICI, "etat_legende.json")
DOSSIER = os.path.join(ICI, "episodes_legende")
TAGS = ["scp", "scp fondation", "legende urbaine", "horreur", "creepypasta", "a ou b", "shorts"]


def charger():
    if os.path.exists(ETAT):
        return json.load(open(ETAT, encoding="utf-8"))
    return {"episode": 0, "videos": []}


def votes(tok, vid):
    """Compte les A / B dans les commentaires (les likes comptent comme votes)."""
    a = b = 0
    tops = []
    r = http("https://www.googleapis.com/youtube/v3/commentThreads?" + urllib.parse.urlencode(
        dict(part="snippet", videoId=vid, maxResults=100, order="relevance")), headers={"Authorization": f"Bearer {tok}"}, tries=3)
    for it in r.get("items", []):
        s = it["snippet"]["topLevelComment"]["snippet"]
        tx = s.get("textOriginal", "")
        poids = 1 + s.get("likeCount", 0)
        m = re.search(r"(?<![a-z])([ab])(?![a-z])", tx.lower())
        if m:
            if m.group(1) == "a":
                a += poids
            else:
                b += poids
        if len(tops) < 8:
            tops.append(tx[:200])
    return {"A": a, "B": b, "commentaires": tops}


def main():
    e = charger()
    publier = not os.environ.get("NO_UPLOAD")
    tok = None
    if publier:
        import youtube
        tok = youtube.jeton()
        for v in e["videos"][-4:]:
            try:
                v["votes"] = votes(tok, v["id"])
            except Exception as ex:
                print("Votes indisponibles :", ex)
    for f in sorted(glob.glob(os.path.join(DOSSIER, "a_publier", "*.json"))):
        ep = json.load(open(f, encoding="utf-8"))
        nom = os.path.basename(f)
        import voix
        voix.VOIX = ep.get("voix") or (VOIX_DE if ep.get("langue") == "de" else os.environ.get("FISH_VOICE", voix.VOIX))
        os.environ["LANGUE"] = ep.get("langue", "fr")
        if ep.get("langue") == "de":
            ep["test"] = True                               # version allemande : envoyée au créateur, JAMAIS publiée
        if ep.get("langue") == "de":                        # TikTok allemand : plus d'1 minute ; YouTube français : 20 à 30 s (23 déc. 2026)
            ep["duree_min"], ep["duree_max"] = ep.get("duree_min", 62), ep.get("duree_max", 90)
        elif not ep.get("test"):
            ep["duree_min"], ep["duree_max"] = 18, 33
        out = os.path.join(ICI, "build_legende", nom[:-5])
        if ep.get("dessins"):                              # format ILLUSTRÉ (dessins en code), validé le 20 déc. 2026
            import legende_illustre
            final, duree = legende_illustre.fabriquer(ep, out)
        else:
            import legende_auto
            final, duree = legende_auto.fabriquer(ep, out)
        print("Rendu :", final, f"{duree:.1f} s")
        if ep.get("test"):                                  # TEST : jamais publié, jamais noté
            os.makedirs(os.path.join(DOSSIER, "tests"), exist_ok=True)
            shutil.move(f, os.path.join(DOSSIER, "tests", nom))
            continue
        if not publier:
            continue
        import youtube
        os.environ["YT_PRIVACY"] = ep.get("visibilite", os.environ.get("YT_PRIVACY", "public"))
        vid = youtube.envoyer(final, ep["titre"], ep["description"], TAGS)
        e["episode"] += 1
        e["videos"].append({"id": vid, "date": datetime.datetime.utcnow().isoformat(timespec="minutes"), "fichier": nom,
                            "titre": ep["titre"], "creature": ep["creature"], "choix": ep.get("choix"), "format": "illustre" if ep.get("dessins") else "pantins", "visibilite": os.environ["YT_PRIVACY"], "duree": round(duree, 1)})
        os.makedirs(os.path.join(DOSSIER, "publies"), exist_ok=True)
        shutil.move(f, os.path.join(DOSSIER, "publies", nom))
    json.dump(e, open(ETAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
