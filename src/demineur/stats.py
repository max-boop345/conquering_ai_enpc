"""Études statistiques (issue GitHub #5 « Pour statistique - benchmark »).

Deux études déterministes, stdlib uniquement, solveur ``classic`` :
- étude 1 : N parties (défaut 500) par niveau classique, win/loss par niveau ;
- étude 2 : balayage de la densité de mines pour les grilles 9x9, 16x16 et
  30x16 — n de 1 à w*h (bornes toujours incluses), point = (densité relative
  n/(w*h) en % ; taux de victoire en %).

Artefacts produits :
- étude 1 : ``docs/stats_500.md`` + ``games/stats-study1.json`` ;
- étude 2 : ``docs/stats_sweep.csv`` + ``docs/stats_sweep.md`` +
  ``docs/stats_sweep.svg`` + ``games/stats-study2.json``.

Les artefacts JSON sont volontairement nommés hors du pattern
``games/benchmarks*.json`` : ils ne doivent pas être agrégés par
``/api/benchmarks`` (W10) ni par ``scripts/export_site.py``.

Déterminisme : mêmes seeds -> mêmes compteurs (moteur et solveur seedés). Les
durées mesurées sont des métadonnées non reproductibles, documentées avec le
compromis de calcul comme l'exige le cahier des charges de l'issue.
"""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable

from demineur.game import Game
from demineur.presets import Preset, get_preset, list_presets
from demineur.runner import GameRunner
from demineur.solvers.classic import ClassicSolver

# Niveaux classiques de l'étude 1, ordre de difficulté croissante.
NIVEAUX: tuple[str, ...] = list_presets()

# Grilles du balayage de densité (étude 2), ordre canonique (issue #5).
GRILLES_BALAYAGE: tuple[tuple[str, int, int], ...] = (
    ("9x9", 9, 9),
    ("16x16", 16, 16),
    ("30x16", 30, 16),
)

# Colonnes du CSV du balayage (issue #5) — l'ordre est contractuel.
ENTÊTE_CSV = "grille,w,h,n,densité,games,wins,win_rate"


# ------------------------------------------------------------------
# Calcul des études
# ------------------------------------------------------------------

def jouer_partie(width: int, height: int, mines: int, seed: int) -> tuple[bool, int, str]:
    """Joue une partie avec le solveur classic ; retourne (gagnée, coups, état).

    L'état vaut ``won`` | ``lost`` | ``gave_up``. Un abandon compte comme
    non-gagné : aux très hautes densités le placement des mines est impossible
    (zone sûre 3x3 du premier coup, A05), aucune partie n'est gagnable.
    """
    jeu = Game(width, height, mines, seed=seed)
    résultat = GameRunner(jeu).run(ClassicSolver())
    if résultat.won:
        état = "won"
    elif résultat.state.value == "lost":
        état = "lost"
    else:
        état = "gave_up"
    return résultat.won, résultat.moves, état


