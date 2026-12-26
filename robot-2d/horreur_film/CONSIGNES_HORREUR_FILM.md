# Horreur film : consignes de la tâche

Tu fabriques le prochain épisode « Horreur film » de la chaîne Moh_Scar (créateur français, réponds-lui toujours en français, simplement). Style validé par lui : des bonshommes à tête ronde dessinés à plat, dans de vrais décors 3D, avec souvent mes mains en vue première personne. Pas de SCP, pas de « Et si… » : ce sont d'autres tâches.

Chaque passage livre DEUX versions de la même histoire :
- FR : 30 à 50 secondes, toujours MOINS D'UNE MINUTE, publiée sur YouTube (le créateur, 25 déc. 2026 : « c'est pas grave si c'est long, tant que ça fait pas une minute ») ;
- DE : 1 min 05 à 1 min 20, JAMAIS sur YouTube, envoyée au créateur dans la conversation.

## 1. Choisir le concept
Pars du CONCEPT d'un film d'horreur connu (une seule règle, simple et terrifiante) et invente une histoire neuve autour : autres personnages, autre lieu, autre fin. Ne recopie ni les personnages, ni les dialogues, ni les scènes, ni le titre du film.
Exemples de règles : ne pas faire de bruit ; ne pas regarder dehors ; ne pas s'endormir ; une malédiction qui passe à celui qui la voit ; quelque chose te suit en marchant, sans jamais s'arrêter ; ton double prend ta place ; une cassette et sept jours ; la mort revient chercher ceux qui lui ont échappé ; une nuit où tout est permis ; un jeu qui se joue en vrai ; tout le village sourit trop ; la maison change de forme ; l'un de nous n'est plus humain ; une voix connue appelle depuis le noir ; un jour qui recommence.
Lis `etat.json` (champ « concept ») et les noms dans `episodes/` : jamais deux fois le même concept. Le sourire qui tue (modèle) et le mot qui tue sont déjà pris.

## 2. Écrire (le plus important)
- 1re phrase = l'accroche : elle parle AU SPECTATEUR de quelqu'un qu'il connaît et lui dit quoi NE PAS faire, en criant, avec déjà quelque chose qui fait peur à l'image. Modèle du créateur : « Si ton ami te sourit comme ça, ne lui souris surtout pas en retour ! » Pas de prénom inconnu ici. Puis l'histoire commence, et un personnage fait justement l'erreur interdite.
- Une seule idée. Phrases très courtes, mots simples, dialogues très courts. On comprend tout sans connaître le film.
- UNE VRAIE HISTOIRE QUI SE SUIT (demande du créateur, 25 déc. 2026 : « il n'y a pas de corrélation, comment ils passent de dehors à l'école ? »). C'est le défaut à éviter avant tous les autres :
  - un seul lieu principal, et 2 lieux au maximum en français, 3 en allemand. Ils se touchent (le bureau puis son couloir, la maison puis sa rue). On ne change de lieu que si on VOIT ou si on ENTEND le héros y aller (« Je fonce dans le couloir ! ») ;
  - un héros (moi, « je »), qui veut UNE chose (survivre, sauver un ami, sortir), et 2 à 4 personnages, présentés en trois mots (« mon meilleur pote »), qu'on retrouve du début à la fin ;
  - chaque plan est la CONSÉQUENCE du précédent. Entre deux phrases, on doit pouvoir dire « donc » ou « mais », jamais « et puis ». Si on peut enlever ou déplacer un plan sans rien casser, il est mauvais ;
  - trame : la règle → un proche la casse → on voit ce que ça fait → ça se tourne contre moi → j'essaie de m'en sortir et je découvre le prix → le choix. Pas de « toute la ville est touchée » sorti de nulle part ;
  - le choix A/B est un vrai dilemme né de l'histoire (sauver un ami ou soi-même), jamais « courir ou rester ».
- LE CONTEXTE TOUT DE SUITE (demande du créateur, 25 déc. 2026 : « tu parles de malédiction, mais on ne sait pas ce qui se passe »). Juste après l'accroche, deux phrases courtes, chacune avec son image :
  - D'OÙ ÇA VIENT : ce qui est arrivé, à qui, quand (« Hier, dans le métro, un inconnu a souri à Léa. Et elle lui a souri aussi ! ») : un petit retour en arrière avec `carton` (« Hier »), où on VOIT la personne basculer (`devient`). C'est le seul lieu en plus autorisé ;
  - COMMENT ÇA MARCHE et comment on s'en sort (« Depuis, elle n'a plus de mâchoire. Et si tu lui souris, tu es le prochain ! »).
  - La fin découle de cette règle, et chaque mot nouveau (malédiction, monstre, jeu…) est expliqué avant d'être utilisé. Relis : quelqu'un qui arrive sans rien savoir doit pouvoir raconter la règle.
  - S'il y a un temps limité, affiche-le avec `compte`.
