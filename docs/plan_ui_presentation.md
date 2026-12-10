# Plan — Refonte UI du site + présentation « TED » pour 200 L3 et doctorants

Date : 2026-12-10. Auteur : session Vibe (orchestration), relu par sous-agents (voir §4).

## 0. Contexte

Le projet « conquering AI » (ENPC) fournit un démineur local avec solveur déterministe
explicable, une CLI, et un site de visualisation (`web/`, 4 onglets : Replay, Benchmarks,
Live, Duel) servi en local (`demineur serve`, 127.0.0.1) et exporté statiquement sur
Netlify (`scripts/export_site.py` → `site/`). Deux livrables sont demandés :

1. **Améliorer le site d'un point de vue UI** (design, narration, utilisabilité).
2. **Préparer une présentation orale** compréhensible par des L3, avec une orientation
   philosophique/sociétale « façon TED » — 200 L3 et quelques doctorants doivent trouver
   ça intéressant **et** apprendre quelque chose.

### Contraintes immuables (à respecter dans toute la refonte)

- W19 : aucune ressource distante dans `web/` (pas de CDN, pas de Google Fonts) — tout
  doit rester inline/local pour l'export Netlify.
- INV1 : le solveur JS ne reçoit jamais le plateau réel ; les mines ne sont exposées
  qu'en fin de partie.
- Le mode statique (Netlify) doit continuer à fonctionner : Live/Duel tournent en
  navigateur via `engine.js`/`solver.js`/`interactif.js`.
- Serveur toujours bind 127.0.0.1 ; pas d'authentification.
- Tests web existants (`tests/`, dont export) doivent rester verts.

---

## 1. Partie UI — refonte du site

### Phase U1 — Audit (1 session)
- Lire `web/index.html`, `style.css`, `app.js`, `interactif.js` ; lister les points de
  friction réels : hiérarchie visuelle, lisibilité de la justification, états vides,
  responsive (la grille expert 30×16 sur mobile), contraste WCAG, focus clavier.
- Vérifier les 4 onglets avec le vrai serveur (`demineur serve`) et en mode statique.
- Livrable : liste priorisée de problèmes annotés (P0/P1/P2).

### Phase U2 — Design system (avec le skill `superdesign`)
- Mood : « champ de mines la nuit » — thème sombre, une seule famille de typo système,
  sémantique couleur déjà en place (vert→rouge heatmap, pastilles sûr/mine/frontière)
  à formaliser en **design tokens CSS** (variables `--…`) dans `style.css`.
- Composants : grille, cellule (états + transitions), panneau de justification,
  contrôles de replay, cartes de benchmarks.
- Livrable : maquettes sur canvas superdesign (3 variantes) + tokens retenus.

### Phase U3 — Narration UX (le site raconte une histoire)
- Transformer les onglets en **4 actes** : Replay = le récit d'une partie ; Benchmarks =
  la montée en puissance ; Live = la démonstration ; Duel = le face-à-face.
- Hero d'accueil avec accroche + « commencer la visite », états vides guidés,
  divulgation progressive (options heatmap/CSP cachées derrière un « mode expert »).
- Livrable : `index.html`/`app.js` restructurés, navigation clavier complète.

### Phase U4 — Micro-interactions et démo vivante
- Animations : cascade de révélation, explosion de mine, transition heatmap,
  compteurs animés, courbe de win-rate qui se dessine (benchmarks).
- **Mode présentation** : vue plein écran pilotée au clavier, seeds pré-choisis pour
  le drama (une cascade spectaculaire, un 50/50 inévitable, une défaite du solveur
  « parfait »), notes du présentateur cachées.
- Livrable : `web/presentation.js` + raccourcis clavier, testé sur les parties de démo
  de `games/`.

### Phase U5 — Accessibilité, perf, régression
- Contraste AA, focus visible, `prefers-reduced-motion`, tailles de grille adaptatives.
- Audit « aucune requête externe » (test W19) + export Netlify rejoué
  (`python3 scripts/export_site.py`, tests `tests/`).
- Livrable : tests verts, site déployable, capture d'écran avant/après.

---

## 2. Partie présentation — « façon TED » pour 200 L3 + doctorants

### Angle philosophique retenu
Le démineur comme **métaphore de la décision sous incertitude** :
- Le solveur « parfait » perd pourtant des parties (50/50 inévitables) → *raisonner
  juste ne garantit pas de gagner* ; l'échec n'est pas une erreur.
- Minesweeper est NP-complet (Kaye, 2000) → *il existe des jeux où aucune intelligence,
  humaine ou artificielle, ne peut tout déduire*.
- Trois solveurs = trois épistémologies : le hasard (random), la déduction locale
  (rule), la raison probabiliste (classic) → réflexion sur ce que « savoir » veut dire.
- Ouverture sociétale (société du risque, Ulrich Beck) : assurance, voiture autonome,
  médecine, finance — partout où l'on doit agir sans certitude, comme au démineur.

### Structure cible (10 min + questions, slides + démo live du site)
Format : **10 minutes**, slides comme support visuel, le site en démo live pour les
moments forts (pas de slides préparées à la place du site).
1. **Hook (1 min)** : slide avec une grille et le chiffre du win-rate expert du solveur
   classic — « la machine « parfaite » perd pourtant X % des parties. Pourquoi ? »
2. **Acte 1 (2 min)** : slide + démo Replay coup par coup — lire la justification du
   solveur à voix haute.
3. **Acte 2 (3 min)** : slide courbes de win-rate des 3 solveurs (Benchmarks) — que
   mesure vraiment un win-rate ? Les trois solveurs = trois façons de « savoir ».
