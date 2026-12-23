# Format QUALITÉ MAX (demande du créateur, 22 déc. 2026) — Légendes SCP ET Roues horreur

Prime sur FORMAT_ILLUSTRE.md et REGLES.md pour tout ce qui concerne les IMAGES. Les règles d'histoire, de voix, de sons, de volumes et de fin A/B ne changent pas.
Référence validée (« littéralement parfait ») : l'épisode Skinwalker V3. Modèle à copier ici : `dessins/max_scp049.py` + `episodes_legende/exemple_max_scp049.json`.

## Points de vue et 3D (demande du créateur, 23 déc. 2026 — Légendes ET Roues)
Première personne UNIQUEMENT, tout le temps (ni 3e personne ni vue du SCP) ; décor 3D (`fps3d.py`) et plans 2D ; rythme très nerveux ; créatures effrayantes (`horreur_peau`). Roues : toujours SCP contre SCP. Modèle : `dessins/max_fps_scp106_scp096.py`.

## Principe
- **Jamais d'IA d'image.** Tout est dessiné en code (Pillow) avec `max2d.py`.
- Champ `"dessins": "dessins/max_<creature>.py"` dans le JSON. Le préfixe `max_` active le moteur.
- Le script contient : `DEC` (dictionnaire nom -> fonction qui dessine un décor), `fond(nom)`, `plan(i, e, u, t)` et `ICONES`.
  - `plan` renvoie l'image RGB 1080x1920 du plan i. `e` = secondes depuis le début du plan, `u` = avancement 0 à 1, `t` = temps de la vidéo.
  - Légendes : un plan par phrase, plus un pour `fin`. Roues : un plan par scène, dans l'ordre, plus un dernier pour le choix A/B (l'intro avec les 2 roues est automatique, voir « Roues horreur » en bas).
  - `ICONES = {"A": (plan, u), "B": (plan, u)}` : images des cartes du choix (Légendes).
- Commencer `plan` par `M.horloge(t)`. Le grain, le halo et les bords sombres sont ajoutés tout seuls.

## Ce qui fait la qualité (à respecter sur CHAQUE plan)
1. Décor riche : matières (béton par plaques, bois veiné, papier peint, carrelage), usure, taches, objets qui racontent, sol en perspective, lumière posée avec `c.light(...)`, `c.noise(...)`. Dessiné une fois dans `DEC`.
2. Personnages avec `perso()` : tenue (`combi`, `garde`, `blouse`, `pull`, `pyjama`), expression (`peur`, `inquiet`, `neutre`, `mort`), regard, bras, mains.
3. Créature dessinée en détail sur un `calque()` puis posée avec `relief()` : plis, coutures, reflets, usure, yeux qui luisent. Une seule fonction pour toute la vidéo : elle reste reconnaissable.
4. Atmosphère sur chaque plan : `fog`, `motes`, `rain` ou `faisceau`, `lueur`, `ombre_sol`.
5. TOUT BOUGE : respiration, regard, marche, porte, main qui approche. Mouvement de caméra lent avec `cam()`. Jamais une image fixe.
6. Valeurs de cadrage variées : plan large, gros plan, objet en très gros plan, ombre chinoise, vue à travers quelque chose, dos des personnages.
7. Le plan montre EXACTEMENT ce que dit la phrase. Aucun gore : ombres et silhouettes.
8. Premier plan : la phrase démarre tout de suite, pas d'intro.

## Contrôle OBLIGATOIRE
- `python apercu.py dessins/max_x.py` : tous les plans (apercu1.jpg…). `python apercu.py dessins/max_x.py 3:.1 3:.9` : le plan 3 au début et à la fin.
- Regarder TOUTES les planches, puis chaque plan d'action au début, au milieu et à la fin. Corriger et refaire tant qu'un plan est raté.
- Un plan écrit « ERREUR » ferait échouer la vidéo : ne jamais envoyer dans cet état.
- Viser moins de 1,5 s de calcul par image (apercu.py affiche le temps).

## Erreurs déjà faites
- Personnage qui tombe : utiliser `incline` (degrés) et le garder dans le cadre.
- Main de la créature cachée derrière la victime : dessiner la créature APRÈS la victime quand elle la touche.
- Porte qui se ferme : panneaux non étirés, fermeture complète.
- Texte coupé en bord d'écran, objet qui flotte sans ombre au sol, créature trop sombre pour être reconnue.
- HUD `alarme` (voile rouge) : il cache les détails, ne pas le mettre sur un plan important.

