# Partie 3 : notes et idées pour la suite

Notes du 24/10/2026. **Ce sont des propositions** ; le [GDD](GDD.md) fait foi.

> **État au 02/12/2026 : ce plan est fait.** Les 13 persos, leurs éveils, les arènes et leurs
> événements, les Situation Finishes. Les kits (`characters/<id>.toml`) font foi : ils ont
> tranché, sources à l'appui, la plupart des points marqués « à vérifier » plus bas. Ce qui
> reste ouvert est dit à sa place (« Reste à faire »). Les coups et les designs viennent des fiches JoJo Wiki et des listes de coups d'ASBR et d'EoH (sources en bas).

Ce qui n'est pas sûr est marqué **à vérifier**. Une source manque, se contredit, ou n'a été lue qu'à travers un résumé de recherche (le 24/10, jojowiki.com était bloqué par le réseau de l'environnement ; il s'ouvre depuis le 15/11). On ne comble pas le trou, on relit la fiche avant d'écrire le kit.

## Décisions du 24/10/2026

| Question | Décision |
| --- | --- |
| Persos secondaires (D'Arby, Alessi, J. Geil, Boingo, Nukesaku) | **Événements d'arène**, pas jouables |
| Décor effacé par Vanilla Ice | **Pas tranché**. Proposition : il revient, mais deux fois plus lentement que les caisses, pour que l'arène reste jouable sur un long round |
| Le vol | **Une hauteur fixe** : le sprite monte de quelques pixels, l'ombre reste au sol et rétrécit. C'est ce qui se lit le mieux en vue de dessus et ça ne demande pas de physique en 3D (détail dans « Mécaniques ») |
| DIO boit le sang de Joseph | **Oui, en cinématique** : un éveil majeur (voir « Interactions ») |
| Par qui on commence | **Avdol** |

## Où on en est

- **Jouables** : Jotaro, Kakyoin, Polnareff, DIO, **Avdol** (fait le 24/10/2026), **Joseph âgé** (fait le 15/11/2026), **Vanilla Ice**, **Hol Horse**, **Mariah**, **N'Doul**, **Anubis**, **Iggy** et **Pet Shop** (faits le 17/11/2026).
- **Arènes** : Le Caire, rue de nuit ; le manoir de DIO (sa sortie par le trou du mur, la Situation Finish d'ASBR, le 02/12/2026) ; le pont du Caire (fait le 17/11/2026 : les couteaux de DIO en temps arrêté, sauf si DIO se bat, et le trou du tablier, d'après ASBR et EoH) ; les toits du Caire (faits le 17/11/2026, d'après EoH : l'enseigne « AIR », la tour de l'horloge, le château d'eau ; les trous dans le toit sont la demande du propriétaire, la fiche EoH n'en parle pas) ; le rêve de Death 13 (fait le 17/11/2026, d'après le « Nightmare World » d'EoH : Death 13 erre et fauche, avec sa propre vie) ; le désert égyptien (fait le 02/12/2026 : sable mou, tempête de sable, Geb caché dans le point d'eau). Le 02/12/2026 aussi : l'horloge des toits qui s'effondre, et les Situation Finishes du manoir, du pont et des toits.
- Le moteur **sait déjà** faire : Stand on/off, mode contrôle, temps arrêté, pièges, projectiles (`count`, `ring`), visée libre, saisies inbloquables, Hamon, vampire et soleil, `stance_cycle`, éveil, objets à lancer.
- Il sait aussi, depuis : le vol (Iggy, Pet Shop), les états qui s'accumulent (le magnétisme de Mariah), la brûlure, Stand + Hamon, l'invisibilité et le décor effacé, l'éveil sans posture (Jotaro, DIO), les sols qui ralentissent, la météo, les guetteurs, les objets qui s'effondrent, les fins de combat.

---

## 1. Le design de la partie 3 : les règles

1. **Silhouette d'abord.** Araki a donné une tête d'oiseau à Magician's Red pour que les silhouettes des héros côte à côte ne se ressemblent pas (fiche Magician's Red). On suit la même règle : à 48 px, chaque perso et chaque Stand se reconnaît à sa forme avant ses couleurs.
2. **Les couleurs de l'anime**, comme pour les quatre premiers persos redessinés. Les couleurs changent d'un média à l'autre : on prend la section « Color Schemes » de la fiche, ligne anime, et on la cite dans `looks/`.
3. **Les motifs qui racontent.** Le camp de DIO porte des cœurs : la ceinture de DIO et de Vanilla Ice, les motifs de The World et de Cream. Ça se lit à l'écran et c'est fidèle.
4. **Style A** : contour #17121f, 2 à 3 tons, petit highlight, environ 48 px de haut pour un humain.
   - **Iggy** et **Pet Shop** sont des animaux : leur taille réelle doit se voir. Proposition : Iggy dans une case 64 × 64, mais environ 22 px de haut.
5. **Chaque fiche `looks/` commence par ses sources**, la section « Apparence » du wiki, comme le veut le CLAUDE.md.

---

## 2. Personnages : design et moveset

Les movesets suivent nos touches :

- **léger** : trois coups qui s'enchaînent ;
- **lourd**, et lourd avec une direction ;
- **spécial**, et spécial avec une direction ;
- **contre** ;
- les mêmes emplacements **Stand sorti** ;
- **HHA** (1 barre) et **GHA** (2 barres, en cinématique).

Le nom officiel du coup est entre guillemets. La forme de la hitbox suit la règle du CLAUDE.md.

### Muhammad Avdol (Magician's Red) : fait

**Rôle** : zoner de feu, mi-distance, contrôle de zone.

**Fait le 24/10/2026** (`characters/avdol.toml`, `looks/avdol.toml`, `looks/magicians_red.toml`). Ce qui a été trouvé et tranché en le construisant :

