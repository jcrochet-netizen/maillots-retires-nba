# Widget « Maillots retirés en NBA » — BasketUSA

Les **224 numéros retirés** des 30 franchises NBA, filtrables par équipe via les
logos officiels. Données extraites de
[l'article Wikipédia](https://fr.wikipedia.org/wiki/Maillots_retir%C3%A9s_en_NBA),
version du 14 août 2026.

## Intégration recommandée : iframe sur GitHub Pages

C'est la méthode la plus robuste, et elle règle d'un coup les deux problèmes
rencontrés sur le site :

- **le thème ne peut plus déborder sur le widget** — il s'exécute sur un autre
  domaine, aucune règle CSS de BasketUSA ne l'atteint ;
- **le JavaScript fonctionne** — GitHub Pages sert une vraie page, rien n'est
  filtré. La recherche par joueur et l'ouverture directe sur une franchise
  reviennent.

Et côté WordPress, il ne reste **qu'une balise `<iframe>`** : ni `<script>`,
ni `<style>`, donc plus rien que `wpautop` ou un plugin puisse casser.

Dépôt : `https://github.com/jcrochet-netizen/maillots-retires-nba`
Page servie : `https://jcrochet-netizen.github.io/maillots-retires-nba/`

### 1. Activer GitHub Pages

Settings → Pages → **Source : `Deploy from a branch` → branche `main` →
dossier `/ (root)` → Save**. L'URL répond après une minute.

### 2. Coller le bloc dans WordPress

Coller **`embed-wordpress.html`** en entier dans un bloc « HTML personnalisé ».
Ne pas coller l'iframe seule : voir la section SEO ci-dessous.

**Ouvrir sur une franchise précise** — utile pour les pages d'équipe : ajouter
`?team=LAL` à l'URL de l'iframe. Les 30 tricodes fonctionnent, majuscules ou non ;
un tricode inconnu laisse la vue « toutes franchises ».

### 3. Mettre à jour plus tard

```bash
python3 build_iframe.py && git commit -am "maj" && git push
```

Tous les articles qui affichent l'iframe sont à jour immédiatement, sans toucher
à WordPress. C'est l'autre gros avantage sur le copier-coller.

## SEO de l'intégration

Le contenu d'une iframe **n'est pas attribué à la page parente** par Google : il
appartient au domaine source (github.io). Une page qui ne contiendrait que
l'iframe serait donc quasi vide pour le référencement. `embed-wordpress.html`
répond à ça :

| Point | Mise en œuvre |
| --- | --- |
| Contenu crawlable | H2 porteur du mot-clé, H3 secondaire, **~470 mots** d'introduction et de faits saillants en HTML réel autour de l'iframe |
| Chiffres justes | les statistiques du texte (record de Boston, part du total, franchises à un seul maillot, joueurs honorés par trois clubs) sont **calculées sur `jerseys.json`** au build : une mise à jour des données ne peut pas les périmer |
| Pas de duplicate | la page de l'iframe est en `noindex,follow` — le contenu doit être attribué à BasketUSA, pas à github.io |
| Anti-CLS | `width` et `height` explicites sur l'iframe, en pixels fixes. **Pas de `vh`** : sur téléphone, la barre d'URL qui se rétracte changerait la hauteur en cours de défilement |
| Pas de double scroll | la page interne épouse exactement la hauteur donnée (vérifié : `scrollHeight == clientHeight`). Seule la liste défile, ce qui est voulu |
| Accessibilité | `title` descriptif sur l'iframe, `lang="fr"` sur la page interne |
| Performance | `loading="lazy"` : l'iframe n'est chargée qu'à l'approche du viewport |
| Confidentialité | `referrerpolicy="strict-origin-when-cross-origin"` |

Aucun script parent n'est nécessaire pour ajuster la hauteur : la page interne
s'adapte à la hauteur qu'on lui donne, c'est la liste qui prend la place restante.
Changer `height="720"` suffit, rien à recalculer.

Un JSON-LD `ItemList` reste possible si vous le souhaitez — à ajouter côté
WordPress, pas dans l'iframe, pour que Google l'attribue à BasketUSA.

## Intégration alternative : coller le HTML

Si l'iframe est refusée pour une raison ou une autre, `widget-wordpress-sans-js.html`
se colle directement dans un bloc « HTML personnalisé » : il contient le CSS et le
HTML, il n'y a rien d'autre à faire. Le rendu dépend alors du thème, et la
recherche par joueur n'existe pas.

### Pourquoi une version sans JavaScript

Sur cette installation WordPress, le JavaScript collé dans un bloc « HTML
personnalisé » ne s'exécute pas — ce qui ne concerne pas l'iframe, dont le script
tourne sur github.io. `widget-wordpress-sans-js.html` n'en contient aucune
ligne : **le filtre par franchise est du CSS pur**. Chaque logo est le
`<label>` d'un bouton radio caché, et des règles `#radio:checked ~ …` montrent le
bloc de la franchise choisie. Aucune dépendance, rien à charger.

Trois causes possibles au JavaScript qui ne part pas, utiles à connaître si le
sujet revient sur un autre widget :

| Cause | Signe |
| --- | --- |
| Le compte n'a pas le droit `unfiltered_html` | le `<style>` disparaît aussi, donc le widget est brut de décoffrage |
| Aperçu de l'éditeur de blocs | rien ne bouge dans Gutenberg, mais le front public fonctionne |
| Plugin d'optimisation (cache, minification, defer) | le front public est cassé alors que l'éditeur allait bien |

Si seul le `<script>` saute et que le `<style>` passe, c'est le cas 2 ou 3 — le
CSS pur y est immunisé de toute façon.

### Les trois pièges à connaître

**Ne jamais repasser le contenu dans l'éditeur Visuel de l'ancien éditeur.** WordPress
y supprime les balises `<style>` et `<script>` et casse le widget définitivement. Avec
l'éditeur de blocs et un bloc « HTML personnalisé », il n'y a aucun risque : `wpautop`
ne s'applique pas à l'intérieur de ce bloc.

**Il faut être Administrateur ou Éditeur.** WordPress ne conserve `<script>` et
`<style>` que pour les comptes ayant le droit `unfiltered_html`. Un Auteur qui
enregistre l'article ensuite peut vider le bloc de son script. Sur une installation
multisite, seul le Super Admin a ce droit par défaut.

**Un seul widget par page.** Les identifiants HTML sont uniques : deux widgets collés
sur le même article se marcheraient dessus, le second ne réagirait pas.

### Si le widget doit servir sur beaucoup d'articles

Plutôt que de coller le bloc partout, créer une **composition synchronisée**
(anciennement « bloc réutilisable ») : sélectionner le bloc → menu ⋮ → « Créer une
composition », en cochant *Synchronisé*. Le widget s'insère ensuite en deux clics et
une seule modification le met à jour sur tous les articles.

## Les quatre fichiers à coller

Dans tous les cas, tout le CSS est préfixé par `.busa-mr` et ne peut pas déborder
sur le thème. Les fichiers sont **entièrement en ASCII** (accents en entités
HTML côté balisage, séquences d'échappement côté script) : ils ne peuvent pas
se transformer en « retirÃ© » si le contexte n'annonce pas l'UTF-8.

| Fichier | JS | Poids transféré | Logos |
| --- | --- | --- | --- |
| **`widget-wordpress-sans-js.html`** | non | 100 Ko gzip | embarqués, **rien à déposer** |
| `widget-wordpress-sans-js-lie.html` | non | **12 Ko** gzip | fichiers servis à part |
| `widget-wordpress-inline.html` | oui | 100 Ko gzip | embarqués, rien à déposer |
| `widget-wordpress.html` | oui | 12 Ko gzip | fichiers servis à part |

### Ce que la version sans JS ne peut pas faire

- **Pas de recherche par joueur.** Filtrer un texte saisi au clavier n'existe pas
  en CSS. Le champ a donc été retiré plutôt que laissé inerte.
- **Pas d'ancre `#LAL`** pour ouvrir le widget sur une franchise depuis une page
  d'équipe. Un bouton radio ne se coche pas depuis l'URL. La variante `:target`
  le permettrait, mais elle fait sauter la page à chaque clic sur un logo — mauvais
  compromis pour un widget placé au milieu d'un article. Si le besoin est réel,
  c'est la version JS ou une iframe avec `?team=LAL`.

Tout le reste est identique : les 30 logos, la couleur de franchise, le mode
sombre, les pastilles, le cas des Clippers, la mise en page mobile.

### Passer aux logos servis à part

Les versions « liées » sont 8,5× plus légères mais demandent une étape : déposer le
dossier `logos/` sur le serveur, puis renseigner `LOGO_BASE` dans `teams.py` :

```python
LOGO_BASE = "https://www.basketusa.com/wp-content/uploads/nba-logos/"
```

et relancer `python3 build_widget.py && python3 build_widget_nojs.py`.

⚠️ **WordPress refuse les SVG à l'upload par défaut** (raison de sécurité). Le plus
simple est de déposer le dossier par FTP ou via le gestionnaire de fichiers de
l'hébergeur, ce qui ne demande aucun plugin. Sinon, extension « Safe SVG ».

Si vous préférez ne rien déposer, prenez une version à logos embarqués : elle marche
telle quelle.

Options communes :

| Besoin | À faire |
| --- | --- |
| Forcer le mode clair (thème du site clair) | `<div class="busa-mr" data-busa-theme="light" ...>` |
| Élargir le widget | modifier `max-width:640px` dans `.busa-mr` |
| Ouvrir sur une franchise précise | version JS uniquement : ancre `#LAL` dans l'URL |

Par défaut le widget suit le thème clair/sombre du visiteur.

## Ce que fait le widget

- **Grille des 30 franchises** — les 30 logos officiels servent de filtre. Un clic
  ouvre la franchise, un second la referme. Les 29 autres passent en retrait.
- **Vue « Toutes »** — les 224 numéros, groupés par franchise, chaque groupe à la
  couleur de son club.
- **Les Clippers** sont la seule franchise sans aucun maillot retiré : le widget
  l'affiche explicitement au lieu d'une liste vide.
- **Recherche par joueur** — *version JS uniquement*. Insensible aux accents
  (`petrovic` trouve *Petrović*), cherche dans toute la ligue quelle que soit la
  franchise sélectionnée. Utile pour les joueurs retirés par deux clubs : Mutombo
  (Atlanta + Denver), Drexler (Portland + Houston), Chamberlain (Golden State +
  Philadelphie + Lakers), Moses Malone…

## Choix éditoriaux sur les données

**Seules les lignes portant un numéro sont retenues**, comme demandé. Les 9 bannières
sans numéro de l'article Wikipédia sont écartées, et `parse_wiki.py` les liste à
chaque exécution pour qu'on puisse vérifier qu'il n'en manque pas :

| Franchise | Écartés |
| --- | --- |
| Atlanta | Ted Turner (propriétaire) |
| Chicago | Phil Jackson, Jerry Krause |
| Détroit | William Davidson (propriétaire) |
| Houston | Carroll Dawson |
| Lakers | Chick Hearn, John Kundla |
| Oklahoma City | Bob Blackburn |
| Phoenix | Joe Proski |

**Les numéros qui n'en sont pas** sont conservés — ils sont bien accrochés au plafond —
mais portent la pastille *entraîneur* et la note qui les explique : 613 (Red Holzman),
1 221 (Jerry Sloan), 832 (Cotton Fitzsimmons), 529 (Slick Leonard), 432 (Doug Moe)
sont des totaux de victoires ; 77 (Jack Ramsay) est l'année du titre ; 2 (Chuck Daly)
le nombre de titres.

**Trois pastilles** distinguent ce qui n'est pas un maillot de joueur : *entraîneur*,
*hommage* (Walter Brown, The Notorious B.I.G., Dan Marino, Kobe Bryant à Dallas,
les bannières de l'ère Minneapolis chez les Lakers) et *fans* (le 6 du sixième homme
à La Nouvelle-Orléans, Orlando et Sacramento).

**George Mikan** apparaissait deux fois chez les Lakers dans l'article — son 99 retiré
et sa bannière Minneapolis. Le dédoublonnage garde le maillot retiré.

**Le 6 de Bill Russell**, retiré par toute la ligue en 2022, n'est pas ajouté aux
30 franchises : il figure en note de bas de widget.

**Pas de mention de Wikipédia dans le widget**, à la demande de la rédaction. Le pied
affiche seulement la date de mise à jour. Ce que le widget publie, ce sont des données
factuelles — numéro, joueur, franchise — qui ne sont protégées par aucun droit d'auteur,
et des commentaires courts reformulés. La provenance reste documentée ici, dans le dépôt.

## Régénérer

```bash
python3 parse_wiki.py --fetch \
  && python3 build_widget.py && python3 build_widget_nojs.py && python3 build_iframe.py
```

- `parse_wiki.py` — lit `source-wikipedia.txt` et produit `jerseys.json`.
  `--fetch` retélécharge d'abord l'article depuis fr.wikipedia.org
- `build_widget.py` — versions JS, plus `index.html` (aperçu). Détient le CSS commun
- `build_widget_nojs.py` — versions CSS pur ; réutilise le CSS de `build_widget.py`
  et y ajoute les règles de bascule des boutons radio
- `build_iframe.py` — `index.html` (la page servie par GitHub Pages) et
  `embed-wordpress.html` (le bloc à coller). Contient la hauteur de l'iframe et
  le texte SEO
- `teams.py` — noms, conférences, couleurs, correspondance section Wikipédia → tricode,
  `LOGO_BASE`

Aucune dépendance : bibliothèque standard Python uniquement.

### Contrôles automatiques

`parse_wiki.py` s'arrête net si une section de l'article n'est plus reconnue (renommage
d'un titre côté Wikipédia) ou si une franchise manque à l'appel. Les deux scripts de
build refusent d'écrire un fragment contenant le moindre caractère non ASCII.

Prévoir de relire `jerseys.json` après un `--fetch` : l'article est modifiable par
n'importe qui, et une reformulation peut changer ce qui est extrait. Les formulations
inhabituelles déjà traitées à la main sont regroupées dans `CAS_PARTICULIERS` et
`NOTES_REECRITES`, en haut de `parse_wiki.py`.

## Aperçu local

```bash
python3 serve.py
```

puis http://localhost:8899/ — `index.html` est la page servie dans l'iframe
(ajouter `?team=LAL` pour tester le paramètre), et `apercu.html` la démonstration
hors iframe. Les deux utilisent exactement le même CSS/HTML/JS.

## Logos des franchises

Les 30 logos officiels viennent du CDN de la NBA (dossier repris du projet
`Schedule`, 244 Ko au total). Usage éditorial ; ils restent la propriété de la NBA
et de ses franchises.

Les logos NBA sont dessinés pour un fond clair : en mode sombre, ils sont posés sur
une **pastille claire**, sans quoi les marques monochromes comme celle d'Utah
disparaîtraient.

### Le cas Brooklyn

La NBA ne sert le logo des Nets **qu'en blanc** — les quatre variantes du CDN
(`primary` et `global`, `L` et `D`) sont identiques sur ce point, vérifié. Il était
donc posé sur une pastille noire pour rester lisible, mais dans une grille de trente
cases cette pastille donnait l'impression que Brooklyn était sélectionné en
permanence.

Le recolorer en noir ne marche pas non plus : le SVG est une **silhouette pleine**,
la lettre n'est pas une réserve, et le résultat est un disque noir sans détail.

Brooklyn est donc dans `LOGOS_MANQUANTS` (`teams.py`) et s'affiche en **monogramme**
aux couleurs du club, comme n'importe quelle franchise dont le logo serait absent.
Si la NBA publie un jour une variante sombre, retirer `"BKN"` de l'ensemble suffit.

Toute franchise listée dans `LOGOS_MANQUANTS` s'affiche en **monogramme** (tricode
aux couleurs du club), dans les deux versions. La version JS ajoute un filet
supplémentaire : si l'URL d'un logo renvoie une erreur à l'exécution, elle bascule
seule sur le monogramme.

La version sans JS ne peut pas faire ça, parce qu'elle pose les logos en
`background-image` déclarés **une seule fois par franchise** dans le CSS — et un
fond CSS ne déclenche pas d'événement d'erreur. C'est ce qui la sauve du surpoids :
chaque logo est affiché à trois endroits (grille, écusson, en-tête de groupe), et
trois balises `<img>` répéteraient trois fois la même data-URI, soit plus de 700 Ko.
Sans conséquence pour la version à logos embarqués, une data-URI ne pouvant pas
échouer. Pour la version liée, vérifier que `LOGO_BASE` répond bien.

⚠️ La hauteur des logos est fixée en `rem`, jamais en `%` : sur un élément de grille,
un `height:100%` ne se résout pas quand la piste est en `auto`, et le navigateur
retombe sur la hauteur intrinsèque du SVG — le logo de Houston débordait de 20 px.
