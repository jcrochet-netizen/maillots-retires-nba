"""Genere la version SANS JavaScript du widget « Maillots retires en NBA ».

Le filtre par franchise repose sur un groupe de boutons radio caches : chaque
logo est un <label>, et les regles `#radio:checked ~ ...` montrent le bloc
correspondant. Aucun script, uniquement du HTML et du CSS — ce qui reste
affichable la ou WordPress n'execute pas les <script> colles dans un bloc.

Deux consequences assumees, impossibles a reproduire en CSS :
    - pas de recherche par joueur ;
    - pas d'ouverture directe sur une franchise via l'ancre #LAL.

Les logos passent en background-image declaree une seule fois par franchise :
en version embarquee, une balise <img> par emplacement repeterait trois fois
la meme data-URI et le fichier depasserait 700 Ko.

Produit :
    widget-wordpress-sans-js.html          logos embarques, rien a deposer
    widget-wordpress-sans-js-lie.html      logos servis a part, via LOGO_BASE

Usage :
    python3 build_widget_nojs.py
"""

import json
from pathlib import Path

from build_widget import CSS, hex_to_rgb, logo_src
from teams import TEAMS

RACINE = Path(__file__).parent

# prefixe des identifiants : ils doivent etre uniques dans toute la page
ID = "busamr-"
GROUPE = "busa-mr-franchise"

LIBELLES = {"coach": "entraîneur", "hommage": "hommage", "fans": "fans"}


def esc(txt):
    """Texte -> HTML tout ASCII (le fragment n'a pas de <meta charset>)."""
    txt = txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return "".join(c if ord(c) < 128 else "&#%d;" % ord(c) for c in txt)


def couleurs(tri):
    """Les quatre variables de couleur d'une franchise, en style inline.

    Deux jeux, clair et sombre : une propriete personnalisee ne peut pas etre
    basculee par media query depuis un attribut style, donc on declare les
    deux et le CSS choisit lequel alimente --mr-team."""
    clair, sombre = TEAMS[tri][3], TEAMS[tri][4]
    return ("--c-l:%s;--c-lr:%s;--c-d:%s;--c-dr:%s"
            % (clair, hex_to_rgb(clair), sombre, hex_to_rgb(sombre)))


def compte(n):
    return "%d num&eacute;ro%s" % (n, "s" if n > 1 else "")


def a_un_logo(tri):
    return bool(logo_src(tri, False))


def marque(tri):
    """Le fond du logo, ou le tricode si la franchise n'a pas de logo utilisable."""
    if a_un_logo(tri):
        return '<span class="mr-logo lg-%s"></span>' % tri
    return '<span class="mr-mono">%s</span>' % tri


# --------------------------------------------------------------------------
# CSS propre a la version sans script
# --------------------------------------------------------------------------

CSS_BASE = """
/* ==== version sans JavaScript ============================================
   Le filtre est un groupe de boutons radio caches ; chaque logo est le
   <label> de son bouton. Tout ce qui suit ne fait que montrer ou cacher.   */

.busa-mr .mr-r{
  position:absolute; width:1px; height:1px; margin:-1px; padding:0;
  overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; border:0;
}
.busa-mr label{display:block; margin:0; padding:0;}

/* les logos sont des fonds : declares une fois par franchise, ils servent a
   trois endroits (grille, ecusson, en-tete de groupe) sans se repeter */
.busa-mr .mr-logo{
  display:block; width:100%; height:1.7rem;
  background-repeat:no-repeat; background-position:center; background-size:contain;
}
.busa-mr .mr-crest .mr-logo{height:1.9rem;}
.busa-mr .mr-grp .mr-logo{height:1rem;}

/* --- en-tetes : un par franchise, un seul visible a la fois --- */
.busa-mr .mr-head{display:none;}

/* --- barre au-dessus de la grille --- */
.busa-mr .mr-bar label{
  flex:none; font-size:.78rem; font-weight:600; color:var(--mr-ink2);
  background:var(--mr-surface); border:1px solid var(--mr-line); border-radius:999px;
  padding:.34rem .8rem; cursor:pointer; transition:background .15s,color .15s;
}
.busa-mr .mr-bar em{
  margin-left:auto; font-style:normal; font-size:.72rem; color:var(--mr-ink3);
}

/* --- grille des 30 franchises --- */
.busa-mr .mr-grid label{
  display:grid; place-items:center; height:2.55rem; padding:.28rem; min-width:0;
  font-size:.56rem; color:var(--mr-ink2);
  border:1px solid transparent; border-radius:9px; cursor:pointer;
  transition:background .15s,border-color .15s,opacity .15s;
}
.busa-mr .mr-grid label:hover{background:var(--mr-surface); opacity:1;}
.busa-mr .mr-grid label.chip{background:var(--mr-crest-bg,none); padding:.36rem;}

/* --- couleur d'accent portee par le bloc, heritee par ses lignes --- */
.busa-mr .mr-tc{--mr-team:var(--c-l); --mr-team-rgb:var(--c-lr);}
@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]) .busa-mr:not([data-busa-theme="light"]) .mr-tc{
    --mr-team:var(--c-d); --mr-team-rgb:var(--c-dr);
  }
}
:root[data-theme="dark"] .busa-mr:not([data-busa-theme="light"]) .mr-tc{
  --mr-team:var(--c-d); --mr-team-rgb:var(--c-dr);
}

/* --- une seule regle pour les 30 : des qu'une franchise est choisie,
       "Toutes" n'est plus coche, les autres logos passent en retrait
       et les en-tetes de groupe deviennent redondants --- */
.busa-mr #__ALL__:not(:checked) ~ .mr-wrap .mr-grid label{opacity:.45;}
.busa-mr #__ALL__:not(:checked) ~ .mr-wrap .mr-grp{display:none;}
.busa-mr #__ALL__:checked ~ .mr-wrap .mr-bar label{
  background:rgba(var(--mr-team-rgb),.1); color:var(--mr-team);
  border-color:rgba(var(--mr-team-rgb),.3);
}
.busa-mr #__ALL__:checked ~ .mr-wrap .h-ALL{display:flex;}
.busa-mr #__ALL__:focus-visible ~ .mr-wrap .mr-bar label{
  outline:2px solid var(--mr-team); outline-offset:2px;
}
"""

