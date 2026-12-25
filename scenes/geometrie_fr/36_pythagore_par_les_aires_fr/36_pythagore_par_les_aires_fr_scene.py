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
    UL,
    UP,
    WHITE,
    Arc,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    MathTex,
    Polygon,
    RightAngle,
    Square,
    Text,
    Transform,
    TransformMatchingTex,
    VGroup,
    Write,
)
from manim_voiceover import VoiceoverScene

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
from tools.teaching_voiceover import TeachingAzureService as AzureService

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

CHAPTERS = ('Préparer le triangle et l’identité', 'Construire la figure', 'Comparer les aires')

# Short aliases — used throughout the script list below.
A, B, C, PLUS = tts.A, tts.B, tts.C, tts.PLUS

script = [
    # [0]
    "Comment retrouver la relation de Pythagore en calculant une même aire de deux façons ?",

    # [1]
    f"On part d'un triangle rectangle. <bookmark mark='triangle_drawn'/> "
    f"Les côtés de l’angle droit mesurent {A} et {B}. <bookmark mark='triangle_labels'/> "
    f"Et son hypoténuse est {C}.",

    # [2]
    "Rappel algébrique. <break time='120ms'/> <bookmark mark='algebra_identity'/> "
    f"On écrit : {A} {PLUS} {B}, le tout au carré, vaut {A} au carré {PLUS} deux fois {A} fois {B} {PLUS} {B} au carré. "
    "<bookmark mark='algebra_transition'/>",

    # [3]
    f"Construisons maintenant un grand carré. <bookmark mark='square_draw'/> "
    f"Son côté vaut {A} {PLUS} {B}.",

    # [4]
    "On place quatre triangles rectangles identiques dans le grand carré. <bookmark mark='triangles_in'/> "
    f"Les quatre côtés du quadrilatère central sont des hypoténuses de longueur {C}. "
    "<bookmark mark='center_square'/> Mais pourquoi ses angles sont-ils droits ? "
    "<bookmark mark='angles'/> Au sommet du bas, on retrouve les deux angles aigus "
    "du triangle rectangle. Ensemble, ils font quatre-vingt-dix degrés. "
    "<bookmark mark='right_angle'/> Sur les cent quatre-vingts degrés de l’angle plat, "
    "il reste donc quatre-vingt-dix degrés au centre. Le même raisonnement vaut aux quatre sommets. "
    "On a bien un carré. <bookmark mark='ab_labels'/> "
    f"Chacun des côtés du grand carré se décompose en deux segments de longueurs {A} et {B}.",

    # [5]
    "Comptons les aires. <bookmark mark='area_big'/> "
    f"Pour le grand carré, on élève la somme de {A} et {B} au carré. "
    f"<bookmark mark='area_triangles'/> Chaque triangle a pour aire {A} fois {B} divisé par deux. "
    f"Les quatre réunis ont donc pour aire deux fois {A} fois {B}. "
    f"<bookmark mark='area_center'/> Enfin, le carré central a pour côté {C}, donc pour aire {C} au carré. "
    "<bookmark mark='area_identity'/> "
    f"On obtient : {A} {PLUS} {B}, le tout au carré, égal deux fois {A} fois {B} {PLUS} {C} au carré. "
    "<bookmark mark='scene4_end'/>",

    # [6]
    f"En comparant les deux égalités, les termes deux fois {A} fois {B} s'annulent. <bookmark mark='compare_lines'/> "
    f"Il reste {C} au carré égal {A} au carré {PLUS} {B} au carré. <bookmark mark='reduced_formula'/> "
    "C’est le théorème de Pythagore. Dans un triangle rectangle, le carré de l’hypoténuse "
    "est égal à la somme des carrés des deux autres côtés.",
]


@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


