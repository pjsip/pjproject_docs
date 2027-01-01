"""Move or rename doc pages and rewrite every reference to them.

Used by "python tools/docs.py move". Pages are named as Sphinx docnames: the
path below docs/source, without ".rst", with "/" separators.

For each move, the page is moved with "git mv", together with the images it
references from its own directory. In every page, references are rewritten when
the referring page or the referred page moves:

- :doc: and :any: roles that name a page, and toctree entries
- the paths of include, image and figure directives, and of raw :file:
- relative URLs in hyperlinks (`text <../../_static/x.pdf>`__)

Glob toctree entries are not rewritten; they are reported for a manual check.
"""

import fnmatch
import os
import posixpath as pp
import re
import subprocess

SKIP_DIRS = ('pjproject', 'generated', '_static')

ROLE_RE = re.compile(r':(doc|any):`([^`]+)`')
TITLE_TARGET_RE = re.compile(r'^(.*?)(\s*)<([^<>]+)>$', re.S)
PATH_DIRECTIVE_RE = re.compile(
    r'^(?P<pre>\s*\.\.\s+(?:include|image|figure)::\s+)(?P<path>\S+)\s*$')
RAW_FILE_RE = re.compile(r'^(?P<pre>\s*:file:\s+)(?P<path>\S+)\s*$')
REL_URL_RE = re.compile(r'<(?P<url>\.\./[^<>\s]+)>')
TOCTREE_RE = re.compile(r'^(\s*)\.\.\s+toctree::')
GLOB_RE = re.compile(r'[*?\[]')


def find_docs(src):
    docs = set()
    for d, dirs, files in os.walk(src):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for fn in files:
            if fn.endswith('.rst'):
                rel = os.path.relpath(os.path.join(d, fn), src)
                docs.add(rel.replace(os.sep, '/')[:-4])
    return docs


def read_text(path):
    with open(path, 'rb') as f:
        raw = f.read().decode('utf-8')
    eol = '\r\n' if '\r\n' in raw else '\n'
    return raw.replace('\r\n', '\n'), eol


def write_text(path, text, eol):
    with open(path, 'wb') as f:
        f.write(text.replace('\n', eol).encode('utf-8'))


