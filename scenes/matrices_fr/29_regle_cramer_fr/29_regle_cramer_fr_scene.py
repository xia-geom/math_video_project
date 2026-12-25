"""S05 — Cramer's rule in dimension two, including the singular case."""
from manim import BLACK, WHITE, MathTex, Tex, Text, config

from tools import tts
from tools.expanded_teaching import ExpandedTeachingScene as TeachingScene
from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)
MATRIX = ((2, 1), (1, -1))
RHS = (5, 1)


def determinant(matrix):
    if len(matrix) != 2 or any(len(row) != 2 for row in matrix):
        raise ValueError('A two-by-two matrix is required.')
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def cramer(matrix, rhs):
    from fractions import Fraction
    if len(rhs) != 2:
        raise ValueError('Two right-hand-side entries are required.')
    d = determinant(matrix)
    if d == 0:
        raise ValueError('Cramer requires a nonzero determinant.')
    dx = determinant(((rhs[0], matrix[0][1]), (rhs[1], matrix[1][1])))
    dy = determinant(((matrix[0][0], rhs[0]), (matrix[1][0], rhs[1])))
    return Fraction(dx, d), Fraction(dy, d)


LESSON_TITLE = 'Règle de Cramer'
LESSON_OBJECTIVE = 'Résoudre un système par déterminants\net reconnaître les limites de la règle.'
CHAPTERS = ('Système et condition', 'Remplacer une colonne', 'Vérifier et traiter le cas nul', 'S’entraîner et vérifier')


