"""Read a horizontal shift from a factored argument and track characteristic points."""
import math

from manim import (
    BLACK,
    DOWN,
    LEFT,
    UP,
    WHITE,
    Arrow,
    Axes,
    Dot,
    VGroup,
    config,
)

from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import TeachingScene

LESSON_TITLE = 'Lire le déphasage'
LESSON_OBJECTIVE = 'Factoriser l’argument\npour retrouver le déplacement horizontal.'
CHAPTERS = (
    'Factoriser l’argument',
    'Déplacer et contrôler le motif',
    'Généraliser et s’exercer',
)

config.background_color = WHITE


class DephasageFactorisationFR(TeachingScene):
    capsule_protocol = True

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE, narration=narration)
        play_chapter_outline(
            self, CHAPTERS, 0, 'Dans cette capsule, nous allons factoriser l’argument du sinus, vérifier le déplacement du motif, puis appliquer la règle à un nouvel exemple.',
            narration=narration,
        )
        self._question()
        self._factor_and_locate()
        play_chapter_outline(
            self, CHAPTERS, 1, 'Suivons les points du graphe, puis testons le décalage proposé.',
            narration=narration,
        )
        self._move_characteristic_points()
        self._check_wrong_shift()
        play_chapter_outline(
            self, CHAPTERS, 2, 'Formulons la règle générale avant de la vérifier sur un autre exemple.',
            narration=narration,
        )
        self._general_rule()
        self._self_check()
        self._closing()

    def _question(self):
        expression = self.formula(r'f(x)=\sin(2x-\pi)', 54)
        guess = self.formula(r'\text{déplacement vers la droite de }\pi\;?', 38, BLACK)
        reminder = self.formula(r'\sin\bigl(B(x-C)\bigr)', 48, BLACK)
        self.new_page('Le déphasage se lit après factorisation', expression,
                      guess, reminder, gap=0.6)
        self.explain(
            'L’argument du sinus est la différence entre deux fois x et pi. '
            'Faut-il déplacer la courbe de pi vers la droite ? Pour répondre, '
            'il faut aussi tenir compte du coefficient de x.', expression, guess)
        self.explain(
            'La forme qui permet de lire directement le déplacement est '
            'le sinus du produit de B par la différence x moins C. '
            'Les parenthèses sont essentielles : B multiplie toute cette différence.', reminder)

    def _factor_and_locate(self):
        factor = self.formula(r'2x-\pi=2\left(x-\frac\pi2\right)', 50)
        root = self.formula(r'2x-\pi=0\quad\Longleftrightarrow\quad x=\frac\pi2', 44)
        shift = self.formula(r'C=\frac\pi2\quad\text{vers la droite}', 42, BLACK)
        self.new_page('Retrouver le zéro de l’argument', factor, root, shift)
        self.explain(
            'Mettons deux en facteur. Pour retrouver moins pi après '
            'développement, il faut écrire moins pi sur deux dans la '
            'parenthèse. Le déplacement lu sous cette forme est donc '
            'pi sur deux vers la droite.', factor, shift)
        self.explain(
            'On peut le contrôler sans mémoriser une règle de signe. '
            'Demandons pour quelle entrée l’argument vaut zéro. Deux x '
            'moins pi s’annule en pi sur deux. À cet endroit, le sinus '
            'traverse sa médiane en montant.', root)

    def _move_characteristic_points(self):
        axes = Axes(x_range=[0, 1.65 * math.pi, math.pi / 2],
                    y_range=[-1.5, 1.5, 1], x_length=9.3, y_length=2.6,
                    axis_config={'color': BLACK, 'include_tip': False})
        x_labels = VGroup(*(self.formula(tex, 24).next_to(
            axes.c2p(x, -1.5), DOWN, buff=0.10) for x, tex in [
                (0, '0'), (math.pi / 2, r'\pi/2'), (math.pi, r'\pi'),
                (3 * math.pi / 2, r'3\pi/2')]))
        y_labels = VGroup(*(self.formula(str(y), 24).next_to(
            axes.c2p(0, y), LEFT, buff=0.12) for y in [-1, 1]))
        curve = axes.plot(lambda x: math.sin(2 * x), x_range=[0, math.pi],
                          color=BLACK)
        sample_x = [k * math.pi / 4 for k in range(5)]
        points = VGroup(*(Dot(axes.c2p(x, math.sin(2 * x)), radius=0.065,
                              color=BLACK) for x in sample_x))
        displacement = Arrow(axes.c2p(0, 1.45), axes.c2p(math.pi / 2, 1.45),
                             color=BLACK, buff=0, stroke_width=3)
        distance_label = self.formula(r'+\pi/2', 28, BLACK)
        distance_label.next_to(displacement, UP, buff=0.10)
        graph = VGroup(axes, x_labels, y_labels, curve, points,
                       displacement, distance_label)
        labels = self.formula(r'\sin(2x)\quad\longrightarrow\quad'
                              r'\sin\left(2\left(x-\frac\pi2\right)\right)', 36)
        self.new_page('Suivre les mêmes points du motif', labels, graph, gap=0.35)
        self.explain(
            'Regardons une période de sinus de deux x. Les cinq points '
            'marqués indiquent le départ, le maximum, le passage descendant, '
            'le minimum et le retour. La période vaut pi : le coefficient '
            'deux resserre le motif horizontalement.',
            labels, axes, x_labels, y_labels, curve, points)
        self.explain(
            'Translatons maintenant tout ce motif de pi sur deux. Chaque '
            'point conserve sa hauteur et reçoit la même augmentation '
            'd’abscisse. Le départ se place en pi sur deux; le maximum '
            'se place en trois pi sur quatre.', displacement, distance_label)
        delta = axes.c2p(math.pi / 2, 0) - axes.c2p(0, 0)
        self.play(curve.animate.shift(delta), points.animate.shift(delta), run_time=2)
        first = self.formula(r'x=\pi/2', 28, BLACK)
        # Keep the right end of the label clear of the rising branch.
        first.next_to(points[0], UP, buff=0.15).shift(LEFT * 0.6)
        self.page.add(first)
        self.explain(
            'Nous obtenons bien la fonction initiale. Le déplacement du '
            'dessin et la factorisation racontent la même opération. '
            'Aucune hauteur n’a changé, et la longueur d’une période '
            'est toujours pi.', first)

    def _check_wrong_shift(self):
        intended = self.formula(r'f(\pi/4)=\sin(-\pi/2)=-1', 44)
        wrong = self.formula(r'h(x)=\sin\bigl(2(x-\pi)\bigr)', 42, BLACK)
        value = self.formula(r'h(\pi/4)=\sin(-3\pi/2)=1', 44, BLACK)
        conclusion = self.formula(r'f(\pi/4)\ne h(\pi/4)', 40, BLACK)
        self.new_page('Tester le décalage proposé', intended, wrong, value,
                      conclusion, gap=0.4)
        self.explain(
            'Pourquoi pi serait-il incorrect dans cet exemple ? Testons '
            'l’entrée pi sur quatre. La fonction demandée donne moins un. '
            'La formule construite avec un décalage de pi donne plus un. '
            'Une seule entrée suffit à distinguer les deux courbes.',
            intended, wrong, value, conclusion, hold=1.6)

    def _self_check(self):
        expression = self.formula(r'g(x)=\sin(4x-\pi)', 54)
        fill = self.formula(r'4x-\pi=4(x-C)\qquad C=\;?', 46)
        prompt = self.words('Quel décalage lit-on dans cette factorisation ?', 28)
        self.new_page('À vous de factoriser', expression, fill, prompt, gap=0.65)
        self.explain(
            'Prenez le sinus de la différence entre quatre fois x et pi. Complétez '
            'la factorisation exacte : quatre multiplié par la différence x moins C. '
            'Donnez ensuite le déplacement qu’elle permet de lire. '
            'Vérifiez votre valeur en développant les parenthèses.',
            expression, fill, prompt, pause_after=6)
        factor = self.formula(r'4x-\pi=4\left(x-\frac\pi4\right)', 48)
        answer = self.formula(r'C=\frac\pi4\quad\text{vers la droite}', 44, BLACK)
        zero = self.formula(r'4(\pi/4)-\pi=0', 42)
        self.new_page('La constante est divisée par quatre', factor, answer, zero)
        self.explain(
            'Il faut écrire pi sur quatre. Quatre fois pi sur quatre '
            'redonne pi, et l’argument s’annule bien à cette entrée. '
            'Le déplacement lu dans la factorisation est donc pi '
            'sur quatre vers la droite.', factor, answer, zero)

    def _general_rule(self):
        rule = self.formula(r'Bx-\varphi=B\left(x-\frac{\varphi}{B}\right)'
                            r',\qquad B\ne0', 40)
        idea = self.words('Factoriser, puis contrôler un point du graphe.', 29, BLACK)
        source = self.words('MAT0339 : M16.7 • C16.2 A, adapté', 28)
        self.new_page('Factoriser le modèle général', rule, idea, source, gap=0.65)
        self.explain(
            'Dans la différence entre B fois x et phi, mettez B en facteur. '
            'Le décalage horizontal vaut phi divisé par B, à condition que B soit non nul. '
            'Une période entière peut ensuite être ajoutée au décalage '
            'sans changer la courbe. Gardez le réflexe de contrôler '
            'un point caractéristique.', rule, idea, source)

    def _closing(self):
        # Références conservées dans le catalogue et le README : Manuel 16.7 · Cahier 16.2 A, adapté.
        play_lesson_closing(
            self, LESSON_TITLE,
            (
                'Factoriser le coefficient de x.',
                'Contrôler un point caractéristique.',
                'Une période de plus donne la même courbe.',
            ),
            r"f(x)=3\sin(2x-\pi/2)-1",
            'Quel est le décalage horizontal ? Vérifiez la période.',
            recap_spoken=(
                'En résumé, mettez en facteur le coefficient de la variable avant de lire le décalage '
                'horizontal. Vérifiez un point caractéristique. Deux décalages qui diffèrent d’une période '
                'donnent la même courbe.'
            ),
            practice_spoken=(
                'Cette fois, l’argument du sinus est la différence entre deux fois x et pi sur deux. '
                'Factorisez cet argument. De combien le graphe est-il décalé vers la droite ? '
                'Quelle est sa période ?'
            ),
            solution=PracticeSolution(
                formula=r"2x-\frac{\pi}{2}=2\left(x-\frac{\pi}{4}\right),\qquad T=\frac{2\pi}{2}=\pi",
                insight='Le décalage vers la droite vaut un quart de la période.',
                spoken=(
                    'Après factorisation, on lit un décalage de pi sur quatre vers la droite. La période est '
                    'pi. Le décalage représente donc un quart de la période.'
                ),
            ),
            narration=None if self.silent else self.chapter_narration,
        )
