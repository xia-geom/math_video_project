# De la capsule au cahier

Le [répertoire de pratique](../curriculum/catalogue-videos.tex) accompagne
l’édition du 6 novembre 2026. Pour chaque capsule, il propose une première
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
Les énoncés et les réponses du manuel et du cahier sont inchangés.

## Contenu retravaillé dans les scènes

| Capsules | Ancrage dans le cours | Ce que l’étudiant peut vérifier |
| --- | --- | --- |
| 01 | Manuel 2.1, cahier 2.1 A | Distinguer le signe du coefficient et celui de la valeur substituée. Le degré total vaut 3 et la valeur au point (2, −1) vaut −15. La lettre Q distingue cet exemple du polynôme à une variable tracé ensuite. |
| 06 | Manuel 4.1–4.2, cahier 4.5 A | Comprendre le rôle du coefficient non nul. Retirer les carrés des entrées révèle une suite de pas 4. Le modèle obtenu reproduit les cinq observations. |
| 16 | Manuel 6.1 | Déduire le facteur d’une demi-heure, puis passer des puissances rationnelles aux exposants réels. L’existence et l’unicité du prolongement continu sont admises. |
| 18–19 | Manuel 7.2–7.4 | Relier chaque division à des groupes de même taille. Compter la sélection vide et distinguer l’ordre d’un comité des étiquettes invisibles d’un mot. |
| 22–24 | Manuel 9.2 et 9.8, cahier 9.8 B, manuel et cahier 10.5 | Déduire le milieu d’un demi-déplacement, introduire le produit scalaire en coordonnées et vérifier l’appartenance à un plan. Quand la somme imposée passe de 4 à 6, le paramètre passe de 1/2 à 3/2. |
| 25–27 | Sections 11.1, 11.3–11.4 et 12.5 | Lire une entrée de matrice, comparer les ordres de composition, expliquer une puissance par une transformation répétée et vérifier l’inverse par multiplication. |
| 28–30 | Cahier 12.2, 12.6, 12.8 et 13.2–13.3 | Éliminer les deux inconnues à tour de rôle. Distinguer les colonnes de Cramer. Justifier la borne 14 en additionnant les contraintes et vérifier où elle est atteinte. |
| 31–33 | Cahier 14.2 B, 15.1 B, 15.2 A et 15.3 A | Distinguer le point du cercle et celui du graphe. Choisir la tangente pour une hauteur et reconnaître l’angle compris pour calculer le côté opposé. |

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
