# Vérification des claims du brief — sources primaires lues

Date : 2026-12-10. Méthode : chaque source a été téléchargée et lue (PDF/HTML/API), pas
seulement résumée. Moteurs de recherche généralistes bloqués depuis cet environnement
(DuckDuckGo, searx, Google Books 429, HathiTrust/OpenLibrary anti-bot) ; les accès directs
(arXiv, PMC via Wayback, nature.com, Crossref, OpenAlex, Semantic Scholar, zbMATH, Wayback,
HAL) fonctionnent. Aucune affirmation ci-dessous ne repose sur une reformulation de seconde
main, sauf mention explicite.

| # | Claim | Verdict |
|---|---|---|
| 1 | Sajjad §7.1.2, « guessing » divise par ~3 | CORRIGÉ (citation exacte, mauvais solveur) |
| 2 | Beck, *Risikogesellschaft*, verbatim | NON VÉRIFIABLE (+ reformulation Mythen 2021 fournie) |
| 3 | Prénom de Kaye | CORRIGÉ → Richard |
| 4 | PAFG 2022, abstract 96,4 / 86,3 / 45,6 % | CONFIRMÉ |
| 5 | Moral Machine, 40 M décisions / 233 pays | CONFIRMÉ |
| 6 | Gigerenzer & Edwards, « seven of the 77 » + médecins | CONFIRMÉ, mais les deux exemples sont à ne pas apparier (CORRIGÉ sur ce point) |
| 7 | Kahneman, Problem 2 + facteur 2–2,5 | CONFIRMÉ (p. 461 et 462) |
| 8 | Dempsey & Guinn, « 0.2 < ρ < 0.3 » | CORRIGÉ (p. 4, pas p. 5) |
| 9 | Kaye 2000, titre exact + verbatim « 2ⁿ » | Titre CONFIRMÉ ; provenance du verbatim CORRIGÉE |
| 10 | Source francophone récente | CONFIRMÉ (Interstices, 2025) |

---

## 1. Sajjad, arXiv:2212.10446, §7.1.2 — le passage sur le devinement

**Verdict : CORRIGÉ.** La citation existe mot pour mot, mais elle ne parle **pas** du
solveur CSP ni d'un « solveur expert » générique : elle parle du **CNN learner** de
l'auteur, au niveau **expert**.

Source : Muhammad Hamza Sajjad, *Neural Network Learner for Minesweeper*, Loughborough
University, 30 nov. 2022, `https://arxiv.org/abs/2212.10446` (PDF :
`https://arxiv.org/pdf/2212.10446v1`), §7.1.2 « Success rates », **page imprimée 47**
(page 52 du PDF), Figure 7.4.

Verbatim exact (p. 47) :

> « Guessing usually plays an important role in reaching the high success rates when
> solving minesweeper. Figure 7.4 shows the performance of the CNN learner when guessing
> was not allowed. It can be observed that removing the option of guessing drastically
> reduced the success rates. The harder the game is the more impact guessing made on the
> success rates. The intermediate mode had less than half of success rates as opposed to
> when guessing was allowed. The expert mode was the worst impacted, it approximately had
> the success rates decreased by a threefold. »

