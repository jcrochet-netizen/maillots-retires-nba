"""Lit l'article Wikipedia (wikitexte brut) et produit jerseys.json.

Regle demandee : on ne garde que les lignes portant un numero. Les bannieres
sans numero (Ted Turner a Atlanta, Phil Jackson a Chicago, Chick Hearn aux
Lakers, les micros de Philadelphie et de Seattle...) sont ecartees, mais
comptees et listees en fin d'execution pour verification.

Usage :
    python3 parse_wiki.py [--fetch]

--fetch retelecharge source-wikipedia.txt depuis fr.wikipedia.org.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

from teams import TEAMS, WIKI_SECTION_TO_TRI

RACINE = Path(__file__).parent
SOURCE = RACINE / "source-wikipedia.txt"
SORTIE = RACINE / "jerseys.json"
URL = "https://fr.wikipedia.org/w/index.php?title=Maillots_retir%C3%A9s_en_NBA&action=raw"

# Categories affichees sous forme de pastille a cote du nom.
# Un maillot sans categorie est un maillot de joueur, le cas normal.
JOUEUR, ENTRAINEUR, HOMMAGE, FANS = "", "coach", "hommage", "fans"

# Lignes que le parseur ne peut pas deviner : formulation inhabituelle sur
# Wikipedia (pas de lien, nom noye dans une phrase, numero qui n'est pas un
# numero de maillot). Cle : (tricode, numero tel qu'ecrit).
CAS_PARTICULIERS = {
    # Wikipedia ecrit « Christopher Wallace plus connu sous le nom de... » :
    # le premier lien de la ligne n'est pas le nom a afficher.
    ("BKN", "72"): ("The Notorious B.I.G.", HOMMAGE,
                    "Rappeur de Brooklyn, en hommage à sa carrière"),
    # Trois franchises ont retire le 6 pour leur public : aucun lien a extraire.
    ("NOP", "6"): ("Les fans", FANS, "Le sixième homme"),
    ("ORL", "6"): ("Les fans", FANS, "Le sixième homme"),
    ("SAC", "6"): ("Les fans", FANS, "Le sixième homme"),
}

# Commentaires reecrits : phrases trop longues pour une ligne de widget, ou
# coquille de l'article. Cle : (tricode, numero, nom du joueur).
NOTES_REECRITES = {
    ("NOP", "7", "Pete Maravich"):
        "Star des Jazz de La Nouvelle-Orléans et de LSU, honoré au premier "
        "match des Hornets en Louisiane",
    ("CLE", "22", "Larry Nance"):
        "Réattribué à son fils Larry Nance Jr. à son arrivée à Cleveland",
    ("BOS", "2", "Arnold « Red » Auerbach"):
        "En mémoire de son rôle de n°2 de la franchise derrière Walter Brown",
}

# Phrase d'introduction du sous-groupe des Lakers, raccourcie pour l'affichage.
CONTEXTE_REECRIT = {
    "Les Lakers": "Bannière d'honneur, ère Minneapolis",
}

# Numeros qui ne sont pas des numeros de maillot mais un total de victoires
# ou une annee de titre : le widget les signale pour ne pas induire en erreur.
NON_MAILLOTS = {
    ("DEN", "432"), ("IND", "529"), ("NYK", "613"), ("PHX", "832"),
    ("UTA", "1221"), ("POR", "77"), ("DET", "2"),
}


def sans_accents(txt):
    """Cle de recherche insensible aux accents ('Petrovic' trouve Petrovic)."""
    plat = unicodedata.normalize("NFD", txt)
    return "".join(c for c in plat if unicodedata.category(c) != "Mn").lower()


def enlever_refs(txt):
    txt = re.sub(r"<ref[^>]*/>", "", txt)
    precedent = None
    while precedent != txt:
        precedent = txt
        txt = re.sub(r"<ref[^>]*>.*?</ref>", "", txt, flags=re.S)
    return txt


def texte_lien(lien):
    """[[Sam Jones (basket-ball)|Sam Jones]] -> Sam Jones."""
    return lien.split("|")[-1] if "|" in lien else lien


def aplatir(txt):
    """Wikitexte -> texte brut lisible."""
    txt = re.sub(r"\[\[([^\]]+)\]\]", lambda m: texte_lien(m.group(1)), txt)
    txt = re.sub(r"\{\{[^}]*\}\}", "", txt)
    txt = txt.replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", txt).strip()


def nettoyer_note(txt):
    """Normalise le commentaire qui suit le nom du joueur."""
    note = aplatir(txt).strip(" .,;:-–—")
    note = note.strip("()").strip()
    if not note:
        return ""
    # Wikipedia ecrit indifferemment « en hommage a... » ou « En hommage a... »
    return note[0].upper() + note[1:]


def categorie(note, tri, numero):
    """Deduit la pastille a afficher a partir du commentaire Wikipedia."""
    if (tri, numero) in NON_MAILLOTS:
        return ENTRAINEUR
    bas = sans_accents(note)
    if "entraineur" in bas or "coach" in bas:
        return ENTRAINEUR
    if "proprietaire" in bas or "fondateur" in bas or "hommage" in bas:
        return HOMMAGE
    return JOUEUR


def lire_section(tri, corps):
    """Renvoie (maillots gardes, lignes ecartees faute de numero)."""
    gardes, ecartes = [], []
    contexte = ""  # phrase d'introduction d'un sous-groupe (bannieres Minneapolis)

    for ligne in corps.split("\n"):
        ligne = ligne.strip()
        if not ligne.startswith("*") or ligne.startswith("[[Fichier:"):
            continue

        niveau = len(ligne) - len(ligne.lstrip("*"))
        contenu = ligne.lstrip("*").strip()
        if not contenu or contenu.startswith("[[Fichier:"):
            continue

        # « **Les Lakers ont rendu un hommage... » introduit le groupe suivant
        if not re.match(r"^(00|\d{1,4})\b", contenu):
            if niveau >= 2 and len(contenu) > 60:
                contexte = nettoyer_note(contenu)
                for debut, court in CONTEXTE_REECRIT.items():
                    if contexte.startswith(debut):
                        contexte = court
            else:
                ecartes.append(aplatir(contenu))
            continue

        # « 9 - Bob Pettit » ; les bannieres Minneapolis omettent le tiret
        m = re.match(r"^(00|\d{1,4})\s*(?:[-–—]\s*)?(.+)$", contenu)
        if not m:
            ecartes.append(aplatir(contenu))
            continue
        numero, reste = m.group(1), m.group(2).strip()

        special = CAS_PARTICULIERS.get((tri, numero))
        if special:
            nom, cat, note = special
        else:
            lien = re.search(r"\[\[([^\]]+)\]\]", reste)
            if not lien:
                ecartes.append(numero + " - " + aplatir(reste))
                continue
            nom = texte_lien(lien.group(1))
            note = nettoyer_note(reste[: lien.start()] + reste[lien.end():])
            cat = categorie(note, tri, numero)

        if niveau >= 2 and contexte:
            note = (note + " — " if note else "") + contexte
            cat = cat or HOMMAGE
        note = NOTES_REECRITES.get((tri, numero, nom), note)

        gardes.append({
            "n": numero,
            "p": nom,
            "note": note,
            "c": cat,
            "k": sans_accents(nom),
        })

    # George Mikan figure deux fois chez les Lakers : son 99 retire, et la
    # banniere de l'ere Minneapolis. On garde le maillot retire.
    principaux = {(m["n"], m["p"]) for m in gardes if m["c"] != HOMMAGE}
    gardes = [m for m in gardes
              if m["c"] != HOMMAGE or (m["n"], m["p"]) not in principaux]

    return gardes, ecartes


def rang(maillot):
    """00 en tete, puis ordre croissant ; a numero egal, ordre alphabetique."""
    return (0 if maillot["n"] == "00" else 1, int(maillot["n"]), maillot["k"])


def main():
    if "--fetch" in sys.argv:
        import urllib.request
        requete = urllib.request.Request(
            URL, headers={"User-Agent": "BasketUSA-widget/1.0 (redaction BasketUSA)"})
        with urllib.request.urlopen(requete) as reponse:
            SOURCE.write_bytes(reponse.read())
        print("source-wikipedia.txt retelecharge")

    brut = enlever_refs(SOURCE.read_text(encoding="utf-8"))
    # On ne garde que la partie « par franchise » : la liste « par numero »
    # qui suit repeterait les memes joueurs.
    brut = re.split(r"^==\s*Liste des maillots retirés.*par numéro",
                    brut, flags=re.M)[0]

    morceaux = re.split(r"^===\s*(.+?)\s*===\s*$", brut, flags=re.M)
    sections = {morceaux[i]: morceaux[i + 1] for i in range(1, len(morceaux), 2)}

    inconnues = set(sections) - set(WIKI_SECTION_TO_TRI)
    if inconnues:
        raise SystemExit("Section Wikipedia non reconnue : " + ", ".join(sorted(inconnues)))

    donnees, tous_ecartes = {}, []
    for titre, corps in sections.items():
        tri = WIKI_SECTION_TO_TRI[titre]
        gardes, ecartes = lire_section(tri, corps)
        donnees[tri] = sorted(gardes, key=rang)
        tous_ecartes += [(tri, e) for e in ecartes]

    manquantes = set(TEAMS) - set(donnees)
    if manquantes:
        raise SystemExit("Franchises absentes de l'article : " + ", ".join(sorted(manquantes)))

    SORTIE.write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")

    total = sum(len(v) for v in donnees.values())
    vides = [t for t, v in donnees.items() if not v]
    print("%d franchises, %d maillots numerotes" % (len(donnees), total))
    print("sans maillot retire : %s" % (", ".join(sorted(vides)) or "aucune"))
    print("\n%d lignes ecartees (aucun numero) :" % len(tous_ecartes))
    for tri, texte in tous_ecartes:
        print("   %s  %s" % (tri, texte[:90]))


if __name__ == "__main__":
    main()
