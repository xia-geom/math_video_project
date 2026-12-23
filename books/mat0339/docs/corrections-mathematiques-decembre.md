# Révision mathématique du manuel et du cahier

Le 23 décembre 2026, la relecture a rapproché les exercices, leurs réponses et les exemples des capsules. Les numéros des sections et des exercices sont conservés. Dans ce relevé, S désigne la synthèse de fin de chapitre.

## Trois contrôles à refaire avec les capsules

- **07 et 08, cahier 3.7 et 3.8.** Le tracé de la capsule 07 passe par les cinq points proposés dans les réponses. Vérifier que les deux zéros sont −2 et 3 et que la hauteur locale 2 est dépassée ailleurs. En 3.8, appliquer les deux règles de la capsule 08 à gauche et à droite de 2. On obtient un V de sommet (2, 1).
- **26, manuel 11.8.** Les deux parcours partent de (1, 2). Si le cisaillement précède le doublement de l’ordonnée, on arrive en (3, 4). Dans l’ordre inverse, on arrive en (5, 4). Le cahier 11.8 propose ensuite une rotation et un étirement pour vérifier le transfert de la méthode.
- **66, cahier 6.4 B et manuel 6.8.** Le radical porte sur les deux chiffres de 57. La racine négative donne un produit égal à 12 mais deux arguments négatifs. Vérifier chaque logarithme séparément.

## Correspondance des corrections

| Manuel | Cahier | Changement |
| --- | --- | --- |
| 1.6, 2.2, 2.6 | Réponses 1.6, 2.2, 2.6 | Caractériser les égalités par un produit nul, comparer les domaines des fractions et préciser la réversibilité du carré. |
| 3.5 à 3.8 | Énoncé 3.7 A, réponses 3.5 à 3.8 | Vérifier les deux compositions, distinguer les valeurs locales et globales, construire deux fonctions passant par les mêmes trois points. Le manuel 3.7 précise le rôle du voisinage. |
| 4.1 à 4.5, 5.4 | Énoncé 4.5 C, réponses 4.1 à 4.3, 4.5, 5.4 | Donner le point d’intersection et les caractéristiques des paraboles. Exiger un pas constant pour comparer les rapports. Détailler les intervalles de signe de la fraction. |
| 6.3 et 6.8 | Énoncés 6.3 C et 6 S1, réponses 6.3, 6.4 et 6 S | Conserver les valeurs négatives de z dans le logarithme de son carré grâce à la valeur absolue. Distinguer une identité d’une égalité occasionnelle. Séparer le seuil de 12,11 ans du relevé en fin de treizième année. |
| 8.1 à 8.4, 8.7 | Hypothèses du chapitre 8, énoncés 8.3 et 8.7, réponses 8.2 à 8.4, 8.7 et 8 S | Définir le tirage uniforme, les lancers indépendants et le conditionnement sur un événement de probabilité positive. Expliquer le décompte des couples et la règle d’arrêt des lancers. |
| 10 et 11.4, 11.8 | Réponses 10 S3, 11.4, 11.8 et 11 S, énoncé 11 S1 | Vérifier le point d’intersection, justifier la puissance d’un cisaillement par son action répétée, imposer la linéarité et comparer les compositions sur les mêmes coordonnées. |
| 12.2, 12.6, 12.9 | Réponses correspondantes | Indiquer l’opération inverse, le nombre de déterminants et les étapes d’élimination. |
| 13.3, 13.4 et 13.7 | Réponses 13.3 et 13 S2 | Énumérer les cas entiers réalisables par valeur de x. Un côté optimal appartient à la droite de niveau extrême. Le parallélisme seul ne suffit pas. |
| 15.2 à 15.4 | Réponses 15 S2 et S3 | Compléter le choix de la loi, préciser les conditions du cas SSA, associer les deux angles aux sommets du dessin et vérifier l’aire par deux bases. |
| 16.6 | Énoncé 16.7 A, réponses 16.7 et 16 S1 | Montrer pourquoi le départ sur la médiane exige un sens de variation. Placer les flèches entre les sommets des courbes. Distinguer les cas limites sur le cercle et expliciter les solutions sur une période. |

## Vérification reproductible

Depuis le répertoire du livre, lancer la commande suivante.

```sh
python3 -m unittest discover -s tests -p test_mathematics_december.py
```

Les huit contrôles recalculent des résultats et vérifient leur présence dans les sources. Ils fonctionnent hors ligne, sans importer les scènes. La correspondance avec les capsules repose sur les exemples écrits dans les scènes. Le son et la synchronisation des vidéos demandent un contrôle séparé.
