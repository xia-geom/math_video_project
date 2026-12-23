# MAT0339 — Épreuves d’entraînement du 23 décembre 2026

**Dossier de travail réservé à l’équipe enseignante.** Il contient des corrigés. Les énoncés et les réponses sont reproductibles à partir du dépôt public. Utiliser cette banque pour la pratique. Pour une évaluation confidentielle, préparer de nouvelles questions en dehors du dépôt public.

## Choisir le bon fichier

- Dans `01-sujets-entrainement`, choisir la série A, B ou C et le numéro d’examen.
- Dans `02-corriges-enseignants`, prendre le corrigé de même série, de même numéro et de même variante. Ne jamais distribuer le dossier complet aux étudiants.
- Les recueils `trois_examens` contiennent les trois épreuves de base de la même série. La troisième porte sur les chapitres 13 à 16 et l’annexe A.
- Si le cours inclut les nombres complexes au lieu des modèles sinusoïdaux, prendre **l’examen 3 complet** dans `variante-complexes` et le corrigé correspondant. La question 5 remplace celle sur la sinusoïde et vaut toujours 15 points. Elle évalue le quotient, l’argument, la forme trigonométrique et une rotation, sections 17.2 à 17.6 du manuel. Les quatre premières questions et le rappel cumulatif de 20 points restent identiques.

Chaque épreuve comporte six questions sur 100 points. Prévoir provisoirement 120 minutes pour chacune des deux premières épreuves et 150 minutes pour la troisième. La durée, les outils autorisés, le programme effectivement enseigné et l’équivalence des difficultés restent à confirmer. Aucune validation institutionnelle ni publication ne découle de cette compilation.

## Historique et contrôles

Les copies de base conservent les questions, solutions et barèmes du 10 octobre 2026. Dans les trois séries, la portée et les renvois de l’examen 3 tiennent compte du transfert des anciennes sections 17.1 à 17.8 vers A.1 à A.8. Les sources datées restent intactes.

Depuis la racine du dépôt, lancer `python3 books/mat0339/scripts/build_practice_exams.py` avec LaTeX, Poppler et pypdf. Le résultat local se trouve dans `books/mat0339/dist/exams/2026-12-23/`. Les tests vérifient les appariements, les points et les calculs ciblés. Dans le dossier produit, `shasum -a 256 -c SHA256SUMS` contrôle les fichiers. Ces contrôles techniques ne mesurent ni la charge de travail en classe ni la difficulté relative des variantes.

Les conditions d’utilisation des documents pédagogiques sont consignées dans `books/mat0339/NOTICE.md`. La vente et l’utilisation commerciale du manuel sont interdites.
