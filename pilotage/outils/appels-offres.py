#!/usr/bin/env python3
"""Veille quotidienne des appels d'offres de travaux (BOAMP, Île-de-France).

Usage :
    python3 -I pilotage/outils/appels-offres.py            # date du jour
    python3 -I pilotage/outils/appels-offres.py 2026-12-10 # date choisie

Écrit :
    pilotage/appels-offres/AAAA-MM-JJ.md    fiches détaillées, classées par intérêt
    pilotage/appels-offres/AAAA-MM-JJ.json  données brutes utiles (pour préparer les e-mails)

Règle métier (CLAUDE.md, 10/12) : on n'écrit jamais à l'acheteur public.
On transmet la piste à une entreprise du réseau, avant la date de visite.
"""

import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records"
DEPARTEMENTS = ["75", "92", "93", "94", "78", "91", "95", "77"]
DELAI_MINI_JOURS = 7  # on ignore ce qui se termine trop tôt pour monter une offre
FENETRE_PARUTION_JOURS = 21  # avis publiés depuis 3 semaines

# Corps d'état que le réseau sait traiter (second œuvre, réhabilitation, patrimoine).
INTERET = {
    "réhabilitation": 3,
    "rehabilitation": 3,
    "rénovation": 3,
    "renovation": 3,
    "restauration": 3,
    "restructuration": 2,
    "aménagement intérieur": 3,
    "menuiserie": 2,
    "menuiseries": 2,
    "peinture": 2,
    "plâtrerie": 2,
    "platrerie": 2,
    "cloison": 2,
    "faux plafond": 2,
    "revêtement": 2,
    "revetement": 2,
    "sols souples": 2,
    "carrelage": 2,
    "parquet": 2,
    "électricité": 2,
    "electricite": 2,
    "plomberie": 2,
    "chauffage": 1,
    "cvc": 1,
    "ventilation": 1,
    "couverture": 2,
    "étanchéité": 1,
    "ravalement": 2,
    "façade": 2,
    "facade": 2,
    "maçonnerie": 1,
    "maconnerie": 1,
    "serrurerie": 1,
    "staff": 3,
    "ébénisterie": 3,
    "ebenisterie": 3,
    "marbre": 3,
    "monument historique": 3,
    "patrimoine": 2,
    "logements": 2,
    "milieu occupé": 2,
    "entretien": 1,
    "gros entretien": 2,
    "tous corps d'état": 3,
    "tce": 2,
    "énergétique": 2,
    "energetique": 2,
    "isolation": 1,
    "salle de bain": 3,
}
EXCLURE = [
    "voirie",
    "vrd",
    "assainissement",
    "eaux pluviales",
    "réseaux d'eau",
    "canalisation",
    "éclairage public",
    "eclairage public",
    "espaces verts",
    "paysager",
    "terrassement",
    "ouvrage d'art",
    "chaussée",
    "chaussee",
    "enrobé",
    "signalisation",
    "fibre",
    "ferroviaire",
    "station d'épuration",
    "piscine olympique",
]


