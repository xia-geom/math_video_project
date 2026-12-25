"""S06 — equivalent systems and elimination, with geometric interpretation."""
from manim import BLACK, RIGHT, WHITE, Axes, Dot, MathTex, Tex, Text, VGroup, config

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


def eliminate_first_row(first, second, factor):
    if len(first) != len(second):
        raise ValueError('Rows must have the same length, including the right-hand side.')
    return tuple(a - factor * b for a, b in zip(first, second))


LESSON_TITLE = 'Méthode d’élimination\nde variables'
LESSON_OBJECTIVE = 'Résoudre un système avec des opérations\nqui conservent toutes ses solutions.'
CHAPTERS = ('Éliminer une inconnue', 'Interpréter la solution', 'Préserver l’équivalence', 'S’entraîner et vérifier')


class EliminationVariablesFR(TeachingScene):
    capsule_protocol = True

    def _chapter_narration(self, spoken):
        if self.silent:
            from contextlib import nullcontext
            return nullcontext()
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def _finish_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            ('Éliminer une inconnue simplifie une équation.', 'Conserver un système équivalent à chaque étape.', 'Vérifier la solution dans les équations initiales.'),
            r'2x+y=5,\qquad x-y=4',
            'Additionnez les deux équations. Quelle est la solution ?',
            recap_spoken=(
                'En résumé, éliminez une inconnue en conservant un système équivalent. Gardez une équation '
                'pour retrouver l’autre valeur. Vérifiez ensuite la solution dans les équations de départ.'
            ),
            practice_spoken=f'Le second membre de la deuxième équation vaut maintenant quatre. Additionnez les deux équations pour éliminer {tts.char("y")}, puis retrouvez les deux inconnues.',
            solution=PracticeSolution(
                formula=r'3x=9\ \Rightarrow\ x=3,\qquad y=3-4=-1',
                insight='On vérifie les deux égalités, 6 − 1 = 5 et 3 + 1 = 4.',
                spoken=f'La somme donne trois x égal à neuf, donc x vaut trois. La seconde équation donne alors {tts.char("y")} égal à moins un. Vérifions. Six moins un vaut cinq. Retrancher moins un à trois donne bien quatre.',
            ),
            narration=self._chapter_narration,
        )

    def construct(self):
        self.setup_narration()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons éliminer une inconnue, interpréter la solution, repérer les opérations qui préservent l’équivalence, puis vérifier un nouveau système.',
                             narration=self._chapter_narration)
        a = self.panel(self.formula(r'\begin{cases}2x+y=5\quad(L_1)\\x-y=1\quad(L_2)\end{cases}', 40))
        b = self.words('Transformer le système sans changer ses solutions.')
        self.new_page('Faire disparaître une inconnue', a, b)
        self.explain('Résolvons ce système en éliminant x dans une équation. Les deux équations doivent rester vraies simultanément.', a, hold=3)
        self.explain('Notre but n’est pas de deviner une réponse, mais de remplacer le système par un système équivalent plus simple.', b, hold=4)

        a = self.panel(self.formula(r'L_1\leftarrow L_1-2L_2'))
        b = self.formula(r'(2x+y)-2(x-y)=5-2\times1', 38)
        c = self.formula(r'3y=3', 42)
        self.new_page('Éliminer x dans la première ligne', a, b, gap=0.35)
        self.explain('On remplace la première équation par la première moins deux fois la deuxième. La deuxième équation reste dans le système.', a, hold=4)
        self.explain(
            'Distribuons le facteur moins deux dans la parenthèse. '
            f'Attention au signe : moins deux fois moins {tts.char("y")} donne plus deux {tts.char("y")}. '
            'À droite, cinq moins deux fois un donne trois.',
            b, hold=4,
        )
        self.new_page('Il reste une seule inconnue', c)
        self.explain(f'Les termes en x s’annulent. Il reste trois {tts.char("y")} égal à trois.', c, hold=3)

        a = self.panel(self.formula(r'\begin{cases}3y=3\\x-y=1\end{cases}\quad\Longrightarrow\quad\begin{cases}y=1\\x=2\end{cases}', 38))
        b = self.words('La deuxième équation permet de retrouver x.')
        self.new_page('Remonter vers l’autre inconnue', a, b)
        self.explain(f'La première équation donne {tts.char("y")} égal à un. En remplaçant {tts.char("y")} dans la deuxième, on trouve x égal à deux.', a, hold=4)
        self.explain(f'Si l’on avait gardé uniquement trois {tts.char("y")} égal à trois, on aurait perdu la condition sur x. C’est le système complet qui reste équivalent.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 1,
                             'Interpréter la solution. Relions la solution au point d’intersection des droites.',
                             narration=self._chapter_narration)

        ax = Axes(x_range=[0, 4, 1], y_range=[-1, 3, 1], x_length=3.4,
                  y_length=3.4, tips=False, axis_config={'color': BLACK})
        first = ax.plot(lambda x: 5 - 2 * x, x_range=[1, 3], color=BLACK)
        second = ax.plot(lambda x: x - 1, x_range=[0, 4], color=BLACK)
        point = Dot(ax.c2p(2, 1), color=BLACK)
        # Use the open sector between the lines, not the line above the point.
        label = self.formula('(2,1)', 30).next_to(point, RIGHT, buff=0.35)
        diagram = VGroup(ax, first, second, point, label,
                         ax.get_axis_labels(self.formula('x', 28), self.formula('y', 28)))
        self.new_page('L’intersection des deux droites', diagram)
        self.explain('Chaque équation décrit une droite. Le couple deux, un est leur point d’intersection : il satisfait les deux équations. Les axes ont la même échelle.', diagram, hold=5)

        play_chapter_outline(self, CHAPTERS, 2,
                             'Préserver l’équivalence. Précisons les opérations réversibles et les cas particuliers.',
                             narration=self._chapter_narration)

        a = self.words('Échanger deux équations.')
        b = self.words('Multiplier une équation par un nombre non nul.')
        c = self.words('Ajouter un multiple d’une autre équation.')
        self.new_page('Des opérations réversibles', a, b, c)
        self.explain('On peut échanger deux équations : leur ordre ne change pas les solutions.', a, hold=3)
        self.explain('On peut multiplier une équation par un nombre non nul, car l’opération est réversible. Multiplier par zéro ferait perdre de l’information.', b, hold=4)
        self.explain('On peut aussi remplacer une équation par elle-même plus un multiple d’une autre, à condition de conserver cette autre équation. L’opération inverse permet de revenir au système initial.', c, hold=4)

        a = self.panel(self.formula(r'\begin{cases}x+y=2\\2x+2y=4\end{cases}\ \longrightarrow\ \begin{cases}x+y=2\\0=0\end{cases}', 34))
        b = self.panel(self.formula(r'\begin{cases}x+y=2\\2x+2y=5\end{cases}\ \longrightarrow\ \begin{cases}x+y=2\\0=1\end{cases}', 34))
        self.new_page('Une ligne nulle ou une contradiction', a, b)
        self.explain('Zéro égal à zéro n’ajoute aucune condition. Dans ce premier système, il reste une droite entière de solutions.', a, hold=4)
        self.explain('Zéro égal à un est impossible. Dans le second système, il n’y a aucune solution. Une ligne nulle et une contradiction ne signifient pas la même chose.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 3,
                             'S’entraîner et vérifier. Éliminons une inconnue, puis vérifions la solution dans les deux équations de départ.',
                             narration=self._chapter_narration)

        self.guided_examples('elimination_variables')
        problem = r'\begin{cases}3x+2y=13\quad(L_1)\\5x-2y=11\quad(L_2)\end{cases}'
        a = self.panel(self.formula(problem, 38))
        b = self.formula(r'L_1+L_2:\quad 8x=24\ \Longrightarrow\ x=3', 38)
        self.new_page('Cahier 12.2 • Comment éliminer y ?', a, b)
        self.explain(
            f'Quel calcul permet d’éliminer {tts.char("y")} en une étape ? '
            'Gardez aussi la première équation pour retrouver l’autre inconnue.',
            a, hold=6, pause_after=6,
        )
        self.explain(
            f'Les coefficients de {tts.char("y")} sont opposés. La somme des lignes donne '
            f'huit x égal à vingt-quatre. On trouve x égal à trois. '
            f'Dans la première équation, neuf plus deux {tts.char("y")} vaut treize, '
            f'donc {tts.char("y")} vaut deux.',
            b, hold=6,
        )
        a = self.panel(self.formula(problem, 38))
        b = self.formula(r'5L_1-3L_2:\quad 16y=65-33=32\ \Longrightarrow\ y=2', 38)
        self.new_page('Cahier 12.8 • Et si on éliminait x ?', a, b)
        self.explain(
            'Repartons des mêmes données. Pour éliminer x, cherchons un multiple commun '
            'de trois et de cinq. Prenons quinze.',
            a, hold=4,
        )
        self.explain(
            'Multiplions la première ligne par cinq et la seconde par trois, puis soustrayons. '
            f'Les termes en x disparaissent. On retrouve {tts.char("y")} égal à deux. '
            'La première équation donne alors x égal à trois.',
            b, hold=6,
        )
        a = self.panel(self.formula(r'(x,y)=(3,2)', 40))
        b = self.formula(r'3(3)+2(2)=13,\qquad 5(3)-2(2)=11', 38)
        self.new_page('Deux chemins, une même solution', a, b)
        self.explain('L’addition directe demandait moins de calculs. Les deux chemins donnent le même couple.', a, hold=4)
        self.explain('Vérifions dans les deux équations initiales. On retrouve bien treize et onze.', b, hold=4)
        self.wait(1)
        self._finish_lesson()
