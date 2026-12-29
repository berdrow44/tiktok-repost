# publier_buffer.py : programme une video allemande sur TikTok par Buffer, depuis GitHub, sans Claude. Cle : variable BUFFER_API_KEY (secret GitHub), jamais dans le depot.
#   python publier_buffer.py etat                       : teste la connexion, ne publie rien
#   python publier_buffer.py poster <episode> <mp4>     : programme la video
# L'episode doit avoir "langue": "de" et "tiktok": {"compte": "dunkelakte5", "quand": "2026-12-30T12:00", "texte": "..."} (heure de Paris).
import base64, datetime as dt, json, os, subprocess, sys, urllib.error, urllib.request
from zoneinfo import ZoneInfo

ICI = os.path.dirname(os.path.abspath(__file__)); PARIS = ZoneInfo("Europe/Paris")
COMPTES = ("dunkelakte5",)      # les autres comptes : seulement sur feu vert du createur


def requete(url, donnees, entetes):
    r = urllib.request.Request(url, data=donnees, method="POST", headers={"Authorization": "Bearer " + os.environ["BUFFER_API_KEY"].strip(), "User-Agent": "poster-buffer/1.0", **entetes})
    try:
        with urllib.request.urlopen(r, timeout=600) as rep: return json.load(rep)
    except urllib.error.HTTPError as e: sys.exit(f"Buffer a refuse ({e.code}) : {e.read().decode('utf-8', 'replace')[:300]}")


def gql(q, v=None):
    r = requete("https://api.buffer.com", json.dumps({"query": q, "variables": v or {}}).encode(), {"Content-Type": "application/json"})
    if r.get("errors"): sys.exit("Erreur Buffer : " + json.dumps(r["errors"], ensure_ascii=False)[:500])
    return r["data"]


def heure(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(PARIS)


def connexion():
    org = gql("query{ account { organizations { id } } }")["account"]["organizations"][0]["id"]
    return org, {c["name"]: c for c in gql("query($i: ChannelsInput!){ channels(input:$i){ id name isDisconnected } }", {"i": {"organizationId": org}})["channels"]}


def posts(org, canaux, statuts, debut=None):
    f = {"channelIds": canaux, "status": statuts}
    if debut: f["dueAt"] = {"start": debut.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    return [e["node"] for e in gql("query($i: PostsInput!){ posts(input:$i, first:50){ edges { node { id status dueAt channelId } } } }", {"i": {"organizationId": org, "filter": f}})["posts"]["edges"]]


def etat():
    org, canaux = connexion()
    for n, c in canaux.items(): print(n, "DECONNECTE" if c["isDisconnected"] else "connecte", "" if n in COMPTES else "(envoi bloque)")
    print("Posts en attente :", len(posts(org, [c["id"] for c in canaux.values()], ["scheduled", "sending"])))
    print("CONNEXION BUFFER OK")


def poster(ep, video):
    d = json.load(open(f"{ICI}/episodes/{ep}.json", encoding="utf-8")); t = d.get("tiktok")
    if d["langue"] != "de" or not t: print("Pas de TikTok prevu pour cet episode"); return
    assert t["compte"] in COMPTES, "compte bloque : " + t["compte"]
    assert t["texte"].strip(), "texte vide"
    quand = dt.datetime.fromisoformat(t["quand"]).replace(tzinfo=PARIS)
    if quand < dt.datetime.now(PARIS) + dt.timedelta(minutes=10): sys.exit("Heure de sortie depassee : rien n'est programme")
    taille = os.path.getsize(video); assert taille <= 100_000_000, "video de plus de 100 Mo"
    duree = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True, check=True).stdout)
    assert duree > 60, f"video de {duree:.1f} s : il faut plus d'une minute"
    org, canaux = connexion(); c = canaux[t["compte"]]; assert not c["isDisconnected"], "compte deconnecte dans Buffer"
    if any(p["dueAt"] and heure(p["dueAt"]).date() == quand.date() for p in posts(org, [c["id"]], ["scheduled", "sending", "sent"], quand.replace(hour=0, minute=0))):
        print("Deja un TikTok ce jour-la : rien n'est programme"); noter(ep, d); return      # evite aussi les doublons si le passage est relance
    b = lambda s: base64.b64encode(s.encode()).decode()
    m = requete("https://uploads.buffer.com/uploads", open(video, "rb").read(), {"Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream", "Upload-Length": str(taille), "Upload-Metadata": f"filename {b('video.mp4')},organizationId {b(org)}"})
    r = gql("mutation($i: CreatePostInput!){ createPost(input:$i){ __typename ... on PostActionSuccess { post { id status dueAt } } ... on MutationError { message } } }", {"i": {
        "text": t["texte"], "channelId": c["id"], "schedulingType": "automatic", "mode": "customScheduled", "dueAt": quand.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "assets": [{"video": {"id": m["id"]}}], "metadata": {"tiktok": {"isAiGenerated": True}}}})["createPost"]
    if "post" not in r: sys.exit("Buffer a refuse le post : " + r.get("message", r["__typename"]))
    print("PROGRAMME :", t["compte"], heure(r["post"]["dueAt"]).strftime("%d/%m/%Y %H:%M"), "(Paris)")
    noter(ep, d)


def noter(ep, d):
    """etat.json : prochain.py ne refabrique jamais un episode deja note"""
    f = ICI + "/etat.json"; e = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"videos": []}
    if any(v["episode"] == ep for v in e["videos"]): return
    e["videos"].append({"id": "", "ou": "tiktok " + d["tiktok"]["compte"], "episode": ep, "titre": d["titre"], "concept": d.get("concept", ""), "choix": d.get("choix"), "date": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")})
    json.dump(e, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    etat() if sys.argv[1:] == ["etat"] else poster(*sys.argv[2:4]) if sys.argv[1:2] == ["poster"] and len(sys.argv) == 4 else sys.exit("etat | poster <episode> <mp4>")
