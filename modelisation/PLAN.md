# Feuille de route — modéliser de premières habitations lunaires (2 semaines)

Départ : 2026-11-11. Base : étude « Choisir un site au pôle sud de la Lune » (`atlas/etude/`) et son esquisse (3 modules 12 × 8 m, 3 m de régolithe, talus 35°, butte ≈ 83 × 45 × 11 m, crête azimut 104°).

## Fait (j0)
- `generer_habitat.py` : lit le MNT LOLA 20 m + `habitat.json`, écrit `sortie/habitat.3dm` (calques TERRAIN, MODULES, REGOLITHE, FENETRE_TERRE, COTES, SOLEIL, TERRE), `.obj`, `.glb`, `habitat_meta.json`. Relecture du .3dm : 19 objets, identiques. Rendu de contrôle `rendu.py` → `sortie/rendu.png`. Butte calculée 83,4 × 45,4 m, 11 m : retrouve l'étude.
- `cotes.json` + `COTES.md` : 24 grandeurs (2 vérifiées, 4 calculées, 11 à vérifier, 7 à sourcer).
- `RAYONNEMENT.md` + `dose.py` : jeux de données, méthode, dose indicative par épaisseur.
- Environnement : Python 3.12 ; installés : rhino3dm 8.35, shapely, trimesh, ifcopenshell, scipy, matplotlib. **Rhino lui-même n'est pas installé** (seul « Rhino Installer Engine » présent) ; non installé, logiciel payant : ouvrir le .3dm sur un poste avec Rhino 8 (ou la version d'essai de McNeel, à ta décision).

## Jalons
| Jours | Jalon | Livrable |
|---|---|---|
| 1-2 | Ouvrir `habitat.3dm` dans Rhino ; vérifier unités (m), calques, repère ; corriger ce qui gêne | liste d'écarts |
| 3-4 | Remplacer les cylindres par des modules détaillés (coque, planchers, cloisons) ; sas et fenêtre-Terre réels | `habitat_v2.3dm` |
| 5-6 | Variantes : nombre de modules, couverture 2/3/5 m, talus, orientation de la fenêtre | tableau comparatif |
| 7-8 | Cotes sourcées : lire les 11 « à vérifier » dans les articles, chercher les 7 « à sourcer » | `cotes.json` à jour |
| 9-10 | Rayonnement : caler dose.py sur CRaTER/Chang'e-4 ; essai OLTARIS (inscription) sur la géométrie exportée | `RAYONNEMENT.md` v2 |
| 11-12 | Plans, coupes, planches (cotes sur le plan, ombres, vue depuis la fenêtre) | planches |
| 13-14 | Relecture avec Brand Griffin ; décision sur la suite (outil SiteScope ?) | notes de relecture |

## Risques
- Terrain : MNT de 20 m, relief fin absent → le sol sous l'habitat est lissé ; à lever avec un MNT plus fin si disponible.
- Pression interne ≈ 101 kPa ≫ charge de régolithe ≈ 7 kPa : la coque est un récipient sous pression, pas une voûte de régolithe (voir COTES.md).
- Dose : GCR peu atténué par le régolithe (≈ −30 % au mieux) ; courbe d'atténuation **hypothétique** (un seul point sourcé) ; ne jamais présenter ces chiffres comme dimensionnement de sécurité.
- Sources : la plupart des valeurs viennent d'extraits, pas d'articles lus ; thermique (crête éclairée, 1 m), micrométéorites, angle de repos : aucune valeur sourcée.
- Pas de Rhino ici : le .3dm n'a pas été ouvert dans Rhino, seulement relu avec rhino3dm.

## Questions
- Luca : quelle pression interne et quelle durée de séjour ? faut-il enterrer partiellement les modules (le plan actuel les pose sur le sol sous une butte) ? disposes-tu de Rhino 8 ou d'une licence étudiante ?
- Brand Griffin : couverture de régolithe retenue dans ses projets, pression, limite de dose visée, valeurs thermiques de crête éclairée, hypothèse d'angle de repos.

## Liens
- Étude en ligne : le dossier `atlas/etude/` (index.html) ; sorties réutilisables : `habitat.json` (soleil, Terre, horizon), `plan.json`.
- SiteScope : `backend/app/core/echange.py` écrit déjà `.ifc`, `.obj`, `.glb`, avec scène recentrée et altitudes réelles ; la même convention est suivie ici (origine locale, `alt_ref_m` dans `habitat_meta.json`). Futur outil : une page « lune » dans SiteScope qui lit `habitat.json`/`cotes.json`, avec échange IFC via ifcopenshell (installé). Tâche #247 de SiteScope non retrouvée sous `pilotage/donnees/taches/` : à localiser.

## Pistes d'inspiration (site spacearchitecture.fr, Thomas Lagarde — lu le 2026-11-12)
Page d'accueil et liste d'articles seulement ; les articles eux-mêmes ne sont pas lus (ResearchGate / Google Slides à ouvrir).
- Inflatable SmartReflectors (ASCE Earth & Space 2024) : miroirs gonflables en Mylar pour amener la lumière aux installations extraterrestres. Pertinent pour la lumière naturelle d'un habitat sous régolithe (fenêtre-Terre, puits de lumière). https://www.researchgate.net/publication/380096602_Inflatable_SmartReflectors_for_Multiple_Human_Space_Exploration_Applications
- IAC 2024, bien-être dans les habitats (Lagarde, Cohen, Alder, Kumar) : lumière naturelle, végétation, réalité étendue, mousses pour l'oxygène passif. Pertinent pour l'intérieur des modules.
- Phobos Base (AIAA SDC 2017, U. Houston) : exemple d'habitat sur un petit corps. http://spacearchitect.org/pubs/AIAA-SDC-2017-PhobosBase-UHouston.pdf
- BIOSS : système biologique d'oxygène et de nourriture pour le support de vie.
- À faire : lire ces documents et en tirer des idées de plans intérieurs et de lumière ; contact possible via la page Contact du site.
