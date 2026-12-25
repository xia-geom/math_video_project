from __future__ import annotations

import os
from contextlib import contextmanager
from dataclasses import dataclass

from manim import (
    BLACK,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Create,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    NumberLine,
    RoundedRectangle,
    SurroundingRectangle,
    Text,
    VGroup,
    Write,
    config,
)
from manim_voiceover import VoiceoverScene

from tools.teaching_chapters import (
    CAPSULE_GREEN,
    CAPSULE_LEFT_MARGIN,
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_voiceover import TeachingAzureService as AzureService
from tools.tts import PLUS, X, azure_service_kwargs, ssml, strip_ssml

CHAPTERS = ('Obtenir des valeurs candidates', 'Tester et comprendre la perte de signe', 'Conserver les conditions')

config.background_color = WHITE
Text.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


ACCENT = BLACK
GOOD = BLACK
ERROR = BLACK


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


class CarreEtSolutionsParasitesFR(VoiceoverScene):
    capsule_protocol = True


    def _setup_voiceover(self) -> None:
        self._voiceover_enabled = False
        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
            print("[voiceover] MANIM_DISABLE_VOICEOVER set. Rendering without narration.")
            return

        key = os.getenv("AZURE_SUBSCRIPTION_KEY") or os.getenv("SPEECH_KEY")
        region = os.getenv("AZURE_SERVICE_REGION") or os.getenv("SPEECH_REGION")
        if not key or not region:
            raise RuntimeError(
                "Narrated render requires Azure Speech credentials; select "
                "MANIM_DISABLE_VOICEOVER=1 for an explicit silent preview."
            )

        os.environ.setdefault("AZURE_SUBSCRIPTION_KEY", key)
        os.environ.setdefault("AZURE_SERVICE_REGION", region)
        os.environ.setdefault("SPEECH_KEY", key)
        os.environ.setdefault("SPEECH_REGION", region)
        self.set_speech_service(AzureService(**azure_service_kwargs()))
        self._voiceover_enabled = True

    @contextmanager
    def voiceover(self, text: str, subcaption: str | None = None, **kwargs):
        if self._voiceover_enabled:
            with super().voiceover(text=text, subcaption=subcaption, **kwargs) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()
    """Pourquoi élever au carré peut produire une solution parasite.

    Objectif pédagogique
    --------------------
    Faire comprendre que l'étape « élever au carré » est correcte, mais pas
    toujours réversible. Le carré oublie le signe : deux nombres opposés ont
    le même carré. Les valeurs obtenues après cette étape sont donc des
    candidates, qui doivent encore satisfaire les conditions de signe et
    l'équation initiale.
    """

    def chapter_narration(self, spoken):
        return self.voiceover(text=ssml(spoken), subcaption=strip_ssml(spoken))

    def construct(self) -> None:
        self._setup_voiceover()
        play_lesson_opening(self, 'Solutions parasites', 'Conserver les conditions de l’équation\net vérifier chaque valeur candidate.', narration=self.chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons trouver des solutions candidates, les tester pour comprendre la perte du signe, puis conserver les conditions nécessaires.', narration=self.chapter_narration)

        self._opening_question()
        self._tempting_calculation()
        play_chapter_outline(self, CHAPTERS, 1, 'Testons les candidates dans l’équation initiale.', narration=self.chapter_narration, preserve_content=True)
        self._test_candidates()
        self._why_the_extra_value_appears()
        play_chapter_outline(self, CHAPTERS, 2, 'Retrouvons la condition de signe à conserver.', narration=self.chapter_narration, preserve_content=True)
        self._recover_the_hidden_condition()

        play_lesson_closing(
            self, 'Solutions parasites', ('Repérer les conditions de domaine et de signe.', 'Après une étape non réversible : des candidates.', 'Vérifier dans l’équation initiale.'),
            r"x=\sqrt{x+6}", 'Quelles solutions résistent à la vérification ?',
            recap_spoken=(
                'En résumé, notez les conditions de domaine et de signe avant de transformer l’équation. Une '
                'opération qui peut ajouter des solutions donne des valeurs candidates. Testez chacune dans '
                'l’équation initiale.'
            ),
            practice_spoken=(
                'Cette fois, x est égal à la racine carrée de la somme de x et de six. '
                'Résolvez cette équation. Après avoir élevé au carré, vérifiez chaque candidat dans '
                'l’égalité initiale.'
            ),
            solution=PracticeSolution(
                formula=r"(x-3)(x+2)=0,\quad \sqrt{4}=2\ne-2,\quad\sqrt{9}=3",
                insight='Seul 3 est solution.',
                spoken=(
                    'Le carré donne deux candidats, moins deux et trois. Pour moins deux, la racine vaut deux, '
                    'ce qui contredit l’égalité. Pour trois, la racine de neuf vaut bien trois.'
                ),
            ),
            narration=self.chapter_narration,
        )


    # ------------------------------------------------------------------
    # Acte 1 — La question centrale
    # ------------------------------------------------------------------
    def _opening_question(self) -> None:
        eyebrow = Text("ERREUR FRÉQUENTE", font_size=26, color=ACCENT)
        title = Text(
            "Une étape correcte peut-elle créer une fausse solution ?",
            font_size=44,
            weight="SEMIBOLD",
        )
        title.scale_to_fit_width(12.2)
        title.set_color(CAPSULE_GREEN)
        header = VGroup(eyebrow, title).arrange(DOWN, aligned_edge=LEFT, buff=0.22).to_edge(UP, buff=0.5).to_edge(LEFT, buff=CAPSULE_LEFT_MARGIN)

        equation = MathTex(r"\sqrt{x+2}=x").scale(1.55)
        equation.move_to(ORIGIN + UP * 0.25)

        prompt = Text(
            "Résolvons cette équation sans perdre l'information cachée.",
            font_size=31,
        )
        prompt.next_to(equation, DOWN, buff=0.75)

        spoken = ssml(
            f"Une étape de calcul parfaitement correcte peut-elle pourtant faire "
            f"apparaître une fausse solution ? Regardons l'équation : la racine carrée de la somme "
            f"{X} {PLUS} deux est égale à {X}."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(eyebrow, shift=DOWN * 0.15), run_time=0.7)
            self.play(Write(title), run_time=1.2)
            self.play(Write(equation), run_time=0.9)
            self.play(FadeIn(prompt, shift=UP * 0.15), run_time=0.7)
            self.wait(0.8)

        self.play(FadeOut(prompt), run_time=0.45)
        self.play(
            header.animate.scale(0.78).to_edge(UP, buff=0.5).to_edge(LEFT, buff=CAPSULE_LEFT_MARGIN),
            equation.animate.move_to(UP * 1.7),
            run_time=0.8,
        )

        self.header = header
        self.original_equation = equation

    # ------------------------------------------------------------------
    # Acte 2 — Le calcul tentant
    # ------------------------------------------------------------------
    def _tempting_calculation(self) -> None:
        square_note = Text(
            "On élève les deux membres au carré",
            font_size=28,
            color=ACCENT,
        )
        square_note.next_to(self.original_equation, DOWN, buff=0.42)

        step_1 = MathTex(r"x+2=x^2").scale(1.18)
        step_2 = MathTex(r"x^2-x-2=0").scale(1.18)
        step_3 = MathTex(r"(x-2)(x+1)=0").scale(1.18)
        candidates = MathTex(r"x=2", r"\quad\text{ou}\quad", r"x=-1").scale(1.18)

        derivation = VGroup(step_1, step_2, step_3, candidates).arrange(
            DOWN, buff=0.36
        )
        derivation.next_to(square_note, DOWN, buff=0.42)

        spoken = ssml(
            f"La première idée semble naturelle. On élève les deux membres au carré. "
            f"La racine disparaît, et l'on obtient {X} {PLUS} deux égale {X} au carré."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(square_note, shift=UP * 0.12), run_time=0.6)
            self.play(Write(step_1), run_time=0.85)
            self.wait(0.65)

        spoken = ssml(
            f"On ramène tout du même côté, puis on factorise. Le calcul donne deux "
            f"valeurs candidates : {X} égale deux, ou {X} égale moins un."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(Write(step_2), run_time=0.75)
            self.wait(0.35)
            self.play(Write(step_3), run_time=0.8)
            self.wait(0.45)
            self.play(Write(candidates), run_time=0.8)
            self.wait(0.9)

        question_box = SurroundingRectangle(candidates, color=ACCENT, buff=0.18)
        question = Text("Deux solutions ?", font_size=28, color=ACCENT)
        question.next_to(question_box, RIGHT, buff=0.35)

        spoken = ssml("Mais avons-nous réellement trouvé deux solutions ?")
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(question_box), FadeIn(question, shift=LEFT * 0.15), run_time=0.65)
            self.wait(0.8)

        self.derivation_group = VGroup(
            square_note,
            derivation,
            question_box,
            question,
        )

    # ------------------------------------------------------------------
    # Acte 3 — Vérifier les candidates
    # ------------------------------------------------------------------
    def _candidate_card(
        self,
        candidate_tex: str,
        substitution_tex: str,
        verdict: str,
        verdict_color,
    ) -> VGroup:
        candidate = MathTex(candidate_tex).scale(1.08)
        substitution = MathTex(substitution_tex).scale(0.95)
        verdict_text = Text(verdict, font_size=28, color=verdict_color, weight="SEMIBOLD")
        content = VGroup(candidate, substitution, verdict_text).arrange(DOWN, buff=0.36)
        box = RoundedRectangle(
            width=5.45,
            height=max(2.75, content.height + 0.6),
            corner_radius=0.18,
            color=verdict_color,
            stroke_width=2.5,
            fill_color=verdict_color,
            fill_opacity=0.06,
        )
        content.move_to(box)
        return VGroup(box, content)

    def _test_candidates(self) -> None:
        self.play(
            FadeOut(self.derivation_group),
            self.original_equation.animate.move_to(UP * 2.0),
            run_time=0.75,
        )

        instruction = Text(
            "On revient toujours à l'équation initiale.",
            font_size=31,
            color=ACCENT,
        )
        instruction.next_to(self.original_equation, DOWN, buff=0.38)

        good_card = self._candidate_card(
            r"x=2",
            r"\begin{gathered}\sqrt{2+2}=\sqrt{4}\\=2\end{gathered}",
            "Solution valide",
            GOOD,
        )
        good_card.move_to(LEFT * 3.05 + DOWN * 0.8)

        bad_card = self._candidate_card(
            r"x=-1",
            r"\begin{gathered}\sqrt{-1+2}=\sqrt{1}\\=1\neq-1\end{gathered}",
            "Solution parasite",
            ERROR,
        )
        bad_card.move_to(RIGHT * 3.05 + DOWN * 0.8)

        spoken = ssml(
            "Remplaçons l’inconnue par deux. À gauche, la racine carrée de quatre vaut deux. "
            "Les deux membres sont égaux. Deux est bien une solution."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(instruction, shift=UP * 0.12), run_time=0.55)
            self.play(FadeIn(good_card[0]), run_time=0.45)
            self.play(Write(good_card[1][0]), run_time=0.5)
            self.play(Write(good_card[1][1]), run_time=0.85)
            self.play(FadeIn(good_card[1][2], shift=UP * 0.1), run_time=0.55)
            self.wait(0.8)

        spoken = ssml(
            "Essayons maintenant moins un. À gauche, la racine carrée de un vaut un. "
            "À droite, on obtient moins un. Les deux membres diffèrent. "
            "Moins un est donc une solution parasite."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(bad_card[0]), run_time=0.45)
            self.play(Write(bad_card[1][0]), run_time=0.5)
            self.play(Write(bad_card[1][1]), run_time=0.9)
            self.play(FadeIn(bad_card[1][2], shift=UP * 0.1), run_time=0.55)
            self.wait(1.0)

        mystery = Text(
            "Le calcul était correct. Alors, d'où vient −1 ?",
            font_size=32,
            weight="SEMIBOLD",
        )
        mystery.to_edge(DOWN, buff=0.52)

        spoken = ssml(
            "Pour comprendre l'erreur, il ne suffit pas de dire : vérifiez à la fin. "
            "Il faut voir quelle information l'opération carré a effacée."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(Write(mystery), run_time=0.9)
            self.wait(1.0)

        self.test_group = VGroup(instruction, good_card, bad_card, mystery)

    # ------------------------------------------------------------------
    # Acte 4 — Le carré plie la droite numérique
    # ------------------------------------------------------------------
    def _why_the_extra_value_appears(self) -> None:
        self.play(
            FadeOut(self.test_group),
            FadeOut(self.original_equation),
            run_time=0.75,
        )

        section_title = Text(
            "Le carré oublie le signe",
            font_size=38,
            color=ACCENT,
            weight="SEMIBOLD",
        )
        section_title.set_color(CAPSULE_GREEN).next_to(self.header, DOWN, buff=0.28, aligned_edge=LEFT)

        input_label = Text("entrée  t", font_size=27)
        input_line = NumberLine(
            x_range=[-3, 3, 1],
            length=8.0,
            include_numbers=True,
            color=BLACK,
            stroke_width=2.5,
        ).set_color(BLACK)
        input_group = VGroup(input_label, input_line).arrange(DOWN, buff=0.16)
        input_group.move_to(UP * 0.75)
        input_two_tick = next(number for number in input_line.numbers if number.get_value() == 2)
        input_two_tick.shift(RIGHT * 0.25)

        output_label = Text("sortie  t²", font_size=27)
        output_line = NumberLine(
            x_range=[0, 5, 1],
            length=6.5,
            include_numbers=True,
            color=BLACK,
            stroke_width=2.5,
        ).set_color(BLACK)
        output_group = VGroup(output_label, output_line).arrange(DOWN, buff=0.16)
        output_group.move_to(DOWN * 1.65)

        minus_two = input_line.n2p(-2)
        plus_two = input_line.n2p(2)
        four = output_line.n2p(4)

        minus_dot = MathTex(r"\bullet", color=ERROR).scale(1.35).move_to(minus_two)
        plus_dot = MathTex(r"\bullet", color=ACCENT).scale(1.35).move_to(plus_two)
        output_dot = MathTex(r"\bullet", color=GOOD).scale(1.35).move_to(four)

        minus_label = MathTex(r"-2").next_to(minus_dot, UP, buff=0.2)
        plus_label = MathTex(r"2").next_to(plus_dot, UP, buff=0.2)
        four_label = MathTex(r"4").next_to(output_dot, UP + RIGHT, buff=0.28)

        arrow_left = Line(
            minus_dot.get_bottom(),
            output_dot.get_top(),
            color=ERROR,
            stroke_width=3,
        ).add_tip(tip_length=0.18)
        arrow_right = Line(
            plus_dot.get_bottom(),
            output_dot.get_top(),
            color=ACCENT,
            stroke_width=3,
        ).add_tip(tip_length=0.18)

        rule = MathTex(r"t\longmapsto t^2").scale(1.0)
        rule.move_to(RIGHT * 4.65 + DOWN * 0.3)

        spoken = ssml(
            "Regardons l'opération carré comme une machine. Prenons d'abord moins deux. "
            "Son carré vaut quatre."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(section_title, shift=DOWN * 0.12), run_time=0.6)
            self.play(FadeIn(input_group), FadeIn(output_group), FadeIn(rule), run_time=0.8)
            self.play(FadeIn(minus_dot), Write(minus_label), run_time=0.55)
            self.play(Create(arrow_left), run_time=0.8)
            self.play(FadeIn(output_dot), Write(four_label), run_time=0.55)
            self.wait(0.75)

        spoken = ssml(
            "Prenons maintenant deux. Son carré vaut également quatre. Deux entrées "
            "différentes viennent donc se confondre à la même sortie."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(plus_dot), Write(plus_label), run_time=0.55)
            self.play(Create(arrow_right), run_time=0.8)
            self.wait(1.1)

        fold_statement = MathTex(r"(-2)^2=2^2=4").scale(1.2)
        fold_statement.to_edge(DOWN, buff=0.68)
        fold_box = SurroundingRectangle(fold_statement, color=ACCENT, buff=0.16)

        spoken = ssml(
            "Le carré donne le même résultat à deux nombres opposés. Il oublie de quel côté "
            "du zéro se trouvait le nombre. C'est exactement l'information perdue dans notre équation."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(Write(fold_statement), FadeIn(fold_box), run_time=0.85)
            self.wait(1.0)

        mapping_group = VGroup(
            section_title,
            input_group,
            output_group,
            minus_dot,
            plus_dot,
            output_dot,
            minus_label,
            plus_label,
            four_label,
            arrow_left,
            arrow_right,
            rule,
            fold_statement,
            fold_box,
        )

        self.play(FadeOut(mapping_group), run_time=0.75)

        forward = MathTex(r"A=B", r"\Longrightarrow", r"A^2=B^2").scale(1.35)
        forward[1].set_color(ACCENT)
        forward.move_to(UP * 1.55)

        reverse_question = MathTex(r"A^2=B^2", r"\Longrightarrow", r"A=B").scale(1.35)
        reverse_question[1].set_color(ERROR)
        reverse_question.move_to(UP * 0.25)
        cross = Text("✗", font_size=52, color=ERROR, weight="BOLD")
        cross.next_to(reverse_question, RIGHT, buff=0.35)

        correct_reverse = MathTex(
            r"A^2=B^2",
            r"\Longleftrightarrow",
            r"A=B\ \text{ou}\ A=-B",
            r"\qquad(A,B\in\mathbb{R})",
        ).scale(1.12)
        correct_reverse[1].set_color(ACCENT)
        correct_reverse.move_to(DOWN * 1.35)

        spoken = ssml(
            "Deux nombres égaux ont le même carré. Dans une équation, "
            "toute solution de départ vérifie donc aussi l’égalité des carrés."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(Write(forward), run_time=0.9)
            self.wait(0.8)

        spoken = ssml(
            "Mais l'égalité des carrés ne permet pas de conclure que les nombres étaient "
            "égaux. Ils pouvaient aussi être opposés."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(Write(reverse_question), run_time=0.85)
            self.play(FadeIn(cross, scale=0.7), run_time=0.4)
            self.wait(0.65)
            self.play(Write(correct_reverse), run_time=1.0)
            self.wait(1.1)

        implication_caption = Text(
            "Élever au carré donne une implication, pas toujours une équivalence.",
            font_size=31,
            color=ACCENT,
        )
        if implication_caption.width > config.frame_width - 1.0:
            implication_caption.scale_to_fit_width(config.frame_width - 1.0)
        implication_caption.to_edge(DOWN, buff=0.52)

        spoken = ssml(
            "Autrement dit, élever au carré peut élargir l'ensemble des possibilités. "
            "Les nouvelles valeurs sont des candidates, pas encore des solutions."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(implication_caption, shift=UP * 0.12), run_time=0.65)
            self.wait(1.1)

        self.logic_group = VGroup(
            forward,
            reverse_question,
            cross,
            correct_reverse,
            implication_caption,
        )

    # ------------------------------------------------------------------
    # Acte 5 — Retrouver l'information de signe
    # ------------------------------------------------------------------
    def _recover_the_hidden_condition(self) -> None:
        self.play(FadeOut(self.logic_group), run_time=0.7)

        equation = MathTex(r"\sqrt{x+2}", "=", "x").scale(1.5)
        equation.move_to(UP * 1.85)

        # The radical alone does not imply x >= 0. The equation does.
        domain = MathTex(r"\text{Domaine}\quad x\ge -2", color=ACCENT)
        sign = MathTex(r"\text{Solution}\quad x=\sqrt{x+2}\ge 0", color=ACCENT)
        conditions = VGroup(domain, sign).arrange(RIGHT, buff=0.95)
        conditions.next_to(equation, DOWN, buff=0.42)

        number_line = NumberLine(
            x_range=[-3, 4, 1],
            length=8.5,
            include_numbers=True,
            color=BLACK,
            stroke_width=2.5,
        ).set_color(BLACK)
        number_line.move_to(DOWN * 1.15)
        zero_point = number_line.n2p(0)
        right_end = number_line.n2p(4)
        allowed_segment = Arrow(zero_point, right_end + RIGHT * 0.38, buff=0,
                                color=ACCENT, stroke_width=8, tip_length=0.24)
        zero_dot = MathTex(r"\bullet", color=ACCENT).scale(1.25).move_to(zero_point)
        allowed_label = Text("condition nécessaire", font_size=27, color=ACCENT)
        allowed_label.next_to(number_line, DOWN, buff=0.45).shift(RIGHT * 1.5)

        minus_one_marker = MathTex(r"-1", color=ERROR).scale(1.0)
        minus_one_marker.next_to(number_line.n2p(-1), UP, buff=0.22)
        minus_one_cross = Text("✗", font_size=39, color=ERROR, weight="BOLD")
        minus_one_cross.next_to(minus_one_marker, LEFT, buff=0.15)

        spoken = ssml(
            f"La racine est définie dès que {X} est supérieur ou égal à moins deux. "
            f"Mais pour résoudre l’équation, il faut aussi que {X} soit égal à cette racine. "
            f"Une racine carrée est positive ou nulle. Une solution doit donc être positive ou nulle."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(Write(equation), run_time=0.8)
            self.play(Write(domain), run_time=0.75)
            self.wait(0.55)
            self.play(Write(sign), run_time=0.7)
            self.wait(0.75)

        spoken = ssml(
            "Moins un appartient au domaine, mais ne satisfait pas la condition de signe. "
            "On peut donc écarter cette valeur avant même d’élever les deux membres au carré."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(number_line), run_time=0.6)
            self.play(FadeIn(allowed_segment), FadeIn(zero_dot), run_time=0.65)
            self.play(FadeIn(allowed_label, shift=UP * 0.1), run_time=0.45)
            self.play(Write(minus_one_marker), FadeIn(minus_one_cross, scale=0.7), run_time=0.6)
            self.wait(1.0)

        condition_box = SurroundingRectangle(
            conditions,
            color=ACCENT,
            buff=0.22,
        )
        condition_caption = Text(
            "L'équation contient une information de signe.",
            font_size=30,
            color=ACCENT,
        )
        condition_caption.to_edge(DOWN, buff=0.52)

        spoken = ssml(
            "La valeur parasite est apparue parce que le carré a effacé cette information "
            "de signe. Le problème n'était donc pas le calcul. Le problème était de traiter "
            "une implication comme si elle était réversible."
        )
        with self.voiceover(text=spoken, subcaption=strip_ssml(spoken)):
            self.play(FadeIn(condition_box), run_time=0.5)
            self.play(FadeIn(condition_caption, shift=UP * 0.12), run_time=0.55)
            self.wait(1.2)

        self.sign_group = VGroup(
            equation,
            conditions,
            number_line,
            allowed_segment,
            zero_dot,
            allowed_label,
            minus_one_marker,
            minus_one_cross,
            condition_box,
            condition_caption,
        )

    # ------------------------------------------------------------------
    # Acte 6 — Méthode sûre et conclusion
    # ------------------------------------------------------------------
