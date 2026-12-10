"""Tests des études statistiques (issue #5) : déterminisme, bornes, formats.

Grilles volontairement minuscules (4x4, 5x5) pour rester rapides : le coût
d'une partie croît vite avec la taille de la grille (expert ≈ 10 s/partie).
"""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from demineur import stats
from demineur.cli import main
from demineur.presets import custom_preset


class TestValeursN(unittest.TestCase):
    """Échantillonnage des valeurs de n : bornes 1 et w*h toujours incluses."""

    def test_stride_1_toutes_les_valeurs(self):
        self.assertEqual(stats.valeurs_n(4, 4, 1), list(range(1, 17)))

    def test_stride_bornes_incluses(self):
        # le pas ne tombe pas juste : la borne w*h est quand même échantillonnée
        self.assertEqual(stats.valeurs_n(4, 4, 3), [1, 4, 7, 10, 13, 16])
        self.assertEqual(stats.valeurs_n(5, 4, 2),
                         [1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 20])
        valeurs = stats.valeurs_n(9, 9, 5)
        self.assertEqual(valeurs[0], 1)
        self.assertEqual(valeurs[-1], 81)

    def test_stride_invalide(self):
        with self.assertRaises(ValueError):
            stats.valeurs_n(4, 4, 0)


class TestJouerPartie(unittest.TestCase):
    def test_densité_maximale_impossible(self):
        # n = w*h : toutes les cases minées, placement impossible (zone sûre
        # 3x3 du premier coup, A05) -> abandon, jamais une victoire
        gagnée, coups, état = stats.jouer_partie(4, 4, 16, seed=0)
        self.assertFalse(gagnée)
        self.assertEqual(état, "gave_up")
        self.assertGreater(coups, 0)

    def test_densité_faible_jouable(self):
        gagnée, _, état = stats.jouer_partie(4, 4, 1, seed=0)
        self.assertIn(état, ("won", "lost"))
        self.assertIsInstance(gagnée, bool)

    def test_determinisme_seed(self):
        # même seed -> même déroulé (mêmes coups, même résultat)
        self.assertEqual(stats.jouer_partie(5, 5, 6, seed=3),
                         stats.jouer_partie(5, 5, 6, seed=3))


class TestBalayage(unittest.TestCase):
    """Le sweep d'une petite grille : bornes, stride, cohérence, déterminisme."""

    def test_bornes_n1_et_taille(self):
        grille = stats.balayage_grille("4x4", 4, 4, 2, 1)
        self.assertEqual([p["n"] for p in grille["points"]], list(range(1, 17)))
        dernier = grille["points"][-1]
        self.assertEqual(dernier["wins"], 0)
        self.assertEqual(dernier["win_rate_pct"], 0.0)
        premier = grille["points"][0]
        self.assertAlmostEqual(premier["density_pct"], 100.0 / 16)

    def test_stride_nombre_de_points(self):
        self.assertEqual(len(stats.balayage_grille("4x4", 4, 4, 1, 1)["points"]), 16)
        self.assertEqual(len(stats.balayage_grille("4x4", 4, 4, 1, 3)["points"]), 6)
        self.assertEqual(
            [p["n"] for p in stats.balayage_grille("4x4", 4, 4, 1, 3)["points"]],
            [1, 4, 7, 10, 13, 16],
        )

    def test_cohérence_compteurs(self):
        grille = stats.balayage_grille("4x4", 4, 4, 3, 2)
        for p in grille["points"]:
            self.assertEqual(grille["games"], 3)
            self.assertTrue(0 <= p["wins"] <= 3)
            self.assertAlmostEqual(
                p["win_rate_pct"], 100.0 * p["wins"] / 3, places=6
            )
        self.assertGreater(grille["duration_s"], 0)

    def test_determinisme_points(self):
        # mêmes seeds -> mêmes victoires, point par point
        a = stats.balayage_grille("4x4", 4, 4, 3, 2)
        b = stats.balayage_grille("4x4", 4, 4, 3, 2)
        self.assertEqual([(p["n"], p["wins"]) for p in a["points"]],
                         [(p["n"], p["wins"]) for p in b["points"]])

    def test_paramètres_invalides(self):
        with self.assertRaises(ValueError):
            stats.balayage_grille("4x4", 4, 4, 0, 1)


