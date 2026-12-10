# Proposition de design — refonte UI du site `web/` (conquering_ai_enpc)

Date : 2026-12-10. Auteur : session Vibe (skill `superdesign`). Portée : **proposition
uniquement** — aucun fichier de `web/` n'a été modifié par cette session (un autre
agent y travaille). Livrables : ce document + les maquettes sur le canvas superdesign.

Canvas : https://superdesign.dev/teams/97843c86-3fa6-4df8-a15d-aaf756f75edd/projects/49f4a387-aaed-4555-a8f0-7a23313c2097
(projet « Démineur local — refonte UI », 7 drafts — IDs et previews en §2).

Contrainte W19 rappelée : **aucune ressource externe** dans le site final (pas de
Google Fonts, pas de CDN d'icônes). Typo = pile système, icônes = SVG inline ou
unicode. Note : les aperçus superdesign chargent Tailwind via CDN côté *preview
uniquement* ; l'implémentation dans `web/` restera 100 % CSS vanilla + tokens.

---

## 1. Audit rapide (rappel U1, vérifié sur `web/style.css` + `web/index.html` + `web/app.js`)

| # | Point faible constaté | Où |
|---|---|---|
| A1 | En-tête sans hiérarchie : `h1` 1.1rem noyé à côté de 5 onglets identiques | `style.css:35`, `index.html:11` |
| A2 | 18 couleurs en dur hors tokens (`#232838`, `#3a4050`, `#262b36`, `#b4782f`, `#5a2c35`, `#9aa0b0`, `#b9bdc9`, n1..n8…) | `style.css` partout |
| A3 | 7 tailles de police en dur, aucune échelle (0.6em…1.6rem) | `style.css` |
| A4 | Tous les boutons identiques (fond `--accent`) : aucun niveau d'action ; hover = `filter: brightness(1.1)` seul | `style.css:213` |
| A5 | Heatmap « malhonnête » : `heatColor` clampe à 0.5 — toute probabilité ≥ 50 % rend la même teinte rouge, et le dégradé continu vert→rouge n'est pas lisible pour un daltonien | `app.js:73-76`, test `test_heatmap_echelle_de_couleur` |
| A6 | Benchmarks = 3 tableaux + barres SVG brutes, aucun hero chiffré (le 45,0 % expert est noyé) | `app.js:benchmarkSection`, `index.html:66` |
| A7 | États vides non guidés (`<p class="aide">` seul) | `index.html:31`, `app.js` |
| A8 | Aucune icône : glyphes unicode seuls (⏮◀▶⏭, F, B) | `index.html`, `app.js:cellHtml` |
| A9 | Grille « plate » : fond = couleur de bordure, cases radius 3px sans relief | `style.css:60-77` |
| A10 | Panneau de justification : filet gauche seul, pas de structure visuelle des 3 lignes | `style.css:139` |

Données réelles utilisées pour les maquettes (`games/benchmarks*.json`) :
beginner 9×9/10 → random 0,0 % · rule 83,3 % · classic 96,7 % ;
intermediate 16×16/40 → 0,0 / 40,0 / 85,0 % ; expert 30×16/99 → 0,0 / 0,0 / **45,0 %**
(9 V / 11 L, ~239,8 coups, n=20).

---

## 2. Variantes explorées sur le canvas

| Draft | Titre | Preview | Ce qu'elle explore |
|---|---|---|---|
| `0a2dbce1…` | Actuel — onglet Replay (reproduction fidèle) | https://p.superdesign.dev/draft/0a2dbce1-ed77-48f3-9edb-ca0d01a14ead | Ground truth pixel-perfect de l'UI actuelle (référence avant/après) |
| `23e500f7…` | **Variante A — « Nuit & hero + tuiles »** | https://p.superdesign.dev/draft/23e500f7-1d99-447d-897b-6bd8d940149c | Hero avec accroche, header hiérarchisé (logo SVG), boutons 3 niveaux, grille en tuiles relief, justification en carte, heatmap 3 crans bleu→violet→jaune |
| `84eefe53…` | Variante B — « Labo / console terminal » | https://p.superdesign.dev/draft/84eefe53-2eab-4547-848d-1d9022239e3e | Esthétique terminal dense : mono partout (compteurs, codes Rxx), fenêtres à barre de titre, heatmap hachurée, hero chiffré « 45,0 %… et pourtant il perd » |
| `bdf5825c…` | Variante C — « Pédagogique 4 actes » | https://p.superdesign.dev/draft/bdf5825c-bc36-4abc-aa76-feecdd19477d | Narration : onglets numérotés 1-4, hero centré « décider sous incertitude », bandeau des 4 actes, état vide guidé avec CTA |
| `76b56de4…` | Benchmarks — hero 45,0 % | https://p.superdesign.dev/draft/76b56de4-1439-47fc-a2d7-9dc0e6c1ef55 | Onglet Benchmarks dérivé de A : énorme « 45,0 % » expert + 3 cartes de difficulté à barres + section stratégies |
| `5bb9c0fb…` | Design system — tokens & composants | https://p.superdesign.dev/draft/5bb9c0fb-87e0-4d99-97a5-0cffa3fc10b7 | Planche style-guide : palette, échelle 1.25, espacements, rayons, ombres, boutons × états, grille × états, heatmap, justification, état vide |
| `893291c5…` | Live & Duel — onglets interactifs | https://p.superdesign.dev/draft/893291c5-561b-40af-9443-d8e455c3998f | Cohérence des onglets Live/Duel : contrôles en carte, panneaux justification, bandeaux Perdu/Gagné |

**Recommandation : retenir la variante A comme base**, en empruntant à B la
monospace pour les compteurs/codes (`move 008/022`, badges `R05`) et à C le
numérotage des onglets + l'état vide guidé. B reste une option crédible si le
public visé est plutôt « tech » ; C si la narration pédagogique prime sur la densité.

---

## 3. Design system retenu (« champ de mines la nuit »)

### 3.1 Tokens sémantiques (couleurs, valeurs hex)

```css
:root {
  /* fonds & surfaces */
  --fond:        #14161c;   /* page */
  --panneau:     #1d2028;   /* cartes, header, inputs */
  --panneau-2:   #232838;   /* surélévation (sélection, badges) — tokenise le dur actuel */
  --case-cachée: #3a4050;   /* tuile cachée */
  --case-révélée:#262b36;   /* tuile révélée, track des barres */
  /* bordures */
  --bord:        #2c313d;
  --bord-fort:   #3a4050;   /* relief haut des tuiles */
  /* texte */
  --texte:       #e8e6e3;
  --texte-doux:  #b9bdc9;   /* définitions de règles */
  --aide:        #9aa0b0;   /* textes d'aide — tokenise le dur actuel */
  /* sémantique */
  --accent:      #7aa2f7;
  --accent-hover:#8fb3f9;
  --texte-sur-accent: #14161c;
  --sûr:         #9ece6a;
  --mine:        #f7768e;   /* danger / perdu */
  --warning:     #e0af68;   /* drapeau, cran haut heatmap (daltonien) */
  --violet:      #bb9af7;   /* cran milieu heatmap (daltonien), n4 */
  --drapeau:     #b4782f;
  --mine-fond:   #5a2c35;   /* fond mine déduite */
  /* chiffres 1..8 (tokenisés) */
  --n1:#7aa2f7; --n2:#9ece6a; --n3:#f7768e; --n4:#bb9af7;
  --n5:#e0af68; --n6:#7dcfff; --n7:#ff9e64; --n8:#a9b1d6;
  /* heatmap honnête : 3 crans discrets, variante daltonien bleu → jaune */
  --h-low:  #7aa2f7;   /* ≤ 10 %   : peu risqué */
  --h-mid:  #bb9af7;   /* 10–35 %  : incertain  */
  --h-high: #e0af68;   /* > 35 %   : risqué (+ texture hachurée) */
  /* typo */
  --font-sans: "Helvetica Neue", Arial, system-ui, sans-serif;
  --font-mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  /* échelle 1.25 (base 16 px) */
  --fs-12: 0.75rem;  --fs-15: 0.9375rem; --fs-19: 1.1875rem;
  --fs-24: 1.5rem;   --fs-30: 1.875rem;  --fs-37: 2.3125rem; --fs-46: 2.875rem;
  /* espacements (base 4 px) */
  --sp-1:4px; --sp-2:8px; --sp-3:12px; --sp-4:16px;
  --sp-6:24px; --sp-8:32px; --sp-12:48px; --sp-16:64px;
  /* rayons */
  --r-1:4px; --r-2:6px; --r-3:8px; --r-4:10px; --r-5:12px; --r-full:999px;
  /* ombres */
  --ombre-1: 0 1px 2px rgba(0,0,0,.30);
  --ombre-2: 0 8px 24px rgba(0,0,0,.35);
  --ombre-3: 0 16px 48px rgba(0,0,0,.45);
  --halo-accent: 0 0 0 3px rgba(122,162,247,.25);
  /* grille (mode démo conservé) */
  --echelle: 1;  --cell: calc(30px * var(--echelle));
}
body.mode-demo { --echelle: 1.6; }
```

Règles : plus aucune couleur hex hors `:root` dans `style.css` (A2) ; toutes les
tailles passent par `--fs-*` (A3) ; `body` = `var(--font-sans)`, chiffres/codes =
`var(--font-mono)`.

### 3.2 Composants

- **Boutons, 3 niveaux d'action** (A4) : `.btn-primaire` (fond `--accent`, texte
  `--texte-sur-accent`, ombre-1), `.btn-secondaire` (fond `--panneau`, bordure
  `--bord`, hover bordure `--accent`), `.btn-fantôme` (transparent, bordure
  `--bord`, hover fond `--panneau`), + `.btn-danger-fantôme` (bordure/texte
  `--mine`, hover fond `rgba(247,118,142,.12)`) pour « coup fatal ». Radius
  `--r-3`, padding `10px 16px`, `--fs-15` bold, icône SVG inline 16px.
  États : `hover` (couleur dédiée, plus de `filter` seul), `:focus-visible`
  (`outline: 3px solid var(--accent); outline-offset: 2px` — déjà en place, à
  étendre aux nouveaux boutons), `:disabled` (`opacity:.5; cursor:not-allowed`).
