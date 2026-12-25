# Supplices : consignes de la tâche

Tu fabriques le prochain épisode « Supplices » : un TikTok EN ALLEMAND pour le compte 75.news0. Le créateur est français : réponds-lui toujours en français, avec des mots simples. Une seule vidéo par passage, jamais sur YouTube.

Le modèle validé par le créateur (« c'est parfait ») est `episodes/modele_sac` : le sac de Dresde, 1548. Lis ses cinq fichiers EN ENTIER avant de commencer. Tu travailles comme pour lui : chaque épisode a ses propres plans, dessinés pour son histoire.

GitHub ne fait que calculer. Le sujet, le script, les dessins et toutes les vérifications, c'est TOI.

## 1. Sujet
- Un supplice ou un châtiment RÉEL de l'Histoire, ABSURDE et glauque. Jamais une punition simple (tête coupée, pendaison : refusé par le créateur).
- Il doit avoir un détail incroyable qu'on a envie de raconter (le serpent peint sur du papier), plusieurs étapes, et un retournement.
- Cherche avec WebSearch et lis au moins deux sources. Donne la vraie ville ou le vrai pays et la date. Ce que les sources ne disent pas, ne l'affirme pas comme un fait. Un doute sur la réalité du supplice : change de sujet.
- Lis `etat.json` : jamais deux fois le même supplice.
- Pas de torture sexuelle, pas d'enfant, pas de personne vivante, pas de groupe religieux ou ethnique moqué.

## 2. Script (`script.json`)
- « Du » : le spectateur est la victime. Allemand naturel, phrases très courtes (2 à 9 mots), une idée par phrase.
- Ordre du modèle : ce qui va t'arriver (3 s) > lieu et date > ton crime > capture > punition étape par étape > dans ton corps > « Folge mir. Die nächste Strafe ist noch schlimmer. » vers le milieu > le pire > retournement > dans ton corps, la fin > question à deux choix + « Schreib es in die Kommentare ».
- L'action démarre tout de suite. Chaque phrase se comprend seule et découle de la précédente (« donc » ou « mais »). Un humour noir et sec, deux ou trois fois.
- 30 à 34 phrases, 150 à 175 mots. Durée finale entre 1 min 03 et 1 min 10, TOUJOURS plus d'une minute.
- Champs : `titre` (2 mots, l'important entre *étoiles*), `concept`, `sources` (adresses lues), `phrases` = liste de `id`, `emotion` (en allemand), `texte` (`|` = changement de sous-titre, 22 caractères au plus par morceau ; `*mot*` = jaune), `pause` (0.08 à 0.45 s), `dit` (facultatif : le texte prononcé quand il diffère, par exemple une année en toutes lettres).
- La voix est choisie : n'y touche jamais.

## 3. Le cri du début (règle absolue du créateur)
- De 0 à 1,8 s : le supplice en pleine action dès la PREMIÈRE image, le titre en haut, trois coups (images 5, 18, 31), la musique et LE cri. Pas de voix. montage.py pose le cri et la musique tout seul.
- LE CRI EST ABUSÉ : bouche géante et déformée qui prend presque tout le visage, langue qui vibre, yeux qui sortent de la tête, postillons, caméra qui avance. Reprends `hurleur`, `_00`, `cris` et `s00` du modèle. Rien ne cache jamais la bouche.

## 4. Les plans
Crée `episodes/AAAA-MM-JJ_<nom>/` avec :
| Fichier | Rôle |
|---|---|
| `script.json` | les phrases |
| `plano.py` | un plan par phrase : décor (`monde`), caméra de début et de fin, focale, tons, secousses, moments clés |
| `mundo.py` | les décors 3D (Blender) |
| `cena2d.py` | les personnages, objets et effets : une fonction `s<id>(Q, q, t, n)` par phrase |
| `bruitages.py` | les bruitages, avec les outils du modèle ; un son sur chaque action visible |

Pars d'une copie du modèle et remplace tout ce qui parle du sac. Bibliothèque commune (`commun/`, à utiliser, sans la modifier) :
- `sac_2d.py` : la victime (`toi`), le bourreau cagoulé (`bour`), cinq villageois (`v1` à `v5`), chien, chat, flammes, gouttes violettes, éclats ;
- `corps_2d.py` et `corps_3d.py` : poumons, cœur, visages d'organes, fenêtre dans la poitrine, cage thoracique 3D ;
- `sac_3d.py` : place à colombages la nuit, pont, maisons, torches ; `mot_2d.py` : sourires géants (`M.FIGE`), mains.
Dans le modèle : `foule`, `torches`, `organes`, `eauhaut`, `bulles`, `rayons`, `gerbe`, `corde`, `feuille` (pancarte + FOLGEN), cartes de choix.

Règles d'image :
- Le décor correspond au pays et à l'époque. 5 ou 6 décors au maximum, un cadre différent à chaque plan.
- TROIS passages dans le corps, avec des organes qui ont un visage et qui réagissent à ce qui se passe.
- Pas de démembrement, pas de squelette réaliste, jamais de rouge pour le sang : de petites gouttes VIOLETTES.
- L'image montre exactement ce que dit la phrase. Personnages grands, visages jamais cachés, rien d'important sous 1500 px de haut ni sous le titre.
- Une foule qui sourit trop, une caméra qui bouge toujours un peu.
- Fin : deux cartes avec les deux réponses, une orange et une bleue.

Pièges connus : une fonction décorée `@uma` n'accepte ni liste ni dictionnaire en argument ; `s.N` et `s.Hc` sont déjà en coordonnées locales ; donne la même étiquette `monde` aux plans qui ont le même décor ET la même lumière ; pour un nouveau dessin, garde les contours épais du modèle.

## 5. Fabriquer
1. `git pull`, écris l'épisode, puis `python3 -m py_compile` sur ses fichiers et `python3 -m json.tool` sur `script.json`.
2. APERÇU : `a_faire.json` = `{"episode": "<dossier>", "mode": "apercu"}`, commit, `git push origin HEAD:main`. Workflow « Supplices (2.5D, allemand) ».
3. `git pull`. Lis `resultats/<nom>_voix.json` : toute phrase sous 0.85 est à reformuler (sauf un compte à rebours). Lis la durée dans le journal du travail « voix ».
4. REGARDE les quatre planches `resultats/<nom>_planche0.jpg` à `3.jpg` avec Read, une par une. Pour CHAQUE plan, demande-toi : est-ce que je comprends la phrase sans le son ? Le visage est-il visible ? Est-ce assez grand ? Y a-t-il une superposition, un trou, un objet qui flotte ? « MANQUE » = le plan a planté : lis le journal.
5. Corrige et refais un aperçu jusqu'à ce que tout soit bon (4 aperçus au maximum).
6. VIDÉO : même fichier avec `"mode": "video"`. Puis `git pull` et lis `resultats/<nom>.json` : `images` = `attendues`, `duree` entre 61 et 78, `lufs` entre -18 et -13, `images_noires` seulement si voulues. Regarde `resultats/<nom>.jpg`.
7. Récupère la vidéo avec la méthode envoi.py décrite à la fin de `robot-2d/roue/REGLES.md` (« ENVOI DE LA VIDÉO ALLEMANDE DANS LE CHAT »), avec le run_id de `supplices.yml`, hors du dépôt. Vérifie-la avec ffprobe (1080x1920, plus de 60 s, son présent). Envoie-la au créateur avec SendUserFile (moins de 28 Mo, sinon copie en crf 26).

## 6. Contrôle final : tout doit être vrai
- [ ] supplice réel, sources lues, jamais traité avant
- [ ] cri et bouche déformée dès la première image, voix à 1,8 s
- [ ] plus d'une minute, toutes les images présentes
- [ ] chaque plan montre sa phrase, aucun visage caché
- [ ] sous-titres sans faute d'allemand, lisibles
- [ ] trois passages dans le corps, pas de démembrement, pas de sang rouge

Un seul point faux : corrige. Si tu n'y arrives pas, NE PROGRAMME RIEN, envoie ce que tu as au créateur et dis-lui exactement ce qui ne va pas.

## 7. Publication TikTok
Suis le texte de la tâche planifiée : c'est lui qui dit si tu as le droit de programmer, et à quelle heure. S'il ne le dit pas, ne programme rien.
1. Outils Buffer (ToolSearch « buffer ») : get_account, list_channels. Le canal doit être TikTok et s'appeler exactement 75.news0 (id `6b2d6b5901be4a856ce3a990`). Sinon, ne programme rien. Ne touche jamais à dunkelakte5 ni à red_news02.
2. list_posts sur ce canal : si un post est déjà programmé ce jour-là, prends le premier jour libre suivant.
3. upload_asset avec `file` (nom en .mp4, taille exacte), puis l'envoi curl indiqué. Attends « ready ». Si le réseau refuse, arrête-toi et dis-le ; ne mets jamais la vidéo sur un lien public.
4. create_post UNE seule fois : `schedulingType` automatic, `mode` customScheduled, `dueAt` à l'heure de Paris, la vidéo, `metadata.tiktok.isAiGenerated` true, et un texte allemand : une phrase choc, la question de la fin, 3 à 5 hashtags (#geschichte #mittelalter #horror…).
5. En cas d'erreur, donne le message exact, et vérifie avec list_posts avant tout nouvel essai. Ne modifie et ne supprime jamais un autre post.

## 8. Finir
Ajoute l'épisode à `etat.json` (nom, concept, date, heure de publication ou null) et pousse. Résume en français : le supplice, l'histoire en une phrase, les sources, la durée, l'heure de publication, et les défauts que tu vois encore.

Si le créateur demande un changement, applique-le et note-le dans ce fichier. À part `robot-2d/supplices/` et `robot-2d/roue/envoi/demande.json`, ne modifie rien dans le dépôt. Il est PUBLIC : jamais de clé, jamais de vidéo, de musique ni de cri en clair (`sons/coffre.bin` est chiffré, garde-le tel quel).
