# Guide du joueur et du développeur

Tout ce qui était dans le README avant sa refonte du 01/12/2026 : le mode entraînement, les contrôles en détail, la carte du projet, le développement, le pack de sons et l'apparence des persos. Le [README](../README.md) garde la vitrine.

## Mode entraînement

<div align="center">
<img src="media/training.png" alt="Frise des frames, données de frames et compteur de combo" width="92%">

<img src="media/frames.svg" alt="Démarrage, frames actives, récupération et avantage sur garde" width="100%">
</div>

Le mannequin **répète une action de son propre kit** avec le délai de ton choix, compté dès
qu'il redevient libre — **délai 0 = riposte à la frame près**, de quoi vérifier si un coup est
vraiment sûr. Il peut aussi rejouer une suite que tu lui enregistres.

| Touche | Effet |
| --- | --- |
| **F6** | vitesse 100 % → 50 % → 25 % |
| **F7** | gèle le monde |
| **F8** | avance d'exactement **une image** |
| **F3** | affiche les zones de frappe |

La **frise des frames** : **jaune** = démarrage, **rouge** = actif, **bleu** = récupération,
**violet** = dégâts subis, **gris** = blocage, **vert** = garde, **blanc** = tout est figé. À
droite, l'avantage **mesuré** du dernier échange (`J1 TOUCHÉ +6`). La pause règle aussi la
**durée du temps arrêté** (de 25 % à 200 %), pour travailler un combo dans ZA WARUDO.

---

## Contrôles

Les touches sont liées à leur **position** sur le clavier : ZQSD en AZERTY correspond à WASD en
QWERTY, et le jeu **affiche le nom imprimé sur ta touche**. Une DualShock 4 affiche CROIX et
CARRÉ là où une manette Xbox affiche A et X.

