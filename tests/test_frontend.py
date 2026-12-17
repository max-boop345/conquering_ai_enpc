"""Tests frontend (W15) : rendu de grille depuis un JSON de fixture, sans DOM.

Exécute les fonctions pures de ``web/app.js`` sous Node si disponible ;
le test est sinon sauté (aucune dépendance obligatoire ajoutée).
"""

import json
import os
import unittest

from demineur.game import Game
from tests.js_harness import NODE, RACINE, node_exec, web_js

APP_JS = os.path.join(RACINE, "web", "app.js")
_node_exec = node_exec  # compat avec le corps existant des tests


def _vue_fixture() -> dict:
    jeu = Game(width=5, height=5, mines_count=3, seed=4)
    jeu.reveal(0, 0)
    jeu.flag(4, 4)
    return jeu.view().to_json()


@unittest.skipUnless(NODE, "node non disponible")
class TestRenduGrille(unittest.TestCase):
    """W05 : rendu de la grille depuis un JSON de fixture (format A15)."""

    def test_grille_complete(self):
        vue = _vue_fixture()
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const vue = @fixture:fixture.json;"
            "console.log(app.gridHtml(vue));"
        )
        html = _node_exec(script, {"fixture.json": vue})
        # nombre correct de cases
        self.assertEqual(html.count('class="case'), vue["width"] * vue["height"])
        # le drapeau est rendu
        self.assertIn("drapeau", html)
        self.assertIn(">F<", html)
        # une case révélée porte son compteur
        self.assertRegex(html, r'n\d?"')
        # coordonnées data-x/data-y présentes pour le mode interactif (W14)
        self.assertIn('data-x="0" data-y="0"', html)

    def test_etats_distincts(self):
        vue = _vue_fixture()
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const vue = @fixture:fixture.json;"
            "const html = app.gridHtml(vue);"
            "console.log(JSON.stringify({"
            "cache: html.includes('cachée'), "
            "revelee: html.includes('révélée'), "
            "drapeau: html.includes('drapeau')}));"
        )
        données = json.loads(_node_exec(script, {"fixture.json": vue}))
        self.assertTrue(données["cache"])
        self.assertTrue(données["revelee"])
        self.assertTrue(données["drapeau"])

    def test_mines_exposees_en_fin_de_partie(self):
        vue = _vue_fixture()
        mines = [[2, 2], [3, 4]]
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const vue = @fixture:fixture.json;"
            "const html = app.gridHtml(vue, " + json.dumps(mines) + ");"
            "console.log(html);"
        )
        html = _node_exec(script, {"fixture.json": vue})
        self.assertEqual(html.count("minée"), 2)
        self.assertIn(">B<", html)
        # les cases non minées restent rendues normalement
        self.assertIn("cachée", html)

    def test_static_url_mapping(self):
        # le mode en ligne mappe les endpoints locaux vers les fichiers pré-générés
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(JSON.stringify({"
            "games: app.staticUrl('/api/games'), "
            "solvers: app.staticUrl('/api/solvers'), "
            "bench: app.staticUrl('/api/benchmarks'), "
            "detail: app.staticUrl('/api/games/classic-seed42'), "
            "analyse: app.staticUrl('/api/games/classic-seed42/analysis/3'), "
            "live: app.staticUrl('/api/live/step'), "
            "duel: app.staticUrl('/api/duel/new?seed=1')}));"
        )
        m = json.loads(_node_exec(script, {}))
        self.assertEqual(m["games"], "api/games.json")
        self.assertEqual(m["solvers"], "api/solvers.json")
        self.assertEqual(m["bench"], "api/benchmarks.json")
        self.assertEqual(m["detail"], "api/games/classic-seed42.json")
        self.assertEqual(m["analyse"], "api/games/classic-seed42/analysis.json")
        # live et duel nécessitent le backend: indisponibles en statique
        self.assertIsNone(m["live"])
        self.assertIsNone(m["duel"])

    def test_bandeau_fin_de_partie(self):
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.overlayBadge('lost') + '|' + app.overlayBadge('won') + "
            "'|' + app.overlayBadge('playing'));"
        )
        perdu, gagné, rien = _node_exec(script, {}).strip().split("|")
        self.assertIn("Lost", perdu)
        self.assertIn("lost", perdu.lower())
        self.assertIn("Won", gagné)
        self.assertEqual(rien, "")


@unittest.skipUnless(NODE, "node non disponible")
class TestFonctionsPures(unittest.TestCase):
    def test_event_summary(self):
        event = {"move": 3, "action": {"kind": "reveal", "x": 2, "y": 3},
                 "justification": "R02: → (2,3) sûr", "result": "ok"}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.eventSummary(" + json.dumps(event) + "));"
        )
        sortie = _node_exec(script, {})
        self.assertIn("#003", sortie)
        self.assertIn("R02", sortie)

    def test_benchmark_table(self):
        results = {"classic": {"win_rate": 0.9, "wins": 9, "losses": 1,
                               "gave_ups": 0, "avg_moves": 20},
                   "random": {"win_rate": 0.0, "wins": 0, "losses": 10,
                              "gave_ups": 0, "avg_moves": 3}}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.benchmarkTable(" + json.dumps(results) + "));"
        )
        sortie = _node_exec(script, {})
        self.assertIn("classic", sortie)
        self.assertIn("90.0%", sortie)  # English decimal
        # tri par win-rate décroissant
        self.assertLess(sortie.index("classic"), sortie.index("random"))

    def test_benchmarks_sections_par_difficulte(self):
        data = {"kind": "benchmarks", "benchmarks": [
            {"difficulty": "beginner", "seeds": 30,
             "grid": {"width": 9, "height": 9, "mines": 10},
             "results": {"classic": {"win_rate": 0.967, "wins": 29, "losses": 1,
                                     "gave_ups": 0, "avg_moves": 20},
                         "random": {"win_rate": 0.0, "wins": 0, "losses": 30,
                                    "gave_ups": 0, "avg_moves": 3}}},
            {"difficulty": "expert", "seeds": 20,
             "grid": {"width": 30, "height": 16, "mines": 99},
             "results": {"classic": {"win_rate": 0.45, "wins": 9, "losses": 11,
                                     "gave_ups": 0, "avg_moves": 240}}},
        ]}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const html = app.benchmarksSections(" + json.dumps(data) + ");"
            "console.log(JSON.stringify({"
            "hero: html.includes('45.0%'), "
            "pafg: html.includes('PAFG 45.6%'), "
            "n20: html.includes('n=20'), "
            "defaites: html.includes('11 losses out of 20'), "
            "beginner: html.includes('beginner'), "
            "expert: html.includes('expert'), "
            "cartes: (html.match(/class=\"bench-carte\"/g) || []).length, "
            "barres: (html.match(/barre-fill/g) || []).length, "
            "accent: (html.match(/barre-fill accent/g) || []).length, "
            "gris: (html.match(/barre-fill gris/g) || []).length, "
            "tables: (html.match(/<table>/g) || []).length, "
            "pct: html.includes('96.7%') && html.includes('0.0%')}));"
        )
        données = json.loads(_node_exec(script, {}))
        self.assertTrue(données["hero"])       # hero chiffré calculé depuis les données
        self.assertTrue(données["pafg"])        # référence SOTA publiée
        self.assertTrue(données["n20"])
        self.assertTrue(données["defaites"])
        self.assertTrue(données["beginner"])
        self.assertTrue(données["expert"])
        self.assertEqual(données["cartes"], 2)   # une carte par difficulté
        self.assertEqual(données["barres"], 3)
        self.assertEqual(données["accent"], 2)   # classic en accent
        self.assertEqual(données["gris"], 1)     # les autres solveurs en gris
        self.assertEqual(données["tables"], 2)   # tableaux conservés (accessibilité)
        self.assertTrue(données["pct"])

    def test_benchmarks_sections_vide(self):
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.benchmarksSections({benchmarks: []}).includes('No benchmark'));"
        )
        self.assertIn("true", _node_exec(script, {}))

    def test_heatmap_echelle_de_couleur(self):
        # 3 crans discrets (proposition §3.3) : fini le dégradé continu clampe
        # à 0.5 — heatColor renvoie la classe CSS du cran (la couleur vient des
        # tokens --h-*, hachures sur le cran haut) ; 50 %, 80 % et 100 %
        # partagent le même cran mais restent distinguables par le % affiché
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.heatColor(0) + '|' + app.heatColor(0.10) + '|' + "
            "app.heatColor(0.11) + '|' + app.heatColor(0.35) + '|' + "
            "app.heatColor(0.36) + '|' + app.heatColor(0.5) + '|' + "
            "app.heatColor(0.8) + '|' + app.heatColor(1));"
        )
        valeurs = _node_exec(script, {}).strip().split("|")
        self.assertEqual(valeurs, ["h-low", "h-low", "h-mid", "h-mid",
                                   "h-high", "h-high", "h-high", "h-high"])

    def test_bombes_fin_de_partie(self):
        result_gagné = {"state": "won", "mines": [[1, 1], [2, 2]]}
        result_perdu = {"state": "lost", "mines": [[0, 0]]}
        result_sans = {"state": "won"}
        result_playing = {"state": "playing", "mines": [[9, 9]]}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(JSON.stringify(app.bombesFinDePartie(" + json.dumps(result_gagné) + ", 3, 4)) + '|'"
            " + JSON.stringify(app.bombesFinDePartie(" + json.dumps(result_perdu) + ", 4, 4)) + '|'"
            " + JSON.stringify(app.bombesFinDePartie(" + json.dumps(result_gagné) + ", 1, 4)) + '|'"
            " + JSON.stringify(app.bombesFinDePartie(" + json.dumps(result_sans) + ", 4, 4)) + '|'"
            " + JSON.stringify(app.bombesFinDePartie(" + json.dumps(result_playing) + ", 4, 4)));"
        )
        g, p, pas_dernier, sans, en_cours = _node_exec(script, {}).strip().split("|")
        self.assertEqual(json.loads(g), [[1, 1], [2, 2]])
        self.assertEqual(json.loads(p), [[0, 0]])
        self.assertEqual(pas_dernier, "null")
        self.assertEqual(sans, "null")
        self.assertEqual(en_cours, "null")

    def test_heatmap_texte(self):
        # % toujours affiché (heatmap honnête) : 0 % comme 100 %, seule
        # l'absence de donnée (null) laisse la case vide
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.heatText(0) + '|' + app.heatText(0.004) + '|' + "
            "app.heatText(0.123) + '|' + app.heatText(0.5) + '|' + "
            "app.heatText(1) + '|' + app.heatText(null));"
        )
        self.assertEqual(_node_exec(script, {}).strip().split("|"),
                         ["0%", "0%", "12%", "50%", "100%", ""])


