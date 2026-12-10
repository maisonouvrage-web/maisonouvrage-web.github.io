#!/usr/bin/env python3
"""Fabrique les e-mails Maison Ouvrage à partir du modèle de la charte (logo tout en haut et tout en bas, texte simple).

Usage :
    python3 -I pilotage/outils/email.py pilotage/appels-offres/2026-12-10-mails.json

Le fichier JSON contient une liste d'e-mails :
    {"cle": "corniche", "a": ["x@y.fr"], "objet": "…", "date_envoi": "2026-12-14",
     "blocs": [{"p": "Bonjour Monsieur Pons,"}, {"h": "La piste"}, {"ul": ["…", "…"]},
               {"p": "Texte avec un <a href='…'>lien</a>"}],
     "bouton": "Choisir un créneau de 15 minutes"}          # facultatif

Sortie : un fichier .html et un .txt par e-mail, dans le dossier <json sans extension>/.
Dans Gmail : le logo img/marque-logo.png doit être la PREMIÈRE pièce jointe, en ligne
(inline), appelée par src="cid:att0". Sans cela, l'e-mail part sans logo : c'est interdit.
"""

import html
import json
import os
import re
import sys

POLICE = "Arial, Helvetica, sans-serif"
CALENDLY = "https://calendly.com/maisonouvrage/echange-decouverte-maison-ouvrage"
SITE = "https://maisonouvrage-web.github.io/"
LOGO = os.path.join(os.path.dirname(__file__), "..", "..", "img", "marque-logo.png")
# Style voulu par la dirigeante (10/12) : logo tout en haut et tout en bas, et entre les deux
# un texte simple, noir, sans cadre, sans fond, sans couleur bordeaux ou marron, avec des puces.
IMG_LOGO = '<img src="cid:att0" width="210" height="45" alt="Maison Ouvrage" style="display:block;border:0;width:210px;height:45px">'


def simple(t):
    # retire les couleurs et styles éventuels des liens écrits dans les textes
    return re.sub(r'(<a [^>]*?)\s*style="[^"]*"', r"\1", t)


def bloc_html(b):
    if "p" in b:
        return f'<p style="margin:0 0 12px">{simple(b["p"])}</p>'
    if "h" in b:
        return f'<p style="margin:18px 0 6px"><b>{simple(b["h"])}</b></p>'
    if "ul" in b:
        items = "".join(f'<li style="margin:0 0 4px">{simple(x)}</li>' for x in b["ul"])
        return f'<ul style="margin:0 0 12px;padding-left:22px">{items}</ul>'
    raise ValueError(b)


def rendu_html(mail):
    corps = "\n".join(bloc_html(b) for b in mail["blocs"])
    bouton = mail.get("bouton", "Choisir un créneau de 15 minutes")
    return f"""<div dir="ltr" style="font-family:{POLICE};font-size:14px;line-height:1.55;color:#222222;max-width:640px">
<p style="margin:0 0 20px">{IMG_LOGO}</p>
{corps}
<p style="margin:0 0 12px"><a href="{CALENDLY}">{bouton}</a></p>
<p style="margin:18px 0 4px">Bien cordialement,</p>
<p style="margin:0 0 16px">Maison Ouvrage<br>Rénovation de prestige, Paris et Île-de-France<br><a href="mailto:maisonouvrage@gmail.com">maisonouvrage@gmail.com</a> · <a href="{SITE}">maisonouvrage-web.github.io</a></p>
<p style="margin:0 0 16px">{IMG_LOGO}</p>
<p style="margin:0;font-size:12px;color:#666666">Vous recevez ce message à titre professionnel. Pour ne plus être contacté, il suffit de répondre « stop ».</p>
</div>"""


def rendu_texte(mail):
    lignes = []
    for b in mail["blocs"]:
        if "p" in b:
            lignes.append(b["p"])
        elif "h" in b:
            lignes.append(b["h"])
        else:
            lignes += [f"- {x}" for x in b["ul"]]
        lignes.append("")
    t = "\n".join(lignes)
    t = re.sub(r"<a [^>]*href=['\"]([^'\"]+)['\"][^>]*>(.*?)</a>", r"\2 (\1)", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return (
        t + f"Choisir un créneau de 15 minutes : {CALENDLY}\n\nBien cordialement,\n\n"
        "Maison Ouvrage\nRénovation de prestige, Paris et Île-de-France\nmaisonouvrage@gmail.com · maisonouvrage-web.github.io\n\n"
        "Vous recevez ce message à titre professionnel. Pour ne plus être contacté, "
        "il suffit de répondre « stop »."
    )


def main():
    src = sys.argv[1]
    mails = json.load(open(src, encoding="utf-8"))
    dossier = os.path.splitext(src)[0]
    os.makedirs(dossier, exist_ok=True)
    for m in mails:
        h = rendu_html(m)
        assert h.count('src="cid:att0"') == 2  # le logo est obligatoire
        open(os.path.join(dossier, m["cle"] + ".html"), "w", encoding="utf-8").write(h)
        open(os.path.join(dossier, m["cle"] + ".txt"), "w", encoding="utf-8").write(
            rendu_texte(m)
        )
        print(
            f"{m['cle']}: {m['a']} · {m['objet']} · à envoyer le {m.get('date_envoi', 'tout de suite')}"
        )
    print(f"Logo à joindre en premier, inline : {os.path.normpath(LOGO)}")


if __name__ == "__main__":
    main()
