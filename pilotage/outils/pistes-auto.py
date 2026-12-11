#!/usr/bin/env python3
"""Réactivité sur les appels d'offres : repère les NOUVELLES annonces et dit à qui les envoyer.

Usage (après pilotage/outils/appels-offres.py) :
    python3 -I pilotage/outils/pistes-auto.py                 # dernière veille du dossier
    python3 -I pilotage/outils/pistes-auto.py --init          # marque tout comme déjà vu

Ce que fait le script :
1. Lit la dernière veille pilotage/appels-offres/AAAA-MM-JJ.json et la liste des annonces déjà
   vues (pilotage/appels-offres/vus.json).
2. Pour chaque annonce nouvelle et utile (score >= 4, au moins 7 jours avant la remise), trouve
   les métiers concernés et les entreprises du réseau (pilotage/reseau.json) qu'on a le droit
   d'écrire : 7 jours depuis le dernier message sans réponse, 3 messages au plus sans réponse
   (le premier et 2 relances), jamais après un « stop ».
3. Compte, par métier, les marchés ouverts en Île-de-France : c'est l'argument du Club
   (« cette semaine, N marchés pour votre métier ; les membres les reçoivent tous »).
4. Écrit pilotage/appels-offres/nouvelles-AAAA-MM-JJ-HHhMM.md et met à jour vus.json.

Ensuite, Claude écrit les e-mails (pilotage/appels-offres/AAAA-MM-JJ-mails.json, rendus avec
email.py) et crée les brouillons Gmail tout de suite, ou les envoie quand la date le permet.
Quand aucune entreprise du réseau ne peut être écrite, chercher 1 ou 2 nouvelles entreprises du
métier en Île-de-France (adresse professionnelle publiée) : la piste devient le premier e-mail.
"""

import datetime
import glob
import json
import os
import re
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", ".."))
DOSSIER = os.path.join(RACINE, "pilotage", "appels-offres")
VUS = os.path.join(DOSSIER, "vus.json")
RESEAU = os.path.join(RACINE, "pilotage", "reseau.json")

SCORE_MINI = 4
DELAI_MINI_JOURS = 7
ECART_JOURS = 7  # entre deux messages sans réponse
MESSAGES_MAX = 3  # premier message + 2 relances

# métier -> mots cherchés (sans accents, en minuscules) dans l'objet, les lots et le résumé
METIERS = {
    "couverture": ["couverture", "couvreur", "toiture", "zinguerie", "charpente"],
    "menuiserie": ["menuiserie", "menuiseries", "ebenisterie", "agencement", "parquet"],
    "platrerie": [
        "platrerie",
        "staff",
        "plafond",
        "cloison",
        "doublage",
        "faux plafond",
        "decors",
    ],
    "peinture": ["peinture", "revetements muraux", "papier peint"],
    "facade": ["ravalement", "facade", "isolation thermique par l'exterieur", " ite "],
    "pierre": [
        "pierre de taille",
        "taille de pierre",
        "marbre",
        "marbrerie",
        "maconnerie pierre",
    ],
    "sols": [
        "parquet",
        "revetements de sols",
        "revetement de sol",
        "sols souples",
        "carrelage",
    ],
    "serrurerie": ["serrurerie", "metallerie", "ferronnerie", "garde-corps"],
    "vitrerie": ["vitrerie", "miroiterie", "vitrail", "vitraux"],
    "electricite": [
        "electricite",
        "courants forts",
        "courants faibles",
        "eclairage",
        "cfo",
        "cfa",
    ],
    "cvc": [
        "chauffage",
        "ventilation",
        "climatisation",
        "cvc",
        "plomberie",
        "genie climatique",
        "sanitaire",
    ],
    "gros-oeuvre": ["gros oeuvre", "gros-oeuvre", "maconnerie", "demolition"],
    "tce": [
        "tous corps d'etat",
        "tce",
        "entreprise generale",
        "rehabilitation",
        "renovation",
        "restructuration",
        "entretien",
    ],
    "tapisserie": ["tapisserie", "rideaux", "sieges", "textile"],
}


def sans_accents(t):
    t = unicodedata.normalize("NFD", t or "")
    return "".join(c for c in t if unicodedata.category(c) != "Mn").lower()


def texte_piste(p):
    morceaux = [
        p.get("objet"),
        p.get("description"),
        " ".join(p.get("corps_etat") or []),
        " ".join(p.get("lots") or []),
    ]
    return " " + sans_accents(" ".join(m for m in morceaux if m)) + " "


def metiers_de(p):
    t = texte_piste(p)
    return [m for m, mots in METIERS.items() if any(x in t for x in mots)]


def cle(p):
    return p.get("ref") or p.get("avis") or sans_accents(p.get("objet", ""))[:60]


MOTS_VIDES = {"travaux", "marche", "marches", "pour", "dans", "avec", "lots", "accord", "cadre",
              "realisation", "relatif", "relatifs", "concernant", "france", "objet"}


def mots(p):
    """Mots significatifs du titre : sert à reconnaître une même annonce publiée sur deux sites."""
    t = re.sub(r"[^a-z0-9 ]", " ", sans_accents(p.get("objet", "")))
    return frozenset(w for w in t.split() if len(w) >= 5 and w not in MOTS_VIDES)


def deja_vue(m, titres):
    if len(m) < 3:
        return False
    return any(len(m & t) >= 0.6 * min(len(m), len(t)) for t in titres)