# Quatre regles par franchise. Repetitif, mais c'est exactement ce que gzip
# compresse le mieux : les 120 regles pesent 1,3 Ko une fois compressees.
REGLES = """
.busa-mr #%(id)s:checked ~ .mr-wrap .h-%(t)s{display:flex;}
.busa-mr #%(id)s:checked ~ .mr-wrap .mr-blk:not(.t-%(t)s){display:none;}
.busa-mr #%(id)s:checked ~ .mr-wrap label[for="%(id)s"]{
  opacity:1; background:rgba(var(--mr-team-rgb),.12);
  border-color:rgba(var(--mr-team-rgb),.35);
}
.busa-mr #%(id)s:focus-visible ~ .mr-wrap label[for="%(id)s"]{
  outline:2px solid var(--mr-team); outline-offset:1px;
}"""


def css(inline):
    """CSS commun + regles de bascule + fonds des 30 logos."""
    morceaux = [CSS_BASE.replace("__ALL__", ID + "ALL")]

    for tri in sorted(TEAMS):
        morceaux.append(REGLES % {"id": ID + tri, "t": tri})

    morceaux.append("\n/* fonds des logos : une seule declaration par franchise */")
    for tri in sorted(TEAMS):
        src = logo_src(tri, inline)
        if src:
            morceaux.append('.busa-mr .lg-%s{background-image:url("%s");}' % (tri, src))

    return "\n".join(morceaux)


# --------------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------------

def en_tete(tri, nombre):
    """Un en-tete par franchise ; le CSS n'en laisse qu'un visible."""
    if tri == "ALL":
        crest = '<span class="mr-crest" aria-hidden="true">NBA</span>'
        titre, classe, style = "Les 30 franchises", "h-ALL", ""
    else:
        crest = ('<span class="mr-crest%s" aria-hidden="true">%s</span>'
                 % (" has-logo" if a_un_logo(tri) else "", marque(tri)))
        titre = TEAMS[tri][0]
        classe, style = "h-%s mr-tc" % tri, ' style="%s"' % couleurs(tri)

    return (
        '  <div class="mr-head %s"%s>\n'
        '    <div class="mr-id">%s\n'
        '      <div class="mr-idtxt">\n'
        '        <p class="mr-eyebrow">Maillots retir&eacute;s en NBA</p>\n'
        '        <h2 class="mr-title">%s</h2>\n'
        '      </div>\n'
        '    </div>\n'
        '    <p class="mr-count"><b>%d</b>%s</p>\n'
        '  </div>\n'
        % (classe, style, crest, esc(titre), nombre,
           "num&eacute;ros" if nombre > 1 else "num&eacute;ro")
    )


def ligne(maillot):
    numero, joueur = maillot["n"], maillot["p"]
    note, categorie = maillot["note"], maillot["c"]
    long_ = " is-long" if len(numero) > 2 else ""
    affiche = (numero[:-3] + "&#8239;" + numero[-3:]) if len(numero) > 3 else numero

    tag = ""
    if LIBELLES.get(categorie):
        tag = '<span class="mr-tag">%s</span>' % esc(LIBELLES[categorie])
    bas = '<span class="mr-n">%s</span>' % esc(note) if note else ""

    return ('    <div class="mr-j"><span class="mr-num%s">%s</span>'
            '<div class="mr-who"><p class="mr-p"><b>%s</b>%s</p>%s</div></div>\n'
            % (long_, affiche, esc(joueur), tag, bas))


