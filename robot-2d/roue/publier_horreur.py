"""GitHub Actions : rend chaque épisode en attente (episodes/a_publier/*.json), le publie sur YouTube,
le range dans episodes/publies/, et relève les votes A/B de l'épisode précédent (etat_horreur.json).
NO_UPLOAD=1 : rend sans publier."""
import os, sys, json, glob, re, shutil, datetime, urllib.parse
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "robot"))
from common import http

import voix_fr
os.environ["FISH_VOICE"] = voix_fr.CRIER      # voix française de ce format (choix du créateur, 24 déc. 2026)
from voix_de import VOIX_DE   # voix allemande choisie par le créateur (réglages dans voix_de.py) : jamais son clone en allemand

ETAT = os.path.join(ICI, "etat_horreur.json")
TAGS = ["horreur", "roue", "scp", "creepypasta", "qui veut te tuer", "a ou b", "shorts"]


def charger():
    if os.path.exists(ETAT):
        return json.load(open(ETAT, encoding="utf-8"))
    return {"episode": 0, "videos": []}


def votes(tok, vid):
    """Compte les A / B dans les commentaires d'une vidéo (les likes comptent comme votes)."""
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
        for v in e["videos"][-4:]:          # met à jour les votes des derniers épisodes
            try:
                v["votes"] = votes(tok, v["id"])
            except Exception as ex:
                print("Votes indisponibles :", ex)
    import horreur_auto
    for f in sorted(glob.glob(os.path.join(ICI, "episodes", "a_publier", "*.json"))):
        ep = json.load(open(f, encoding="utf-8"))
        ep.setdefault("episode", e["episode"] + 1)
        import voix
        voix.VOIX = ep.get("voix") or (VOIX_DE if ep.get("langue") == "de" else os.environ.get("FISH_VOICE", voix.VOIX))
        os.environ["LANGUE"] = ep.get("langue", "fr")
        if ep.get("langue") == "de":
            ep["test"] = True                               # version allemande : envoyée au créateur, JAMAIS publiée
            ep.pop("youtube", None)
        if ep.get("langue") == "de":                        # TikTok allemand : plus d'1 minute ; YouTube français : 20 à 30 s (23 déc. 2026)
            ep["duree_min"], ep["duree_max"] = ep.get("duree_min", 62), ep.get("duree_max", 90)
        elif not ep.get("test"):
            ep["duree_min"], ep["duree_max"] = 18, 33
        out = os.path.join(ICI, "build", os.path.basename(f)[:-5])
        final, duree = horreur_auto.fabriquer(ep, out)
        print("Rendu :", final, f"{duree:.1f} s")
        if ep.get("test"):                  # épisode test : jamais public ni compté dans la série
            os.makedirs(os.path.join(ICI, "episodes", "tests"), exist_ok=True)
            cible = os.path.join(ICI, "episodes", "tests", os.path.basename(f))
            shutil.move(f, cible)
            ep["duree"] = round(duree, 1)
            json.dump(ep, open(cible, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            if publier and ep.get("youtube") == "unlisted":   # à la demande du créateur : envoi en NON RÉPERTORIÉ, lien noté dans le fichier test
                import youtube
                ep["youtube_id"] = youtube.envoyer(final, ep["titre"], ep["description"], TAGS, statut="unlisted")
                json.dump(ep, open(cible, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            continue
        if not publier:
            continue
        import youtube
        vid = youtube.envoyer(final, ep["titre"], ep["description"], TAGS)
        e["episode"] += 1
        e["videos"].append({"id": vid, "date": datetime.datetime.utcnow().isoformat(timespec="minutes"), "fichier": os.path.basename(f),
                            "titre": ep["titre"], "tueur": ep["tueur"], "sauveur": ep["sauveur"], "choix": ep["choix"], "duree": round(duree, 1)})
        os.makedirs(os.path.join(ICI, "episodes", "publies"), exist_ok=True)
        shutil.move(f, os.path.join(ICI, "episodes", "publies", os.path.basename(f)))
    json.dump(e, open(ETAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
