#!/usr/bin/env python3
"""Build, check and maintain the PJSIP docs. Works on Linux, macOS and Windows.

    python tools/docs.py setup            create .venv and install the pinned packages
    python tools/docs.py build [--full]   build docs/build/html (--full: with the API reference)
    python tools/docs.py serve            serve docs/build/html on http://localhost:8000
    python tools/docs.py check            full nitpicky build and every check
    python tools/docs.py citations        check that cited pull requests give their release
    python tools/docs.py move OLD NEW ... move or rename pages, rewrite references, add redirects
    python tools/docs.py sync-status      where the docs stand against pjproject
    python tools/docs.py sync-list        the pjproject changes to triage next (read only)
    python tools/docs.py sync-apply       move the pin and record a sync step
    python tools/docs.py extract PAGE DIR write a page's code blocks to files, to test them

Run it with Python 3.13 or newer (3.12 works, but builds are slower): after
"setup", the other commands run inside .venv by themselves. "setup" also puts
Doxygen in .venv, the version Read the Docs uses. Pages are named as Sphinx
docnames: the path below docs/source without ".rst", e.g. guides/sip/dtmf.
"""

import argparse
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, 'docs')
SRC = os.path.join(DOCS, 'source')
BUILD = os.path.join(DOCS, 'build')
VENV = os.path.join(REPO, '.venv')
VENV_PY = (os.path.join(VENV, 'Scripts', 'python.exe') if os.name == 'nt'
           else os.path.join(VENV, 'bin', 'python'))
MIN_PYTHON = (3, 12)
RECOMMENDED_PYTHON = (3, 13)

# Doxygen as Read the Docs has it (Ubuntu 24.04), since other versions resolve
# different API references. "setup" puts the official build in .venv/doxygen;
# per platform: the file, its SHA-256, and the directory of the binary in it.
DOXYGEN_VERSION = '1.9.8'
DOXYGEN_URL = ('https://github.com/doxygen/doxygen/releases/download/'
               'Release_1_9_8/')
DOXYGEN_DIR = os.path.join(VENV, 'doxygen')
DOXYGEN_BUILDS = {
    'windows': ('doxygen-1.9.8.windows.x64.bin.zip',
                '03f98f585acee18df0575262feffccc8a93a5aeacd4ee8c21872aeef12532244',
                '.'),
    'linux': ('doxygen-1.9.8.linux.bin.tar.gz',
              'dda773bdc62384b7d796fe8b6c5029daad72483e4c8ad4abf6ee9fb98b649388',
              'doxygen-1.9.8/bin'),
    'macos': ('Doxygen-1.9.8.dmg',
              '028d120e4baea55005c7ec1086bbbd56802730bcf80f99d730b56cbb5816f197',
              'Doxygen.app/Contents/Resources'),
}


def in_venv():
    return os.path.realpath(sys.prefix) == os.path.realpath(VENV)


def run(cmd, **kwargs):
    shown = ['python' if c == sys.executable else c for c in cmd]
    print('$ ' + ' '.join(shown), flush=True)
    return subprocess.run(cmd, **kwargs).returncode


def sphinx(html, doctrees, *opts, full=False, warnings=None, parallel=True):
    """Run Sphinx from docs/, writing the HTML to html.

    Parallel jobs speed up reading many pages, but each job's results are then
    merged into the build state, which walks every C++ symbol of the API
    reference. When only a few pages changed, that merge takes far longer than
    the reading, so incremental builds run as a single job.
    """
    cmd = [sys.executable, '-m', 'sphinx', '-j', 'auto' if parallel else '1',
           '-b', 'html', '-d', doctrees]
    if full:
        cmd += ['-D', 'pj_full_build=1']
    if warnings:
        cmd += ['-w', warnings]
    cmd += list(opts) + ['source', html]
    return run(cmd, cwd=DOCS)


def clear_dir(path):
    """Empty a directory but keep it, so that a server serving it keeps working."""
    if not os.path.isdir(path):
        return
    for name in os.listdir(path):
        p = os.path.join(path, name)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)


# -- Doxygen ------------------------------------------------------------------

def doxygen_build():
    """The official Doxygen build for this machine, or None."""
    machine = platform.machine().lower()
    if sys.platform == 'win32' and machine in ('amd64', 'x86_64', 'arm64'):
        return DOXYGEN_BUILDS['windows']        # x64; runs emulated on Arm
    if sys.platform.startswith('linux') and machine in ('x86_64', 'amd64'):
        return DOXYGEN_BUILDS['linux']
    if sys.platform == 'darwin':
        return DOXYGEN_BUILDS['macos']
    return None


