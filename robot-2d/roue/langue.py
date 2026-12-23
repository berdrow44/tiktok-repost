"""langue : textes écrits à l'écran des Roues, traduits quand l'épisode a "langue": "de" (variable LANGUE)."""
import os
DE = {
    "QUI VEUT TE TUER ?": "WER WILL DICH TÖTEN?", "QUI VIENT TE SAUVER ?": "WER RETTET DICH?",
    "S'ABONNER": "ABONNIEREN", "ABONNÉ": "ABONNIERT",
    "SECTEUR 106": "SEKTOR 106", "SORTIE": "AUSGANG", "VERROUILLÉ": "VERRIEGELT", "PROJECTEURS": "SCHEINWERFER",
    "FONDATION SCP": "SCP FOUNDATION", "LE VIEIL HOMME": "DER ALTE MANN", "DANGER : KETER": "GEFAHR: KETER",
    "SCP-096 : VISAGE": "SCP-096: GESICHT", "NE PAS\nREGARDER": "NICHT\nHINSEHEN",
}
def L(s): return DE.get(s, s) if os.environ.get("LANGUE") == "de" else s
