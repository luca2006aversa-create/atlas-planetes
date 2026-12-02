"""Génère COTES.md depuis cotes.json.  Usage : python cotes_md.py"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
d = json.loads((ICI / "cotes.json").read_text(encoding="utf-8"))
ordre = {"vérifié": 0, "calcul": 1, "à vérifier": 2, "à sourcer": 3}
c = sorted(d["cotes"], key=lambda x: ordre[x["statut"]])
n = {s: sum(1 for x in c if x["statut"] == s) for s in ordre}
L = ["# Cotes scientifiques — habitat lunaire pôle sud", "",
     "Généré depuis `cotes.json` (python cotes_md.py). Recherche du 2026-11-11, extraits et résumés : **seules les lignes « vérifié » ont été lues sur la page de la source**.", "",
     f"Statuts : vérifié ({n['vérifié']}) · calcul ({n['calcul']}) · à vérifier ({n['à vérifier']}) · à sourcer ({n['à sourcer']}).",
     "Ne rien dimensionner sur une ligne « à sourcer ».", "",
     "| Grandeur | Valeur | Unité | Statut | Source | Note |", "|---|---|---|---|---|---|"]
for x in c:
    src = x["source"] or "—"
    if x["url"]:
        src = f"[{src}]({x['url']})" if x["url"].startswith("http") else f"{src} (`{x['url']}`)"
    v = "à sourcer" if x["valeur"] is None else x["valeur"]
    L.append(f"| {x['grandeur']} | {v} | {x['unite']} | **{x['statut']}** | {src} | {x['note']} |".replace("\n", " "))
L += ["", "## À retenir pour la conception", "",
      "- La pression interne (≈ 101 kPa) est ~14 fois la charge de 3 m de régolithe (≈ 7 kPa) : la coque est un récipient sous pression (poussée ≈ 5 MN par fond de module Ø 8 m) ; le régolithe est un écran, il ne tient pas la pression.",
      "- Valeurs d'éclairement : l'étude (90 %) et la littérature (92-96 % pour la Connecting Ridge, Gläser 2014) concordent à quelques points près ; à recouper (hauteur du point, résolution du MNT).",
      "- Températures de crête éclairée, de régolithe à 1 m et flux de micrométéorites : **à sourcer** avant tout calcul thermique.", ""]
(ICI / "COTES.md").write_text("\n".join(L), encoding="utf-8")
print(n)
