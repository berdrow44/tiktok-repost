"""Mémoire de la ville (etat.json) + lecture des commentaires YouTube + choix du prochain épisode."""
import os, sys, json, random, urllib.parse
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "robot"))
from common import http, llm
import batiments

ETAT = os.path.join(ICI, "etat.json")

# Ce que le maire construit lui-même tant que personne n'a commenté
PROJETS_MAIRE = [
    ("boutique", "MAIRIE", "la mairie", "#1f4fbf"), ("ecole", "ÉCOLE", "l'école", "#3fb37f"),
    ("caserne", "POMPIERS", "la caserne des pompiers", "#d8282b"), ("hopital", "HÔPITAL", "l'hôpital", "#2f8fd0"),
    ("stade", "STADE", "le stade", "#2f6bd0"), ("ferme", "FERME", "la ferme", "#b8322f"),
    ("boutique", "BOULANGERIE", "la boulangerie", "#d62f2f"), ("boutique", "PIZZERIA", "la pizzeria", "#3fb37f"),
    ("immeuble", "HÔTEL", "l'hôtel", "#b05ad9"), ("chateau", "CHÂTEAU", "le château", "#7d5aa6"),
]


def charger():
    if os.path.exists(ETAT):
        return json.load(open(ETAT, encoding="utf-8"))
    return {"episode": 0, "habitants": [], "constructions_maire": [], "commentaires_vus": [], "videos": []}


def sauver(e):
    e["commentaires_vus"] = e["commentaires_vus"][-3000:]
    json.dump(e, open(ETAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def _api(tok, chemin, **params):
    return http("https://www.googleapis.com/youtube/v3/" + chemin + "?" + urllib.parse.urlencode(params),
                headers={"Authorization": f"Bearer {tok}"}, tries=3)


def commentaires(tok):
    """Commentaires récents de toute la chaîne (droit youtube.force-ssl ou youtube.readonly nécessaire)."""
    ch = _api(tok, "channels", part="id", mine="true")["items"][0]["id"]
    r = _api(tok, "commentThreads", part="snippet", allThreadsRelatedToChannelId=ch, maxResults=100, order="time")
    out = []
    for it in r.get("items", []):
        s = it["snippet"]["topLevelComment"]["snippet"]
        if s.get("authorChannelId", {}).get("value") == ch:
            continue
        out.append({"id": it["id"], "auteur": s.get("authorDisplayName", ""), "texte": s.get("textOriginal", ""),
                    "likes": s.get("likeCount", 0)})
    return out


TRI = """Tu gères une série YouTube Shorts « Dans cette ville, 1 abonné = 1 habitant ». Les gens demandent en commentaire ce qu'ils veulent construire ou quel métier ils veulent.
Voici des commentaires (JSON). Garde ceux qui contiennent une vraie demande de construction ou de métier, gentille et sans contenu choquant, insultant, sexuel, politique ou de marque déposée.
Pour chacun gardé, réponds :
- "id" : l'id du commentaire
- "metier" : le métier de la personne, en un mot, choisi si possible parmi {metiers} (sinon un mot simple)
- "type" : le type de bâtiment parmi {types}
- "enseigne" : le texte de l'enseigne en MAJUSCULES, 1 à 2 mots, 14 lettres max (ex: BOULANGERIE, PIZZERIA, SALLE DE SPORT)
- "couleur" : une couleur vive en hexadécimal qui va avec le bâtiment
- "batiment" : le bâtiment avec son article, pour la voix (ex: "sa boulangerie", "sa salle de sport")
- "pseudo_lu" : le pseudo écrit comme il se prononce, sans @, sans chiffres ni points inutiles (ex: "@nanou.du.64" -> "Nanou")
Commentaires : {coms}
Réponds UNIQUEMENT en JSON : {{"demandes": [ ... ]}}"""


def demandes(coms):
    if not coms:
        return []
    r = llm(TRI.format(metiers=", ".join(batiments.TENUES), types=", ".join(batiments.TYPES),
                       coms=json.dumps([{"id": c["id"], "texte": c["texte"][:200]} for c in coms], ensure_ascii=False)))
    par_id = {c["id"]: c for c in coms}
    out = []
    for d in r.get("demandes", []):
        c = par_id.get(d.get("id"))
        if not c:
            continue
        d.update(auteur=c["auteur"], likes=c["likes"])
        if d.get("type") not in batiments.TYPES:
            d["type"] = "boutique"
        out.append(d)
    return sorted(out, key=lambda d: -d["likes"])


def prochain(e, tok=None):
    """Choisit le contenu du prochain épisode : un nouvel habitant si une demande existe, sinon un projet du maire."""
    if tok:
        try:
            coms = [c for c in commentaires(tok) if c["id"] not in e["commentaires_vus"]]
            deja = {h["auteur"] for h in e["habitants"]}
            coms = [c for c in coms if c["auteur"] not in deja]
            ds = demandes(coms)
            e["commentaires_vus"] += [c["id"] for c in coms]
            if ds:
                d = ds[0]
                e["commentaires_vus"] = [i for i in e["commentaires_vus"] if i not in {x["id"] for x in ds[1:]}]  # les autres restent pour plus tard
                return {"genre": "habitant", **d}
        except Exception as ex:  # droit manquant, quota... : on fait un épisode du maire
            print("Commentaires indisponibles :", ex)
    faits = set(e["constructions_maire"])
    for t, ens, bat, col in PROJETS_MAIRE:
        if ens not in faits:
            return {"genre": "maire", "type": t, "enseigne": ens, "batiment": bat, "couleur": col, "metier": "maire"}
    t, ens, bat, col = random.choice(PROJETS_MAIRE)
    return {"genre": "maire", "type": t, "enseigne": ens, "batiment": bat, "couleur": col, "metier": "maire"}
