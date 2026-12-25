import os
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    WHITE,
    ArcBetweenPoints,
    Arrow,
    Axes,
    BackgroundRectangle,
    Circle,
    Circumscribe,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Indicate,
    MathTex,
    MoveAlongPath,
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

import tools.tts as tts
from tools.teaching_chapters import (
    CAPSULE_GREEN,
    CAPSULE_LEFT_MARGIN,
    PracticeSolution,
    clear_lesson_content,
    play_chapter_outline,
    play_formula_steps,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_numbers import FrenchDecimalNumber
from tools.teaching_transitions import ChangeLabel, ReplaceLabel

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)

F_SSML = tts.char("f")
G_SSML = tts.char("g")
X_SSML = tts.X


SCRIPT = {
    "question": (
        "Comment la sortie d'une fonction peut-elle devenir l'entrée d'une autre ?"
    ),
    "first_graph": (
        f"Commençons avec la fonction {F_SSML}. Pour une entrée {X_SSML}, "
        f"on monte jusqu'à son graphe. La hauteur lue est {F_SSML} de {X_SSML}."
    ),
    "second_graph": (
        f"Ajoutons maintenant la fonction {G_SSML}. Son entrée ne sera pas directement "
        f"la valeur de départ. Ce sera la sortie produite par {F_SSML}."
    ),
    "transfer": (
        f"Partons de trois. La fonction {F_SSML} donne quatre. Regardez maintenant : "
        f"la valeur quatre quitte le premier graphe et devient l'entrée de {G_SSML}."
    ),
    "final_reading": (
        f"À partir de cette nouvelle entrée, on lit {G_SSML} de quatre, qui vaut deux. "
        "Une même valeur vient donc de subir deux transformations successives."
    ),
    "movement": (
        "Trois donne quatre, puis deux. Pendant le déplacement, les valeurs affichées sont "
        "arrondies au dixième. <bookmark mark='to_zero'/>"
        "Passons à zéro. On obtient un, puis un. <bookmark mark='to_boundary'/>"
        "Essayons maintenant moins un. On obtient zéro, puis zéro. <bookmark mark='return_three'/>"
        "Revenons à trois. À chaque étape, la sortie du premier graphe devient l’entrée du second."
    ),
    "notation": (
        f"On note cet enchaînement {G_SSML} composée avec {F_SSML}. "
        f"Dans {G_SSML} de {F_SSML} de {X_SSML}, {F_SSML} agit d'abord, "
        "car elle se trouve à l'intérieur."
    ),
    "substitution": (
        f"La formule raconte exactement le même trajet. {F_SSML} de {X_SSML} vaut "
        f"{X_SSML} plus un. Cette sortie remplace toute l'entrée de {G_SSML}. "
        f"Comme {G_SSML} prend une racine carrée, on obtient la racine carrée de la somme de {X_SSML} et de un."
    ),
    "domain": (
        "Le dessin révèle aussi une limite. Le second graphe ne commence qu'à zéro, "
        "car une racine carrée réelle n'accepte pas une entrée négative. "
        f"Il faut donc que la sortie {F_SSML} de {X_SSML}, c'est-à-dire {X_SSML} plus un, "
        "soit positive ou nulle."
    ),
    "boundary": (
        f"À la frontière, {X_SSML} vaut moins un. {F_SSML} produit zéro, "
        f"qui est encore une entrée permise pour {G_SSML}."
    ),
    "invalid_example": (
        f"Mais si {X_SSML} vaut moins deux, {F_SSML} produit moins un. "
        f"Le point arrive dans une zone où le graphe de {G_SSML} n'existe pas. "
        "La composition n'est donc pas définie pour cette entrée."
    ),
    "closing": (
        "À retenir : composer, c'est faire circuler une valeur. "
        "La sortie de la première fonction devient l'entrée de la deuxième, "
        "et cette nouvelle entrée doit être permise."
    ),
}


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


