# Présentation orale — « Décider sous incertitude : ce que le démineur apprend à une machine… et à nous »

- **Durée** : 10 minutes chrono (script mesuré : 1 248 mots parlés, soit ~140 mots/min, marge incluse).
- **Public** : 200 étudiants de L3 + quelques doctorants (ENPC). Niveau attendu : aucun prérequis en complexité ou en probabilités.
- **Support** : slides (une idée par slide, deck autonome dans `docs/slides.html`, flèches pour naviguer, F plein écran) + démo live du site `web/` servi en local. Le site porte les moments forts, pas les slides.
- **Through-line unique** : *décider sous incertitude — le win-rate mesure la difficulté du monde, pas la qualité de la pensée.*
- **Source des chiffres** : `docs/recherche_presentation.md` (brief sourcé) et `docs/benchmarks.md` ; chaque donnée chiffrée du script cite sa source entre parenthèses.
- **Auteurs du projet** (pied de page du site) : Maxime Novo Frelicot et Joris Saint-Genes.

---

## 0. Préparation avant le talk (checklist, la veille puis 30 min avant)

```bash
# 1. Environnement
pip install -e .                      # fournit la commande `demineur`

# 2. Partie de démo PERDUE SUR 50/50 — déjà archivée dans le dépôt :
#    games/game-1796904760989-30x16.jsonl = classic · expert · seed 6 · 331 coups,
#    PERDUE au coup #330 avec la justification « R07: guess p=0.500 → (27, 1) ».
#    (vérifié en rejouant les 20 seeds expert du benchmark : seeds 0, 6 et 18 perdent sur un
#    guess p=0,500 — seed 6 = coup #330, seed 0 = coup #352, seed 18 = coup #252.)
#    Backup si besoin, généré HORS du dépôt pour ne rien modifier :
mkdir -p /tmp/demo-games && cp games/*.json* /tmp/demo-games/
demineur solve --difficulty expert --seed 0 --method classic --save /tmp/demo-games/

# 3. Lancer le site (127.0.0.1 uniquement, port 8765)
demineur serve --open
# → ouvre http://127.0.0.1:8765/  (ouvrir directement http://127.0.0.1:8765/#replay)
#    (avec le backup /tmp : demineur serve --open --games-dir /tmp/demo-games)
```

Checklist salle :

- [ ] Mode « Ne pas déranger » ; une seule fenêtre navigateur, zoom à 125 % (`Ctrl` + `+` deux fois), onglet unique sur `#replay`.
- [ ] Tester la touche `F` (mode démo : plein écran + cases ~48 px) puis la quitter — ne la laisser active que pendant la démo.
- [ ] Dans l'onglet Replay, vérifier que la liste contient l'entrée **`classic · seed 6 · 30x16 · 331 coups`** (partie perdue sur 50/50 archivée dans `games/`) ; sinon le backup « seed 0 · 30x16 · 353 coups ».
- [ ] Onglet Benchmarks chargé (`#benchmarks`) : vérifier la section « expert — 30x16, 99 mines (20 seeds) ».
- [ ] Plan B : capture vidéo de 20 s déjà enregistrée (voir §6), fichier ouvert en arrière-plan.
- [ ] Slides en mode diaporama, prêt sur la slide 1.

**Manip récapitulative sur le site** (toutes vérifiées dans `web/app.js`) :

| Élément | Action | Raccourci clavier |
|---|---|---|
| Onglet Replay | cliquer « Replay » (ou URL `#replay`) | — |
| Mode présentation | cliquer « Mode démo » (header) | `F` depuis n'importe quel onglet |
| Choisir la partie | cliquer « classic · seed 6 · 30x16 · 331 coups » dans la liste | `Tab` puis `Entrée`/`Espace` sur l'entrée |
| Coup suivant / précédent | boutons `▶` / `◀` | `→` / `←` (onglet Replay uniquement) |
| Lecture auto / pause | bouton « lecture auto » | `Espace` |
| Premier / dernier coup | boutons `⏮` / `⏭` | `Home` / `End` |
| Saut au coup fatal | bouton « coup fatal » | — |
| Heatmap des probabilités | cocher « heatmap des probabilités » (cases cachées en % vert→rouge) | — |
| Frontière et déductions CSP | cocher « frontière et déductions » (pastilles vert/rouge) | — |
| Onglet Benchmarks | cliquer « Benchmarks » (ou `#benchmarks`) | — |
| Onglet Live | champs seed/largeur/hauteur/mines puis « nouvelle partie », « un coup », « lecture auto » | — |
| Onglet Duel | seed 7, 9x9, 10 mines, « nouveau duel » ; clic gauche = révéler, clic droit = drapeau | — |