def venv_doxygen_dir():
    """The directory of the Doxygen in .venv, if setup has put it there."""
    build = doxygen_build()
    if not build:
        return None
    d = os.path.normpath(os.path.join(DOXYGEN_DIR, build[2]))
    exe = 'doxygen.exe' if os.name == 'nt' else 'doxygen'
    return d if os.path.isfile(os.path.join(d, exe)) else None


def doxygen_version(path=None):
    """The version of the Doxygen found on path (default: PATH), or None."""
    exe = shutil.which('doxygen', path=path)
    if not exe:
        return None
    try:
        out = subprocess.run([exe, '--version'], capture_output=True, text=True,
                             timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    return out.split()[0] if out.split() else None


def download(url, path):
    print(f'downloading {url}', flush=True)
    try:
        with urllib.request.urlopen(url, timeout=60) as r, open(path, 'wb') as f:
            shutil.copyfileobj(r, f)
    except OSError as e:
        # Python from python.org on macOS may lack CA certificates; curl has them.
        if not shutil.which('curl'):
            raise
        print(f'({e}; trying curl)')
        if run(['curl', '-fsSL', '-o', path, url]):
            raise OSError(f'cannot download {url}')


def install_doxygen():
    """Put the official Doxygen build in .venv/doxygen. Returns 0 on success."""
    build = doxygen_build()
    if not build:
        print(f'No official Doxygen build for this machine: install Doxygen '
              f'{DOXYGEN_VERSION} yourself for full builds and "check".')
        return 0
    d = venv_doxygen_dir()
    if d and doxygen_version(d) == DOXYGEN_VERSION:
        print(f'Doxygen {DOXYGEN_VERSION} already in .venv.')
        return 0
    name, sha256, _ = build
    shutil.rmtree(DOXYGEN_DIR, ignore_errors=True)
    with tempfile.TemporaryDirectory(dir=VENV) as tmp:
        archive = os.path.join(tmp, name)
        try:
            download(DOXYGEN_URL + name, archive)
        except OSError as e:
            print(f'Cannot download Doxygen: {e}')
            return 1
        with open(archive, 'rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        if digest != sha256:
            print(f'Doxygen download has the wrong SHA-256: {digest}, '
                  f'expected {sha256}')
            return 1
        if name.endswith('.zip'):
            with zipfile.ZipFile(archive) as z:
                z.extractall(DOXYGEN_DIR)
        elif name.endswith('.tar.gz'):
            with tarfile.open(archive) as t:
                t.extractall(DOXYGEN_DIR, filter='data')
        else:
            mount = os.path.join(tmp, 'mnt')
            # "Y" accepts a licence agreement, if the image shows one.
            rc = run(['hdiutil', 'attach', '-nobrowse', '-readonly',
                      '-mountpoint', mount, archive], input=b'Y\n',
                     stdout=subprocess.DEVNULL)
            if rc:
                return rc
            try:
                shutil.copytree(os.path.join(mount, 'Doxygen.app'),
                                os.path.join(DOXYGEN_DIR, 'Doxygen.app'),
                                symlinks=True)
            finally:
                run(['hdiutil', 'detach', '-quiet', mount])
    if not venv_doxygen_dir():
        print('Doxygen was unpacked, but its binary is not where expected.')
        return 1
    print(f'Doxygen {DOXYGEN_VERSION} installed in .venv.')
    return 0


def check_doxygen():
    """Warn when a full build would use another Doxygen than Read the Docs."""
    version = doxygen_version()
    if not version:
        print('Doxygen not found: run "python tools/docs.py setup".')
    elif version != DOXYGEN_VERSION:
        print(f'Warning: Doxygen {version} is used; Read the Docs and "check" '
              f'expect {DOXYGEN_VERSION}, and other versions resolve different '
              f'API references. Run "python tools/docs.py setup".')


def placeholder_pages():
    """(page, status) of the pages marked ".. PLACEHOLDER: <status>"."""
    found = []
    for d, dirs, files in os.walk(SRC):
        dirs[:] = [x for x in dirs if x not in ('pjproject', 'generated', '_static')]
        for fn in sorted(files):
            if not fn.endswith('.rst'):
                continue
            path = os.path.join(d, fn)
            with open(path, encoding='utf-8') as f:
                for line in f:
                    if line.startswith('.. PLACEHOLDER:'):
                        page = os.path.relpath(path, SRC).replace(os.sep, '/')[:-4]
                        found.append((page, line.split(':', 1)[1].strip()))
                        break
    return sorted(found)


# -- commands -----------------------------------------------------------------

def git_output(*args, cwd=REPO):
    """The output of a git command, or None if it fails."""
    p = subprocess.run(['git', *args], cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL, encoding='utf-8')
    return p.stdout.strip() if p.returncode == 0 else None


def update_submodule():
    """Check out the pjproject submodule at its pin.

    A pull that moves the pin leaves the submodule at the old one. Move it,
    unless that would leave work behind: modified files, or commits that are on
    no remote branch. Then clear what was generated from the old commit, which
    makes the next build fail.
    """
    sub = os.path.join(SRC, 'pjproject')
    update = ['git', 'submodule', 'update', '--init', 'docs/source/pjproject']
    if not os.path.isfile(os.path.join(sub, 'version.mak')):
        return run(update, cwd=REPO)

    # The pin in the index, so that a staged move of the pin is respected.
    pin = git_output('rev-parse', ':docs/source/pjproject')
    head = git_output('rev-parse', 'HEAD', cwd=sub)
    if not pin or not head:
        print('Cannot read the pjproject pin; the submodule is left as it is.')
        return 1
    if head == pin:
        return 0

    reason = None
    if git_output('status', '--porcelain', '--untracked-files=no', cwd=sub) != '':
        reason = 'it has modified files'
    elif not git_output('branch', '-r', '--contains', head, cwd=sub):
        reason = 'its commit is on no remote branch'
    if reason:
        print(f'Warning: the pjproject submodule is at {head[:9]}, not at the '
              f'pin {pin[:9]}, and was not moved: {reason}. Save that '
              f'work, then run: git submodule update docs/source/pjproject')
        return 0

    rc = run(update, cwd=REPO)
    if rc:
        return rc
    shutil.rmtree(os.path.join(SRC, 'api', 'generated'), ignore_errors=True)
    shutil.rmtree(os.path.join(BUILD, 'doctrees'), ignore_errors=True)
    print(f'pjproject moved from {head[:9]} to the pin {pin[:9]}; the API pages '
          f'generated from the old one were removed. Run build --full.')
    return 0


def cmd_setup(args):
    if sys.version_info < MIN_PYTHON:
        sys.exit(f'Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is needed; '
                 f'this is {sys.version.split()[0]}')
    if sys.version_info < RECOMMENDED_PYTHON:
        print(f'Note: Python {sys.version.split()[0]} works, but builds are '
              f'faster with {RECOMMENDED_PYTHON[0]}.{RECOMMENDED_PYTHON[1]} or '
              f'newer. To switch, delete .venv and run setup with the newer '
              f'Python.')
    rc = update_submodule()
    if rc:
        return rc
    if not os.path.exists(VENV_PY):
        rc = run([sys.executable, '-m', 'venv', VENV])
        if rc:
            return rc
    rc = run([VENV_PY, '-m', 'pip', 'install', '-q', '--upgrade', 'pip'])
    rc = rc or run([VENV_PY, '-m', 'pip', 'install', '-q', '-r',
                    os.path.join(REPO, 'requirements.txt')])
    if rc:
        return rc
    print('Python packages installed in .venv.')
    rc = install_doxygen()
    d = venv_doxygen_dir()
    if d:
        os.environ['PATH'] = d + os.pathsep + os.environ.get('PATH', '')
    check_doxygen()
    return rc


def cmd_build(args):
    if args.clean:
        clear_dir(os.path.join(BUILD, 'html'))
        shutil.rmtree(os.path.join(BUILD, 'doctrees'), ignore_errors=True)
    if args.full:
        check_doxygen()
    doctrees = os.path.join(BUILD, 'doctrees')
    fresh = args.clean or args.full or not os.path.exists(
        os.path.join(doctrees, 'environment.pickle'))
    rc = sphinx(os.path.join(BUILD, 'html'), doctrees, full=args.full,
                parallel=fresh)
    if rc == 0:
        print('Built docs/build/html. View it with: python tools/docs.py serve')
    return rc


def cmd_serve(args):
    html = os.path.join(BUILD, 'html')
    print(f'Serving {html} on http://localhost:{args.port} (Ctrl-C stops)')
    return run([sys.executable, '-m', 'http.server', '-d', html, str(args.port)])


def cmd_check(args):
    import check_citations
    import check_site
    import check_upstream_docs
    import check_warnings
    import sync_pjproject

    out = os.path.join(BUILD, 'check')
    warnings = os.path.join(out, 'warnings.log')
    os.makedirs(out, exist_ok=True)
    results = {}

    html = os.path.join(out, 'html')
    if not args.no_api:
        check_doxygen()
    rc = sphinx(html, os.path.join(out, 'doctrees'), '-E', '-n',
                full=not args.no_api, warnings=warnings)
    results['build'] = rc == 0
    if rc == 0:
        print('\n== Warnings in authored pages')
        results['warnings'] = check_warnings.check(
            warnings, update=args.update_known_refs) == 0

        print('\n== Published URLs and internal links')
        ref = check_site.published_ref(REPO)
        print(f'published pages from {ref}')
        results['site'] = check_site.check(
            html, check_site.published_pages(REPO, ref)) == 0

    print('\n== Pages converted from pjproject files')
    results['upstream'] = check_upstream_docs.main() == 0

    print('\n== pjproject changes triaged (sync/pjproject.toml)')
    results['triage'] = sync_pjproject.check() == 0

    if not args.no_citations:
        print('\n== Release citations (writing guide, "Writing")')
        results['citations'] = check_citations.check() == 0

    placeholders = placeholder_pages()
    print(f'\n== Placeholder pages ({len(placeholders)}; listed, not a failure)')
    for page, status in placeholders:
        print(f'  {status:<16} {page}')

    print('\n== Summary')
    for name, ok in results.items():
        print(f'  {name:<10} {"ok" if ok else "FAILED"}')
    if placeholders:
        print(f'  ({len(placeholders)} placeholder pages to write)')
    return 0 if all(results.values()) else 1


def cmd_citations(args):
    import check_citations
    return 0 if check_citations.check() == 0 else 1


def cmd_move(args):
    import check_site
    import move_pages

    pairs = list(args.pages)
    if args.file:
        with open(args.file, encoding='utf-8') as f:
            for line in f:
                line = line.split('#', 1)[0].strip()
                if line:
                    pairs += line.split()
    if not pairs or len(pairs) % 2:
        sys.exit('give OLD NEW pairs of page names, or --file')
    moves = {}
    for old, new in zip(pairs[::2], pairs[1::2]):
        moves[old.removesuffix('.rst').strip('/')] = new.removesuffix('.rst').strip('/')

    try:
        mover = move_pages.Mover(SRC, moves)
    except ValueError as e:
        sys.exit(str(e))
    mover.run(dry_run=args.dry_run)
    for old, new in moves.items():
        print(f'{"would move" if args.dry_run else "moved"} {old} -> {new}')
    for old, new in mover.asset_moves.items():
        print(f'{"would move" if args.dry_run else "moved"} {old} -> {new}')
    if args.dry_run:
        return 0

    ref = check_site.published_ref(REPO)
    published = check_site.published_pages(REPO, ref)
    added = move_pages.update_redirects(os.path.join(SRC, 'redirects.txt'), moves,
                                        lambda page: page in published)
    print(f'redirects.txt: {added} redirect(s) added for pages published on {ref}')
    renamed = move_pages.update_known_refs(
        os.path.join(REPO, 'tools', 'known_broken_refs.txt'), moves)
    if renamed:
        print(f'known_broken_refs.txt: {renamed} entr(ies) renamed to the new pages')
    print('Next: update the menu titles if needed, then run: python tools/docs.py check')
    return 0


def cmd_sync_status(args):
    import check_upstream_docs
    import sync_pjproject
    rc = check_upstream_docs.main(fail_on_changes=args.fail_on_changes)
    sync_pjproject.status()
    return rc


def cmd_sync_list(args):
    import sync_pjproject
    return sync_pjproject.list_changes(until=args.until, to=args.to,
                                       fetch=not args.no_fetch)


def cmd_sync_apply(args):
    import sync_pjproject
    return sync_pjproject.apply(until=args.until, to=args.to, dry_run=args.dry_run,
                                fetch=not args.no_fetch)


def cmd_sync_behind(args):
    import sync_pjproject
    return sync_pjproject.behind(max_changes=args.max_changes, max_days=args.max_days,
                                 report=args.report, fetch=not args.no_fetch)


def cmd_extract(args):
    import extract_code

    page = args.page.removesuffix('.rst').strip('/')
    path = os.path.join(SRC, page + '.rst')
    if not os.path.exists(path):
        sys.exit(f'no page {page}: give its name below docs/source, without .rst')
    written = extract_code.extract(path, args.outdir, args.lang)
    for out, lang, line in written:
        print(f'{out}  ({lang}, line {line})')
    if not written:
        print('no code blocks' + (f' in {args.lang}' if args.lang else ''))
    else:
        print('Build C and C++ files with tools/examples.mk; see the comment at its top.')
    return 0


def main():
    ap = argparse.ArgumentParser(
        description=__doc__.split('\n\n')[0],
        epilog='Run "python tools/docs.py <command> -h" for the options of a command.')
    sub = ap.add_subparsers(dest='command', required=True)

    sub.add_parser('setup', help='create .venv and install the pinned packages')

    p = sub.add_parser('build', help='build docs/build/html')
    p.add_argument('--full', action='store_true',
                   help='also generate the API reference (needs Doxygen)')
    p.add_argument('--clean', action='store_true', help='build from scratch')

    p = sub.add_parser('serve', help='serve docs/build/html')
    p.add_argument('--port', type=int, default=8000)

    p = sub.add_parser('check', help='full nitpicky build and every check')
    p.add_argument('--no-api', action='store_true',
                   help='reuse the generated API pages instead of running Doxygen')
    p.add_argument('--update-known-refs', action='store_true',
                   help='rewrite tools/known_broken_refs.txt from this build')
    p.add_argument('--no-citations', action='store_true',
                   help='skip the release citations check (CI runs it as its own job)')

    text = ('check that every cited pull request gives its release, and that every '
            'unreleased change cites its pull request; needs no .venv')
    sub.add_parser('citations', help=text, description=text)

    p = sub.add_parser('move', help='move or rename pages')
    p.add_argument('pages', nargs='*', metavar='OLD NEW',
                   help='pairs of page names, e.g. guides/sip/dtmf guides/sip/sip-dtmf')
    p.add_argument('--file', help='file with one "OLD NEW" pair per line')
    p.add_argument('--dry-run', action='store_true', help='show what would change')

    p = sub.add_parser('sync-status',
                       help='changes in the pjproject files the docs convert, '
                            'and where the triage of pjproject changes stands')
    p.add_argument('--fail-on-changes', action='store_true',
                   help='fail if a converted file changed since its last sync')

    for name, text in (('sync-list', 'list the pjproject changes to triage next; '
                                     'changes nothing'),
                       ('sync-apply', 'move the pin to the end of a sync step, set '
                                      '"triaged" and add a row per change to '
                                      'sync/pjproject-done.md')):
        p = sub.add_parser(name, help=text, description=text)
        g = p.add_mutually_exclusive_group()
        g.add_argument('--until', metavar='YYYY-MM-DD',
                       help='up to the last change merged on master on this day')
        g.add_argument('--to', metavar='REF',
                       help='up to this master commit or release tag '
                            '(default: the tip of master)')
        p.add_argument('--no-fetch', action='store_true',
                       help='do not fetch pjproject first')
        if name == 'sync-apply':
            p.add_argument('--dry-run', action='store_true',
                           help='show what would change, and change nothing')

    text = 'how far the docs are behind pjproject master; changes nothing'
    p = sub.add_parser('sync-behind', help=text, description=text)
    p.add_argument('--max-changes', type=int, default=60,
                   help='the limit on untriaged changes (default: 60)')
    p.add_argument('--max-days', type=int, default=30,
                   help='the limit on the age of the oldest one, in days (default: 30)')
    p.add_argument('--report', metavar='FILE', help='write the changes as Markdown')
    p.add_argument('--no-fetch', action='store_true',
                   help='do not fetch pjproject first')

    p = sub.add_parser('extract', help="write a page's code blocks to files")
    p.add_argument('page', help='page name, e.g. pjsua2/using/presence')
    p.add_argument('outdir', help='directory for the files')
    p.add_argument('--lang', help='only blocks in this language, e.g. cpp')

    args = ap.parse_args()

    # Run inside .venv, in UTF-8 mode: on Windows, Python otherwise reads the output
    # of git and gh in the ANSI code page, which garbles UTF-8 text or fails on it.
    # "citations" needs only the standard library, so CI runs it without "setup".
    if (args.command not in ('setup', 'citations')
            and not (in_venv() and sys.flags.utf8_mode)):
        if not os.path.exists(VENV_PY):
            sys.exit('No .venv yet: run "python tools/docs.py setup" first.')
        env = dict(os.environ, PYTHONUTF8='1')
        sys.exit(subprocess.run([VENV_PY] + sys.argv, env=env).returncode)

    # The Doxygen in .venv comes first, for conf.py's full build.
    d = venv_doxygen_dir()
    if d:
        os.environ['PATH'] = d + os.pathsep + os.environ.get('PATH', '')

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    return {'setup': cmd_setup, 'build': cmd_build, 'serve': cmd_serve,
            'check': cmd_check, 'citations': cmd_citations, 'move': cmd_move,
            'sync-status': cmd_sync_status, 'sync-list': cmd_sync_list,
            'sync-apply': cmd_sync_apply, 'sync-behind': cmd_sync_behind,
            'extract': cmd_extract}[args.command](args)


if __name__ == '__main__':
    sys.exit(main())
