"""List open article submissions. Only the scheduled workflow assigns the editor."""
import argparse
import json
from pathlib import PurePosixPath
import subprocess

REPO = 'matthewdgreen/journal-of-cryptographic-archaeology'
EDITOR = 'matthewdgreen'
ISSUES = f'repos/{REPO}/issues'


def api(*args):
    return json.loads(subprocess.check_output(['gh', 'api', *args], text=True))


def is_submission(issue):
    if issue['state'] != 'open':
        return False
    if any(label['name'].casefold() == 'submission' for label in issue['labels']):
        return True
    if 'pull_request' in issue:
        # An unedited PR template also appears on site changes. Inspect paths only.
        number = int(issue['number'])
        pages = api(f'repos/{REPO}/pulls/{number}/files?per_page=100', '--paginate', '--slurp')
        for page in pages:
            for change in page:
                path = PurePosixPath(change['filename'])
                if (change['status'] != 'removed' and path.parent == PurePosixPath('docs/articles')
                        and path.suffix.lower() == '.pdf' and not path.name.startswith('.')):
                    return True
        return False
    # Also recognize the journal form if the label was missed.
    body = (issue.get('body') or '').casefold()
    return all(h in body for h in ('### what did you discover?', '### ai disclosure', '### manuscript'))


def assigned(issue):
    return any(a['login'].casefold() == EDITOR for a in issue['assignees'])


def scan(assign=False):
    # GitHub's issues endpoint includes PRs and handles assignments for both.
    pages = api(f'{ISSUES}?state=open&per_page=100', '--paginate', '--slurp')
    matches = [issue for page in pages for issue in page if is_submission(issue)]
    if not assign:
        return [{key: i[key] for key in ('number', 'title', 'html_url', 'updated_at')}
                for i in matches]

    # Avoid printing untrusted titles, bodies or links into Actions logs.
    count = 0
    for issue in matches:
        if assigned(issue):
            continue
        number = int(issue['number'])
        # Confirm the issue is still eligible and preserve any existing assignees.
        current = api(f'{ISSUES}/{number}')
        if not is_submission(current) or assigned(current):
            continue
        result = api(f'{ISSUES}/{number}/assignees', '--method', 'POST', '-f', f'assignees[]={EDITOR}')
        if not assigned(result):
            raise RuntimeError(f'Could not assign issue #{number}')
        count += 1
        kind = 'pull request' if 'pull_request' in current else 'issue'
        print(f'Assigned {kind} #{number} to the editor.')
    return {'open_submissions': len(matches),
            'including_pull_requests': sum('pull_request' in i for i in matches),
            'new_assignments': count}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assign', action='store_true', help='Assign unflagged submissions on GitHub')
    print(json.dumps(scan(parser.parse_args().assign), indent=2))