def requete(params, essais=5):
    url = API + "?" + urllib.parse.urlencode(params)
    derniere = None
    for i in range(essais):
        try:
            with urllib.request.urlopen(url, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500:  # requête invalide : inutile d'insister
                raise SystemExit(f"BOAMP refuse la requête : {e.read()[:300]!r}")
            derniere = e
            time.sleep(2 + 2 * i)
        except Exception as e:  # réseau capricieux : on réessaie
            derniere = e
            time.sleep(2 + 2 * i)
    raise SystemExit(f"BOAMP injoignable après {essais} essais : {derniere}")


def chaines(o, chemin=""):
    """Toutes les valeurs texte d'un JSON, avec leur chemin."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from chaines(v, chemin + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from chaines(v, f"{chemin}[{i}]")
    elif o is not None:
        yield chemin, str(o)


def propre(t):
    t = re.sub(r"&amp;quot;|&quot;", "«", t or "")
    t = t.replace("&amp;", "&").replace("&#39;", "'")
    return re.sub(r"\s+", " ", t).strip()


def details(avis):
    """Extrait lots, visite, plateforme, montant et description d'un avis."""
    out = {
        "lots": [],
        "visite": [],
        "plateforme": None,
        "montant": None,
        "description": "",
    }
    try:
        d = json.loads(avis.get("donnees") or "{}")
    except ValueError:
        return out
    bas = haut = None
    for chemin, val in chaines(d):
        c = chemin.lower()
        v = propre(val)
        if not v:
            continue
        # lots
        if re.search(r"/lots/lot\[\d+\]/(description|intitule)$", c) or re.search(
            r"procurementprojectlot\[\d+\]/cac:procurementproject/cbc:name", c
        ):
            if v not in out["lots"] and len(out["lots"]) < 30:
                out["lots"].append(v)
        # visite
        if "visite" in v.lower() and len(out["visite"]) < 3:
            m = re.search(r"[^.]*visite[^.]*\.?", v, re.I)
            phrase = (m.group(0) if m else v).strip()[:400]
            if phrase not in out["visite"]:
                out["visite"].append(phrase)
        # plateforme de dépôt
        if (
            out["plateforme"] is None
            and v.startswith("http")
            and (
                "urldocconsul" in c
                or "calltendersdocumentreference" in c
                or "accesstoolsuri" in c
                or "consultation" in v
                or "marches" in v
            )
        ):
            out["plateforme"] = v
        # montant estimé
        if c.endswith("valeurbasse"):
            bas = v
        elif c.endswith("valeurhaute"):
            haut = v
        elif (
            out["montant"] is None
            and (
                c.endswith("valeurestimee/valeur")
                or "estimatedoverallcontractamount" in c
            )
            and v.replace(".", "").isdigit()
        ):
            out["montant"] = v
        # description
        if not out["description"] and (
            c.endswith("naturemarche/description")
            or c.endswith("cac:procurementproject/cbc:description/#text")
        ):
            out["description"] = v[:700]
    if bas or haut:
        out["montant"] = f"{bas or '?'} à {haut or '?'}"
    return out


def score(avis):
    texte = " ".join(
        [
            avis.get("objet") or "",
            " ".join(avis.get("descripteur_libelle") or []),
        ]
    ).lower()
    if any(x in texte for x in EXCLURE):
        return 0
    return sum(p for k, p in INTERET.items() if k in texte)


def euros(m):
    if not m:
        return "non publié"

    def f(x):
        try:
            return f"{int(float(x)):,} €".replace(",", " ")
        except ValueError:
            return x

    return " à ".join(f(p) for p in m.split(" à "))


UA = {"User-Agent": "Mozilla/5.0 (veille appels d'offres)"}
MOIS = {"janv": 1, "févr": 2, "fevr": 2, "mars": 3, "avr": 4, "mai": 5, "juin": 6,
        "juil": 7, "août": 8, "aout": 8, "sept": 9, "oct": 10, "nov": 11, "déc": 12, "dec": 12}
MOTS_CLES = ["réhabilitation", "rénovation", "restauration", "aménagement", "menuiserie",
             "peinture", "ravalement", "tous corps", "entretien bâtiments", "électricité",
             "plomberie", "couverture", "faux plafonds", "revêtements de sols", "logements"]
SECTEURS_MOL = ["peinture-ravalement-M48", "menuiserie-fermetures-M43", "platrerie-M50",
                "plomberie-sanitaires-M49", "electricite-securite-telephone-M23",
                "chauffage-ventilation-climatisation-frigorifique-M9", "gros-oeuvre-M32",
                "charpente-M8"]
NUTS_IDF = "FR101 FR102 FR103 FR104 FR105 FR106 FR107 FR108"


def page_web(url, essais=3, data=None, entetes=None):
    h = dict(UA, **(entetes or {}))
    derniere = None
    for i in range(essais):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read().decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code < 500:
                raise
            derniere = e
        except Exception as e:
            derniere = e
        time.sleep(2 + 2 * i)
    raise RuntimeError(derniere)


def texte(fragment):
    import html as _h
    t = re.sub(r"<(script|style|svg).*?</\1>", "", fragment, flags=re.S)
    t = _h.unescape(re.sub(r"<[^>]+>", " | ", t))
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"(\|\s*)+", "| ", t)


def piste(**k):
    base = {"source": "", "ref": "", "score": 0, "objet": "", "acheteur": "", "departement": "",
            "parution": "", "date_limite": "", "procedure": "", "corps_etat": [], "avis": "",
            "lots": [], "visite": [], "plateforme": None, "montant": None, "description": ""}
    base.update(k)
    base["score"] = score({"objet": base["objet"] + " " + base["description"],
                           "descripteur_libelle": base["corps_etat"]})
    return base


