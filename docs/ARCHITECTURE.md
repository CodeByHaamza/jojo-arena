# Architecture

Comment le code est rangé, et par où passe une image du jeu. À lire avant de toucher au moteur ou d'ajouter un perso.

## Les dossiers

| Dossier | Rôle | Règle |
| --- | --- | --- |
| `jojo_arena/engine/` | Boucle à pas fixe, affichage, entrées (clavier, manette), géométrie, sprites, police pixel | **Aucune référence à JoJo.** Réutilisable tel quel |
| `jojo_arena/combat/` | Règles du combat : combattants, coups, garde, jauges, clash, rounds, entraînement, interactions (temps arrêté) | Aucune référence à JoJo, **pas de pygame** : la simulation se teste sans écran |
| `jojo_arena/characters/` | Un kit par perso (`<id>.toml`), leur apparence (`looks/`), le roster (`roster.toml`), les 9 parties (`parts.toml`), le glossaire (`lore/`), ce que deux persos se disent (`lines.toml`, joué par l'écran VS, l'entrée en scène et le moment du vainqueur de `ui/staging.py`) | Données ; un nouveau perso n'oblige pas à toucher au moteur |
| `jojo_arena/stages/` | Les arènes : données et dessin | |
| `jojo_arena/ui/` | Écrans (scènes), HUD, vue du combat, effets, onomatopées, sons synthétisés (`sounds.py`, `music.py`) et pack de sons du joueur (`sound_pack.py`) | Lit la simulation, ne la modifie jamais. Aucun fichier son dans le dépôt |
| `jojo_arena/assets/` | Planches de sprites générées : une par perso, par Stand et par costume. Les couleurs ne sont pas des images : elles sont écrites dans le TOML de la planche et appliquées au chargement (`engine/sprites.py`) | |
| `tools/` | Générateur de sprites, construction du `.exe`, tournée de captures | |
| `tests/` | Tests `pytest` | |

En cas de demande de retrait, on supprime `characters/`, `stages/` et `assets/`, et le moteur survit.

## Une image du jeu

1. `app.Game.run` lit les événements de pygame. Les touches et boutons vont à `engine.input.InputManager`.
2. À chaque pas logique (60 par seconde, pas fixe), la scène courante lit un `InputFrame` par joueur : direction, touches tenues, appuis depuis le pas précédent.
3. La scène de combat appelle `Rounds.step` (ou `Training.step`), qui appelle `Match.step` :
   - contrôle des combattants ;
   - temps arrêté ;
   - déplacements ;
   - coups qui sortent ;
   - projectiles et pièges ;
   - touches au corps à corps ;
   - clash ;
   - avance des états.
