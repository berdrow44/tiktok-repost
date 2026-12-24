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
11. Durée : voir « DURÉES ET DEUX VERSIONS » en bas. Créatures (depuis le 21 déc. 2026 : jamais de créature banale, il faut un pouvoir surnaturel vraiment effrayant, voir FORMAT_ILLUSTRE.md) : clés de SPECS uniquement (SCP 096/173/049/106, Skinwalker, Wendigo, Siren Head, Cartoon Cat, Slenderman, Pennywise, Samara, la Nonne…), jamais un monstre déjà publié sauf pour une SUITE votée.

12. Épisode TEST (`"test": true`) : rendu seulement, vidéo dans GitHub Actions > Artifacts (3 jours), jamais publié ni noté dans etat_legende.json.
13. MÊME CRÉATURE = NOUVELLE HISTOIRE (demande du créateur, 23 déc. 2026 : « tu le fais à chaque fois que ça tombe sur la même créature ») : quand une créature a déjà été faite (episodes_legende/publies/ ou tests/), on ne bloque pas et on ne répète rien, on écrit une HISTOIRE NEUVE. Lire d'abord les JSON déjà faits de cette créature, puis changer le lieu, la situation, le danger, le twist, les répliques (`dit`), le titre et le choix A/B. Garder le même look (on recopie la fonction de dessin de la créature), mais un nouveau script `dessins/max_<creature>_<mot>.py` (ex. `max_krampus_defile.py`), pour ne jamais écraser l'ancien. Exemple : Krampus n°1 = la cave et les mensonges ; Krampus n°2 = le défilé où tu comptes 13 masques au lieu de 12.

## Journal des changements
- 2026-12-19 : intégration du format (musique Sigur Rós en .wav, publier_legende.py, règles, gestion des épisodes test).
- 2026-12-20 : poses slender_guette / slender_tend ajoutées. Note : YouTube est bloqué dans l'environnement planifié (proxy) -> on ne peut choisir qu'une créature dont les vrais sons existent déjà dans sons/.
- 2026-12-21 : le créateur a créé l'environnement cloud « YouTube » (accès réseau complet) pour la routine -> TOUJOURS essayer yt-dlp pour les vrais sons du monstre. Seulement si YouTube refuse encore (proxy ou « not a bot ») : prévenir le créateur, ne jamais se rabattre sur une créature banale.
- 2026-12-21 (SCP-106) : YouTube refuse encore depuis le cloud (« Sign in to confirm you're not a bot » + 429, et yt-dlp sans moteur JS). Sons de 106 pris à la place dans le jeu SCP – Containment Breach (CC BY-SA, dépôt Regalis11/scpcb, SFX/SCP/106 : Laugh + Corrosion = scp106.wav, Breathing + WallDecay = scp106_pleurs.wav). Pour réparer YouTube : installer deno dans le script de l'environnement + cookies YouTube en variable d'environnement (jamais dans le dépôt).
- 2026-12-22 (SCP-049) : yt-dlp a marché pour le 1er téléchargement (recherche « SCP-049 plague doctor voice lines »), puis « not a bot » sur les suivants -> tout prendre dans la 1re vidéo. Sons = vraies répliques du jeu SCP – Containment Breach : « I sense the disease in you » = scp049.wav, comptine « Ring around the rosie » = scp049_pleurs.wav.
- 2026-12-22 (SCP-939) : YouTube refuse encore (« not a bot » / DRM sur tous les clients). Sons pris dans le jeu SCP – Containment Breach (CC BY-SA, Regalis11/scpcb, SFX/SCP/939) : 0Attack1 + 0Alert1 = scp939.wav, répliques d'appât imitées (0Lure2, 0Lure1, 1Lure1) = scp939_pleurs.wav.
- 2026-12-23 : règle 13 (même créature = nouvelle histoire). Krampus n°2 (le défilé des 13 masques) fait en épisode test, sans publication.

## 23 déc. 2026 (soir) : RÈGLES DU CRÉATEUR, elles priment sur tout ce qui précède
Style validé (« magnifique ») sur `episodes_legende/exemple_fps_scp966.json` et `exemple_fps_wendigo.json`.
1. **Un seul monstre par vidéo**, 100 % première personne, 3D + objets 2D tenus en main.
2. **Première phrase = une question « Est-ce que tu… »** du quotidien, qui mène au pouvoir du monstre et que la première image montre. **Dernière phrase = la question A/B**, l'abonnement passe avant.
3. **Structure** : question, réponse qui fait peur (nom, un pouvoir, une règle), tu y es (un lieu, un but), ça monte (trois étapes liées par « donc » ou « mais »), le piège puis le choix. Un seul lieu et un seul moment après « tu y es ». SCP-4666 a été jugé « trop aléatoire, on comprend rien ».
4. **Voix** : « Ma voix (clone) », réglée dans `publier_legende.py`. **Volumes** : `"volumes": {"musique": 8.0, "effets": 0.36}`.
5. `"sans_fondu": true` dans l'épisode : la dernière phrase n'est plus assombrie (à mettre toujours, le dernier sursaut doit se voir).

### Outils 3D
- `fps3d.py` : couloir en béton. Panneaux : `F.TL = lambda s: {"SECTEUR 106": "SECTEUR 966"}.get(s, s)`.
- `fps_foret.py` : forêt enneigée de nuit. `vue(Cam, t, sprites, traces, sans=clairière)`, `neige(img, t, avance)`.
- `monstres_fps.py` : exemples de créatures détaillées, `squelette()` réutilisable, `sprite(fn, nom, t, v)` pour les poser dans la 3D.
- `dessins/fps_outils.py` : mains, lampe, secousses, coeur, paupières.
- Modèles à lire : `dessins/max_fps_scp966.py` (chambre vue du lit, caméra infrarouge tenue en main) et `dessins/max_fps_wendigo.py` (forêt, poursuite, cabane). Invente d'autres lieux et d'autres créatures, ne les recopie pas.
- Pièges : texte posé APRÈS la secousse (sinon coupé au bord), jamais trois mains à l'écran, textures qui se répètent sans couture, scènes de nuit assez claires.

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

## ⭐⭐ 24 déc. 2026 : NOUVEAU FORMAT, voir `FORMAT_3D.md` (il prime sur tout ce fichier)
- Monde dessiné en 2D, monstre en vraie 3D, histoire racontée par un personnage, nuits comptées par des traits (partie 3 de `FORMAT_3D.md`). Remplace le « 100 % première personne » et la question « Est-ce que tu… » du début.
- Zéro blanc, première image dans l'action, une seule idée par histoire, 2,5 à 3 mots par seconde (le créateur a refusé un essai « trop aléatoire, trop speed »).
- Durées, version allemande et envoi de la vidéo : inchangés.
