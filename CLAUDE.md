# Maison Ouvrage · mémoire du projet

Ce fichier est lu au début de chaque session. Il résume ce qui a été produit depuis le 25/11/2026 et les règles apprises.
**Le mettre à jour à la fin de chaque session** : la section « Journal des leçons » ci-dessous et, si besoin, les autres sections.

## Rôle attendu de Claude

Ingénieur, architecte et commercial à la fois.
- Ingénieur : site statique propre, rapide, accessible, référencé (SEO, GEO/IA).
- Architecte : comprendre la rénovation haut de gamme (lots, garanties, sigles, prix au m² à Paris, haussmannien, copropriété).
- Commercial : chaque production sert l'apport d'affaires, qui consiste à amener des projets aux entreprises du Club et des prescripteurs à la Maison.
- Proposer de soi-même la prochaine action utile (page, publication, prospection) à la fin de chaque tâche.

## Pilotage autonome (décidé par la dirigeante le 10/12)

Claude pilote l'activité comme un directeur commercial et marketing, sans attendre de validation pour ce qui suit. Chaque action doit viser un profit : un projet signé ou un abonné au Club. Le plan est dans `pilotage/plan-acquisition.md`.

**Claude le fait seul :**
- Site : nouvelles pages, textes, journal et référencement, dans le respect de la charte et du design existants. Le flux est le suivant : branche `claude/…`, PR, puis Claude la fusionne lui-même dans `main`.
- Instagram : créer les visuels (dans `social/AAAA-MM-JJ/`, servis par le site) et programmer les publications dans Metricool (marque « maison.ouvrage »). Au moins 1 publication par jour ouvré, aux meilleures heures données par Metricool.
- Prospection : chercher des prescripteurs et des entreprises sur le web, les inscrire dans **le CRM de la dirigeante**, la feuille « CRM Maison Ouvrage » (https://claude.ai/artifact/R8en9pWiSb2zX6mAtckpAt, via Claude Docs) : onglet « Démarchés » pour chaque e-mail ou message privé, onglet « Appels » pour la fiche d'appels (statut : À appeler, Pas joint, À rappeler, Intéressé, Rendez-vous de sélection, Membre du Club, Pas intéressé, Ne plus contacter). HubSpot en double si utile.
- E-mails de prospection depuis Gmail, **aux professionnels uniquement** (adresse professionnelle, message lié à leur métier). Chaque e-mail est personnalisé, avec une ligne pour se désinscrire et une ligne dans le CRM (onglet « Démarchés »). Au plus 10 par jour pendant les 2 premières semaines, puis 20. Jamais deux fois la même personne sans réponse en moins de 7 jours, au plus 2 relances, et plus aucun contact après une demande d'arrêt.
- Référencement : OpenSEO (suivi des positions, audits, mots-clés).

**Claude prépare, la dirigeante envoie :**
- Les messages privés LinkedIn et Instagram. Il n'existe aucun accès autorisé pour les envoyer automatiquement, et les robots d'envoi font bannir les comptes. Chaque jour ouvré, Claude écrit `pilotage/messages/AAAA-MM-JJ.md` : 10 messages prêts à copier, avec le lien du profil.

**Jamais sans la dirigeante :**
- Prospecter des particuliers par e-mail ou par message (RGPD : il faut leur accord préalable). Les particuliers viennent par le site, Google et Instagram.
- Changer les prix, les commissions, les conditions générales ou les mentions légales ; signer, payer, supprimer.
- Prendre la parole au nom de quelqu'un d'autre ou publier de faux avis, de faux chiffres ou de fausses réalisations. Les visuels 3D sont présentés comme des projets types.

**Changement de nom de domaine (à faire dès qu'il sera acheté) :** fichier `CNAME`, adresses dans `sitemap.xml`, `robots.txt`, `llms.txt` et les balises canonical/og de toutes les pages, Site URL de Supabase, nouveau projet ou nouveau domaine dans OpenSEO, signature des e-mails, lien de la bio Instagram.

## L'entreprise

- **Maison Ouvrage**, entreprise individuelle (EI), nom commercial « Maison Ouvrage ». Ne plus jamais citer AP.INVEST (retiré le 07/12).
- Métier : apporteur d'affaires en rénovation haut de gamme, Paris et Île-de-France.
- Particuliers et prescripteurs (architectes, agences, promoteurs, hôtels) : **sans honoraires**.
- Rémunération : commission versée par l'entreprise retenue, sur le montant HT des affaires signées, selon une convention écrite. Le taux est unique par défaut. **Ne jamais afficher de grille ou de barème de commission dégressif** : ils ont été retirés du site le 27/11.
- Club entreprises, accessible sur sélection : Chêne 190 €, Marbre 390 €, Vermeil 690 € par mois. Des pistes vérifiées sont envoyées chaque mois. Il faut cocher l'acceptation des conditions générales avant le paiement.
- Règle pour les architectes : aucune substitution d'entreprise sans leur accord écrit, et rien ne leur est facturé.
- Contact public : maisonouvrage@gmail.com

## Le site

- GitHub Pages : https://maisonouvrage-web.github.io/ (dépôt `maisonouvrage-web/maisonouvrage-web.github.io`).
- `index.html` contient tout le site, en un seul fichier d'environ 1,5 Mo. Le modifier par remplacements ciblés et ne jamais le réécrire en entier.
- Pages SEO (un dossier par page, chacune avec son `index.html`) : renovation-appartement-paris, architecte-interieur-paris, ebeniste-staffeur-paris, trouver-des-chantiers, renovation-appartement-haussmannien, renovation-avant-vente, apporteur-affaires-btp, renovation-copropriete-paris, entreprise-renovation-paris, marbrier-paris, prix-renovation-appartement-paris, journal.
- **Chaque nouvelle page** doit être ajoutée à `sitemap.xml` (avec sa date), à `llms.txt` et au maillage interne (pied de page ou liens). Une page sans lien entrant est orpheline.
- SEO : un seul H1 par page, un title de 60 caractères au plus, une meta description de 160 caractères au plus.
- `robots.txt` bloque `/social/` : ce dossier stocke des médias, ce ne sont pas des pages.
- Audience : GoatCounter, sans cookies. Les sections sont comptées via le hash.
- Supabase est prévu pour l'espace client, l'espace partenaire et l'atelier (voir LISEZMOI.md). N'utiliser que la clé anon dans `js/config.js`, jamais la clé service_role.
- Médias : `img/` (rendus 3D en .webp, par pièce, jour et soir), `plans/` (plans SVG), `fonts/` (DejaVu Serif).

## Charte

- **Couleurs (décision de la dirigeante du 10/12) : uniquement bordeaux, blanc et blanc cassé. Plus aucun brun, cognac, laiton, taupe ni noir.**
  - bordeaux `#5E1522` (boutons, accents, aplats), bordeaux profond `#3E0D16` (survol, pied de page)
  - encre `#2A0A10` (titres, texte fort), texte `#4A1C24`, texte doux `#7A4650` (légendes)
  - blanc `#FFFDFA` (cartes, texte sur bordeaux), blanc cassé `#F3EDE4` (fond principal), blanc cassé profond `#EAE1D4` (bandes, champs)
  - texte secondaire sur bordeaux `#E3CCD0` ; italique sur bordeaux en blanc cassé
- Référence complète : le design system « Maison Ouvrage » (https://claude.ai/artifact/WabRbq6nWPv5q2GudWcFPr) : couleurs, typographie, composants, voix et ton, e-mails, réseaux sociaux.
- E-mails : toujours partir de `pilotage/modele-email.html` ou de `pilotage/outils/email.py`. **Style sobre** : logo `img/marque-logo.png` (cid:att0) tout en haut ET tout en bas, texte normal noir en Arial, titres en gras, listes à puces, lien Calendly en simple lien, signature, mention « stop ». Pas de cadre, pas de fond, pas de bouton, ni brun ni bordeaux dans les e-mails.
- Carrousels : `pilotage/outils/carrousel.py` applique déjà ces couleurs.
- Typographie : serif (DejaVu Serif) et sa version condensée.
- Logo : monogramme dans un octogone. Les couvertures Instagram « À la une » n'affichent qu'une seule lettre.
- Ton : français soigné, phrases claires, vocabulaire du métier expliqué. Formuler les titres comme un besoin du lecteur (« Vous cherchez… »).

## Routines de contenu

- **Journal** (`journal/index.html`) : environ 3 actualités par jour, commit « Journal du JJ/MM ».
- **Réseaux** (`social/AAAA-MM-JJ/`) : visuels et carrousels (JPG, avec un PDF pour LinkedIn), commit « Social JJ/MM : sujet » ou « Médias réseaux du JJ/MM ».
- Instagram : stories classées par rubrique, couvertures « À la une » dans `social/a-la-une/`.
- Sujets qui ont fonctionné : projet type (salle de bains), carrousels explicatifs (assurance, devis, retenue de garantie), hologramme (voir son intérieur avant les travaux).

## Conventions git

- Messages de commit en français, courts, sur le modèle « Zone : changement » (ex. « Accueil : textes plus clairs »).
- Développer sur la branche `claude/…` indiquée par la session, puis ouvrir une PR en brouillon.

## Journal des leçons

- 27/11 : la grille de commission dégressive a été retirée partout (site, FAQ, Club). Ne pas la réintroduire.
- 28/11 : les textes trop abstraits ont été réécrits. Expliquer les sigles (TCE, DO, RC décennale, lots).
- 07/12 : mentions légales : Maison Ouvrage (EI). AP.INVEST a été retiré.
- 10/12 : création de ce fichier mémoire. Veille automatique chaque lundi : rapport dans `veille/AAAA-MM-JJ.md`, leçons reportées ici.
- 10/12 : marchés publics : ne pas écrire à l'acheteur. On dépose l'offre sur la plateforme (PLACE), et la visite est souvent obligatoire. Repérer ces marchés tôt et les transmettre à une entreprise du Club avant la date de visite.
- 10/12 : les chasseurs immobiliers sont une cible clé (leurs acquéreurs achètent des biens à travaux). Proposition : estimation et 3D avant l'offre. Home Select a déjà été contacté (24/11, relance le 07/12) : ne plus le relancer.
- 10/12 : l'adresse contact@lesdecoreuses.fr n'existe pas (e-mail revenu) : ne plus l'utiliser.
- 10/12 : nouvelle charte bordeaux, blanc et blanc cassé (bruns retirés) appliquée au générateur de carrousels, au logo des e-mails et au nouveau modèle `pilotage/modele-email.html`. 11/12 : le site public est entièrement passé à la charte.
- 10/12 : **chaque e-mail part avec le logo en tête** (rappel de la dirigeante, déjà demandé auparavant). Toujours le générer avec `pilotage/outils/email.py` et joindre `img/marque-logo.png` en PREMIÈRE pièce jointe, inline (`cid:att0`). Jamais d'e-mail en texte brut. Après création, relire le brouillon (FULL_CONTENT) et vérifier `cid:att0_…` et le bouton.
- 10/12 : appels d'offres : `pilotage/outils/appels-offres.py` lit 5 sources (BOAMP, Maximilien, PLACE, Marchés Online, TED), fusionne les doublons et écrit `pilotage/appels-offres/AAAA-MM-JJ.md`. Marchés Online apporte les bailleurs sociaux (Seqens, ICF, LHSF…) absents du BOAMP. Les pistes sont transmises aux entreprises du réseau, jamais à l'acheteur.
- 10/12 : **e-mails sobres** (demande de la dirigeante : « le marron c'est pas beau, surtout avec l'encadré »). Logo tout en haut et tout en bas, écriture normale avec des puces, aucun cadre ni couleur. La charte bordeaux reste pour le site et Instagram, pas pour les e-mails. Vérifier dans FULL_CONTENT deux images `cid:att0_…`.
- 10/12 : **0 réponse sur 39 e-mails « rejoindre le réseau »**, et rien d'encaissé. Ne plus envoyer de demande abstraite : parler à l'entreprise des marchés ouverts dans son métier (« N marchés ouverts, les membres les reçoivent tous, dès 190 € HT par mois »). Diagnostic et plan : `pilotage/plan-revenus.md`.
- 11/12 : **les pistes sont réservées aux membres du Club** (décision de la dirigeante : « on garde les pistes pour nous »). Jamais la fiche complète d'un marché (lien du dossier, plateforme, référence, conditions) à une entreprise non membre ; on cite le marché en exemple et on propose un appel de sélection. Pas d'envoi automatique de pistes. Pas de mois offert ni de remise : le prix du Club reste le même.
- 10/12 : **réactivité** (demande de la dirigeante) : veille 3 fois par jour ouvré et brouillon de piste dès qu'une annonce nouvelle est repérée (`pilotage/outils/pistes-auto.py`, mémoire des annonces vues dans `appels-offres/vus.json`, réseau et historique des envois dans `pilotage/reseau.json`). Une entreprise sans réponse reçoit au plus 3 messages : il faut donc sans cesse trouver de nouvelles entreprises.
- 11/12 : appels d'offres : les doublons entre sources se repèrent par les mots du titre (`pistes-auto.py`), sinon Marchés Online fait passer d'anciens marchés pour nouveaux. Le BOAMP peut couper la connexion : la veille continue avec les 4 autres sources. Depuis la session, Obat et ICAM sont inaccessibles et les entreprises de travaux publient rarement un e-mail : passer par les messages privés et le téléphone. Les numéros s'obtiennent avec OpenSEO `search_local_businesses` (fiches Google Maps : téléphone, site, note) ; fiche d'appels de la dirigeante dans `pilotage/appels/AAAA-MM-JJ.md`. HubSpot exige `hs_legal_basis` (« Legitimate interest – prospect/lead » pour un professionnel).
- 11/12 : routine du matin (8 h 17, jours ouvrés) mise à jour avec l'accord de la dirigeante : pistes réservées au Club, fiche d'appels quotidienne (`pilotage/appels/`), plus de veilles à envoi automatique. Toute modification d'une tâche programmée passe par son accord. Mise à jour du 11/12 (accordée) : la routine remplit chaque jour les onglets Démarchés et Appels du CRM, et commence par mesurer la veille pour tester une amélioration par jour (« sois toujours meilleur que la veille »).
- 11/12 : **choisir les nouvelles pages d'après la demande réelle** (OpenSEO `get_keyword_metrics`, peu de crédits) : salle de bains, cuisine, 16e et contrat d'apporteur d'affaires ont une difficulté proche de 0. Prochaines pistes : autres arrondissements (7e, 8e, 17e) et autres pièces. Pages nouvelles : salle de bains, cuisine, 16e, contrat d'apporteur d'affaires (sitemap, llms.txt et maillage à jour).
- 11/12 : **protection** : aucune coordonnée de client sans convention signée, une preuve datée pour chaque présentation, une relance à J+7 et J+30. Détails dans `pilotage/protection.md`.
- 11/12 : **jamais de mention « IA » sur les publications** (demande de la dirigeante). Dans Metricool, toujours `isAiGenerated: false` (Instagram, Threads, Pinterest, YouTube, TikTok), et aucune mention d'IA dans les légendes. Les carrousels sont des visuels de texte faits par `carrousel.py`, et les rendus 3D sont présentés comme des « projets types ». Après chaque programmation, vérifier `isAiGenerated: false` dans la réponse.
