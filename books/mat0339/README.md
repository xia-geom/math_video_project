# MAT0339 — manuel, cahier, audit et banque d’examens

**Édition du 23 décembre 2026 pour relecture.** Le manuel et les deux cahiers comportent cinq parties, dix-sept chapitres et une annexe, soit 134 sections alignées. Les monômes et coefficients réels, les puissances réelles, les quotients de dénombrement et le cosinus avant le produit scalaire sont précisés. Le chapitre 17 présente désormais les nombres complexes, avec huit exercices en trois volets, trois problèmes de synthèse et leurs réponses. Le mouvement circulaire et tous ses exercices et réponses sont conservés dans l'annexe A.

La [migration documentée](docs/section-migration-2026-11-06.md) préserve les 126 identifiants historiques : `17.1` à `17.8` désignent toujours le mouvement circulaire, affiché `A.1` à `A.8`. Les nouvelles sections utilisent `complexes.1` à `complexes.8`, affichées `17.1` à `17.8`. Les index du manuel et du cahier font autorité pour distinguer identités et numéros imprimés. Les renvois vidéo historiques restent dirigés vers l'annexe; aucune capsule dédiée n'est associée au chapitre des complexes.

Les modifications, la correspondance manuel–cahier et les contrôles sont consignés dans [le rapport du 23 décembre](docs/revision-2026-12-23.md) et [le rapport du 6 novembre](docs/revision-2026-11-06.md). Les rapports du [17 octobre](docs/revision-2026-10-17.md) et du [10 octobre](docs/revision-2026-10-10.md) conservent les preuves des révisions précédentes. Les sources, une compilation réussie et une relecture pédagogique ne constituent pas la même preuve. Les PDF restent des documents de travail.

## Lire les documents

Les trois PDF locaux sont produits par `make all` dans `dist/` (répertoire ignoré par Git) :

- [Manuel](dist/MAT0339_manuel_2026-12-23.pdf).
- [Cahier étudiant](dist/MAT0339_cahier_etudiant_2026-12-23.pdf).
- [Cahier avec réponses](dist/MAT0339_cahier_reponses_2026-12-23.pdf).
- [Épreuves d’entraînement, corrigés et variantes pour le chapitre 17](exams/2026-12-23/README.md).
- [Parcours hors ligne et guide de pratique](docs/revision-2026-12-23.md).
- [Correspondance avec les capsules vidéo](curriculum/video-map.md).
- [De la capsule au cahier, répertoire étudiant des 73 vidéos](curriculum/catalogue-videos.tex).

Les [PDF du 5 septembre](releases/2026-09-05/), l'[audit du 6 septembre](audits/2026-09-06/RAPPORT_AUDIT.md) et la [banque d'examens initiale](exams/2026-09-06/README.md) restent conservés sans modification. Ils ne contiennent pas les corrections d'octobre.

Les réponses brèves du cahier ne sont pas un corrigé détaillé de chaque exercice. La banque d’examens est une proposition de travail : les durées, le découpage et l’équivalence de difficulté entre séries restent à valider pédagogiquement.

La [banque d’entraînement du 23 décembre](exams/2026-12-23/README.md) conserve les originaux d’octobre. Les copies de l’examen 3 renvoient à l’annexe A pour les sinusoïdes. Une variante remplace cette question par un exercice sur les nombres complexes. Les corrigés sont séparés des sujets. Les sources publiques excluent tout usage comme examen confidentiel.

## Organisation

```text
books/mat0339/
  sources/
    manual/                 # préambule, ouverture, conclusion, 17 chapitres et annexe A
    workbook/               # mêmes chapitres et annexe; étudiant ou avec réponses
  originals/2026-08/        # deux sources originales intégrales, conservées à l’identique
  curriculum/               # correspondances livre–cahier–capsules
  docs/                     # provenance, registre des modifications, relecture
  audits/2026-09-06/        # audit historique des PDF de septembre
  exams/2026-09-06/         # banque initiale archivée
  exams/2026-10-10/         # sujets et corrigés révisés, provenance et relecture
  exams/2026-12-23/         # guide des épreuves d’entraînement et des variantes
  scripts/                  # compilation et contrôles limités au livre
  tests/                    # régressions mathématiques ciblées
  integration_tests/        # contrôles explicites des renvois au catalogue vidéo
  releases/2026-09-05/      # trois PDF datés du manuel et du cahier
  build/                    # intermédiaires locaux, ignorés par Git
  dist/                     # dernières compilations locales, ignorées par Git
```

Les scènes, narrations, ressources vidéo et leurs scripts restent dans leurs répertoires existants. Les répertoires `releases/` contiennent uniquement des instantanés explicitement construits; ils ne signifient pas qu’une publication pédagogique a été approuvée.

## Modifier et compiler

Modifier uniquement les sources actives dans `sources/`. Les fichiers `originals/2026-08/` sont des archives, pas des copies de travail. Les environnements et couleurs sont définis dans le préambule de chaque document. Les dessins TikZ restent dans les chapitres; aucun fichier de police n’est distribué.

Prérequis : Python 3.11 ou ultérieur, `make`, `latexmk`, pdfLaTeX, `pdfinfo`, et une distribution TeX incluant le français, TikZ/PGFPlots, tcolorbox, newpx et Source Sans Pro. Aucune dépendance Manim, Azure ou réseau n’est nécessaire à la compilation du livre.

Les vérifications normales du livre utilisent uniquement la bibliothèque standard
Python et les sources du livre. Elles restent indépendantes du catalogue vidéo,
de PyYAML et de l'état des scènes.

Depuis la racine du dépôt :

