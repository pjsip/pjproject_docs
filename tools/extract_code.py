"""Extract the code blocks of a page into files, to build and run them.

Each ``code-block`` (or ``code``, ``sourcecode``) directive of the page, or of
the given language only (``c++`` and ``cpp`` are the same), is written to
OUTDIR/<page>-<n>.<ext>, where n counts the extracted blocks from 1 in page
order. The page's code is then exactly the code that is built and tested.
"""

import os
import re

DIRECTIVE = re.compile(r'^(\s*)\.\. (?:code-block|code|sourcecode)::\s*(\S*)\s*$')
ALIASES = {'c++': 'cpp', 'cxx': 'cpp', 'c#': 'csharp', 'cs': 'csharp',
           'py': 'python', 'python3': 'python', 'kt': 'kotlin',
           'sh': 'bash', 'shell': 'bash'}
EXTENSIONS = {
    'c': 'c', 'cpp': 'cpp', 'python': 'py', 'java': 'java', 'kotlin': 'kt',
    'csharp': 'cs', 'swift': 'swift', 'bash': 'sh', 'makefile': 'mk',
    'cmake': 'cmake', 'xml': 'xml', 'ini': 'ini', 'toml': 'toml',
}


def language(name):
    name = name.lower()
    return ALIASES.get(name, name)


def blocks(text):
    """Yield (language, line number, code) for each code block in text."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = DIRECTIVE.match(lines[i])
        if not m:
            i += 1
            continue
        start, outer, lang = i + 1, len(m.group(1)), language(m.group(2))
        i += 1
        # Options (":caption: ...") come right after the directive.
        while i < len(lines) and re.match(r'^\s+:\S.*:', lines[i]):
            i += 1
        body = []
        indent = None
        while i < len(lines):
            line = lines[i]
            if line.strip():
                width = len(line) - len(line.lstrip())
                if width <= outer:
                    break
                if indent is None:
                    indent = width
                if width < indent:
                    break
            body.append(line)
            i += 1
        code = '\n'.join(l[indent:] if l.strip() else '' for l in body).strip('\n')
        if code:
            yield lang, start, code + '\n'


def extract(page_path, outdir, lang=None):
    """Write the blocks of page_path to outdir; return [(path, language, line)]."""
    with open(page_path, encoding='utf-8') as f:
        text = f.read()
    base = os.path.splitext(os.path.basename(page_path))[0]
    os.makedirs(outdir, exist_ok=True)
    written = []
    for lang_, line, code in blocks(text):
        if lang and lang_ != language(lang):
            continue
        n = len(written) + 1
        path = os.path.join(outdir, f'{base}-{n}.{EXTENSIONS.get(lang_, "txt")}')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(code)
        written.append((path, lang_ or '(none)', line))
    return written