4. `Match.step` renvoie une liste d'`Event` (`hit`, `block`, `ko`, `time_stop`…). La simulation ne dessine rien et ne joue aucun son : elle **raconte** ce qui s'est passé.
5. La vue (`ui/fight_view.py`), le HUD et les effets réagissent à ces événements (étincelles, onomatopées, tremblement), puis dessinent l'état du match sur une surface de 480 × 270. Un ultime en cinématique (`match.cutscene`) est dessiné par `ui/cutscenes/` (un fichier par partie) ; le duel de rafales par son propre écran.
6. La caméra (`ui/fight_camera.py`, sur `engine/camera.py`) choisit le cadre : les deux combattants, un zoom sur les gros coups, un projectile suivi. `engine.display` agrandit la surface sans lissage jusqu'à la fenêtre, en appliquant ce cadre à l'échelle de la fenêtre (des pixels entiers, nets à tous les zooms) ; le HUD est dessiné à part, par-dessus, et ne bouge pas.
7. La fin d'un round passe par `Rounds` : le match retient le coup du premier K.O. (`KoBlow` : un ultime, l'arène, ou autre chose, et sa direction). Si ce round gagne le combat avec style, `Rounds.finish` dit comment il finit (la Situation Finish de l'arène, ou « To Be Continued » seul), et l'écran de combat la joue (`ui/finishes.py`). La simulation sait seulement combien de temps ça dure.

La simulation est **déterministe** : mêmes entrées, même combat. C'est ce qui permettra le mode en ligne et ce qui rend les tests fiables.

## Un combattant

`combat/fighter.py` est une machine à états :

| État | Signification |
| --- | --- |
| `IDLE`, `WALK` | Libre de ses mouvements |
| `ATTACK` | Un coup est en cours |
| `GUARD`, `BLOCKSTUN`, `GUARD_BROKEN` | Garde |
| `DASH`, `POSE`, `SWITCH` | Dash, pose, sortie ou rappel du Stand |
| `CLASH` | Duel à marteler |
| `HITSTUN`, `KO` | Touché, K.O. |

Un coup a trois phases : démarrage (`startup_f`), actif (`active_f`, il peut toucher) et récupération (`recovery_f`). Les zones de frappe et de dégâts sont des cercles au sol. Un Stand sorti a son propre cercle de dégâts, et un coup sur le Stand blesse son manieur.

Les appuis sont mémorisés quelques images (le *buffer*), pour qu'un coup appuyé un peu tôt sorte quand même.

## Ajouter un perso

1. Son apparence : `characters/looks/<id>.toml`, puis `make sprites` (voir le README).
2. Son kit : `characters/<id>.toml` (voir [KITS.md](KITS.md) pour tous les champs).
3. Son entrée dans `characters/roster.toml` : nom, kit, sprites, couleur, aura, Stand, rôle, description.
4. `make check`. Le test de la liste des coups vérifie que chaque coup a un nom ; les combats aléatoires vérifient que rien ne plante.

## Une arène

Une arène, c'est un fichier `stages/<id>.toml` (les données, qui citent leurs sources) et un
dessin `stages/<id>.py` (un `Renderer` : le sol, le cadre, les objets, les lumières). Elle
s'enregistre dans `stages/__init__.py`. Tout ce qu'elle fait est générique, dans `combat/` :

| Dans le fichier | Ce que c'est | Coupé par l'option « Événements » |
| --- | --- | --- |
| `[[props]]`, `[prop_kinds.*]` | les objets : vie, à lancer (`throwable`), qui reviennent (`respawn_s`), qui s'effondrent (`collapse` : délai, portée, rayon, dégâts) | non |
| `[sun]`, `[[sun.windows]]` | le soleil qui entre (aube ou plein jour, réglé à l'écran des arènes), une fenêtre masquée par un objet (`blind`) | non (le réglage du soleil) |
| `[[surfaces]]` | un sol qui glisse (`grip`, `slide`) ou qui ralentit (`pace`), avec `spare_style` | non |
| `[[drops]]` | ce qui tombe, tour à tour, sur un point ou sur un combattant (`on_fighter`, `not_with`) | oui |
| `[[trap_zones]]` | une zone qui frappe qui y est projeté | oui |
| `[[exits]]` | un mur qu'on traverse vers une autre arène | oui |
| `[[roamers]]` | ce qui marche dans l'arène et frappe (Death 13) | oui |
| `[[lurkers]]` | ce qui guette en un point pour un camp (`allies`) et frappe là où il entend un bruit (Geb) | oui |
| `[[weather]]` | ce que fait le ciel par moments, vu seulement, jamais simulé (la tempête de sable) | oui |
| `[finish]` | la Situation Finish : le point visé (`spot`, `cone_deg`) et la scène (`look`) | non |

## Les écrans

Chaque écran est une `Scene` (`update` à chaque pas logique, `draw` à chaque image). Elles se trouvent dans `ui/` :

```
TitleScene → MainMenuScene → CharacterSelectScene → StageSelectScene ─┬→ TrainingScene
                          ↘ OptionsScene                                └→ SetupScene (VS) → FightScene
```

Les textes à l'écran sont tous dans `ui/text.py`, en français et en anglais ; la langue courante est dans `engine/i18n.py`, et les fichiers de données donnent leurs traductions avec le suffixe `_en`.