Le panneau de justification affiche chaque coup sous la forme :
`#NNN reveal (x,y) — <justification> [résultat]` (ex. lu en direct : `#330 reveal (27,1) — R07: guess p=0.500 → (27, 1) [ok]`).

---

## 1. Script intégral, minute par minute

### 0:00–0:45 — Hook B : « le meilleur solveur du monde perd 55 % des parties en expert — et c'est une bonne nouvelle » (~95 mots)

[Slide 1 : une grille expert 30×16 dans le noir, un seul chiffre en plein écran : **45,0 %**. Avancer d'un pas vers le public.]

« Le meilleur solveur de démineur que je connaisse gagne **45,0 %** des parties en niveau expert. Il en perd **55,0 %** (docs/benchmarks.md, n = 20). Le record publié dans la littérature, lui, est à 45,6 % (PAFG 2022, DOI 10.1016/j.knosys.2022.108630). Donc même la meilleure machine du monde perd plus d'une partie sur deux. Et c'est une bonne nouvelle. Pas malgré les 55 %. Grâce à eux. Pendant dix minutes, je vais vous montrer pourquoi perdre en jouant parfaitement est la preuve que la machine réfléchit — et pourquoi c'est exactement le mode de pensée qu'on devrait adopter. »

### 0:45–1:30 — Promesse et through-line (~110 mots)

[Slide 2 : une seule phrase, énorme : **« Décider sous incertitude. »**]

« Voici la seule idée de ces dix minutes : décider sous incertitude. Le démineur est le jeu le plus honnête qui existe pour ça. À chaque coup, vous devez agir avec une information incomplète, et personne — ni vous, ni la machine — ne vous dira jamais si vous aviez raison. Ce que je vous propose d'emporter aujourd'hui, c'est une phrase : **le win-rate, le pourcentage de parties gagnées, mesure la difficulté du monde, pas la qualité de la pensée.** On va la démontrer en direct, sur une partie que la machine a perdue en jouant parfaitement. Alors, écran. »

### 1:30–3:30 — Démo live Replay : partie perdue sur 50/50, justification affichée, hook C en direct (~260 mots + manip)

[Manip : basculer sur le navigateur, déjà sur `http://127.0.0.1:8765/#replay`. Appuyer sur `F` (mode démo : plein écran, grosses cases). Cliquer dans la liste la partie **« classic · seed 6 · 30x16 · 331 coups »** — si le backup /tmp a été utilisé, choisir « seed 0 · 30x16 · 353 coups ».] 

« Voici une vraie partie, niveau expert : 30 par 16, 99 mines — densité de **20,6 %** (docs/recherche_presentation.md, §1). Le solveur joue coup par coup, et à chaque coup il affiche sa justification. Regardez : touche `→`. »

[Manip : `→` trois fois, lentement. Lire à voix haute la justification affichée, ex. « #041 reveal (x,y) — R02: single-point… »]

« Vous voyez la différence avec une boîte noire : ici, chaque coup est justifié. Règle locale, déduction CSP, ou probabilité exacte. La machine explique chacun de ses choix. Maintenant, on coche la heatmap. »

[Manip : cocher « heatmap des probabilités » puis « frontière et déductions ». Les cases cachées affichent leur probabilité de mine en %, fond vert→rouge ; pastilles vertes = coups sûrs, rouges = mines certaines.]

« Chaque case cachée affiche sa probabilité de mine. Vert, c'est sûr. Rouge, c'est mortel. Jusqu'ici, tout va bien : le solveur déduit, il ne devine pas. Maintenant le moment que je préfère. Bouton « coup fatal ». »

[Manip : cliquer « coup fatal » → saut direct au coup #330. La grille montre l'explosion ; la justification lit : `#330 reveal (27,1) — R07: guess p=0.500 → (27, 1) [ok]`. Avec la heatmap, deux cases affichent **50 %**.]

« Coup numéro 330. La justification affichée : *guess p = 0,500*. Un dé à deux faces. Et regardez la heatmap : il reste deux cases, **50 %** chacune. Aucune règle, aucune contrainte, aucune information ne tranche entre les deux (partie seed 6 expert, archivée dans `games/`). Le solveur choisit la moins risquée — les deux le sont autant. Il clique. Il perd. »

[Manip : `←` deux fois pour revenir en arrière, montrer que tout était déduit avant.]

« C'est le hook que je voulais vous montrer en direct : **deux cases à 50 %, zéro information pour choisir**. La machine a perdu ce coup sans faire d'erreur. Retenir ça. On y revient dans deux minutes. »

[Manip : quitter le plein écran (`F`), retour aux slides.]

### 3:30–6:00 — Kaye 2000, transition de phase, et nos chiffres (~260 mots)

[Slide 3 : titre « Le démineur est NP-complet » + la citation de Kaye en exergue.]

« Pourquoi est-ce que personne ne gagne ? Parce que le démineur est dur au sens mathématique du terme : en 2000, **Richard Kaye** a prouvé que décider si une grille est gagnable est **NP-complet** (DOI 10.1007/BF03025367) — on peut câbler des portes logiques ET/OU/NON dans une grille. Kaye : *"no algorithm much better than simply checking all of the 2ⁿ or so possible ways the remaining mines can be distributed"* (document compagnon, 2000, p. 4) — 2ⁿ répartitions, aucune intelligence ne peut toutes les énumérer. »

[Slide 4 : courbe — fraction de mines déductibles en fonction de la densité ρ. Effondrement dans la fenêtre ρ ≈ 0,2–0,3. Point rouge à 20,6 %.]

« Et il y a mieux. Dempsey et Guinn ont montré en 2021 qu'il existe une **transition de phase** (FUN 2021, arXiv:2008.04116, p. 4) : au-delà d'une densité de mines d'environ **0,2 à 0,3**, la fraction de mines déductibles par inférence tombe à zéro. Zéro. Or le niveau expert, c'est 99 mines sur 480 cases, soit **20,6 %** — pile dans la fenêtre. Ce n'est pas une question de talent : en expert, il faudra structurellement deviner. »

[Slide 5 : trois barres. Beginner 96,7 % (n = 30), intermédiaire 85,0 % (n = 20), expert **45,0 % (n = 20)** — avec l'intervalle de confiance.]

« Nos propres chiffres maintenant (docs/benchmarks.md). Notre solveur `classic` — déterministe, explicable, règles + CSP + probabilités exactes — gagne **96,7 %** en débutant, **85,0 %** en intermédiaire, et **45,0 %** en expert, sur 20 parties. Soit 9 gagnées sur 20. Et comme n = 20 est petit, voilà l'intervalle de confiance à 95 % : **[25,8 % ; 65,8 %]**. On est honnête : 45,0 %, c'est entre 26 et 66. Le solveur état de l'art publié, PAFG, est à **45,6 %** en expert (DOI 10.1016/j.knosys.2022.108630) : nous sommes statistiquement indiscernables. Deux choses à retenir : **aucun plafond théorique n'a été prouvé** — ne dites jamais que 45 % est le maximum. Et pourquoi on perd ? Parce que **toutes les défaites de notre solveur surviennent sur des coups où aucune information ne tranchait** — et chez Sajjad, interdire à son solveur neuronal de deviner divise son win-rate expert par ~3 (21,5 % → ~7 %) (arXiv:2212.10446, §7.1.2). »

[Manip rapide, 20 s : `F` pour repasser en plein écran navigateur, onglet `#benchmarks`, montrer la section « expert — 30x16, 99 mines (20 seeds) » : barres classic 45,0 %, rule 0,0 %, random 0,0 %. Dire : « les trois solveurs, trois façons de savoir : le hasard, la règle, la probabilité. Seul le monde change entre les trois niveaux — pas la pensée. » Revenir aux slides.]

### 6:00–8:30 — Transfert sociétal (~330 mots)

[Slide 6 : le pari. « 50 % de chances : +150 $ ou −100 $. Espérance : +25 $. » Main levée demandée.]

« On quitte le démineur deux minutes, et on va voir que ce 50/50, vous le connaissez tous. Daniel Kahneman, prix Nobel 2002, a proposé ce pari : 50 % de chances de gagner 150 dollars, 50 % d'en perdre 100. L'espérance mathématique est de **+25 dollars**. La majorité des gens refuse. Pourquoi ? Parce que dans notre tête, perdre 100 fait **deux à deux fois et demie plus mal** que gagner 150 ne fait du bien (Kahneman & Tversky, *Econometrica* 1979, DOI 10.2307/1914185). Lever la main : qui refuserait ce pari ? [compter]. Refuser un pari à espérance positive, c'est exactement refuser un coup sûr au démineur — ou refuser de s'assurer. »

[Slide 7 : « 7 sur 77 ». Titre : « Le test est positif. Vous avez un cancer ? »]

« Deuxième exemple, et il fait peur. Gerd Gigerenzer a posé cette question à des médecins : un test de dépistage est positif, sachant que 7 femmes sur 1 000 ont le cancer et que le test est positif pour 77 d'entre elles — quelle est la probabilité d'avoir vraiment le cancer ? La bonne réponse : **7/77, environ 9 %** (Gigerenzer & Edwards, *BMJ* 2003, PMC200816, p. 742). Dans la même étude (p. 741), sur un test de dépistage colorectal (Haemoccult), la moitié des médecins répondent ~**50 %** au lieu de ~5 % — ils confondent P(test positif | cancer) et P(cancer | test positif). Même erreur que confondre « perdu » et « mal joué ». »

[Slide 8 : un compteur qui tourne. **40 M** de décisions.]

« Troisième exemple, à l'échelle de la société. Le Moral Machine d'Awad et al. (*Nature* 2018, DOI 10.1038/s41586-018-0637-6) a récolté **40 millions de décisions morales** dans 233 pays : voiture autonome, piéton ou passager ? La société entière tranche des dilemmes pareils — sans preuve, sous incertitude, exactement comme au démineur. Et Ulrich Beck appelait ça la société du risque : on est passés de « produire des biens » à « éviter des maux » — assurance, voiture autonome, médecine, finance. Partout, il faut décider sans certitude. Le démineur n'est pas une métaphore lointaine : c'est le plus petit modèle réduit de la société du risque. »

### 8:30–9:30 — Takeaway unique, répété (~140 mots)

[Slide 9 : une phrase, plein écran : **« Le win-rate mesure la difficulté du monde, pas la qualité de la pensée. »**]

« Alors voilà ce que je vous demande de retenir. Un. **Raisonner juste ne garantit pas de gagner** : le 50/50 du début, personne ne pouvait le gagner à coup sûr. Deux. **Le win-rate mesure la difficulté du monde, pas la qualité de la pensée** — dites-le une fois. [le public le répète ou silence] Encore une fois : le win-rate mesure la difficulté du monde, pas la qualité de la pensée. Sur l'expert, les défaites du solveur sont des clics sans aucune information — ce n'est pas une erreur de raisonnement, c'est le monde qui est devenu opaque (transition de phase à 20,6 % de densité). Trois. **Méfiez-vous du biais de résultat** (Baron & Hershey, *JPSP* 1988, DOI 10.1037/0022-3514.54.4.569) : on juge la décision sur le résultat. « Il a perdu, donc il a mal joué » — faux. La compétence, c'est de savoir dire : « je ne sais pas, et je choisis quand même. » »

### 9:30–10:00 — Dernière image (pas de « merci ») (~70 mots)

[Slide 10 : la capture de la grille au coup fatal — deux cases à 50 % en rouge — et sous la grille, un seul mot : **« Décider sous incertitude. »**]

« Voilà. Deux cases, 50 %, aucune information. Le solveur a choisi. Il a perdu. Et il avait raison de choisir. La prochaine fois que vous jugerez une décision — la vôtre, celle d'un médecin, celle d'une machine — demandez-vous d'abord : quelle était la difficulté du monde ? Merci de votre attention. »

[Silence de 3 secondes sur la slide. Fin. Ne pas dire « merci », ne pas conclure autrement — la dernière image parle.]

---

## 2. Les slides (10 slides, une idée par slide, une donnée chiffrée sourcée chacune)

| N° | Titre | Contenu minimal (visuel, pas de bullet points) | Donnée chiffrée + source |
|---|---|---|---|
| 1 | Perdre 55 % des parties | Grille expert 30×16 sombre, un seul chiffre : 45,0 % | 45,0 % de win-rate expert, n = 20 — `docs/benchmarks.md` |
| 2 | Décider sous incertitude | Une phrase en plein écran | solveur neuronal expert : win-rate ÷ ~3 si deviner est interdit (21,5 % → ~7 %) — Sajjad, arXiv:2212.10446 §7.1.2 |
| 3 | Le démineur est NP-complet | Citation de Kaye en exergue, schéma fils/portes logiques | 2ⁿ répartitions possibles des mines — Richard Kaye 2000, DOI 10.1007/BF03025367 |
| 4 | La fenêtre où l'inférence meurt | Courbe de déductibilité vs densité, zone ρ ≈ 0,2–0,3 grisée, point à 20,6 % | Densité expert 20,6 %, dans la fenêtre d'effondrement — Dempsey & Guinn 2021, arXiv:2008.04116, p. 4 |
| 5 | 96,7 / 85,0 / 45,0 | Trois barres de win-rate, la dernière avec son intervalle de confiance | 45,0 % (n = 20), IC 95 % [25,8 ; 65,8] — `docs/benchmarks.md` |
| 6 | Le pari de Kahneman | « 50 % : +150 $ / −100 $ », espérance +25 $ écrite à côté | Espérance +25 $, refusé par la majorité ; perte ×2–2,5 — Kahneman, conférence Nobel 2002 ; Kahneman & Tversky 1979, DOI 10.2307/1914185 |
| 7 | 7 sur 77 | « Test positif » en grand, fraction 7/77 ≈ 9 % | 7/77 ≈ 9 % (mammographie, p. 742) ; médecins sur Haemoccult : ~50 % au lieu de ~5 % (p. 741) — Gigerenzer & Edwards, *BMJ* 327, 2003 |
| 8 | 40 millions de décisions | Compteur géant, carte du monde stylisée | 40 M de décisions morales, 233 pays — Awad et al., *Nature* 563, 2018, DOI 10.1038/s41586-018-0637-6 |
| 9 | Le win-rate mesure la difficulté du monde | La phrase en plein écran | 9 gagnées sur 20 en expert (fréquences naturelles) — `docs/benchmarks.md` |
| 10 | Dernière image | Capture de la grille au coup fatal, deux cases à 50 % | p = 0,500 au coup #330, seed 6 expert — `games/game-1796904760989-30x16.jsonl` |

Slides 1–2 ouvrent, 3–5 forment l'acte « machine », 6–8 l'acte « société », 9–10 concluent. Pendant la démo live (1:30–3:30), l'écran du site remplace les slides (slide 2 peut rester en fond si le projecteur le permet).

---

## 3. Les 3 takeaways (à marteler, surtout le n° 2)

1. **Raisonner juste ne garantit pas de gagner** : au démineur expert, des coups 50/50 sont inévitables — le niveau expert (densité 20,6 %) est placé dans la fenêtre où l'inférence s'effondre (Dempsey & Guinn 2021).
2. **Le win-rate mesure la difficulté du monde, pas la qualité de la pensée** : les défaites de notre solveur sont des clics où aucune information ne tranchait — c'est le biais de résultat (Baron & Hershey 1988) de croire l'inverse.
3. **La compétence sous incertitude, c'est de savoir dire « je ne sais pas » — et de choisir quand même** : le refus du pari +150/−100 (Kahneman 2002) et la mammographie 7/77 (Gigerenzer & Edwards 2003) montrent que nous y sommes mauvais, machines comprises.

---

## 4. Pièges à éviter (à relire avant de monter sur scène)

- **Ne jamais dire que 45 % est un plafond ou un maximum.** C'est un résultat empirique sur n = 20, sans borne théorique prouvée (docs/recherche_presentation.md §8). Dire « aucun plafond prouvé » si la question revient.
- **Ne pas comparer des win-rates de variantes différentes** : premier coup sûr ou non, variante « no-guess » — vérifier la convention avant toute comparaison (recherche §2). Notre 45,0 % est donné avec devinette autorisée, comme PAFG 45,6 %.
- **Afficher « Richard Kaye »** (prénom confirmé par Crossref/OpenAlex/zbMATH et sa page Birmingham — voir docs/verification_claims.md §3).
- **Ne pas dire que notre solveur fait « ~30 % »** : 32,9 % en expert, c'est le CSP de Becerra 2015 (Sajjad §6.2.2) ; le nôtre fait 45,0 %.
- **Ne pas citer Beck verbatim** : la formulation « production de biens → évitement des bads » est attribuée à Mythen 2021 (DOI 10.1111/risa.13159), pas à Beck lui-même — parler de la « société du risque » en concept.
- **Toujours donner l'intervalle de confiance avec 45,0 %** (IC 95 % [25,8 ; 65,8], n = 20) — c'est le slide d'honnêteté, ne pas l'omettre par peur que ça affaiblisse le propos.
- **« Perd 55 % » = 55 % de défaites, pas 55 % d'erreurs** : ces défaites sont des clics sans information.
- Ne pas dépasser 10 min : couper d'abord le vote à main levée du pari Kahneman (6:00–8:30), jamais la démo live.

---

## 5. Questions anticipées du public (réponses en 2 lignes)

1. **« NP-complet, vraiment ? J'ai lu que c'était contesté. »** (doctorant) — La dureté n'est pas contestée : la reformulation usuelle du problème d'inférence est **co-NP-complet** (Scott, Stege & van Rooij 2011, « Minesweeper May Not Be NP-Complete but Is Hard Nonetheless », DOI 10.1007/s00283-011-9256-x) ; trouver le coup optimal est même PP-difficile (de Bondt, arXiv:1204.4659). Kaye 2000 prouve NP-complétude de la décision de gagnabilité ; les deux lectures coexistent.
2. **« 45 %, c'est le maximum atteignable ? »** — Non : aucun plafond théorique prouvé ; c'est un résultat empirique (n = 20, IC [25,8 ; 65,8]) et le SOTA publié PAFG est à 45,6 %, indiscernable du nôtre.
3. **« Pourquoi pas du Monte-Carlo ou du deep RL ? »** — Choix de scope : un solveur déterministe et explicable, où chaque coup affiche sa justification ; en win-rate pur, le SOTA publié (PAFG 45,6 %) ne nous domine pas statistiquement.
4. **« n = 20, c'est peu. »** — Justement : d'où l'IC 95 % [25,8 ; 65,8] affiché ; relancer `demineur benchmark --difficulty expert --seeds 200` pour serrer l'intervalle, les seeds sont déterministes.
5. **« La variante « premier coup sûr » change les chiffres ? »** — Oui, ne jamais comparer des win-rates de variantes différentes sans vérifier la convention (recherche §2) ; ici, convention standard avec devinette autorisée.
6. **« La médecine, c'est vraiment pareil ? »** — Même structure : information imparfaite, test imparfait (7/77 ≈ 9 %, mammographie, Gigerenzer & Edwards 2003 p. 742) ; sur le test Haemoccult, la moitié des médecins se trompent sur la conditionnelle (p. 741), comme on se trompe sur « perdu = mal joué ».
7. **« Et le pari de Pascal dans tout ça ? »** — Bonne piste : le démineur illustre la distinction risque / incertitude de la SEP « Pascal's Wager » — probabilités connues (le pari de Kahneman) vs aucune probabilité (le 50/50 du démineur).

---

## 6. Plan B si la démo live tombe en panne

Ordre des secours, du plus rapide au plus sûr :

1. **Relancer le serveur local** (30 s) : `demineur serve --open`, recharger la page (`F5`), vérifier que la bannière « Serveur local injoignable » a disparu. L'URL `#replay` rouvre directement le bon onglet. (Backup : `demineur serve --open --games-dir /tmp/demo-games` avec la seed 0 générée à part.)
2. **Site statique exporté** : si le serveur local est mort, ouvrir la version Netlify du site (export `scripts/export_site.py` → `site/`) : les onglets Replay et Benchmarks y sont pré-générés, Live/Duel tournent en JavaScript dans le navigateur (`web/engine.js`, `web/solver.js`, `web/interactif.js`).
3. **Capture vidéo de 20 s** (pré-enregistrée la veille, lue en plein écran) :
   - Enregistrement (macOS, écran 1, sans micro) : `ffmpeg -f avfoundation -framerate 30 -i "1:" -t 20 -pix_fmt yuv420p demo-50-50.mp4`, ou QuickTime (`Cmd+Ctrl+Esc` → capture d'écran → 20 s → `Esc` → rogner → exporter).
   - Contenu exact des 20 s : onglet Replay → partie « classic · seed 6 · 30x16 · 331 coups » → touche `F` → cocher « heatmap des probabilités » → bouton « coup fatal » → la justification `#330 … guess p=0.500` apparaît, deux cases à 50 % en rouge, explosion.
   - Lecture : `ffplay -fs demo-50-50.mp4` ou ouverture dans QuickTime en plein écran, fichier déjà chargé en arrière-plan.
4. **Dernier recours** : slides seules + capture d'écran PNG du coup fatal (slide 10), en continuant le script tel quel — la phrase « deux cases à 50 %, aucune information » porte même sans le live.

---

## 7. Bibliographie (numérotée)

1. Richard Kaye, « Minesweeper is NP-complete », *Mathematical Intelligencer* 22(2), 2000, p. 9–15. DOI 10.1007/BF03025367 ; citation « 2ⁿ » : Kaye, *Some Minesweeper Configurations*, 2000, p. 4.
2. Scott, Stege & van Rooij, « Minesweeper May Not Be NP-Complete but Is Hard Nonetheless », 2011. DOI 10.1007/s00283-011-9256-x.
3. Dempsey & Guinn, « A Phase Transition in Minesweeper », FUN 2021, arXiv:2008.04116 (transition de phase, p. 4).
4. Louf, 2025, arXiv:2506.01634 (solubilité non monotone, version prouvée).
5. De Bondt, arXiv:1204.4659 (coup optimal PP-difficile, PSPACE-complet avec probabilité infinitésimale).
6. PAFG 2022 (solveur état de l'art publié, win-rate expert 45,6 %), *Knowledge-Based Systems*. DOI 10.1016/j.knosys.2022.108630.
7. Sajjad, arXiv:2212.10446 (§6.2.2 : win-rates CSP Becerra 91,25 / 75,94 / 32,90 % ; §7.1.2 p. 47 : solveur neuronal expert 21,5 % → ~7 % si deviner interdit).
8. `docs/benchmarks.md` — nos benchmarks : classic 96,7 % (n = 30) / 85,0 % (n = 20) / 45,0 % (n = 20, IC 95 % [25,8 ; 65,8]) ; rule et random.
9. Kahneman, conférence Nobel 2002 (Système 1/2 ; pari 50 % +150 $ / −100 $, EV +25 $ refusé), nobelprize.org.
10. Kahneman & Tversky, « Prospect Theory », *Econometrica* 47, 1979 (aversion à la perte, pente ×2–2,5). DOI 10.2307/1914185.
11. Tversky & Kahneman, *Judgment of Uncertainty*, 1992. DOI 10.1007/BF00122574.
12. Baron & Hershey, « Outcome bias », *JPSP* 54(4), 1988. DOI 10.1037/0022-3514.54.4.569.
13. Gigerenzer & Edwards, « Probability and facts — the mammography example », *BMJ* 327, 2003 (7/77 ≈ 9 % ; médecins ~50 %). PMC200816.
14. Awad et al., « The Moral Machine experiment », *Nature* 563, 2018 (40 M de décisions, 233 pays). DOI 10.1038/s41586-018-0637-6.
15. Beck, *Risk Society*, Suhrkamp 1986 / Sage 1992 (concept de société du risque — aucune citation verbatim utilisée).
16. Mythen, *Risk Analysis* 2021, DOI 10.1111/risa.13159 (formulation « biens → bads » attribuée, à vérifier sur papier).
17. SEP, « Pascal's Wager » (risque vs incertitude), plato.stanford.edu.
18. Anderson, TED2016 (through-line, une seule idée majeure) ; guide TEDx « Prepare speakers » (une idée par slide, répéter le takeaway).
19. Donnelly, TEDGlobal 2005 (Sally Clark, « one in 73 million » — confusion des conditionnelles).
20. `docs/recherche_presentation.md` — brief de recherche amont (méthode, URLs, points non vérifiés §8).
