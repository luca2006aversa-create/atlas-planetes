"""Essai 2 — pôle sud lunaire : relief, pentes, ensoleillement, zones favorables.

Lit le MNT LOLA LDEM_875S_20M (NASA PDS, domaine public), polaire stéréographique,
centré sur le pôle sud, 7584 × 7584 px à 20 m (150 km de côté), et produit une planche.

Méthode d'ensoleillement (approchée, assumée) :
- horizon calculé tous les 7,5° d'azimut sur une grille à 160 m, jusqu'à 70 km,
  en tenant compte de la courbure de la Lune (chute de d²/2R : 1,4 km à 70 km) ;
- près du pôle, le soleil tourne autour de l'horizon en un jour lunaire (29,5 j) ;
  sa hauteur vaut ≈ déclinaison + colatitude × cos(écart de longitude) ;
  déclinaison entre −1,54° et +1,54° au fil de l'année ;
- disque solaire de 0,53° : un pixel est éclairé en partie quand le soleil chevauche l'horizon.

Usage : python pole_sud.py  (lit ../../donnees/lola/ldem_875s_20m.img)
"""
from pathlib import Path
import time

import numpy as np
from scipy import ndimage
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

ICI = Path(__file__).resolve().parent
IMG = ICI.parents[1] / "donnees" / "lola" / "ldem_875s_20m.img"
SORTIES = ICI / "sorties"
SORTIES.mkdir(exist_ok=True)

R = 1737400.0          # rayon de référence (m)
N, PAS, OFF = 7584, 20.0, 3791.5
OBLIQUITE = 1.54       # inclinaison de l'axe lunaire sur l'écliptique (°)
DEMI_DISQUE = 0.265    # demi-diamètre apparent du soleil (°)

# Palette SiteScope : encre + pastels, une touche vive.
ENCRE, PAPIER, DOUX, VIF = "#1d2433", "#f6f4ef", "#6b7280", "#e4572e"
# Inter n'est pas installée pour matplotlib : Segoe UI en attendant.
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9,
                     "text.color": ENCRE, "axes.edgecolor": DOUX})


def lire_mnt():
    dn = np.fromfile(IMG, dtype="<i2").reshape(N, N)
    return dn.astype(np.float32) * 0.5            # hauteur (m) / sphère de 1737,4 km


def vers_pixel(lat, lon, pas=PAS):
    """lat/lon (°) → (ligne, colonne) dans une grille de pas `pas` centrée sur le pôle."""
    rho = 2 * R * np.tan(np.radians(90 + lat) / 2)
    x, y = rho * np.sin(np.radians(lon)), rho * np.cos(np.radians(lon))
    n = N * PAS / pas
    return (n / 2 - y / pas), (x / pas + n / 2)


def grille_latlon(n, pas):
    c = (np.arange(n) - n / 2 + 0.5) * pas
    x, y = np.meshgrid(c, -c)
    rho = np.hypot(x, y)
    lat = -90 + np.degrees(2 * np.arctan(rho / (2 * R)))
    lon = np.degrees(np.arctan2(x, y))
    return lat, lon


def pentes(h, pas):
    gy, gx = np.gradient(h, pas)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def ombrage(h, pas, az=315, alt=35):
    gy, gx = np.gradient(h, pas)
    pente = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    a, z = np.radians(az), np.radians(90 - alt)
    return np.clip(np.cos(z) * np.cos(pente) + np.sin(z) * np.sin(pente) * np.cos(a - aspect), 0, 1)


def horizons(h, pas, azimuts, dmax=70000.0, ndist=55):
    """Angle d'horizon (°) pour chaque azimut (0 = vers la longitude 0, sens horaire = vers l'est)."""
    n = h.shape[0]
    dists = np.unique(np.round(np.geomspace(pas, dmax, ndist) / pas).astype(int))
    hz = np.full((len(azimuts),) + h.shape, -90.0, dtype=np.float32)
    for k, a in enumerate(np.radians(azimuts)):
        best = hz[k]
        for d in dists:
            dc, dr = int(round(d * np.sin(a))), int(round(-d * np.cos(a)))
            if abs(dc) >= n or abs(dr) >= n:
                continue
            s = np.hypot(dc, dr) * pas
            dst = h[max(0, -dr):n - max(0, dr), max(0, -dc):n - max(0, dc)]   # point observé
            src = h[max(0, dr):n - max(0, -dr), max(0, dc):n - max(0, -dc)]   # obstacle
            ang = np.degrees(np.arctan((src - dst - s * s / (2 * R)) / s))
            vue = best[max(0, -dr):n - max(0, dr), max(0, -dc):n - max(0, dc)]
            np.maximum(vue, ang, out=vue)
    return hz


