import os
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
from manim import (
    BLACK,
    DEGREES,
    DOWN,
    LEFT,
    PI,
    RIGHT,
    TAU,
    UP,
    WHITE,
    Arc,
    Arrow,
    Circle,
    Create,
    DashedLine,
    Dot,
    DoubleArrow,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Scene,
    Tex,
    Text,
    TracedPath,
    ValueTracker,
    VGroup,
    always_redraw,
    config,
    linear,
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
    play_lesson_closing,
    play_lesson_opening,
)

# ---------------------------------------------------------------------------
# Project visual defaults: whiteboard style
# ---------------------------------------------------------------------------

CHAPTERS = (
    'Lire la hauteur sur le cercle',
    'Construire le graphe',
    'Reconnaître la période',
    'S’exercer sur deux angles',
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)

INK = BLACK
CIRCLE_COLOR = BLACK
RADIUS_COLOR = BLACK
HEIGHT_COLOR = BLACK
ANGLE_COLOR = BLACK
CURVE_COLOR = BLACK
LIGHT_PANEL = BLACK

Y, ET = tts.Y, tts.ET


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


# ---------------------------------------------------------------------------
# SCRIPT — narration progressive, from intuition to formal mathematics
# ---------------------------------------------------------------------------

SCRIPT = {
    "P0_intro": (
        "Comment un point qui tourne sur un cercle peut-il produire une courbe en forme de vague ? "
        "C'est cette question qui permet de comprendre la fonction sinus, "
        "et pourquoi elle apparaît dans tant de phénomènes périodiques."
    ),
    "P1_circle": (
        "Commençons seulement avec le cercle unité, c'est-à-dire un cercle de rayon un. "
        "Le point mobile part de la droite du cercle et tourne dans le sens inverse des aiguilles d'une montre. "
        "Le rayon tracé indique sa position. "
        "L'angle thêta mesure la rotation depuis la direction horizontale."
    ),
    "P2_sinus": (
        "L’abscisse du point donne le cosinus. "
        f"Son ordonnée, que nous appelons {Y}, donne le sinus. "
        f"Cette hauteur signée varie entre moins un{ET}un. Suivons-la par quarts de tour."
    ),
    "P2_1": "En haut du cercle, après un quart de tour, le sinus vaut un.",
    "P2_2": "À gauche, le point est sur l’axe horizontal. Sa hauteur vaut zéro.",
    "P2_3": "En bas, la hauteur est négative. Le sinus vaut moins un.",
    "P2_4": "De retour au point de départ, la hauteur vaut de nouveau zéro.",
    "P2_workbook": (
        "Prenons le point de l’exercice quatorze point deux du cahier. "
        "Il se trouve à gauche de l’axe vertical et au-dessus de l’axe horizontal, "
        "dans le deuxième quadrant. Le cosinus vaut moins trois cinquièmes. "
        "Le sinus vaut quatre cinquièmes. Le signe de chaque coordonnée compte."
    ),
    "P3_angle": (
        "Sur le graphe du sinus, l’abscisse change de rôle. "
        "Sur l’axe horizontal, on place désormais l’angle thêta mesuré en radians."
    ),
    "P3_arc": (
        "Quand la rotation se fait dans le sens positif, la longueur de l’arc parcouru "
        "est le produit du rayon par l’angle en radians."
    ),
    "P3_unit": (
        "Le rayon vaut ici un. La longueur parcourue est donc égale à thêta. "
        "Déroulons l’arc. À mesure que le point tourne, le repère avance vers la droite."
    ),
    "P4_curve": (
        "À chaque angle thêta, on reporte la hauteur du point sur le graphique. "
        "Le point de droite a donc pour coordonnées thêta et sinus de thêta."
    ),
    "P4_1": "À pi sur deux, on atteint le sommet de la courbe. La hauteur vaut un.",
    "P4_2": "À pi, la courbe recoupe l’axe horizontal. Le sinus vaut zéro.",
    "P4_3": "À trois pi sur deux, la hauteur atteint son minimum, moins un.",
    "P4_4": "À deux pi, le tour est complet. La hauteur revient à zéro.",
    "P4_equation": f"Les points tracés forment le graphe d’équation {Y} égale sinus de thêta.",
    "P5_period": (
        "Que se passe-t-il si le point effectue un deuxième tour ? "
        "Le point décalé à gauche montre la position correspondante pendant le premier tour. "
        "Les deux points gardent toujours la même hauteur, avec un écart horizontal de deux pi. "
        "La valeur du sinus à l'angle thêta plus deux pi est donc la même qu'à l'angle thêta. "
        "On dit que le sinus est périodique de période deux pi."
    ),
    "P6_summary": (
        "Retenons les trois étapes. "
        "Premièrement, un point tourne sur le cercle unité. "
        "Deuxièmement, sa hauteur est sinus de thêta. "
        "Troisièmement, on place cette hauteur à l'abscisse thêta. "
        "La courbe du sinus est donc l'enregistrement de la hauteur d'un mouvement circulaire."
    ),
}


