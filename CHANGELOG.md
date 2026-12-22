# Journal des changements

Ce que chaque version apporte, écrit pour un joueur. Les versions suivent
[SemVer](https://semver.org/lang/fr/) : un perso ou un mode en plus fait une mineure,
des corrections seules une patch.

## Non publié

### Ajouté

- **L'ordinateur joue vraiment les persos.** Il arrête le temps et frappe dedans, s'éveille
  quand il a la place, contre, envoie Hierophant Green ou Geb au loin, lance le décor, pose
  Bastet. Il ne devine plus où se cache Vanilla Ice. Il vient au contact au lieu de
  répéter de loin le même coup.
- **Équilibrage** : les couteaux de Mariah se punissent mieux ; le geyser de N'Doul, les
  clackers de Joseph (partie 2) et le bond de Straizo sont plus vifs.
- **Des épreuves à l'entraînement** : les enchaînements de chaque perso, du plus court au
  plus long, à réussir l'un après l'autre. Les touches à presser s'affichent et s'allument
  coup par coup ; ce qui est réussi le reste. À choisir dans le menu pause.
- **Un menu Replays** : ton dernier combat et ceux que tu as gardés, à revoir comme des
  films. « Garder le replay » est maintenant proposé à la fin de chaque combat, à la manette
  aussi.

### Corrigé

- **Tarkus finit son enchaînement** : son deuxième coup repoussait trop loin pour que son
  coup de cornes touche.
- **Un replay finit toujours comme le combat** : les diagonales y étaient arrondies, et au
  bout d'une demi-minute un coup pouvait passer à côté.

## 0.2.0 - 2026-12-22
### Ajouté

- **Une caméra qui vit.** Elle cadre les deux combattants, se rapproche quand ils sont
  proches, zoome sur les gros coups, l'arrêt du temps, les ultimes et le K.O., et suit ce
  qui vaut d'être suivi. Les pixels restent nets à tous les zooms et le HUD ne bouge pas.
  Option « Caméra dynamique » pour la couper.
- **Les balles d'Emperor font de la voltige.** « Tiens, bouffe ça ! » : elles s'écartent en
  éventail, ondulent, contournent les étals et les murs, reviennent de tous les côtés, et la
  caméra les suit jusqu'à la cible criblée. La balle pilotée contourne le décor elle aussi.
- **Des coups qui bougent comme des coups.** Jab armé avec un pas en avant, direct lourd
  enroulé puis fendu, genou monté avant le coup de pied, et une traînée sur chaque coup.
  Hol Horse vise à hauteur d'épaule et son revolver remonte au recul, il tire en rafale et
  frappe à la crosse de haut en bas ; un vrai coup de revolver et l'éclair au canon.
- **Des rafales qui frappent comme des rafales** (ORA, MUDA, l'Overdrive) : de vrais poings
  avec leurs traînées et leur profondeur, des lignes de vitesse vers l'impact, la caméra qui
  se rapproche, moins de texte par-dessus. L'Overdrive brille de l'or du Hamon. Les clackers
  de Joseph, le lance-flammes de Stroheim et les coups de pied de Vanilla Ice sont dessinés
  comme ce qu'ils sont ; Silver Chariot crie « HORA ».
- **Les fils de Hierophant Green brillent**, avec des éclats qui courent dessus.
- **Les replays se regardent comme des films** : caméra plus proche, ralentis et bandes
  noires sur les grands moments. La touche C le coupe.
- **24 nouveaux costumes**, tirés des costumes spéciaux d'Eyes of Heaven, chacun en deux
  couleurs : Kakyoin (première apparition, pyjama), Lisa Lisa (gondolière, Venise),
  Polnareff (première tenue, souvenir), Joseph âgé (couverture 33, long manteau, débardeur),
  Zeppeli, DIO (trois arcs de la partie 1), Speedwagon, Joseph déguisé, Caesar (première
  apparition, guerrier), Wamuu (guerrier antique, réveil à Rome), Esidisi, Kars (première
  tenue, en Suisse), Iggy et Stroheim en cyborg. Et Anubis a un costume de plus :
  Polnareff possédé, le sabre à la main et les yeux rouges.
- **Jotaro et DIO s'éveillent.** Jotaro, après avoir vécu 2 secondes dans le temps arrêté
  de l'adversaire, y gagne une seconde de plus à chaque arrêt du temps (« Star Platinum :
  The World »). DIO, après avoir bu le sang d'un Joestar, joue la cinématique du sang des
  Joestar (« ça s'accorde parfaitement ! ») : neuf secondes de temps arrêté, et ses
  blessures se referment. Le HUD montre la jauge d'éveil.
- **Nouvelle arène : le désert égyptien**, là où N'Doul attend. L'hélicoptère de la
  Fondation Speedwagon écrasé, le buggy que Geb a fait couler, des gourdes à lancer ; les
  dunes de sable mou ralentissent la marche, et le sable où le buggy a coulé encore plus.
  Toutes les 45 secondes, une tempête de sable cache tout ce qui est loin des combattants.
  Quand N'Doul se bat, Geb se cache dans le point d'eau : fais du bruit à côté, et sa griffe
  sort de l'eau là où il t'a entendu. Reste immobile, il te perd.
- **La tour de l'horloge des toits du Caire s'effondre** (comme dans Eyes of Heaven) : à force
  de coups, elle tremble, son ombre s'étend, et elle s'abat sur le toit en écrasant qui se
  trouve dessous, de n'importe quel camp.
- **Les fins de combat d'All-Star Battle R.** Gagne le dernier round avec une HHA ou une GHA
  qui envoie l'adversaire vers le bon endroit de l'arène, et il y finit : par le trou du mur
  du manoir de DIO, en plein soleil (un vampire part en cendres), sous un rouleau compresseur
  au bout du pont du Caire, par-dessus le bord des toits du Caire dans le château d'eau de
  l'immeuble voisin (et Kakyoin y tire son dernier Emerald Splash dans l'horloge). Le rouleau
  compresseur et les châteaux d'eau sont redessinés. Une GHA ailleurs, ou un K.O. par l'arène elle-même,
  fige l'image sous la flèche « To Be Continued ».
- **La musique suit les persos.** Avec ton pack de sons, chaque perso peut avoir son thème
  d'All-Star Battle R et son thème de l'anime : sur l'écran de sélection, celui du perso
  survolé ; en combat, ceux des deux persos à tour de rôle, round après round (réglage
  « Musique de combat » : thèmes ASBR, thèmes de l'anime ou musique de l'arène). Et une
  musique sous « To Be Continued ».
- **Un écran Crédits**, dans le menu principal : qui a fait le jeu, à qui est JoJo (un fan
  game non officiel, gratuit), ce que le jeu dessine et joue lui-même, et d'où vient chaque
  son de ton pack de sons, avec ses ayants droit (le pack le dit dans son `credits.toml`).
- **L'arcade suit le voyage vers Le Caire.** Avec un Stardust Crusader, les ennemis arrivent
  dans l'ordre de l'histoire : Kakyoin, Polnareff, Hol Horse, N'Doul dans le désert, Anubis,
  Mariah, Pet Shop puis Vanilla Ice au manoir, et DIO pour finir, sur le pont du Caire.
- **Le coup de pied de sable de Polnareff** (All-Star Battle R) laisse du sable au sol : qui
  s'y cache dans le vide de Cream y laisse une trace, et Polnareff le voit.
- **La pluie de N'Doul** (Eyes of Heaven) : après « Pas un pas de plus... », l'eau que Geb a
  projetée retombe en pluie autour de l'endroit. Qui s'y tient est entendu, même immobile :
  rester sans bouger ne suffit plus pour lui échapper.
- **Geb craint le feu.** Parti loin de N'Doul, Geb est hors d'atteinte, sauf du feu : les
  flammes d'Avdol, d'Esidisi ou de Stroheim qui le touchent l'évaporent en partie, blessent
  N'Doul et le font revenir.
- **Nouveaux persos : Iggy et Pet Shop**, un chien et un faucon. Iggy, le Boston terrier, et
  The Fool, son Stand de sable : un dôme que rien ne traverse, un DIO de sable qui surgit
  sous l'adversaire, un deltaplane. Pet Shop vole sans jamais se poser : pics de glace qui
  sortent du sol à travers la garde, éclats à tête chercheuse, glaçons qui tombent, et un
  mode vol plus rapide. Les répliques d'ASBR face à Polnareff, Avdol, Vanilla Ice, DIO,
  Jotaro et entre eux. L'écran de sélection passe à 5 colonnes : la partie 3 compte 13 persos.
- **Le Flaming Detector d'Avdol et la divination d'Hermit Purple trouvent Vanilla Ice** caché
  dans le vide de Cream : pendant 2 s, on le voit et on peut le frapper. Et ce que le vide
  efface revient deux fois moins vite qu'un objet cassé.
- **Tout le monde parle.** Chaque perso des jeux a sa réplique d'entrée et sa réplique de
  victoire (celles d'All-Star Battle R) : un duel sans dialogue à lui ne reste plus muet, et
  un vainqueur sans réplique pour cet adversaire dit la sienne.
- **Nouveau perso, exclusif à JoJo Arena : Anubis**, le sabre qui possède celui qui le
  dégaine (Chaka, ou Khan en costume). Il retient chaque coup qu'il prend : la fois suivante,
  il le pare (« je ne perds jamais deux fois ! »), et il devient plus fort et plus rapide à
  chaque coup appris. Sa lame traverse la garde, et son sabre lancé traverse le décor.
- **Nouveau perso : N'Doul**, et Geb (d'après Eyes of Heaven). Aveugle, il frappe là où il
  t'a entendu bouger pour la dernière fois : reste immobile, et il te perd. Tiens la touche
  Stand et Geb, une masse d'eau, part à l'autre bout de l'arène pendant qu'il reste assis ;
  frappe-le, et Geb revient. Un costume sans cape, cinq couleurs en tout, trois poses.
- **Nouveau perso : Mariah**, et Bastet. Touche la prise électrique qu'elle pose au sol et
  tu deviens un aimant : chaque contact ajoute un niveau (jusqu'à trois), et à chaque niveau
  ses couteaux, sa ligne électrique qui t'attire et le métal qui te tombe dessus font plus
  mal. Quatre couleurs d'All-Star Battle R, cinq poses, et ses répliques face à Hol Horse,
  Joseph, Avdol et DIO. Nouvelle altération dans le glossaire : AIMANT.
- **Nouveau perso : Hol Horse**, et Emperor dans sa main. Ses balles se pilotent en plein
  vol à la souris (ou au stick droit) pendant qu'il court ; une balle rapide qui s'éteint
  si on le touche ; la touche Stand fait tourner Emperor et charge son prochain tir
  (« Gun beats sword. ») ; une bouteille lancée où il vise laisse une flaque d'où J. Geil
  poignarde qui marche dedans. Il fait 10 % de dégâts en plus contre les femmes (« Hol
  Horse loves the ladies! »). Quatre couleurs d'All-Star Battle R, cinq poses, et ses
  répliques face à Polnareff, Avdol, Kakyoin et DIO.
- **Nouveau perso : Vanilla Ice**, et Cream. Il se cache dans le vide de son Stand :
  invisible, intouchable, imparable, et tout ce qu'il traverse disparaît, caisses et
  piliers compris. Avec une direction, tu le guides au stick tout du long. Mais il doit
  sortir la tête pour voir : c'est là qu'on le frappe. Sans Cream, il boit le sang
  (« Lord DIO! ») et fait jaillir Cream du sol sous tes pieds. Vampire : le soleil et le
  Hamon le brûlent. Cinq couleurs (anime, manga, OVA, All-Star Battle, Eyes of Heaven), six
  poses tirées du manga, et ses répliques face à Avdol, Polnareff et DIO.
- **Nouvelle arène : le rêve de Death 13**, un parc d'attractions de cauchemar (d'après Eyes
  of Heaven) : Death 13 erre dans l'arène, va vers le plus proche et abat sa faux (« La Li
  Ho ! »). Il a sa propre vie : battez-le, il disparaît un moment, puis revient.
