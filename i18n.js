// Traduction de Kibsu : chargé par nav.js seulement si la langue n'est pas le français (le français = les textes d'origine, rien à charger).
// Principe : les textes d'origine (en français) servent de clé. Le dictionnaire i18n/<langue>.json est { "t": { "texte français": "traduction" }, "p": [ ["regex", "remplacement"] ] }.
// Un texte absent du dictionnaire reste en français. Le moteur traduit la page puis suit les changements (contenu ajouté par les scripts).
// Un texte à plusieurs balises (« <b>…</b> … ») se traduit en une fois en prenant son HTML comme clé.
// Mise au point : ajouter ?i18n=debug à l'adresse, puis lire window.__manque (textes sans traduction) dans la console.
(function () {
  var sc = document.currentScript, L = sc.dataset.lang, BASE = new URL('.', sc.src);
  var DEBUG = /[?&]i18n=debug/.test(location.search), T = {}, P = [], manque = {}, V = {}, pret = false;
  window.__manque = manque;
  var ATTR = ['title', 'aria-label', 'placeholder', 'alt'];
  var SAUTE = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEXTAREA: 1, CODE: 1, PRE: 1 };
  var norm = function (s) { return s.replace(/\s+/g, ' ').trim(); };
  var lettres = /[A-Za-zÀ-ÿ]{3}/;

  function tr(k) {
    var v = T[k];
    if (v !== undefined) return v;
    if (k.length < 240) for (var i = 0; i < P.length; i++) if (P[i][0].test(k)) return k.replace(P[i][0], P[i][1]);
    return null;
  }
  function texte(n) {
    var v = n.nodeValue; if (!/\S/.test(v)) return;
    var k = norm(v), r = tr(k);
    if (r === null) { if (DEBUG && lettres.test(k) && !V[k]) manque[k] = 1; return; }
    if (r !== k) n.nodeValue = v.match(/^\s*/)[0] + r + v.match(/\s*$/)[0];
  }
  function attributs(e) {
    for (var i = 0; i < ATTR.length; i++) {
      var v = e.getAttribute(ATTR[i]); if (!v) continue;
      var k = norm(v), r = tr(k);
      if (r === null) { if (DEBUG && lettres.test(k) && !V[k]) manque[k] = 1; } else if (r !== k) e.setAttribute(ATTR[i], r);
    }
  }
  // élément à contenu mixte (texte + balises) : son HTML entier peut avoir sa propre traduction
  function mixte(e) {
    var t = false, b = false;
    for (var c = e.firstChild; c; c = c.nextSibling) {
      if (c.nodeType === 3 && /\S/.test(c.nodeValue)) t = true; else if (c.nodeType === 1) b = true;
      if (t && b) return true;
    }
    return false;
  }
  function html(e) {
    if (!mixte(e) || e.innerHTML.length > 900 || e.querySelector('button,input,select,textarea,canvas')) return false;
    var k = norm(e.innerHTML), r = T[k];
    if (r === undefined) { if (DEBUG && lettres.test(k) && !V[k]) manque['<>' + k] = 1; return false; }
    e.innerHTML = r; return true;
  }
  function marche(n) {
    if (n.nodeType === 3) return texte(n);
    if (n.nodeType !== 1 || SAUTE[n.nodeName] || (n.getAttribute && n.getAttribute('translate') === 'no')) return;
    attributs(n);
    if (html(n)) return;
    for (var c = n.firstChild; c; c = c.nextSibling) marche(c);
  }
  var suit = new MutationObserver(function (ms) {
    for (var i = 0; i < ms.length; i++) {
      var m = ms[i];
      if (m.type === 'characterData') texte(m.target);
      else if (m.type === 'attributes') attributs(m.target);
      else if (m.type === 'childList') {
        if (m.target.nodeType === 1 && !SAUTE[m.target.nodeName] && html(m.target)) continue;
        for (var j = 0; j < m.addedNodes.length; j++) marche(m.addedNodes[j]);
      }
    }
  });
  function demarre() {
    pret = true;
    marche(document.documentElement);
    suit.observe(document, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTR });
  }

  // mise au point : au bout de 5 s, la liste des textes sans traduction est écrite dans la page (outils/i18n-recolte.js la lit)
  if (DEBUG) setTimeout(function () {
    var j = document.createElement('script'); j.type = 'application/json'; j.id = '__manque';
    j.textContent = JSON.stringify(Object.keys(manque)); document.body.appendChild(j);
  }, 5000);
  window.kt = function (s) { var r = pret ? tr(norm(s)) : null; return r === null ? s : r; };   // pour un texte fabriqué hors du DOM (étiquette, canvas…)
  fetch(new URL('i18n/' + L + '.json', BASE), { priority: 'high' }).then(function (r) { return r.json(); }).then(function (d) {
    T = d.t || {};
    if (DEBUG) for (var kk in T) V[norm(T[kk])] = 1;
    (d.p || []).forEach(function (p) { try { P.push([new RegExp(p[0]), p[1]]); } catch (e) { /* motif invalide : ignoré */ } });
    var go = function () { demarre(); };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  }).catch(function () { /* dictionnaire absent : la page reste en français */ });
})();
