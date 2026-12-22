# Format Légendes / SCP ILLUSTRÉ (validé par le créateur le 20 déc. 2026 : « parfait de A à Z »)

Remplace le format pantins (legende_auto.py) pour les Shorts Légendes. Modèle : épisode `episodes_legende/exemple_illustre_scp173.json` + dessins `dessins/illus173.py`. Vidéo de référence du style : chaîne « Ton histoire du soir », SCP-3000 (617 k vues).

## Moteur
- `legende_illustre.py` : voix Fish (FISH_VOICE = « Ma voix Shop » `568ca0d64bb94a49a6355cbf61d96e62`, clone du créateur), sous-titres jaunes 1 mot au centre, lent zoom alterné par plan, coupe sèche, vignette, HUD (`hud_legende.py` : `camera`, `compteur`, `alarme`), clignement d'yeux (`"clignement": true`), musique Sigur Rós duckée, volumes voix 2.31 / vent 1.0 / pleurs 0.15 / effets 0.24 / musique 1.54, fin = CHOIX A/B (règle du créateur, 20 déc. 2026 : « les gens commentent ») : image figée, 2 cartes, décompte 3-2-1, « A OU B ? RÉPONDS EN COMMENTAIRE ».
- Écrit aussi `planche.jpg` (1 image / 3 s) : la REGARDER avant de publier.
- `"dessins": "dessins/illus<creature>.py"` : script qui écrit `img_00.png`… (1080x1920) dans le dossier passé en argument. `img_XX_1.png`, `img_XX_2.png`… = plan ANIMÉ (images enchaînées sur la durée de la phrase). Plan `"image": "NOIR"` = écran noir.
- **JAMAIS d'IA d'image** (Agnès ou autre) : tout est dessiné en code SVG (resvg), comme illus173.py.

## Script (3e personne, 1 min 10 - 1 min 20, ~23 phrases ; voir FORMAT_MAX.md)
1. Hook = une victime + une trahison, au présent : « Ce prisonnier croit qu'on l'envoie juste… En vrai… ».
2. Escalade chiffrée avec un HUD (chrono, profondeur, compteur…), monstre montré tard (~20 s).
3. Des chiffres concrets du lore ; une relance toutes les 10-15 s (« Mais le pire… », « Alors pourquoi la Fondation ne… ? »).
4. Un enregistrement / une caméra avec un twist.
5. FIN = CHOIX A/B, OBLIGATOIRE, comme les Légendes actuelles : "choix": {"texte": "[tendu] Et toi… A : … B : …", "A": ["2-3 MOTS", "img_XX.png"], "B": ["2-3 MOTS", "img_YY.png"]} (icône de carte = un des dessins de l'épisode), puis "cta" comme dans REGLES_LEGENDE.md (« Dis-moi en commentaire, A ou B… »). Le spectateur se met à la place de la victime : 2 options vraiment tentantes, sans bonne réponse évidente.
6. Émotion entre crochets devant chaque phrase, vitesse 1.0. `corrections` pour les sous-titres du nom/numéro.

## Dessins (copier la bibliothèque d'illus173.py : prisonnier avec expressions calme/inquiet/peur/fixe/rouge/pleure/degout/ferme, poses debout/genoux, cheveux, barbe, plis ; scientifique ; décors cellule/couloir/porte/bureau/labo/chambre ; balai, seau)
- Un dessin DIFFÉRENT par phrase, qui montre EXACTEMENT ce que dit la phrase.
- Le monstre du jour : le dessiner avec le même niveau de détail que SCP-173 (contours épais, textures, taches, reflets, couleurs du lore).
- Erreurs déjà faites, à ne pas refaire : personnage à genoux SANS jambes ; plan d'action immobile qu'on ne comprend pas (une attaque, un déplacement = plan ANIMÉ en 3-4 images) ; texte qui dépasse de l'écran (≤ 14 caractères par ligne en 96 px) ; monstre méconnaissable d'un plan à l'autre ; gore (interdit : on suggère avec des ombres).
- Contrôle : ouvrir chaque PNG / la planche, corriger et refaire tant qu'un plan est raté.

## Journal des demandes du créateur
- 2026-12-21 : **plus JAMAIS de créature banale.** Le monstre doit être vraiment EFFRAYANT et SPÉCIAL : un pouvoir surnaturel, une règle à respecter, quelque chose d'impossible (SCP-096 qu'on ne doit pas regarder, 173 qui bouge quand on cligne, 106 qui traverse les murs, 682 indestructible, 939 qui imite les voix, Siren Head…). Erreur faite : « La Bête du Gévaudan », un loup juste un peu plus gros que la normale, rien de spécial. Test avant de choisir : « qu'est-ce qu'il fait d'IMPOSSIBLE ? » Sans réponse claire, on prend un autre monstre. Les SCP connus restent la priorité ; légendes et monstres de films seulement s'ils passent ce test.
- 2026-12-21 : **version ALLEMANDE** (demandée par le créateur, sans publication : vidéo envoyée en direct). Champ épisode `"langue": "de"` -> transcription Whisper en allemand + textes des dessins traduits (`LANGUE` lu par le script de dessins) ; `"choix_titre"`, `"choix_ecran"`, `"cta_ecran"` pour les écrans de fin ; sous-titres réduits automatiquement si un mot dépasse 1000 px (mots allemands longs). Exemple : `episodes_legende/tests/…_scp106_de.json` (`"test": true`).
- 2026-12-22 : **QUALITÉ MAX** pour toutes les vidéos. Les dessins suivent maintenant FORMAT_MAX.md (moteur max2d.py, script dessins/max_<creature>.py), qui remplace les dessins illus*.py. Histoire, sons et fin A/B inchangés.