@unittest.skipUnless(NODE, "node non disponible")
class TestPasDObjectObject(unittest.TestCase):
    """Correctif du bug live : aucun rendu des parcours statiques ne doit
    produire « [object Object] » — ni un rejet non-Error, ni un champ
    d'artefact inattendu, ni un asset remplacé par la sérialisation d'un
    objet (poussé tel quel par erreur)."""

    def test_message_erreur_rejets_non_error(self):
        # un rejet peut être un objet brut, undefined, un nombre… : jamais
        # « [object Object] » ni « undefined » affichés dans l'interface
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(JSON.stringify(["
            "app.messageErreur({}), "
            "app.messageErreur({message: {}}), "
            "app.messageErreur({error: 'HTTP 500'}), "
            "app.messageErreur(undefined), "
            "app.messageErreur(42), "
            "app.messageErreur('réponse illisible'), "
            "app.messageErreur(new Error('HTTP 404'))]));"
        )
        messages = json.loads(_node_exec(script, {}))
        for message in messages:
            self.assertNotIn("[object Object]", message)
            self.assertNotIn("undefined", message)
        self.assertEqual(messages[-1], "HTTP 404")  # une Error reste lisible

    def test_texte_sur_serialise_les_objets(self):
        # champ d'artefact inattendu : sérialisé en JSON lisible, pas en
        # « [object Object] » ; les primitives passent telles quelles
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "console.log(app.texteSûr({}) + '|' + app.texteSûr([1, 2]) + '|' + "
            "app.texteSûr('classic') + '|' + app.texteSûr(7));"
        )
        objets, liste, chaîne, nombre = _node_exec(script, {}).strip().split("|")
        self.assertEqual(objets, "{}")
        self.assertEqual(liste, "[1,2]")
        self.assertEqual(chaîne, "classic")
        self.assertEqual(nombre, "7")

    def test_rendus_statiques_sans_object_object(self):
        # les parcours statiques (replay : méta, grille, justification ;
        # benchmarks) rendus depuis les artefacts pré-générés ne contiennent
        # jamais « [object Object] »
        vue = _vue_fixture()
        event = {"move": 1, "action": {"kind": "reveal", "x": 0, "y": 0},
                 "justification": "R02: → (0,0) sûr", "result": "ok",
                 "view_after": vue}
        data = {"benchmarks": [{
            "difficulty": "beginner", "seeds": 10,
            "grid": {"width": 9, "height": 9, "mines": 10},
            "results": {"classic": {"win_rate": 0.8, "wins": 8, "losses": 2,
                                    "gave_ups": 0, "avg_moves": 20}}}]}
        résumé = {"id": "classic-seed42", "solver": "classic", "seed": 42,
                  "width": 9, "height": 9, "moves": 22}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const vue = @fixture:vue.json;"
            "const event = @fixture:event.json;"
            "const data = @fixture:bench.json;"
            "const résumé = @fixture:resume.json;"
            "const meta = app.texteSûr(résumé.solver) + ' · seed ' + "
            "app.texteSûr(résumé.seed) + ' · ' + app.texteSûr(résumé.width) + "
            "'x' + app.texteSûr(résumé.height) + ' · ' + "
            "app.texteSûr(résumé.moves) + ' coups';"
            "const html = meta + app.gridHtml(vue, [[2, 2]]) + "
            "app.justificationHtml(event) + app.eventSummary(event) + "
            "app.overlayBadge('lost') + app.benchmarksSections(data);"
            "console.log(html.includes('[object Object]'));"
        )
        sortie = _node_exec(script, {"vue.json": vue, "event.json": event,
                                     "bench.json": data, "resume.json": résumé})
        self.assertEqual(sortie.strip(), "false")