- Coiffure (relue sur la fiche) : un bandeau ou foulard sur le front, des cheveux en **nœuds bantous** et une **longue queue de cheval**. Ses boucles d'oreilles sont **une longue chaîne de médaillons**, le plus gros porte un ankh et un gland qui tombe sur la poitrine. Des bracelets de métal épais aux deux poignets. Couleurs de l'anime (corrigées le 24/10 : le jaune du premier schéma de la fiche était le mauvais) : **long manteau rouge orangé**, rouge comme les flammes de Magician's Red, un dessous kaki, un **bandeau blanc** ; cheveux brun foncé, yeux auburn. Reste **à vérifier** : la couleur de l'écharpe, mise plus sombre que le manteau pour que les deux se distinguent.
- Skills Stand d'ASBR, relues : « I'll burn you to cinders! » est une gerbe de flammes sortie de tout le corps qui projette (un anti-air) ; « Flaming Detector » est une flamme lente qui chasse l'adversaire pendant qu'Avdol reste libre ; « HELL 2 U! » une rafale de trois coups ; « Now's my chance! » un contre ; la HHA « Give me four wishes instead! » un coup de pied de Magician's Red.
- **Relecture du 15/11/2026** : la page ASBR s'ouvre maintenant, et elle corrige les résumés du 24/10. « Red Bind! » est la **saisie** ; les cordes à distance s'appellent « Must I do this the hard way? » et se bloquent ; « Now's my chance! » n'est pas un contre mais un poing armé qui encaisse un coup ; « HELL 2 U! » finit au mur ; l'ankh et le Flaming Detector disparaissent si Avdol est touché ; 1000 PV. Le kit suit maintenant la page. Le tableau plus bas est celui du 24/10, gardé pour mémoire.
- Statistiques de Magician's Red : B B C B C D (plusieurs wikis concordent ; la fiche JoJo Wiki n'a pas pu être ouverte).
- Pas trouvé : l'origine du nom d'Avdol (une seule source de fans, non vérifiée) ; le glossaire n'en dit donc rien.

**Design** (JoJo Wiki, « Apparence ») :

- Avdol :
  - grand, peau foncée, carrure moyenne à lourde ;
  - sourcils épais, menton large, deux cicatrices identiques sur les joues ;
  - long manteau ou robe, avec des manches au poignet puis au coude selon les moments, et une écharpe autour du cou.
  - **À vérifier** : sa coiffure et sa coiffe. La recherche ne les a pas sorties, et on ne les dessine pas de mémoire.
- Magician's Red :
  - tête de phénix, haut du corps très musclé ;
  - jambes à plumes parfois prises dans les flammes ;
  - mains à griffes, bracelets sombres aux deux poignets ;
  - inspiré de l'Horus de la trilogie Nikopol d'Enki Bilal.
- **Silhouette** : un grand manteau qui tombe droit, à côté d'un Stand à tête d'oiseau. Personne d'autre dans le roster n'a cette paire.

**Moveset** (ASBR, sauf mention) :

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | Coups normaux d'Avdol (les lourds d'ASBR font déjà sortir Magician's Red) | `circle`, petite `reach` |
| Lourd | Magician's Red frappe le temps d'un coup (« Stand qui surgit », mécanique existante) | `circle`, `reach` moyenne, brûlure |
| Spécial | **« Crossfire Hurricane »** : un ankh de feu qui vole tout droit | `projectile`, brûlure |
| Spécial + direction | **« Crossfire Hurricane Variation »** : l'ankh piégé. Plus on tient, plus il éclate loin (ASBR : 30 l'ankh, 65 l'éruption) | piège posé à distance réglable |
| Saisie | **« Red Bind! »** : des cordes de feu sortent de sa main, puis Magician's Red fait exploser l'adversaire | `shape = "line"`, `radius` large, saisie |
| Stand : spécial | **« I'll burn you to cinders! »** (skill Stand d'ASBR ; **à vérifier** : ce qu'elle fait exactement) | à fixer après lecture |
| Stand : spécial + direction | **« Flaming Detector »** : le détecteur de vie, des flammes qui montrent où est l'adversaire | pas de dégâts, révèle l'invisible 2 s |
| Stand : lourd | **« HELL 2 U! »** (skill Stand d'ASBR ; **à vérifier**) | à fixer après lecture |
| Contre | **« Now's my chance! »** (skill Stand d'ASBR ; **à vérifier** : est-ce bien un contre ?) | contre |
| **HHA** | **« Give me four wishes instead! »** : Magician's Red donne un coup de pied devant lui | `circle`, `reach` moyenne |
| **GHA** | **Crossfire Hurricane Special** : un anneau d'ankhs de feu, puis une rafale | `projectile` avec `count` et `ring` qui se referme, puis rafale |

- **Mécanique nouvelle** : la **brûlure**, des dégâts sur la durée. Elle s'accumule (voir « Mécaniques »).
- **À vérifier** : le nom de la GHA. Une page ASBR l'appelle *Special*, une autre range le coup à 3 boutons sous *Variation*.

### Joseph Joestar âgé (Hermit Purple + Hamon) : fait

**Rôle** : grappler longue portée, trickster.

**Fait le 15/11/2026** (`characters/joseph_p3.toml`, `looks/joseph_p3.toml`). Les pages ASBR et EoH s'ouvrent maintenant, et elles tranchent ce qui était « à vérifier » plus bas :

- Noms : la HHA est **« Years of Experience »** (un contre), la GHA **« Hermit Purple and Ripple! »**, et **« Coal Tar »** est bien le nom de la skill. 950 PV.
- Tenue : celle du voyage (de Calcutta à la fin), pas le pull col V de la maison des Kujo que notait le tableau : chemise kaki à manches courtes, pantalon marron, fedora marron, gants blancs et bracelets noirs, cheveux gris courts, barbe taillée, yeux verts (ligne anime de « Color Schemes »).
- Stand sorti, ses trois coups légers sont ceux d'EoH (ronce, ronce qui ramène, tranchant de Hamon) : vus de dessus, ils disent « Hermit Purple » mieux que les poings entourés de ronces d'ASBR. « Panic isn't in my vocabulary » est aussi celui d'EoH (tiré vers le point visé).
- Écarts dits au propriétaire : « Now I gotcha! » (anti-air) attend le vol ; « Cunning Tactician » attrape le coup au lieu de l'encaisser ; la flaque de goudron ne fait tomber que l'adversaire.
- **Mesure au bot (15/11/2026)** : 25 % de victoires contre les cinq autres persos de la partie 3 (20 combats par affiche et par côté). Ce que l'ordinateur en fait : presque que la ronce au ras du sol (280 fois sur 20 combats contre Jotaro, bloquée deux fois sur trois), jamais la suite qu'elle ouvre. C'est un grappler à distance, et le bot ne sait pas en jouer : à juger manette en main avant de toucher aux chiffres. Au passage, l'ordinateur a appris trois choses, pour tout le monde : garder un ultime qui est un contre pour un coup qui arrive ; ne plus attaquer avec un grappin qui ne frappe pas ; juger un coup qui laisse un piège à la portée du coup.
- Hermit Purple n'a pas de corps : pas de planche de Stand, pas de pose en duo. Les ronces autour de son bras quand le Stand est sorti viendront avec les costumes (une fiche qui hérite d'une autre).

**Design** :

- Joseph :
  - main gauche **prothèse mécanique**, faite par Stroheim après que Kars la lui a coupée ;
  - chapeau ajouté par rapport à la fin de la partie 2 ;
  - tenue de l'anime : chemise à col sous un pull col V, pantalon kaki, gants.
  - **À vérifier** : les couleurs exactes (section « Color Schemes »), et la barbe.
