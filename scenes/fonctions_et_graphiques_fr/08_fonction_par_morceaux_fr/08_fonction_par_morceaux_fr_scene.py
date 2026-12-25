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
    Axes,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Indicate,
    Line,
    MathTex,
    NumberLine,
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
    assert_card_fits,
    capsule_heading,
    clear_lesson_content,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_transitions import ReplaceLabel

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)

ACCENT = BLACK
LIGHT_FILL = 0.08


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0



# Authored lesson navigation; stable catalogue identity: fonction_definie_par_morceaux.
LESSON_TITLE = 'Fonction définie par morceaux'
LESSON_OBJECTIVE = 'Choisir la règle selon l’intervalle\net lire les points frontières.'
CHAPTERS = ('Du contexte aux règles', 'Choisir l’intervalle', 'Construire le graphe', 'Lire une frontière')
CHAPTER_CUES = ('Dans cette capsule, nous allons traduire une situation en plusieurs règles, choisir le bon intervalle, construire le graphe, puis examiner une frontière entre deux intervalles.', 'Choisissons maintenant la règle pour une entrée précise.', 'Construisons le graphe morceau par morceau.', 'Vérifions le choix de la règle à une frontière.')
RECAP = ('L’entrée détermine d’abord son intervalle.', 'Une seule règle est active pour une entrée permise.', 'Les signes stricts ou larges décident des frontières.')
PRACTICE_TEX = r'f(x)=|x-2|+1,\qquad f(x)=3'
PRACTICE_TASK = 'Quelles entrées donnent la sortie 3 ?\nTrouvez une valeur sur chaque branche.'