class RegleCramerFR(TeachingScene):
    capsule_protocol = True

    def _chapter_narration(self, spoken):
        if self.silent:
            from contextlib import nullcontext
            return nullcontext()
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def _finish_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            ('Cramer exige un déterminant non nul.', 'Remplacer la colonne de l’inconnue recherchée.', 'Vérifier la solution dans le système initial.'),
            r'2x+y=5,\qquad x-y=4,\qquad D=-3',
            'Quelle colonne remplacer pour trouver y ? Calculez sa valeur.',
            recap_spoken=(
                'En résumé, la règle de Cramer exige un déterminant non nul. Remplacez uniquement la colonne '
                'de l’inconnue cherchée par les seconds membres. Vérifiez les deux valeurs dans le système de '
                'départ.'
            ),
            practice_spoken=f'Le second membre de la deuxième équation vaut quatre. Le déterminant des coefficients reste égal à moins trois. Quelle colonne faut-il remplacer pour calculer {tts.char("y")} ? Combien vaut cette inconnue ?',
            solution=PracticeSolution(
                formula=r'D_y=\begin{vmatrix}2&5\\1&4\end{vmatrix}=8-5=3,\qquad y=\frac{3}{-3}=-1',
                insight='La colonne de x reste en place. On remplace celle de y.',
                spoken=f'Pour calculer {tts.char("y")}, remplacez la deuxième colonne par cinq et quatre. Le nouveau déterminant vaut huit moins cinq, donc trois. En divisant trois par moins trois, on retrouve moins un.',
            ),
            narration=self._chapter_narration,
        )

    def construct(self):
        self.setup_narration()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons vérifier la condition d’application de la règle de Cramer, remplacer une colonne, traiter le cas du déterminant nul, puis nous exercer.',
                             narration=self._chapter_narration)
        a = self.panel(self.formula(r'\begin{cases}2x+y=5\\x-y=1\end{cases}', 40))
        b = self.formula(r'\begin{pmatrix}2&1\\1&-1\end{pmatrix}\begin{pmatrix}x\\y\end{pmatrix}=\begin{pmatrix}5\\1\end{pmatrix}', 38)
        self.new_page('Résoudre avec des déterminants', a, b)
        self.explain('Nous cherchons un couple qui satisfait simultanément les deux équations.', a, hold=3)
        self.explain('Les coefficients forment la matrice du système. On conserve l’ordre des inconnues et l’ordre des équations.', b, hold=4)

        a = self.panel(self.formula(r'D=\begin{vmatrix}2&1\\1&-1\end{vmatrix}=2(-1)-1(1)=-3', 38))
        b = self.words('Déterminant non nul : une solution unique.')
        self.new_page('Vérifier la condition avant de diviser', a, b)
        self.explain('Le déterminant vaut le produit de la diagonale principale moins le produit de l’autre diagonale. Ici, il vaut moins trois.', a, hold=4)
        self.explain('Il est non nul. La règle de Cramer s’applique et le système possède une solution unique.', b, hold=3)

        play_chapter_outline(self, CHAPTERS, 1,
                             'Remplacer une colonne. Calculons chaque inconnue en remplaçant sa colonne.',
                             narration=self._chapter_narration)

        a = self.panel(self.formula(r'D_x=\begin{vmatrix}5&1\\1&-1\end{vmatrix}=-6', 42))
        b = self.formula(r'x=\frac{D_x}{D}=\frac{-6}{-3}=2', 42)
        self.new_page('Pour x : remplacer la première colonne', a, b)
        self.explain('Pour calculer x, remplaçons la colonne de ses coefficients par le second membre. L’autre colonne ne change pas.', a, hold=4)
        self.explain('Ce nouveau déterminant vaut moins six. En le divisant par le déterminant initial, on trouve x égal à deux.', b, hold=4)

        a = self.panel(self.formula(r'D_y=\begin{vmatrix}2&5\\1&1\end{vmatrix}=-3', 42))
        b = self.formula(r'y=\frac{D_y}{D}=\frac{-3}{-3}=1', 42)
        self.new_page('Pour y : remplacer la deuxième colonne', a, b)
        self.explain(
            f'Pour trouver {tts.char("y")}, repartons de la matrice initiale. '
            'La première colonne reprend ses coefficients, deux et un. '
            'Dans la deuxième colonne, inscrivons le second membre, cinq et un.',
            a, hold=4,
        )
        self.explain(
            'Le nouveau déterminant vaut moins trois, comme le déterminant initial. '
            f'Moins trois divisé par moins trois donne un. On obtient {tts.char("y")} égal à un.',
            b, hold=4,
        )

        play_chapter_outline(self, CHAPTERS, 2,
                             'Vérifier et traiter le cas nul. Contrôlons le résultat et distinguons les cas de déterminant nul.',
                             narration=self._chapter_narration)

        a = self.panel(self.formula(r'2\times2+1=5,\qquad2-1=1', 40))
        b = self.words('La solution vérifie les deux équations initiales.')
        self.new_page('Vérifier le résultat', a, b)
        self.explain('Remplaçons les deux inconnues dans les équations de départ. On obtient bien cinq et un.', a, hold=4)
        self.explain('Cette substitution permet notamment de repérer une erreur de signe ou une colonne mal remplacée.', b, hold=3)

        a = self.panel(self.formula(r'\begin{cases}x+y=2\\2x+2y=4\end{cases}\quad\text{infinité de solutions}', 34))
        b = self.panel(self.formula(r'\begin{cases}x+y=2\\2x+2y=5\end{cases}\quad\text{aucune solution}', 34))
        self.new_page('Si le déterminant est nul', a, b)
        self.explain('Dans ce premier système, les deux équations décrivent la même droite. Son déterminant est nul, mais il existe une infinité de solutions.', a, hold=4)
        self.explain('Dans le second, les équations sont incompatibles. Un déterminant nul ne permet donc pas de conclure automatiquement qu’il n’y a aucune solution. On revient aux équations ou à l’élimination.', b, hold=5)

        play_chapter_outline(self, CHAPTERS, 3,
                             'S’entraîner et vérifier. Réutilisons la règle et sa condition.',
                             narration=self._chapter_narration)

        self.guided_examples('regle_cramer')
        problem = r'\begin{cases}2x-y=1\\3x+4y=18\end{cases}'
        a = self.panel(self.formula(problem + r'\qquad D=2(4)-(-1)(3)=11', 38))
        b = self.formula(r'D_y=\begin{vmatrix}2&1\\3&18\end{vmatrix}=36-3=33,\quad y=\frac{33}{11}=3', 38)
        self.new_page('Cahier 12.6 • Pour y, quelle colonne remplacer ?', a, b)
        self.explain(
            'Le déterminant initial vaut onze. Quelle condition de la règle de Cramer vérifie-t-il ? '
            f'Quelle colonne faut-il remplacer pour calculer {tts.char("y")} ?',
            a, hold=6, pause_after=6,
        )
        self.explain(
            'Onze est non nul, donc on peut diviser par ce déterminant. '
            f'Pour calculer {tts.char("y")}, on garde la première colonne et on remplace la deuxième '
            'par les nombres un et dix-huit, dans cet ordre. Le nouveau déterminant vaut trente-trois. '
            f'En divisant par onze, on trouve {tts.char("y")} égal à trois.',
            b, hold=7,
        )
        a = self.panel(self.formula(problem + r'\qquad D=11,\quad y=3', 38))
        b = self.formula(r'D_x=\begin{vmatrix}1&-1\\18&4\end{vmatrix}=4+18=22,\quad x=\frac{22}{11}=2', 38)
        self.new_page('Pour x, repartir de la matrice initiale', a, b)
        self.explain('Revenons aux coefficients de départ. La deuxième colonne reprend ses valeurs, moins un et quatre.', a, hold=4)
        self.explain(
            'Remplaçons cette fois la première colonne. Vingt-deux divisé par onze donne deux. '
            'Vérifions le couple deux, trois. Quatre moins trois donne un et six plus douze donne dix-huit.',
            b, hold=7,
        )
        self.wait(1)
        self._finish_lesson()