@unittest.skipUnless(NODE, "node non disponible")
class TestLiveJournal(unittest.TestCase):
    """W13 : journal cumulatif du mode live — un coup par entrée, le plus
    récent en haut, les précédents descendent et restent affichés. Le
    serveur renvoie toujours le DERNIER événement (y compris une fois la
    partie finie) : seuls les coups pas encore affichés sont ajoutés."""

    def test_coup_a_ajouter(self):
        event = {"move": 3, "action": {"kind": "reveal", "x": 2, "y": 3},
                 "justification": "R02: single-point → (2,3) sûr",
                 "result": "ok"}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const e = " + json.dumps(event) + ";"
            "console.log(JSON.stringify(["
            "app.liveCoupÀAjouter({event: e}, null), "        # premier coup
            "app.liveCoupÀAjouter({event: e}, 2), "           # coup suivant
            "app.liveCoupÀAjouter({event: e}, 3), "           # même coup renvoyé (fin)
            "app.liveCoupÀAjouter({event: null}, null), "     # nouvelle partie
            "app.liveCoupÀAjouter({event: {action: e.action}}, 0), "  # sans numéro
            "app.liveCoupÀAjouter(null, 3)]));"
        )
        données = json.loads(_node_exec(script, {}))
        self.assertEqual(données, [True, True, False, False, False, False])

    def test_entrée_journal_explication_complète(self):
        # chaque entrée du journal est la carte de justification complète :
        # numéro de coup, règle Rxx avec libellé, conséquence du coup
        event = {"move": 7, "action": {"kind": "flag", "x": 4, "y": 1},
                 "justification": "R06: (4,1) minée dans toutes les solutions",
                 "result": "ok"}
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const html = app.justificationHtml(" + json.dumps(event) + ");"
            "console.log(JSON.stringify({"
            "coup: html.includes('Move #7'), "
            "règle: html.includes('R06'), "
            "libellé: html.includes('CSP classification'), "
            "conséquence: html.includes('Flag placed')}));"
        )
        données = json.loads(_node_exec(script, {}))
        self.assertTrue(données["coup"])
        self.assertTrue(données["règle"])
        self.assertTrue(données["libellé"])
        self.assertTrue(données["conséquence"])