def date_limite(p):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", p.get("date_limite") or "")
    return datetime.date.fromisoformat(m.group(1)) if m else None


def jour(s):
    return datetime.date.fromisoformat(s)


def contactable(e, aujourdhui):
    """Renvoie (oui/non, date possible, raison)."""
    if e.get("stop"):
        return False, None, "a demandé l'arrêt"
    if e.get("membre_club"):
        return True, aujourdhui, "membre du Club : tout lui envoyer"
    envois = list(e.get("envois") or [])
    if e.get("brouillon_prevu"):
        envois.append(e["brouillon_prevu"])
    if e.get("reponse"):
        return True, aujourdhui, "a répondu : conversation en cours"
    if len(envois) >= MESSAGES_MAX:
        return False, None, f"{len(envois)} messages sans réponse (maximum atteint)"
    dernier = max(jour(x) for x in envois) if envois else None
    possible = dernier + datetime.timedelta(days=ECART_JOURS) if dernier else aujourdhui
    possible = max(possible, aujourdhui)
    return (
        True,
        possible,
        (
            f"{len(envois)} message(s) sans réponse, dernier le {dernier:%d/%m}"
            if dernier
            else "jamais écrit"
        ),
    )


def derniere_veille():
    fichiers = sorted(f for f in glob.glob(os.path.join(DOSSIER, "20??-??-??.json")))
    if not fichiers:
        sys.exit("Aucune veille : lancer d'abord pilotage/outils/appels-offres.py")
    return fichiers[-1]


def main():
    init = "--init" in sys.argv
    source = (
        next((a for a in sys.argv[1:] if a.endswith(".json")), None)
        or derniere_veille()
    )
    pistes = json.load(open(source, encoding="utf-8"))
    vus = json.load(open(VUS, encoding="utf-8")) if os.path.exists(VUS) else {}
    reseau = json.load(open(RESEAU, encoding="utf-8"))["entreprises"]
    maintenant = datetime.datetime.now()
    aujourdhui = maintenant.date()

    ouvertes = [p for p in pistes if (date_limite(p) or aujourdhui) >= aujourdhui]
    par_metier = {m: 0 for m in METIERS}
    for p in ouvertes:
        for m in metiers_de(p):
            par_metier[m] += 1

    nouvelles = []
    titres = [frozenset(k[2:].split()) for k in vus if k.startswith("t:")]
    for p in pistes:
        k, m = cle(p), mots(p)
        if k in vus or deja_vue(m, titres):
            vus[k] = vus.get(k, aujourdhui.isoformat())
            continue
        vus[k] = aujourdhui.isoformat()
        if len(m) >= 3:
            vus["t:" + " ".join(sorted(m))] = aujourdhui.isoformat()
            titres.append(m)
        if init:
            continue
        dl = date_limite(p)
        if p.get("score", 0) < SCORE_MINI or (
            dl and (dl - aujourdhui).days < DELAI_MINI_JOURS
        ):
            continue
        nouvelles.append(p)
    json.dump(vus, open(VUS, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if init:
        print(f"{len(vus)} annonces marquées comme vues.")
        return

    nouvelles.sort(key=lambda p: -p.get("score", 0))
    lignes = [
        f"# Nouvelles annonces · {maintenant:%d/%m/%Y %Hh%M}",
        "",
        f"Veille lue : `{os.path.relpath(source, RACINE)}`. {len(nouvelles)} annonce(s) nouvelle(s) utile(s).",
        "",
        "## Marchés ouverts en Île-de-France, par métier (argument du Club)",
        "",
        ", ".join(
            f"{m} : {n}"
            for m, n in sorted(par_metier.items(), key=lambda x: -x[1])
            if n
        ),
        "",
    ]
    for p in nouvelles:
        mets = metiers_de(p)
        lignes += [
            f"## {p.get('objet', '')[:140]}",
            f"- Acheteur : {p.get('acheteur', '?')} · départements : {p.get('departement', '?')}",
            f"- Remise : {p.get('date_limite', '?')} · score {p.get('score')} · source {p.get('source')}",
            f"- Avis : {p.get('avis', '?')}",
            f"- Métiers repérés : {', '.join(mets) or 'à lire dans l’avis'}",
        ]
        cibles = []
        for e in reseau:
            commun = set(e.get("metiers") or []) & set(mets)
            if not commun:
                continue
            ok, quand, raison = contactable(e, aujourdhui)
            if ok:
                cibles.append((quand, e, commun, raison))
        cibles.sort(key=lambda c: c[0])
        if cibles:
            for quand, e, commun, raison in cibles[:4]:
                q = "aujourd'hui" if quand <= aujourdhui else f"le {quand:%d/%m}"
                lignes.append(
                    f"  - {e['nom']} <{e['email']}> · {', '.join(sorted(commun))} · à écrire {q} ({raison})"
                )
        else:
            lignes.append(
                "  - Aucune entreprise du réseau disponible : en trouver 1 ou 2 du métier en Île-de-France, la piste sera le premier e-mail."
            )
        lignes.append("")
    sortie = os.path.join(DOSSIER, f"nouvelles-{maintenant:%Y-%m-%d-%Hh%M}.md")
    open(sortie, "w", encoding="utf-8").write("\n".join(lignes))
    print("\n".join(lignes[:12]))
    print(f"… écrit dans {os.path.relpath(sortie, RACINE)}")


if __name__ == "__main__":
    main()
