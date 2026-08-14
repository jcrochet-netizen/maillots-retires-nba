"""Genere le widget « Maillots retires en NBA » a partir de jerseys.json.

Produit trois fichiers :
    apercu.html                    apercu local (ouvrir avec serve.py)
    widget-wordpress.html          a coller dans un bloc HTML, logos lies
    widget-wordpress-inline.html   idem, logos embarques en data-URI

Usage :
    python3 build_widget.py
"""

import base64
import json
import re
from pathlib import Path

from teams import TEAMS, LOGO_BASE, LOGOS_MANQUANTS

RACINE = Path(__file__).parent


# --------------------------------------------------------------------------
# logos
# --------------------------------------------------------------------------

def hex_to_rgb(h):
    h = h.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def _lum(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def logo_pastille_foncee(tri):
    """Certains logos ne sont servis qu'en blanc (Brooklyn) : ils sont prevus
    pour un fond noir et seraient invisibles sur fond clair. On les detecte a
    la couleur plutot que de les traiter en cas particulier."""
    chemin = RACINE / "logos" / (tri + ".svg")
    if not chemin.exists():
        return 0
    couleurs = set(re.findall(r"#[0-9A-Fa-f]{6}|#[0-9A-Fa-f]{3}\b",
                              chemin.read_text(encoding="utf-8")))
    if not couleurs:
        return 0
    return 1 if min(_lum(c) for c in couleurs) > 0.6 else 0


def logo_src(tri, inline):
    """URL du logo : soit un lien vers le fichier, soit une data-URI embarquee."""
    chemin = RACINE / "logos" / (tri + ".svg")
    if tri in LOGOS_MANQUANTS or not chemin.exists():
        return ""
    if not inline:
        return LOGO_BASE + tri + ".svg"
    return "data:image/svg+xml;base64," + base64.b64encode(chemin.read_bytes()).decode()


# --------------------------------------------------------------------------
# donnees injectees dans le script
# --------------------------------------------------------------------------

def js_donnees(inline):
    maillots = json.loads((RACINE / "jerseys.json").read_text(encoding="utf-8"))
    tris = sorted(TEAMS, key=lambda t: TEAMS[t][0])

    # 0 tricode, 1 nom, 2 surnom, 3 conference, 4 couleur claire, 5 rgb clair,
    # 6 couleur sombre, 7 rgb sombre, 8 logo, 9 logo a poser sur pastille foncee
    equipes = [[t, TEAMS[t][0], TEAMS[t][1], TEAMS[t][2],
                TEAMS[t][3], hex_to_rgb(TEAMS[t][3]),
                TEAMS[t][4], hex_to_rgb(TEAMS[t][4]),
                logo_src(t, inline), logo_pastille_foncee(t)]
               for t in tris]

    # 0 numero, 1 joueur, 2 commentaire, 3 categorie, 4 cle de recherche
    listes = {t: [[m["n"], m["p"], m["note"], m["c"], m["k"]] for m in maillots[t]]
              for t in tris}

    # ensure_ascii=True : les accents sortent en \\u00e9. Le fragment colle dans
    # WordPress ne porte pas de <meta charset> a lui ; s'il est relu dans un
    # contexte qui n'annonce pas l'UTF-8, un fichier tout ASCII ne peut pas
    # se transformer en « retirÃ© ».
    compact = lambda o: json.dumps(o, ensure_ascii=True, separators=(",", ":"))
    total = sum(len(v) for v in listes.values())
    return compact(equipes), compact(listes), total


# --------------------------------------------------------------------------
# CSS / HTML / JS
# --------------------------------------------------------------------------

CSS = """<style>
.busa-mr{
  /* palette claire : neutres legerement froids, pour ne pas se battre
     avec les 30 couleurs de franchise qui servent d'accent */
  --mr-ground:#ffffff; --mr-surface:#f4f6f8; --mr-line:#e4e8ed;
  --mr-ink:#15181d; --mr-ink2:#5b636f; --mr-ink3:#8b939f;
  --mr-team:#15181d; --mr-team-rgb:21,24,29;
  /* les logos NBA sont dessines pour un fond clair : sur fond sombre on les
     pose sur une pastille claire, sinon les marques monochromes disparaissent */
  --mr-crest-bg:none; --mr-crest-pad:0;

  max-width:640px; margin:0 auto; background:var(--mr-ground); color:var(--mr-ink);
  border:1px solid var(--mr-line); border-radius:14px; overflow:hidden;
  font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,
    "Helvetica Neue",Arial,sans-serif;
  font-size:16px; line-height:1.45; text-align:left;
  -webkit-font-smoothing:antialiased;
}
.busa-mr *,.busa-mr *::before,.busa-mr *::after{box-sizing:border-box;}
.busa-mr p,.busa-mr h2,.busa-mr h3{margin:0; padding:0;}

@media (prefers-color-scheme:dark){
  :root:not([data-theme="light"]) .busa-mr:not([data-busa-theme="light"]){
    --mr-ground:#101317; --mr-surface:#191d23; --mr-line:#272c34;
    --mr-ink:#e9ecf0; --mr-ink2:#9ba3af; --mr-ink3:#6e7683;
    /* accent neutre, quand aucune franchise n'est choisie : sans lui,
       l'en-tete "Les 30 franchises" resterait noir sur noir */
    --mr-team:#e9ecf0; --mr-team-rgb:233,236,240;
    --mr-crest-bg:#eef1f5; --mr-crest-pad:.26rem;
  }
}
:root[data-theme="dark"] .busa-mr:not([data-busa-theme="light"]){
  --mr-ground:#101317; --mr-surface:#191d23; --mr-line:#272c34;
  --mr-ink:#e9ecf0; --mr-ink2:#9ba3af; --mr-ink3:#6e7683;
  --mr-team:#e9ecf0; --mr-team-rgb:233,236,240;
  --mr-crest-bg:#eef1f5; --mr-crest-pad:.26rem;
}

/* --- en-tete --- */
.busa-mr .mr-head{
  display:flex; gap:.75rem 1rem; align-items:center; justify-content:space-between;
  padding:.95rem 1rem .85rem; border-bottom:1px solid var(--mr-line);
}
.busa-mr .mr-id{display:flex; align-items:center; gap:.65rem; min-width:0;}
.busa-mr .mr-idtxt{min-width:0;}
.busa-mr .mr-eyebrow{
  font-size:.62rem; font-weight:600; letter-spacing:.13em; text-transform:uppercase;
  color:var(--mr-ink3);
}
.busa-mr .mr-title{
  font-size:1.1rem; font-weight:650; letter-spacing:-.015em; line-height:1.2;
  color:var(--mr-ink); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
}
.busa-mr .mr-count{
  flex:none; text-align:right; font-size:.7rem; line-height:1.25; color:var(--mr-ink3);
}
.busa-mr .mr-count b{
  display:block; font-size:1.05rem; font-weight:700; color:var(--mr-team);
  font-variant-numeric:tabular-nums;
}
/* Hauteur des logos donnee en rem, jamais en %. Un "height:100%" sur un
   element de grille ne se resout pas si la piste est en `auto` : le navigateur
   retombe sur la hauteur intrinseque du SVG, qui deborde de la case
   (Houston depassait de 20 px). */

/* ecusson : logo fourni par le site, sinon monogramme aux couleurs du club */
.busa-mr .mr-crest{
  flex:none; display:grid; place-items:center;
  width:2.4rem; height:2.4rem; border-radius:50%;
  background:rgba(var(--mr-team-rgb),.11);
  box-shadow:inset 0 0 0 1px rgba(var(--mr-team-rgb),.22);
  font-size:.62rem; color:var(--mr-team); overflow:hidden;
}
.busa-mr .mr-crest img{width:100%; height:1.9rem; object-fit:contain; display:block;}
.busa-mr .mr-mono{font-weight:750; pointer-events:none;}
.busa-mr .mr-crest.has-logo{
  background:var(--mr-crest-bg,none); box-shadow:none; padding:var(--mr-crest-pad,0);
}
/* logos servis uniquement en blanc : pastille foncee dans les deux themes */
.busa-mr .mr-crest.has-logo.chip-dark{background:#15181d; padding:.26rem;}

/* --- barre de filtres --- */
.busa-mr .mr-bar{
  display:flex; gap:.5rem; align-items:center;
  padding:.6rem 1rem; border-bottom:1px solid var(--mr-line);
}
.busa-mr .mr-all{
  flex:none; font:inherit; font-size:.78rem; font-weight:600; color:var(--mr-ink2);
  background:var(--mr-surface); border:1px solid var(--mr-line); border-radius:999px;
  padding:.34rem .8rem; cursor:pointer; transition:background .15s,color .15s;
}
.busa-mr .mr-all[aria-pressed="true"]{
  background:rgba(var(--mr-team-rgb),.1); color:var(--mr-team);
  border-color:rgba(var(--mr-team-rgb),.3);
}
.busa-mr .mr-search{position:relative; flex:1 1 auto; min-width:0; display:block;}
.busa-mr .mr-search::before{
  content:""; position:absolute; left:.7rem; top:50%; width:.62rem; height:.62rem;
  margin-top:-.42rem; border:1.6px solid var(--mr-ink3); border-radius:50%;
  pointer-events:none;
}
.busa-mr .mr-search::after{
  content:""; position:absolute; left:1.22rem; top:50%; width:.34rem;
  border-top:1.6px solid var(--mr-ink3); transform:rotate(45deg);
  transform-origin:left center; pointer-events:none;
}
.busa-mr input[type="search"]{
  -webkit-appearance:none; appearance:none; width:100%;
  font:inherit; font-size:.82rem; color:var(--mr-ink);
  background:var(--mr-surface); border:1px solid var(--mr-line); border-radius:9px;
  padding:.4rem .7rem .4rem 1.75rem;
}
.busa-mr input[type="search"]::-webkit-search-cancel-button{cursor:pointer;}
.busa-mr input[type="search"]::placeholder{color:var(--mr-ink3);}
.busa-mr input[type="search"]:focus-visible,
.busa-mr .mr-all:focus-visible,
.busa-mr .mr-grid button:focus-visible{
  outline:2px solid var(--mr-team); outline-offset:1px;
}

/* --- grille des 30 franchises --- */
/* minmax(0,1fr) et non 1fr : la taille intrinseque des SVG deborderait la piste */
.busa-mr .mr-grid{
  display:grid; grid-template-columns:repeat(10,minmax(0,1fr)); gap:.15rem;
  padding:.55rem .8rem .65rem; border-bottom:1px solid var(--mr-line);
}
.busa-mr .mr-grid button{
  display:grid; place-items:center; height:2.55rem; padding:.28rem; min-width:0;
  font:inherit; font-size:.56rem; color:var(--mr-ink2);
  background:transparent; border:1px solid transparent; border-radius:9px;
  cursor:pointer; transition:background .15s,border-color .15s,opacity .15s;
}
.busa-mr .mr-grid img{
  width:100%; height:1.7rem; object-fit:contain; display:block; pointer-events:none;
}
/* quand une franchise est selectionnee, les 29 autres passent en retrait */
.busa-mr .mr-grid.is-picked button{opacity:.45;}
.busa-mr .mr-grid button:hover{background:var(--mr-surface); opacity:1;}
.busa-mr .mr-grid button[aria-pressed="true"]{
  opacity:1; background:rgba(var(--mr-team-rgb),.12);
  border-color:rgba(var(--mr-team-rgb),.35);
}
/* pastille claire sous les logos en mode sombre, comme pour l'ecusson */
.busa-mr .mr-grid button.chip{background:var(--mr-crest-bg,none); padding:.36rem;}
.busa-mr .mr-grid button.chip-dark{background:#15181d; padding:.36rem;}
.busa-mr .mr-grid button.chip-dark[aria-pressed="true"]{border-color:rgba(var(--mr-team-rgb),.55);}

/* --- liste --- */
.busa-mr .mr-list{
  max-height:min(62vh,34rem); overflow-y:auto; overscroll-behavior:contain;
  scrollbar-width:thin; scrollbar-color:var(--mr-line) transparent;
}
.busa-mr .mr-list::-webkit-scrollbar{width:8px;}
.busa-mr .mr-list::-webkit-scrollbar-thumb{background:var(--mr-line); border-radius:4px;}

/* en-tete de franchise, uniquement en vue "toutes les franchises" */
.busa-mr .mr-grp{
  position:sticky; top:0; z-index:1; display:flex; align-items:center; gap:.5rem;
  padding:.5rem 1rem .35rem; background:var(--mr-ground);
}
.busa-mr .mr-grp span{
  flex:none; width:1.15rem; height:1.15rem; display:grid; place-items:center;
  border-radius:3px;
}
.busa-mr .mr-grp img{width:100%; height:1rem; object-fit:contain; display:block;}
.busa-mr .mr-grp span.chip{background:var(--mr-crest-bg,none);}
.busa-mr .mr-grp span.chip-dark{background:#15181d; padding:1px;}
.busa-mr .mr-grp h3{
  font-size:.7rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase;
  color:var(--mr-team);
}
.busa-mr .mr-grp em{
  margin-left:auto; font-style:normal; font-size:.68rem; color:var(--mr-ink3);
  font-variant-numeric:tabular-nums;
}

.busa-mr .mr-j{
  display:grid; grid-template-columns:2.65rem 1fr; align-items:center; gap:.7rem;
  padding:.4rem 1rem; border-top:1px solid var(--mr-line);
}
.busa-mr .mr-grp + .mr-j{border-top:0;}
.busa-mr .mr-num{
  display:grid; place-items:center; height:1.85rem; border-radius:7px;
  background:rgba(var(--mr-team-rgb),.12); color:var(--mr-team);
  font-size:.95rem; font-weight:750; letter-spacing:-.02em;
  font-variant-numeric:tabular-nums;
}
.busa-mr .mr-num.is-long{font-size:.72rem;}
.busa-mr .mr-who{min-width:0;}
.busa-mr .mr-p{
  display:flex; align-items:baseline; gap:.4rem;
  font-size:.9rem; font-weight:550; color:var(--mr-ink);
}
.busa-mr .mr-p b{
  min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;
  font-weight:inherit;
}
.busa-mr .mr-n{
  display:block; font-size:.72rem; line-height:1.35; color:var(--mr-ink3);
}
.busa-mr mark{background:rgba(var(--mr-team-rgb),.22); color:inherit; border-radius:3px;}

.busa-mr .mr-tag{
  flex:none; padding:.03rem .3rem;
  font-size:.58rem; font-weight:650; letter-spacing:.05em; text-transform:uppercase;
  color:var(--mr-ink2); background:var(--mr-surface);
  border:1px solid var(--mr-line); border-radius:4px;
}
.busa-mr .mr-empty{
  padding:2.2rem 1.5rem; text-align:center; color:var(--mr-ink3); font-size:.85rem;
}
.busa-mr .mr-empty b{display:block; color:var(--mr-ink2); font-size:.95rem; margin-bottom:.2rem;}

/* --- note de bas de widget --- */
.busa-mr .mr-note{
  padding:.65rem 1rem .75rem; border-top:1px solid var(--mr-line);
  background:var(--mr-surface);
  font-size:.7rem; line-height:1.5; color:var(--mr-ink3);
}
.busa-mr .mr-note b{color:var(--mr-ink2); font-weight:600;}
.busa-mr .mr-note a{color:inherit; text-decoration:underline;}

.busa-mr .mr-sr{
  position:absolute; width:1px; height:1px; padding:0; margin:-1px;
  overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap; border:0;
}

/* mobile : 6 colonnes de logos au lieu de 10, le reste suit */
@media (max-width:430px){
  .busa-mr .mr-grid{grid-template-columns:repeat(6,minmax(0,1fr)); gap:.1rem;}
  /* 6 colonnes = 5 rangees au lieu de 3 : on resserre les cases et la liste
     pour que l'ensemble reste manoeuvrable sur un ecran de telephone */
  .busa-mr .mr-grid button{height:2.25rem;}
  .busa-mr .mr-grid img{height:1.5rem;}
  .busa-mr .mr-list{max-height:min(55vh,30rem);}
  .busa-mr .mr-title{font-size:1rem;}
  .busa-mr .mr-p{font-size:.86rem;}
  .busa-mr .mr-j{grid-template-columns:2.4rem 1fr; gap:.55rem;}
}
@media (prefers-reduced-motion:reduce){
  .busa-mr *{transition:none !important;}
}
</style>"""


HTML = """<div class="busa-mr" id="busaMr">
  <div class="mr-head">
    <div class="mr-id">
      <span class="mr-crest" id="mrCrest" aria-hidden="true">NBA</span>
      <div class="mr-idtxt">
        <p class="mr-eyebrow">Maillots retir&eacute;s en NBA</p>
        <h2 class="mr-title" id="mrName">Les 30 franchises</h2>
      </div>
    </div>
    <p class="mr-count"><b id="mrN">0</b><span id="mrNlbl">num&eacute;ros</span></p>
  </div>

  <div class="mr-bar">
    <button type="button" class="mr-all" id="mrAll" aria-pressed="true">Toutes</button>
    <label class="mr-search">
      <span class="mr-sr">Rechercher un joueur</span>
      <input type="search" id="mrQ" placeholder="Rechercher un joueur&hellip;"
             autocomplete="off" spellcheck="false">
    </label>
  </div>

  <div class="mr-grid" id="mrGrid" role="group" aria-label="Filtrer par franchise"></div>

  <div class="mr-list" id="mrList" aria-live="polite"></div>

  <p class="mr-note">
    Seules les banni&egrave;res portant un <b>num&eacute;ro</b> sont list&eacute;es : les hommages
    sans num&eacute;ro (Ted&nbsp;Turner &agrave; Atlanta, Phil&nbsp;Jackson &agrave; Chicago,
    Chick&nbsp;Hearn aux Lakers&hellip;) n'y figurent pas. Certains num&eacute;ros ne sont pas
    des num&eacute;ros de maillot mais un total de victoires d'entra&icirc;neur
    (613&nbsp;Red&nbsp;Holzman, 1&nbsp;221&nbsp;Jerry&nbsp;Sloan&hellip;). Depuis 2022, le
    <b>6 de Bill&nbsp;Russell</b> est retir&eacute; dans toute la ligue : aucun nouveau
    joueur ne peut le porter. Liste &agrave; jour au __MAJ__.
  </p>
</div>"""


JS = """<script>
(function(){
  var TEAMS=__TEAMS__;
  var J=__JERSEYS__;

  var root=document.getElementById('busaMr');
  if(!root||root.dataset.mrReady)return;
  root.dataset.mrReady='1';

  var grid=document.getElementById('mrGrid'), list=document.getElementById('mrList');
  var allBtn=document.getElementById('mrAll'), q=document.getElementById('mrQ');
  var current='';          // tricode selectionne, '' = toutes les franchises
  var query='';            // recherche en cours, prioritaire sur la franchise

  function idx(tri){for(var i=0;i<TEAMS.length;i++){if(TEAMS[i][0]===tri)return i;}return -1;}

  function isDark(){
    var de=document.documentElement;
    if(root.getAttribute('data-busa-theme')==='light') return false;
    if(de.getAttribute('data-theme')==='dark') return true;
    if(de.getAttribute('data-theme')==='light') return false;
    return window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  // couleur d'accent : celle de la franchise choisie, sinon le neutre du widget
  function couleurs(t,dark){
    if(!t) return dark?['#e9ecf0','233,236,240']:['#15181d','21,24,29'];
    return dark?[t[6],t[7]]:[t[4],t[5]];
  }

  function accent(el,t){
    var c=couleurs(t,isDark());
    el.style.setProperty('--mr-team',c[0]);
    el.style.setProperty('--mr-team-rgb',c[1]);
  }

  function logo(t,cls){
    // le logo peut manquer ou ne pas charger : on retombe sur le tricode
    if(!t[8]) return null;
    var img=new Image();
    img.alt=''; img.loading='lazy'; img.decoding='async'; img.src=t[8];
    if(cls) img.className=cls;
    return img;
  }

  function monogramme(t){
    var s=document.createElement('span');
    s.className='mr-mono'; s.textContent=t[0];
    return s;
  }

  // --- grille des 30 franchises ---
  TEAMS.forEach(function(t){
    var b=document.createElement('button');
    b.type='button'; b.setAttribute('data-t',t[0]);
    b.setAttribute('aria-pressed','false');
    b.setAttribute('aria-label',t[1]); b.title=t[1];
    var img=logo(t);
    if(img){
      b.className=t[9]?'chip-dark':'chip';
      img.onerror=function(){b.className=''; b.textContent=''; b.appendChild(monogramme(t));};
      b.appendChild(img);
    } else {
      b.appendChild(monogramme(t));
    }
    grid.appendChild(b);
  });

  function texteAvecMarque(txt,cle){
    // surligne la portion trouvee, en comparant sur la version sans accents.
    // "Petrovic" et "Petrovi\\u0107" ont la meme longueur : les index se
    // reportent tels quels. Par prudence on ne surligne pas si ce n'est pas le cas.
    var frag=document.createDocumentFragment();
    var p=query?cle.indexOf(query):-1;
    if(p<0||txt.length!==cle.length){
      frag.appendChild(document.createTextNode(txt));
      return frag;
    }
    frag.appendChild(document.createTextNode(txt.slice(0,p)));
    var m=document.createElement('mark');
    m.textContent=txt.slice(p,p+query.length);
    frag.appendChild(m);
    frag.appendChild(document.createTextNode(txt.slice(p+query.length)));
    return frag;
  }

  var LIBELLES={coach:'entra\\u00eeneur',hommage:'hommage',fans:'fans'};

  function ligne(m){
    var row=document.createElement('div'); row.className='mr-j';
    var n=document.createElement('span');
    n.className='mr-num'+(m[0].length>2?' is-long':'');
    n.textContent=m[0].length>3?m[0].slice(0,-3)+'\\u202f'+m[0].slice(-3):m[0];
    row.appendChild(n);

    var who=document.createElement('div'); who.className='mr-who';
    var p=document.createElement('p'); p.className='mr-p';
    var b=document.createElement('b'); b.appendChild(texteAvecMarque(m[1],m[4]));
    p.appendChild(b);
    if(LIBELLES[m[3]]){
      var tag=document.createElement('span');
      tag.className='mr-tag'; tag.textContent=LIBELLES[m[3]];
      p.appendChild(tag);
    }
    who.appendChild(p);
    if(m[2]){
      var note=document.createElement('span'); note.className='mr-n'; note.textContent=m[2];
      who.appendChild(note);
    }
    row.appendChild(who);
    return row;
  }

  function groupe(t,maillots){
    var frag=document.createDocumentFragment();
    var h=document.createElement('div'); h.className='mr-grp';
    accent(h,t);
    var s=document.createElement('span');
    var img=logo(t);
    if(img){s.className=t[9]?'chip-dark':'chip'; s.appendChild(img);}
    h.appendChild(s);
    var titre=document.createElement('h3'); titre.textContent=t[1]; h.appendChild(titre);
    var cpt=document.createElement('em');
    cpt.textContent=maillots.length+(maillots.length>1?' num\\u00e9ros':' num\\u00e9ro');
    h.appendChild(cpt);
    frag.appendChild(h);
    maillots.forEach(function(m){
      var r=ligne(m); accent(r,t); frag.appendChild(r);
    });
    return frag;
  }

  function vide(titre,txt){
    var d=document.createElement('div'); d.className='mr-empty';
    var b=document.createElement('b'); b.textContent=titre; d.appendChild(b);
    d.appendChild(document.createTextNode(txt));
    return d;
  }

  function rendu(){
    var t=current?TEAMS[idx(current)]:null;
    accent(root,t);

    // en-tete
    var crest=document.getElementById('mrCrest');
    var repli=function(txt){
      crest.className='mr-crest'; crest.textContent='';
      var s=document.createElement('span');
      s.className='mr-mono'; s.textContent=txt;
      crest.appendChild(s);
    };
    crest.className='mr-crest'; crest.textContent='';
    if(t&&t[8]){
      var img=logo(t);
      img.onerror=function(){repli(t[0]);};
      crest.className='mr-crest has-logo'+(t[9]?' chip-dark':'');
      crest.appendChild(img);
    } else {
      repli(t?t[0]:'NBA');
    }
    document.getElementById('mrName').textContent=
      query?'R\\u00e9sultats pour \\u00ab\\u202f'+q.value.trim()+'\\u202f\\u00bb'
           :(t?t[1]:'Les 30 franchises');

    // etat des filtres
    allBtn.setAttribute('aria-pressed',(!current&&!query)?'true':'false');
    grid.className='mr-grid'+(current?' is-picked':'');
    var boutons=grid.children;
    for(var i=0;i<boutons.length;i++){
      boutons[i].setAttribute('aria-pressed',
        boutons[i].getAttribute('data-t')===current?'true':'false');
    }

    // corps
    list.textContent='';
    var total=0;
    TEAMS.forEach(function(eq){
      if(!query&&current&&eq[0]!==current) return;
      var maillots=J[eq[0]].filter(function(m){
        return !query||m[4].indexOf(query)>=0;
      });
      if(!maillots.length) return;
      total+=maillots.length;
      // en vue franchise unique, le nom est deja dans l'en-tete
      if(!query&&current){
        maillots.forEach(function(m){var r=ligne(m); accent(r,eq); list.appendChild(r);});
      } else {
        list.appendChild(groupe(eq,maillots));
      }
    });

    if(!total){
      if(query){
        list.appendChild(vide('Aucun r\\u00e9sultat',
          'Aucun joueur ne correspond \\u00e0 cette recherche.'));
      } else {
        list.appendChild(vide('Aucun maillot retir\\u00e9',
          'Les Clippers sont la seule franchise NBA \\u00e0 n\\u2019avoir retir\\u00e9 '+
          'aucun num\\u00e9ro : trop jeune, elle n\\u2019a pas encore vu partir '+
          'de joueur embl\\u00e9matique.'));
      }
    }
    document.getElementById('mrN').textContent=total;
    document.getElementById('mrNlbl').textContent=
      query?(total>1?'r\\u00e9sultats':'r\\u00e9sultat')
           :(total>1?'num\\u00e9ros':'num\\u00e9ro');
    list.scrollTop=0;
  }

  // --- interactions ---
  grid.addEventListener('click',function(e){
    var b=e.target.closest?e.target.closest('button'):null;
    if(!b||!grid.contains(b))return;
    var tri=b.getAttribute('data-t');
    current=(current===tri)?'':tri;
    query=''; q.value='';
    rendu();
  });

  allBtn.addEventListener('click',function(){
    current=''; query=''; q.value=''; rendu();
  });

  var minuteur;
  q.addEventListener('input',function(){
    clearTimeout(minuteur);
    minuteur=setTimeout(function(){
      // recherche sans accents ni casse : "petrovic" trouve Petrovi\\u0107
      var v=q.value.trim().toLowerCase();
      v=v.normalize?v.normalize('NFD').replace(/[\\u0300-\\u036f]/g,''):v;
      query=v.length>=2?v:'';
      rendu();
    },140);
  });

  // ouvre directement sur une franchise : ?team=LAL dans l'iframe,
  // #LAL quand le widget est colle dans la page
  function depuisURL(){
    var p=/[?&]team=([A-Za-z]{3})/.exec(location.search);
    var h=(p?p[1]:(location.hash||'').replace('#','')).toUpperCase();
    if(idx(h)>=0&&h!==current){current=h; query=''; q.value=''; rendu();}
  }
  window.addEventListener('hashchange',depuisURL);

  if(window.matchMedia){
    var mq=window.matchMedia('(prefers-color-scheme: dark)');
    var maj=function(){rendu();};
    if(mq.addEventListener) mq.addEventListener('change',maj);
    else if(mq.addListener) mq.addListener(maj);
  }

  rendu();
  depuisURL();
})();
</script>"""


PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Maillots retir&eacute;s en NBA &mdash; widget BasketUSA</title>
<style>
  body{margin:0; padding:2.5rem 1rem; background:#fbfcfd;
       font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;}
  @media (prefers-color-scheme:dark){body{background:#0a0c0f;}}
</style>
__CSS__
</head>
<body>
__HTML__
__JS__
</body>
</html>
"""


def fragment(inline, maj):
    """Renvoie (css, html, js, nombre de maillots)."""
    equipes, listes, total = js_donnees(inline)
    html = HTML.replace("__MAJ__", maj)
    js = JS.replace("__TEAMS__", equipes).replace("__JERSEYS__", listes)
    return CSS, html, js, total


def main():
    maj = "14 ao&ucirc;t 2026"

    css, html, js, total = fragment(False, maj)
    (RACINE / "widget-wordpress.html").write_text(
        "\n\n".join([css, html, js]) + "\n", encoding="utf-8")

    _, _, js_inline, _ = fragment(True, maj)
    (RACINE / "widget-wordpress-inline.html").write_text(
        "\n\n".join([css, html, js_inline]) + "\n", encoding="utf-8")

    page = PAGE.replace("__CSS__", css).replace("__HTML__", html).replace("__JS__", js)
    (RACINE / "apercu.html").write_text(page, encoding="utf-8")

    for nom in ("apercu.html", "widget-wordpress.html", "widget-wordpress-inline.html"):
        poids = (RACINE / nom).stat().st_size / 1024
        print("%-32s %6.0f Ko" % (nom, poids))

    # les deux fragments doivent rester lisibles quel que soit l'encodage annonce
    for nom in ("widget-wordpress.html", "widget-wordpress-inline.html"):
        texte = (RACINE / nom).read_text(encoding="utf-8")
        hors = sorted({c for c in texte if ord(c) > 127})
        if hors:
            raise SystemExit("%s contient des caracteres non ASCII : %s"
                             % (nom, " ".join(hors)))

    print("\n%d maillots numerotes, 30 franchises" % total)


if __name__ == "__main__":
    main()
