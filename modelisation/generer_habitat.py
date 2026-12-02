"""Modélisation de l'habitat lunaire (pôle sud, crête Shackleton – de Gerlache) : terrain + modules + butte.

Sorties (dossier sortie/) :
  habitat.3dm   Rhino (rhino3dm, sans Rhino installé) — calques TERRAIN, MODULES, REGOLITHE, FENETRE_TERRE, COTES, SOLEIL, TERRE
  habitat.obj   maillage lisible partout (une zone « g » par calque)
  habitat.glb   glTF binaire, visible dans le navigateur (viewer.html) et Blender
  habitat_meta.json  paramètres, repère, comptage des objets (sert à la validation)

REPÈRE : mètres. X = est, Y = nord (vrai, = azimut 0° du fichier habitat.json), Z = haut.
  Origine (0, 0) = point d'habitat de plan.json. Z = 0 = altitude du point d'habitat (ALT_REF = 1957 m
  au-dessus de la sphère de 1737,4 km, MNT LOLA). On recentre à l'horizontale ; l'altitude réelle = Z + ALT_REF.
  (Même règle que SiteScope : scène recentrée, altitudes retrouvables.)
  Le terrain est la grille du MNT LOLA 20 m (rééchantillonnée au pas PAS_TERRAIN, bilinéaire) : le relief
  fin (< 20 m) n'existe pas dans la donnée — le sol est donc lissé, à reprendre avec un levé / un MNT plus fin.

HYPOTHÈSES D'ESQUISSE (mêmes que atlas/etude/etude.js, à dimensionner — voir COTES.md) :
  3 modules cylindriques à axe horizontal (Ø 8 m, L 12 m) alignés sur la crête (azimut CRETE_AZ), 1 m entre eux ;
  3 m de régolithe au-dessus de la clé, talus à 35° ; sas à l'est (bout +u) ; fenêtre-Terre taillée côté Terre.
  Les modules sont POSÉS sur le sol local (pas enterrés) : butte = remblai de régolithe autour d'eux.

Usage :  python generer_habitat.py [--pas 10] [--rayon 300]
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
SORTIE = ICI / "sortie"
HABITAT_JSON = RACINE / "atlas" / "etude" / "donnees" / "habitat.json"
PLAN_JSON = RACINE / "atlas" / "etude" / "donnees" / "plan.json"
MNT = RACINE / "donnees" / "lola" / "ldem_875s_20m.img"

# ───────────── PARAMÈTRES (modifier ici) ─────────────
N_MODULES = 3
DIAM = 8.0            # m, diamètre intérieur-extérieur de la coque (esquisse : pas d'épaisseur de coque)
LONG_MOD = 12.0       # m, longueur d'un module
ESPACE = 1.0          # m entre modules
COUVERTURE = 3.0      # m de régolithe au-dessus de la clé de voûte
TALUS_DEG = 35.0      # pente du talus de la butte (angle de repos supposé ~35°, à sourcer : cotes.json)
SAS_LONG, SAS_LARG, SAS_HAUT = 8.0, 5.0, 3.0   # m
FEN_RAYON = 0.45      # km, longueur du cône de vue (sert au dessin)
FEN_DEMI_ANGLE = 8.0  # ° demi-ouverture du cône (Terre : libration ±8°)
FEN_HAUT = 3.0        # m, hauteur de la fente côté coque
PAS_TERRAIN = 10.0    # m
RAYON_TERRAIN = 300.0  # m, demi-côté du carré de terrain
OEIL = 1.6            # m au-dessus du plancher (pour le soleil, la Terre)
N_FACES_CYL = 48      # facettes par cylindre
R_CIEL = 120.0        # m, rayon de la sphère de repère pour SOLEIL / TERRE
# ─────────────────────────────────────────────────────

PAS_MNT, N_MNT, R_LUNE = 20.0, 7584, 1737400.0


def lire_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


# ───────────── maillage minimal ─────────────
class Maillage:
    """Sommets (n,3) float64 + triangles (m,3) int."""

    def __init__(self, v=None, f=None):
        self.v = np.zeros((0, 3)) if v is None else np.asarray(v, float)
        self.f = np.zeros((0, 3), int) if f is None else np.asarray(f, int)

    def __iadd__(self, o: "Maillage"):
        self.f = np.vstack([self.f, o.f + len(self.v)])
        self.v = np.vstack([self.v, o.v])
        return self

    def transformer(self, R, t):
        return Maillage(self.v @ np.asarray(R).T + np.asarray(t), self.f.copy())

    def volume(self):
        a, b, c = (self.v[self.f[:, i]] for i in range(3))
        return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


def boite(l, w, h):
    """Boîte centrée en x,y, de z=0 à h."""
    x, y = l / 2, w / 2
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)]
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return Maillage(v, f)


def cylindre_x(l, r, n=N_FACES_CYL):
    """Cylindre d'axe x, centré en (0,0,r) : de z=0 (tangent au sol) à z=2r."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    y, z = r * np.cos(a), r + r * np.sin(a)
    v = np.vstack([np.c_[np.full(n, -l / 2), y, z], np.c_[np.full(n, l / 2), y, z], [[-l / 2, 0, r], [l / 2, 0, r]]])
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j), (i, n + j, n + i), (2 * n, j, i), (2 * n + 1, n + i, n + j)]
    return Maillage(v, f)


