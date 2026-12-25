import os
from contextlib import contextmanager
from dataclasses import dataclass

from manim import (
    BLACK,
    DOWN,
    DR,
    LEFT,
    ORIGIN,
    RIGHT,
    UL,
    UP,
    WHITE,
    Axes,
    Create,
    Dot,
    DrawBorderThenFill,
    FadeIn,
    FadeOut,
    MathTex,
    Rectangle,
    Scene,
    Square,
    SurroundingRectangle,
    Tex,
    Text,
    VGroup,
    Write,
    config,
    there_and_back,
)

import tools.tts as tts
from tools.teaching_chapters import (
    PracticeSolution,
    capsule_heading,
    play_chapter_outline,
    play_formula_steps,
    play_lesson_closing,
    play_lesson_opening,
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

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


ET = tts.ET  # used in narration strings below



@dataclass
class _NoVoiceTracker:
    duration: float = 0.0



# Authored lesson navigation; stable catalogue identity: completer_le_carre.
LESSON_TITLE = 'Compléter le carré'
LESSON_OBJECTIVE = 'Passer à la forme canonique\net comprendre la résolution quadratique.'
CHAPTERS = ('Construire le carré', 'Traduire en algèbre', 'Lire la forme canonique', 'Résoudre une équation')
CHAPTER_CUES = ('Dans cette capsule, nous allons construire un carré, traduire la figure en algèbre, lire la forme canonique, puis résoudre une équation.', 'Traduisons la construction en égalités algébriques.', 'Lisons le sommet dans la forme canonique.', 'Utilisons enfin le carré complété pour résoudre.')
RECAP = ('Ajouter puis retrancher la même quantité.', 'La forme canonique révèle le sommet.', 'Dans les réels, vérifier le discriminant avant la racine.')
PRACTICE_TEX = r'f(x)=2x^2-8x+5=2(x-2)^2+k'
PRACTICE_TASK = 'Trouvez la constante manquante et le sommet.'

class CompleteTheSquare(VoiceoverScene if VoiceoverScene is not None else Scene):
    capsule_protocol = True


    # ------------------------------------------------------------------
    # Boilerplate: pacing + voiceover (same pattern as other scenes)
    # ------------------------------------------------------------------
    def _setup_pacing(self):
        try:
            self.pace_factor = max(float(os.getenv("PACE_FACTOR", "1.2")), 0.1)
        except ValueError:
            self.pace_factor = 1.2

    def _paced_time(self, s: float) -> float:
        return s * self.pace_factor

    def play_paced(self, *args, run_time: float | None = None, **kwargs):
        if run_time is not None:
            kwargs["run_time"] = self._paced_time(run_time)
        self.play(*args, **kwargs)

    def wait_paced(self, s: float):
        self.wait(self._paced_time(s))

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
    def narrated(self, text: str):
        if self._voiceover_enabled:
            with self.voiceover(text=tts.ssml(text), subcaption=tts.strip_ssml(text)) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    # ------------------------------------------------------------------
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
                'En résumé, pour compléter le carré, ajoutez et retranchez la même quantité. La forme '
                'canonique permet de lire le sommet. Avant de calculer les racines réelles, vérifiez le signe '
                'du discriminant.'
            ),
            practice_spoken=(
                'Développez le carré sur la droite de l’égalité. Quelle constante manque pour '
                'retrouver la fonction donnée ? Déduisez-en le sommet.'
            ),
            solution=PracticeSolution(
                formula=r'2(x-2)^2=2x^2-8x+8\quad\Longrightarrow\quad k=5-8=-3',
                insight='Le sommet est (2, −3). Le minimum vaut −3.',
                spoken=(
                    'En développant le carré puis en doublant, on obtient huit comme terme constant. '
                    'Pour retrouver cinq, il faut soustraire trois. Le minimum vaut donc moins trois '
                    'et il est atteint pour x égal à deux.'
                ),
            ),
            narration=self._card_narration,
        )

    def construct(self):
        self.camera.background_color = WHITE
        self._setup_pacing()
        self._setup_voiceover()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._card_narration)
        self._chapter(0)

        self._scene1_hook()
        self._scene2_geometry()
        self._chapter(1)
        self._scene3_algebra()
        self._chapter(2)
        self._scene4_vertex_form()
        self._workbook_example()
        self._chapter(3)
        self._scene5_quadratic_formula()
        self._close_lesson()

    # ==================================================================
    # SCÈNE 1 — Accroche : la forme standard cache tout
    # ==================================================================
    def _scene1_hook(self):
        # Show standard form — looks opaque
        eq_standard = MathTex(r"f(x) = x^2 + 6x + 2", font_size=56).to_edge(UP, buff=0.6)
        question = Text("Où est le sommet ? Où sont les racines ?", font_size=30, color=BLACK).next_to(eq_standard, DOWN, buff=0.5)

        with self.narrated(
            f"Prenons {tts.char('f')} de {tts.X} égale {tts.X} au carré plus six {tts.X} plus deux. "
            "Comment lire les coordonnées du sommet à partir de cette forme développée ?"
        ) as _:
            self.play_paced(Write(eq_standard), run_time=1.5)
            self.play_paced(FadeIn(question), run_time=0.8)
            self.wait_paced(1.2)

        # Draw the parabola quickly to show the shape exists
        axes = Axes(
            x_range=[-7, 2, 1], y_range=[-8, 10, 2],
            x_length=7, y_length=5,
            tips=False,
            axis_config={"color": BLACK, "stroke_width": 1.5},
        ).to_edge(DOWN, buff=0.5)
        parabola = axes.plot(lambda x: x**2 + 6*x + 2, x_range=[-6.8, 0.8], color=BLACK, stroke_width=3)

        with self.narrated(
            "Le graphe suggère deux racines et un sommet sous l’axe horizontal. "
            "Pour trouver leurs valeurs exactes, transformons l’expression à l’aide d’un dessin."
        ) as _:
            self.play_paced(Create(axes), run_time=1.0)
            self.play_paced(Create(parabola), run_time=1.8)
            self.wait_paced(1.5)

        self.play_paced(FadeOut(VGroup(eq_standard, question, axes, parabola)), run_time=1.0)

    # ==================================================================
    # SCÈNE 2 — Détour géométrique : l'aire et le coin manquant
    # ==================================================================
    def _scene2_geometry(self):
        geo_title = capsule_heading("Construire le carré", y=3.18)

        with self.narrated("Voici l'idée géométrique. On va construire des formes.") as _:
            self.play_paced(FadeIn(geo_title), run_time=0.8)

        # --- Big square x² ---
        sq_size = 2.6
        sq = Square(side_length=sq_size, color=BLACK, fill_color=BLACK, fill_opacity=0.25, stroke_width=3)
        sq.move_to(LEFT * 2.8 + UP * 0.6)
        sq_label = MathTex(r"x^2", font_size=40, color=BLACK).move_to(sq.get_center())
        side_label_x1 = MathTex(r"x", font_size=32, color=BLACK).next_to(sq, UP, buff=0.15)
        side_label_x2 = MathTex(r"x", font_size=32, color=BLACK).next_to(sq, LEFT, buff=0.15)

        with self.narrated(
            f"Pour le dessin, choisissons une longueur {tts.X} strictement positive. "
            f"Le carré de côté {tts.X} a pour aire {tts.X} au carré."
        ) as _:
            self.play_paced(DrawBorderThenFill(sq), run_time=1.2)
            self.play_paced(Write(sq_label), Write(side_label_x1), Write(side_label_x2), run_time=0.8)
            self.wait_paced(0.8)

        # --- Rectangle bx = 6x, split into two halves of 3x ---
        b = 6
        half_b = b / 2  # 3
        rect_h = sq_size          # height matches x
        rect_w = sq_size * (half_b / b) * 1.5   # visual width for b/2 strip

        rect_right = Rectangle(
            width=rect_w, height=rect_h,
            color=BLACK, fill_color=BLACK, fill_opacity=0.25, stroke_width=3,
        ).next_to(sq, RIGHT, buff=0)

        rect_bottom = Rectangle(
            width=rect_h, height=rect_w,
            color=BLACK, fill_color=BLACK, fill_opacity=0.25, stroke_width=3,
        ).next_to(sq, DOWN, buff=0)

        rect_right_label = MathTex(r"3x", font_size=32, color=BLACK).move_to(rect_right.get_center())
        rect_bottom_label = MathTex(r"3x", font_size=32, color=BLACK).move_to(rect_bottom.get_center())
        side_3_r = MathTex(r"3", font_size=28, color=BLACK).next_to(rect_right, UP, buff=0.12)
        side_3_b = MathTex(r"3", font_size=28, color=BLACK).next_to(rect_bottom, LEFT, buff=0.12)

        with self.narrated(
            f"Six {tts.X} est l’aire d’un rectangle de côtés six et {tts.X}. "
            f"On le coupe en deux rectangles de côtés trois et {tts.X}, "
            "et on en place un à droite du carré, un en dessous."
        ) as _:
            self.play_paced(DrawBorderThenFill(rect_right), run_time=0.9)
            self.play_paced(Write(rect_right_label), Write(side_3_r), run_time=0.5)
            self.play_paced(DrawBorderThenFill(rect_bottom), run_time=0.9)
            self.play_paced(Write(rect_bottom_label), Write(side_3_b), run_time=0.5)
            self.wait_paced(0.8)

        # Label the total area of the visible L-shaped figure.
        area_note = MathTex(r"x^2 + 6x", font_size=42).move_to(RIGHT * 3.45 + DOWN * 0.35)
        area_note_label = Text("Aire avant l’ajout du coin", font_size=27).next_to(area_note, UP, buff=0.3)

        with self.narrated(
            f"L’aire totale de cette forme en équerre vaut {tts.X} au carré plus six {tts.X}."
        ) as _:
            self.play_paced(FadeIn(area_note_label), Write(area_note), run_time=0.9)
            self.wait_paced(0.8)

        # --- The missing corner (bottom-right of sq, aligned with rect_right) ---
        corner = Square(
            side_length=rect_w,
            color=BLACK, fill_color=BLACK, fill_opacity=0.35, stroke_width=3,
        ).next_to(sq, DOWN, buff=0).align_to(rect_right, LEFT)

        corner_label = MathTex(r"3^2 = 9", font_size=30, color=BLACK).move_to(corner.get_center())
        corner_q = MathTex(r"?", font_size=48, color=BLACK).move_to(corner.get_center())

        with self.narrated(
            "Il manque un coin ! Un petit carré de côté trois, dans le coin en bas à droite. "
            "Si on le rajoute, la forme entière devient un grand carré parfait."
        ) as _:
            self.play_paced(FadeIn(corner_q, scale=0.5), run_time=0.6)
            self.play_paced(corner_q.animate.scale(1.3), rate_func=there_and_back, run_time=0.7)
            self.play_paced(FadeOut(area_note), FadeOut(area_note_label), run_time=0.4)
            self.play_paced(DrawBorderThenFill(corner), FadeOut(corner_q), run_time=1.0)
            self.play_paced(Write(corner_label), run_time=0.6)
            self.wait_paced(0.6)

        # Show the completed big square with side (x+3)
        big_sq_side = sq_size + rect_w
        big_sq_outline = Square(
            side_length=big_sq_side,
            color=BLACK, stroke_width=3, fill_opacity=0,
        ).align_to(sq, UL)
        big_side_label = MathTex(r"x + 3", font_size=32).next_to(big_sq_outline, DOWN, buff=0.2)
        big_side_label2 = MathTex(r"x + 3", font_size=32).next_to(big_sq_outline, RIGHT, buff=0.2)

        completed_eq = MathTex(
            r"\begin{gathered}x^2 + 6x + 9\\=(x+3)^2\end{gathered}",
            font_size=44, color=BLACK,
        ).move_to(RIGHT * 3.45 + DOWN * 0.35)

        with self.narrated(
            f"Le grand carré a pour côté {tts.X} plus trois. Son aire vaut donc le carré de cette somme. "
            "En développant, on vérifie que cette identité reste vraie pour tout réel, même négatif."
        ) as _:
            self.play_paced(Create(big_sq_outline), run_time=0.8)
            self.play_paced(Write(big_side_label), Write(big_side_label2), run_time=0.7)
            self.play_paced(Write(completed_eq), run_time=1.2)
            self.wait_paced(1.5)

        geo_group = VGroup(
            geo_title, sq, sq_label, side_label_x1, side_label_x2,
            rect_right, rect_right_label, side_3_r,
            rect_bottom, rect_bottom_label, side_3_b,
            corner, corner_label,
            big_sq_outline, big_side_label, big_side_label2,
            completed_eq,
        )
        self.play_paced(FadeOut(geo_group), run_time=1.2)

    # ==================================================================
    # SCÈNE 3 — Traduction algébrique
    # ==================================================================
    def _scene3_algebra(self):
        alg_title = capsule_heading("Traduction algébrique", y=3.18)

        with self.narrated("Maintenant, traduisons ce geste géométrique en algèbre.") as _:
            self.play_paced(FadeIn(alg_title), run_time=0.7)

        # Step by step: x² + 6x + 2
        step0 = MathTex(r"x^2 + 6x + 2", font_size=52).shift(UP * 2.2)

        with self.narrated(f"On part de {tts.X} au carré plus six {tts.X} plus deux.") as _:
            self.play_paced(Write(step0), run_time=1.2)
            self.wait_paced(0.6)

        # Add and subtract (b/2)² = 9
        step1 = MathTex(
            r"= x^2 + 6x + ",
            r"9",
            r" - ",
            r"9",
            r" + 2",
            font_size=52,
        ).next_to(step0, DOWN, buff=0.5)
        step1[1].set_color(BLACK)
        step1[3].set_color(BLACK)

        add_note = Text("On ajoute le coin manquant…", font_size=26, color=BLACK).to_edge(LEFT, buff=0.7).shift(DOWN * 0.2)
        sub_note = Text("…et on le retire aussitôt.", font_size=26, color=BLACK).next_to(add_note, DOWN, buff=0.1, aligned_edge=LEFT)

        with self.narrated(
            "On ajoute neuf — le coin manquant — et on le soustrait aussitôt. "
            "La valeur de l'expression ne change pas."
        ) as _:
            self.play_paced(Write(step1), run_time=1.4)
            self.play_paced(FadeIn(add_note), FadeIn(sub_note), run_time=0.8)
            self.wait_paced(1.0)

        # Group the perfect square trinomial
        step2 = MathTex(
            r"= \underbrace{x^2 + 6x + 9}_{(x+3)^2}",
            r" - 7",
            font_size=48,
        ).next_to(step1, DOWN, buff=0.5)
        step2[0].set_color(BLACK)

        with self.narrated(
            f"Les trois premiers termes donnent le carré de la somme de {tts.X} et de trois. "
            "Le reste, c'est moins neuf plus deux, soit moins sept."
        ) as _:
            self.play_paced(FadeOut(add_note), FadeOut(sub_note), run_time=0.5)
            self.play_paced(Write(step2), run_time=1.5)
            self.wait_paced(0.8)

        # Final vertex form
        step3 = MathTex(
            r"f(x) = (x + 3)^2 - 7",
            font_size=56,
        ).next_to(step2, DOWN, buff=0.6)
        box = SurroundingRectangle(step3, color=BLACK, buff=0.18, stroke_width=3)

        with self.narrated(
            f"On obtient la forme canonique. C’est {tts.X} plus trois, le tout au carré, moins sept."
        ) as _:
            self.play_paced(Write(step3), run_time=1.3)
            self.play_paced(Create(box), run_time=0.8)
            self.wait_paced(1.5)

        alg_group = VGroup(alg_title, step0, step1, step2, step3, box)
        self.play_paced(FadeOut(alg_group), run_time=1.0)

    # ==================================================================
    # SCÈNE 4 — Forme canonique et sommet
    # ==================================================================
    def _scene4_vertex_form(self):
        with self.narrated(
            "Ici, la forme canonique révèle une translation du graphe de la fonction carré."
        ) as _:
            vf_title = capsule_heading("La forme canonique", y=3.32)
            self.play_paced(FadeIn(vf_title), run_time=0.7)

        # Show general vertex form
        general = MathTex(r"f(x) = a(x - h)^2 + k", font_size=50).shift(UP * 2.5)
        h_note = MathTex(r"h = -3 \text{ : décalage horizontal}", font_size=30, color=BLACK).move_to(LEFT * 4.1 + UP * 1.3)
        k_note = MathTex(r"k = -7 \text{ : décalage vertical (sommet)}", font_size=30, color=BLACK).next_to(h_note, DOWN, buff=0.2)

        with self.narrated(
            f"Dans la forme canonique, le coefficient {tts.char('a')} est non nul. "
            f"Le carré s’annule quand {tts.X} vaut {tts.char('h')}. "
            f"Le sommet a donc pour abscisse {tts.char('h')} et pour ordonnée {tts.char('k')}."
        ) as _:
            self.play_paced(Write(general), run_time=1.2)
            self.play_paced(FadeIn(h_note), FadeIn(k_note), run_time=0.9)
            self.wait_paced(0.8)

        # Draw axes + two curves: x² and (x+3)²-7
        axes = Axes(
            x_range=[-7.5, 2.5, 1], y_range=[-8, 12, 2],
            x_length=7, y_length=5.5,
            tips=False,
            axis_config={"color": BLACK, "stroke_width": 1.5},
        ).to_edge(DOWN, buff=0.5).shift(RIGHT * 2.4)

        base_curve = axes.plot(lambda x: x**2, x_range=[-3.2, 2.5], color=BLACK, stroke_width=2.5)
        base_label = MathTex(r"x^2", font_size=26, color=BLACK).next_to(axes.c2p(2.5, 6.25), RIGHT, buff=0.2)

        shifted_curve = axes.plot(lambda x: (x+3)**2 - 7, x_range=[-6.8, 0.8], color=BLACK, stroke_width=3)
        shifted_label = MathTex(r"(x+3)^2-7", font_size=26, color=BLACK).move_to(axes.c2p(-3, -3.5))

        vertex_dot = Dot(axes.c2p(-3, -7), color=BLACK, radius=0.1)
        vertex_label = MathTex(r"(-3,\,-7)", font_size=26, color=BLACK).next_to(vertex_dot, DR, buff=0.1)

        with self.narrated(
            "Le signe plus trois dans la parenthèse indique un déplacement vers la gauche. "
            "En effet, c’est en moins trois que la parenthèse s’annule. "
            "On descend ensuite de sept unités. Le sommet est au point moins trois, moins sept."
        ) as _:
            self.play_paced(Create(axes), run_time=0.9)
            self.play_paced(Create(base_curve), Write(base_label), run_time=1.2)
            self.play_paced(Create(shifted_curve), Write(shifted_label), run_time=1.5)
            self.play_paced(FadeIn(vertex_dot), Write(vertex_label), run_time=0.7)
            self.wait_paced(1.2)

        vf_group = VGroup(vf_title, general, h_note, k_note, axes, base_curve, base_label,
                          shifted_curve, shifted_label, vertex_dot, vertex_label)
        self.play_paced(FadeOut(vf_group), run_time=1.0)

    def _workbook_example(self):
        # MAT0339, cahier 4.2 A. Keep the factor 2 through the compensation.
        play_formula_steps(self, "Et si le coefficient du carré vaut 2 ?", [
            (r"f(x)=2x^2-8x+5=2(x^2-4x)+5",
             "Cherchez le minimum de cette nouvelle fonction. "
             "Mettons deux en évidence dans les deux premiers termes. Que faut-il ajouter dans la parenthèse ?", 5),
            (r"f(x)=2\big[(x^2-4x+4)-4\big]+5",
             "La moitié de moins quatre vaut moins deux. Son carré vaut quatre. "
             "Ajoutons et retranchons quatre dans le crochet.", 4),
            (r"f(x)=2(x-2)^2-8+5=2(x-2)^2-3",
             "Le facteur deux multiplie aussi la correction. Il faut donc retirer huit, "
             "puis ajouter cinq.", 4),
            (r"2(x^2-4x+4)-3=2x^2-8x+5",
             "Vérifions en développant. Deux fois quatre donne huit. "
             "Huit moins trois redonne bien la constante cinq.", 3),
            (r"\text{Axe }x=2,\qquad S(2,-3),\qquad f(x)\ge f(2)=-3",
             "Le coefficient deux est positif. La parabole s’ouvre vers le haut. "
             "Son axe de symétrie passe par le sommet d’abscisse deux. "
             "Le carré s’y annule, et le minimum vaut moins trois.", 5),
        ], narration=self._card_narration)

    # ==================================================================
    # SCÈNE 5 — La formule quadratique comme corollaire
    # ==================================================================
    def _scene5_quadratic_formula(self):
        qf_title = capsule_heading("Retrouver la formule quadratique", y=3.18)

        with self.narrated(
            "Pour retrouver la formule quadratique, appliquons la même méthode à une équation générale."
        ) as _:
            self.play_paced(FadeIn(qf_title), run_time=0.7)

        # Start from general vertex form set to zero
        eq0 = MathTex(r"ax^2 + bx + c = 0,\qquad a\ne0", font_size=46)
        eq0.next_to(qf_title, DOWN, buff=0.3).set_x(0)

        with self.narrated(
            f"Les trois coefficients {tts.char('a')}, {tts.char('b')} et {tts.char('c')} sont réels, "
            f"et {tts.char('a')} non nul. Cette condition permet de diviser par {tts.char('a')}."
        ) as _:
            self.play_paced(Write(eq0), run_time=1.0)

        # Complete the square on ax² + bx + c
        steps = [
            MathTex(r"a\!\left(x^2 + \tfrac{b}{a}x\right) + c = 0", font_size=44),
            MathTex(r"a\!\left(x + \tfrac{b}{2a}\right)^{\!2} - \tfrac{b^2}{4a} + c = 0", font_size=44),
            MathTex(r"a\!\left(x + \tfrac{b}{2a}\right)^{\!2} = \tfrac{b^2}{4a} - c", font_size=44),
            MathTex(r"\left(x + \tfrac{b}{2a}\right)^{\!2} = \tfrac{b^2 - 4ac}{4a^2}"
                    r"\qquad \sqrt{4a^2}=2|a|", font_size=44),
            MathTex(
                r"x + \tfrac{b}{2a} = \pm\,\tfrac{\sqrt{b^2 - 4ac}}{2a}"
                r"\quad\text{si }b^2-4ac\ge0",
                font_size=38,
            ),
            MathTex(r"x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}", font_size=52, color=BLACK),
        ]
        narrations = [
            f"On factorise {tts.char('a')}.",
            f"La moitié du coefficient de {tts.X} est {tts.char('b')} sur deux fois {tts.char('a')}. "
            "On complète le carré et on compense le terme ajouté en tenant compte du facteur extérieur.",
            "On isole le carré parfait d'un côté.",
            f"On divise par {tts.char('a')}. La racine carrée du dénominateur "
            f"est deux fois la valeur absolue de {tts.char('a')}.",
            f"Si le discriminant {tts.char('b')} au carré moins quatre fois {tts.char('a')} fois {tts.char('c')} est positif ou nul, "
            f"on retient les deux signes. Si {tts.char('a')} est négatif, écrire deux fois "
            f"{tts.char('a')} au dénominateur échange simplement les deux signes. "
            "Ils donnent la même solution si le discriminant est nul. "
            "S'il est négatif, l'équation n'a pas de solution réelle.",
            f"Soustrayons enfin {tts.char('b')} sur deux fois {tts.char('a')} pour isoler {tts.X}. "
            "Nous obtenons la formule quadratique.",
        ]

        prev = eq0
        step_objs = []
        for step_tex, narr in zip(steps[:-1], narrations[:-1]):
            step_tex.next_to(prev, DOWN, buff=0.32)
            with self.narrated(narr) as _:
                self.play_paced(Write(step_tex), run_time=1.1)
                self.wait_paced(0.5)
            prev = step_tex
            step_objs.append(step_tex)

        # Fade out all intermediate steps, then show final formula centered
        intermediate = VGroup(qf_title, eq0, *step_objs)
        self.play_paced(FadeOut(intermediate), run_time=0.8)

        final = steps[-1].move_to(ORIGIN)
        box = SurroundingRectangle(final, color=BLACK, buff=0.2, stroke_width=3)
        conditions = MathTex(
            r"a\ne0,\qquad b^2-4ac\ge0\quad\text{dans }\mathbb R",
            font_size=30,
        ).next_to(box, DOWN, buff=0.4)

        with self.narrated(narrations[-1]) as _:
            self.play_paced(Write(final), run_time=1.3)
            self.play_paced(Create(box), run_time=0.8)
            self.play_paced(FadeIn(conditions), run_time=0.5)
            self.wait_paced(2.0)
