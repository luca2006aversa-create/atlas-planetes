"""Dose annuelle INDICATIVE dans l'habitat selon l'épaisseur de régolithe.   *** NON destiné à la sécurité ***

Ordre de grandeur pour comparer des variantes d'esquisse, pas un calcul de radioprotection (qui demande
BON2020 + HZETRN/OLTARIS, voir RAYONNEMENT.md). Toutes les valeurs d'entrée sont dans cotes.json (statut « à vérifier »).

Méthode (3 étapes, volontairement simples)
1. Dose de référence en surface, rayonnement galactique (GCR), sans écran : fourchette H0 = 110 (max solaire) à 380 mSv/an
   (min solaire), Reitz, Berger & Matthiä 2012 (Planet. Space Sci. 74, 78) ; écart énorme : on garde la fourchette.
2. Courbe d'atténuation GCR dans le régolithe f(x), x en g/cm² : f = 1 − R_INF·(1 − exp(−x/LAMBDA)).
   Un seul point sourcé : sous 180 g/cm² (demi-sphère de régolithe) la dose reste ≈ 200 mSv/an, soit ≈ 25 % de moins que sans écran
   (Matthiä & Berger 2024, Space Weather). R_INF = 0,30 et LAMBDA = 80 g/cm² sont des HYPOTHÈSES qui redonnent ce point
   (f(180) ≈ 0,76). Le GCR est peu atténué (les secondaires compensent) : pas d'effet spectaculaire avant des mètres.
   Éruptions solaires (SEP) : exp(−x/LAMBDA_SEP), LAMBDA_SEP = 4 g/cm² (hypothèse d'après « les SEP passent sous les limites à ~4 g/cm² »,
   Matthiä & Berger 2024) ; dose SEP annuelle moyenne : « à sourcer », mise à 0 ici, voir l'événement d'août 1972 dans RAYONNEMENT.md.
3. Géométrie : l'épaisseur n'est pas la même dans toutes les directions. On lance des rayons depuis le centre d'un module à travers la
   butte (tronc à talus 35°, mêmes paramètres que generer_habitat.py) ; seule la voûte (demi-espace supérieur) est atténuée,
   car H0 est une dose de surface ; le sol est ignoré (limite : neutrons d'albédo). Couverture 0 = surface nue (référence).
   Dose = H0 · moyenne_directions f(x_dir) (flux supposé isotrope) × facteur d'horizon (ciel visible de habitat.json, cos-pondéré, ≈ 1 ici).
   Non pris en compte : albédo/neutrons du sol, coque et équipements, variation temporelle, SEP, effets sanitaires par organe.

Usage : python dose.py   -> sortie/dose.json et tableau
"""
import json
from pathlib import Path

import numpy as np

import generer_habitat as gh

ICI = Path(__file__).resolve().parent
RHO = 1.5            # g/cm3, régolithe tassé : 1,3 (surface) à 1,92 (>1 m) d'après Carrier 1991 via citations — à vérifier
H0_MIN, H0_MAX = 110.0, 380.0     # mSv/an, GCR en surface (Reitz 2012)
R_INF, LAMBDA = 0.30, 80.0        # hypothèses calées sur 180 g/cm² -> ~-25 %
LAMBDA_SEP = 4.0                  # g/cm2, hypothèse
LIMITES = {"ICRP 103 travailleur (20 mSv/an en moyenne)": 20.0, "NASA-STD-3001 carrière (600 mSv, tous âges)": 600.0}


def f_gcr(x):
    return 1 - R_INF * (1 - np.exp(-np.asarray(x) / LAMBDA))