def proportional_axes(x_range, y_range, unit_size=0.46, **kwargs):
    """Create axes with the same visual unit on both coordinates."""
    x_span = x_range[1] - x_range[0]
    y_span = y_range[1] - y_range[0]
    axes = Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=x_span * unit_size,
        y_length=y_span * unit_size,
        tips=False,
        axis_config={
            "color": BLACK,
            "include_numbers": True,
            "font_size": 20,
            "stroke_width": 2,
        },
        **kwargs,
    ).set_color(BLACK)
    for number in axes.x_axis.numbers:
        number.add_background_rectangle(color=WHITE, opacity=1, buff=0.035)
        number.set_z_index(10)
    for number in axes.y_axis.numbers:
        # Exact glyph bounds preserve the tight neighboring x-tick clearance
        # and the plot bounds used to position the moving value labels.
        number.add_background_rectangle(color=WHITE, opacity=1, buff=0)
        number.set_z_index(10)
    return axes



# Authored lesson navigation; stable catalogue identity: composition_de_fonctions.
LESSON_TITLE = 'Composition de fonctions'
LESSON_OBJECTIVE = 'Faire passer une sortie dans une autre fonction\net vérifier les entrées permises.'
CHAPTERS = ('Lire les deux fonctions', 'Transmettre la valeur intermédiaire', 'Écrire la composée', 'Vérifier le domaine')
CHAPTER_CUES = ('Dans cette capsule, nous allons lire deux fonctions, transmettre le résultat de la première à la seconde, écrire leur composée, puis vérifier son domaine.', 'Faisons passer la sortie de la première dans la seconde.', 'Écrivons maintenant ce trajet sous forme de composée.', 'Vérifions les conditions qui rendent ce trajet possible.')
RECAP = ('On applique d’abord la fonction de droite.', 'Changer l’ordre peut changer le résultat.', 'La valeur intermédiaire doit être permise.')
PRACTICE_TEX = r'f(x)=2x-3,\qquad g(x)=x^2+1'
PRACTICE_TASK = 'Avec l’entrée 2, quel résultat donne chaque ordre ?'