- **Header** (A1) : logo SVG inline (bombe 20px) + wordmark « Démineur local »
  (`--fs-19` bold, « local » en `--texte-doux`) ; nav en pilules `border-radius:
  var(--r-full)` : actif = fond `--accent`, inactif = fantôme ; « Mode démo » à
  part avec icône plein écran. `position: sticky; top: 0` proposé.
- **Hero Replay** : sur-accroche mono `--fs-12` uppercase tracking (variante C :
  « décider sous incertitude »), `h1` `--fs-46` « Un solveur explicable, coup par
  coup. », sous-titre `--fs-19` `--texte-doux`, 3 CTA (primaire « Rejouer la
  démo », secondaire « Voir les benchmarks », fantôme « Mode démo »). Fond :
  étoiles discrètes en `radial-gradient` CSS pur + halo bleu subtil.
- **Grille « tuiles »** (A9) : conteneur `.grille` = carte (`--panneau`, bordure
  `--bord`, `--r-4`, ombre-2, padding 8px, gap 3px) ; case `--cell`, `--r-2` ;
  cachée = `--case-cachée` + relief (`box-shadow: inset 0 1px 0 rgba(255,255,255,.08),
  inset 0 -1px 0 rgba(0,0,0,.35)`) ; révélée = `--case-révélée` plate ; interactive
  : hover élévation + `cursor: pointer`.
