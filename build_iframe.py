"""Genere la page hebergee sur GitHub Pages et le bloc a coller dans WordPress.

L'iframe resout les deux problemes d'un coup : le CSS du theme ne peut plus
deborder sur le widget (il s'execute sur un autre domaine), et le JavaScript
tourne normalement puisque GitHub Pages sert une vraie page — la recherche par
joueur et l'ouverture directe sur une franchise reviennent.

La page epouse la hauteur qu'on lui donne : c'est la liste qui prend la place
restante. Aucun script cote WordPress n'est donc necessaire pour ajuster la
hauteur, ce qui tombe bien puisque ce site n'execute pas les <script> colles.

Produit :
    index.html             page hebergee (noindex), servie a la racine des Pages
    embed-wordpress.html   le bloc a coller, iframe + contenu indexable

Usage :
    python3 build_iframe.py
"""

import json
from pathlib import Path

from build_widget import fragment
from teams import TEAMS

RACINE = Path(__file__).parent

DEPOT = "maillots-retires-nba"
COMPTE = "jcrochet-netizen"
BASE = "https://%s.github.io/%s/" % (COMPTE, DEPOT)

# Hauteur de l'iframe, en pixels fixes. Mesuree sur le rendu reel : l'habillage
# (en-tete, barre, grille des 30 logos, note) occupe 362 px en desktop et ~390 px
# en mobile ; le reste va a la liste, soit ~7 lignes visibles.
#
# Fixe et non en vh : sur telephone, la barre d'URL qui se retracte change la
# valeur de vh en cours de defilement, l'iframe se redimensionnerait et le
# Cumulative Layout Shift en patirait. Une hauteur ecrite en dur ne bouge jamais.
HAUTEUR = 720


# --------------------------------------------------------------------------
# page hebergee
# --------------------------------------------------------------------------

# La page est en noindex : son contenu doit etre attribue a BasketUSA, pas a
# github.io, sinon les deux se concurrencent sur les memes requetes.
PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,follow">
<title>Maillots retir&eacute;s en NBA &mdash; widget BasketUSA</title>
__CSS__
<style>
  /* Ces regles passent APRES la feuille du widget : a specificite egale,
     c'est la derniere qui gagne. Placees avant, elles seraient sans effet. */
  html,body{height:100%;}
  body{margin:0; background:transparent;}
  /* le widget epouse l'iframe : seule la liste s'etire, tout le reste garde
     sa taille, et la hauteur donnee a l'iframe suffit - pas de postMessage.
     box-sizing car le reset du widget ne vise que ses descendants, pas lui :
     sans lui, ses 2 px de bordure debordent des 100% et creent une barre de
     defilement dans l'iframe. */
  .busa-mr{
    box-sizing:border-box;
    max-width:none; width:100%; height:100%;
    border:0; border-radius:0;
    display:flex; flex-direction:column;
  }
  .busa-mr .mr-head,.busa-mr .mr-bar,.busa-mr .mr-grid,.busa-mr .mr-note{flex:none;}
  .busa-mr .mr-list{flex:1 1 auto; min-height:0; max-height:none;}
