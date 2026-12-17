"""Tests node du moteur JS (port de game.py/board.py) : A04-A06, vue A15."""

import json
import unittest

from tests.js_harness import NODE, node_exec, web_js

ENGINE = web_js("engine.js")


@unittest.skipUnless(NODE, "node non disponible")
class TestMoteurJS(unittest.TestCase):
    def script(self, corps):
        return "const E = " + ENGINE + ";\n" + corps

    def test_dimensions_et_vue(self):
        sortie = node_exec(self.script(
            "const jeu = new E.Jeu(5, 5, 3, 4);\n"
            "const vue = jeu.vue();\n"
            "console.log(JSON.stringify({w: vue.width, h: vue.height,"
            "m: vue.mines_count, state: vue.state, kind: vue.kind,"
            "cell00: vue.grid[0][0].state}));"
        ))
        d = json.loads(sortie)
        self.assertEqual((d["w"], d["h"], d["m"]), (5, 5, 3))
        self.assertEqual(d["state"], "playing")
        self.assertEqual(d["kind"], "view")
        self.assertEqual(d["cell00"], "hidden")

    def test_premier_coup_toujours_sur(self):
        sortie = node_exec(self.script(
            "let ok = true;\n"
            "for (let seed = 0; seed < 20; seed++) {\n"
            "  const jeu = new E.Jeu(6, 6, 4, seed);\n"
            "  jeu.révéler(2, 2);\n"
            "  const zone = [[2,2],[1,1],[2,1],[3,1],[1,2],[3,2],[1,3],[2,3],[3,3]];\n"
            "  zone.forEach(p => { if (jeu.estMine(p[0], p[1])) ok = false; });\n"
            "}\n"
            "console.log(ok);"
        ))
        self.assertIn("true", sortie)

    def test_determinisme_seed(self):
        sortie = node_exec(self.script(
            "const a = new E.Jeu(9, 9, 10, 7);\n"
            "const b = new E.Jeu(9, 9, 10, 7);\n"
            "a.révéler(0, 0); b.révéler(0, 0);\n"
            "const pa = a.positionsMines().map(m => m.join(',')).sort().join(';');\n"
            "const pb = b.positionsMines().map(m => m.join(',')).sort().join(';');\n"
            "console.log(pa === pb);"
        ))
        self.assertIn("true", sortie)

    def test_placement_impossible(self):
        sortie = node_exec(self.script(
            "const jeu = new E.Jeu(3, 3, 8, 0);\n"
            "try { jeu.révéler(0, 0); console.log('pas-derreur'); }\n"
            "catch (e) { console.log('erreur: ' + (e.message.indexOf('impossible') >= 0)); }"
        ))
        self.assertIn("erreur: true", sortie)

    def test_vue_sans_fuite(self):
        sortie = node_exec(self.script(
            "const jeu = new E.Jeu(5, 5, 3, 4);\n"
            "jeu.révéler(0, 0);\n"
            "console.log(JSON.stringify(jeu.vue()).indexOf('is_mine') === -1);"
        ))
        self.assertIn("true", sortie)

    def test_constructeur_aligne_python(self):
        # comme game.py : 0 <= mines_count <= width*height à la construction ;
        # "placement impossible" n'arrive qu'au premier coup
        sortie = node_exec(self.script(
            "let ok = true;\n"
            "try { new E.Jeu(5, 5, 0, 0); } catch (e) { ok = false; }\n"
            "try { new E.Jeu(3, 3, 9, 0); } catch (e) { ok = false; }\n"
            "let négatif = false;\n"
            "try { new E.Jeu(5, 5, -1, 0); } catch (e) { négatif = true; }\n"
            "let trop = false;\n"
            "try { new E.Jeu(3, 3, 10, 0); } catch (e) { trop = true; }\n"
            "console.log(ok, négatif, trop);"
        ))
        self.assertIn("true true true", sortie)

    def test_partie_sans_mine_gagnable(self):
        # 3x3 : il reste des cases libres hors zone sûre (en 2x2, la zone
        # couvre tout et Python lève aussi "placement impossible")
        sortie = node_exec(self.script(
            "const jeu = new E.Jeu(3, 3, 0, 0);\n"
            "jeu.révéler(0, 0);\n"
            "console.log(jeu.state);"
        ))
        self.assertIn("won", sortie)


