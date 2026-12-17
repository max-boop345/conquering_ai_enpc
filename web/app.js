/* Démineur local — application (JS pur, aucun bundler, aucune ressource distante).
 *
 * Structure : fonctions pures d'abord (testables sans DOM), puis initialisation
 * de l'interface sous garde `typeof document`. */

"use strict";

/* ============ fonctions pures (testables, W05) ============ */

/* Rendu d'une case depuis sa description JSON (état visible uniquement). */
function cellHtml(cell, x, y) {
  if (cell.state === "flagged") {
    return '<div class="case drapeau" data-x="' + x + '" data-y="' + y + '">F</div>';
  }
  if (cell.state === "revealed") {
    var n = cell.adjacent_mines;
    var classe = n === 0 ? "" : " n" + n;
    var texte = n === 0 ? "" : String(n);
    return '<div class="case révélée' + classe + '" data-x="' + x + '" data-y="' + y + '">' +
      texte + "</div>";
  }
  return '<div class="case cachée" data-x="' + x + '" data-y="' + y + '"></div>';
}

/* Rendu de la grille complète depuis une vue JSON (format A15/W03).
 * `mines` (optionnel) : liste [x,y] exposée uniquement sur une partie
 * terminée — rend les bombes visibles. */
function gridHtml(viewJson, mines) {
  var bombes = {};
  (mines || []).forEach(function (m) {
    bombes[m[0] + "," + m[1]] = true;
  });
  var lignes = [];
  for (var y = 0; y < viewJson.height; y++) {
    for (var x = 0; x < viewJson.width; x++) {
      if (bombes[x + "," + y]) {
        lignes.push('<div class="case minée" data-x="' + x + '" data-y="' + y +
          '">B</div>');
        continue;
      }
      lignes.push(cellHtml(viewJson.grid[y][x], x, y));
    }
  }
  /* la taille des cases vient de la variable CSS --cell (scalée par --echelle
   * en mode démo) : aucun px en dur ici, la grille reste responsive */
  return '<div class="grille" style="grid-template-columns: repeat(' +
    viewJson.width + ', var(--cell))">' + lignes.join("") + "</div>";
}

/* Bandeau de fin de partie posé sur une grille (W14).
 * "lost" → rouge, "won" → vert, "playing" → rien. */
function overlayBadge(state) {
  if (state === "lost") return '<div class="bandeau perdu">Lost</div>';
  if (state === "won") return '<div class="bandeau gagné">Won</div>';
  return "";
}

/* Mines à afficher au coup final d'une partie terminée (replay) :
 * uniquement au dernier coup, uniquement si l'artefact les archive. */
function bombesFinDePartie(result, coup, total) {
  if (!result || coup < total - 1) return null;
  if (result.state !== "won" && result.state !== "lost") return null;
  return result.mines || null;
}

/* Vrai si le payload live porte un coup pas encore affiché dans le journal
 * (W13) : le serveur renvoie toujours le DERNIER événement — une fois la
 * partie finie, « un coup » renvoie le même numéro encore et encore. Un
 * nouveau coup est donc un événement dont le numéro diffère du dernier
 * déjà affiché ; `data.event` absent (nouvelle partie, zéro coup) n'ajoute
 * rien. */
function liveCoupÀAjouter(data, dernierAffiché) {
  if (!data || !data.event || data.event.move === undefined) return false;
  return data.event.move !== dernierAffiché;
}

/* Entrée de journal pour un coup HUMAIN du duel : même trame que la carte
 * de justification (action, ligne de règle, conséquence) mais sans règle —
 * l'humain choisit librement, aucune règle ne le guide. */
function coupHumainHtml(event) {
  if (!event) return "";
  var a = event.action || {};
  var verbes = { reveal: "Reveal cell", flag: "Flag cell",
                 unflag: "Remove flag from cell" };
  var verbe = verbes[a.kind] || a.kind || "Action";
  var cible = a.x !== undefined ? " (" + a.x + ", " + a.y + ")" : "";
  var ligneAction = '<div class="j-action">' +
    '<svg class="icône" aria-hidden="true"><use href="#i-cible"/></svg>' +
    "<span>Move #" + event.move + " — " + verbe + cible + "</span></div>";
  var ligneRègle = '<div class="j-règle"><strong>Free move</strong>' +
    '<span class="j-def">you pick the cell; the solver replies right after.</span></div>';
  var étatVue = event.view_after && event.view_after.state;
  var conséquence;
  if (a.kind === "flag") conséquence = "Flag placed — the game continues.";
  else if (a.kind === "unflag") conséquence = "Flag removed — the game continues.";
  else if (étatVue === "lost") conséquence = "Mine hit — game lost.";
  else if (étatVue === "won") conséquence = "All safe cells revealed — game won!";
  else conséquence = "Move accepted — the game continues.";
  var négatif = étatVue === "lost";
  return ligneAction + ligneRègle +
    '<div class="j-conséquence' + (négatif ? " négatif" : "") + '">' +
    '<svg class="icône" aria-hidden="true"><use href="' +
    (négatif ? "#i-croix" : "#i-check") + '"/></svg>' +
    "<span>" + conséquence + "</span></div>";
}

/* Entrée de journal duel : pastille du camp (You / Solver) puis la carte
 * du coup — justification complète pour le solveur, coup libre pour vous. */
function duelEntréeHtml(qui, event) {
  if (!event) return "";
  var humain = qui === "humain";
  var puce = '<span class="j-qui ' + (humain ? "humain" : "solveur") + '">' +
    (humain ? "You" : "Solver") + "</span>";
  return puce + (humain ? coupHumainHtml(event) : justificationHtml(event));
}

/* Toutes les entrées d'un lot duel (payload « journal ») en HTML. */
function duelEntréesHtml(journal) {
  return (journal || []).map(function (e) {
    return duelEntréeHtml(e.qui, e);
  });
}

/* Cran de heatmap (W08, refonte §3.3) : 3 niveaux discrets au lieu du dégradé
 * continu clampe à 0.5. On renvoie la classe CSS du cran (h-low / h-mid /
 * h-high) : la couleur vient des tokens --h-* (remappés par body.daltonien)
 * et le cran haut porte des hachures. 50 %, 80 % et 100 % partagent le même
 * cran — c'est le % affiché (heatText) qui fait la différence. */
function heatColor(p) {
  var v = Math.min(Math.max(p || 0, 0), 1);
  if (v <= 0.10) return "h-low";
  if (v <= 0.35) return "h-mid";
  return "h-high";
}

