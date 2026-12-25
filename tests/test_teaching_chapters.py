"""Pilot navigation, containment and speech-clock regressions."""
from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from manim import FadeIn, FadeOut, Mobject, Scene, Text, VGroup, config, tempconfig

from scripts.render_course_coherence import validate_cards
from tools.teaching_chapters import (
    ACCENT,
    CAPSULE_GREEN,
    CAPSULE_LEFT_MARGIN,
    ERROR,
    INK,
    SUCCESS,
    PracticeSolution,
    assert_card_fits,
    chapter_card,
    contrast_ratio,
    play_chapter_outline,
    play_lesson_closing,
    play_lesson_opening,
)

TITLES = ('Tester une simplification', 'Facteurs ou termes ?',
          'Factoriser et garder les restrictions', 'Vérifier sa méthode')


def assert_rendered_ink(text, expected):
    # Text's SVG container keeps its default color in Manim 0.19; the visible
    # glyph paths carry the actual authored ink. Ignore transparent spacers.
    colors = {part.get_fill_color().to_hex() for part in text.family_members_with_points()
              if part.get_fill_opacity() > 0}
    assert colors == {expected}


@pytest.mark.parametrize('active', range(4))
def test_longest_pilot_outline_fits_and_only_active_row_is_bold(active):
    card = chapter_card(TITLES, active)
    assert_card_fits(card)
    assert [row.weight for row in card[1]] == [
        'BOLD' if i == active else 'NORMAL' for i in range(4)]
    assert all(row.font_size == pytest.approx(30) for row in card[1])
    assert card[1].get_left()[0] == pytest.approx(-5.3)


def test_text_palette_passes_contrast_including_tinted_error_panels():
    assert contrast_ratio(INK) >= 7
    for color in (ACCENT, SUCCESS, ERROR, CAPSULE_GREEN):
        assert contrast_ratio(color) >= 4.5
        channels = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
        tint = '#' + ''.join(f'{round(0.06 * c + 0.94 * 255):02X}' for c in channels)
        assert contrast_ratio(color, tint) >= 4.5


def test_overflow_fails_instead_of_shrinking_text():
    with pytest.raises(ValueError, match='safe margins'):
        chapter_card(('Un très long titre ' * 15,), 0)


class ClockScene:
    def __init__(self):
        self.renderer = SimpleNamespace(time=0.0)
        self.camera = SimpleNamespace()
        self.mobjects = []
        self.page = None
        self.presented = []

    def play(self, *animations, run_time):
        for animation in animations:
            if isinstance(animation, FadeIn):
                self.presented.append(animation.mobject)
                self.mobjects.append(animation.mobject)
            elif isinstance(animation, FadeOut):
                self.remove(animation.mobject)
        self.renderer.time += run_time

    def wait(self, duration):
        self.renderer.time += duration

    def remove(self, *objects):
        self.mobjects = [obj for obj in self.mobjects if obj not in objects]


def test_solution_follows_full_speech_and_reflection_and_keeps_prompt(tmp_path):
    scene = ClockScene()
    scene.capsule_protocol = True
    heard = []

    @contextmanager
    def narration(text):
        heard.append(text)
        if text == 'Expliquez.':
            assert scene.mobjects == [scene.presented[-1]]
        if text == 'Voici le calcul.':
            assert scene.mobjects == scene.presented[-2:]
            assert scene.mobjects[0].get_bottom()[1] > scene.mobjects[1].get_top()[1]
        yield
        scene.wait(12)

    with tempconfig({'media_dir': str(tmp_path)}):
        play_lesson_opening(scene, 'Une fraction', 'Objectif de conception')
        for i in range(len(TITLES)):
            play_chapter_outline(scene, TITLES, i, 'Présentation.')
        play_lesson_closing(
            scene, 'Une fraction', ('Un.', 'Deux.', 'Trois.'), '6/9', 'Simplifiez.',
            practice_spoken='Expliquez.', recap_spoken='En résumé, retenez ceci.',
            solution=PracticeSolution('6/9=2/3', 'On divise par trois.', 'Voici le calcul.'),
            narration=narration,
        )
    events = scene.chapter_review_events
    question, solution, recap, final = events[-4:]
    assert heard == ['Expliquez.', 'Voici le calcul.', 'En résumé, retenez ceci.']
    assert question['speech_end'] - question['visible_from'] == pytest.approx(12)
    assert question['reflection_end'] - question['speech_end'] == pytest.approx(8)
    assert solution['start'] == question['reflection_end']
    assert solution['speech_end'] < recap['start'] < final['start']
    assert scene.mobjects == [scene.presented[-1]]
    scene.mobjects.append(Mobject())  # Manim's point-free Wait placeholder
    validate_cards(events, scene, [])
    with pytest.raises(ValueError, match='incomplete'):
        validate_cards(events[:2] + events[3:], scene, [])
    scene.mobjects.pop(0)
    with pytest.raises(ValueError, match='signature'):
        validate_cards(events, scene, [])


