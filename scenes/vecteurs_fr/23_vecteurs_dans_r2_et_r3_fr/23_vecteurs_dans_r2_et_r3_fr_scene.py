from __future__ import annotations

import os
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    NumberPlane,
    RightAngle,
    Scene,
    Tex,
    Text,
    VGroup,
    Write,
    config,
)

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional local convenience
    load_dotenv = None

try:
    from manim_voiceover import VoiceoverScene

    from tools.teaching_voiceover import TeachingAzureService as AzureService
except ImportError:  # pragma: no cover - silent standalone fallback
    VoiceoverScene = Scene
    AzureService = None

try:
    import tools.tts as tts
except ImportError:  # pragma: no cover - standalone syntax/preview fallback
    class _TTSFallback:
        VOICE_ID = "fr-CA-SylvieNeural"

        @staticmethod
        def ssml(text: str, rate: str = "-14%") -> str:
            return text

        @staticmethod
        def strip_ssml(text: str) -> str:
            import re

            return re.sub(r"<[^>]+>", "", text).replace("  ", " ").strip()

        @staticmethod
        def char(letter: str) -> str:
            return letter

    tts = _TTSFallback()

from tools.teaching_chapters import (
    PracticeSolution,
    capsule_heading,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)

ACCENT = BLACK

A_SPOKEN = tts.char("A")
B_SPOKEN = tts.char("B")
X_SPOKEN = tts.char("x")
Y_SPOKEN = tts.char("y")
Z_SPOKEN = tts.char("z")


SCRIPT = {
    "intro": (
        "Un trajet comporte deux étapes à angle droit. Quelle distance gagnerait-on en prenant un raccourci en ligne droite ? "
        "<bookmark mark='intro_points'/> "
        f"Voici le départ {A_SPOKEN} et l'arrivée {B_SPOKEN}. "
        "<bookmark mark='intro_route'/> "
        f"Pour aller de {A_SPOKEN} vers {B_SPOKEN} en suivant les axes, "
        "on parcourt quatre unités, puis trois. "
        "Le trajet mesure donc sept unités. "
        "<bookmark mark='intro_direct'/> La distance directe est la longueur de l’hypoténuse. "
        "Calculons cette longueur, puis cherchons le point à mi-chemin."
    ),
    "r2": (
        "Commençons dans le plan. "
        f"<bookmark mark='r2_a'/> Les coordonnées du point {A_SPOKEN} sont moins deux, moins un. "
        f"<bookmark mark='r2_b'/> Les coordonnées du point {B_SPOKEN} sont deux, deux. "
        "<bookmark mark='r2_components'/> Pour connaître le déplacement, on fait arrivée moins départ, "
        "coordonnée par coordonnée. On obtient quatre horizontalement et trois verticalement. "
        f"<bookmark mark='r2_vector'/> Ainsi, le vecteur {A_SPOKEN} {B_SPOKEN} vaut quatre, trois. "
        "<bookmark mark='r2_route'/> Le trajet en deux étapes mesure quatre plus trois, donc sept. "
        "<bookmark mark='r2_distance'/> La distance directe est plutôt la longueur du vecteur. "
        "Le triangle rectangle donne la racine de quatre au carré plus trois au carré. "
        "<bookmark mark='r2_result'/> La distance directe vaut donc cinq. Le raccourci fait gagner deux unités. "
        "<bookmark mark='r2_warning'/> Il ne faut pas confondre la longueur d'un trajet "
        "avec la distance directe entre ses extrémités."
    ),
    "midpoint_r2": (
        "Cherchons maintenant le point à mi-chemin. "
        f"<bookmark mark='mid_dot'/> Partons de {A_SPOKEN} et parcourons la moitié du déplacement vers {B_SPOKEN}. "
        "<bookmark mark='mid_formula'/> À la position de départ, ajoutons la moitié de la différence entre les deux positions. "
        "Cela revient à faire la moyenne des deux abscisses, puis celle des deux ordonnées. "
        "Ici, le milieu a pour coordonnées zéro et un demi. "
        f"<bookmark mark='mid_equal'/> Il est à la même distance de {A_SPOKEN} et de {B_SPOKEN}."
    ),
    "r3": (
        "Passons à l'espace avec un drone. "
        "<bookmark mark='r3_xy_axes'/> Les deux premières directions forment le plan horizontal. "
        "<bookmark mark='r3_z_axis'/> Une troisième coordonnée ajoute la direction verticale. "
        "Le schéma est dessiné en perspective; dans l'espace, les trois axes sont perpendiculaires. "
        f"<bookmark mark='r3_a'/> Au départ, les coordonnées du drone au point {A_SPOKEN} sont un, zéro, zéro. "
        f"<bookmark mark='r3_b'/> À l’arrivée, ses coordonnées au point {B_SPOKEN} sont quatre, deux, deux. "
        "<bookmark mark='r3_components'/> Pour calculer le déplacement, on fait arrivée moins départ, "
        f"coordonnée par coordonnée. On obtient trois dans la direction {X_SPOKEN}, deux dans la direction {Y_SPOKEN}, "
        f"et deux dans la direction {Z_SPOKEN}. "
        f"<bookmark mark='r3_vector'/> C'est le vecteur direct de {A_SPOKEN} vers {B_SPOKEN}. "
        "<bookmark mark='r3_route'/> En suivant successivement les trois directions, "
        "le trajet mesure encore trois plus deux plus deux, donc sept. "
        "<bookmark mark='r3_distance'/> La distance directe est la norme du vecteur : "
        "racine de trois au carré plus deux au carré plus deux au carré. "
        "Elle vaut racine de dix-sept, soit environ quatre virgule douze. "
        "<bookmark mark='r3_mid'/> Le milieu s'obtient encore en moyennant les coordonnées. "
        "On trouve cinq demis, un, un."
    ),
    "summary": (
        "La méthode tient en trois étapes. "
        f"<bookmark mark='summary_vector'/> Premièrement, le déplacement est {B_SPOKEN} moins {A_SPOKEN}. "
        "<bookmark mark='summary_distance'/> Deuxièmement, la distance directe est la norme de ce vecteur. "
        "<bookmark mark='summary_midpoint'/> Troisièmement, le milieu est la moyenne des deux positions. "
        "<bookmark mark='summary_r2r3'/> Dans R deux, on calcule avec deux coordonnées. "
        "Dans R trois, on fait exactement les mêmes opérations avec trois coordonnées."
    ),
}


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


