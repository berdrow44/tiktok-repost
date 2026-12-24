# Roues horreur : règles du format (à lire avant chaque épisode)

Chaîne YouTube : Moh_Scar. Objectif : des vues (Shorts). 2 épisodes par jour (14 h et 21 h, heure de Paris).

## Comment ça marche
1. Claude (tâche planifiée) écrit un épisode : un fichier JSON dans `robot-2d/roue/episodes/a_publier/`
   (nom : `AAAA-MM-JJ_HHhMM_<tueur>_<sauveur>.json`), commit, puis `git push origin HEAD:main`.
2. Le push lance GitHub Actions (`.github/workflows/horreur.yml`) : voix Fish, rendu (`horreur_auto.py`),
   publication YouTube, rangement dans `episodes/publies/`, relevé des votes A/B dans `etat_horreur.json`.
3. Format du JSON : voir `episodes/exemple.json` et l'en-tête de `horreur_auto.py` (types de scènes, icônes).

## Le format (validé par le créateur)

### Priorité absolue (demande du créateur, 23 déc. 2026 ; remplace tout ce qui dit le contraire plus bas ou dans la tâche planifiée)
- **100 % PREMIÈRE PERSONNE, TOUT LE TEMPS** (dernier mot du créateur, 23 déc. 2026) : jamais de 3e personne (on ne te voit jamais), jamais la vue par les yeux du SCP, jamais ton œil ou ton visage vu de l'extérieur. Seulement ce que tu vois : mains, jambes, lampe, paupières. Mélanger décor 3D et plans 2D (dossier, photo, fentes) vus par toi.
- **BEAUCOUP DE BRUITAGES** (demande du créateur, 23 déc. 2026) : champ `"sons"` sur CHAQUE scène, 3 à 6 bruitages calés sur les actions, `"volumes": {"effets": 0.36}`. Disponibles en plus : respiration, haletement, course_pas, porte_claque, chair, gouttes, grincement, acouphene, grondement, griffes (`sons_fps.py`). Modèle : `episodes/tests/test_fps_scp106_scp096.json`.
- **TRÈS NERVEUX** : décor en vraie 3D (`fps3d.py`), la caméra marche, court, se retourne d'un coup, tombe, tremble ; deux à trois images différentes par phrase.
- **SCP EFFRAYANTS, jamais « dessin animé »** : passer chaque créature par `horreur_peau.horreur`, orbites creuses, crocs irréguliers. Pas de SCP mignon (999, 131) sur les roues.
- **TOUJOURS SCP CONTRE SCP** : le tueur ET le sauveur sont des SCP (les 20 SCP de `scp_catalogue.py` + `roue_scp.MODELES` : 096, 173, 049, 106, 682, 939, 610, 035, 079, 087, 457, 966, 303, 1471, 2521, 3199, 076, 058, 1048, 3008). Les deux roues ne montrent que des SCP. Pas de loup-garou ni d'autre créature. Pour élargir (le créateur en veut beaucoup : en ajouter de temps en temps) : une fonction de buste + une ligne dans `scp_catalogue.CATALOGUE`, rien d'autre. Dans le script de l'épisode, dessiner les 2 SCP EN ENTIER, fidèles à leur buste. Alterner largement les SCP d'un épisode à l'autre. Duel jamais publié, en variant qui gagne.
- Modèle à copier : `dessins/max_fps_scp106_scp096.py` + `episodes/tests/test_fps_scp106_scp096.json` (3D : `fps3d.Cam`, `marche`, `vue`, `sprite`).
- Aperçu vidéo muet avant de publier : `python apercu_video.py <episode.json> <sortie.mp4>`.
- Source SCP des DEUX créatures dans la description.
- 2 roues tournent EN MÊME TEMPS : en haut « QUI VEUT TE TUER ? », en bas « QUI VIENT TE SAUVER ? ».
  Le hook et l'annonce sont automatiques (« X veut te tuer… Y veut te protéger. », sans description).
- Ensuite une mini-histoire d'HORREUR (pas un combat bourrin) : ambiance qui monte, indices, jump scares,
  le sauveur arrive, face-à-face, combat court, un gagnant, il se tourne vers toi.
- Fin : un choix A/B LOGIQUE qui découle de l'histoire et ouvre une suite (ex. : plonger dans l'eau pour te cacher /
  prendre l'arme du perdant). Jamais un choix absurde (« une barre de fer contre Godzilla »), jamais « qui gagne ? ».
