import unittest
from unittest.mock import patch

from check_submissions import EDITOR, ISSUES, is_submission, scan


def issue(**overrides):
    return dict({'state': 'open', 'labels': [{'name': 'submission'}], 'number': 42,
                 'title': 'An article', 'html_url': 'https://example.org', 'updated_at': 'today',
                 'assignees': [], 'body': ''}, **overrides)


class TestSubmissions(unittest.TestCase):
    def test_filter(self):
        self.assertTrue(is_submission(issue()))
        self.assertTrue(is_submission(issue(labels=[], body=(
            '### What did you discover?\n\nA letter\n### AI disclosure\nNone\n### Manuscript'))))
        self.assertFalse(is_submission(issue(labels=[], body=None)))
        self.assertFalse(is_submission(issue(state='closed')))
        self.assertFalse(is_submission(issue(pull_request={})))

    @patch('check_submissions.api')
    def test_read_only(self, api):
        api.return_value = [[issue(labels=[])], [issue()]]
        self.assertEqual([item['number'] for item in scan()], [42])
        self.assertEqual(api.call_count, 1)

    @patch('check_submissions.api')
    def test_single_assignment(self, api):
        flagged = issue(assignees=[{'login': EDITOR}])
        api.side_effect = [[[issue()]], issue(), flagged, [[flagged]]]
        self.assertEqual(scan(True)['new_assignments'], 1)
        self.assertEqual(scan(True)['new_assignments'], 0)
        self.assertEqual(api.call_args_list[2].args, (f'{ISSUES}/42/assignees',
                                                     '--method', 'POST', '-f', f'assignees[]={EDITOR}'))
        self.assertEqual(api.call_count, 4)

    @patch('check_submissions.api')
    def test_closed_between_read_and_notification(self, api):
        api.side_effect = [[[issue()]], issue(state='closed')]
        self.assertEqual(scan(True)['new_assignments'], 0)
        self.assertEqual(api.call_count, 2)