def test_card_waits_for_complete_speech_and_clears_stale_updaters():
    scene = ClockScene()
    stale = Text('Ancienne page').add_updater(lambda _: None)
    scene.mobjects = [stale]
    scene.page = stale

    @contextmanager
    def narration(text):
        assert scene.page is None
        start = scene.renderer.time
        yield
        scene.renderer.time = max(scene.renderer.time, start + 8)

    play_chapter_outline(scene, TITLES, 0, 'Commençons.', narration=narration)
    event = scene.chapter_review_events[0]
    assert event['speech_end'] - event['visible_from'] == pytest.approx(8)
    assert event['end'] - event['speech_end'] == pytest.approx(0.4)
    assert not stale.updaters
    assert scene.page is None
    assert not scene.mobjects


def test_names_and_order_cannot_drift_between_reminders():
    scene = ClockScene()
    play_chapter_outline(scene, TITLES, 0, 'Commençons.')
    with pytest.raises(ValueError, match='exactly once'):
        play_chapter_outline(scene, TITLES, 0, 'Encore.')
    with pytest.raises(ValueError, match='names and order'):
        play_chapter_outline(scene, tuple(reversed(TITLES)), 1, 'Suite.')
    with pytest.raises(ValueError, match='exactly once'):
        play_chapter_outline(scene, TITLES, 2, 'Suite.')


@pytest.mark.parametrize('capsule_protocol', [False, True])
def test_continuing_diagram_restores_objects_and_original_updater_states(tmp_path,
                                                                         capsule_protocol):
    class ContinuingDiagram(Scene):
        def construct(self):
            play_chapter_outline(self, TITLES, 0, 'Voici le plan.',
                                 capsule_protocol=capsule_protocol)

            def update(item, dt):
                return None
            active = Text('Diagramme').add_updater(update)
            frozen = Text('Annotation').add_updater(update)
            frozen.suspend_updating()
            self.add(active, frozen)
            page = self.page = VGroup(active, frozen)

            @contextmanager
            def narration(spoken):
                assert active not in self.mobjects and frozen not in self.mobjects
                assert self.page is None
                assert active.updating_suspended and frozen.updating_suspended
                yield

            play_chapter_outline(self, TITLES, 1, 'Suite du raisonnement.',
                                 narration=narration, preserve_content=True,
                                 capsule_protocol=capsule_protocol)
            assert active in self.mobjects and frozen in self.mobjects
            assert self.page is page
            assert active.updaters == frozen.updaters == [update]
            assert not active.updating_suspended
            assert frozen.updating_suspended

    with tempconfig({'dry_run': True, 'skip_animations': True,
                     'media_dir': str(tmp_path), 'progress_bar': 'none'}):
        ContinuingDiagram().render()


@pytest.mark.parametrize('capsule_protocol', [False, True])
def test_title_only_opening_is_opt_in_and_keeps_duplicate_guard(tmp_path, capsule_protocol):
    scene = ClockScene()
    title = 'Du cercle unité au sinus'
    objective = 'Comprendre le lien\navec une ordonnée.'
    spoken = []

    @contextmanager
    def narration(text):
        spoken.append(text)
        yield

    with tempconfig({'media_dir': str(tmp_path)}):
        play_lesson_opening(scene, title, objective, narration=narration,
                            capsule_protocol=capsule_protocol)
    card, = scene.presented
    assert card[0].original_text == title
    if capsule_protocol:
        assert len(card) == 1
        assert card.get_center() == pytest.approx([0, 0, 0])
        assert_rendered_ink(card[0], CAPSULE_GREEN)
        assert spoken == [f'{title}.']
        assert 'logo' not in scene.chapter_review_events[0]
    else:
        assert len(card) == 4
        assert [item.original_text for item in card[:3]] == [title, 'Objectif', objective]
        assert_rendered_ink(card[0], INK)
        assert card[3].width == pytest.approx(3.6)
        assert spoken == [f'{title}. {objective.replace(chr(10), " ")}']
        assert scene.chapter_review_events[0]['logo_exact'] is False
    assert not scene.mobjects
    with pytest.raises(RuntimeError, match='Duplicate UQAM opening'):
        play_lesson_opening(scene, title, objective, capsule_protocol=capsule_protocol)


def test_each_line_of_the_opening_title_is_centered_independently(tmp_path):
    scene = ClockScene()
    title = 'Modèles probabilistes\nélémentaires'
    with tempconfig({'media_dir': str(tmp_path)}):
        play_lesson_opening(scene, title, 'Conception', capsule_protocol=True)
    lines, = scene.presented
    assert [line.original_text for line in lines] == title.splitlines()
    assert all(line.get_center()[0] == pytest.approx(0) for line in lines)
    assert lines[0].get_bottom()[1] > lines[1].get_top()[1]
    assert lines.get_center() == pytest.approx([0, 0, 0])
    for line in lines:
        assert_rendered_ink(line, CAPSULE_GREEN)
    assert scene.chapter_review_events[0]['spoken'] == 'Modèles probabilistes élémentaires.'