- **Justification en carte** (A10) : fond `--panneau`, bordure, `--r-4`, ombre-1 ;
  3 lignes avec icônes SVG inline : `.j-action` (bold `--fs-15`, icône cible,
  accent), `.j-règle` (badge code `R05` en mono fond `--panneau-2` `--r-1` +
  libellé bold + `.j-def` en `--texte-doux`), `.j-conséquence` (icône check
  `--sûr` ou croix `--mine` selon le résultat).
- **Benchmarks** (A6) : hero chiffré « **45,0 %** » (`--fs-46`+, mono, `--accent`)
  + libellé « win-rate expert du solveur classic (30×16, 99 mines, n=20) — au
  niveau du SOTA publié (PAFG 45,6 %), et pourtant 11 défaites sur 20 » ; 3 cartes
  de difficulté (beginner/intermediate/expert) avec barres horizontales CSS/SVG
  par solveur (classic en `--accent`, autres en gris) et % lisible à droite ;
  section « Les stratégies comparées » en carte. Les 3 tableaux bruts disparaissent.
- **États vides guidés** (A7) : carte centrée, icône SVG, message, CTA primaire
  (« Charger la démo seed 42 »).
- **Icônes (A8, W19)** : sprite `<svg style="display:none">` de `<symbol>` dans
  `index.html` (bombe, drapeau, play, pause, skip-avant/arrière, chevrons,
  cible, check, croix, info, plein écran — ~10 icônes, `viewBox="0 0 24 24"`,
  `stroke="currentColor"`), référencées par `<svg><use href="#i-play"/></svg>`.
  Fallback unicode (⏮◀▶⏭) acceptable.

