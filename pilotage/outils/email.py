#!/usr/bin/env python3
"""Fabrique les e-mails Maison Ouvrage à partir du modèle de la charte (logo en tête).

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

BORDEAUX, ENCRE, TEXTE, DOUX = "#5E1522", "#2A0A10", "#4A1C24", "#7A4650"
SERIF = "Georgia, &quot;DejaVu Serif&quot;, serif"
CALENDLY = "https://calendly.com/maisonouvrage/echange-decouverte-maison-ouvrage"
SITE = "https://maisonouvrage-web.github.io/"
LOGO = os.path.join(os.path.dirname(__file__), "..", "..", "img", "marque-logo.png")


def bloc_html(b):
    if "p" in b:
        return f'<p style="margin:0 0 14px">{b["p"]}</p>'
    if "h" in b:
        return (
            f'<p style="margin:20px 0 8px;font-size:12px;letter-spacing:.12em;'
            f'text-transform:uppercase;color:{BORDEAUX}"><b>{b["h"]}</b></p>'
        )
    if "ul" in b:
        items = "".join(f'<li style="margin:0 0 4px">{x}</li>' for x in b["ul"])
        return f'<ul style="margin:0 0 14px;padding-left:22px">{items}</ul>'
    raise ValueError(b)


def rendu_html(mail):
    corps = "\n".join(bloc_html(b) for b in mail["blocs"])
    bouton = mail.get("bouton", "Choisir un créneau de 15 minutes")
    return f"""<div dir="ltr" style="background-color:#F3EDE4;padding:24px 12px">
<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" bgcolor="#FFFDFA" style="border-collapse:collapse;max-width:600px;margin:0 auto;background-color:#FFFDFA;border:1px solid #E6D3D6;border-radius:14px">
<tr><td style="padding:26px 32px 14px;border-bottom:1px solid {BORDEAUX}"><img src="cid:att0" width="210" height="45" alt="Maison Ouvrage" style="display:block;border:0;width:210px;height:45px"></td></tr>
<tr><td style="padding:26px 32px 8px;font-family:{SERIF};font-size:15px;line-height:1.65;color:{TEXTE}">
{corps}
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:6px 0 22px;border-collapse:separate"><tr><td bgcolor="{BORDEAUX}" style="background-color:{BORDEAUX};border-radius:999px;padding:13px 26px"><a href="{CALENDLY}" style="color:#FFFDFA;text-decoration:none;font-family:{SERIF};font-size:14px"><font color="#FFFDFA">{bouton} &rarr;</font></a></td></tr></table>
<p style="margin:0 0 18px">Bien cordialement,</p>
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse"><tr><td style="border-left:2px solid {BORDEAUX};padding:2px 0 2px 12px;font-family:{SERIF};font-size:13px;line-height:1.55;color:{DOUX}">
<span style="color:{ENCRE};font-size:15px">Maison <i style="color:{BORDEAUX}">Ouvrage</i></span><br>Rénovation de prestige<br>
<a href="mailto:maisonouvrage@gmail.com" style="color:{BORDEAUX};text-decoration:none">maisonouvrage@gmail.com</a> · <a href="{SITE}" style="color:{BORDEAUX};text-decoration:none">maisonouvrage-web.github.io</a>
</td></tr></table>
</td></tr>
<tr><td style="padding:18px 32px 24px;font-family:{SERIF};font-size:11.5px;line-height:1.5;color:{DOUX}">Vous recevez ce message à titre professionnel. Pour ne plus être contacté, il suffit de répondre « stop ».</td></tr>
</table>
</div>"""


def rendu_texte(mail):
    lignes = []
    for b in mail["blocs"]:
        if "p" in b:
            lignes.append(b["p"])
        elif "h" in b:
            lignes.append(b["h"].upper())
        else:
            lignes += [f"- {x}" for x in b["ul"]]
        lignes.append("")
    t = "\n".join(lignes)
    t = re.sub(r"<a [^>]*href=['\"]([^'\"]+)['\"][^>]*>(.*?)</a>", r"\2 (\1)", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return (
        t + f"\nChoisir un créneau de 15 minutes : {CALENDLY}\n\nBien cordialement,\n\n"
        "Maison Ouvrage\nRénovation de prestige\nmaisonouvrage@gmail.com · maisonouvrage-web.github.io\n\n"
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
        assert 'src="cid:att0"' in h  # le logo est obligatoire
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
