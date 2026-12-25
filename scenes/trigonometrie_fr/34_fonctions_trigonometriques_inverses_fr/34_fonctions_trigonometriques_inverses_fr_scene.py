"""S10 — principal inverse trigonometric functions and branch restrictions."""
import math

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arc,
    Axes,
    Circle,
    DashedLine,
    DashedVMobject,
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
from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import panel

CHAPTERS = ('Choisir une branche injective', 'Lire les domaines et les compositions', 'Vérifier et s’entraîner')

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


class FonctionsTrigonometriquesInversesFR(TeachingScene):
    capsule_protocol = True

    def chapter_narration(self, spoken):
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def principal_angle(self):
        """Cahier 16.3 B. Read the two angles on the same horizontal chord."""
        radius = 2
        left = radius * (math.sqrt(3) * LEFT + UP) / 2
        right = radius * (math.sqrt(3) * RIGHT + UP) / 2
        circle = VGroup(
            Circle(radius=radius, color=BLACK, stroke_width=2),
            Line(LEFT * radius, RIGHT * radius, color=BLACK, stroke_width=2),
            Line(DOWN * radius, UP * radius, color=BLACK, stroke_width=2),
            Line([0, 0, 0], left, color=BLACK),
            Dot(left, color=BLACK),
            self.formula(r"5\pi/6", 32).next_to(left, LEFT, buff=0.24),
        )
        chord = DashedLine(left, right, color=BLACK, stroke_width=3)
        principal = VGroup(
            Arc(radius=radius, start_angle=-math.pi / 2, angle=math.pi, color=BLACK, stroke_width=8),
            Line([0, 0, 0], right, color=BLACK),
            Dot(right, color=BLACK),
            self.formula(r"\pi/6", 32).next_to(right, RIGHT, buff=0.24),
        )
        diagram = VGroup(circle, chord, principal)
        height = self.formula(r"\sin(5\pi/6)=\frac12", 39)
        interval = self.formula(r"-\frac{\pi}{2}\leq\theta\leq\frac{\pi}{2}", 38)
        result = self.formula(r"\arcsin\!\left(\sin\frac{5\pi}{6}\right)=\frac{\pi}{6}", 39)
        notes = VGroup(height, interval, result).arrange(DOWN, buff=0.48)
        self.new_page('Même ordonnée, quel angle retenir ?',
                      VGroup(diagram, notes).arrange(RIGHT, buff=1))
        self.explain(
            "À cinq pi sur six, le point du cercle unité est à gauche de l’axe vertical. "
            "Son ordonnée vaut un demi.", circle, height, hold=4,
        )
        self.explain(
            "Suivez l’horizontale. Quel angle entre moins pi sur deux et pi sur deux "
            "donne la même ordonnée ?", chord, interval, hold=4, pause_after=5,
        )
        self.explain(
            "Le demi-cercle de droite, en trait épais, correspond à cet intervalle. "
            "Par symétrie, l’angle cherché vaut pi moins cinq pi sur six, donc pi sur six.",
            principal, hold=4,
        )
        self.explain(
            "L’arcsinus renvoie donc pi sur six. Il faut vérifier l’intervalle principal "
            "avant de simplifier une composition.", result, hold=4,
        )

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, 'Fonctions trigonométriques inverses', 'Choisir la valeur principale\net conserver les restrictions de domaine.', narration=narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons choisir une branche injective, lire les domaines des fonctions et de leurs compositions, puis vérifier nos conclusions sur des exemples.', narration=narration)
        a = panel(self.formula(r'\sin\theta=\frac12\quad:\quad\theta=\ ?'))
        b = self.formula(r'\sin\frac\pi6=\sin\frac{5\pi}6=\frac12', 40)
        self.new_page('Un sinus, plusieurs angles', a, b)
        self.explain('Quel angle a pour sinus une moitié ? Nous utilisons désormais les radians.', a, hold=3)
        self.explain(
            'Les angles pi sur six et cinq pi sur six ont le même sinus, un demi. '
            'La fonction sinus n’est donc pas injective sur l’ensemble des réels. '
            'Pour définir sa réciproque, il faut choisir un intervalle.',
            b, hold=4,
        )

        ax = Axes(x_range=[-3.2, 3.2, 1], y_range=[-1.5, 1.5, 1],
                  x_length=6.4, y_length=3, tips=False, axis_config={'color': BLACK})
        full = DashedVMobject(
            ax.plot(math.sin, x_range=[-math.pi, math.pi], color=BLACK, stroke_width=2),
            num_dashes=60)
        principal = ax.plot(math.sin, x_range=[-math.pi / 2, math.pi / 2],
                            color=BLACK, stroke_width=6)
        first, second = ax.c2p(math.pi / 6, 0.5), ax.c2p(5 * math.pi / 6, 0.5)
        diagram = VGroup(ax, full, principal,
                         DashedLine(ax.c2p(-3.2, 0.5), ax.c2p(3.2, 0.5), color=BLACK),
                         Dot(first, color=BLACK), Dot(second, color=BLACK),
                         self.formula(r'\pi/6', 30).next_to(first, DOWN, buff=0.2),
                         self.formula(r'5\pi/6', 30).next_to(second, UP, buff=0.2),
                         ax.get_axis_labels(self.formula(r'\theta', 28), self.formula('y', 28)))
        self.new_page('Choisir une branche injective', diagram)
        self.explain(
            'Suivons le trait épais, de moins pi sur deux à pi sur deux. Sur cet intervalle, '
            'le sinus est strictement croissant. La droite horizontale à la hauteur un demi '
            'coupe cette branche en un seul point. Son abscisse est pi sur six.',
            diagram, hold=6,
        )

        play_chapter_outline(self, CHAPTERS, 1, 'Définissons les réciproques sur leurs domaines.', narration=narration)
        a = panel(self.formula(r'\arcsin:[-1,1]\longrightarrow[-\pi/2,\pi/2]', 38))
        b = self.formula(r'\arcsin(1/2)=\pi/6', 42)
        self.new_page('Arcsinus : la valeur principale', a, b)
        self.explain('La fonction arcsinus est la réciproque de cette branche. Son entrée doit être comprise entre moins un et un.', a, hold=4)
        self.explain('Sa sortie est l’unique angle de l’intervalle choisi qui possède ce sinus. '
                     'Ainsi, l’arcsinus d’un demi vaut pi sur six. L’arcsinus donne un angle, '
                     'tandis que l’inverse multiplicatif du sinus désigne un divisé par le sinus.', b, hold=4)

        a = panel(self.formula(r'\arccos:[-1,1]\longrightarrow[0,\pi]', 40))
        b = panel(self.formula(r'\arctan:\mathbb R\longrightarrow(-\pi/2,\pi/2)', 38))
        self.new_page('Deux autres choix de branche', a, b)
        self.explain('Pour le cosinus, on choisit l’intervalle de zéro à pi, où il est strictement décroissant. Sa réciproque est l’arccosinus.', a, hold=4)
        self.explain('Pour la tangente, on choisit l’intervalle ouvert de moins pi sur deux à pi sur deux. L’arctangente accepte tout réel, mais n’atteint pas les extrémités de cet intervalle.', b, hold=4)

        a = panel(self.formula(r'\sin(\arcsin x)=x\qquad(-1\le x\le1)', 38))
        b = panel(self.formula(r'\arcsin(\sin\theta)=\theta\qquad(-\pi/2\le\theta\le\pi/2)', 34))
        self.new_page('La composition dépend du domaine', a, b)
        self.explain(f"Pour {tts.char('x')} compris entre moins un et un, le sinus de son arcsinus "
                     f"redonne {tts.char('x')}.", a, hold=4)
        self.explain('Prenons maintenant le sinus de thêta, puis son arcsinus. On retrouve thêta exactement quand cet angle est compris entre moins pi sur deux et pi sur deux, bornes incluses.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 2, 'Testons les restrictions avec un contre-exemple.', narration=narration)
        self.principal_angle()

        a = panel(self.formula(r'\arccos(-1/2)=\ ?\qquad\arcsin(2)=\ ?', 38))
        b = self.formula(r'\arccos(-1/2)=2\pi/3;\quad\arcsin(2)\text{ non défini dans }\mathbb R', 32)
        self.guided_examples('fonctions_trigonometriques_inverses')
        self.new_page('À vous : contrôler entrée et sortie', a, b)
        self.explain('Cherchez la valeur principale de l’arccosinus de moins une moitié. Puis demandez-vous si l’arcsinus de deux existe comme nombre réel.', a, hold=6, pause_after=6)
        self.explain('Le cosinus de deux pi sur trois vaut moins un demi. Cet angle est compris entre zéro et pi. C’est donc la valeur de l’arccosinus cherchée. En revanche, aucun angle réel n’a pour sinus deux, car un sinus ne dépasse jamais un.', b, hold=4)
        play_lesson_closing(
            self, 'Fonctions trigonométriques inverses', ('Une réciproque utilise une branche injective.', 'Vérifier le domaine de l’entrée.', 'La sortie appartient à l’intervalle principal.'),
            r'\arcsin(-1/2)\qquad\arccos(-2)', 'Quelles expressions sont définies dans les réels ? Donnez leur valeur.',
            recap_spoken=(
                'En résumé, pour définir une fonction trigonométrique réciproque, on choisit une branche '
                'injective. Vérifiez que l’entrée est permise et que l’angle obtenu appartient à l’intervalle '
                'principal.'
            ),
            practice_spoken='Inversons les rôles. Pouvez-vous calculer dans les réels l’arcsinus de moins un demi et l’arccosinus de moins deux ? Donnez chaque valeur qui existe.',
            solution=PracticeSolution(
                formula=r'\arcsin(-1/2)=-\frac{\pi}{6},\qquad -2\notin[-1,1]',
                insight='Aucun angle réel n’a pour cosinus −2.',
                spoken='Le sinus de moins pi sur six vaut moins un demi. Cet angle est dans l’intervalle principal de l’arcsinus. En revanche, moins deux est hors du domaine de l’arccosinus.',
            ),
            narration=narration,
        )
