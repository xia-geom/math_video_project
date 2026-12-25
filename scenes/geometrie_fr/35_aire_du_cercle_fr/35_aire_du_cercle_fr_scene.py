"""
Circle Area via Triangle Approximation — combined intro + rearrangement
with French voiceover.

Run with:
    manim -pqh scenes/geometrie_fr/35_aire_du_cercle_fr/35_aire_du_cercle_fr_scene.py CircleAreaFR
"""

import os
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    ORIGIN,
    PI,
    RIGHT,
    TAU,
    UP,
    UR,
    WHITE,
    Animation,
    Arc,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    Integer,
    LaggedStart,
    Line,
    MathTex,
    Polygon,
    ReplacementTransform,
    Sector,
    Tex,
    Text,
    Transform,
    VGroup,
    Write,
    config,
)
from manim_voiceover import VoiceoverScene

import tools.tts as tts
from tools.teaching_chapters import (
    PracticeSolution,
    capsule_heading,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_voiceover import TeachingAzureService as AzureService

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

CHAPTERS = ('Décrire les secteurs du disque', 'Affiner le découpage', 'Réarranger et passer à la limite')

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


# ------------------------------------------------------------------
# Wedge construction (rigid-body polygons used in the rearrangement)
# ------------------------------------------------------------------
def make_wedge_at_origin(radius, theta, color,
                         fill_opacity=0.75, stroke_width=1, steps=12):
    """Wedge polygon: apex at origin, arc from angle 0 to theta."""
    arc_pts = [
        radius * np.array([np.cos(t * theta / steps),
                           np.sin(t * theta / steps), 0])
        for t in range(steps + 1)
    ]
    pts = [ORIGIN] + arc_pts
    return Polygon(*pts,
                   fill_color=color, fill_opacity=fill_opacity,
                   stroke_color=BLACK, stroke_width=stroke_width)


def _steps_for_n(n):
    return max(4, int(100 / n))


def make_circle_wedges(radius, n):
    """n wedges with alternating light fills arranged as a full circle (apex at origin)."""
    steps = _steps_for_n(n)
    theta = TAU / n
    wedges = VGroup()
    for i in range(n):
        color = BLACK
        w = make_wedge_at_origin(radius, theta, color,
                                 fill_opacity=0.16 if i % 2 == 0 else 0.34, steps=steps)
        w.rotate(i * theta, about_point=ORIGIN)
        wedges.add(w)
    return wedges


# ------------------------------------------------------------------
# Row target geometry
# ------------------------------------------------------------------
def row_target(radius, n, row_center):
    theta = TAU / n
    c = 2 * radius * np.sin(theta / 2)
    h = radius * np.cos(theta / 2)

    raw_apexes = []
    rotations = []
    for i in range(n):
        if i % 2 == 0:
            rotations.append(-PI / 2 - theta / 2)
            raw_apexes.append(np.array([i * c / 2, h, 0]))
        else:
            rotations.append(PI / 2 - theta / 2)
            raw_apexes.append(np.array([i * c / 2, 0, 0]))

    x_center = ((-c / 2) + (n * c / 2)) / 2
    y_center = (-(radius - h) + radius) / 2
    offset = np.array([x_center, y_center, 0]) - row_center

    apexes = [apex - offset for apex in raw_apexes]
    return rotations, apexes


# ------------------------------------------------------------------
# Rigid-motion animation
# ------------------------------------------------------------------
class RigidMove(Animation):
    def __init__(self, mobject, src_apex, tgt_apex, total_rot, **kwargs):
        self.src_apex = np.array(src_apex, dtype=float)
        self.tgt_apex = np.array(tgt_apex, dtype=float)
        self.total_rot = float(total_rot)
        super().__init__(mobject, **kwargs)

    def begin(self):
        self._initial_points = self.mobject.points.copy()
        super().begin()

    def interpolate_mobject(self, alpha):
        rot = alpha * self.total_rot
        cos_r, sin_r = np.cos(rot), np.sin(rot)
        shift = alpha * (self.tgt_apex - self.src_apex)

        rel = self._initial_points - self.src_apex
        new_pts = np.empty_like(rel)
        new_pts[:, 0] = rel[:, 0] * cos_r - rel[:, 1] * sin_r
        new_pts[:, 1] = rel[:, 0] * sin_r + rel[:, 1] * cos_r
        new_pts[:, 2] = rel[:, 2]
        new_pts = new_pts + self.src_apex + shift

        self.mobject.points = new_pts


def rearrange_animations(circle_group, radius, n, row_center):
    theta = TAU / n
    src_apex = circle_group.get_center()
    target_rots, target_apexes = row_target(radius, n, row_center)

    anims = []
    for i, wedge in enumerate(circle_group):
        source_rot_template = i * theta
        target_rot_template = target_rots[i]
        delta = target_rot_template - source_rot_template
        anims.append(
            RigidMove(wedge,
                      src_apex=src_apex,
                      tgt_apex=target_apexes[i],
                      total_rot=delta)
        )
    return anims


# ------------------------------------------------------------------
# French narration script (SSML + plain captions)
# ------------------------------------------------------------------
R = tts.char("r")
N = tts.char("n")

script = [
    # [0] Hook — circle + radius + question
    {
        "caption": "Pourquoi l’aire d’un disque de rayon r vaut-elle πr² ?",
        "ssml": tts.ssml(
            f"Voici un disque <bookmark mark='radius'/> de rayon {R}. "
            f"<break time='250ms'/> Pourquoi son aire <bookmark mark='question'/> "
            f"vaut-elle pi fois {R} au carré ?"
        ),
    },
    # [1] Single wedge — two radii and the arc
    {
        "caption": "Découpons le disque en secteurs de rayon r.",
        "ssml": tts.ssml(
            f"Découpons-le <bookmark mark='wedge'/> en fines pointes. "
            f"Chacune a deux côtés droits <bookmark mark='sides'/> de longueur {R}, "
            f"<break time='180ms'/> et un bord courbé <bookmark mark='arc'/> à l'extérieur."
        ),
    },
    # [2] Arc length formula
    {
        "caption": "Avec n pointes, chaque arc vaut 2 pi r sur n.",
        "ssml": tts.ssml(
            f"Avec {N} secteurs égaux, <bookmark mark='arc_label'/> on divise la circonférence "
            f"par le nombre de secteurs. Chaque arc mesure deux pi fois {R} sur {N}."
        ),
    },
    # [3] Subdivision — n gets bigger
    {
        "caption": "Plus n augmente, plus les pointes deviennent fines.",
        "ssml": tts.ssml(
            "Gardons le même rayon. <bookmark mark='n6'/> Découpons le disque en six secteurs égaux. "
            "<bookmark mark='n12'/> En partageant chaque secteur en deux, on en obtient douze. "
            "<bookmark mark='n24'/> Un nouveau partage en donne vingt-quatre. "
            "<bookmark mark='n48'/> Avec quarante-huit secteurs, chaque arc est beaucoup plus court."
        ),
    },
    # [4] Rearrangement intro, n=6
    {
        "caption": "Avec six secteurs placés en alternance, les bords restent courbes.",
        "ssml": tts.ssml(
            "Repartons de six secteurs égaux. <bookmark mark='circle6'/> "
            "Rangeons-les en alternance, pointe en haut puis pointe en bas. "
            "<bookmark mark='row6'/> Les bords restent courbes."
        ),
    },
    # [5] n=12
    {
        "caption": "Avec douze secteurs, les bords se rapprochent de deux segments parallèles.",
        "ssml": tts.ssml(
            "Passons à douze secteurs. <bookmark mark='circle12'/> Rangeons-les de la même façon. "
            "<bookmark mark='row12'/> Les bords se rapprochent de deux segments parallèles."
        ),
    },
    # [6] n=48 + conclusion
    {
        "caption": "À la limite : base pi r, hauteur r, aire pi r carré.",
        "ssml": tts.ssml(
            f"Recommençons avec quarante-huit secteurs. <bookmark mark='circle48'/> "
            f"Il y aura vingt-quatre arcs en haut et autant en bas. "
            f"<bookmark mark='row48'/> <break time='250ms'/> "
            f"Quand on affine le découpage, les arcs se rapprochent de leurs cordes "
            f"et les côtés deviennent presque verticaux. "
            f"<bookmark mark='dimensions'/> La base tend vers pi fois {R}. "
            f"La hauteur tend vers le rayon {R}. "
            f"<bookmark mark='area'/> L’aire du rectangle limite est donc pi fois {R} au carré. "
            f"Le découpage conserve l’aire. C’est aussi celle du disque."
        ),
    },
]


# ------------------------------------------------------------------
# Combined scene
# ------------------------------------------------------------------
@dataclass
class _NoVoiceTracker:
    duration: float = 0.0


class CircleAreaFR(VoiceoverScene):
    """Intro + progressive subdivision + rearrangement, with French narration."""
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
    def narrated(self, item: dict[str, str]):
        if self._voiceover_enabled:
            with self.voiceover(text=item["ssml"], subcaption=tts.strip_ssml(item["ssml"])) as tracker:
                yield tracker
        else:
            yield _NoVoiceTracker()

    def chapter_narration(self, spoken):
        return self.narrated({'ssml': tts.ssml(spoken), 'caption': tts.strip_ssml(spoken)})

    def wait_until_bookmark(self, mark: str) -> None:
        if self._voiceover_enabled:
            super().wait_until_bookmark(mark)

    def half_circumference(self, radius, row_center):
        """Trace the six upper arcs directly on the twelve rearranged sectors."""
        rotations, apexes = row_target(radius, 12, row_center)
        upper = VGroup(*(
            Arc(radius=radius, start_angle=rotations[i], angle=TAU / 12,
                arc_center=apexes[i], color=BLACK, stroke_width=7)
            for i in range(1, 12, 2)
        ))
        heading = capsule_heading("Quelle longueur en haut ?")
        count = MathTex(r"6\ \text{arcs sur}\ 12", font_size=39).move_to(UP * 1.55)
        length = MathTex(r"6\times\frac{2\pi r}{12}=\frac{2\pi r}{2}=\pi r",
                         font_size=42).move_to(UP * 0.43)
        self.play(FadeIn(heading), run_time=0.5)
        with self.chapter_narration(
            "Comptez les arcs du bord supérieur. Quelle fraction du périmètre représentent-ils ?"
        ):
            self.wait(2)
        self.wait(4)
        self.play(LaggedStart(*(Create(arc) for arc in upper), lag_ratio=0.3),
                  FadeIn(count), run_time=2)
        with self.chapter_narration(
            "Un secteur sur deux apporte son arc au bord supérieur. "
            "Cela fait six arcs en haut sur les douze du cercle."
        ):
            self.wait(3)
        self.play(FadeIn(length), run_time=0.6)
        with self.chapter_narration(
            f"Leur longueur totale est exactement la moitié de la circonférence, soit pi fois {R}. "
            "Attention, on mesure le long des arcs. La ligne droite qui joint les deux extrémités "
            "est encore un peu plus courte."
        ):
            self.wait(4)
        self.play(FadeOut(upper), FadeOut(heading), FadeOut(count), FadeOut(length), run_time=0.5)

    def construct(self):
        self.camera.background_color = WHITE
        self._setup_voiceover()
        play_lesson_opening(self, 'Aire du cercle', 'Relier le découpage du disque\nà la formule de son aire.', narration=self.chapter_narration)
        play_chapter_outline(self, CHAPTERS, 0, 'Dans cette capsule, nous allons décrire les secteurs d’un disque, affiner le découpage, puis réarranger les morceaux pour comprendre le passage à la limite.', narration=self.chapter_narration)

        radius = 2.0

        # ============================================================
        # ACT 1 — Hook: circle with radius, question
        # ============================================================
        circle = Circle(radius=radius, color=BLACK, stroke_width=4)
        circle.set_fill(BLACK, opacity=0.2)

        radius_line = Line(ORIGIN, RIGHT * radius, color=BLACK, stroke_width=4)
        radius_label = MathTex("r", color=BLACK).next_to(radius_line, UP, buff=0.1)

        question = MathTex(r"A = \pi r^2", "\\;?", font_size=56)
        question.to_edge(UP)
        question[0].set_color(BLACK)
        question[1].set_color(BLACK)

        with self.narrated(script[0]):
            self.play(Create(circle), run_time=1.5)
            self.wait_until_bookmark("radius")
            self.play(Create(radius_line), Write(radius_label))
            self.wait_until_bookmark("question")
            self.play(Write(question))

        self.play(FadeOut(question))

        # ============================================================
        # ACT 2 — Single wedge: two radii + the arc
        # ============================================================
        n_intro = 12
        angle = TAU / n_intro

        wedge = Sector(
            radius=radius,
            angle=angle,
            start_angle=0,
            color=BLACK,
            fill_opacity=0.12,
            stroke_color=BLACK,
            stroke_width=3,
        )
        radius_a = Line(ORIGIN, RIGHT * radius, color=BLACK, stroke_width=3)
        radius_b = Line(
            ORIGIN,
            radius * np.array([np.cos(angle), np.sin(angle), 0]),
            color=BLACK,
            stroke_width=3,
        )

        r_label_a = MathTex("r", color=BLACK, font_size=36).move_to(
            radius * 0.55 * np.array([np.cos(0), np.sin(0), 0]) + DOWN * 0.3
        )
        r_label_b = MathTex("r", color=BLACK, font_size=36).move_to(
            radius * 0.55 * np.array([np.cos(angle), np.sin(angle), 0])
            + UP * 0.25 + LEFT * 0.15
        )

        arc = Arc(radius=radius, start_angle=0, angle=angle, color=BLACK, stroke_width=6)
        arc_label = MathTex(r"\frac{2\pi r}{n}", color=BLACK, font_size=36)
        arc_label.move_to(
            radius * 1.25 * np.array([np.cos(angle / 2), np.sin(angle / 2), 0])
        )

        with self.narrated(script[1]):
            self.wait_until_bookmark("wedge")
            self.play(
                Transform(radius_line, radius_a),
                FadeOut(radius_label),
            )
            self.play(Create(radius_b), FadeIn(wedge))
            self.wait_until_bookmark("sides")
            self.play(Write(r_label_a), Write(r_label_b))
            self.wait_until_bookmark("arc")
            self.play(Create(arc))

        with self.narrated(script[2]):
            self.wait_until_bookmark("arc_label")
            self.play(Write(arc_label))

        self.play(
            FadeOut(r_label_a),
            FadeOut(r_label_b),
            FadeOut(arc_label),
            FadeOut(arc),
            FadeOut(radius_line),
            FadeOut(radius_b),
            FadeOut(wedge),
        )

        # ============================================================
        # ACT 3 — Progressive subdivision 6 → 12 → 24 → 48
        # ============================================================
        play_chapter_outline(self, CHAPTERS, 1, 'Augmentons le nombre de secteurs.', narration=self.chapter_narration, preserve_content=True)
        n_tracker = Integer(6, color=BLACK, font_size=40)
        n_label = MathTex("n = ", font_size=40)
        counter_group = VGroup(n_label, n_tracker).arrange(RIGHT, buff=0.15)
        counter_group.to_corner(UR).shift(LEFT * 0.3)

        def make_subdiv_wedges(n):
            wedges = VGroup()
            for i in range(n):
                color = BLACK
                w = Sector(
                    radius=radius,
                    angle=TAU / n,
                    start_angle=i * TAU / n,
                    color=color,
                    fill_opacity=0.16 if i % 2 == 0 else 0.34,
                    stroke_color=BLACK,
                    stroke_width=1,
                )
                wedges.add(w)
            return wedges

        wedges_6 = make_subdiv_wedges(6)
        wedges_12 = make_subdiv_wedges(12)
        wedges_24 = make_subdiv_wedges(24)
        wedges_48 = make_subdiv_wedges(48)

        with self.narrated(script[3]):
            self.wait_until_bookmark("n6")
            self.play(
                FadeIn(counter_group),
                FadeOut(circle),
                LaggedStart(*[FadeIn(w) for w in wedges_6], lag_ratio=0.05),
                run_time=1.2,
            )
            self.wait_until_bookmark("n12")
            n_tracker.set_value(12)
            self.play(
                ReplacementTransform(wedges_6, wedges_12),
                run_time=1.0,
            )
            self.wait_until_bookmark("n24")
            n_tracker.set_value(24)
            self.play(
                ReplacementTransform(wedges_12, wedges_24),
                run_time=1.0,
            )
            self.wait_until_bookmark("n48")
            n_tracker.set_value(48)
            self.play(
                ReplacementTransform(wedges_24, wedges_48),
                run_time=1.0,
            )
            self.wait(1.2)

        self.play(FadeOut(wedges_48), FadeOut(counter_group))

        # ============================================================
        # ACT 4 — Rearrangement: circle wedges → row (n=6, 12, 48)
        # ============================================================
        play_chapter_outline(self, CHAPTERS, 2, 'Réarrangeons les mêmes secteurs sans changer leur aire.', narration=self.chapter_narration)
        rearr_radius = 1.3
        circle_pos = UP * 1.9
        row_pos = DOWN * 1.5

        n_label_tex = MathTex("n = ", font_size=36)
        n_tracker2 = Integer(6, color=BLACK, font_size=36)
        counter2 = VGroup(n_label_tex, n_tracker2).arrange(RIGHT, buff=0.1)
        counter2.to_corner(UR).shift(LEFT * 0.3)

        circ6 = make_circle_wedges(rearr_radius, 6).move_to(circle_pos)
        circ12 = make_circle_wedges(rearr_radius, 12).move_to(circle_pos)
        circ48 = make_circle_wedges(rearr_radius, 48).move_to(circle_pos)

        with self.narrated(script[4]):
            self.play(FadeIn(circ6), FadeIn(counter2), run_time=0.8)
            self.wait_until_bookmark("circle6")
            anims = rearrange_animations(circ6, rearr_radius, 6, row_pos)
            self.play(*anims, run_time=2.2)
            self.wait_until_bookmark("row6")
            self.wait(1.2)

        with self.narrated(script[5]):
            n_tracker2.set_value(12)
            self.play(
                FadeOut(circ6),
                FadeIn(circ12),
                run_time=0.8,
            )
            self.wait_until_bookmark("circle12")
            anims = rearrange_animations(circ12, rearr_radius, 12, row_pos)
            self.play(*anims, run_time=2.2)
            self.wait_until_bookmark("row12")
            self.wait(1.2)

        self.half_circumference(rearr_radius, row_pos)

        with self.narrated(script[6]):
            n_tracker2.set_value(48)
            self.play(
                FadeOut(circ12),
                FadeIn(circ48),
                run_time=0.8,
            )
            self.wait_until_bookmark("circle48")
            anims = rearrange_animations(circ48, rearr_radius, 48, row_pos)
            self.play(*anims, run_time=2.4)
            self.wait_until_bookmark("row48")
            limit_statement = MathTex(
                r"n\to\infty:\quad\text{base}\to\pi r,\quad\text{hauteur}\to r",
                font_size=36,
            ).move_to(UP * 1.5)
            area_formula = MathTex(r"A=\pi r\times r=\pi r^2", font_size=42)
            area_formula.next_to(limit_statement, DOWN, buff=0.4)
            self.wait_until_bookmark("dimensions")
            self.play(Write(limit_statement), run_time=1.2)
            self.wait_until_bookmark("area")
            self.play(Write(area_formula), run_time=1.0)
            self.wait(2.0)
        play_lesson_closing(
            self, 'Aire du cercle', ('Le découpage et le déplacement conservent l’aire.', 'À la limite, la base vaut πr et la hauteur r.', 'L’aire du disque est donc πr².'),
            r'r=3\ \mathrm{cm}',
            'Trouvez la base du rectangle obtenu à la limite,\npuis l’aire du disque.',
            recap_spoken=(
                'En résumé, découper et déplacer les secteurs conserve l’aire du disque. À la limite, la base '
                'vaut pi fois le rayon et la hauteur vaut le rayon. En multipliant ces longueurs, on obtient '
                'pi fois le carré du rayon.'
            ),
            practice_spoken=(
                'Le rayon mesure trois centimètres. À la limite, quelle est la longueur de la base '
                'du rectangle ? Quelle est l’aire du disque ?'
            ),
            solution=PracticeSolution(
                formula=r'\text{base}=\frac{2\pi\cdot3}{2}=3\pi\ \mathrm{cm}\qquad A=3\pi\cdot3=9\pi\ \mathrm{cm}^2',
                insight='La base correspond à la moitié du périmètre.',
                spoken=(
                    'La moitié du périmètre donne trois pi centimètres. La hauteur vaut trois '
                    'centimètres. Leur produit donne neuf pi centimètres carrés.'
                ),
            ),
            narration=self.chapter_narration,
        )