def bloc(tri, maillots):
    """Le bloc d'une franchise : son en-tete de groupe puis ses lignes."""
    out = ['  <div class="mr-blk t-%s mr-tc" style="%s">\n' % (tri, couleurs(tri))]
    ecusson = ('<span class="chip"><span class="mr-logo lg-%s"></span></span>' % tri
               if a_un_logo(tri) else "")
    out.append('    <div class="mr-grp">%s<h3>%s</h3><em>%s</em></div>\n'
               % (ecusson, esc(TEAMS[tri][0]), compte(len(maillots))))

    if maillots:
        out += [ligne(m) for m in maillots]
    else:
        # Les Clippers : on le dit au lieu de laisser un blanc
        out.append('    <div class="mr-j"><span class="mr-num">&mdash;</span>'
                   '<div class="mr-who"><p class="mr-p"><b>Aucun maillot retir&eacute;'
                   '</b></p><span class="mr-n">Seule franchise NBA dans ce cas : trop '
                   'jeune, elle n&rsquo;a pas encore vu partir de joueur '
                   'embl&eacute;matique.</span></div></div>\n')

    out.append('  </div>\n')
    return "".join(out)


NOTE = """  <p class="mr-note">
    Seules les banni&egrave;res portant un <b>num&eacute;ro</b> sont list&eacute;es : les hommages
    sans num&eacute;ro (Ted&nbsp;Turner &agrave; Atlanta, Phil&nbsp;Jackson &agrave; Chicago,
    Chick&nbsp;Hearn aux Lakers&hellip;) n'y figurent pas. Certains num&eacute;ros ne sont pas
    des num&eacute;ros de maillot mais un total de victoires d'entra&icirc;neur
    (613&nbsp;Red&nbsp;Holzman, 1&nbsp;221&nbsp;Jerry&nbsp;Sloan&hellip;). Depuis 2022, le
    <b>6 de Bill&nbsp;Russell</b> est retir&eacute; dans toute la ligue : aucun nouveau
    joueur ne peut le porter. Liste &agrave; jour au __MAJ__.
  </p>
"""


def html(maj):
    maillots = json.loads((RACINE / "jerseys.json").read_text(encoding="utf-8"))
    tris = sorted(TEAMS, key=lambda t: TEAMS[t][0])
    total = sum(len(maillots[t]) for t in tris)

    out = ['<div class="busa-mr">\n']

    # les boutons radio d'abord : le CSS ne sait remonter qu'aux freres suivants
    out.append('  <input class="mr-r" type="radio" name="%s" id="%sALL" checked>\n'
               % (GROUPE, ID))
    for tri in tris:
        out.append('  <input class="mr-r" type="radio" name="%s" id="%s%s">\n'
                   % (GROUPE, ID, tri))

    out.append('\n  <div class="mr-wrap">\n')
    out.append(en_tete("ALL", total))
    for tri in tris:
        out.append(en_tete(tri, len(maillots[tri])))

    out.append('\n  <div class="mr-bar">\n'
               '    <label for="%sALL">Toutes</label>\n'
               '    <em>Choisissez une franchise ci-dessous</em>\n'
               '  </div>\n\n' % ID)

    out.append('  <div class="mr-grid">\n')
    for tri in tris:
        out.append('    <label for="%s%s" class="%s mr-tc" style="%s" title="%s">'
                   '%s<span class="mr-sr">%s</span></label>\n'
                   % (ID, tri, "chip" if a_un_logo(tri) else "",
                      couleurs(tri), esc(TEAMS[tri][0]),
                      marque(tri), esc(TEAMS[tri][0])))
    out.append('  </div>\n\n')

    out.append('  <div class="mr-list">\n')
    for tri in tris:
        out.append(bloc(tri, maillots[tri]))
    out.append('  </div>\n\n')

    out.append(NOTE.replace("__MAJ__", maj))
    out.append('  </div>\n</div>')
    return "".join(out), total


def main():
    maj = "14 ao&ucirc;t 2026"
    corps, total = html(maj)

    for nom, inline in (("widget-wordpress-sans-js.html", True),
                        ("widget-wordpress-sans-js-lie.html", False)):
        feuille = CSS[:-len("</style>")] + css(inline) + "\n</style>"
        chemin = RACINE / nom
        chemin.write_text(feuille + "\n\n" + corps + "\n", encoding="utf-8")

        texte = chemin.read_text(encoding="utf-8")
        hors = sorted({c for c in texte if ord(c) > 127})
        if hors:
            raise SystemExit("%s contient des caracteres non ASCII : %s"
                             % (nom, " ".join(hors)))
        print("%-34s %6.0f Ko" % (nom, chemin.stat().st_size / 1024))

    print("\n%d maillots numerotes, 30 franchises, zero ligne de JavaScript" % total)


if __name__ == "__main__":
    main()
