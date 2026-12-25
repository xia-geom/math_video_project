"""MAT0339 3.5 : distinguer la réciproque de f et l'inverse de ses valeurs."""

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    WHITE,
    Arrow,
    MathTex,
    Tex,
    Text,
    VGroup,
    config,
)

from tools import tts
from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import TeachingScene, panel

LESSON_TITLE = 'Réciproque ou inverse numérique'
LESSON_OBJECTIVE = 'Distinguer la réciproque d’une fonction\nde l’inverse numérique de ses valeurs.'
CHAPTERS = (
    'Comparer les deux opérations',
    'Calculer et contrôler',
    'Préciser les conditions',
    'S’exercer et vérifier',
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


class ReciproqueInverseNumeriqueFR(TeachingScene):
    """Comparer les opérations, les domaines et les contrôles qui les définissent."""
    capsule_protocol = True


    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE, narration=narration)
        play_chapter_outline(
            self, CHAPTERS, 0, 'Dans cette capsule, nous allons comparer deux opérations inverses, contrôler les calculs, préciser les conditions d’existence, puis les vérifier sur une autre fonction.',
            narration=narration,
        )
        self._question()
        self._undo_the_function()
        self._invert_a_value()
        play_chapter_outline(
            self, CHAPTERS, 1, 'Calculons les deux fonctions, leurs domaines et leurs contrôles.',
            narration=narration,
        )
        self._derive_inverse()
        self._compare_domains()
        self._different_checks()
        play_chapter_outline(
            self, CHAPTERS, 2, 'Précisons quand chacune de ces opérations existe.',
            narration=narration,
        )
        self._existence_conditions()
        play_chapter_outline(
            self, CHAPTERS, 3, 'Essayons une nouvelle fonction et vérifions les deux compositions.',
            narration=narration,
        )
        self._self_check()
        self._self_check_answer()
        self._self_check_compositions()
        self._closing()

    def _flow(self, left_value, rule, right_value, *, reverse=False):
        left = panel(self.formula(left_value, 44), width=1.55, height=1.20)
        machine = panel(self.formula(rule, 39), width=3.25, height=1.20)
        right = panel(self.formula(right_value, 44), width=1.55, height=1.20)
        start, end = (RIGHT * 0.40, LEFT * 0.40) if reverse else (LEFT * 0.40, RIGHT * 0.40)
        arrows = [Arrow(start, end, buff=0, color=BLACK, stroke_width=3)
                  for _ in range(2)]
        return VGroup(left, arrows[0], machine, arrows[1], right).arrange(RIGHT, buff=0.22)

    def _question(self):
        data = self.formula(r'f:\mathbb R\to\mathbb R,\qquad f(x)=3x-5', 43)
        notation = self.formula(r'f^{-1}(4)\quad\stackrel{?}{=}\quad\frac1{f(4)}', 53)
        question = self.words('Que demande chaque écriture ?', 32)
        self.new_page('Un exposant, deux opérations', data, notation, question, gap=0.8)
        self.explain(
            'Pour la fonction qui multiplie par trois puis soustrait '
            'cinq, comparons deux écritures. F exposant moins un de '
            'quatre désigne une valeur de la fonction réciproque. '
            'Un sur f de quatre désigne l’inverse numérique d’une '
            'valeur. Le même petit signe ne commande pas la même '
            'opération. Vérifions-le avec des nombres.',
            data, notation, question, hold=2,
        )

    def _undo_the_function(self):
        forward = self._flow('3', 'f', '4')
        backward = self._flow('3', r'f^{-1}', '4', reverse=True)
        statement = self.formula(r'f(3)=4\quad\Longrightarrow\quad f^{-1}(4)=3', 43, BLACK)
        self.new_page('La réciproque retrouve l’entrée', forward,
                      backward, statement, gap=0.7)
        self.explain(
            'La fonction envoie trois sur quatre, puisque trois '
            'fois trois moins cinq vaut quatre. Sa réciproque '
            'doit retrouver l’entrée trois à partir de la sortie '
            'quatre. Les flèches du deuxième trajet sont donc '
            'orientées en sens inverse.', forward, backward, hold=2,
        )
        self.explain(
            'La question f réciproque de quatre signifie : quelle '
            'entrée a produit quatre ? La réponse est trois. '
            'Nous avons défait une transformation de l’entrée '
            'vers la sortie.', statement, hold=2,
        )

    def _invert_a_value(self):
        evaluation = self._flow('4', 'f', '7')
        reciprocal = self._flow('7', r'z\mapsto1/z', r'1/7')
        result = self.formula(r'\frac1{f(4)}=\frac17\ne3=f^{-1}(4)', 44)
        self.new_page('L’inverse numérique transforme la valeur', evaluation,
                      reciprocal, result, gap=0.7)
        self.explain(
            'Pour un sur f de quatre, on commence au contraire '
            'par calculer f de quatre. Trois fois quatre moins '
            'cinq vaut sept. On prend ensuite l’inverse numérique '
            'de sept, donc un septième. La nouvelle opération '
            'agit sur le nombre obtenu.', evaluation, reciprocal, hold=2,
        )
        self.explain(
            'Avec la même entrée quatre dans les deux écritures, '
            'nous obtenons donc trois pour la réciproque et un '
            'septième pour l’inverse numérique de la valeur. '
            'Cette comparaison détecte immédiatement la confusion.',
            result, hold=2,
        )

    def _derive_inverse(self):
        steps = VGroup(
            self.formula(r'y=3x-5', 45),
            self.formula(r'y+5=3x', 45),
            self.formula(r'x=\frac{y+5}{3}', 47),
        ).arrange(DOWN, buff=0.45)
        inverse = self.formula(r'f^{-1}(y)=\frac{y+5}{3}', 48, BLACK)
        self.new_page('Défaire les opérations dans l’ordre inverse', steps,
                      inverse, gap=0.65)
        self.explain(
            f'Pour retrouver l’entrée, partons de {tts.char("y")} égal à trois '
            'x moins cinq. Ajoutons cinq, puis divisons par trois. '
            'Cela défait les deux opérations dans l’ordre inverse. '
            f'La réciproque envoie donc {tts.char("y")} sur {tts.char("y")} plus cinq, divisé '
            'par trois.', steps, inverse, hold=2,
        )

    def _compare_domains(self):
        inverse = self.formula(r'f^{-1}(y)=\frac{y+5}{3},\qquad y\in\mathbb R', 42)
        reciprocal = self.formula(r'h(x)=\frac1{f(x)}=\frac1{3x-5},\qquad x\ne\frac53', 41)
        zero = self.formula(r'f(5/3)=0\quad\Longrightarrow\quad h(5/3)\ \text{non défini}', 37, BLACK)
        allowed = self.formula(r'f^{-1}(5/3)=\frac{20}{9}\quad\text{existe}', 42, BLACK)
        self.new_page('Les domaines sont aussi différents', inverse,
                      reciprocal, zero, allowed, gap=0.52)
        self.explain(
            'La réciproque est définie pour toute sortie réelle '
            'de cette fonction affine. Son dénominateur est '
            'toujours trois. Pour la fonction h égale à un sur '
            'f, il faut en revanche éviter une valeur nulle '
            'de f. L’entrée cinq tiers doit être exclue.',
            inverse, reciprocal, hold=2,
        )
        self.explain(
            'Pour x égal à cinq tiers, la fonction f vaut zéro. La fonction h '
            'est donc indéfinie en ce point, car on ne peut pas diviser par zéro. '
            'La fonction réciproque de f accepte pourtant cette même entrée '
            'et renvoie vingt sur neuf. Les deux domaines sont différents.',
            zero, allowed, hold=2,
        )

    def _different_checks(self):
        inverse_label = self.words('Réciproque : composer redonne l’entrée.', 30)
        inverse_check = self.formula(r'f^{-1}(f(x))=x,\qquad f(f^{-1}(y))=y', 39)
        reciprocal_label = self.words('Inverse numérique : multiplier donne un.', 30)
        reciprocal_check = self.formula(r'f(x)\,h(x)=1\qquad\left(x\ne\frac53\right)', 43)
        self.new_page('Deux contrôles différents', inverse_label,
                      inverse_check, reciprocal_label, reciprocal_check, gap=0.55)
        self.explain(
            'Le contrôle de la réciproque est une composition. '
            'En partant de x, on applique f puis sa réciproque pour retrouver x. '
            f'En partant de {tts.char("y")}, on applique la réciproque puis f '
            f'pour retrouver {tts.char("y")}. Ici les deux '
            'identités sont valables pour tous les réels.',
            inverse_label, inverse_check, hold=2,
        )
        self.explain(
            'Le contrôle de l’inverse numérique est un produit. '
            'Pour une entrée où f n’est pas nul, la valeur f de '
            'x multipliée par h de x vaut un. Retrouver l’entrée '
            'par composition et obtenir un par multiplication '
            'sont deux propriétés distinctes.',
            reciprocal_label, reciprocal_check, hold=2,
        )

    def _existence_conditions(self):
        bijection = self.formula(r'f:A\to B\ \text{bijective}\quad\Longrightarrow\quad f^{-1}:B\to A', 37)
        meaning = self.words('Chaque sortie de B provient d’une seule entrée de A.', 28)
        reciprocal = self.formula(r'h(x)=\frac1{f(x)}\quad\text{là où }f(x)\ne0', 43)
        note = self.words('Bijection et non-nullité : deux conditions différentes.', 28)
        self.new_page('Vérifier que l’objet demandé existe', bijection,
                      meaning, reciprocal, note, gap=0.56)
        self.explain(
            'Pour une fonction générale de A vers B, une '
            'réciproque définie sur tout B exige que chaque '
            'sortie annoncée soit atteinte par une unique '
            'entrée. C’est la condition de bijection. Choisir '
            'les ensembles fait donc partie de la définition.',
            bijection, meaning, hold=2,
        )
        self.explain(
            'La fonction un sur f exige seulement, à chaque '
            'entrée retenue, que f soit définie et non nulle. '
            'Elle ne demande pas de pouvoir retrouver une '
            'entrée unique à partir d’une sortie. Les deux '
            'conditions ne sont pas interchangeables.',
            reciprocal, note, hold=2,
        )

    def _self_check(self):
        function = self.formula(r'f:\mathbb R\to\mathbb R,\qquad f(x)=3x-7', 43)
        questions = VGroup(
            self.words('Trouver f⁻¹ et vérifier les deux compositions.', 30),
            self.words('Écrire aussi 1/f et préciser son domaine.', 30),
        ).arrange(DOWN, buff=0.65)
        self.new_page('À vous : l’exercice 3.5 A du cahier', function,
                      questions, gap=0.8)
        self.explain(
            'Le cahier demande la réciproque de trois x moins '
            'sept et la vérification des deux compositions. '
            'Faites ce calcul, puis ajoutez notre comparaison : '
            'quelle serait la fonction un sur f, et quelle '
            'entrée faudrait-il exclure de son domaine ?',
            function, questions, hold=2, pause_after=6,
        )

    def _self_check_answer(self):
        inverse = self.formula(r'f^{-1}(y)=\frac{y+7}{3},\qquad y\in\mathbb R', 44, BLACK)
        reciprocal = self.formula(r'\frac1{f(x)}=\frac1{3x-7},\qquad x\ne\frac73', 44)
        check = self.formula(r'f(5)=8,\qquad f^{-1}(8)=5,\qquad\frac1{f(5)}=\frac18', 40)
        self.new_page('Réponse : deux règles, deux domaines', inverse,
                      reciprocal, check, gap=0.85)
        self.explain(
            'Pour la réciproque, on ajoute sept à la sortie '
            'puis on divise par trois. Toutes les sorties '
            'réelles sont admissibles. Pour un sur f, on '
            'garde trois x moins sept au dénominateur; il '
            'faut donc exclure sept tiers.', inverse, reciprocal, hold=2,
        )
        self.explain(
            'Un contrôle concret donne f de cinq égal à huit. '
            'La réciproque de huit doit donc être cinq. '
            'L’inverse numérique de f de cinq est, lui, '
            'un huitième. Les flèches et le calcul racontent '
            'la même distinction.', check, hold=2,
        )

    def _self_check_compositions(self):
        first = self.formula(r'f^{-1}(f(x))=\frac{(3x-7)+7}{3}=x', 43)
        second = self.formula(r'f(f^{-1}(y))=3\frac{y+7}{3}-7=y', 43)
        domain = self.formula(r'x\in\mathbb R,\qquad y\in\mathbb R', 40, BLACK)
        self.new_page('Vérifier dans les deux sens', first, second, domain, gap=0.8)
        self.explain(
            'Vérifions maintenant les deux compositions '
            'symboliques demandées. Dans la première, les '
            'deux sept se compensent et la division par '
            'trois redonne x. Dans la seconde, multiplier '
            f'par trois puis retirer sept redonne {tts.char("y")}. '
            'Aucun dénominateur variable ne crée ici '
            'de restriction supplémentaire.', first, second, domain, hold=2,
        )

    def _closing(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            (
                'La réciproque retrouve une entrée.',
                'L’inverse numérique agit sur une valeur.',
                'Vérifier l’opération et son domaine.',
            ),
            r"f(x)=3x-7,\qquad g=f^{-1}",
            'En 7/3, la réciproque et l’inverse numérique existent-ils ?',
            recap_spoken=(
                'En résumé, une fonction réciproque retrouve l’entrée. On la vérifie par composition. '
                'L’inverse d’un nombre non nul donne un produit égal à un. Vérifiez dans chaque cas que '
                'l’opération est définie.'
            ),
            practice_spoken=(
                'Au point sept tiers, peut-on évaluer la fonction réciproque ? Peut-on aussi prendre '
                'l’inverse numérique de la valeur de la fonction ?'
            ),
            solution=PracticeSolution(
                formula=r"g(7/3)=\frac{7/3+7}{3}=\frac{28}{9},\qquad f(7/3)=0",
                insight='La réciproque existe en ce point. La division par zéro est interdite.',
                spoken=(
                    'La réciproque ajoute sept puis divise par trois. On obtient vingt-huit neuvièmes. En '
                    'revanche, la fonction initiale vaut zéro en sept tiers. L’inverse numérique de cette '
                    'valeur n’existe pas.'
                ),
            ),
            narration=None if self.silent else self.chapter_narration,
        )