# ---------- source 1 : BOAMP (open data) ----------
def source_boamp(limite, parution):
    deps = ",".join(f'"{d}"' for d in DEPARTEMENTS)
    where = (f'type_marche="TRAVAUX" AND nature="APPEL_OFFRE" AND code_departement IN ({deps}) '
             f"AND datelimitereponse >= date'{limite}' AND dateparution >= date'{parution}'")
    resultats, offset = [], 0
    while True:
        page = requete({"where": where, "limit": 100, "offset": offset, "order_by": "datelimitereponse"})
        resultats += page.get("results", [])
        offset += 100
        if offset >= page.get("total_count", 0) or offset >= 900:
            break
    resultats.sort(key=lambda a: a.get("dateparution") or "", reverse=True)
    out = []
    for a in resultats:
        deps_avis = a.get("code_departement") or []
        if not deps_avis or deps_avis[0] not in DEPARTEMENTS:
            continue
        p = piste(source="BOAMP", ref=a["idweb"], objet=propre(a.get("objet")),
                  acheteur=propre(a.get("nomacheteur")), departement=", ".join(deps_avis),
                  parution=a.get("dateparution") or "",
                  date_limite=(a.get("datelimitereponse") or "")[:16].replace("T", " à "),
                  procedure=a.get("procedure_libelle") or a.get("type_procedure") or "",
                  corps_etat=a.get("descripteur_libelle") or [],
                  avis=a.get("url_avis") or f"https://www.boamp.fr/pages/avis/?q=idweb:{a['idweb']}",
                  **details(a))
        p["score"] = score(a)
        out.append(p)
    return out


# ---------- sources 2 et 3 : Maximilien (Île-de-France) et PLACE (État), logiciel Atexo ----------
def source_atexo(nom, hote, limite):
    out, vus = [], set()
    for mot in MOTS_CLES:
        url = (f"https://{hote}/?page=Entreprise.EntrepriseAdvancedSearch&AllCons&keyWord="
               + urllib.parse.quote(mot))
        try:
            s = page_web(url)
        except Exception as e:
            print(f"  {nom} « {mot} » : {e}")
            continue
        for bloc in re.split(r'id="row-consultation-', s)[1:]:
            lien = re.search(r'(/entreprise/consultation/\d+\?orgAcronyme=\w+|consultation/(\d+)\?orgAcronyme=(\w+))', bloc)
            m = re.search(r"consultation/(\d+)\?orgAcronyme=(\w+)", bloc)
            if not m or m.group(1) in vus:
                continue
            vus.add(m.group(1))
            t = texte(bloc)
            if "| Travaux |" not in t:
                continue
            champs = [c.strip() for c in t.split("|") if c.strip()]
            try:
                objet = champs[champs.index("Objet :") + 1]
                titre = champs[champs.index("Objet :") - 1]
                acheteur = champs[champs.index("Organisme :") + 1]
            except (ValueError, IndexError):
                continue
            dep = re.search(r"\((\d{2})\) ", t)
            dates = re.findall(r"\| (\d{1,2}) \| ([A-Za-zéûè]+)\.? \| (\d{4}) \|(?: (\d{2}:\d{2}) \|)?", t)
            if not dates:
                continue
            j, mo, an, h = dates[-1]
            mois = MOIS.get(mo.lower()[:4].rstrip("."), MOIS.get(mo.lower()[:3]))
            if not mois:
                continue
            fin = dt.date(int(an), mois, int(j))
            if fin < limite:
                continue
            lots = re.search(r"\| (\d+) lots \|", t)
            proc = champs[0] if champs else ""
            out.append(piste(
                source=nom, ref=m.group(1), objet=titre if len(titre) > 8 else objet,
                description=objet, acheteur=acheteur, departement=dep.group(1) if dep else "",
                date_limite=f"{fin.isoformat()} à {h or '?'}", procedure=proc,
                avis=f"https://{hote}/entreprise/consultation/{m.group(1)}?orgAcronyme={m.group(2)}",
                plateforme=f"https://{hote}/entreprise/consultation/{m.group(1)}?orgAcronyme={m.group(2)}",
                lots=[f"{lots.group(1)} lots"] if lots else []))
    return out