- **Nouvelle arène : les toits du Caire**, la nuit (d'après Eyes of Heaven) : des trous dans
  le toit où l'on tombe, l'enseigne néon « AIR » dont les lettres s'écrasent sur qui est
  projeté dedans, la tour de l'horloge et le château d'eau.
- **Nouvelle arène : le pont du Caire**, la nuit, où tout se termine. DIO arrête le temps et
  lance une volée de couteaux sur l'un de vous (sauf si c'est lui qui se bat, comme dans
  All-Star Battle R) ; un trou béant dans le tablier, une voiture en feu, un camion-citerne
  couché en travers.
- **Nouvelle arène : le manoir de DIO.** Il fait grand jour dehors, mais les rideaux gardent le
  soleil à la porte : arrache-les et la lumière brûle les vampires qui se tiennent dessous.
  Et Nukesaku saute du plafond pile sur toi, encore et encore (comme dans All-Star Battle R).
- **Tout le roster en couleurs.** Chaque perso a au moins deux couleurs, toutes sourcées :
  les teintes d'All-Star Battle R (4 pour la plupart : Zeppeli, Dio, Speedwagon, Joseph,
  Caesar, Lisa Lisa, Wamuu, Esidisi, Stroheim, Kakyoin...), et pour ceux qu'aucun jeu ne
  propose (Bruford, Tarkus, Straizo, Santana), les couleurs du manga, de l'anime et du film
  relevées par JoJo Wiki. Les Stands changent de couleur avec leur manieur. Plus aucun match
  miroir où les deux joueurs se ressemblent.
