"""envoi : fait arriver la vidéo allemande dans la session Claude (le téléchargement des artifacts y est bloqué).
  python envoi.py demander <run_id> <dossier_privé>   (session) crée une clé jetable et écrit envoi/demande.json -> commit + push
  python envoi.py chiffrer <video> <dossier_sortie>   (GitHub Actions, envoi_video.yml) chiffre la vidéo avec la clé publique
  python envoi.py recevoir <dossier_privé> <sortie>   (session) lit la branche envoi-video et déchiffre
Le dépôt est public : seule la session qui a la clé privée peut lire la vidéo. La clé privée ne va jamais dans le dépôt."""
import os, sys, json, glob, hashlib, secrets, subprocess, tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
DEMANDE = os.path.join(ICI, "envoi", "demande.json")
BRANCHE = "envoi-video"
MORCEAU = 45 * 1024 * 1024            # sous les limites de taille de GitHub


def run(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, **k).stdout


def aes(sens, mdp, entree, sortie):
    run("openssl", "enc", sens, "-aes-256-cbc", "-pbkdf2", "-pass", "file:" + mdp, "-in", entree, "-out", sortie)


def rsa(sens, cle, donnees, public=False):
    return run("openssl", "pkeyutl", sens, "-inkey", cle, *(["-pubin"] if public else []),
               "-pkeyopt", "rsa_padding_mode:oaep", input=donnees)


def demander(run_id, prive):
    os.makedirs(prive, mode=0o700, exist_ok=True)
    cle = os.path.join(prive, "cle.pem")
    run("openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072", "-out", cle)
    pub = run("openssl", "pkey", "-in", cle, "-pubout").decode()
    os.makedirs(os.path.dirname(DEMANDE), exist_ok=True)
    json.dump({"run_id": int(run_id), "cle_publique": pub}, open(DEMANDE, "w"), indent=1)


def chiffrer(video, out):
    d = json.load(open(DEMANDE))
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        mdp, pub, enc = (os.path.join(t, n) for n in ("mdp", "pub.pem", "video.enc"))
        k = secrets.token_hex(32)
        open(mdp, "w").write(k)
        open(pub, "w").write(d["cle_publique"])
        aes("-e", mdp, video, enc)
        open(os.path.join(out, "cle.bin"), "wb").write(rsa("-encrypt", pub, k.encode(), public=True))
        with open(enc, "rb") as f:
            for i, bloc in enumerate(iter(lambda: f.read(MORCEAU), b"")):
                open(os.path.join(out, f"video.{i:03d}"), "wb").write(bloc)
    json.dump({"run_id": d["run_id"], "sha256": hashlib.sha256(open(video, "rb").read()).hexdigest()},
              open(os.path.join(out, "info.json"), "w"))


def dechiffrer(dossier, prive, sortie):
    with tempfile.TemporaryDirectory() as t:
        mdp, enc = os.path.join(t, "mdp"), os.path.join(t, "video.enc")
        open(mdp, "wb").write(rsa("-decrypt", os.path.join(prive, "cle.pem"), open(os.path.join(dossier, "cle.bin"), "rb").read()))
        with open(enc, "wb") as f:
            for m in sorted(glob.glob(os.path.join(dossier, "video.[0-9]*"))):
                f.write(open(m, "rb").read())
        aes("-d", mdp, enc, sortie)
    info = json.load(open(os.path.join(dossier, "info.json")))
    assert hashlib.sha256(open(sortie, "rb").read()).hexdigest() == info["sha256"], "vidéo abîmée"


def recevoir(prive, sortie):
    run("git", "-C", ICI, "fetch", "-q", "--depth", "1", "origin", BRANCHE)
    with tempfile.TemporaryDirectory() as t:
        for nom in run("git", "-C", ICI, "ls-tree", "--name-only", "--full-tree", "FETCH_HEAD").decode().split():
            open(os.path.join(t, nom), "wb").write(run("git", "-C", ICI, "cat-file", "blob", "FETCH_HEAD:" + nom))
        dechiffrer(t, prive, sortie)


if __name__ == "__main__":
    {"demander": demander, "chiffrer": chiffrer, "recevoir": recevoir}[sys.argv[1]](*sys.argv[2:])