class PythagoreAireFR(VoiceoverScene):
    capsule_protocol = True

    def _setup_voiceover(self) -> None:
        self._voiceover_enabled = False
        if load_dotenv is not None:
            load_dotenv()
        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
            print("[voiceover] MANIM_DISABLE_VOICEOVER set. Rendering without narration.")
            return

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
    def narrated(self, text: str):
        if self._voiceover_enabled:
            with self.voiceover(text=tts.ssml(text), subcaption=tts.strip_ssml(text)) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    def wait_until_bookmark(self, mark: str) -> None:
        if self._voiceover_enabled:
            super().wait_until_bookmark(mark)

    def _right_angle_marker(self, vertex, size: float = 0.2, color=BLACK) -> VGroup:
        p1 = vertex + RIGHT * size
        p2 = p1 + UP * size
        p3 = vertex + UP * size
        return VGroup(
            Line(p1, p2, color=color, stroke_width=2),
            Line(p2, p3, color=color, stroke_width=2),
        )

    def _segment_label(self, p1, p2, text: str, offset, color=BLACK) -> MathTex:
        label = MathTex(text, color=color).scale(0.78)
        label.move_to((p1 + p2) / 2 + offset)
        return label

    def right_triangle(self):
        """Cahier 15.1 A. Recover a length before finding the acute angles."""
        heading = capsule_heading("Un triangle de côtés 5, 13 et… ?")
        vertex = LEFT * 5.6 + DOWN * 1.1
        top = vertex + UP * 2
        tip = vertex + RIGHT * 4.8
        diagram = VGroup(
            Polygon(vertex, top, tip, color=BLACK, stroke_width=3),
            self._right_angle_marker(vertex, size=0.24),
            self._segment_label(vertex, top, "5", LEFT * 0.3),
            self._segment_label(vertex, tip, "x", DOWN * 0.32),
            self._segment_label(top, tip, "13", UP * 0.4),
        )
        angle = VGroup(
            Arc(arc_center=tip, radius=0.72, start_angle=PI - np.arctan2(5, 12),
                angle=np.arctan2(5, 12), color=BLACK),
            MathTex(r"\alpha", color=BLACK, font_size=33).move_to(tip + LEFT * 1.34 + UP * 0.26),
            MathTex(r"\beta", color=BLACK, font_size=33).move_to(top + RIGHT * 0.36 + DOWN * 0.6),
        )
        rows = VGroup(*(MathTex(line, color=BLACK, font_size=37) for line in (
            r"x^2+5^2=13^2",
            r"x^2=169-25=144",
            r"x=\sqrt{144}=12<13",
            r"\alpha=\arcsin(5/13)\approx22{,}62^\circ",
            r"\beta=90^\circ-\alpha\approx67{,}38^\circ",
        ))).arrange(DOWN, buff=0.48).move_to(RIGHT * 3 + DOWN * 0.25)
        assert_card_fits(VGroup(heading, diagram, angle, rows))
        self.play(FadeIn(heading), FadeIn(diagram), run_time=0.6)
        with self.narrated(
            "Le côté de longueur treize est en face de l’angle droit. C’est l’hypoténuse. "
            "Comment retrouver le côté manquant ?"
        ):
            self.wait(3)
        self.wait(4)
        self.play(FadeIn(rows[0]), run_time=0.5)
        with self.narrated(
            f"Le carré construit sur l’hypoténuse a la même aire que les deux autres réunis. "
            f"On écrit donc {tts.char('x')} au carré plus cinq au carré égale treize au carré."
        ):
            self.wait(3)
        self.play(FadeIn(rows[1]), run_time=0.5)
        with self.narrated(
            "En soustrayant vingt-cinq de cent soixante-neuf, il reste cent quarante-quatre. "
            "C’est une aire. Quelle longueur lui correspond ?"
        ):
            self.wait(3)
        self.wait(3)
        self.play(FadeIn(rows[2]), run_time=0.5)
        with self.narrated(
            "Une longueur est positive. On retient donc douze. Vérifions que treize reste le plus grand côté."
        ):
            self.wait(3)
        self.play(FadeIn(angle), run_time=0.5)
        with self.narrated(
            "Pour trouver les angles aigus, repérez le côté opposé à l’angle alpha. Il mesure cinq."
        ):
            self.wait(3)
        self.play(FadeIn(rows[3]), run_time=0.5)
        with self.narrated(
            "Son sinus vaut cinq sur treize. En mode degrés, l’arcsinus donne environ "
            "vingt-deux virgule soixante-deux degrés."
        ):
            self.wait(3)
        self.play(FadeIn(rows[4]), run_time=0.5)
        with self.narrated(
            "Les angles aigus sont complémentaires. En retranchant alpha de quatre-vingt-dix degrés, "
            "on trouve environ soixante-sept virgule trente-huit degrés pour bêta."
        ):
            self.wait(4)

    def construct(self):
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, 'Pythagore par les aires', 'Comparer deux calculs d’aire\npour établir la relation de Pythagore.', narration=self.narrated)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons préparer le triangle et l’identité à démontrer, construire la figure, puis comparer les aires.', narration=self.narrated)

        accent = BLACK

        a_len = 2.8
        b_len = 1.8
        side_len = a_len + b_len

        # -------------------------
        # Geometric setup: one right triangle.
        # -------------------------
        ref_corner = LEFT * (a_len / 2) + DOWN * (b_len / 2)
        ref_p0 = ref_corner
        ref_p1 = ref_corner + RIGHT * a_len
        ref_p2 = ref_corner + UP * b_len

        ref_triangle = Polygon(
            ref_p0,
            ref_p1,
            ref_p2,
            color=BLACK,
            stroke_width=3,
            fill_opacity=0,
        )
        ref_label_a = MathTex("a", color=BLACK).scale(0.85).next_to(Line(ref_p0, ref_p1), DOWN, buff=0.08)
        ref_label_b = MathTex("b", color=BLACK).scale(0.85).next_to(Line(ref_p0, ref_p2), LEFT, buff=0.08)
        ref_label_c = MathTex("c", color=BLACK).scale(0.85)
        ref_label_c.move_to((ref_p1 + ref_p2) / 2 + np.array([0.22, 0.30, 0.0]))
        ref_right_angle = self._right_angle_marker(ref_p0, size=0.22, color=BLACK)
        question = capsule_heading("Une aire, deux calculs")
        with self.narrated(script[0]):
            self.play(FadeIn(question), run_time=0.5)
            self.play(Create(ref_triangle), run_time=1.3)
        with self.narrated(script[1]):
            self.play(Create(ref_right_angle), run_time=0.6)
            self.wait_until_bookmark("triangle_drawn")
            self.play(FadeIn(ref_label_a), FadeIn(ref_label_b), run_time=0.8)
            self.wait_until_bookmark("triangle_labels")
            self.play(FadeIn(ref_label_c), run_time=0.6)
            self.wait(1.2)

        # -------------------------
        # Scene 1 - algebra identity
        # -------------------------
        algebra_identity = MathTex(
            r"(a+b)^2 = a^2 + 2ab + b^2",
            color=BLACK,
        ).scale(1.45)
        with self.narrated(script[2]):
            self.play(
                FadeOut(VGroup(ref_label_a, ref_label_b, ref_label_c, ref_right_angle, ref_triangle)),
                run_time=0.7,
            )
            self.wait_until_bookmark("algebra_identity")
            self.play(Write(algebra_identity), run_time=1.7)
            self.wait(1.5)
            self.wait_until_bookmark("algebra_transition")
            self.play(FadeOut(algebra_identity), FadeOut(question), run_time=0.8)

        # -------------------------
        # Scene 2 - big square
        # -------------------------
        play_chapter_outline(self, CHAPTERS, 1, 'Plaçons quatre triangles identiques dans un carré.', narration=self.narrated)
        big_square = Square(
            side_length=side_len,
            color=BLACK,
            stroke_width=3,
        ).move_to(RIGHT * 1.9 + DOWN * 0.1)

        side_label_bottom = MathTex("a+b", color=BLACK).scale(0.95).next_to(big_square, DOWN, buff=0.18)
        side_label_right = MathTex("a+b", color=BLACK).scale(0.95).rotate(PI / 2).next_to(big_square, RIGHT, buff=0.22)

        with self.narrated(script[3]):
            self.play(Create(big_square), run_time=1.9)
            self.wait_until_bookmark("square_draw")
            self.play(Write(side_label_bottom), Write(side_label_right), run_time=1.0)
            self.wait(1.2)

        # Core geometry points for 4 triangles + center square.
        sq_center = big_square.get_center()
        bl = sq_center + np.array([-side_len / 2, -side_len / 2, 0.0])
        br = sq_center + np.array([side_len / 2, -side_len / 2, 0.0])
        tr = sq_center + np.array([side_len / 2, side_len / 2, 0.0])
        tl = sq_center + np.array([-side_len / 2, side_len / 2, 0.0])

        bottom_split = bl + RIGHT * a_len
        right_split = br + UP * a_len
        top_split = tl + RIGHT * b_len
        left_split = bl + UP * b_len

        target_triangles = VGroup(
            Polygon(bl, bottom_split, left_split, color=BLACK, stroke_width=3, fill_opacity=0),
            Polygon(br, right_split, bottom_split, color=BLACK, stroke_width=3, fill_opacity=0),
            Polygon(tr, top_split, right_split, color=BLACK, stroke_width=3, fill_opacity=0),
            Polygon(tl, left_split, top_split, color=BLACK, stroke_width=3, fill_opacity=0),
        )

        center_square = Polygon(
            bottom_split,
            right_split,
            top_split,
            left_split,
            color=accent,
            stroke_width=3,
        )
        center_square.set_fill(accent, opacity=0.1)

        center_right_angle = RightAngle(
            Line(bottom_split, right_split),
            Line(bottom_split, left_split),
            length=0.18,
            color=accent,
        )

        c_side_label = MathTex("c", color=accent).scale(0.9)
        c_side_label.move_to((bottom_split + right_split) / 2 + 0.24 * UL)

        # The two acute angles and the central angle form a straight angle.
        alpha = np.arctan2(b_len, a_len)
        beta = PI / 2 - alpha
        adjacent = VGroup(
            Arc(arc_center=bottom_split, radius=0.65, start_angle=PI - alpha,
                angle=alpha, color=BLACK),
            Arc(arc_center=bottom_split, radius=0.65, start_angle=0, angle=beta, color=BLACK),
            MathTex(r"\alpha", font_size=32, color=BLACK).move_to(bottom_split + LEFT * 1.04 + UP * 0.28),
            MathTex(r"\beta", font_size=32, color=BLACK).move_to(bottom_split + RIGHT * 0.94 + UP * 0.47),
            MathTex(r"\alpha+\beta=90^\circ", color=BLACK, font_size=40).move_to(LEFT * 3.7 + UP * 0.5),
        )
        difference = MathTex(r"180^\circ-90^\circ=90^\circ", color=BLACK, font_size=40)
        difference.move_to(LEFT * 3.7 + DOWN * 0.5)

        ab_labels = VGroup(
            self._segment_label(bl, bottom_split, "a", 0.22 * DOWN),
            self._segment_label(bottom_split, br, "b", 0.22 * DOWN),
            self._segment_label(br, right_split, "a", 0.22 * RIGHT),
            self._segment_label(right_split, tr, "b", 0.22 * RIGHT),
            self._segment_label(tl, top_split, "b", 0.22 * UP),
            self._segment_label(top_split, tr, "a", 0.22 * UP),
            self._segment_label(bl, left_split, "b", 0.22 * LEFT),
            self._segment_label(left_split, tl, "a", 0.22 * LEFT),
        )

        # -------------------------
        # Scene 3 - pack 4 triangles
        # -------------------------
        with self.narrated(script[4]):
            self.play(LaggedStart(*[Create(t) for t in target_triangles], lag_ratio=0.12), run_time=2.5)
            self.wait_until_bookmark("triangles_in")
            self.play(Create(center_square), FadeIn(c_side_label), run_time=1.5)
            self.wait_until_bookmark("center_square")
            self.wait_until_bookmark("angles")
            self.play(FadeIn(adjacent), run_time=0.8)
            self.wait_until_bookmark("right_angle")
            self.play(Create(center_right_angle), FadeIn(difference), run_time=0.8)
            self.wait(2)
            self.wait_until_bookmark("ab_labels")
            self.play(FadeOut(adjacent), FadeOut(difference), FadeOut(side_label_bottom),
                      FadeOut(side_label_right), run_time=0.55)
            self.play(LaggedStart(*[FadeIn(lbl) for lbl in ab_labels], lag_ratio=0.05), run_time=1.8)
            self.wait(1.2)

        # -------------------------
        # Scene 4 - area counting
        # -------------------------
        play_chapter_outline(self, CHAPTERS, 2, 'Comptons la même aire de deux façons.', narration=self.narrated, preserve_content=True)
        area_name_big = Text("Grand carré", color=BLACK, font_size=30)
        area_name_triangles = Text("4 triangles", color=BLACK, font_size=30)
        area_name_center = Text("Carré central", color=BLACK, font_size=30)

        area_colon_big = Text(":", color=BLACK, font_size=34)
        area_colon_triangles = Text(":", color=BLACK, font_size=34)
        area_colon_center = Text(":", color=BLACK, font_size=34)

        area_big = MathTex(r"(a+b)^2", color=BLACK).scale(0.95)
        area_triangles = MathTex(r"4\times\frac{ab}{2}=2ab", color=BLACK).scale(0.95)
        area_center = MathTex(r"c^2", color=accent).scale(0.95)

        area_label_col = VGroup(area_name_big, area_name_triangles, area_name_center).arrange(
            DOWN, aligned_edge=LEFT, buff=0.3
        )
        area_colon_col = VGroup(area_colon_big, area_colon_triangles, area_colon_center)
        area_colon_col.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        area_colon_col.next_to(area_label_col, RIGHT, buff=0.12)
        area_formula_col = VGroup(area_big, area_triangles, area_center)
        area_formula_col.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        area_formula_col.next_to(area_colon_col, RIGHT, buff=0.18)

        # Keep the spacing established from the full formula heights, including
        # the fraction; shorter text labels must not collapse those row gaps.
        for idx in range(3):
            area_label_col[idx].set_y(area_formula_col[idx].get_y())
            area_colon_col[idx].set_y(area_formula_col[idx].get_y())

        area_rows = VGroup(area_label_col, area_colon_col, area_formula_col)
        area_rows.next_to(big_square, LEFT, buff=0.65)
        area_rows.align_to(big_square, UP)
        area_rows.shift(DOWN * 0.45)

        geom_identity = MathTex(r"(a+b)^2 = 2ab + c^2", color=BLACK).scale(1.02)
        geom_identity.next_to(area_rows, DOWN, aligned_edge=LEFT, buff=0.5)
        geom_identity.set_color_by_tex("c^2", accent)

        with self.narrated(script[5]):
            self.wait_until_bookmark("area_big")
            self.play(
                Write(area_name_big),
                FadeIn(area_colon_big, shift=RIGHT * 0.08),
                Write(area_big),
                run_time=1.0,
            )
            self.wait_until_bookmark("area_triangles")
            self.play(
                Write(area_name_triangles),
                FadeIn(area_colon_triangles, shift=RIGHT * 0.08),
                Write(area_triangles),
                run_time=1.2,
            )
            self.wait_until_bookmark("area_center")
            self.play(
                Write(area_name_center),
                FadeIn(area_colon_center, shift=RIGHT * 0.08),
                run_time=0.55,
            )
            self.play(Write(area_center), run_time=0.9)
            self.wait_until_bookmark("area_identity")
            self.play(Write(geom_identity), run_time=1.4)
            self.wait_until_bookmark("scene4_end")

        # -------------------------
        # Scene 5 - match and conclude
        # -------------------------
        algebra_line = MathTex(r"(a+b)^2 = a^2 + 2ab + b^2", color=BLACK).scale(0.92)
        algebra_line.next_to(geom_identity, UP, aligned_edge=LEFT, buff=0.55)
        geom_line_target = MathTex(r"(a+b)^2 = 2ab + c^2", color=BLACK).scale(0.92)
        geom_line_target.move_to(geom_identity)
        geom_line_target.set_color_by_tex("c^2", accent)

        reduced_formula = MathTex(r"c^2 = a^2 + b^2", color=BLACK).scale(1.08)
        reduced_formula.move_to((algebra_line.get_center() + geom_identity.get_center()) / 2 + DOWN * 0.08)

        final_formula = MathTex(r"c^2 = a^2 + b^2", color=BLACK).scale(1.9)
        final_formula.move_to(DOWN * 0.2)
        with self.narrated(script[6]):
            self.play(
                FadeOut(area_rows),
                run_time=0.55,
            )
            self.play(
                Transform(geom_identity, geom_line_target),
                Write(algebra_line),
                run_time=1.25,
            )
            self.wait_until_bookmark("compare_lines")

            self.play(
                FadeOut(algebra_line, shift=UP * 0.1),
                FadeOut(geom_identity, shift=DOWN * 0.1),
                FadeIn(reduced_formula, scale=0.95),
                run_time=1.2,
            )
            self.wait(1.8)
            self.wait_until_bookmark("reduced_formula")
            self.play(
                FadeOut(
                    VGroup(
                        big_square,
                        target_triangles,
                        ab_labels,
                        center_square,
                        center_right_angle,
                        c_side_label,
                    )
                ),
            )
            self.play(TransformMatchingTex(reduced_formula, final_formula), run_time=1.4)
            self.wait(2)
        clear_lesson_content(self)
        self.right_triangle()
        play_lesson_closing(
            self, 'Pythagore par les aires', ('Le grand carré a pour aire (a + b)².', 'Quatre triangles ont pour aire totale 2ab.', 'Le carré restant donne c² = a² + b².'),
            r'\text{Hypoténuse }17,\qquad\text{autres côtés }15\ \text{ et }\ x',
            'Trouvez la longueur manquante dans ce triangle rectangle.',
            recap_spoken=(
                'En résumé, le côté du grand carré est la somme des deux côtés de l’angle droit. Soustrayez '
                'de son aire celle des quatre triangles. L’aire du carré restant montre que le carré de '
                'l’hypoténuse est la somme des carrés des deux autres côtés.'
            ),
            practice_spoken=(
                'Dans un autre triangle rectangle, l’hypoténuse mesure dix-sept et un des deux '
                'autres côtés mesure quinze. Quelle longueur manque-t-il ?'
            ),
            solution=PracticeSolution(
                formula=r'x^2=17^2-15^2=289-225=64\qquad x=8',
                insight='Une longueur est positive. On écarte la solution −8.',
                spoken=(
                    'Au carré de dix-sept, retranchons le carré de quinze. '
                    'Deux cent quatre-vingt-neuf moins deux cent vingt-cinq donne soixante-quatre. '
                    'La longueur cherchée vaut donc huit.'
                ),
            ),
            narration=self.narrated,
        )
