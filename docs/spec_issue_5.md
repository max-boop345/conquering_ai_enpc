# Cahier des charges — Issue GitHub #5 « Pour statistique - benchmark »

Issue : https://github.com/max-boop345/conquering_ai_enpc/issues/5 (JorisSTG, 2026-12-10).
Date du CDC : 2026-12-10.

## 1. Demande de l'issue (résumé fidèle)

**Étude 1** — 500 parties par niveau classique, pour connaître le pourcentage de
victoire/défaite du programme à chaque niveau :
- débutant 9×9, 10 mines ; intermédiaire 16×16, 40 mines ; expert 16×30, 99 mines.

**Étude 2** — balayage de la densité de mines : pour chaque grille (9×9, 16×16, 16×30),
pour n = 1 jusqu'à la taille de la grille (w*h) mines, calculer le % de victoire sur
100 parties, et produire le tableau des points (n/(w*h) ; win%) afin de comparer les
3 grilles sur un même graphique (x = part relative de mines de 0 à 100 %, y = % de
victoire de 0 à 100 %).

## 2. Contrainte de faisabilité (mesurée le 2026-12-10)

Temps moyen d'une partie `classic` (run_benchmark, 10 seeds) :
- beginner : ~27 ms → 500 parties ≈ 15 s ; 81 valeurs de n × 100 parties ≈ 4 min.
- intermediate : ~0,96 s → 500 parties ≈ 8 min ; 256 × 100 ≈ 7 h.
- expert : ~9,7 s → 500 parties ≈ 80 min ; 480 × 100 ≈ 130 h.

**Le sweep complet à 100 parties/point est infaisable en l'état** (plusieurs jours).
Le CDC autorise donc un compromis documenté : paramètres `--games` (défaut 100, comme
demandé) et `--stride` (échantillonnage des valeurs de n, défaut 1 = toutes), avec
pour objectif de livrer les courbes complètes des 3 grilles en un temps total
raisonnable (cible ≤ ~2 h de calcul, ajustable). Le choix retenu doit être documenté
avec le temps de calcul mesuré.

## 3. Livrables

1. **Extension de la CLI** (stdlib uniquement, style existant, ruff) : nouvelle
   sous-commande `demineur stats` (ou options de `benchmark` au choix, mais une entrée
   dédiée est préférée) avec au moins :
   - `--study1` : 500 parties par niveau classique (seeds 0..499), solveur `classic`
     (les 3 solveurs si le coût le permet, sinon classic seul + note), sauvegarde JSON
     + tableau markdown ;
   - `--study2` : sweep des densités pour les 3 grilles, `--games N` (défaut 100),
     `--stride K` (défaut 1), seeds 0..N-1, solveur `classic` ; produit pour chaque
     grille la liste des points (densité relative n/(w*h), win%) ;
   - sortie : CSV `docs/stats_sweep.csv` (colonnes : grille, w, h, n, densité, games,
     wins, win_rate) et tableau markdown `docs/stats_sweep.md` ; artefacts JSON
     **nommés hors du pattern `games/benchmarks*.json`** (ex. `games/stats-*.json`)
     pour ne pas casser l'agrégation `/api/benchmarks` du serveur (W10) ;
   - graphique : `docs/stats_sweep.svg` généré à la main (stdlib, pas de matplotlib),
     3 courbes superposées (x = densité 0-100 %, y = win-rate 0-100 %), légende, axes
     titrés en français ;
   - `docs/stats_500.md` : tableaux win/loss des 3 niveaux sur 500 parties.
2. **Tests** dans `tests/` : déterminisme (mêmes seeds → mêmes résultats), bornes du
   sweep (n=1 et n=w*h), format CSV/JSON, --stride. Tests rapides (petites grilles).
3. **Doc** : README (section utilisation) + aide CLI à jour.

## 4. Contraintes

- stdlib Python uniquement ; déterminisme strict (seeds fixes) ; pas de ressource
  externe ; commentaires et messages en français ; style ruff (vérifier avec ruff).
- Ne pas modifier le schéma `games/benchmarks*.json` consommé par le serveur web.
- Ne pas casser les tests existants : `PYTHONPATH=src python3 -m unittest discover -s tests`
  doit rester vert, ainsi que `python3 scripts/export_site.py`.
- Ne pas toucher à `web/` (un autre chantier UI est en cours en parallèle).

## 5. Critères d'acceptation

1. `demineur stats --study1` produit `docs/stats_500.md` + JSON avec 500 seeds/niveau,
   win-rate par niveau affiché en CLI.
2. `demineur stats --study2` produit `docs/stats_sweep.csv`, `docs/stats_sweep.md`,
   `docs/stats_sweep.svg` avec les 3 courbes comparables (même axe x en densité
   relative), et le compromis games/stride documenté avec temps de calcul mesuré.
3. Tests verts (suite complète + nouveaux tests).
4. Les commandes exactes et les résultats obtenus sont documentés dans le rapport de
   retour (pour fermer l'issue).