def test_capsule_plan_lists_and_speaks_all_points_before_title_only_transitions(tmp_path):
    scene = ClockScene()
    scene.capsule_protocol = True
    titles = ('Le cercle unité', 'La courbe du sinus', 'La période', 'À vous')
    plan = ('Dans cette capsule, nous allons présenter le cercle unité, construire '
            'la courbe du sinus, reconnaître sa période, puis reprendre un exemple.')
    spoken = []

    @contextmanager
    def narration(text):
        spoken.append(text)
        start = scene.renderer.time
        yield
        scene.renderer.time = max(scene.renderer.time, start + 12)

    with tempconfig({'media_dir': str(tmp_path)}):
        play_chapter_outline(scene, titles, 0, plan, narration=narration)
        play_chapter_outline(scene, titles, 1, 'Construisons la courbe du sinus.',
                             narration=narration, capsule_protocol=True)
    outline, transition = scene.presented
    left = -config.frame_width / 2 + CAPSULE_LEFT_MARGIN
    assert outline[0].original_text == 'Plan de la capsule'
    assert_rendered_ink(outline[0], CAPSULE_GREEN)
    assert outline[0].get_left()[0] == pytest.approx(left)
    assert [row.original_text for row in outline[1]] == [
        f'{index + 1}. {title}' for index, title in enumerate(titles)]
    assert all(row.get_left()[0] == pytest.approx(left) for row in outline[1])
    for row in outline[1]:
        assert_rendered_ink(row, INK)
    assert len(transition) == 1
    assert transition[0].original_text == titles[1]
    assert_rendered_ink(transition[0], CAPSULE_GREEN)
    assert transition.get_center() == pytest.approx([0, 0, 0])
    assert spoken == [plan, 'Construisons la courbe du sinus.']
    assert [event['presentation'] for event in scene.chapter_review_events] == ['plan', 'transition']
    assert all(event['speech_end'] - event['visible_from'] == pytest.approx(12)
               for event in scene.chapter_review_events)


@pytest.mark.parametrize('capsule_protocol', [False, True])
@pytest.mark.parametrize('recap_spoken', [
    'le sinus est une ordonnée.',
    'En résumé, le sinus est une ordonnée.',
])
def test_capsule_closing_preserves_practice_and_legacy_behavior(tmp_path, capsule_protocol,
                                                              recap_spoken):
    scene = ClockScene()
    recap = ('Un cercle de rayon un.', 'Le sinus est une ordonnée.', 'Un tour se répète.')
    practice_spoken = 'Reprenez cet exemple.'
    spoken = []

    @contextmanager
    def narration(text):
        spoken.append(text)
        yield

    with tempconfig({'media_dir': str(tmp_path)}):
        play_lesson_closing(scene, 'Du cercle unité au sinus', recap, r'\sin(0)=0',
                            'Expliquez cette valeur.', recap_spoken=recap_spoken,
                            practice_spoken=practice_spoken, narration=narration,
                            capsule_protocol=capsule_protocol)

    events = scene.chapter_review_events
    if capsule_protocol:
        assert [event['kind'] for event in events] == ['closing_practice', 'recap', 'closing']
        practice, summary, final = scene.presented
        assert spoken == [practice_spoken, 'En résumé, le sinus est une ordonnée.']
        assert [row.original_text for row in summary[1]] == [f'• {line}' for line in recap]
        left = -config.frame_width / 2 + CAPSULE_LEFT_MARGIN
        for card in (practice, summary):
            assert_rendered_ink(card[0], CAPSULE_GREEN)
            assert card[0].get_left()[0] == pytest.approx(left)
        for row in summary[1]:
            assert_rendered_ink(row, INK)
        assert len(final) == 1
        assert final.get_center() == pytest.approx([0, 0, 0])
        assert final.width == pytest.approx(6.0)
        assert events[-1]['spoken'] == ''
        assert events[-1]['logo'] == 'faculty_code_reconstruction'
    else:
        assert [event['kind'] for event in events] == ['recap', 'closing_practice', 'closing']
        summary, practice, final = scene.presented
        assert spoken == [recap_spoken, practice_spoken, 'Fin de la capsule. À vous de poursuivre.']
        assert [row.original_text for row in summary[1]] == list(recap)
        assert_rendered_ink(summary[0], INK)
        assert_rendered_ink(practice[0], INK)
        assert len(final) == 3
        assert final[0].original_text == 'Fin de la capsule'
        assert final[2].width == pytest.approx(3.6)
    assert practice[0].original_text == 'À vous'
    assert summary[0].original_text == 'À retenir'
    assert scene.mobjects == [final]
    assert events[-1]['end'] - events[-1]['visible_from'] >= 3
    assert events[-1]['logo_exact'] is False
