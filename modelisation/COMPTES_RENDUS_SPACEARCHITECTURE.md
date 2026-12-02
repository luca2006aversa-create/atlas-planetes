# Comptes rendus — spacearchitecture.fr (Thomas Lagarde) et application à notre étude

Lu le 2026-11-12. Le site est un blog d'annonces (18 billets, 2022-2025) ; le fond est dans les papiers liés. Statut de lecture de chaque source indiqué.

| Source | Statut |
|---|---|
| Site : accueil, liste des articles (2 pages) | lu |
| IAC 2021 « Using Computational Techniques for the Optimal Design of Evolving Habitats » (IAC-21-B3.7.10), https://spacearchitect.org/pubs/IAC-21-B3.7.10.pdf | **lu en entier** |
| Dépôt GitHub « Human outpost creation… » | lu via un outil de résumé ; les fichiers .gh/.xlsx non ouverts |
| Billet SIMOC « Mars Base Rhino » (2021-10-29) | lu (court) |
| BIOSS, spacesettlementprogress.com | lu en entier (peu de chiffres) |
| ICES 2022 « Human outpost creation using multiple data sets and computational design » | **non lu** (ResearchGate et Academia : 403) ; seul le message du forum Ladybug l'annonce |
| SmartReflectors gonflables (ASCE 2024) ; Bien-être IAC 2024 | **non lus** (ResearchGate 403) |
| Phobos Base (AIAA SDC 2017, 79 pages) | **lu en entier** (texte extrait du PDF), voir §3 bis |

