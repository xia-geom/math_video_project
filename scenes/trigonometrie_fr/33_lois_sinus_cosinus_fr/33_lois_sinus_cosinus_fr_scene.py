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
from tools.teaching_chapters import play_chapter_outline, play_lesson_closing, play_lesson_opening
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
    def chapter_narration(self, spoken):
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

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
        play_chapter_outline(self, CHAPTERS, 0, 'Commençons par les données et la question.', narration=narration)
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
        self.explain('Les trois angles sont strictement positifs et leur somme vaut cent quatre-vingts degrés. On ne divise donc pas par un sinus nul.', b, hold=4)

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

        a = panel(self.formula(r'a=3,\quad b=4,\quad C=60^\circ', 40))
        b = self.formula(r'c^2=9+16-24\times\frac12=13', 40)
        c = self.formula(r'c=\sqrt{13}', 42)
        self.new_page('Deux côtés et l’angle compris', a, b, gap=0.35)
        self.explain('Prenons deux côtés de longueurs trois et quatre, séparés par un angle de soixante degrés.', a, hold=4)
        self.explain('Le cosinus de soixante degrés vaut une moitié. Le carré du côté opposé à cet angle vaut donc treize.', b, hold=4)
        self.new_page('Retenir la longueur positive', c)
        self.explain('Une longueur est positive : on retient la racine positive de treize.', c, hold=3)

        play_chapter_outline(self, CHAPTERS, 2, 'Vérifions les ambiguïtés, puis choisissons la loi utile.', narration=narration)
        a = panel(self.formula(r'\sin30^\circ=\sin150^\circ=\frac12', 40))
        b = self.words('Un sinus connu ne détermine pas toujours un seul angle.')
        self.new_page('Attention au cas ambigu', a, b)
        self.explain('La loi des sinus peut fournir la valeur du sinus d’un angle. Mais trente et cent cinquante degrés ont le même sinus.', a, hold=4)
        self.explain('Avec deux côtés et un angle non compris, il peut exister zéro, un ou deux triangles. Il faut vérifier les autres données et la somme des angles, pas retenir automatiquement la première valeur de la calculatrice.', b, hold=5)

        a = self.words('Deux côtés et leur angle compris sont connus.')
        b = self.words('Commencer par la loi des cosinus.')
        self.guided_examples('lois_sinus_cosinus', diagrams={1: self.cosine_distance_diagram()})
        self.new_page('À vous : choisir la loi utile', a, b)
        self.explain('Quelle loi permet de trouver directement le troisième côté quand on connaît deux côtés et leur angle compris ?', a, hold=6, pause_after=6)
        self.explain('La loi des cosinus. Si l’on connaît plutôt une paire côté-angle opposé et un autre angle, la loi des sinus est souvent la plus directe.', b, hold=4)
        play_lesson_closing(
            self, 'Lois des sinus et des cosinus', ('Associer chaque côté à son angle opposé.', 'Deux côtés et l’angle compris : loi des cosinus.', 'Avec un sinus connu, vérifier l’angle possible.'),
            '\\text{Deux côtés et leur angle compris sont connus.}', 'Quelle loi donne directement le troisième côté ?',
            recap_spoken='Associer chaque côté à son angle opposé. Deux côtés et l’angle compris : loi des cosinus. Avec un sinus connu, vérifier l’angle possible.', practice_spoken='Deux côtés et leur angle compris sont connus. Quelle loi donne directement le troisième côté ?', narration=narration,
        )
