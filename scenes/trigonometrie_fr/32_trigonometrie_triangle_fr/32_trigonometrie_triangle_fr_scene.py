"""S08 — right-triangle ratios, with the angle and side roles explicit."""
import math

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Angle,
    Line,
    MathTex,
    RightAngle,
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

CHAPTERS = ('Choisir l’angle et nommer les côtés', 'Construire et utiliser les rapports', 'Vérifier et s’entraîner')

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


class TrigonometrieTriangleFR(TeachingScene):
    capsule_protocol = True

    def chapter_narration(self, spoken):
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def right_triangle(self, width, height, labels, *, angle_label=None):
        a, b, c = [0, 0, 0], [width, 0, 0], [width, height, 0]
        base = Line(a, b, color=BLACK, stroke_width=3)
        opposite = Line(b, c, color=BLACK, stroke_width=3)
        hypotenuse = Line(a, c, color=BLACK, stroke_width=3)
        diagram = VGroup(
            base, opposite, hypotenuse,
            RightAngle(Line(b, a), opposite, length=0.14, color=BLACK),
            self.formula(labels[0], 30).next_to(base, DOWN, buff=0.13),
            self.formula(labels[1], 30).next_to(opposite, RIGHT, buff=0.13),
            self.formula(labels[2], 30).next_to(hypotenuse.get_center(), UP + LEFT, buff=0.12),
        )
        if angle_label is not None:
            half_angle = math.atan2(height, width) / 2
            diagram.add(
                Angle(base, hypotenuse, radius=0.24, color=BLACK),
                self.formula(angle_label, 30).move_to(
                    [0.14 + 0.62 * math.cos(half_angle), 0.62 * math.sin(half_angle), 0],
                ),
            )
        return diagram

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, 'Trigonométrie du triangle', 'Choisir un rapport trigonométrique\nen repérant l’angle et les côtés.', narration=narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons choisir un angle et nommer les côtés, construire les rapports trigonométriques, puis les utiliser et vérifier le résultat.', narration=narration)
        a, b, c = [-1.8, -1, 0], [1.2, -1, 0], [1.2, 1.25, 0]
        base = Line(a, b, color=BLACK)
        opposite = Line(b, c, color=BLACK)
        hypotenuse = Line(a, c, color=BLACK)
        angle = Angle(base, hypotenuse, radius=0.45, color=BLACK)
        right = RightAngle(Line(b, a), Line(b, c), length=0.2, color=BLACK)
        diagram = VGroup(base, opposite, hypotenuse, angle, right,
                         self.formula('4', 32).next_to(base, DOWN, buff=0.18),
                         self.formula('3', 32).next_to(opposite, RIGHT, buff=0.18),
                         self.formula('5', 32).next_to(hypotenuse.get_center(), UP + LEFT, buff=0.18),
                         self.formula(r'\theta', 30).move_to([-1.12, -0.8, 0]))
        self.new_page('Un triangle rectangle, un angle choisi', diagram)
        self.explain('Voici un triangle rectangle dont les côtés mesurent trois, quatre et cinq. L’angle theta est celui situé à gauche, pas l’angle droit.', diagram, hold=5)

        a = self.words('Hypoténuse : côté opposé à l’angle droit.')
        b = self.words('Opposé et adjacent : par rapport à l’angle choisi.')
        self.new_page('Nommer les côtés sans ambiguïté', a, b)
        self.explain('L’hypoténuse est le côté de longueur cinq. C’est toujours le côté opposé à l’angle droit.', a, hold=4)
        self.explain('Pour notre angle theta, le côté opposé mesure trois. Le côté adjacent, autre que l’hypoténuse, mesure quatre. Si l’on change d’angle aigu, les rôles opposé et adjacent s’échangent.', b, hold=5)

        play_chapter_outline(self, CHAPTERS, 1, 'Construisons les trois rapports trigonométriques.', narration=narration)
        a = self.formula(r'\sin\theta=\frac{\text{opposé}}{\text{hypoténuse}}=\frac35', 40)
        b = self.formula(r'\cos\theta=\frac{\text{adjacent}}{\text{hypoténuse}}=\frac45', 40)
        c = self.formula(r'\tan\theta=\frac{\text{opposé}}{\text{adjacent}}=\frac34', 40)
        triangle = self.right_triangle(3.2, 2.4, ('4', '3', '5'), angle_label=r'\theta')
        ratios = VGroup(panel(a), panel(b)).arrange(DOWN, buff=0.4)
        self.new_page('Sinus et cosinus', VGroup(triangle, ratios).arrange(RIGHT, buff=0.85))
        self.explain('En face de thêta, le côté vertical mesure trois. Le sinus rapporte cette longueur à celle de l’hypoténuse, cinq. On obtient trois cinquièmes.', triangle, ratios[0], hold=4)
        self.explain('Le cosinus compare le côté adjacent, ici la base, à l’hypoténuse. Il vaut quatre cinquièmes.', ratios[1], hold=4)
        same_angle = triangle.copy()
        tangent = panel(c)
        self.new_page('La tangente', VGroup(same_angle, tangent).arrange(RIGHT, buff=0.85))
        self.explain('La tangente compare le côté opposé au côté adjacent. Elle vaut trois quarts. Ces définitions concernent ici un angle aigu d’un triangle rectangle.', same_angle, tangent, hold=4)

        a = panel(self.formula(r'\frac{3}{5}=\frac{6}{10},\qquad\frac45=\frac8{10}', 40))
        b = self.words('Agrandir le triangle conserve les rapports.')
        similar_triangles = VGroup(
            self.right_triangle(1.08, 0.81, ('4', '3', '5'), angle_label=r'\theta'),
            self.right_triangle(2.16, 1.62, ('8', '6', '10'), angle_label=r'\theta'),
        ).arrange(RIGHT, aligned_edge=DOWN, buff=0.95)
        self.new_page('Même angle, mêmes rapports', similar_triangles, a, b, gap=0.23)
        self.explain('Si l’on multiplie toutes les longueurs par deux, les rapports ne changent pas.', similar_triangles, a, hold=4)
        self.explain('Des triangles rectangles ayant le même angle aigu sont semblables. Les longueurs changent avec l’échelle, mais pas ces rapports.', b, hold=4)

        # MAT0339, exercice 15.1. The angle is measured at ground level.
        building = self.right_triangle(
            1.8, 1.8 * math.tan(math.radians(52)),
            (r'40\,\mathrm{m}', 'h', r'\text{visée}'), angle_label=r'52^\circ',
        )
        relation = panel(self.formula(r'\tan52^\circ=\frac{h}{40}', 38))
        height = panel(self.formula(r'h=40\tan52^\circ\approx51{,}20\,\mathrm{m}', 38))
        calculation = VGroup(relation, height).arrange(DOWN, buff=0.32)
        self.new_page('Cahier 15.1 • La hauteur d’un bâtiment',
                      VGroup(building, calculation).arrange(RIGHT, buff=0.9))
        self.explain(
            'À quarante mètres du pied d’un bâtiment, on voit le sommet sous un angle de '
            'cinquante-deux degrés. Le sol est horizontal et l’instrument est au sol. '
            'Comment trouver la hauteur sans mesurer la ligne de visée ?',
            building, hold=6,
        )
        self.explain(
            'On connaît le côté adjacent et on cherche le côté opposé. '
            'La tangente relie ces deux côtés sans faire intervenir l’hypoténuse.',
            relation, hold=5,
        )
        self.explain(
            'En mode degrés, on obtient environ cinquante et un mètres et vingt centimètres. '
            'L’angle dépasse quarante-cinq degrés. La hauteur doit donc dépasser quarante mètres.',
            height, hold=6,
        )

        play_chapter_outline(self, CHAPTERS, 2, 'Relions les rapports à Pythagore, puis changeons d’angle.', narration=narration)
        a = panel(self.formula(r'\sin^2\theta+\cos^2\theta=\frac9{25}+\frac{16}{25}=1', 36))
        b = self.words('Une vérification issue du théorème de Pythagore.')
        self.new_page('Relier les rapports à la géométrie', a, b)
        self.explain('Dans le triangle trois, quatre, cinq, la somme du carré du sinus et du carré du cosinus vaut un.', a, hold=4)
        self.explain('C’est le théorème de Pythagore divisé par le carré de l’hypoténuse. Les formules sont liées à la géométrie.', b, hold=4)

        a = self.words('Cette fois, on choisit l’angle du haut.')
        b = self.formula(r'\sin\varphi=\frac45,\quad\cos\varphi=\frac35,\quad\tan\varphi=\frac43', 38)
        self.guided_examples('trigonometrie_triangle', diagrams={
            1: self.right_triangle(1.0, math.sqrt(3), ('d', 'h', '5'), angle_label=r'60^\circ'),
            2: self.right_triangle(1.9, 1.9 / math.sqrt(3), ('6', 'h', 'c'), angle_label=r'30^\circ'),
        })
        other = self.right_triangle(3.2, 2.4, ('4', '3', '5'))
        top = [3.2, 2.4, 0]
        other.add(Angle(Line(top, [0, 0, 0]), Line(top, [3.2, 0, 0]), radius=0.38, color=BLACK),
                  self.formula(r'\varphi', 32).move_to([2.82, 1.65, 0]))
        solution = panel(b)
        details = VGroup(a, solution).arrange(DOWN, buff=0.55)
        self.new_page('À vous • Changer l’angle de référence',
                      VGroup(other, details).arrange(RIGHT, buff=0.65))
        self.explain('Gardons le même triangle, mais choisissons l’angle du haut, phi. Quels sont son sinus, son cosinus et sa tangente ?', other, a, hold=6, pause_after=6)
        self.explain('Le côté opposé devient quatre et l’adjacent devient trois. L’hypoténuse reste cinq. On obtient quatre cinquièmes, trois cinquièmes et quatre tiers.', solution, hold=4)
        play_lesson_closing(
            self, 'Trigonométrie du triangle', ('Repérer d’abord l’angle de référence.', 'Nommer opposé, adjacent et hypoténuse.', 'Choisir le rapport qui relie les données.'),
            r'\text{Triangle rectangle de côtés }5,\ 12,\ 13',
            'Donnez les trois rapports pour l’angle opposé au côté de longueur 12.',
            recap_spoken=(
                'En résumé, choisissez d’abord l’angle aigu de référence. Repérez le côté opposé, le côté '
                'adjacent et l’hypoténuse. Utilisez le rapport qui relie les longueurs connues à celle que '
                'vous cherchez.'
            ),
            practice_spoken='Dans un triangle rectangle de côtés cinq, douze et treize, trouvez le sinus, le cosinus et la tangente de l’angle opposé au côté de longueur douze.',
            solution=PracticeSolution(
                formula=r'\sin\alpha=\frac{12}{13},\qquad\cos\alpha=\frac5{13},\qquad\tan\alpha=\frac{12}{5}',
                insight='L’hypoténuse mesure 13 et le côté adjacent mesure 5.',
                spoken='L’hypoténuse mesure treize. Le côté opposé mesure douze et le côté adjacent, cinq. Le sinus vaut donc douze treizièmes, le cosinus cinq treizièmes et la tangente douze cinquièmes.',
            ),
            narration=narration,
        )
