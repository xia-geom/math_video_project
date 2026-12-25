"""
01_variables_et_polynomes_fr_scene.py
=====================================
SINGLE SOURCE OF TRUTH
  All values that appear both on screen AND in narration are defined
  as module-level constants below.  The SSML strings are built from
  those constants with f-strings so they CANNOT drift from the visuals.

VOICE SELECTION
  Select an existing profile with MANIM_VOICE before rendering.
  The default voice, locale and rate come from tools.tts.

CONSISTENCY RULE
  If you change a constant, run:
      python tools/ssml_sync_check.py scenes/algebre_et_polynomes_fr/01_variables_et_polynomes_fr/01_variables_et_polynomes_fr_scene.py
  before re-rendering.
"""

import os
import re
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
    Axes,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    MathTex,
    NumberLine,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    Tex,
    Text,
    TransformMatchingTex,
    ValueTracker,
    VGroup,
    Write,
    config,
    linear,
    smooth,
)

import tools.tts as tts
from tools.teaching_chapters import (
    PracticeSolution,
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

ACCENT = BLACK

# ══════════════════════════════════════════════════════════════════════
#  SINGLE SOURCE OF TRUTH — edit only here; SSML is derived below
# ══════════════════════════════════════════════════════════════════════

# Act 1: stop before stating an exact equality.
SLIDER_STOPS = (-3, 3, -1, 2)

# Act 2: expression  EXPR_A * x + EXPR_B
EXPR_A: int = 2        # coefficient displayed, narrated, and computed
EXPR_B: int = 1        # constant displayed, narrated, and computed
# x values shown on the slider + their computed outputs
EVAL_POINTS: list[tuple[int, int]] = [
    (0, EXPR_A * 0 + EXPR_B),   # (0, 1)
    (1, EXPR_A * 1 + EXPR_B),   # (1, 3)
    (2, EXPR_A * 2 + EXPR_B),   # (2, 5)
]

# Act 3: polynomial curve  P(x) = POLY_A*x^2 + POLY_B*x + POLY_C
POLY_A: int = 1
POLY_B: int = 2
POLY_C: int = 3


def POLY_FUNC(x: float) -> float:
    """Curve function — single definition used by both plot and label."""
    return POLY_A * x**2 + POLY_B * x + POLY_C


# LaTeX label derived from the coefficients (no manual transcription)
POLY_LABEL_TEX: str = (
    rf"P(x) = {f'{POLY_A}' if POLY_A != 1 else ''}x^2"
    rf" + {POLY_B}x + {POLY_C}"
)


ssml, char, X, P = tts.ssml, tts.char, tts.X, tts.P

# ── French number words (used to keep SSML and visuals in sync) ───────
_FR_NUM: dict[int, str] = {
    0: "zéro", 1: "un", 2: "deux", 3: "trois",
    4: "quatre", 5: "cinq", 6: "six", 7: "sept",
    8: "huit", 9: "neuf", 10: "dix",
}


def _fr(n: int) -> str:
    """Return the Québec French word for integer n."""
    if n < 0:
        return "moins " + _fr(-n)
    return _FR_NUM.get(n, str(n))


# ══════════════════════════════════════════════════════════════════════
#  DERIVED SSML STRINGS  (generated from constants — do NOT edit manually)
# ══════════════════════════════════════════════════════════════════════

SSML_1A = ssml(
    f"Une variable comme {X} peut prendre différentes valeurs."
    "<break time='120ms'/>"
    f"Elle peut changer. Au départ, le point indique {_fr(SLIDER_STOPS[0])}. "
    f"<bookmark mark='stop_1'/>Allons vers la droite jusqu’à la dernière graduation visible. "
    f"Le point indique maintenant {_fr(SLIDER_STOPS[1])}. "
    f"<bookmark mark='stop_2'/>Revenons à gauche de zéro. On lit {_fr(SLIDER_STOPS[2])}. "
    f"<bookmark mark='stop_3'/>Arrêtons-nous enfin sur {_fr(SLIDER_STOPS[3])}. "
    f"La lettre reste la même, sa valeur a changé."
)

SSML_1B = ssml(
    "Dans une formule, on choisit d'abord ce qui reste fixe."
    "<break time='140ms'/>"
    f"Ici, {_fr(EXPR_A)} et {_fr(EXPR_B)} sont tenus constants."
)

SSML_1C = ssml(
    "La variable, c'est la quantité qu'on autorise à changer."
    "<break time='130ms'/>"
    f"Donc, si {_fr(EXPR_A)} et {_fr(EXPR_B)} sont fixés, {X} est la variable."
)

# Beat 2a: built from EXPR_A, EXPR_B, and EVAL_POINTS
_eval_lines = " ".join(
    f"<bookmark mark='value_{i}'/>Si {X} vaut {_fr(xv)}, le résultat est {_fr(yv)}."
    for i, (xv, yv) in enumerate(EVAL_POINTS)
)
SSML_2A = ssml(
    f"Calculons {_fr(EXPR_A)} {X} plus {_fr(EXPR_B)} pour trois valeurs de {X}. "
    + _eval_lines
    + f" Chaque fois que {X} augmente de un, le résultat augmente de {_fr(EXPR_A)}."
)

# Beat 2b: built from EXPR_A, EXPR_B
SSML_2B = ssml(
    f"Le {_fr(EXPR_A)} et le {_fr(EXPR_B)}, eux, sont des constantes."
    "<break time='120ms'/>"
    "Leurs valeurs ne changent jamais."
)

SSML_3A = ssml(
    "Un polynôme est une somme finie de monômes."
    "<break time='130ms'/>"
    "On commence par une constante,"
    "<break time='100ms'/>"
    f"ici {_fr(POLY_C)}, puis on ajoute {_fr(POLY_B)} {X}."
)

SSML_3B = ssml(
    f"Ajoutons {X} au carré. Son coefficient vaut un, même si on ne l’écrit pas. "
    "Le plus grand exposant est maintenant deux."
)

SSML_3C = ssml(
    f"La forme générale d'un polynôme est : {char('P')} de {X}, "
    f"vaut {char('a')} indice zéro,"
    "<break time='130ms'/>"
    f"plus {char('a')} indice un, multiplié par {X},"
    "<break time='130ms'/>"
    f"plus {char('a')} indice deux, multiplié par {X} au carré."
    "<break time='130ms'/>"
    f"On poursuit jusqu'au terme {char('a')} indice {char('n')}, "
    f"multiplié par {X} à la puissance {char('n')}."
)

SSML_3D = ssml(
    "Ces coefficients sont des constantes réelles."
    "<break time='120ms'/>"
    f"Leurs valeurs restent fixées lorsque {X} varie."
)

SSML_3E = ssml(
    "Après réduction, le degré est le plus grand exposant dont le coefficient "
    "est non nul. Si tous les coefficients sont nuls, on ne donne pas de degré "
    "au polynôme nul dans ce cours."
)

# Beat 4: POLY_LABEL_TEX is already derived from constants
SSML_4 = ssml(
    "Sur un graphique, un polynôme décrit une courbe."
    "<break time='130ms'/>"
    f"Chaque valeur de {X} donne un point sur cette courbe."
)


# ══════════════════════════════════════════════════════════════════════
#  VOICEOVER BOILERPLATE
# ══════════════════════════════════════════════════════════════════════

@dataclass
class _NoVoiceTracker:
    duration: float = 0.0



# Authored lesson navigation; stable catalogue identity: variables_et_polynomes.
LESSON_TITLE = 'Variables et polynômes'
LESSON_OBJECTIVE = 'Distinguer variables et constantes,\npuis lire un polynôme.'
CHAPTERS = ('Variable et constantes', 'Évaluer une expression', 'Des monômes au polynôme',
            'Le degré total', 'Relier formule et graphe')
CHAPTER_CUES = (
    'Dans cette capsule, nous allons distinguer variable et constantes, évaluer une expression, '
    'construire un polynôme à partir de monômes, déterminer son degré total et relier '
    'une formule à son graphe.',
    'Évaluons maintenant une même expression.',
    'Quels termes peut-on utiliser pour construire un polynôme ?',
    'Comment déterminer le degré quand il y a deux variables ?',
    'Revenons au polynôme à une variable pour tracer sa courbe.',
)
RECAP = ('Le coefficient est réel. Les exposants sont\nentiers, positifs ou nuls.',
         'Additionnez les exposants dans chaque monôme non nul.',
         'Après réduction, gardez le plus grand de ces degrés.')
# MAT0339, cahier 2.1 A. Q distinguishes this example from the plotted P(x).
WORKBOOK_POLY = r'Q(x,y)=3x^2y-5xy^2+7'
WORKBOOK_POINT = (2, -1)
WORKBOOK_TEX = rf'{WORKBOOK_POLY},\quad (x,y)=({WORKBOOK_POINT[0]},{WORKBOOK_POINT[1]})'
PRACTICE_TEX = rf'{WORKBOOK_POLY},\qquad (x,y)=(2,1)'
PRACTICE_TASK = 'Calculez Q au point (2, 1). Quel terme change\nde signe par rapport au point (2, −1) ?'


def spoken_caption(markup):
    """Keep the written variables and the spaces between consecutive phrases."""
    return tts.strip_ssml(re.sub(r"<break\b[^>]*/>", " ", markup))

class VariablesEtPolynomes(VoiceoverScene if VoiceoverScene is not None else Scene):
    capsule_protocol = True

    def _setup_voiceover(self) -> None:
        self._voiceover_enabled = False
        if os.getenv("MANIM_DISABLE_VOICEOVER", "").lower() in {"1", "true", "yes"}:
            return
        if load_dotenv is not None:
            load_dotenv()
            load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=False)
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
    def narrated(self, caption: str, ssml: str = None):
        if self._voiceover_enabled:
            with self.voiceover(text=ssml or tts.ssml(caption), subcaption=caption) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    # ── caption helpers ───────────────────────────────────────────────

    def _subtitle_box(self, text: str) -> VGroup:
        cap = Text(text, color=BLACK, font_size=30)
        if cap.width > config.frame_width - 1.0:
            cap.scale_to_fit_width(config.frame_width - 1.0)
        panel = RoundedRectangle(
            corner_radius=0.08,
            width=cap.width + 0.45,
            height=cap.height + 0.28,
            stroke_color=BLACK,
            stroke_width=1,
        ).set_fill(WHITE, opacity=0.96)
        cap.move_to(panel)
        return VGroup(panel, cap).to_edge(DOWN, buff=0.18)

    def _show_caption(self, text: str) -> VGroup:
        box = self._subtitle_box(text)
        self.play(FadeIn(box), run_time=0.2)
        return box

    def _hide_caption(self, box: VGroup) -> None:
        self.play(FadeOut(box), run_time=0.2)

    def _sync_bookmark(self, mark: str) -> None:
        if self._voiceover_enabled:
            self.wait_until_bookmark(mark)

    def _wait_for_voice_end(self, tracker, start_time: float, pad: float = 0.05) -> None:
        """Wait the remaining narration time so audio never overlaps next beat."""
        if not self._voiceover_enabled:
            return
        remaining = float(getattr(tracker, "duration", 0.0)) - (self.time - start_time)
        if remaining > 0:
            self.wait(remaining + pad)

    # ══════════════════════════════════════════════════════════════════
    #  SCENE
    # ══════════════════════════════════════════════════════════════════

    def _card_narration(self, spoken):
        return self.narrated(spoken)

    def _chapter(self, active, *, preserve_content=False):
        play_chapter_outline(self, CHAPTERS, active, CHAPTER_CUES[active],
                             narration=self._card_narration,
                             preserve_content=preserve_content)

    def _close_lesson(self):
        play_lesson_closing(
            self, LESSON_TITLE, RECAP, PRACTICE_TEX, PRACTICE_TASK,
            recap_spoken='En résumé, le coefficient de chaque monôme est réel et ses exposants '
                         'sont des entiers positifs ou nuls. Additionnez-les dans chaque monôme '
                         'non nul. Après réduction, gardez le plus grand de ces degrés.',
            practice_spoken=(
                'Remplaçons la deuxième coordonnée par un. Que vaut le polynôme au nouveau point ? '
                'Quel terme change de signe ?'
            ),
            solution=PracticeSolution(
                formula=r'Q(2,1)=3\cdot4\cdot1-5\cdot2\cdot1^2+7=12-10+7=9',
                insight='Seul le premier terme change de signe.',
                spoken=(
                    'Dans le premier terme, moins douze devient douze. Dans le deuxième, le carré '
                    'reste égal à un. On obtient douze moins dix plus sept, soit neuf.'
                ),
            ),
            narration=self._card_narration,
        )

    def _steps(self, heading, rows):
        def explain(text):
            return self.narrated(tts.strip_ssml(text), ssml=ssml(text))

        play_formula_steps(self, heading, rows, narration=explain)

    def _monomials(self):
        self._steps("Qu’est-ce qu’un monôme ?", (
            (r"ax^k,\qquad a\in\mathbb{R},\quad k\in\{0,1,2,\ldots\}",
             f"Dans un monôme en {X}, le coefficient {char('a')} est réel et l’exposant "
             f"{char('k')} est un entier positif ou nul.", 3),
            (r"\text{Monômes :}\qquad -\tfrac12 x^3 \qquad 2x \qquad 3",
             "Un coefficient peut donc être une fraction négative. Les exposants de ces "
             "trois monômes sont trois, un et zéro. La constante est un monôme elle aussi.", 4),
            (r"\text{Contre-exemples :}\quad\frac{1}{x}=x^{-1}\quad(x\ne0),"
             r"\qquad \sqrt{x}=x^{1/2}\quad(x\geq0)",
             f"En revanche, un sur {X} et la racine carrée de {X} ne sont pas des monômes "
             f"en {X}. Le premier exposant est négatif et le second n’est pas entier.", 4),
        ))

    def _total_degree(self):
        x, y = WORKBOOK_POINT
        first, second = 3 * x**2 * y, -5 * x * y**2
        self._steps("Cahier 2.1 A · Deux variables", (
            (WORKBOOK_POLY,
             f"Dans l’exercice du cahier, on note ici le polynôme {char('Q')}. "
             f"Quels sont les coefficients des trois termes ? Quel est son degré total ?", 5),
            (r"\begin{array}{c|ccc}\text{Monôme}&3x^2y&-5xy^2&7\\"
             r"\text{Coefficient}&3&-5&7\\\text{Degré}&2+1=3&1+2=3&0\end{array}",
             f"Les coefficients sont trois, moins cinq et sept. Dans chaque monôme non nul, "
             f"additionnez les exposants de {X} et de {char('y')}. Les deux premiers termes "
             "sont de degré trois. La constante est de degré zéro.", 5),
            (r"\deg Q=\max(3,3,0)=3",
             "Les termes ne sont pas semblables. On garde le plus grand degré, trois. "
             "On n’additionne pas les degrés de termes différents.", 3),
        ))
        self._steps("Cahier 2.1 A · Vérifier les signes", (
            (WORKBOOK_TEX,
             f"Remplacez {X} par deux et {char('y')} par moins un. "
             "Quel terme contient le carré de moins un ?", 5),
            (rf"Q({x},{y})=3\cdot {x}^2\cdot({y})-5\cdot {x}\cdot({y})^2+7",
             f"Le premier terme contient {char('y')} sans carré. Dans le deuxième, "
             "le carré de moins un vaut un, mais le coefficient reste négatif.", 4),
            (rf"Q({x},{y})={first}{second:+d}+7={first + second + 7}",
             "On obtient moins douze, moins dix, plus sept. Le résultat vaut moins quinze.", 3),
        ))

    def construct(self):
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE,
                            narration=self._card_narration)
        self._chapter(0)
        accent = ACCENT

        # ==============================================================
        # ACT 1 — Variable as a movable condition
        # ==============================================================

        x_sym = MathTex("x", font_size=110).move_to(UP * 1.8)
        x_box = SurroundingRectangle(x_sym, color=BLACK, buff=0.3, stroke_width=2.5)
        var_tag = Text("variable", font_size=28, color=BLACK).next_to(x_box, UP, buff=0.15)

        nl = NumberLine(
            x_range=[-3, 3, 1], length=8.5, color=BLACK,
            include_numbers=True, font_size=24,
        ).set_color(BLACK).shift(DOWN * 0.3)

        slider_dot = Dot(nl.n2p(SLIDER_STOPS[0]), color=accent, radius=0.14)

        def value_at_stop(value):
            return MathTex(rf"x = {value}", font_size=40, color=accent).next_to(
                slider_dot, UP, buff=0.45,
            )

        x_val_label = value_at_stop(SLIDER_STOPS[0])
        with self.narrated(spoken_caption(SSML_1A), ssml=SSML_1A) as tr:
            t0 = self.time
            cap1 = self._show_caption("x peut changer.")
            self.play(Write(x_sym), Create(x_box), FadeIn(var_tag), run_time=1.6)
            self.wait(0.8)
            self.play(Create(nl), FadeIn(slider_dot), run_time=1.2)
            self.play(FadeIn(x_val_label), run_time=0.4)
            self.wait(0.8)
            for i, value in enumerate(SLIDER_STOPS[1:], 1):
                self._sync_bookmark(f"stop_{i}")
                self.play(FadeOut(x_val_label), run_time=0.4)
                self.play(slider_dot.animate.move_to(nl.n2p(value)), run_time=1.4, rate_func=smooth)
                x_val_label = value_at_stop(value)
                self.play(FadeIn(x_val_label), run_time=0.4)
                self.wait(0.8)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap1)

        # Keep both boxes clear of the multiplication sign when x is highlighted.
        rel_expr = MathTex(
            str(EXPR_A), r"\cdot", "x", "+", str(EXPR_B), font_size=72,
        ).move_to(DOWN * 1.7)
        rel_const_box = VGroup(
            *(
                SurroundingRectangle(part, color=BLACK, buff=0.05, stroke_width=2.3)
                for part in (rel_expr[0], rel_expr[4])
            )
        )
        rel_const_lbl = Text("constantes fixées", font_size=28, color=BLACK).next_to(
            rel_const_box, DOWN, buff=0.15
        )
        rel_var_box = SurroundingRectangle(rel_expr[2], color=accent, buff=0.09, stroke_width=2.5)
        rel_var_lbl = Text("variable", font_size=28, color=accent).next_to(rel_var_box, UP, buff=0.16)

        with self.narrated(spoken_caption(SSML_1B), ssml=SSML_1B) as tr:
            t0 = self.time
            cap2 = self._show_caption("On fixe les constantes dans la formule.")
            self.play(FadeIn(rel_expr, shift=UP * 0.1), run_time=0.8)
            self.play(Create(rel_const_box), FadeIn(rel_const_lbl), run_time=0.9)
            self.wait(0.9)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap2)

        key_line = Text(
            f"Dans {EXPR_A}x + {EXPR_B}, la valeur de x peut varier.\n"
            f"Les coefficients {EXPR_A} et {EXPR_B} restent fixes.",
            font_size=34,
            line_spacing=0.9,
        ).move_to(DOWN * 1.7)
        key_rect = SurroundingRectangle(key_line, color=accent, buff=0.2, stroke_width=2.5)

        with self.narrated(spoken_caption(SSML_1C), ssml=SSML_1C) as tr:
            t0 = self.time
            cap3 = self._show_caption("La valeur de la variable peut changer.")
            self.play(Create(rel_var_box), FadeIn(rel_var_lbl), run_time=0.8)
            self.wait(0.4)
            self.play(
                FadeOut(VGroup(rel_expr, rel_const_box, rel_const_lbl, rel_var_box, rel_var_lbl)),
                run_time=0.45,
            )
            self.play(FadeIn(key_line, shift=UP * 0.08), run_time=0.55)
            self.play(Create(key_rect), run_time=0.7)
            self.wait(0.8)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap3)

        self.play(
            FadeOut(VGroup(x_sym, x_box, var_tag, nl, slider_dot,
                           x_val_label, key_line, key_rect)),
            run_time=1.0,
        )

        # ==============================================================
        self._chapter(1)
        # ACT 2 — Expression: input → output
        # ==============================================================
        # MathTex built from the same EXPR_A / EXPR_B constants
        expr = MathTex(
            str(EXPR_A), r"\,x", "+", str(EXPR_B), font_size=76,
        ).move_to(UP * 2.2)

        nl2 = NumberLine(
            x_range=[0, len(EVAL_POINTS), 1], length=5, color=BLACK,
            include_numbers=True, font_size=24,
        ).set_color(BLACK).move_to(UP * 0.5 + LEFT * 1.5)

        x_t2 = ValueTracker(0.0)
        dot2 = Dot(nl2.n2p(0.0), color=accent, radius=0.13)
        dot2.add_updater(lambda d: d.move_to(nl2.n2p(x_t2.get_value())))

        rows = VGroup()

        with self.narrated(spoken_caption(SSML_2A), ssml=SSML_2A) as tr:
            t0 = self.time
            cap4 = self._show_caption("Changer x change le résultat.")
            self.play(Write(expr), run_time=1.4)
            self.wait(0.6)
            self.play(Create(nl2), FadeIn(dot2), run_time=1.0)

            for i, (xv, yv) in enumerate(EVAL_POINTS):
                self._sync_bookmark(f"value_{i}")
                if x_t2.get_value() != xv:
                    self.play(x_t2.animate.set_value(xv), run_time=0.8, rate_func=smooth)
                # MathTex uses the same computed values — cannot drift from SSML
                row = MathTex(
                    rf"x = {xv} \;\Rightarrow\; {EXPR_A}x+{EXPR_B} = {yv}",
                    font_size=38,
                ).move_to(DOWN * 0.5 + DOWN * xv * 0.7)
                self.play(FadeIn(row, shift=RIGHT * 0.1), run_time=0.6)
                rows.add(row)
                self.wait(0.5)

            self.wait(0.8)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap4)

        box_a = SurroundingRectangle(expr[0], color=accent, buff=0.1, stroke_width=2)
        box_b = SurroundingRectangle(expr[3], color=accent, buff=0.1, stroke_width=2)
        const_lbl = Text("constantes", font_size=26, color=accent).next_to(
            VGroup(box_a, box_b), UP, buff=0.18
        )

        with self.narrated(spoken_caption(SSML_2B), ssml=SSML_2B) as tr:
            t0 = self.time
            cap5 = self._show_caption(f"{EXPR_A} et {EXPR_B} sont fixes.")
            self.play(Create(box_a), Create(box_b), FadeIn(const_lbl), run_time=0.9)
            self.wait(2.0)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap5)

        dot2.clear_updaters()
        self.play(
            FadeOut(VGroup(expr, nl2, dot2, rows, box_a, box_b, const_lbl)),
            run_time=1.0,
        )

        # ==============================================================
        self._chapter(2)
        # ACT 3 — Polynôme
        # ==============================================================
        self._monomials()
        p0 = MathTex(str(POLY_C), font_size=64).move_to(UP * 2.0)

        with self.narrated(spoken_caption(SSML_3A), ssml=SSML_3A) as tr:
            t0 = self.time
            cap6 = self._show_caption("On additionne des termes.")
            self.play(Write(p0), run_time=0.9)
            self.wait(1.0)
            p1 = MathTex(str(POLY_C), "+", f"{POLY_B}x", font_size=64).move_to(UP * 2.0)
            p1[2].set_color(accent)
            self.play(TransformMatchingTex(p0, p1), run_time=1.1)
            self.wait(0.7)
            self.play(p1[2].animate.set_color(BLACK), run_time=0.4)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap6)

        with self.narrated(spoken_caption(SSML_3B), ssml=SSML_3B) as tr:
            t0 = self.time
            cap7 = self._show_caption("Le coefficient de x² vaut 1.")
            p2 = MathTex(str(POLY_C), "+", f"{POLY_B}x", "+", "x^2", font_size=64).move_to(UP * 2.0)
            p2[4].set_color(accent)
            self.play(TransformMatchingTex(p1, p2), run_time=1.1)
            self.wait(1.0)
            self.play(p2[4].animate.set_color(BLACK), run_time=0.4)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap7)

        general = MathTex(
            r"P(x) = ", r"a_0", r" + ", r"a_1", r"\,x + ",
            r"a_2", r"\,x^2 + \cdots + ", r"a_n", r"\,x^n",
            font_size=44,
        ).move_to(DOWN * 0.1)

        with self.narrated(spoken_caption(SSML_3C), ssml=SSML_3C) as tr:
            t0 = self.time
            cap8 = self._show_caption("Un polynôme = somme de monômes.")
            self.play(p2.animate.shift(UP * 0.5).scale(0.78), run_time=0.7)
            self.play(Write(general), run_time=2.2)
            self.wait(1.8)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap8)

        coeff_parts = VGroup(general[1], general[3], general[5], general[7])
        coeff_box = VGroup(
            *(SurroundingRectangle(part, color=accent, buff=0.05, stroke_width=2)
              for part in coeff_parts)
        )
        coeff_lbl = MathTex(r"a_0,\ldots,a_n\in\mathbb R", font_size=38, color=accent).next_to(
            coeff_box, DOWN, buff=0.22
        )

        with self.narrated(spoken_caption(SSML_3D), ssml=SSML_3D) as tr:
            t0 = self.time
            cap9 = self._show_caption("Les coefficients sont constants.")
            self.play(coeff_parts.animate.set_color(accent), Create(coeff_box), run_time=0.9)
            self.play(FadeIn(coeff_lbl), run_time=0.6)
            self.wait(1.8)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap9)

        degree = MathTex(r"\deg(3+2x+x^2)=2",
                         font_size=38).next_to(general, DOWN, buff=0.5)
        with self.narrated(spoken_caption(SSML_3E), ssml=SSML_3E) as tr:
            t0 = self.time
            cap10 = self._show_caption("On écarte les termes de coefficient nul.")
            self.play(
                FadeOut(coeff_box), FadeOut(coeff_lbl),
                coeff_parts.animate.set_color(BLACK),
                run_time=0.9,
            )
            self.play(FadeIn(degree), run_time=0.5)
            self.wait(1.8)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap10)

        self.play(FadeOut(VGroup(p2, general, degree)), run_time=1.0)

        # ==============================================================
        self._chapter(3)
        self._total_degree()
        self._chapter(4)
        # ACT 4 — Graph
        # ==============================================================
        axes = Axes(
            x_range=[-3.5, 2.5, 1], y_range=[0, 14, 2],
            x_length=7.5, y_length=4.8, tips=False,
            axis_config={"color": BLACK, "stroke_width": 2},
            x_axis_config={
                "include_numbers": True,
                "numbers_to_include": np.arange(-3, 3, 1),
                "font_size": 22,
                "decimal_number_config": {"color": BLACK, "num_decimal_places": 0},
            },
            y_axis_config={
                "include_numbers": True,
                "numbers_to_include": np.arange(0, 15, 2),
                "font_size": 22,
                "decimal_number_config": {"color": BLACK, "num_decimal_places": 0},
            },
        ).set_color(BLACK).shift(DOWN * 0.1)

        ax_labels = axes.get_axis_labels(MathTex("x"), MathTex("P(x)"))

        curve = axes.plot(POLY_FUNC, x_range=[-3.2, 2.2], color=BLACK, stroke_width=3)
        # Label derived from POLY_LABEL_TEX — same constants, cannot drift
        curve_label = MathTex(POLY_LABEL_TEX, font_size=32).move_to([-3.0, 2.6, 0])

        x_t3 = ValueTracker(-3.2)
        moving_dot = Dot(axes.c2p(-3.2, POLY_FUNC(-3.2)), color=accent, radius=0.11)
        moving_dot.add_updater(
            lambda d: d.move_to(axes.c2p(x_t3.get_value(), POLY_FUNC(x_t3.get_value())))
        )

        with self.narrated(spoken_caption(SSML_4), ssml=SSML_4) as tr:
            t0 = self.time
            cap11 = self._show_caption("P(x) décrit une courbe.")
            self.play(Create(axes), Write(ax_labels), run_time=1.5)
            self.play(Create(curve), FadeIn(curve_label), run_time=1.8)
            self.play(FadeIn(moving_dot), run_time=0.4)
            self.play(x_t3.animate.set_value(2.2), run_time=3.5, rate_func=linear)
            self.wait(0.6)
            self._wait_for_voice_end(tr, t0)
            self._hide_caption(cap11)

        moving_dot.clear_updaters()
        self.play(FadeOut(VGroup(axes, ax_labels, curve, curve_label, moving_dot)), run_time=1.0)

        # ==============================================================
        self._close_lesson()
