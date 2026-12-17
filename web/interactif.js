/* Contrôleurs interactifs côté navigateur — produisent les payloads au format
 * de l'API Python (/api/live/*, /api/duel/*) : mêmes clés, la couche app.js ne
 * fait pas la différence. Les mines sont exposées à toute fin de partie —
 * gagnée ou perdue — contrat cible que le backend Python rejoint (tâche 10 du
 * plan). Dépendances : engine.js (Jeu, RunnerJS), solver.js
 * (SolveurClassique). En navigateur, globals ; sous node (tests), require. */

"use strict";

var Jeu_ = (typeof Jeu !== "undefined") ? Jeu : require("./engine.js").Jeu;
var RunnerJS_ = (typeof RunnerJS !== "undefined") ?
  RunnerJS : require("./engine.js").RunnerJS;
var SolveurClassique_ = (typeof SolveurClassique !== "undefined") ?
  SolveurClassique : require("./solver.js").SolveurClassique;

/* Un coup de solveur sur (jeu, runner) : décision puis application. */
function jouerUnCoup(jeu, runner, solver) {
  var d = solver.décider(jeu.vue());
  return runner.appliquer(d.action, d.justification);
}

/* Équivalent JS de LiveState (W13). Mines exposées dès que la partie est
 * terminée — gagnée OU perdue (aucune fuite tant qu'on joue : INV1). */
function LiveJS(seed, width, height, mines) {
  this.jeu = new Jeu_(width, height, mines, seed);
  this.runner = new RunnerJS_(this.jeu);
  this.solver = new SolveurClassique_();
}

LiveJS.prototype.étape = function () {
  if (this.jeu.state !== "playing" || this.runner.abandon) {
    return this.runner.events.length > 0 ?
      this.runner.events[this.runner.events.length - 1] : null;
  }
  return jouerUnCoup(this.jeu, this.runner, this.solver);
};

LiveJS.prototype.payload = function () {
  var dernier = this.runner.events.length > 0 ?
    this.runner.events[this.runner.events.length - 1] : null;
  var p = {
    state: this.jeu.state,
    view: this.jeu.vue(),
    moves: this.runner.events.length,
    event: dernier,
  };
  if (this.jeu.state !== "playing") p.mines = this.jeu.positionsMines();
  return p;
};

/* Événement allégé pour le journal duel de l'interface : camp, action,
 * justification, résultat et état après le coup — sans les vues
 * complètes (le payload resterait sinon énorme en expert). */
function duelÉvénementLéger(qui, event) {
  return {
    qui: qui,
    move: event.move,
    action: event.action,
    justification: event.justification,
    result: event.result,
    view_after: { state: event.view_after.state },
  };
}

/* Équivalent JS de DuelState (W14) : l'humain joue, le solveur répond ; si
 * la partie de l'humain est finie, le solveur continue seul jusqu'au bout.
 * this.lot : coups du lot en cours (l'humain puis les réponses du solveur),
 * exposé dans le payload sous « journal ». */
function DuelJS(seed, width, height, mines) {
  this.humain = new Jeu_(width, height, mines, seed);
  this.solveurJeu = new Jeu_(width, height, mines, seed);
  this.humainRunner = new RunnerJS_(this.humain);
  this.solveurRunner = new RunnerJS_(this.solveurJeu);
  this.solver = new SolveurClassique_();
  this.lot = [];
}

DuelJS.prototype.coupHumain = function (action) {
  var event = this.humainRunner.appliquer(action, null);
  if (event.result !== "ok") {
    throw new Error(event.detail || "illegal move");
  }
  this.lot = [duelÉvénementLéger("humain", event)];
  if (this.humain.state === "playing") {
    this.étapeSolveur();
  } else {
    var garde = 0;
    while (this.solveurJeu.state === "playing" &&
           !this.solveurRunner.abandon && garde < 10000) {
      this.étapeSolveur();
      garde++;
    }
  }
  return this.payload();
};

DuelJS.prototype.étapeSolveur = function () {
  if (this.solveurJeu.state !== "playing" || this.solveurRunner.abandon) return;
  var event = jouerUnCoup(this.solveurJeu, this.solveurRunner, this.solver);
  if (event.result === "ok") {
    this.lot.push(duelÉvénementLéger("solveur", event));
  }
};

DuelJS.prototype.payload = function () {
  var p = {
    human: this.humain.vue(),
    solver: this.solveurJeu.vue(),
    human_state: this.humain.state,
    solver_state: this.solveurJeu.state,
    journal: this.lot,
  };
  if (this.humain.state !== "playing") {
    p.human_mines = this.humain.positionsMines();
  }
  if (this.solveurJeu.state !== "playing") {
    p.solver_mines = this.solveurJeu.positionsMines();
  }
  return p;
};

if (typeof module !== "undefined" && module.exports) {
  module.exports = { LiveJS: LiveJS, DuelJS: DuelJS };
}
