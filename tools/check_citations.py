"""Check the release citations of the authored pages.

The writing guide ("Writing") requires that:

- every pull request cited with :pr: says the release that has the change, in the
  same sentence: "since 2.16 (:pr:`4443`)", "fixed in 2.13 (:pr:`3253`)", or "in
  pjproject ``master`` after 2.18 (:pr:`5605`)";
- every change described as "in pjproject ``master`` after X.Y" is cited in the same
  sentence: its pull request (:pr:), or, for a security fix merged from a private fork,
  its commit (:commit:) or its advisory (a GHSA link).

A sentence here is the text between two sentence ends (". "), blank lines or list
items, so a citation may be on another line of the same sentence. The writing guide
itself is skipped: it shows the roles as examples. Only the standard library is used,
so the check runs without .venv.

    python tools/docs.py citations
"""

import os
import re
import sys

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'docs', 'source')

# Not authored, or examples of the rules themselves
SKIP_DIRS = ('pjproject', os.path.join('api', 'generated'))
SKIP_FILES = (os.path.join('contributing', 'writing-guide.rst'),)

PR = re.compile(r':pr:`(\d+)`')
UNRELEASED = re.compile(r'``master``\s+after\s+\d')
RELEASE = re.compile(r'\b[12]\.\d+\b|``master``\s+after')
CITATION = re.compile(r':(pr|commit):`|/security/advisories/GHSA-')
# Sentence ends, blank lines, and the start of list items and table cells
BOUNDARY = re.compile(r'\.\s|\n[ \t]*\n|\n[ \t]*(?:[-*+]|\d+\.|#\.)[ \t]')


def authored_pages(src=SRC):
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        if rel != '.' and rel.startswith(SKIP_DIRS):
            dirs[:] = []
            continue
        for name in sorted(files):
            path = os.path.join(rel, name) if rel != '.' else name
            if name.endswith('.rst') and path not in SKIP_FILES:
                yield path


def sentence(text, start, end):
    """The sentence around text[start:end]."""
    begin = 0
    for m in BOUNDARY.finditer(text, 0, start):
        begin = m.end()
    m = BOUNDARY.search(text, end)
    return text[begin:m.start() if m else len(text)]


def problems(text):
    """(line, message) for each citation that breaks the rules."""
    found = []
    for m in PR.finditer(text):
        if not RELEASE.search(sentence(text, m.start(), m.end())):
            found.append((text.count('\n', 0, m.start()) + 1,
                          f':pr:`{m.group(1)}` gives no release'))
    for m in UNRELEASED.finditer(text):
        if not CITATION.search(sentence(text, m.start(), m.end())):
            found.append((text.count('\n', 0, m.start()) + 1,
                          '"``master`` after" cites no :pr:, :commit: or advisory'))
    return sorted(found)


def check(src=SRC):
    """Print each problem; return their number."""
    count = 0
    for page in authored_pages(src):
        with open(os.path.join(src, page), encoding='utf-8') as f:
            text = f.read()
        for line, message in problems(text):
            print(f'{page.replace(os.sep, "/")}:{line}: {message}')
            count += 1
    if count:
        print(f'{count} citation problem(s). Every :pr: gives its release, and every '
              'change "in pjproject ``master`` after X.Y" cites its pull request, or '
              'its commit or advisory for a security fix: see the writing guide, '
              '"Writing" (docs/source/contributing/writing-guide.rst).')
    else:
        print('every cited pull request gives its release, and every unreleased '
              'change cites its pull request, commit or advisory')
    return count


if __name__ == '__main__':
    sys.exit(1 if check() else 0)
