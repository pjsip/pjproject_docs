#!/usr/bin/env python3
"""Check the docs pages converted from pjproject files (sync/upstream-docs.toml).

For each source file, at the pinned commit of the pjproject submodule:

- every section of the file must map to a page, every mapping must match a
  section, and every page must exist; otherwise the check fails
- the sections that changed since the "synced" commit are listed with the page
  each belongs to: the work for the next sync

Used by "python tools/docs.py sync-status"; also runs on its own:
python tools/check_upstream_docs.py [--fail-on-changes]
"""

import os
import re
import subprocess
import sys
import tomllib

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_SRC = os.path.join(REPO, 'docs', 'source')
PJ_DIR = os.path.join(DOCS_SRC, 'pjproject')
MANIFEST = os.path.join(REPO, 'sync', 'upstream-docs.toml')

HEADING_RE = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
NUMBER_RE = re.compile(r'^\d+(\.\d+)*\.?\s+')


def git(*args):
    return subprocess.run(['git', '-C', PJ_DIR, *args], capture_output=True,
                          text=True, check=True).stdout


def sections(text):
    """Split a Markdown file into {key: body}. The key of a "##" section is
    its title without the number; deeper sections are "Parent / Child"."""
    out = {'(intro)': []}
    path = []           # titles of the enclosing sections, from level 2 down
    key = '(intro)'
    fence = None
    for line in text.split('\n'):
        stripped = line.strip()
        if fence:
            if stripped.startswith(fence):
                fence = None
        elif stripped.startswith(('```', '~~~')):
            fence = stripped[:3]
        else:
            m = HEADING_RE.match(line)
            if m and len(m.group(1)) >= 2:
                level = len(m.group(1))
                title = NUMBER_RE.sub('', m.group(2))
                path = path[:level - 2] + [title]
                key = ' / '.join(path)
                out.setdefault(key, [])
                continue
        out[key].append(line)
    return {k: '\n'.join(v).strip() for k, v in out.items()}


def page_of(key, mapping):
    """The page a section belongs to: its own key, else its nearest parent's."""
    parts = key.split(' / ')
    while parts:
        k = ' / '.join(parts)
        if k in mapping:
            return mapping[k]
        parts.pop()
    return None


def main(fail_on_changes=False, log=print):
    with open(MANIFEST, 'rb') as f:
        manifest = tomllib.load(f)
    pin = git('rev-parse', '--short', 'HEAD').strip()
    errors = 0
    changes = 0

    for src in manifest['source']:
        name, synced, mapping = src['file'], src['synced'], src['sections']
        log(f'{name}: synced at {synced}, pin at {pin}')
        current = sections(git('show', f'HEAD:{name}'))

        for key in current:
            if page_of(key, mapping) is None:
                log(f'  ERROR: section "{key}" is not mapped to a page')
                errors += 1
        for key in mapping:
            if key not in current:
                log(f'  ERROR: mapped section "{key}" is not in the file')
                errors += 1
        for page in sorted(set(mapping.values())):
            if not os.path.exists(os.path.join(DOCS_SRC, page + '.rst')):
                log(f'  ERROR: page {page} does not exist')
                errors += 1

        old = sections(git('show', f'{synced}:{name}'))
        for key in sorted(set(old) | set(current)):
            if old.get(key) == current.get(key):
                continue
            state = ('added' if key not in old else
                     'removed' if key not in current else 'changed')
            page = page_of(key, mapping) or '(unmapped)'
            log(f'  {state}: "{key}" -> {page}')
            changes += 1
        if not changes:
            log('  no changes since the last sync')

    if errors:
        log(f'{errors} error(s)')
        return 1
    return 1 if (fail_on_changes and changes) else 0


if __name__ == '__main__':
    sys.exit(main('--fail-on-changes' in sys.argv))