def epaisseurs_directions(couv, diam=gh.DIAM, talus=gh.TALUS_DEG, n_mod=gh.N_MODULES, long_mod=gh.LONG_MOD, espace=gh.ESPACE, pas=0.1):
    """Épaisseur de régolithe (m) dans ~4000 directions du demi-espace supérieur, depuis le centre du module central."""
    r = diam / 2
    h = diam + couv
    L = n_mod * long_mod + (n_mod - 1) * espace
    a_top, b_top = L / 2 + r + couv, r + couv
    tan_t = np.tan(np.radians(talus))
    # directions : grille uniforme en cos(zenith) (poids égaux = isotrope)
    n = 4000
    k = np.arange(n) + 0.5
    cz = k / n                       # cos zénith ∈ (0,1)
    phi = np.pi * (3 - np.sqrt(5)) * k
    sz = np.sqrt(1 - cz ** 2)
    d = np.c_[sz * np.cos(phi), sz * np.sin(phi), cz]
    p0 = np.array([0.0, 0.0, r])
    # marche : distance t jusqu'à la sortie de la butte, en soustrayant le tronçon dans la cavité (cylindre rayon r, axe x)
    t = np.arange(0.0, 120.0, pas)
    P = p0[None, None, :] + t[None, :, None] * d[:, None, :]
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    zc = z - 0.0
    dedans_butte = (z <= h) & (np.abs(y) <= b_top + (h - z) / tan_t) & (np.abs(x) <= a_top + (h - z) / tan_t) & (z >= 0)
    dans_cavite = (y ** 2 + (z - r) ** 2 <= r * r) & (np.abs(x) <= L / 2)
    epais = (dedans_butte & ~dans_cavite).sum(1) * pas
    return d, epais


def facteur_horizon(hab):
    """Part du ciel (cos-pondérée) au-dessus de l'horizon local, >= hémisphère si l'horizon est négatif."""
    h = np.radians(np.array(hab["horizon"]["h"]))
    # flux isotrope sur surface horizontale : fraction de cos-poids au-dessus de l'horizon = 1 − sin²(h) si h>0
    return float(np.mean(np.where(h > 0, 1 - np.sin(h) ** 2, 1.0)))


def calcul(couv):
    hab = gh.lire_json(gh.HABITAT_JSON)
    d, ep = epaisseurs_directions(couv)
    if couv == 0:                    # référence : surface nue, sans habitat ni butte
        ep = np.zeros_like(ep)
    x = ep * 100 * RHO               # g/cm2 par direction
    fg = float(f_gcr(x).mean())      # H0 est une dose de surface (ciel + albédo) : on n'atténue que la voûte
    fh = facteur_horizon(hab)
    sep = float(np.exp(-x / LAMBDA_SEP).mean())              # indicateur relatif (1 = non protégé) – pas de dose
    return {"couverture_m": couv, "epaisseur_zenith_g_cm2": round(couv * 100 * RHO), "epaisseur_moyenne_dir_m": round(float(ep.mean()), 2),
            "epaisseur_min_dir_m": round(float(ep.min()), 2), "f_gcr_moyen": round(fg, 3), "f_horizon": round(fh, 3),
            "dose_mSv_an_min": round(H0_MIN * fg * fh), "dose_mSv_an_max": round(H0_MAX * fg * fh), "sep_transmis_relatif": round(sep, 4)}


def main():
    lignes = [calcul(c) for c in (0.0, 0.5, 1.0, 2.0, 3.0, 5.0)]
    print("INDICATIF - non destiné à la sécurité (hypothèses : voir en-tête)")
    print(f"{'couv.':>6} {'g/cm²(z)':>9} {'ép.moy m':>9} {'f_GCR':>6} {'mSv/an':>12}  SEP rel.")
    for l in lignes:
        print(f"{l['couverture_m']:>5.1f}m {l['epaisseur_zenith_g_cm2']:>9} {l['epaisseur_moyenne_dir_m']:>9} {l['f_gcr_moyen']:>6} "
              f"{l['dose_mSv_an_min']:>5}-{l['dose_mSv_an_max']:<5} {l['sep_transmis_relatif']}")
    print("Limites de comparaison :", LIMITES)
    out = {"AVERTISSEMENT": "indicatif, non destiné à la sécurité", "hypotheses": dict(RHO=RHO, H0_min=H0_MIN, H0_max=H0_MAX, R_INF=R_INF, LAMBDA=LAMBDA, LAMBDA_SEP=LAMBDA_SEP),
           "limites_mSv": LIMITES, "resultats": lignes}
    (gh.SORTIE).mkdir(exist_ok=True)
    (gh.SORTIE / "dose.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
