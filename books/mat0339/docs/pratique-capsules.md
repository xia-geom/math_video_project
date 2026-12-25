# De la capsule au cahier

Le [répertoire de pratique](../curriculum/catalogue-videos.tex) accompagne
l’édition du 25 décembre 2026. Pour chaque capsule, il propose une première
action à effectuer sur papier. Par exemple, avant de remplacer une colonne
dans la règle de Cramer, on peut cacher le calcul, nommer l’inconnue et
indiquer la colonne à conserver. On vérifie ensuite le couple dans les deux
équations de départ.

## Correspondances et limites

Les 73 pistes sont rattachées aux identités existantes dans la
[carte du livre](../curriculum/video-map.json). Les questions de section et
de synthèse servent parfois à appliquer la méthode avec d’autres données.
Ainsi, l’exemple du manuel en 12.5 et l’exercice 12.5 A du cahier utilisent
deux matrices différentes. Les capsules sur l’aire du disque et la notation
sigma proposent chacune une question autonome.

Les identifiants historiques de mouvement circulaire sont conservés. Le
répertoire et le catalogue affichent l’annexe A pour les capsules 55, 57 et
72. Le chapitre 17 sur les nombres complexes reste sans capsule dédiée.
Le [relevé des corrections](corrections-mathematiques-decembre.md) précise les énoncés et les réponses modifiés en décembre.

## Contenu retravaillé dans les scènes

| Capsules | Ancrage dans le cours | Ce que l’étudiant peut vérifier |
| --- | --- | --- |
| 01 | Manuel 2.1, cahier 2.1 A | Distinguer le signe du coefficient et celui de la valeur substituée. Le degré total vaut 3 et la valeur au point (2, −1) vaut −15. La lettre Q distingue cet exemple du polynôme à une variable tracé ensuite. |
| 02–05 | Cahier 2.4 A, 1.4 C, 1.2 B et 3.1 B | Vérifier de quel côté de la borne une inéquation est vraie, conserver la valeur absolue en extrayant un carré, distinguer le signe de la base et celui du résultat, puis croiser deux conditions de domaine. |
| 06 | Manuel 4.1–4.2, cahier 4.5 A | Comprendre le rôle du coefficient non nul. Retirer les carrés des entrées révèle une suite de pas 4. Le modèle obtenu reproduit les cinq observations. |
| 07–09 | Cahier 3.7, 3.8 et 3.4 | Distinguer un extremum local du maximum global, déterminer quelle règle s’applique à une frontière et conserver le domaine du quotient après simplification. |
| 10–11 | Cahier 3.4 et 3.5 | Calculer les composées dans les deux sens. Restreindre une parabole à une branche avant d’inverser la correspondance. |
| 12–15 | Cahier 4.3 B, 5.3 A, 4.2 A et 5.1 B | Relier un minimum strictement positif à l’absence de racine réelle, interpréter les multiplicités, compléter géométriquement le carré, puis distinguer un trou d’une asymptote. |
| 16 | Manuel 6.1 | Déduire le facteur d’une demi-heure, puis passer des puissances rationnelles aux exposants réels. L’existence et l’unicité du prolongement continu sont admises. |
| 17 | Cahier 7.1 C | Lire dans un arbre pourquoi trois premiers choix suivis chacun de quatre possibilités donnent douze résultats. |
| 18–19 | Manuel 7.2–7.4 | Relier chaque division à des groupes de même taille. Compter la sélection vide et distinguer l’ordre d’un comité des étiquettes invisibles d’un mot. |
| 20–21 | Cahier 8.1 A et 9.1 A | Choisir les issues élémentaires d’un modèle de probabilité et distinguer les coordonnées d’un point de celles d’un déplacement. |
| 22–24 | Manuel 9.2 et 9.8, cahier 9.8 B, manuel et cahier 10.5 | Déduire le milieu d’un demi-déplacement, introduire le produit scalaire en coordonnées et vérifier l’appartenance à un plan. Quand la somme imposée passe de 4 à 6, le paramètre passe de 1/2 à 3/2. |
| 25–27 | Sections 11.1, 11.3–11.4 et 12.5 | Lire une entrée de matrice, comparer les ordres de composition, expliquer une puissance par une transformation répétée et vérifier l’inverse par multiplication. |
| 28–30 | Cahier 12.2, 12.6, 12.8 et 13.2–13.3 | Éliminer les deux inconnues à tour de rôle. Distinguer les colonnes de Cramer. Justifier la borne 14 en additionnant les contraintes et vérifier où elle est atteinte. |
| 31–33 | Cahier 14.2 B, 15.1 B, 15.2 A et 15.3 A | Distinguer le point du cercle et celui du graphe. Choisir la tangente pour une hauteur et reconnaître l’angle compris pour calculer le côté opposé. |
| 34–37 | Cahier 16.3 B et 15.1 A, deux activités autonomes | Vérifier la branche choisie pour une fonction trigonométrique réciproque, relier le demi-périmètre du disque à son aire, comparer les aires dans une preuve de Pythagore et développer une somme indicée. |

## Des exemples aux erreurs fréquentes

Les 36 capsules de diagnostic donnent un temps de recherche avant de montrer
la correction. Le repère du cahier désigne le point de départ. Certaines
questions finales modifient une hypothèse de l’exercice déjà résolu.

| Capsule | Ce qui change | Contrôle attendu |
| --- | --- | --- |
| 45 | Le quotient peut maintenant être nul. | Inclure −2, sans réintroduire 3 qui annule le dénominateur. |
| 52 | L’atelier doit fabriquer au moins une unité du second produit. | La borne passe de 10 à 9 et le couple (4, 1) l’atteint. |
| 57 | Le signe du terme temporel change dans la phase. | La propagation s’inverse. La célérité reste de 10 m/s. |
| 62 | « Au moins 10 » devient « plus de 10 ». | Trois couples sur 36 conviennent, donc la probabilité vaut 1/12. |
| 68 | Le vecteur directeur est remplacé par son opposé. | La composante signée change de signe et le projeté reste inchangé. |
| 72 | On observe le temps 8 entre le minimum et le maximum suivant. | La courbe remonte et passe par sa médiane de hauteur 9. |

## Contrôle et suite de la révision

Le contrôle `make -C books/mat0339 verify-video-map` relie les sections aux
sources LaTeX et vérifie l’existence des questions désignées. Il ne détecte
pas le remplacement d’un énoncé par un autre sous la même lettre.
Après une telle modification, comparer l’énoncé, la réponse brève, la piste
du répertoire et les étapes affichées et prononcées dans la scène.

Pour les prochaines étapes, vérifier les conditions de validité des
transformations algébriques et des fonctions, puis les hypothèses de
dénombrement et de probabilité. Pour les capsules d’erreurs fréquentes,
conserver un contre-exemple, une explication de l’erreur et une nouvelle
question qui permet de tester le raisonnement. Le renvoi à un exercice ne
suffit pas à attester la révision de toute une scène.

La compilation du répertoire et les aperçus muets permettent de contrôler
des références et des dispositions graphiques. L’écoute des nouvelles prises,
la synchronisation avec les figures et la validation des vidéos finales
restent à effectuer.


## Travailler hors ligne

Le [parcours de cette édition](revision-2026-12-25.md) ouvre le PDF sur la
question choisie, y compris quand elle continue sur la page suivante. Les
ateliers du guide permettent de retrouver l’aire d’un disque par découpage,
de changer l’indice d’une somme et de relier le produit par le nombre
imaginaire i à la matrice d’un quart de tour. Les sections du chapitre 17
permettent aussi de faire tourner le point de la couverture.
