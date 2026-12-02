"""Check a built site: published URLs still resolve, internal links resolve.

Used by "python tools/docs.py check". The published pages are those on the
published branch (origin/master, else master): every page there, and every old
URL its redirects.txt already redirects. Each must exist in the new build, as a
page or as a redirect to an existing page. Internal links (href, src) in the
hand-written pages must point to files that exist.
"""

import os
import re
import subprocess
from urllib.parse import urlparse, unquote

REDIRECT_RE = re.compile(r'var target = "([^"]+)"')
LINK_RE = re.compile(r'(?:href|src)="([^"]+)"')
SKIP_DIRS = ('api/generated', '_static', '_sources', '_images', '.doctrees')


def published_ref(repo):
    """The branch the live site is built from."""
    ref = os.environ.get('PJDOCS_PUBLISHED_REF')
    if ref:
        return ref
    for ref in ('origin/master', 'master'):
        if subprocess.run(['git', 'rev-parse', '--verify', '-q', ref], cwd=repo,
                          capture_output=True).returncode == 0:
            return ref
    raise RuntimeError('cannot find the published branch (origin/master or master)')


def published_pages(repo, ref):
    """Page names (docnames) published at ref, redirected URLs included."""
    out = subprocess.run(['git', 'ls-tree', '-r', '--name-only', ref, '--',
                          'docs/source'], cwd=repo, capture_output=True,
                         text=True, check=True).stdout
    prefix = 'docs/source/'
    pages = {p[len(prefix):-4] for p in out.split()
             if p.endswith('.rst') and not p.startswith(prefix + 'pjproject/')}
    r = subprocess.run(['git', 'show', f'{ref}:docs/source/redirects.txt'],
                       cwd=repo, capture_output=True, text=True)
    if r.returncode == 0:
        for line in r.stdout.splitlines():
            parts = line.split()
            if len(parts) == 2 and not line.startswith('#'):
                pages.add(parts[0])
    return pages


def is_published(repo, ref, page):
    return page in published_pages(repo, ref)


def redirect_target(html, page):
    with open(os.path.join(html, page), encoding='utf-8', errors='replace') as f:
        head = f.read(600)
    if not head.startswith('<html><head><noscript>'):
        return None
    m = REDIRECT_RE.search(head)
    return m.group(1) if m else None


def check(html, pages, log=print):
    """Returns the number of problems found."""
    errors = redirects = 0
    for doc in sorted(pages):
        page = doc + '.html'
        if not os.path.exists(os.path.join(html, page)):
            log(f'published page missing: {page} (add a redirect)')
            errors += 1
            continue
        target = redirect_target(html, page)
        if target:
            redirects += 1
            dest = os.path.normpath(os.path.join(os.path.dirname(page),
                                                 target.split('#')[0]))
            if not os.path.exists(os.path.join(html, dest)):
                log(f'broken redirect: {page} -> {target}')
                errors += 1

    links = 0
    for d, dirs, files in os.walk(html):
        rel_d = os.path.relpath(d, html).replace(os.sep, '/')
        if rel_d.startswith(SKIP_DIRS):
            dirs[:] = []
            continue
        for fn in files:
            if not fn.endswith('.html'):
                continue
            page = os.path.normpath(os.path.join(rel_d, fn))
            if redirect_target(html, page):
                continue
            with open(os.path.join(d, fn), encoding='utf-8', errors='replace') as f:
                text = f.read()
            for url in LINK_RE.findall(text):
                u = urlparse(url)
                if u.scheme or u.netloc or url.startswith(('#', 'mailto:')):
                    continue
                path = unquote(u.path)
                if not path:
                    continue
                links += 1
                # Normalized, so that "../" does not push a path past Windows'
                # 260-character limit.
                if not os.path.exists(os.path.normpath(os.path.join(html, rel_d, path))):
                    log(f'broken link in {page}: {url}')
                    errors += 1

    log(f'{len(pages)} published pages ({redirects} through redirects), '
        f'{links} internal links, {errors} problem(s)')
    return errors
