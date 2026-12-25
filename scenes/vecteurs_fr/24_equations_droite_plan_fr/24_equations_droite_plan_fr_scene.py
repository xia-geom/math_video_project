"""S04 — parametric lines and Cartesian planes, with membership checks."""
from manim import (
    BLACK,
    DOWN,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Axes,
    DashedLine,
    Dot,
    Line,
    MathTex,
    Tex,
    Text,
    VGroup,
    config,
)

from tools import tts
from tools.expanded_teaching import ExpandedTeachingScene as TeachingScene
from tools.expanded_teaching import WorkedDiagram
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


def line_value(x, y):
    return x + 2 * y - 5


def plane_value(x, y, z):
    return x + 2 * y - z + 1


LESSON_TITLE = 'Équations de la droite\net du plan'
LESSON_OBJECTIVE = 'Décrire une droite ou un plan,\npuis tester l’appartenance d’un point.'
CHAPTERS = ('Décrire une droite', 'Passer à l’espace', 'Définir et tester un plan', 'S’entraîner et vérifier')


class EquationsDroitePlanFR(TeachingScene):
    capsule_protocol = True

    def _chapter_narration(self, spoken):
        if self.silent:
            from contextlib import nullcontext
            return nullcontext()
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def membership_diagram(self):
        axes = Axes(x_range=[0, 6, 1], y_range=[-1, 3, 1],
                    x_length=3, y_length=2, tips=False, axis_config={'color': BLACK})
        c, d = axes.c2p(5, 0), axes.c2p(5, 1)
        return VGroup(
            axes, Line(axes.c2p(0, 2.5), axes.c2p(6, -0.5), color=BLACK),
            DashedLine(c, d, dash_length=0.08, color=BLACK),
            Dot(c, radius=0.07, color=BLACK), Dot(d, radius=0.07, color=BLACK),
            self.formula('C', 30).next_to(c, DOWN, buff=0.15),
            self.formula('D', 30).next_to(d, UP, buff=0.12),
            axes.get_axis_labels(self.formula('x', 28), self.formula('y', 28)),
        )

    def _finish_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            ('Droite : un point et un vecteur directeur non nul.', 'Plan : un point et une normale non nulle.', 'Tester un point en remplaçant ses coordonnées.'),
            r'\Pi:x+2y-z+1=0,\qquad R=(1,1,3)',
            'Le point R appartient-il encore au plan ?',
            recap_spoken=(
                'En résumé, un point et un vecteur directeur non nul déterminent une droite. Dans l’espace, '
                'un point et une normale non nulle déterminent un plan. Vérifiez l’appartenance d’un point en '
                'remplaçant ses coordonnées.'
            ),
            practice_spoken='On garde le même plan et on diminue la dernière coordonnée du point d’une unité. Le nouveau point, de coordonnées un, un et trois, appartient-il au plan ?',
            solution=PracticeSolution(
                formula=r'1+2\times1-3+1=1\ne0,\qquad R\notin\Pi',
                insight='Les deux premières coordonnées ne suffisent pas.',
                spoken='Non. Un plus deux, moins trois, plus un donne un. Pour appartenir au plan, il fallait obtenir zéro.',
            ),
            narration=self._chapter_narration,
        )

    def construct(self):
        self.setup_narration()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons décrire une droite, passer à l’espace, définir un plan, puis vérifier si un point lui appartient.',
                             narration=self._chapter_narration)
        a = self.panel(self.formula(r'A=(1,2),\qquad\vec v=(2,-1)', 40))
        b = self.panel(self.formula(r'(x,y)=(1,2)+t(2,-1),\qquad t\in\mathbb R', 36))
        self.new_page('Décrire une droite par un déplacement', a, b)
        self.explain('Un point de départ et un vecteur directeur non nul déterminent une droite. Partons du point un, deux, dans la direction deux, moins un.', a, hold=4)
        self.explain('En multipliant ce vecteur par un réel t, puis en l’ajoutant au point de départ, on parcourt toute la droite.', b, hold=4)

        ax = Axes(x_range=[-1, 5, 1], y_range=[-1, 4, 1], x_length=3.6,
                  y_length=3.0, tips=False, axis_config={'color': BLACK})
        graph = ax.plot(lambda x: (5 - x) / 2, x_range=[-1, 5], color=BLACK)
        start, end = ax.c2p(1, 2), ax.c2p(3, 1)
        arrow = Arrow(start, end, buff=0, color=BLACK)
        diagram = VGroup(ax, graph, arrow, Dot(start, color=BLACK), Dot(end, color=BLACK),
                         self.formula('A=(1,2)', 28).next_to(start, UP + RIGHT, buff=0.28),
                         self.formula('B=(3,1)', 28).next_to(end, UP + RIGHT, buff=0.28),
                         ax.get_axis_labels(self.formula('x', 28), self.formula('y', 28)))
        self.new_page('Un pas : deux à droite, un vers le bas', diagram)
        self.explain('Pour t égal à un, on arrive au point trois, un. Les deux axes utilisent la même échelle : la flèche représente fidèlement le déplacement.', diagram, hold=5)

        a = self.panel(self.formula(r'x=1+2t,\quad y=2-t\quad\Longrightarrow\quad x+2y=5', 36))
        b = self.formula(r'B=(3,1):\quad3+2\times1=5', 38)
        self.new_page('Éliminer le paramètre', a, b)
        self.explain(f'En additionnant x et deux fois {tts.char("y")}, le paramètre disparaît. On obtient l’équation cartésienne de la même droite.', a, hold=4)
        self.explain('Pour vérifier qu’un point appartient à la droite, on remplace les coordonnées. Le point trois, un satisfait bien l’équation.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 1,
                             'Passer à l’espace. Étendons la description à trois coordonnées.',
                             narration=self._chapter_narration)

        a = self.panel(self.formula(r'(x,y,z)=(1,0,2)+t(2,1,-1),\quad t\in\mathbb R', 34))
        b = self.words('Une droite dans l’espace : un seul paramètre.')
        self.new_page('Une droite dans l’espace', a, b)
        self.explain('Dans l’espace, partons du point de coordonnées un, zéro, deux. Le vecteur directeur a pour coordonnées deux, un, moins un. Il doit être non nul, sinon tous les paramètres redonneraient le point de départ.', a, hold=4)
        self.explain('Un seul paramètre suffit pour parcourir cette droite. Une seule équation cartésienne non triviale dans l’espace décrit plutôt un plan.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 2,
                             'Définir et tester un plan. Un point et une normale non nulle déterminent un plan.',
                             narration=self._chapter_narration)

        # MAT0339 §9.8. The preceding videos have not introduced the dot product.
        a = self.formula(r'\vec u\cdot\vec v=u_1v_1+u_2v_2+u_3v_3', 38)
        b = self.formula(r'(1,2,-1)\cdot(2,-1,0)=1\cdot2+2\cdot(-1)+(-1)\cdot0=0', 34)
        self.new_page('Reconnaître deux directions perpendiculaires', a, b)
        self.explain('Dans un repère orthonormé, multiplions les composantes de même rang, puis additionnons les produits. Le nombre obtenu est le produit scalaire.', a, hold=5)
        self.explain('Ici, deux moins deux plus zéro donne zéro. Pour deux vecteurs non nuls, le produit scalaire est nul exactement quand leurs directions sont perpendiculaires.', b, hold=5)

        a = self.panel(self.formula(r'A=(1,0,2),\quad\vec n=(1,2,-1)', 38))
        b = self.panel(self.formula(
            r'\begin{gathered}\vec n\cdot\overrightarrow{AM}=(x-1)+2y-(z-2)\\'
            r'M\in\Pi\quad\Longleftrightarrow\quad x+2y-z+1=0\end{gathered}', 36))
        self.new_page('Un plan : un point et une normale', a, b)
        self.explain('Pour décrire un plan, choisissons un point et un vecteur normal non nul. Ce vecteur est perpendiculaire à tous les déplacements dans le plan.', a, hold=4)
        self.explain(f'Pour un point M de coordonnées x, {tts.char("y")}, z, on développe le produit scalaire : x moins un, plus deux {tts.char("y")}, moins z plus deux. Il doit être nul, ce qui donne cette équation.', b, hold=5)

        equation = self.formula(r'\Pi:x+2y-z+1=0', 38)
        a = self.formula(r'M=(3,0,4):\quad3+2\times0-4+1=0', 36)
        b = self.formula(r'N=(3,0,3):\quad3+2\times0-3+1=1\ne0', 36)
        self.new_page('Tester l’appartenance au plan', equation, a, b)
        self.explain('Remplaçons les coordonnées du point M. Trois moins quatre plus un donne zéro. Le point est donc dans le plan.', equation, a, hold=4)
        self.explain('Pour le point N, seule la dernière coordonnée change. Trois plus deux fois zéro, moins trois, plus un donne un. Comme il fallait obtenir zéro, ce point est hors du plan.', b, hold=5)

        play_chapter_outline(self, CHAPTERS, 3,
                             'S’entraîner et vérifier. Vérifions les méthodes sur des exemples corrigés.',
                             narration=self._chapter_narration)

        # MAT0339 §10.5. Reuse the line, changing only the plane between the
        # manual example and the workbook's first exercise.
        line = self.formula(r'd:(x,y,z)=(1,0,2)+t(2,1,-1),\qquad t\in\mathbb R', 34)
        a = self.formula(r'x+y+z=4\quad\Longrightarrow\quad(1+2t)+t+(2-t)=4', 34)
        b = self.formula(r'3+2t=4\quad\Longrightarrow\quad t=\tfrac12,\qquad P=(2,\tfrac12,\tfrac32)', 36)
        self.new_page('Où la droite coupe-t-elle le plan ?', line, a, b)
        self.explain('Reprenons notre droite dans l’espace. Cette fois, cherchons son intersection avec un autre plan.', line, hold=4)
        self.explain(f'Dans le manuel, la somme des trois coordonnées doit valoir quatre. Remplaçons {tts.char("x")}, {tts.char("y")} et {tts.char("z")} par leurs expressions en fonction du même paramètre.', a, hold=5)
        self.explain('Trois plus deux fois le paramètre vaut quatre. La seule solution est un demi. Les coordonnées du point obtenu sont deux, un demi et trois demis. Leur somme vaut bien quatre.', b, hold=5)

        line = self.formula(r'd:(x,y,z)=(1,0,2)+t(2,1,-1),\qquad x+y+z=6', 34)
        a = self.formula(r'3+2t=6\quad\Longrightarrow\quad t=\tfrac32,\qquad R=(4,\tfrac32,\tfrac12)', 36)
        b = self.formula(r'4+\tfrac32+\tfrac12=6', 38)
        self.new_page('Cahier 10.5 — Si la somme vaut six ?', line, a, b)
        self.explain('Dans le premier exercice de la section dix point cinq du cahier, la droite reste la même. La somme passe de quatre à six. Avancer d’un pas dans la direction de la droite ajoute deux, puis un, puis retranche un. La somme augmente donc de deux.', line, hold=6)
        self.explain('Il suffit ainsi d’augmenter le paramètre d’une unité. Il passe d’un demi à trois demis. Sur la droite, cela donne quatre, trois demis et un demi.', a, hold=5)
        self.explain('Vérifions dans l’équation du plan. Trois demis et un demi font deux. Avec quatre, on obtient bien six.', b, hold=4)

        a = self.panel(self.formula(
            r'\begin{gathered}\Pi:x+2y-z+1=0\\'
            r'Q=(1,1,4)\quad\text{appartient-il à }\Pi\text{ ?}\end{gathered}', 36))
        b = self.formula(r'1+2\times1-4+1=0\quad\Longrightarrow\quad\text{oui}', 38)
        self.guided_examples('equations_droite_plan', diagrams={
            1: WorkedDiagram(self.membership_diagram(), first_step=2),
        })
        self.new_page('À vous : remplacer les coordonnées', a, b)
        self.explain('Revenons au plan dont le second membre vaut zéro. Testez le point un, un, quatre dans l’équation affichée.', a, hold=8, pause_after=6)
        self.explain('Le résultat est zéro. Ce point appartient donc au plan. Pour une droite comme pour un plan, conservez les coordonnées et les conditions de définition.', b, hold=4)
        self.wait(1)
        self._finish_lesson()
