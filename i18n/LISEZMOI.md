# Langues de Kibsu

Français = les textes d'origine (rien à charger). `en.json` et `vi.json` = dictionnaires chargés **à la demande** par `i18n.js` (seulement si la langue n'est pas le français, sans bloquer l'affichage).

- **Choix** : icône globe de la barre (FR / EN / VI), mémorisé dans `localStorage` (`kibsu-lang`), ou `?lang=en` dans l'adresse.
- **Format** : `{ "t": { "texte français exact": "traduction" }, "p": [ ["regex", "remplacement"] ] }`. La clé est le texte tel qu'il s'affiche (espaces réduits à un seul).
  Un texte à plusieurs balises (`<b>…</b> …`) a pour clé son HTML. `p` sert aux textes avec nombres (ex. `^(\d+) j/s$`).
- **Ce qui manque reste en français.** Pour voir quoi : `node outils/i18n-recolte.mjs en manque.json` (serveur sur le port 8790), ou `?lang=en&i18n=debug` puis `window.__manque` dans la console.
- **Ajouter / corriger** : modifier le JSON, ou `node outils/i18n-fusion.mjs en nouveau.json`.
- **VI : à relire par un locuteur** (marqué * dans le menu).
- **Ne se traduit pas** (reste en français) : textes dessinés dans un canvas ou une image, noms de lieux/missions/projets, la bibliothèque `references/` (316 projets : descriptions), les cartes et vidéos de l'étude, les nombres au format français (« 1 234,5 »).

## État (16/11/2026)
- Traduit EN + VI (1979 textes chacun) : navigation, accueil, système, planètes, missions, projets, étude, résumé, atelier, contrôles, radiations.
- Reste en français : bibliothèque `references/` (~300 descriptions de projets), textes dessinés (canvas/3D/images/vidéos), noms propres, états demandant un clic (fiches de mission ouvertes…), nombres au format français hors `KLOC`.
- Sur une page lourde (atlas), le dictionnaire arrive après quelques secondes : le texte passe du français à la langue choisie.
- Récolte partielle : `node outils/i18n-recolte.mjs en sortie.json "accueil/,etude/"`.
