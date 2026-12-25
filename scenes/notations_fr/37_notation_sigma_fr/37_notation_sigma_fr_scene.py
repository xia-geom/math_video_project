from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Create,
    FadeIn,
    FadeOut,
    GrowArrow,
    LaggedStart,
    Line,
    MathTex,
    Mobject,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Tex,
    Text,
    VGroup,
    Write,
    config,
)

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from manim_voiceover import VoiceoverScene

    from tools.teaching_voiceover import TeachingAzureService as AzureService
except ImportError:
    VoiceoverScene = None
    AzureService = None

import tools.tts as tts
from tools.teaching_chapters import (
    PracticeSolution,
    capsule_heading,
    play_chapter_outline,
    play_formula_steps,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_transitions import ChangeLabel, ReplaceLabel

CHAPTERS = ('Lire la notation', 'Faire varier l’indice et additionner', 'Éviter l’indice constant', 'Comparer somme et produit')

config.background_color = WHITE
Text.set_default(color=BLACK, font="Sans")
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)

ACCENT = BLACK
ERROR = BLACK
LIGHT_ACCENT = 0.10

I_SSML = tts.char("i")
F_SSML = tts.char("f")


SCRIPT = {
    "question": (
        "Comment écrire une longue addition sans recopier tous ses termes ? "
        "C'est la question à laquelle répond la notation sigma."
    ),
    "long_sum": (
        "Ici, on additionne tous les nombres impairs de un à cent quatre-vingt-dix-neuf. "
        "Il y a cent termes. L'écriture complète devient vite encombrante."
    ),
    "compact_need": (
        "Nous avons donc besoin d'une écriture compacte qui indique quoi calculer, "
        "où commencer et où s'arrêter."
    ),
    "symbol_origin": (
        "Le grand sigma est une lettre grecque correspondant au son s, comme dans somme. "
        "Le symbole rappelle donc l'opération que l'on veut effectuer."
    ),
    "decode_intro": (
        "Prenons un exemple plus court. Nous allons lire cette écriture un morceau à la fois."
    ),
    "decode_sum": "Le symbole sigma commande d'additionner les résultats.",
    "decode_start": f"En bas, {I_SSML} égale zéro donne la première valeur du compteur.",
    "decode_end": f"En haut, quatre donne la dernière valeur de {I_SSML}.",
    "decode_rule": "À droite, l’expression indique comment calculer chaque terme. On double l’indice et on ajoute un.",
    "decode_logic": (
        f"La logique est donc la suivante : faire varier {I_SSML} de zéro à quatre, "
        "calculer deux fois sa valeur plus un, puis additionner tous les résultats."
    ),
    "loop_start": (
        "Suivons la première ligne. L’indice commence à zéro. "
        "Le double de zéro vaut zéro. En ajoutant un, on obtient le premier terme, un."
    ),
    "loop_continue": (
        "Quand l’indice vaut un, le terme vaut trois.",
        "Pour un indice de deux, on obtient cinq.",
        "En remplaçant l’indice par trois, on obtient sept.",
        "Pour le dernier indice, quatre, le terme vaut neuf.",
    ),
    "values_ready": (
        "La notation a donc produit cinq valeurs : un, trois, cinq, sept et neuf. "
        "Il reste maintenant à les additionner."
    ),
    "accumulate": (
        "On peut suivre le total progressivement. Un plus trois donne quatre. "
        "Puis neuf, seize, et finalement vingt-cinq."
    ),
    "result": (
        f"Ainsi, la somme de deux fois {I_SSML} plus un, pour {I_SSML} allant de zéro à quatre, vaut vingt-cinq."
    ),
    "index_warning": (
        f"Attention à une idée essentielle : {I_SSML} n'est pas une constante. "
        "Il change de valeur à chaque terme."
    ),
    "wrong_step": (
        f"On ne peut donc pas écrire cinq fois la même expression deux fois {I_SSML} plus un. "
        f"Il resterait encore la lettre {I_SSML} après le calcul."
    ),
    "correct_expansion": (
        f"On remplace {I_SSML} par zéro, puis un, et ainsi de suite jusqu'à quatre. "
        "L’indice disparaît de l’expression."
    ),
    "product_intro": (
        "La même idée de compteur peut servir à une autre opération. "
        "Avec sigma, on additionne. Avec le grand pi, on multiplie."
    ),
    "sum_example": (
        f"Pour {I_SSML} allant de un à quatre, la somme donne un plus deux plus trois plus quatre, donc dix."
    ),
    "product_example": (
        f"Avec les mêmes valeurs de {I_SSML}, le produit donne un fois deux fois trois fois quatre, donc vingt-quatre."
    ),
    "summary": (
        f"À retenir : dans les deux notations, {I_SSML} parcourt les valeurs comprises entre {tts.char('a')} et b. "
        f"On calcule {F_SSML} de {I_SSML} à chaque étape. "
        "Sigma additionne les résultats, tandis que le grand pi les multiplie."
    ),
}


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


