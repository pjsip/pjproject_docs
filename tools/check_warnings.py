"""Check the warnings of a nitpicky Sphinx build ("-n -w <file>").

Used by "python tools/docs.py check". Warnings in the generated API pages
(api/generated/) are ignored. In the hand-written pages every warning is a
problem, except unresolved references listed in known_broken_refs.txt. When a
listed reference is fixed, remove it from the list ("docs.py check
--update-known-refs" rewrites the list from the current build).
"""

import os
import re

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.normpath(os.path.join(TOOLS_DIR, '..', 'docs', 'source'))
KNOWN_REFS = os.path.join(TOOLS_DIR, 'known_broken_refs.txt')

WARNING_RE = re.compile(r'^(?:(?P<loc>.+?)(?::(?P<line>\d+))?: )?'
                        r'(?P<level>WARNING|ERROR|CRITICAL): (?P<msg>.*)$')
IGNORED_DIRS = ('api/generated/', 'pjproject/')
BROKEN_REF = 'reference target not found'


def parse(path):
    """(page, line, message) for each warning; page is relative to docs/source,
    or '' for a warning without a location."""
    with open(path, encoding='utf-8', errors='replace') as f:
        for text in f:
            m = WARNING_RE.match(text.rstrip('\n'))
            if not m:
                continue            # continuation of a multi-line warning
            loc = m.group('loc') or ''
            page = ''
            if loc:
                page = os.path.relpath(loc, SOURCE_DIR).replace(os.sep, '/')
            yield page, m.group('line'), m.group('msg')


def read_known():
    if not os.path.exists(KNOWN_REFS):
        return set()
    with open(KNOWN_REFS, encoding='utf-8') as f:
        return {s.strip() for s in f if s.strip() and not s.startswith('#')}


def report(page, line, msg, log):
    if os.environ.get('GITHUB_ACTIONS') == 'true':
        loc = f' file=docs/source/{page}' if page else ''
        loc += f',line={line}' if page and line else ''
        log(f'::error{loc}::{msg}')
    else:
        where = f'{page}:{line}' if line else page
        log(f'{where}: {msg}' if where else msg)


def check(warnings_file, update=False, log=print):
    """Returns the number of problems found."""
    known = read_known()
    errors = 0
    broken = set()
    for page, line, msg in parse(warnings_file):
        if page.startswith(IGNORED_DIRS):
            continue
        if BROKEN_REF in msg:
            key = f'{page}: {msg}'
            broken.add(key)
            if key in known or update:
                continue
        report(page, line, msg, log)
        errors += 1

    if update:
        with open(KNOWN_REFS, 'wt', encoding='utf-8', newline='\n') as f:
            f.write('# Unresolved references in the hand-written pages that '
                    'tools/check_warnings.py\n# tolerates. Fix them and remove '
                    'them from this list; do not add new ones.\n')
            f.writelines(f'{k}\n' for k in sorted(broken))
        log(f'wrote {len(broken)} known broken references to {KNOWN_REFS}')
    else:
        for key in sorted(known - broken):
            log(f'fixed, remove from known_broken_refs.txt: {key}')

    log(f'{errors} new warning(s) in hand-written pages; '
        f'{len(broken & known)} known broken reference(s)')
    return errors