</style>
</head>
<body>
__HTML__
__JS__
</body>
</html>
"""


# --------------------------------------------------------------------------
# bloc WordPress
# --------------------------------------------------------------------------

# Le contenu d'une iframe n'est PAS attribue a la page parente par Google : il
# appartient au domaine source. Une page qui ne contiendrait que l'iframe serait
# donc quasi vide pour le referencement. D'ou le texte et la liste autour.
EMBED = """<!-- Widget "Maillots retires en NBA" - BasketUSA
     Coller ce bloc entier dans un bloc "HTML personnalise".
     Aucun <script> ni <style> : rien que WordPress puisse filtrer.
     Pour ouvrir sur une franchise (page d'equipe), ajouter ?team=LAL a l'URL
     de l'iframe. Les 30 tricodes fonctionnent. -->

<h2>Les maillots retir&eacute;s en NBA, franchise par franchise</h2>

<p>Retirer un num&eacute;ro est le plus grand hommage qu'une franchise NBA puisse rendre
&agrave; un joueur : personne ne le portera plus jamais, et le maillot rejoint les
hauteurs de la salle. __TOTAL__ num&eacute;ros sont aujourd'hui accroch&eacute;s au plafond des
__EQUIPES__ franchises de la ligue. Les <strong>Celtics de Boston</strong> en comptent
__BOS__ &agrave; eux seuls, soit __PART__&nbsp;% du total, h&eacute;ritage des seize titres
remport&eacute;s entre 1957 et 1986. Les <strong>Lakers de Los Angeles</strong> suivent avec
__LAL__, dont deux pour le seul Kobe Bryant : le 8 de ses d&eacute;buts et le 24 de sa
seconde carri&egrave;re.</p>

<p>Le tableau ci-dessous r&eacute;unit la liste compl&egrave;te, filtrable en cliquant sur le logo
d'une franchise. Seules les banni&egrave;res portant un num&eacute;ro y figurent : les hommages
rendus sans num&eacute;ro &mdash; Ted Turner &agrave; Atlanta, Phil Jackson &agrave; Chicago, le micro de
Chick Hearn aux Lakers &mdash; en sont exclus. Certains num&eacute;ros n'en sont d'ailleurs pas
vraiment : le 613 des Knicks et le 1 221 du Jazz comptent les victoires de
Red Holzman et de Jerry Sloan sur le banc, et le 77 de Portland rappelle l'ann&eacute;e du
titre de Jack Ramsay.</p>

<iframe src="__SRC__"
        title="Liste des maillots retir&eacute;s en NBA, franchise par franchise"
        width="100%" height="__H__" loading="lazy"
        referrerpolicy="strict-origin-when-cross-origin"
        style="display:block;width:100%;max-width:640px;height:__H__px;margin:1.5rem auto;border:1px solid rgba(128,128,128,.28);border-radius:14px;"></iframe>

<h3>Ce qu'il faut savoir sur les maillots retir&eacute;s en NBA</h3>

<ul>
__FAITS__</ul>

<p>Un cas &agrave; part domine tous les autres : depuis ao&ucirc;t 2022 et la mort de
<strong>Bill Russell</strong>, son num&eacute;ro 6 est retir&eacute; par les trente franchises &agrave; la
fois. Aucun nouveau joueur ne peut le choisir, une premi&egrave;re dans l'histoire de la
ligue. Ceux qui le portaient d&eacute;j&agrave;, LeBron James en t&ecirc;te, ont &eacute;t&eacute; autoris&eacute;s &agrave; le
garder jusqu'&agrave; la fin de leur carri&egrave;re.</p>
"""


def enumere(elements):
    """['a','b','c'] -> 'a, b et c'."""
    if len(elements) == 1:
        return elements[0]
    return ", ".join(elements[:-1]) + " et " + elements[-1]


# en francais courant, les petits nombres s'ecrivent en lettres dans un texte suivi
LETTRES = ("z&eacute;ro un deux trois quatre cinq six sept huit neuf dix onze douze "
           "treize quatorze quinze seize dix-sept dix-huit dix-neuf vingt").split()


def en_lettres(n):
    return LETTRES[n] if n < len(LETTRES) else str(n)


def faits(maillots):
    """Liste indexable. Tous les chiffres sont calcules sur jerseys.json :
    une mise a jour de l'article Wikipedia ne peut pas les rendre faux."""
    par_nombre = sorted(((len(v), TEAMS[t][0]) for t, v in maillots.items()),
                        reverse=True)
    aucune = [n for c, n in par_nombre if c == 0]

    # franchises a un seul maillot, avec le joueur concerne
    uniques = sorted((TEAMS[t][1], v[0]["p"]) for t, v in maillots.items()
                     if len(v) == 1)

    # joueurs honores par plusieurs franchises ; « Les fans » n'est pas un joueur
    par_joueur = {}
    for tri, liste in maillots.items():
        for m in liste:
            if m["c"] != "fans":
                par_joueur.setdefault(m["p"], set()).add(tri)
    trois = sorted(p for p, f in par_joueur.items() if len(f) >= 3)
    deux = [p for p, f in par_joueur.items() if len(f) == 2]

    # franchises ayant retire un numero pour leur public
    fans = sorted(TEAMS[t][1] for t, v in maillots.items()
                  if any(m["c"] == "fans" for m in v))

    lignes = [
        ("Les <strong>%s</strong> d&eacute;tiennent le record avec %d num&eacute;ros retir&eacute;s, "
         "devant les <strong>%s</strong> (%d) et les <strong>%s</strong> (%d)."
         % (par_nombre[0][1], par_nombre[0][0], par_nombre[1][1], par_nombre[1][0],
            par_nombre[2][1], par_nombre[2][0])),

        ("Les <strong>%s</strong> sont la seule franchise NBA &agrave; n'avoir jamais "
         "retir&eacute; le moindre num&eacute;ro. &Agrave; l'oppos&eacute;, %s n'en comptent qu'un : %s."
         % (aucune[0],
            enumere(["les <strong>%s</strong>" % n for n, _ in uniques]),
            enumere(["%s aux %s" % (j, n) for n, j in uniques]))),

        ("%s sont les seuls joueurs honor&eacute;s par trois franchises diff&eacute;rentes. "
         "%s autres le sont par deux, de Michael Jordan (Bulls et Heat, alors qu'il "
         "n'a jamais jou&eacute; &agrave; Miami) &agrave; Clyde Drexler (Blazers et Rockets)."
         % (enumere(["<strong>%s</strong>" % p for p in trois]),
            en_lettres(len(deux)).capitalize())),

        ("%s franchises &mdash; %s &mdash; ont retir&eacute; le <strong>num&eacute;ro 6</strong> "
         "en l'honneur de leur public, consid&eacute;r&eacute; comme le sixi&egrave;me homme."
         % (en_lettres(len(fans)).capitalize(),
            enumere(["<strong>%s</strong>" % n for n in fans]))),

        ("Le num&eacute;ro le plus insolite est le <strong>72 des Nets</strong>, retir&eacute; pour "
         "le rappeur <strong>The Notorious B.I.G.</strong>, enfant de Brooklyn. Le Heat "
         "a fait de m&ecirc;me avec le 13 de <strong>Dan Marino</strong>, l&eacute;gende des Dolphins "
         "qui n'a jamais tenu un ballon de basket en professionnel."),
    ]
    return "".join("  <li>%s</li>\n" % l for l in lignes)


def main():
    maillots = json.loads((RACINE / "jerseys.json").read_text(encoding="utf-8"))
    total = sum(len(v) for v in maillots.values())

    # logos servis depuis logos/, depose a cote de la page sur GitHub Pages
    css, html, js, _ = fragment(False, "14 ao&ucirc;t 2026")
    page = PAGE.replace("__CSS__", css).replace("__HTML__", html).replace("__JS__", js)
    (RACINE / "index.html").write_text(page, encoding="utf-8")

    embed = (EMBED
             .replace("__SRC__", BASE)
             .replace("__H__", str(HAUTEUR))
             .replace("__TOTAL__", str(total))
             .replace("__EQUIPES__", str(len(maillots)))
             .replace("__BOS__", str(len(maillots["BOS"])))
             .replace("__PART__", str(round(100 * len(maillots["BOS"]) / total)))
             .replace("__LAL__", str(len(maillots["LAL"])))
             .replace("__FAITS__", faits(maillots)))
    (RACINE / "embed-wordpress.html").write_text(embed, encoding="utf-8")

    hors = sorted({c for c in embed if ord(c) > 127})
    if hors:
        raise SystemExit("embed-wordpress.html contient du non ASCII : " + " ".join(hors))

    mots = len([m for m in embed.split() if not m.startswith("<")])
    for nom in ("index.html", "embed-wordpress.html"):
        print("%-24s %6.0f Ko" % (nom, (RACINE / nom).stat().st_size / 1024))
    print("\nbloc WordPress : ~%d mots indexables autour de l'iframe" % mots)
    print("URL de l'iframe : %s" % BASE)


if __name__ == "__main__":
    main()
