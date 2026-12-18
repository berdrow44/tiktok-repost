# Format « Légendes / SCP » — à intégrer dans robot-2d/roue

Format validé par le créateur le 19 déc. 2026 (test SCP-096 v7). Il REMPLACE les Shorts « Dans cette ville / maire » (workflow ville.yml désactivé). Les roues horreur continuent à côté, sans changement.

## Ce que contient ce dossier (copies du PC du créateur)
- `legende_auto.py` : moteur du format (épisode JSON -> short.mp4). Il importe `horreur_auto as HA`, `episode as E`, `remix`.
- `remix.py` : mixage par pistes (voix, vent, pleurs, effets, musique) + remix sans refaire les images.
- `horreur_auto_LOCAL.py`, `pantins_horreur_LOCAL.py` : la version PC de ces 2 fichiers. ATTENTION, le dépôt a évolué entre-temps (commit « le décor suit l'histoire » avec un décor maison) : NE PAS écraser les fichiers du dépôt, reporter seulement les ajouts listés plus bas.
- `exemple_scp096.json` : l'épisode validé (structure de référence).
- `scp096.wav` (vrai cri), `scp096_pleurs.mp3` (vrais pleurs, à convertir en .wav comme les autres sons) -> `robot-2d/roue/sons/` (ou le dossier que `E.SONS` désigne).
- `musique_horreur.mp3` (à convertir en `musique_horreur.wav` 48 kHz stéréo avec ffmpeg, upload web limité) : Sigur Rós « Untitled #9 » (musique de la niche horreur) -> même dossier sons.
- `table_mixage.html` : modèle de table de mixage (outil local, pas utilisé par le robot).

## Ajouts à reporter dans le code du dépôt
1. horreur_auto.py :
   - `POSE_HOOK` (fonction (cle, pose, t) -> pose) + `_T` + `_pose()` ; `poser()` et `gros_plan()` passent par `_pose()` et retournent l'image si `miroir` ; `scene()` met `_T[0] = t` au début. Sert aux attitudes forcées (« pleure_dos », « pleure », « cri »).
   - icône de choix `"lit"` (lit avec yeux rouges dessous) dans ICONES.
   - décor maison : utiliser CELUI DU DÉPÔT (le mien, `monde_maison/_scene_maison`, n'est à reprendre que si le dépôt n'en a pas). `legende_auto.py` passe `ep["decor"]` dans `ep_h["decor"]` : vérifier que le nom de clé et les valeurs (port, neige, forêt, maison, cimetière) collent au dépôt.
2. pantins_horreur.py : `t_scp096` gère `p.get("dos")` (crâne vu de dos, sans visage).
3. Vérifier que `legende_auto.py` tourne avec les signatures du dépôt (`HA.scene`, `HA.sons_scene`, `HI.carte_choix`, `E.mots_temps`…) ; adapter legende_auto.py, pas les roues.

## Publication (comme les roues)
- Épisodes dans `robot-2d/roue/episodes_legende/a_publier/`, publiés dans `episodes_legende/publies/`, état dans `etat_legende.json` (votes A/B, comme etat_horreur.json).
- `publier_legende.py` calqué sur `publier_horreur.py` (même compte YouTube, mêmes secrets), qui appelle legende_auto.py.
- `.github/workflows/legende.yml` calqué sur horreur.yml (déclenché par un push dans episodes_legende/a_publier/, concurrency « legende »).

## RÈGLES DU FORMAT (validées une par une par le créateur)
1. Structure : HOOK quotidien qui devient flippant (« Si un soir tu entends quelqu'un pleurer dans ton salon… face au mur… surtout, ne regarde pas son visage. ») -> histoire en 1re personne -> fiche « DOSSIER » (nom, surnom, classe, danger, origine, tampon CONFIDENTIEL) -> carte RÈGLE N°1 -> la menace se déclenche -> FIN = choix A/B logique + décompte 3-2-1 + « A OU B ? / RÉPONDS EN COMMENTAIRE » + S'abonner. CTA : « Choisis en commentaire : le plus voté décide de la suite. Abonne-toi… si t'oses. »
2. Le hook doit coller AU LORE DU MONSTRE de l'épisode (erreur faite : hook « ta mère qui fait 2 mètres » = Skinwalker, mis sur SCP-096). Toujours une situation du quotidien (maison, école, route, chambre…) + « ne fais surtout pas X ».
3. Le DÉCOR doit coller à l'histoire (erreur faite : histoire dans une maison jouée dans le décor du port). Choisir `decor` selon le lieu raconté.
4. Les POSES doivent coller au texte : s'il pleure, il pleure (de dos, mains sur le visage), pas de pose d'attaque. Champ `"pose"` par scène (pleure_dos / pleure / cri), `hook_retourne` pour qu'il se retourne pendant le hook, `pose_fin`. Ajouter des attitudes dans ATTITUDES de legende_auto.py pour les autres créatures si besoin (ex. 173 immobile, Slenderman penché…).
5. Les SONS doivent coller au monstre : ses VRAIS sons téléchargés sur YouTube (yt-dlp « <créature> sound effect »), jamais synthétisés ; s'il pleure on n'entend PAS de cri ni de stinger. Fichiers `sons/<creature>.wav` (cri) et `sons/<creature>_pleurs.wav` ou autre son calme selon le monstre.
6. Volumes validés à la table de mixage : voix 2.31, vent 1.0, pleurs 0.15, effets 0.24, musique 1.0 (VOLUMES dans legende_auto.py ; bruit de fond très bas, la voix doit dominer). Musique Sigur Rós en fond, ducking à 32 % sous la voix.
7. Voix Fish « Le narrateur » (4f2a0684dd0247dda68f339738c780e6), émotion entre crochets devant chaque phrase, vitesse 1.0.
8. Sous-titres : vérifier les mots mal reconnus (erreur faite : « SCP-026 » au lieu de 096) -> champ `corrections` du JSON avec les variantes du nom/numéro.
9. Cartes de choix : libellés COURTS (erreur faite : « LA SALLE DE BAIN » débordait -> « SALLE DE BAIN »), icône cohérente (lit, porte, cave…).
10. Durée 40 s à 1 min. Créatures : SCP (096, 173, 049, 106…), créatures de légendes urbaines (Skinwalker, Wendigo, Siren Head, Cartoon Cat…), monstres de films d'horreur (Pennywise, Samara, la Nonne…), uniquement celles qui ont un pantin dans SPECS ; ne jamais refaire un monstre déjà publié sauf pour une SUITE votée.

