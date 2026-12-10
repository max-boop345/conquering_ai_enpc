"""CLI complète (F01) — intègre R15 (solve) et W17 (serve).

Commandes : ``new`` | ``play`` | ``solve`` | ``benchmark`` | ``stats`` |
``duel`` | ``replay`` | ``serve``.
"""

from __future__ import annotations

import argparse
import sys

from demineur.game import Game
from demineur.render import render_view
from demineur.solvers.classic import ClassicSolver


def _résous_jeu(argv: argparse.Namespace) -> Game:
    """Construit la partie selon --difficulty ou --w/--h/--mines."""
    if argv.difficulty:
        from demineur.presets import get_preset
        p = get_preset(argv.difficulty)
        return Game(p.width, p.height, p.mines, seed=argv.seed)
    return Game(argv.w, argv.h, argv.mines, seed=argv.seed)


def _fabrique_solver(méthode: str):
    if méthode == "classic":
        return ClassicSolver()
    if méthode == "random":
        from demineur.solvers.random_solver import RandomSolver
        return RandomSolver()
    if méthode == "rule":
        from demineur.solvers.rule_solver import RuleSolver
        return RuleSolver()
    raise SystemExit(f"méthode inconnue: {méthode!r} (classic | random | rule)")


def cmd_new(argv) -> int:
    jeu = _résous_jeu(argv)
    print(f"nouvelle partie {jeu.width}x{jeu.height} — {jeu.mines_count} mines — seed={argv.seed}")
    print(render_view(jeu.view()))
    return 0


def cmd_play(argv) -> int:
    from demineur.play import main as play_main
    return play_main([
        "--seed", str(argv.seed), "--w", str(argv.w),
        "--h", str(argv.h), "--mines", str(argv.mines),
    ])


def cmd_solve(argv) -> int:
    from demineur.runner import GameRunner

    jeu = _résous_jeu(argv)
    solver = _fabrique_solver(argv.method)
    runner = GameRunner(jeu)
    difficulté = f" [{argv.difficulty}]" if argv.difficulty else ""
    print(f"solveur: {solver.name} — grille {jeu.width}x{jeu.height} "
          f"({jeu.mines_count} mines){difficulté} — seed={argv.seed}")
    résultat = runner.run(solver)
    if argv.explain:
        for event in runner.events:
            coup = event.action
            just = event.justification or "—"
            print(f"#{event.move:03d} {coup['kind']}({coup.get('x', '')}"
                  f"{',' + str(coup['y']) if 'y' in coup else ''}) — {just}")
    état = {"won": "gagné", "lost": "perdu", "playing": "abandonné"}[résultat.state.value]
    print(f"résultat: {état} en {résultat.moves} coups")
    if argv.save:
        from demineur.artifacts import save_game
        chemin = save_game(argv.save, runner, meta={
            "seed": argv.seed, "solver": solver.name,
            "difficulty": argv.difficulty or "custom",
        })
        print(f"partie sauvegardée dans {chemin} (lisible par demineur replay/serve)")
    return 0 if résultat.won else 1


