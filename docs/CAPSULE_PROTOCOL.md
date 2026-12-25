# Protocole de présentation des capsules MAT0339

Le pilote est **Du cercle unité au sinus** (capsule 31, classe publique
`SineCurveUnitCircle`). Il donne un exemple concret des nouvelles consignes de
présentation et un format réutilisable pour les autres capsules.
Le [compte rendu du pilote](../reports/capsule_protocol/2026-12-16/REVIEW.md)
distingue les contrôles de code, l'aperçu encodé et la validation audio restante.

Les 73 scènes du catalogue activent ce profil. La capsule 31 le sélectionne
dans les appels de `tools/teaching_chapters.py`. Les autres utilisent l’attribut
de scène `capsule_protocol = True`, qui règle aussi les titres de contenu des
scènes dérivées de `TeachingScene`. Le profil historique demeure disponible
pour les projets extérieurs au cours.

La capsule 01 montre comment relier le plan à un exercice du cahier. La définition
du monôme précède les exemples et les contre-exemples. Les deux pages de
l’exercice 2.1 A séparent le degré total et l’évaluation au point donné.
La question finale change le signe de la deuxième coordonnée. Le premier
terme change de signe et le carré de la deuxième coordonnée reste égal à un.

## Composition et narration

| Séquence | Image | Audio |
| --- | --- | --- |
| Introduction | Le seul titre de la capsule, centré dans le cadre, en `#008100`. | Le titre uniquement. |
| Plan | « Plan de la capsule », vert et aligné à gauche ; liste numérotée des parties dans leur ordre. | « Dans cette capsule, nous allons… » puis tous les points du plan. |
| Contenu | Titres verts et alignés à gauche ; texte, formules et schémas en encre noire. | Explication progressive des notions et des animations. |
| Transitions | Le titre de la section à venir en vert. | Une phrase courte correspondant à cette section. |
| Pratique | « À vous » suivi de la question. Pour un nouveau problème, la correction apparaît sous l’énoncé. | Après la consigne d’un problème corrigé, laisser huit secondes de réflexion, puis expliquer le résultat. |
| Résumé | « À retenir », vert et aligné à gauche ; trois idées en liste à puces. | Commencer par « En résumé, … » et reprendre les idées affichées. |
| Outro | Signature de la Faculté des sciences, centrée, conservée dans la dernière image. | Silence après la fin de la synthèse. |

Conserver l'objectif dans les données de conception. La question de départ, le
plan ou la première explication doit faire comprendre ce que la personne va
apprendre dès que le titre a disparu.

## Du cahier à la capsule

Utiliser la [carte de pratique](../books/mat0339/docs/pratique-capsules.md)
pour retrouver la section du manuel et l’exercice du cahier. Vérifier les
données de l’énoncé, les hypothèses, puis la réponse. Quand l’exercice est
déjà résolu à l’écran, on peut modifier une condition et demander ce qui change.
Dans la capsule 62, par exemple, passer de « au moins 10 » à « strictement
plus de 10 » oblige à retirer les trois couples dont la somme vaut 10.

Dans chaque capsule du catalogue, fournir à `play_lesson_closing`
une `PracticeSolution` avec le calcul, l’idée à retenir et son explication orale.
La question reste visible pendant la correction. Le journal enregistre la fin
de la consigne et la fin de la réflexion séparément. La correction reste
affichée au moins cinq secondes et jusqu’à la fin de sa narration.

Pour la capsule 31, comparer les angles π/2 et 5π/2. Ils correspondent au
même point du cercle unité et à deux points distincts du graphe du sinus.
Les deux ordonnées valent 1. Ce contrôle relie la lecture des hauteurs à
la périodicité.

## Texte du pilote

### Introduction

« Du cercle unité au sinus. »

### Plan affiché

1. Lire la hauteur sur le cercle.
2. Construire le graphe.
3. Reconnaître la période.
4. S'exercer sur deux angles.

### Plan parlé

« Dans cette capsule, nous allons lire la hauteur d'un point sur le cercle unité,
construire le graphe du sinus, reconnaître sa période, puis nous exercer sur
deux angles. »

La question « Comment un cercle dessine-t-il une vague ? » ouvre ensuite le
contenu pédagogique. Elle est distincte de la carte d'introduction.

