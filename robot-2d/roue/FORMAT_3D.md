# FORMAT DU 24 DÉC. 2026 : « Et si… » et « Monstre 3D » (demandes du créateur, priment sur tous les autres fichiers)

Pourquoi : les gens partaient après 2 secondes. Le début était trop lent (la roue) et il y avait trop de blancs.

## 1. Le script, pour les deux formats
Le créateur a refusé un essai « trop aléatoire, trop speed » (4,5 mots par seconde, 11 scènes en 27 s, idées sans lien).
- **Une seule idée par histoire**, résumable en une phrase. Chaque détail prépare la suite. Entre deux phrases : « donc » ou « mais », jamais « et puis ».
- **2,5 à 3 mots par seconde** en français. Le moteur affiche `RYTHME` dans son journal : au-dessus de 3,4, enlève des mots.
- **Zéro blanc** : `"zero_blanc": true` coupe tous les silences des phrases. JAMAIS de `"pause"`, dans aucun des deux formats (demande du créateur, 24 déc. 2026) : les phrases s'enchaînent.
- **La première image et le premier mot sont déjà dans l'action** : pas de titre, pas de roue, pas de présentation. Un cri, un coup ou le monstre dans la première seconde.
- Chaque phrase montre exactement ce qu'elle dit. Six à huit phrases en français, pas plus.
- Durées inchangées : 20 à 30 s en français, 1 min 05 à 1 min 20 en allemand (190 à 210 mots). L'allemand CRIE aussi, avec `"zero_blanc": true` (demande du 24 déc. 2026, `voix_de.py`).
- **Pas de ban** : dans les deux formats, ni organe, ni os de victime, ni torture, jamais d'enfant blessé. Au moindre doute, adoucis le plan.
- La fin reste le choix A / B, puis l'abonnement, puis la question en tout dernier. Avec `zero_blanc`, le décompte passe pendant la dernière phrase.

## 2. Format « Et si… » (tâche Roues horreur ; la roue n'existe plus)
- **Idée** : « Et si tu te réveillais dans la peau de X ? » ou « Et si X voulait attaquer Y ? ». X = SCP, super-méchant, super-héros, monstre. Tu ES X, 100 % première personne : on voit tes mains, tes armes, ce que tu frappes.
- **Actu + dérive** : une fois sur deux, pars d'un sujet dont tout le monde parle en ce moment (film, jeu, fête, sortie) et fais-le déraper avec un invité inattendu. Exemple du créateur : « Et si Docteur Doom voulait attaquer le Père Noël ? » (Avengers Doomsday + Noël). Cherche l'actualité avec WebSearch avant de choisir. Jamais de personne réelle, jamais de drame réel.
- **Accroche** : dès l'image 1, dans les DEUX langues, tu attrapes un garde (ou un robot, un soldat) et tu l'arraches en deux. On voit les mains se FERMER, tirer, puis le morceau céder. Le liquide n'est JAMAIS rouge : encre noire, verte, violette ou bleue. Style dessin animé, ni organe, ni agonie, jamais d'enfant.
- **Démembrements de dessin animé** (réglage du créateur, 24 déc. 2026 au soir ; il craint un ban et veut des vidéos monétisables) : 4 à 6 en allemand, 2 ou 3 en français, courts, jamais deux fois le même geste : bras, jambe, tête, corps en deux, avec une porte. JAMAIS d'organe, de colonne vertébrale, de squelette, de boyaux ni de gros plan sur une plaie. Encre noire discrète. Texte sobre : ni « tuer », ni « sang », ni « démembrer ».
- **La RAFALE, juste après l'accroche** (demande du créateur) : un nouveau plan toutes les 0,5 s environ pendant toute la 2e phrase (« Ce ne sont pas tes mains ! Et ce n'est pas ton visage ! »). Tes yeux s'ouvrent, ta main claque sur le mur et s'accroche, tu regardes tes mains, tes griffes rayent le béton, tu te grattes le visage dans le reflet, gros plan, tes doigts devant tes yeux, tu tapes sur la vitre, tu hurles. Code : `RAFALE` dans `dessins/max_peau_scp096_3d.py`, rangé dans SHOTS avec `[(j / 9, g) for j, g in enumerate(RAFALE)]`. Les coupes de CAMERA à moins de 0,7 s sont ignorées par le moteur : passe toujours par SHOTS. Ne montre jamais les mêmes mains immobiles plusieurs secondes.
- **Rythme rapide partout** : jamais plus de 3 secondes sur le même cadre, même dans un moment calme (exemple : `CALME`, 6 plans pour une phrase).
- **Les gardes sont vivants** : ils tirent, lèvent un bouclier, ferment une porte, puis supplient à genoux et appellent à l'aide avec des bulles courtes (`bulle`, texte par TL). Tu ne t'arrêtes pas : bouclier arraché, garde aplati comme une crêpe (`v_bouclier`, `v_genoux`, `v_crepe`).
- **Portes en vraie 3D** : `eclats(img, "acier" ou "bois", …)` les casse en vrais morceaux épais qui volent vers la caméra (`v_acier3d`, `v_bois3d`). Avant de casser, la porte est entière, avec un hublot, une poignée et des bosses à chaque coup.
- **Beaucoup de monde** en face de toi (10 soldats au moins), et chaque coup reçu se voit à l'écran.
- **Voix** : le moteur met tout seul « Crier ». Elle crie du début à la fin : `[shouting, angry]` devant chaque phrase. Un gémissement (`[moaning]`) seulement juste avant le NOM du personnage, une fois.
- **JSON** : comme avant (`tueur` = qui tu es, `sauveur` = ta cible, `scenes`, `choix`, `cta`), avec `"sans_roues": true` et `"zero_blanc": true`. Les noms sont libres (plus besoin d'être dans TOUS_TUEURS ni MODELES). Modèles : `episodes/exemple_096_3d_de.json` (allemand) et `episodes/exemple_et_si.json` (français).
- **Dessins à lire** : `dessins/max_peau_doom.py` (forêt, foudre, gantelets), `dessins/max_peau_hulk.py` (ville, soldats, hélicoptère, mains qui arrachent), `dessins/max_peau_scp096.py` (couloir de la Fondation), et surtout `dessins/max_peau_scp096_3d.py` + `max_peau_scp096_carnage.py` avec `episodes/exemple_096_3d_de.json` : LE MODÈLE VALIDÉ. Réutilise leurs mains, soldats et effets, écris une histoire et des décors neufs.
- Titre : « Et si… » + #shorts. Description : « Parodie de fan, dessins originaux. »

## 3. Format « Monstre 3D » (tâche Légendes)
- **Tout est dessiné à plat en 2D, SAUF le monstre, en vraie 3D.** C'est ce contraste qui fait peur. Un seul monstre.
- **Celui qui raconte est un personnage de l'histoire** : le père, la mère, la sœur, le gardien de nuit. Il dit « je », « mon fils », jamais « tu », sauf dans « Abonne-toi ». Ce changement remplace la règle « Est-ce que tu… » et le tout première personne.
- **Le spectateur voit ce que le narrateur ne voit pas** : le monstre est derrière lui, sur le toit, à la vitre, pendant qu'il parle d'autre chose.
- **Les nuits sont comptées** par des traits à la craie, comme dans Five Nights at Freddy's (`traits_nuits`). À chaque nuit, il est plus près.
- **Le monstre en entier et de près seulement à la fin.** Avant : loin, dans le noir, coupé par un mur, une main, un reflet.
- **Voix** : le moteur met tout seul « Crier », comme pour « Et si… » (demande du créateur, 24 déc. 2026) : le narrateur panique et CRIE du début à la fin, `[shouting, scared]` devant chaque phrase.
- **Trame** (6 à 8 phrases) : 1. l'aveu du narrateur (« Mon fils m'avait prévenu »). 2 à 4. les nuits, il se rapproche. 5. le détail que le narrateur comprend mal. 6. la phrase qui retourne tout, avec le monstre derrière lui. Puis le choix.
- **JSON** : `"zero_blanc": true`, jamais `"respire"` ni `"pause"`. Modèle : `episodes_legende/exemple_nuits.json` et `dessins/max_nuits_pale.py`, à lire en entier. Ne recopie pas son histoire.