# ---------- source 4 : Marchés Online (dont bailleurs sociaux et acheteurs privés) ----------
def source_marchesonline(limite):
    out, vus = [], set()
    for sect in SECTEURS_MOL:
        url = f"https://www.marchesonline.com/appels-offres/secteur/{sect}/ile-de-france-R11"
        try:
            s = page_web(url)
        except Exception as e:
            print(f"  Marchés Online {sect} : {e}")
            continue
        s = re.sub(r"<(script|style|svg).*?</\1>", "", s, flags=re.S)
        for bloc in re.split(r'(?=<a[^>]+href="/appels-offres/avis/)', s)[1:]:
            lien = re.search(r'href="(/appels-offres/avis/[^"]+)"', bloc).group(1)
            t = texte(bloc[:5000])
            if "Client :" not in t:
                continue
            ref = re.search(r"Avis N° : ([A-Z]+-[\d-]+)", t)
            if not ref or ref.group(1) in vus:
                continue
            vus.add(ref.group(1))
            champs = [c.strip() for c in t.split("|") if c.strip()]
            titre = champs[0]
            acheteur = champs[champs.index("Client :") + 1] if "Client :" in champs else ""
            dep = re.search(r"\| (\d{2,3}) \| - \|", t)
            fin = re.search(r"Limite de réponse : \| (\d{2})/(\d{2})/(\d{4})", t)
            pub = re.search(r"Mise en ligne : (\d{2}/\d{2}/\d{4})", t)
            if not fin:
                continue
            d_fin = dt.date(int(fin.group(3)), int(fin.group(2)), int(fin.group(1)))
            if d_fin < limite:
                continue
            proc = "Procédure adaptée" if "Procédure adaptée" in t else ("Appel d'offres ouvert" if "Appel d'offres ouvert" in t else "")
            out.append(piste(
                source="Marchés Online", ref=ref.group(1), objet=re.sub(r"^France\s*[–-]\s*", "", titre),
                acheteur=acheteur, departement=dep.group(1) if dep else "",
                parution=pub.group(1) if pub else "", date_limite=f"{d_fin.isoformat()} à ?",
                procedure=proc, corps_etat=[sect.rsplit("-M", 1)[0].replace("-", " ")],
                avis="https://www.marchesonline.com" + lien))
    return out


# ---------- source 5 : TED, avis européens (gros marchés) ----------
def source_ted(limite, parution):
    q = (f"place-of-performance IN ({NUTS_IDF}) AND notice-type IN (cn-standard cn-social) "
         f"AND contract-nature IN (works) AND publication-date>={parution.strftime('%Y%m%d')}")
    champs = ["publication-number", "notice-title", "buyer-name", "deadline-receipt-tender-date-lot",
              "place-of-performance", "description-proc"]
    out, page = [], 1
    while page <= 5:
        corps = json.dumps({"query": q, "fields": champs, "limit": 100, "page": page}).encode()
        try:
            r = json.loads(page_web("https://api.ted.europa.eu/v3/notices/search", data=corps,
                                    entetes={"Content-Type": "application/json"}))
        except Exception as e:
            print(f"  TED : {e}")
            break
        avis = r.get("notices", [])
        for a in avis:
            def fr(v):
                if isinstance(v, dict):
                    v = v.get("fra") or next(iter(v.values()), [])
                return v[0] if isinstance(v, list) and v else (v or "")
            fins = a.get("deadline-receipt-tender-date-lot") or []
            if not fins:
                continue
            fin = min(fins)[:10]
            if fin < limite.isoformat():
                continue
            num = a["publication-number"]
            out.append(piste(source="TED", ref=num, objet=propre(fr(a.get("notice-title"))),
                             acheteur=propre(fr(a.get("buyer-name"))),
                             departement=", ".join(sorted(set(a.get("place-of-performance") or [])))[:40],
                             date_limite=f"{fin} à ?", description=propre(fr(a.get("description-proc")))[:700],
                             avis=f"https://ted.europa.eu/fr/notice/-/detail/{num}"))
        if len(avis) < 100:
            break
        page += 1
    return out