LESSON_TITLE = 'Vecteurs dans R² et R³'
LESSON_OBJECTIVE = 'Calculer un déplacement, un milieu\net une distance dans le plan et l’espace.'
CHAPTERS = ('Déplacement et distance', 'Calculer dans le plan', 'Passer à l’espace')


class VecteursR2R3FR(VoiceoverScene):
    """Distance et milieu dans R² puis R³.

    Cette troisième passe évite de répéter la vidéo d'introduction aux vecteurs.
    La scène suppose déjà connue l'idée qu'un vecteur décrit un déplacement et
    concentre l'attention sur trois calculs réutilisables : B-A, la norme et le milieu.

    La scène est organisée comme une succession de plans étanches. Chaque plan
    est entièrement retiré avant le suivant, ce qui empêche les résidus de
    l'introduction UQAM et de la conclusion de se superposer au montage voisin.
    """
    capsule_protocol = True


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
            with self.voiceover(
                text=tts.ssml(text),
                subcaption=tts.strip_ssml(text),
            ) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    def wait_until_bookmark(self, mark: str) -> None:
        if self._voiceover_enabled:
            super().wait_until_bookmark(mark)
        else:
            # Silent previews remain readable instead of collapsing all bookmarked
            # actions into a rapid sequence.
            self.wait(0.22)

    def _title(self, text: str, *, size: int = 44) -> Text:
        return capsule_heading(text, font_size=size, y=3.12)

    def _section_title(self, text: str) -> Text:
        return capsule_heading(text, font_size=33, y=3.12)

    @staticmethod
    def _place_left(mobject, *, x: float, y: float, max_width: float = 5.15):
        """Place a right-column item from a fixed left edge.

        Fixed centres are fragile when a translation or a font substitution
        changes an expression's width. Anchoring the left edge keeps a clear
        gutter beside the divider and scales only genuinely long formulas.
        """
        if mobject.width > max_width:
            mobject.scale_to_fit_width(max_width)
        mobject.move_to(np.array([0.0, y, 0.0]))
        mobject.shift((x - mobject.get_left()[0]) * RIGHT)
        return mobject

    def _audit_bounds(self, section: str, *mobjects, margin: float = 0.12) -> None:
        """Fail early if a layout edit pushes content outside the video frame."""
        x_limit = config.frame_width / 2 - margin
        y_limit = config.frame_height / 2 - margin
        for mobject in mobjects:
            left = float(mobject.get_left()[0])
            right = float(mobject.get_right()[0])
            bottom = float(mobject.get_bottom()[1])
            top = float(mobject.get_top()[1])
            if left < -x_limit or right > x_limit or bottom < -y_limit or top > y_limit:
                raise ValueError(
                    f"[{section}] off-screen object {type(mobject).__name__}: "
                    f"x=[{left:.2f}, {right:.2f}], y=[{bottom:.2f}, {top:.2f}]"
                )

    @staticmethod
    def _audit_no_overlap(section: str, *mobjects, min_gap: float = 0.05) -> None:
        """Check independent labels/formulas for accidental box collisions."""
        for index, first in enumerate(mobjects):
            for second in mobjects[index + 1 :]:
                horizontal_gap = max(
                    float(second.get_left()[0] - first.get_right()[0]),
                    float(first.get_left()[0] - second.get_right()[0]),
                )
                vertical_gap = max(
                    float(second.get_bottom()[1] - first.get_top()[1]),
                    float(first.get_bottom()[1] - second.get_top()[1]),
                )
                if horizontal_gap < min_gap and vertical_gap < min_gap:
                    raise ValueError(
                        f"[{section}] overlapping layout boxes: "
                        f"{type(first).__name__} and {type(second).__name__}"
                    )

    def _clear_stage(self, *, run_time: float = 0.65, blank_hold: float = 0.18) -> None:
        """Remove every live object, including anything left by shared helpers."""
        live = list(self.mobjects)
        if live:
            self.play(*(FadeOut(mobject) for mobject in live), run_time=run_time)
        # FadeOut removes its declared families; clear() is the safety net for
        # helper-created foreground or fixed-in-frame objects.
        self.clear()
        if blank_hold > 0:
            self.wait(blank_hold)

    @staticmethod
    def _divider() -> Line:
        return Line(
            np.array([0.65, -3.05, 0.0]),
            np.array([0.65, 2.65, 0.0]),
            color=BLACK,
            stroke_width=1.5,
        )

    @staticmethod
    def _project_3d(origin: np.ndarray, point: tuple[float, float, float]) -> np.ndarray:
        """Oblique projection chosen for a legible, uncluttered 2D rendering."""
        x, y, z = point
        e_x = np.array([0.78, -0.05, 0.0])
        e_y = np.array([-0.46, 0.28, 0.0])
        e_z = np.array([0.0, 0.75, 0.0])
        return origin + x * e_x + y * e_y + z * e_z

    def _chapter_narration(self, spoken):
        # Speak the dimensions explicitly while keeping R² and R³ in the caption.
        for symbol, dimension in (('R²', 'deux'), ('R³', 'trois')):
            if self._voiceover_enabled and symbol in spoken:
                name = tts.FRENCH_LETTER_NAMES['r']
                spoken = spoken.replace(symbol, f'<sub alias="{name} {dimension}">{symbol}</sub>')
        return self.narrated(spoken)

    def _finish_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            ('Le déplacement se calcule par arrivée moins départ.', 'Le milieu fait la moyenne des coordonnées.', 'La distance est la norme du déplacement.'),
            r'A=(-2,-1),\qquad M=\left(1,-\tfrac12\right)',
            'Le milieu M change. Retrouvez le nouveau point B.',
            recap_spoken=(
                'En résumé, pour calculer un déplacement, faites arrivée moins départ, coordonnée par '
                'coordonnée. Pour le milieu, faites la moyenne des coordonnées. La distance directe est la '
                'norme du déplacement.'
            ),
            practice_spoken=(
                'Revenons au plan. Gardons le point A de coordonnées moins deux et moins un. '
                'Le nouveau milieu a pour coordonnées un et moins un demi. Où se trouve maintenant B ?'
            ),
            solution=PracticeSolution(
                formula=r'x_B=2\cdot1-(-2)=4\qquad y_B=2\left(-\tfrac12\right)-(-1)=0',
                insight='Le nouveau point B se trouve sur l’axe horizontal.',
                spoken=(
                    'Doublez chaque coordonnée du milieu et retranchez celle du point de départ. '
                    'Pour l’abscisse, deux moins le nombre moins deux donne quatre. '
                    'Pour l’ordonnée, moins un moins le nombre moins un donne zéro. '
                    'Le nouveau point B a pour coordonnées quatre et zéro.'
                ),
            ),
            narration=self._chapter_narration,
        )

    def construct(self) -> None:
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0,
                             'Dans cette capsule, nous allons distinguer déplacement et distance, calculer une distance dans le plan, puis passer à trois dimensions.',
                             narration=self._chapter_narration)

        self._show_intro()
        play_chapter_outline(self, CHAPTERS, 1,
                             'Calculer dans le plan. Calculons un déplacement, un milieu et une distance à deux coordonnées.',
                             narration=self._chapter_narration)

        self._show_r2()
        play_chapter_outline(self, CHAPTERS, 2,
                             'Passer à l’espace. Ajoutons une troisième coordonnée à la même méthode.',
                             narration=self._chapter_narration)

        self._show_r3()
        self._show_summary()

    # ------------------------------------------------------------------
    # Act 0 — The central problem: path length is not direct distance
    # ------------------------------------------------------------------

    def _show_intro(self) -> None:
        title = self._title("Quelle est la distance directe ?")
        subtitle = Text(
            "Deux positions, un milieu, une méthode",
            font_size=29,
            color=ACCENT,
        ).next_to(title, DOWN, buff=0.22).set_x(0)

        a = LEFT * 3.4 + DOWN * 1.05
        corner = a + RIGHT * 3.0  # Four units at the same 0.75 scale as the rise.
        b = corner + UP * 2.25

        dot_a = Dot(a, color=BLACK, radius=0.08)
        dot_b = Dot(b, color=BLACK, radius=0.08)
        label_a = MathTex("A").scale(0.82).next_to(dot_a, DOWN + LEFT, buff=0.12)
        label_b = MathTex("B").scale(0.82).next_to(dot_b, UP + RIGHT, buff=0.12)

        # These are lengths. Reserve arrowheads for the displacement in the next scene.
        route_h = Line(a, corner, color=BLACK, stroke_width=4)
        route_v = Line(corner, b, color=BLACK, stroke_width=4)
        turn = RightAngle(Line(corner, a), route_v, length=0.24, color=BLACK, stroke_width=2)
        route_labels = VGroup(
            MathTex("4", color=BLACK).scale(0.78).next_to(route_h, DOWN, buff=0.12),
            MathTex("3", color=BLACK).scale(0.78).next_to(route_v, RIGHT, buff=0.12),
        )
        route_total = MathTex(r"4+3=7", color=BLACK).scale(0.88)
        route_total.move_to(RIGHT * 3.15 + DOWN * 0.75)
        route_caption = Text("longueur du trajet", font_size=23, color=BLACK)
        route_caption.next_to(route_total, DOWN, buff=0.12)

        direct = Line(a, b, color=ACCENT, stroke_width=6)
        direct_question = MathTex(r"d(A,B)=?", color=ACCENT).scale(1.05)
        direct_question.move_to(RIGHT * 3.2 + UP * 0.55)
        direct_caption = Text("distance directe", font_size=23, color=ACCENT)
        direct_caption.next_to(direct_question, DOWN, buff=0.12)

        self._audit_bounds(
            "intro",
            title,
            subtitle,
            dot_a,
            dot_b,
            label_a,
            label_b,
            route_h,
            route_v,
            turn,
            route_labels,
            route_total,
            route_caption,
            direct,
            direct_question,
            direct_caption,
        )

        with self.narrated(SCRIPT["intro"]):
            self.play(FadeIn(title), FadeIn(subtitle), run_time=0.85)
            self.wait_until_bookmark("intro_points")
            self.play(
                FadeIn(dot_a),
                FadeIn(dot_b),
                Write(label_a),
                Write(label_b),
                run_time=0.65,
            )
            self.wait_until_bookmark("intro_route")
            self.play(Create(route_h), Create(route_v), run_time=0.95)
            self.play(Create(turn), Write(route_labels), run_time=0.65)
            self.play(Write(route_total), FadeIn(route_caption), run_time=0.7)
            self.wait(0.65)
            self.wait_until_bookmark("intro_direct")
            self.play(Create(direct), run_time=0.9)
            self.play(Write(direct_question), FadeIn(direct_caption), run_time=0.7)
            self.wait(1.45)

        self._clear_stage(run_time=0.72, blank_hold=0.22)

    # ------------------------------------------------------------------
    # Act 1 — R²: displacement, direct distance, midpoint
    # ------------------------------------------------------------------

    def _show_r2(self) -> None:
        header = self._section_title(r"Dans le plan : trois calculs à partir de A et B")
        divider = self._divider()

        plane = NumberPlane(
            x_range=[-3, 3, 1],
            y_range=[-2, 3, 1],
            x_length=5.82,  # Six units at the same 0.97 scale as the five y units.
            y_length=4.85,
            axis_config={
                "color": BLACK,
                "stroke_width": 2,
                "include_numbers": True,
                "font_size": 20,
            },
            background_line_style={
                "stroke_color": BLACK,
                "stroke_width": 1,
                "stroke_opacity": 0.38,
            },
        ).move_to(LEFT * 3.65 + DOWN * 0.35)
        plane.x_axis.numbers.set_color(BLACK)
        plane.y_axis.numbers.set_color(BLACK)

        a_xy = (-2, -1)
        b_xy = (2, 2)
        m_xy = (0, 0.5)

        a = plane.c2p(*a_xy)
        b = plane.c2p(*b_xy)
        corner = plane.c2p(b_xy[0], a_xy[1])
        midpoint = plane.c2p(*m_xy)

        dot_a = Dot(a, color=BLACK, radius=0.075)
        dot_b = Dot(b, color=BLACK, radius=0.075)
        label_a = MathTex(r"A(-2,-1)").scale(0.70).next_to(dot_a, DOWN, buff=0.10)
        label_b = MathTex(r"B(2,2)").scale(0.70).next_to(dot_b, UP + RIGHT, buff=0.10)

        component_x = DashedLine(a, corner, color=BLACK, stroke_width=3)
        component_y = DashedLine(corner, b, color=BLACK, stroke_width=3)
        component_labels = VGroup(
            MathTex(r"+4", color=BLACK).scale(0.72).next_to(component_x, DOWN, buff=0.10).shift(LEFT * 0.7),
            MathTex(r"+3", color=BLACK).scale(0.72).next_to(component_y, RIGHT, buff=0.10),
        )
        direct = Arrow(a, b, buff=0, color=ACCENT, stroke_width=6)
        direct_label = MathTex(r"\overrightarrow{AB}", color=ACCENT).scale(0.78)
        direct_label.move_to((a + b) / 2 + 0.28 * UP + 0.92 * LEFT)
        direct_label.add_background_rectangle(color=WHITE, opacity=1, buff=0.04).set_z_index(5)

        right_angle = VGroup(
            Line(corner + 0.18 * LEFT, corner + 0.18 * LEFT + 0.18 * UP, color=BLACK, stroke_width=2),
            Line(corner + 0.18 * LEFT + 0.18 * UP, corner + 0.18 * UP, color=BLACK, stroke_width=2),
        )

        displacement_label = Text("1  Déplacement", font_size=25, weight="SEMIBOLD")
        self._place_left(displacement_label, x=1.15, y=2.34)
        displacement_formula = VGroup(
            MathTex(r"\overrightarrow{AB}=B-A").scale(0.82),
            MathTex(r"=(2-(-2),\,2-(-1))").scale(0.76),
            MathTex(r"=(4,3)", color=ACCENT).scale(1.02),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.19)
        self._place_left(displacement_formula, x=1.32, y=1.23)

        route_note = VGroup(
            Text("Trajet par les axes", font_size=23, color=BLACK),
            MathTex(r"4+3=7", color=BLACK).scale(0.82),
        ).arrange(RIGHT, buff=0.25)
        self._place_left(route_note, x=1.32, y=0.05)

        distance_label = Text("2  Distance directe", font_size=25, weight="SEMIBOLD")
        self._place_left(distance_label, x=1.15, y=-0.34)
        distance_formula = VGroup(
            MathTex(r"d(A,B)=\|\overrightarrow{AB}\|").scale(0.77),
            MathTex(r"=\sqrt{4^2+3^2}").scale(0.82),
            MathTex(r"=5", color=ACCENT).scale(1.08),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        self._place_left(distance_formula, x=1.32, y=-1.42)

        warning = Text(
            "trajet 7  ≠  distance directe 5",
            font_size=23,
            color=BLACK,
        )
        self._place_left(warning, x=1.32, y=-2.72)

        self._audit_bounds(
            "r2-distance",
            header,
            divider,
            plane,
            label_a,
            label_b,
            component_labels,
            direct_label,
            displacement_label,
            displacement_formula,
            route_note,
            distance_label,
            distance_formula,
            warning,
        )
        self._audit_no_overlap(
            "r2-distance",
            displacement_label,
            displacement_formula,
            route_note,
            distance_label,
            distance_formula,
            warning,
        )

        with self.narrated(SCRIPT["r2"]):
            self.play(FadeIn(header), FadeIn(divider), run_time=0.65)
            self.play(FadeIn(plane), run_time=0.85)
            self.wait_until_bookmark("r2_a")
            self.play(FadeIn(dot_a), Write(label_a), run_time=0.65)
            self.wait_until_bookmark("r2_b")
            self.play(FadeIn(dot_b), Write(label_b), run_time=0.65)
            self.wait_until_bookmark("r2_components")
            self.play(Create(component_x), Write(component_labels[0]), run_time=0.75)
            self.play(Create(component_y), Write(component_labels[1]), run_time=0.75)
            self.play(Write(displacement_label), run_time=0.55)
            self.play(Write(displacement_formula[0]), run_time=0.75)
            self.play(Write(displacement_formula[1]), run_time=0.75)
            self.wait_until_bookmark("r2_vector")
            self.play(Create(direct), Write(direct_label), run_time=0.85)
            self.play(Write(displacement_formula[2]), run_time=0.6)
            self.wait(0.75)
            self.wait_until_bookmark("r2_route")
            self.play(FadeIn(route_note), run_time=0.6)
            self.wait(0.65)
            self.wait_until_bookmark("r2_distance")
            self.play(FadeIn(right_angle), Write(distance_label), run_time=0.65)
            self.play(Write(distance_formula[0]), run_time=0.75)
            self.play(Write(distance_formula[1]), run_time=0.75)
            self.wait_until_bookmark("r2_result")
            self.play(Write(distance_formula[2]), run_time=0.6)
            self.wait(0.85)
            self.wait_until_bookmark("r2_warning")
            self.play(FadeIn(warning), run_time=0.6)
            self.wait(1.25)

        # Keep the geometric context and replace the right column by the midpoint step.
        # Cahier MAT0339 §9.8, exercice B. Derive the average from a half-step.
        midpoint_label = Text("3  Milieu du segment", font_size=28, weight="SEMIBOLD")
        self._place_left(midpoint_label, x=1.15, y=2.22)
        midpoint_formula = VGroup(
            MathTex(r"\overrightarrow{AM}=\tfrac12\overrightarrow{AB}", font_size=38),
            MathTex(r"M=A+\tfrac12(B-A)=\tfrac{A+B}{2}", font_size=36),
            MathTex(r"M=\left(\tfrac{-2+2}{2},\tfrac{-1+2}{2}\right)=\left(0,\tfrac12\right)", font_size=36),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.36)
        self._place_left(midpoint_formula, x=1.32, y=0.40)
        equal_distance = MathTex(r"d(A,M)=d(M,B)=\tfrac52", font_size=38)
        self._place_left(equal_distance, x=1.32, y=-1.58)

        dot_m = Dot(midpoint, color=ACCENT, radius=0.085)
        label_m = MathTex(r"M\left(0,\frac12\right)", color=ACCENT).scale(0.70)
        label_m.next_to(dot_m, UP + LEFT, buff=0.12)
        label_m.add_background_rectangle(color=WHITE, opacity=1, buff=0.04).set_z_index(5)
        first_half = Line(a, midpoint, color=ACCENT, stroke_width=7)
        second_half = Line(midpoint, b, color=ACCENT, stroke_width=7)

        right_column_r2 = VGroup(
            displacement_label,
            displacement_formula,
            route_note,
            distance_label,
            distance_formula,
            warning,
        )

        self._audit_bounds(
            "r2-midpoint",
            header,
            divider,
            plane,
            label_a,
            label_b,
            dot_m,
            label_m,
            midpoint_label,
            midpoint_formula,
            equal_distance,
        )
        self._audit_no_overlap(
            "r2-midpoint",
            midpoint_label,
            midpoint_formula,
            equal_distance,
        )

        with self.narrated(SCRIPT["midpoint_r2"]):
            self.play(
                FadeOut(right_column_r2),
                FadeOut(right_angle),
                FadeOut(component_x),
                FadeOut(component_y),
                FadeOut(component_labels),
                FadeOut(direct_label),
                direct.animate.set_opacity(0.26),
                run_time=0.6,
            )
            self.wait_until_bookmark("mid_dot")
            self.play(FadeIn(dot_m), Write(label_m), run_time=0.65)
            self.play(Write(midpoint_label), run_time=0.55)
            self.play(Create(first_half), Write(midpoint_formula[0]), run_time=0.75)
            self.wait_until_bookmark("mid_formula")
            self.play(Write(midpoint_formula[1]), run_time=0.8)
            self.play(Write(midpoint_formula[2]), run_time=0.65)
            self.wait_until_bookmark("mid_equal")
            self.play(Create(second_half), Write(equal_distance), run_time=0.7)
            self.wait(1.3)

        self._clear_stage(run_time=0.72, blank_hold=0.22)

    # ------------------------------------------------------------------
    # Act 2 — R³: no new method, only a third coordinate
    # ------------------------------------------------------------------

    def _show_r3(self) -> None:
        header = self._section_title(r"Dans l'espace : exactement les mêmes étapes")
        divider = self._divider()

        origin = np.array([-4.35, -1.55, 0.0])
        x_end = self._project_3d(origin, (5.2, 0, 0))
        y_end = self._project_3d(origin, (0, 3.2, 0))
        z_end = self._project_3d(origin, (0, 0, 3.6))

        x_axis = Arrow(origin, x_end, buff=0, color=BLACK, stroke_width=3)
        y_axis = Arrow(origin, y_end, buff=0, color=BLACK, stroke_width=3)
        z_axis = Arrow(origin, z_end, buff=0, color=BLACK, stroke_width=3)
        axis_labels = VGroup(
            MathTex("x").scale(0.70).next_to(x_end, RIGHT, buff=0.08),
            MathTex("y").scale(0.70).next_to(y_end, UP + LEFT, buff=0.08),
            MathTex("z").scale(0.70).next_to(z_end, UP, buff=0.08),
        )
        perspective_note = Text("schéma en perspective", font_size=20, color=BLACK)
        perspective_note.move_to(np.array([-4.35, -2.82, 0.0]))

        a_xyz = (1, 0, 0)
        b_xyz = (4, 2, 2)
        m_xyz = (2.5, 1, 1)

        a = self._project_3d(origin, a_xyz)
        b = self._project_3d(origin, b_xyz)
        midpoint = self._project_3d(origin, m_xyz)
        step_x_end = self._project_3d(origin, (4, 0, 0))
        step_y_end = self._project_3d(origin, (4, 2, 0))

        dot_a = Dot(a, color=BLACK, radius=0.075)
        dot_b = Dot(b, color=BLACK, radius=0.075)
        label_a = MathTex(r"A(1,0,0)").scale(0.68).next_to(dot_a, DOWN, buff=0.10)
        label_b = MathTex(r"B(4,2,2)").scale(0.68).next_to(dot_b, UP + RIGHT, buff=0.10)

        step_x = Arrow(a, step_x_end, buff=0, color=BLACK, stroke_width=4)
        step_y = Arrow(step_x_end, step_y_end, buff=0, color=BLACK, stroke_width=4)
        # Keep both arrowheads distinct where the route and displacement meet at B.
        step_z = Arrow(step_y_end, b, buff=0.10, tip_length=0.18, color=BLACK, stroke_width=4)
        step_labels = VGroup(
            MathTex("3", color=BLACK).scale(0.68).next_to(step_x, DOWN, buff=0.08),
            MathTex("2", color=BLACK).scale(0.68).move_to((step_x_end + step_y_end) / 2 + 0.18 * UP),
            MathTex("2", color=BLACK).scale(0.68).next_to(step_z, RIGHT, buff=0.08),
        )

        direct = Arrow(a, b, buff=0.10, tip_length=0.18, color=ACCENT, stroke_width=5)
        direct_label = MathTex(r"\overrightarrow{AB}", color=ACCENT).scale(0.76)
        direct_label.move_to((a + b) / 2 + 0.30 * RIGHT + 0.45 * DOWN)

        displacement_label = Text("1  Déplacement", font_size=25, weight="SEMIBOLD")
        self._place_left(displacement_label, x=1.15, y=2.36)
        displacement_formula = VGroup(
            MathTex(r"\overrightarrow{AB}=B-A").scale(0.80),
            MathTex(r"=(4-1,\,2-0,\,2-0)").scale(0.73),
            MathTex(r"=(3,2,2)", color=ACCENT).scale(1.00),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        self._place_left(displacement_formula, x=1.32, y=1.28)

        route_note = VGroup(
            Text("Trajet par les axes", font_size=22, color=BLACK),
            MathTex(r"3+2+2=7", color=BLACK).scale(0.78),
        ).arrange(RIGHT, buff=0.22)
        self._place_left(route_note, x=1.32, y=0.18)

        distance_label = Text("2  Distance directe", font_size=25, weight="SEMIBOLD")
        self._place_left(distance_label, x=1.15, y=-0.24)
        distance_formula = VGroup(
            MathTex(r"d(A,B)=\sqrt{3^2+2^2+2^2}").scale(0.77),
            MathTex(r"=\sqrt{17}\approx 4{,}12", color=ACCENT).scale(0.93),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.24).scale(0.86)
        self._place_left(distance_formula, x=1.32, y=-0.97)

        midpoint_label = Text("3  Point milieu", font_size=25, weight="SEMIBOLD")
        self._place_left(midpoint_label, x=1.15, y=-1.72)
        midpoint_formula = MathTex(
            r"M=\frac{A+B}{2}=\left(\frac52,1,1\right)",
            color=ACCENT,
        ).scale(0.78)
        self._place_left(midpoint_formula, x=1.32, y=-2.40)

        dot_m = Dot(midpoint, color=ACCENT, radius=0.082)
        label_m = MathTex(r"M\left(\frac52,1,1\right)", color=ACCENT).scale(0.64)
        label_m.next_to(dot_m, RIGHT, buff=0.20).shift(DOWN * 0.30)

        self._audit_bounds(
            "r3",
            header,
            divider,
            x_axis,
            y_axis,
            z_axis,
            axis_labels,
            perspective_note,
            label_a,
            label_b,
            step_labels,
            direct_label,
            dot_m,
            label_m,
            displacement_label,
            displacement_formula,
            route_note,
            distance_label,
            distance_formula,
            midpoint_label,
            midpoint_formula,
        )
        self._audit_no_overlap(
            "r3-right-column",
            displacement_label,
            displacement_formula,
            route_note,
            distance_label,
            distance_formula,
            midpoint_label,
            midpoint_formula,
        )

        with self.narrated(SCRIPT["r3"]):
            self.play(FadeIn(header), FadeIn(divider), run_time=0.65)
            self.wait_until_bookmark("r3_xy_axes")
            self.play(
                Create(x_axis),
                Create(y_axis),
                FadeIn(axis_labels[0]),
                FadeIn(axis_labels[1]),
                run_time=0.85,
            )
            self.wait_until_bookmark("r3_z_axis")
            self.play(
                Create(z_axis),
                FadeIn(axis_labels[2]),
                FadeIn(perspective_note),
                run_time=0.75,
            )
            self.wait_until_bookmark("r3_a")
            self.play(FadeIn(dot_a), Write(label_a), run_time=0.65)
            self.wait_until_bookmark("r3_b")
            self.play(FadeIn(dot_b), Write(label_b), run_time=0.65)
            self.wait_until_bookmark("r3_components")
            self.play(Create(step_x), Write(step_labels[0]), run_time=0.7)
            self.play(Create(step_y), Write(step_labels[1]), run_time=0.7)
            self.play(Create(step_z), Write(step_labels[2]), run_time=0.7)
            self.play(Write(displacement_label), run_time=0.5)
            self.play(Write(displacement_formula[0]), run_time=0.7)
            self.play(Write(displacement_formula[1]), run_time=0.75)
            self.wait_until_bookmark("r3_vector")
            self.play(Create(direct), Write(direct_label), run_time=0.85)
            self.play(Write(displacement_formula[2]), run_time=0.6)
            self.wait(0.7)
            self.wait_until_bookmark("r3_route")
            self.play(FadeIn(route_note), run_time=0.6)
            self.wait(0.65)
            self.wait_until_bookmark("r3_distance")
            self.play(Write(distance_label), run_time=0.5)
            self.play(Write(distance_formula[0]), run_time=0.8)
            self.play(Write(distance_formula[1]), run_time=0.7)
            self.wait(0.8)
            self.wait_until_bookmark("r3_mid")
            self.play(
                FadeOut(step_x),
                FadeOut(step_y),
                FadeOut(step_z),
                FadeOut(step_labels),
                FadeOut(direct_label),
                direct.animate.set_opacity(0.30),
                run_time=0.55,
            )
            self.play(FadeIn(dot_m), Write(label_m), run_time=0.65)
            self.play(Write(midpoint_label), run_time=0.5)
            self.play(Write(midpoint_formula), run_time=0.75)
            self.wait(1.45)

        self._clear_stage(run_time=0.72, blank_hold=0.22)

    # ------------------------------------------------------------------
    # Act 3 — Stable reusable method
    # ------------------------------------------------------------------

    def _show_summary(self) -> None:
        self._finish_lesson()
