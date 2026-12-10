# Recherche amont — présentation 10 min (brief sourcé)

Date : 2026-12-10. Méthode : sources primaires ouvertes et lues ( moteurs de recherche
bloqués par anti-bot depuis l'env. : arXiv, Wayback, Crossref, PMC, SEP, nobelprize.org,
ted.com). Ce qui n'a pas pu être vérifié est signalé en §8.

## 1. Démineur et complexité

- **Kaye 2000** : « Minesweeper is NP-complete », *Mathematical Intelligencer* 22(2),
  p. 9-15, DOI 10.1007/BF03025367. Prénom confirmé **Richard** (Crossref/OpenAlex/zbMATH —
  voir docs/verification_claims.md §3). Verbatim utile : « to present knowledge
  there is no algorithm for Minesweeper much better than simply checking all of the 2ⁿ
  or so possible ways the remaining mines can be distributed ». Nuance Q&A : la
  littérature reformule le problème d'inférence comme co-NP-complet (Dempsey & Guinn
  2020, arXiv:2008.04116) ; Scott, Stege & van Rooij 2011 : « Minesweeper May Not Be
  NP-Complete but Is Hard Nonetheless » (DOI 10.1007/s00283-011-9256-x). La dureté n'est
  pas contestée. De Bondt (arXiv:1204.4659) : trouver le coup optimal est PP-difficile,
  PSPACE-complet avec probabilité infinitésimale.
- **Transition de phase (meilleur slide)** : Dempsey & Guinn, « A Phase Transition in
  Minesweeper », FUN 2021, arXiv:2008.04116, p. 4 : au-delà d'une densité ρ ≈ 0,2–0,3,
  la fraction de mines déductibles par inférence tombe à 0. Louf 2025 (arXiv:2506.01634)
  : version prouvée, solubilité non monotone. **Le niveau expert (20,6 % de densité)
  est placé exactement dans la fenêtre d'effondrement** — ce n'est pas une question de
  talent. Densités : débutant 9×9/10 = 12,3 %, intermédiaire 16×16/40 = 15,6 %,
  expert 16×30/99 = 20,6 %.

## 2. Win-rates (chiffres exacts)

| Solveur | 9×9/10 | 16×16/40 | 16×30/99 | Source |
|---|---|---|---|---|
| CSP Becerra 2015 | 91,25 % | 75,94 % | 32,90 % | Sajjad, arXiv:2212.10446 §6.2.2 |
| PAFG 2022 (SOTA publié) | 96,4 % | 86,3 % | **45,6 %** | DOI 10.1016/j.knosys.2022.108630 |
| Notre `classic` | 96,7 % (n=30) | 85,0 % (n=20) | **45,0 % (n=20), IC95 % [25,8 ; 65,8]** | `docs/benchmarks.md` |

- Notre solveur est statistiquement indistinguable du SOTA publié (45,0 vs 45,6).
- **Aucun plafond théorique prouvé** : ne jamais dire « 45 % est le max ».
- Piège : les solveurs ne jouent pas tous la même variante (premier coup sûr ou non) ;
  ne pas comparer sans vérifier la convention.
- Effet du devinement (Sajjad §7.1.2, p. 47) : **pour le solveur neuronal** de Sajjad,
  interdire de deviner divise le win-rate expert par ~3 (21,5 % → ~7 %) — ce chiffre ne
  concerne PAS un solveur CSP déterministe comme le nôtre. Par construction, toutes les
  défaites de notre `classic` sont des guesses (aucune information ne tranchait).

## 3. Structure d'un talk de 10 min (sources TED/TEDx)

- Chris Anderson, TED2016 (7:46) : une seule idée majeure (through-line) ; donner une
  raison de s'intéresser (curiosité = combler un « knowledge gap ») ; construire avec
  des concepts connus ; « who does this idea benefit ? ».
- Guide TEDx « Prepare speakers » : intro/milieu/fin clairs ; une idée par slide, pas de
  « headline + bullets » ; répéter jusqu'à ce que ça semble trop répété.
- Modèles : Donnelly 2005 (jury/statistiques, 21 min), Slavin 2011 (algorithmes),
  Gilbert 2005 (démo participative), Duarte 2011 (ce qui est / ce qui pourrait être).
- Structure 10 min proposée : hook 0:00-0:45 → promesse 0:45-1:30 → démo live
  1:30-3:30 → Kaye + transition de phase 3:30-6:00 → transfert sociétal 6:00-8:30 →
  takeaway 8:30-9:30 → dernière image 9:30-10:00. Prévoir secours si panne (capture 20 s).

## 4. Philosophie / société du risque

- **Beck**, *Risk Society* (Suhrkamp 1986 / Sage 1992) : shift de la production de biens
  vers l'évitement des « bads » (formulation attribuée à Mythen 2021, *Risk Analysis*,
  DOI 10.1111/risa.13159 — PAS une citation verbatim de Beck, à vérifier sur papier).
- **SEP « Pascal's Wager »** : décision sous risque (probabilités subjectives) vs sous
  incertitude (aucune probabilité) — le démineur fait exactement cette distinction.