- Hermit Purple :
  - plusieurs ronces violettes couvertes d'épines, qui sortent de ses mains ;
  - violettes dans tous les médias, d'où son nom.
- **Silhouette** : le seul Croisé avec un chapeau et un Stand qui n'a pas de corps. Les ronces suffisent à le reconnaître.

**Moveset** (ASBR) :

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | Coups normaux, Hamon si la jauge en a | `circle` |
| Lourd | **« Hamon Overdrive! »** | `circle`, `reach` 15-25 : c'est vraiment un coup de poing |
| Spécial | **« Hermit Purple! »** : les ronces attrapent et tirent l'adversaire vers lui, puis la suite dépend de la touche | `line` longue, attire |
| Spécial + direction | **Coal Tar** : Hermit Purple apporte un bidon de goudron et le renverse, un piège au sol (**à vérifier** : le nom exact de la skill) | piège en flaque, ralentit |
| Stand : spécial | Hamon dans les ronces : la saisie à distance devient Hamon (double dégâts sur DIO et Vanilla Ice) | `line`, `hamon` |
| Contre | **HHA** ci-dessous | — |
| **HHA** | Contre : il charge son Hamon ; s'il est frappé, il met l'adversaire au sol, saute et l'écrase avec Hermit Purple. **À vérifier** : le nom, « Battle Apprenticeship » ou « Age of Fighting » selon la source | contre |
| **GHA** | Hermit Purple ligote l'adversaire, puis un coup de tranchant chargé de Hamon. **À vérifier** : le nom, « Hermit Purple and Hamon! » ou une variante | `line`, saisie, `hamon` |

- **Mécanique** : le style Stand + Hamon, en composant `stance_toggle` et `hamon` (rien de neuf à inventer).
- **Clin d'œil** : « Ta prochaine réplique sera... » existe déjà chez Joseph jeune, à reprendre.
- On garde les clackers pour Joseph jeune : dans ASBR, ce sont ses coups, pas ceux du vieux Joseph.

### Iggy (The Fool)

**Rôle** : mobilité, petit et dur à toucher.

**Design** :

- Iggy :
  - Boston Terrier noir et blanc, avec du blanc sur le front, le museau, le ventre et les pattes ;
  - Araki a choisi cette race pour son noir et blanc, simple à dessiner.
- The Fool :
  - fait de sable, donc visible par tout le monde ;
  - plumes sur la tête, câbles sur les bras, dents pointues ;
  - pattes de chien à l'avant, **roues** à l'arrière ;
  - tête et mains argentées, corps gris foncé.
  - **À vérifier** : ce dernier détail vient de l'annonce d'une figurine Medicos, pas du wiki.
- **Silhouette** : minuscule à côté d'un gros Stand à roues. Le contraste de taille *est* le perso.

**Moveset** (ASBR) :

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | Morsures et coups de pattes | `circle`, petite `reach` |
| Lourd + direction | **Sand Dome** : un dôme qui bloque tout, même l'inbloquable, sauf les saisies. Il dure tant qu'on tient, contre de la Heart Heat | garde spéciale |
| Spécial | **Hang Glider** : des ailes de sable. Stand rentré, il descend lentement ; Stand sorti, il reste à hauteur fixe jusqu'à l'adversaire ou au mur | vol |
| Spécial + direction | **« DIO Doppelganger »** : un leurre de sable, sa riposte Stand rentré | leurre |
| Saisie | **« Get your ass in gear! »** : The Fool tient l'adversaire, Iggy prend appui dessus et le repousse des quatre pattes | saisie |
| Stand : spécial | **« Get outta here! »** : anti-air qui **renvoie les projectiles** | `circle` devant, renvoie |
| Stand : spécial + direction | **« Too easy! »** (**à vérifier** : son effet) | à fixer |
| Stand : lourd | **« Aerial Chain Beat »** (**à vérifier**) | à fixer |
| **HHA** | **À vérifier** : la recherche ne l'a pas trouvée | — |
| **GHA** | **« Serves you right! »** : une immense vague de sable devant lui. The Fool roue l'adversaire de coups, et Iggy finit en le mordant au nez. Stand rentré seulement | gros `radius` en cône devant lui |

### Vanilla Ice (Cream)

**Fait le 17/11/2026** (`characters/vanilla_ice.toml`, `looks/vanilla_ice.toml`,
`looks/cream.toml`). La page ASBR tranche le plan ci-dessous :

