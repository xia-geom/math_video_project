"""S09 — sine and cosine laws in a nondegenerate general triangle."""
import math

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Angle,
    DashedLine,
    Dot,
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
from tools.expanded_teaching import WorkedDiagram
from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import panel

CHAPTERS = ('Associer côtés et angles : loi des sinus', 'Utiliser la loi des cosinus', 'Contrôler le choix et s’entraîner')

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


def cosine_side(a, b, angle_radians):
    if a <= 0 or b <= 0 or not 0 < angle_radians < math.pi:
        raise ValueError('Positive sides and an included angle strictly between zero and pi are required.')
    return math.sqrt(a * a + b * b - 2 * a * b * math.cos(angle_radians))


class LoisSinusCosinusFR(TeachingScene):
    capsule_protocol = True

    def chapter_narration(self, spoken):
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def ambiguous_triangles(self):
        # AC = 8 at 30 degrees. A circle of radius 5 about C meets AB twice.
        unit = 0.275
        foot = 8 * math.cos(math.pi / 6)
        height = 8 * math.sin(math.pi / 6)
        offset = math.sqrt(5**2 - height**2)
        a, c = [0, 0, 0], [foot * unit, height * unit, 0]
        far, near = [(foot + offset) * unit, 0, 0], [(foot - offset) * unit, 0, 0]
        return VGroup(
            Line(a, far, color=BLACK), Line(a, c, color=BLACK),
            Line(c, far, color=BLACK), DashedLine(c, near, color=BLACK, dash_length=0.11),
            Dot(near, color=BLACK, radius=0.055), Dot(far, color=BLACK, radius=0.055),
            self.formula('A', 30).next_to(a, DOWN, buff=0.12),
            self.formula('C', 30).next_to(c, UP, buff=0.12),
            self.formula('B_1', 30).next_to(far, DOWN, buff=0.12),
            self.formula('B_2', 30).next_to(near, DOWN, buff=0.12),
            self.formula(r'CB_1=CB_2=5', 29).move_to([1.35, -1, 0]),
        )

    def cosine_distance_diagram(self):
        # Illustrate the acute case; the same coordinate formula covers obtuse C.
        pc, pa, pb = [0, 0, 0], [1.95, 0, 0], [0.72, 1.10, 0]
        foot = [pb[0], 0, 0]
        base = Line(pc, pa, color=BLACK, stroke_width=3)
        side_a = Line(pc, pb, color=BLACK, stroke_width=3)
        side_c = Line(pa, pb, color=BLACK, stroke_width=3)
        diagram = VGroup(
            base, side_a, side_c,
            DashedLine(pb, foot, color=BLACK, stroke_width=2, dash_length=0.12),
            RightAngle(Line(foot, pa), Line(foot, pb), length=0.12, color=BLACK),
            Angle(base, side_a, radius=0.28, color=BLACK),
            self.formula('C', 30).next_to(pc, LEFT, buff=0.12),
            self.formula('A', 30).next_to(pa, RIGHT, buff=0.12),
            self.formula('B', 30).next_to(pb, UP, buff=0.12),
            self.formula('a', 30).next_to(side_a.get_center(), LEFT, buff=0.18),
            self.formula('b', 30).next_to(base, DOWN, buff=0.13),
            self.formula('c', 30).next_to(side_c.get_center(), RIGHT, buff=0.18),
        )
        case_label = self.formula(r'C\text{ aigu}', 29).next_to(diagram, UP, buff=0.18)
        return diagram.add(case_label)

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, 'Lois des sinus et des cosinus', 'Choisir une loi adaptée aux données\net associer chaque côté à l’angle opposé.', narration=narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons associer côtés et angles avec la loi des sinus, appliquer la loi des cosinus, puis choisir et vérifier la loi qui convient à un triangle.', narration=narration)
        pa, pb, pc = [-2, -0.9, 0], [2, -0.9, 0], [0.6, 1.4, 0]
        sa, sb, sc = Line(pb, pc, color=BLACK), Line(pa, pc, color=BLACK), Line(pa, pb, color=BLACK)
        diagram = VGroup(sa, sb, sc,
                         self.formula('A', 30).next_to(pa, LEFT, buff=0.12),
                         self.formula('B', 30).next_to(pb, RIGHT, buff=0.12),
                         self.formula('C', 30).next_to(pc, UP, buff=0.12),
                         self.formula('a', 32).next_to(sa.get_center(), RIGHT, buff=0.18),
                         self.formula('b', 32).next_to(sb.get_center(), LEFT, buff=0.18),
                         self.formula('c', 32).next_to(sc, DOWN, buff=0.18))
        self.new_page('Un triangle quelconque', diagram)
        self.explain(f'Dans un triangle non aplati, les angles sont nommés avec les lettres majuscules A, B et C, et les côtés avec les lettres minuscules {tts.char("a")}, b et c. Le côté {tts.char("a")} est opposé à l’angle A, le côté b à l’angle B et le côté c à l’angle C. Cette correspondance est essentielle.', diagram, hold=5)

        a = panel(self.formula(r'\frac{a}{\sin A}=\frac{b}{\sin B}=\frac{c}{\sin C}', 42))
        b = self.formula(r'A+B+C=180^\circ', 40)
        self.new_page('La loi des sinus', a, b)
        self.explain('Le rapport d’un côté au sinus de l’angle opposé est le même pour les trois côtés. On peut l’obtenir en exprimant une même hauteur de deux manières.', a, hold=5)
        self.explain('La somme des angles vaut cent quatre-vingts degrés. Dans un triangle non aplati, chaque angle est strictement compris entre zéro et cent quatre-vingts degrés. Son sinus est donc positif et la division est permise.', b, hold=4)

        a = panel(self.formula(r'A=30^\circ,\quad B=45^\circ,\quad a=2', 38))
        b = self.formula(r'b=\frac{a\sin B}{\sin A}=\frac{2(\sqrt2/2)}{1/2}=2\sqrt2', 38)
        self.new_page('Exemple : deux angles et un côté', a, b)
        self.explain('Supposons que A vaut trente degrés, B quarante-cinq degrés, et le côté opposé à l’angle A mesure deux. Le troisième angle vaut cent cinq degrés : les données sont compatibles.', a, hold=4)
        self.explain(f'La loi des sinus permet de calculer la longueur du côté b. On associe le côté b avec l’angle B, et le côté {tts.char("a")} avec l’angle A. Le résultat est deux racines de deux.', b, hold=5)

        play_chapter_outline(self, CHAPTERS, 1, 'Passons à deux côtés et leur angle compris.', narration=narration)
        a = panel(self.formula(r'c^2=a^2+b^2-2ab\cos C', 42))
        b = self.words('C est l’angle compris entre les côtés a et b.')
        self.new_page('La loi des cosinus', a, b)
        self.explain('La loi des cosinus relie deux côtés et leur angle compris au troisième côté.', a, hold=4)
        self.explain('Si C vaut quatre-vingt-dix degrés, son cosinus vaut zéro. On retrouve le théorème de Pythagore. Sinon, le terme supplémentaire corrige la relation.', b, hold=4)

        # MAT0339, exercices 15.2 et 15.3. The included angle lies at C.
        pc, pa = [0, 0, 0], [3.6, 0, 0]
        pb = [1.4, 1.4 * math.sqrt(3), 0]
        base = Line(pc, pa, color=BLACK)
        side_a = Line(pc, pb, color=BLACK)
        side_c = Line(pa, pb, color=BLACK)
        diagram = VGroup(
            base, side_a, side_c,
            Angle(base, side_a, radius=0.38, color=BLACK),
            self.formula('C', 30).next_to(pc, LEFT, buff=0.12),
            self.formula('A', 30).next_to(pa, RIGHT, buff=0.12),
            self.formula('B', 30).next_to(pb, UP, buff=0.12),
            self.formula('a=7', 30).next_to(side_a.get_center(), LEFT, buff=0.2),
            self.formula('b=9', 30).next_to(base, DOWN, buff=0.13),
            self.formula('c=?', 30).next_to(side_c.get_center(), RIGHT, buff=0.23),
            self.formula(r'60^\circ', 30).move_to([0.95, 0.52, 0]),
        )
        square = panel(self.formula(r'c^2=49+81-126\times\frac12=67', 38))
        length = panel(self.formula(r'c=\sqrt{67},\qquad 2<\sqrt{67}<16', 38))
        calculation = VGroup(square, length).arrange(DOWN, buff=0.32)
        self.new_page('Cahier 15.2 • Deux côtés et l’angle compris',
                      VGroup(diagram, calculation).arrange(RIGHT, buff=0.65))
        self.explain(
            'Dans la figure du cahier, les côtés de longueurs sept et neuf forment '
            'un angle de soixante degrés. On cherche le côté opposé à cet angle.',
            diagram, hold=5,
        )
        self.explain(
            'On applique la loi des cosinus. Le double produit vaut cent vingt-six. '
            'Le cosinus de soixante degrés vaut un demi. On soustrait donc soixante-trois '
            'de cent trente. On obtient soixante-sept pour le carré de la longueur.',
            square, hold=6,
        )
        self.explain(
            'Une longueur est positive. On retient la racine carrée de soixante-sept. '
            'Elle est bien comprise entre la différence et la somme des deux autres côtés, '
            'soit entre deux et seize.',
            length, hold=5,
        )

        play_chapter_outline(self, CHAPTERS, 2, 'Vérifions les ambiguïtés, puis choisissons la loi utile.', narration=narration)
        a = panel(self.formula(r'\sin30^\circ=\sin150^\circ=\frac12', 40))
        b = self.words('Un sinus connu ne détermine pas toujours un seul angle.')
        self.new_page('Attention au cas ambigu', a, b)
        self.explain('La loi des sinus peut fournir la valeur du sinus d’un angle. Mais trente et cent cinquante degrés ont le même sinus.', a, hold=4)
        self.explain('Avec deux côtés et un angle non compris, il peut exister zéro, un ou deux triangles. Il faut vérifier les autres données et la somme des angles, pas retenir automatiquement la première valeur de la calculatrice.', b, hold=5)

        a = self.words('Deux côtés et leur angle compris sont connus.')
        b = self.words('Commencer par la loi des cosinus.')
        self.guided_examples('lois_sinus_cosinus', diagrams={
            # The final step sets C to 90°. Retire the acute sketch at that change.
            1: WorkedDiagram(self.cosine_distance_diagram(), last_step=4),
            2: WorkedDiagram(self.ambiguous_triangles(), first_step=2),
        })
        self.new_page('À vous : choisir la loi utile', a, b)
        self.explain('Quelle loi permet de trouver directement le troisième côté quand on connaît deux côtés et leur angle compris ?', a, hold=6, pause_after=6)
        self.explain('La loi des cosinus. Si l’on connaît plutôt une paire côté-angle opposé et un autre angle, la loi des sinus est souvent la plus directe.', b, hold=4)
        play_lesson_closing(
            self, 'Lois des sinus et des cosinus', ('Associer chaque côté à son angle opposé.', 'Deux côtés et l’angle compris : loi des cosinus.', 'Avec un sinus connu, vérifier l’angle possible.'),
            r'a=3,\quad b=5,\quad C=120^\circ', 'L’angle compris devient obtus. Calculez la longueur du côté c.',
            recap_spoken=(
                'En résumé, associez chaque côté à l’angle opposé. Avec deux côtés et l’angle compris, '
                'utilisez la loi des cosinus. Si vous connaissez le sinus d’un angle, vérifiez aussi si son '
                'supplémentaire convient au triangle.'
            ),
            practice_spoken='Gardez les côtés de longueurs trois et cinq. Leur angle compris passe à cent vingt degrés. Quelle est la longueur du troisième côté ?',
            solution=PracticeSolution(
                formula=r'c^2=9+25-30\left(-\tfrac12\right)=49,\qquad c=7',
                insight='Le cosinus est négatif. Le terme correctif ajoute 15.',
                spoken='Le cosinus de cent vingt degrés vaut moins un demi. Dans la loi des cosinus, le terme correctif ajoute donc quinze à trente-quatre. Le carré de la longueur vaut quarante-neuf. La longueur vaut sept.',
            ),
            narration=narration,
        )