def rot_z(az_deg_math):
    c, s = np.cos(np.radians(az_deg_math)), np.sin(np.radians(az_deg_math))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def grille_terrain(zfun, demi, pas):
    g = np.arange(-demi, demi + 0.1, pas)
    X, Y = np.meshgrid(g, g)
    Z = zfun(X, Y)
    n = len(g)
    v = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    idx = np.arange(n * n).reshape(n, n)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    f = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
    return Maillage(v, f), (g, Z)


# ───────────── terrain depuis le MNT LOLA ─────────────
def fabriquer_zfun(hab):
    """Retourne zfun(x, y) en m locaux (origine = habitat, Z relatif). Lit le MNT 20 m."""
    from scipy import ndimage
    hx, hy = hab["xy"][0] * 1000, hab["xy"][1] * 1000
    dn = np.fromfile(MNT, dtype="<i2").reshape(N_MNT, N_MNT)
    # fenêtre autour du point (±1 km) pour rester léger
    c0 = int(round(hx / PAS_MNT + N_MNT / 2 - 0.5)); r0 = int(round(-hy / PAS_MNT + N_MNT / 2 - 0.5))
    w = 60
    sub = dn[r0 - w:r0 + w + 1, c0 - w:c0 + w + 1].astype(np.float64) * 0.5
    # coordonnées pixels → m (est, nord) relatifs au point d'habitat
    def zfun(X, Y):
        c = (hx + X) / PAS_MNT + N_MNT / 2 - 0.5 - (c0 - w)
        r = -(hy + Y) / PAS_MNT + N_MNT / 2 - 0.5 - (r0 - w)
        return ndimage.map_coordinates(sub, [r, c], order=3, mode="nearest")
    z0 = float(zfun(np.array([0.0]), np.array([0.0]))[0])
    return (lambda X, Y: zfun(X, Y) - z0), z0


