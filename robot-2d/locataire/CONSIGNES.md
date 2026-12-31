# Le Locataire : fabriquer un épisode (consignes validées par le créateur, 30 déc. 2026)

Modèle à égaler : `episodes/2027-01-01_essai_voix_clone.json` (l'épisode 1 avec le bon début et la bonne voix ; c'est un essai, ne le publie jamais). Lis-le EN ENTIER avant d'écrire. Tu écris un fichier d'épisode et des demandes d'images ; le robot fait le reste. Ne modifie jamais `moteur/`, `sons/`, `bibliotheque/` ni les workflows.

## 1. L'univers
La « société de la protection contre les créatures interdites » diffuse une alerte. Le Locataire est un parasite :
1. il vit dans un corps et le porte comme un vêtement ;
2. quand ce corps est abîmé, il en prend un autre, plus grand ;
3. il apprend et imite la voix de ses victimes ;
4. il veut être VU.
Signe : des bandes rouge sang qui pulsent dans l'œil.

La série avance : chaque épisode apprend UNE règle nouvelle et montre des corps et des lieux nouveaux (lis `etat.json` et les anciens fichiers d'`episodes/`). Jamais deux fois la même suite de corps ni la même histoire (seul le début reste identique). Quelqu'un qui n'a rien vu doit tout comprendre.
Autres corps possibles : chien, renard, chouette, cheval, biche, poisson d'aquarium, perroquet qui parle, lapin, vache, rat, hérisson… Autres lieux : ferme, parking, cage d'escalier, école vide, forêt, voiture, cave, piscine, ascenseur, hôpital vide.
L'homme de l'épisode 1 (`homme`, `homme_sourire`) peut revenir ; sinon crée une autre personne INVENTÉE (jamais une vraie personne, jamais un enfant).

## 2. Règles du créateur
- **Le début est TOUJOURS le même (créateur, 30 déc. 2026, c'est la signature de la série)** : l'oiseau en os et en muscles (`"animal": "oiseau_os"`) saute de la falaise et tombe. Phrase : « Est-ce que tu sais que si tu veux construire un animal qui vole, il tombe ? Il a pas d'ailes ! », coupée avant « ailes ». Recopie `debut` et `animal` tels quels depuis `episodes/2027-01-01_essai_voix_clone.json`. La voix du début est reprise toute seule. Ne dessine PAS de nouvel animal. L'escargot est abandonné. C'est l'HISTOIRE (corps, lieux, règle, retournement) qui change à chaque épisode.
- **La fin** : l'oiseau a des ailes, il vole, et son œil devient celui du parasite sur le mot `fin.moment`. Phrase : « Et voilà ! Maintenant il vole, et il y a quelqu'un dedans ! » (tu peux la varier un peu, garde « quelqu'un »).
- **Voix (créateur, 30 déc. 2026)** : le début et la fin = la voix clonée du créateur. Tout le message d'alerte = la voix d'alerte habituelle. Le témoin et la créature ont une troisième voix. C'est réglé dans le moteur, n'y touche pas.
- **L'alerte donne des consignes au spectateur** (« Si votre chien… », « N'ouvrez pas… »). Elle ne commente JAMAIS une vidéo, ne raconte jamais ce qu'un témoin a filmé.
- **Aucune attaque, aucun mort, pas de sang ni de plaie.** Juste avant le pire, l'enregistrement plante (fait tout seul).
- **Vraie montée** : 4 ou 5 scènes, chacune montre quelque chose de NOUVEAU et de pire. La 3e contient une réplique du témoin et une créature toute proche. La 4e est une confrontation : la créature parle avec une voix connue derrière une porte, au téléphone, dans le noir…
- **La créature s'étire d'un coup sec 0,5 s avant de changer de plan** (`"etire": true`) : au moins deux scènes par épisode. Pour une PERSONNE HABILLÉE, ajoute toujours dans `images` le champ `"cou": [bas du menton, base du cou, bord gauche, bord droit]` (en pixels, lus sur l'image quadrillée ; exemple : `[350, 402, 397, 514]`), en plus de `etire` : la tête monte, seul le cou s'allonge, les vêtements ne bougent pas.
- Rouge sang pour le parasite et les cartes d'alerte. Les bugs, eux, sont simples et réalistes (un fichier abîmé dans ses propres couleurs), et se font tout seuls : n'en ajoute pas d'autres.
- Phrases courtes et simples, vouvoiement pour l'alerte. Écris 194 à 214 mots au total. Durée totale 61 à 70 secondes : jamais moins d'une minute (sinon rien n'est publié), et au-delà c'est ennuyeux.
- La fin implique le spectateur, puis on revient à l'oiseau du début : maintenant, il y a quelqu'un dedans.
- C'est une fiction : garde la ligne « Fiction : … » dans la description. N'imite jamais une vraie alerte officielle, un vrai ministère, FR-Alert, un vrai lieu ou une vraie catastrophe.

- **LE BUG ARRIVE À 3 SECONDES (créateur, PRIORITAIRE)** : le `debut` du modèle est déjà réglé pour ça (bug vers 3,6 s), garde-le tel quel. Au-dessus de 3,7 s, le robot refuse.
- **ADDICTIF et DYNAMIQUE (créateur, 30 déc. 2026, PRIORITAIRE)** :
  - Dès l'alerte, une promesse qui oblige à rester : un compte à rebours (cinq signes, trois règles, quatre portes…) avec une menace au dernier. Il s'affiche à l'écran (`alerte`, `signes`).
  - Pas plus de 8 secondes de cartes avant le premier signe.
  - Chaque scène est la CONSÉQUENCE de la précédente (il lui parle, donc la créature apprend sa voix, donc elle l'appelle). Jamais une liste de conseils sans lien.
  - Quelque chose de nouveau à l'image toutes les 2 secondes : mets 2 `zooms` secs (0.2 s) par plan, calés sur des mots.
  - Vers la fin, un RETOURNEMENT qui change le sens de ce qu'on a vu et donne envie de revoir la vidéo (épisode 1 : c'est le Locataire qui parle dans l'alerte). Un retournement différent à chaque épisode.
  - Phrases de 3 à 8 mots. Coupe tout ce qui n'ajoute pas de peur.

## 3. Le fichier `episodes/AAAA-MM-JJ_epNN_nom.json`
Champs comme dans le modèle : `titre` (avec #shorts), `description`, `tags`, `test`, `numero`, `resume` (une phrase), `animal`, `debut`, `parasite`, `scenes`, `piege`, `reveil`, `oeil`, `fin`, `images`.

**Un moment** = un nombre (secondes depuis le début du plan) ou un mot dit dans la scène (`"bouge"`, ou `"va#2"` pour la 2e fois). Le mot doit être écrit pareil dans le texte.

- `debut` : recopié du modèle (`vole`, `tombe` = les mots où il saute et où il tombe ; `coupe_avant` = secondes enlevées à la fin de la phrase).
- `tiktok` : le texte du TikTok, en français (une phrase d'accroche et 4 ou 5 hashtags, sans #shorts).
- `alerte` : `texte` (la première phrase de l'alerte, 5 secondes au plus), `chiffre` (le mot où le compteur apparaît), `grand` (deux lignes affichées en géant, « 5 » et « SIGNES »).
- `signes` : les moments du compteur, dans l'ordre : `[["s0", "premier"], ["s1", "deuxième"], …, ["wand", "cinquième"]]` (`s0` à `s3` = scènes, `gesicht` = piège, `wand` = réveil, `auge` = œil). Coup de zoom et choc sonore automatiques.
- `oeil.creature` (facultatif) : une dernière phrase dite par la créature, pour le retournement.
- `parasite` : `nom`, `texte` (explique la créature ET la règle nouvelle), `corps` : 4 silhouettes (`animal` = celui du début, `homme` = humain en pied, ou une image de corps) avec le `moment` où elles apparaissent (sauf la première). Chacune plus grande que la précédente.
- `scenes` (4 ou 5) : `heure` (« Nuit 1 »), `apres` (secondes de vide à la fin, 0 à 0.3), `voix` : liste de `{qui, texte}` avec `qui` = alerte, temoin (téléphone) ou creature ; `plans` : 1 ou 2 par scène.
- `piege` : `creature` (une phrase rassurante), `bascule` (mot où le visage change), `texte` (consigne), `moment` (mot où il sourit), `visage` et `sourire` (deux images de la même personne, même cadrage).
- `reveil` : `texte` et `moment` (mot où les 4 écrans deviennent ses yeux). `oeil` : `texte`. `fin` : `texte`, `moment`.

**Un plan** : `debut` (mot, sauf pour le premier), `decor` (image), `lum` (0.9 à 1.8), `camera` [x, y, zoom] sur une image de 1080 x 1920, `zooms` : liste de [moment, x, y, zoom, durée], `tremble` (0.1 à 0.4), `noir` (vrai = coupure noire avant), `corps`, `porte`, `coups` (moments où l'on entend taper).
- `corps` : `image`, `x`, `y` (le BAS du corps, posé au sol), `taille` (0.3 = petit, 0.6 = proche ; l'image fait 900 x 1600), `lum` (0.4 sombre à 1.7), `teinte` [r, v, b], `couleur` (0 gris à 1), `contraste`, `ombre` (0 = pas d'ombre), `large_ombre`, `cache_sous` (hauteur y du meuble devant lui), et les effets : `yeux` (moment où les bandes rouges apparaissent), `grouille` (ça bouge sous la peau), `etire` (vrai) + `force` (1.2 à 1.6), `respire` (vrai), `penche` (moment), `approche` (0.02 à 0.1 par seconde), `surprise` (vrai = coup de son).
- `telephone` : un téléphone qui sonne puis décroche : `coins` (les 4 coins de l'écran dans l'image, haut gauche, haut droit, bas droit, bas gauche), `sonne` (mot), `decroche` (mot), `texte` (deux lignes, « APPEL ENTRANT » et le nom). Décor : un téléphone écran éteint.
- `porte` : `cadre` [x0, y0, x1, y1], `pieds` [x, y] (ombre des pieds dans la lumière), `gratte` (mot), `frappe` (liste de mots).

**Images** : la bibliothèque est dans `bibliotheque/images.json`. Pour en créer : `"images": {"chien": {"type": "corps", "prompt": "…"}, "chien_debout": {"type": "corps", "depuis": "chien", "prompt": "Edit: the same dog…"}, "parking": {"type": "decor", "prompt": "…"}}`. Prompts en anglais. `depuis` = garder le même animal ou la même personne. Un décor est toujours VIDE (ni animal, ni personne) avec une place libre au centre, visible malgré la nuit. Un corps est entier, SANS décor ; pour un animal ajoute `"animal": true` (ventre couvert de poils ou de plumes) et refais toute image où l'on voit autre chose. 4 à 8 images nouvelles par épisode. Après fabrication, ajoute à chaque corps : `yeux` [[x, y, rayon], …], `etire` [haut, bas] (cou et torse, jamais la tête ni les pattes), `ventre` [x, y], et pour un visage `bouche` [x, y].

**L'animal du début** : toujours `oiseau_os`, déjà dessiné. N'écris aucun nouveau fichier dans `animaux/`.

## 4. Étapes
1. `git pull`. Écris l'épisode avec `"test": true` et l'animal. Vérifie : `python3 -m json.tool` et `python3 -m py_compile`.
2. **Images** : `a_faire.json` = `{"episode": "<nom>", "mode": "images"}`, commit, `git push origin HEAD:main`. Quand le workflow « Le Locataire » est fini : `git pull`, REGARDE avec Read chaque `resultats/<nom>_img_*.jpg` (quadrillées tous les 100 pixels) et recopie les positions. Une image ratée (membre en trop, corps coupé, décor non vide) : change son prompt et ajoute `"refaire": true`, relance, puis retire `refaire`.
3. **Aperçu** : mode `apercu`. Lis `resultats/<nom>_minutage.txt` (durée, sous-titres, « A REVOIR » = phrase mal comprise à reformuler) et REGARDE `resultats/<nom>_planche.jpg`. Corrige tout corps qui flotte, trop petit, trop sombre, coupé, ou dont les bandes rouges ne sont pas pile sur les yeux. 4 aperçus au maximum.
4. **Vidéo** : mode `video`. `"test": false` seulement si la planche est au niveau de l'épisode 1. Publiée toute seule sur YouTube, l'id arrive dans `etat.json`. Ne relance jamais un épisode publié.
   Juste après YouTube, le robot programme lui-même la même vidéo sur TikTok (compte dunkelakte5, devenu français), le jour même à 18 h 30 : lis `resultats/<nom>_tiktok.txt`. Si seul TikTok a raté, tu peux relancer le mode `video` une fois : YouTube ne sera pas publié deux fois. N'utilise jamais Buffer autrement.
5. Lis `resultats/<nom>.json` et regarde `resultats/<nom>.jpg`.
En cas d'échec, lis le journal du workflow et corrige l'épisode. Si le problème vient du moteur, ne publie pas et donne le message exact au créateur.
- La voix d'alerte n'annonce jamais une chose qu'on ne voit pas à l'image (« Le rat est vide » alors qu'on ne voit que le chien : corrigé en « Il a quitté le rat »).