### Le monstre 3D
- **Prêts à l'emploi** : `python -c "import m3d; print(m3d.prets())"`, puis regarde `monstre3d/rendus/<nom>/planche.jpg`. `pere_noel` (Noël), `pale` (corps blanc, yeux vides : The Rake, SCP-096, voleur de visage), `demon` (cornes, yeux de braise : Krampus, diable), `dame` (longs cheveux noirs : Samara, La Llorona, Dame blanche, Kayako).
- **Plans** (15 images par seconde) : `debout` (12, au loin, en boucle), `vitre` (26, collé au verre, une main à plat), `derriere` (44, il sort du noir et ses mains descendent), `gros` (30, le visage, le sourire s'ouvre trop grand), `charge` (22, à quatre pattes, il fonce).
- **Dans un dessin** : `import m3d ; s = m3d.image("pale", "vitre", e * 15, 1330, (.6, .65, .8)) ; m3d.coller(img, s, x, bas)`. Le 5e réglage est la teinte de la nuit : plus il est loin, plus il est sombre et bleu. Pose ensuite par-dessus ce qui est devant lui (cadre, neige, épaule du narrateur). Il y a toujours une ombre à ses pieds.
- **Nouveau monstre** : écris `monstre3d/fiches/<nom>.json` (réglages et valeurs de départ dans `monstre3d/fiche.py`, exemples dans `fiches/`), pousse sur main. Le workflow `monstre3d.yml` calcule les images et les range dans `rendus/<nom>/` (environ 20 min). Attends sa fin, `git pull`, et REGARDE `planche.jpg` avant de dessiner. S'il est raté, corrige la fiche, supprime `rendus/<nom>/`, repousse. Un nouveau monstre au plus par épisode ; si le calcul échoue deux fois, prends un monstre prêt et adapte l'histoire.
- Yeux : noirs et vides ou petits points lumineux. Les yeux blancs font dessin animé (déjà refusé).

## 4. Contrôle avant de pousser (les deux formats)
1. Lis le script seul, sans les images : on comprend tout, une seule idée, aucune phrase inutile.
2. `apercu.py` sur tous les plans, puis REGARDE les planches : première image forte, monstre jamais coupé par le bord, mains attachées aux bras, texte entier.
3. Dans le journal du workflow : `RYTHME` sous 3,4, et chaque ligne `voix FR … clarté` et `voix DE … clarté` au-dessus de 0.80, sinon reformule la phrase.
4. Textes des cartes A / B : 10 lettres au maximum (« NE PLUS BOUGER » dépassait).
5. Bruitages : 3 à 6 par phrase, aucun trou. Nouveaux sons : `clochettes`, `croque`, `toctoc`, `telephone`.