# ───────────── construction ─────────────
def construire(pas=PAS_TERRAIN, demi=RAYON_TERRAIN):
    hab = lire_json(HABITAT_JSON)
    crete_az = hab["terrain"]["crete_az"]                 # ° azimut (depuis le nord, sens horaire)
    alt_ref = hab["alt"]
    zfun, z0_mnt = fabriquer_zfun(hab)
    th = np.radians(crete_az)
    # axe u (le long de la crête, vers l'est ≈ 104°) et v (côté Terre, = u tourné de −90° ≈ azimut 14°)
    u = np.array([np.sin(th), np.cos(th), 0.0])
    v = np.array([np.sin(th - np.pi / 2), np.cos(th - np.pi / 2), 0.0])
    ang_math = 90 - crete_az                              # azimut → angle mathématique (x vers l'est, y vers le nord)
    R = rot_z(ang_math)                                   # x local → u ; y local → v (côté Terre)

    # sol à l'emprise des modules : on pose les modules au sol moyen sous eux (replat, pente 0,7°)
    L_tot = N_MODULES * LONG_MOD + (N_MODULES - 1) * ESPACE
    pts = [i * (LONG_MOD + ESPACE) * u - (L_tot - LONG_MOD) / 2 * u for i in range(N_MODULES)]
    z_pose = float(np.mean([zfun(np.array([p[0]]), np.array([p[1]]))[0] for p in pts]))
    r = DIAM / 2
    haut_butte = DIAM + COUVERTURE                        # m au-dessus du sol de pose
    tan_t = np.tan(np.radians(TALUS_DEG))
    run = haut_butte / tan_t
    demi_plateau_v = r + COUVERTURE                       # demi-largeur du sommet (à la hauteur haut_butte)
    demi_L = L_tot / 2 + (r + COUVERTURE)                 # demi-long du sommet
    demi_B = demi_plateau_v + run                         # demi-largeur à la base
    demi_Lb = demi_L + run

    couches: dict[str, Maillage] = {k: Maillage() for k in ("TERRAIN", "MODULES", "REGOLITHE", "FENETRE_TERRE", "SOLEIL", "TERRE")}
    lignes: dict[str, list] = {"COTES": [], "SOLEIL": [], "TERRE": []}
    textes: list = []                                     # (point, texte) → COTES

    # (a) terrain
    mt, (g, Zg) = grille_terrain(zfun, demi, pas)
    couches["TERRAIN"] += mt

    # (b) modules
    for i, p in enumerate(pts):
        m = cylindre_x(LONG_MOD, r).transformer(R, [p[0], p[1], z_pose])
        couches["MODULES"] += m
    # sas : boîte à l'est (bout +u)
    ps_ = (L_tot / 2 + SAS_LONG / 2) * u
    couches["MODULES"] += boite(SAS_LONG, SAS_LARG, SAS_HAUT).transformer(R, [ps_[0], ps_[1], z_pose])

    # butte de régolithe : tronc de pyramide (rectangle arrondi simplifié en rectangle aux angles) + base au sol
    def tronc(a_top, b_top, a_bas, b_bas, h, z_base):
        v = [(-a_bas, -b_bas, 0), (a_bas, -b_bas, 0), (a_bas, b_bas, 0), (-a_bas, b_bas, 0),
             (-a_top, -b_top, h), (a_top, -b_top, h), (a_top, b_top, h), (-a_top, b_top, h)]
        f = [(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (0, 2, 1), (0, 3, 2)]
        return Maillage(v, f).transformer(np.eye(3), [0, 0, z_base])
    butte = tronc(demi_L, demi_plateau_v, demi_Lb, demi_B, haut_butte, z_pose).transformer(R, [0, 0, 0])
    couches["REGOLITHE"] += butte

    # fenêtre-Terre : fente (prisme) taillée côté Terre dans le talus, de la coque au bord de la butte
    larg_f = 2.0 * np.tan(np.radians(FEN_DEMI_ANGLE)) * 12.0 + 2.0     # largeur de la fente à sa sortie (cadrage ±8° sur 12 m)
    long_f = demi_B - r * 0.6
    fen = boite(3.0, long_f, FEN_HAUT).transformer(np.eye(3), [0, r * 0.6 + long_f / 2, z_pose + r - FEN_HAUT / 2]).transformer(R, [0, 0, 0])
    couches["FENETRE_TERRE"] += fen

    # (c) soleil et Terre : sphères de repère le long de l'horizon ET de la fenêtre-Terre (directions = habitat.json)
    centre = np.array([0.0, 0.0, z_pose + OEIL + 0])
    def dir_(az, h):
        a, e = np.radians(az), np.radians(h)
        return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])
    soleil, terre = hab["soleil"], hab["terre"]
    # soleil : bande sur laquelle il évolue = hauteur δ + colat·cos(az − lon), δ ∈ [−1,54 ; +1,54]
    lon = hab["lon"]; colat = soleil["colat"]
    tr_s = []
    for az in np.arange(0, 360, 15):
        for d in (-soleil["decl"], soleil["decl"]):
            h = d + colat * np.cos(np.radians(az - lon))
            tr_s.append(centre + R_CIEL * dir_(az, h))
    lignes["SOLEIL"] = [np.array(tr_s)]
    # Terre : points échantillonnés (un sur 8) du chemin sur 6 ans, visibles / non
    sel = range(0, len(terre["az"]), 8)
    tr_t = [centre + R_CIEL * dir_(terre["az"][i], terre["h"][i]) for i in sel if terre["vis"][i]]
    lignes["TERRE"] = [np.array(tr_t)]
    # horizon 360° en polyligne (pas de calque dédié : il va avec SOLEIL pour rester lisible)
    hz = hab["horizon"]
    lignes["SOLEIL"].append(np.array([centre + R_CIEL * dir_(a, h) for a, h in zip(hz["az"] + [360.0], hz["h"] + [hz["h"][0]])]))

    # (d) cotes : dimensions principales (lignes + textes), toutes en m
    z_c = z_pose + 0.05
    def cote(a, b, texte, dec=(0, 0, 0)):
        a, b = np.asarray(a, float) + dec, np.asarray(b, float) + dec
        lignes["COTES"].append(np.array([a, b]))
        textes.append(((a + b) / 2, texte))
    def pt(uu, vv, zz):
        return uu * u + vv * v + np.array([0, 0, zz])
    cote(pt(-L_tot / 2, -demi_B - 3, z_c), pt(L_tot / 2, -demi_B - 3, z_c), f"{L_tot:g} m (3 modules)")
    cote(pt(-demi_Lb, -demi_B - 6, z_c), pt(demi_Lb, -demi_B - 6, z_c), f"butte {2 * demi_Lb:.0f} m")
    cote(pt(demi_Lb + 4, -demi_B, z_c), pt(demi_Lb + 4, demi_B, z_c), f"butte {2 * demi_B:.0f} m")
    cote(pt(0, -demi_B - 3, z_c), pt(0, -demi_B - 3, z_c + haut_butte), f"h {haut_butte:g} m")
    cote(pt(0, 0, z_pose + 0.0), pt(0, 0, z_pose + DIAM), f"Ø {DIAM:g} m")

    for k in couches:
        if k in ("SOLEIL", "TERRE"):
            pass
    # sphères-repères (maillage) pour SOLEIL/TERRE : une petite boîte à chaque extrémité de bande (visible dans le glb)
    for l in lignes["SOLEIL"][:1]:
        for p in l[::6]:
            couches["SOLEIL"] += boite(1.2, 1.2, 1.2).transformer(np.eye(3), p - np.array([0, 0, 0.6]))
    for p in lignes["TERRE"][0][::10] if len(lignes["TERRE"][0]) else []:
        couches["TERRE"] += boite(1.2, 1.2, 1.2).transformer(np.eye(3), p - np.array([0, 0, 0.6]))

    meta = {
        "repere": "m ; x=est, y=nord, z=haut ; origine = point d'habitat ; z=0 = altitude du point d'habitat",
        "alt_ref_m": alt_ref, "lat": hab["lat"], "lon": hab["lon"], "crete_az_deg": crete_az,
        "params": dict(N_MODULES=N_MODULES, DIAM=DIAM, LONG_MOD=LONG_MOD, ESPACE=ESPACE, COUVERTURE=COUVERTURE, TALUS_DEG=TALUS_DEG,
                       SAS=[SAS_LONG, SAS_LARG, SAS_HAUT], PAS_TERRAIN=pas, RAYON_TERRAIN=demi),
        "derive": {"L_totale_m": L_tot, "haut_butte_m": haut_butte, "butte_long_base_m": 2 * demi_Lb, "butte_larg_base_m": 2 * demi_B,
                   "z_pose_m": round(z_pose, 2), "relief_terrain_m": [float(Zg.min()), float(Zg.max())],
                   "volume_module_m3": float(np.pi * r * r * LONG_MOD)},
        "u_azimut_deg": crete_az, "v_azimut_deg": (crete_az - 90) % 360,
    }
    return couches, lignes, textes, meta, hab


