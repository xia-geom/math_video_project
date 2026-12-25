"""Checks for the hardened public workflows, not all repository administration."""

import unittest
from pathlib import Path

import yaml

from scripts.check_workflow_policy import validate_repository

ROOT = Path(__file__).resolve().parents[1]
FILES = ('smoke.yml', 'public-audit.yml', 'teaching-revision.yml',
         'uqam-revision.yml', 'uqam-ouvertures.yml')
MANUAL_MAIN = "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'"


def read_workflow(name):
    # BaseLoader keeps GitHub's `on` key a string instead of YAML 1.1 boolean True.
    return yaml.load((ROOT / '.github/workflows' / name).read_text(), Loader=yaml.BaseLoader)


class PublicWorkflowPolicyTests(unittest.TestCase):
    def test_every_active_workflow_has_reviewed_privileges(self):
        result = validate_repository(ROOT)
        self.assertEqual(result['status'], 'passed', result['violations'])

    def test_stacked_teaching_prs_receive_silent_construction_review(self):
        workflow = read_workflow('teaching-revision.yml')
        trigger = workflow['on']['pull_request']
        # A stacked PR targets another feature branch, not necessarily main.
        self.assertNotIn('branches', trigger)
        self.assertNotIn('branches-ignore', trigger)
        self.assertIn('scenes/**', trigger['paths'])
        job = workflow['jobs']['review']
        self.assertNotIn('if', job)
        self.assertEqual(job['env']['MANIM_DISABLE_VOICEOVER'], '1')
        checkout = next(step for step in job['steps']
                        if step.get('uses', '').startswith('actions/checkout@'))
        self.assertEqual(checkout['with']['ref'],
                         '${{ github.event.pull_request.head.sha || github.sha }}')
        review = next(step for step in job['steps']
                      if 'scripts/teaching_revision/validate.py' in step.get('run', ''))
        self.assertNotIn('if', review)
        self.assertNotIn('--narration', review['run'])
        speech = next(step for step in job['steps']
                      if 'scripts/review_course_speech.py' in step.get('run', ''))
        self.assertEqual(speech['if'], "github.event_name == 'pull_request'")
        self.assertNotIn('env', speech)
        self.assertNotIn('secrets.', speech['run'])
        self.assertIn('$RUNNER_TEMP/', speech['run'])
        self.assertNotIn('review_artifacts/teaching', speech['run'])
        self.assertIn('scripts/review_course_speech.py', trigger['paths'])
        for path in ('tools/course_captions.py', 'scripts/render_narrated_review.py',
                     'tests/test_course_captions.py'):
            self.assertIn(path, trigger['paths'])

    def test_uqam_export_regressions_run_without_legacy_render_or_credentials(self):
        workflow = read_workflow('uqam-revision.yml')
        tests = ('tests/test_uqam_full_photo.py', 'tests/test_uqam_instagram.py',
                 'tests/test_uqam_music_review.py')
        for path in (*tests, 'scripts/package_uqam_instagram.py',
                     'scripts/mix_uqam_music_review.py'):
            self.assertIn(path, workflow['on']['pull_request']['paths'])
        job = workflow['jobs']['export_checks']
        self.assertNotIn('needs', job)
        self.assertNotIn('if', job)
        self.assertNotIn('continue-on-error', job)
        self.assertNotIn('secrets.', str(job))
        test_step = next(step for step in job['steps']
                         if 'python -m pytest' in step.get('run', ''))
        self.assertNotIn('if', test_step)
        self.assertNotIn('continue-on-error', test_step)
        for path in (*tests, 'tests/test_public_workflow_policy.py',
                     'tests/test_course_workflow_syntax.py'):
            self.assertIn(path, test_step['run'])

    def test_five_workflows_are_read_only_on_pull_requests(self):
        for name in FILES:
            with self.subTest(name=name):
                d = read_workflow(name)
                self.assertIn('pull_request', d['on'])
                self.assertNotIn('pull_request_target', d['on'])
                self.assertEqual(d['permissions']['contents'], 'read')
                self.assertTrue(all(v == 'read' for v in d['permissions'].values()))
                for job in d['jobs'].values():
                    self.assertTrue(all(v in ('read', 'none') for v in job.get('permissions', {}).values()))

    def test_actions_are_pinned_and_checkout_retains_no_credentials(self):
        for name in FILES:
            for job in read_workflow(name)['jobs'].values():
                self.assertGreater(int(job['timeout-minutes']), 0)
                for step in job['steps']:
                    if 'uses' in step:
                        self.assertRegex(step['uses'], r'^[\w./-]+@[0-9a-f]{40}$')
                        if step['uses'].startswith('actions/checkout@'):
                            self.assertEqual(step['with']['persist-credentials'], 'false')

    def test_every_cloud_secret_is_guarded_before_step_execution(self):
        count = 0
        for name in FILES:
            d = read_workflow(name)
            self.assertNotIn('secrets.', str(d.get('env', {})))
            for job in d['jobs'].values():
                self.assertNotIn('secrets.', str(job.get('env', {})))
                for step in job['steps']:
                    if 'secrets.' not in str(step):
                        continue
                    count += 1
                    suffix = " && inputs.mode == 'azure'" if name == 'uqam-ouvertures.yml' else ' && inputs.narrated_review == true'
                    self.assertIn(step.get('if'), (MANUAL_MAIN + suffix, MANUAL_MAIN + suffix + " && steps.speech.outputs.available == 'true'"))
                    self.assertNotIn('secrets.', step.get('run', ''))
        self.assertEqual(count, 4)

    def test_paid_narration_is_not_default_dispatch_behavior(self):
        for name in ('teaching-revision.yml', 'uqam-revision.yml'):
            self.assertEqual(read_workflow(name)['on']['workflow_dispatch']['inputs']['narrated_review']['default'], 'false')
        self.assertEqual(read_workflow('uqam-ouvertures.yml')['on']['workflow_dispatch']['inputs']['mode']['default'], 'silent')

    def test_smoke_registry_and_existing_checks_are_not_disabled(self):
        jobs = read_workflow('smoke.yml')['jobs']
        self.assertEqual(jobs['render']['strategy']['matrix'], '${{ fromJSON(needs.catalog.outputs.matrix) }}')
        self.assertIn('scripts/select_affected_lessons.py --event-path "$GITHUB_EVENT_PATH"', str(jobs['catalog']['steps']))
        self.assertEqual(jobs['render']['if'], "needs.catalog.outputs.selected_count != '0'")
        self.assertEqual(jobs['catalog']['steps'][0]['with']['fetch-depth'], '0')
        self.assertIn('workflow_dispatch', read_workflow('smoke.yml')['on'])
        from tools.course_catalog import load_catalog
        self.assertEqual(len(load_catalog()[1]), 73)
        self.assertIn('ruff check .', [s.get('run') for s in jobs['lint']['steps']])
        self.assertEqual(jobs['render']['needs'], ['lint', 'compile', 'catalog'])
        self.assertNotIn('continue-on-error', jobs['lint'])
        self.assertIn('python -m py_compile', str(jobs['compile']))

    def test_secret_scan_covers_all_prs_and_never_uploads_raw_matches(self):
        d = read_workflow('public-audit.yml')
        self.assertFalse(d['on']['pull_request'])
        steps = d['jobs']['audit']['steps']
        self.assertTrue(any('refs/remotes/audit-pr-heads/*' in s.get('run', '') for s in steps))
        self.assertTrue(any('sha256sum --check --strict' in s.get('run', '') for s in steps))
        uploads = [s for s in steps if s.get('uses', '').startswith('actions/upload-artifact@')]
        self.assertEqual(len(uploads), 1)
        self.assertTrue(uploads[0]['with']['path'].endswith('/public-audit-summary.json'))


if __name__ == '__main__':
    unittest.main()
