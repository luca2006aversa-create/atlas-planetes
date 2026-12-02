"""Rendu de contrôle de sortie/habitat.glb (matplotlib) : 3D + plan + coupe -> sortie/rendu.png.
Relit le .glb lui-même (pas le script de génération) : valide donc le fichier livré."""
import json, struct
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

S = Path(__file__).resolve().parent / "sortie"


def lire_glb(p):
    b = p.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    binb = b[20 + n + 8:]
    out = {}
    for nd in j["nodes"]:
        pr = j["meshes"][nd["mesh"]]["primitives"][0]
        def acc(i):
            a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
            dt = {5126: "<f4", 5125: "<u4"}[a["componentType"]]
            c = 3 if a["type"] == "VEC3" else 1
            return np.frombuffer(binb, dt, a["count"] * c, v["byteOffset"]).reshape(-1, c) if c == 3 else np.frombuffer(binb, dt, a["count"], v["byteOffset"])
        out[nd["name"]] = (acc(pr["attributes"]["POSITION"]), acc(pr["indices"]).reshape(-1, 3), j["materials"][pr["material"]]["pbrMetallicRoughness"]["baseColorFactor"][:3])
    return out


m = lire_glb(S / "habitat.glb")
fig = plt.figure(figsize=(15, 5.5))
ax = fig.add_subplot(131, projection="3d")
for nom, (v, f, c) in m.items():
    tri = v[f]
    # glTF y haut -> matplotlib z haut
    tri = tri[:, :, [0, 2, 1]] * np.array([1, -1, 1])
    ax.add_collection3d(Poly3DCollection(tri, facecolor=c, edgecolor="none" if nom == "TERRAIN" else "k", linewidth=0.1, alpha=0.9 if nom != "REGOLITHE" else 0.5))
ax.set_xlim(-60, 60); ax.set_ylim(-60, 60); ax.set_zlim(-10, 30); ax.set_box_aspect((1, 1, 0.25)); ax.view_init(28, -60); ax.set_title("3D (relu du .glb)")
ax2 = fig.add_subplot(132)
v, f, c = m["TERRAIN"]
ax2.tricontourf(v[:, 0], -v[:, 2], v[:, 1], 30, cmap="copper"); ax2.set_aspect("equal"); ax2.set_title("terrain, z (m)")
for nom in ("REGOLITHE", "MODULES"):
    v, f, c = m[nom]
    ax2.add_collection(plt.matplotlib.collections.PolyCollection(v[f][:, :, [0, 2]] * np.array([1, -1]), facecolor="none", edgecolor="C0" if nom == "MODULES" else "C1", lw=0.3))
ax2.set_xlim(-60, 60); ax2.set_ylim(-60, 60)
ax3 = fig.add_subplot(133)
v, f, c = m["TERRAIN"]
sel = np.abs(v[:, 0]) < 1e-6
ax3.plot(-v[sel, 2], v[sel, 1], "k", label="sol, x=0 (S->N)")
v, f, c = m["REGOLITHE"]
sel = np.abs(v[:, 0]) < 1
ax3.plot(-v[:, 2][np.abs(v[:, 0]) < 1e9], v[:, 1][np.abs(v[:, 0]) < 1e9], ".", ms=2)
ax3.set_xlim(-80, 80); ax3.set_ylim(-5, 20); ax3.set_aspect("equal"); ax3.legend(); ax3.set_title("coupe nord-sud (m)")
fig.tight_layout(); fig.savefig(S / "rendu.png", dpi=110)
print({k: len(v[1]) for k, v in m.items()})
