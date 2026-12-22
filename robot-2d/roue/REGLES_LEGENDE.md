# Règles du format « Légendes / SCP »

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
11. Durée 40 s à 1 min. Créatures (depuis le 21 déc. 2026 : jamais de créature banale, il faut un pouvoir surnaturel vraiment effrayant, voir FORMAT_ILLUSTRE.md) : clés de SPECS uniquement (SCP 096/173/049/106, Skinwalker, Wendigo, Siren Head, Cartoon Cat, Slenderman, Pennywise, Samara, la Nonne…), jamais un monstre déjà publié sauf pour une SUITE votée.

12. Épisode TEST (`"test": true`) : rendu seulement, vidéo dans GitHub Actions > Artifacts (3 jours), jamais publié ni noté dans etat_legende.json.

## Journal des changements
- 2026-12-19 : intégration du format (musique Sigur Rós en .wav, publier_legende.py, règles, gestion des épisodes test).
- 2026-12-20 : poses slender_guette / slender_tend ajoutées. Note : YouTube est bloqué dans l'environnement planifié (proxy) -> on ne peut choisir qu'une créature dont les vrais sons existent déjà dans sons/.
- 2026-12-21 : le créateur a créé l'environnement cloud « YouTube » (accès réseau complet) pour la routine -> TOUJOURS essayer yt-dlp pour les vrais sons du monstre. Seulement si YouTube refuse encore (proxy ou « not a bot ») : prévenir le créateur, ne jamais se rabattre sur une créature banale.
- 2026-12-21 (SCP-106) : YouTube refuse encore depuis le cloud (« Sign in to confirm you're not a bot » + 429, et yt-dlp sans moteur JS). Sons de 106 pris à la place dans le jeu SCP – Containment Breach (CC BY-SA, dépôt Regalis11/scpcb, SFX/SCP/106 : Laugh + Corrosion = scp106.wav, Breathing + WallDecay = scp106_pleurs.wav). Pour réparer YouTube : installer deno dans le script de l'environnement + cookies YouTube en variable d'environnement (jamais dans le dépôt).
- 2026-12-22 (SCP-049) : yt-dlp a marché pour le 1er téléchargement (recherche « SCP-049 plague doctor voice lines »), puis « not a bot » sur les suivants -> tout prendre dans la 1re vidéo. Sons = vraies répliques du jeu SCP – Containment Breach : « I sense the disease in you » = scp049.wav, comptine « Ring around the rosie » = scp049_pleurs.wav.
- 2026-12-22 (SCP-939) : YouTube refuse encore (« not a bot » / DRM sur tous les clients). Sons pris dans le jeu SCP – Containment Breach (CC BY-SA, Regalis11/scpcb, SFX/SCP/939) : 0Attack1 + 0Alert1 = scp939.wav, répliques d'appât imitées (0Lure2, 0Lure1, 1Lure1) = scp939_pleurs.wav.
