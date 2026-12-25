"""MAT0339 14.1, 14.6–14.7 : respecter l'unité d'un angle dans une formule."""

import math

from manim import (
    BLACK,
    DOWN,
    RIGHT,
    WHITE,
    Arc,
    Circle,
    Create,
    DashedLine,
    Dot,
    Line,
    MathTex,
    MoveAlongPath,
    Rotate,
    Sector,
    Tex,
    Text,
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

LESSON_TITLE = 'Degrés et radians'
LESSON_OBJECTIVE = 'Employer l’unité d’angle demandée\npar la formule ou la calculatrice.'
CHAPTERS = (
    'Détecter une erreur d’unité',
    'Convertir et calculer',
    'Choisir le mode de calcul',
    'S’exercer avec un secteur',
)

config.background_color = WHITE
Text.set_default(color=BLACK)
Tex.set_default(color=BLACK)
MathTex.set_default(color=BLACK)


class DegresRadiansFormulesFR(TeachingScene):
    """Convertir avant de substituer, puis vérifier le mode de calcul."""
    capsule_protocol = True


    def construct(self):
        self.setup_narration()
        narration = None if self.silent else self.chapter_narration
        play_lesson_opening(self, LESSON_TITLE, LESSON_OBJECTIVE, narration=narration)
        play_chapter_outline(
            self, CHAPTERS, 0, 'Dans cette capsule, nous allons repérer une erreur d’unité, convertir un angle, choisir le mode de calcul, puis appliquer ces choix à un secteur de disque.',
            narration=narration,
        )
        self._question()
        self._one_sixth_turn()
        play_chapter_outline(
            self, CHAPTERS, 1, 'Convertissons l’angle, puis appliquons les formules avec leurs conditions.',
            narration=narration,
        )
        self._convert()
        self._arc_and_sector()
        self._formula_contract()
        play_chapter_outline(
            self, CHAPTERS, 2, 'Vérifions maintenant comment la calculatrice interprète l’angle saisi.',
            narration=narration,
        )
        self._calculator_mode()
        play_chapter_outline(
            self, CHAPTERS, 3, 'Calculons un autre arc et son secteur, puis contrôlons les résultats.',
            narration=narration,
        )
        self._self_check()
        self._self_check_answer()
        self._closing()

    def _question(self):
        data = self.formula(r'r=6\ \mathrm{cm},\qquad\theta=60^\circ', 45)
        attempted = self.formula(r's=r\theta=6\times60=360\ \mathrm{cm}\quad?', 43, BLACK)
        perimeter = self.formula(r'\text{Un tour : }2\pi r=12\pi\approx37{,}7\ \mathrm{cm}', 38)
        prompt = self.words('Un sixième de tour peut-il dépasser le tour complet ?', 29)
        self.new_page('Une formule juste, une mauvaise unité', data, attempted,
                      perimeter, prompt, gap=0.50)
        self.explain(
            'Sur un cercle de rayon six centimètres, un point tourne de '
            'soixante degrés. Un élève utilise la formule longueur égale rayon '
            'fois angle et trouve trois cent soixante centimètres. Le calcul '
            'arithmétique est correct. Dans quelle unité faut-il exprimer '
            'l’angle pour appliquer cette formule ?', data, attempted, hold=2,
        )
        self.explain(
            'Le tour complet mesure seulement douze pi centimètres, soit '
            'environ trente-sept virgule sept. Un sixième de ce tour ne peut '
            'pas mesurer trois cent soixante centimètres. L’ordre de grandeur '
            'révèle une confusion entre degrés et radians.',
            perimeter, prompt, hold=2,
        )

    def _one_sixth_turn(self):
        radius = 1.55
        circle = Circle(radius=radius, color=BLACK, stroke_width=2)
        base = DashedLine(circle.get_center(), circle.get_right(), color=BLACK,
                          stroke_width=2, dash_length=0.1)
        ray = Line(circle.get_center(), circle.get_right(), color=BLACK, stroke_width=3)
        arc = Arc(radius=radius, start_angle=0, angle=math.pi / 3,
                  color=BLACK, stroke_width=6)
        point = Dot(circle.get_right(), radius=0.085, color=BLACK,
                    fill_color=WHITE, fill_opacity=1, stroke_width=3)
        diagram = VGroup(circle, base, ray, arc, point)
        data = VGroup(
            self.formula(r'r=6\ \mathrm{cm}', 36),
            self.formula(r'\theta=60^\circ', 40),
            self.formula(r'\frac{60}{360}=\frac16\ \text{de tour}', 40),
        ).arrange(DOWN, buff=0.48)
        row = VGroup(diagram, data).arrange(RIGHT, buff=1.25)
        note = self.words('Le point suit l’arc ; le rayon tourne de 60°.', 29)
        self.new_page('Le même angle, une fraction de tour', row, note, gap=0.55)
        self.explain(
            'Regardons le mouvement. Le point mobile reste sur le cercle et le '
            'rayon tourne autour du centre. Soixante degrés représentent un '
            'sixième des trois cent soixante degrés d’un tour complet.',
            circle, base, ray, point, data, hold=2,
        )
        self.play(
            Create(arc),
            MoveAlongPath(point, arc.copy()),
            Rotate(ray, angle=math.pi / 3, about_point=circle.get_center()),
            run_time=2.8, rate_func=linear,
        )
        self.explain(
            'La longueur cherchée est celle de l’arc au trait épais. Elle représente '
            'elle aussi un sixième de la circonférence. Nous ne mesurons pas '
            'la corde qui relierait directement les deux positions.',
            note, hold=2,
        )

    def _convert(self):
        definition = self.formula(r'\theta_{\mathrm{rad}}=\frac{s}{r}\qquad(r>0)', 42)
        formula = self.formula(r's=r\theta_{\mathrm{rad}}', 48, BLACK)
        conversion = self.formula(
            r'\theta_{\mathrm{rad}}=\theta_{\mathrm{deg}}\frac\pi{180}'
            r'\quad\Longrightarrow\quad60\frac\pi{180}=\frac\pi3', 39,
        )
        meaning = self.words('60° et π/3 rad désignent la même rotation.', 30)
        self.new_page('Le radian est un rapport de longueurs', definition,
                      formula, conversion, meaning, gap=0.43)
        self.explain(
            'La mesure en radians est définie par la longueur de l’arc '
            'divisée par le rayon, avec un rayon strictement positif. En '
            'multipliant cette définition par le rayon, nous obtenons la '
            'formule de longueur d’arc. Voilà pourquoi son angle doit être '
            'exprimé en radians.', definition, formula, hold=2,
        )
        self.explain(
            'Pour convertir une mesure en degrés, multiplions par pi sur '
            'cent quatre-vingts. Soixante degrés donnent pi sur trois '
            'radians. L’angle géométrique n’a pas changé : seul le nombre '
            'qui le mesure a changé.', conversion, meaning, hold=2,
        )

    def _arc_and_sector(self):
        circle = Circle(radius=1.45, color=BLACK, stroke_width=2)
        sector = Sector(radius=1.45, start_angle=0, angle=math.pi / 3,
                        fill_color=BLACK, fill_opacity=0.20, stroke_width=0)
        arc = Arc(radius=1.45, start_angle=0, angle=math.pi / 3,
                  color=BLACK, stroke_width=6)
        radii = VGroup(
            Line([0, 0, 0], [1.45, 0, 0], color=BLACK),
            Line([0, 0, 0], [1.45 / 2, 1.45 * math.sqrt(3) / 2, 0], color=BLACK),
        )
        diagram = VGroup(circle, sector, radii, arc)
        results = VGroup(
            self.formula(r's=6\frac\pi3=2\pi\ \mathrm{cm}', 40, BLACK),
            self.formula(r'\mathcal A=\frac16\pi(6)^2=6\pi\ \mathrm{cm}^2', 37),
        ).arrange(DOWN, buff=0.75)
        row = VGroup(diagram, results).arrange(RIGHT, buff=0.85)
        note = self.words('Même fraction du tour, du disque et du bord.', 29)
        self.new_page('Retrouver le sixième de cercle', row, note, gap=0.6)
        self.explain(
            'Substituons la mesure correcte : six fois pi sur trois donne '
            'deux pi centimètres. C’est bien un sixième de douze pi, la '
            'circonférence complète.', circle, radii, arc, results[0], hold=2,
        )
        self.explain(
            'Le secteur grisé occupe aussi un sixième du disque. Son aire '
            'vaut donc un sixième de pi fois six au carré, soit six pi '
            'centimètres carrés. La longueur porte des centimètres ; '
            'l’aire porte des centimètres carrés.',
            sector, results[1], note, hold=2,
        )

    def _formula_contract(self):
        domain = self.formula(r'r>0,\qquad0\le\theta_{\mathrm{rad}}\le2\pi', 38)
        radians = self.formula(
            r'\text{Radians : }s=r\theta_{\mathrm{rad}},\qquad'
            r'\mathcal A=\frac12r^2\theta_{\mathrm{rad}}', 39,
        )
        degrees = self.formula(
            r'\text{Degrés : }s=\frac{\theta_{\mathrm{deg}}}{360}\,2\pi r,'
            r'\qquad\mathcal A=\frac{\theta_{\mathrm{deg}}}{360}\,\pi r^2', 37,
        )
        note = self.words('Un secteur ordinaire, sans tour supplémentaire.', 29)
        self.new_page('Lire l’unité demandée par la formule', domain, radians,
                      degrees, note, gap=0.45)
        self.explain(
            'Pour un secteur ordinaire, nous choisissons un angle entre '
            'zéro et deux pi radians, soit entre zéro et trois cent '
            'soixante degrés. En radians, la fraction du tour est l’angle '
            'divisé par deux pi. En multipliant cette fraction par l’aire '
            'du disque, nous obtenons un demi fois le rayon au carré fois '
            'l’angle.', domain, radians, note, hold=2,
        )
        self.explain(
            'Nous pouvons aussi travailler en degrés, à condition de '
            'conserver la fraction angle sur trois cent soixante. Les '
            'deux méthodes donnent la même longueur et la même aire. '
            'Une formule n’efface pas l’unité de sa donnée.', degrees, hold=2,
        )

    def _calculator_mode(self):
        wrong = VGroup(
            self.words('Mode DEG', 30, BLACK),
            self.formula(r'\sin\!\left((\pi/6)^\circ\right)\approx0{,}0091', 39, BLACK),
        ).arrange(RIGHT, buff=0.65)
        rad = VGroup(
            self.words('Mode RAD', 30, BLACK),
            self.formula(r'\sin(\pi/6)=\frac12', 42),
        ).arrange(RIGHT, buff=0.65)
        deg = VGroup(
            self.words('Mode DEG', 30, BLACK),
            self.formula(r'\sin(30^\circ)=\frac12', 42),
        ).arrange(RIGHT, buff=0.65)
        rows = VGroup(wrong, rad, deg).arrange(DOWN, buff=0.65)
        note = self.words('Le mode interprète le nombre entré comme un angle.', 28)
        self.new_page('La calculatrice doit lire la même unité', rows, note, gap=0.55)
        self.explain(
            'Le cahier présente une calculatrice en mode degrés qui reçoit '
            'pi sur six et donne environ zéro virgule zéro zéro neuf un. '
            'Ce mode lit le nombre pi sur six comme une mesure en degrés, '
            'soit environ zéro virgule cinq deux trois six degré. Ce n’est '
            'pas l’angle pi sur six radians.', wrong, hold=2,
        )
        self.explain(
            'Pour calculer le sinus de pi sur six radians, passons en mode '
            'radians et gardons cette entrée. Ou restons en mode degrés '
            'et entrons trente. Les deux donnent une moitié. La présence '
            'du symbole pi dans une saisie ne choisit pas le mode à '
            'notre place.', rad, deg, note, hold=2,
        )

    def _self_check(self):
        data = self.formula(r'r=4,\qquad\theta=\frac{5\pi}{6}\ \mathrm{rad}', 47)
        questions = VGroup(
            self.words('Quelle longueur d’arc ? Quelle aire de secteur ?', 30),
            self.words('Quelle fraction du cercle permet de vérifier ?', 29),
        ).arrange(DOWN, buff=0.45)
        self.new_page('À vous : l’exercice 14.7 B du cahier', data, questions, gap=0.7)
        self.explain(
            'Reprenons les données du cahier : un rayon de quatre et un '
            'angle de cinq pi sur six radians. Calculez la longueur de '
            'l’arc et l’aire du secteur. L’angle est déjà en radians : '
            'faut-il encore le convertir ? Vérifiez aussi quelle fraction '
            'du cercle il représente.', data, questions, hold=2, pause_after=6,
        )

    def _self_check_answer(self):
        fraction = self.formula(r'\frac{5\pi/6}{2\pi}=\frac5{12}', 43)
        length = self.formula(r's=4\frac{5\pi}{6}=\frac{10\pi}{3}', 45, BLACK)
        area = self.formula(r'\mathcal A=\frac12(4)^2\frac{5\pi}{6}=\frac{20\pi}{3}', 42)
        verification = self.formula(
            r'\frac5{12}(8\pi)=\frac{10\pi}{3},\qquad'
            r'\frac5{12}(16\pi)=\frac{20\pi}{3}', 37,
        )
        self.new_page('Réponse : cinq douzièmes du cercle', fraction, length,
                      area, verification, gap=0.42)
        self.explain(
            'Cinq pi sur six, divisé par deux pi, donne cinq douzièmes '
            'de tour. La formule d’arc donne dix pi sur trois, en unités '
            'de longueur. La formule d’aire donne vingt pi sur trois, '
            'dans les unités d’aire correspondantes. Aucune conversion '
            'supplémentaire n’était nécessaire.', fraction, length, area, hold=2,
        )
        self.explain(
            'Pour contrôler, prenons cinq douzièmes de la circonférence '
            'huit pi, puis cinq douzièmes de l’aire du disque seize pi. '
            'Nous retrouvons les deux résultats. Cette vérification '
            'relie les calculs à la même fraction de cercle.',
            verification, hold=2,
        )

    def _closing(self):
        # Les références détaillées restent dans le catalogue et le README.
        play_lesson_closing(
            self, LESSON_TITLE,
            (
                'Identifier l’unité de la mesure d’angle.',
                'Convertir selon la formule ou le mode.',
                'Contrôler la fraction du cercle et les unités.',
            ),
            r"\text{DEG}\qquad\cos\!\left((\pi/4)^\circ\right)\approx 0{,}9999",
            'Pourquoi la calculatrice affiche-t-elle ce résultat ?\nComment obtenir le cosinus de π/4 radians ?',
            recap_spoken=(
                'En résumé, repérez l’unité de l’angle. Avant de calculer, adaptez la mesure à la formule ou '
                'au mode de la calculatrice. Vérifiez la fraction de tour obtenue et l’unité du résultat.'
            ),
            practice_spoken=(
                'En mode degrés, on saisit le cosinus de pi sur quatre. La calculatrice affiche '
                'presque un. Pourquoi ? Comment obtenir le cosinus de pi sur quatre radians ?'
            ),
            solution=PracticeSolution(
                formula=r"\frac{\pi}{4}\ \mathrm{rad}=45^\circ,\qquad \cos(45^\circ)=\frac{\sqrt2}{2}",
                insight='Saisissez π/4 en mode radians ou 45 en mode degrés.',
                spoken=(
                    'La calculatrice a pris un angle inférieur à un degré. Passez en radians et gardez '
                    'pi sur quatre, ou entrez quarante-cinq en mode degrés. Le cosinus vaut alors '
                    'la racine carrée de deux divisée par deux.'
                ),
            ),
            narration=None if self.silent else self.chapter_narration,
        )