@unittest.skipUnless(NODE, "node non disponible")
class TestMoteurReveal(unittest.TestCase):
    def _s(self, corps):
        return "const E = " + ENGINE + ";\n" + corps

    def test_cascade(self):
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(9, 9, 10, 42);\n"
            "const r = jeu.révéler(0, 0);\n"
            "console.log(r.length >= 9, jeu.state);"
        ))
        self.assertIn("true playing", sortie)

    def test_defaite_sur_mine(self):
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(5, 5, 3, 4);\n"
            "jeu.révéler(0, 0);\n"
            "const mine = jeu.positionsMines()[0];\n"
            "jeu.révéler(mine[0], mine[1]);\n"
            "console.log(jeu.state);"
        ))
        self.assertIn("lost", sortie)

    def test_victoire(self):
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(3, 3, 1, 0);\n"
            "jeu.révéler(0, 0);\n"
            "for (let y = 0; y < 3; y++) for (let x = 0; x < 3; x++) {\n"
            "  if (jeu.state !== 'playing') break;\n"
            "  if (!jeu.estMine(x, y)) { try { jeu.révéler(x, y); } catch (e) {} }\n"
            "}\n"
            "console.log(jeu.state);"
        ))
        self.assertIn("won", sortie)

    def test_coups_illegaux_refusés(self):
        # seed 42 : le layout mulberry32 laisse (4,4) cachée après la cascade,
        # ce que le scénario d'origine (seed 4, layout Python) supposait.
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(5, 5, 3, 42);\n"
            "jeu.révéler(0, 0);\n"
            "const erreurs = [];\n"
            "[[0,0], [9,9]].forEach(p => {\n"
            "  try { jeu.révéler(p[0], p[1]); } catch (e) { erreurs.push(e.message); }\n"
            "});\n"
            "jeu.drapeau(4, 4);\n"
            "try { jeu.révéler(4, 4); } catch (e) { erreurs.push(e.message); }\n"
            "console.log(erreurs.length, erreurs[0].indexOf('already revealed') >= 0,\n"
            "            erreurs[2].indexOf('flagged') >= 0);"
        ))
        self.assertIn("3 true true", sortie)

    def test_drapeaux(self):
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(5, 5, 3, 4);\n"
            "jeu.drapeau(1, 1);\n"
            "const avant = jeu.estDrapeau(1, 1) + ' ' + jeu.vue().grid[1][1].state;\n"
            "jeu.retirerDrapeau(1, 1);\n"
            "console.log(avant, jeu.estDrapeau(1, 1));"
        ))
        self.assertIn("true flagged false", sortie)

    def test_aucune_action_apres_fin(self):
        # 5x5 (le 3x3/1 mine se gagne au premier coup, y compris côté Python
        # pour un autre layout — on perd ici sur une mine comme test_defaite).
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(5, 5, 3, 4);\n"
            "jeu.révéler(0, 0);\n"
            "const mine = jeu.positionsMines()[0];\n"
            "jeu.révéler(mine[0], mine[1]);\n"
            "let erreur = false;\n"
            "try { jeu.révéler(2, 2); } catch (e) { erreur = true; }\n"
            "console.log(erreur, jeu.state);"
        ))
        self.assertIn("true lost", sortie)


@unittest.skipUnless(NODE, "node non disponible")
class TestRunnerJS(unittest.TestCase):
    def _s(self, corps):
        return "const E = " + ENGINE + ";\n" + corps

    def test_format_evenement_b10(self):
        sortie = node_exec(self._s(
            "const runner = new E.RunnerJS(new E.Jeu(5, 5, 3, 4));\n"
            "const e = runner.appliquer({kind: 'reveal', x: 0, y: 0}, 'R07: test');\n"
            "console.log(e.move, e.action.kind, e.result,"
            "            e.view_after.width, e.justification);"
        ))
        self.assertIn("0 reveal ok 5 R07: test", sortie)

    def test_illegal_comptée(self):
        sortie = node_exec(self._s(
            "const runner = new E.RunnerJS(new E.Jeu(5, 5, 3, 4));\n"
            "runner.appliquer({kind: 'reveal', x: 0, y: 0}, null);\n"
            "const e = runner.appliquer({kind: 'reveal', x: 0, y: 0}, null);\n"
            "console.log(e.result, e.detail !== null, runner.events.length);"
        ))
        self.assertIn("illegal true 2", sortie)

    def test_abandon_apres_rejets(self):
        sortie = node_exec(self._s(
            "const runner = new E.RunnerJS(new E.Jeu(5, 5, 3, 4), 10000, 3);\n"
            "for (let i = 0; i < 4; i++) {\n"
            "  runner.appliquer({kind: 'reveal', x: 9, y: 9}, null);\n"
            "}\n"
            "const dernier = runner.events[runner.events.length - 1];\n"
            "console.log(runner.abandon, dernier.result, dernier.action.kind);"
        ))
        self.assertIn("true gave_up giveup", sortie)

    def test_give_up_direct(self):
        sortie = node_exec(self._s(
            "const runner = new E.RunnerJS(new E.Jeu(5, 5, 3, 4));\n"
            "const e = runner.appliquer({kind: 'giveup', reason: 'test'}, null);\n"
            "console.log(e.result, e.detail, runner.abandon);"
        ))
        self.assertIn("gave_up test true", sortie)

    def test_evenements_sans_aliasing(self):
        # illegal : view_after est une vue fraîche et l'action est copiée ;
        # muter l'objet de l'appelant ou view_after ne corrompt rien
        sortie = node_exec(self._s(
            "const runner = new E.RunnerJS(new E.Jeu(5, 5, 3, 4));\n"
            "const action = {kind: 'reveal', x: 9, y: 9};\n"
            "const e = runner.appliquer(action, '');\n"
            "const avant = e.view_before;\n"
            "e.view_after.grid[0][0].state = 'muté';\n"
            "action.kind = 'muté';\n"
            "console.log(e.result, avant.grid[0][0].state, e.action.kind,\n"
            "            JSON.stringify(e.justification),\n"
            "            e.view_before === e.view_after);"
        ))
        self.assertIn('illegal hidden reveal "" false', sortie)

    def test_giveup_vue_fraiche(self):
        sortie = node_exec(self._s(
            "const runner = new E.RunnerJS(new E.Jeu(5, 5, 3, 4));\n"
            "const e = runner.appliquer({kind: 'giveup', reason: 'x'}, null);\n"
            "console.log(e.view_before === e.view_after);"
        ))
        self.assertIn("false", sortie)

    def test_runner_valide_limites(self):
        # comme runner.py : maxMoves/maxRejets strictement positifs
        sortie = node_exec(self._s(
            "const jeu = new E.Jeu(5, 5, 3, 4);\n"
            "let e1 = false, e2 = false;\n"
            "try { new E.RunnerJS(jeu, 0); } catch (e) { e1 = true; }\n"
            "try { new E.RunnerJS(jeu, 10, 0); } catch (e) { e2 = true; }\n"
            "console.log(e1, e2);"
        ))
        self.assertIn("true true", sortie)


if __name__ == "__main__":
    unittest.main()