class Mover:
    def __init__(self, src, moves, log=print):
        self.src = os.path.abspath(src)
        self.moves = dict(moves)
        self.log = log
        self.docs = find_docs(self.src)
        self.asset_moves = {}

        missing = [o for o in self.moves if o not in self.docs]
        if missing:
            raise ValueError(f'no such page: {", ".join(missing)}')
        clash = [n for n in self.moves.values()
                 if n in self.docs and n not in self.moves]
        if clash:
            raise ValueError(f'page already exists: {", ".join(clash)}')

    def new_of(self, doc):
        return self.moves.get(doc, doc)

    def path(self, name):
        return os.path.join(self.src, *name.split('/'))

    @staticmethod
    def resolve(cur_doc, target):
        t = target[:-4] if target.endswith('.rst') else target
        if t.startswith('/'):
            return pp.normpath(t[1:])
        return pp.normpath(pp.join(pp.dirname(cur_doc), t))

    def rewrite_doc_target(self, cur_doc, target, relative_ok=False):
        """The rewritten target, or None if unchanged or not a page."""
        prefix = ''
        if target[:1] in '~!':
            prefix, target = target[0], target[1:]
        doc = self.resolve(cur_doc, target)
        if doc not in self.docs:
            return None
        if cur_doc not in self.moves and doc not in self.moves:
            return None
        new_doc = self.new_of(doc)
        if relative_ok and pp.dirname(new_doc) == pp.dirname(self.new_of(cur_doc)):
            return prefix + pp.basename(new_doc)
        return prefix + '/' + new_doc

    def rewrite_role(self, cur_doc, m):
        role, content = m.group(1), m.group(2)
        tm = TITLE_TARGET_RE.match(content)
        if tm:
            title, sep, target = tm.group(1), tm.group(2), tm.group(3)
            nt = self.rewrite_doc_target(cur_doc, target)
            return m.group(0) if nt is None else f':{role}:`{title}{sep}<{nt}>`'
        nt = self.rewrite_doc_target(cur_doc, content)
        return m.group(0) if nt is None else f':{role}:`{nt}`'

    def rewrite_path(self, cur_doc, path, line):
        phys = pp.normpath(path[1:] if path.startswith('/')
                           else pp.join(pp.dirname(cur_doc), path))
        if cur_doc not in self.moves:
            return '/' + self.asset_moves[phys] if phys in self.asset_moves else None
        is_image = re.search(r'\.\.\s+(image|figure)::', line)
        if is_image and not path.startswith(('/', '..')):
            # an image beside the page (or below it) moves with the page
            new_phys = pp.normpath(pp.join(pp.dirname(self.new_of(cur_doc)), path))
            if new_phys != phys:
                self.asset_moves[phys] = new_phys
            return None
        return None if path.startswith('/') else '/' + phys

    def rewrite_rel_url(self, cur_doc, url):
        if cur_doc not in self.moves:
            return None
        path, _, frag = url.partition('#')
        target = pp.normpath(pp.join(pp.dirname(cur_doc), path))
        if target.endswith('.html') and target[:-5] in self.moves:
            target = self.moves[target[:-5]] + '.html'
        rel = pp.relpath(target, pp.dirname(self.new_of(cur_doc)) or '.')
        return rel + ('#' + frag if frag else '')

    def process(self, doc, dry_run):
        text, eol = read_text(self.path(doc) + '.rst')
        out = []
        in_toc = None
        for line in text.split('\n'):
            if in_toc is not None:
                stripped = line.strip()
                indent = len(line) - len(line.lstrip())
                if stripped and indent <= in_toc:
                    in_toc = None
                elif stripped and not stripped.startswith(':'):
                    tm = TITLE_TARGET_RE.match(stripped)
                    title, target = (tm.group(1), tm.group(3)) if tm else (None, stripped)
                    if GLOB_RE.search(target):
                        pattern = self.resolve(doc, target)
                        hits = [o for o in self.moves if fnmatch.fnmatchcase(o, pattern)]
                        if doc in self.moves or hits:
                            self.log(f'note: glob toctree entry "{target}" in {doc} '
                                     'matches a moved page; check it by hand')
                    else:
                        nt = self.rewrite_doc_target(doc, target, relative_ok=True)
                        if nt:
                            line = line[:indent] + (f'{title} <{nt}>' if title else nt)
            if in_toc is None and TOCTREE_RE.match(line):
                in_toc = len(TOCTREE_RE.match(line).group(1))
            for rx in (PATH_DIRECTIVE_RE, RAW_FILE_RE):
                m = rx.match(line)
                if m:
                    np_ = self.rewrite_path(doc, m.group('path'), line)
                    if np_:
                        line = m.group('pre') + np_
            line = REL_URL_RE.sub(
                lambda m: '<' + (self.rewrite_rel_url(doc, m.group('url'))
                                 or m.group('url')) + '>', line)
            out.append(line)
        new_text = ROLE_RE.sub(lambda m: self.rewrite_role(doc, m), '\n'.join(out))
        if new_text != text:
            if not dry_run:
                write_text(self.path(doc) + '.rst', new_text, eol)
            return True
        return False

    def run(self, dry_run=False):
        # Moved pages first: they record the images that move with them, which
        # the pages that stay may reference too.
        for doc in sorted(self.moves):
            self.process(doc, dry_run)
        n = sum(self.process(doc, dry_run)
                for doc in sorted(self.docs) if doc not in self.moves)
        self.log(f'references rewritten in {n} other page(s)')
        if dry_run:
            return
        for old, new in list(self.moves.items()) + list(self.asset_moves.items()):
            is_page = old in self.moves
            a = old + '.rst' if is_page else old
            b = new + '.rst' if is_page else new
            if not os.path.exists(self.path(a)):
                continue
            os.makedirs(os.path.dirname(self.path(b)), exist_ok=True)
            subprocess.run(['git', 'mv', a, b], cwd=self.src, check=True)
        # directories left empty by the moves
        for old in list(self.moves) + list(self.asset_moves):
            d = os.path.dirname(self.path(old))
            while d != self.src and os.path.isdir(d) and not os.listdir(d):
                os.rmdir(d)
                d = os.path.dirname(d)


def update_redirects(redirects_file, moves, is_published):
    """Point existing redirects at the new names, and add one for each moved
    page that is published. Returns the number of lines added."""
    text, eol = read_text(redirects_file)
    lines = text.rstrip('\n').split('\n')
    for i, line in enumerate(lines):
        parts = line.split()
        if len(parts) == 2 and not line.startswith('#'):
            page, sep, anchor = parts[1].partition('#')
            if page in moves:
                lines[i] = f'{parts[0]:<50} {moves[page]}{sep}{anchor}'
    added = [f'{old:<50} {new}' for old, new in moves.items() if is_published(old)]
    write_text(redirects_file, '\n'.join(lines + added) + '\n', eol)
    return len(added)


def update_known_refs(known_file, moves):
    """Rename moved pages in tools/known_broken_refs.txt, whose entries start
    with the page path ("guides/sip/dtmf.rst: ..."). Returns the number renamed."""
    if not os.path.exists(known_file):
        return 0
    text, eol = read_text(known_file)
    renamed = 0
    out = []
    for line in text.split('\n'):
        page, sep, rest = line.partition('.rst: ')
        if sep and page in moves:
            line = f'{moves[page]}.rst: {rest}'
            renamed += 1
        out.append(line)
    write_text(known_file, '\n'.join(out), eol)
    return renamed