class TestÉtude1(unittest.TestCase):
    PETIT = (custom_preset(4, 4, 5),)

    def test_cohérence_compteurs(self):
        lignes = stats.étude1(4, niveaux=self.PETIT)
        self.assertEqual(len(lignes), 1)
        r = lignes[0]
        self.assertEqual(r["seeds"], 4)
        self.assertEqual(r["wins"] + r["losses"] + r["gave_ups"], 4)
        self.assertAlmostEqual(r["win_rate"], r["wins"] / 4)
        self.assertGreaterEqual(r["avg_moves"], 1)

    def test_determinisme(self):
        a = stats.étude1(3, niveaux=self.PETIT)
        b = stats.étude1(3, niveaux=self.PETIT)
        self.assertEqual([(r["wins"], r["losses"], r["gave_ups"]) for r in a],
                         [(r["wins"], r["losses"], r["gave_ups"]) for r in b])

    def test_niveaux_défaut(self):
        # sans niveaux explicites : beginner, intermediate, expert (A16)
        self.assertEqual(stats.NIVEAUX, ("beginner", "intermediate", "expert"))

    def test_nb_seeds_invalide(self):
        with self.assertRaises(ValueError):
            stats.étude1(0, niveaux=self.PETIT)


class TestFusionEtParse(unittest.TestCase):
    @staticmethod
    def _grille_factice(nom: str, stride: int = 1) -> dict:
        # grille minimale : la fusion ne regarde que grid/points, pas de calcul
        return {
            "grid": nom, "width": 4, "height": 4, "games": 1, "stride": stride,
            "points": [{"n": 1, "density_pct": 6.25, "wins": 1,
                        "win_rate_pct": 100.0, "duration_s": 0.001}],
            "duration_s": 0.001,
        }

    def test_fusion_remplace_et_conserve(self):
        a = self._grille_factice("9x9")
        b = self._grille_factice("16x16", stride=80)
        # recalcul de 16x16 seul : 9x9 conservé, remplacé au bon endroit
        b2 = self._grille_factice("16x16", stride=40)
        fusion = stats.fusionne_balayages([a, b], [b2])
        self.assertEqual([g["grid"] for g in fusion], ["9x9", "16x16"])
        self.assertEqual(fusion[1]["stride"], b2["stride"])

    def test_ordre_canonique(self):
        # les grilles standard d'abord, puis les sur mesure par nom
        sur_mesure = self._grille_factice("4x4")
        std = self._grille_factice("30x16")
        fusion = stats.fusionne_balayages([], [sur_mesure, std])
        self.assertEqual([g["grid"] for g in fusion], ["30x16", "4x4"])

    def test_parse_grilles(self):
        self.assertEqual(
            stats.parse_grilles("9x9,16x16,30x16"),
            [("9x9", 9, 9), ("16x16", 16, 16), ("30x16", 30, 16)],
        )
        self.assertEqual(stats.parse_grilles(" 5x5 "), [("5x5", 5, 5)])
        # l'ordre de saisie est préservé ; X et × acceptés comme séparateurs
        self.assertEqual(stats.parse_grilles("5X5,4×4"),
                         [("5x5", 5, 5), ("4x4", 4, 4)])

    def test_parse_grilles_invalide(self):
        for spé in ("", "abc", "9", "x9", "0x9", "9x0", "9x9.5"):
            with self.assertRaises(ValueError):
                stats.parse_grilles(spé)


