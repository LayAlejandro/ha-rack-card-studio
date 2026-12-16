"""Discover and run every current automated test suite, failing on any failure.

Python: test_*.py via unittest; JS: test_*.cjs / test_*.mjs / test_*.js;
browser: *_browser.py. Core-only checks run separately with the pinned HA package.
"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / 'tests'


def run(group):
    if group == 'python':
        if not list(TESTS.glob('test_*.py')):
            raise SystemExit('No Python test suites found')
        return subprocess.call([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_*.py', '-v'], cwd=ROOT)
    if group == 'javascript':
        suites = sorted({p for pattern in ('test_*.cjs', 'test_*.mjs', 'test_*.js') for p in TESTS.glob(pattern)})
        prefix = ['node']
    else:
        suites = sorted(TESTS.glob('*_browser.py'))
        prefix = [sys.executable]
    if not suites:
        raise SystemExit(f'No {group} suites found')
    failures = []
    for suite in suites:
        print(f'\n=== {suite.name} ===', flush=True)
        if subprocess.call([*prefix, str(suite)], cwd=ROOT):
            failures.append(suite.name)
    print(f'{group}: {len(suites)-len(failures)}/{len(suites)} suites passed', flush=True)
    if failures:
        print('Failed: ' + ', '.join(failures), file=sys.stderr)
    return bool(failures)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=['python', 'javascript', 'browser', 'all'])
    group = parser.parse_args().group
    groups = ('python', 'javascript', 'browser') if group == 'all' else (group,)
    sys.exit(1 if any([run(item) for item in groups]) else 0)
