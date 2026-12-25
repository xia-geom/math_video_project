import os
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
from manim import (
    BLACK,
    DL,
    DOWN,
    DR,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    UR,
    WHITE,
    Arrow,
    Axes,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    GrowFromCenter,
    Line,
    MathTex,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Tex,
    Text,
    ValueTracker,
    VGroup,
    Write,
    always_redraw,
    config,
    smooth,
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

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import tools.tts as tts
from tools.teaching_chapters import (
    PracticeSolution,
    capsule_heading,
    play_chapter_outline,
    play_formula_steps,
    play_lesson_closing,
    play_lesson_opening,
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


LESSON_TITLE = 'Exponentielles et logarithmes'
LESSON_OBJECTIVE = 'Inverser une exponentielle et utiliser\nles propriétés du logarithme.'
CHAPTERS = ('Exponentielle et question inverse', 'Lire la fonction logarithme', 'Utiliser les propriétés', 'Revenir au problème')


class Logarithme(VoiceoverScene if VoiceoverScene is not None else Scene):
    """
    Scenes:
      1  – Accroche : croissance bactérienne & question N(t) = N₀ · 2^t
      2  – Tableau de valeurs et correspondance inverse
      3  – Injectivité et réflexion exponentielle/logarithme
      4  – Propriété du produit  log_a(bc) = log_a(b) + log_a(c)
      5  – Changement de base    log_b(c) = log_a(c) / log_a(b)
      6  – Synthèse + réponse à la question initiale
    """
    capsule_protocol = True


    # ------------------------------------------------------------------
    # Infrastructure (mirrors logarithme_scene.py conventions)
    # ------------------------------------------------------------------
    def _setup_pacing(self):
        try:
            self.pace_factor = max(float(os.getenv("PACE_FACTOR", "1.2")), 0.1)
        except ValueError:
            self.pace_factor = 1.2

    def _paced_time(self, seconds: float) -> float:
        return seconds * self.pace_factor

    def play_paced(self, *args, run_time: float | None = None, **kwargs):
        if run_time is not None:
            kwargs["run_time"] = self._paced_time(run_time)
        self.play(*args, **kwargs)

    def wait_paced(self, seconds: float):
        self.wait(self._paced_time(seconds))

    def _setup_voiceover(self) -> None:
        self._voiceover_enabled = False
        if load_dotenv is not None:
            load_dotenv()
        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
            return
        if VoiceoverScene is None or AzureService is None:
            raise RuntimeError(
                "Narration requires manim-voiceover and the shared Azure adapter; "
                "use MANIM_DISABLE_VOICEOVER=1 only for an explicit silent preview."
            )
        tts.configure_azure_speech_environment(tts.VOICE_ID, require_credentials=True)
        self.set_speech_service(AzureService(voice=tts.VOICE_ID))
        self._voiceover_enabled = True

    @contextmanager
    def narrated(self, text: str):
        if self._voiceover_enabled:
            with self.voiceover(text=tts.ssml(text), subcaption=tts.strip_ssml(text)) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    def _chapter_narration(self, spoken):
        return self.narrated(spoken)

    def _finish_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            ('Le logarithme retrouve un exposant.', 'Pour deux facteurs positifs, les logarithmes s’additionnent.', 'Changer de base permet de calculer.'),
            '5^x=17',
            'Entre quels entiers consécutifs se trouve x ?\nDonnez sa valeur exacte, puis son arrondi au millième.',
            recap_spoken=(
                'En résumé, le logarithme retrouve l’exposant d’une puissance. Pour deux nombres positifs, le '
                'logarithme de leur produit est la somme de leurs logarithmes. La formule de changement de '
                'base facilite le calcul.'
            ),
            practice_spoken=(
                'Cinq puissance x vaut dix-sept. Entre quels entiers consécutifs se trouve x ? '
                'Donnez sa valeur exacte, puis son arrondi au millième.'
            ),
            solution=PracticeSolution(
                formula=r'5^1<17<5^2\quad\Longrightarrow\quad 1<x<2'
                        r'\qquad x=\log_5 17=\frac{\ln 17}{\ln 5}\approx 1{,}760',
                insight='Les puissances de cinq augmentent avec l’exposant.',
                spoken=(
                    'Dix-sept est compris entre cinq et vingt-cinq. Comme les puissances de cinq '
                    'augmentent, x est compris entre un et deux. Le logarithme en base cinq de '
                    'dix-sept vaut le logarithme naturel de dix-sept divisé par celui de cinq. '
                    'Au millième, on obtient un virgule sept six zéro.'
                ),
            ),
            narration=self._chapter_narration,
        )

    def construct(self):
        self.camera.background_color = WHITE
        self._setup_pacing()
        self._setup_voiceover()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons partir d’une exponentielle pour retrouver un exposant, lire le graphe du logarithme, utiliser ses propriétés, puis résoudre le problème de départ.',
                             narration=self._chapter_narration)

        self._scene1_accroche()
        self._scene2_tableau_inverse()
        play_chapter_outline(self, CHAPTERS, 1,
                             'Lire la fonction logarithme. Relions l’exponentielle à sa fonction inverse.',
                             narration=self._chapter_narration)

        self._scene2_injectivite()
        self._scene3_graphique_inverse()
        play_chapter_outline(self, CHAPTERS, 2,
                             'Utiliser les propriétés. Établissons les règles de calcul et le changement de base.',
                             narration=self._chapter_narration)

        self._scene3_produit()
        self._scene4_changement_base()
        play_chapter_outline(self, CHAPTERS, 3,
                             'Revenir au problème. Distinguons le modèle continu et les générations entières.',
                             narration=self._chapter_narration)

        self._scene5_synthese()

    # ------------------------------------------------------------------
    # SCÈNE 1 — Accroche : bactéries (arbre binaire)
    # ------------------------------------------------------------------
    def _scene1_accroche(self):
        title = capsule_heading("Croissance bactérienne", font_size=40, y=3.12)
        BACT_COLOR = BLACK
        ARROW_COLOR = BLACK

        # --- Tree node positions (left → right by generation) ---
        x0, x1, x2 = -5.0, -1.8, 1.4
        pos_g0 = [np.array([x0,  0.0, 0])]
        pos_g1 = [np.array([x1,  1.2, 0]), np.array([x1, -1.2, 0])]
        pos_g2 = [
            np.array([x2,  2.1, 0]),
            np.array([x2,  0.65, 0]),
            np.array([x2, -0.65, 0]),
            np.array([x2, -2.1, 0]),
        ]
        dot_r = 0.16

        def mk_dot(pos):
            return Dot(pos, radius=dot_r, color=BACT_COLOR)

        def mk_arrow(src, dst):
            return Arrow(
                src, dst, buff=dot_r + 0.05,
                color=ARROW_COLOR,
                stroke_width=2.5,
                max_tip_length_to_length_ratio=0.18,
            )

        d0 = mk_dot(pos_g0[0])
        d1 = [mk_dot(p) for p in pos_g1]
        d2 = [mk_dot(p) for p in pos_g2]

        arrows_01 = [mk_arrow(pos_g0[0], p) for p in pos_g1]
        arrows_12 = [mk_arrow(pos_g1[i // 2], pos_g2[i]) for i in range(4)]

        # Generation + population labels under each column
        def gen_label(t_val, n_val, x_pos):
            return VGroup(
                Text(f"t = {t_val}", font_size=22, color=BLACK),
                MathTex(f"N = {n_val}", font_size=22, color=BACT_COLOR),
            ).arrange(DOWN, buff=0.06).move_to(np.array([x_pos, -2.9, 0]))

        lbl_g0 = gen_label(0, 1,  x0)
        lbl_g1 = gen_label(1, 2,  x1)
        lbl_g2 = gen_label(2, 4,  x2)

        formula = MathTex(r"N(t) = 2^t", font_size=44).to_corner(UR, buff=0.7)

        # Legend: meaning of t and N — visible during the first ~9s
        legend = VGroup(
            VGroup(
                MathTex(r"t", font_size=32, color=BLACK),
                Text(": temps écoulé (heures)", font_size=24, color=BLACK),
            ).arrange(RIGHT, buff=0.15),
            VGroup(
                MathTex(r"N", font_size=32, color=BLACK),
                Text(": nombre de bactéries", font_size=24, color=BLACK),
            ).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT).to_corner(UL, buff=0.6).shift(DOWN * 0.8)

        # Analysis shown centred after the tree fades (~10s)
        log_answer = MathTex(r"t = \log_2(N)", font_size=52, color=BLACK).move_to(UP * 0.6)
        log_meaning = Text(
            "Le logarithme répond :\nà quel exposant faut-il élever 2 pour obtenir N ?",
            font_size=28, color=BLACK,
        ).next_to(log_answer, DOWN, buff=0.4)

        with self.narrated(
            "Imaginez une bactérie qui se divise en deux à chaque génération, toutes les heures. "
            "Au départ, une seule bactérie, puis deux, puis quatre. "
            "Aux heures entières, t désigne le temps écoulé et N le nombre de bactéries."
        ) as _:
            self.play_paced(FadeIn(title, shift=0.2 * DOWN), run_time=0.8)
            self.play_paced(FadeIn(legend), run_time=0.6)
            # Generation 0
            self.play_paced(GrowFromCenter(d0), run_time=0.6)
            self.play_paced(FadeIn(lbl_g0), run_time=0.4)
            self.wait_paced(0.3)
            # Generation 1: arrows then dots
            self.play_paced(*[GrowArrow(a) for a in arrows_01], run_time=0.8)
            self.play_paced(*[GrowFromCenter(d) for d in d1], run_time=0.6)
            self.play_paced(FadeIn(lbl_g1), run_time=0.4)
            self.wait_paced(0.3)
            # Generation 2: arrows then dots
            self.play_paced(*[GrowArrow(a) for a in arrows_12], run_time=0.8)
            self.play_paced(*[GrowFromCenter(d) for d in d2], run_time=0.6)
            self.play_paced(FadeIn(lbl_g2), run_time=0.4)
            self.wait_paced(0.5)

        with self.narrated(
            "Aux heures entières, le nombre de bactéries est deux à la puissance du nombre "
            "d’heures. Mais quel sens donner à cette formule après une demi-heure ?"
        ) as _:
            self.play_paced(Write(formula), run_time=0.9)
            self.wait_paced(0.8)

        tree_objects = VGroup(
            title, legend, d0, *d1, *d2,
            *arrows_01, *arrows_12,
            lbl_g0, lbl_g1, lbl_g2,
            formula,
        )
        self.play_paced(FadeOut(tree_objects), run_time=0.8)
        self._real_exponents()
        with self.narrated(
            f"Posons la question inverse. Pour atteindre une valeur {tts.char('N')} strictement "
            f"positive dans le modèle, à quel exposant faut-il élever deux ? Cet exposant "
            f"est le logarithme en base deux de {tts.char('N')}."
        ) as _:
            self.play_paced(Write(log_answer), run_time=1.0)
            self.play_paced(FadeIn(log_meaning, shift=0.1 * UP), run_time=0.9)
            self.wait_paced(1.8)

        self.play_paced(FadeOut(VGroup(log_answer, log_meaning)), run_time=1.0)

    def _real_exponents(self):
        # MAT0339 §6.1. Explicitly state the modelling assumption and the admitted extension.
        play_formula_steps(self, "Que vaut le facteur d’une demi-heure ?", (
            (r"1\xrightarrow{\ \times u\ }u\xrightarrow{\ \times u\ }2,\qquad u>0",
             "Supposons que chaque demi-heure multiplie la quantité par le même facteur "
             "positif. Deux demi-heures doivent alors produire un doublement.", 4),
            (r"u^2=2\quad\Longrightarrow\quad u=\sqrt{2}=2^{1/2}",
             "Le carré du facteur vaut deux. On choisit la racine positive. "
             "C’est le sens de deux puissance un demi.", 4),
            (r"N(1/2)=\sqrt 2\approx1{,}414\qquad\text{(modèle continu)}",
             "Cette valeur décrit la croissance dans un modèle continu. Un comptage "
             "de bactéries à cet instant donnerait nécessairement un entier.", 4),
        ), narration=self.narrated)
        play_formula_steps(self, "Des fractions aux exposants réels", (
            (r"b>0,\ p\in\mathbb Z,\ q\in\{1,2,\ldots\}\qquad b^{p/q}=\sqrt[q]{b^p}",
             "Pour une base positive et un exposant fractionnaire, le numérateur donne "
             "la puissance et le dénominateur donne l’indice de la racine positive.", 4),
            (r"8^{2/3}=\sqrt[3]{64}=4,\qquad 8^{-2/3}=\frac14",
             "Huit au carré vaut soixante-quatre. Sa racine cubique vaut quatre. "
             "Changer le signe de l’exposant donne l’inverse, un quart.", 4),
            (r"1{,}4142<\sqrt2<1{,}4143\quad\Rightarrow\quad"
             r"2^{1{,}4142}<2^{\sqrt2}<2^{1{,}4143}",
             "Pour un exposant irrationnel comme racine de deux, approchons-le par des "
             "rationnels. La base deux étant supérieure à un, les puissances gardent le même "
             "ordre. On admet que les approximations convergent vers une valeur unique.", 6),
            (r"b>0,\quad b\ne1,\qquad x\in\mathbb R\longmapsto b^x\in{]}0,+\infty{[}",
             f"On définit ainsi la puissance pour tout exposant réel. On exclut la base un "
             f"pour pouvoir retrouver {tts.char('x')}. Avec cette base, tous les exposants "
             "donneraient la même valeur.", 5),
        ), narration=self.narrated)

    # ------------------------------------------------------------------
    # SCENE 2 - A table makes the inverse correspondence explicit
    # ------------------------------------------------------------------
    def _scene2_tableau_inverse(self):
        title = capsule_heading("Le logarithme inverse la correspondance", font_size=35, y=3.12)

        left_header = VGroup(
            MathTex("t", color=BLACK),
            MathTex(r"2^t"),
        ).arrange(RIGHT, buff=0.75)
        right_header = VGroup(
            MathTex("N"),
            MathTex(r"\log_2(N)", color=BLACK),
        ).arrange(RIGHT, buff=0.55)

        values = [(0, 1), (1, 2), (2, 4), (3, 8), (4, 16)]
        left_rows = VGroup(
            *[
                VGroup(MathTex(str(t), color=BLACK), MathTex(str(population))).arrange(
                    RIGHT, buff=0.85
                )
                for t, population in values
            ]
        ).arrange(DOWN, buff=0.27)
        right_rows = VGroup(
            *[
                VGroup(MathTex(str(population)), MathTex(str(t), color=BLACK)).arrange(
                    RIGHT, buff=0.72
                )
                for t, population in values
            ]
        ).arrange(DOWN, buff=0.27)

        left_table = VGroup(left_header, left_rows).arrange(DOWN, buff=0.38)
        right_table = VGroup(right_header, right_rows).arrange(DOWN, buff=0.38)
        left_table.move_to(LEFT * 3.0 + DOWN * 0.25)
        right_table.move_to(RIGHT * 3.0 + DOWN * 0.25)
        divider = Line(UP * 2.25, DOWN * 2.35, color=BLACK, stroke_width=2)

        answer_box_left = SurroundingRectangle(
            left_rows[-1], color=BLACK, buff=0.12, stroke_width=2.5
        )
        answer_box_right = SurroundingRectangle(
            right_rows[-1], color=BLACK, buff=0.12, stroke_width=2.5
        )
        answer = MathTex(r"\log_2(16)=4", font_size=48, color=BLACK)
        answer.to_edge(DOWN, buff=0.55)

        with self.narrated(
            "Un tableau montre la même correspondance dans les deux sens. "
            "À gauche, on choisit un temps t et deux puissance t donne la population. "
            "À droite, on connaît la population N et le logarithme en base deux redonne le temps."
        ) as _:
            self.play_paced(FadeIn(title, shift=DOWN * 0.1), run_time=0.8)
            self.play_paced(
                FadeIn(left_header),
                FadeIn(right_header),
                Create(divider),
                run_time=0.9,
            )
            for left_row, right_row in zip(left_rows, right_rows):
                self.play_paced(FadeIn(left_row), FadeIn(right_row), run_time=0.42)
            self.wait_paced(0.5)

        with self.narrated(
            "Par exemple, deux puissance quatre vaut seize. "
            "La correspondance inverse est donc logarithme en base deux de seize égale quatre."
        ) as _:
            self.play_paced(Create(answer_box_left), Create(answer_box_right), run_time=0.7)
            self.play_paced(Write(answer), run_time=0.8)
            self.wait_paced(1.0)

        self.play_paced(
            FadeOut(
                VGroup(
                    title,
                    left_table,
                    right_table,
                    divider,
                    answer_box_left,
                    answer_box_right,
                    answer,
                )
            ),
            run_time=0.9,
        )

    # ------------------------------------------------------------------
    # SCÈNE 2 — Injectivité de f(x) = 2^x
    # ------------------------------------------------------------------
    def _scene2_injectivite(self):
        title = capsule_heading("Injectivité de la fonction exponentielle", font_size=34, y=3.12)

        axes = Axes(
            x_range=[-1.25, 4.2, 1],
            y_range=[-0.5, 9.5, 2],
            x_length=6.0,
            y_length=5.2,
            tips=False,
            axis_config={"color": BLACK, "stroke_width": 2},
        ).shift(DOWN * 0.5 + LEFT * 1.0)
        ax_labels = axes.get_axis_labels(
            MathTex("x", font_size=30), MathTex("y", font_size=30)
        )

        curve = axes.plot(lambda x: 2**x, x_range=[-1.2, 3.17], color=BLACK, stroke_width=4)
        curve_label = MathTex(r"f(x) = 2^x", font_size=30, color=BLACK).next_to(
            axes.c2p(3.17, 8.0), RIGHT, buff=0.2
        )

        low_point = MathTex(r"\left(-1,\frac12\right)", font_size=34).next_to(
            axes.c2p(-1, 0.5), UL, buff=0.26
        )
        high_point = MathTex(r"(3,8)", font_size=34).next_to(axes.c2p(3, 8), UL, buff=0.26)
        principle_box = RoundedRectangle(
            width=6.8, height=1.3, corner_radius=0.15, color=BLACK, stroke_width=2.5
        ).to_corner(DR, buff=0.5).shift(UP * 1.25)
        principle_tex = MathTex(
            r"\text{Injective : } f(x) = f(y) \;\Rightarrow\; x = y",
            font_size=28,
            color=BLACK,
        ).move_to(principle_box)

        note = Text(
            "Une même puissance de 2 détermine un seul exposant.",
            font_size=26,
            color=BLACK,
        ).to_edge(DOWN, buff=0.4)

        with self.narrated(
            "Deux exposants différents peuvent-ils donner le même résultat ? "
            "Traçons la courbe de deux puissance x."
        ) as _:
            self.play_paced(FadeIn(title, shift=0.1 * DOWN), run_time=0.8)
            self.play_paced(Create(axes), Write(ax_labels), run_time=1.2)
            self.play_paced(Create(curve), run_time=1.8)
            self.play_paced(Write(curve_label), run_time=0.6)

        with self.narrated(
            "À la hauteur un demi, la droite horizontale coupe la courbe en un seul point, "
            "d’abscisse moins un. <bookmark mark='raise_line'/>"
            "Faisons monter la droite jusqu’à huit. L’abscisse est maintenant trois, car deux au cube vaut huit. "
            "<bookmark mark='injectivity'/>La fonction est strictement croissante, donc injective. "
            f"Si f de x égale f de {tts.char('y')}, alors x égale {tts.char('y')}."
        ) as _:
            # Sweep the horizontal line from y=0.5 to y=8
            y_tracker = ValueTracker(0.5)
            h_line_dynamic = always_redraw(
                lambda: axes.plot(
                    lambda x: y_tracker.get_value(),
                    x_range=[-1.2, 3.17],
                    color=BLACK,
                    stroke_width=2.5,
                )
            )
            # Intersection dot
            def get_intersect_dot():
                y_val = y_tracker.get_value()
                if y_val <= 0:
                    return VGroup()
                x_val = np.log2(y_val)
                if x_val < -1.2 or x_val > 3.17:
                    return VGroup()
                return Dot(axes.c2p(x_val, y_val), color=BLACK, radius=0.10)

            intersect_dot = always_redraw(get_intersect_dot)

            self.add(h_line_dynamic, intersect_dot, low_point)
            if self._voiceover_enabled:
                self.wait_until_bookmark("raise_line")
            else:
                self.wait_paced(1.6)
            self.play_paced(FadeOut(low_point), run_time=0.4)
            self.play_paced(y_tracker.animate.set_value(8.0), run_time=3.0, rate_func=smooth)
            self.play_paced(FadeIn(high_point), run_time=0.4)
            if self._voiceover_enabled:
                self.wait_until_bookmark("injectivity")
            else:
                self.wait_paced(1.5)
            self.remove(h_line_dynamic, intersect_dot, high_point)

            self.play_paced(
                FadeIn(principle_box), Write(principle_tex), run_time=1.2
            )
            self.wait_paced(0.5)

        with self.narrated(
            "La fonction atteint toutes les valeurs strictement positives. "
            "L’injectivité garantit que chacune correspond à un seul exposant."
        ) as _:
            self.play_paced(FadeIn(note), run_time=0.8)
            self.wait_paced(1.5)

        self.play_paced(
            FadeOut(VGroup(title, axes, ax_labels, curve, curve_label,
                           principle_box, principle_tex, note)),
            run_time=1.0,
        )

    # ------------------------------------------------------------------
    # SCENE 3 - The inverse relationship on a proportional graph
    # ------------------------------------------------------------------
    def _scene3_graphique_inverse(self):
        title = capsule_heading("Exponentielle et logarithme, fonctions réciproques", font_size=32, y=3.12)
        axes = Axes(
            x_range=[0, 5.2, 1],
            y_range=[0, 5.2, 1],
            x_length=5.8,
            y_length=5.8,
            tips=False,
            axis_config={"color": BLACK, "stroke_width": 2},
        ).shift(DOWN * 0.2)
        axis_labels = axes.get_axis_labels(MathTex("x"), MathTex("y"))
        axis_labels[1].next_to(axes.c2p(0, 5), LEFT, buff=0.20)

        diagonal = DashedVMobject(
            axes.plot(lambda x: x, x_range=[0, 5.2], color=BLACK, stroke_width=2),
            num_dashes=28,
            color=BLACK,
        )
        diagonal_label = MathTex("y=x", color=BLACK).scale(0.7)
        diagonal_label.next_to(axes.c2p(4.2, 4.2), RIGHT, buff=0.35)

        exponential = axes.plot(
            lambda x: 2**x,
            x_range=[0, np.log2(5.0)],
            color=BLACK,
            stroke_width=4,
        )
        exponential_label = MathTex(r"y=2^x", color=BLACK).scale(0.75)
        exponential_label.next_to(axes.c2p(2.0, 4.0), RIGHT, buff=0.08)

        logarithm = axes.plot(
            lambda x: np.log2(x),
            x_range=[1.0, 5.0],
            color=BLACK,
            stroke_width=4,
        )
        logarithm_label = MathTex(r"y=\log_2(x)", color=BLACK).scale(0.75)
        logarithm_label.next_to(axes.c2p(3.65, 1.65), RIGHT, buff=0.08)

        reflection_note = Text(
            "Les deux courbes sont des images miroir par rapport à y = x.",
            font_size=23,
            color=BLACK,
        ).to_corner(DL, buff=0.35)

        with self.narrated(
            "L'exponentielle et le logarithme sont des fonctions inverses. "
            "Avec la même échelle sur les deux axes, on voit la courbe de deux puissance x."
        ) as _:
            self.play_paced(FadeIn(title, shift=DOWN * 0.1), run_time=0.8)
            self.play_paced(Create(axes), Write(axis_labels), run_time=1.1)
            self.play_paced(Create(exponential), Write(exponential_label), run_time=1.5)

        with self.narrated(
            f"La droite {tts.char('y')} égale x sert de miroir. "
            "La courbe du logarithme en base deux est le reflet de la courbe exponentielle."
        ) as _:
            self.play_paced(Create(diagonal), Write(diagonal_label), run_time=1.0)
            self.play_paced(Create(logarithm), Write(logarithm_label), run_time=1.5)
            self.play_paced(FadeIn(reflection_note), run_time=0.7)
            self.wait_paced(1.0)

        self.play_paced(
            FadeOut(
                VGroup(
                    title,
                    axes,
                    axis_labels,
                    diagonal,
                    diagonal_label,
                    exponential,
                    exponential_label,
                    logarithm,
                    logarithm_label,
                    reflection_note,
                )
            ),
            run_time=0.9,
        )

    # ------------------------------------------------------------------
    # SCÈNE 3 — Propriété du produit
    # ------------------------------------------------------------------
    def _scene3_produit(self):
        title = capsule_heading("Propriété du produit", font_size=36, y=3.12)

        prop = MathTex(
            r"\log_a(bc) = \log_a(b) + \log_a(c)",
            font_size=48,
        ).next_to(title, DOWN, buff=0.5).set_x(0)

        box = SurroundingRectangle(prop, color=BLACK, buff=0.18, stroke_width=2.5)
        hypotheses = MathTex(r"a>0,\ a\ne1,\ b>0,\ c>0", font_size=28)
        hypotheses.next_to(prop, DOWN, buff=0.25)

        # Proof steps
        steps = [
            MathTex(r"\text{Posons } u = \log_a(b) \;\Rightarrow\; a^u = b", font_size=36),
            MathTex(r"\text{Posons } v = \log_a(c) \;\Rightarrow\; a^v = c", font_size=36),
            MathTex(r"bc = a^u \cdot a^v = a^{u+v}", font_size=36),
            MathTex(
                r"\text{Par injectivité :}\quad \log_a(bc) = u + v",
                font_size=36,
                color=BLACK,
            ),
        ]
        proof_group = VGroup(*steps).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        proof_group.next_to(hypotheses, DOWN, buff=0.35)

        narration_steps = [
            f"Posons u égal logarithme en base {tts.char('a')} de b. Par définition, {tts.char('a')} puissance u égale b.",
            f"De même, posons v égal logarithme en base {tts.char('a')} de c. Alors {tts.char('a')} puissance v égale c.",
            f"En multipliant : b fois c égale {tts.char('a')} puissance u fois {tts.char('a')} puissance v, "
            f"ce qui vaut {tts.char('a')} élevé à la somme de u et v.",
            f"Par injectivité de l'exponentielle, le logarithme en base {tts.char('a')} du produit b fois c vaut u plus v.",
        ]

        with self.narrated(
            f"Pour une base {tts.char('a')} strictement positive et différente de un, et pour b et c strictement positifs, "
            "le logarithme d'un produit est la somme des logarithmes."
        ) as _:
            self.play_paced(FadeIn(title, shift=0.1 * DOWN), run_time=0.7)
            self.play_paced(Write(prop), run_time=1.2)
            self.play_paced(Create(box), Write(hypotheses), run_time=0.6)
            self.wait_paced(0.5)

        with self.narrated("Voici la preuve, étape par étape.") as _:
            self.wait_paced(0.3)

        for step, narr in zip(steps, narration_steps):
            with self.narrated(narr) as _:
                self.play_paced(FadeIn(step, shift=0.1 * RIGHT), run_time=0.8)
                self.wait_paced(0.4)

        self.wait_paced(0.8)
        self.play_paced(
            FadeOut(VGroup(title, prop, box, hypotheses, proof_group)),
            run_time=0.8,
        )

    # ------------------------------------------------------------------
    # SCÈNE 4 — Changement de base
    # ------------------------------------------------------------------
    def _scene4_changement_base(self):
        title = capsule_heading("Changement de base", font_size=36, y=3.12)

        prop = MathTex(
            r"\log_b(c) = \frac{\log_a(c)}{\log_a(b)}",
            font_size=40,
        ).next_to(title, DOWN, buff=0.5).set_x(0)
        box = SurroundingRectangle(prop, color=BLACK, buff=0.18, stroke_width=2.5)
        hypotheses = MathTex(r"a,b>0,\ a,b\ne1,\ c>0", font_size=28)
        hypotheses.next_to(prop, DOWN, buff=0.25)

        steps = [
            MathTex(r"\text{Posons } v = \log_b(c) \;\Rightarrow\; c = b^v", font_size=36),
            MathTex(r"\log_a(c) = \log_a\!\left(b^v\right) = v \cdot \log_a(b)", font_size=36),
            MathTex(
                r"b\ne 1\ \Rightarrow\ \log_a(b)\ne 0,\qquad v=\frac{\log_a(c)}{\log_a(b)}",
                font_size=34,
                color=BLACK,
            ),
        ]
        proof_group = VGroup(*steps).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        proof_group.next_to(hypotheses, DOWN, buff=0.35)

        application = MathTex(
            r"\log_2(8)=\frac{\log_{10}(8)}{\log_{10}(2)}=3"
            r"\qquad\text{car } 2^3=8",
            font_size=34,
        ).to_edge(DOWN, buff=0.48)

        # Concrete example — clean centered derivation
        example_title = capsule_heading("Quand atteint-on un million ?", font_size=32, y=3.12)

        # Each step as its own MathTex, uniform font size, centred
        ex_step1 = MathTex(
            r"\log_2(1\,000\,000)",
            r"= \frac{\log_{10}(1\,000\,000)}{\log_{10}(2)}",
            font_size=40,
        )
        ex_label1 = Text("changement de base", font_size=22, color=BLACK)

        ex_step2 = MathTex(
            r"= \frac{6}{\log_{10}(2)}",
            font_size=40,
        )
        ex_label2 = Text(
            r"car  log₁₀(10⁶) = 6",
            font_size=22, color=BLACK,
        )

        ex_step3 = MathTex(
            r"\approx \frac{6}{0{,}301}",
            font_size=40,
        )
        ex_label3 = Text("log₁₀(2) ≈ 0,301", font_size=22, color=BLACK)

        ex_step4 = MathTex(
            r"\approx 19{,}93 \text{ heures}",
            font_size=44, color=BLACK,
        )

        # Pair each step with its annotation, centred
        def step_row(step, label):
            return VGroup(step, label).arrange(RIGHT, buff=0.4)

        ex_group = VGroup(
            step_row(ex_step1, ex_label1),
            step_row(ex_step2, ex_label2),
            step_row(ex_step3, ex_label3),
            ex_step4,
        ).arrange(DOWN, buff=0.45)
        ex_group.move_to(ORIGIN + DOWN * 0.2)

        narration_proof = [
            "Appelons v le logarithme en base b de c. Par définition, c est égal à b puissance v.",
            f"Appliquons le logarithme en base {tts.char('a')} aux deux membres. "
            f"La règle des puissances donne v fois le logarithme en base {tts.char('a')} de b.",
            f"Comme b est différent de un, son logarithme en base {tts.char('a')} est non nul. "
            "On peut donc diviser les deux membres par ce logarithme pour isoler v.",
        ]

        with self.narrated(
            "Deuxième propriété fondamentale : le changement de base. "
            f"Les deux bases {tts.char('a')} et b sont strictement positives et différentes de un, et c est strictement positif."
        ) as _:
            self.play_paced(FadeIn(title, shift=0.1 * DOWN), run_time=0.7)
            self.play_paced(Write(prop), run_time=1.2)
            self.play_paced(Create(box), Write(hypotheses), run_time=0.6)
            self.wait_paced(0.5)

        with self.narrated("Preuve en trois étapes.") as _:
            self.wait_paced(0.3)

        for step, narr in zip(steps, narration_proof):
            with self.narrated(narr) as _:
                self.play_paced(FadeIn(step, shift=0.1 * RIGHT), run_time=0.8)
                self.wait_paced(0.3)

        with self.narrated(
            "Vérifions avec huit. Divisons le logarithme décimal de huit par celui de deux. "
            "On retrouve trois, car deux au cube vaut huit."
        ) as _:
            self.play_paced(FadeIn(application), run_time=0.8)
            self.wait_paced(1.2)

        # Transition to concrete example
        self.play_paced(
            FadeOut(VGroup(title, prop, box, hypotheses, proof_group, application)),
            run_time=0.8,
        )

        with self.narrated(
            "Pour calculer le logarithme en base deux d’un million, passons en base dix. "
            "Divisons le logarithme décimal d’un million par celui de deux."
        ) as _:
            self.play_paced(FadeIn(example_title), run_time=0.5)
            self.play_paced(Write(ex_step1), FadeIn(ex_label1), run_time=1.0)
            self.wait_paced(0.5)

        with self.narrated(
            "Au numérateur, un million vaut dix puissance six. Son logarithme décimal vaut donc six."
        ) as _:
            self.play_paced(Write(ex_step2), FadeIn(ex_label2), run_time=1.0)
            self.wait_paced(0.5)

        with self.narrated(
            "Au dénominateur, le logarithme décimal de deux vaut environ zéro virgule trois zéro un."
        ) as _:
            self.play_paced(Write(ex_step3), FadeIn(ex_label3), run_time=0.8)
            self.wait_paced(0.5)

        with self.narrated(
            "Dans le modèle continu, cela donne environ dix-neuf virgule quatre-vingt-treize heures."
        ) as _:
            self.play_paced(Write(ex_step4), run_time=1.0)
            self.wait_paced(1.2)

        self.play_paced(
            FadeOut(VGroup(example_title, ex_group)),
            run_time=0.8,
        )

    # ------------------------------------------------------------------
    # SCÈNE 5 — Synthèse
    # ------------------------------------------------------------------
    def _scene5_synthese(self):
        title = capsule_heading("Revenir à la croissance", font_size=40, y=3.12)
        answer_tex = MathTex(
            r"\begin{gathered}t_{\mathrm{continu}}=\log_2(10^6)\approx19{,}93\ \text{h}\\"
            r"2^{19}<10^6<2^{20}\quad\Longrightarrow\quad t_{\mathrm{entier}}=20\ \text{h}\end{gathered}",
            font_size=36, color=BLACK,
        ).move_to(ORIGIN)
        with self.narrated(
            "Et si l’on compte uniquement les générations entières ? Après dix-neuf heures, "
            "deux puissance dix-neuf reste inférieur à un million. Au doublement suivant, "
            "deux puissance vingt dépasse un million. La première génération qui franchit "
            "ce seuil est donc celle de la vingtième heure."
        ):
            self.play_paced(FadeIn(title), Write(answer_tex), run_time=1.4)
            self.wait_paced(4.0)
        self._finish_lesson()
