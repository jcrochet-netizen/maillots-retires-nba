"""Metadonnees des 30 franchises : nom FR, conference, couleur d'accent.

Deux couleurs par equipe : une lisible sur fond clair, une sur fond sombre.
Beaucoup de primaires officielles sont des bleus marine tres sombres
(Denver, Utah, Minnesota...) : elles disparaitraient en dark mode, on bascule
alors sur la couleur secondaire officielle (or, orange, vert).
"""

# tricode: (nom, surnom court (mobile), conference, couleur clair, couleur sombre)
# les 30 surnoms sont uniques dans la ligue : aucun risque d'ambiguite.
TEAMS = {
    "ATL": ("Atlanta Hawks",          "Hawks",        "E", "#C8102E", "#FF6B6E"),
    "BOS": ("Boston Celtics",         "Celtics",      "E", "#007A33", "#3FCB78"),
    "BKN": ("Brooklyn Nets",          "Nets",         "E", "#1A1A1A", "#E8EAED"),
    "CHA": ("Charlotte Hornets",      "Hornets",      "E", "#1D1160", "#3FC7D8"),
    "CHI": ("Chicago Bulls",          "Bulls",        "E", "#CE1141", "#FF5F79"),
    "CLE": ("Cleveland Cavaliers",    "Cavaliers",    "E", "#860038", "#FDBB30"),
    "DET": ("Detroit Pistons",        "Pistons",      "E", "#C8102E", "#FF6B7E"),
    "IND": ("Indiana Pacers",         "Pacers",       "E", "#002D62", "#FDBB30"),
    "MIA": ("Miami Heat",             "Heat",         "E", "#98002E", "#F9A01B"),
    "MIL": ("Milwaukee Bucks",        "Bucks",        "E", "#00471B", "#4FBF6E"),
    "NYK": ("New York Knicks",        "Knicks",       "E", "#0057A8", "#F58426"),
    "ORL": ("Orlando Magic",          "Magic",        "E", "#0077C0", "#4FB0E8"),
    "PHI": ("Philadelphia 76ers",     "76ers",        "E", "#0057A8", "#5AA9E8"),
    "TOR": ("Toronto Raptors",        "Raptors",      "E", "#CE1141", "#FF5F79"),
    "WAS": ("Washington Wizards",     "Wizards",      "E", "#002B5C", "#F05A72"),
    "DAL": ("Dallas Mavericks",       "Mavericks",    "O", "#00538C", "#5AA9E8"),
    "DEN": ("Denver Nuggets",         "Nuggets",      "O", "#0E2240", "#FEC524"),
    "GSW": ("Golden State Warriors",  "Warriors",     "O", "#1D428A", "#FFC72C"),
    "HOU": ("Houston Rockets",        "Rockets",      "O", "#CE1141", "#FF5F79"),
    "LAC": ("Los Angeles Clippers",   "Clippers",     "O", "#C8102E", "#FF6B7E"),
    "LAL": ("Los Angeles Lakers",     "Lakers",       "O", "#552583", "#FDB927"),
    "MEM": ("Memphis Grizzlies",      "Grizzlies",    "O", "#4C6BA5", "#8FAEE0"),
    "MIN": ("Minnesota Timberwolves", "Timberwolves", "O", "#0C2340", "#8FD44A"),
    "NOP": ("New Orleans Pelicans",   "Pelicans",     "O", "#0C2340", "#D4B876"),
    "OKC": ("Oklahoma City Thunder",  "Thunder",      "O", "#007AC1", "#4FB0E8"),
    "PHX": ("Phoenix Suns",           "Suns",         "O", "#1D1160", "#F07C2E"),
    "POR": ("Portland Trail Blazers", "Trail Blazers","O", "#C8102E", "#FF6B6E"),
    "SAC": ("Sacramento Kings",       "Kings",        "O", "#5A2D81", "#A97FD8"),
    "SAS": ("San Antonio Spurs",      "Spurs",        "O", "#2A2E33", "#C4CED4"),
    "UTA": ("Utah Jazz",              "Jazz",         "O", "#002B5C", "#F9A01B"),
}

# Titre de section de l'article Wikipedia -> tricode.
# Cle = contenu brut du titre de niveau 3, tel qu'il apparait dans le wikitexte.
WIKI_SECTION_TO_TRI = {
    "[[Hawks d'Atlanta]]": "ATL",
    "[[Celtics de Boston]]": "BOS",
    "[[Nets de Brooklyn]]": "BKN",
    "[[Hornets de Charlotte (NBA)|Hornets de Charlotte]]": "CHA",
    "[[Bulls de Chicago]]": "CHI",
    "[[Cavaliers de Cleveland]]": "CLE",
    "[[Mavericks de Dallas]]": "DAL",
    "[[Nuggets de Denver]]": "DEN",
    "[[Pistons de Détroit]]": "DET",
    "[[Warriors de Golden State]]": "GSW",
    "[[Rockets de Houston]]": "HOU",
    "[[Pacers de l'Indiana]]": "IND",
    "[[Clippers de Los Angeles]]": "LAC",
    "[[Lakers de Los Angeles]]": "LAL",
    "[[Grizzlies de Memphis]]": "MEM",
    "[[Heat de Miami]]": "MIA",
    "[[Bucks de Milwaukee]]": "MIL",
    "[[Timberwolves du Minnesota]]": "MIN",
    "[[Pelicans de La Nouvelle-Orléans]]": "NOP",
    "[[Knicks de New York]]": "NYK",
    "[[Thunder d'Oklahoma City]] / [[SuperSonics de Seattle]]": "OKC",
    "[[Magic d'Orlando]]": "ORL",
    "[[76ers de Philadelphie]]": "PHI",
    "[[Suns de Phoenix]]": "PHX",
    "[[Trail Blazers de Portland]]": "POR",
    "[[Kings de Sacramento]]": "SAC",
    "[[Spurs de San Antonio]]": "SAS",
    "[[Raptors de Toronto]]": "TOR",
    "[[Jazz de l'Utah]]": "UTA",
    "[[Wizards de Washington]]": "WAS",
}

# Prefixe d'URL des logos, utilise par la version "liee" du widget.
# En local, "logos/" permet de previsualiser directement.
# Sur BasketUSA, remplacer par l'URL du dossier une fois les fichiers deposes,
# par ex. "https://www.basketusa.com/wp-content/uploads/nba-logos/".
# Le widget construit l'URL finale ainsi : LOGO_BASE + tricode + ".svg"
LOGO_BASE = "logos/"

# Equipes affichees en monogramme plutot qu'en logo.
#
# Brooklyn : la NBA ne sert son logo qu'en blanc, et c'est une silhouette pleine
# (la lettre n'est pas une reserve). Le poser sur une pastille noire reglait la
# lisibilite mais donnait l'impression d'un logo selectionne en permanence ; le
# recolorer en noir ne produit qu'un disque plein. Le monogramme aux couleurs du
# club est la seule sortie propre. Les quatre variantes du CDN NBA
# (primary/global x L/D) sont toutes blanches, verifie.
LOGOS_MANQUANTS = {"BKN"}