- **Le vide est Stand sorti**, comme dans ASBR (« Once and for all! » est sa seule spéciale
  avec Cream). Deux versions, comme les deux entrées d'ASBR : **droit** (spécial seul,
  plus rapide, plus court) et **guidé** (spécial + direction : il suit le stick tout du
  long). Trois champs génériques nouveaux : `steer` (l'élan suit la direction tenue),
  `vanish` (ni dessiné ni touchable jusqu'à la récupération) et `erase` (ce qu'il traverse
  est détruit). À la fin il sort la tête : là, on peut le frapper.
- **Cream depuis le sol** (« Now I've taken your legs! ») est Stand rentré, spécial +
  direction : `at_target`, quatre coups imparables ; le sol se fend sous l'adversaire
  (nouveau `fx = "rise"`).
- Stand rentré : revers, coup de pied, puis **« You foul creature! »** (Cream piétine six
  fois) ; **« Lord DIO! »** (saisie qui boit le sang) ; **« How dare you! »** (l'uppercut
  qui avance, intouchable au départ) ; **« This vicious arm! »** (trois tranchants de Cream
  en avançant). Stand sorti : les mains de Cream, **« I swear I'll kill you! »** (la
  projection d'ASBR, en saisie) et Cream qui s'abat (sa Reversal Assist).
- HHA **« The great void rises! »** : il entre dans Cream et fonce, imparable. GHA
  **« Miasma of the Void »** : le vide traverse l'arène en ligne, puis la cinématique
  (la boule de vide tourne autour de l'adversaire, l'emporte dans sa spirale, le coup
  final vers le haut, et il sort la tête).
- **Écarts avec ASBR** : pas de jauge de Stand (le vide et Cream depuis le sol ont une
  recharge à la place) ; « You foul creature! » ne frappe qu'un adversaire au sol dans
  ASBR, ici elle finit son enchaînement.
- **Décor effacé** : un objet traversé par le vide disparaît et revient deux fois plus
  lentement qu'un objet cassé (ta proposition, retenue le 17/11/2026).
- **Révélé** (17/11/2026) : le Flaming Detector d'Avdol et « Hermit Purple! » de Joseph le
  trouvent dans le vide pendant 2 s (`reveal_s`). Reste à faire : la trace de sable de
  Polnareff.

**Rôle** : assassin, invisible, inbloquable, lent à viser.

**Design** :

- Vanilla Ice :
  - grand, musclé, cheveux longs et ondulés aux épaules ;
  - un **diadème à médaillon en cœur** sur le front, des boucles d'oreilles en cœur ;
  - un justaucorps sous un gilet de cuir sombre ouvert et sans manches ;
  - une **ceinture au cœur comme DIO** ;
  - un pan de tissu dans le dos jusqu'aux mollets, comme une cape.
- Cream :
  - très grand, visage de crâne, masque en cagoule de bourreau avec deux cornes ;
  - motifs de cœur, comme The World ;
  - pas de lèvres, les dents toujours visibles (fiche française) ;
  - quand il s'avale lui-même, il devient une **sphère de vide**.
- **Silhouette** : la cape longue et le diadème. Cream est le plus grand Stand de la partie.

**Moveset** (ASBR) :

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | Coups normaux (Stand rentré) | `circle` |
| Spécial | Le vide : Cream s'avale avec Ice et devient une sphère, invisible et intouchable. **Pas de verrouillage** : on la dirige à la main (visée libre). Il sort la tête pour voir | invisibilité, déplacement guidé |
| Spécial + direction | Cream plonge dans le sol au-dessus de lui et ressort pour attaquer (sa skill depuis le sol dans ASBR, environ 1/5 de jauge) | `circle`, inbloquable |
| Stand : spécial | **« Once and for all! »** : sa seule spéciale Stand sorti. Elle coûte de la jauge de Stand et frappe aussi fort qu'une GHA | `line` courte, inbloquable |
| **HHA** | **« The great void rises! »** | inbloquable (ASBR) |
| **GHA** | **« Miasma of the Void »** (ASBR ; « Spirit of Emptiness » dans ASB) : la trace qui efface tout | `shape = "line"`, `reach` qui traverse l'arène, inbloquable |

- **Faiblesse fidèle à ASBR** : ses spéciales sont lentes et en ligne droite. Il faut les garder lisibles.
- **Nature `vampire`** : DIO l'a fait vampire, et le soleil l'achève face à Polnareff.

### Hol Horse (Emperor)

**Fait le 17/11/2026** (`characters/hol_horse.toml`, `looks/hol_horse.toml`). La page ASBR
tranche ce qui était « à fixer » plus bas :

- **Touche Stand : « Gun beats sword. »** Il fait tourner Emperor ; le prochain coup que
  ASBR marque d'une étoile (les deux balles et « Eat this! ») sort **chargé** : plus de
  balles, plus de dégâts. Champs génériques : le style `move` (la touche lance un coup),
  la charge (`charge` sur un bonus) et `boosted` (la version chargée d'un coup).
- **Spécial : « You lose, loser! »**, une balle rapide qui disparaît s'il est touché.
- **Spécial + direction : « Even my bullets are part of my Stand! »**, plus lente, plus
  forte, **pilotée en vol par la visée libre** (souris ou stick droit) pendant qu'il
  continue de bouger, comme décidé le 24/10 (nouveau champ `steer_deg_s`).
- **Lourd : « Now I've got ya! »**, sa projection d'ASBR (par le col, Hanged Man
  poignarde), en saisie imparable.
- **Lourd + direction : « Come get us! »**, la bouteille lancée au point visé ; la flaque
  dure 15 s et **J. Geil** frappe depuis le reflet quiconque marche dedans (« You're up,
  J. Geil! »). Pas de touche à part pour J. Geil : il n'y a plus d'emplacement libre.
- **Passif « Hol Horse loves the ladies! »** : +10 % de dégâts contre une femme (Lisa Lisa
  pour l'instant, Mariah ensuite), Heart Heat un peu plus lente. Champs génériques `tags`
  et `[passive]`.
- HHA **« Eat this! »** : dix balles qui reviennent vers la cible (douze, chargée). GHA
  **« Hol Horse is gonna kill ya! »** : les bouteilles éclatent tout autour de lui, puis la
  cinématique (Hanged Man sort d'un éclat de verre, la balle courbe d'éclat en éclat).
- **Emperor se voit dans sa main** (une pièce `pistol` du générateur) : c'est un pistolet,
  pas un Stand à côté de lui. Ses poses (5, tirées des planches des esquives stylées
  d'ASBR) le montrent donc toujours en main ; pas de pose « en duo ».
- **Écarts** : « I'll be right back! » (il s'enfuit) n'est pas repris, le dash en arrière
  le fait déjà ; la cigarette et les éperons ne se voient pas à cette taille. Une seule
  tenue (ASBR et EoH n'en ont pas d'autre), quatre couleurs.
- **Bug corrigé au passage** : un piège posé au point visé (la Variation d'Avdol, la
  bouteille) faisait bondir le perso jusqu'au point.

**Rôle** : tireur qui bouge, buffe ses tirs.

**Design** :

- Hol Horse :
  - grand, athlétique, fossettes, menton à fossette ;
  - cheveux clairs aux épaules et longs favoris (la fiche française parle de mulet) ;
  - **chapeau de cow-boy à large bord**, avec deux longues lanières fines qui pendent ;
  - vêtements clairs sur un maillot sombre ;
  - un long haut sans manches fendu sur les côtés, comme un poncho ;
  - jambières de cuir (chaps) sur le pantalon, bottes d'équitation à éperons ;
  - une cigarette.
- Emperor :
  - un revolver compliqué, un peu futuriste ;
  - un cadre métallique sur un long canon, et un barillet en dessous qui n'est relié à rien ;
  - argenté dans l'anime (doré dans l'OVA).
- **Silhouette** : le chapeau et le poncho. Le seul cow-boy de la partie.

**Moveset** (ASBR) :

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | Coups de crosse et de pied | `circle` |
| Spécial | Tir d'Emperor : la balle **se pilote pendant qu'elle vole**. Elle tourne en l'air et suit la visée libre (souris ou stick droit), comme le pouvoir d'Emperor dans la fiche. Hol Horse peut continuer à courir pendant ce temps (décidé le 24/10) | `projectile` piloté |
| Spécial + direction | **« Gun beats sword »** : il fait tourner Emperor, et sa prochaine skill marquée ☆ fait plus de coups et de dégâts | buff |
| Lourd | **« You lose, loser! »** | à fixer après lecture |
| Lourd + direction | **« Even my bullets are part of my Stand! »** | à fixer après lecture |
| Contre | **« Come get us! »** (**à vérifier** : est-ce un contre ?) | à fixer |
| Assist | **« You're up, J. Geil! »** : il **lance une bouteille d'eau n'importe où dans l'arène** (au curseur). Elle éclate en flaque, et la flaque devient un piège de J. Geil : Hanged Man frappe depuis le reflet quand l'adversaire passe dessus. Dans ASBR, la skill se pose aussi dans une flaque d'eau ; la bouteille vient de sa DHA d'EoH (décidé le 24/10) | bouteille lancée → piège-flaque |
| Passif | **« Hol Horse loves the ladies! »** : passif contre les adversaires femmes (**à vérifier** : son effet exact) | règle de match |
| **HHA** | **« Eat this! »** | rafale guidée |
| **GHA** | **« Hol Horse is gonna kill ya! »**, avec la mise en scène de la DHA d'EoH : il lance une bouteille et la fait éclater d'une balle ; Hanged Man surgit dans les éclats, poignarde l'adversaire à l'épaule et l'immobilise ; Hol Horse tire la balle finale | `projectile`, cinématique |

### Iggy et Pet Shop

**Faits le 17/11/2026** (`characters/iggy.toml`, `characters/pet_shop.toml`, leurs looks et
`looks/the_fool.toml`), d'après leurs pages ASBR.

- **Des corps qui ne sont pas humains** : le générateur de sprites sait faire un chien et un
  oiseau (`body_plan = "dog" | "bird"`, `tools/spritegen/beast.py`). Ils relisent les mêmes
  poses que les humains : les mains sont les pattes avant ou les ailes, les pieds les pattes
  arrière ou les serres. Toutes les animations marchent donc d'office.
- **Iggy** (850 PV) : morsure, coup de patte, bond ; « Get your ass in gear! » (saisie) ;
  **« Sand Dome »** (rien ne passe, même une saisie ; une recharge au lieu du tiers de
  barre de Heart Heat) ; « A 'nasty' habit » (il bondit à la tête) ; **« DIO
  Doppelganger »** (un DIO de sable surgit sous l'adversaire). Avec The Fool : griffe,
  revers, masque ; « Get outta here! » (renvoie les projectiles) ; « The Fool » (charge) ;
  « Hang Glider » (il plane jusqu'au point visé) ; « Too easy! » (un contre). HHA
  « Surround 'em! », GHA « Serves you right! » (la vague de sable, en cinématique). Écart :
  « Way to run! » n'est pas repris, le dash le fait.
- **Pet Shop** (800 PV) : il vole toujours (son sprite flotte au-dessus de son ombre). Pics
  de glace (un, deux, trois) ; **« Screech! »** (des pics sortent du sol sous l'adversaire,
  imparables) ; « Nee gee gee gee! » (un glaçon retombe sur lui) ; « Ca-Caw! Cawww! » (six
  éclats à tête chercheuse) ; « Caw caw! » (le piqué). La touche Stand est son **mode vol**
  (plus rapide, le piqué en glissant et « Swipe », sa saisie). HHA « Cawww! » (le glaçon qui
  gèle sur place), GHA « SKRAAAAAW » (la glace qui l'enferme, en cinématique). Horus reste lié
  à son corps : pas de Stand à côté de lui, on le voit dans la glace.
- Couleurs : celles de JoJo Wiki par support (les teintes B et C d'ASBR n'ont pas
  d'origine sur leur page). Iggy : 3 poses seules et 3 avec The Fool ; Pet Shop : 3 poses.

### Anubis (exclusif à JoJo Arena)

**Fait le 17/11/2026** à la demande du propriétaire (`characters/anubis.toml`,
`looks/anubis.toml`, `looks/anubis_khan.toml`). Il n'est ni dans ASBR ni dans EoH (seul le
JoJo's Venture de Capcom l'avait) : tout vient de sa fiche JoJo Wiki.

- **Il apprend** (nouvelle table de kit `[learn]`) : chaque coup reçu est retenu ; la fois
  suivante, s'il est libre de bouger, il le pare (« je ne perds jamais deux fois ! ») ; chaque
  coup appris lui donne +5 % de dégâts et +2,5 % de vitesse, jusqu'à 8. Une combo passe quand
  même. Le contrer : lui montrer du nouveau à chaque fois.
- **La lame traverse** : l'estoc passe la garde, le sabre lancé passe à travers le décor
  (`phasing`) et revient en main, l'entaille « derrière le pilier » porte loin.
- Le porteur se bat en amateur (la fiche le dit de Chaka) : des tailles simples.
- HHA **« Je ne perds jamais deux fois ! »** (la phrase de Khan, ch. 196) : un contre. GHA
  **« À travers tout »** : la lame à travers le pilier, en cinématique. La touche Stand ne
  fait rien : Anubis n'a pas d'autre forme, c'est le sabre.
- **Le corps** est celui de Chaka (couleurs de l'anime, du manga et des jeux Capcom) ; **Khan**
  est un costume (anime, manga). Trois poses tirées de la galerie d'Anubis.
- Idées pour plus tard : Polnareff possédé (les deux épées, avec Silver Chariot) en costume
  ou en éveil ; la lame brisée qui continue (ce que Jotaro a vu).

### Mariah (Bastet)

**Fait le 17/11/2026** (`characters/mariah.toml`, `looks/mariah.toml`), d'après sa page
ASBR :

- **L'aimantation** est une altération d'état générique, `magnet`, à **trois niveaux** :
  chaque contact en ajoute un (Bastet, sa saisie, l'ultime), et tout s'éteint au bout de
  9 s. Ses coups qui la cherchent frappent plus fort à chaque niveau (`bonus_status`,
  `bonus_per_level`) : les couteaux, la ligne électrique, le métal qui tombe, les boulons.
  Écart : dans ASBR la jauge tient tant que l'adversaire reste près d'elle ; ici, un minuteur.
- **Touche Stand : Bastet**, la prise électrique posée devant elle (une à la fois), un piège.
- **Spécial : « Sorry, but you'll have to die now. »**, trois couteaux à tête chercheuse.
- **Spécial + direction : « The electricity will char you to a crisp! »**, une ligne
  électrique qui pend devant elle, **attire** qui s'approche (nouveaux champs de piège
  `pull`, `pull_range`) et l'électrocute (le courant `shock`).
- **Lourd : « You were one fine specimen. »**, sa projection, en saisie : elle aimante.
- **Lourd + direction : « You can't follow me anymore. »**, le métal tombe là où il se tient.
- **Fin d'enchaînement : « Heh heh heh... Enjoy... »**, le fil de métal qui ligote.
- HHA **« What are you drooling over? »** : écrous et boulons en rafale (moitié plus forte
  par niveau, comme 136 / 204 / 272 dans ASBR). GHA **« You little turds! »** : Bastet
  surgit sous l'adversaire où qu'il soit, puis la cinématique (fils, boulons, deux voitures).
- 900 PV comme dans ASBR. Elle porte l'étiquette `woman` : Hol Horse fait 10 % de plus.
- Une seule tenue dans ASBR (et EoH ne l'a pas), quatre couleurs ; cinq poses tirées des
  planches de ses esquives, provocations et victoires d'ASBR.

**Rôle** : piégeuse, fragile, gagne avec le temps.

**Design** :

- Mariah :
  - belle femme à la peau foncée, cheveux courts clairs ;
  - un **blouson à capuche à manches courtes**, façon Chaperon rouge ;
  - un haut décolleté, une mini-jupe taille haute, des bas sombres satinés.
  - Selon une autre fiche : yeux jaunes, cheveux gris, haut court jaune, chaussures rouges à nœuds, gants marron, lunettes de soleil, capuche rouge.
  - **À vérifier** dans « Color Schemes » : la variante bordeaux et rose existe aussi.
- Bastet :
  - une **prise électrique** avec un câble visible en dessous, posable sur n'importe quelle surface ;
  - dans le manga : blanche à bord doré, fil rouge.
- **Silhouette** : la capuche rouge. Le Stand est un objet au sol, pas un corps.

**Moveset** (ASBR et EoH) :

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | EoH : pas de vrai combo de corps à corps, un **fil de métal qui paralyse** | `line` courte, paralyse |
| Spécial | **Bastet** : posée d'un claquement de doigts devant elle, au sol ou **sur un mur**. Piège fixe et inbloquable, qui électrocute et magnétise | piège |
| Spécial + direction | Trois couteaux qui suivent la cible et traversent toute l'arène sans disparaître (ASBR) | `projectile` `count = 3`, guidé, attiré par le magnétisme |
| Saisie | Bastet tient l'adversaire, puis un tonneau vole et le frappe. La jauge de magnétisme se remplit de moitié environ | saisie |
| Lourd | Le fil électrique : il tombe, file vers l'adversaire, l'électrocute et le repousse (EoH) | `line`, attiré vers la cible |
| **HHA** | Ses dégâts montent avec le niveau de magnétisme (**à vérifier** : le nom) | dépend du niveau |
| **GHA** | La pluie de métal sur la cible magnétisée (GDD). **À vérifier** : le nom et la mise en scène d'ASBR | gros `radius` sur la cible |

- **Mécanique nouvelle** : la jauge de magnétisme sur l'adversaire, Lv 1, Lv 2, puis Lv MAX. Ses coups et sa HHA gagnent en force à chaque niveau.

### Pet Shop (Horus)

**Rôle** : zoner de glace qui vole.

**Design** :

- Pet Shop :
  - un faucon, bec puissant, serres acérées, très bonne vue ;
  - **un chaperon de fauconnerie orné et une écharpe**.
  - **À vérifier** : ce détail vient de la fiche polonaise.
- Horus : la glace.
  - **À vérifier** : sa forme propre, que la recherche n'a pas sortie.
- **Silhouette** : un oiseau en l'air, son ombre loin dessous.

**Moveset** (ASBR) :

- 800 PV, Horus toujours sorti.
- La touche Stand fait passer du **sol** au **vol**. En vol, pas de garde, pas de saisie, pas de pose.
- Il retombe s'il est touché, ou quand il réussit sa HHA ou sa GHA.

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×3 | Pics de glace sous des angles différents | `projectile` court |
| Lourd | Trois pics de glace devant lui (au sol), ou trois vers le sol en diagonale (en vol) | `projectile` `count = 3` |
| Lourd + direction | Horus fait jaillir un grand pic de glace du sol devant lui | `circle` au sol |
| Spécial | Glace tenue, puis lancée (L/M/H, aussi en vol) | `projectile` |
| Spécial + direction | Le piqué (dive), puis le stalactite | `line` en piqué, puis piège |
| Skills (noms ASBR) | **« Ca-Caw! »**, **« Cawww! »**, **« Caw caw! »**, **« Screech! »**, **« Nee gee gee gee! »** (**à vérifier** : quel nom va avec quel coup) | — |
| **HHA** | Il cloue l'adversaire au sol sous un gros bloc de glace, puis en lâche un second | gros `radius` sur la cible |
| **GHA** | Perché sur Horus, il enferme l'adversaire dans la glace (**à vérifier** : la suite de la cinématique) | saisie, gel |
| Bonus EoH | Le missile de glace énorme et inbloquable au-dessus de sa tête ; la cible est paralysée | `projectile` lent, inbloquable |

### N'Doul (Geb)

**Fait le 17/11/2026** (`characters/ndoul.toml`, `looks/ndoul.toml`,
`looks/ndoul_sans_cape.toml`), d'après Eyes of Heaven (il n'est pas dans ASBR) :

- **Aveugle, il vise à l'oreille** (nouveau champ de kit `hears`) : ses coups vont là où il a
  entendu l'adversaire pour la dernière fois (marcher, dasher, frapper, être frappé fait du
  bruit). **Rester immobile, ou seulement garder, le trompe** : c'est ainsi qu'on le bat dans
  le manga. Il marche lentement, avec sa canne.
- **Touche Stand** : un appui sort Geb à côté de lui ; **tenue, Geb part en mode contrôle**
  à travers toute l'arène pendant qu'il reste assis, sans défense (le mode assis d'EoH). Un
  coup sur lui ramène Geb. Geb n'a pas de corps : de l'eau, un tentacule à main griffue.
- Canne : coup, revers, estoc. **« Not another step closer... »** : Geb jaillit du sol là où
  il les a entendus. **« No need to hold back! »** : huit coups de fouet autour du point.
  **« I need to pull back! »** : l'eau autour de lui, qui frappe et renvoie les projectiles.
  Geb : pique, fouet, griffe, poing, poing dans le sol.
- EoH n'a ni HHA ni GHA : la HHA est la version EX de « No need to hold back! », la GHA sa
  Dual Heat Attack **« Shoot him! »** (Geb les saisit, les plaque, frappe d'en dessous, la
  pique), en cinématique.
- Costumes : sa tenue normale (quatre couleurs d'EoH) et **sans cape** (le costume spécial
  A d'EoH, deux couleurs). Trois poses tirées de sa galerie du manga.
- Reste à faire : la pluie qui révèle les adversaires (« Not another step closer... »
  dans EoH) et la faiblesse de Geb au feu d'Avdol.

**Rôle** : sniper aveugle. Il n'est que dans EoH.

**Design** :

- N'Doul :
  - aveugle, athlétique, taille moyenne ;
  - cheveux sombres en bataille, yeux vides presque fermés ;
  - **gilet rayé** sur un débardeur, brassards ;
  - un **drap** contre le soleil du Sahara, un bandeau, deux créoles ;
  - une **canne segmentée avec trois joyaux sur la poignée**.
- Geb :
  - de l'eau qu'il façonne à distance, un jet qui tranche ;
  - une main à griffes dans *Diamond Records*.
- **Silhouette** : assis, la canne plantée devant lui. Son Stand est une flaque.

**Moveset** (EoH) :

- Il ne verrouille jamais.
- Pas de dash à tête chercheuse : il envoie Geb devant lui, jusqu'à 4 fois, et ses skills partent de là où est Geb.

| Emplacement | Coup | Forme proposée |
| --- | --- | --- |
| Léger ×2 | Debout : deux coups de canne, le second met au sol | `circle` |
| Lourd | Estoc de canne à deux mains qui repousse | `line` courte |
| Lourd + direction | Coup de pommeau qu'on charge, qui fait s'écrouler | `circle`, charge |
| Stand (assis = **mode contrôle**) : léger ×5 | Geb : estoc, fouet à l'horizontale, fouet en diagonale vers le haut, griffe en main, griffe qui repousse | `line` et `circle` depuis Geb |
| Stand : spécial | Geb glisse et frappe d'estoc (son dash) | `line` |
| Stand : lourd | Geb en main qui frappe et fait voler l'adversaire | `circle`, gros recul |
| **HHA / GHA** | **À vérifier** : la DHA d'EoH n'est pas décrite dans les résultats. Le GDD propose une main d'eau géante qui jaillit sous la cible | gros `radius` sous la cible |

- **Mécanique nouvelle** : **l'ouïe** (voir « Mécaniques »).

---

## 3. Mécaniques nouvelles

| Mécanique | Qui s'en sert | Règle proposée |
| --- | --- | --- |
| **Brûlure** | Avdol, puis Esidisi, Red Hot Chili Pepper | Des piles de brûlure, avec des dégâts par seconde qui s'éteignent. Une esquive en éteint une pile |
| **État qui s'accumule** | Mariah (magnétisme), Avdol (brûlure) | Un composant générique dans `combat/` : niveau, durée, plafond. Rien de JoJo dedans |
| **Vol** | Iggy, Pet Shop, Kars ultime, Aerosmith | Une hauteur fixe (sprite levé, ombre au sol plus petite). En l'air : au-dessus des pièges au sol et des flaques, touché par les projectiles et par les coups marqués « anti-air ». Pas de garde en vol (règle de Pet Shop dans ASBR) |
| **Invisibilité** | Vanilla Ice, Wamuu (Wind Suit) | Le sprite disparaît, seule une légère distorsion trahit le perso. Intouchable dans le vide. Révélé par le Flaming Detector, Hermit Purple, et le radar d'Aerosmith plus tard |
| **Décor effacé** | Vanilla Ice | Un objet effacé disparaît : pas de débris, pas d'objet à lancer. Retour plus lent que les caisses (en attente de ta décision) |
| **Ouïe** | N'Doul | Courir, frapper et dasher font du bruit et le montrent à N'Doul ; marcher en fait peu ; rester immobile rend invisible pour Geb |
| **Stand + Hamon** | Joseph âgé, et peut-être Jonathan dans d'autres jeux | Composer `stance_toggle` et `hamon`, pas de nouveau style |

---

## 4. Interactions spéciales (`combat/interactions.py`)

| Situation | Règle proposée |
| --- | --- |
| **DIO boit le sang de Joseph** (décidé) | Un éveil majeur en **cinématique**. Le Power Up de DIO se remplit en drainant un Joestar avec sa saisie, et à fond face à Joseph âgé. Éveillé : temps arrêté plus long et régénération. **À vérifier** : les durées, dans la fiche DIO et la fin de la partie 3 |
| Avdol ou Joseph contre un invisible | Flaming Detector ou Hermit Purple : Vanilla Ice révélé 2 s |
| Vanilla Ice au soleil | Nature `vampire` : le soleil et le Hamon le blessent |
| Hamon de Joseph contre DIO | Double dégâts, régénération bloquée (règle Hamon qui existe) |
| Jotaro éveillé | +1 s de temps arrêté (déjà prévu, à brancher sur `[awakening]`) |
| Toile de Kakyoin contre temps arrêté | Si DIO arrête le temps alors que la toile de 20 m est posée, tous les fils cassent |
| Iggy contre Pet Shop | Rivalité : une intro à eux, et un petit bonus de dégâts pour Iggy (chiffre à mesurer avec `jojo-balance`) |
| Vol contre pièges au sol | Iggy en planeur et Pet Shop passent au-dessus des fils, du goudron et de Bastet au sol (pas de Bastet sur un mur) |
| Geb contre l'immobile | Un adversaire qui ne bouge pas n'est pas visé par Geb ; c'est ce qui rend le combat contre N'Doul unique |

---

## 5. Arènes et leurs événements

Les persos secondaires deviennent **des événements d'arène** (décidé).

| Arène | Éléments interactifs | Événement (perso secondaire) | Pour qui |
| --- | --- | --- | --- |
| **Manoir de DIO** (GDD) | Rideaux à arracher (soleil), escalier, faux couloirs. Sortie de ring par le trou du mur : brûlé pour les vampires, chute pour les autres (le Situation Finish d'ASBR) | **Nukesaku** tombe du plafond et frappe, sans limite (le gimmick d'ASBR) ; **Kenny G**, des faux couloirs (**à vérifier** dans la fiche Tenore Sax) | Vanilla Ice, Iggy, Pet Shop, DIO |
| **Désert égyptien** (GDD) | Sable mou qui ralentit, mirages, point d'eau rare | **Tempête de sable** : 10 s de vue réduite | N'Doul, Iggy |
| **Pont du Caire** (ASBR) | Garde-corps qui casse, bord qui fait tomber | — | Jotaro contre DIO |
| **Ruelle de Calcutta** | Flaques et vitrines à casser | **J. Geil** frappe depuis les reflets | Hol Horse, Polnareff |
| **Pont du cargo** | Conteneurs à lancer, cordages | **Forever**, l'orang-outan, plie le décor (**à vérifier** dans la fiche Strength) | Avdol, Joseph |
| **Casino de D'Arby** | Tables à renverser | **D'Arby** : le pari d'âme avant le round, une barre de HH en jeu | Mode fun |
| **Le Caire, rue de nuit** (existe) | — | **Boingo** : une case de BD prédit un endroit, et une caisse y tombe 3 s plus tard (**à vérifier** dans la fiche Thoth) ; **Alessi**, son ombre qui rajeunit celui qu'elle touche pendant quelques secondes | Tout le monde |

Chaque événement suit sa fiche JoJo Wiki **avant** d'être codé, comme un perso.

---

## 6. Modes

- **Arcade partie 3 : le voyage vers l'Égypte**. Japon, Hong Kong, Singapour, Inde, Pakistan, Égypte, puis le manoir contre DIO. L'arcade existe déjà, il faut l'ordre.
- **Défis** : « fais exploser un ankh piégé », « attrape avec Hermit Purple puis Hamon », « sors du vide et touche avec Cream ».
- **Cartes de tarot** : chaque Stand vaincu donne sa carte au glossaire.
- **2v2 des Croisés** plus tard (GDD).

---

## 7. Ordre

Tout est fait (24/10 au 02/12/2026), dans cet ordre :

1. ~~**Avdol**~~ (feu qui reste accroché, ankh posé au point visé).
2. ~~**Joseph âgé**~~ : Stand + Hamon.
3. ~~**Manoir de DIO**~~, avec Nukesaku et les rideaux.
4. ~~**Iggy**~~ : le vol.
5. ~~**Pet Shop**~~ : le vol réutilisé.
6. ~~**Vanilla Ice**~~ : invisibilité, décor effacé.
7. ~~**Hol Horse**~~ (J. Geil), ~~**Mariah**~~ (l'état qui s'accumule : le magnétisme), ~~**N'Doul**~~ avec le désert.
8. ~~**Éveils**~~ de Jotaro et de DIO (la cinématique du sang).

Pour chaque perso : la liste du CLAUDE.md, une **fiche `looks/` écrite depuis l'« Apparence »** et relue avant les sprites, puis `jojo-balance`.

---

## Sources

JoJo Wiki (lu le 24/10 à travers les résultats de recherche, le site étant alors bloqué ici ; relu sur le site en écrivant chaque kit) :

- Avdol : [ASBR Avdol](https://jojowiki.com/All-Star_Battle_R/Muhammad_Avdol), [Avdol](https://jojowiki.com/Mohammed_Avdol), [Magician's Red](https://jojowiki.com/Magician's_Red), [Crossfire Hurricane Special](https://jojowiki.com/Crossfire_Hurricane_Special).
- Joseph âgé : [ASBR Old Joseph](https://jojowiki.com/ASBR/Old_Joseph_Joestar), [EoH Old Joseph](https://jojowiki.com/Eyes_of_Heaven/Old_Joseph_Joestar), [Joseph Joestar](https://jojowiki.com/Joseph_Joestar), [Hermit Purple (fr)](https://jojowiki.com/Hermit_Purple/fr), [Hermit Purple (pt)](https://jojowiki.com/Hermit_Purple/pt-br).
- Iggy : [Iggy](https://jojowiki.com/Iggy), [The Fool](https://jojowiki.com/The_Fool), [ASBR Iggy](https://jojowiki.com/All-Star_Battle_R/Iggy).
- Vanilla Ice : [Vanilla Ice](https://jojowiki.com/Iced), [Cream](https://jojowiki.com/Cream), [ASBR Vanilla Ice](https://jojowiki.com/All-Star_Battle_R/Vanilla_Ice).
- Hol Horse : [Hol Horse (fr)](https://jojowiki.com/Hol_Horse/fr), [Emperor (fr)](https://jojowiki.com/Emperor/fr), [ASBR Hol Horse](https://jojowiki.com/All-Star_Battle_R/Hol_Horse), [EoH Hol Horse](https://jojowiki.com/Eyes_of_Heaven/Hol_Horse).
- Mariah : [Mariah](https://jojowiki.com/Mariah), [Bastet](https://jojowiki.com/Bastet), [ASBR Mariah](https://jojowiki.com/All-Star_Battle_R/Mariah), [EoH Mariah](https://jojowiki.com/Eyes_of_Heaven/Mariah).
- Pet Shop : [Pet Shop](https://jojowiki.com/Pet_Shop), [Pet Shop (pl)](https://jojowiki.com/Pet_Shop/pl), [ASBR Pet Shop](https://jojowiki.com/All-Star_Battle_R/Pet_Shop), [EoH Pet Shop](https://jojowiki.com/Eyes_of_Heaven/Pet_Shop).
- N'Doul : [N'Doul](https://jojowiki.com/N'Doul), [EoH N'Doul](https://jojowiki.com/Eyes_of_Heaven/N'Doul), [Diamond Records N'Doul](https://Jojowiki.com/Diamond_Records/N%27Doul).
- Arène : [Manoir de DIO](https://jojowiki.com/DIO%27s_Mansion).

Listes de coups :

- [StrategyWiki, ASBR Moves](https://strategywiki.org/wiki/JoJo%27s_Bizarre_Adventure:_All_Star_Battle_R/Moves), [StrategyWiki, ASB Hol Horse](https://strategywiki.org/wiki/JoJo%27s_Bizarre_Adventure:_All_Star_Battle/Hol_Horse).
- Mizuumi : [Avdol](https://mizuumi.wiki/w/JoJo's_Bizarre_Adventure:_All-Star_Battle_R/Muhammad_Avdol), [Old Joseph](https://mizuumi.wiki/w/JoJo's_Bizarre_Adventure:_All-Star_Battle_R/Old_Joseph_Joestar), [Iggy](https://mizuumi.wiki/w/JoJo's_Bizarre_Adventure:_All-Star_Battle_R/Iggy), [Mariah](https://mizuumi.wiki/w/JoJo's_Bizarre_Adventure:_All-Star_Battle_R/Mariah), [combos de Pet Shop](https://mizuumi.wiki/w/JoJo's_Bizarre_Adventure:_All-Star_Battle_R/Pet_Shop/Combos).
- Fandom : [All-Star Battle, Old Joseph](https://jojos-all-star-battle.fandom.com/wiki/Old_Joseph), [EoH, N'Doul](https://eyes-of-heaven-jjba.fandom.com/wiki/N'Doul).
- NamuWiki, noms traduits automatiquement, à prendre avec prudence : [Old Joseph ASBR](https://en.namu.wiki/w/%EC%A3%A0%EC%85%89%20%EC%A3%A0%EC%8A%A4%ED%83%80(3%EB%B6%80)/%EC%A3%A0%EC%A3%A0%EC%9D%98%20%EA%B8%B0%EB%AC%98%ED%95%9C%20%EB%AA%A8%ED%97%98%20%EC%98%AC%20%EC%8A%A4%ED%83%80%20%EB%B0%B0%ED%8B%80%20R).

Autres :

- [Animated Character Database, Iggy](https://animated-character-database.fandom.com/wiki/Iggy) ;
- [Toy People, figurine The Fool](https://www.toy-people.com/en/?p=114507) ;
- [Breezewiki, Mariah](https://breezewiki.discard.no/villains/wiki/Mariah) ;
- [Giant Bomb, ASB](https://www.giantbomb.com/games/3030-38897/) ;
- rosters : [Gematsu, EoH](https://gematsu.com/2015/07/jojos-bizarre-adventure-eyes-heaven-adds-shigekiyo-akira-yoshikage), [OneEsports, ASBR](https://www.oneesports.gg/gaming/jojos-bizarre-adventure-all-star-battle-r).