def ensoleillement(hz, azimuts, lat, lon, ndecl=12):
    colat = 90 + lat
    decl = OBLIQUITE * np.sin(2 * np.pi * (np.arange(ndecl) + 0.5) / ndecl)
    frac = np.zeros(lat.shape, np.float32)
    marge_max = np.full(lat.shape, -90.0, np.float32)
    for k, a in enumerate(azimuts):
        base = colat * np.cos(np.radians(a - lon))       # hauteur du soleil hors déclinaison
        for d in decl:
            e = base + d - hz[k]
            frac += np.clip(e / (2 * DEMI_DISQUE) + 0.5, 0, 1)
            np.maximum(marge_max, e, out=marge_max)
    frac /= len(azimuts) * ndecl
    ombre_permanente = marge_max < -DEMI_DISQUE           # jamais un bout de soleil
    return frac, ombre_permanente


def main():
    t0 = time.time()
    h20 = lire_mnt()
    print(f"MNT lu : {h20.min():.0f} à {h20.max():.0f} m ({time.time()-t0:.0f} s)")

    h40 = h20.reshape(N // 2, 2, N // 2, 2).mean((1, 3))
    pente40 = pentes(h40, 40.0)
    ombre40 = ombrage(h40, 40.0)

    f = 8                                                   # 20 m × 8 = 160 m
    h160 = h20.reshape(N // f, f, N // f, f).mean((1, 3))
    n160 = h160.shape[0]
    azimuts = np.arange(0, 360, 7.5)
    hz = horizons(h160, 160.0, azimuts)
    print(f"horizons : {len(azimuts)} azimuts ({time.time()-t0:.0f} s)")
    lat, lon = grille_latlon(n160, 160.0)
    frac, psr = ensoleillement(hz, azimuts, lat, lon)
    print(f"ensoleillement : max {frac.max()*100:.0f} %, ombre permanente {psr.mean()*100:.1f} % "
          f"de la zone ({time.time()-t0:.0f} s)")

    pente160 = ndimage.zoom(pente40, 40 / 160, order=1)[:n160, :n160]
    # Près du bord, l'horizon au-delà du MNT est inconnu → soleil surestimé. On écarte 15 km.
    bande = int(15000 / 160)
    fiable = np.zeros_like(psr)
    fiable[bande:-bande, bande:-bande] = True
    favorable = np.where((pente160 < 8) & fiable, np.digitize(frac, [0.5, 0.6, 0.7]), 0)   # 0 = non, 1..3
    glace = psr & (pente160 < 15)
    km2 = 0.16 ** 2
    for k, s in zip((1, 2, 3), ("50", "60", "70")):
        print(f"soleil ≥ {s} % et pente < 8° : {(favorable >= k).sum() * km2:.1f} km²")

    np.savez_compressed(SORTIES / "resultats_160m.npz", ensoleillement=frac, ombre_permanente=psr,
                        pente=pente160, hauteur=h160)
    planche(h40, ombre40, pente40, frac, psr, favorable, glace, bande)
    print(f"planche écrite ({time.time()-t0:.0f} s)")


LIEUX = [("Shackleton", -89.67, 129.78), ("de Gerlache", -88.5, -87.1),
         ("Shoemaker", -88.1, 44.9), ("Sverdrup", -88.3, -152.0)]


def habiller(ax, titre, pas, n):
    ax.set_title(titre, loc="left", fontsize=10, fontweight="semibold", pad=6)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    c = n / 2
    ax.plot(c, c, marker="+", color=VIF, ms=9, mew=1.6)
    ax.annotate("pôle sud", (c, c), xytext=(-8, 6), textcoords="offset points", ha="right", color=VIF,
                fontsize=7.5, fontweight="semibold",
                bbox=dict(boxstyle="round,pad=0.15", fc=PAPIER, ec="none", alpha=0.8))
    for nom, la, lo in LIEUX:
        r, col = vers_pixel(la, lo, pas)
        ax.annotate(nom, (col, r), color=ENCRE, fontsize=7.5, ha="center",
                    bbox=dict(boxstyle="round,pad=0.15", fc=PAPIER, ec="none", alpha=0.8))
    km10 = 10000 / pas                                     # échelle 10 km
    ax.plot([n * 0.06, n * 0.06 + km10], [n * 0.95] * 2, color=ENCRE, lw=2.5, solid_capstyle="butt")
    ax.text(n * 0.06 + km10 / 2, n * 0.93, "10 km", ha="center", fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.15", fc=PAPIER, ec="none", alpha=0.8))


def planche(h40, ombre40, pente40, frac, psr, favorable, glace, bande):
    n40, n160 = h40.shape[0], frac.shape[0]
    fig, axs = plt.subplots(2, 2, figsize=(11.7, 12.6), facecolor=PAPIER)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.9, bottom=0.07, wspace=0.06, hspace=0.12)
    fig.text(0.03, 0.955, "Pôle sud de la Lune — lecture de site", fontsize=17, fontweight="semibold")
    fig.text(0.03, 0.932, "Essai 2 · prospective planètes · MNT LOLA 20 m, de 87,5° S au pôle "
             "(150 × 150 km), projection polaire stéréographique", color=DOUX, fontsize=9)

    relief = LinearSegmentedColormap.from_list("relief", ["#2b3a55", "#8fa3bf", "#e8e1cf", "#d9a88a", "#b5654a"])
    ax = axs[0, 0]
    ax.imshow(h40 / 1000, cmap=relief, vmin=-5, vmax=3.5)
    ax.imshow(ombre40, cmap="gray", alpha=0.45)
    m = plt.cm.ScalarMappable(cmap=relief, norm=plt.Normalize(-5, 3.5))
    fig.colorbar(m, ax=ax, fraction=0.035, pad=0.01, label="altitude (km, sphère de 1 737,4 km)")
    habiller(ax, "1. Relief", 40.0, n40)

    ax = axs[0, 1]
    bornes = [0, 5, 8, 15, 25, 90]
    cp = ListedColormap(["#e9efe4", "#c9dcc0", "#f2dfa7", "#e9a77f", "#b5654a"])
    ax.imshow(pente40, cmap=cp, norm=BoundaryNorm(bornes, cp.N))
    ax.imshow(ombre40, cmap="gray", alpha=0.25)
    ax.legend(handles=[Patch(color=cp(i), label=l) for i, l in enumerate(
        ["< 5°", "5–8°  (limite d'atterrissage)", "8–15°", "15–25°", "> 25°"])],
        loc="lower right", fontsize=7.5, frameon=True, facecolor=PAPIER, edgecolor="none")
    habiller(ax, "2. Pentes", 40.0, n40)

    ax = axs[1, 0]
    soleil = LinearSegmentedColormap.from_list("soleil", ["#151b28", "#3c4a66", "#a39a86", "#f2d98d", "#fff6d5"])
    ax.imshow(frac * 100, cmap=soleil, vmin=0, vmax=90)
    ax.contour(psr, levels=[0.5], colors=["#7fb6d9"], linewidths=0.6)
    m = plt.cm.ScalarMappable(cmap=soleil, norm=plt.Normalize(0, 90))
    fig.colorbar(m, ax=ax, fraction=0.035, pad=0.01, label="part du temps au soleil (%, moyenne annuelle)")
    habiller(ax, "3. Ensoleillement (contour bleu : ombre permanente)", 160.0, n160)

    ax = axs[1, 1]
    ax.imshow(ombre40, cmap="gray", alpha=0.55, extent=(-0.5, n160 - 0.5, n160 - 0.5, -0.5))
    km2 = 0.16 ** 2
    calque = np.zeros((n160, n160, 4))
    calque[glace] = matplotlib.colors.to_rgba("#7fb6d9", 0.8)
    # Les bonnes zones sont minuscules : on les épaissit à l'affichage (pas dans les surfaces).
    for k, coul in ((1, "#f2b38f"), (2, VIF)):
        calque[ndimage.binary_dilation(favorable >= k, iterations=2)] = matplotlib.colors.to_rgba(coul, 0.95)
    ax.imshow(calque)
    ax.add_patch(matplotlib.patches.Rectangle((bande, bande), n160 - 2 * bande, n160 - 2 * bande,
                 fill=False, ls="--", lw=0.8, ec=DOUX))
    ax.text(bande + 4, bande + 4, "zone fiable (horizon complet)", va="top", fontsize=7, color=DOUX)
    meilleurs, nb = ndimage.label(favorable >= 3)
    for cy, cx in ndimage.center_of_mass(favorable >= 3, meilleurs, range(1, nb + 1)):
        ax.plot(cx, cy, "o", ms=11, mfc="none", mec=ENCRE, mew=1.1)
    ax.legend(handles=[
        Patch(color=VIF, label=f"soleil ≥ 60 % et pente < 8° : {(favorable >= 2).sum()*km2:.0f} km² — énergie, base"),
        Patch(color="#f2b38f", label=f"soleil 50–60 % et pente < 8° : {((favorable == 1)).sum()*km2:.0f} km²"),
        plt.Line2D([], [], marker="o", ls="", mfc="none", mec=ENCRE,
                   label=f"cercle : ≥ 70 % du temps au soleil ({(favorable >= 3).sum()*km2:.1f} km² en tout)"),
        Patch(color="#7fb6d9", label=f"ombre permanente, pente < 15° : {glace.sum()*km2:.0f} km² — piège froid, glace possible")],
        loc="lower right", fontsize=7.5, frameon=True, facecolor=PAPIER, edgecolor="none")
    habiller(ax, "4. Zonage spéculatif", 160.0, n160)

    fig.text(0.03, 0.035, "Sources : NASA/GSFC, LRO LOLA, LDEM_875S_20M (PDS, domaine public). "
             "Ensoleillement calculé ici : horizon tous les 7,5° sur une grille de 160 m, jusqu'à 70 km, "
             "courbure comprise ; approximation à vérifier avec les cartes officielles d'illumination LOLA.",
             color=DOUX, fontsize=7.5, wrap=True)
    fig.savefig(SORTIES / "planche_pole_sud.png", dpi=150, facecolor=PAPIER)


if __name__ == "__main__":
    main()
