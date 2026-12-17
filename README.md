# BS Folio Race — édition speedrun / TAS

Version jouable hors ligne de la course du [portfolio 2025 de Bruno Simon](https://github.com/brunosimon/folio-2025) (licence MIT), pour Linux et Windows, avec un **éditeur TAS** intégré.

- Le jeu démarre directement à côté du circuit.
- Deux épreuves : le **Circuit** d'origine (~35 s) et le **Grand tour** : un tour du circuit puis une piste à barrières sur l'île aplanie (20 portes, ~1 min à 1 min 30).
- **F9** bascule entre le jeu normal et l'éditeur TAS.
- **F10** (ou menu ☰ → Options → Touches) : changer les touches du clavier.
- F11 : plein écran · F12 : outils de développement.

## Lancer

| Système | Fichier | Commande |
|---|---|---|
| Windows | `BS-Folio-Race-<version>-win-x64.zip` | dézipper, lancer `BS Folio Race.exe` |
| Linux | `BS-Folio-Race-<version>-x86_64.AppImage` | `chmod +x` puis `./BS-Folio-Race-…AppImage` (sous WSL : ajouter `--appimage-extract-and-run`) |

Options : `--tas` (ouvrir directement l'éditeur), `--debug` (panneau de réglages du jeu), `--webgpu` (Linux : tenter WebGPU au lieu de WebGL2).

## Touches (jeu normal)

**F10**, ou le menu ☰ → Options → « Touches », ouvre la fenêtre des touches : cliquez sur une case puis appuyez sur la nouvelle touche (Échap : annuler, Retour arrière : vider la case, « Réinitialiser » : touches d'origine). Deux touches par action : avancer, reculer, gauche, droite, boost, frein, saut, replacer la voiture, recommencer la course, klaxon.

- Une touche ne sert qu'à une action : la donner à une action la retire des autres. Exception : « Replacer la voiture » (balade) et « Recommencer la course » (course) peuvent partager la même touche, comme R à l'origine.
- Si le jeu se sert déjà de la touche pour autre chose (M pour la carte, par exemple), la fenêtre le signale.
- Échap, F9, F10, F11 et F12 sont réservées.
- Les touches de conduite sont **communes avec l'éditeur TAS** (enregistrement) : les changer ici ou dans les réglages de l'éditeur (⚙) revient au même. La manette n'est pas modifiée.
- Elles sont enregistrées sur l'ordinateur et gardées d'une version à l'autre.

## Les épreuves

**Temps partiels** (depuis 1.4.3) : pendant la course, en bas à gauche, la liste des portes franchies avec le temps au passage et l'écart depuis la porte précédente (les 10 dernières portes ; l'arrivée en vert). La liste reste affichée jusqu'à la fin de la course et suit les retours en arrière dans l'éditeur TAS. Le temps de l'arrivée est exactement celui du chrono.

### Circuit
La course d'origine : 8 portes, 1 tour, sur la route du circuit avec ses barrières. Point de départ : « Start race! ».

**Boucle du tremplin** (depuis 1.9.0, Circuit et Grand tour ; retouchée en 1.9.1, lissée en 1.9.2, raccourcie en 1.9.3) : après la porte 5, le tremplin du jeu est remplacé par un tremplin plus long (27 m, lèvre à 3,6 m, profil courbe, sortie à 6°).
- **Élan** : il faut environ 20 m/s à la lèvre (boost conseillé) pour franchir les **12 m de vide** et atterrir sur une **route aérienne sans barrières ni piliers**.
- **Le tour** : la boucle fait le tour de l'extérieur du circuit, par l'ouest puis le nord, jusqu'à 12 m de haut.
- **Sortie** : elle revient au-dessus du tremplin et **s'arrête net 8 m avant sa lèvre** (1.9.3), à environ 8,7 m. La voiture repart comme après un saut.
- **Relevé** : toute la voie penche vers l'intérieur de la boucle, de 27° à 34° au milieu (fondu à l'entrée et à la sortie). Le relevé et les hauteurs sont lissés (1.9.2) : la voiture garde ses 4 roues au sol jusqu'à environ 28 m/s. Trop vite dans un virage, elle sort par l'extérieur. À la réception, il faut freiner avant le premier virage (environ 18 m/s au plus).
- La **porte « Boucle »**, au sommet, est **obligatoire**. Sur une chute de la boucle sur le hors-piste, on repart de la dernière porte. Sur une chute sur la route du circuit, on continue.
- Les glissières du circuit ont un mur invisible de 20 m de haut. Sous la boucle, il est abaissé sous le tablier.

**Barrières lisses** (depuis 1.9.3, Circuit et Grand tour) : on peut s'appuyer sur les glissières dans les virages. Avant, leur collision était faite de morceaux de murs qui se chevauchaient en zigzag, et la voiture accrochait les arêtes entre deux morceaux : elle s'arrêtait net. Maintenant, à hauteur de carrosserie, chaque glissière est une suite de capsules couchées le long d'une ligne lissée. Deux capsules voisines se raccordent sans arête, la voiture glisse donc le long. Au-dessus, le mur invisible reste (de 1,1 à 20 m). Test : 104 glissades contre les barrières à 18 m/s, 5 fortes pertes de vitesse au lieu de 14 (dans des angles droits), aucune traversée sur 49 chocs de face à 30 m/s.

![Boucle du tremplin](docs/boucle-tremplin.png)

### Grand tour (tracé B, depuis 1.5.0)
Un tour complet du **circuit, avec ses barrières** (portes 0 à 7, et la porte Boucle depuis 1.9.0). Juste après la porte 7, une **ouverture dans la barrière** mène à une **piste de l'île bordée de barrières**, avec route et vibreurs, qui passe par une porte par zone. Une seconde ouverture, juste avant la ligne, ramène sur le circuit pour l'arrivée :

Circuit 0 → 5 → **Boucle** → 6 → 7 → *sortie* → Bowling → Accueil → Toilettes → Succès → Autel → Coulisses → Social → Carrière → Projets → **parcours aérien** (Envol → Saut → Falaise → Plongeon) → **arrivée sur la ligne de départ**.

![Tracé B](docs/grand-tour-trace-b.png)

- **Parcours aérien** (depuis 1.8.0, remplace le viaduc de la 1.7) : après les Projets, la piste s'envole pour 345 m de montagnes russes, de 4 à 10,5 m de haut :
  1. **Envol** : montée vers le sud et pont au-dessus de la ligne droite du Bowling ;
  2. grande courbe relevée vers l'est au-dessus de la côte sud, puis le **saut** : un trou de 5 m dans le tablier, à franchir avec de l'élan (boost conseillé) ;
  3. **Falaise** : remontée jusqu'à 10,5 m le long de la côte est, virage relevé vers l'ouest au-dessus de l'Autel ;
  4. **Plongeon** : traversée de l'île au-dessus de la piste, descente et virage relevé qui pose la voiture sur la ligne droite d'arrivée du circuit.

  Les grands virages sont **relevés** (bord extérieur jusqu'à 1,1 m plus haut). Les barrières du parcours aérien sont hautes : on ne tombe que dans le trou du saut, et toute chute renvoie à la dernière porte. Les portes du parcours aérien ne comptent qu'à leur hauteur (pas en passant dessous), et quand la voiture passe sous un pont, la partie du pont au-dessus d'elle est masquée pour la caméra.

![Parcours aérien](docs/grand-tour-aerien.png)

- **Caméra 1.8.1** : pendant le Grand tour, la caméra suit aussi la hauteur de la voiture et recule de 1,4 m par mètre de hauteur (jusqu'à environ +14 m de recul à 10 m de haut). Les ponts sont masqués par tronçon, dès qu'un tronçon passe entre la voiture et la caméra. Seul le tablier disparaît ; les piliers restent.
- **Retouches 1.7.1** (retours des testeurs) :
  - pendant le Grand tour, le circuit est **fermé par une barrière** après l'ouverture de sortie et sur la diagonale avant la ligne droite d'arrivée : plus de raccourci par la route du circuit ;
  - murs oscillants moins amples, touches d'origine (flèches, Maj…) toujours actives.
- **Correctif 1.8.0** : la collision « lissée » des barrières de l'île ajoutée en 1.7.1 (`FIX_INTERNAL_EDGES`) les rendait **traversables** à vitesse : retirée. Test : 96 lancers contre les barrières (sol et parcours aérien, 3 angles, 10 et 20 m/s), aucune traversée.
- **Piste de l'île** identique au circuit de base (depuis 1.6.0) : même asphalte, mêmes glissières (poteaux et lisse), vibreurs rouges et blancs dans les virages, trottoir en dalles.
- **Obstacles sur l'île** (depuis 1.6.0), dans l'ordre :
  - **dos-d'âne** : 4 bosses juste après la sortie du circuit, 3 autres avant les Coulisses ;
  - **murs oscillants** : 3 blocs qui glissent de part et d'autre de l'axe, avant l'Accueil ; depuis 1.7.1 il reste toujours au moins 2,6 m entre un mur et la barrière (on ne peut plus s'y faire coincer) ;
  - **rétrécissements** : la piste se resserre à 5,8 m, avant l'Accueil et avant la Carrière ;
  - **tremplin** avant les Succès : un muret de 60 cm le suit, il faut arriver assez vite pour passer par-dessus ;
  - **barres tournantes** : un bras de 9,6 m qui tourne autour d'un poteau, avant l'Autel (la seconde, avant le Cookie, a disparu avec le parcours aérien) ; on passe d'un côté ou de l'autre du poteau, quand le bras est dans l'axe.

  Les obstacles mobiles ne dépendent que du chrono de la course : ils sont à la même place à la même image, donc un movie se rejoue à l'identique.

![Obstacles](docs/grand-tour-obstacles.png)

- **Correctif 1.6.2** : la route de l'île a exactement la couleur de la route du circuit. Elle utilise le même matériau, sans copie, avec des faces tournées vers le haut ; avant, l'éclairage la voyait par en dessous et l'assombrissait. Les vibreurs blancs ne virent plus au rose.
- **Correctifs 1.6.1** :
  - les rampes du circuit restent solides pendant le Grand tour : leur collider est conservé, même quand l'objet n'a pas de visuel à cet endroit ;
  - aucun élément de décor n'est conservé sur la piste de l'île ni à ses jonctions avec le circuit.
- **Île aplanie** pendant la course : tout ce qui est hors du circuit de base disparaît (arbres, buissons, rochers, bâtiments et décor des zones, objets mobiles). Tout revient à la fin de la course ; le Circuit et la balade ne sont pas touchés. L'eau est gardée : la route de l'île passe dessus, au niveau du sol.
- Départ : le point « **Grand tour!** », juste à côté de « Start race! » (6 m plus loin).
- **Ordre imposé** : seule la prochaine porte est active (surlignée) ; une porte franchie dans le désordre ne compte pas.
- **Guidage** : en haut à gauche, le nom de la prochaine porte et la distance qui reste ; sur l'île, une **flèche au sol** autour de la voiture.
- Le compteur affiche `portes franchies / 20` et, dans l'éditeur, le nom de la prochaine porte.
- En eau profonde, la voiture est replacée devant la dernière porte franchie.
- Le classement en ligne et le succès « circuit rapide » restent réservés au Circuit.
- Temps de référence : `grand-tour-demo-pilote-auto.json`, un movie produit par un pilote automatique (suivi de trajectoire, avec recherche du bon moment de passage devant les murs et les barres, sans autre optimisation) : **1:39.917**. Il est battable : c'est un premier objectif et la preuve que le parcours se boucle.
- Les movies du Grand tour des versions 1.3 à 1.7.1 (anciens tracés) ne se rejouent plus : l'éditeur prévient à l'ouverture.

## L'éditeur TAS

En mode TAS, le jeu est **entièrement déterministe**. Les mêmes entrées donnent toujours exactement la même course, au bit près, et un movie se rejoue à l'identique dans l'éditeur, après n'importe quel retour en arrière, et dans une autre instance du jeu. Pour y arriver, le mode TAS :

- fait avancer le jeu image par image (60 images/s) en temps virtuel : boucle principale, animations gsap, `Date.now`, `setTimeout` et `setInterval` ;
- utilise un hasard à graine fixe, avec une source séparée pour les sons et l'interface ;
- coupe le jeu du clavier, de la souris et de la manette : l'éditeur lit les touches lui-même et le jeu ne reçoit que les entrées du movie, par le même chemin en enregistrement et en relecture ;
- utilise la version **déterministe** du moteur physique Rapier (`@dimforge/rapier3d-deterministic`, même version 0.17.3). Avec la version standard, recharger un savestate ne redonne pas exactement le même état. La version déterministe garantit aussi les mêmes résultats entre Windows et Linux. Le jeu normal (hors mode TAS) garde le Rapier d'origine.

L'**image 0 est l'image du départ** : le chrono vaut 00:00.000 juste avant elle, et l'entrée 0 s'applique à l'image même où il démarre. Il avance ensuite de 1/60 s par image et correspond exactement au chrono du jeu.

En lecture depuis l'image 0, ou dès que REC est actif, un **compte à rebours** (3, 2, 1, GO, avec bips) précède le départ, pour démarrer pile au bon moment. Sa durée se règle dans ⚙ (0 pour le désactiver).

### Raccourcis

Tous les raccourcis de l'éditeur, ainsi que les touches de conduite utilisées en enregistrement, se modifient dans les **réglages** (bouton ⚙ ou F10) : « Modifier », puis appuyez sur la nouvelle touche. Une touche déjà prise est retirée de l'autre action. « Réinitialiser » rétablit les valeurs ci-dessous. Les lettres sont reconnues par leur caractère : Ctrl+Z fonctionne aussi en AZERTY.

| Touche (par défaut) | Action |
|---|---|
| F2 | Lecture / pause (à la vitesse choisie) |
| F4 | Image suivante (maintenir : avance image par image) |
| F3 | Image précédente (maintenir : rembobiner) |
| F5 | Enregistrement ON/OFF : vos touches (flèches/ZQSD, Maj, B, Espace, pavé numérique…) sont écrites dans le movie à chaque image jouée |
| F6 | Retour au départ |
| F7 / F8 | Ralentir / accélérer la lecture (×0,05 à ×4) |
| Ctrl+Z / Ctrl+Y | Annuler / rétablir |
| Inser / Suppr | Insérer une image neutre / supprimer l'image courante |
| Ctrl+S / Ctrl+O | Enregistrer / ouvrir un movie (`.json`) |
| F10 | Réglages (raccourcis, touches de conduite, compte à rebours) |
| F1 | Aide (affiche les raccourcis actuels) |
| F9 | Retour au jeu normal (non modifiable) |

### Édition à la souris

Chaque ligne de la liste correspond à une image : **Gaz** (▲ avant, ▼ arrière, · rien), **Direction** (barre de gauche à droite, de -1 à +1), **Bst** (boost), **Frn** (frein), **Saut** (suspensions hautes).

- Clic : modifier. Pour la direction, la valeur dépend de l'endroit du clic (bord gauche = plein gauche, centre = tout droit).
- Glisser : peindre plusieurs images d'un coup.
- Clic droit sur Direction : remettre à 0.
- Molette : ±1 image (Maj : ±10). La barre de temps permet de sauter n'importe où.

Quand vous modifiez une image passée, la course est **recalculée exactement** à partir du dernier savestate. Un savestate est pris automatiquement toutes les 20 images (point vert dans la liste), et d'autres, plus rapprochés, autour du curseur pendant que vous rembobinez.

### Méthode conseillée

1. En pause, activez **REC** (F5), maintenez les touches voulues et avancez avec **F4**. Vous pouvez aussi enregistrer en lecture continue au ralenti (F7 puis F2).
2. Revenez en arrière avec **F3** ou la molette pour corriger : la suite du movie est conservée.
3. Affinez image par image à la souris.
4. À l'arrivée, le temps final et l'image d'arrivée s'affichent. Enregistrez avec Ctrl+S.

Le movie en cours est aussi sauvegardé automatiquement (et restauré au prochain lancement de l'éditeur), **un par épreuve** (et un par version du tracé du Grand tour).

### Choisir l'épreuve
Le menu déroulant en haut de l'éditeur bascule entre **Circuit** et **Grand tour** (l'éditeur se recharge, le movie en cours est sauvegardé). Ouvrir un movie d'une autre épreuve bascule automatiquement sur la bonne. En ligne de commande, l'adresse interne contient `&course=tour`.

### Format des movies

```json
{
  "format": "bs-folio-tas-movie", "version": 2, "game": "brunosimon/folio-2025", "course": "tour", "track": 2, "fps": 60,
  "result": { "frames": 1652, "time": 27.533, "timings": [ … ] },   // timings : temps de passage aux portes, en ms
  "inputs": [ [ gaz, direction, boost, frein, "suspensions" ], … ]
}
```

- `course` : `"circuit"` ou `"tour"` (absent = circuit, pour les anciens movies).
- `track` : version du tracé (Circuit : `5` = barrières lisses et boucle raccourcie, depuis 1.9.3 ; `4` = boucle lissée de la 1.9.2 ; `3` = boucle relevée de la 1.9.1 ; `2` = boucle de la 1.9.0 ; sans champ avant. Grand tour : `12` = barrières lisses et boucle raccourcie, depuis 1.9.3 ; `11` = boucle lissée de la 1.9.2 ; `10` = boucle relevée de la 1.9.1 ; `9` = boucle de la 1.9.0 ; `8` = parcours aérien de la 1.8 ; `7` = 1.7.1 ; `6` = viaduc de la 1.7.0 ; `5` = de la 1.6.1 à la 1.6.2 (rampes du circuit solides, île nettoyée) ; `4` = tracé B avec obstacles de la 1.6.0 ; `3` = tracé B sans obstacles de la 1.5.0 ; `2` = tracé A des versions 1.4 ; absent = tracé de la 1.3.0).
- Version 2 : l'entrée 0 est celle de l'image du départ. Les movies en version 1 (éditeur 1.1.0) restent lisibles : une image neutre est ajoutée au début à l'ouverture, pour garder le même timing.
- `gaz` : -1 à 1.
- `direction` : -1 à 1 ; **+1 = gauche**, -1 = droite (convention du jeu).
- `boost`, `frein` : 0 ou 1.
- `suspensions` : `""` (normal) ou 4 lettres `l`/`m`/`h` (bas/milieu/haut) pour avant-droite, avant-gauche, arrière-droite, arrière-gauche ; `"hhhh"` = saut.

## Reconstruire

```bash
./build.sh            # clone folio-2025, applique patches/folio-2025-tas.patch, compile, emballe
```

Le correctif `patches/folio-2025-tas.patch` ajoute `sources/Game/Tas.js` (mode déterministe, savestates), `sources/Game/TasEditor.js` (interface), `sources/Game/KeyBindings.js` (touches du jeu normal), `sources/Game/World/Flatten.js` (île aplanie), `sources/Game/World/TourObstacles.js` (obstacles de la piste de l'île) `sources/data/grandTour.js` (portes, ouvertures et piste de l'île), `World/CircuitLoop.js` et `data/circuitLoop.js` (boucle du tremplin) et `data/circuitRails.js` (barrières lisses), modifie `World/Areas/CircuitArea.js` (deux épreuves, barrières avec ouvertures, piste de l'île), `Terrain.js` (pas d'herbe sur la piste), `World/World.js`, `World/Areas/AltarArea.js` (gouffre de l'Autel pendant une course) et `World/ExplosiveCrates.js` (caisses retirées) et quelques lignes de `index.js`, `Rendering.js` et `Game.js` (Rapier déterministe en mode TAS, fenêtre des touches). Il s'applique sur le commit indiqué dans `patches/UPSTREAM_COMMIT`.

Les exécutables (> 100 Mo) se publient dans les **Releases** GitHub, pas dans le dépôt.

## Outils (facultatif)

Le dossier `tools/` contient le pilote sans affichage (Chromium + Playwright) utilisé pour les tests de déterminisme. Il servira de base à l'optimisation automatique :

```bash
cd tools && npm install playwright && npx playwright install chromium
node determinism.mjs ../../folio-2025/dist     # même movie, deux instances → trajectoires identiques ?
node savestate-test.mjs ../../folio-2025/dist  # savestates et retours en arrière → identique au run continu ?
```

### Recalculer le Grand tour (`tools/grand-tour/`)

Chaîne utilisée pour tracer la piste de l'île et vérifier qu'elle se boucle :

```bash
cd tools/grand-tour && npm install playwright
node map2.mjs                       # relevé de l'île aplanie, en course (sol, eau, barrières du circuit, 0,5 m) → map-a.json
python3 track_b.py waypoints_b.json # piste : A* entre les points de passage, lissage, portes recalées, barrières, contrôles → track_b.json
python3 render_b.py piste.png       # image de contrôle
python3 gen_tour_b.py               # → sources/data/grandTour.js (puis recompiler le jeu)
python3 path_b.py                   # trajet du pilote automatique (circuit + île) → path.json
node drive.mjs 7 2.6 0.35           # pilote automatique → autopilot-tour.json
node drive-obstacles.mjs           # idem, avec obstacles : devant chaque obstacle mobile, essais avec savestates (côté, attente) → OUT=…
node verify.mjs <movie.json>        # relecture dans une instance neuve → même temps ?
```

Parcours aérien (1.8.0) : `aerial.py` repart de la piste de l'île de la 1.6 (`base-tour-1.6.json`), garde le tour au sol jusqu'aux Projets (`fromIndex`) puis ajoute le parcours décrit dans `aerien.json` : points de passage `[x, z, hauteur]`, arrivée `end`, saut (`jump` : position, longueur du trou, élan, réception), virages relevés (`bankMax`, `bankGain`), portes en hauteur (`gates`) et murs qui ferment le circuit (`closures`). Il écrit `sources/data/grandTour.js` : hauteur et relevé par point, trou du saut, portes avec leur hauteur. `plan2.py image.png` dessine le plan (couleur = hauteur). L'ancien `viaduct.py` (1.7) reste pour mémoire.

```bash
FOLIO_SRC=../../../folio-2025 python3 aerial.py aerien.json   # → sources/data/grandTour.js
python3 plan2.py plan.png                                     # plan de contrôle
```

`waypoints_b.json` donne l'ordre et la position approximative des portes ; `TRACK_WIDTH` règle la largeur (12 m). `track_b.py` signale les bords qui croisent une barrière du circuit, les passages de piste trop proches et l'eau profonde. Les scripts cherchent le jeu compilé dans `../folio-2025/dist` (à côté du dossier BSRace) ; sinon, indiquez-le avec `FOLIO_DIST=…` (et `FOLIO_SRC=…` pour les sources).

Les obstacles sont décrits en tête de `sources/Game/World/TourObstacles.js` (abscisse le long de la piste de l'île, en mètres).

Attention : modifier la piste ou les obstacles rend les movies Grand tour existants invalides (pensez à augmenter `TRACKS.tour` dans `TasEditor.js`). La version livrée est celle de `sources/data/grandTour.js`.

### Boucle du tremplin (`tools/grand-tour/`)
`loop.json` décrit la boucle : points de passage `[x, z, hauteur]`, tremplin (`kicker` : position, longueur, hauteur de la lèvre, angle de sortie), porte, relevé des virages. `loop_gen.py` écrit `sources/data/circuitLoop.js` et `loop.py loop.json plan.png` dessine le plan. Tests : `loop-launch.mjs` (lancers au tremplin selon l'élan), `loop-ride.mjs` (tour de la boucle jusqu'au saut de sortie), `shake.mjs` (roues au sol et roulis selon la vitesse) et `kick.mjs` (collision du tremplin comparée à son profil). `loop.py` affiche aussi la vitesse au-delà de laquelle une bosse de la voie fait décoller la voiture (`smoothH`, `smoothB` : lissage des hauteurs et du relevé).

```bash
FOLIO_SRC=../../../folio-2025 python3 loop_gen.py loop.json
```

`exit-land.mjs` lance la voiture au bout de la sortie à plusieurs vitesses (où elle atterrit, si elle se retourne).

### Barrières lisses (`tools/grand-tour/`)
`rails_smooth.py` reconstruit les glissières du circuit en lignes continues : il suit les murs du collider d'origine (`rails-collider-origine.json`, sorti du jeu par `rails-dump.mjs` avant la 1.9.3), les lisse (sauf les vrais angles), les simplifie et note de quel côté est la route. Il écrit `sources/data/circuitRails.js`. `wall-lab.mjs` compare des glissades le long des barrières et des chocs de face.

```bash
FOLIO_SRC=../../../folio-2025 python3 rails_smooth.py rails-collider-origine.json
```

## Licences

Jeu : © 2025 Bruno Simon, licence MIT (`LICENSE-folio-2025.md`). Emballage et éditeur TAS : MIT.