class FonctionParMorceauxFR(VoiceoverScene if VoiceoverScene is not None else Scene):
    """Introduction visuelle aux fonctions définies par morceaux.

    Idée centrale : une même fonction peut utiliser des règles différentes,
    parce que l'entrée choisit d'abord l'intervalle où elle se trouve.
    """
    capsule_protocol = True


    def _setup_voiceover(self) -> None:
        self._voiceover_enabled = False
        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
            return
        if load_dotenv is not None:
            load_dotenv()
        if VoiceoverScene is None or AzureService is None:
            raise RuntimeError("Narration requires manim-voiceover and the shared Azure adapter.")

        azure_key = os.getenv("AZURE_SUBSCRIPTION_KEY") or os.getenv("SPEECH_KEY")
        azure_region = os.getenv("AZURE_SERVICE_REGION") or os.getenv("SPEECH_REGION")
        if not azure_key or not azure_region:
            raise RuntimeError(
                "Narration requires SPEECH_KEY and SPEECH_REGION (or their Azure aliases). "
                "Use MANIM_DISABLE_VOICEOVER=1 only for an explicit silent preview."
            )

        os.environ.setdefault("AZURE_SUBSCRIPTION_KEY", azure_key)
        os.environ.setdefault("AZURE_SERVICE_REGION", azure_region)
        os.environ.setdefault("SPEECH_KEY", azure_key)
        os.environ.setdefault("SPEECH_REGION", azure_region)
        self.set_speech_service(AzureService(voice=tts.VOICE_ID))
        self._voiceover_enabled = True

    @contextmanager
    def narration(self, spoken: str, caption: str | None = None) -> Iterator[object]:
        if self._voiceover_enabled:
            with self.voiceover(
                text=tts.ssml(spoken),
                subcaption=caption if caption is not None else tts.strip_ssml(spoken),
            ) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    @staticmethod
    def closed_point(point: list[float] | tuple[float, float, float], radius: float = 0.08) -> Dot:
        return Dot(point, radius=radius, color=ACCENT)

    @staticmethod
    def open_point(point: list[float] | tuple[float, float, float], radius: float = 0.10) -> Circle:
        return Circle(
            radius=radius,
            stroke_color=ACCENT,
            stroke_width=3,
            fill_color=WHITE,
            fill_opacity=1,
        ).move_to(point)

    @staticmethod
    def price_badge(price: int) -> VGroup:
        box = RoundedRectangle(
            width=3.0,
            height=1.35,
            corner_radius=0.12,
            stroke_color=ACCENT,
            stroke_width=2.8,
            fill_color=ACCENT,
            fill_opacity=LIGHT_FILL,
        )
        value = MathTex(rf"C={price}\,\$", font_size=48, color=ACCENT).move_to(box)
        return VGroup(box, value)

    @staticmethod
    def rule_line(formula: str, condition: str, font_size: int = 38) -> MathTex:
        line = MathTex(formula, r"\quad\text{si}\quad", condition, font_size=font_size)
        line[2].set_color(ACCENT)
        return line

    def _card_narration(self, spoken):
        return self.narration(spoken)

    def _chapter(self, active, *, preserve_content=False):
        play_chapter_outline(self, CHAPTERS, active, CHAPTER_CUES[active],
                             narration=self._card_narration,
                             preserve_content=preserve_content)

    def _close_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE, RECAP, PRACTICE_TEX, PRACTICE_TASK,
            recap_spoken=(
                'En résumé, situez d’abord l’entrée dans le bon intervalle. Les signes des inégalités '
                'décident si une borne en fait partie. Appliquez ensuite la règle qui correspond à cette '
                'entrée.'
            ),
            practice_spoken=(
                'Pour cette fonction définie à l’aide de la valeur absolue, quelles entrées donnent '
                'trois ? Cherchez une entrée sur chaque branche.'
            ),
            solution=PracticeSolution(
                formula=r'|x-2|=2\quad\Longleftrightarrow\quad x=0\ \text{ ou }\ x=4',
                insight='Les deux entrées sont à la même distance de deux.',
                spoken=(
                    'Après avoir retranché un, on cherche les nombres situés à deux unités de deux. '
                    'À gauche, on obtient zéro. À droite, on obtient quatre. Les deux donnent trois.'
                ),
            ),
            narration=self._card_narration,
        )

    def construct(self) -> None:
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._card_narration)
        self._chapter(0)

        self.acte_1_question_et_intuition()
        self.acte_2_de_l_histoire_a_la_notation()
        self._chapter(1, preserve_content=True)
        self.acte_3_choisir_une_regle()
        self._chapter(2, preserve_content=True)
        self.acte_4_construire_le_graphe()
        self._chapter(3, preserve_content=True)
        self.acte_5_lire_une_frontiere()
        clear_lesson_content(self)
        self._workbook_example()
        self.acte_6_synthese()

        self.wait(1.5)

    # ------------------------------------------------------------------
    # Act 1 — Begin with the central question and one concrete change
    # ------------------------------------------------------------------
    def acte_1_question_et_intuition(self) -> None:
        title = capsule_heading("Fonctions définies par morceaux", y=3.1)
        question = Text(
            "Comment une seule fonction peut-elle changer de formule ?",
            font_size=32,
            color=ACCENT,
        ).next_to(title, DOWN, buff=0.34).set_x(0)

        with self.narration(
            "Voici la question centrale. Comment une seule fonction peut-elle changer de formule ?",
        ):
            self.play(Write(title), run_time=1.0)
            self.play(Write(question), run_time=1.4)
            self.wait(1.4)

        context = Text("Exemple : le prix d'un colis dépend de son poids.", font_size=30)
        context.next_to(question, DOWN, buff=0.55)

        number_line = NumberLine(
            x_range=[0, 5, 1],
            length=7.6,
            include_numbers=True,
            font_size=25,
            color=BLACK,
        ).set_color(BLACK).shift(LEFT * 1.25 + DOWN * 1.0)
        unit = Text("poids m, en kg", font_size=25).next_to(number_line, DOWN, buff=0.22)

        marker = Dot(number_line.n2p(0.6), radius=0.095, color=ACCENT)
        marker_label = MathTex("m=0{,}6", font_size=30, color=ACCENT).next_to(marker, UP, buff=0.16)
        badge = self.price_badge(5).to_edge(RIGHT, buff=0.65).shift(DOWN * 0.05)

        with self.narration(
            "Prenons un service de livraison. Pour un colis de zéro virgule six kilogramme, le prix est cinq dollars.",
        ):
            self.play(Write(context), run_time=1.2)
            self.play(Create(number_line), FadeIn(unit), run_time=1.3)
            self.play(FadeIn(marker), Write(marker_label), FadeIn(badge), run_time=1.3)
            self.wait(1.4)

        new_marker_point = number_line.n2p(2.0)
        new_marker_label = MathTex("m=2", font_size=30, color=ACCENT).next_to(
            new_marker_point, UP, buff=0.16
        )
        new_badge = self.price_badge(8).move_to(badge)
        threshold = DashedLine(
            number_line.n2p(1),
            number_line.n2p(1) + UP * 0.55,
            color=BLACK,
            stroke_width=2,
        ).set_opacity(0.45)
        threshold_label = MathTex(r"1\text{ kg}", font_size=27).next_to(threshold, UP, buff=0.10)

        with self.narration(
            "Mais quand le poids dépasse un kilogramme, le tarif change. Pour deux kilogrammes, le prix est huit dollars.",
        ):
            self.play(Create(threshold), Write(threshold_label), run_time=0.9)
            self.play(FadeOut(marker_label, badge), run_time=0.4)
            self.play(marker.animate.move_to(new_marker_point), run_time=1.2)
            self.play(FadeIn(new_marker_label, new_badge), run_time=0.4)
            self.wait(1.5)

        answer = Text(
            "La fonction reste la même ; la règle dépend de l'intervalle.",
            font_size=30,
            color=ACCENT,
        ).to_edge(DOWN, buff=0.35)

        with self.narration(
            "La fonction n'a pas changé d'identité. C'est toujours le prix en fonction du poids. "
            "Ce qui change, c'est la règle utilisée dans chaque intervalle.",
        ):
            self.play(Write(answer), run_time=1.5)
            self.wait(1.8)

        self.play(
            FadeOut(VGroup(question, context, number_line, unit, marker, new_marker_label,
                           new_badge, threshold, threshold_label, answer)),
            FadeOut(title),
            run_time=1.0,
        )

    # ------------------------------------------------------------------
    # Act 2 — Build the notation from the already-understood situation
    # ------------------------------------------------------------------
    def acte_2_de_l_histoire_a_la_notation(self) -> None:
        subtitle = capsule_heading("Trois intervalles, trois tarifs", y=3.1)

        line_1 = self.rule_line("C(m)=5", r"0<m\leq 1")
        line_2 = self.rule_line("C(m)=8", r"1<m\leq 3")
        line_3 = self.rule_line("C(m)=12", r"3<m\leq 5")
        lines = VGroup(line_1, line_2, line_3).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        lines.move_to(DOWN * 0.20)

        with self.narration(
            "Écrivons d'abord la première règle. Jusqu'à un kilogramme inclus, le prix est cinq dollars.",
        ):
            self.play(Write(subtitle), run_time=0.9)
            self.play(Write(line_1), run_time=1.5)
            self.wait(1.4)

        with self.narration(
            "Entre un kilogramme exclu et trois kilogrammes inclus, le prix est huit dollars.",
        ):
            self.play(Write(line_2), run_time=1.5)
            self.wait(1.4)

        with self.narration(
            "Enfin, au-dessus de trois kilogrammes et jusqu'à cinq kilogrammes inclus, le prix est douze dollars.",
        ):
            self.play(Write(line_3), run_time=1.5)
            self.wait(1.5)

        condition_focus = SurroundingRectangle(
            VGroup(line_1[2], line_2[2], line_3[2]),
            color=ACCENT,
            stroke_width=2.8,
            buff=0.16,
        )
        reminder = Text("Chaque condition indique quand utiliser la formule.", font_size=28, color=ACCENT)
        reminder.to_edge(DOWN, buff=0.42)

        with self.narration(
            "Les conditions sont essentielles. Elles indiquent quand chaque formule est autorisée.",
        ):
            self.play(Create(condition_focus), run_time=1.0)
            self.play(Write(reminder), run_time=1.2)
            self.wait(1.6)

        piecewise = MathTex(
            "C(m)=",
            r"\begin{cases}"
            r"5 & \text{si } 0<m\leq 1,\\"
            r"8 & \text{si } 1<m\leq 3,\\"
            r"12 & \text{si } 3<m\leq 5."
            r"\end{cases}",
            font_size=44,
        ).move_to(DOWN * 0.15)

        with self.narration(
            f"On regroupe ensuite ces trois règles sous un seul nom, {tts.char('C')}. "
            "Voilà une fonction définie par morceaux.",
        ):
            self.play(FadeOut(VGroup(condition_focus, reminder)), run_time=0.5)
            self.play(ReplaceLabel(lines, piecewise), run_time=1.7)
            self.wait(1.8)

        single_name = Text("Un seul nom : C", font_size=29, color=ACCENT).next_to(piecewise, DOWN, buff=0.48)
        with self.narration(
            f"Le nom {tts.char('C')} apparaît une seule fois, parce qu'il s'agit bien d'une seule fonction.",
        ):
            self.play(Write(single_name), run_time=1.1)
            self.wait(1.5)

        self.play(FadeOut(VGroup(subtitle, piecewise, single_name)), run_time=0.9)

    # ------------------------------------------------------------------
    # Act 3 — One input selects one interval, then one rule
    # ------------------------------------------------------------------
    def acte_3_choisir_une_regle(self) -> None:
        subtitle = capsule_heading("Calculer C(2,4)", y=3.1)

        number_line = NumberLine(
            x_range=[0, 5, 1],
            length=9.0,
            include_numbers=True,
            font_size=25,
            color=BLACK,
        ).set_color(BLACK).shift(UP * 0.55)
        marker = Dot(number_line.n2p(2.4), radius=0.10, color=ACCENT)
        marker_label = MathTex("2{,}4", font_size=31, color=ACCENT).next_to(marker, UP, buff=0.16)

        with self.narration(
            f"Pour calculer {tts.char('C')} de deux virgule quatre, on commence par placer l'entrée.",
        ):
            self.play(Write(subtitle), run_time=0.9)
            self.play(Create(number_line), FadeIn(marker), Write(marker_label), run_time=1.4)
            self.wait(1.4)

        interval = MathTex(r"1<2{,}4\leq 3", font_size=43, color=ACCENT).shift(DOWN * 0.75)
        arrow_1 = Arrow(marker.get_bottom(), interval.get_top(), buff=0.18, color=ACCENT, stroke_width=3)

        with self.narration(
            "Deux virgule quatre se trouve entre un et trois. Nous avons donc identifié le bon intervalle.",
        ):
            self.play(Create(arrow_1), Write(interval), run_time=1.4)
            self.wait(1.5)

        rule = MathTex("C(m)=8", font_size=45).next_to(interval, DOWN, buff=0.45)
        result = MathTex(r"C(2{,}4)=8\,\$", font_size=48, color=ACCENT).move_to(rule)
        # Le cadre s'efface pendant l'apparition du prix, plus large que la règle.
        rule_box = SurroundingRectangle(VGroup(rule, result), color=ACCENT, stroke_width=2.8, buff=0.18)

        with self.narration(
            f"Cet intervalle sélectionne une seule règle. {tts.char('C')} de {tts.char('m')} vaut huit.",
        ):
            self.play(Write(rule), Create(rule_box), run_time=1.3)
            self.wait(1.5)

        with self.narration(
            "Il ne reste rien à essayer dans les deux autres formules. Le résultat est huit dollars.",
        ):
            self.play(FadeOut(rule_box), ReplaceLabel(rule, result), run_time=1.3)
            self.wait(1.7)

        method = VGroup(
            Text("entrée", font_size=27),
            MathTex(r"\longrightarrow", font_size=35, color=ACCENT),
            Text("intervalle", font_size=27),
            MathTex(r"\longrightarrow", font_size=35, color=ACCENT),
            Text("règle", font_size=27),
            MathTex(r"\longrightarrow", font_size=35, color=ACCENT),
            Text("valeur", font_size=27),
        ).arrange(RIGHT, buff=0.14).to_edge(DOWN, buff=0.28)

        with self.narration(
            "Le raisonnement est toujours le même : l'entrée choisit l'intervalle, puis l'intervalle choisit la règle.",
        ):
            self.play(Write(method), run_time=1.8)
            self.wait(1.7)

        self.play(FadeOut(VGroup(subtitle, number_line, marker, marker_label, arrow_1, interval, result, method)), run_time=1.0)

    # ------------------------------------------------------------------
    # Act 4 — Build the graph using the same example, one piece at a time
    # ------------------------------------------------------------------
    def acte_4_construire_le_graphe(self) -> None:
        subtitle = capsule_heading("Construire le graphe par morceaux", y=3.1)

        axes = Axes(
            x_range=[0, 5.5, 1],
            y_range=[0, 14, 1],
            x_length=9.0,
            y_length=4.0,
            axis_config={"color": BLACK, "stroke_width": 2.2, "include_ticks": True},
            tips=False,
        ).shift(DOWN * 0.52)
        labels = axes.get_axis_labels(
            MathTex(r"m\ (\mathrm{kg})", font_size=29),
            MathTex(r"C(m)\ (\$)", font_size=29),
        )
        for boundary in (0, 1, 3, 5):
            labels.add(MathTex(str(boundary), font_size=27).next_to(
                axes.c2p(boundary, 0), DOWN, buff=0.17))
        for price in (5, 8, 12):
            labels.add(MathTex(str(price), font_size=27).next_to(
                axes.c2p(0, price), LEFT, buff=0.23))

        segment_1 = Line(axes.c2p(0, 5), axes.c2p(1, 5), color=ACCENT, stroke_width=4)
        segment_2 = Line(axes.c2p(1, 8), axes.c2p(3, 8), color=ACCENT, stroke_width=4)
        segment_3 = Line(axes.c2p(3, 12), axes.c2p(5, 12), color=ACCENT, stroke_width=4)

        points_1 = VGroup(self.open_point(axes.c2p(0, 5)), self.closed_point(axes.c2p(1, 5)))
        points_2 = VGroup(self.open_point(axes.c2p(1, 8)), self.closed_point(axes.c2p(3, 8)))
        points_3 = VGroup(self.open_point(axes.c2p(3, 12)), self.closed_point(axes.c2p(5, 12)))

        active_rule = self.rule_line("C(m)=5", r"0<m\leq 1", font_size=34)
        active_rule.next_to(subtitle, DOWN, buff=0.28).set_x(0)

        with self.narration(
            "Pour tracer le graphe, nous reprenons les règles une par une. Commençons avec le tarif de cinq dollars.",
        ):
            self.play(Write(subtitle), run_time=0.9)
            self.play(Create(axes), FadeIn(labels), run_time=1.3)
            self.play(Write(active_rule), run_time=1.0)
            self.play(Create(segment_1), FadeIn(points_1), run_time=1.8)
            self.wait(1.5)

        next_rule = self.rule_line("C(m)=8", r"1<m\leq 3", font_size=34).move_to(active_rule)
        with self.narration(
            "Puis nous remplaçons seulement la règle active. Entre un et trois kilogrammes, le graphe est à la hauteur huit.",
        ):
            self.play(ReplaceLabel(active_rule, next_rule), run_time=1.0)
            active_rule = next_rule
            self.play(Create(segment_2), FadeIn(points_2), run_time=1.9)
            self.wait(1.5)

        last_rule = self.rule_line("C(m)=12", r"3<m\leq 5", font_size=34).move_to(active_rule)
        with self.narration(
            "Enfin, le dernier intervalle donne un segment horizontal à la hauteur douze.",
        ):
            self.play(ReplaceLabel(active_rule, last_rule), run_time=1.0)
            active_rule = last_rule
            self.play(Create(segment_3), FadeIn(points_3), run_time=1.9)
            self.wait(1.5)

        graph = VGroup(segment_1, segment_2, segment_3, points_1, points_2, points_3)
        # Keep the endpoints fixed on the axes. Each guide stops at the included price.
        guides = VGroup(*(
            DashedLine(axes.c2p(mass, 0), axes.c2p(mass, price), buff=0.12,
                       dash_length=0.08, color=BLACK, stroke_width=1.7)
            for mass, price in ((1, 5), (3, 8), (5, 12))
        ))
        conclusion = Text("Le point plein inclut la borne. Le cercle vide l’exclut.", font_size=29, color=ACCENT)
        conclusion.to_edge(DOWN, buff=0.37)

        with self.narration(
            "Les trois segments forment le graphe d'une seule fonction. Un point plein inclut la borne. "
            "Un cercle vide indique qu’elle est exclue.",
        ):
            self.play(FadeOut(active_rule), Write(conclusion), run_time=1.1)
            self.play(Create(guides), run_time=1.8)
            self.wait(1.7)

        self.play(FadeOut(VGroup(subtitle, axes, labels, graph, guides, conclusion)), run_time=1.0)

    # ------------------------------------------------------------------
    # Act 5 — Explain one boundary without adding continuity terminology
    # ------------------------------------------------------------------
    def acte_5_lire_une_frontiere(self) -> None:
        subtitle = capsule_heading("Pour un kilogramme, quel tarif choisir ?", y=3.1)

        conditions = VGroup(
            self.rule_line("C(m)=5", r"0<m\leq 1", font_size=39),
            self.rule_line("C(m)=8", r"1<m\leq 3", font_size=39),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.75).shift(UP * 0.25)

        with self.narration(
            f"À la frontière, pour {tts.char('m')} égal à un, faut-il payer cinq ou huit dollars ?",
        ):
            self.play(Write(subtitle), run_time=0.9)
            self.play(Write(conditions), run_time=1.6)
            self.wait(1.5)

        first_test = MathTex(r"0<1\leq 1", font_size=42, color=ACCENT).next_to(conditions[0], RIGHT, buff=0.65)
        first_box = SurroundingRectangle(conditions[0], color=ACCENT, stroke_width=2.8, buff=0.16)

        with self.narration(
            f"La première condition contient le signe inférieur ou égal. Elle accepte donc {tts.char('m')} égal à un.",
        ):
            self.play(Create(first_box), Write(first_test), run_time=1.3)
            self.wait(1.5)

        second_test = MathTex(r"1<1", font_size=42).next_to(conditions[1], RIGHT, buff=0.65)
        cross = Text("faux", font_size=27, color=ACCENT).next_to(second_test, DOWN, buff=0.15)

        with self.narration(
            f"La deuxième condition exige que {tts.char('m')} soit strictement supérieur à un. Elle refuse donc cette valeur.",
        ):
            self.play(Write(second_test), Write(cross), run_time=1.2)
            self.wait(1.5)

        result = MathTex(r"C(1)=5\,\$", font_size=50, color=ACCENT).to_edge(DOWN, buff=0.42)

        with self.narration(
            f"La valeur appartient donc au premier morceau, et {tts.char('C')} de un vaut cinq dollars.",
        ):
            self.play(Write(result), run_time=1.2)
            self.wait(1.8)

        self.play(FadeOut(VGroup(subtitle, conditions, first_test, first_box, second_test, cross, result)), run_time=1.0)

    def _workbook_example(self):
        x = tts.char("x")
        heading = capsule_heading("Cahier 3.8 A · Où la règle change-t-elle ?")
        axes = Axes(x_range=[-1, 5, 1], y_range=[-1, 5, 1], x_length=5.3, y_length=5.3,
                    axis_config={"color": BLACK, "stroke_width": 1.6, "tip_width": 0.16, "tip_height": 0.16})
        axes.move_to(3.65 * LEFT + 0.57 * DOWN)
        labels = VGroup(MathTex("x", font_size=30).next_to(axes.c2p(5, 0), DOWN, buff=0.1),
                        MathTex("y", font_size=30).next_to(axes.c2p(0, 5), RIGHT, buff=0.1))
        for n in range(1, 5):
            labels.add(MathTex(str(n), font_size=27).next_to(axes.c2p(n, 0), DOWN, buff=0.21))
            side = RIGHT if n == 3 else LEFT
            labels.add(MathTex(str(n), font_size=27).next_to(axes.c2p(0, n), side, buff=0.24))
        vertex = axes.c2p(2, 1)
        left, right = (Arrow(vertex, axes.c2p(end, 4), buff=0, color=BLACK, stroke_width=4)
                       for end in (-1, 5))
        points = VGroup(*(Dot(axes.c2p(n, abs(n - 2) + 1), radius=0.08, color=BLACK)
                          for n in range(5)))
        table = MathTex(r"\begin{array}{c|ccccc}x&0&1&2&3&4\\\hline f(x)&3&2&1&2&3\end{array}", font_size=37)
        question = MathTex(r"f(x)=|x-2|+1", font_size=43)
        negative = MathTex(r"x<2:\quad -(x-2)+1=3-x", font_size=37)
        positive = MathTex(r"x\ge2:\quad (x-2)+1=x-1", font_size=37)
        check = MathTex(r"3-2=2-1=1\quad\text{sommet }(2,1)", font_size=35)
        work = VGroup(question, negative, positive, table, check).arrange(DOWN, buff=0.49)
        work.move_to(3 * RIGHT + 0.38 * DOWN)
        card = VGroup(heading, axes, labels, left, right, points, work)
        assert_card_fits(card)

        self.play(FadeIn(heading), FadeIn(question), FadeIn(axes), FadeIn(labels))
        with self._card_narration(f"Pour quelles valeurs de {x} la quantité entre les barres est-elle négative ? "
                                  "Cherchez d’abord où elle s’annule."):
            self.wait(9)
        self.play(FadeIn(negative), Create(left))
        with self._card_narration(f"À gauche de deux, {x} moins deux est négatif. Sa valeur absolue est donc son opposé. "
                                  f"En ajoutant un, on obtient trois moins {x}. La droite descend."):
            self.wait(5)
        self.play(FadeIn(positive), Create(right))
        with self._card_narration(f"À partir de deux, {x} moins deux est positif ou nul. On le garde tel quel "
                                  f"et on ajoute un. On obtient {x} moins un. La droite monte."):
            self.wait(5)
        self.play(FadeIn(table), FadeIn(points))
        with self._card_narration("Vérifions cinq valeurs. Un et trois sont à la même distance de deux. "
                                  "Ils donnent la même hauteur, deux. Zéro et quatre donnent tous les deux trois."):
            self.wait(5)
        self.play(FadeIn(check), Indicate(points[2], color=BLACK, scale_factor=1.7))
        with self._card_narration("À la frontière, la deuxième règle donne un. La première formule donnerait "
                                  "aussi un. Les deux branches se rejoignent donc au sommet de coordonnées deux et un."):
            self.wait(5)
        self.play(FadeOut(card), run_time=0.5)

    # ------------------------------------------------------------------
    # Act 6 — A sparse final frame that answers the opening question
    # ------------------------------------------------------------------
    def acte_6_synthese(self):
        self._close_lesson()