Ce qui est divisé par ~3 : le **win-rate du CNN learner en mode expert**, quand on lui
interdit de deviner. Repère chiffré : le même §7.1.2.1 (p. 49) indique que ce learner
atteint **21,5 %** en expert (devinement autorisé, après plus d'un million de parties) ;
le tiers de 21,5 % ≈ **7 %**. Le mode intermédiaire, lui, passe à « moins de la moitié »
(pas un tiers).

Conséquence pour le script : « interdire de deviner diviserait le win-rate expert par ~3 »
est faux tel quel. Formulation correcte : « chez Sajjad, si on interdit au solveur
neuronal de deviner, son win-rate expert est divisé par ~3 (21,5 % → ~7 %) ». Notre
`classic` est un solveur déterministe de type CSP : ce chiffre ne lui est pas attribuable,
et l'article n'énonce rien de tel pour les solveurs CSP.

Vérification annexe utile (le tableau §2 du brief) : §6.2.2 « Becerra's CSP solver »,
p. 43, donne bien « 91.25%, 75.94% and 32.90% » pour débutant / intermédiaire / expert.
Cette ligne du brief est juste.

## 2. Beck, *Risikogesellschaft*

**Verdict : NON VÉRIFIABLE** (aucune édition accessible en texte intégral depuis cet
environnement). Ne pas citer Beck en verbatim.

Ce qui a été tenté et ce que ça donne :
- archive.org, `risksocietytowar0000beck` (*Risk Society*, Sage 1992) et
  `lasocietedurisqu0000beck` (*La société du risque*, 2001) : prêt numérique, texte
  (`*_djvu.txt`) marqué `private=true`, recherche intra-ouvrage renvoyant
  « Item not available » (403).
- Open Library « search inside », HathiTrust (403 Cloudflare), Google Books API (429),
  Suhrkamp (Leseprobe : 404), DuckDuckGo/searx (anti-bot).

Reformulation de repli, à utiliser telle quelle et **attribuée à Mythen**, pas à Beck :
Gabe Mythen, « The Critical Theory of World Risk Society: A Retrospective Analysis »,
*Risk Analysis* 41(3), 2021, p. 533-543, DOI `10.1111/risa.13159` ; abstract (Crossref) :

> « The major hypothesis of author Ulrich Beck is that a fundamental shift has occurred in
> capitalist economies from a focus on the material production of goods to avoidance of
> “bads.” »

À l'oral : « Beck soutient — je cite ici la reformulation de Mythen (2021) et non Beck
lui-même — que l'on passe de la production des biens à l'évitement des “bads”. » Cela
impose de ne pas mettre de guillemets sur Beck. Note : le DOI du brief est correct, mais
la publication papier est 2021 (numéro 41(3)) pour une mise en ligne du 31 août 2018 —
écrire « Mythen 2021 » est défendable, préciser « (online 2018) » est plus sûr.

## 3. Prénom de Kaye : Richard, pas Sadie

**Verdict : CORRIGÉ → Richard Kaye.**

Preuves convergentes, toutes lues :

| Source | Ce qui est écrit |
|---|---|
| Crossref, `https://api.crossref.org/works/10.1007/BF03025367` | `given=Richard`, `family=Kaye` |
| OpenAlex, `https://api.openalex.org/works/doi:10.1007/BF03025367` | « Richard W. Kaye » (`raw_author_name` : Richard Kaye) |
| Semantic Scholar, `paper/DOI:10.1007/BF03025367` | auteur : « Richard Kaye » |
| zbMATH, Zbl 1052.68624 (`https://api.zbmath.org/v1/document/_search`) | « Kaye, Richard », code auteur `kaye.richard-w` |
| Page personnelle de l'auteur, `web.mat.bham.ac.uk/R.W.Kaye/minesw/ordmsw.htm` (Wayback) | « My original paper appeared under this title in the Spring 2000 issue of the Mathematical Intelligencer (volume 22 number 2, pages 9--15) », hébergée sous `R.W.Kaye` |
| Document compagnon de l'auteur, p. 1 | signé « Richard Kaye, School of Mathematics and Statistics, The University of Birmingham, R.W.Kaye@bham.ac.uk » |

D'où vient « Sadie » : l'article Wikipédia anglophone *Minesweeper (video game)*
(révision du 2026-11-23) écrit en prose « In 2000, **Sadie Kaye** published a proof that
*Minesweeper* is NP-complete… » alors que **son propre appel de note, dans le même
article, porte `first=Richard`** — contradiction interne. Par ailleurs « Sadie Kaye » est
une présentatrice de télévision de Hong Kong, personne distincte (article Wikipédia
dédié). Conclusion : erreur de Wikipédia, à ne pas propager.

À afficher : « Richard Kaye (2000) ». « R. Kaye » reste acceptable, mais inutile.

## 4. PAFG 2022, DOI 10.1016/j.knosys.2022.108630

**Verdict : CONFIRMÉ.** Abstract verbatim (les trois chiffres du brief sont exacts) :

> « … Secondly, this study proposes an artificial intelligence (AI) solver based on the
> obtained information on the board, called the ‘PAFG’ strategy, which stands for the
> primary reasoning, the advanced reasoning, the first action strategy, and the guessing
> strategy. … The experimental simulation of various configurations and the AI solver with
> PAFG strategy yielded a high-level winning rate of 96.4%, 86.3%, and 45.6% for the
> 9×9|10, 16×16|40, and 16×30|99 Minesweeper board configuration, which is comparable to
> the state of the art study. »

Référence : Chang Liu, Shunqi Huang, Na Gao, Mohd Nor Akmal Khalid, Hiroyuki Iida, *A
solver of single-agent stochastic puzzle: A case study with Minesweeper*,
*Knowledge-Based Systems* 246 (2022) 108630, `https://doi.org/10.1016/j.knosys.2022.108630`.

Réserves de méthode, à connaître : Crossref n'expose pas de champ `abstract` pour cet
article et ScienceDirect renvoie 403 depuis ici ; le texte ci-dessus provient de la copie
OpenAlex de l'abstract éditeur (`https://api.openalex.org/works/doi:10.1016/j.knosys.2022.108630`),
qui reproduit la ponctuation « 9×9|10 ». C'est cohérent avec le tableau du brief, mais
l'idéal est de comparer une dernière fois au PDF éditeur (CC BY-NC-ND) avant la soutenance.

## 5. Moral Machine, *Nature* 2018

**Verdict : CONFIRMÉ.** Abstract, source primaire (page éditeur
`https://www.nature.com/articles/s41586-018-0637-6`, métadonnées `citation_*`) :

> « To address this challenge, we deployed the Moral Machine, an online experimental
> platform designed to explore the moral dilemmas faced by autonomous vehicles. This
> platform gathered 40 million decisions in ten languages from millions of people in 233
> countries and territories. »

Référence : Edmond Awad, Sohan Dsouza, Richard Kim, Jonathan Schulz, Joseph Henrich, Azim
Shariff, Jean-François Bonnefon, Iyad Rahwan, « The Moral Machine experiment », *Nature*
**563**(7729), 2018, p. 59-64, DOI `10.1038/s41586-018-0637-6`.

Nuance à garder : « 40 million decisions … from millions of people in 233 countries and
territories ». Ce sont des **décisions**, pas des participants, et « 233 pays et
territoires ». La forme courte « 40 millions de décisions dans 233 pays » est acceptable ;
« 40 millions de personnes » serait faux.

## 6. Gigerenzer & Edwards, *BMJ* 2003 (PMC200816)

**Verdict : CONFIRMÉ pour les deux verbatims ; CORRIGÉ pour leur appariement.**

Référence : Gerd Gigerenzer & Adrian Edwards, « Simple tools for understanding risks: from
innumeracy to insight », *BMJ* 327(7417), 27 septembre 2003, p. 741-744, DOI
`10.1136/bmj.327.7417.741`, PMC200816 (PDF lu :
`https://www.ncbi.nlm.nih.gov/pmc/articles/PMC200816/pdf/bmj32700741.pdf`).

(a) **p. 742** — mammographie, le « 7 sur 77 » :

> « Only seven of the 77 women who test positive actually have breast cancer, which is one
> in 11 (9%). »

(b) **p. 741** — médecins, mais sur le **test Haemoccult / cancer colorectal**, pas sur la
mammographie :

> « The prevalence of cancer was 0.3%, the sensitivity of the test was 50%, and the false
> positive rate was 3%. The doctors were asked: what is the probability that someone who
> tests positive actually has colorectal cancer? The correct answer is about 5%. However,
> the doctors' answers ranged from 1% to 99%, with about half of them estimating the
> probability as 50% (the sensitivity) or 47% (sensitivity minus false positive rate). »

Conséquence : le brief (et l'accroche H) colle « mammographie 7/77 » et « médecins à
50 % » comme un seul exemple ; ce sont **deux exemples différents** du même article
(mammographie 7/77 ≈ 9 % ; colorectal, réponse correcte ≈ 5 %, réponses de 1 % à 99 %).
Soit on garde 7/77 seul, soit on assume les deux en les nommant. Les chiffres « 1 % à
99 % » et « la moitié à 50 % » sont exacts, à condition de dire « sur un test de
dépistage colorectal ».

(c) Bonus vérifié, **p. 743** (le « 25 % relatif » du brief) :

> « … absolute risk reduction of only one in 1000: of 1000 women who do not undergo
> mammography about four will die from breast cancer within 10 years, whereas out of 1000
> women who do three will die. »

## 7. Kahneman, conférence Nobel 2002

**Verdict : CONFIRMÉ**, avec pages. Source :
`https://www.nobelprize.org/uploads/2018/06/kahnemann-lecture.pdf`, « Maps of Bounded
Rationality », conférence du 8 décembre 2002.

**Page imprimée 461** (page 13 du PDF), Problem 2 verbatim :

> « Problem 2
> Would you accept this gamble?
> 50% chance to win $150
> 50% chance to lose $100
> Would your choice change if your overall wealth were lower by $100? »

et, même page :

> « There will be few takers of the gamble in Problem 2. The experimental evidence shows
> that most people will reject a gamble with even chances to win and lose, unless the
> possible win is at least twice the size of the possible loss (e.g., Tversky & Kahneman,
> 1992). »

**Page imprimée 462** (page 14 du PDF), le facteur 2–2,5 :

> « (3) Most important, the function is sharply kinked at the reference point, and
> loss-averse – steeper for losses than for gains by a factor of about 2–2.5 (Kahneman,
> Knetsch, & Thaler, 1991; Tversky & Kahneman, 1992). »

Attention au piège de citation : le texte attribue le facteur 2–2,5 à la pente de la
fonction de valeur (aversion à la perte), pas à l'exigence « gagner au moins deux fois
plus ». Ce sont deux énoncés voisins, tous deux exacts, mais distincts. L'espérance +25 $
du pari n'est pas écrite dans la conférence : c'est un calcul, à annoncer comme tel.

## 8. Dempsey & Guinn, arXiv:2008.04116

**Verdict : CORRIGÉ pour la page, CONFIRMÉ pour le contenu.**

Source : Ross Dempsey & Charles Guinn, « A Phase Transition in Minesweeper »,
`https://arxiv.org/abs/2008.04116` (PDF `https://arxiv.org/pdf/2008.04116`), §3 « Phase
Transition », **page 4** — et non page 5 comme l'écrit le brief. Figure 3 est en p. 5.

Verbatim (p. 4) :

> « We find that α rapidly declines to 0 roughly in the interval 0.2 < ρ < 0.3, and the
> decline is steeper at higher values of N. »

Autres occurrences du même intervalle, si besoin de repli : légende de la Figure 4 (p. 6)
« … until the phase transition at 0.2 < ρ < 0.3, at which point the SAT solver clearly
outperforms k-set search » ; et fin du §4 « Algorithmic Barriers » (p. 7) : « In the
interval 0.2 < ρ < 0.3, a Minesweeper player would benefit substantially from using
(k + 1)-set search over k-set search. »

Rappel de lecture : α est la **fraction de mines déductibles par inférence** (solveur
`INFERENCE`), pas un win-rate. Dire « au-delà de ρ ≈ 0,2–0,3, la part du plateau
déductible par inférence s'effondre vers 0 » — et non « les joueurs perdent ».

## 9. Kaye 2000, DOI 10.1007/BF03025367 — titre et « 2ⁿ »

**Verdict : titre CONFIRMÉ ; provenance du verbatim CORRIGÉE.**

Titre exact (Crossref, `https://api.crossref.org/works/10.1007/BF03025367`) :
« **Minesweeper is NP-complete** », *The Mathematical Intelligencer* **22**(2), 2000,
p. 9-15. Pas de point d'exclamation dans la notice éditeur. Kaye lui-même titre sa page
« Minesweeper is NP-complete! » et l'appel de note Wikipédia ajoute le « ! » : si on cite
avec le « ! », mieux vaut le signaler comme titre d'auteur. Identifiant zbMATH :
Zbl 1052.68624.

Le verbatim « 2ⁿ » **ne provient pas** de l'article du *Mathematical Intelligencer* (texte
payant, non consultable ici) mais du document compagnon de l'auteur, que j'ai lu
intégralement :

Richard Kaye, *Some Minesweeper Configurations*, University of Birmingham, 13 août 2000,
**p. 4**, note 2 :
`https://web.archive.org/web/20040401145904/http://web.mat.bham.ac.uk/R.W.Kaye/minesw/minesw.pdf`

> « I showed the ‘consistency problem for minesweeper’ is NP-complete. This says that to
> present knowledge there is no algorithm for Minesweeper much better [note 2] than simply
> checking all of the 2ⁿ or so possible ways the remaining mines can be distributed around
> the n uncovered squares. »

Note 2 de bas de page, exacte : « The phrase ‘much better’ has a technical meaning which I
won't go in to right here ».

Conséquence : la phrase est bien de Kaye, bien en 2000, et dit bien ce que le brief lui
fait dire — mais citez-la comme « Kaye, *Some Minesweeper Configurations*, 2000, p. 4 »
et non comme un extrait de l'article *Intelligencer*, dont je n'ai pas pu vérifier le
corps. En Q&A, c'est aussi le bon endroit pour la nuance co-NP : c'est le *consistency
problem* qui est NP-complet.

## 10. Source francophone récente

**Verdict : CONFIRMÉ** — une source lue et citable, adaptée à un public L3.

Yvan Le Borgne et David Renault, « Le bon joueur, le mauvais joueur : au-delà des
inconnues ? », *Interstices* (Inria), publié le **25 février 2025**,
`https://interstices.info/le-bon-joueur-le-mauvais-joueur-au-dela-des-inconnues/`
(rubriques : Algorithmes, Modélisation & Simulation, Jeu, Optimisation).

Pourquoi elle sert le talk : l'article part du « bat and ball » et de la distinction
**système 1 / système 2 de Kahneman**, puis étudie sur un jeu répété comment **séparer la
part de compétence de la part de chance** dans un score, avec la programmation dynamique
en solution optimale de référence. C'est exactement l'articulation du talk : le win-rate
mélange habileté et chance, le score d'une partie ne juge pas la décision. Extrait
d'ouverture utilisable tel quel :

> « Cette question classique a été posée à titre d'expérience à plusieurs centaines de
> personnes, pour discuter de ceux qui répondent 5 ou 10 cents […]. Ceux qui se trompent
> s'appuient souvent sur leur intuition, le système 1 selon le psychologue et économiste
> Daniel Kahneman, pour obtenir sans effort une réponse. »

Réserves : c'est de la médiation scientifique (comité éditorial Inria), pas un article à
comité de lecture — parfait comme ressource pour le public, à ne pas présenter comme une
référence académique. Aucune source francophone récente sur « société du risque » n'a pu
être vérifiée ici (HAL renvoie 0 sur la requête, moteurs bloqués) : pour la partie Beck,
s'en tenir au repli Mythen du point 2.

---

## Synthèse des corrections à appliquer au script

1. **Diviser par 3** : c'est le win-rate expert du **solveur neuronal** de Sajjad, pas
   celui d'un solveur CSP ni du nôtre (§7.1.2, p. 47 ; 21,5 % → ~7 %).
2. **Beck** : aucun verbatim. Citer Mythen 2021 (p. 533-543) et annoncer l'attribution.
3. **Kaye** : Richard (Crossref, OpenAlex, zbMATH, page de l'auteur). Wikipédia a une
   contradiction interne sur ce point.
4. **7/77 et les médecins à 50 %** : deux exemples différents du même article BMJ (p. 742
   vs p. 741). Ne pas les fusionner dans une seule accroche.
5. **Kahneman** : p. 461 pour le pari, p. 462 pour le facteur 2–2,5 ; +25 $ est un calcul,
   pas une citation.
6. **Dempsey & Guinn** : p. 4, pas p. 5 ; α = fraction déductible par inférence.
7. **« 2ⁿ »** : document compagnon *Some Minesweeper Configurations*, p. 4 (note 2).
8. Le tableau de win-rates du brief (91,25 / 75,94 / 32,90 en §6.2.2, p. 43) est exact.