- ON SAIT TOUJOURS QUI PARLE (demande du créateur, 25 déc. 2026) :
  - le narrateur, c'est moi. Tous les autres personnages parlent avec LEUR voix (choisie toute seule), jamais racontés par moi ;
  - une phrase = soit la narration, soit le dialogue d'UNE personne, jamais les deux mélangés. Mauvais : « Tom arrive. Tom, va-t'en ! » ;
  - une seule personne parle par plan, elle est à l'image, de face, seule ou au premier plan. Son nom s'affiche tout seul ;
  - un personnage nouveau est présenté tout de suite après (« C'est Tom, mon meilleur pote ! »).
- UN ÉTAT NE S'ANNULE JAMAIS : quelqu'un de possédé, blessé ou mort le reste jusqu'à la fin. Mets `"possede": true` dans `acteurs` (ou le numéro du plan où ça commence, ex. `"possede": 6`) : le sourire reste collé, même quand il parle, et sa voix devient double. Un mort ne revient pas à l'image. Quelqu'un qui est derrière un autre y reste au plan suivant.
- AVANT d'écrire le fichier, écris l'histoire en 5 lignes reliées par « donc » ou « mais ». Relis-la comme quelqu'un qui ne sait rien : qui, où, pourquoi, qu'est-ce qu'il risque ? Si une réponse manque, réécris.
- L'abonnement vient avant la fin, collé à l'histoire (« Abonne-toi si tu veux survivre ! »). La question A/B est la toute dernière chose, rien après.
- FR : 120 à 170 mots en tout. Prends le temps d'expliquer, sans remplissage. DE : 190 à 215 mots, écrits en allemand naturel, pas traduits mot à mot ; mêmes étapes, plus d'étapes, jamais de remplissage.
- Les voix sont choisies toutes seules (narrateur + une par personnage) : n'y touche jamais. Au maximum, en français : 2 femmes, 3 hommes et 1 monstre qui parlent ; en allemand : 1 femme, 3 hommes, 1 monstre. Elles crient ; les blancs sont coupés. Le voix.py ajoute l'émotion ; tu peux en mettre une autre entre crochets au début d'une phrase (ex. « [whispering, terrified] »), rarement.
- Restrictions : liquide toujours VIOLET, jamais rouge. Démembrement de dessin animé possible (action « arrache »), mais jamais d'organes, d'os ni de squelette. Texte sobre : pas de détails de blessures. Pas de suicide, pas d'enfant blessé, pas de vraie personne ni de vraie marque.

## 3. Le fichier `episodes/AAAA-MM-JJ_HHh_<concept>_fr.json` (puis `_de.json`)
Pars de `episodes/modele_fr.json` et `episodes/modele_de.json`. Champs : `langue` (fr/de), `test` (false pour la FR à publier, true pour l'allemand et les essais), `concept`, `titre` (avec #shorts en français), `description`, `tags`, `ma_manche` (couleur de mes manches), `acteurs`, `choix`, `plans`.

`acteurs` : `coiffure` (longs, chignon, ou rien = cheveux courts), `cheveux`, `couleur` (habit), `habit` (pull, costume, robe, blouse), `chapeau` (casquette, chapeau, quepe), `taille` (1 = normal), `carrure`, `nom` (affiché quand il parle), `possede`, `monstre: true` (grande silhouette noire aux yeux vides). Couleurs vives et différentes pour chacun, nouvelles à chaque épisode. Choix : `{"a": "SOURIRE", "b": ["COURIR", "DEHORS"]}` (1 ou 2 lignes, mots très courts).

Chaque plan : 1,2 à 3,5 secondes, donc UNE phrase par plan, et on change de cadre à chaque plan.
| Champ | Valeurs |
|---|---|
| `decor` | studio, couloir, chambre, salon, classe, hopital, metro, foret, rue, rue_feu, rue_jour. SCP (pour TOUT épisode sur un SCP) : scp (couloir blindé, on peut y courir), scp_cellule (cellule de confinement), scp_labo (salle de contrôle) |
| `panneau` | champ de l'épisode, à côté de `ma_manche` : le numéro écrit dans les décors SCP, ex. `"SCP-096"` |
| `cadre` | large, moyen, gros, visage, dessous, dessus, yeux ; `sur` = l'acteur à cadrer |
| `mouvement` | cours, retourne, sursaut, avance, recule, fonce, gauche, droite, fixe, survol (dehors seulement) |
| `camera` | seulement si aucun cadre ne convient : liste de 2 clés `{"de": [x, y, z], "vers": [x, y, z], "zoom": 1200}` (ex. la porte rouge au fond du couloir : vers [0, 18.8, 1.3]) |
| `carton` | un mot en haut de l'image : « Hier », « 3 h du matin »… |
| `compte` | compte à rebours en haut : `[début, fin]`, ex. `[10, 8]` ; continue au plan suivant avec `[8, 6]` |
| `peur`, `mes_mains`, `pluie`, `alarme`, `choix` | true si besoin. `mes_mains` = c'est moi qui vois |
| `acteurs` | liste de `{qui, place, action, a, visage}` ; `a` = moment dans le plan (0 à 1) ; `devient` = moment où il bascule (sourire possédé) ; `normal: true` = pas encore possédé dans ce plan (retour en arrière) |
| place | gauche, centre, droite, tout_pres, pres_gauche, pres_droite, fond, fond_gauche, fond_droite, loin, loin_gauche, loin_droite, ou [x, y] en mètres |
| action | parle, montre, peur, fige (sourire géant), attend, dos, dos_puis_fige, fonce (vers moi), poursuit (derrière moi), fuit, marche (avec `vers`), surgit, tombe, arrache (la mâchoire, avec un hurlement ; plusieurs personnages possibles, chacun son tour) |
| visage | neutre, calme, content, sourire, fier, malin, colere, crie, choque, peur, triste, fatigue, doute, concentre, emerveille, perdu, fige |
| `foule` | `{nombre, action, a, visage, distance}` |
| `effets` | `{quoi, a}` : secousse, noir (la lumière saute), tache (violet sur l'écran), explosion (dehors), eclair, flash, cri, bulle (avec `qui`, mot censuré), son_porte, son_verre, son_craque, son_rire |
| `repliques` | `{qui, texte, visage}` ; `qui` = narrateur ou un acteur présent (sa bouche bouge). En allemand, écris « A » et « B » seuls dans la phrase du choix |
| `duree`, `avant`, `apres` | secondes, seulement si le plan doit durer plus que la voix (0,4 maximum, 1 pour laisser la place à un hurlement) |

LE SON (demande du créateur, 25 déc. 2026) : la musique flippante, les montées de tension, les coups, le cœur, le tic-tac et les hurlements se posent TOUT SEULS (`studio/tension.py`, sons dans `sons/`). Ils suivent les moments forts de l'épisode : `devient`, `dos_puis_fige`, `surgit`, `poursuit`, `arrache`, `compte`, `choix`, `carton`. Utilise-les, sinon la vidéo sera plate. Ne change ni les sons, ni les volumes, réglés avec le créateur. Le journal du travail « montage » doit afficher `MUSIQUE` suivi d'une liste, pas `MUSIQUE non`.

DU MOUVEMENT (demande du créateur, 25 déc. 2026) : quand je cours, on COURT avec moi ; quand quelque chose d'horrible arrive, on le VOIT arriver.
- `morceaux` : plusieurs cadres pendant UNE phrase du narrateur. Liste de morceaux `{part, cadre, mouvement, acteurs, effets…}` (`part` = proportion de la phrase, 0,6 s au moins chacun) ; ce qui n'y est pas est repris du plan. `a` compte dans le morceau.
- Course en première personne (couloir, métro, hôpital, rues, forêt), avec `mes_mains` : `cours` (on file tout droit, les pas secouent la vue ; `depuis` = départ en mètres), `tourne: true` (la tête part en arrière à la fin), `retourne` (on regarde derrière en courant), avec un acteur en action `poursuit` (il me rattrape). Puis un morceau `cours` avec `arrive: true` pour regarder de nouveau devant.
- `sursaut` : je recule d'un coup. Cadre `visage` : très gros plan.
- TOUS LES INFECTÉS Y PASSENT (demande du créateur, 25 déc. 2026) : chaque personnage touché par le mal subit la même transformation violente, à l'image, en hurlant. Le PREMIER dans les 10 premières secondes, juste après l'accroche. La mâchoire RESTE arrachée jusqu'à la fin de la vidéo, à chaque apparition (le moteur le fait tout seul) : n'écris donc plus « il sourit » pour ce personnage après. Mets `apres` 0.75 à 1 pour laisser la place au hurlement.
- La mâchoire (`arrache`) dure 1,4 s avant de lâcher : mets l'action dans tous les morceaux de la phrase, et `a` seulement dans celui où elle lâche (cadre `visage`). Copie le modèle français.
- Chaque épisode : au moins une course ou une poursuite en première personne, et un moment choc en trois morceaux. Jamais deux plans fixes de suite.

L'image montre toujours ce que dit la phrase. Peu de décors, mais un cadre différent à chaque plan. Un moment fort toutes les 5 secondes. Le personnage principal reste reconnaissable d'un plan à l'autre.

Besoin d'autre chose (objet, créature, lieu) ? Sans toucher à `moteur/` ni `studio/` :
- `episodes/<nom>.py` : `def dessine(Q, q, i, acteurs)` dessine par-dessus le plan i (premier = 0) à l'image q. Commence par `from acteurs import *` et `import plano` ; `plano.T['plans'][i]` donne la première et la dernière image. Exemples de dessins dans `studio/cena2d.py` et `studio/acteurs.py`.
- `episodes/<nom>_decor.py` : `def mon_lieu():` avec les outils de `studio/mundo.py` (piece, table, lampe, neon, caixa, cil, luz, face…), puis `"decor": "mon_lieu"`. Appelle toujours `mundo(...)` d'abord et `face()` à la fin.

## 4. Fabriquer
1. `git pull`, écris l'épisode, vérifie-le avec `python3 -m json.tool`.
2. Aperçu : `a_faire.json` = `{"episode": "<nom>", "mode": "apercu"}`, commit, `git push origin HEAD:main`. Le workflow « Horreur film (2.5D) » calcule deux images par plan. Quand il est fini : `git pull` et REGARDE `resultats/<nom>_planche.jpg` avec Read. Dans le journal du travail « voix », lis la durée et les lignes « A REVOIR (mal compris) » : reformule ces phrases plus simplement.
3. Corrige tout plan où l'image ne montre pas la phrase, où un visage est coupé ou caché, où tout est trop petit. Refais un aperçu si tu as beaucoup changé (2 aperçus au maximum).
4. Vidéo : même fichier avec `"mode": "video"`. Quand il est fini, `git pull`, puis lis `resultats/<nom>.json` (0 image noire hors coupure voulue, plus long blanc sous 0,6 s, ou 1,3 s pendant un hurlement) et regarde `resultats/<nom>.jpg`.
5. La FR d'abord (`"test": false` : publiée toute seule sur YouTube, l'id est dans `etat.json`). Ne la relance jamais une fois publiée. Ensuite la DE (`"test": true`), dans un autre commit, seulement quand le passage précédent est fini.
6. Récupère la vidéo allemande avec la méthode envoi.py décrite à la fin de `robot-2d/roue/REGLES.md` (« ENVOI DE LA VIDÉO ALLEMANDE DANS LE CHAT ») ; le run_id est celui de `horreur_film.yml`. Envoie-la au créateur avec SendUserFile (moins de 30 Mo, sinon réduis-la avec ffmpeg en crf 27).

En cas d'échec : lis le journal, corrige l'épisode, repousse. Ne modifie ni les workflows, ni `moteur/`, ni `studio/`. Si le problème vient d'eux, dis-le au créateur avec le message exact.

## 5. Finir
Donne : le concept, l'histoire en une phrase, la question de fin, la durée des deux versions, le lien YouTube (ou la raison s'il n'y en a pas), un titre et des hashtags allemands prêts à copier, et les défauts que tu vois encore.

TikTok : EN PAUSE pour cette tâche. Ne programme rien avec Buffer. Ne mets jamais de clé ou de secret dans le dépôt. Garde toujours `LICENSE` et `CREDITS.md`.

## Épisodes SCP (demande du créateur, 26 déc. 2026)
- Décor : toujours la Fondation (`scp`, `scp_cellule`, `scp_labo`) avec `panneau` = le numéro. Jamais le couloir d'hôtel ni l'hôpital.
- QUI JE SUIS se comprend dès la première seconde : l'accroche dit le numéro (« Et si tu étais SCP-173, la statue qui… »), avec `carton` « SCP-173 ». Le plan 2 répète que c'est MOI (« La statue, c'est toi ! »), `carton` « TU ES SCP-173 ». Quand c'est possible, on VOIT le SCP à l'image (acteur `statue: true` pour SCP-173), et un personnage dit son numéro.
- Le titre dit aussi le numéro : « Et si tu étais SCP-173 ? ».
