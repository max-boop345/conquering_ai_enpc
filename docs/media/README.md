# Plan B — média de secours « coup fatal 50/50 »

Backup vidéo prévu par `docs/presentation_orale.md` (§6, secours n° 3) si la
démo live tombe en panne : ~20 s montrant les derniers coups de la partie
archivée `games/game-1796904760989-30x16.jsonl`
(classic · expert · 30×16 · 99 mines · seed 6 · 331 coups), perdue au coup
**#330** sur un guess **p = 0,500**.

## Contenu

| Fichier | Rôle |
|---|---|
| `coup-fatal.svg` | La séquence complète en SVG animé (SMIL, 20 s en boucle) — lisible dans n'importe quel navigateur, sans ffmpeg ni serveur. |
| `frames/frame_001.png` … `frame_015.png` | Une image par coup (#316 → #330, vue *après* chaque coup, heatmap affichée), entrée pour ffmpeg le jour J. La dernière frame porte la légende « coup #330 — p = 0,500 » et les mines visibles. |
| `generer_coup_fatal.py` | Script de génération (stdlib + Pillow pour les PNG ; le SVG seul ne dépend que de la stdlib et du paquet `demineur`). |

Ce que montrent les 20 s : les 15 derniers coups du solveur (des drapeaux
R02 en fin de partie), la heatmap des probabilités avec **deux cases à 50 %**
en rouge — (27,0) et (27,1) —, puis le coup fatal #330 : révélation de
(27,1), explosion, les 99 mines s'affichent, justification
`#330 reveal (27,1) — R07: guess p=0.500 → (27, 1) [ok]`.

Le rendu est calqué sur le site : palette de `web/style.css`, heatmap W08
(`hsl(120·(1−p/0,5), 75 %, 45 %)`, pourcentage dans la case), drapeaux,
mines « B » exposées uniquement au dernier coup, compteur
« coup N / 331 » et panneau de justification au format de `web/app.js`.

## Régénérer

Depuis la racine du dépôt :

```sh
python3 docs/media/generer_coup_fatal.py
```

Options : `--jsonl`, `--sortie`, `--nb-coups` (défaut 15), `--duree`
(défaut 20 s), `--sans-png` (SVG seul, sans Pillow). Le script relit
l'artefact, recalcule la heatmap avec `demineur.solvers.classic.analyze`
(sur la vue *avant* chaque coup, comme l'API `/analysis` du site) et
réécrit frames + SVG.

## Monter le mp4 le jour J (ffmpeg absent de ce poste)

Générer la vidéo depuis les frames (20 s : 15 × 1,33 s, fondu entrée/sortie) :

```sh
cd docs/media
ffmpeg -y -framerate 0.75 -start_number 1 -i frames/frame_%03d.png \
  -vf "fps=30,format=yuv420p,fade=t=in:st=0:d=0.5,fade=t=out:st=18.50:d=1.5" \
  -c:v libx264 -crf 18 -movflags +faststart coup-fatal.mp4
```

La légende « coup #330 — p = 0,500 » est déjà incrustée dans
`frame_015.png` — rien d'autre à faire. Alternative sans ffmpeg : ouvrir
`coup-fatal.svg` dans un navigateur (plein écran `Cmd+Ctrl+F`, boucle
automatique toutes les 20 s), ou lire les PNG dans Keynote/PowerPoint
(1,3 s par image, transitions désactivées).

## Utilisation en plan B

Ordre de secours du §6 : 1) relancer `demineur serve`, 2) site statique
exporté, 3) **ce média**. En pratique :

1. Ouvrir à l'avance `coup-fatal.svg` dans un onglet du navigateur (ou le
   `coup-fatal.mp4` généré le matin même) — en arrière-plan, pas en onglet
   actif.
2. En cas de panne : basculer dessus en plein écran et laisser boucler
   pendant le passage « deux cases à 50 %, aucune information pour trancher »
   du script (§1, minute 1:30–3:30) ; la boucle relance le moment du coup
   fatal toutes les 20 s.
3. Dernier recours (§6, point 4) : `frames/frame_015.png` sert de capture
   fixe du coup fatal (slide 10).

## Vérifications effectuées (10/12/2025)

- `PYTHONPATH=src python3 -m unittest discover -s tests` : 292 tests, OK.
- `python3 scripts/export_site.py` : export OK (13 parties, 3 benchmarks) ;
  `docs/` n'est pas exporté, `site/` ne référence pas `docs/media`.
- `coup-fatal.svg` vérifiée sous Chromium : fenêtres SMIL cumulatives
  correctes à t = 0,1 s / 6,9 s / 19,5 s ; rendu identique aux PNG.