## 1. IAC 2021 — conception computationnelle d'habitats évolutifs
- **Idée** : relier des données externes à Rhino/Grasshopper pour générer un habitat paramétrique, code ouvert.
- **Chaîne** : simulation SIMOC (support de vie) → fichier JSON → lu dans Grasshopper (plugin jSwan) → géométrie ; météo martienne → fichier EPW (8 760 heures, valeurs min/max interpolées linéairement) → orientation de la serre, panneaux PV ; terrain (cratère Gale) → analyses pente, altitude, écoulement ; placement des structures selon la pente ; câbles/tubes en plus court chemin.
- **Paramètres d'entrée de SIMOC** : taille de la serre et de l'habitat, nombre de panneaux et de batteries, modules ECLSS, réservoirs, plantes (exemple de plateaux 1 m × 1 m : blé 20, chou 30, fraises 10, radis 50, betterave 50, oignons 50).
- **Limites** (dites par l'auteur ou visibles) : démonstrateur sans validation ni chiffres de performance ; l'EPW par interpolation est grossier ; placement des serres manuel.

## 2. Dépôt GitHub (même chaîne, version ICES 2022)
- Fichiers : `Mars Base Rhino 2.0.gh`, version Revit via Rhino.Inside, `Create Mars EPW.gh`, données `Materials.xlsx`, `Minimum volume.xlsx`, `SIMOC Results Preset 4.json`, météo du cratère Gale.
- Plugins : Spacesyntaxdesign, jSwan, Parakeet, Antflow, Human, Heteroptera, MeshEdit, Pufferfish, TT Toolbox.
- Pas de Python ; licence non lue (fichier LICENSE présent). Contact cité dans le README.

## 3. BIOSS (IAC 2018)
- Système d'air et de nourriture régénératif : serres rotatives (gravité artificielle), éclairage OLED sur l'axe, vers de compost pour les déchets ; tore à coque rigide et modules gonflables ; exemple : 12 unités de culture + 4 de compostage pour 6 personnes.
- Pas de surface de culture par personne ni de production d'O₂ dans la page ; l'article IAC 2018 « Regenerative ECLSS… » n'est pas lu.

## 3 bis. Phobos Base (AIAA SDC 2017, SICSA Houston ; Bishop, Kitmanyen, Lagarde, Taylor ; conseillère Olga Bannova)
Numéros de page = ceux du rapport. Tout est « d'après le document » ; [déduit] = calcul de relecture.
- **Concept** : base permanente de 12 personnes sur la pente du cratère Stickney (Phobos), pile de modules autour d'un noyau (commande 190 m³, habitat gonflable type Bigelow B330 à 12 cabines sur 3 étages, support 110 m³, énergie 50 m³) + serre torique + centrifugeuses (12 × 4 m, 134 m³, 3 tr/min) (p.10-18, 30-35, 57-60). Pression 14,2-14,9 psi (≈ 98-103 kPa [déduit]), 18-27 °C (p.51).
- **Rayonnement** : le cratère bloque ~90 % des rayons cosmiques galactiques selon eux (p.63, Straume 2010) ; 16 cm de régolithe pour les éruptions solaires (p.63) ; briques de polyéthylène de 5 cm (p.64) ; « safe room » de 4 jours max (p.64-65). **Pas de dose visée, pas de g/cm², pas d'OLTARIS** : objectif qualitatif seulement. Donc d'aucun secours pour notre calcul de dose.
- **Poussière** : base à ≥ 70 m au-dessus de la couche supposée ; suitports ; labo BSL-4 à double sas (p.17, 65).
- **Éclairage / vie à bord** : LED rouge-bleu sur cycle 24 h, petits hublots, dôme vitré sur la cabine de commande ; couleurs des murs, VR, sport à 1 g (p.40-44, 58-59, 71-72). Pas de surfaces vitrées ni de lux.
- **Support de vie** : 210 m² de serre (≈ 13 m² par personne selon BIOS-3 ; exigence NASA 30 m² citée), 50 % de l'alimentation visée, eau recyclée à 93 % (p.13, 40-51).
- **Méthode** : exigences → études comparatives (lieu d'assemblage, lanceur, matériaux, géométrie des poutres) ; pas d'outil 3D nommé.
- **Défauts à connaître** : volume pressurisé 1 800 m³ (p.51) contre 2 750 m³ (p.79) ; masse de nourriture 61 t (p.52) mal chiffrée [déduit : ~6 t] ; g de Phobos « environ la moitié de 1 % » (p.57) alors que c'est ≈ 0,06 % [déduit] ; annexes incomplètes ; références en partie secondaires (sites d'actualité). **À utiliser comme exemple de structure d'exigences, pas comme source de valeurs.**
- **Application chez nous** : (1) fiche d'exigences du même type (équipage, pression, rayonnement, poussière, support de vie) ; (2) ordre de grandeur de serre : 13 m² par personne (à vérifier dans BIOS-3) ; (3) sas à double étage pour la poussière, comme le BSL-4 (principe de sas propre/sale) ; (4) ses références Simonsen & Nealy 1991 (NASA TP-3079, déjà dans RAYONNEMENT.md) et Geutersloh 2006 (polyéthylène, DOI 10.1016/j.nimb.2006.08.019).

## 4. Non lus, mais annoncés par le site
- **SmartReflectors gonflables** (miroirs Mylar pour amener la lumière aux établissements) ; **bien-être** (lumière naturelle, végétation, réalité étendue, mousses à O₂ passif). Contenu non vérifié : à lire (ResearchGate ouvert par toi dans le navigateur, ou demande du PDF à l'auteur).

## 5. Application à notre étude (à discuter ; rien n'a été modifié dans `atlas/`)

| Idée de Lagarde | Ce qu'on a déjà | Application proposée |
|---|---|---|
| Données externes → Rhino (jSwan/Grasshopper) | `generer_habitat.py` : MNT LOLA + `habitat.json` → `.3dm` par Python (rhino3dm) | Même principe, sans Grasshopper. Ajouter un fichier d'entrée `programme.json` (nombre d'équipiers, volumes minimaux) qui pilote les dimensions des modules. |
| EPW (météo horaire) pour orienter serres et PV | Soleil : horizon 360°, bande de hauteur ±1,54°, 90 % d'éclairement (`habitat.json`) | Générer un fichier d'éclairement horaire **propre au pôle** (pas d'interpolation min/max) lisible par Ladybug ; sert à placer les panneaux sur mât (97 % à 20 m). |
| Terrain → pente → implantation automatique | `etude_plan.py` : pente, route, mâts | Déjà fait ; documenter la méthode comme équivalent lunaire. |
| SIMOC → volumes et équipements | pas de bilan de support de vie | Définir un `programme.json` (équipage, surface de serre) ; SIMOC propose des configurations lunaires à explorer. |
| Lumière naturelle (SmartReflectors) | fenêtre-Terre vers la longitude 0 ; soleil rasant ≤ 2° | Étudier un puits de lumière à miroir orienté vers la bande solaire (azimut 104° ± crête) : à chiffrer quand l'article est lu. |
| Bien-être, végétation | modules sans aménagement | Ajouter un calque INTERIEUR (serre, séjour) au `.3dm`. |
| Phobos Base (méthode d'exigences) | — | Reprendre sa structure (exigences, crew protection, ISRU, poussière) pour la fiche d'exigences de l'habitat. |

### Pour notre site (l'étude en ligne)
- Section « Références et méthode » : citer ces papiers comme parentés de méthode (données → modèle 3D paramétrique), avec le niveau de lecture indiqué ci-dessus.
- Chapitre « L'habitat modélisé » : intégrer `habitat.glb` dans une visionneuse (three.js) à côté des figures existantes, avec les cotes de `cotes.json`.
- Ne rien y affirmer venant des papiers non lus.
- **Les modifications du site (`atlas/`) sont à faire par les sessions qui en ont la charge ; ce document peut leur servir de brief.**

## 6. Suite
- Lire les papiers 403 depuis ton navigateur.
- Écrire à Thomas Lagarde (page Contact du site) : toi seul décides et envoies ; je n'ai rien envoyé.
