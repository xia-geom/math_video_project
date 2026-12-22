"""S07 — two-variable linear programming on a bounded feasible polygon."""
from manim import (
    BLACK,
    DOWN,
    RIGHT,
    WHITE,
    Axes,
    Dot,
    Line,
    MathTex,
    Polygon,
    Tex,
    Text,
    Transform,
    VGroup,
    config,
)

from tools import tts
from tools.expanded_teaching import ExpandedTeachingScene as TeachingScene
from tools.teaching_chapters import play_chapter_outline, play_lesson_closing, play_lesson_opening
from tools.teaching_layout import panel

CHAPTERS = ('Décrire les contraintes', 'Chercher le maximum', 'Vérifier et s’entraîner')

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)
VERTICES = ((0, 0), (4, 0), (4, 1), (2, 3), (0, 3))


def feasible(x, y):
    return x >= 0 and y >= 0 and x <= 4 and y <= 3 and x + y <= 5


def objective_value(x, y):
    return 3 * x + 2 * y


def shade_feasible_polygon(axes, vertices=VERTICES):
    return Polygon(
        *(axes.c2p(x, y) for x, y in vertices),
        stroke_color=BLACK,
        stroke_width=3,
        fill_color=BLACK,
        fill_opacity=0.12,
    )


class ProgrammationLineaireFR(TeachingScene):
    capsule_protocol = True

    def chapter_narration(self, spoken):
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, 'Programmation linéaire', 'Distinguer les points admissibles\net ceux qui maximisent un objectif.', narration=narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons décrire les contraintes, chercher le maximum, puis vérifier notre méthode sur un autre exemple.', narration=narration)
        a = panel(self.formula(r'\text{Maximiser }z=3x+2y', 42))
        b = self.words('Deux quantités réelles, des ressources limitées.')
        self.new_page('Optimiser sous contraintes', a, b)
        self.explain(f'Imaginons deux quantités x et {tts.char("y")}. Chaque unité de x contribue trois à notre objectif, et chaque unité de {tts.char("y")} contribue deux.', a, hold=4)
        self.explain('Les quantités sont ici des variables réelles. Si l’on exigeait des quantités entières, ce serait une contrainte supplémentaire.', b, hold=4)

        a = panel(self.formula(r'x\ge0,\quad y\ge0,\quad x\le4,\quad y\le3', 38))
        b = panel(self.formula(r'x+y\le5', 42))
        self.new_page('Toutes les contraintes en même temps', a, b)
        self.explain(f'Les quantités sont non négatives. On dispose au maximum de quatre unités de x et de trois unités de {tts.char("y")}.', a, hold=4)
        self.explain('Une dernière ressource impose que leur somme ne dépasse pas cinq. Une solution admissible doit respecter toutes ces contraintes simultanément.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 1, 'Représentons les contraintes et cherchons le maximum.', narration=narration)
        ax = Axes(x_range=[0, 5, 1], y_range=[0, 4, 1], x_length=4,
                  y_length=3.2, tips=False, axis_config={'color': BLACK})
        region = shade_feasible_polygon(ax)
        level = Line(ax.c2p(0, 3), ax.c2p(2, 0), color=BLACK, stroke_width=3)
        diagram = VGroup(ax, region, level,
                         ax.get_axis_labels(self.formula('x', 28), self.formula('y', 28)))
        self.new_page('Déplacer une droite de niveau', diagram)
        # Anchor late-revealed objects to the axes after page layout has moved them.
        optimum = Dot(ax.c2p(4, 1), color=BLACK)
        label = self.formula('(4,1)', 30).next_to(optimum, RIGHT, buff=0.18)
        self.explain('La zone ombrée est l’intersection des contraintes, bords compris. La droite oblique représente d’abord les points où l’objectif vaut six.', diagram, hold=4)
        # Meaningful geometric correspondence: parallel level lines, not text morphing.
        self.play(Transform(level, Line(ax.c2p(2, 4), ax.c2p(14 / 3, 0),
                                        color=BLACK, stroke_width=3)), run_time=2)
        self.explain('En déplaçant cette droite parallèlement pour augmenter l’objectif, le dernier contact avec la zone admissible est le sommet quatre, un.', optimum, label, hold=4)
        self.page.add(optimum, label)

        a = self.words('Polygone convexe fermé, borné et non vide.')
        b = self.words('Un objectif linéaire atteint un maximum à un sommet.')
        c = self.words('Il peut aussi être constant le long d’un côté optimal.')
        self.new_page('Pourquoi regarder les sommets ?', a, b, c)
        self.explain('Les demi-plans imposés par les contraintes ont une intersection non vide. Ils incluent leurs frontières. La région réalisable est ici un polygone convexe fermé et borné.', a, hold=3)
        self.explain('Un objectif linéaire y atteint un maximum à au moins un sommet. Cela permet de comparer un nombre fini de candidats.', b, hold=4)
        self.explain('Attention : le maximum n’est pas toujours unique. Si une droite de niveau suit un côté optimal, tous les points de ce côté conviennent.', c, hold=4)

        a = panel(self.formula(r'\begin{array}{c|ccccc}(x,y)&(0,0)&(4,0)&(4,1)&(2,3)&(0,3)\\\hline 3x+2y&0&12&14&12&6\end{array}', 34))
        b = self.formula(r'z_{\max}=14\quad\text{pour }(x,y)=(4,1)', 38)
        self.new_page('Comparer les valeurs admissibles', a, b)
        self.explain('Calculons la valeur de l’objectif à chaque sommet. Le tableau donne zéro, douze, quatorze, douze et six.', a, hold=5)
        self.explain('La plus grande valeur est quatorze, atteinte au sommet quatre, un.', b, hold=4)

        a = panel(self.formula(r'3x+2y=2(x+y)+x\le2\times5+4=14', 36))
        b = self.words('Le point (4,1) atteint cette borne.')
        self.new_page('Une vérification directe du maximum', a, b)
        self.explain(f'Pour tout point admissible, on écrit trois x plus deux {tts.char("y")} comme deux fois la somme x plus {tts.char("y")}, plus x. La somme ne dépasse pas cinq, et x ne dépasse pas quatre. L’objectif ne dépasse donc pas quatorze.', a, hold=5)
        self.explain('La borne quatorze est atteinte par le point quatre, un. On a donc prouvé qu’aucun point admissible ne donne davantage.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 2, 'Vérifions les résultats, puis entraînons-nous.', narration=narration)
        vertex_axes = Axes(
            x_range=[0, 5, 1], y_range=[0, 4, 1],
            x_length=3, y_length=2.4, tips=False,
            axis_config={
                'color': BLACK,
                'include_numbers': True,
                'font_size': 24,
                'decimal_number_config': {'color': BLACK, 'num_decimal_places': 0},
            },
            x_axis_config={'numbers_to_include': [2, 4]},
            y_axis_config={'numbers_to_include': [1, 3]},
        )
        vertex_diagram = VGroup(
            vertex_axes,
            shade_feasible_polygon(vertex_axes),
            *(Dot(vertex_axes.c2p(x, y), radius=0.045, color=BLACK) for x, y in VERTICES),
            vertex_axes.get_axis_labels(self.formula('x', 28), self.formula('y', 28)),
        )
        self.guided_examples('programmation_lineaire', diagrams={1: vertex_diagram})
        self.compare_workbook_region()
        a = panel(self.formula(
            r'\begin{gathered}z=3x+2y,\quad(x,y)=(4,3)\\'
            r'0\le x\le4,\quad0\le y\le3,\quad x+y\le5\end{gathered}', 36))
        b = panel(self.formula(r'z=18,\quad x+y=7>5:\quad\text{point non admissible}', 36))
        self.new_page('À vous : tester l’admissibilité', a, b)
        self.explain(f'Revenons au premier objectif, trois x plus deux {tts.char("y")}, et aux contraintes du polygone initial. Testez le point quatre, trois : quelle valeur donne-t-il, et respecte-t-il toutes les contraintes affichées ?', a, hold=8, pause_after=6)
        self.explain('L’objectif vaut dix-huit, mais la somme des coordonnées vaut sept. Elle dépasse cinq : le point n’est pas admissible. Une grande valeur ne compense pas une contrainte violée. Vérifiez toujours l’objectif et la région du problème en cours.', b, hold=7)
        play_lesson_closing(
            self, 'Programmation linéaire', ('Vérifier toutes les contraintes.', 'Comparer l’objectif aux sommets admissibles.', 'Une grande valeur ne suffit pas à être admissible.'),
            '\\begin{gathered}z=3x+2y,\\quad(x,y)=(4,3)\\\\0\\le x\\le4,\\quad0\\le y\\le3,\\quad x+y\\le5\\end{gathered}', 'Calculez l’objectif, puis vérifiez chaque contrainte.',
            recap_spoken='Vérifier toutes les contraintes. Comparer l’objectif aux sommets admissibles. Une grande valeur ne suffit pas à être admissible.', practice_spoken='Reprenez le point quatre, trois. Calculez la valeur de l’objectif et vérifiez toutes les contraintes.', narration=narration,
        )

    def compare_workbook_region(self):
        # MAT0339, exercices 13.2–13.3. Same objective value, different optimizer.
        axes = Axes(
            x_range=[0, 5, 1], y_range=[0, 7, 1],
            x_length=2.5, y_length=3.5, tips=False,
            axis_config={
                'color': BLACK, 'include_numbers': True, 'font_size': 24,
                'decimal_number_config': {'color': BLACK, 'num_decimal_places': 0},
            },
            x_axis_config={'numbers_to_include': [2, 4]},
            y_axis_config={'numbers_to_include': [4, 6]},
        )
        vertices = ((0, 0), (4, 0), (2, 4), (0, 6))
        diagram = VGroup(
            axes, shade_feasible_polygon(axes, vertices),
            *(Dot(axes.c2p(x, y), radius=0.055, color=BLACK) for x, y in vertices),
            axes.get_axis_labels(self.formula('x', 28), self.formula('y', 28)),
        )
        data = panel(self.formula(
            r'\begin{gathered}\max P=3x+2y,\quad x,y\ge0\\'
            r'x+y\le6,\quad 2x+y\le8\end{gathered}', 36))
        result = panel(self.formula(
            r'\begin{gathered}P=(x+y)+(2x+y)\le6+8=14\\'
            r'P(2,4)=14\end{gathered}', 36))
        column = VGroup(data, result).arrange(DOWN, buff=0.35)
        body = VGroup(column, diagram).arrange(RIGHT, buff=0.6)
        self.new_page('Cahier 13.2 et 13.3 • De nouvelles contraintes', body)
        self.explain(
            'Gardons le même objectif et changeons les contraintes. '
            'Testons notre ancien sommet, quatre, un. '
            'Repérons ensuite le point où les deux frontières obliques se coupent.',
            data, diagram, hold=7,
        )
        optimum = self.formula('(2,4)', 30).next_to(axes.c2p(2, 4), RIGHT, buff=0.25)
        self.page.add(optimum)
        self.explain(
            f'Au point quatre, un, deux x plus {tts.char("y")} vaut neuf et dépasse huit. '
            'Additionnons les deux inégalités. L’objectif ne dépasse pas quatorze. '
            'Pour atteindre cette borne, les deux contraintes doivent être des égalités. '
            f'Par soustraction, on trouve x égal à deux, puis {tts.char("y")} égal à quatre. '
            'La valeur maximale reste quatorze, mais le sommet qui la réalise a changé.',
            result, optimum, hold=8,
        )
