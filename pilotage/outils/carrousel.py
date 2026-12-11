"""Générateur de carrousels Maison Ouvrage (charte du site).

Usage : python3 pilotage/outils/carrousel.py pilotage/carrousels/AAAA-MM-JJ-sujet.json
Crée social/AAAA-MM-JJ/carrousel-NN.jpg (1080 × 1350) et LinkedIn-carrousel.pdf.

Types de visuels dans le JSON (clé "slides") :
- couverture : {"type":"couverture","etiquette":..,"titre":[[texte, italique?], ...] par ligne,"sous_titre":..}
- cartes     : {"type":"cartes","etiquette":..,"titre":[[texte, italique?]...],"cartes":[[titre,[ligne,ligne]],...],"debut":4}  (3 cartes max ; "debut" = numéro de la 1re carte, 1 par défaut)
- encadre    : {"type":"encadre","etiquette":..,"titre":[...],"lignes":[[texte,"normal|gris|grand|note"],...]}
- appel      : {"type":"appel","etiquette":..,"titre":[[...]...] par ligne,"texte":[ligne, ...]}
Charte (design system du 10/12) : uniquement bordeaux, blanc et blanc cassé, plus aucun brun.
Le texte en italique s'affiche en bordeaux sur fond clair et en blanc cassé sur fond bordeaux.
"""

import json, os, sys
from PIL import Image, ImageDraw, ImageFont

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1350
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
ITALIQUE = os.path.join(RACINE, "fonts", "DejaVuSerif-Italic.woff")
BORDEAUX = (94, 21, 34)      # #5E1522
BEIGE = (243, 237, 228)      # blanc cassé #F3EDE4
CARTE = (255, 253, 250)      # blanc #FFFDFA
ENCRE = (42, 10, 16)         # encre bordeaux #2A0A10 (plus de brun)
TAUPE = (122, 70, 80)        # texte doux #7A4650 (ex-taupe)
PECHE = (243, 237, 228)      # italique sur bordeaux : blanc cassé


def police(taille, italique=False):
    return ImageFont.truetype(ITALIQUE if italique else SERIF, taille)


def fond(sombre):
    im = Image.new("RGB", (W, H), BORDEAUX if sombre else BEIGE)
    d = ImageDraw.Draw(im)
    trame = (104, 30, 43) if sombre else (234, 225, 212)
    for x in range(0, W, 36):
        d.line([(x, 0), (x, H)], fill=trame)
    for y in range(0, H, 36):
        d.line([(0, y), (W, y)], fill=trame)
    return im, d


def espace(d, x, y, texte, f, couleur, pas=5):
    for c in texte:
        d.text((x, y), c, font=f, fill=couleur)
        x += d.textlength(c, font=f) + pas


def entete(d, sombre, etiquette, n, total):
    c = (227, 204, 208) if sombre else BORDEAUX
    espace(d, 72, 74, etiquette.upper(), police(19), c)
    espace(d, W - 72 - 120, 74, f"{n:02d} / {total:02d}", police(19), c, 4)


def pied(d, sombre):
    c = (255, 253, 250) if sombre else ENCRE
    d.rounded_rectangle([72, 1252, 114, 1276], 4, outline=c, width=2)
    d.text((79, 1254), "MO", font=police(15), fill=c)
    d.text((128, 1250), "Maison", font=police(24), fill=c)
    d.text(
        (128 + d.textlength("Maison ", font=police(24)), 1250),
        "Ouvrage",
        font=police(24, True),
        fill=PECHE if sombre else BORDEAUX,
    )


def ligne_riche(d, x, y, morceaux, taille, sombre):
    for texte, it in morceaux:
        f = police(taille, it)
        couleur = (
            (PECHE if sombre else BORDEAUX)
            if it
            else ((255, 253, 250) if sombre else ENCRE)
        )
        d.text((x, y), texte, font=f, fill=couleur)
        x += d.textlength(texte, font=f)


def largeur_max(d, lignes, taille):
    return max(
        sum(d.textlength(t, font=police(taille, it)) for t, it in l) for l in lignes
    )


def verifier(d, lignes, taille, limite=W - 144):
    if largeur_max(d, lignes, taille) > limite:
        raise SystemExit(f"Texte trop large à la taille {taille} : {lignes}")


