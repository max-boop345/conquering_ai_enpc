# Étude 1 — 500 parties par niveau (solveur classic)

Seeds `0..499` pour chaque niveau, solveur `classic` (issue #5).
Seul le solveur `classic` est mesuré : le triple run des trois
solveurs sur expert dépasse le budget de calcul (cf. cahier des
charges de l'issue) ; `random` et `rule` sont déjà couverts par
`docs/benchmarks.md`. Un éventuel abandon compte comme non-gagné.

| niveau | grille | mines | parties | victoires | défaites | abandons | win-rate | coups moyens |
|---------|---------|--------|---------|-----------|----------|----------|----------|--------------|
| beginner | 9x9 | 10 | 500 | 477 | 23 | 0 | 95.4% | 21.6 |
| intermediate | 16x16 | 40 | 500 | 439 | 61 | 0 | 87.8% | 95.0 |
| expert | 30x16 | 99 | 500 | 224 | 276 | 0 | 44.8% | 237.0 |

Durées mesurées : beginner 9.7 s — intermediate 668.8 s — expert 4051.2 s (total 78.8 min).