4. **Acte 3 (1 min)** : slide NP-complétude (Kaye 2000) + transition de phase + nos
   chiffres (45,0 % expert, IC 95 %) + ouverture société du risque (assurance, voiture
   autonome, médecine).
5. **Conclusion (1 min)** : slide des 3 takeaways + expérience à refaire chez soi
   (jouer expert, noter ses propres 50/50).

> Décision actée (relecture 2026-12-10) : le duel salle contre solveur et le quiz
> final sont **supprimés** du script pour tenir 10 min avec marge — un seul vote en
> direct (le pari de Kahneman) + répétition du takeaway par la salle. Le script fait
> autorité : `docs/presentation_orale.md`.

### Décisions actées (2026-12-10, après recherche amont — voir `docs/recherche_presentation.md`)
- Hook retenu : **B** (« le meilleur solveur perd 55 % des parties en expert, et c'est
  une bonne nouvelle »), avec **C** (50/50 en direct) en démo live. **H** (mammographie
  7/77) en réserve au milieu du talk.
- Chiffre clé : notre solveur `classic` = **45,0 % en expert (n=20)**, statistiquement
  au niveau du SOTA publié PAFG 45,6 % — et **aucun plafond théorique prouvé**.
- Meilleur argument scientifique : la **transition de phase** (Dempsey & Guinn 2021) —
  le niveau expert (densité 20,6 %) est placé dans la fenêtre 0,2–0,3 où l'inférence
  s'effondre. Kaye 2000 (NP-complet) en respaldo.
- Takeaway : win-rate mesure la difficulté du monde, pas la qualité de la pensée
  (biais de résultat, Baron & Hershey 1988 ; les défaites expert sont des clics sans
  information ; chez le solveur neuronal de Sajjad, interdire de deviner divise le
  win-rate expert par ~3, 21,5 % → ~7 %).
- Une seule idée majeure (through-line, consigne Anderson) : **décider sous incertitude**.

### Mécaniques d'engagement pour 200 personnes
- 1 vote en direct (pari de Kahneman, main levée) + répétition du takeaway par la salle.
- Une question rhétorique toutes les 2 minutes.
- Le site lui-même comme support de démo live + slides minimales (`docs/slides.html`).
- Vérification des acquis : les 3 takeaways martelés + Q&A anticipées dans le script.

### Livrables présentation
- `docs/presentation_orale.md` : script détaillé minute par minute (10 min), slides
  (fichier de slides exportable, ex. HTML/reveal-like local ou PDF), seeds choisies,
  questions du public anticipées, les 3 takeaways.
- Onglet/« mode présentation » du site (§1-U4) comme support technique pour la démo live.

---

## 3. Recherche amont (à lancer en parallèle)
- Références scientifiques solides : Kaye 2000 (NP-complétude), probabilités exactes
  du démineur, travaux sur win-rate optimal ; sources TED-talk (structure hook→actes→
  takeaway, techniques de scène) ; métaphore « société du risque » (Beck) et décision
  sous incertitude (pari de Pascal, Kahneman) — vérifier chaque source avant usage.
- Benchmark des sites de visualisation éducatifs (ex. visualgo.net) pour l'UI.

---

## 4. Dispatch sous-agents (qui fait quoi)

| Tâche | Sous-agent / skill | Pourquoi |
|---|---|---|
| Audit UI + extraction des points de friction | `generaliste-deepseek-flash` (nouveau, deepseek-v4.1-flash) | Rapide, économique, volume de lecture |
| Génération de variantes CSS/HTML, boilerplate | `generaliste-deepseek-flash` ou `generaliste-flash` | Tâches mécaniques |
| Maquettes UI (3 variantes, design system) | skill `superdesign` | Canvas de design dédié |
| Recherche approfondie (NP-complétude, TED, philo du risque) | `researcher` (déjà sur deepseek-flash) + skill `deep-research` | Synthèse sourcée |
| Recherche web rapide / benchmarks externes | `generaliste-deepseek-flash` | Web search rapide |
| Architecture de la narration orale, cohérence pédagogique | `generaliste-large-high` / `analyste-large-high` | Raisonnement long |
| Review critique du plan et du script final | `reviewer-deep`, `spec-reviewer` | Preuves et cohérence |
| Implémentation web (U3–U5) | `implementer` / `implementer-deep` | Code multi-fichiers |
| Revue de code web + tests | `code-reviewer`, `code-quality-reviewer` | Qualité |
| Orchestration globale | `orchestrator` | Fan-out parallèle |

Note : `generaliste-deepseek-flash` a été créé pour ce plan (profil
`~/.vibe/agents/generaliste-deepseek-flash.toml`, alias `deepseek-flash` déjà présent
dans la config ; backup `config.toml.bak_before_deepseek_generaliste`). La session en
cours peut nécessiter un `/reload` pour le rendre spawable.

---

## 5. Ordre d'exécution proposé

1. Lancer en parallèle : audit UI (U1) + recherche amont (§3).
2. Design system + maquettes (U2, superdesign).
3. Rédaction du script oral (section 2) pendant l'implémentation UI (U3–U4).
4. Mode présentation + polish (U4–U5), tests et export Netlify.
5. Review croisée (reviewer-deep sur le script, code-reviewer sur le web).
6. Répétition générale avec le mode présentation, ajustements de timing.

## 6. Critères de succès

- Site : audit P0 résolu, aucune ressource externe, tests verts, export Netlify OK,
  utilisable au clavier et sur écran de projecteur.
- Présentation : un doctorant et un L3 « cobaye » comprennent sans aide ; 3 takeaways
  clairs ; au moins 2 moments d'interaction avec la salle ; durée tenue ≤ 10 min avec
  slides comme support.
