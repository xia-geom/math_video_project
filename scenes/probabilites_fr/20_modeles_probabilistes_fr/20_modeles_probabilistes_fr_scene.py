"""S03 — elementary probability models, not just counting outcomes."""
from fractions import Fraction

from manim import BLACK, DOWN, RIGHT, WHITE, MathTex, Square, Tex, Text, VGroup, config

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

FAIR_WEIGHTS = (Fraction(1, 6),) * 6
BIASED_WEIGHTS = (Fraction(1, 10),) * 5 + (Fraction(1, 2),)
EVEN = {2, 4, 6}
LARGE = {4, 5, 6}


def event_probability(event, weights):
    if len(weights) != 6 or any(w < 0 for w in weights) or sum(weights) != 1:
        raise ValueError('Six nonnegative probabilities summing to one are required.')
    if not set(event) <= set(range(1, 7)):
        raise ValueError('Event outside the sample space.')
    return sum((weights[i - 1] for i in set(event)), Fraction(0))


LESSON_TITLE = 'Modèles probabilistes\nélémentaires'
LESSON_OBJECTIVE = 'Définir les issues et leurs probabilités,\npuis calculer un événement.'
CHAPTERS = ('Univers et événements', 'Choisir les probabilités', 'Combiner des événements', 'S’entraîner et vérifier')


