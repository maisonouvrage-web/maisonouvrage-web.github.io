# Pilotage · où trouver quoi

| Fichier ou dossier | Contenu |
|---|---|
| `plan-acquisition.md` | la stratégie : d'où vient l'argent, les canaux, le rythme |
| `calendrier.md` | les publications Instagram : programmées, publiées et à venir |
| `journal-de-bord.md` | ce qui a été fait chaque jour |
| `messages/AAAA-MM-JJ.md` | les messages LinkedIn et Instagram du jour, à copier |
| `carrousels/AAAA-MM-JJ-sujet.json` | le texte de chaque carrousel |
| `outils/carrousel.py` | l'outil qui fabrique les visuels à la charte |
| `../social/AAAA-MM-JJ/` | les visuels, avec `apercu.jpg` pour tout voir d'un coup |
| HubSpot | les prospects, entreprises et contacts, avec la date des envois et des relances |
| Metricool | les publications programmées sur Instagram |

**Fabriquer un carrousel**
1. Copier un fichier de `carrousels/`, le renommer à la date de publication et changer les textes.
2. Lancer `python3 pilotage/outils/carrousel.py pilotage/carrousels/AAAA-MM-JJ-sujet.json`.
3. Ouvrir `social/AAAA-MM-JJ/apercu.jpg` pour vérifier.
4. Fusionner sur le site, programmer dans Metricool, puis passer la ligne du calendrier à « Programmé ».