## Durée : français 20 à 30 s sur YouTube, allemand 1 min 05 à 1 min 20 (23 déc. 2026, voir « DURÉES ET DEUX VERSIONS » dans REGLES_LEGENDE.md). Ce qui suit concerne la version LONGUE
- 25 à 28 phrases de 4 à 11 mots, 200 à 220 mots en tout avec les répliques, le choix et la fin. On change le TEXTE, jamais la vitesse (l'allemand est déjà accéléré en x1,5 par le moteur, voir voix_de.py).
- Modèle : `episodes_legende/exemple_max_scp049.json` (1 min 14). Garder : accroche, approche en mètres, révélation, pouvoir, preuve en vidéo, retour, avertissement, choix A / B.
- Champ `"plan": n` dans une phrase = numéro du dessin (utile si une phrase est enlevée), avec `PLAN_CHOIX = numéro du choix` dans le script.
- Avant le rendu : `python planche_rapide.py dessins/max_x.py <dossier des voix> <episode.json>` donne la vraie durée de chaque image (viser 0,7 à 3 s) et 3 images par plan.

## Beaucoup de VRAIS plans (demande du créateur, 22 déc. 2026 : « il n'y a pas assez de plans, il y a beaucoup de plans qui sont ennuyants »)
- **Zoomer dans la même image ne compte PAS comme un nouveau plan.** Un nouveau plan = un autre lieu, un autre angle ou un autre sujet, redessiné.
- **Une nouvelle image toutes les 1,5 à 3 s, jamais plus de 3 s sur la même.** Une phrase = 2 images différentes en général, 3 si elle est longue. Viser 45 à 55 images différentes pour 1 min 15.
- Dans le script, sous les fonctions : `SHOTS = {phrase: [(moment, fonction), …]}`. Chaque fonction `v_nom(t, e, u)` renvoie une image. `None` = le plan de base de la phrase. `moment` = 0 à 1, ou `"dit"`. `plan()` appelle `M.segment(SHOTS, i, e, u)` : copier la fin de `dessins/max_scp049.py`.
- Cadrage d'un plan ajouté : `CAMERA = {"v_nom": [(moment, zoom, x, y, genre)]}`, 1 ou 2 cadrages, pas plus.
- **Fin animée** : `CHOIX_ANIME = True`, puis `SHOTS[nombre de plans]` = le choix A / B (4 images : on montre l'option A, puis l'option B) et `SHOTS[nombre de plans + 1]` = l'appel à commenter. Légendes ET Roues.
- Idées à varier d'une vidéo à l'autre : pieds qui marchent, objet qui réagit au pouvoir de la créature, lieu vu de dehors la nuit, reflet dans un œil ou une vitre, par-dessus l'épaule de la créature, vu du plafond, dossier classé, gravure ancienne, cœur qui s'arrête, mains contre une vitre, mur d'écrans, judas, de dos.
- Une même image ne revient pas plus de 2 fois dans la vidéo.

## Du MOUVEMENT dans chaque plan (demande du créateur, 22 déc. 2026 : « ce qui rend dynamique, c'est qu'il y a beaucoup de mouvements, on peut voir l'animation »)
- **Dans chaque plan, quelqu'un ou quelque chose FAIT une action visible**, avec un début et une fin : marcher, reculer, lever les bras, tourner la tête, poser un objet, tomber, ouvrir, tourner un volant. Respirer ou zoomer ne suffit pas.
- Personnages : `perso(..., walk=t * 7)` = vraie marche (pieds, hanches, bras) ; 5 = lent, 9 = recule ou piétine, 13 = court. Changer aussi `x, y, h` avec `u` pour qu'ils avancent vraiment. L'appui, la tête, le regard et le tremblement de peur sont automatiques (`M.VIE`).
- Créature : prévoir dans sa fonction `pas=` (démarche) et `tete=` (inclinaison), et faire onduler son tissu ou ses poils avec `M.NOW`. Elle bouge la tête et les bras quand elle parle (`M.PARLE`).
- Objets : ils arrivent en mouvement (dossier jeté sur la table, outils qui sortent de la sacoche, sacoche qui glisse).
- Décor : au moins un élément vivant (hélicoptère, projecteur, neige d'écran, pluie, brume, lumière qui saute).
- Contrôle : regarder le même plan à 3 moments (`3:.1 3:.5 3:.9`). Si les 3 images se ressemblent, ajouter une action.
- Musique : `VOLUMES["musique"] = 3.0` (demande du créateur : on ne l'entendait presque pas). Ne pas la baisser. Roues horreur : 3.3 (+10 % demandé le 22 déc. 2026), déjà réglé dans `horreur_auto.py`.

## Rythme et voix de la créature (demande du créateur, 22 déc. 2026)
- **CAMERA obligatoire** dans chaque script : `CAMERA = {plan: [(moment, zoom, x, y, genre)]}`. 2 à 4 cadrages par phrase, donc un changement environ toutes les 1 à 1,5 s.
  - `moment` : 0 à 1 dans le plan, ou `"dit"` = l'instant où la créature parle. `x, y` : point visé sur l'image entière.
  - `"c"` coupe sèche, `"z"` zoom éclair, `"choc"` coupe + secousse (porte, contact, apparition). Zoom maximum 2.
  - Chaque cadrage montre ce que dit le mot à cet instant (« sacoche » = la sacoche en gros plan). Vérifier avec apercu.py que le visage ou l'objet visé est bien dans l'image.
- Les personnages bougent aussi : pas, tremblements, la lumière saute et la créature est plus près.
- Les silences de la voix sont raccourcis automatiquement.
- **La créature parle avec SA voix** : champ `"dit": {"texte": "[whispering, deep, menacing] …"}` dans le plan, après la phrase du narrateur. 3 ou 4 répliques par vidéo, 3 à 6 mots, simples à comprendre. L'effet (grave, souffle, écho), les sous-titres rouges et le tremblement sont automatiques. Seulement si la créature parle dans son histoire d'origine.
- Dans le script : `PARLANTS = (plans où elle parle)`, et `M.PARLE` (0 à 1) pour faire bouger sa tête et luire ses yeux.
- Tout ceci marche aussi dans les Roues horreur.

## Roues horreur : même moteur, même qualité (demande du créateur, 22 déc. 2026)
Modèle à copier : `dessins/max_roue_scp096.py` + `episodes/exemple_max_roue.json`. Tout ce qui est écrit plus haut s'applique. En plus :
- **Durée de la version LONGUE (allemande) : 1 minute MINIMUM, viser 1 min 05 à 1 min 20 ; la version française YouTube fait 20 à 30 s, voir REGLES.md** (demande du créateur, 22 déc. 2026 : « pas 57 secondes, c'est 1 minute minimum »). Environ 21 scènes COURTES de 5 à 11 mots, 40 à 45 images différentes, une image toutes les 0,7 à 2 s. Si c'est trop court : ajouter des scènes, jamais ralentir la voix.
- Le moteur vérifie la durée tout seul et refuse la vidéo si elle ne va pas.
- **Intro automatique** (les 2 roues, puis l'écran coupé en deux avec les 2 vrais dessins). Le script doit donner :
  - `ROUES = "nom d'un décor de DEC"` : le décor derrière les roues ;
  - `plan(100, …)` = portrait du tueur, `plan(101, …)` = portrait du sauveur : gros plan, visage au centre de l'image (540, 960).
- `PLAN_CHOIX = nombre de scènes`, et `SHOTS[nombre de scènes]` : option A, option B, puis une image de tension pour le décompte. `SHOTS[nombre de scènes + 1]` : l'appel à commenter, 2 images.
- Le JSON garde `tueur`, `sauveur`, `gagnant`, `scenes`, `choix`, `cta`. Chaque scène a `texte`, plus au choix : `"dit"` (réplique du sauveur ou du tueur, avec `"voix"`), `"son"`, ou `"sons": [[nom, moment 0 à 1, volume, durée max], …]` pour caler un bruitage sur l'action.
- **Compteur d'approche** : `"hud": "compteur", "compteur": "1 KM", "compteur_label": "DISTANCE"` sur 3 scènes de suite (10 KM, 1 KM, 100 M en rouge).
- 2 créatures à dessiner, chacune en UNE fonction, reconnaissable par ce qui la rend célèbre (SCP-096 : pâle, bras immenses, mâchoire qui s'ouvre jusqu'à la poitrine).
- On peut voir « toi » (`perso` en `pull`), en plus des plans en première personne (mains, porte, photo).
- Le duel est une vraie scène : arrivée fracassante du sauveur, gros plan qui parle, 3 images de combat (ensemble, coup, ombres), une façon MALIGNE de gagner, puis il se tourne vers toi.
- Visages qui font peur, pas drôles : orbites creuses et sombres, petits yeux clairs, pas de gros yeux ronds de dessin animé, pas de moustaches au loup.
- Fin A / B : les cartes couvrent l'image de y 300 à y 740. Mettre les visages plus bas (vers y 950 à 1250).
- Scène ajoutée ou déplacée : champ `"plan": n` dans la scène = numéro du dessin dans `SHOTS`.
- Mains d'une créature assise : sur les genoux ou sur le visage.
