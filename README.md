<div align="center">

<img src="docs/media/clips/clash.png" alt="ORA contre MUDA : les rafales de Star Platinum et de The World se rencontrent, écran de duel" width="100%">

# JoJo Arena

<sub>En haut : ORA contre MUDA, deux rafales qui se rencontrent ouvrent un duel en gros plan.</sub>

**Un arena fighter 1v1 en temps réel, en pixel art vu de dessus.**<br>
28 persos des parties 1 à 3 de JoJo's Bizarre Adventure, leurs Stands, leur Hamon, leurs coups.

[**Télécharger le jeu**](../../releases/latest) · [Jouer depuis les sources](#jouer) · [Le guide](docs/GUIDE.md)

[![CI](https://github.com/CodeByHaamza/jojo-arena/actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![Tests](https://img.shields.io/badge/tests-1991-2ea24a.svg)](tests/)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776ab.svg)](https://www.python.org/)
[![pygame-ce](https://img.shields.io/badge/pygame--ce-2.5-3d63c8.svg)](https://pyga.me/)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-f0c23c.svg)](LICENSE)

<sub>Fan game gratuit et non officiel : voir les [mentions](#licence-et-mentions).</sub>

</div>

## En combat

<table>
<tr>
<td width="50%"><img src="docs/media/clips/emperor.png" alt="Hol Horse vide Emperor : les balles s'écartent, ondulent et reviennent cribler Kakyoin, la caméra les suit"></td>
<td width="50%"><img src="docs/media/clips/time_stop.png" alt="DIO arrête le temps sur le pont du Caire : le monde en négatif, les couteaux suspendus"></td>
</tr>
<tr>
<td><b>Emperor.</b> Les balles de Hol Horse s'écartent, contournent le décor et reviennent de tous les côtés. La caméra les suit jusqu'à la cible.</td>
<td><b>THE WORLD.</b> Le temps s'arrête, l'arène passe en négatif, les couteaux restent suspendus en l'air jusqu'à ce que le temps reprenne.</td>
</tr>
<tr>
<td><img src="docs/media/clips/overdrive.png" alt="Jonathan, rafale d'Overdrive dorée sur DIO au manoir Joestar"></td>
<td><img src="docs/media/clips/web.png" alt="Kakyoin lance l'Emerald Splash 20 mètres : les fils de Hierophant couvrent les toits du Caire"></td>
</tr>
<tr>
<td><b>Overdrive.</b> Les rafales de poings sont dessinées coup par coup, à la couleur de celui qui frappe : l'or du Hamon pour Jonathan.</td>
<td><b>Emerald Splash 20 mètres.</b> Hierophant Green tend ses fils sur toute l'arène ; qui les touche déclenche un Emerald Splash.</td>
</tr>
<tr>
<td colspan="2"><img src="docs/media/clips/finish.png" alt="DIO envoie Kakyoin par-dessus le bord des toits du Caire, dans le château d'eau de l'immeuble voisin ; son dernier Emerald Splash brise l'horloge, puis To Be Continued" width="100%"></td>
</tr>
<tr>
<td colspan="2"><b>Situation Finish.</b> Gagne le combat d'un ultime lancé vers le bon endroit de l'arène, et l'adversaire y finit, comme dans All-Star Battle R : par le trou du mur du manoir de DIO, sous le rouleau compresseur du pont du Caire, ou ici par-dessus le bord des toits, dans un château d'eau, où Kakyoin tire son dernier Emerald Splash dans l'horloge. Puis l'image se fige : <i>To Be Continued</i>.</td>
</tr>
</table>

## Le roster

<div align="center">
<img src="docs/media/roster.png" alt="Les 28 persos jouables, partie par partie, dans leur animation au repos" width="100%">
</div>

Chaque perso a son kit tiré d'**All-Star Battle R** et d'**Eyes of Heaven** (les vrais noms
des coups, leurs Heart Heat et Great Heat Attacks), ses poses, ses costumes et ses couleurs,
ses répliques d'entrée et de victoire contre chaque adversaire. Anubis est le seul perso
propre au jeu.

## Ce qu'il y a dedans

- **Stand on/off**, Stands autonomes ou pilotés à distance, **Hamon** qui se respire,
  vampires que le soleil brûle, **temps arrêté** (et ce qui se passe quand deux personnes
  l'arrêtent).
- **Ultimes en cinématique**, avec leur caméra : Road Roller, l'Emerald Splash 20 mètres,
  la balle d'Emperor qui passe d'éclat en éclat.
- **Une caméra qui vit** : elle cadre les deux combattants, zoome sur les gros coups et suit
  ce qui vaut d'être suivi. Les pixels restent nets à tous les zooms. Elle se coupe dans
  les options.
- **Dix arènes** avec leurs événements : le manoir de DIO et ses rideaux, le pont du
  Caire, les toits troués et leur horloge qui s'effondre, le rêve de Death 13, le désert
  de N'Doul, son sable mou, sa tempête et Geb caché dans le point d'eau…
- **Éveils** : Kars devient l'Être Ultime, Jotaro entre dans le temps arrêté, DIO boit le
  sang d'un Joestar.
- **Fins de combat** d'All-Star Battle R (les Situation Finishes) et la flèche
  *To Be Continued*.
- **Replays** de chaque combat, dans leur menu, rejoués à l'identique, et regardés **comme un film** :
  ralentis et bandes noires sur les grands moments.
- **Mode entraînement** : données de frames, compteur de combo, mannequin programmable.
- **Clavier et manette**, touches réassignables, français et anglais.

## Jouer

**Le plus simple** : télécharge `JoJoArena.exe` dans la [dernière Release](../../releases/latest)
et lance-le. Rien à installer.

**Depuis les sources** (Python 3.12) :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m jojo_arena
```

| Action | Clavier (J1) | Manette |
| --- | --- | --- |
| Déplacement | ZQSD (WASD en QWERTY) | Stick gauche |
| Léger / Lourd / Spécial | J K L | X Y B |
| Stand on/off | I | RB |
| Dash, esquive | Espace | A |
| Garde | Maj gauche | LB |
| Heart Heat (avec une direction : la Great Heat) | O | RT |
| Pose, prendre un objet | P | Select |
| Éveil | U | LT |

Le reste (deux joueurs sur un clavier, entraînement, pack de sons, développement) est dans
le [guide](docs/GUIDE.md).

## Pour aller plus loin

| | |
| --- | --- |
| [Guide](docs/GUIDE.md) | Contrôles en détail, entraînement, développement, `make`, le pack de sons, l'apparence des persos |
| [Game design](docs/GDD.md) | Les règles du jeu, ce qui fait foi |
| [Feuille de route](docs/ROADMAP.md) | Ce qui est fait, ce qui vient |
| [Kits](docs/KITS.md) | Comment un perso est écrit, champ par champ |
| [Contribuer](CONTRIBUTING.md) | Ajouter un perso, une arène, un coup |

Tout ce que tu vois est fait par le code du dépôt : les sprites sortent d'un générateur qui
lit une fiche par perso, les sons sont synthétisés, et les clips de cette page sont
enregistrés dans une vraie partie par [`tools/readme_clips.py`](tools/readme_clips.py).

## Licence et mentions

Code sous licence [MIT](LICENSE).

**Fan game non officiel, gratuit et sans but lucratif**, non affilié à Hirohiko Araki,
Shueisha, David Production, Bandai Namco ou CyberConnect2. JoJo's Bizarre Adventure et toutes
les marques citées appartiennent à leurs propriétaires respectifs. Le dépôt ne contient aucune
voix, musique ni image tirée de l'anime ou des jeux.

Le jeu peut jouer les sons **du joueur** (un pack de sons gardé sur sa machine, jamais livré ni
partagé) : ces fichiers appartiennent à leurs ayants droit, et l'écran **Crédits** du jeu dit
d'où vient chacun et à qui il appartient (le fichier `credits.toml` du pack, voir le
[guide](docs/GUIDE.md#tes-propres-sons--le-pack-de-sons)).

<div align="center">

**ゴ ゴ ゴ ゴ ゴ**

*Yare yare daze.*

</div>