- CTA (toujours le même esprit) : « Choisis en commentaire : le plus voté décide de la suite. Abonne-toi… si t'oses. »
- Durée : voir « DURÉES ET DEUX VERSIONS » en bas (français 20 à 30 s, allemand plus d'1 min). Pour la version longue : Phrases courtes (5 à 11 mots), environ 21 scènes. L'histoire doit
  aller vite : pas de blancs, ça bouge tout le temps.
- Voix : chaque phrase commence par une émotion entre crochets ([chuchoté, inquiétant], [terrifié], [intense]…).
- DÉCOR : champ "decor" du JSON, à choisir selon l'histoire : "port" (quai de nuit, défaut), "neige" (forêt enneigée + chalet, neige qui tombe),
  "foret" (forêt morte), "maison" (intérieur de maison hantée), "cimetiere". L'histoire doit coller au décor (pas de neige racontée sur un port).
- Créatures d'horreur uniquement (pas de King Kong, pas de super-héros gentils).
- Variété : ne pas refaire un duel déjà publié (voir `etat_horreur.json`), alterner les gagnants (tueur ou sauveur).

- Créatures des nouveaux épisodes : SCP (citer la source SCP dans la description), légendes et folklore (loup-garou, Wendigo, Dame blanche…) ou monstres ORIGINAUX avec leur propre nom et leur propre look.
  Pas de personnages de films, de séries ou de jeux.
- Décompte de la fin : le chiffre est vers (540, 1050), les cartes A/B de y 300 à 740. Garder les visages en dehors.
- Au moins 4 expressions différentes par créature. Répliques de créature : phrases complètes de 4 à 8 mots, faciles à comprendre à l'oreille.

## Série : la suite selon les votes
- `etat_horreur.json` → `videos[-1].votes` contient le nombre de votes A/B et des commentaires.
  Quand un épisode a des votes, l'épisode suivant peut être sa SUITE (« Vous avez choisi A… ») : même gagnant,
  qui poursuit ton personnage, nouveau sauveur tiré par la roue du bas. Sinon, nouveau duel.
- Les idées des commentaires (créatures demandées) sont prioritaires si elles respectent le format.

## Créatures disponibles
- Tueurs (roue du haut, 12 cases tirées dans la réserve) : voir `horreur_auto.TUEURS_OK`.
- Sauveurs (roue du bas) : voir `horreur_auto.SAUVEURS_OK`.
- Pour en ajouter une : un pantin dans `pantins_horreur.py` (SPECS) + une icône dans `horreur.py`.

## Quand le créateur demande un changement (dans la session de la tâche)
- Modifier le code ou ces règles, tester si possible (`python horreur_auto.py episodes/exemple.json /tmp/t`,
  nécessite FISH_API_KEY : sinon vérifier juste que le JSON est valide), noter le changement ici même
  (section « Journal des changements »), commit + push sur main. Les épisodes suivants en tiennent compte.

## Journal des changements
- 17 déc. 2026 : mise en place (moteur générique, 19 tueurs, publication automatique).
- 17 déc. 2026 : caméra à l'épaule + plans penchés + mouvements flous entre les plans ; nouveaux types de scènes pov (1re personne, lampe torche) et pov_retourne ; sous-titres de l'histoire descendus à y=1330 (ne cachent plus l'action). Utiliser pov / pov_retourne dans la plupart des épisodes.
- 18 déc. 2026 : TOUT EN PREMIÈRE PERSONNE (par défaut, on ne voit jamais ton perso : lampe torche dans le noir, mains levées quand ça tourne mal). Intro : les 2 roues tournent dès la 1re image pendant le hook (« Qui veut te tuer… et qui va te sauver ? »), 8 cases, coup de zoom sur chaque résultat. Plus de transitions floues : coupes franches, plusieurs plans par scène. Nouveaux types : cachette (tu te caches derrière des caisses, il passe tout près) et pov_retourne (tu te retournes : vrai retournement vers le mur d'entrepôt). Chaque phrase doit correspondre à un type de scène qui MONTRE l'action (se cacher = cachette, se retourner = pov_retourne). Ordre conseillé : ambiance, indice, pov, approche, cachette, pov_retourne, arrivee_sauveur, combat, se_tourne.
- 18 déc. 2026 : durée visée passée à 40 s - 1 min (plus de scènes possibles).
- 18 déc. 2026 : le décor suit l'histoire (demande du créateur après l'épisode Wendigo : la neige n'apparaissait pas). Nouveau champ "decor" (port, neige, foret, maison, cimetiere) dans decors.py ; toujours le renseigner.
- 22 déc. 2026 : **QUALITÉ MAX** : ajouter "dessins": "dessins/max_<tueur>_<sauveur>.py" à chaque épisode. Les scènes de l'histoire (et le choix A/B) sont dessinées selon FORMAT_MAX.md. Voir la partie « Roues horreur » de FORMAT_MAX.md (environ 21 scènes courtes, voix de créature, fin animée). Modèle : `episodes/exemple_max_roue.json`. Avec ce moteur, on peut aussi voir ton personnage.
- 23 déc. 2026 : **tout en première personne** et **toujours SCP contre SCP** (demande du créateur). Les deux roues ne contiennent que des SCP. Vaut aussi pour la vue des Légendes (première personne).
- 23 déc. 2026 : roues SCP avec les VRAIS dessins (`roue_scp.py`, demande du créateur). Ajouter chaque nouveau SCP dans `roue_scp.MODELES`. Un épisode `"test": true` n'est jamais public ; `"youtube": "unlisted"` l'envoie en non répertorié (seulement quand le créateur le demande, épisode par épisode).
- 23 déc. 2026 : 20 SCP sur les roues (`scp_catalogue.py`), 8 cases par roue tirées dans le catalogue (demande du créateur : « beaucoup, beaucoup de SCP »).
- 23 déc. 2026 : vraie 3D nerveuse, mélange 1re / 2e / 3e personne et 2D, SCP rendus effrayants (999 et 131 remplacés par 610 et 058). Demandes du créateur.
- 23 déc. 2026 (soir) : retour à la première personne uniquement ; le mélange de points de vue est abandonné (trop de 3e personne).
- 23 déc. 2026 : bruitages nombreux ; la 3D première personne est validée par le créateur (« c'est magnifique »).

## ⭐ DURÉES ET DEUX VERSIONS (règle du créateur, 23 déc. 2026 ; remplace TOUTE autre durée, dans tous les fichiers)
Chaque épisode sort en DEUX versions, avec les mêmes dessins :
- **YouTube, en FRANÇAIS : 20 à 30 secondes**, tout compris (choix et fin inclus). But : garder les gens jusqu'au bout.
- **TikTok, en ALLEMAND : 1 min 05 à 1 min 20**, jamais moins d'une minute. Envoyée au créateur dans la conversation de la tâche, JAMAIS sur YouTube.
Le moteur refuse la vidéo (« DUREE REFUSEE ») en dehors de 18 à 33 s en français et de 62 à 90 s en allemand, avant de dessiner : corrige alors le texte et repousse. Ne change jamais la vitesse toi-même : l'allemand est déjà accéléré en x1,5 par le moteur, le français reste à 1.0.
### Ordre de travail
1. Écrire et dessiner l'histoire LONGUE (celle de l'allemand).
2. Version française = les plans les plus forts de cette histoire, dans le même ordre, avec les mêmes dessins : chaque phrase gardée porte `"plan": numéro du dessin` (la « fin » aussi) et ses `"sons"`. Environ 60 à 70 mots en tout. Modèle : `episodes_legende/exemple_court_scp966.json`.
   Même structure, resserrée : la question (1 phrase), la réponse qui fait peur avec le nom et le pouvoir (2), ça monte (1 ou 2), le piège (1), le choix A / B (très court : « A : tu cours. B : tu ne bouges plus. »), puis « Abonne-toi. Tu cours… ou tu te figes ? ». On doit tout comprendre sans la version longue.
   Pour les Roues : l'intro des roues prend déjà 7 s et le choix 11 s, donc 3 scènes de 4 à 7 mots, la dernière étant le piège.
3. Publier la française d'abord. L'allemande part ensuite, dans un autre commit.
### Version allemande
- `"langue": "de"`, `"test": true`, `"choix_titre": "A ODER B ?"`, `"choix_ecran": "ANTWORTE IM KOMMENTAR"`, sans champ `"corrections"`. Le moteur met tout seul la voix allemande choisie par le créateur (`voix_de.py` : volume -3, chuchotée, x1,5 au montage). Les émotions entre crochets y sont remplacées par un chuchotement pur. LONGUEUR : 25 à 28 phrases, 200 à 220 mots en tout avec le choix et la fin (environ 3,3 mots par seconde). Jamais la voix clonée du créateur en allemand.
- Tous les textes dessinés passent par `TL("…")` (`from langue import L as TL`), et leur traduction s'ajoute dans `DE` de `langue.py`.
- Allemand naturel, pas mot à mot. Première et dernière phrase = une question.

## ⭐ ENVOI DE LA VIDÉO ALLEMANDE DANS LE CHAT (demande du créateur, 24 déc. 2026 ; remplace « télécharge l'artifact avec gh api »)
Le téléchargement des artifacts est bloqué par le réseau de la session. À chaque épisode, quand le passage horreur.yml de la version allemande a réussi :
1. `cd robot-2d/roue && python3 envoi.py demander <run_id> <scratchpad>/cle` puis commit de `envoi/demande.json`, `git push origin HEAD:main` (lance `envoi_video.yml`, environ 1 min). Une nouvelle clé à chaque fois.
2. Attendre la fin de `envoi_video.yml`, puis `python3 envoi.py recevoir <scratchpad>/cle <scratchpad>/short_de.mp4`.
3. Vérifier avec ffprobe (plus de 60 s), regarder quelques images, compresser si plus de 28 Mo, envoyer avec SendUserFile.
La clé privée reste dans le scratchpad : ne jamais la commiter. La vidéo n'est déposée que chiffrée (branche `envoi-video`, écrasée à chaque fois), jamais en clair.

## ⭐⭐ 24 déc. 2026 : NOUVEAU FORMAT, voir `FORMAT_3D.md` (il prime sur tout ce fichier)
- La roue est SUPPRIMÉE. Chaque épisode est un « Et si… » vécu dans la peau du personnage (partie 2 de `FORMAT_3D.md`). Les personnages connus (super-héros, super-méchants, Père Noël) sont autorisés en parodie, avec des dessins originaux. Remplace « toujours SCP contre SCP ».
- Zéro blanc, première image dans l'action, une seule idée par histoire, 2,5 à 3 mots par seconde (le créateur a refusé un essai « trop aléatoire, trop speed »).
- Durées, version allemande et envoi de la vidéo : inchangés.
