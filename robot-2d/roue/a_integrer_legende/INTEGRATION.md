# Format « Légendes / SCP » — ce qu'il reste à faire (mise à jour du 19 déc. 2026)

Format validé par le créateur (tests SCP-096 v7 et SCP-173 v3). Il REMPLACE les Shorts « Dans cette ville / maire » (ville.yml désactivé). Les roues horreur continuent à côté, sans changement.

## DÉJÀ FAIT (envoyé directement dans le dépôt, ne pas refaire)
- `robot-2d/roue/horreur_auto.py`, `pantins_horreur.py`, `decors.py` : version du dépôt + ajouts du format (POSE_HOOK / poses forcées, `cache` pour faire disparaître la créature, icônes `lit` et `telephone`, 096 vu de dos, décor `fondation` = cellule SCP du Site-19 avec alarme rouge). Les roues horreur marchent comme avant.
- `robot-2d/roue/legende_auto.py` (moteur du format) et `remix.py` (pistes séparées).
- `robot-2d/roue/sons/` : scp096.wav (cri), scp096_pleurs.wav, scp173.wav (nuque brisée), scp173_pleurs.wav (raclement de pierre — le fichier `<creature>_pleurs.wav` = le son CALME/continu du monstre, joué sur les scènes `"son": "pleurs"` ou de pose `pleure*`).
- `robot-2d/roue/episodes_legende/exemple.json` (SCP-096) et `exemple_scp173.json` (SCP-173).
- `.github/workflows/legende.yml`.
- Les fichiers `legende_auto.py`, `remix.py`, `horreur_auto_LOCAL.py`, `pantins_horreur_LOCAL.py`, `exemple_scp096.json`, `scp096.wav`, `scp096_pleurs.mp3`, `table_mixage.html` de ce dossier sont des copies ANCIENNES : les ignorer.

## À FAIRE (1er passage de la tâche)
1. `musique_horreur.mp3` de ce dossier -> `robot-2d/roue/sons/musique_horreur.wav` (ffmpeg, 48 kHz stéréo ; vérifier la fréquence avec `episode.SR`). C'est Sigur Rós « Untitled #9 », la musique de la niche horreur.
2. `robot-2d/roue/publier_legende.py` calqué sur `publier_horreur.py` : prend le plus ancien JSON de `episodes_legende/a_publier/`, lance `legende_auto.py` -> `build_legende/<nom>/short.mp4`, upload YouTube (mêmes variables d'env que publier_horreur), déplace le JSON dans `episodes_legende/publies/`, note dans `etat_legende.json` (épisodes publiés, id vidéo, votes A/B lus dans les commentaires comme pour les roues).
3. `robot-2d/roue/REGLES_LEGENDE.md` = la section RÈGLES ci-dessous + une section « Journal des changements ».
4. Tester un rendu complet de `exemple_scp173.json` dans la session (pip install pillow numpy resvg-py faster-whisper + ffmpeg ; sans FISH_API_KEY, simuler une voix muette) et corriger jusqu'à ce que ça tourne.
5. Supprimer ce dossier `a_integrer_legende/`, commit, `git push origin HEAD:main`.

## RÈGLES DU FORMAT (validées une par une par le créateur)
1. Structure : HOOK du quotidien qui devient flippant -> histoire en 1re personne -> fiche « DOSSIER » -> carte RÈGLE N°1 -> la menace se déclenche -> FIN = choix A/B logique + décompte 3-2-1 + « A OU B ? / RÉPONDS EN COMMENTAIRE » + S'abonner. CTA : « Choisis en commentaire : le plus voté décide de la suite. Abonne-toi… si t'oses. »
2. Le hook colle AU LORE DU MONSTRE (erreur faite : « ta mère qui fait 2 mètres » = Skinwalker, mis sur SCP-096). Forme : « Si un jour/soir tu… surtout, ne fais pas X. »
3. LIEU : un **SCP se passe TOUJOURS à la Fondation SCP** -> `"decor": "fondation"`, le spectateur est un employé / classe D / garde du Site-19 (erreur faite : SCP-173 mis dans un cimetière). Les légendes urbaines et monstres de films : lieu de la vie réelle qui colle à l'histoire (maison, foret, neige, cimetiere, port). Le décor doit TOUJOURS coller à ce que dit la voix.
4. POSES qui collent au texte (champ `pose` par scène, `pose_fin`, `hook_retourne`) : ATTITUDES de legende_auto.py = `pleure_dos`, `pleure`, `cri` (096), `statue`, `statue_bras` (173, totalement immobile). En ajouter pour chaque nouveau monstre (ex. Slenderman penché, Siren Head immobile…).
5. EFFETS de mise en scène qui collent au lore : `"clignement": true` sur une scène = paupières qui se ferment sur le mot « cligne… » et la créature a DISPARU quand les yeux se rouvrent (parfait pour 173 et tout monstre qui bouge quand on ne regarde pas). Chercher l'effet visuel évident que le texte appelle.
6. SONS : les VRAIS sons du monstre téléchargés sur YouTube (yt-dlp « <monstre> sound effect »), jamais synthétisés : `sons/<creature>.wav` (attaque/cri) + `sons/<creature>_pleurs.wav` (son calme/continu). Pendant une scène calme, pas de cri ni de stinger.
7. VOLUMES validés par le créateur : voix 2.31, vent 1.0, pleurs 0.15, effets 0.24, musique 1.27 (déjà dans VOLUMES). Musique Sigur Rós, ducking à 32 % sous la voix.
8. Voix Fish « Le narrateur » (4f2a0684dd0247dda68f339738c780e6), émotion entre crochets devant chaque phrase, vitesse 1.0.
9. Sous-titres : champ `corrections` avec les variantes mal reconnues du nom/numéro (erreur faite : « SCP-026 » au lieu de 096).
10. Cartes de choix : libellés ≤ 14 caractères, icône cohérente (lit, porte, course, telephone, voiture, lampe, eau, barre).
11. Durée 40 s à 1 min. Créatures : clés de SPECS uniquement (SCP 096/173/049/106, Skinwalker, Wendigo, Siren Head, Cartoon Cat, Slenderman, Pennywise, Samara, la Nonne…), jamais un monstre déjà publié sauf pour une SUITE votée.