@unittest.skipUnless(NODE, "node non disponible")
class TestDuelJournal(unittest.TestCase):
    """W14 : journal des deux camps — même colonne latérale que le live,
    une pastille distingue vos coups (libres) de ceux du solveur (justifiés)."""

    def test_entrée_humaine(self):
        journal = [{"qui": "humain", "move": 2,
                    "action": {"kind": "reveal", "x": 3, "y": 4},
                    "justification": None, "result": "ok",
                    "view_after": {"state": "lost"}}]
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const html = app.duelEntréesHtml(" + json.dumps(journal) + ").join('');"
            "console.log(JSON.stringify({"
            "pastille: html.includes('j-qui humain') && html.includes('You'), "
            "coup: html.includes('Move #2'), "
            "libre: html.includes('Free move'), "
            "perdu: html.includes('Mine hit — game lost.'), "
            "pasDeDevine: !html.includes('Guess (no certain rule)')}));"
        )
        données = json.loads(_node_exec(script, {}))
        self.assertTrue(données["pastille"])
        self.assertTrue(données["coup"])
        self.assertTrue(données["libre"])
        self.assertTrue(données["perdu"])
        self.assertTrue(données["pasDeDevine"])

    def test_entrée_solveur(self):
        journal = [{"qui": "solveur", "move": 3,
                    "action": {"kind": "reveal", "x": 1, "y": 1},
                    "justification": "R02: single-point → (1,1) sûr",
                    "result": "ok", "view_after": {"state": "playing"}}]
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const html = app.duelEntréesHtml(" + json.dumps(journal) + ").join('');"
            "console.log(JSON.stringify({"
            "pastille: html.includes('j-qui solveur') && html.includes('Solver'), "
            "règle: html.includes('R02'), "
            "libellé: html.includes('Single-point'), "
            "conséquence: html.includes('Move accepted')}));"
        )
        données = json.loads(_node_exec(script, {}))
        self.assertTrue(données["pastille"])
        self.assertTrue(données["règle"])
        self.assertTrue(données["libellé"])
        self.assertTrue(données["conséquence"])

    def test_lot_complet_ordre_chronologique(self):
        # le lot arrive dans l'ordre chronologique (humain puis solveur) ;
        # duelEntréesHtml le restitue tel quel — l'insertion en haut du
        # journal l'affichera du plus récent au plus ancien
        journal = [
            {"qui": "humain", "move": 0, "action": {"kind": "reveal", "x": 0, "y": 0},
             "justification": None, "result": "ok", "view_after": {"state": "playing"}},
            {"qui": "solveur", "move": 0, "action": {"kind": "reveal", "x": 8, "y": 8},
             "justification": "R09: devinette optimale", "result": "ok",
             "view_after": {"state": "playing"}},
        ]
        script = (
            "const app = require(" + json.dumps(APP_JS) + ");"
            "const htmls = app.duelEntréesHtml(" + json.dumps(journal) + ");"
            "console.log(JSON.stringify({"
            "n: htmls.length, "
            "premierHumain: htmls[0].includes('You'), "
            "secondSolveur: htmls[1].includes('Solver'), "
            "vide: app.duelEntréesHtml([]).length,"
            "absent: app.duelEntréesHtml(null).length}));"
        )
        données = json.loads(_node_exec(script, {}))
        self.assertEqual(données["n"], 2)
        self.assertTrue(données["premierHumain"])
        self.assertTrue(données["secondSolveur"])
        self.assertEqual(données["vide"], 0)
        self.assertEqual(données["absent"], 0)