def cle_doublon(p):
    t = re.sub(r"[^a-z0-9]", "", (p["objet"] or "").lower()
               .translate(str.maketrans("éèêëàâîïôöûùç", "eeeeaaiioouuc")))
    return t[:45]


def main():
    jour = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    limite = jour + dt.timedelta(days=DELAI_MINI_JOURS)
    parution = jour - dt.timedelta(days=FENETRE_PARUTION_JOURS)

    lues, toutes = {}, []
    for nom, f in [("BOAMP", lambda: source_boamp(limite, parution)),
                   ("Maximilien", lambda: source_atexo("Maximilien", "marches.maximilien.fr", limite)),
                   ("PLACE", lambda: source_atexo("PLACE", "www.marches-publics.gouv.fr", limite)),
                   ("Marchés Online", lambda: source_marchesonline(limite)),
                   ("TED", lambda: source_ted(limite, parution))]:
        try:
            r = f()
        except SystemExit as e:
            print(f"  {nom} : {e}")
            r = []
        except Exception as e:
            print(f"  {nom} indisponible : {e}")
            r = []
        lues[nom] = len(r)
        toutes += r
        print(f"{nom} : {len(r)} avis")

    # fusion : un même marché vu sur plusieurs sites ne compte qu'une fois (BOAMP prioritaire)
    pistes, index = [], {}
    for p in toutes:
        if p["score"] < 2:
            continue
        k = cle_doublon(p)
        if k in index:
            autre = index[k]
            if p["source"] not in autre["sources"]:
                autre["sources"].append(p["source"])
                autre.setdefault("liens", []).append(p["avis"])
            continue
        p["sources"] = [p["source"]]
        index[k] = p
        pistes.append(p)
    pistes.sort(key=lambda p: (-p["score"], p["date_limite"]))

    dossier = os.path.join(os.path.dirname(__file__), "..", "appels-offres")
    os.makedirs(dossier, exist_ok=True)
    base = os.path.join(dossier, jour.isoformat())
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(pistes, f, ensure_ascii=False, indent=1)

    bilan = ", ".join(f"{k} {v}" for k, v in lues.items())
    L = [
        f"# Appels d'offres travaux · {jour.strftime('%d/%m/%Y')}",
        "",
        f"Sources lues : {bilan} avis. Île-de-France, remise des offres au plus tôt le "
        f"{limite.strftime('%d/%m')}. {len(pistes)} pistes retenues après fusion des doublons.",
        "",
        "**Règle** : ne jamais écrire à l'acheteur. On transmet la piste à une entreprise du réseau "
        "avant la date de visite. L'offre se dépose sur la plateforme indiquée.",
        "",
        "| # | Intérêt | Objet | Acheteur | Dép. | Remise | Source |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, p in enumerate(pistes, 1):
        L.append(f"| {i} | {'★' * min(5, max(1, p['score'] // 2))} | {p['objet'][:90]} | "
                 f"{p['acheteur'][:40]} | {p['departement'][:20]} | {p['date_limite']} | "
                 f"{', '.join(p['sources'])} |")
    L.append("")
    for i, p in enumerate(pistes, 1):
        L += [f"## {i}. {p['objet']}", "",
              f"- **Acheteur** : {p['acheteur']} ({p['departement']})",
              f"- **Référence** : {p['source']} {p['ref']} · {p['avis']}"]
        for autre in p.get("liens", []):
            L.append(f"- **Aussi publié sur** : {autre}")
        L += [f"- **Procédure** : {p['procedure'] or 'voir avis'}",
              f"- **Remise des offres** : {p['date_limite']}",
              f"- **Montant estimé** : {euros(p['montant'])}"]
        if p["corps_etat"]:
            L.append(f"- **Corps d'état** : {', '.join(p['corps_etat'])}")
        L.append(f"- **Plateforme de dépôt** : {p['plateforme'] or 'voir avis'}")
        if p["lots"]:
            L.append(f"- **Lots ({len(p['lots'])})** : " + " · ".join(p["lots"]))
        if p["visite"]:
            L.append("- **Visite** : " + " / ".join(p["visite"]))
        if p["description"] and p["description"] != p["objet"]:
            L.append(f"- **Description** : {p['description']}")
        L.append("")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"{len(pistes)} pistes → {os.path.normpath(base)}.md")


if __name__ == "__main__":
    main()