class ModelesProbabilistesFR(TeachingScene):
    capsule_protocol = True

    def two_dice(self):
        """Cahier 8.1 A. A cell is an ordered pair, its entry is the sum."""
        grid = VGroup()
        highlights = VGroup()
        for red in range(1, 7):
            grid.add(self.formula(str(red), 33).move_to([0, -0.57 * red, 0]))
            grid.add(self.formula(str(red), 33).move_to([0.57 * red, 0, 0]))
            for blue in range(1, 7):
                cell = Square(side_length=0.57, color=BLACK, stroke_width=1.4)
                cell.move_to([0.57 * blue, -0.57 * red, 0])
                grid.add(cell, self.formula(str(red + blue), 29).move_to(cell))
                if red + blue == 8:
                    highlights.add(cell.copy().set_fill(BLACK, opacity=0.18).set_stroke(width=3))
        axes = self.words('Ligne  •  dé rouge     Colonne  •  dé bleu', 24)
        table = VGroup(axes, VGroup(grid, highlights)).arrange(DOWN, buff=0.22)
        sample = self.formula(r"\Omega=\{1,\ldots,6\}^2", 38)
        question = self.words("Quels couples donnent 8 ?", 28)
        pairs = self.formula(r"A=\left\{\begin{gathered}(2,6),(3,5),(4,4),\\(5,3),(6,2)\end{gathered}\right\}", 35)
        answer = self.formula(r"P(A)=\frac{5}{36}", 40)
        column = VGroup(sample, question, pairs, answer).arrange(DOWN, buff=0.38)
        body = VGroup(table, column).arrange(RIGHT, buff=0.9)
        self.new_page('Deux dés, une même somme', body)
        self.explain(
            "Lançons deux dés équilibrés de manière indépendante. La ligne indique le dé rouge, "
            "la colonne le dé bleu. Chaque case correspond à un couple ordonné. "
            "Le nombre inscrit dans la case est la somme des deux dés.",
            axes, grid, sample, hold=5,
        )
        self.explain(
            "Quels couples donnent une somme de huit ? Cherchez une case par ligne. "
            "La première ligne en contient-elle une ?", question, hold=4, pause_after=5,
        )
        self.explain(
            "Avec un sur le dé rouge, il faudrait sept sur le dé bleu. C’est impossible. "
            "En revanche, deux et six conviennent, tout comme six et deux. "
            "Ces deux couples occupent des cases différentes.", highlights, pairs, hold=5,
        )
        self.explain(
            "Les trente-six couples sont équiprobables. Cinq donnent huit, d’où cinq sur trente-six. "
            "Comparez avec la somme douze. Une seule case la donne. Les sommes ne sont donc pas équiprobables.",
            answer, hold=5,
        )

    def outcomes(self, selected=()):
        cells = []
        for i in range(1, 7):
            box = Square(side_length=0.8, stroke_color=BLACK, stroke_width=2,
                         fill_color=BLACK, fill_opacity=0.25 if i in selected else 0)
            cells.append(VGroup(box, self.formula(str(i), 36).move_to(box)))
        return VGroup(*cells).arrange(RIGHT, buff=0.18)

    def _chapter_narration(self, spoken):
        if self.silent:
            from contextlib import nullcontext
            return nullcontext()
        return self.voiceover(text=tts.ssml(spoken), subcaption=tts.strip_ssml(spoken))

    def _finish_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            ('Le modèle attribue une probabilité à chaque issue.', 'Rapport des nombres de cas si les issues sont équiprobables.', 'Pour une union, retirer le double comptage.'),
            'A=\\{2,4,6\\},\\quad B=\\{4,5,6\\}',
            'On lance un dé équilibré à six faces. Quelle est la probabilité\nde ne réaliser ni A ni B ?',
            recap_spoken=(
                'En résumé, un modèle attribue une probabilité à chaque issue. Le rapport des nombres de cas '
                'convient quand les issues sont équiprobables. Pour réunir deux événements, retirez une fois '
                'la probabilité de leur intersection.'
            ),
            practice_spoken='On lance un dé équilibré numéroté de un à six. Quelle est la probabilité que le résultat n’appartienne à aucun des deux événements affichés ?',
            solution=PracticeSolution(
                formula=r'(A\cup B)^c=\{1,3\},\qquad P\big((A\cup B)^c\big)=\frac26=\frac13',
                insight='Les faces 1 et 3 sont absentes des deux ensembles.',
                spoken='La réunion contient deux, quatre, cinq et six. Il reste un et trois. Ces deux issues sur six ont la même probabilité que les autres. On trouve donc un tiers.',
            ),
            narration=self._chapter_narration,
        )

    def construct(self):
        self.setup_narration()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons décrire l’univers et les événements, attribuer des probabilités, combiner des événements, puis vérifier nos calculs sur un exemple.',
                             narration=self._chapter_narration)
        a = self.outcomes()
        b = self.panel(self.formula(r'\Omega=\{1,2,3,4,5,6\}', 40))
        self.new_page('Une expérience, des issues possibles', a, b)
        self.explain('On lance un dé et on observe le numéro obtenu. Les six résultats possibles sont les issues de l’expérience.', a, hold=3)
        self.explain('Leur ensemble s’appelle l’univers. Une probabilité décrit un modèle de cette expérience, pas une certitude sur le prochain lancer.', b, hold=4)

        a = self.outcomes(EVEN)
        b = self.panel(self.formula(r'A=\{2,4,6\},\qquad P(A)=\frac36=\frac12', 38))
        self.new_page('Un événement est un ensemble d’issues', a, b)
        self.explain('L’événement A signifie obtenir un nombre pair. Il regroupe les issues deux, quatre et six.', a, hold=3)
        self.explain('Si le dé est équilibré, les six issues ont la même probabilité. On peut alors diviser le nombre d’issues favorables par le nombre total.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 1,
                             'Choisir les probabilités. Les probabilités dépendent du modèle choisi.',
                             narration=self._chapter_narration)

        a = self.panel(self.formula(r'P(1)=\cdots=P(5)=\frac1{10},\quad P(6)=\frac12', 36))
        b = self.formula(r'5\times\frac1{10}+\frac12=1', 38)
        c = self.panel(self.formula(r'P(A)=\frac1{10}+\frac1{10}+\frac12=\frac7{10}', 38))
        self.new_page('Autre modèle : un dé non équilibré', a, b, gap=0.3)
        self.explain('Imaginons maintenant ce modèle non uniforme. Chaque issue de un à cinq a une probabilité d’un dixième, et six a une probabilité d’une moitié.', a, hold=4)
        self.explain('Les probabilités sont positives et leur somme vaut un.', b, hold=3)
        self.new_page('Additionner les poids des issues', c)
        self.explain('Pour obtenir un nombre pair, on additionne les poids de deux, quatre et six. Le résultat vaut sept dixièmes, et non une moitié. Compter les issues ne suffit donc pas sans équiprobabilité.', c, hold=5)

        play_chapter_outline(self, CHAPTERS, 2,
                             'Combiner des événements. Utilisons le contraire, l’union et l’intersection.',
                             narration=self._chapter_narration)

        a = self.panel(self.formula(r'P(A^{\mathrm c})=1-P(A)', 40))
        b = self.formula(r'1-\frac7{10}=\frac3{10}', 40)
        self.new_page('L’événement contraire', a, b)
        self.explain('Ne pas obtenir un nombre pair est l’événement contraire. Dans cet univers, cela signifie obtenir un nombre impair.', a, hold=3)
        self.explain('Dans notre modèle non uniforme, sa probabilité vaut un moins sept dixièmes, donc trois dixièmes.', b, hold=4)

        a = self.panel(self.formula(r'A=\{2,4,6\},\quad B=\{4,5,6\}', 38))
        b = self.formula(r'A\cap B=\{4,6\},\quad A\cup B=\{2,4,5,6\}', 36)
        self.new_page('Retour au dé équilibré : « A ou B »', a, b)
        self.explain('Revenons explicitement au dé équilibré. B signifie obtenir un nombre strictement supérieur à trois.', a, hold=3)
        self.explain('Quatre et six appartiennent aux deux événements. Pour A ou B, on les compte une seule fois.', b, hold=4)

        a = self.panel(self.formula(r'P(A\cup B)=P(A)+P(B)-P(A\cap B)', 36))
        b = self.formula(r'\frac36+\frac36-\frac26=\frac46=\frac23', 40)
        self.new_page('Éviter le double comptage', a, b)
        self.explain('On additionne les probabilités, puis on retire celle de l’intersection. Sans cette correction, on compterait deux fois les issues communes.', a, hold=4)
        self.explain('Ici, la probabilité d’obtenir un nombre pair ou supérieur à trois vaut deux tiers. La simple addition n’est valable que pour des événements disjoints.', b, hold=4)

        play_chapter_outline(self, CHAPTERS, 3,
                             'S’entraîner et vérifier. Reprenons des exemples et vérifions les hypothèses.',
                             narration=self._chapter_narration)

        a = self.words('Trois issues favorables sur six : forcément une moitié ?')
        b = self.panel(self.formula(r'\text{Le comptage seul ne suffit pas.}', 32))
        self.guided_examples('modeles_probabilistes')
        self.two_dice()
        self.new_page('À vous : quelle hypothèse manque ?', a, b)
        self.explain('Une personne compte trois issues favorables parmi six. Sa réponse d’une moitié est-elle toujours justifiée ?', a, hold=6, pause_after=6)
        self.explain('Non. Il faut connaître les probabilités des issues. Si elles sont toutes égales, on divise le nombre de cas favorables par le nombre total de cas. Sinon, on additionne les probabilités des issues favorables.', b, hold=4)
        self.wait(1)
        self._finish_lesson()
