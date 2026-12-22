# Roadmap

Ce qui est fait, ce qui est en cours et ce qui vient ensuite. Le détail du game design est dans [GDD.md](GDD.md) ; ce fichier dit **dans quel ordre** on le construit. On coche au fur et à mesure.

## Où on en est (05/12/2026)

Plan décidé le 14/11/2026 avec le propriétaire. Les étapes 0 à 4 sont faites, et le plan
du 02/12/2026 (livrer, le son, la revue des parties 1 et 2, les restes de la partie 3),
validé par le propriétaire, aussi, sauf ce qui attend ses fichiers ou ses choix : les
thèmes d'ASBR et de l'anime, les intros de N'Doul, les bruitages CC0 et les tenues du
manga. La revue des parties 1 et 2 : les sources de 18 kits (02/12) et une passe
d'équilibrage du roster entier (03/12, voir le journal du GDD).

0. [x] **Ménage git** : `develop` créée ; PR #2 à #5 (événements d'arène, St. Moritz, Air
   Supplena, Santana refait) et #7 (Avdol) fusionnées. Le feu d'Avdol passe sur
   l'altération `burn` commune.
1. [x] **CI** (PR #8) : les PR vont sur `develop`, un merge dans `main` publie la Release
   (`make release-pr VERSION=x.y.z`). Les PR tournent sur le runner du serveur maison
   (`maison-jojo-runner`, 3 CPU, 3 Go), le `.exe` sur Windows chez GitHub. Voir
   [INFRA.md](INFRA.md).
2. [x] **Poses** (PR #9) : 3 poses seules par perso, 3 avec le Stand pour ses manieurs,
   choisies à l'écran de sélection ; coudes et genoux dans le générateur ; les planches
   chargées une seule fois. Design : `docs/superpowers/specs/2026-11-15-poses-design.md`.
3. [x] **Costumes et couleurs** (16/11/2026) : comme ASBR et EoH, un perso a plusieurs
   costumes et plusieurs couleurs par costume, choisis à l'écran de sélection avec les
   poses ; en match miroir, le second prend une autre couleur. Design :
   `docs/superpowers/specs/2026-11-15-costumes-couleurs-design.md`.
   - [x] Les couleurs de toute la partie 3 et des parties 1 et 2 (17/11/2026), toutes
     sourcées (teintes d'ASBR ; « Color Schemes » de JoJo Wiki pour ceux qui ne sont dans
     aucun jeu).
   - [x] Les costumes spéciaux d'Eyes of Heaven (01/12/2026), puis Polnareff possédé
     (02/12/2026) : 32 costumes, 20 persos en ont au moins un.
   - [ ] Les tenues du manga qui ne sont dans aucun jeu : Bruford, Tarkus, Straizo, Santana,
     Vanilla Ice, Hol Horse, Mariah et Pet Shop n'ont aucun costume dans ASBR ni EoH.
4. [x] **Partie 3** (détail dans [PARTIE3.md](PARTIE3.md)) : les 13 persos jouables
   (Joseph âgé le 15/11, Vanilla Ice, Hol Horse, Mariah, N'Doul, Anubis, Iggy et Pet Shop
   le 17/11), les éveils de Jotaro et DIO (01/12), et les arènes : le manoir de DIO, le
   pont et les toits du Caire, le rêve de Death 13 (17/11), le désert (02/12, Geb dans le
   point d'eau), l'horloge qui s'effondre et les Situation Finishes d'ASBR avec « To Be
   Continued » (02/12).
5. [ ] **Sons** : jamais de voix, de musique ou de son extrait des jeux ou de l'anime dans le
   dépôt ; tout vit dans le pack **local** du joueur.
   - [x] **Le pack de sons** (15/11/2026) : le jeu lit `sound_pack/` à côté des réglages du
     joueur (bruitages, musiques, voix), `tools/sound_pack.py` dit quoi y mettre, vérifie et
     coupe.
   - [x] **Rempli depuis les jeux du propriétaire** (01/12/2026) : les voix et les bruitages
     d'All-Star Battle R (sa copie Steam), N'Doul et les attaques à deux d'Eyes of Heaven.
   - [x] **La musique suit les persos** (02/12/2026) : le thème de chacun (ASBR d'abord,
     Eyes of Heaven sinon), celui de l'anime, et une musique sous « To Be Continued ».
   - [ ] Les thèmes d'ASBR à identifier (le jeu ne les nomme pas), ceux de l'anime et
     Roundabout (fichiers du propriétaire), les intros de N'Doul par adversaire, les voix
     des cartes d'EoH ; des bruitages CC0 par défaut, dans le dépôt, avec leurs crédits.
6. [x] **Optimisation mesurée** (03/12/2026) : sur les arènes les plus chargées, un pas de
   simulation coûte 0,1 ms en moyenne (0,4 ms au pire), une image dessinée 1 ms (3 ms au
   pire) et l'agrandissement ×4 vers une fenêtre 1080p 0,8 ms, pour 16,7 ms par image :
   rien à optimiser. `tests/test_budget.py` garde dix fois cette marge. La mémoire, elle, a
   été réduite le 02/12 (menus de 800 à 85 Mo, pack de sons lu depuis le disque).

Questions ouvertes : le feu commun doit-il s'éteindre au dash ou ne jamais tuer, comme
celui qu'Avdol avait à l'origine ? Une commande `/jojo` pour Yasuho et l'annonce des
Releases sur Discord (dépôt `maison`) ? La première Release : `make release-pr
VERSION=0.2.0` (la section 0.1.0 du CHANGELOG existe déjà).

Remarques mineures laissées de côté : celles de la relecture de la CI (`release-pr` à
reprendre après un échec, espacement du CHANGELOG, concurrence des releases...) et de
celle des poses (pose en duo pendant un portage, aides en bas d'écran pendant l'étape de
pose, coutures et revers sur un membre plié, `Limb.end_direction` inutilisé, deux tests
manquants).

## Fait

- [x] **Vague 0, le moteur** : boucle à 60 Hz déterministe, arène du Caire, garde, esquive, Heart Heat, clash, rounds, mort subite.
- [x] **Vague 1, les kits** : Jotaro, DIO, Kakyoin et Polnareff, avec Stand visible et touchable, et le temps arrêté (avec la règle des deux time stoppers).
- [x] **Apparences générées** depuis les fiches `characters/looks/`.
- [x] **Menus** : écran titre, menu principal (modes « Bientôt »), sélection des persos, écran VS, pause, options, liste des coups.
- [x] **Entraînement** : mannequin immobile, en garde ou joué par J2 ; vie et jauge infinies ; compteur de combo.
- [x] Couteaux, émeraudes et lame dessinés en vrai ; Star Finger qui s'allonge jusqu'à mi-distance.
- [x] Entraînement : affichage des touches en direct, zones de frappe avec F3.
- [x] The World et Silver Chariot redessinés d'après des références.
- [x] Duel de rafales : écran de face-à-face aux couleurs des persos, 5 s à marteler.
- [x] Onomatopées façon JoJo (ゴゴゴ, ドン, バーン…), cris des persos (ORA, MUDA, ZA WARUDO…), éclairs, ondes de choc, poussière.
- [x] Outillage : Makefile, hook avant commit, CI (lint, tests, combats aléatoires, captures de tous les écrans), `.exe` de test à chaque push sur `main`, Release sur tag.

## En cours : sensations et identité des persos (retours du 15/10/2026)

Chaque perso doit avoir un ressenti unique, et chaque coup qui touche doit être satisfaisant.

1. [x] **Rafales spectaculaires** : nuée de poings, le Stand avance en poussant, dernier coup qui projette. Rafale contre rafale : duel à marteler (QTE) mis en scène.
2. [x] **Poses iconiques** propres à chaque perso, avec les ゴゴゴゴ.
3. [x] **Nouvelles mécaniques de coups**, réutilisables par tous les kits :
   - enchaînements (léger, léger, léger donnent trois coups différents) ;
   - contre ;
   - bond sur l'adversaire ;
   - coups blindés ;
   - casse-garde ;
   - coups qui attirent ;
   - Stand qui surgit le temps d'un coup.
4. [x] **Nouveaux kits** pour les quatre persos (détail dans les décisions du GDD).
5. [x] **Visée libre** (souris pour le clavier, stick droit pour la manette) : le **grappin** de Kakyoin vise un point choisi au curseur.
6. [x] **Mode contrôle de Hierophant Green**, comme dans le GDD :
   - piloter HG loin de Kakyoin ;
   - fouet, Emerald Splash et fils depuis HG ;
   - possession de l'adversaire pendant 1,5 s ;
   - retour immédiat de HG, et Kakyoin sonné, s'il est touché.
7. [x] **Objets de l'arène** : ramasser (touche Pose près d'un objet) et lancer une caisse ou une jarre ; elle réapparaît à sa place plus tard.
8. [x] **Ultimes (GHA) en cinématique**, avec caméra (zoom, travelling, tremblement). L'ultime commence par un coup : s'il touche, la cinématique se lance et les dégâts tombent à la fin ; s'il rate, temps de récupération.
   - **DIO, Road Roller** : il frappe et le temps s'arrête. Il part hors champ, revient par les airs avec le rouleau compresseur et écrase l'adversaire. Il martèle le rouleau de MUDA, puis le temps reprend et tout explose.
   - **Kakyoin, Emerald Splash 20 mètres** : courte cinématique où HG parcourt l'arène en posant ses fils. Les tentacules couvrent ensuite toute l'arène comme une toile d'araignée : la toucher déclenche des Emerald Splash automatiques, pendant que Kakyoin continue de se battre.
   - **Jotaro** : temps arrêté, ORA en gros plan, et le temps reprend sur l'impact.
   - **Polnareff** : les clones d'Armor Off frappent de tous les côtés.
9. [x] **Équilibrage, premier passage** :
   - baisse des dégâts sur les longs combos ;
   - dégâts réduits pendant le temps arrêté ;
   - saisie de DIO moins abusive.

## Prochaines idées pour la base

- [x] **Relecture de combat** : les entrées sont enregistrées (en quittant, ou F9) et `--replay` rejoue exactement le même combat. Un menu Replays les liste depuis le 22/12/2026.
- [x] **Épreuves d'entraînement** (22/12/2026) : les enchaînements de chaque perso à réussir, tirés de son kit et vérifiés par le jeu.
- [x] **Données de frames en entraînement** : démarrage, actif, récupération et avantage du dernier coup.
- [x] **Animations par images-clés dans les fiches** : `[anims.<nom>]` pose par pose, avec images intermédiaires (voir CONTRIBUTING). Premiers coups : Yare yare daze, couteaux de DIO, Emerald Splash.
- [x] **Bot d'équilibrage** : `make balance` fait combattre les bots sur chaque duel et donne les taux de victoire.
  Depuis le 22/12/2026 il joue l'arrêt du temps, les contres, les éveils et le Stand envoyé au loin ; il tient encore mal la
  distance, donc il sous-évalue les zoneurs.

## En cours : tout JoJo, pas seulement la partie 3 (retours du 16/10/2026)

- [x] **Persos de la partie 3 redessinés** d'après l'anime : crinière et épaulières de Star Platinum, Hierophant vert et blanc, cheveux dressés de DIO, ceintures de Jotaro.
- [x] **Français et anglais** : langue dans Options (gardée dans `settings.json`), `--lang en`, traductions des coups dans les kits.
- [x] **Écrans pour tout JoJo** : fond des menus aux couleurs des 9 parties (trame manga, ゴゴゴ), écran titre partie par partie avec les 9 emblèmes, sélection des persos en onglets par partie, emblème de la partie sur chaque case (masque de pierre, Super Aja, plaque de Jotaro...).
- [x] **Glossaire** : termes du lore (masque de pierre, onde, Hommes du Pilier, Super Aja, Stand, tarot, temps arrêté, flèche, Requiem, rotation, Rokakaka), personnages et Stands de la partie 3 (description, famille, origine du nom, statistiques), par partie, avec icônes en pixel art. À compléter avec chaque nouveau perso.
- [x] **L'aube décide du round** : les rais de soleil s'allongent des fenêtres jusqu'au mur du fond, et la brûlure des morts-vivants s'accélère tant qu'ils restent dedans.
- [x] **Bande d'Ogre Street** : Speedwagon appelle Tattoo (couteaux) puis Amato (kempo), chacun avec son moveset (style `stance_cycle`, réutilisable pour les Modes des Hommes du Pilier).
- [x] **Partie 1** : styles Hamon et vampire faits (jauges, respiration, sang, cicatrisation, gel vaporisant, soleil). Jonathan, Zeppeli, Dio Brando (yeux laser, Absorption), Bruford et Tarkus (zombies, anneau de chaînes) et Speedwagon (chapeau boomerang) jouables, avec le manoir Joestar en flammes et son aube.

- [x] **Partie 2, première vague** : Joseph jeune (clackers boomerang, grenades, fils de Hamon, « Ta prochaine réplique sera... », la fuite, Tommy gun, plan caché), Caesar (Bubble Launcher, Bubble Cutter, Bubble Lens, Bubble Barrier), Lisa Lisa (écharpe fouet et lance, Snake Muffler qui renvoie les projectiles, saut acrobatique, piège de l'écharpe en cinématique) et Straizo (vampire tireur d'élite, posture de visée, rafale d'yeux en cinématique).
- [x] **Partie 2, deuxième vague** : Wamuu (vent), Esidisi (flamme), Kars (lumière), Santana (sans Mode) et Stroheim (cyborg et lampes à ultraviolets), chacun avec son ultime en cinématique. **Le château suisse est fait** : dalles froides, neige qui entre par les fenêtres en ogive, braseros, piliers sculptés (les visages de ceux qui dormaient dedans), et l'aube des Alpes qui remplit 77 % du hall — un mort-vivant y court après l'ombre, puis il n'en a plus. Détail préparé ci-dessous.

### Hommes du Pilier : ce qui est prêt à construire

Un **nouveau style réutilisable**, `pillar_man` (composant dans `combat/styles.py`, comme `hamon` et `vampire`), plutôt qu'un cas particulier par perso :

- nature `pillar_man` : déjà reconnue par le Hamon (dégâts doublés) et par le soleil ;
- la touche Stand passe en **Mode** (流法) : une jauge qui se vide, des coups transformés ;
- chacun a le sien, ce qui donne quatre persos très différents avec un seul composant.

| Perso | Mode | Coups | Ultime |
| --- | --- | --- | --- |
| **Wamuu** | Mode du Vent | Divine Sandstorm (神砂嵐, tourbillon qui traverse), corne-canon à vent, fils anti-Hamon du casque, Wind Suit (invisible, renvoie la lumière) | **Final Mode : Atmospheric Rift** (最終流法・渾楔颯) : immense, et il s'abîme lui-même — parfait pour un ultime qui coûte de la vie |
| **Esidisi** | Mode de la Flamme | sang bouillant à 500 °C projeté par les veines, mode « Rumble » automatique sous 30 % de vie | les larmes et le sang en pluie sur toute l'arène |
| **Kars** | Mode de la Lumière | Light Blades (輝彩滑刀) des bras et des jambes, lames qui ricochent sur les murs | **Ultimate Thing** : il gagne du Hamon et une régénération — un éveil en fin de combat, pas un coup |
| **Santana** | aucun (il ne l'a pas maîtrisé) | se faufile dans le corps de l'adversaire, lames de côtes, corps qui se déforme | absorption complète |

Sources : [JoJo Wiki — Wamuu](https://jojowiki.com/Wamuu), [Kars](https://jojowiki.com/Kars), [Pillar Men](https://jojowiki.com/Pillar_Men), [ASBR Wamuu](https://jojowiki.com/ASBR/Wamuu), [ASBR Kars](https://jojowiki.com/ASBR/Kars).

Ce que ça apporte au jeu, au-delà du roster : le Hamon et le soleil **servent enfin à quelque chose contre un adversaire qui frappe fort**, et le trio Wamuu / Esidisi / Kars donne trois façons de jouer qui n'existent pas encore (lutteur d'honneur, zoneur dégueulasse, caméléon qui s'éveille).

## Ensuite

- [x] **Bruitages** synthétisés dans le code (coups, garde, clash, temps arrêté, K.O., Hamon, gel, soleil, chaînes, yeux laser, menus), volume dans Options.
- [x] **Musique** : boucles chiptune originales générées dans le code (menus, le Caire, le manoir Joestar), volume à part dans Options.
- [x] **Contre l'IA** : une IA à quatre niveaux (facile, normal, difficile, JoJo) qui garde la distance de son kit, se défend, punit et enchaîne.
- [x] **Arcade** : six combats contre l'IA, de plus en plus durs, chacun dans l'arène de l'adversaire, jusqu'à DIO ; on peut continuer après une défaite.
- [x] **Entraînement avancé** : action du mannequin choisie dans son kit avec délai réglable entre chaque répétition (0 = riposte à la frame près), enchaînement, rapprochement, garde entre deux ; enregistrer une action jouée par J2 et la rejouer en boucle ; frise des frames des deux persos avec l'avantage mesuré ; données de frames des deux côtés.
- [x] **Réglage des touches dans le jeu** : Options, « Changer les touches » (échange si la touche est déjà prise, retour aux touches par défaut).
- [x] **Vibration et barre lumineuse** de la manette, par événement de combat ; couleur du perso sur DualShock 4 / DualSense ; réglage de 0 à 10 dans Options.
- [x] **Power Up : l'éveil** — la touche sert enfin. Un kit déclare un `[awakening]` : une posture où il bascule pour de bon contre des barres de Heart Heat, avec l'option de ne plus craindre le soleil. Kars l'utilise (Super Aja, forme de vie ultime) ; Jotaro (+1 s de temps arrêté, après en avoir vécu 2 s dans celui de l'adversaire) et DIO (le sang d'un Joestar, en cinématique) depuis le 01/12/2026.
- [x] **Partie 3, deuxième vague** (17/11 au 02/12/2026) : Avdol, Joseph âgé, Iggy, Pet Shop, Vanilla Ice, Hol Horse, Mariah, N'Doul, Anubis, le manoir de DIO et le désert. Notes, sources et ordre proposé dans [PARTIE3.md](PARTIE3.md).
- [ ] **Flèche** et Chariot Requiem.
- [ ] **Vague 2** (JoJolion), **Vague 3** (Hamon), **Vague 4** (icônes) : voir les priorités du GDD.
- [ ] **Histoire**, puis **en ligne** (la simulation déterministe le prépare).

## Idées proposées le 16/10/2026

Classées par ce qu'elles apportent pour ce qu'elles coûtent.

### Rapides et qui se sentent tout de suite

- [ ] **Défis d'entraînement** : « fais 5 coups d'affilée avec Jotaro », « punis le coup de tête », « sors le Star Finger après une garde ». Le mode entraînement sait déjà tout mesurer (combo, frise, avantage) ; il ne manque qu'une liste d'objectifs en TOML et un écran de validation. C'est ce qui apprend le jeu à un joueur sans tutoriel.
- [x] **Sauver un réglage d'entraînement** : l'action du mannequin (par son nom, pas son numéro), le délai et les options sont gardés dans `settings.json` en quittant la salle.
- [x] **Vitesse d'entraînement** : F6 passe de 100 % à 50 % puis 25 %, en sautant des pas de simulation.
- [x] **Arrêt sur image et avance image par image** en entraînement : F7 gèle le monde, F8 avance d'exactement une image.

### Le jeu lui-même

- [x] **Power Up et éveil** : la touche déclenche l'éveil d'un kit qui en déclare un (`[awakening]`) — 5 s immobile et vulnérable, cinématique, nouveau moveset (Kars).
- [ ] **Partie 4** (Josuke, Crazy Diamond qui répare le décor et renvoie les projectiles) : le décor destructible existe déjà, Crazy Diamond lui donnerait un sens.
- [ ] **Deuxième arène par partie** : le château de Wamuu (piliers à casser), la grotte de Santana. Les arènes font autant pour l'identité d'une partie que les persos.
- [x] **Écran de fin de combat** : dégâts, meilleur combo, plus gros coup, ultimes et durée, par perso — comptés par `combat/stats.py` pendant le combat et affichés au-dessus du menu de revanche.

### Plus gros, mais c'est là que le jeu devient un jeu

- [ ] **Mode Histoire** partie par partie, avec les cinématiques déjà écrites et des conditions de victoire spéciales (« gagne sans être touché », « finis par un Hamon »).
- [ ] **En ligne en rollback** : la simulation est déterministe et les entrées sont déjà sérialisées pour les replays — les deux prérequis sont faits. C'est le plus gros chantier du projet, et le seul qui change ce qu'est le jeu.

## Outillage

- `make check` avant de pousser ; `make hooks` une fois pour que ça se fasse tout seul à chaque commit.
- Les pull requests vont sur `develop` : la CI y lance le lint, tous les tests (y compris les combats aléatoires) et la tournée de captures (artefact `screenshots`), sur le serveur maison. Un merge dans `main` est une release : tests Linux et Windows, `.exe`, tag et Release (voir [INFRA.md](INFRA.md)).
- Une Release se prépare avec `make release-pr VERSION=x.y.z` (voir le README).
