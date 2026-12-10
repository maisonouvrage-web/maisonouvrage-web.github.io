# Pilotage · où trouver quoi

| Fichier ou dossier | Contenu |
|---|---|
| `plan-acquisition.md` | la stratégie : d'où vient l'argent, les canaux, le rythme |
| `plan-revenus.md` | le diagnostic « pourquoi rien ne rentre », le plan des 30 jours et le script d'appel |
| `reseau.json` | les entreprises du réseau : métiers, dates de chaque e-mail, réponse, stop, membre du Club |
| `calendrier.md` | les publications Instagram : programmées, publiées et à venir |
| `journal-de-bord.md` | ce qui a été fait chaque jour |
| `messages/AAAA-MM-JJ.md` | les messages LinkedIn et Instagram du jour, à copier |
| `carrousels/AAAA-MM-JJ-sujet.json` | le texte de chaque carrousel |
| `outils/carrousel.py` | l'outil qui fabrique les visuels à la charte |
| `appels-offres/AAAA-MM-JJ.md` | la veille des appels d'offres du jour (BOAMP, Maximilien, PLACE, Marchés Online, TED), classée par intérêt |
| `appels-offres/AAAA-MM-JJ-mails.md` | les e-mails « pistes » préparés ce jour-là : à qui, quelle piste, à quelle date les envoyer |
| `modele-email.html` · `outils/email.py` | le modèle d'e-mail à la charte (logo en tête) et l'outil qui fabrique chaque e-mail à partir de ce modèle |
| `outils/appels-offres.py` | l'outil de veille des appels d'offres |
| `outils/pistes-auto.py` · `appels-offres/vus.json` | repère les annonces NOUVELLES depuis la dernière veille, propose les entreprises qu'on a le droit d'écrire et compte les marchés ouverts par métier (argument du Club) |
| `appels-offres/nouvelles-AAAA-MM-JJ-HHhMM.md` | le résultat de chaque passage de veille |
| `../social/AAAA-MM-JJ/` | les visuels, avec `apercu.jpg` pour tout voir d'un coup |
| HubSpot | les prospects, entreprises et contacts, avec la date des envois et des relances |
| Metricool | les publications programmées sur Instagram |

**Fabriquer un carrousel**
1. Copier un fichier de `carrousels/`, le renommer à la date de publication et changer les textes.
2. Lancer `python3 pilotage/outils/carrousel.py pilotage/carrousels/AAAA-MM-JJ-sujet.json`.
3. Ouvrir `social/AAAA-MM-JJ/apercu.jpg` pour vérifier.
4. Fusionner sur le site, programmer dans Metricool, puis passer la ligne du calendrier à « Programmé ».

**Préparer les e-mails « pistes appels d'offres » (à chaque passage de veille, 3 fois par jour ouvré)**
1. Lancer `python3 -I pilotage/outils/appels-offres.py`, puis `python3 -I pilotage/outils/pistes-auto.py` : la liste des annonces nouvelles et des entreprises à écrire s'écrit dans `appels-offres/nouvelles-….md`.
2. Pour chaque annonce nouvelle utile, une ou deux entreprises dont le métier correspond au lot. Si personne dans le réseau ne peut être écrit, en trouver 1 ou 2 nouvelles : la piste sera leur premier e-mail. Chaque e-mail se termine par le paragraphe du Club (nombre de marchés ouverts dans leur métier).
3. Écrire les textes dans `appels-offres/AAAA-MM-JJ-mails.json`, puis lancer `python3 -I pilotage/outils/email.py appels-offres/AAAA-MM-JJ-mails.json`.
4. Créer les brouillons Gmail avec le logo `img/marque-logo.png` en première pièce jointe, inline. Relire chaque brouillon (FULL_CONTENT) : logo présent en haut et en bas (deux `cid:att0_…`), texte sobre sans cadre ni couleur.
5. Respecter les délais : 7 jours après le dernier message sans réponse, 2 relances au plus. Après l'envoi, ajouter la date dans `reseau.json` et dans HubSpot.
6. Adresses : les aperçus de recherche Gmail peuvent retirer les points d'une adresse. Pour une adresse qui n'est pas en gmail.com, la recopier depuis le fil complet (get_thread) avant d'écrire.
7. Astuce : la date d'un message Gmail se lit dans son identifiant (hexadécimal >> 20 = millisecondes depuis 1970).