class CompositionFonctionsFR(VoiceoverScene if VoiceoverScene is not None else Scene):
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
    def narrated(self, text):
        ssml_text = tts.ssml(text)
        if self._voiceover_enabled:
            with self.voiceover(
                text=ssml_text,
                subcaption=tts.strip_ssml(ssml_text),
            ) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    def _sync_bookmark(self, mark: str) -> None:
        if self._voiceover_enabled:
            self.wait_until_bookmark(mark)
        else:
            self.wait(1.2)

    def wait_for_narration(self, tracker, animation_time, fallback=0.55):
        if self._voiceover_enabled:
            self.wait(max(tracker.duration - animation_time, 0.2))
        else:
            self.wait(fallback)

    @staticmethod
    def _decimal(value, color, places=1):
        # Keep the backing outside the changing digit list: always_redraw's
        # alignment must never turn a rectangle into a newly appearing minus.
        number = VGroup(FrenchDecimalNumber(
            value,
            num_decimal_places=places,
            include_sign=False,
            color=color,
        ).scale(0.6))
        number.add_background_rectangle(color=WHITE, opacity=1, buff=0.04)
        number.set_z_index(10)
        return number

    @staticmethod
    def _panel(content, color=BLACK, buff=0.18):
        background = SurroundingRectangle(
            content,
            color=color,
            buff=buff,
            stroke_width=2,
            fill_color=WHITE,
            fill_opacity=0.96,
        )
        return VGroup(background, content)

    @staticmethod
    def _value_token(tex, color):
        circle = Circle(radius=0.28, color=color, stroke_width=3)
        circle.set_fill(WHITE, opacity=1)
        value = MathTex(tex, font_size=30, color=color)
        value.move_to(circle)
        return VGroup(circle, value)

    def _card_narration(self, spoken):
        return self.narrated(spoken)

    def _chapter(self, active, *, preserve_content=False):
        play_chapter_outline(self, CHAPTERS, active, CHAPTER_CUES[active],
                             narration=self._card_narration,
                             preserve_content=preserve_content)

    def _close_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE, RECAP, PRACTICE_TEX, PRACTICE_TASK,
            recap_spoken=(
                'En résumé, dans une composition, on commence par la fonction de droite. Sa sortie doit être '
                'une entrée permise pour la suivante. Inverser cet ordre peut changer le résultat ou rendre '
                'le calcul impossible.'
            ),
            practice_spoken=(
                'Gardons les deux fonctions et prenons deux comme entrée. Calculez f de g de deux, '
                'puis g de f de deux. Les résultats sont-ils égaux ?'
            ),
            solution=PracticeSolution(
                formula=r'f(g(2))=f(5)=7\qquad g(f(2))=g(1)=2',
                insight='La première étape donne cinq ou un selon l’ordre choisi.',
                spoken=(
                    'En commençant par g, on obtient cinq, puis sept. En commençant par f, on '
                    'obtient un, puis deux. Les résultats diffèrent, donc l’ordre des fonctions '
                    'compte.'
                ),
            ),
            narration=self._card_narration,
        )

    def construct(self):
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._card_narration)
        self._chapter(0)

        accent = BLACK
        warning = BLACK

        def f(x):
            return x + 1

        def g(t):
            return np.sqrt(t)

        # ------------------------------------------------------------------
        # Act 1 — Central question, then one graph at a time.
        # ------------------------------------------------------------------
        title = Text(
            "Comment une sortie devient-elle une entrée ?",
            font_size=38, weight="BOLD",
        )
        title.set_color(CAPSULE_GREEN).to_edge(LEFT, buff=CAPSULE_LEFT_MARGIN)
        title.to_edge(UP, buff=0.38)

        with self.narrated(SCRIPT["question"]) as tracker:
            self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.9)
            self.wait_for_narration(tracker, 0.9, fallback=1.0)

        common_x_range = [-3, 5, 1]
        common_y_range = [-2, 5, 1]
        unit_size = 0.46

        axes_f = proportional_axes(
            common_x_range,
            common_y_range,
            unit_size=unit_size,
        )
        axes_g = proportional_axes(
            common_x_range,
            common_y_range,
            unit_size=unit_size,
        )
        # Reserve a clear value band between the plots and the formula cards.
        axes_f.shift(LEFT * 3.55 + DOWN * 0.32)
        axes_g.shift(RIGHT * 3.55 + DOWN * 0.32)

        axes_f_labels = axes_f.get_axis_labels(
            MathTex("x", font_size=25),
            MathTex("f(x)", font_size=25),
        )
        axes_g_labels = axes_g.get_axis_labels(
            MathTex("t", font_size=25),
            MathTex("g(t)", font_size=25),
        )
        for label in (axes_f_labels[0], axes_g_labels[0]):
            label.add_background_rectangle(color=WHITE, opacity=1, buff=0.04)
            label.set_z_index(10)

        f_graph = axes_f.plot(f, x_range=[-3, 4], color=BLACK, stroke_width=4)
        g_graph = axes_g.plot(g, x_range=[0, 5, 0.05], color=BLACK, stroke_width=4)

        f_label = MathTex(r"f(x)=x+1", font_size=29, color=accent)
        g_label = MathTex(r"g(t)=\sqrt{t}", font_size=29, color=accent)
        f_label.next_to(axes_f_labels[1], UP, buff=0.20).set_x(axes_f.get_x())
        g_label.next_to(axes_g_labels[1], UP, buff=0.20).set_x(axes_g.get_x())

        x_tracker = ValueTracker(3.0)

        def x_value():
            return x_tracker.get_value()

        def f_value():
            return f(x_value())

        def g_value():
            return g(f_value())

        left_input_dot = always_redraw(
            lambda: Dot(axes_f.c2p(x_value(), 0), color=accent, radius=0.06)
        )
        left_graph_dot = always_redraw(
            lambda: Dot(
                axes_f.c2p(x_value(), f_value()),
                color=accent,
                radius=0.072,
            )
        )
        left_vertical = always_redraw(
            lambda: DashedLine(
                axes_f.c2p(x_value(), 0),
                axes_f.c2p(x_value(), f_value()),
                color=BLACK,
                dash_length=0.08,
                stroke_width=2,
            )
        )
        left_horizontal = always_redraw(
            lambda: DashedLine(
                axes_f.c2p(0, f_value()),
                axes_f.c2p(x_value(), f_value()),
                color=BLACK,
                dash_length=0.08,
                stroke_width=2,
            )
        )
        x_number = always_redraw(
            lambda: self._decimal(x_value(), accent)
            .next_to(axes_f, DOWN, buff=0.15)
            .set_x(axes_f.c2p(x_value(), 0)[0])
        )
        fx_number_left = always_redraw(
            lambda: self._decimal(f_value(), accent)
            .next_to(axes_f, LEFT, buff=0.15)
            .set_y(axes_f.c2p(0, f_value())[1])
        )

        with self.narrated(SCRIPT["first_graph"]) as tracker:
            self.play(
                Create(axes_f),
                FadeIn(axes_f_labels),
                FadeIn(f_label),
                run_time=1.2,
            )
            self.play(Create(f_graph), run_time=1.0)
            self.play(FadeIn(left_input_dot), FadeIn(x_number), run_time=0.55)
            self.play(
                Create(left_vertical),
                Create(left_horizontal),
                FadeIn(left_graph_dot),
                FadeIn(fx_number_left),
                run_time=1.35,
            )
            self.wait_for_narration(tracker, 4.1)

        # ------------------------------------------------------------------
        self._chapter(1, preserve_content=True)
        # Act 2 — Add g and physically transport the intermediate value.
        # ------------------------------------------------------------------
        with self.narrated(SCRIPT["second_graph"]) as tracker:
            self.play(
                Create(axes_g),
                FadeIn(axes_g_labels),
                FadeIn(g_label),
                run_time=1.2,
            )
            self.play(Create(g_graph), run_time=1.0)
            self.wait_for_narration(tracker, 2.2)

        transfer_arrow = always_redraw(
            lambda: Arrow(
                axes_f.c2p(0, f_value()),
                axes_g.c2p(f_value(), 0),
                buff=0.12,
                stroke_width=3,
                color=accent,
                max_tip_length_to_length_ratio=0.12,
            )
        )

        transfer_text = Text(
            "la sortie devient l'entrée",
            font_size=21,
            color=accent,
        )
        # Preserve the band between the heading and the transfer arrow.
        transfer_text.move_to(UP * 0.55)
        transfer_background = BackgroundRectangle(
            transfer_text,
            color=WHITE,
            fill_opacity=0.96,
            buff=0.08,
        )
        transfer_label = VGroup(transfer_background, transfer_text)

        right_input_dot = always_redraw(
            lambda: Dot(
                axes_g.c2p(f_value(), 0),
                color=accent,
                radius=0.06,
            )
        )
        right_graph_dot = always_redraw(
            lambda: Dot(
                axes_g.c2p(f_value(), g_value()),
                color=accent,
                radius=0.072,
            )
        )
        right_vertical = always_redraw(
            lambda: DashedLine(
                axes_g.c2p(f_value(), 0),
                axes_g.c2p(f_value(), g_value()),
                color=BLACK,
                dash_length=0.08,
                stroke_width=2,
            )
        )
        right_horizontal = always_redraw(
            lambda: DashedLine(
                axes_g.c2p(0, g_value()),
                axes_g.c2p(f_value(), g_value()),
                color=BLACK,
                dash_length=0.08,
                stroke_width=2,
            )
        )
        fx_number_right = always_redraw(
            lambda: self._decimal(f_value(), accent)
            .next_to(axes_g, DOWN, buff=0.15)
            .set_x(axes_g.c2p(f_value(), 0)[0])
        )
        # The output of g belongs beyond the second graph. In the gap between
        # the plots its opaque backing cuts the arrow carrying the input of g.
        gfx_number = always_redraw(
            lambda: self._decimal(g_value(), accent)
            .next_to(axes_g, RIGHT, buff=0.65)
            .set_y(axes_g.c2p(0, g_value())[1])
        )

        token = self._value_token("4", accent)
        token.move_to(axes_f.c2p(0, 4))
        token_path = ArcBetweenPoints(
            axes_f.c2p(0, 4),
            axes_g.c2p(4, 0),
            angle=-PI / 7,
        )

        with self.narrated(SCRIPT["transfer"]) as tracker:
            self.play(FadeIn(token), run_time=0.45)
            self.wait(0.35)
            self.play(MoveAlongPath(token, token_path), run_time=1.65, rate_func=smooth)
            self.wait(0.5)
            self.play(
                FadeOut(token),
                FadeIn(right_input_dot),
                FadeIn(fx_number_right),
                Create(transfer_arrow),
                FadeIn(transfer_label),
                run_time=0.9,
            )
            self.wait_for_narration(tracker, 3.85)

        with self.narrated(SCRIPT["final_reading"]) as tracker:
            self.play(
                Create(right_vertical),
                run_time=0.75,
            )
            self.wait(0.45)
            self.play(
                Create(right_horizontal),
                FadeIn(right_graph_dot),
                FadeIn(gfx_number),
                run_time=0.95,
            )
            self.wait_for_narration(tracker, 2.15)

        def chain_values():
            # The three narrated stops have exact one-decimal outputs.
            relation = "=" if x_value() in (-1, 0, 3) else r"\approx"
            return VGroup(
                MathTex("x" + relation, font_size=29),
                self._decimal(x_value(), accent),
                MathTex(r"\longrightarrow", font_size=29),
                MathTex("f(x)" + relation, font_size=29),
                self._decimal(f_value(), accent),
                MathTex(r"\longrightarrow", font_size=29),
                MathTex("g(f(x))" + relation, font_size=29),
                self._decimal(g_value(), accent),
            ).arrange(RIGHT, buff=0.1).next_to(title, DOWN, buff=0.16).set_x(0)

        top_chain = always_redraw(chain_values)

        with self.narrated(SCRIPT["movement"]):
            self.play(FadeIn(top_chain), run_time=0.6)
            self._sync_bookmark("to_zero")
            self.play(x_tracker.animate.set_value(0.0), run_time=1.9)
            self._sync_bookmark("to_boundary")
            self.play(x_tracker.animate.set_value(-1.0), run_time=1.9)
            self._sync_bookmark("return_three")
            self.play(x_tracker.animate.set_value(3.0), run_time=1.9)
            self.wait(0.8)

        notation = MathTex(
            r"(g\circ f)(x)=",
            r"g(",
            r"f(x)",
            r")",
            font_size=39,
            color=accent,
        )
        notation.next_to(title, DOWN, buff=0.16).set_x(0)

        with self.narrated(SCRIPT["notation"]) as tracker:
            self.play(FadeOut(top_chain), run_time=0.4)
            self.play(Write(notation), run_time=0.5)
            self.play(Circumscribe(notation[2], color=accent), run_time=0.9)
            self.play(Indicate(transfer_arrow, color=accent), run_time=0.9)
            self.wait_for_narration(tracker, 2.7)

        # ------------------------------------------------------------------
        self._chapter(2, preserve_content=True)
        # Act 3 — Keep the graph visible while formalizing the same journey.
        # ------------------------------------------------------------------
        substitution_steps = VGroup(
            MathTex(r"(g\circ f)(x)=g(f(x))", font_size=31),
            MathTex(r"=g(x+1)", font_size=31),
            MathTex(r"=\sqrt{x+1}", font_size=34, color=accent),
        ).arrange(RIGHT, buff=0.38)
        substitution_steps.scale_to_fit_width(10.8)
        substitution_steps.move_to(DOWN * 3.25)
        substitution_panel = self._panel(substitution_steps, color=accent, buff=0.16)

        with self.narrated(SCRIPT["substitution"]) as tracker:
            self.play(FadeIn(substitution_panel[0]), run_time=0.45)
            self.play(Write(substitution_steps[0]), run_time=0.65)
            self.play(Write(substitution_steps[1]), run_time=0.65)
            self.play(Write(substitution_steps[2]), run_time=0.75)
            self.play(Circumscribe(substitution_steps[2], color=accent), run_time=0.8)
            self.wait_for_narration(tracker, 3.3)

        # ------------------------------------------------------------------
        self._chapter(3, preserve_content=True)
        # Act 4 — Discover the domain on the same coordinate picture.
        # ------------------------------------------------------------------
        domain_lines = VGroup(
            MathTex(
                r"g(t)=\sqrt{t}\text{ exige }t\geq0",
                font_size=29,
            ),
            MathTex(
                r"t=f(x)=x+1\quad\Longrightarrow\quad x\geq-1",
                font_size=31,
                color=accent,
            ),
        ).arrange(DOWN, buff=0.14)
        domain_lines.move_to(DOWN * 3.23)
        domain_panel = self._panel(domain_lines, color=accent, buff=0.15)

        with self.narrated(SCRIPT["domain"]) as tracker:
            self.play(ReplaceLabel(substitution_panel, domain_panel), run_time=0.8)
            self.play(Indicate(g_graph, color=accent), run_time=0.9)
            self.play(Circumscribe(domain_lines[1], color=accent), run_time=0.8)
            self.wait_for_narration(tracker, 2.5)

        with self.narrated(SCRIPT["boundary"]) as tracker:
            self.play(x_tracker.animate.set_value(-1.0), run_time=2.0)
            self.play(
                Indicate(right_input_dot, color=accent),
                Indicate(right_graph_dot, color=accent),
                run_time=0.9,
            )
            self.wait_for_narration(tracker, 2.9)

        # Remove only objects that require a nonnegative input before testing x=-2.
        self.play(
            FadeOut(right_graph_dot),
            FadeOut(right_vertical),
            FadeOut(right_horizontal),
            FadeOut(gfx_number),
            run_time=0.55,
        )

        invalid_mark = MathTex(r"\times", font_size=44, color=warning)
        invalid_mark.move_to(axes_g.c2p(-1, 0) + UP * 0.32)
        invalid_note = MathTex(
            r"-1\notin\operatorname{Dom}(g)",
            font_size=28,
            color=warning,
        )
        invalid_note.next_to(invalid_mark, UP, buff=0.14)
        invalid_note.set_x(axes_g.y_axis.numbers.get_left()[0] - 0.15 - invalid_note.width / 2)
        invalid_note.add_background_rectangle(color=WHITE, opacity=1, buff=0.04)
        invalid_note.set_z_index(10)

        invalid_formula = MathTex(
            r"g(f(-2))\text{ n'est pas défini}",
            font_size=31,
            color=warning,
        )
        invalid_formula.move_to(domain_lines[1])

        with self.narrated(SCRIPT["invalid_example"]) as tracker:
            self.play(x_tracker.animate.set_value(-2.0), run_time=1.8)
            self.wait(0.55)
            self.play(FadeIn(invalid_mark), FadeIn(invalid_note), run_time=0.75)
            self.play(ChangeLabel(domain_lines[1], invalid_formula), run_time=0.8)
            self.wait_for_narration(tracker, 3.9)

        self.wait(0.8)

        clear_lesson_content(self)
        self._workbook_example()
        self._close_lesson()

    def _workbook_example(self):
        # MAT0339, cahier 3.4 B. The same input isolates the effect of order.
        play_formula_steps(self, "Que change l’ordre des fonctions ?", [
            (r"f(x)=2x-3,\qquad g(x)=x^2+1",
             "Prenons deux nouvelles fonctions définies sur tous les réels. "
             "Calculez les deux composées. Donnent-elles la même sortie pour zéro ?", 5),
            (r"(f\circ g)(x)=2(x^2+1)-3=2x^2-1",
             f"Dans {F_SSML} composée avec {G_SSML}, on calcule d’abord le carré de "
             f"{X_SSML} plus un. On double ce résultat, puis on soustrait trois.", 4),
            (r"(g\circ f)(x)=(2x-3)^2+1",
             f"Dans l’autre sens, toute la sortie de {F_SSML} est élevée au carré. "
             "Les parenthèses sont indispensables.", 4),
            (r"0\xrightarrow{g}1\xrightarrow{f}-1,\qquad 0\xrightarrow{f}-3\xrightarrow{g}10",
             "Zéro donne un puis moins un dans le premier ordre, moins trois puis dix dans le second. "
             "Une seule entrée donnant deux résultats différents suffit à distinguer les composées.", 5),
        ], narration=self._card_narration)