### Synthèse affichée

- Sur le cercle unité, le sinus est la hauteur.
- Le graphe associe chaque angle à cette hauteur.
- Un tour complet répète les valeurs : période \(2\pi\).

### Synthèse parlée

« En résumé, sur le cercle unité, le sinus est la hauteur. Le graphe associe
chaque angle à cette hauteur. Un tour complet répète les valeurs : la période
est deux pi. »

## Choix de composition du pilote

Le PowerPoint mentionné dans les consignes n'a pas été consulté. Les choix
suivants complètent les consignes écrites et restent comparables au modèle
lorsqu'il sera disponible :

- Les titres des écrans de transition sont centrés ; les titres de contenu,
  du plan, de la pratique et de la synthèse sont alignés à gauche.
- La pratique est conservée, annoncée dans le plan et placée avant la synthèse.
- L'outro présente la seule signature facultaire, centrée, sans seconde annonce
  « Fin de la capsule ».
- La signature provient de l'asset déjà utilisé par le projet. C'est la
  [reconstruction vectorielle documentée](../assets/branding/FACULTY_SCIENCE_PROVENANCE.md),
  pas un nouveau fichier maître institutionnel ni une reproduction vérifiée du PPT.

La couleur des titres est indépendante de `INK` : une modification de titre
ne doit pas recolorer les formules ou les diagrammes. La marge de titre à gauche
est de 0,65 unité de scène. Les cartes gardent la protection contre les
débordements ; une phrase trop longue doit être raccourcie ou répartie sur des
lignes lisibles.

## Réutiliser le protocole

1. Partir de la source courante dans le catalogue et conserver sa classe publique.
2. Rédiger les parties réellement présentes et les annoncer toutes dans le plan.
3. Activer le profil sur l'ouverture, chaque frontière de chapitre et la clôture.
4. Une scène dérivée de `TeachingScene` peut activer le profil par l'attribut
   `capsule_protocol = True`. Pour les titres construits localement, employer
   `capsule_heading` et vérifier leur taille et leurs marges sur le rendu.
5. Vérifier que l'ouverture ne lit que le titre et que la synthèse commence par
   « En résumé ». Conserver les marqueurs de prononciation des lettres mathématiques.
6. Examiner un rendu de la capsule entière, notamment les mouvements autour des
   transitions, puis intégrer la narration révisée et ses sous-titres.

Les transitions qui interrompent un diagramme animé emploient toujours
`preserve_content=True`. Les mises à jour des objets sont suspendues pendant la
carte, puis leur état est restauré avant la poursuite de l'explication.

## Produire et vérifier le pilote

Utiliser le [runtime pédagogique existant](DEVELOPMENT.md). Depuis la racine,
un aperçu visuel explicite, sans synthèse vocale :

```sh
MANIM_DISABLE_VOICEOVER=1 python -m manim -ql \
  --media_dir review_artifacts/capsule_protocol_31/media \
  -o capsule_31_protocol_silent_preview \
  scenes/trigonometrie_fr/31_du_cercle_au_sinus_fr/31_du_cercle_au_sinus_fr_scene.py \
  SineCurveUnitCircle
```

Après intégration sur `main`, le workflow **Teaching layout and voice review**
accepte une sélection manuelle `narrated_review=true`, `numbers=31` pour la revue
narrée avec les identifiants Azure déjà configurés. Sa disponibilité effective
doit être vérifiée ; une absence de clés ne justifie pas une voix de substitution.
La sélection d'une capsule ne demande pas une nouvelle synthèse de toute la série.

Les contrôles doivent distinguer :

- le code et les régressions des fonctions communes ;
- les images effectivement encodées et les transitions examinées ;
- la présence d'une vraie piste audio, sa synchronisation et les sous-titres ;
- l'écoute et la validation pédagogique finale.

Un aperçu muet ne certifie pas la durée parlée. Les vidéos et caches restent hors
du Git source ; un rendu modifié doit être livré comme MP4 complet, accompagné
de ses sous-titres lorsqu'il est narré. Les anciens passages audio appropriés
peuvent être réutilisés avec leurs durées réelles ; les passages modifiés doivent
être régénérés puis réintégrés dans la scène.
