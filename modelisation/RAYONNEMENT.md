# Rayonnement à la surface lunaire — jeux de données et méthode

Recherche du 2026-11-11. Statut : valeurs lues dans des **extraits/résumés** (aucun article lu en entier) → « à vérifier ». Rien ici n'est destiné à la sécurité.

## Jeux de données et outils réutilisables

| Ressource | Ce que c'est | Valeur utile | Source / accès | Statut |
|---|---|---|---|---|
| LRO CRaTER | télescope à particules en orbite lunaire depuis 2009 | dose GCR divisée par ~2 du début de mission au pic de modulation solaire (qualitatif) | Spence et al. 2010, Space Sci. Rev. 150, 243, DOI 10.1007/s11214-009-9584-8 ; archive PDS-PPI https://pds-ppi.igpp.ucla.edu/volume/LROCRA_2XXX/DOCUMENT/VOLSIS.HTM ; Schwadron et al. 2012, JGR 117, E00H13 | à vérifier (chiffres de dose non extraits) |
| Chang'e-4 LND | dosimètre sur le sol de la face cachée | 13,2 µGy/h (dose absorbée totale, silicium) ; 3,1 µGy/h par neutres ; équivalent de dose ~57-60 µSv/h (presse seulement, soit ~1,4 mSv/jour) | Zhang et al. 2020, Science Advances 6, eaaz1334, DOI 10.1126/sciadv.aaz1334 | à vérifier ; ne pas mélanger µGy et µSv |
| Modèle GCR BON2020 | flux galactiques selon l'activité solaire, erreur moyenne < 1 % vs mesures (résumé) | — | Slaba & Whitman 2020, Space Weather, DOI 10.1029/2020SW002456 ; logiciel NASA MSC-26835-1 https://software.nasa.gov/software/MSC-26835-1 | élevé |
| OLTARIS / HZETRN | outil web NASA (transport de particules dans des géométries), gratuit avec inscription validée | — | https://oltaris.nasa.gov/ | élevé |
| Éruption d'août 1972 | événement de protons solaires de référence ; ~69 % de la fluence > 10 MeV du cycle 20 | pic ~10⁶ protons/cm²·s > 10 MeV | King 1974, J. Spacecraft Rockets 11, 401 (citation secondaire) ; arXiv:2405.00143 | à vérifier |
| Matthiä & Berger 2024 | GCR et SEP sous une demi-sphère de régolithe | 180 g/cm² : ≈ 200 mSv/an GCR (≈ −25 % vs sans écran) ; SEP sous les limites 30 j dès ~4 g/cm² | Space Weather, DOI 10.1029/2024SW004095 ; https://elib.dlr.de/210448 | à vérifier |
| Reitz, Berger, Matthiä 2012 | dose GCR de surface | ~380 mSv/an (min solaire), ~110 mSv/an (max) | Planet. Space Sci. 74, 78 ; https://ui.adsabs.harvard.edu/abs/2012P&SS...74...78R/abstract | moyen-élevé |
| Simonsen & Nealy 1991 | doses dans des habitats lunaires sous régolithe | tables non lues | NASA TP-3079 https://www.nasa.gov/wp-content/uploads/static/history/alsj/WOTM/NASA_TP_3079.pdf | à lire |
| Horizon / cratères | réduction de dose dans un cratère ; GCR PHITS : −44,9 % à 15 m de profondeur, −10,7 % à 5 m ; les secondaires limitent le gain | — | Phipps, NESF 2021 ; Burahmah & Heilbronn 2023, Aerospace 10, 970 https://www.mdpi.com/2226-4310/10/11/970 | à vérifier |

**Non trouvé / non cherché** : ExoMars FREND, Chandrayaan, ARTEMIS, TLD Apollo, CREME, modèle SEP du JPL, limites ESA, et les valeurs précises de NASA-STD-3001 (30 jours, annuelle, organes). Une première piste : Rév. B (2022-01-05) donne 600 mSv de dose efficace de carrière ; la Rév. C (2023-09-15) la remplace — **lire le PDF**.

Limites de dose de comparaison : NASA-STD-3001 vol. 1 (Rév. B) carrière 600 mSv https://www.nasa.gov/wp-content/uploads/2020/10/2022-01-05_nasa-std-3001_vol.1_rev._b_final_draft_with_signature_010522.pdf ; ICRP 103 : travailleurs 20 mSv/an en moyenne sur 5 ans, public 1 mSv/an.

## Méthode proposée (dose.py)

1. Dose GCR de surface H0 = 110-380 mSv/an (fourchette de Reitz 2012, selon le cycle solaire).
2. Atténuation dans le régolithe `f(x) = 1 − R·(1 − e^(−x/λ))`, x en g/cm² (= épaisseur × densité, 1,5 g/cm³ retenu). **Seul un point est sourcé** (180 g/cm² → ≈ −25 %) ; R = 0,30 et λ = 80 g/cm² sont des hypothèses. Éruptions solaires : transmission `e^(−x/4 g/cm²)` (hypothèse).
3. Géométrie : lancer de rayons depuis le centre d'un module à travers la butte réelle de l'esquisse (talus 35°) ; moyenne de f sur la voûte.
4. Facteur d'horizon : part du ciel au-dessus de l'horizon calculé dans `habitat.json` (≈ 1 ici : la crête est dégagée, horizon ±3°).

Résultats indicatifs (`python dose.py`, `sortie/dose.json`) : surface nue 110-380 mSv/an ; avec 0,5 à 5 m de régolithe 77-270 mSv/an environ — **la dose GCR baisse peu avec l'épaisseur** (≈ −30 % au mieux), alors que les éruptions solaires sont presque entièrement arrêtées dès ~0,5 m. Même avec 3 m, on reste bien au-dessus de 20 mSv/an (ICRP travailleurs) : le séjour (durée, rotations) devient un paramètre de conception, pas seulement l'épaisseur.

## Pistes pour améliorer (à faire)
- Lire CRaTER/Chang'e-4 pour caler H0 mesuré (mêmes unités) ; remplacer f(x) par une courbe publiée (OLTARIS avec la géométrie 3D exportée en .obj).
- Ajouter une dose SEP annuelle sourcée (événements de référence) et le temps de séjour.
- Poser à Brand Griffin : quelle limite de dose, quelle durée de mission et quelle couverture il retient pour un habitat.
