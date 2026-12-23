"""Envoi sur YouTube (API Data v3, envoi reprenable) + miniature. Jeton : YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN."""
import os, sys, json, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import env, http


def jeton():
    data = urllib.parse.urlencode({"client_id": env("YT_CLIENT_ID"), "client_secret": env("YT_CLIENT_SECRET"),
                                   "refresh_token": env("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}).encode()
    return http("https://oauth2.googleapis.com/token", data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}, tries=3)["access_token"]


def envoyer(video, titre, description, tags, miniature=None, statut=None):
    statut = statut or os.environ.get("YT_PRIVACY", "public")
    tok = jeton()
    meta = {"snippet": {"title": titre[:100], "description": description[:4900], "tags": tags[:30],
                        "categoryId": "1", "defaultLanguage": os.environ.get("LANGUE", "fr"), "defaultAudioLanguage": os.environ.get("LANGUE", "fr")},
            "status": {"privacyStatus": statut, "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    taille = os.path.getsize(video)
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(meta).encode(), method="POST",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(taille)})
    url = urllib.request.urlopen(req, timeout=120).headers["Location"]
    with open(video, "rb") as f:
        req = urllib.request.Request(url, data=f, method="PUT",
                                     headers={"Content-Type": "video/mp4", "Content-Length": str(taille)})
        vid = json.load(urllib.request.urlopen(req, timeout=3600))["id"]
    print("Vidéo en ligne : https://youtu.be/" + vid, f"({statut})")
    if miniature:
        try:
            req = urllib.request.Request(
                f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                data=open(miniature, "rb").read(), method="POST",
                headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"})
            urllib.request.urlopen(req, timeout=120)
            print("Miniature ajoutée")
        except Exception as e:  # chaîne non vérifiée par téléphone, par exemple
            print("Miniature refusée :", e, getattr(e, "read", lambda: b"")()[:300])
    return vid