class TestAssetsNonCorrompus(unittest.TestCase):
    """Correctif du bug live : des fichiers texte poussés via l'API GitHub
    avaient été remplacés par « [object Object] » (objet sérialisé en
    chaîne par erreur au push). Garde-fou : les assets du site doivent
    être du vrai contenu, jamais la sérialisation d'un objet."""

    def test_assets_web_ne_sont_pas_object_object(self):
        for fichier in ("index.html", "style.css", "app.js", "engine.js",
                        "solver.js", "interactif.js"):
            with open(f"{RACINE}/web/{fichier}", encoding="utf-8") as f:
                contenu = f.read()
            self.assertNotEqual(contenu.strip(), "[object Object]",
                                f"web/{fichier} est corrompu (push mal sérialisé)")
            self.assertGreater(len(contenu), 100,
                               f"web/{fichier} est suspectement vide")


class TestAssetsLocaux(unittest.TestCase):
    """W19 : le site fonctionne hors ligne, aucune ressource chargée à distance.

    Exception : le lien de navigation vers le repo GitHub (pied de page)
    — un clic, pas un chargement de ressource.
    """

    def test_aucune_ressource_distante(self):
        motifs = ['src="http', "src='http", 'fetch("http', "fetch('http",
                  "url(http"]
        for fichier in ("index.html", "style.css", "app.js"):
            with open(f"{RACINE}/web/{fichier}", encoding="utf-8") as f:
                contenu = f.read()
            for motif in motifs:
                self.assertNotIn(motif, contenu, f"{fichier} charge du distant")
            # tout lien http(s) est limité au repo GitHub du projet
            for lien in __import__("re").findall(r'href="https?://[^"]+"', contenu):
                self.assertIn("github.com/max-boop345", lien,
                              f"{fichier}: lien externe non autorisé: {lien}")

    def test_pied_de_page_auteurs_et_repo(self):
        with open(f"{RACINE}/web/index.html", encoding="utf-8") as f:
            contenu = f.read()
        self.assertIn("https://github.com/max-boop345/conquering_ai_enpc", contenu)
        self.assertIn("Maxime Novo Frelicot", contenu)
        self.assertIn("Joris Saint-Genes", contenu)

    def test_fichiers_present(self):
        for fichier in ("index.html", "style.css", "app.js"):
            self.assertTrue(__import__("os").path.isfile(f"{RACINE}/web/{fichier}"))


if __name__ == "__main__":
    unittest.main()
