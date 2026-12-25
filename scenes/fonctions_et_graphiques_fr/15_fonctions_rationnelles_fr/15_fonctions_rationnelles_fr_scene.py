"""S02 — rational functions: domain, asymptotes and a removable hole."""
from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    WHITE,
    Axes,
    Circle,
    DashedLine,
    Dot,
    MathTex,
    Tex,
    Text,
    VGroup,
    config,
)

from tools import tts
from tools.expanded_teaching import ExpandedTeachingScene as TeachingScene
from tools.teaching_chapters import (
    ACCENT,
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)
BLUE_D = ACCENT  # Pilot only: monochrome teaching graphics.

CHAPTERS = (
    'Domaine et forme utile',
    'Lire les asymptotes',
    'Distinguer trou et asymptote',
    'S’entraîner et vérifier',
)


def rational_value(x):
    if x == 1:
        raise ValueError('The original denominator is zero at x=1.')
    return (x + 1) / (x - 1)


def workbook_value(x):
    """Evaluate the reduced expression on the original domain only."""
    if x in (-2, 3):
        raise ValueError("The original quotient excludes both -2 and 3.")
    return (x - 2) / (x - 3)


class FonctionsRationnellesAsymptotesFR(TeachingScene):
    capsule_protocol = True

    teaching_heading_color = ACCENT
    teaching_panel_color = ACCENT

    def chapter_narration(self, spoken):
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, 'Fonctions rationnelles',
                            'Déterminer le domaine et distinguer\nun trou d’une asymptote.',
                            narration=narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons préciser le domaine, choisir une écriture utile, lire les asymptotes, distinguer un trou d’une asymptote, puis vérifier nos conclusions sur un exemple.',
                             narration=narration)
        a = self.panel(self.formula(r'f(x)=\frac{x+1}{x-1}'))
        b = self.formula(r'D_f=\mathbb{R}\setminus\{1\}', 38)
        self.new_page('Avant le graphe : le domaine', a, b)
        self.explain(f'Une fonction rationnelle est un quotient de deux polynômes. Pour connaître son domaine naturel, cherchons les zéros du dénominateur. Ici, {tts.X} moins un vaut zéro pour {tts.X} égal à un.', a, hold=3)
        self.explain('La fonction est donc définie pour tous les réels sauf un. On vérifie cette condition avant toute simplification.', b, hold=4)

        a = self.panel(self.formula(r'x+1=(x-1)+2'))
        b = self.panel(self.formula(r'f(x)=1+\frac{2}{x-1}\quad(x\ne1)', 40))
        self.new_page('Une écriture qui révèle le graphe', a, b)
        self.explain('Réécrivons le numérateur comme le dénominateur, plus deux.', a, hold=3)
        self.explain(f'La fonction vaut un, plus deux divisé par la différence entre {tts.X} et un. Cette écriture fait apparaître les deux asymptotes.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 1, 'Passons maintenant aux asymptotes.',
                             narration=narration)
        ax = Axes(x_range=[-3, 5, 1], y_range=[-3, 5, 1], x_length=3.8,
                  y_length=3.8, tips=False, axis_config={'color': BLACK})
        # Separate domains: never connect samples across the pole.
        left = ax.plot(rational_value, x_range=[-3, 0.5, 0.025], color=BLUE_D)
        right = ax.plot(rational_value, x_range=[1.5, 5, 0.025], color=BLUE_D)
        vertical = DashedLine(ax.c2p(1, -3), ax.c2p(1, 5), color=BLACK)
        horizontal = DashedLine(ax.c2p(-3, 1), ax.c2p(5, 1), color=BLACK)
        x_label = self.formula('1', 28).next_to(ax.c2p(1, -3), DOWN, buff=0.12)
        y_label = self.formula('1', 28).next_to(ax.c2p(-3, 1), LEFT, buff=0.12)
        diagram = VGroup(ax, left, right, vertical, horizontal, x_label, y_label,
                         ax.get_axis_labels(self.formula('x', 28), self.formula('y', 28)))
        self.new_page('Deux asymptotes, deux branches', diagram)
        self.explain(f'Les pointillés représentent les droites {tts.X} égale un et {tts.Y} égale un. La droite verticale sépare les deux branches du graphe.', diagram, hold=6)

        a = self.panel(self.formula(r'\lim_{x\to1^-}f(x)=-\infty,\qquad\lim_{x\to1^+}f(x)=+\infty', 36))
        b = self.panel(self.formula(r'\lim_{x\to-\infty}f(x)=\lim_{x\to+\infty}f(x)=1', 36))
        self.new_page('Ce que signifie « asymptote »', a, b)
        self.explain(
            'Quand x se rapproche de un par la gauche, la fonction tend vers moins l’infini. '
            'Par la droite, elle tend vers plus l’infini. La droite verticale d’abscisse un est une asymptote.',
            a, hold=5,
        )
        self.explain(f'Quand {tts.X} devient très grand en valeur absolue, deux divisé par la quantité {tts.X} moins un tend vers zéro. La hauteur tend vers un. La droite horizontale de hauteur un est donc une asymptote.', b, hold=5)

        play_chapter_outline(self, CHAPTERS, 2,
                             'Distinguons maintenant un trou d’une asymptote verticale.',
                             narration=narration)
        a = self.panel(self.formula(r'g(x)=\frac{x^2-1}{x-1}=x+1\quad(x\ne1)', 38))
        b = self.words('La simplification ne rétablit pas la valeur interdite.')
        self.new_page('Trou ou asymptote verticale ?', a, b)
        self.explain(f'Dans ce nouvel exemple, le facteur {tts.X} moins un se simplifie. Cette égalité reste valable seulement pour {tts.X} différent de un.', a, hold=4)
        self.explain('La valeur en un manque toujours. Le graphe a un trou, pas une asymptote verticale.', b, hold=4)

        ax = Axes(x_range=[-1, 3, 1], y_range=[-1, 4, 1], x_length=2.8,
                  y_length=3.5, tips=False, axis_config={'color': BLACK})
        graph = ax.plot(lambda x: x + 1, x_range=[-1, 3], color=BLUE_D)
        hole = Circle(radius=0.075, color=BLUE_D, fill_color=WHITE,
                      fill_opacity=1, stroke_width=3).move_to(ax.c2p(1, 2)).set_z_index(3)
        # Keep the coordinate label clear of both the y-axis and the graph.
        label = self.formula('(1,2)', 30).next_to(hole, RIGHT + DOWN, buff=0.25)
        diagram = VGroup(ax, graph, hole, label,
                         ax.get_axis_labels(self.formula('x', 28), self.formula('y', 28)))
        self.new_page('Un point exclu du graphe', diagram)
        self.explain('Le petit cercle vide marque le point de coordonnées un, deux. La droite approche cette hauteur, mais la fonction d’origine n’a pas de valeur en un.', diagram, hold=5)

        play_chapter_outline(self, CHAPTERS, 3,
                             'Entraînons-nous, puis vérifions que le domaine est conservé.',
                             narration=narration)
        self.guided_examples('fonctions_rationnelles')
        self._workbook_example()
        play_lesson_closing(
            self, 'Fonctions rationnelles',
            ('Déterminer le domaine de départ.',
             'Conserver les exclusions après simplification.',
             'Distinguer trou et asymptote avec les limites.'),
            r'S(x)=\frac{(x+2)(x-1)}{x^2-x-6}',
            'Le numérateur change. Quelle valeur donner au prolongement en −2 ?',
            recap_spoken=(
                'En résumé, cherchez les valeurs interdites avant de simplifier. Elles restent exclues du '
                'domaine. À l’approche d’une valeur exclue, une limite finie indique un trou. Une limite '
                'infinie d’un côté indique une asymptote verticale.'
            ),
            practice_spoken=(
                'Gardons le dénominateur. Le nouveau numérateur est le produit de la somme '
                'x plus deux par la différence x moins un. '
                'Factorisez le dénominateur. Quelle valeur faut-il donner au prolongement '
                'par continuité en moins deux ?'
            ),
            solution=PracticeSolution(
                formula=r'\lim_{x\to-2}S(x)=\lim_{x\to-2}\frac{x-1}{x-3}=\frac{-3}{-5}=\frac35',
                insight='On comble le trou en −2. La valeur 3 reste interdite.',
                spoken=(
                    'Le dénominateur est le produit de x plus deux par x moins trois. '
                    'Près de moins deux, sans prendre cette valeur, simplifions le facteur x plus deux. '
                    'La limite vaut moins trois divisé par moins cinq. On comble le trou à la hauteur '
                    'trois cinquièmes. En trois, le dénominateur s’annule toujours.'
                ),
            ),
            narration=narration,
        )

    def _workbook_example(self):
        # MAT0339, cahier 5.1 B et C. Predict before revealing the graph.
        original = self.formula(r'R(x)=\frac{x^2-4}{x^2-x-6}', 40)
        factored = self.formula(r'R(x)=\frac{(x-2)(x+2)}{(x-3)(x+2)}'
                                r'\qquad D_R=\mathbb R\setminus\{-2,3\}', 38)
        self.new_page('Quelles valeurs faut-il exclure ?', original, factored)
        self.explain('Factorisez les deux polynômes. Quelles entrées faut-il exclure '
                     'avant de simplifier ?', original, hold=4, pause_after=6)
        self.explain('Au numérateur, on reconnaît une différence de carrés. '
                     'Au dénominateur, moins trois et deux ont pour somme moins un '
                     'et pour produit moins six. Le dénominateur s’annule en moins deux et en trois.',
                     factored, hold=6)

        reduced = self.formula(r'R(x)=\frac{x-2}{x-3}=1+\frac{1}{x-3}\quad(x\ne-2,\ x\ne3)', 38)
        hole_height = self.formula(r'\lim_{x\to-2}R(x)=\frac{-2-2}{-2-3}=\frac45', 38)
        self.new_page('Où manque-t-il un point ?', reduced, hole_height)
        self.explain(f'Sur ce domaine, on peut simplifier le facteur {tts.X} plus deux. '
                     'Le seul zéro est donc deux. Que se passe-t-il près de moins deux ?',
                     reduced, hold=5, pause_after=3)
        self.explain('Dans la fraction simplifiée, moins quatre divisé par moins cinq donne quatre cinquièmes. '
                     'C’est la hauteur du point manquant, car moins deux reste exclu.', hole_height, hold=5)

        ax = Axes(x_range=[-4, 6, 1], y_range=[-2, 4, 1], x_length=6.2,
                  y_length=3.72, tips=False, axis_config={'color': BLACK})
        # Split at both exclusions. At the pole, stop at the vertical viewport.
        branches = VGroup(*(ax.plot(workbook_value, x_range=[lo, hi, 0.02], color=BLACK)
                            for lo, hi in ((-4, -2.04), (-1.96, 8/3), (10/3, 6))))
        vertical = DashedLine(ax.c2p(3, -2), ax.c2p(3, 4), color=BLACK)
        hole = Circle(radius=0.09, color=BLACK, fill_color=WHITE, fill_opacity=1,
                      stroke_width=3).move_to(ax.c2p(-2, 4/5)).set_z_index(3)
        zero = Dot(ax.c2p(2, 0), radius=0.065, color=BLACK)
        plot = VGroup(ax, branches, vertical, hole, zero,
                      self.formula('-2', 27).next_to(ax.c2p(-2, 0), DOWN, buff=0.15),
                      self.formula('2', 27).next_to(zero, LEFT + DOWN, buff=0.10),
                      self.formula('3', 27).next_to(vertical, DOWN, buff=0.10),
                      ax.get_axis_labels(self.formula('x', 28), self.formula('y', 28)))
        results = VGroup(self.formula(r'R(2)=0', 36),
                         self.formula(r'\text{Trou en }(-2,\tfrac45)', 36),
                         self.formula(r'\text{Asymptote }x=3', 36)).arrange(DOWN, buff=0.45)
        combined = VGroup(plot, results).arrange(RIGHT, buff=0.75)
        self.new_page('Un zéro, un trou et une asymptote', combined)
        self.explain('Le point plein marque le zéro. Le cercle vide marque le trou. '
                     'En trois, le dénominateur réduit s’annule et le numérateur vaut un. '
                     'La hauteur devient donc arbitrairement grande en valeur absolue. '
                     'La droite verticale en pointillé est une asymptote.', combined, hold=7)