```sh
make -C books/mat0339 verify   # archives, alignement, renvois et tests ciblés
make -C books/mat0339 all      # manuel + cahier étudiant + cahier avec réponses
make -C books/mat0339 verify-pdfs  # après all, vérifier les pages et les destinations
make -C books/mat0339 manual   # manuel seulement
make -C books/mat0339 student  # cahier sans réponses
make -C books/mat0339 answers  # cahier avec réponses brèves
```

La date commune figure dans `sources/edition.tex`; elle détermine les couvertures, les noms des sorties et la date fixe de compilation.

La compilation du manuel utilise `-no-shell-escape`, des sorties isolées et une date de contenu fixe. Les deux versions du cahier proviennent des mêmes chapitres. Les dates de contenu fixes ne garantissent pas un PDF identique entre versions différentes de TeX; le manifeste enregistre le moteur et les empreintes réelles.

`make -C books/mat0339 release` crée un nouvel instantané pour la date configurée et refuse d’écraser des PDF déjà archivés. Pour une révision ultérieure, choisir une nouvelle date d’édition, actualiser les métadonnées, les noms de sortie et les liens; ne pas supprimer l’ancien instantané pour contourner cette protection.

## Vérification et droits

La compilation réussie ne prouve pas la justesse de toutes les mathématiques. Les tests contrôlent des exemples identifiés, pas chaque exercice du cours. Les identifiants stables et la migration explicite maintiennent les renvois du cahier malgré le passage de l'ancien chapitre 17 à l'annexe A. Le registre `docs/issues.json` conserve les constats antérieurs et ajoute les corrections et les preuves du 17 octobre, du 6 novembre et du 23 décembre. Les rapports historiques restent inchangés. Les cartes vidéo attestent la présence de sources de capsules, pas une vérification de leurs rendus finaux.

Voir [la notice conservée du manuel](NOTICE.md) : le texte original interdit la vente et l’utilisation commerciale. La licence Apache du code vidéo ne remplace pas cette notice propre aux documents pédagogiques.

## Examens et correspondance vidéo

```sh
python3 books/mat0339/scripts/build_exams.py          # édition d’octobre
python3 books/mat0339/scripts/build_practice_exams.py # entraînement avec le manuel actuel
make -C books/mat0339 verify-video-map            # vérifier les index et leurs tests d'intégration
python3 books/mat0339/scripts/video_map.py --write # régénérer les deux documents
```

Les associations livre-vidéos utilisent les `lesson_id` stables du catalogue unifié. Les titres, numéros et chemins sont générés depuis ce catalogue. La carte n'est pas une dépendance de compilation des PDF.

`verify-video-map` est un contrôle explicite à exécuter après une modification de
la carte, du répertoire, de leur générateur ou du catalogue vidéo. Il exige le
dépôt complet et PyYAML dans l'environnement Python choisi; l'environnement de
revue existant convient.
Il vérifie les deux documents générés et les tests de `integration_tests/` contre
le catalogue et les scènes réels. Un catalogue absent ou invalide fait échouer
ce contrôle; aucune intégration requise n'est ignorée silencieusement. Ce contrôle
ne fait pas partie de `make verify` ni de la compilation du livre.

Le répertoire propose une piste de travail pour chacune des 73 capsules.
Il renvoie à 69 questions de section et à deux problèmes de synthèse du cahier.
La démonstration de l’aire du disque et la notation sigma ont chacune une activité autonome.
Le repère vert indique la question à essayer. Les colonnes de droite indiquent
séparément les lectures du manuel et du cahier. Un même sujet peut donner lieu
à deux questions différentes ou à deux approches d’une même question.

Le champ `practice` de chaque entrée de `catalogue_references` contient la piste
et, le cas échéant, une section et une lettre, ou un chapitre et un numéro de
synthèse. Le contrôle vérifie les questions dans les blocs LaTeX et résout les
identifiants historiques vers les numéros imprimés. Une relecture du sens de
la piste reste nécessaire si le contenu d’une question change.

Le répertoire LaTeX propose des repères de révision après le cours, sans lien de lecture,
chemin de fichier ni code QR. Il distingue les sections du manuel de celles du cahier.
Ses associations détaillées sont dans `catalogue_references` de la même carte JSON;
aucun titre ni numéro vidéo n'y est recopié. Une section doit exister dans l'index
et conserver son étiquette dans les sources. Les renvois sont ciblés et ne promettent
pas une couverture complète. La preuve de l'aire du cercle reste un complément du
chapitre 14; la notation sigma reste un complément transversal sans section dédiée.
Le [suivi pédagogique](docs/pratique-capsules.md) décrit les exemples retravaillés.
La [note initiale de correspondance](docs/catalogue-videos-2026-10-15.md)
documente le premier répertoire de 43 capsules.

Pour exporter une copie de travail, depuis la racine du dépôt :

```sh
mkdir -p review_artifacts/teaching_navigation/catalogue
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode \
  -output-directory=review_artifacts/teaching_navigation/catalogue \
  books/mat0339/curriculum/catalogue-videos.tex
```

Répéter la compilation si LaTeX signale des largeurs de tableau modifiées, puis
inspecter les pages. Le PDF reste dans les artefacts ignorés, sans modifier les
livres ni créer une nouvelle édition sous `releases/`.

L'assemblage des recueils d'examens nécessite `pypdf`. Si ce module se trouve dans un autre environnement Python, ajouter `--pdf-python /chemin/vers/python-avec-pypdf` à la commande de compilation des examens.

Les nouvelles compilations restent dans `dist/`; cette révision ne crée aucune publication ni livraison Drive.