class SineCurveUnitCircle(VoiceoverScene if VoiceoverScene is not None else Scene):
    """Build the sine graph progressively from motion on the unit circle."""

    # The visual unit on the circle and on the graph's vertical axis is the same.
    UNIT_SCALE = 1.15
    ORIGIN_POINT = np.array([-5.15, 0.0, 0.0])
    CURVE_START = np.array([-3.55, 0.0, 0.0])

    # Four pi radians fit safely inside the 16:9 frame.
    X_SCALE = 0.74
    GRAPH_RIGHT = 6.05
    ANGLE_RULER_Y = -1.85

    # ------------------------------------------------------------------
    # Voiceover helpers
    # ------------------------------------------------------------------

    def _setup_voiceover(self):
        self._voiceover_enabled = False

        if load_dotenv is not None:
            load_dotenv()

        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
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

        self.set_speech_service(
            AzureService(voice=tts.VOICE_ID)
        )
        self._voiceover_enabled = True

    @contextmanager
    def narrated(self, text: str, fallback_duration: float = 5.0):
        """Yield a tracker without adding a second fallback wait after animations."""
        if self._voiceover_enabled:
            with self.voiceover(
                text=tts.ssml(text),
                subcaption=tts.strip_ssml(text),
            ) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker(duration=fallback_duration)

    @staticmethod
    def _duration(tracker, minimum: float) -> float:
        return max(minimum, float(getattr(tracker, "duration", minimum)))

    # ------------------------------------------------------------------
    # Geometry helpers
    # ------------------------------------------------------------------

    def _circle_point(self, theta: float) -> np.ndarray:
        return self.ORIGIN_POINT + self.UNIT_SCALE * np.array(
            [np.cos(theta), np.sin(theta), 0.0]
        )

    def _curve_x(self, theta: float) -> float:
        return self.CURVE_START[0] + self.X_SCALE * theta

    def _graph_point(self, theta: float) -> np.ndarray:
        return np.array(
            [
                self._curve_x(theta),
                self.UNIT_SCALE * np.sin(theta),
                0.0,
            ]
        )

    def _phase_caption(self, text: str) -> Text:
        return capsule_heading(text, font_size=32, y=3.25)

    def _replace_phase_caption(self, current: Text, new: Text) -> Text:
        self.play(FadeOut(current), run_time=0.25)
        self.play(FadeIn(new), run_time=0.35)
        return new

    def _animate_quarter_turns(self, theta: ValueTracker, *, graph: bool):
        """Reach the indicated point before speaking and keep it for the whole cue."""
        radians = (r"\pi/2", r"\pi", r"3\pi/2", r"2\pi")
        slot = [1.35, -2.25, 0] if graph else [1.45, 0.05, 0]
        phase = "P4" if graph else "P2"
        for index, height in enumerate((1, 0, -1, 0), 1):
            angle = radians[index - 1] if graph else rf"{90 * index}^\circ"
            reading = MathTex(rf"\sin\left({angle}\right)={height}", color=INK).move_to(slot)
            self.play(theta.animate.set_value(index * PI / 2), run_time=1.15, rate_func=linear)
            self.play(FadeIn(reading), run_time=0.25)
            with self.narrated(SCRIPT[f"{phase}_{index}"]):
                self.wait(1.45)
            self.play(FadeOut(reading), run_time=0.25)

    # ------------------------------------------------------------------
    # Scene
    # ------------------------------------------------------------------

    def construct(self):
        self._setup_voiceover()
        play_lesson_opening(
            self,
            'Du cercle unité au sinus',
            'Construire le graphe du sinus\nà partir de la hauteur sur le cercle.',
            narration=self.narrated,
            capsule_protocol=True,
        )
        play_chapter_outline(
            self,
            CHAPTERS,
            0,
            'Dans cette capsule, nous allons lire la hauteur d’un point sur le cercle unité, '
            'construire le graphe du sinus, reconnaître sa période, '
            'puis nous exercer sur deux angles.',
            narration=self.narrated,
            capsule_protocol=True,
        )
        self.show_intro_static()
        self._build_main_scene()

        play_chapter_outline(
            self,
            CHAPTERS,
            3,
            'À vous de retrouver deux valeurs du sinus.',
            narration=self.narrated,
            capsule_protocol=True,
        )
        play_lesson_closing(
            self,
            'Du cercle unité au sinus',
            (
                'Sur le cercle unité, le sinus est la hauteur.',
                'Le graphe associe chaque angle à cette hauteur.',
                'Un tour complet répète les valeurs : période 2π.',
            ),
            r'\theta_1=\frac{\pi}{2},\qquad\theta_2=\frac{5\pi}{2}',
            'Quels points du graphe correspondent à ces angles ?\nComparez leurs hauteurs.',
            recap_spoken='En résumé, sur le cercle unité, le sinus est la hauteur. '
            'Le graphe associe chaque angle à cette hauteur. '
            'Un tour complet répète les valeurs : la période est deux pi.',
            practice_spoken=(
                'Prenez pi sur deux et cinq pi sur deux. Quels sont les deux points du graphe du '
                'sinus ? Ont-ils la même hauteur ?'
            ),
            solution=PracticeSolution(
                formula=r'\left(\tfrac{\pi}{2},1\right)\qquad\left(\tfrac{5\pi}{2},1\right)\qquad \theta_2-\theta_1=2\pi',
                insight='Même point sur le cercle, deux abscisses sur le graphe.',
                spoken=(
                    'À pi sur deux, la hauteur vaut un. Pour passer au deuxième angle, on ajoute '
                    'deux pi, soit un tour complet. On revient au sommet du cercle. Sur le graphe, '
                    'les deux abscisses sont différentes, mais les deux hauteurs valent un.'
                ),
            ),
            narration=self.narrated,
            capsule_protocol=True,
        )

    # ------------------------------------------------------------------
    # P0 — Central question
    # ------------------------------------------------------------------

    def show_intro_static(self):
        title = capsule_heading(
            "Comment un cercle\ndessine-t-il une vague ?",
            font_size=42,
            y=2.8,
        )

        center = DOWN * 0.35
        circle = Circle(radius=1.55, color=CIRCLE_COLOR, stroke_width=3).move_to(center)
        horizontal = Line(center + LEFT * 1.55, center + RIGHT * 1.55, color=INK, stroke_width=2)
        vertical = Line(center + DOWN * 1.55, center + UP * 1.55, color=INK, stroke_width=2)

        theta_value = 40 * DEGREES
        point = center + 1.55 * np.array(
            [np.cos(theta_value), np.sin(theta_value), 0.0]
        )
        radius = Line(center, point, color=RADIUS_COLOR, stroke_width=4)
        dot = Dot(point, radius=0.09, color=CURVE_COLOR)
        arc = Arc(
            radius=0.58,
            start_angle=0,
            angle=theta_value,
            arc_center=center,
            color=ANGLE_COLOR,
            stroke_width=4,
        )
        theta_label = MathTex(r"\theta", color=ANGLE_COLOR).scale(0.85)
        theta_label.move_to(center + 0.88 * np.array([np.cos(theta_value / 2), np.sin(theta_value / 2), 0]))

        diagram = VGroup(circle, horizontal, vertical, radius, dot, arc, theta_label)

        with self.narrated(SCRIPT["P0_intro"], fallback_duration=5.5) as tracker:
            duration = self._duration(tracker, 5.5)
            self.play(FadeIn(title), run_time=0.18 * duration)
            self.play(Create(circle), Create(horizontal), Create(vertical), run_time=0.24 * duration)
            self.play(Create(radius), FadeIn(dot), run_time=0.18 * duration)
            self.play(Create(arc), FadeIn(theta_label), run_time=0.14 * duration)
            self.wait(max(0.8, 0.26 * duration))

        self.play(FadeOut(VGroup(title, diagram)), run_time=0.8)

    # ------------------------------------------------------------------
    # P1–P6 — Main construction
    # ------------------------------------------------------------------

    def _build_main_scene(self):
        theta = ValueTracker(0.0)

        # Circle reference frame
        circle = Circle(
            radius=self.UNIT_SCALE,
            color=CIRCLE_COLOR,
            stroke_width=3,
        ).move_to(self.ORIGIN_POINT)
        circle_x_axis = Line(
            self.ORIGIN_POINT + LEFT * self.UNIT_SCALE,
            self.ORIGIN_POINT + RIGHT * self.UNIT_SCALE,
            color=INK,
            stroke_width=2,
        )
        circle_y_axis = Line(
            self.ORIGIN_POINT + DOWN * self.UNIT_SCALE,
            self.ORIGIN_POINT + UP * self.UNIT_SCALE,
            color=INK,
            stroke_width=2,
        )
        unit_label = MathTex(r"r=1", color=RADIUS_COLOR).scale(0.62)
        unit_label.next_to(circle, UP, buff=0.2).shift(LEFT * 0.52)

        moving_dot = always_redraw(
            lambda: Dot(
                self._circle_point(theta.get_value()),
                radius=0.085,
                color=CURVE_COLOR,
            ).set_z_index(6)
        )
        radius_line = always_redraw(
            lambda: Line(
                self.ORIGIN_POINT,
                self._circle_point(theta.get_value()),
                color=RADIUS_COLOR,
                stroke_width=4,
            ).set_z_index(4)
        )

        def make_angle_arc():
            remainder = theta.get_value() % TAU
            if np.isclose(remainder, 0.0) and theta.get_value() > 0:
                remainder = TAU
            if remainder < 1e-4:
                return VGroup()
            return Arc(
                radius=0.52,
                start_angle=0,
                angle=remainder,
                arc_center=self.ORIGIN_POINT,
                color=ANGLE_COLOR,
                stroke_width=4,
            ).set_z_index(3)

        def make_theta_label():
            remainder = theta.get_value() % TAU
            if np.isclose(remainder, 0.0) and theta.get_value() > 0:
                remainder = TAU
            if remainder < 0.16:
                return VGroup()
            middle = remainder / 2
            # The bisector crosses both axes as the radius completes a turn.
            return MathTex(r"\theta", color=ANGLE_COLOR).scale(0.65).move_to(
                self.ORIGIN_POINT
                + 0.78 * np.array([np.cos(middle), np.sin(middle), 0.0])
            ).add_background_rectangle(color=WHITE, opacity=1, buff=0.03).set_z_index(5)

        angle_arc = always_redraw(make_angle_arc)
        theta_label = always_redraw(make_theta_label).set_z_index(5)

        # Height on the unit circle
        def make_height_projection():
            point = self._circle_point(theta.get_value())
            foot = np.array([point[0], self.ORIGIN_POINT[1], 0.0])
            if abs(point[1] - self.ORIGIN_POINT[1]) < 1e-4:
                return VGroup()
            return DashedLine(
                foot,
                point,
                color=HEIGHT_COLOR,
                stroke_width=3,
                dash_length=0.09,
            ).set_z_index(3)

        height_projection = always_redraw(make_height_projection)

        height_scale = VGroup(
            MathTex(r"1", color=HEIGHT_COLOR).scale(0.50).next_to(
                circle_y_axis.get_end(), UP + RIGHT, buff=0.14
            ),
            MathTex(r"-1", color=HEIGHT_COLOR).scale(0.50).next_to(
                circle_y_axis.get_start(), DOWN + RIGHT, buff=0.14
            ),
        )

        # Graph frame, introduced only after the circle is understood.
        graph_x_axis = Arrow(
            self.CURVE_START + LEFT * 0.08,
            np.array([self.GRAPH_RIGHT, 0.0, 0.0]),
            buff=0,
            color=INK,
            stroke_width=2.4,
            max_tip_length_to_length_ratio=0.018,
        )
        graph_y_axis = Arrow(
            self.CURVE_START + DOWN * 1.48,
            self.CURVE_START + UP * 1.55,
            buff=0,
            color=INK,
            stroke_width=2.4,
            max_tip_length_to_length_ratio=0.055,
        )
        x_axis_label = MathTex(r"\theta").scale(0.68)
        x_axis_label.next_to(graph_x_axis.get_end(), RIGHT, buff=0.10).shift(UP * 0.10)
        y_axis_label = MathTex("y").scale(0.68).next_to(graph_y_axis.get_end(), LEFT, buff=0.08)

        x_ticks = VGroup()
        x_labels = VGroup()
        for value, tex in [
            (0, "0"),
            (PI, r"\pi"),
            (TAU, r"2\pi"),
            (3 * PI, r"3\pi"),
            (2 * TAU, r"4\pi"),
        ]:
            x = self._curve_x(value)
            tick = Line(
                np.array([x, -0.08, 0.0]),
                np.array([x, 0.08, 0.0]),
                color=INK,
                stroke_width=2,
            )
            label = MathTex(tex).scale(0.55)
            label.next_to(
                np.array([x, 0.0, 0.0]),
                DOWN + LEFT if value == 0 else DOWN,
                buff=0.14,
            )
            x_ticks.add(tick)
            x_labels.add(label)

        y_ticks = VGroup()
        y_labels = VGroup()
        for value, tex in [(1, "1"), (-1, "-1")]:
            y = value * self.UNIT_SCALE
            tick = Line(
                np.array([self.CURVE_START[0] - 0.08, y, 0.0]),
                np.array([self.CURVE_START[0] + 0.08, y, 0.0]),
                color=INK,
                stroke_width=2,
            )
            label = MathTex(tex).scale(0.52)
            label.next_to(np.array([self.CURVE_START[0], y, 0.0]), LEFT, buff=0.13)
            y_ticks.add(tick)
            y_labels.add(label)

        # The unrolled angle is shown on a separate ruler, not on top of the graph axis.
        angle_ruler_base = Line(
            np.array([self.CURVE_START[0], self.ANGLE_RULER_Y, 0.0]),
            np.array([self.GRAPH_RIGHT - 0.1, self.ANGLE_RULER_Y, 0.0]),
            color=BLACK,
            stroke_width=2,
        )
        angle_progress = always_redraw(
            lambda: Line(
                np.array([self.CURVE_START[0], self.ANGLE_RULER_Y, 0.0]),
                np.array([
                    self._curve_x(theta.get_value()),
                    self.ANGLE_RULER_Y,
                    0.0,
                ]),
                color=ANGLE_COLOR,
                stroke_width=5,
            ).set_z_index(2)
        )
        angle_marker = always_redraw(
            lambda: Dot(
                np.array([
                    self._curve_x(theta.get_value()),
                    self.ANGLE_RULER_Y,
                    0.0,
                ]),
                radius=0.055,
                color=ANGLE_COLOR,
            ).set_z_index(5)
        )
        ruler_label = Text("angle déroulé", font_size=20, color=ANGLE_COLOR)
        ruler_label.next_to(angle_ruler_base, DOWN, buff=0.12).align_to(angle_ruler_base, LEFT)

        graph_dot = always_redraw(
            lambda: Dot(
                self._graph_point(theta.get_value()),
                radius=0.072,
                color=CURVE_COLOR,
            ).set_z_index(7)
        )
        bridge_line = always_redraw(
            lambda: DashedLine(
                self._circle_point(theta.get_value()),
                self._graph_point(theta.get_value()),
                color=HEIGHT_COLOR,
                stroke_width=1.8,
                stroke_opacity=0.34,
                dash_length=0.11,
            ).set_z_index(1)
        )

        # TracedPath synchronizes the curve exactly with the moving graph point.
        sine_trace = TracedPath(
            graph_dot.get_center,
            stroke_color=CURVE_COLOR,
            stroke_width=4,
        ).set_z_index(5)

        # ------------------------------------------------------------------
        # P1 — Motion first
        # ------------------------------------------------------------------
        caption = self._phase_caption("Un point tourne sur le cercle unité")

        with self.narrated(SCRIPT["P1_circle"], fallback_duration=9.0) as tracker:
            duration = self._duration(tracker, 9.0)
            self.play(FadeIn(caption), run_time=0.7)
            self.play(
                Create(circle),
                Create(circle_x_axis),
                Create(circle_y_axis),
                FadeIn(unit_label),
                run_time=min(1.6, 0.18 * duration),
            )
            self.add(radius_line, angle_arc, theta_label, moving_dot)
            remaining = max(4.5, duration - 2.3)
            self.play(
                theta.animate.set_value(TAU),
                run_time=remaining,
                rate_func=linear,
            )
            self.wait(0.6)

        # ------------------------------------------------------------------
        # P2 — Height defines sine
        # ------------------------------------------------------------------
        theta.set_value(0.0)  # same visible position as 2π
        next_caption = self._phase_caption("Le sinus est l’ordonnée, une hauteur signée")
        sine_definition = MathTex(r"x=\cos\theta,\qquad y=\sin\theta", color=HEIGHT_COLOR).scale(1.05)
        sine_definition.move_to(np.array([1.45, 2.55, 0.0]))

        with self.narrated(SCRIPT["P2_sinus"]):
            caption = self._replace_phase_caption(caption, next_caption)
            self.play(FadeIn(sine_definition), FadeIn(height_scale), run_time=0.7)
            self.add(height_projection)
            self.wait(2.5)
        self._animate_quarter_turns(theta, graph=False)

        # Workbook 14.2. Keep the signed projection and the radius at the same angle.
        caption = self._replace_phase_caption(caption, self._phase_caption("Cahier 14.2 • Lire les deux coordonnées"))
        example = MathTex(
            r"P=\left(-\frac35,\frac45\right)", color=INK,
        ).move_to([1.45, 0.9, 0.0])
        readings = MathTex(
            r"\cos\theta=-\frac35,\qquad\sin\theta=\frac45", color=INK,
        ).move_to([1.45, -0.7, 0.0])
        theta.set_value(0.0)  # Same point as 2π. Keep the new rotation counterclockwise.
        self.play(theta.animate.set_value(np.arctan2(4, -3)), FadeIn(example), run_time=1.5)
        with self.narrated(SCRIPT["P2_workbook"], fallback_duration=8.0) as tracker:
            self.wait(3)
            self.play(FadeIn(readings), run_time=0.6)
            self.wait(self._duration(tracker, 8.0) - 3.6)
        self.play(FadeOut(example), FadeOut(readings), run_time=0.5)
        # Finish the turn before restoring the circle for the next chapter.
        self.play(theta.animate.set_value(TAU), FadeOut(caption), run_time=1.6)

        # ------------------------------------------------------------------
        # P3 — Angle becomes horizontal position
        # ------------------------------------------------------------------
        play_chapter_outline(
            self, CHAPTERS, 1,
            'Déroulons maintenant l’angle pour construire le graphe.',
            narration=self.narrated, preserve_content=True, capsule_protocol=True,
        )
        theta.set_value(0.0)
        caption = self._phase_caption("L'angle devient la position horizontale")
        arc_formula = MathTex(r"s=r\theta", color=ANGLE_COLOR).scale(0.92)
        arc_formula.move_to(np.array([1.35, 2.48, 0.0]))
        unit_arc_formula = MathTex(
            r"r=1\quad\Longrightarrow\quad s=\theta",
            color=ANGLE_COLOR,
        ).scale(0.82)
        unit_arc_formula.move_to(arc_formula)

        with self.narrated(SCRIPT["P3_angle"]):
            self.play(FadeIn(caption), run_time=0.6)
            self.play(
                FadeOut(sine_definition),
                FadeOut(height_projection),
                FadeOut(height_scale),
                run_time=0.7,
            )
            self.play(
                Create(graph_x_axis),
                FadeIn(VGroup(x_axis_label, x_ticks, x_labels)),
                run_time=1.2,
            )
        with self.narrated(SCRIPT["P3_arc"]):
            self.play(
                Create(angle_ruler_base),
                FadeIn(ruler_label),
                FadeIn(arc_formula),
                run_time=0.9,
            )
            self.wait(2.0)
        self.play(FadeOut(arc_formula), run_time=0.4)
        with self.narrated(SCRIPT["P3_unit"], fallback_duration=8.0) as tracker:
            duration = self._duration(tracker, 8.0)
            self.play(FadeIn(unit_arc_formula), run_time=0.4)
            self.add(angle_progress, angle_marker)
            self.play(
                theta.animate.set_value(TAU),
                run_time=max(6.5, duration - 1.2),
                rate_func=linear,
            )
            self.wait(0.8)

        # ------------------------------------------------------------------
        # P4 — Record the height and obtain the first period
        # ------------------------------------------------------------------
        theta.set_value(0.0)
        next_caption = self._phase_caption("On enregistre la hauteur pour chaque angle")
        graph_point_formula = MathTex(
            r"(\theta,\,\sin(\theta))",
            color=CURVE_COLOR,
        ).scale(0.95)
        graph_point_formula.move_to(np.array([1.35, 2.48, 0.0]))
        sine_equation = MathTex(r"y=\sin(\theta)", color=CURVE_COLOR).scale(1.00)
        sine_equation.move_to(graph_point_formula)

        with self.narrated(SCRIPT["P4_curve"]):
            caption = self._replace_phase_caption(caption, next_caption)
            self.play(
                FadeOut(unit_arc_formula),
                FadeOut(angle_arc),
                FadeOut(theta_label),
                FadeOut(angle_ruler_base),
                FadeOut(ruler_label),
                FadeOut(angle_progress),
                FadeOut(angle_marker),
                run_time=0.45,
            )
            self.play(
                FadeIn(height_scale),
                FadeIn(graph_point_formula),
                run_time=0.45,
            )
            self.play(
                Create(graph_y_axis),
                FadeIn(VGroup(y_axis_label, y_ticks, y_labels)),
                run_time=0.8,
            )
            self.add(height_projection, sine_trace, bridge_line, graph_dot)
            self.wait(1.45)
        self._animate_quarter_turns(theta, graph=True)
        self.play(FadeOut(graph_point_formula), run_time=0.4)
        with self.narrated(SCRIPT["P4_equation"]):
            self.play(FadeIn(sine_equation), run_time=0.4)
            graph_point_formula = sine_equation
            self.wait(1.0)

        # ------------------------------------------------------------------
        # P5 — Repeat the motion and formalize periodicity
        # ------------------------------------------------------------------
        play_chapter_outline(
            self, CHAPTERS, 2,
            'Comparons deux tours pour reconnaître la période.',
            narration=self.narrated, preserve_content=True, capsule_protocol=True,
        )
        next_caption = self._phase_caption("Un tour de plus répète le même motif")
        periodic_formula = MathTex(
            r"\sin(\theta+2\pi)=\sin(\theta)",
            color=RADIUS_COLOR,
        ).scale(0.95)
        periodic_formula.move_to(np.array([1.35, 2.48, 0.0]))

        period_reference_dot = Dot(
            self._graph_point(0.0),
            radius=0.062,
            color=RADIUS_COLOR,
        ).set_z_index(7)
        period_reference_dot.add_updater(
            lambda mob: mob.move_to(self._graph_point(theta.get_value() - TAU))
        )

        period_connector = always_redraw(
            lambda: DashedLine(
                self._graph_point(theta.get_value() - TAU),
                self._graph_point(theta.get_value()),
                color=RADIUS_COLOR,
                stroke_width=2.0,
                stroke_opacity=0.55,
                dash_length=0.10,
            ).set_z_index(3)
        )

        same_height_label = Text(
            "même hauteur",
            font_size=17,
            color=RADIUS_COLOR,
        ).set_z_index(8)
        same_height_label.add_updater(
            lambda mob: mob.move_to(
                np.array([
                    (
                        self._curve_x(theta.get_value() - TAU)
                        + self._curve_x(theta.get_value())
                    ) / 2,
                    1.72,
                    0.0,
                ])
            )
        )

        with self.narrated(SCRIPT["P5_period"], fallback_duration=14.0) as tracker:
            duration = self._duration(tracker, 14.0)
            caption = self._replace_phase_caption(caption, next_caption)
            self.play(
                FadeOut(graph_point_formula),
                FadeOut(bridge_line),
                FadeOut(height_projection),
                FadeOut(height_scale),
                run_time=0.4,
            )
            self.play(FadeIn(periodic_formula), run_time=0.4)
            self.add(period_connector, period_reference_dot, same_height_label)
            motion_duration = max(7.0, 0.70 * duration)
            self.play(
                theta.animate.set_value(2 * TAU),
                run_time=motion_duration,
                rate_func=linear,
            )

            first_peak = self._graph_point(PI / 2)
            second_peak = self._graph_point(PI / 2 + TAU)
            peak_dots = VGroup(
                Dot(first_peak, radius=0.07, color=RADIUS_COLOR),
                Dot(second_peak, radius=0.07, color=RADIUS_COLOR),
            )
            period_arrow = DoubleArrow(
                np.array([first_peak[0], 1.56, 0.0]),
                np.array([second_peak[0], 1.56, 0.0]),
                buff=0,
                color=RADIUS_COLOR,
                stroke_width=3,
                tip_length=0.13,
            )
            period_label = MathTex(r"2\pi", color=RADIUS_COLOR).scale(0.62)
            period_label.next_to(period_arrow, UP, buff=0.08)
            period_markers = VGroup(peak_dots, period_arrow, period_label)

            self.play(
                FadeOut(period_connector),
                FadeOut(period_reference_dot),
                FadeOut(same_height_label),
                FadeIn(period_markers),
                run_time=0.9,
            )
            remaining_hold = duration - 0.8 - motion_duration - 0.9
            self.wait(max(1.4, remaining_hold + 0.2))