/* Texte de heatmap : pourcentage toujours affiché (0 % y compris) —
 * heatmap honnête ; seule l'absence de donnée laisse la case vide. */
function heatText(p) {
  if (p === null || p === undefined) return "";
  return Math.round(Math.min(Math.max(p, 0), 1) * 100) + "%";
}

/* Résumé d'un événement B10 pour le panneau de justification (W07). */
function eventSummary(event) {
  if (!event) return "—";
  var a = event.action;
  var cible = a.x !== undefined ? "(" + a.x + "," + a.y + ")" : (a.reason || "");
  return "#" + String(event.move).padStart(3, "0") + " " + a.kind + cible +
    " — " + (event.justification || "—") + " [" + event.result + "]";
}

/* Échappement HTML minimal pour les textes issus des artefacts. */
function escapeHtml(texte) {
  return String(texte).replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

/* Message d'erreur affichable (correctif bug live) : un rejet de promesse
 * peut être autre chose qu'une Error — on extrait .message ou la chaîne
 * brute, jamais la concaténation d'un objet qui afficherait
 * « [object Object] ». */
function messageErreur(err) {
  if (typeof err === "string") return err;
  if (err && typeof err.message === "string") return err.message;
  return "erreur inconnue";
}

/* Champ d'artefact affiché tel quel : un objet inattendu est sérialisé en
 * JSON lisible plutôt qu'en « [object Object] » (défense en profondeur du
 * correctif bug live — les affichages concatènent toujours du texte). */
function texteSûr(v) {
  if (v !== null && v !== undefined && typeof v === "object") {
    try { return JSON.stringify(v); } catch (e) { return ""; }
  }
  return String(v);
}

/* Mapping des codes de règles -> libellé + définition en anglais,
 * d'après docs/classic_solver.md (R16). */
var RULES_EN = {
  R01: { libellé: "Constraint extraction",
         définition: "each revealed cell numbered n requires exactly n − flags mines among its hidden neighbors." },
  R02: { libellé: "Single-point",
         définition: "if k = 0, all hidden neighbors are safe; if k = |S|, they are all mines." },
  R03: { libellé: "Subsets (patterns 1-2-1, 1-2-2-1)",
         définition: "if C1 ⊆ C2, then C2 − C1 contains exactly k2 − k1 mines." },
  R04: { libellé: "Known-mine subtraction",
         définition: "already identified mines are subtracted from constraints, which can prove cells safe elsewhere." },
  R05: { libellé: "CSP enumeration per component",
         définition: "all mine configurations of each connected component are enumerated (exhaustive)." },
  R06: { libellé: "CSP classification",
         définition: "a cell mined in every solution is a certain mine; mined in none, it is a safe move." },
  R07: { libellé: "Exact probabilities",
         définition: "the mine probability of each cell is computed by combinatorics over all configurations." },
  R08: { libellé: "Safe move first",
         définition: "reveal a never-mine cell in priority, otherwise flag a certain mine." },
  R09: { libellé: "Optimal guess",
         définition: "when no certainty exists, reveal the cell with the lowest mine probability." },
  R12: { libellé: "Impossible configuration",
         définition: "the CSP has no solution: engine bug or corrupted view, explicit give-up." },
  R17: { libellé: "Enumeration fallback",
         définition: "component too large: sub-constraints, otherwise rules R02–R04 alone and uniform probability." },
};

/* Panneau de justification lisible : 2-3 lignes en anglais
 * (action / règle + définition / conséquence). Remplace le format brut
 * "#003 reveal(4,5) — R03: → (4,5) safe [ok]" dans l'interface. */
function justificationHtml(event) {
  if (!event) return "—";
  var a = event.action || {};
  var verbes = { reveal: "Reveal cell", flag: "Flag cell",
                 unflag: "Remove flag from cell", give_up: "Give up" };
  var verbe = verbes[a.kind] || a.kind || "Action";
  var cible = a.x !== undefined ? " (" + a.x + ", " + a.y + ")"
                                : (a.reason ? ": " + escapeHtml(a.reason) : "");
  var ligneAction = '<div class="j-action">' +
    '<svg class="icône" aria-hidden="true"><use href="#i-cible"/></svg>' +
    "<span>Move #" + event.move + " — " + verbe + cible + "</span></div>";
  /* la règle : code Rxx extrait de la justification brute + libellé/définition */
  var brut = event.justification || "";
  var m = brut.match(/R\d+/);
  var ligneRègle;
  if (m && RULES_EN[m[0]]) {
    var r = RULES_EN[m[0]];
    var détail = brut.slice(m.index + m[0].length).replace(/^[:\s—-]+/, "");
    ligneRègle = '<div class="j-règle"><span class="j-code">' + m[0] + "</span>" +
      "<strong>" + r.libellé + "</strong>" +
      '<span class="j-def">' + r.définition +
      (détail ? " Here: " + escapeHtml(détail) : "") + "</span></div>";
  } else if (brut) {
    ligneRègle = '<div class="j-règle"><strong>Guess (no certain rule)</strong>' +
      '<span class="j-def">' + escapeHtml(brut) + "</span></div>";
  } else {
    ligneRègle = '<div class="j-règle"><strong>Guess (no certain rule)</strong>' +
      '<span class="j-def">no rule applies: the least risky cell is chosen.</span></div>';
  }
  /* la conséquence : état de la partie après le coup */
  var étatVue = event.view_after && event.view_after.state;
  var conséquence;
  if (a.kind === "flag") conséquence = "Flag placed — the game continues.";
  else if (a.kind === "unflag") conséquence = "Flag removed — the game continues.";
  else if (a.kind === "give_up") conséquence = "Give-up — " + (a.reason ? escapeHtml(a.reason) : "end of game.");
  else if (étatVue === "lost") conséquence = "Mine hit — game lost.";
  else if (étatVue === "won") conséquence = "All safe cells revealed — game won!";
  else conséquence = "Move accepted — the game continues.";
  /* la conséquence : état de la partie après le coup — check verte ou
   * croix rouge selon que le coup a fait perdre la partie (refonte §3.2) */
  var négatif = a.kind === "give_up" || étatVue === "lost";
  return ligneAction + ligneRègle +
    '<div class="j-conséquence' + (négatif ? " négatif" : "") + '">' +
    '<svg class="icône" aria-hidden="true"><use href="' +
    (négatif ? "#i-croix" : "#i-check") + '"/></svg>' +
    "<span>" + conséquence + "</span></div>";
}

/* Pourcentage au format anglais : « 45.0% ». */
function pct(x) {
  return (x * 100).toFixed(1) + "%";
}

/* Hero chiffré des benchmarks (refonte §3.2, P0-6) : le win-rate du solveur
 * classic sur la difficulté la plus dure (la dernière renvoyée par l'API,
 * classée beginner → expert), mis en regard du SOTA publié (PAFG 45,6 %).
 * Tous les chiffres viennent des données, rien n'est codé en dur. */
function benchmarkHero(data) {
  var docs = (data && data.benchmarks) || [];
  var doc = null, r = null;
  for (var i = docs.length - 1; i >= 0; i--) {
    if (docs[i].results && docs[i].results.classic) {
      doc = docs[i];
      r = docs[i].results.classic;
      break;
    }
  }
  if (!doc) return "";
  var n = doc.seeds || 0;
  var g = doc.grid ? " (" + doc.grid.width + "×" + doc.grid.height + ", " +
    doc.grid.mines + " mines, n=" + n + ")" : " (n=" + n + ")";
  return '<div class="bench-hero">' +
    '<p class="bench-chiffre">' + pct(r.win_rate) + "</p>" +
    '<p class="bench-libellé">win-rate of the <strong>classic</strong> solver on ' +
    escapeHtml(doc.difficulty || "custom") + g + " — " + (r.losses || 0) +
    " losses out of " + n + "; compare with the published SOTA: PAFG 45.6%.</p></div>";
}

/* Carte de difficulté (refonte §3.2) : barres horizontales par solveur —
 * classic en accent, les autres en gris — % lisible à droite. */
function benchmarkCarte(doc) {
  var g = doc.grid ? " — " + doc.grid.width + "×" + doc.grid.height +
    ", " + doc.grid.mines + " mines" : "";
  var résultats = doc.results || {};
  var noms = Object.keys(résultats).sort(function (a, b) {
    return résultats[b].win_rate - résultats[a].win_rate;
  });
  var barres = noms.map(function (nom) {
    var r = résultats[nom];
    var classe = nom === "classic" ? "barre-fill accent" : "barre-fill gris";
    return '<div class="barre"><span class="barre-nom">' + escapeHtml(nom) + "</span>" +
      '<div class="barre-track"><div class="' + classe +
      '" style="width:' + (Math.round(r.win_rate * 1000) / 10) + '%"></div></div>' +
      '<span class="barre-pct">' + pct(r.win_rate) + "</span></div>";
  }).join("");
  return '<article class="bench-carte"><h3>' + escapeHtml(doc.difficulty || "custom") +
    g + ' <span class="bench-seeds">(' + (doc.seeds || 0) + " seeds)</span></h3>" +
    (barres || "<p class='aide'>No results.</p>") + "</article>";
}

/* Table benchmark (W10). */
function benchmarkTable(results) {
  var noms = Object.keys(results);
  if (noms.length === 0) return "<p class='aide'>No results.</p>";
  var html = "<tr><th>solver</th><th>win-rate</th><th>wins</th>" +
    "<th>losses</th><th>give-ups</th><th>avg moves</th></tr>";
  noms.sort(function (a, b) { return results[b].win_rate - results[a].win_rate; })
    .forEach(function (nom) {
      var r = results[nom];
      html += "<tr><td>" + nom + "</td><td>" + pct(r.win_rate) +
        "</td><td>" + (r.wins || 0) + "</td><td>" + (r.losses || 0) +
        "</td><td>" + (r.gave_ups || 0) + "</td><td>" + (r.avg_moves || "—") + "</td></tr>";
    });
  return html;
}

/* Section d'une difficulté pour l'accessibilité (refonte §3.2) : la table
 * brute reste, sous les cartes, pour les lecteurs d'écran et la copie. */
function benchmarkSection(doc) {
  var g = doc.grid ? " — " + doc.grid.width + "×" + doc.grid.height +
    ", " + doc.grid.mines + " mines" : "";
  return "<h4>" + escapeHtml(doc.difficulty || "custom") + g +
    " (" + (doc.seeds || 0) + " seeds)</h4>" +
    "<table>" + benchmarkTable(doc.results || {}) + "</table>";
}

/* Toutes les difficultés de /api/benchmarks (W10) : hero chiffré, cartes à
 * barres, puis les tables brutes en accèsibilité (refonte §3.2, P0-6). */
function benchmarksSections(data) {
  var docs = (data && data.benchmarks) || [];
  if (docs.length === 0) {
    return '<div class="état-vide">' +
      '<svg class="icône" aria-hidden="true"><use href="#i-info"/></svg>' +
      "<p>No benchmark available. Run:</p>" +
      "<code>demineur benchmark --difficulty beginner --seeds 30 " +
      "--solvers random,rule,classic --json games/benchmarks.json</code></div>";
  }
  return benchmarkHero(data) +
    '<div class="bench-cartes">' + docs.map(benchmarkCarte).join("") + "</div>" +
    '<section class="bench-détail"><h3>Données détaillées par difficulté</h3>' +
    docs.map(benchmarkSection).join("") + "</section>";
}

/* Parties documentées dans games/README_demo.md : badge « démo » dans la
 * liste Replay. Les ids sont les noms de fichiers sans l'extension .jsonl. */
var PARTIES_DÉMO = {
  "game-1796904760989-30x16": true,
  "game-1796904767452-30x16": true,
  "game-1796904767616-9x9": true,
};

function estPartieDémo(id) {
  return !!PARTIES_DÉMO[id];
}

/* Tri côté client de la liste Replay (P1-3) : les parties expert d'abord
 * (ou, sans info de difficulté, les plus grandes/longues), pour que la
 * partie de démo — expert seed 6, 331 coups, perdue sur un 50/50 — soit
 * auto-sélectionnée au chargement. Tri stable : égalités → ordre serveur. */
function trierParties(games) {
  return (games || []).slice().sort(function (a, b) {
    var expertA = a.difficulty === "expert" ? 1 : 0;
    var expertB = b.difficulty === "expert" ? 1 : 0;
    if (expertA !== expertB) return expertB - expertA;
    var surfaceA = (a.width || 0) * (a.height || 0);
    var surfaceB = (b.width || 0) * (b.height || 0);
    if (surfaceA !== surfaceB) return surfaceB - surfaceA;
    return (b.moves || 0) - (a.moves || 0);
  });
}

/* P1-4 : dimensions en pixels d'une grille w×h à échelle 1 — cases 30px,
 * écarts 3px entre voisines, padding 8px par côté et bordure 1px (refonte :
 * la grille est devenue une carte, cf. .grille/.case). */
function grilleTaillePx(w, h) {
  return {
    largeur: 30 * w + 3 * (w - 1) + 18,
    hauteur: 30 * h + 3 * (h - 1) + 18,
  };
}

/* Marges du calcul d'échelle (P1-4) : MARGE_DÉMO_X couvre le padding
 * horizontal de <main> et une éventuelle barre de défilement ;
 * MARGE_DÉMO_Y est la sécurité verticale au-dessus du chrome mesuré ;
 * RÉSERVE_JUSTIFICATION_DÉMO anticipe les justifications plus longues que
 * celle mesurée (la hauteur varie d'un coup à l'autre). */
var MARGE_DÉMO_X = 56;
var MARGE_DÉMO_Y = 24;
var RÉSERVE_JUSTIFICATION_DÉMO = 32;

/* P1-4 : --echelle du mode démo pour que la grille tienne dans le viewport :
 * min(1.6, (vw − marge)/largeur, (vh − marge)/hauteur totale), où la hauteur
 * totale inclut le chrome mesuré autour de la grille. Bornée bas à 0.5 : en
 * dessous, la grille scrolle au lieu de rapetisser à l'illisible. */
function échelleAjustée(w, h, vw, vh, hauteurChrome) {
  var g = grilleTaillePx(w, h);
  var s = Math.min(1.6, (vw - MARGE_DÉMO_X) / g.largeur,
                        (vh - hauteurChrome - MARGE_DÉMO_Y) / g.hauteur);
  return Math.max(0.5, Math.floor(s * 100) / 100);
}

/* ============ interface (DOM) ============ */

/* Mapping endpoint local -> fichier statique pré-généré (mode Netlify).
 * Retourne null pour tout ce qui nécessite le backend (live, duel). */
function staticUrl(chemin) {
  var m;
  if (chemin === "/api/games") return "api/games.json";
  if (chemin === "/api/solvers") return "api/solvers.json";
  if (chemin === "/api/benchmarks") return "api/benchmarks.json";
  m = chemin.match(/^\/api\/games\/([^/]+)\/analysis\/\d+$/);
  if (m) return "api/games/" + m[1] + "/analysis.json";
  m = chemin.match(/^\/api\/games\/([^/]+)$/);
  if (m) return "api/games/" + m[1] + ".json";
  return null;
}

function initApp() {
  /* détection du mode: serveur local (Python) ou site statique pré-généré */
  fetch("/api/solvers").then(function (r) {
    if (r.ok) { initUI(false); return; }
    throw new Error("pas local");
  }).catch(function () {
    fetch("api/solvers.json").then(function (r) {
      if (r.ok) { initUI(true); return; }
      throw new Error("pas statique");
    }).catch(function () {
      initUI(true);
      document.getElementById("bannière-serveur").classList.remove("cache");
    });
  });
}

function initUI(statique) {
  var okJson = function (r) {
    if (!r.ok) throw new Error("HTTP " + r.status);
    return r.json();
  };
  var analysesCache = {};
  function analyseStatique(id, coup) {
    if (!analysesCache[id]) {
      analysesCache[id] = fetch("api/games/" + id + "/analysis.json").then(okJson);
    }
    return analysesCache[id].then(function (data) {
      var c = data.moves[coup];
      if (!c) throw new Error("move out of range");
      return c;
    });
  }
  var api = function (chemin) {
    if (statique) {
      var m = chemin.match(/^\/api\/games\/([^/]+)\/analysis\/(\d+)$/);
      if (m) return analyseStatique(m[1], parseInt(m[2], 10));
      var url = staticUrl(chemin);
      if (!url) return Promise.reject(new Error("indisponible en ligne"));
      return fetch(url).then(okJson);
    }
    return fetch(chemin).then(okJson);
  };
  var apiPost = function (chemin, data) {
    if (statique) return Promise.reject(new Error("mode en ligne"));
    return fetch(chemin, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  };
  var erreur = function (zone, préfixe) {
    return function (err) {
      var cible = document.getElementById(zone);
      if (cible) cible.textContent = préfixe + " — " + messageErreur(err);
    };
  };

  /* ---------- onglets (avec hash d'URL #replay/#live/... restauré au chargement) ---------- */
  var onglets = document.querySelectorAll(".tab[data-tab]");
  var liveDémarré = false;   /* auto-démarrage live une seule fois (seed 42) */
  var duelDémarré = false;   /* idem pour le duel */

  /* Démarre automatiquement une partie beginner seed 42 (zéro état vide en démo). */
  function autoDémarrer(préfixe) {
    document.getElementById(préfixe + "-seed").value = "42";
    var niveaux = document.getElementById(préfixe + "-niveaux");
    if (niveaux) {
      niveaux.querySelectorAll(".niveau").forEach(function (b) {
        b.classList.toggle("actif", b.dataset.niveau === "beginner");
      });
    }
    document.getElementById("btn-" + préfixe + "-new").click();
  }

  function activerOnglet(nom, mettreHash) {
    onglets.forEach(function (b) { b.classList.toggle("actif", b.dataset.tab === nom); });
    document.querySelectorAll(".panneau").forEach(function (p) {
      p.classList.remove("actif");
    });
    document.getElementById(nom).classList.add("actif");
    if (mettreHash !== false && window.history && history.replaceState) {
      try { history.replaceState(null, "", "#" + nom); } catch (e) { /* file:// */ }
    }
    /* les parties jouées (live, duel) apparaissent sans recharger */
    if (nom === "replay") partiesListe();
    /* zéro état vide : live et duel démarrent seuls sur une partie beginner seed 42 */
    if (nom === "live" && !liveDémarré) { liveDémarré = true; autoDémarrer("live"); }
    if (nom === "duel" && !duelDémarré) { duelDémarré = true; autoDémarrer("duel"); }
  }

  onglets.forEach(function (btn) {
    btn.addEventListener("click", function () { activerOnglet(btn.dataset.tab); });
  });

  /* ---------- replay (W06, W07, W08, W09) ---------- */
  var état = { partie: null, coup: -1, auto: null, heatmap: false, csp: false };

  function partiesListe() {
    api("/api/games").then(function (data) {
      var ul = document.getElementById("liste-parties");
      ul.innerHTML = "";
      var jeux = trierParties(data.games);
      jeux.forEach(function (g) {
        var li = document.createElement("li");
        var texte = document.createElement("span");
        texte.className = "partie-meta"; /* métadonnées en mono (refonte P1-12) */
        texte.textContent = texteSûr(g.solver) + " · seed " + texteSûr(g.seed) +
          " · " + texteSûr(g.width) + "x" + texteSûr(g.height) + " · " +
          texteSûr(g.moves) + " moves";
        li.appendChild(texte);
        if (estPartieDémo(g.id)) {
          var badge = document.createElement("span");
          badge.className = "badge-démo";
          badge.textContent = "demo";
          li.appendChild(badge);
        }
        li.tabIndex = 0;
        li.addEventListener("click", function () { chargerPartie(g.id, li); });
        li.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            chargerPartie(g.id, li);
          }
        });
        ul.appendChild(li);
      });
      if (jeux.length === 0) {
        /* état vide guidé (refonte A7) : carte + icône + commande à lancer */
        ul.innerHTML = "<li class='aide état-vide'><svg class='icône' aria-hidden='true'>" +
          "<use href='#i-info'/></svg><p>No games logged in games/.</p>" +
          "<code>demineur play --solver classic</code>" +
          "<p class='aide'>then restart <code>demineur serve</code> to replay it here.</p></li>";
      } else if (!état.partie) {
        /* zéro état vide en démo : la première de la liste triée (expert,
         * la plus longue) est sélectionnée seule au chargement (P1-3) */
        chargerPartie(jeux[0].id, ul.firstChild);
      } else {
        /* la liste est reconstruite à chaque ouverture : on resurligne la partie en cours */
        var idActuel = état.partie.header && état.partie.header.id;
        Array.prototype.forEach.call(ul.children, function (li, i) {
          if (jeux[i] && jeux[i].id === idActuel) li.classList.add("sélectionné");
        });
      }
    }).catch(erreur("liste-parties", "server unreachable"));
  }

  function chargerPartie(id, li) {
    document.querySelectorAll("#liste-parties li").forEach(function (l) {
      l.classList.remove("sélectionné");
    });
    if (li) li.classList.add("sélectionné");
    api("/api/games/" + id).then(function (data) {
      état.partie = data;
      état.coup = -1;
      document.getElementById("replay-controles").classList.remove("cache");
      document.getElementById("replay-options").classList.remove("cache");
      aller(0);
      /* P1-4 : nouvelle grille → échelle du mode démo recalculée */
      appliquerÉchelleDémo();
    });
  }

  function afficherVue(vueJson, event, mines) {
    var zone = document.getElementById("grille-replay");
    zone.innerHTML = gridHtml(vueJson, mines || []);
    document.getElementById("justification").innerHTML = justificationHtml(event);
    document.getElementById("compteur-coups").textContent =
      "move " + (état.coup + 1) + " / " + état.partie.events.length;
    var options = document.getElementById("opt-heatmap").checked ||
      document.getElementById("opt-csp").checked;
    if (options) appliquerAnalyse();
  }

  function appliquerAnalyse() {
    if (!état.partie) return;
    var id = état.partie.header.id;
    api("/api/games/" + id + "/analysis/" + état.coup).then(function (a) {
      document.querySelectorAll("#grille-replay .case").forEach(function (el) {
        el.classList.remove("chauffe", "csp", "mine-déduite", "frontière", "sure",
                            "h-low", "h-mid", "h-high");
        el.style.removeProperty("background");
        if (el.classList.contains("cachée")) el.innerHTML = "";
      });
      if (document.getElementById("opt-heatmap").checked) {
        Object.keys(a.probabilities).forEach(function (clé) {
          var p = a.probabilities[clé];
          var el = document.querySelector(
            '#grille-replay .case[data-x="' + clé.split(",")[0] +
            '"][data-y="' + clé.split(",")[1] + '"]');
          if (el && el.classList.contains("cachée")) {
            el.classList.add(heatColor(p));
            el.innerHTML = '<span class="p">' + heatText(p) + "</span>";
          }
        });
      }
      if (document.getElementById("opt-csp").checked) {
        /* la frontière active : toutes les contraintes R01 (W09) */
        (a.constraints || []).forEach(function (contrainte) {
          contrainte.cells.forEach(function (pos) {
            var el = document.querySelector(
              '#grille-replay .case[data-x="' + pos[0] + '"][data-y="' + pos[1] + '"]');
            if (el) el.classList.add("frontière");
          });
        });
        /* les déductions : coups sûrs (vert) et mines certaines (rouge) */
        a.safe.forEach(function (pos) {
          var el = document.querySelector(
            '#grille-replay .case[data-x="' + pos[0] + '"][data-y="' + pos[1] + '"]');
          if (el) el.classList.add("sure");
        });
        a.mines.forEach(function (pos) {
          var el = document.querySelector(
            '#grille-replay .case[data-x="' + pos[0] + '"][data-y="' + pos[1] + '"]');
          if (el) el.classList.add("mine-déduite");
        });
      }
    }).catch(function () { /* coup sans analyse: silencieux */ });
  }

  function aller(coup) {
    if (!état.partie) return;
    var n = état.partie.events.length;
    coup = Math.max(0, Math.min(n - 1, coup));
    état.coup = coup;
    var event = état.partie.events[coup];
    var bombes = bombesFinDePartie(état.partie.result, coup, n);
    afficherVue(event.view_after, event, bombes);
  }

  function vitesse() {
    return 1.4 - (parseInt(document.getElementById("vitesse").value, 10) * 0.12);
  }

  function toggleAuto() {
    if (!état.partie) return;
    if (état.auto) {
      clearInterval(état.auto);
      état.auto = null;
      document.getElementById("btn-auto").textContent = "auto play";
      return;
    }
    état.auto = setInterval(function () {
      if (!état.partie) return;
      if (état.coup >= état.partie.events.length - 1) {
        toggleAuto();
        return;
      }
      aller(état.coup + 1);
    }, vitesse() * 1000);
    document.getElementById("btn-auto").textContent = "pause";
  }

  document.getElementById("btn-premier").addEventListener("click", function () { aller(0); });
  document.getElementById("btn-prec").addEventListener("click", function () { aller(état.coup - 1); });
  document.getElementById("btn-suiv").addEventListener("click", function () { aller(état.coup + 1); });
  document.getElementById("btn-dernier").addEventListener("click", function () {
    aller(état.partie.events.length - 1);
  });
  document.getElementById("btn-fatal").addEventListener("click", function () {
    var events = état.partie.events;
    for (var i = 0; i < events.length; i++) {
      if (events[i].result === "ok" && events[i].view_after.state === "lost") {
        aller(i);
        return;
      }
    }
    aller(events.length - 1);
  });
  document.getElementById("btn-auto").addEventListener("click", toggleAuto);
  document.getElementById("opt-heatmap").addEventListener("change", appliquerAnalyse);
  document.getElementById("opt-csp").addEventListener("change", appliquerAnalyse);

  /* CTA du hero Replay (refonte §3.2) : rejouer la partie sélectionnée
   * depuis le coup 0 en lecture auto, voir les benchmarks, mode démo. */
  document.getElementById("btn-hero-demo").addEventListener("click", function () {
    var li = document.querySelector("#liste-parties li");
    if (!état.partie && li) { li.click(); return; }
    if (état.partie) {
      aller(0);
      if (!état.auto) toggleAuto();
    }
  });
  document.getElementById("btn-hero-benchmarks").addEventListener("click", function () {
    activerOnglet("benchmarks");
  });
  document.getElementById("btn-hero-mode-demo").addEventListener("click", basculerPrésentation);

  /* option daltonien (refonte P2-14) : remappe les crans de la heatmap
   * (vert → rouge devient bleu → violet → jaune) via body.daltonien */
  var optDaltonien = document.getElementById("opt-daltonien");
  if (optDaltonien) {
    optDaltonien.addEventListener("change", function () {
      document.body.classList.toggle("daltonien", this.checked);
    });
  }

  /* P2-4 : bascule d'une option (heatmap/CSP) comme un clic sur la case —
   * l'événement change ne part pas sur une modification programmatique. */
  function basculerOption(id) {
    var cb = document.getElementById(id);
    if (!cb) return;
    cb.checked = !cb.checked;
    appliquerAnalyse();
  }

  /* ---------- benchmarks (W10) ---------- */
  function chargerBenchmarks() {
    api("/api/benchmarks").then(function (data) {
      document.getElementById("benchmarks-contenu").innerHTML =
        benchmarksSections(data);
    }).catch(function () {
      document.getElementById("benchmarks-contenu").innerHTML =
        "<p class='aide'>Server unreachable — run <code>demineur serve</code>.</p>";
    });
  }

  /* ---------- journaux de coups (live W13, duel W14) ----------
   * Colonne latérale cumulant une carte par coup joué : la plus récente en
   * haut, les précédentes descendent et restent affichées (défilement
   * vertical quand la colonne déborde). Partagé par les deux onglets. */

  /* Vide un journal et son compteur — nouvelle partie. */
  function journalRéinitialiser(idJournal, idTaille, message) {
    var historique = document.getElementById(idJournal);
    if (historique) {
      historique.innerHTML = '<p class="aide état-attente">' + message + "</p>";
    }
    var taille = document.getElementById(idTaille);
    if (taille) taille.textContent = "";
  }

  /* Ajoute des entrées EN HAUT d'un journal (dans l'ordre donné : la
   * dernière finit en haut). Chaque entrée est une carte .justification —
   * exactement le rendu de l'ancien panneau « dernier coup » — et les
   * précédentes descendent en restant affichées. Si le journal a été fait
   * défiler, la position de lecture est préservée malgré l'insertion. */
  function journalAjouter(idJournal, idTaille, entréesHtml) {
    var historique = document.getElementById(idJournal);
    if (!historique) return;
    var entrées = (entréesHtml || []).filter(Boolean);
    if (entrées.length === 0) return;
    var enHaut = historique.scrollTop === 0;
    var hauteurAvant = historique.scrollHeight;
    var attente = historique.querySelector(".état-attente");
    if (attente) historique.removeChild(attente);
    entrées.forEach(function (html) {
      var div = document.createElement("div");
      div.className = "j-entrée justification";
      div.innerHTML = html;
      historique.insertBefore(div, historique.firstChild);
    });
    /* en haut : les nouveaux coups restent visibles ; sinon la lecture
     * reprend où elle en était, décalée de la hauteur insérée */
    if (enHaut) historique.scrollTop = 0;
    else historique.scrollTop += historique.scrollHeight - hauteurAvant;
    var taille = document.getElementById(idTaille);
    if (taille) {
      var n = historique.querySelectorAll(".j-entrée").length;
      taille.textContent = "— " + n + (n > 1 ? " moves" : " move");
    }
  }

  /* Sélecteurs de niveau (live, duel) : un seul niveau actif à la fois. */
  ["live", "duel"].forEach(function (préfixe) {
    var conteneur = document.getElementById(préfixe + "-niveaux");
    if (!conteneur) return;
    conteneur.addEventListener("click", function (e) {
      var btn = e.target.closest(".niveau");
      if (!btn) return;
      conteneur.querySelectorAll(".niveau").forEach(function (b) {
        b.classList.remove("actif");
      });
      btn.classList.add("actif");
    });
  });

  /* ---------- live (W13) ---------- */
  var liveAuto = null;
  var liveJS = null;
  var liveDernierCoup = null;   /* numéro du dernier coup affiché au journal */

  /* Arrête la lecture auto (statique ou locale) et réinitialise le bouton. */
  function stopperLiveAuto() {
    clearInterval(liveAuto);
    liveAuto = null;
    document.getElementById("btn-live-auto").textContent = "auto play";
  }

  /* Paramètres d'une nouvelle partie (live/duel) : `query` pour l'API locale
   * (chaînes brutes), `jeu` pour les contrôleurs JS (entiers coercés).
   * Les dimensions viennent du niveau actif (débutant/intermédiaire/expert). */
  function lireParams(préfixe) {
    var actif = document.querySelector("#" + préfixe + "-niveaux .niveau.actif");
    var n = (actif && actif.dataset) || { w: "9", h: "9", mines: "10" };
    var champ = function (nom) {
      return document.getElementById(préfixe + "-" + nom).value;
    };
    return {
      query: { seed: champ("seed"), w: n.w, h: n.h, mines: n.mines },
      jeu: { seed: parseInt(champ("seed"), 10) || 0, w: parseInt(n.w, 10) || 9,
             h: parseInt(n.h, 10) || 9, mines: parseInt(n.mines, 10) || 10 },
    };
  }

  /* Vide le journal des coups et son compteur — nouvelle partie. */
  function liveRéinitialiserJournal() {
    liveDernierCoup = null;
    journalRéinitialiser("live-historique", "live-historique-taille",
      "No move played yet — 'one move' or 'auto play': every explanation will stay displayed here.");
  }

  /* Met à jour le plateau, l'état et le journal des coups : un coup pas
   * encore affiché est ajouté EN HAUT de la colonne — les précédents
   * descendent et restent affichés. */
  function liveMAJ(data) {
    document.getElementById("grille-live").innerHTML =
      overlayBadge(data.state) + gridHtml(data.view, data.mines);
    document.getElementById("live-etat").textContent =
      texteSûr(data.state) + " · " + texteSûr(data.moves) + " moves";
    if (!liveCoupÀAjouter(data, liveDernierCoup)) return;
    liveDernierCoup = data.event.move;
    journalAjouter("live-historique", "live-historique-taille",
      [justificationHtml(data.event)]);
  }

  document.getElementById("btn-live-new").addEventListener("click", function () {
    var p = lireParams("live");
    liveRéinitialiserJournal();
    if (statique) {
      try {
        liveJS = new LiveJS(p.jeu.seed, p.jeu.w, p.jeu.h, p.jeu.mines);
        liveMAJ(liveJS.payload());
      } catch (err) {
        document.getElementById("live-etat").textContent = messageErreur(err);
      }
      return;
    }
    api("/api/live/new?seed=" + p.query.seed + "&w=" + p.query.w +
      "&h=" + p.query.h + "&mines=" + p.query.mines).then(liveMAJ)
      .catch(erreur("live-etat", "cannot start a new game"));
  });
  document.getElementById("btn-live-step").addEventListener("click", function () {
    if (statique) {
      if (liveJS) { liveJS.étape(); liveMAJ(liveJS.payload()); }
      return;
    }
    api("/api/live/step").then(liveMAJ)
      .catch(erreur("live-etat", "no game in progress"));
  });
  document.getElementById("btn-live-auto").addEventListener("click", function () {
    if (liveAuto) {
      stopperLiveAuto();
      return;
    }
    if (statique) {
      if (!liveJS) {
        document.getElementById("live-etat").textContent = "aucune partie en cours";
        return;
      }
      liveAuto = setInterval(function () {
        liveJS.étape();
        var p = liveJS.payload();
        liveMAJ(p);
        if (p.state !== "playing") stopperLiveAuto();
      }, 350);
      this.textContent = "pause";
      return;
    }
    api("/api/live/step").then(function (data) {
      if (data.state === "playing") {
        liveAuto = setInterval(function () {
          api("/api/live/step").then(function (data) {
            liveMAJ(data);
            if (data.state !== "playing") stopperLiveAuto();
          }).catch(function () {
            clearInterval(liveAuto);
            liveAuto = null;
          });
        }, 350);
        document.getElementById("btn-live-auto").textContent = "pause";
      }
      liveMAJ(data);
    }).catch(erreur("live-etat", "no game in progress"));
  });

  /* ---------- duel (W14) ---------- */
  var duelActif = null;
  var duelJS = null;

  /* Vide le journal des deux camps — nouveau duel. */
  function duelRéinitialiserJournal() {
    journalRéinitialiser("duel-historique", "duel-historique-taille",
      "Click your board: every move, yours and the solver's reply, will stay displayed here.");
  }

  function duelMAJ(data) {
    document.getElementById("grille-duel-humain").innerHTML =
      overlayBadge(data.human_state) +
      gridHtml(data.human, data.human_mines);
    document.getElementById("grille-duel-solveur").innerHTML =
      overlayBadge(data.solver_state) +
      gridHtml(data.solver, data.solver_mines);
    var message = "you: " + texteSûr(data.human_state) +
      " · solveur: " + texteSûr(data.solver_state);
    if (data.human_state === "lost") {
      message = "You lost — the solver keeps playing its own game.";
    } else if (data.human_state === "won") {
      message = "You won!";
    }
    document.getElementById("duel-etat").textContent = message;
    /* journal des deux camps : le lot (votre coup puis la/les réponses du
     * solveur) est ajouté en haut de la colonne */
    journalAjouter("duel-historique", "duel-historique-taille",
      duelEntréesHtml(data.journal));
  }

  document.getElementById("btn-duel-new").addEventListener("click", function () {
    var p = lireParams("duel");
    duelRéinitialiserJournal();
    if (statique) {
      try {
        duelJS = new DuelJS(p.jeu.seed, p.jeu.w, p.jeu.h, p.jeu.mines);
        duelMAJ(duelJS.payload());
      } catch (err) {
        document.getElementById("duel-etat").textContent = messageErreur(err);
      }
      return;
    }
    var q = "?seed=" + p.query.seed + "&w=" + p.query.w +
      "&h=" + p.query.h + "&mines=" + p.query.mines;
    api("/api/duel/new" + q).then(function (data) {
      duelActif = data;
      duelMAJ(data);
    }).catch(erreur("duel-etat", "cannot start a new duel"));
  });

  /* Clic humain sur la grille duel (reveal/flag) : statique → DuelJS (erreur
   * affichée), local → apiPost (flag refusé ignoré en silence, comme avant). */
  function coupDuel(kind, e) {
    var el = e.target.closest(".case");
    if (!el) return;
    if (statique) {
      if (!duelJS) return;
      try {
        duelMAJ(duelJS.coupHumain({ kind: kind, x: parseInt(el.dataset.x, 10),
                                    y: parseInt(el.dataset.y, 10) }));
      } catch (err) {
        document.getElementById("duel-etat").textContent = messageErreur(err);
      }
      return;
    }
    if (!duelActif) return;
    apiPost("/api/duel/human", {
      kind: kind, x: parseInt(el.dataset.x, 10), y: parseInt(el.dataset.y, 10),
    }).then(duelMAJ).catch(function (err) {
      if (kind === "flag") return; /* drapeau déjà posé */
      document.getElementById("duel-etat").textContent =
        "move rejected: " + messageErreur(err);
    });
  }

  document.getElementById("grille-duel-humain").addEventListener("click", function (e) {
    coupDuel("reveal", e);
  });
  document.getElementById("grille-duel-humain").addEventListener("contextmenu", function (e) {
    e.preventDefault();
    coupDuel("flag", e);
  });

  /* ---------- mode présentation (démo devant public) ---------- */
  var modeDemo = false;

  /* P1-4 : hauteur du chrome autour de la grille en mode démo — entête,
   * pied, padding de <main>, ligne d'aide, justification et contrôles,
   * marges comprises. Les éléments masqués en démo (pied de page, ligne
   * d'aide, options) comptent 0. */
  function hauteurChromeDémo() {
    function hauteurAvecMarges(el) {
      if (!el || window.getComputedStyle(el).display === "none") return 0;
      var st = window.getComputedStyle(el);
      return el.offsetHeight + parseFloat(st.marginTop) + parseFloat(st.marginBottom);
    }
    var total = 0;
    ["header", "footer"].forEach(function (balise) {
      total += hauteurAvecMarges(document.querySelector(balise));
    });
    var main = document.querySelector("main");
    if (main) {
      var style = window.getComputedStyle(main);
      total += parseFloat(style.paddingTop) + parseFloat(style.paddingBottom);
    }
    ["justification", "replay-controles"].forEach(function (id) {
      total += hauteurAvecMarges(document.getElementById(id));
    });
    total += hauteurAvecMarges(document.querySelector("#replay-contenu > p.aide"));
    return total;
  }

  /* P1-4 : applique l'échelle ajustée au viewport (mode démo uniquement). */
  function appliquerÉchelleDémo() {
    if (!modeDemo) return;
    var s = 1.6;
    if (état.partie && état.partie.events && état.partie.events.length > 0) {
      var vue = état.partie.events[Math.max(état.coup, 0)].view_after;
      s = échelleAjustée(vue.width, vue.height, window.innerWidth,
                         window.innerHeight,
                         hauteurChromeDémo() + RÉSERVE_JUSTIFICATION_DÉMO);
    }
    document.documentElement.style.setProperty("--echelle", String(s));
  }

  /* F ou bouton "Mode démo" : --echelle calculée pour que la grille tienne
   * dans le viewport (P1-4, recalculée au resize et en plein écran) + plein
   * écran via la Fullscreen API. */
  function basculerPrésentation() {
    modeDemo = !modeDemo;
    if (modeDemo) {
      appliquerÉchelleDémo();
      /* re-mesure au frame suivant : l'entrée en démo change les largeurs
       * (aside/options masqués) donc la hauteur réelle du chrome */
      requestAnimationFrame(appliquerÉchelleDémo);
    } else {
      document.documentElement.style.setProperty("--echelle", "1");
    }
    document.body.classList.toggle("mode-demo", modeDemo);
    var btn = document.getElementById("btn-demo");
    if (btn) {
      btn.classList.toggle("actif", modeDemo);
      var libellé = document.getElementById("btn-demo-label");
      if (libellé) libellé.textContent = modeDemo ? "Quit demo" : "Demo mode";
    }
    var root = document.documentElement;
    if (modeDemo && !document.fullscreenElement && root.requestFullscreen) {
      var p = root.requestFullscreen();
      if (p && p.catch) p.catch(function () { /* plein écran refusé : le scale suffit */ });
    } else if (!modeDemo && document.fullscreenElement && document.exitFullscreen) {
      var q = document.exitFullscreen();
      if (q && q.catch) q.catch(function () {});
    }
  }

  var btnDemo = document.getElementById("btn-demo");
  if (btnDemo) btnDemo.addEventListener("click", basculerPrésentation);

  /* P2-5 : Échap (sortie du plein écran) sort aussi du mode démo — échelle
   * remise à 1 et body.mode-demo retiré via basculerPrésentation ; entrée
   * en plein écran : recalcul de l'échelle au nouveau viewport. */
  document.addEventListener("fullscreenchange", function () {
    if (modeDemo && document.fullscreenElement) appliquerÉchelleDémo();
    else if (modeDemo && !document.fullscreenElement) basculerPrésentation();
  });

  /* P1-4 : la grille suit la taille du viewport. */
  window.addEventListener("resize", appliquerÉchelleDémo);

  /* ---------- raccourcis clavier ---------- */
  document.addEventListener("keydown", function (e) {
    var t = e.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable)) return;
    /* ni Ctrl/⌘/Alt, pour laisser les raccourcis du navigateur tranquilles */
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    /* F = mode présentation / plein écran, depuis tous les onglets */
    if (e.key === "f" || e.key === "F") {
      e.preventDefault();
      basculerPrésentation();
      return;
    }
    /* le reste ne s'applique qu'à l'onglet Replay */
    if (!document.getElementById("replay").classList.contains("actif")) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); aller(état.coup - 1); }
    else if (e.key === "ArrowRight") { e.preventDefault(); aller(état.coup + 1); }
    else if (e.key === " " || e.code === "Space") { e.preventDefault(); toggleAuto(); }
    else if (e.key === "Home") { e.preventDefault(); aller(0); }
    else if (e.key === "End") {
      e.preventDefault();
      if (état.partie) aller(état.partie.events.length - 1);
    }
    /* P2-4 : G coup fatal, H heatmap, C frontières CSP */
    else if (e.key === "g" || e.key === "G") {
      e.preventDefault();
      if (état.partie) document.getElementById("btn-fatal").click();
    }
    else if (e.key === "h" || e.key === "H") { e.preventDefault(); basculerOption("opt-heatmap"); }
    else if (e.key === "c" || e.key === "C") { e.preventDefault(); basculerOption("opt-csp"); }
  });

  /* ---------- adaptation au mode en ligne (statique) ---------- */
  if (statique) {
    var notePied = document.getElementById("note-locale");
    if (notePied) {
      notePied.textContent = "Online version — interactive modes 100% in-browser " +
        "(engine + solver in JavaScript). Games played here are not " +
        "archived: run demineur serve locally to find them in the Replay.";
    }
  }

  /* ---------- démarrage ---------- */
  partiesListe();
  chargerBenchmarks();
  /* restaure l'onglet depuis le hash d'URL (#replay, #live, #benchmarks, #duel) */
  var ongletHash = (window.location.hash || "").replace("#", "");
  if (["replay", "benchmarks", "live", "duel"].indexOf(ongletHash) !== -1) {
    activerOnglet(ongletHash, false);
  }
}

if (typeof document !== "undefined" && typeof fetch !== "undefined") {
  document.addEventListener("DOMContentLoaded", initApp);
}

/* export pour les tests (node) */
if (typeof module !== "undefined" && module.exports) {
  module.exports = { gridHtml, cellHtml, heatColor, heatText, eventSummary,
                     justificationHtml, RULES_EN, escapeHtml, pct,
                     bombesFinDePartie, liveCoupÀAjouter,
                     coupHumainHtml, duelEntréeHtml, duelEntréesHtml,
                     trierParties, estPartieDémo, grilleTaillePx,
                     échelleAjustée, benchmarkHero, benchmarkCarte,
                     benchmarkTable, benchmarkSection, benchmarksSections,
                     overlayBadge, staticUrl, messageErreur, texteSûr };
}