class TestArtefacts(unittest.TestCase):
    """Formats des artefacts : CSV contractuel, markdown, SVG, JSON fusionnable."""

    def setUp(self):
        self.rép = tempfile.TemporaryDirectory()
        self.addCleanup(self.rép.cleanup)
        self.docs = os.path.join(self.rép.name, "docs")
        self.games = os.path.join(self.rép.name, "games")
        self.grille = stats.balayage_grille("4x4", 4, 4, 2, 5)

    def test_csv_format(self):
        chemin = os.path.join(self.docs, "stats_sweep.csv")
        stats.écrire_csv_balayage(chemin, [self.grille])
        with open(chemin, encoding="utf-8") as f:
            lignes = f.read().strip().split("\n")
        # entête contractuel de l'issue #5
        self.assertEqual(lignes[0], "grille,w,h,n,densité,games,wins,win_rate")
        self.assertEqual(len(lignes), 1 + len(self.grille["points"]))
        champs = lignes[1].split(",")
        self.assertEqual(champs[:4], ["4x4", "4", "4", "1"])
        self.assertAlmostEqual(float(champs[4]), 6.25, places=2)
        self.assertEqual(champs[5], "2")
        self.assertTrue(champs[6].isdigit())
        self.assertAlmostEqual(float(champs[7]),
                               100.0 * int(champs[6]) / 2, places=2)

    def test_md_étude1(self):
        petit = (custom_preset(4, 4, 5),)
        lignes = stats.étude1(3, niveaux=petit)
        chemin = os.path.join(self.docs, "stats_500.md")
        stats.écrire_md_étude1(chemin, lignes)
        with open(chemin, encoding="utf-8") as f:
            contenu = f.read()
        self.assertIn("Étude 1", contenu)
        self.assertIn("| niveau |", contenu)
        self.assertIn("| custom | 4x4 | 5 | 3 |", contenu)
        self.assertIn("Durées mesurées", contenu)

    def test_md_balayage(self):
        chemin = os.path.join(self.docs, "stats_sweep.md")
        stats.écrire_md_balayage(chemin, [self.grille])
        with open(chemin, encoding="utf-8") as f:
            contenu = f.read()
        self.assertIn("Compromis de calcul", contenu)
        self.assertIn("| 4x4 | 2 | 5 |", contenu)
        self.assertIn("| n | densité (%) |", contenu)
        self.assertIn("zone sûre 3×3", contenu)

    def test_svg(self):
        chemin = os.path.join(self.docs, "stats_sweep.svg")
        stats.écrire_svg_balayage(chemin, [self.grille])
        with open(chemin, encoding="utf-8") as f:
            svg = f.read()
        self.assertIn("<svg", svg)
        self.assertIn("</svg>", svg)
        # axes titrés en français (exigence de l'issue #5)
        self.assertIn("Densité de mines (%)", svg)
        self.assertIn("Taux de victoire (%)", svg)
        # une courbe par grille, un point par cercle
        self.assertEqual(svg.count("<polyline"), 1)
        self.assertEqual(svg.count("<circle"), len(self.grille["points"]))
        self.assertIn("4×4 (16 cases)", svg)

    def test_json_hors_pattern_benchmarks(self):
        # l'artefact ne doit jamais matcher le pattern agrégé par
        # /api/benchmarks (W10) ni par scripts/export_site.py
        for nom in ("stats-study1.json", "stats-study2.json"):
            self.assertFalse(nom.startswith("benchmarks") and nom.endswith(".json"))

    def test_charge_balayages_robuste(self):
        chemin = os.path.join(self.games, "stats-study2.json")
        # absent -> []
        self.assertEqual(stats._charge_balayages(chemin), [])
        # mauvais type ou corrompu -> [] (jamais d'échec silencieux bloquant)
        stats.écrire_json(chemin, {"kind": "benchmark", "grids": []})
        self.assertEqual(stats._charge_balayages(chemin), [])
        with open(chemin, "w", encoding="utf-8") as f:
            f.write("{corrompu")
        self.assertEqual(stats._charge_balayages(chemin), [])
        # valide -> grilles
        stats.écrire_json(chemin, {
            "version": 1, "kind": "stats-study2",
            "grids": [self.grille],
        })
        self.assertEqual(stats._charge_balayages(chemin), [self.grille])


class TestLanceurÉtude1(unittest.TestCase):
    """Lanceur avec niveaux sur mesure : calcul + artefacts + affichage."""

    def test_lancer_étude1(self):
        with tempfile.TemporaryDirectory() as rép:
            docs = os.path.join(rép, "docs")
            games = os.path.join(rép, "games")
            sortie = io.StringIO()
            with redirect_stdout(sortie):
                lignes = stats.lancer_étude1(
                    3, docs, games, niveaux=(custom_preset(4, 4, 5),)
                )
            self.assertEqual(len(lignes), 1)
            self.assertTrue(os.path.exists(os.path.join(docs, "stats_500.md")))
            chemin_json = os.path.join(games, "stats-study1.json")
            self.assertTrue(os.path.exists(chemin_json))
            with open(chemin_json, encoding="utf-8") as f:
                données = json.load(f)
            self.assertEqual(données["kind"], "stats-study1")
            self.assertEqual(données["solver"], "classic")
            self.assertEqual(données["seeds"], 3)
            self.assertEqual(données["levels"][0]["wins"], lignes[0]["wins"])
            # win-rate affiché en CLI (critère d'acceptation 1)
            self.assertIn("win-rate", sortie.getvalue())