class SigmaSommeBoucleFR(VoiceoverScene if VoiceoverScene is not None else Scene):
    """Comprendre les notations de somme et de produit comme des boucles.

    Learning objective:
        read the bounds, index, and expression in a finite sum; expand a
        concrete example; and distinguish summation from product notation.
    """
    capsule_protocol = True


    def _setup_voiceover(self) -> None:
        self._voiceover_enabled = False
        if load_dotenv is not None:
            load_dotenv()
        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
            print("[voiceover] MANIM_DISABLE_VOICEOVER set. Rendering without narration.")
            return
        if VoiceoverScene is None or AzureService is None:
            raise RuntimeError(
                "Narrated render requires manim-voiceover; select "
                "MANIM_DISABLE_VOICEOVER=1 for an explicit silent preview."
            )

        azure_key = os.getenv("AZURE_SUBSCRIPTION_KEY") or os.getenv("SPEECH_KEY")
        azure_region = os.getenv("AZURE_SERVICE_REGION") or os.getenv("SPEECH_REGION")
        if not azure_key or not azure_region:
            raise RuntimeError(
                "Narrated render requires Azure Speech credentials; select "
                "MANIM_DISABLE_VOICEOVER=1 for an explicit silent preview."
            )

        os.environ.setdefault("AZURE_SUBSCRIPTION_KEY", azure_key)
        os.environ.setdefault("AZURE_SERVICE_REGION", azure_region)
        os.environ.setdefault("SPEECH_KEY", azure_key)
        os.environ.setdefault("SPEECH_REGION", azure_region)

        self.set_speech_service(AzureService(voice=tts.VOICE_ID))
        self._voiceover_enabled = True

    @contextmanager
    def narration(self, spoken: str, caption: str | None = None) -> Iterator[object]:
        """Voiceover context with plain-text subtitles and a silent fallback."""
        if self._voiceover_enabled:
            ssml_text = tts.ssml(spoken)
            with self.voiceover(
                text=ssml_text,
                subcaption=caption if caption is not None else tts.strip_ssml(ssml_text),
            ) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    @staticmethod
    def _fit_width(mobject: Mobject, margin: float = 1.0) -> Mobject:
        max_width = config.frame_width - margin
        if mobject.width > max_width:
            mobject.scale_to_fit_width(max_width)
        return mobject

    def _replace_without_morph(self, current: Mobject, new: Mobject, run_time: float = 0.8) -> Mobject:
        self.play(FadeOut(current), run_time=run_time / 2)
        self.play(FadeIn(new), run_time=run_time / 2)
        return new

    @staticmethod
    def _index_cell(value: int) -> VGroup:
        box = RoundedRectangle(
            width=1.05,
            height=0.78,
            corner_radius=0.08,
            stroke_color=BLACK,
            stroke_width=2,
            fill_color=WHITE,
            fill_opacity=1,
        )
        number = MathTex(str(value), font_size=39).move_to(box)
        return VGroup(box, number)

    @staticmethod
    def _sigma_parts() -> VGroup:
        """Keep the four teaching targets explicit despite TeX script ordering."""
        operator = MathTex(r"\sum", font_size=72)
        lower = MathTex("i=0", font_size=40).next_to(operator, DOWN, buff=0.24)
        upper = MathTex("4", font_size=40).next_to(operator, UP, buff=0.24)
        rule = MathTex("(2i+1)", font_size=72).next_to(operator, RIGHT, buff=0.24)
        return VGroup(operator, lower, upper, rule)

    @staticmethod
    def _sigma_focus(part: Mobject) -> SurroundingRectangle:
        return SurroundingRectangle(part, color=ACCENT, stroke_width=3, buff=0.1)

    @staticmethod
    def _value_cell(value: int) -> VGroup:
        box = RoundedRectangle(
            width=1.05,
            height=0.78,
            corner_radius=0.08,
            stroke_color=ACCENT,
            stroke_width=2.4,
            fill_color=ACCENT,
            fill_opacity=LIGHT_ACCENT,
        )
        number = MathTex(str(value), font_size=39, color=ACCENT).move_to(box)
        return VGroup(box, number)

    @staticmethod
    def _operation_card(title: str, formula: str, instruction: str) -> VGroup:
        heading = Text(title, font_size=34, color=ACCENT)
        expression = MathTex(formula, font_size=52)
        action = Text(instruction, font_size=27)
        content = VGroup(heading, expression, action).arrange(DOWN, buff=0.30)
        # A fixed-height card used to leave its instruction outside the border.
        box = RoundedRectangle(
            width=max(5.75, content.width + 0.60),
            height=content.height + 0.60,
            corner_radius=0.12,
            stroke_color=BLACK,
            stroke_width=2.5,
            fill_color=WHITE,
            fill_opacity=1,
        ).move_to(content)
        return VGroup(box, heading, expression, action)

    def sum_of_squares(self) -> None:
        """Independent exercise. Distinguish summing squares from squaring a sum."""
        play_formula_steps(self, "Combien de carrés de 2 à 5 ?", [
            (r"\sum_{i=2}^{5} i^2",
             f"Additionnons les carrés des entiers de deux à cinq. "
             f"L’indice {I_SSML} commence à deux. Combien de termes faut-il écrire ?", 4),
            (r"i=2,3,4,5\qquad 5-2+1=4\ \text{termes}",
             "On inclut les deux bornes. Cinq moins deux compte les trois passages "
             "d’un entier au suivant. Il faut ajouter le premier entier au décompte.", 4),
            (r"2^2+3^2+4^2+5^2=4+9+16+25=54",
             "On élève chaque entier au carré avant d’additionner. "
             "Quatre plus neuf plus seize plus vingt-cinq donnent cinquante-quatre.", 5),
            (r"\left(\sum_{i=2}^{5}i\right)^2=(2+3+4+5)^2=14^2=196",
             "Déplaçons l’exposant après la parenthèse. Cette fois, on additionne d’abord "
             "et on élève le total au carré. Quatorze au carré vaut cent quatre-vingt-seize. "
             "La position de l’exposant change le calcul.", 5),
        ], narration=self.narration)

    def construct(self) -> None:
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, 'Notation sigma', 'Lire les bornes et l’indice\npour développer une somme finie.', narration=self.narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons lire la notation, faire varier l’indice pour additionner, repérer l’erreur d’un indice constant, puis comparer une somme et un produit.', narration=self.narration)

        self.acte_1_le_besoin()
        self.acte_2_lire_la_notation()
        play_chapter_outline(self, CHAPTERS, 1, 'Faisons varier l’indice pour produire les termes.', narration=self.narration, preserve_content=True)
        self.acte_3_boucle_visible()
        self.acte_4_additionner()
        play_chapter_outline(self, CHAPTERS, 2, 'Évitons de traiter l’indice comme une constante.', narration=self.narration)
        self.acte_5_indice_variable()
        self.sum_of_squares()
        play_chapter_outline(self, CHAPTERS, 3, 'Gardons le compteur et changeons l’opération.', narration=self.narration)
        self.acte_6_somme_et_produit()

        play_lesson_closing(
            self, 'Notation sigma', ('L’indice parcourt toutes les valeurs indiquées.', 'On calcule un terme pour chaque valeur.', 'Sigma additionne ; le grand pi multiplie.'),
            r'\sum_{i=0}^{3}i^2',
            'Combien y a-t-il de termes ?\nDéveloppez la somme et calculez sa valeur.',
            recap_spoken=(
                'En résumé, dans ces exemples, l’indice parcourt les valeurs entières entre les deux bornes '
                'incluses. Calculez un terme pour chaque valeur. Le symbole sigma demande de les additionner. '
                'Le grand pi demande de les multiplier.'
            ),
            practice_spoken=(
                'Cette fois, l’indice va de zéro à trois. Combien de termes y a-t-il dans cette '
                'somme de carrés ? Développez-la et calculez sa valeur.'
            ),
            solution=PracticeSolution(
                formula=r'0^2+1^2+2^2+3^2=0+1+4+9=14',
                insight='Le terme nul compte aussi. Il y a 3 − 0 + 1 = 4 termes.',
                spoken=(
                    'Les indices sont zéro, un, deux et trois. Cela donne quatre termes, même '
                    'si le premier vaut zéro. Zéro plus un plus quatre plus neuf donnent quatorze.'
                ),
            ),
            narration=self.narration,
        )


    # ------------------------------------------------------------------
    # Act 1 — Begin with the central question and the need for notation
    # ------------------------------------------------------------------
    def acte_1_le_besoin(self) -> None:
        question = capsule_heading(
            "Comment écrire une longue addition\nsans tout recopier ?", y=2.75
        )

        long_sum = MathTex(
            "1", "+", "3", "+", "5", "+", "7", "+", "9", "+",
            r"\cdots", "+", "199",
            font_size=51,
        )
        self._fit_width(long_sum, margin=1.2)
        long_sum.move_to(DOWN * 0.05)

        hundred_terms = Text(
            "100 termes à additionner",
            font_size=32,
            color=ACCENT,
        ).next_to(long_sum, DOWN, buff=0.62)

        with self.narration(SCRIPT["question"]):
            self.play(Write(question), run_time=1.5)
            self.wait(0.7)

        with self.narration(SCRIPT["long_sum"]):
            self.play(
                LaggedStart(*[Write(part) for part in long_sum], lag_ratio=0.08),
                run_time=3.8,
            )
            self.play(FadeIn(hundred_terms, shift=UP * 0.12), run_time=0.8)
            self.wait(0.8)

        compact_prompt = Text(
            "Une consigne compacte doit remplacer la liste.",
            font_size=36,
            color=ACCENT,
        ).move_to(hundred_terms)

        with self.narration(SCRIPT["compact_need"]):
            hundred_terms = self._replace_without_morph(hundred_terms, compact_prompt, run_time=0.9)
            self.wait(1.0)
        self.play(FadeOut(VGroup(question, long_sum, hundred_terms)), run_time=0.8)

        symbol_title = capsule_heading("Pourquoi la lettre sigma ?", y=3.05)
        sigma_letter = MathTex(r"\Sigma", font_size=120)
        arrow = Arrow(LEFT * 0.7, RIGHT * 0.7, color=ACCENT, stroke_width=3)
        sum_word = Text("somme", font_size=48, color=ACCENT)
        symbol_link = VGroup(sigma_letter, arrow, sum_word).arrange(RIGHT, buff=0.45)
        symbol_link.move_to(DOWN * 0.15)

        with self.narration(SCRIPT["symbol_origin"]):
            self.play(Write(symbol_title), run_time=1.0)
            self.play(Write(sigma_letter), run_time=0.9)
            self.play(GrowArrow(arrow), FadeIn(sum_word, shift=LEFT * 0.10), run_time=1.0)
            self.wait(1.0)

        self.play(FadeOut(VGroup(symbol_title, symbol_link)), run_time=0.8)

    # ------------------------------------------------------------------
    # Act 2 — Decode one part at a time
    # ------------------------------------------------------------------
    def acte_2_lire_la_notation(self) -> None:
        decode_title = capsule_heading("Que commande cette écriture ?", y=3.05)

        sigma = self._sigma_parts().move_to(UP * 0.15)

        descriptions = [
            "additionner les résultats",
            "première valeur : i = 0",
            "dernière valeur : i = 4",
            "expression à calculer : 2i + 1",
        ]
        narration_keys = ["decode_sum", "decode_start", "decode_end", "decode_rule"]

        description = Text(descriptions[0], font_size=35, color=ACCENT)
        description.next_to(sigma, DOWN, buff=0.92)
        focus = self._sigma_focus(sigma[0])

        with self.narration(SCRIPT["decode_intro"]):
            self.play(Write(decode_title), run_time=1.0)
            self.play(Write(sigma), run_time=1.5)
            self.wait(0.7)

        with self.narration(SCRIPT[narration_keys[0]]):
            self.play(Create(focus), FadeIn(description), run_time=0.8)
            self.wait(0.8)

        for part, text, key in zip(sigma[1:], descriptions[1:], narration_keys[1:]):
            next_focus = self._sigma_focus(part)
            next_description = Text(text, font_size=35, color=ACCENT).move_to(description)
            with self.narration(SCRIPT[key]):
                self.play(
                    ChangeLabel(focus, next_focus),
                    ReplaceLabel(description, next_description),
                    run_time=0.6,
                )
                description = next_description
                self.wait(1.05)

        instruction = Text(
            "faire varier i  →  calculer 2i + 1  →  additionner",
            font_size=31,
            color=ACCENT,
        ).move_to(description)
        self._fit_width(instruction, margin=1.0)

        with self.narration(SCRIPT["decode_logic"]):
            self.play(FadeOut(focus), run_time=0.25)
            description = self._replace_without_morph(description, instruction, run_time=0.55)
            self.wait(1.0)

        self.play(
            FadeOut(VGroup(decode_title, description)),
            sigma.animate.scale(0.72).to_edge(UP, buff=0.45),
            run_time=0.85,
        )
        self.sigma_example = sigma

    # ------------------------------------------------------------------
    # Act 3 — Make the counter and produced values visible
    # ------------------------------------------------------------------
    def acte_3_boucle_visible(self) -> None:
        sigma = self.sigma_example
        loop_title = Text("Le compteur i parcourt cinq valeurs", font_size=38)
        loop_title.next_to(sigma, DOWN, buff=0.40)

        index_label = Text("valeur de i", font_size=27).to_edge(LEFT, buff=0.70).shift(UP * 0.25)
        value_label = Text("valeur de 2i + 1", font_size=27).to_edge(LEFT, buff=0.70).shift(DOWN * 0.75)

        index_cells = VGroup(*[self._index_cell(i) for i in range(5)]).arrange(RIGHT, buff=0.32)
        index_cells.shift(RIGHT * 1.25 + UP * 0.25)

        values = [1, 3, 5, 7, 9]
        value_cells = VGroup(*[self._value_cell(value) for value in values]).arrange(RIGHT, buff=0.32)
        value_cells.shift(RIGHT * 1.25 + DOWN * 0.75)
        active = SurroundingRectangle(index_cells[0], color=ACCENT, stroke_width=4, buff=0.08)
        rule = MathTex(r"2\cdot 0+1=1", font_size=44)
        rule.next_to(value_cells, DOWN, buff=0.58)

        with self.narration(SCRIPT["loop_start"]):
            self.play(Write(loop_title), run_time=0.9)
            self.play(
                FadeIn(index_label),
                LaggedStart(*[FadeIn(cell, shift=UP * 0.10) for cell in index_cells], lag_ratio=0.10),
                run_time=1.4,
            )
            self.play(FadeIn(value_label), Create(active), Write(rule), run_time=1.0)
            self.play(FadeIn(value_cells[0]), run_time=0.65)
            self.wait(0.8)

        for i, (value, spoken) in enumerate(zip(values[1:], SCRIPT["loop_continue"], strict=True), 1):
            with self.narration(spoken):
                next_active = SurroundingRectangle(
                    index_cells[i], color=ACCENT, stroke_width=4, buff=0.08
                )
                next_rule = MathTex(rf"2\cdot {i}+1={value}", font_size=44).move_to(rule)
                self.play(
                    ChangeLabel(active, next_active),
                    ChangeLabel(rule, next_rule),
                    FadeIn(value_cells[i]),
                    run_time=0.95,
                )
                self.wait(0.45)
        self.wait(0.8)

        produced_values = MathTex("1", "+", "3", "+", "5", "+", "7", "+", "9", font_size=54)
        produced_values.move_to(DOWN * 0.15)

        with self.narration(SCRIPT["values_ready"]):
            self.play(
                FadeOut(VGroup(loop_title, index_label, value_label, index_cells, active, rule, value_cells)),
                sigma.animate.move_to(UP * 1.65),
                run_time=0.55,
            )
            self.play(FadeIn(produced_values), run_time=0.55)
            self.wait(1.0)

        self.produced_values = produced_values

    # ------------------------------------------------------------------
    # Act 4 — Accumulate the values and return to the compact notation
    # ------------------------------------------------------------------
    def acte_4_additionner(self) -> None:
        produced_values = self.produced_values
        total_title = Text("Additionnons les valeurs obtenues", font_size=36)
        total_title.next_to(produced_values, DOWN, buff=0.65)

        running_total = MathTex("1", font_size=54)
        running_total.next_to(total_title, DOWN, buff=0.52)

        equations = [r"1+3=4", r"4+5=9", r"9+7=16", r"16+9=25"]

        with self.narration(SCRIPT["accumulate"]):
            self.play(Write(total_title), Write(running_total), run_time=1.0)
            self.wait(0.55)
            for equation in equations:
                next_total = MathTex(equation, font_size=54).move_to(running_total)
                self.play(ChangeLabel(running_total, next_total), run_time=0.8)
                self.wait(0.45)
            self.wait(0.8)

        result = MathTex(r"\sum_{i=0}^{4}(2i+1)=25", font_size=57)
        result.move_to(DOWN * 0.15)
        result_box = SurroundingRectangle(result, color=ACCENT, stroke_width=3, buff=0.22)

        with self.narration(SCRIPT["result"]):
            # The running-total equation and the compact sigma statement are
            # semantically related but not glyph-corresponding.  Replace them
            # sequentially so no unreadable intermediate formula is shown.
            self.play(
                FadeOut(VGroup(produced_values, total_title, running_total)),
                run_time=0.45,
            )
            self.play(FadeIn(result), run_time=0.55)
            self.play(Create(result_box), run_time=0.65)
            self.wait(1.1)

        self.play(
            FadeOut(VGroup(self.sigma_example, result, result_box)),
            run_time=0.8,
        )

    # ------------------------------------------------------------------
    # Act 5 — Common error: treating the index as a constant
    # ------------------------------------------------------------------
    def acte_5_indice_variable(self) -> None:
        index_title = capsule_heading("L'indice i change à chaque terme", y=3.05)
        index_motion = MathTex(
            r"i:\quad 0\longrightarrow1\longrightarrow2\longrightarrow3\longrightarrow4",
            font_size=46,
        ).move_to(UP * 0.75)
        counter_statement = Text(
            "Après la somme, il ne doit plus rester de i.",
            font_size=33,
            color=ACCENT,
        ).next_to(index_motion, DOWN, buff=0.55)

        with self.narration(SCRIPT["index_warning"]):
            self.play(Write(index_title), run_time=0.9)
            self.play(Write(index_motion), run_time=1.3)
            self.play(FadeIn(counter_statement, shift=UP * 0.10), run_time=0.8)
            self.wait(0.9)

        wrong = MathTex(r"\sum_{i=0}^{4}(2i+1)=5(2i+1)", font_size=45)
        wrong.next_to(counter_statement, DOWN, buff=0.62)
        wrong_label = Text(
            "Faux : le même i n'est pas utilisé cinq fois.",
            font_size=29,
            color=ERROR,
        ).next_to(wrong, DOWN, buff=0.30)
        strike = Line(
            wrong.get_left() + LEFT * 0.08,
            wrong.get_right() + RIGHT * 0.08,
            color=ERROR,
            stroke_width=5,
        )

        with self.narration(SCRIPT["wrong_step"]):
            self.play(Write(wrong), run_time=1.0)
            self.play(Create(strike), FadeIn(wrong_label), run_time=0.75)
            self.wait(1.0)

        correct = MathTex(
            r"(2\cdot0+1)+(2\cdot1+1)+\cdots+(2\cdot4+1)",
            font_size=42,
        )
        self._fit_width(correct, margin=1.0)
        correct.move_to(wrong)
        correct_label = Text(
            "Chaque terme utilise la valeur suivante de i.",
            font_size=30,
            color=ACCENT,
        ).move_to(wrong_label)

        with self.narration(SCRIPT["correct_expansion"]):
            # Do not morph a crossed-out false statement into a different
            # expanded formula; clear the error before showing the correction.
            self.play(
                FadeOut(VGroup(strike, wrong, wrong_label)),
                run_time=0.45,
            )
            self.play(
                FadeIn(correct),
                FadeIn(correct_label),
                run_time=0.55,
            )
            self.wait(1.2)

        self.play(
            FadeOut(VGroup(index_title, index_motion, counter_statement, correct, correct_label)),
            run_time=0.8,
        )

    # ------------------------------------------------------------------
    # Act 6 — Same counter, different operation
    # ------------------------------------------------------------------
    def acte_6_somme_et_produit(self) -> None:
        operation_title = capsule_heading("Même compteur, autre opération", y=3.05)
        shared_counter = MathTex(r"i=1,\ 2,\ 3,\ 4", font_size=43, color=ACCENT)
        shared_counter.next_to(operation_title, DOWN, buff=0.45).set_x(0)

        with self.narration(SCRIPT["product_intro"]):
            self.play(Write(operation_title), run_time=0.9)
            self.play(Write(shared_counter), run_time=1.0)
            self.wait(0.8)

        sum_example = MathTex(
            r"\sum_{i=1}^{4}i", "=", "1+2+3+4", "=", "10",
            font_size=47,
        )
        sum_caption = Text("Sigma : additionner", font_size=29, color=ACCENT)
        VGroup(sum_example, sum_caption).arrange(DOWN, buff=0.22).move_to(UP * 0.3)

        with self.narration(SCRIPT["sum_example"]):
            self.play(Write(sum_example), run_time=1.4)
            self.play(FadeIn(sum_caption, shift=UP * 0.08), run_time=0.65)
            self.wait(0.9)

        product_example = MathTex(
            r"\prod_{i=1}^{4}i", "=", r"1\cdot2\cdot3\cdot4", "=", "24",
            font_size=47,
        )
        product_caption = Text("Grand pi : multiplier", font_size=29, color=ACCENT)
        VGroup(product_example, product_caption).arrange(DOWN, buff=0.22).next_to(
            sum_caption, DOWN, buff=0.45
        )

        with self.narration(SCRIPT["product_example"]):
            self.play(Write(product_example), run_time=1.4)
            self.play(FadeIn(product_caption, shift=UP * 0.08), run_time=0.65)
            self.wait(1.0)

        self.play(
            FadeOut(
                VGroup(
                    operation_title,
                    shared_counter,
                    sum_example,
                    sum_caption,
                    product_example,
                    product_caption,
                )
            ),
            run_time=0.8,
        )
