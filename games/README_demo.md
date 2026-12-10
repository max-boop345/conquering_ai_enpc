# Parties de démo (présentation orale)

Trois parties générées le 10 déc. par `demineur solve --method classic --save games`,
reproductibles exactement : le moteur est déterministe par seed (mêmes graines →
mêmes parties). Format B10 : entête `game_header` + événements + `result`.

## Les trois fichiers

| Fichier | Seed | Difficulté | Résultat | Coups | Rôle dans la démo |
|---|---|---|---|---|---|
| `game-1796904760989-30x16.jsonl` | 6 | expert (30×16, 99 mines) | **perdu** | 331 | défaite sur un vrai 50/50 inévitable |
| `game-1796904767452-30x16.jsonl` | 5 | expert (30×16, 99 mines) | **gagné** | 328 | victoire complète, cascade max = 66 cases |
| `game-1796904767616-9x9.jsonl` | 5 | beginner (9×9, 10 mines) | **gagné** | 19 | partie courte pour le duel rapide |

## Détails

### Défaite expert — `game-1796904760989-30x16.jsonl` (seed 6)

Le solveur classic joue 329 coups déductifs (R02-R06, le coup 0 est une ouverture guess p=0,206) puis bute sur la configuration
classique du coin : deux cases candidates restantes, chacune avec exactement
50 % de chances d'abriter la mine d'après le comptage combinatoire exact (R07).
Le coup fatal (#330) est `reveal(27, 1)`, justification
« R07: guess p=0.500 » : la probabilité minimale atteignable était 0.5,
aucune déduction R02–R06 ne permettait de trancher. Vérifié par
`demineur solve --seed 6 --difficulty expert --method classic --explain`
(dernier coup : `#330 reveal(27,1) — R07: guess p=0.500 → (27, 1)`).

### Victoire expert avec cascade — `game-1796904767452-30x16.jsonl` (seed 5)

Partie expert gagnée en 328 coups ; plus grosse cascade : 66 cases révélées
d'un seul coup (flood fill A08), idéale pour montrer l'effet boule de neige
au replay (W06) et la heatmap de probabilités (W08).

### Partie beginner rapide — `game-1796904767616-9x9.jsonl` (seed 5)

9×9, 10 mines, gagnée en 19 coups : le format idéal pour le duel humain vs
solveur (`demineur duel --seed 5 --difficulty beginner`) quand le temps de
présentation est compté.

## Reproduire

```bash
PYTHONPATH=src python3 -m demineur.cli solve --seed 6 --difficulty expert --method classic --save games
PYTHONPATH=src python3 -m demineur.cli solve --seed 5 --difficulty expert --method classic --save games
PYTHONPATH=src python3 -m demineur.cli solve --seed 5 --difficulty beginner --method classic --save games
```