def étude1(
    nb_seeds: int,
    niveaux: tuple[Preset, ...] | None = None,
    progression: Callable[[str], None] | None = None,
) -> list[dict]:
    """Étude 1 : ``nb_seeds`` parties par niveau (seeds 0..nb_seeds-1).

    Retourne une ligne par niveau : compteurs victoires/défaites/abandons,
    coups moyens, win-rate et durée mesurée.
    """
    if nb_seeds <= 0:
        raise ValueError("le nombre de seeds doit être strictement positif")
    if niveaux is None:
        niveaux = tuple(get_preset(nom) for nom in NIVEAUX)
    lignes: list[dict] = []
    for preset in niveaux:
        t0 = time.perf_counter()
        victoires = défaites = abandons = 0
        coups_total = 0
        # granularité de progression : ~10 lignes par niveau en console
        pas = max(1, nb_seeds // 10)
        for seed in range(nb_seeds):
            gagnée, coups, état = jouer_partie(
                preset.width, preset.height, preset.mines, seed
            )
            coups_total += coups
            if état == "won":
                victoires += 1
            elif état == "lost":
                défaites += 1
            else:
                abandons += 1
            if progression and (seed + 1) % pas == 0:
                progression(
                    f"{preset.name} : {seed + 1}/{nb_seeds} parties — "
                    f"{time.perf_counter() - t0:.0f} s écoulées"
                )
        lignes.append({
            "level": preset.name,
            "width": preset.width,
            "height": preset.height,
            "mines": preset.mines,
            "seeds": nb_seeds,
            "wins": victoires,
            "losses": défaites,
            "gave_ups": abandons,
            "avg_moves": coups_total / nb_seeds,
            "win_rate": victoires / nb_seeds,
            "duration_s": time.perf_counter() - t0,
        })
    return lignes


def valeurs_n(width: int, height: int, stride: int) -> list[int]:
    """Valeurs de n balayées : 1, 1+stride, ... et toujours w*h.

    Les deux bornes de l'issue #5 (n=1 et n=w*h) sont incluses même quand le
    pas ne divise pas w*h.
    """
    if stride <= 0:
        raise ValueError("stride doit être strictement positif")
    total = width * height
    valeurs = list(range(1, total + 1, stride))
    if valeurs[-1] != total:
        valeurs.append(total)
    return valeurs


def balayage_grille(
    nom: str,
    width: int,
    height: int,
    games: int,
    stride: int,
    progression: Callable[[str], None] | None = None,
) -> dict:
    """Balayage d'une grille : un point (n -> win-rate) par valeur de n.

    Chaque point joue ``games`` parties (seeds 0..games-1) avec le solveur
    classic. ``densité`` et ``win_rate`` sont exprimés en % (0-100).
    """
    if games <= 0:
        raise ValueError("games doit être strictement positif")
    t0 = time.perf_counter()
    points: list[dict] = []
    total = width * height
    for n in valeurs_n(width, height, stride):
        t_point = time.perf_counter()
        victoires = 0
        for seed in range(games):
            gagnée, _, _ = jouer_partie(width, height, n, seed)
            if gagnée:
                victoires += 1
        points.append({
            "n": n,
            "density_pct": 100.0 * n / total,
            "wins": victoires,
            "win_rate_pct": 100.0 * victoires / games,
            "duration_s": time.perf_counter() - t_point,
        })
        if progression:
            progression(
                f"  n={n:>4}  densité {100.0 * n / total:6.2f} %  "
                f"victoires {victoires}/{games}  "
                f"({points[-1]['duration_s']:.1f} s)"
            )
    return {
        "grid": nom,
        "width": width,
        "height": height,
        "games": games,
        "stride": stride,
        "points": points,
        "duration_s": time.perf_counter() - t0,
    }


def fusionne_balayages(anciennes: list[dict], nouvelles: list[dict]) -> list[dict]:
    """Fusionne des balayages par nom de grille (les nouveaux remplacent).

    Permet de lancer les grilles une par une avec des compromis de calcul
    différents tout en produisant des artefacts complets. Ordre de sortie :
    l'ordre canonique de ``GRILLES_BALAYAGE``, puis les autres par nom.
    """
    canoniques = {nom: i for i, (nom, _, _) in enumerate(GRILLES_BALAYAGE)}
    par_nom = {g["grid"]: g for g in anciennes}
    par_nom.update({g["grid"]: g for g in nouvelles})

    def clé(g: dict) -> tuple[int, str]:
        return (canoniques.get(g["grid"], len(canoniques)), g["grid"])

    return sorted(par_nom.values(), key=clé)


def parse_grilles(spécification: str) -> list[tuple[str, int, int]]:
    """Analyse « 9x9,16x16,30x16 » en (nom, largeur, hauteur).

    Accepte un sous-ensemble ou des grilles sur mesure (ex : ``5x5``) ; lève
    ``ValueError`` (message français) si le format est invalide.
    """
    grilles: list[tuple[str, int, int]] = []
    for jeton in spécification.split(","):
        jeton = jeton.strip().lower().replace("×", "x")
        if not jeton:
            continue
        if "x" not in jeton:
            raise ValueError(
                f"grille invalide: {jeton!r} (format attendu LARGEURxHAUTEUR, ex: 16x16)"
            )
        larg_s, _, haut_s = jeton.partition("x")
        try:
            width, height = int(larg_s), int(haut_s)
        except ValueError as err:
            raise ValueError(
                f"grille invalide: {jeton!r} (dimensions entières attendues)"
            ) from err
        if width <= 0 or height <= 0:
            raise ValueError(
                f"grille invalide: {jeton!r} (dimensions strictement positives)"
            )
        grilles.append((f"{width}x{height}", width, height))
    if not grilles:
        raise ValueError("aucune grille fournie")
    return grilles


# ------------------------------------------------------------------
# Écriture des artefacts
# ------------------------------------------------------------------

def _écrit(chemin: str, contenu: str) -> None:
    """Écrit un fichier texte en UTF-8 (crée les répertoires parents)."""
    os.makedirs(os.path.dirname(chemin) or ".", exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(contenu)


def écrire_json(chemin: str, données: dict) -> None:
    """Artefact JSON (indenté, UTF-8) — hors du pattern ``benchmarks*.json``."""
    _écrit(chemin, json.dumps(données, ensure_ascii=False, indent=2) + "\n")


def écrire_md_étude1(chemin: str, lignes: list[dict]) -> None:
    """Tableau markdown de l'étude 1 — ``docs/stats_500.md``."""
    nb = lignes[0]["seeds"] if lignes else 0
    out = [
        f"# Étude 1 — {nb} parties par niveau (solveur classic)",
        "",
        f"Seeds `0..{nb - 1}` pour chaque niveau, solveur `classic` (issue #5).",
        "Seul le solveur `classic` est mesuré : le triple run des trois",
        "solveurs sur expert dépasse le budget de calcul (cf. cahier des",
        "charges de l'issue) ; `random` et `rule` sont déjà couverts par",
        "`docs/benchmarks.md`. Un éventuel abandon compte comme non-gagné.",
        "",
        "| niveau | grille | mines | parties | victoires | défaites | abandons"
        " | win-rate | coups moyens |",
        "|---------|---------|--------|---------|-----------|----------|----------"
        "|----------|--------------|",
    ]
    for r in lignes:
        out.append(
            f'| {r["level"]} | {r["width"]}x{r["height"]} | {r["mines"]} | {r["seeds"]} '
            f'| {r["wins"]} | {r["losses"]} | {r["gave_ups"]} | {r["win_rate"]:.1%} '
            f'| {r["avg_moves"]:.1f} |'
        )
    if lignes:
        durées = " — ".join(f'{r["level"]} {r["duration_s"]:.1f} s' for r in lignes)
        total_min = sum(r["duration_s"] for r in lignes) / 60
        out += ["", f"Durées mesurées : {durées} (total {total_min:.1f} min).", ""]
    _écrit(chemin, "\n".join(out))


def écrire_csv_balayage(chemin: str, grilles: list[dict]) -> None:
    """CSV du balayage — ``docs/stats_sweep.csv`` (colonnes contractuelles)."""
    lignes = [ENTÊTE_CSV]
    for g in grilles:
        for p in g["points"]:
            lignes.append(
                f'{g["grid"]},{g["width"]},{g["height"]},{p["n"]},'
                f'{p["density_pct"]:.2f},{g["games"]},{p["wins"]},'
                f'{p["win_rate_pct"]:.2f}'
            )
    _écrit(chemin, "\n".join(lignes) + "\n")


def écrire_md_balayage(chemin: str, grilles: list[dict]) -> None:
    """Tableau markdown du balayage — ``docs/stats_sweep.md``.

    Documente le compromis de calcul retenu (parties/point et stride par
    grille) avec les durées mesurées, comme l'exige le cahier des charges.
    """
    out = [
        "# Étude 2 — Balayage des densités de mines (solveur classic)",
        "",
        "Pour chaque grille, n (nombre de mines) est balayé de 1 à w×h avec un",
        "pas d'échantillonnage `--stride` (bornes 1 et w×h toujours incluses) ;",
        "pour chaque n, `games` parties sont jouées (seeds 0..games-1).",
        "Chaque point est (densité relative n/(w×h) en % ; taux de victoire en %),",
        "les trois grilles sont donc comparables sur un même axe.",
        "",
        "Compromis de calcul (issue #5) : le balayage complet à 100 parties par",
        "point est infaisable en l'état (estimations du cahier des charges :",
        "~7 h pour 16x16, ~130 h pour 30x16). Paramètres retenus et durées",
        "mesurées :",
        "",
        "| grille | parties/point | stride | points | durée mesurée |",
        "|---------|---------------|--------|--------|----------------|",
    ]
    for g in grilles:
        out.append(
            f'| {g["grid"]} | {g["games"]} | {g["stride"]} | {len(g["points"])} '
            f'| {g["duration_s"]:.1f} s |'
        )
    out += [
        "",
        "Au-delà de n = w×h − 10, le placement des mines est impossible : le",
        "premier coup garantit une zone sûre 3×3 (A05), le solveur ouvre toujours",
        "en (1,1), il ne reste donc aucune case libre dès n > w×h − 10. Ces",
        "points valent 0 % de victoire (aucune partie gagnable) ; les abandons",
        "comptent comme non-gagnés.",
        "",
    ]
    for g in grilles:
        out += [
            f'## {g["grid"]} ({g["width"]}×{g["height"]}, '
            f'{g["width"] * g["height"]} cases)',
            "",
            "| n | densité (%) | parties | victoires | win-rate (%) |",
            "|---|-------------|---------|-----------|--------------|",
        ]
        for p in g["points"]:
            out.append(
                f'| {p["n"]} | {p["density_pct"]:.2f} | {g["games"]} '
                f'| {p["wins"]} | {p["win_rate_pct"]:.2f} |'
            )
        out.append("")
    out += [
        "Données brutes : `stats_sweep.csv`. Graphique : `stats_sweep.svg`",
        "(3 courbes superposées, axes en %).",
        "",
    ]
    _écrit(chemin, "\n".join(out))


# Couleurs des courbes du SVG (une par grille, réparties si grilles multiples).
_COULEURS = ("#1f77b4", "#2ca02c", "#d62728", "#9467bd", "#8c564b")


def écrire_svg_balayage(chemin: str, grilles: list[dict]) -> None:
    """Graphique SVG du balayage — ``docs/stats_sweep.svg``.

    Généré à la main (stdlib uniquement) : 3 courbes superposées, une par
    grille ; x = densité relative de mines (0-100 %), y = taux de victoire
    (0-100 %) ; légende et axes titrés en français.
    """
    largeur, hauteur = 960, 600
    gauche, haut, droite, bas = 90, 70, 740, 540
    milieu_x = (gauche + droite) / 2
    milieu_y = (haut + bas) / 2

    def px(densité: float) -> float:
        return gauche + densité / 100.0 * (droite - gauche)

    def py(win_rate: float) -> float:
        return bas - win_rate / 100.0 * (bas - haut)

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" '
        f'height="{hauteur}" viewBox="0 0 {largeur} {hauteur}" '
        'font-family="sans-serif">',
        f'<rect width="{largeur}" height="{hauteur}" fill="white"/>',
        f'<text x="{milieu_x:.0f}" y="28" text-anchor="middle" font-size="17">'
        "Taux de victoire du solveur classic selon la densité de mines</text>",
        f'<text x="{milieu_x:.0f}" y="46" text-anchor="middle" font-size="12">'
        "x : part relative de mines n/(w×h) — y : % de victoire</text>",
    ]
    # grille de fond et graduations tous les 10 %
    for v in range(0, 101, 10):
        x, y = px(v), py(v)
        svg.append(
            f'<line x1="{x:.1f}" y1="{haut}" x2="{x:.1f}" y2="{bas}" '
            'stroke="#e0e0e0" stroke-width="1"/>'
        )
        svg.append(
            f'<line x1="{gauche}" y1="{y:.1f}" x2="{droite}" y2="{y:.1f}" '
            'stroke="#e0e0e0" stroke-width="1"/>'
        )
        svg.append(
            f'<text x="{x:.1f}" y="{bas + 18:.0f}" text-anchor="middle" '
            f'font-size="11">{v}</text>'
        )
        svg.append(
            f'<text x="{gauche - 8:.0f}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-size="11">{v}</text>'
        )
    # axes et titres en français
    svg += [
        f'<line x1="{gauche}" y1="{bas}" x2="{droite}" y2="{bas}" '
        'stroke="black" stroke-width="1.5"/>',
        f'<line x1="{gauche}" y1="{haut}" x2="{gauche}" y2="{bas}" '
        'stroke="black" stroke-width="1.5"/>',
        f'<text x="{milieu_x:.0f}" y="{bas + 42:.0f}" text-anchor="middle" '
        'font-size="14">Densité de mines (%)</text>',
        f'<text x="{gauche - 42:.0f}" y="{milieu_y:.1f}" text-anchor="middle" '
        f'font-size="14" transform="rotate(-90 {gauche - 42:.0f} '
        f'{milieu_y:.1f})">Taux de victoire (%)</text>',
    ]
    # une courbe (polyligne + points) par grille
    for i, g in enumerate(grilles):
        couleur = _COULEURS[i % len(_COULEURS)]
        coordonnées = " ".join(
            f'{px(p["density_pct"]):.1f},{py(p["win_rate_pct"]):.1f}'
            for p in g["points"]
        )
        svg.append(
            f'<polyline points="{coordonnées}" fill="none" stroke="{couleur}" '
            'stroke-width="2"/>'
        )
        for p in g["points"]:
            svg.append(
                f'<circle cx="{px(p["density_pct"]):.1f}" '
                f'cy="{py(p["win_rate_pct"]):.1f}" r="2" fill="{couleur}"/>'
            )
    # légende (à droite du tracé)
    ly = haut + 6
    for i, g in enumerate(grilles):
        couleur = _COULEURS[i % len(_COULEURS)]
        étiquette = f'{g["width"]}×{g["height"]} ({g["width"] * g["height"]} cases)'
        svg.append(
            f'<line x1="{droite + 28}" y1="{ly + 4:.0f}" x2="{droite + 58}" '
            f'y2="{ly + 4:.0f}" stroke="{couleur}" stroke-width="3"/>'
        )
        svg.append(
            f'<text x="{droite + 66}" y="{ly + 8:.0f}" font-size="12">'
            f"{étiquette}</text>"
        )
        ly += 26
    svg.append("</svg>")
    _écrit(chemin, "\n".join(svg) + "\n")


def _charge_balayages(chemin: str) -> list[dict]:
    """Charge un artefact study2 existant (fusion incrémentale) ; [] si absent.

    Un fichier corrompu ou d'un autre type est ignoré silencieusement : le
    balayage repart alors des seules grilles demandées.
    """
    try:
        with open(chemin, encoding="utf-8") as f:
            données = json.load(f)
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(données, dict) or données.get("kind") != "stats-study2":
        return []
    grilles = données.get("grids")
    if not isinstance(grilles, list):
        return []
    return [
        g for g in grilles
        if isinstance(g, dict) and "grid" in g and "points" in g
    ]


# ------------------------------------------------------------------
# Lanceurs (utilisés par la CLI « demineur stats »)
# ------------------------------------------------------------------

def _racine_dépôt() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def défaut_docs_dir() -> str:
    """Répertoire des sorties docs : ``./docs`` s'il existe, sinon celui du dépôt."""
    if os.path.isdir("docs"):
        return "docs"
    return os.path.join(_racine_dépôt(), "docs")


def défaut_games_dir() -> str:
    """Répertoire des artefacts : ``./games`` s'il existe, sinon celui du dépôt."""
    if os.path.isdir("games"):
        return "games"
    return os.path.join(_racine_dépôt(), "games")


def lancer_étude1(
    nb_seeds: int,
    docs_dir: str,
    games_dir: str,
    niveaux: tuple[Preset, ...] | None = None,
) -> list[dict]:
    """Étude 1 complète : calcul, affichage CLI, artefacts md + JSON."""
    if niveaux is None:
        niveaux = tuple(get_preset(nom) for nom in NIVEAUX)
    print(
        f"étude 1 : {len(niveaux)} niveaux × {nb_seeds} parties — "
        f"solveur classic (seeds 0..{nb_seeds - 1})",
        flush=True,
    )

    def progression(message: str) -> None:
        print(message, flush=True)

    lignes = étude1(nb_seeds, niveaux=niveaux, progression=progression)
    for r in lignes:
        print(
            f'{r["level"]} ({r["width"]}x{r["height"]}, {r["mines"]} mines) : '
            f'win-rate {r["win_rate"]:.1%} ({r["wins"]}/{r["seeds"]}) — '
            f'{r["losses"]} défaites, {r["gave_ups"]} abandons — '
            f'{r["duration_s"]:.1f} s',
            flush=True,
        )
    chemin_md = os.path.join(docs_dir, "stats_500.md")
    chemin_json = os.path.join(games_dir, "stats-study1.json")
    écrire_md_étude1(chemin_md, lignes)
    écrire_json(chemin_json, {
        "version": 1,
        "kind": "stats-study1",
        "solver": "classic",
        "seeds": nb_seeds,
        "levels": lignes,
    })
    print(f"artefacts : {chemin_md} + {chemin_json}", flush=True)
    return lignes


def lancer_étude2(
    grilles: list[tuple[str, int, int]],
    games: int,
    stride: int,
    docs_dir: str,
    games_dir: str,
) -> list[dict]:
    """Étude 2 : balayage des grilles demandées, fusion avec l'existant, artefacts.

    Les grilles non recalculées sont conservées depuis l'artefact JSON
    existant — les trois grilles standard peuvent donc être produites en
    plusieurs invocations avec des compromis (games/stride) différents.
    """
    if not grilles:
        raise ValueError("aucune grille fournie")
    print(
        f"étude 2 : balayage des densités — solveur classic "
        f"(seeds 0..{games - 1} par point)",
        flush=True,
    )

    def progression(message: str) -> None:
        print(message, flush=True)

    nouvelles: list[dict] = []
    for nom, width, height in grilles:
        total = width * height
        print(
            f"grille {nom} : games={games} stride={stride} → "
            f"{len(valeurs_n(width, height, stride))} points (n de 1 à {total})",
            flush=True,
        )
        nouvelles.append(
            balayage_grille(nom, width, height, games, stride, progression)
        )
        print(
            f'  → {nom} : {len(nouvelles[-1]["points"])} points en '
            f'{nouvelles[-1]["duration_s"]:.1f} s',
            flush=True,
        )
    chemin_json = os.path.join(games_dir, "stats-study2.json")
    fusion = fusionne_balayages(_charge_balayages(chemin_json), nouvelles)
    écrire_json(chemin_json, {
        "version": 1,
        "kind": "stats-study2",
        "solver": "classic",
        "grids": fusion,
    })
    chemin_csv = os.path.join(docs_dir, "stats_sweep.csv")
    chemin_md = os.path.join(docs_dir, "stats_sweep.md")
    chemin_svg = os.path.join(docs_dir, "stats_sweep.svg")
    écrire_csv_balayage(chemin_csv, fusion)
    écrire_md_balayage(chemin_md, fusion)
    écrire_svg_balayage(chemin_svg, fusion)
    print(
        f"artefacts : {chemin_csv} + {chemin_md} + {chemin_svg} + {chemin_json}",
        flush=True,
    )
    return fusion
