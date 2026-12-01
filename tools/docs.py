#!/usr/bin/env python3
"""Build, check and maintain the PJSIP docs. Works on Linux, macOS and Windows.

    python tools/docs.py setup            create .venv and install the pinned packages
    python tools/docs.py build [--full]   build docs/build/html (--full: with the API reference)
    python tools/docs.py serve            serve docs/build/html on http://localhost:8000
    python tools/docs.py check            full nitpicky build and every check
    python tools/docs.py move OLD NEW ... move or rename pages, rewrite references, add redirects
    python tools/docs.py sync-status      what changed in pjproject files the docs convert

Run it with any Python 3.12 or newer: after "setup", the other commands run
inside .venv by themselves. Pages are named as Sphinx docnames: the path below
docs/source without ".rst", e.g. guides/sip/dtmf.
"""

import argparse
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, 'docs')
SRC = os.path.join(DOCS, 'source')
BUILD = os.path.join(DOCS, 'build')
VENV = os.path.join(REPO, '.venv')
VENV_PY = (os.path.join(VENV, 'Scripts', 'python.exe') if os.name == 'nt'
           else os.path.join(VENV, 'bin', 'python'))
MIN_PYTHON = (3, 12)


def in_venv():
    return os.path.realpath(sys.prefix) == os.path.realpath(VENV)


def run(cmd, **kwargs):
    shown = ['python' if c == sys.executable else c for c in cmd]
    print('$ ' + ' '.join(shown), flush=True)
    return subprocess.run(cmd, **kwargs).returncode


def sphinx(html, doctrees, *opts, full=False, warnings=None):
    """Run Sphinx from docs/, writing the HTML to html."""
    cmd = [sys.executable, '-m', 'sphinx', '-j', 'auto', '-b', 'html', '-d', doctrees]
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


# -- commands -----------------------------------------------------------------

def cmd_setup(args):
    if sys.version_info < MIN_PYTHON:
        sys.exit(f'Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is needed; '
                 f'this is {sys.version.split()[0]}')
    if not os.path.isfile(os.path.join(SRC, 'pjproject', 'version.mak')):
        rc = run(['git', 'submodule', 'update', '--init'], cwd=REPO)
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
    if shutil.which('doxygen'):
        print('Doxygen found: full builds work.')
    else:
        print('Doxygen not found: prose builds work; install Doxygen for full '
              'builds and "check" (see README.md).')
    return 0


def cmd_build(args):
    if args.clean:
        clear_dir(os.path.join(BUILD, 'html'))
        shutil.rmtree(os.path.join(BUILD, 'doctrees'), ignore_errors=True)
    rc = sphinx(os.path.join(BUILD, 'html'), os.path.join(BUILD, 'doctrees'),
                full=args.full)
    if rc == 0:
        print('Built docs/build/html. View it with: python tools/docs.py serve')
    return rc


def cmd_serve(args):
    html = os.path.join(BUILD, 'html')
    print(f'Serving {html} on http://localhost:{args.port} (Ctrl-C stops)')
    return run([sys.executable, '-m', 'http.server', '-d', html, str(args.port)])


def cmd_check(args):
    import check_site
    import check_upstream_docs
    import check_warnings

    out = os.path.join(BUILD, 'check')
    warnings = os.path.join(out, 'warnings.log')
    os.makedirs(out, exist_ok=True)
    results = {}

    html = os.path.join(out, 'html')
    rc = sphinx(html, os.path.join(out, 'doctrees'), '-E', '-n',
                full=not args.no_api, warnings=warnings)
    results['build'] = rc == 0
    if rc == 0:
        print('\n== Warnings in hand-written pages')
        results['warnings'] = check_warnings.check(
            warnings, update=args.update_known_refs) == 0

        print('\n== Published URLs and internal links')
        ref = check_site.published_ref(REPO)
        print(f'published pages from {ref}')
        results['site'] = check_site.check(
            html, check_site.published_pages(REPO, ref)) == 0

    print('\n== Pages converted from pjproject files')
    results['upstream'] = check_upstream_docs.main() == 0

    print('\n== Summary')
    for name, ok in results.items():
        print(f'  {name:<10} {"ok" if ok else "FAILED"}')
    return 0 if all(results.values()) else 1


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
    print('Next: update the menu titles if needed, then run: python tools/docs.py check')
    return 0


def cmd_sync_status(args):
    import check_upstream_docs
    return check_upstream_docs.main(fail_on_changes=args.fail_on_changes)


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

    p = sub.add_parser('move', help='move or rename pages')
    p.add_argument('pages', nargs='*', metavar='OLD NEW',
                   help='pairs of page names, e.g. guides/sip/dtmf guides/sip/sip-dtmf')
    p.add_argument('--file', help='file with one "OLD NEW" pair per line')
    p.add_argument('--dry-run', action='store_true', help='show what would change')

    p = sub.add_parser('sync-status',
                       help='changes in the pjproject files the docs convert')
    p.add_argument('--fail-on-changes', action='store_true')

    args = ap.parse_args()

    if args.command != 'setup' and not in_venv():
        if not os.path.exists(VENV_PY):
            sys.exit('No .venv yet: run "python tools/docs.py setup" first.')
        sys.exit(subprocess.run([VENV_PY] + sys.argv).returncode)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    return {'setup': cmd_setup, 'build': cmd_build, 'serve': cmd_serve,
            'check': cmd_check, 'move': cmd_move,
            'sync-status': cmd_sync_status}[args.command](args)


if __name__ == '__main__':
    sys.exit(main())