def couverture(s, n, total, sombre=True):
    im, d = fond(sombre)
    entete(d, sombre, s["etiquette"], n, total)
    verifier(d, s["titre"], 84)
    for i, l in enumerate(s["titre"]):
        ligne_riche(d, 72, 470 + i * 100, l, 84, sombre)
    y = 470 + len(s["titre"]) * 100 + 20
    for l in s.get("sous_titre", "").split("\n"):
        d.text((72, y), l, font=police(32), fill=(227, 204, 208))
        y += 46
    pied(d, sombre)
    return im


def cartes(s, n, total):
    im, d = fond(False)
    entete(d, False, s["etiquette"], n, total)
    verifier(d, [s["titre"]], 60)
    ligne_riche(d, 72, 130, s["titre"], 60, False)
    h, y0 = 150, 430
    for i, (titre, lignes) in enumerate(s["cartes"][:3]):
        y = y0 + i * (h + 20)
        d.rounded_rectangle([72, y, W - 72, y + h], 14, fill=CARTE)
        d.text((98, y + 28), str(i + s.get("debut", 1)), font=police(32, True), fill=BORDEAUX)
        d.text((158, y + 24), titre, font=police(36), fill=ENCRE)
        yy = y + 76
        for l in lignes[:2]:
            if d.textlength(l, font=police(25)) > W - 72 - 158 - 30:
                raise SystemExit(f"Ligne de carte trop longue : {l}")
            d.text((158, yy), l, font=police(25), fill=TAUPE)
            yy += 34
    pied(d, False)
    return im


def encadre(s, n, total):
    im, d = fond(False)
    entete(d, False, s["etiquette"], n, total)
    ligne_riche(d, 72, 130, s["titre"], 60, False)
    styles = {
        "normal": (34, False, ENCRE, 60),
        "gris": (30, False, TAUPE, 80),
        "grand": (58, True, BORDEAUX, 90),
        "note": (24, True, BORDEAUX, 70),
    }
    hauteur = sum(styles[st][3] for _, st in s["lignes"]) + 80
    d.rounded_rectangle([72, 420, W - 72, 420 + hauteur], 14, fill=CARTE)
    y = 460
    for texte, st in s["lignes"]:
        taille, it, couleur, pas = styles[st]
        d.text((110, y), texte, font=police(taille, it), fill=couleur)
        y += pas
    pied(d, False)
    return im


def appel(s, n, total):
    im, d = fond(True)
    entete(d, True, s["etiquette"], n, total)
    verifier(d, s["titre"], 78)
    for i, l in enumerate(s["titre"]):
        ligne_riche(d, 72, 470 + i * 100, l, 78, True)
    y = 470 + len(s["titre"]) * 100 + 30
    for l in s["texte"]:
        d.text((72, y), l, font=police(32), fill=(227, 204, 208))
        y += 48
    pied(d, True)
    return im


def main(chemin):
    spec = json.load(open(chemin, encoding="utf-8"))
    sortie = os.path.join(RACINE, "social", spec["date"])
    os.makedirs(sortie, exist_ok=True)
    total = len(spec["slides"])
    fabrique = {
        "couverture": couverture,
        "cartes": cartes,
        "encadre": encadre,
        "appel": appel,
    }
    images = [
        fabrique[s["type"]](s, i + 1, total) for i, s in enumerate(spec["slides"])
    ]
    for i, im in enumerate(images):
        im.save(os.path.join(sortie, f"carrousel-{i + 1:02d}.jpg"), quality=90)
    images[0].save(
        os.path.join(sortie, "LinkedIn-carrousel.pdf"),
        save_all=True,
        append_images=images[1:],
        resolution=150,
    )
    planche = Image.new("RGB", (1080, 450 * ((total + 2) // 3)), BEIGE)
    for i, im in enumerate(images):
        planche.paste(im.resize((360, 450)), ((i % 3) * 360, (i // 3) * 450))
    planche.save(os.path.join(sortie, "apercu.jpg"), quality=80)
    print(f'{total} visuels dans social/{spec["date"]}/ (aperçu : apercu.jpg)')


if __name__ == "__main__":
    main(sys.argv[1])