def cmd_benchmark(argv) -> int:
    from demineur.benchmark import benchmark_to_json, format_table, run_benchmark

    classes = {}
    for nom in argv.solvers.split(","):
        nom = nom.strip()
        if nom == "random":
            from demineur.solvers.random_solver import RandomSolver
            classes[nom] = RandomSolver
        elif nom == "rule":
            from demineur.solvers.rule_solver import RuleSolver
            classes[nom] = RuleSolver
        elif nom == "classic":
            classes[nom] = ClassicSolver
        else:
            raise SystemExit(f"solveur inconnu: {nom!r}")
    difficulté = argv.difficulty or "beginner"
    résultats = run_benchmark(classes, difficulté, list(range(argv.seeds)))
    table = format_table(résultats)
    print(table)
    if argv.save:
        with open(argv.save, "w", encoding="utf-8") as f:
            f.write(table)
        print(f"résultats sauvegardés dans {argv.save}")
    if argv.json:
        import json
        import os
        chemin = argv.json
        os.makedirs(os.path.dirname(chemin) or ".", exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(benchmark_to_json(résultats), f, ensure_ascii=False, indent=2)
        print(f"artefact JSON sauvegardé dans {chemin} (consommé par demineur serve)")
    return 0


def cmd_serve(argv) -> int:
    from demineur.server import main as serve_main
    return serve_main(argv)


def cmd_stats(argv) -> int:
    """Issue #5 : études statistiques — win/loss par niveau et balayage de densité."""
    from demineur import stats

    if not (argv.study1 or argv.study2):
        raise SystemExit("demineur stats: préciser --study1 et/ou --study2")
    docs_dir = argv.docs_dir or stats.défaut_docs_dir()
    games_dir = argv.games_dir or stats.défaut_games_dir()
    if argv.study1:
        stats.lancer_étude1(argv.study1_seeds, docs_dir, games_dir)
    if argv.study2:
        grilles = stats.parse_grilles(argv.grilles)
        stats.lancer_étude2(grilles, argv.games, argv.stride, docs_dir, games_dir)
    return 0


def cmd_duel(argv) -> int:
    """F03 : solveur classique vs humain sur la même grille seedée."""
    from demineur.duel import run_duel
    from demineur.solvers.classic import ClassicSolver

    jeu_humain = _résous_jeu(argv)
    jeu_solveur = _résous_jeu(argv)
    résultat = run_duel(jeu_humain, jeu_solveur, ClassicSolver(),
                        input_stream=sys.stdin, output_stream=sys.stdout)
    print(f"vous: {résultat['human_state'].value} — "
          f"solveur: {résultat['solver_state'].value}")
    return 0


def cmd_replay(argv) -> int:
    """F04 : rejouer une partie loggée coup par coup (texte minimal)."""
    from demineur.artifacts import load_game
    from demineur.replay import replay_text

    header, events, result = load_game(argv.file)
    replay_text(header, events, result, output_stream=sys.stdout, delay=argv.delay)
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="demineur",
        description="Démineur local : moteur, solveurs classiques et visualisation",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def grille_args(p):
        p.add_argument("--seed", type=int, default=None)
        p.add_argument("--difficulty", default=None,
                       help="beginner | intermediate | expert (prioritaire sur --w/--h/--mines)")
        p.add_argument("--w", type=int, default=9)
        p.add_argument("--h", type=int, default=9)
        p.add_argument("--mines", type=int, default=10)

    p_new = sub.add_parser("new", help="nouvelle partie (affiche la grille de départ)")
    grille_args(p_new)
    p_new.set_defaults(fn=cmd_new)

    p_play = sub.add_parser("play", help="jouer au clavier")
    grille_args(p_play)
    p_play.set_defaults(fn=cmd_play)

    p_solve = sub.add_parser("solve", help="résoudre une partie avec un solveur")
    grille_args(p_solve)
    p_solve.add_argument("--method", default="classic", choices=["classic", "random", "rule"])
    p_solve.add_argument("--explain", action="store_true",
                         help="afficher la justification de chaque coup (R11)")
    p_solve.add_argument("--save", default=None,
                         help="sauvegarder la partie en JSONL (répertoire, ex: games)")
    p_solve.set_defaults(fn=cmd_solve)

    p_bench = sub.add_parser("benchmark", help="win-rate par solveur sur N seeds")
    p_bench.add_argument("--difficulty", default="beginner",
                         help="beginner | intermediate | expert")
    p_bench.add_argument("--seeds", type=int, default=50)
    p_bench.add_argument("--solvers", default="random,rule,classic")
    p_bench.add_argument("--save", default=None, help="sauvegarder la table Markdown")
    p_bench.add_argument("--json", default=None,
                         help="sauvegarder l'artefact JSON (ex: games/benchmarks.json)")
    p_bench.set_defaults(fn=cmd_benchmark)

    p_stats = sub.add_parser(
        "stats",
        help="études statistiques (issue #5) : win/loss par niveau, balayage de densité",
    )
    p_stats.add_argument("--study1", action="store_true",
                         help="N parties par niveau classique (défaut 500), win/loss par niveau")
    p_stats.add_argument("--study1-seeds", type=int, default=500,
                         help="nombre de parties par niveau pour --study1 (défaut 500)")
    p_stats.add_argument("--study2", action="store_true",
                         help="balayage des densités de mines (n de 1 à w*h par grille)")
    p_stats.add_argument("--grilles", default="9x9,16x16,30x16",
                         help="grilles du balayage (défaut: 3 grilles standard ; ex: 16x16 ou 5x5)")
    p_stats.add_argument("--games", type=int, default=100,
                         help="parties par point du balayage (défaut 100)")
    p_stats.add_argument("--stride", type=int, default=1,
                         help="pas d'échantillonnage des valeurs de n (défaut 1 = toutes)")
    p_stats.add_argument("--docs-dir", default=None,
                         help="répertoire des sorties docs (défaut: ./docs ou celui du dépôt)")
    p_stats.add_argument("--games-dir", default=None,
                         help="répertoire des artefacts JSON (défaut: ./games ou celui du dépôt)")
    p_stats.set_defaults(fn=cmd_stats)

    p_serve = sub.add_parser("serve", help="lancer le site local de visualisation (W17)")
    p_serve.add_argument("--port", type=int, default=8765)
    p_serve.add_argument("--open", action="store_true", help="ouvrir le navigateur local")
    p_serve.add_argument("--games-dir", default=None,
                         help="répertoire des artefacts de parties (défaut: ./games ou dépôt)")
    p_serve.set_defaults(fn=cmd_serve)

    p_duel = sub.add_parser("duel", help="vous contre le solveur (même seed) (F03)")
    grille_args(p_duel)
    p_duel.set_defaults(fn=cmd_duel)

    p_replay = sub.add_parser("replay", help="rejouer une partie loggée (F04)")
    p_replay.add_argument("file", help="fichier .jsonl produit par demineur")
    p_replay.add_argument("--delay", type=float, default=0.0,
                          help="pause entre les coups (secondes)")
    p_replay.set_defaults(fn=cmd_replay)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    argv = argv if argv is not None else sys.argv[1:]
    args = parser.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
