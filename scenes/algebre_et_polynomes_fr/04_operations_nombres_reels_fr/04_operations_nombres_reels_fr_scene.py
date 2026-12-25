"""S01 — operations on real numbers; authored syllabus candidate."""
from contextlib import nullcontext

from manim import (
    BLACK,
    DOWN,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Dot,
    MathTex,
    NumberLine,
    Square,
    Tex,
    Text,
    VGroup,
    config,
)

from tools import tts
from tools.expanded_teaching import ExpandedTeachingScene as TeachingScene
from tools.teaching_chapters import (
    PracticeSolution,
    clear_lesson_content,
    play_chapter_outline,
    play_formula_steps,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import panel

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


def sixths(count):
    if not 0 <= count <= 6:
        raise ValueError('A unit contains six sixths.')
    return VGroup(*[
        Square(side_length=0.65, stroke_color=BLACK, stroke_width=2,
               fill_color=BLACK, fill_opacity=0.3 if i < count else 0)
        for i in range(6)
    ]).arrange(RIGHT, buff=0)



# Authored lesson navigation; stable catalogue identity: operations_nombres_reels.
LESSON_TITLE = 'Opérations sur les nombres réels'
LESSON_OBJECTIVE = 'Respecter les priorités, les signes\net les conditions sur les fractions.'
CHAPTERS = ('Respecter les priorités', 'Lire les signes et les carrés', 'Calculer avec les fractions', 'S’entraîner et vérifier')
CHAPTER_CUES = (
    'Dans cette capsule, nous allons respecter les priorités, lire les signes et les carrés, '
    'calculer avec les fractions, puis nous entraîner et vérifier nos calculs.',
    'Distinguons maintenant les signes et les parenthèses.',
    'Passons aux opérations sur les fractions.',
    'Reprenons les exemples, puis vérifions nos calculs.',
)
RECAP = ('Respecter les parenthèses et les priorités.', 'Distinguer l’opposé d’un carré et le carré d’un négatif.', 'Pour diviser, inverser le diviseur non nul.')
PRACTICE_TEX = r'(-3)^2-\frac56\div\frac5{12}'
PRACTICE_TASK = 'Calculez en écrivant les étapes\ndans l’ordre des priorités.'

class OperationsNombresReelsFR(TeachingScene):
    capsule_protocol = True

    def _card_narration(self, spoken):
        return nullcontext() if self.silent else self.voiceover(
            text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def _chapter(self, active, *, preserve_content=False):
        play_chapter_outline(self, CHAPTERS, active, CHAPTER_CUES[active],
                             narration=self._card_narration,
                             preserve_content=preserve_content)

    def _close_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE, RECAP, PRACTICE_TEX, PRACTICE_TASK,
            recap_spoken=(
                'En résumé, commencez par les parenthèses, puis les puissances. Pour les opérations de même '
                'priorité, avancez de gauche à droite. Vérifiez ce que le carré englobe. Pour diviser par une '
                'fraction non nulle, multipliez par son inverse.'
            ),
            practice_spoken=(
                'Le signe moins est maintenant dans les parenthèses. Calculez le carré de moins trois, '
                'puis retranchez le résultat de la division de cinq sixièmes par cinq douzièmes.'
            ),
            solution=PracticeSolution(
                formula=r'9-\frac56\times\frac{12}5=9-2=7',
                insight='Le carré porte sur le nombre négatif tout entier.',
                spoken=(
                    'Le carré de moins trois vaut neuf. Pour la division, multipliez cinq sixièmes par '
                    'douze cinquièmes. Les facteurs cinq se simplifient. Douze divisé par six donne '
                    'deux. Il reste neuf moins deux, soit sept.'
                ),
            ),
            narration=self._card_narration,
        )

    def _workbook_example(self):
        play_formula_steps(
            self, "Cahier 1.2 B · Où est la base ?",
            (
                (r"(-2)^4\qquad -2^4\qquad (-2)^{-2}\qquad -2^{-2}",
                 "Dans chaque expression, repérez le nombre élevé à une puissance. "
                 "Quelles expressions seront négatives ?", 9),
                (r"\boxed{(-2)}^4=16\qquad -\boxed{2}^4=-(2^4)=-16",
                 "La base est encadrée. À gauche, on multiplie quatre facteurs négatifs. "
                 "À droite, on prend l’opposé de deux à la puissance quatre.", 6),
                (r"(-2)^{-2}=\frac{1}{(-2)^2}=\frac14\qquad "
                 r"-2^{-2}=-\frac1{2^2}=-\frac14",
                 "L’exposant moins deux demande de prendre l’inverse du carré. "
                 "C’est possible puisque les bases sont non nulles. À droite, le signe moins reste à l’extérieur.", 7),
                (r"-16<-\tfrac14<\tfrac14<16",
                 "On peut maintenant ranger les résultats. Les deux nombres négatifs sont "
                 "ceux où le signe moins se trouve en dehors de la puissance.", 5),
            ),
            narration=self._card_narration,
        )

    def construct(self):
        self.setup_narration()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._card_narration)
        self._chapter(0)
        a = panel(self.formula(r'2+3\times4\quad\text{ou}\quad(2+3)\times4\ ?'))
        b = self.words('Les parenthèses changent le calcul.')
        self.new_page('Quel calcul effectue-t-on ?', a, b)
        self.explain('Ces deux expressions contiennent les mêmes nombres. Mais les parenthèses ne demandent pas le même calcul.', a, hold=3)
        self.explain('Commençons par les parenthèses, puis les puissances. Les multiplications et les divisions ont la même priorité. On les effectue de gauche à droite. On fait ensuite de même pour les additions et les soustractions.', b, hold=3)

        a = panel(self.formula(r'2+3\times4=2+12=14'))
        b = panel(self.formula(r'(2+3)\times4=5\times4=20'))
        self.new_page('Respecter les priorités', a, b)
        self.explain('Sans parenthèses, le produit trois fois quatre est calculé avant l’addition.', a, hold=3)
        self.explain('Avec les parenthèses, on additionne deux et trois avant de multiplier. Pour des opérations de même priorité, on procède de gauche à droite.', b, hold=3)

        self._chapter(1)
        line = NumberLine(x_range=[-4, 4, 1], length=8, include_numbers=True,
                          color=BLACK, font_size=28, decimal_number_config={'color': BLACK})
        arrow = Arrow(line.n2p(-1) + 0.5 * UP, line.n2p(2) + 0.5 * UP,
                      buff=0, color=BLACK)
        move = self.formula('+3', 32).next_to(arrow, UP, buff=0.12)
        diagram = VGroup(line, arrow, move, Dot(line.n2p(-1), color=BLACK),
                         Dot(line.n2p(2), color=BLACK))
        a = panel(self.formula(r'-1-(-3)=-1+3=2'))
        self.new_page('Soustraire un nombre négatif', diagram, a)
        self.explain('Partons de moins un. Soustraire moins trois revient à ajouter trois : on se déplace de trois unités vers la droite.', diagram, hold=4)
        self.explain('Le résultat est deux. Le signe de l’opération et le signe du nombre ont des rôles différents.', a, hold=3)

        a = panel(self.formula(r'-3^2=-(3^2)=-9'))
        b = panel(self.formula(r'(-3)^2=(-3)\times(-3)=9'))
        self.new_page('Quel nombre est mis au carré ?', a, b)
        self.explain('Sans parenthèses, l’exposant porte uniquement sur le nombre trois. Trois au carré donne neuf. On prend ensuite son opposé, moins neuf.', a, hold=3)
        self.explain('Avec les parenthèses, le carré porte sur moins trois tout entier. Le produit de deux nombres négatifs est positif.', b, hold=3)

        clear_lesson_content(self)
        self._workbook_example()
        self._chapter(2)
        left = VGroup(self.formula(r'\frac12=\frac36', 38), sixths(3)).arrange(DOWN, buff=0.35)
        right = VGroup(self.formula(r'\frac13=\frac26', 38), sixths(2)).arrange(DOWN, buff=0.35)
        bars = VGroup(left, right).arrange(RIGHT, buff=0.8)
        a = panel(self.formula(r'\frac12+\frac13=\frac36+\frac26=\frac56', 40))
        self.new_page('Additionner des parts de même taille', bars, a)
        self.explain('Chaque barre représente la même unité, découpée en six parts égales. Une moitié vaut trois sixièmes et un tiers vaut deux sixièmes.', bars, hold=4)
        self.explain('On additionne les nombres de sixièmes. On n’additionne pas les dénominateurs.', a, hold=4)

        a = panel(self.formula(r'\frac{a}{b}\div\frac{c}{d}=\frac{a}{b}\times\frac{d}{c}', 40))
        b = self.formula(r'b\ne0,\quad c\ne0,\quad d\ne0', 36)
        c = self.words('Diviser par zéro n’est jamais permis.')
        self.new_page('Diviser : vérifier les conditions', a, b, c, gap=0.35)
        self.explain('Diviser par une fraction non nulle revient à multiplier par son inverse.', a, hold=3)
        self.explain('Les deux dénominateurs doivent être non nuls. Le numérateur de la fraction par laquelle on divise doit aussi être non nul.', b, c, hold=4)

        self._chapter(3)
        a = panel(self.formula(r'-2^2+\frac12\div\frac14\ =\ ?'))
        b = self.formula(r'-4+2=-2')
        self.guided_examples('operations_nombres_reels')
        self.new_page('À vous de vérifier', a, b)
        self.explain('À vous de jouer. Élève-t-on deux ou moins deux au carré ? Dans la division qui suit, faut-il inverser un demi ou un quart ? Écrivez les deux étapes avant de vérifier.', a, hold=6, pause_after=6)
        self.explain('Le premier terme vaut moins quatre. Une moitié divisée par un quart vaut deux. Le résultat est donc moins deux.', b, hold=4)
        self.wait(1)
        self._close_lesson()
