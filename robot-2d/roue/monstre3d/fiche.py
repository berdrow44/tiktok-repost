"""fiche.py : réglages d'un monstre 3D. Une fiche = fiches/<nom>.json ; tout ce qui n'est pas écrit prend la valeur ci-dessous.
Couleurs = [rouge, vert, bleu] de 0 à 1. false = l'élément n'existe pas."""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
DEFAUT = {
    "peau": [.62, .58, .44], "peau2": [.40, .42, .30],     # teinte principale, taches
    "tete": [1, 1, 1],                                      # largeur, profondeur, hauteur de la tête
    "nez": True, "cornes": False, "cornes_couleur": [.16, .12, .10],
    "oeil": [.010, .006, .007], "oeil_taille": 1.0, "iris": False, "iris_lueur": 2.2, "iris_taille": 1.0,
    "bouche": [.50, .035, .03], "dents": 1.0,               # couleur des lèvres, longueur des dents
    "cheveux": False, "cheveux_long": 1.2, "cheveux_devant": False,   # couleur, longueur (0.3 à 2.4), mèches devant le visage
    "barbe": False, "sourcils": False,                      # couleur
    "bonnet": False, "col": False,                          # couleur du bonnet, couleur de la fourrure (col, poignets, bonnet)
    "habit": [.10, .10, .12], "habit2": [.03, .03, .035], "ceinture": False,
    "lueur": [.30, .42, .75], "lueur_force": 110,           # lumière qui vient d'en bas
}
def charger(nom):
    d = json.load(open(f"{ICI}/fiches/{nom}.json", encoding="utf-8")); inconnu = set(d) - set(DEFAUT) - {"note"}
    assert not inconnu, f"réglages inconnus : {sorted(inconnu)} ; possibles : {sorted(DEFAUT)}"
    return {**DEFAUT, **d}
def travail(nom): d = f"{ICI}/travail/{nom}"; os.makedirs(d, exist_ok=True); return d