### 3.3 Heatmap honnête (A5)

- `heatColor(p)` ne renvoie plus un hsl continu clampé à 0.5, mais **3 crans
  discrets** : `p ≤ 0.10` → `var(--h-low)`, `≤ 0.35` → `var(--h-mid)`, sinon
  `var(--h-high)`. Le clamp à 50 % disparaît : 50 %, 80 %, 100 % sont
  indistinguables en couleur mais **lisibles en %** (toujours affiché) et
  **texturés** (hachures `repeating-linear-gradient(45deg, …)` sur le cran haut).
- **Variante daltonien** : `body.daltonien` remappe `--h-low/mid/high` vers
  bleu → violet → jaune (`#7aa2f7 → #bb9af7 → #e0af68`, déjà les valeurs
  daltonien-safe de la variante A) à la place de vert → rouge ; toggle dans les
  options replay. La texture garantit la lisibilité même en niveaux de gris.
- **Impact tests** : `tests/test_frontend.py::test_heatmap_echelle_de_couleur`
  (assertions hsl(120)/hsl(0) + clamp) et `test_heatmap_texte` sont à réécrire
  pour les 3 crans ; `test_aucune_ressource_distante` (W19) continue de passer
  (SVG inline autorisé, aucun `src="http`).

---

## 4. Plan d'application dans `web/` (fichier → changement), priorisé

> Aucun de ces changements n'a été appliqué ici (mission : proposition uniquement).

### P0 — fondations (cohérence visuelle immédiate)
1. `web/style.css` — `:root` : ajouter tous les tokens de §3.1 (sémantiques,
   `--fs-*`, `--sp-*`, `--r-*`, `--ombre-*`, `--font-mono`, `--h-*`) et remplacer
   les 18 hex en dur par ces tokens partout dans la feuille. (A2, A3)
2. `web/style.css` — boutons : remplacer le `button` générique par
   `.btn-primaire/.btn-secondaire/.btn-fantôme/.btn-danger-fantôme` + états
   hover/focus-visible/disabled. (A4)
3. `web/index.html` + `web/style.css` — header : logo SVG inline + wordmark
   hiérarchisé, nav en pilules, « Mode démo » fantôme avec icône ; sticky. (A1)
4. `web/index.html` — sprite SVG d'icônes (`<symbol>`) + hero de l'onglet Replay
   (accroche « Un solveur explicable, coup par coup », 3 CTA). (A8 + narration U3)
5. `web/app.js` — `heatColor`/`heatText` → 3 crans + % toujours lisible +
   texture cran haut ; `appliquerAnalyse` pose les classes `.h-low/.h-mid/.h-high`.
   Mettre à jour `tests/test_frontend.py` (2 tests heatmap). (A5)
6. `web/app.js` + `web/index.html` — Benchmarks : `benchmarkSection` → hero
   « 45,0 % » + cartes de difficulté + barres stylées (remplace table+SVG brut).
   (A6) — preview : draft `76b56de4…`.

### P1 — composants et lisibilité
7. `web/style.css` — grille en tuiles (conteneur carte ombre-2 `--r-4` gap 3px,
   cases `--r-2` avec relief inset sur cachées). (A9)
8. `web/style.css` + `web/app.js` — justification en carte à 3 lignes iconées
   (cible / badge `Rxx` mono / check-croix), `body.mode-demo` inchangé
   (`--echelle: 1.6`). (A10)
9. `web/index.html` — icônes SVG dans les boutons de transport replay
   (remplacer ⏮◀▶⏭) ; CTA et contrôles reçoivent les classes P0-2.
10. `web/index.html` + `web/app.js` — états vides guidés (carte + icône + CTA)
    pour la liste des parties vide et le chargement benchmarks. (A7)
11. `web/index.html` + `web/style.css` — onglets Live/Duel : mêmes cartes
    (contrôles, panneaux, bandeaux Perdu/Gagné restylés). Preview : `893291c5…`.
