"""langue : textes écrits à l'écran des Roues, traduits quand l'épisode a "langue": "de" (variable LANGUE)."""
import os
DE = {
    "QUI VEUT TE TUER ?": "WER WILL DICH TÖTEN?", "QUI VIENT TE SAUVER ?": "WER RETTET DICH?",
    "S'ABONNER": "ABONNIEREN", "ABONNÉ": "ABONNIERT",
    "SECTEUR 106": "SEKTOR 106", "SORTIE": "AUSGANG", "VERROUILLÉ": "VERRIEGELT", "PROJECTEURS": "SCHEINWERFER",
    "FONDATION SCP": "SCP FOUNDATION", "LE VIEIL HOMME": "DER ALTE MANN", "DANGER : KETER": "GEFAHR: KETER",
    "INFRAROUGE": "INFRAROT", "JOUR 5": "TAG 5", "VOLEUR DE SOMMEIL": "SCHLAFDIEB", "INVISIBLE": "UNSICHTBAR", "IL A TOUJOURS FAIM": "ER HAT IMMER HUNGER",
    "CUVE 682": "TANK 682", "VIDANGE": "ABLASS", "REPTILE": "REPTIL", "INDESTRUCTIBLE": "UNZERSTÖRBAR", "NE PAS LIBÉRER": "NICHT BEFREIEN",
    "LA CUVE": "DER TANK", "LES VANNES": "DIE VENTILE",
    "SCP-096 : VISAGE": "SCP-096: GESICHT", "NE PAS\nREGARDER": "NICHT\nHINSEHEN",
}
def L(s):
    if os.environ.get("LANGUE") != "de":
        return s
    return DE.get(s, "SEKTOR " + s[8:] if s.startswith("SECTEUR ") else s)