- **Kahneman, conférence Nobel 2002** (PDF nobelprize.org) : Système 1/2 (Stanovich &
  West) ; pari 50 % +150 $ / −100 $ (EV +25 $) refusé par la majorité ; aversion à la
  perte, pente ×2–2,5. Pont : refuser ce pari = refuser un coup à espérance positive,
  comme au démineur ou à l'assurance.
- **Moral Machine** (Awad et al., *Nature* 563, 2018, DOI 10.1038/s41586-018-0637-6) :
  40 M de décisions morales collectées dans 233 pays — la société tranche sans preuve.
- **Médecine = démineur** (Gigerenzer & Edwards, *BMJ* 327, 2003, PMC200816) :
  P(cancer | test+) = 7/77 ≈ 9 % ; médecins interrogés : réponses de 1 % à 99 %, la
  moitié à ~50 % ; « 25 % de réduction relative » = 1 femme sur 1000 en absolu.
- **Biais de résultat** (Baron & Hershey, *JPSP* 54(4), 1988, DOI
  10.1037/0022-3514.54.4.569) : on juge la décision sur le résultat même en sachant
  qu'il ne faut pas — « 45 % de win-rate = se trompe 60 % du temps » est exactement
  cette erreur. Annie Duke : « resulting » (formule attribuée, livre non ouvert ici).
- **Donnelly / Sally Clark** : « one in 73 million » — confusion P(preuve|innocence) /
  P(innocence|preuve), même erreur que P(mal joué | perdu).

## 5. Pédagogie des probabilités

1. Win-rate mesure les parties, pas les décisions (biais de résultat).
2. Confusion des conditionnelles (7/77 vs 9 %).
3. Insensibilité à la taille d'échantillon (Kahneman, verbatim Nobel) : notre 45,0 % sur
   n=20 a un IC à 95 % de [25,8 % ; 65,8 %] — slide d'honnêteté mémorable.
4. Fréquences naturelles (Gigerenzer) : afficher « 9 gagnées sur 20, dont 4 perdues sur
   un 50/50 » plutôt que « 45 % ».
5. Décomposition : les défaites de notre solveur = clics sans information (pas des
   erreurs) ; chez le solveur neuronal de Sajjad, interdire de deviner divise le win-rate
   expert par ~3 (21,5 % → ~7 %). Le win-rate mesure la difficulté du monde, pas la
   qualité de la pensée.

## 6. Accroches proposées (8)

A. Main levée « perdu en ayant bien joué » (15 s) · B. « le meilleur solveur du monde
perd 55 % des parties, et c'est une bonne nouvelle » (20 s) · C. 50/50 en direct à
l'écran (30 s) · D. le quatuor médecin/juge/voiture/joueur (25 s) · E. le pari
+150/−100 participatif (30 s) · F. Kaye 2000 (20 s) · G. l'aveu « je ne sais pas »
(20 s) · H. mammographie 7/77 et les médecins à 50 % (25 s, réserve milieu de talk).

Recommandation : **B ou C** en ouverture, **H** en réserve.

## 7. Sources

Kaye 2000 (DOI 10.1007/BF03025367) ; Kaye PDF compagnon (Wayback mat.bham.ac.uk) ;
Scott et al. 2011 (DOI 10.1007/s00283-011-9256-x) ; de Bondt arXiv:1204.4659 ;
Dempsey & Guinn arXiv:2008.04116 ; Louf arXiv:2506.01634 ; PAFG DOI
10.1016/j.knosys.2022.108630 ; Sajjad arXiv:2212.10446 ; Anderson TED2016 ;
guide TEDx prepare-speakers ; Duarte TEDxEast 2011 ; Donnelly TEDGlobal 2005 ; Slavin
TED2011 ; Gilbert TED2005 ; Beck 1986/1992 ; Mythen 2021 DOI 10.1111/risa.13159 ;
SEP Pascal's Wager (plato.stanford.edu) ; Kahneman Nobel 2002 (PDF) ; Kahneman &
Tversky Econometrica 1979 DOI 10.2307/1914185 ; Tversky & Kahneman JRU 1992 DOI
10.1007/BF00122574 ; Baron & Hershey JPSP 1988 DOI 10.1037/0022-3514.54.4.569 ;
Awad et al. Nature 2018 DOI 10.1038/s41586-018-0637-6 ; Gigerenzer & Edwards BMJ 2003
(PMC200816) ; Gigerenzer et al. PSPI 2007 DOI 10.1111/j.1539-6053.2008.00033.x.

## 8. Non vérifié — à contrôler avant la soutenance

1. Citation verbatim de Beck (édition papier requise).
2. Chiffres d'assurance (aucune source fiable trouvée) : traiter conceptuellement.
3. Prénom de Kaye : **Richard** (confirmé, docs/verification_claims.md §3).
4. « 45 % = plafond » : faux, résultat empirique sans borne prouvée.
5. Notre solveur est à 45,0 % (SOTA), pas « ~30 % » (30 % = CSP classique 32,9 %).