class TestCLIStats(unittest.TestCase):
    """CLI « demineur stats » : câblage, e2e study2, fusion incrémentale."""

    def setUp(self):
        self.rép = tempfile.TemporaryDirectory()
        self.addCleanup(self.rép.cleanup)
        self.docs = os.path.join(self.rép.name, "docs")
        self.games = os.path.join(self.rép.name, "games")

    def _exécute(self, argv):
        sortie = io.StringIO()
        with redirect_stdout(sortie):
            code = main(argv)
        return code, sortie.getvalue()

    def test_sans_étude_erreur(self):
        with self.assertRaises(SystemExit):
            self._exécute(["stats"])

    def test_study1_câblage(self):
        # câblage des options vérifié par mock : une vraie partie expert
        # coûte ~10 s, trop pour la suite de tests
        with patch("demineur.stats.lancer_étude1") as mock:
            code, _ = self._exécute([
                "stats", "--study1", "--study1-seeds", "7",
                "--docs-dir", self.docs, "--games-dir", self.games,
            ])
        self.assertEqual(code, 0)
        mock.assert_called_once_with(7, self.docs, self.games)

    def test_study1_défaut_500(self):
        with patch("demineur.stats.lancer_étude1") as mock:
            self._exécute(["stats", "--study1",
                           "--docs-dir", self.docs, "--games-dir", self.games])
        mock.assert_called_once_with(500, self.docs, self.games)

    def test_study2_e2e(self):
        code, sortie = self._exécute([
            "stats", "--study2", "--grilles", "4x4",
            "--games", "2", "--stride", "7",
            "--docs-dir", self.docs, "--games-dir", self.games,
        ])
        self.assertEqual(code, 0)
        self.assertIn("étude 2", sortie)
        # stride 7 sur 16 cases : 1, 8, 15 puis la borne 16
        attendu = ["1", "8", "15", "16"]
        with open(os.path.join(self.docs, "stats_sweep.csv"), encoding="utf-8") as f:
            lignes = f.read().strip().split("\n")
        self.assertEqual(lignes[0], "grille,w,h,n,densité,games,wins,win_rate")
        self.assertEqual([ligne.split(",")[3] for ligne in lignes[1:]], attendu)
        for artefact in ("stats_sweep.csv", "stats_sweep.md", "stats_sweep.svg"):
            self.assertTrue(os.path.exists(os.path.join(self.docs, artefact)))
        self.assertTrue(
            os.path.exists(os.path.join(self.games, "stats-study2.json"))
        )

    def test_study2_déterminisme_csv(self):
        # le CSV ne contient que des champs reproductibles : deux runs
        # identiques produisent un fichier identique au octet près
        argv = ["stats", "--study2", "--grilles", "4x4", "--games", "2",
                "--stride", "5", "--docs-dir", self.docs, "--games-dir", self.games]
        self._exécute(argv)
        with open(os.path.join(self.docs, "stats_sweep.csv"), encoding="utf-8") as f:
            avant = f.read()
        self._exécute(argv)
        with open(os.path.join(self.docs, "stats_sweep.csv"), encoding="utf-8") as f:
            après = f.read()
        self.assertEqual(avant, après)

    def test_study2_fusion_incrémentale(self):
        # deux invocations (une par grille) -> artefacts fusionnés
        self._exécute(["stats", "--study2", "--grilles", "5x5", "--games", "1",
                       "--stride", "24", "--docs-dir", self.docs,
                       "--games-dir", self.games])
        self._exécute(["stats", "--study2", "--grilles", "4x4", "--games", "1",
                       "--stride", "15", "--docs-dir", self.docs,
                       "--games-dir", self.games])
        with open(os.path.join(self.docs, "stats_sweep.csv"), encoding="utf-8") as f:
            lignes = f.read().strip().split("\n")
        grilles = [ligne.split(",")[0] for ligne in lignes[1:]]
        self.assertEqual(sorted(set(grilles)), ["4x4", "5x5"])
        # ordre canonique : 4x4 avant 5x5 (les standards seraient avant)
        self.assertEqual(grilles[0], "4x4")
        with open(os.path.join(self.docs, "stats_sweep.svg"), encoding="utf-8") as f:
            self.assertEqual(f.read().count("<polyline"), 2)
        # recalcul de 5x5 seul : 4x4 conservé, pas de doublon
        self._exécute(["stats", "--study2", "--grilles", "5x5", "--games", "1",
                       "--stride", "12", "--docs-dir", self.docs,
                       "--games-dir", self.games])
        with open(os.path.join(self.docs, "stats_sweep.csv"), encoding="utf-8") as f:
            lignes = f.read().strip().split("\n")
        grilles = [ligne.split(",")[0] for ligne in lignes[1:]]
        self.assertEqual(sorted(set(grilles)), ["4x4", "5x5"])
        # 4x4 conserve ses 2 points (stride 15 : 1 et 16), 5x5 recalculé
        # avec stride 12 : 1, 13, 25 — aucun doublon, blocs contigus
        self.assertEqual(grilles, ["4x4", "4x4", "5x5", "5x5", "5x5"])
        self.assertEqual([ligne.split(",")[3] for ligne in lignes[3:]], ["1", "13", "25"])

    def test_study2_grille_invalide(self):
        with self.assertRaises(ValueError):
            self._exécute(["stats", "--study2", "--grilles", "banane",
                           "--docs-dir", self.docs, "--games-dir", self.games])


if __name__ == "__main__":
    unittest.main()