12. `web/style.css` — sidebar « Parties loggées » en cartes, métadonnées mono,
    sélection = bordure accent + halo. (variante A)

### P2 — polish et accessibilité
13. `web/style.css` — fond « nuit » : étoiles `radial-gradient` + halo hero ;
    transitions 150 ms sur cases/boutons (déjà `prefers-reduced-motion` OK).
14. `web/style.css` + `web/index.html` — toggle « mode daltonien » dans les
    options replay (`body.daltonien` remappe `--h-*`).
15. `web/app.js` + `web/style.css` — micro-interactions (U4) : cascade de
    révélation, compteur animé, barres de benchmark qui se remplissent.
16. Responsive : hero qui stack, grille expert 30×16 en scroll horizontal
    (déjà en place via `overflow-x: auto`), nav qui wrap.
17. Footer restylé (liens, note « 100 % local » avec icône).

### Garde-fous tests (à garder verts)
- `tests/test_frontend.py` : `test_aucune_ressource_distante` (W19 — inchangé,
  SVG inline OK), `test_heatmap_*` (à réécrire, cf. P0-5), `test_benchmark_table`/
  `test_benchmarks_sections_*` (à adapter si `benchmarkSection` change, P0-6),
  `test_grille_complete`/`test_etats_distincts` (classes `.case` stables).
- `tests/test_export.py` : rejouer `python3 scripts/export_site.py` (le hero et
  le sprite SVG doivent être copiés tels quels dans `site/`).
- `tests/test_csp.py` : non concerné (CSP solver), mais la heatmap 3 crans ne
  change pas la sémantique CSP affichée (frontière/déductions).

---

## 5. Maquettes clés (descriptions des drafts canvas)

- **Variante A** (`23e500f7…`) : header logo+wordmark, nav pilules ; hero
  « Un solveur explicable, coup par coup » + 3 CTA (primaire/secondaire/fantôme) ;
  aside en cartes mono ; justification en carte iconée au-dessus d'une grille 9×9
  en tuiles relief ; contrôles avec `btn-primary` (lecture auto), `btn-secondary`
  (⏮◀▶⏭), `btn-danger-ghost` (coup fatal) ; heatmap à 3 crans
  `--h-low #7aa2f7 / --h-mid #bb9af7 / --h-high #e0af68` + hachures + %.
- **Variante B** (`84eefe53…`) : version « console » — wordmark mono « $ démineur —
  labo local », fenêtres à barre de titre, log de justification préfixé
  `[action]/[R05]/[ok]`, compteur `move 008/022`.
- **Variante C** (`bdf5825c…`) : onglets « 1 · Replay … 4 · Duel », hero narratif
  centré avec sur-accroche « DÉCIDER SOUS INCERTITUDE », bandeau des 4 actes,
  état vide guidé « Charger la démo seed 42 ».
- **Benchmarks** (`76b56de4…`) : hero « 45,0 % » + sous-ligne SOTA/PAFG 45,6 % et
  11 défaites sur 20 ; 3 cartes de difficulté à barres (classic accent vs gris).
- **Design system** (`5bb9c0fb…`) : planche tokens complète (palette hex, échelle
  12/15/19/24/30/37/46, espacements 4-64, rayons 4-12, ombres, boutons × 4 états,
  grille × tous états, heatmap 3 crans + variante daltonien, état vide).
- **Live & Duel** (`893291c5…`) : contrôles en carte, deux grilles côte à côte,
  bandeaux Perdu/Gagné.

## 6. Questions ouvertes
1. Variante retenue : **A « Nuit & hero + tuiles », retenue et implémentée**
   (commits ba4249b + 5e2a8e4, 2026-12-10). Question close.
2. Le toggle « mode daltonien » : option replay seule, ou aussi `prefers-color-scheme`/
   setting global ? Proposition : option explicite + respect de
   `prefers-contrast: more` pour le focus.
3. Le hero Replay remplace-t-il la ligne d'aide « Choisissez une partie… » ou
   coexiste-t-il au-dessus ? (La variante A le remplace ; l'auto-sélection de la
   première partie est conservée côté JS.)
4. Pastille gagné/perdu dans la liste des parties : nécessite le `state` dans
   `/api/games` (ou lecture du JSON partie au clic) — à confirmer côté serveur.
