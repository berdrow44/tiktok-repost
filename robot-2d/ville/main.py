"""Robot « Dans cette ville » : fabrique et publie le prochain Short.
Variables : FISH_API_KEY, GEMINI_API_KEY (ou AGNES_API_KEY), YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
NO_UPLOAD=1 : fabrique sans publier (et sans toucher à la mémoire)."""
import os, sys, random, datetime
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "robot"))
import donnees, episode

TAGS = ["dans cette ville", "1 abonné = 1 habitant", "ville", "abonnés", "construction", "maire", "shorts"]


def titre(c, n):
    if c["genre"] == "habitant":
        a = c.get("auteur", "").lstrip("@")
        return random.choice([f"{a} devient {c['metier']} dans ma ville 🏠", f"Nouvel habitant : {a} 🏠 1 abonné = 1 habitant",
                              f"J'ai construit {c['batiment'].replace('sa ', 'la ').replace('son ', 'le ')} de {a} 🏠"])[:95] + " #shorts"
    return random.choice([f"Le maire construit {c['batiment']} tout seul 🏠", "Dans cette ville, 1 abonné = 1 habitant 🏠",
                          f"Ma ville n'a que {n} habitant{'s' if n > 1 else ''}… 🏠"])[:95] + " #shorts"


def main():
    e = donnees.charger()
    publier = not os.environ.get("NO_UPLOAD")
    tok = None
    if os.environ.get("YT_REFRESH_TOKEN"):
        import youtube
        try:
            tok = youtube.jeton()
        except Exception as ex:
            print("Jeton YouTube :", ex)
    n_avant = 1 + len(e["habitants"])
    out = os.path.join(ICI, "build", f"ep{e['episode'] + 1:04d}")
    if e["episode"] == 0:  # tout premier Short : la présentation du concept
        import short
        short.main(out)
        final, c = os.path.join(out, "short.mp4"), {"genre": "intro"}
        tt = "Dans cette ville, il n'y a que le maire… 1 abonné = 1 habitant 🏠 #shorts"
    else:
        c = donnees.prochain(e, tok)
        print("Épisode :", c)
        final, phrases = episode.fabriquer(c, n_avant, out)
        tt = titre(c, n_avant)
    desc = ("Dans cette ville, 1 abonné = 1 habitant 🏠\nAbonne-toi pour devenir habitant, et dis-moi en commentaire "
            "ton métier ou ce que tu veux construire : je l'ajoute dans un prochain épisode 👇\n\n#danscetteville #ville #abonnés #shorts")
    if not publier:
        print("Test sans publication :", final, "|", tt)
        return
    import youtube
    vid = youtube.envoyer(final, tt, desc, TAGS)
    e["episode"] += 1
    e["videos"].append({"id": vid, "date": datetime.datetime.utcnow().isoformat(timespec="minutes"), "titre": tt})
    if c["genre"] == "habitant":
        e["habitants"].append({k: c.get(k) for k in ("auteur", "metier", "type", "enseigne", "couleur")})
    elif c["genre"] == "maire":
        e["constructions_maire"].append(c["enseigne"])
    donnees.sauver(e)


if __name__ == "__main__":
    main()