- **Costumes et couleurs.** À l'écran de sélection, juste après le perso : son costume, sa
  couleur, puis ses poses, avec l'aperçu en direct. Pour commencer, Jonathan (torse nu,
  *The Inherited Soul*), Jotaro (sans manteau, *The Inherited Soul*), DIO (dans l'ombre)
  et Avdol (« le père d'Avdol ? »), chacun avec les quatre couleurs d'All-Star Battle R ;
  Star Platinum, The World et Magician's Red changent de couleur avec leur manieur.
  Chaque tenue et chaque couleur dit d'où elle vient.
- **Match miroir lisible.** Deux joueurs sur le même perso ne sont plus jamais identiques :
  le second prend une autre couleur.
- **Le pack de sons.** Le jeu synthétise toujours tous ses sons, mais il joue les tiens à la
  place si tu en as : un dossier `sound_pack/` à côté de tes réglages, avec tes bruitages
  (le temps arrêté, le Hamon...), tes musiques (par arène) et les voix des persos (le cri
  de chaque coup, la réplique pour chaque adversaire). `tools/sound_pack.py` liste ce qu'il
  peut contenir et coupe tes fichiers au bon format. Rien n'est fourni avec le jeu.
- **Ils se parlent.** À l'écran VS, les deux persos prennent la pose que tu as choisie et
  échangent les répliques que les jeux donnent à cette affiche : « Espèce d'ordure ! »,
  « Voilà... le dernier round ! ». 15 affiches pour commencer, toutes tirées d'All-Star
  Battle et d'All-Star Battle R.
- **Entrée en scène.** Avant le premier round, les deux persos entrent dans l'arène, et
  chacun à son tour prend sa pose, son Stand à côté de lui, et dit sa réplique. Entrée
  pour passer.
- **Le moment du vainqueur.** Après « VICTOIRE ! », l'arène s'assombrit : le gagnant, sa
  pose, son Stand et sa réplique pour cet adversaire. Le bilan du combat vient ensuite.
- **Kakyoin retrouve ses coups d'All-Star Battle R.** Un troisième coup léger sans Stand,
  les **émeraudes à bout portant** ; un Emerald Splash sans Stand de 5 émeraudes au lieu
  de 3 ; Stand sorti, les **estocs de tentacule** au bout de sa chaîne, et **« Didn't you
  notice ? »** : des tentacules qui filent au ras du sol, très loin, et qu'aucune garde
  n'arrête. Lent à partir, lent à revenir : raté, c'est lui qu'on attrape.
- **Joseph Joestar âgé et Hermit Purple** (partie 3), d'après sa fiche et ses coups
  d'All-Star Battle R et d'Eyes of Heaven. Le premier perso qui a **un Stand et le Hamon** :
  un appui bref sur la touche Stand sort Hermit Purple, un appui long le fait respirer.
  Des ronces qui frappent à mi-distance et **ramènent l'adversaire à lui**, une saisie en
  éventail, **Solar Energy Ripple** (le Hamon court le long des ronces), **Coal Tar** (un
  bidon de goudron et la flaque qui reste), **Cunning Tactician** (un contre), « Panic
  isn't in my vocabulary » qui le tire où tu vises ; HHA **Years of Experience** (un
  contre) et GHA **Hermit Purple and Ripple!** en cinématique. Trois poses : la main au
  chapeau, le doigt pointé des Croisés, « OH MY GOD ! ».
- **Les vraies poses JoJo.** Chaque perso a ses poses, tirées du manga, des couvertures,
  d'All-Star Battle R et d'Eyes of Heaven, avec leur source : le doigt pointé de Jotaro,
  Kakyoin contre Tower of Gray, DIO de dos, le « Tch, tch... YES I AM! » d'Avdol, la
  ballerine de Lisa Lisa... Les manieurs de Stand en ont aussi **avec leur Stand**, qui
  prend sa propre pose à côté d'eux. On choisit sa pose (et sa pose avec Stand) à l'écran
  de sélection, juste après le perso ; la touche Pose joue celle qu'on a choisie.
  Quand aucune source ne montre de pose (Bruford, Tarkus, Straizo, Santana...), elles
  sont inventées dans l'esprit bizarre du perso, et leur source le dit : Bruford assis
  sur ses propres cheveux, Santana à quatre pattes, DIO et son « Road Roller da ! ».
- **Coudes et genoux.** Les sprites plient enfin les bras et les jambes.

- **Options d'arène.** Sur l'écran des arènes (Haut/Bas) : le soleil (aucun, à l'aube,
  plein jour) et les événements de l'arène (oui/non). Les replays s'en souviennent.
- **Événements d'arène.** Au manoir Joestar, le lustre tombe toutes les 30 s sur l'un
  des deux combattants, son ombre au sol d'abord, et aucune garde ne tient.
- **Nouvelle arène : l'île d'Air Supplena.** La flaque d'huile au pied du pilier de
  l'Hell Climb fait glisser tout le monde, sauf ceux qui respirent l'Onde ; projeté dans
  une des fosses, on se prend les pics (l'Onde protège, comme dans Eyes of Heaven).
- **Le château suisse a son événement : sortir.** Projeté assez fort contre le mur
  nord de la salle, on le traverse, et le combat continue dehors, dans la neige de
  St. Moritz devant l'hôtel de Gessler : personne n'y tient debout (seul le chemin
  dégagé vers la porte accroche un peu), et la neige du toit tombe par plaques.

- **Santana refait.** Il entre vraiment dans ton corps : il te dirige et te mange, et
  tu le chasses en martelant les boutons (l'Onde le chasse trois fois plus vite, et le
  brûle). Il file sous le sol, rend les balles qu'on lui tire, encaisse un coup pendant
  son Épée de côtes, et son HHA **Meat Invade** lance sa chair à tes trousses.
- **Explosions.** Boule de feu, fumée, débris et braises : le Road Roller de DIO saute
  en plusieurs fois, l'autodestruction de Stroheim part en chaîne jusqu'à sa cible, et
  son GHA, même raté, explose aussi en combat.
- **Entraînement avancé.** Le mannequin peut répéter **une action choisie dans son
  propre kit** (ORA ORA ORA, Star Finger, HHA, GHA, dash, pose…), avec le **délai de ton
  choix** entre chaque répétition, compté dès qu'il redevient libre d'agir — délai 0 =
  riposte à la frame près, pour vérifier si un coup est vraiment sûr. Options : enchaîner
  la suite du coup, se rapprocher quand le coup ne porte pas, tenir la garde entre deux.
  Un coup qui demande le Stand sorti : le mannequin le sort tout seul.
- **Enregistrer une action du mannequin** : J2 joue, Échap arrête, et la suite est
  rejouée en boucle.
- **Frise des frames** : deux bandes, une par perso, une colonne par image (démarrage,
  actif, récupération, garde, blocage, dégâts, gel), avec l'**avantage mesuré** du
  dernier échange.
- Données de frames **des deux côtés**, au format habituel `4/3/10  +6/-2`.
- **Détection de la manette par son constructeur** (identifiant SDL) : une DualShock 4 ou
  une DualSense affiche CROIX, CARRÉ, OPTIONS ; une manette Xbox affiche A, X, MENU,
  VIEW.
- **Vibration de la manette**, pilotée par ce qui se passe en combat : celui qui encaisse
  sent le poids du coup, celui qui le place sent le claquement ; Guard Break, mur, K.O.,
  gel, contre, arrêt du temps et ultimes ont leur propre motif. Sur DualShock 4 et
  DualSense, la **barre lumineuse prend la couleur du perso**. Réglable de 0 à 10 dans
  Options.
- **Deux réglages d'affichage** dans Options : `Clavier` (auto / AZERTY / QWERTY) et
  `Manette` (auto / Xbox / PlayStation), pour les cas où la détection se trompe. Ils ne
  changent que les noms affichés. Le nom exact des manettes branchées s'affiche sous le
  tableau des touches.

### Ajouté (combat)

- **Les altérations d'état.** Un coup peut laisser quelque chose derrière lui, et trois
  choses existent : le **feu** (le sang à cinq cents degrés d'Esidisi, le lance-flammes
  de Stroheim — ça continue de brûler, et une plaie qui brûle ne se referme plus, même
  pour un vampire), le **gel** (le gel vaporisant de DIO — le corps dégelé reste raide,
  et ni l'onde ni le sang ne passent plus), et le **courant** (l'écharpe de Lisa Lisa
  conduit l'onde comme un paratonnerre — plus un point de Heart Heat, et la garde se
  défait toute seule). Une altération ne prend que sur un coup qui touche vraiment, un
  second coup la relance sans l'empiler, et le temps arrêté suspend ce qui brûle. Le
  glossaire a un onglet **Règles du combat** qui les explique une par une.
- **Les bulles-loupes de Caesar deviennent des balises.** Elles restent au sol, tirent
  **trois rayons de lumière** sur qui s'approche, font **le double aux vampires et aux
  Hommes du Pilier** — c'est du soleil focalisé — et **éclatent sans rien tirer** dès que
  Caesar encaisse un coup.
- **Kars en forme de vie ultime a son propre corps et ses propres coups** : mêmes cheveux
  noirs, mais qui volent partout, torse nu, lames **courbes qui sortent des avant-bras**
  (il ne tient plus d'épée). Il envoie une main en **écureuil carnivore** qui poursuit,
  mord et le nourrit, déploie des **ailes** pour traverser l'arène d'un coup, et son HHA
  devient ses plumes qui se changent en bêtes et se referment de tous les côtés.
- **L'écran d'accueil oppose les deux camps** : les alliés des Joestar d'un côté, ceux
  qui leur font face de l'autre, un VS au milieu.
- **Muhammad Avdol et Magician's Red** (partie 3), zoneur de feu, d'après sa fiche et ses
  coups d'All-Star Battle R : **Crossfire Hurricane** (un ankh de feu), la **Variation**
  posée là où tu vises et qui jaillit sous les pieds, **Red Bind !** (sa saisie : ligoté,
  puis un souffle de feu en plein visage), « Must I do this the hard way ? » (les mêmes
  cordes lancées au loin, qui ligotent sur place et qu'on peut bloquer), **Flaming
  Detector** (une flamme lente qui chasse l'adversaire), « HELL 2 U ! », « Now's my
  chance ! » (Magician's Red arme son poing, encaisse un coup, et ce coup déclenche le
  sien), « I'll burn you to cinders ! » qui explose tout autour, le **souffle de feu** en
  quatre coups, la HHA « Give me four wishes instead ! » où Magician's Red fonce droit
  devant, et la GHA **Crossfire Hurricane Special** en cinématique : l'anneau d'ankhs se
  referme. Comme dans ASBR, **l'ankh et le Flaming Detector s'éteignent si Avdol est
  touché** : aller le chercher est la bonne réponse à son feu.
- **Le feu de Magician's Red reste accroché** : ce qu'il touche net brûle encore après
  le coup. C'est l'altération **feu** du moteur, la même que le sang d'Esidisi : un
  second coup la relance sans l'empiler.

- **La touche Power Up sert enfin : l'éveil.** Kars pose le masque de pierre et la Super
  Aja pour deux barres et devient la **forme de vie ultime** : le soleil ne lui fait plus
  rien, son moveset entier change (griffes qui s'adaptent, main qui dévore, ailes, sa
  propre onde), chaque coup lui rend de la vie, et il ne peut plus revenir en arrière.
  La mécanique est générique : n'importe quel kit peut déclarer son `[awakening]`.
- **Les persos de la partie 2 redessinés d'après JoJo Wiki.** Wamuu est bronzé avec une
  seule corne et le tatouage en barre, pas pâle avec deux cornes ; Esidisi a sa croix sur
  le visage ; Kars a les cheveux noirs ondulés sous un bandeau, pas une crête violette ;
  Santana a deux petites cornes et des cheveux jusqu'aux épaules ; Stroheim a un monocle
  sur l'œil droit, pas un demi-masque. Le générateur sait maintenant dessiner une corne
  unique et des marques de visage.
- **La partie 2 est complète** : Wamuu, Esidisi, Kars, Santana et Stroheim rejoignent
  Joseph, Caesar, Lisa Lisa et Straizo. Les quatre Hommes du Pilier ont la nature
  `pillar_man` — l'onde leur fait double, et le soleil les tue — et trois d'entre eux ont
  leur **Mode** sur la touche Stand : le vent, la flamme, la lumière. Santana n'en a
  aucun, parce qu'il ne l'a jamais appris.
- **Des coups qui coûtent de la vie** : le Final Mode de Wamuu prend 300 PV à Wamuu, les
  jets de sang d'Esidisi lui coûtent le sien, et Stroheim s'ouvre la poitrine. Un tel coup
  ne sort pas s'il tuerait son auteur.
- **Lame qui ricoche** : un projectile peut maintenant repartir du mur au lieu de mourir
  contre lui (la lame lancée de Kars, trois rebonds).
- Quatre nouvelles cinématiques d'ultime : le Rift Atmosphérique, les Larmes d'Esidisi,
  l'Ultimate Thing et l'autodestruction.

- **L'aube tue pour de bon.** Les rais de soleil tombent d'abord sous les fenêtres, puis
  s'allongent jusqu'au mur du fond en 22 secondes : à la fin il ne reste que des bandes
  d'ombre. Et un mort-vivant qui s'attarde dans la lumière brûle de plus en plus vite
  (jusqu'à 3,5 fois) ; sortir de la lumière le calme. Un vampire qui ne bouge pas à l'aube
  perd le round.
- **Écran de choix de l'arène**, après le choix des persos : un aperçu grandeur demie du
  vrai décor (dessiné par le décor lui-même, pas une image), son nom, sa partie, et une
  entrée « au hasard ». Il s'ouvre sur l'arène de la partie du joueur 1.
- **Le château suisse**, l'arène de la partie 2 : dalles froides, neige qui traverse le
  hall, braseros, et les piliers sculptés de ceux qui dormaient dedans. L'aube des Alpes
  y finit par remplir 77 % du sol — contre 39 % au manoir : chaque hall a son propre
  rapport à la lumière.
- **Speedwagon appelle sa bande.** La touche Stand fait venir **Tattoo** et ses couteaux
  lancés, puis **Amato** et son kempo, chacun avec son propre moveset et son sprite.
  Nouveau style réutilisable `stance_cycle`.
- **Jonathan** : Luck & Pluck est une rafale de six estocs de Hamon au lieu d'un seul, et
  Scarlet Overdrive frappe le sol pour envoyer une onde de Hamon à travers l'arène.
- **Bruford** : ses cheveux accompagnent l'épée sur tous ses coups, et le deuxième coup de
  son enchaînement est un fouet de mèches qui porte plus loin que la lame.

- **Aspiration.** Un coup peut tirer l'adversaire vers lui tant qu'il est actif
  (`pull`, `pull_range`) : le Contrecoup de la Tornade de Wamuu l'arrache de l'autre bout
  du terrain, et la Divine Sandstorm aspire ce qu'elle broie.
- **Les ultimes ont la forme de leur technique.** Rift Atmosphérique : un rayon de vent
  tiré par la corne, d'un bout à l'autre de l'arène. Les trucs du métier de Joseph : des
  câbles lancés sur toute la largeur devant lui. Les Larmes d'Esidisi : un jet de sang
  bouillant. Déluge de lumière de Kars : une nappe de neuf lames. Bubble Barrier et Burn
  Black de Caesar : le dôme de bulles et le cercle de loupes se referment là où
  l'adversaire se trouve. Autodestruction de Stroheim : tout ce qui l'entoure. Road
  Roller : il tombe sur sa position.
- **Divine Sandstorm** : les avant-bras tournent pendant tout le démarrage, puis deux
  vraies tornades qui portent à 92 (150 pour la version ultime) et aspirent.
- **La Chaîne d'Onde de Lisa Lisa.** Son premier coup ouvre une chaîne à
  embranchements : trois touches pour la continuer, trois pour la finir, dont une prise
  imparable. Personne d'autre n'a ça.
- **Caesar** : l'Uppercut d'une main et le Ripple Kick (intouchable pendant le vol) à la
  place de ses coups génériques, et ses Bubble Cutters ricochent sur les murs.
- **Équilibrage.** Kars descend de 81 % à 69 % de victoires contre le reste du casting
  (1000 PV, lames de lumière moins fortes, déluge moins long) ; Caesar remonte de 21 % à
  30 % — un maillon de son enchaînement lui coûtait du Hamon pour rien ; Esidisi de 18 %
  à 23 %, son sang lui coûte moins cher.

- **Le réglage du mannequin est gardé** d'une session à l'autre : son action, son délai
  et ses options sont là en revenant.
- **Entraînement au ralenti et image par image.** F6 : 100 %, 50 %, 25 %. F7 : gel.
  F8 : une image. De quoi regarder un enchaînement se dérouler au lieu de le deviner.
- **Bilan de fin de combat.** Une fois le dernier round joué : dégâts, meilleur combo,
  plus gros coup, ultimes dépensés et durée, pour chacun des deux, aux couleurs des
  persos.
- **Passe sur les 19 persos.** Plus aucun coup n'est identique au chiffre près entre deux
  personnages (il y en avait sept), et les noms génériques (six « DIRECT », quatre
  « GRIFFE ») sont devenus les leurs. **Jotaro et DIO ne se jouent plus pareil** : Star
  Platinum frappe plus souvent pour moins, The World moins souvent pour plus, et Star
  Platinum attrape ce qu'on lui lance.
- **Équilibrage.** Les longues lames de Kars récupèrent plus lentement : sa portée coûte
  quelque chose quand elle rate (−6 et −7 en garde). Les coups de Speedwagon, les plus
  faibles du jeu, tapent un peu plus fort et son marteau démarre plus vite.
- **La forme de vie ultime ne retombe plus entre les rounds**, et sa naissance a la
  cinématique qu'elle mérite : la pierre qui se pose, le masque qui se referme, la
  lumière qui déchire le corps, les ailes qui s'ouvrent.
- **Kars éveillé a enfin ses pouvoirs.** Le soleil ne lui fait plus rien, son Onde à lui
  porte à 120, il tire **une volée de plumes puis un piranha qui te suit**, et un
  **tentacule de poulpe** te ramène à portée de ses griffes.
- **Les cinq ultimes qui ne montraient rien** en montrent : trois impacts pour le poing
  de Jotaro et le pied de The World, le corps qui coule pour Santana, **le sol qui
  craque** pour Tarkus, le chapeau lancé pour Speedwagon.
- **Tarkus, Straizo et Speedwagon** ont les techniques de leur fiche : Enfer et Ciel :
  Tueur de Serpent (il saute par-dessus toi, la chaîne remonte d'en dessous), la
  régénération instantanée de Straizo (il recolle sa chair, et en sort affaibli), et le
  marteau de forge de Speedwagon.
- **Les coups font du bruit.** La tornade souffle, la corne de Wamuu siffle, la Tommy
  Gun crache, les veines d'Esidisi giclent, les câbles de Joseph cliquettent et les
  lames sonnent. Avant, seul le moment où ça touchait faisait un son.
- **Frapper avec ce qu'on porte.** En portant une caisse ou une jarre, la touche Lourd
  la balance : lent, large, et on la garde en main pour recommencer ou la lancer.
- **Bruford porte avec ses cheveux.** On voit les mèches s'enrouler autour de l'objet,
  tenu derrière lui, mains libres — et il le balance au bout de ses cheveux, trois fois
  plus loin qu'un bras. En échange il le **lance moins fort** : on ne met pas son
  corps derrière un jet tenu à bout de mèches. Hierophant Green fait pareil avec
  ses tentacules.
- **L'épée de Bruford est au bout de ses cheveux** : son coup lourd porte à 48 au lieu
  de 26.

### Corrigé

- **La touche d'éveil est partout où on la cherche** : dans les options, dans « Changer les
  touches » et dans la liste des coups, qui dit quand l'éveil de Jotaro, de DIO et de Kars
  s'ouvre et ce qu'il change. Avant, donner sa touche à un autre coup faisait les deux.
- **L'écran des options respire** : les réglages à gauche, les touches des deux joueurs à
  droite, plus une ligne collée à l'autre.
- **Une manette débranchée en plein combat met la pause**, au lieu de laisser son joueur
  sans défense.
- La partie 3 est complète : l'écran de sélection n'y montre plus de cases « ? ».
- **Les portraits d'Iggy et de Pet Shop** se reconnaissent : la grille de sélection et
  l'arcade les montrent de profil, la tête entière (les oreilles et le museau, le capuchon
  et le bec), sur un fond doré pour Iggy et bleu glace pour Pet Shop au lieu de noir.
- **Le jeu prend bien moins de mémoire** : les menus ne chargent que les poses dont ils ont
  besoin, et la musique du pack de sons est lue depuis le disque au lieu d'être chargée en
  entier.
- **Les noms des coups suivent les jeux** : l'ultime d'Esidisi devient « Réduit en
  cendres ! » et sa HHA « Roi de la flamme folle : la grande roue », la HHA de Kars les
  « Lames d'os éclatantes » ; dix-huit persos des parties 1 à 3 citent leurs sources.
- **Vanilla Ice roue l'adversaire de coups de pied lui-même** dans « Sale bête ! », comme il
  l'a fait à Iggy, et non plus avec Cream.
- **L'ordinateur ne lance plus un coup ciblé de trop loin** : les cheveux que Bruford fait
  sortir du sol partaient de l'autre bout de l'arène et ne touchaient jamais. Contre
  l'ordinateur et en arcade, Bruford se bat enfin.
- La Variation d'Avdol, posée au point visé, faisait bondir Avdol jusqu'au point.
- Parties 1 et 2 : le curseur ne peut plus se poser sur une case vide (on pouvait
  « choisir » un perso qui n'existe pas).
- **Une tornade n'est pas une rafale de poings.** Un coup multi-hit qui a son propre
  effet (tornade, veines, câbles) affichait quand même une rafale de poings par-dessus.
- **La Super Aja de Lisa Lisa** faisait tomber un bloc de béton : c'est maintenant une
  colonne de lumière qui descend sur l'adversaire.
- **Portées d'armes** : les cheveux et l'épée de Bruford, et la rapière de Silver
  Chariot, portaient moins loin qu'un direct.
- La grille de sélection des persos affichait une rangée de cases vides sous la partie 1 :
  elle s'arrête maintenant à la dernière rangée occupée.

- **Avantage de frame faux d'une image.** `TOUCHÉ` et `GARDE` comptaient l'image du coup
  deux fois côté attaquant : le direct de Jotaro annonçait +7 et −1 au lieu de +6 et −2.
  Les chiffres correspondent maintenant à ce que la frise mesure sur un vrai combat.
- **Icônes du glossaire** : les Hommes du Pilier montraient un pilier de pierre au lieu
  d'un homme, et le Rokakaka une boule orange au lieu du fruit.
- Les derniers endroits où une touche était écrite en dur (« ENTRÉE OU A », « ÉCHAP »)
  suivent maintenant la configuration du joueur et sa manette.

### Interne

- `make coverage`, `make docker-check`, image Docker pour vérifier le code sans rien
  installer.
- CI : lint séparé et rapide, tests sur Windows **et** Linux, couverture, annulation des
  runs devenus inutiles, cache pip. La Release refuse de publier si la version et le tag
  ne correspondent pas.
- Gabarits de PR et d'issues (le gabarit bug demande le replay), Dependabot mensuel.
- Crochet `commit-msg` : format conventionnel, sujet court, aucune mention d'outil d'IA.
- `.claude/agents/` et `.claude/skills/` : voir [docs/AGENTS.md](docs/AGENTS.md).

## 0.1.0

Premier prototype jouable : le moteur à 60 Hz déterministe, les parties 1, 2 et 3 (16
persos), deux arènes, les styles Stand / Hamon / Vampire, les modes Entraînement, Combat
local, Contre l'IA et Arcade, les ultimes en cinématique, la musique et les bruitages
générés dans le code, le français et l'anglais, les touches modifiables et les replays.