# ───────────── écritures ─────────────
def ecrire_obj(couches, chemin: Path):
    out, off = ["# habitat lunaire - m, x=est y=nord z=haut"], 0
    for nom, m in couches.items():
        if len(m.f) == 0:
            continue
        out.append(f"g {nom}")
        out += [f"v {a:.4f} {b:.4f} {c:.4f}" for a, b, c in m.v]
        out += [f"f {a + off + 1} {b + off + 1} {c + off + 1}" for a, b, c in m.f]
        off += len(m.v)
    chemin.write_text("\n".join(out) + "\n", encoding="utf-8")


def ecrire_glb(couches, lignes, chemin: Path):
    """glTF 2.0 binaire (axes glTF : y haut ; on convertit : x=est, y=Z, z=−nord)."""
    COUL = {"TERRAIN": (0.55, 0.52, 0.47), "MODULES": (0.92, 0.92, 0.95), "REGOLITHE": (0.78, 0.72, 0.58),
            "FENETRE_TERRE": (0.2, 0.45, 0.9), "SOLEIL": (1.0, 0.75, 0.1), "TERRE": (0.2, 0.5, 1.0)}
    buf, views, accs, meshes, nodes, mats = bytearray(), [], [], [], [], []
    def vue(data, target):
        while len(buf) % 4:
            buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(data), "target": target})
        buf.extend(data)
        return len(views) - 1
    for nom, m in couches.items():
        if len(m.f) == 0:
            continue
        v = np.c_[m.v[:, 0], m.v[:, 2], -m.v[:, 1]].astype("<f4")
        f = m.f[:, [0, 2, 1]].astype("<u4")                # inversion d'ordre : le changement d'axes retourne l'orientation
        vi = vue(v.tobytes(), 34962); fi = vue(f.tobytes(), 34963)
        accs.append({"bufferView": vi, "componentType": 5126, "count": len(v), "type": "VEC3", "min": v.min(0).tolist(), "max": v.max(0).tolist()})
        accs.append({"bufferView": fi, "componentType": 5125, "count": f.size, "type": "SCALAR"})
        mats.append({"name": nom, "pbrMetallicRoughness": {"baseColorFactor": [*COUL[nom], 1.0], "metallicFactor": 0, "roughnessFactor": 1}, "doubleSided": True})
        meshes.append({"name": nom, "primitives": [{"attributes": {"POSITION": len(accs) - 2}, "indices": len(accs) - 1, "material": len(mats) - 1}]})
        nodes.append({"name": nom, "mesh": len(meshes) - 1})
    gj = {"asset": {"version": "2.0", "generator": "generer_habitat.py"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
          "nodes": nodes, "meshes": meshes, "materials": mats, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    j = json.dumps(gj, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    while len(buf) % 4:
        buf.append(0)
    chemin.write_bytes(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack("<I", len(j)) + b"JSON" + j
                       + struct.pack("<I", len(buf)) + b"BIN\0" + bytes(buf))


def ecrire_3dm(couches, lignes, textes, meta, chemin: Path):
    import rhino3dm as r3
    f = r3.File3dm()
    f.Settings.ModelUnitSystem = r3.UnitSystem.Meters
    COUL = {"TERRAIN": (140, 133, 120), "MODULES": (235, 235, 240), "REGOLITHE": (200, 184, 148), "FENETRE_TERRE": (50, 115, 230),
            "COTES": (228, 87, 46), "SOLEIL": (255, 190, 25), "TERRE": (50, 128, 255)}
    idx = {}
    for nom, c in COUL.items():
        ly = r3.Layer(); ly.Name = nom; ly.Color = (*c, 255)
        idx[nom] = f.Layers.Add(ly)
    n_obj = {k: 0 for k in COUL}
    def attr(nom):
        a = r3.ObjectAttributes(); a.LayerIndex = idx[nom]; return a
    for nom, m in couches.items():
        if len(m.f) == 0:
            continue
        me = r3.Mesh()
        for p in m.v:
            me.Vertices.Add(*map(float, p))
        for a, b, c in m.f:
            me.Faces.AddFace(int(a), int(b), int(c))
        me.Normals.ComputeNormals(); me.Compact()
        f.Objects.AddMesh(me, attr(nom)); n_obj[nom] += 1
    for nom, ls in lignes.items():
        for pl in ls:
            if len(pl) < 2:
                continue
            f.Objects.AddPolyline([r3.Point3d(*map(float, p)) for p in pl], attr(nom)); n_obj[nom] += 1
    for p, t in textes:
        f.Objects.AddTextDot(t, r3.Point3d(*map(float, p)), attr("COTES")); n_obj["COTES"] += 1
    # notes : repère et paramètres dans les propriétés du fichier
    # le repère est écrit dans un texte du calque COTES (rhino3dm n'expose pas les notes du fichier)
    f.Objects.AddTextDot("ORIGINE = point d'habitat ; m ; x est, y nord, z haut ; z=0 -> alt. %d m" % meta["alt_ref_m"],
                         r3.Point3d(0, 0, -3.0), attr("COTES")); n_obj["COTES"] += 1
    f.Write(str(chemin), 7)
    return n_obj


def verifier_3dm(chemin: Path, attendu: dict):
    import rhino3dm as r3
    f = r3.File3dm.Read(str(chemin))
    noms = {i: f.Layers[i].Name for i in range(len(f.Layers))}
    n = {}
    for o in f.Objects:
        k = noms[o.Attributes.LayerIndex]
        n[k] = n.get(k, 0) + 1
    ok = all(n.get(k, 0) == v for k, v in attendu.items() if v)
    return ok, n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pas", type=float, default=PAS_TERRAIN)
    ap.add_argument("--rayon", type=float, default=RAYON_TERRAIN)
    a = ap.parse_args(argv)
    SORTIE.mkdir(exist_ok=True)
    couches, lignes, textes, meta, hab = construire(a.pas, a.rayon)
    ecrire_obj(couches, SORTIE / "habitat.obj")
    ecrire_glb(couches, lignes, SORTIE / "habitat.glb")
    try:
        n_obj = ecrire_3dm(couches, lignes, textes, meta, SORTIE / "habitat.3dm")
        ok, relu = verifier_3dm(SORTIE / "habitat.3dm", n_obj)
        meta["verification_3dm"] = {"ecrit": n_obj, "relu": relu, "identique": ok}
        print("3dm écrit :", n_obj, "| relu :", relu, "| OK" if ok else "| DIFFÉRENCE")
    except ImportError:
        print("rhino3dm absent : pip install rhino3dm (3dm non écrit)")
    meta["maillages"] = {k: {"sommets": len(m.v), "triangles": len(m.f)} for k, m in couches.items()}
    (SORTIE / "habitat_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta["derive"], ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
