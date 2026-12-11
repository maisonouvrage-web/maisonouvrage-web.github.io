"""Compteur public des marchés ouverts, par métier (page « Trouver des chantiers »).

Usage : python3 pilotage/outils/compteur-marches.py [pilotage/appels-offres/AAAA-MM-JJ.json]
Sans argument, lit la veille la plus récente. N'affiche QUE des chiffres par métier et par
département : jamais l'objet, l'acheteur, la référence ni le lien d'un marché (pistes réservées
aux membres du Club, décision du 11/12).
"""
import glob, json, os, re, sys, unicodedata
from datetime import date

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(RACINE, "trouver-des-chantiers", "index.html")
DEBUT, FIN = "<!--compteur-marches-->", "<!--/compteur-marches-->"
IDF = {"75", "77", "78", "91", "92", "93", "94", "95"}
METIERS = [  # (libellé, mots-clés sans accents)
    ("Rénovation tous corps d'état", ["tous corps", "tce", "rehabilitation", "renovation", "refection", "amenagement", "restauration"]),
    ("Façade et ravalement", ["facade", "ravalement", "ite ", "isolation thermique par l'exterieur"]),
    ("Plomberie, chauffage, ventilation", ["plomberie", "chauffage", "cvc", "ventilation", "sanitaire", "genie climatique"]),
    ("Électricité", ["electricit", "courants faibles", "eclairage"]),
    ("Menuiserie", ["menuiserie", "fenetre", "volet", "porte"]),
    ("Plâtrerie, cloisons, faux plafonds", ["platrerie", "cloison", "doublage", "faux plafond", "faux-plafond", "staff"]),
    ("Peinture et revêtements", ["peinture", "revetement", "sols souples", "carrelage", "parquet"]),
    ("Couverture et étanchéité", ["couverture", "toiture", "etancheite", "zinguerie"]),
    ("Maçonnerie et gros œuvre", ["maconnerie", "gros oeuvre", "gros-oeuvre", "demolition"]),
    ("Serrurerie et métallerie", ["serrurerie", "metallerie", "garde-corps", "ferronnerie"]),
]


def plat(s):
    return unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode()


def departement(m):
    d = str(m.get("departement") or "")
    if d[:2] in IDF:
        return d[:2]
    return "IDF" if re.search(r"\bFR1\d", d) else None


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else sorted(
        f for f in glob.glob(os.path.join(RACINE, "pilotage", "appels-offres", "20*.json")) if "mails" not in f)[-1]
    jour = re.search(r"(\d{4})-(\d{2})-(\d{2})", src).groups()
    marches = [m for m in json.load(open(src)) if departement(m)]
    par_metier = {}
    for m in marches:
        texte = plat(" ".join([m.get("objet", ""), m.get("description", "")[:400]] + list(map(str, m.get("lots") or []))))
        for lib, mots in METIERS:
            if any(re.search(r"\b" + re.escape(k), texte) for k in mots):
                par_metier[lib] = par_metier.get(lib, 0) + 1
    paris = sum(1 for m in marches if departement(m) == "75")
    lignes = "".join(f"<tr><td>{lib}</td><td>{n}</td></tr>" for lib, n in sorted(par_metier.items(), key=lambda x: -x[1]))
    bloc = (f'{DEBUT}<section><div class="w"><span class="k">La veille du {jour[2]}/{jour[1]}/{jour[0]}</span>'
            f'<h2>{len(marches)} marchés de travaux ouverts en Île-de-France, <em>dont {paris} à Paris</em></h2>'
            f'<p class="lead">Ce sont les appels d\'offres publics que la Maison suit en ce moment, classés par métier '
            f'(un marché peut compter dans plusieurs métiers). Les membres du Club reçoivent ceux de leur métier, '
            f'avec l\'acheteur, la date de visite et la date limite.</p>'
            f'<table><tr><th>Métier</th><th>Marchés ouverts</th></tr>{lignes}</table>'
            f'<div class="cta" style="margin-top:20px"><a class="bt p" href="../#club-privilege">Recevoir ceux de mon métier</a></div>'
            f'</div></section>{FIN}')
    page = open(PAGE).read()
    if DEBUT in page:
        page = re.sub(re.escape(DEBUT) + ".*?" + re.escape(FIN), lambda _: bloc, page, flags=re.S)
    else:
        page = page.replace('<section class="b"><div class="w"><h2>Ce que reçoivent les membres', bloc + '<section class="b"><div class="w"><h2>Ce que reçoivent les membres', 1)
    assert DEBUT in page, "point d'insertion introuvable"
    open(PAGE, "w").write(page)
    print(f"{len(marches)} marchés en IDF ({paris} à Paris) :", par_metier)


if __name__ == "__main__":
    main()