| Action | J1 clavier | Manette | Partagé J1 | Partagé J2 |
| --- | --- | --- | --- | --- |
| Déplacement | ZQSD | Stick gauche | ZQSD | Flèches |
| Légère / Lourde / Spéciale | J K L | X Y B | F G H | 4 5 6 |
| Stand on/off | I | RB | R | 8 |
| Dash / esquive | Espace | A | V | 0 |
| Garde (Flash Cancel en attaque) | Maj gauche | LB | C | 1 |
| Heart Heat (direction + touche : GHA) | O | RT | T | 9 |
| Pose (près d'un objet : le prend, le lance) | P | Select | Y | 7 |
| Power Up : **éveil** | U | LT | B | 3 |

<details>
<summary><b>Détection du clavier et de la manette, vibration, barre lumineuse</b></summary>

Le jeu lit le constructeur dans l'identifiant SDL de la manette. Deux réglages dans Options si
la détection se trompe : **Clavier** (`AUTO`, `AZERTY`, `QWERTY`) et **Manette** (`AUTO`,
`XBOX`, `PLAYSTATION`). Ça ne change **que les noms affichés**.

Les coups se sentent dans les mains : celui qui encaisse prend le poids du coup (moteur lourd),
celui qui le place en sent le claquement (moteur léger, plus court). Guard Break, mur, K.O.,
gel, contre, arrêt du temps et ultimes ont chacun leur vibration. Sur une DualShock 4 ou une
DualSense, la barre lumineuse prend la couleur du perso. Réglage **Vibration** dans Options.

Les autres réglages d'Options : **Caméra dynamique** (la caméra cadre, zoome et suit ; « non »
garde toute l'arène à l'écran) et **Musique de combat** (les thèmes d'ASBR des deux persos à
tour de rôle, ceux de l'anime, ou la musique de l'arène ; les thèmes viennent du
[pack de sons](#tes-propres-sons--le-pack-de-sons)).

Pour changer les touches : `controls.json` dans `%APPDATA%\JoJoArena\`. Supprime-le pour
revenir aux réglages par défaut.

</details>

---

### La carte du projet

<div align="center">
<img src="media/carte.svg" alt="Carte du projet JoJo Arena" width="84%">
</div>

<sub>Pour un profil GitHub ou un README d'organisation : `python tools/make_readme_art.py carte`.</sub>

---

## Développement

Il faut **Python 3.12** ou plus récent, et `pygame-ce`. Rien d'autre : les sprites, les
sons, les icônes et même l'animation de ce README sont générés par le code du dépôt.

| Fichier | Contenu |
| --- | --- |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | par où commencer pour contribuer |
| [docs/GDD.md](GDD.md) | le game design, qui fait foi |
| [docs/ROADMAP.md](ROADMAP.md) | ce qui est fait, en cours et à venir |
| [docs/ARCHITECTURE.md](ARCHITECTURE.md) | l'organisation du code |
| [docs/KITS.md](KITS.md) | tous les champs d'un kit de perso |
| [docs/INFRA.md](INFRA.md) | tests, CI, Docker, crochets git, Releases |
| [docs/AGENTS.md](AGENTS.md) | comment le travail se découpe entre agents |
| [CHANGELOG.md](../CHANGELOG.md) | ce que chaque version apporte |

<details>
<summary><b>Installer, lancer, tester, construire le .exe</b></summary>

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### Raccourcis avec make

Le `Makefile` regroupe les commandes courantes ; `make` tout seul affiche la liste. Il crée `.venv` et installe tout au premier usage.

| Commande | Effet |
| --- | --- |
| `make run` | lance le jeu (écran titre) |
| `make training P1=dio_p3 P2=kakyoin` | va droit à l'entraînement |
| `make fight`, `make versus`, `make demo` | combat direct, écran VS, ou ordinateur contre ordinateur |
| `make check` | lint puis tests, comme la CI : à lancer avant un commit |
| `make hooks` | une fois : lint et tests rapides automatiques avant chaque commit |
| `make test-fast` | les tests sans ceux qui lancent le jeu entier |
| `make screens` | capture tous les écrans dans `screenshots/tour/` |
| `make sprites`, `make exe`, `make clean` | planches de sprites, `.exe`, nettoyage |
| `make clip` | réenregistre les quatre animations du README dans `docs/media/` |
| `python tools/audit_kits.py` | ce qui se répète d'un perso à l'autre, les ultimes qui ne montrent rien |

Sous Windows il faut un GNU make : `winget install ezwinports.make` ou `choco install make` (ou `mingw32-make`). Les commandes marchent pareil dans PowerShell, cmd ou Git Bash.

### Lancer le jeu

```powershell
.\.venv\Scripts\python.exe -m jojo_arena
```

Options utiles :

| Commande | Effet |
| --- | --- |
| `--demo` | combat joué par l'ordinateur des deux côtés |
| `--scene fight --rounds 1` | va droit au combat, en 1 round gagnant |
| `--scene training --p1 dio_p3 --p2 kakyoin` | va droit à l'entraînement avec ces persos |
| `--scene menu`, `select`, `setup`, `options`, `glossary` | ouvre directement un écran (`--mode training` pour la sélection de l'entraînement) |
| `--p1 jotaro_p3 --p2 mannequin_red` | choisit les persos (avec `--scene fight`, `training`, `setup` ou `--demo`) |
| `--fullscreen` | démarre en plein écran |
| `--lang en` | textes en anglais (`fr` ou `en` ; sinon la langue choisie dans Options) |
| `--frames 300 --screenshot capture.png` | joue 300 images puis enregistre l'image 480 × 270 (tests rapides) |

> Si Python vient du Microsoft Store, Windows range `controls.json` dans `%LOCALAPPDATA%\Packages\PythonSoftwareFoundation.Python.3.xx_...\LocalCache\Roaming\JoJoArena\` quand le jeu tourne depuis les sources. Le `.exe`, lui, utilise bien `%APPDATA%\JoJoArena\`.

### Tests et lint

```powershell
.\.venv\Scripts\pytest.exe
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

GitHub Actions les lance aussi à chaque push (`.github/workflows/ci.yml`).

Les tests couvrent la logique de combat, les menus (parcours au clavier simulé), et lancent chaque écran du jeu dans une fenêtre cachée. Pour voir tous les écrans d'un coup après une modification :

```powershell
.\.venv\Scripts\python.exe tools\screenshot_tour.py
```

Les captures arrivent dans `screenshots/tour/` (ignoré par git).

### Construire le .exe en local

```powershell
.\.venv\Scripts\python.exe tools\build_exe.py
```

Résultat : `dist\JoJoArena.exe`, un seul fichier qui embarque toutes les données.

### Publier une Release

Les pull requests vont sur `develop` ; **un merge dans `main` est une release**. Depuis `develop` à jour :

```powershell
make release-pr VERSION=0.2.0
```

La commande écrit la version (`pyproject.toml` et `jojo_arena/__init__.py`), transforme la section « Non publié » du CHANGELOG en `## 0.2.0 - <date>`, pousse `develop` et ouvre la pull request vers `main`. Au merge, GitHub Actions (`.github/workflows/release.yml`) lance les tests sous Linux et Windows, construit le `.exe`, vérifie qu'il démarre, puis crée le tag `v0.2.0` et la Release avec le `.exe` en pièce jointe.

</details>

<details>
<summary><b>L'organisation du code</b></summary>

```text
jojo_arena/
  engine/       moteur générique (boucle, rendu, entrées, géométrie, sprites, police) : zéro référence à JoJo
  combat/       règles génériques (combattant, garde, dash, clash, jauges, rounds) + rules.toml
  characters/   roster.toml, une fiche de jeu par perso, et looks/ (apparence des persos)
  stages/       arènes : données (.toml) et rendu
  ui/           écrans, HUD, menus
  assets/       sprites (et plus tard sons, portraits)
tools/          générateur de sprites (spritegen, make_sprites.py), build du .exe
tests/          pytest
```

Toutes les valeurs d'équilibrage sont dans des fichiers TOML commentés : `combat/rules.toml` (règles globales) et `characters/*.toml` (attaques de chaque perso).

</details>

## Tes propres sons : le pack de sons

Le jeu **synthétise** tous ses sons et sa musique, et n'embarque aucun enregistrement.
Si tu as tes propres fichiers (voix, bruitages, musiques), il les joue à la place : dépose-les
dans un dossier `sound_pack/` à côté de tes réglages (le chemin est affiché au lancement,
ligne `Controls file`).

| Dossier | Ce qu'il remplace |
| --- | --- |
| `sfx/<nom>.ogg` | un bruitage du jeu : `time_stop`, `time_resume`, `hamon`, `clash`, `ko`… |
| `music/<piste>.ogg` | une musique : `menu`, ou le nom d'une arène (`cairo_night`, `swiss_castle`…) |
| `music/theme_<perso>.ogg` | le thème d'un perso dans All-Star Battle R (sinon Eyes of Heaven) : `theme_jotaro_p3`… |
| `music/anime_<perso>.ogg` | le thème d'un perso dans l'anime : `anime_dio_p3`… |
| `music/tbc.ogg` | sous l'image figée « To Be Continued » de fin de combat |
| `voices/<perso>/<emplacement>.ogg` | ce que dit un perso : le cri d'un coup (`stand.heavy`), ses ultimes (`hha`, `gha`), sa réplique pour un adversaire (`intro.dio_p3`, `victory.dio_p3`), `pose`, `win`, `ko` |

```
python tools/sound_pack.py manifest   # écrit MANIFEST.md dans le pack : chaque fichier attendu
python tools/sound_pack.py check      # ce que le pack contient, ce qui manque
python tools/sound_pack.py cut        # coupe les fichiers de sound_pack/inbox/ (il faut ffmpeg)
```

`cut` lit `inbox/cuts.toml` : pour chaque fichier, l'emplacement visé, le début et la fin
en secondes. Il coupe, met au bon niveau et range sous le bon nom. Un fichier absent n'est
jamais une erreur : le jeu garde son propre son.

Le pack reste **chez toi** : il ne fait partie ni du dépôt ni du `.exe`, et un test vérifie
qu'aucun fichier son n'entre dans le jeu.

**Les droits et les sources.** Les fichiers de ton pack appartiennent à leurs ayants droit
(les éditeurs des jeux, les studios de l'anime, les musiciens). Dis d'où ils viennent dans
`credits.toml`, à la racine du pack : l'écran **Crédits** du jeu l'affiche. Un groupe de
fichiers par entrée :

```toml
[[sources]]
what = "Les voix des persos"            # et what_en
source = "All-Star Battle R, ma copie"  # et source_en : d'où viennent les fichiers
rights = "Bandai Namco, CyberConnect2"  # et rights_en : à qui ils appartiennent
```

## Créer ou modifier l'apparence d'un perso

Les sprites sont **générés à partir d'une fiche de données**, sans dessin à la main.

<details>
<summary><b>Toutes les options d'une fiche d'apparence</b></summary>

Les sprites des persos sont **générés à partir d'une fiche de données**, sans dessin à la main. La fiche se trouve dans `jojo_arena/characters/looks/<id>.toml` (voir `jotaro_p3.toml` et `kakyoin.toml`). Elle contient :

- `[build]` : la morphologie, en pixels : taille de la tête (`head_r`), longueur du torse, des jambes et des bras, largeur des épaules, épaisseur des membres… C'est ce qui donne à chaque perso sa silhouette (Jotaro grand et carré, Kakyoin élancé).
- `[palette]` : les couleurs du perso. Une seule couleur suffit, les ombres et les reflets sont calculés.
- `[body]` : la couleur de chaque partie du corps (tête, torse, bras = manches, jambes = pantalon…).
- `[face]` : couleur des yeux, style (`dot`, `tall`, `wide` avec paupière), sourcils, bouche, nez de profil.
- `[[parts]]` : les pièces de costume :
  - `hair` : styles `short`, `long`, `tower`, `spiky`, `swept`, `crest` (crête de casque) ; mèches sur la nuque ; mèche `curl` ondulée ou frange `fringe` ;
  - `cap` : hauteur, bandeau, un ou deux insignes, mèches effilochées sous la casquette ;
  - `headband` : avec une pierre au milieu en option ;
  - `mask` : un visage d'une autre couleur que la tête (casque, visière) ;
  - `coat` : longueur, ouvert ou fermé, évasement, col, épingles de col, boutons, doublure, boutons de manche ;
  - `belt` : une ou deux, rivets, boucle ;
  - `chain` : longueur ;
  - `emblem` : cœur, rond ou losange, sur la poitrine ou les genoux ;
  - `earring` : simple ou en cerise ;
  - `scarf`, `pauldrons` (épaulettes), `gloves` (longs gants, clous, annelés), `loincloth` (pagne) ;
  - `top` (haut ajusté, épaules nues, une bretelle), `boots` (bottes, bouts pointus, annelées) ;
  - `helmet` (casque à pointe en V, tuyau entre les oreilles), `tanks` (bouteilles dans le dos), `cheek_guards` (protections de joues) ;
  - `body_lines` (lignes ondulées sur le corps), `veins` (veines), `tendrils` (filaments qui se déroulent des jambes) ;
  - `sword` : une lame tenue en main, avec garde simple ou en panier.

  `emblem` se place aussi sur les coudes, la ceinture ou sous le menton ; `headband` peut porter une pierre en cœur ; `earring` existe en cœur brisé ; `belt` peut avoir des poches.

Les Stands se font de la même façon (`star_platinum.toml`, `hierophant_green.toml`, `the_world.toml`, `silver_chariot.toml`). Dans `roster.toml`, la clé `stand_sprite` d'un perso indique la planche de son Stand : en combat, quand on appuie sur la touche Stand, il apparaît derrière son manieur et passe devant lui pour frapper.

Un perso qui appelle **plusieurs** compagnons (Speedwagon et sa bande d'Ogre Street) utilise `stand_sprites` à la place : une planche par posture, `stand_sprites = { tattoo = "tattoo/tattoo", amato = "amato/amato" }`. La touche Stand fait défiler les postures (`style = { type = "stance_cycle", ... }`), et c'est le compagnon de la posture en cours qui apparaît.

**Un costume** est une fiche qui part d'une autre et ne redit que ce qui change : `base = "jonathan"` en tête de `jonathan_shirtless.toml`, puis seulement sa `[palette]`, son `[body]` et ses `[[parts]]` (une liste de pièces remplace celle de la base ; les animations et les poses sont toujours celles de la base). Elle porte un bloc `[costume]` (`label`, `label_en`, `source`) et a sa propre planche. Dans `roster.toml` : `costumes = { shirtless = "jonathan_shirtless/jonathan_shirtless" }`.

**Une couleur** est une table `[colors.<id>]` dans une fiche (de base, de costume ou de Stand) : `label`, `label_en`, `source`, et `[colors.<id>.palette]` avec les seules matières qui changent. La première couleur n'a pas de palette : c'est la fiche telle quelle. `stand = "<id>"` nomme la couleur du Stand qui va avec. Le jeu repeint la planche au chargement : une couleur ne coûte aucune image. Le générateur refuse une fiche où une matière à repeindre partage un ton avec une autre (il ne saurait plus les distinguer) et nomme les deux.

Costumes et couleurs ont toujours une **source** : les teintes d'All-Star Battle R et d'Eyes of Heaven, dont JoJo Wiki donne l'origine (une couverture, une carte, l'anime). Une couleur inventée n'est permise que s'il n'en existe pas, et sa source le dit.

Après une modification, régénère la planche :

```powershell
.\.venv\Scripts\python.exe tools\make_sprites.py jotaro_p3
```

Le script écrit la planche du jeu dans `jojo_arena/assets/sprites/<id>/`, et des aperçus agrandis dans `build/sprite_previews/` : `<id>.png` pour les 3 vues, `<id>_sheet.png` pour toutes les animations. Pour qu'un nouveau perso apparaisse dans le jeu, ajoute-le aussi dans `jojo_arena/characters/roster.toml`. Un test vérifie que les planches sont à jour par rapport à leur fiche.

### Format d'une planche

Une planche est un PNG en cases carrées (64 × 64 pour les persos générés) accompagné d'un TOML du même nom, qui donne aussi la taille des cases, le point des pieds, et les hauteurs de la poitrine et du haut de la tête (pour placer les effets). Le TOML liste les animations (`idle`, `walk`, `light`, `heavy`, `special`, `dash`, `guard`, `hurt`, `ko`, `pose`). Chaque animation occupe 3 lignes de la planche : vue de face (`down`), de dos (`up`) et de profil vers la droite (`right`). La gauche est le miroir de la droite.

- Une planche dessinée à la main peut remplacer une planche générée, sans changer le code : il suffit de garder les mêmes noms de fichiers.
- Si une planche manque, le jeu affiche une forme simple de la couleur du perso.

</details>

