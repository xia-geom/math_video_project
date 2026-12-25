"""Relate revolutions per minute, frequency, angular speed and period."""
import math

from manim import (
    BLACK,
    DOWN,
    RIGHT,
    WHITE,
    Circle,
    Dot,
    FadeOut,
    Line,
    SurroundingRectangle,
    ValueTracker,
    VGroup,
    config,
    linear,
)

from tools.teaching_chapters import (
    PracticeSolution,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)
from tools.teaching_layout import TeachingScene
from tools.teaching_numbers import FrenchDecimalNumber

LESSON_TITLE = 'Fréquence et rotation'
LESSON_OBJECTIVE = 'Relier cycles, radians et secondes\npour une rotation uniforme.'
CHAPTERS = (
    'Convertir les unités',
    'Suivre un tour complet',
    'Préciser le sens de rotation',
    'Vérifier les conversions',
)

config.background_color = WHITE


class FrequenceVitesseAngulaireFR(TeachingScene):
    capsule_protocol = True

    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE, narration=narration)
        play_chapter_outline(
            self, CHAPTERS, 0, 'Dans cette capsule, nous allons convertir des unités, suivre un tour complet, préciser le sens de rotation, puis vérifier nos conversions.',
            narration=narration,
        )
        self._question()
        self._convert_units()
        play_chapter_outline(
            self, CHAPTERS, 1, 'Synchronisons les compteurs, puis contrôlons la période.',
            narration=narration,
        )
        self._synchronized_counters()
        self._period_and_check()
        play_chapter_outline(
            self, CHAPTERS, 2, 'Voyons ce qui change lorsque le sens de rotation s’inverse.',
            narration=narration,
        )
        self._direction()
        play_chapter_outline(
            self, CHAPTERS, 3, 'Vérifions les conversions sur une nouvelle vitesse de rotation.',
            narration=narration,
        )
        self._self_check()
        self._closing()

    def _question(self):
        speed = self.formula(r'18\ \mathrm{tours/min}', 56)
        guesses = self.formula(r'f=18\ \mathrm{Hz}\;?\qquad'
                               r'\omega=18\ \mathrm{rad/s}\;?', 38, BLACK)
        idea = self.words('Compter des tours, mesurer un angle, chronométrer.', 28)
        self.new_page('Trois mesures d’une même rotation', speed, guesses, idea)
        self.explain(
            'Une roue tourne uniformément à dix-huit tours par minute dans le sens antihoraire. '
            'Peut-on garder le nombre dix-huit en passant aux hertz ou aux radians par seconde ? '
            'Repérons ce qui change dans chaque unité.', speed, guesses)
        self.explain(
            'La fréquence compte les cycles par seconde. La vitesse angulaire '
            'mesure l’angle parcouru par seconde. La période mesure le temps '
            'nécessaire pour accomplir un cycle. Ces trois grandeurs décrivent '
            'le même mouvement, mais répondent à des questions différentes.', idea)

    def _convert_units(self):
        frequency = self.formula(r'f=\frac{18}{60}=\frac3{10}'
                                 r'\ \mathrm{tour/s}=0{,}3\ \mathrm{Hz}', 40)
        revolution = self.formula(r'1\ \mathrm{tour}=2\pi\ \mathrm{rad}', 46, BLACK)
        angular = self.formula(r'\omega=2\pi f=\frac{3\pi}{5}\ \mathrm{rad/s}',
                               46, BLACK)
        self.new_page('Convertir une unité à la fois', frequency, revolution,
                      angular, gap=0.6)
        self.explain(
            'Une minute contient soixante secondes. Dix-huit tours répartis '
            'sur soixante secondes donnent trois dixièmes de tour par seconde. '
            'La fréquence vaut donc zéro virgule trois hertz. Le hertz est '
            'simplement l’unité des cycles par seconde.', frequency)
        self.explain(
            'Chaque tour correspond à deux pi radians. Pour passer des tours '
            'par seconde aux radians par seconde, on multiplie donc la fréquence '
            'par deux pi. On obtient trois pi sur cinq radians par seconde. '
            'Les deux conversions ont des rôles distincts.', revolution, angular)

    def _synchronized_counters(self):
        elapsed = ValueTracker(0)
        wheel = Circle(radius=1.55, color=BLACK, stroke_width=3)
        center = Dot(wheel.get_center(), radius=0.045, color=BLACK)
        initial = Dot(wheel.get_right(), radius=0.045, color=BLACK)
        radius = Line(wheel.get_center(), wheel.get_right(), color=BLACK,
                      stroke_width=3)
        point = Dot(wheel.get_right(), radius=0.075, color=BLACK)
        disk = VGroup(wheel, center, initial, radius, point)

        counters = []
        values = []
        for label, unit in [('Temps écoulé', r'\mathrm{s}'),
                            ('Nombre de tours', r'\mathrm{tour}'),
                            ('Angle parcouru', r'\mathrm{rad}')]:
            value = FrenchDecimalNumber(0, num_decimal_places=2, font_size=38, color=BLACK)
            values.append(value)
            number = VGroup(value, self.formula(unit, 32)).arrange(RIGHT, buff=0.22)
            counters.append(VGroup(self.words(label, 28, BLACK), number)
                            .arrange(DOWN, buff=0.16))
        readings = VGroup(*counters).arrange(DOWN, buff=0.38)
        layout = VGroup(disk, readings).arrange(RIGHT, buff=1.25)
        note = self.words('Compteurs arrondis à deux décimales.', 28)
        self.new_page('Synchroniser les trois compteurs', layout, note, gap=0.3)

        # All visual objects belong to the page. Attach updaters only after layout.
        omega = 3 * math.pi / 5
        radius.add_updater(lambda m: m.put_start_and_end_on(
            wheel.get_center(), wheel.point_at_angle(omega * elapsed.get_value())))
        point.add_updater(lambda m: m.move_to(
            wheel.point_at_angle(omega * elapsed.get_value())))
        values[0].add_updater(lambda m: m.set_value(elapsed.get_value()))
        values[1].add_updater(lambda m: m.set_value(0.3 * elapsed.get_value()))
        values[2].add_updater(lambda m: m.set_value(omega * elapsed.get_value()))
        self.explain(
            'Le chronomètre démarre en même temps que la rotation. '
            'Suivons le même point avec trois compteurs : le temps écoulé, '
            'le nombre de tours et l’angle parcouru. Nous figerons l’image '
            'après une seconde pour les comparer.', disk, readings, note)
        self.play(elapsed.animate.set_value(1), run_time=1, rate_func=linear)
        first_check = SurroundingRectangle(VGroup(counters[1], counters[2]),
                                            color=BLACK, buff=0.12, stroke_width=2)
        self.page.add(first_check)
        self.explain(
            'Après une seconde, la roue a parcouru zéro virgule trois tour. '
            'C’est le même déplacement que trois pi sur cinq radians, '
            'soit environ un virgule quatre-vingt-huit radian. Elle '
            'n’a pas encore terminé un tour.', first_check, hold=1.4)
        self.play(FadeOut(first_check), run_time=0.35)
        # Retire the first highlight before the final page fade can restore it.
        self.page.remove(first_check)
        self.play(elapsed.animate.set_value(10 / 3), run_time=7 / 3, rate_func=linear)
        # Freeze every updater before another page can remove these mobjects.
        for mob in (radius, point, *values):
            mob.clear_updaters()
        completed = SurroundingRectangle(readings, color=BLACK,
                                         buff=0.12, stroke_width=2)
        self.page.add(completed)
        self.explain(
            'Au retour au point de départ, le compteur de tours vaut un '
            'et celui des radians vaut deux pi. Le chronomètre affiche '
            'environ trois virgule trente-trois secondes. Cette durée '
            'est la période.', completed, hold=1.5)

    def _period_and_check(self):
        period = self.formula(r'T=\frac1f=\frac{10}{3}\ \mathrm{s}', 52)
        cycles = self.formula(r'fT=\frac3{10}\cdot\frac{10}{3}=1', 44)
        angle = self.formula(r'\omega T=\frac{3\pi}{5}\cdot\frac{10}{3}=2\pi',
                             44, BLACK)
        self.new_page('Un cycle fournit deux contrôles', period, cycles, angle)
        self.explain(
            'Calculons cette durée exactement. Un cycle divisé par trois '
            'dixièmes de cycle par seconde donne dix tiers de seconde. '
            'La période est l’inverse de la fréquence. Plus les cycles '
            'se répètent rapidement, plus leur durée diminue.', period)
        self.explain(
            'Vérifions les deux produits sur une période. En multipliant la fréquence par la période, '
            'on retrouve un cycle. En multipliant la vitesse angulaire par cette même durée, '
            'on retrouve deux pi radians pour le tour complet dans le sens antihoraire.',
            cycles, angle)

    def _self_check(self):
        rotation = self.formula(r'30\ \mathrm{tours/min}', 56)
        convention = self.words('Rotation uniforme dans le sens antihoraire.', 29)
        question = self.formula(r'f\ \text{en Hz},\qquad'
                                r'\omega\ \text{en rad/s},\qquad T\ \text{en s}\;?', 36)
        self.new_page('À vous de convertir', rotation, convention, question, gap=0.65)
        self.explain(
            'Une autre roue tourne uniformément dans le sens antihoraire '
            'et effectue trente tours par minute. Trouvez '
            'sa fréquence en hertz, sa vitesse angulaire en radians par '
            'seconde et sa période. Gardez les unités et contrôlez '
            'l’angle parcouru pendant une période.', rotation, convention,
            question, pause_after=6)
        f = self.formula(r'f=\frac{30}{60}=0{,}5\ \mathrm{Hz}', 44)
        omega = self.formula(r'\omega=\pi\ \mathrm{rad/s}', 46, BLACK)
        period = self.formula(r'T=2\ \mathrm{s},\qquad\omega T=2\pi', 44)
        self.new_page('Un demi-tour par seconde', f, omega, period)
        self.explain(
            'Trente tours par minute donnent un demi-tour par seconde. '
            'La fréquence vaut un demi-hertz, la vitesse angulaire '
            'pi radians par seconde, et la période deux secondes. '
            'Pendant ces deux secondes, l’angle parcouru vaut bien deux pi.',
            f, omega, period)

    def _direction(self):
        antihoraire = self.formula(
            r'\text{Antihoraire : }\omega=+\frac{3\pi}{5}\ \mathrm{rad/s}', 40,
        )
        horaire = self.formula(
            r'\text{Horaire : }\omega=-\frac{3\pi}{5}\ \mathrm{rad/s}', 40,
        )
        unchanged = self.formula(r'f=0{,}3\ \mathrm{Hz},\qquad T=\frac{10}{3}\ \mathrm{s}', 40)
        general = self.formula(r'|\omega|=2\pi f,\qquad T=\frac{2\pi}{|\omega|}', 44, BLACK)
        self.new_page('Changer de sens, pas de période', antihoraire, horaire,
                      unchanged, general, gap=0.36)
        self.explain(
            'Nous avons choisi les angles positifs dans le sens antihoraire. '
            'À dix-huit tours par minute dans ce sens, la vitesse angulaire '
            'est positive. Si la roue tourne aussi vite dans le sens horaire, '
            'la vitesse angulaire devient négative.', antihoraire, horaire)
        self.explain(
            'La fréquence et la période restent positives : le nombre de cycles '
            'par seconde et leur durée ne dépendent pas du sens. Pour une '
            'rotation uniforme non immobile, les formules générales utilisent '
            'donc la valeur absolue de la vitesse angulaire.', unchanged, general)

    def _closing(self):
        play_lesson_closing(
            self, LESSON_TITLE,
            (
                'La fréquence compte les cycles par seconde.',
                'La vitesse angulaire s’exprime en rad/s.',
                'Un tour complet permet de vérifier la période.',
            ),
            r"18\ \mathrm{tours/min}\qquad\circlearrowleft",
            'Cahier A.1, question A · Rotation uniforme antihoraire.\nEt en deux secondes, quel angle parcourt la roue ?',
            recap_spoken=(
                'En résumé, la fréquence indique le nombre de cycles par seconde. La vitesse angulaire mesure '
                'la variation de l’angle en radians par seconde. Un tour correspond à deux pi radians et dure '
                'une période.'
            ),
            practice_spoken=(
                'Prolongeons la question A de la section A point un, dans l’annexe A du cahier. '
                'La roue tourne uniformément dans le sens antihoraire à dix-huit tours par minute. '
                'Calculez sa vitesse angulaire, puis l’angle parcouru en deux secondes, en radians.'
            ),
            solution=PracticeSolution(
                formula=r"\omega=\frac{3\pi}{5}\ \mathrm{rad/s},\qquad \Delta\theta=2\cdot\frac{3\pi}{5}=\frac{6\pi}{5}\ \mathrm{rad}",
                insight='En deux secondes, la roue fait trois cinquièmes de tour.',
                spoken=(
                    'Dix-huit tours par minute donnent trois dixièmes de tour par seconde. '
                    'En multipliant par deux pi, on obtient trois pi sur cinq radians par seconde. '
                    'En deux secondes, l’angle parcouru vaut six pi sur cinq radians. '
                    'C’est un peu plus d’un demi-tour.'
                ),
            ),
            narration=None if self.silent else self.chapter_narration,
        )
