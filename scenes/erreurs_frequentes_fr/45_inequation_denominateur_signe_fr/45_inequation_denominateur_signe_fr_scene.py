"""A rational inequality requires the denominator's domain and sign."""
from manim import (
    BLACK,
    DOWN,
    RIGHT,
    WHITE,
    Arrow,
    Circle,
    Create,
    Dot,
    FadeOut,
    MathTex,
    NumberLine,
    Tex,
    Text,
    VGroup,
    config,
)

from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import TeachingScene, panel

LESSON_TITLE = 'Le signe du dénominateur'
LESSON_OBJECTIVE = 'Résoudre une inéquation\nsans oublier le domaine ni les signes.'
CHAPTERS = (
    'Détecter le raccourci interdit',
    'Étudier les signes',
    'Ramener la comparaison à zéro',
    'Vérifier les extrémités',
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


class InequationDenominateurSigneFR(TeachingScene):
    capsule_protocol = True

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(
            self, LESSON_TITLE, LESSON_OBJECTIVE, narration=narration,
        )
        play_chapter_outline(
            self, CHAPTERS, 0, 'Dans cette capsule, nous allons repérer une multiplication risquée, étudier les signes, ramener une comparaison à zéro, puis vérifier les extrémités des intervalles.',
            narration=narration,
        )
        self._false_shortcut()
        self._critical_values()
        play_chapter_outline(
            self, CHAPTERS, 1, 'Étudions chaque intervalle pour justifier la réponse.',
            narration=narration,
        )
        self._numerical_sweep()
        self._sign_chart()
        self._solution_rays()
        play_chapter_outline(
            self, CHAPTERS, 2, 'Voyons comment traiter un second membre non nul.',
            narration=narration,
        )
        self._nonzero_right_hand_side()
        play_chapter_outline(
            self, CHAPTERS, 3, 'À vous de distinguer une valeur interdite d’une valeur admise.',
            narration=narration,
        )
        self._self_check()
        self._self_check_answer()
        self._closing(narration=narration)

    def _false_shortcut(self):
        original = self.formula(r"\frac{x+2}{x-3}>0", 58)
        shortcut = self.formula(r"x+2>0\qquad\Longrightarrow\qquad x>-2", 42, BLACK)
        label = self.words("Conclusion proposée après multiplication par x − 3", 28, BLACK)
        counterexample = self.formula(r"x=0:\qquad\frac{0+2}{0-3}=-\frac23<0", 43)
        self.new_page("Peut-on supprimer le dénominateur ?", original, label, shortcut, counterexample, gap=0.32)
        self.explain(
            "Pour résoudre cette inéquation, on pourrait vouloir multiplier par "
            "x moins trois, puis ne garder que le numérateur positif. On annoncerait "
            "alors toutes les valeurs supérieures à moins deux.",
            original, label, shortcut,
        )
        self.explain(
            "Zéro devrait donc convenir. Testons-le dans la fraction initiale. "
            "Deux divisé par moins trois donne moins deux tiers, un nombre négatif. "
            "Ce seul contre-exemple suffit à réfuter la réponse proposée.",
            counterexample,
        )

    def _critical_values(self):
        domain = self.formula(r"x-3\ne0\qquad\Longrightarrow\qquad x\ne3", 45, BLACK)
        zero = self.formula(r"x+2=0\qquad\Longleftrightarrow\qquad x=-2", 43)
        sign = self.formula(r"x<3:\ x-3<0\qquad x>3:\ x-3>0", 39)
        note = self.words("Un facteur négatif inverse le sens de l’inégalité.", 29)
        self.new_page("Deux valeurs à distinguer", domain, zero, sign, note, gap=0.42)
        self.explain(
            "Pour x égal à trois, le dénominateur vaut zéro. La division est impossible. "
            "Pour x égal à moins deux, seul le numérateur s’annule. La fraction vaut donc zéro.",
            domain, zero,
        )
        self.explain(
            "Le dénominateur change de signe à trois. Multiplier par lui conserve "
            "le sens de l’inégalité à droite de trois, mais l’inverse à gauche. "
            "On ne peut pas appliquer la même transformation partout.",
            sign, note,
        )

    def _numerical_sweep(self):
        line = NumberLine(
            x_range=[-5, 6, 1], length=10.2, color=BLACK,
            include_tip=True, include_numbers=False, stroke_width=2,
        )
        markers = VGroup(
            self.formula("-2", 30).next_to(line.n2p(-2), DOWN, buff=0.20),
            self.formula("3", 30).next_to(line.n2p(3), DOWN, buff=0.20),
        )
        probe = Dot(line.n2p(-3), radius=0.10, color=BLACK)
        diagram = VGroup(line, markers, probe)
        calculations = VGroup(
            self.formula(r"x=-3:\quad\frac{-1}{-6}=\frac16>0", 44),
            self.formula(r"x=0:\quad\frac{2}{-3}=-\frac23<0", 44),
            self.formula(r"x=4:\quad\frac61=6>0", 44),
        )
        observation = self.words("Mêmes signes : positif. Signes opposés : négatif.", 29, BLACK)
        self.new_page("Trois essais, trois régions", diagram, calculations, observation, gap=0.65)
        self.explain(
            "Testons une valeur dans chacune des trois régions. À moins trois, "
            "le numérateur et le dénominateur sont tous deux négatifs. La division donne un nombre positif.",
            diagram, calculations[0],
        )
        self.play(FadeOut(calculations[0]), probe.animate.move_to(line.n2p(0)), run_time=1.2)
        calculations[0].set_opacity(0)
        self.explain(
            "À zéro, les signes sont opposés : positif au numérateur, négatif au "
            "dénominateur. La fraction est donc négative.",
            calculations[1],
        )
        self.play(FadeOut(calculations[1]), probe.animate.move_to(line.n2p(4)), run_time=1.2)
        calculations[1].set_opacity(0)
        self.explain(
            "À quatre, on divise six par un. Le résultat est positif. "
            "Ces essais suggèrent la réponse ; le tableau de signes va la justifier "
            "pour toutes les valeurs des intervalles.",
            calculations[2], observation,
        )

    def _sign_chart(self):
        entries = [
            [r"x", r"x<-2", r"-2<x<3", r"x>3"],
            [r"x+2", "-", "+", "+"],
            [r"x-3", "-", "-", "+"],
            [r"\dfrac{x+2}{x-3}", "+", "-", "+"],
        ]
        widths = [2.05, 2.7, 2.7, 2.7]
        rows = VGroup()
        for row_index, row in enumerate(entries):
            cells = VGroup(*[
                panel(
                    self.formula(value, 31, BLACK),
                    width=width, height=0.72 if row_index < 3 else 1.04, padding=0.10,
                )
                for value, width in zip(row, widths, strict=True)
            ]).arrange(RIGHT, buff=0.10)
            rows.add(cells)
        rows.arrange(DOWN, buff=0.10)
        endpoint_note = self.formula(r"x=-2:\ 0\qquad x=3:\ \text{interdit}", 34)
        self.new_page("Le tableau justifie les intervalles", rows, endpoint_note, gap=0.40)
        self.explain(
            "Chaque facteur garde son signe entre ses zéros. On remplit donc "
            "une ligne pour le numérateur, puis une pour le dénominateur.",
            rows[0], rows[1], rows[2],
        )
        self.explain(
            "La règle des signes donne plus, moins, puis plus. La fraction est "
            "strictement positive dans les deux régions extérieures. Moins deux "
            "donne zéro, donc ne convient pas ici. Trois reste toujours interdit.",
            rows[3], endpoint_note,
        )

    def _solution_rays(self):
        line = NumberLine(
            x_range=[-5, 6, 1], length=10.2, color=BLACK,
            include_numbers=False, stroke_width=2,
        )
        left_ray = Arrow(line.n2p(-2), line.n2p(-5), buff=0, color=BLACK, stroke_width=5)
        right_ray = Arrow(line.n2p(3), line.n2p(6), buff=0, color=BLACK, stroke_width=5)
        holes = VGroup(*[
            Circle(radius=0.095, color=BLACK, fill_color=WHITE, fill_opacity=1, stroke_width=3)
            .move_to(line.n2p(value)) for value in [-2, 3]
        ])
        labels = VGroup(*[
            self.formula(str(value), 30).next_to(line.n2p(value), DOWN, buff=0.2)
            for value in [-2, 3]
        ])
        diagram = VGroup(line, left_ray, right_ray, holes, labels)
        answer = self.formula(r"S=]-\infty,-2[\ \cup\ ]3,+\infty[", 43, BLACK)
        meaning = self.words("À gauche de −2, ou à droite de 3.", 31)
        self.new_page("Réunir les deux régions", diagram, answer, meaning, gap=0.65)
        self.explain(
            "On réunit les deux intervalles où le signe est positif. Les deux "
            "extrémités sont ouvertes, mais pour des raisons différentes : "
            "zéro n’est pas strictement positif, et la division par zéro n’existe pas.",
            line, labels,
        )
        self.play(Create(left_ray), Create(right_ray), run_time=1.3)
        self.explain(
            "La solution se lit : x inférieur à moins deux, ou x supérieur à trois.",
            holes, answer, meaning,
        )

    def _self_check(self):
        equation = self.formula(r"\frac{x-1}{x+2}\le0", 60)
        question = self.words("Quel intervalle ? Quelles extrémités ?", 31)
        self.new_page("À vous : une inégalité large", equation, question, gap=0.85)
        self.explain(
            "À vous. Pour quelles valeurs cette fraction est-elle négative ou nulle ? Distinguez la valeur "
            "interdite de celle qui annule le numérateur. Puis décidez quelles "
            "extrémités appartiennent à la solution.",
            equation, question, pause_after=6,
        )

    def _nonzero_right_hand_side(self):
        original = self.formula(r"\frac{x-1}{x+2}\le2,\qquad x\ne-2", 46)
        difference = self.formula(r"\frac{x-1}{x+2}-2=\frac{-x-5}{x+2}\le0", 42)
        sign_problem = self.formula(r"\frac{x+5}{x+2}\ge0", 48, BLACK)
        self.new_page("Et si l’on compare à deux ?", original, difference, sign_problem, gap=0.45)
        self.explain(
            "Dans la synthèse du chapitre, on compare la fraction à deux. "
            "Connaître son signe suffit-il ? Un et trois sont tous deux positifs, "
            "mais seul un est inférieur à deux. Excluons d’abord moins deux du domaine.",
            original,
        )
        self.explain(
            "Soustrayons deux et réduisons au même dénominateur. Le numérateur "
            "devient moins x moins cinq. En multipliant toute l’inégalité par "
            "moins un, on inverse son sens. On cherche donc les valeurs de x "
            "pour lesquelles la nouvelle fraction est positive ou nulle.",
            difference, sign_problem,
        )
        signs = self.formula(
            r"\begin{array}{c|ccc}x&x<-5&-5<x<-2&x>-2\\\hline"
            r"\dfrac{x+5}{x+2}&+&-&+\end{array}", 36,
        )
        result = self.formula(r"S=]-\infty,-5]\ \cup\ ]-2,+\infty[", 43, BLACK)
        endpoints = self.words("−5 donne l’égalité. −2 reste interdit.", 30)
        self.new_page("Ramener à zéro avant le tableau", signs, result, endpoints, gap=0.48)
        self.explain(
            "Les signes sont identiques à l’extérieur des deux valeurs critiques. "
            "Pour x égal à moins cinq, la fraction initiale vaut moins six divisé par "
            "moins trois, donc exactement deux. On inclut moins cinq. Moins deux "
            "reste exclu car le dénominateur s’annule.",
            signs, result, endpoints,
        )

    def _self_check_answer(self):
        domain = self.formula(r"x\ne-2", 42)
        sign = self.formula(r"\begin{array}{c|ccc}x&x<-2&-2<x<1&x>1\\\hline"
                            r"\dfrac{x-1}{x+2}&+&-&+\end{array}", 37)
        result = self.formula(r"S=]-2,1]", 55, BLACK)
        endpoints = self.words("−2 est interdit. 1 donne zéro : on l’inclut.", 30)
        self.new_page("Deux extrémités, deux décisions", domain, sign, result, endpoints, gap=0.40)
        self.explain(
            "Le dénominateur interdit moins deux. La fraction est négative entre "
            "moins deux et un. À un, le numérateur est nul : cette valeur est "
            "admise puisque l’inégalité est large. La réponse est l’intervalle "
            "ouvert en moins deux et fermé en un.",
            domain, sign, result, endpoints,
        )

    def _closing(self, *, narration=None):
        # MAT0339 : manuel 2.4 et 2.8 ; cahier 2.4C et synthèse 2, S3.
        play_lesson_closing(
            self, LESSON_TITLE,
            (
                'Exclure les zéros du dénominateur.',
                'Comparer à zéro, puis étudier les signes.',
                'Justifier chaque extrémité de la solution.',
            ),
            r"\frac{x+2}{x-3}\geq 0",
            'Que change le passage de > à ≥ aux extrémités ?',
            recap_spoken=(
                'En résumé, excluez les valeurs qui annulent le dénominateur. Ramenez l’inéquation à une '
                'comparaison avec zéro, puis étudiez les signes. Pour chaque borne, vérifiez si l’égalité est '
                'permise.'
            ),
            practice_spoken=(
                'Reprenez l’inéquation en autorisant aussi l’égalité à zéro. Quelle extrémité faut-il '
                'inclure ?'
            ),
            solution=PracticeSolution(
                formula=r"S={]}\!-\infty,-2]\ \cup\ {]}3,+\infty[",
                insight='Le zéro est admis. Le dénominateur nul reste interdit.',
                spoken=(
                    'Les facteurs ont le même signe à gauche de moins deux et à droite de trois. On ajoute '
                    'moins deux, où la fraction vaut zéro. Trois reste interdit.'
                ),
            ),
            narration=narration,
        )
