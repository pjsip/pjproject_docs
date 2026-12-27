#!/usr/bin/env python3
"""Keep the docs in step with the changes merged into pjproject master.

The state is in sync/:

- pjproject.toml: "start", where the triage of pjproject changes began;
  "triaged", the master commit up to which every change has been triaged; and
  the open items, changes whose doc work is found but not done yet
- pjproject-done.md: one table row for every change whose triage is finished

A change is a commit on pjproject master: a pull request, squash-merged with
"(#NNNN)" at the end of its subject, or a security fix merged from a private
fork ("Merge commit from fork"), named by its commit hash.

Used by "python tools/docs.py sync-list" (the changes to triage next, read only),
"sync-apply" (move the pin and record a step), "sync-status", "check", and
"sync-behind" (how far the docs are behind master, for the weekly workflow).

Security fixes are matched to pjproject's published security advisories, and only
to published ones: a draft or an advisory under triage is about a fix not yet
disclosed, and must not appear in the docs or in this repository.
"""

import datetime
import json
import os
import re
import subprocess
import sys
import tomllib

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_SRC = os.path.join(REPO, 'docs', 'source')
PJ_DIR = os.path.join(DOCS_SRC, 'pjproject')
STATE = os.path.join(REPO, 'sync', 'pjproject.toml')
DONE = os.path.join(REPO, 'sync', 'pjproject-done.md')
UPSTREAM = os.path.join(REPO, 'sync', 'upstream-docs.toml')
GH_REPO = 'pjsip/pjproject'
MASTER = 'origin/master'
HASH_LEN = 9

PR_RE = re.compile(r'\(#(\d+)\)\s*$')
FORK_SUBJECT = 'Merge commit from fork'
ROW_RE = re.compile(r'^\|\s*(#\d+|[0-9a-f]{7,40})\s*\|')
GHSA_RE = re.compile(r'GHSA-\w{4}-\w{4}-\w{4}')
TO_TRIAGE = 'to triage'

# Files whose change never needs a doc change: tests and CI.
SKIP_RE = re.compile(r'^\.github/|(^|/)([\w.]+-)?tests?/|^tests/|^\.gitignore$'
                     r'|^\.clang|^\.editorconfig$')
# Files whose change often does: public headers, build and configuration
# files, the applications and bindings the docs describe, top-level docs.
LOOK_RE = re.compile(r'/include/|config_site'
                     r'|^(aconfigure|configure|build\.mak|version\.mak|user\.mak'
                     r'|CMakeLists\.txt|Package\.swift|west\.yml)'
                     r'|^cmake/|^zephyr/(?!tests/)|^[^/]+\.md$'
                     r'|^pjsip-apps/src/(pjsua|samples|swig)/')
LOOK_LABELS = {'note:api-break', 'type: enhancement'}

# Identifiers too common in the pages to point at anything.
COMMON_IDS = {'pj_status_t', 'pj_str_t', 'pj_pool_t', 'pj_bool_t', 'pj_size_t',
              'pj_ssize_t', 'pj_uint8_t', 'pj_uint16_t', 'pj_uint32_t',
              'pj_int32_t', 'PJ_DECL', 'PJ_DEF', 'PJ_IDECL', 'PJ_INLINE',
              'PJ_SUCCESS', 'PJ_TRUE', 'PJ_FALSE', 'PJ_BEGIN_DECL',
              'PJ_END_DECL', 'PJ_EINVAL', 'PJ_ENOMEM', 'PJ_UNUSED_ARG',
              'PJ_ASSERT_RETURN', 'PJ_LOG', 'PJ_ARRAY_SIZE', 'PJ_DECL_DATA'}
MAX_PAGES_PER_ID = 15

# What a changed header line declares: a macro, a function or method, a
# member or variable, an enum value, a type.
DECL_RES = [
    re.compile(r'#\s*(?:define|undef)\s+(\w+)'),
    re.compile(r'(?:PJ_I?DECL\([^)]*\)\s*|[\w:<>,]+[\s*&]+(?:[\w:<>,]+[\s*&]+)*)'
               r'\**(\w+)\s*\('),
    re.compile(r'(?:const\s+)?[\w:<>,]+[\s*&]+(?:[\w:<>,]+[\s*&]+)*\**(\w+)\s*'
               r'(?:\[[^\]]*\])?\s*(?:=[^;]*)?;'),
    re.compile(r'([A-Z][A-Z0-9_]{3,})\s*(?:=|,|$)'),
    re.compile(r'(?:typedef\s+)?(?:struct|enum|class|union)\s+(\w+)'),
    re.compile(r'}\s*(\w+)\s*;'),
]


def git(*args, cwd=PJ_DIR):
    return subprocess.run(['git', '-C', cwd, *args], capture_output=True,
                          text=True, check=True).stdout


def git_ok(*args):
    return subprocess.run(['git', '-C', PJ_DIR, *args], capture_output=True,
                          text=True).returncode == 0


# --- state ---------------------------------------------------------------

def load_state():
    with open(STATE, 'rb') as f:
        state = tomllib.load(f)
    state.setdefault('open', [])
    return state


def split_row(line):
    """The cells of a Markdown table row; "\\|" is a "|" inside a cell."""
    cells = re.split(r'(?<!\\)\|', line.strip())
    return [c.strip() for c in cells[1:-1]]


def load_done():
    """{id: line number} of the rows in pjproject-done.md, the ids that appear
    more than once, and the ids whose verdict is still "to triage"."""
    rows, dups, untriaged = {}, [], []
    with open(DONE, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            m = ROW_RE.match(line)
            if m:
                cid = norm_id(m.group(1))
                if cid in rows:
                    dups.append(cid)
                rows[cid] = n
                cells = split_row(line)
                if len(cells) < 3 or cells[2] in ('', TO_TRIAGE):
                    untriaged.append(cid)
    return rows, dups, untriaged


def norm_id(cid):
    cid = str(cid).strip()
    return cid if cid.startswith('#') else cid[:HASH_LEN].lower()


# --- changes on master ---------------------------------------------------

class Change:
    def __init__(self, sha, date, subject, body):
        self.sha = sha
        self.date = date
        m = PR_RE.search(subject)
        self.pr = int(m.group(1)) if m else None
        self.id = f'#{self.pr}' if self.pr else sha[:HASH_LEN]
        self.fork = subject == FORK_SUBJECT
        if self.fork:
            self.title = f'{summary(body)} (security fix, merged from a fork)'
        else:
            self.title = PR_RE.sub('', subject).strip()
        self.labels = []
        self.files = []
        self.advisory = None


def summary(body, width=100):
    """The first paragraph of a commit message body, or its first bullet,
    shortened to about width characters."""
    para = []
    for line in body.strip().split('\n'):
        line = line.strip()
        if not line or (para and line.startswith('* ')):
            break
        para.append(line.removeprefix('* '))
    text = ' '.join(para)
    if len(text) > width:
        text = text[:width].rsplit(' ', 1)[0] + ' ...'
    return text


def changes(base, end):
    """The changes on master after base, up to end, oldest first."""
    out = git('log', '--first-parent', '--reverse', '--format=%H%x1f%cs%x1f%s%x1f%b%x1e',
              f'{base}..{end}')
    result = []
    for rec in out.split('\x1e'):
        rec = rec.strip('\n')
        if not rec:
            continue
        sha, date, subject, body = rec.split('\x1f')
        result.append(Change(sha, date, subject, body))
    return result


def master_upstream():
    """The pjproject master commit the pin is built on."""
    if git_ok('rev-parse', '--verify', '-q', MASTER):
        return git('merge-base', 'HEAD', MASTER).strip()
    return None


# --- check ---------------------------------------------------------------

def check(log=print):
    """Every change from "start" to "triaged" is open or done, exactly once,
    and the pin contains no change on master after "triaged"."""
    state = load_state()
    start, triaged = state['start'], state['triaged']
    errors = 0
    for ref in (start, triaged):
        if not git_ok('cat-file', '-e', f'{ref}^{{commit}}'):
            log(f'  ERROR: {ref} is not a commit in the pjproject submodule')
            return 1
    if not git_ok('merge-base', '--is-ancestor', start, triaged):
        log(f'  ERROR: start {start} is not before triaged {triaged}')
        return 1

    in_range = {c.id: c for c in changes(start, triaged)}
    done, dups, untriaged = load_done()
    open_ids = [norm_id(o['id']) for o in state['open']]
    for cid in dups:
        log(f'  ERROR: {cid} is in pjproject-done.md more than once')
        errors += 1
    for cid in untriaged:
        log(f'  ERROR: {cid} is still "{TO_TRIAGE}" in pjproject-done.md: give it its '
            'verdict, or move it to the open items')
        errors += 1
    for cid in open_ids:
        if open_ids.count(cid) > 1 or cid in done:
            log(f'  ERROR: {cid} is open more than once, or both open and done')
            errors += 1
    for cid in sorted(set(open_ids) | set(done)):
        if cid not in in_range:
            log(f'  ERROR: {cid} is not a change on master between {start} and {triaged}')
            errors += 1
    missing = [c for cid, c in in_range.items() if cid not in done and cid not in open_ids]
    for c in missing:
        log(f'  ERROR: {c.id} {c.title} is not triaged: add it to pjproject-done.md '
            'or to the open items')
        errors += 1

    # The pin may hold commits of its own (header comment fixes not yet merged
    # into pjproject), but no change on master after "triaged".
    later = git('log', '--format=%H%x1f%s', 'HEAD', f'^{triaged}').split('\n')
    on_master = set()
    if git_ok('rev-parse', '--verify', '-q', MASTER):
        on_master = set(git('rev-list', MASTER, f'^{triaged}').split())
    for line in filter(None, later):
        sha, subject = line.split('\x1f', 1)
        if sha in on_master or PR_RE.search(subject) or subject == FORK_SUBJECT:
            log(f'  ERROR: the pin contains {sha[:HASH_LEN]} "{subject}", after '
                f'triaged ({triaged}): triage it first (sync-list, then sync-apply)')
            errors += 1

    log(f'start {start}, triaged {triaged}: {len(in_range)} changes, '
        f'{len(in_range) - len(open_ids) - len(missing)} done, {len(open_ids)} open')
    if errors:
        log(f'{errors} error(s)')
    return 1 if errors else 0


def status(log=print):
    """Where the triage stands, against master as last fetched."""
    state = load_state()
    triaged = state['triaged']
    log(f'pjproject changes: triaged up to {triaged} '
        f'({git("log", "-1", "--format=%cs", triaged).strip()}), '
        f'{len(state["open"])} open item(s)')
    for o in state['open']:
        log(f'  open: {o["id"]} {o.get("title", "")}: {o.get("note", "")}')
    if git_ok('rev-parse', '--verify', '-q', MASTER):
        n = len(changes(triaged, MASTER))
        log(f'  {n} change(s) on {MASTER} after it (as last fetched; '
            'sync-list fetches)')
    return 0


# --- behind ----------------------------------------------------------------

BEHIND_MAX_ROWS = 150


def md_code(text):
    """Text as inline code in a Markdown table cell. In code, GitHub links no
    issue number, commit or advisory and notifies no @name, so a report posted
    in an issue adds no cross-reference to pjproject's pull requests."""
    text = ' '.join(str(text).split()).replace('`', "'").replace('|', '/')
    return f'`{text}`' if text else ''


def behind(max_changes=60, max_days=30, report=None, fetch=True, log=print):
    """How far the docs are behind pjproject master: the changes merged after
    "triaged". Writes them as Markdown to report, and "count" and "over" to
    $GITHUB_OUTPUT when it is set. Changes nothing but the fetch."""
    if fetch:
        log('fetching pjproject from origin ...')
        git('fetch', '-q', 'origin')
    triaged = load_state()['triaged']
    tip = git('rev-parse', MASTER).strip()
    chs = changes(triaged, tip)
    have_labels = fetch_labels(chs)
    have_advisories = fetch_advisories(chs)

    days = 0
    if chs:
        oldest = datetime.date.fromisoformat(chs[0].date)
        days = (datetime.datetime.now(datetime.timezone.utc).date() - oldest).days
    over = len(chs) > max_changes or days > max_days
    triaged_date = git('log', '-1', '--format=%cs', triaged).strip()

    lines = []
    if not chs:
        lines.append(f'The docs are up to date with pjproject `master` '
                     f'(`{tip[:HASH_LEN]}`, {triaged_date}).')
    else:
        fixes = sum(1 for c in chs if c.fork or c.advisory)
        lines.append(
            f'**{len(chs)} change(s)** merged into pjproject `master` are not '
            f'triaged for the docs yet, {fixes} of them security fixes. The oldest '
            f'was merged on {chs[0].date}, {days} day(s) ago.')
        lines.append('')
        lines.append(
            f'- Triaged up to: `{triaged[:HASH_LEN]}` ({triaged_date})\n'
            f'- pjproject `master`: `{tip[:HASH_LEN]}` ({chs[-1].date})\n'
            f'- All of them: https://github.com/{GH_REPO}/compare/'
            f'{triaged[:HASH_LEN]}...{tip[:HASH_LEN]}')
        if over:
            lines.append('')
            lines.append(f'This is over the limit of {max_changes} changes or '
                         f'{max_days} days, so the workflow run fails.')
        lines.append('')
        lines.append('To sync, start `claude` in the repository and type '
                     '`/sync-pjproject` (README.md, "Syncing the docs with pjproject").')
        if not have_labels or not have_advisories:
            lines.append('')
            lines.append('(Labels and security advisories could not be read from GitHub.)')
        lines.append('')
        lines.append('| Change | Merged | Title | Labels | Advisory |')
        lines.append('|---|---|---|---|---|')
        for c in chs[:BEHIND_MAX_ROWS]:
            a = c.advisory
            adv = f'{a["id"]}, {a["severity"]}' if a else ''
            lines.append(f'| {md_code(c.id)} | {c.date} | {md_code(c.title)} | '
                         f'{md_code(", ".join(c.labels))} | {md_code(adv)} |')
        if len(chs) > BEHIND_MAX_ROWS:
            lines.append(f'\n... and {len(chs) - BEHIND_MAX_ROWS} more.')
    text = '\n'.join(lines) + '\n'

    if report:
        with open(report, 'w', encoding='utf-8') as f:
            f.write(text)
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a', encoding='utf-8') as f:
            f.write(f'count={len(chs)}\nover={"true" if over else "false"}\n')
    log(f'{len(chs)} change(s) on {MASTER} after triaged ({triaged}), '
        f'oldest {days} day(s) ago; limit {max_changes} changes or {max_days} days: '
        f'{"OVER" if over else "within"}')
    return 0


# --- list ------------------------------------------------------------------

def fetch_labels(chs):
    """Labels of the pull requests, from GitHub with gh, in one query."""
    prs = [c for c in chs if c.pr]
    if not prs:
        return True
    since = min(c.date for c in prs)
    try:
        out = subprocess.run(
            ['gh', 'pr', 'list', '-R', GH_REPO, '--state', 'merged', '--limit', '2000',
             '--search', f'merged:>={since}', '--json', 'number,labels', '--jq',
             '.[] | "\\(.number)\\t\\([.labels[].name] | join(","))"'],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return False
    if out.returncode:
        return False
    labels = {}
    for line in out.stdout.splitlines():
        num, _, names = line.partition('\t')
        labels[int(num)] = [n for n in names.split(',') if n]
    for c in prs:
        c.labels = labels.get(c.pr, [])
    return True


def changed_ids(sha, headers):
    """Identifiers on the changed lines of the public headers of a commit."""
    if not headers:
        return set()
    diff = git('show', '--format=', '-U0', sha, '--', *headers)
    ids = set()
    for line in diff.split('\n'):
        if not line[:1] in '+-' or line.startswith(('+++', '---')):
            continue
        text = line[1:].strip()
        if text.startswith(('*', '/*', '//', 'return ')):
            continue                    # comments, and code in inline functions
        for pattern in DECL_RES:
            m = pattern.match(text)
            if m:
                ids.add(m.group(1))
                break
    return {i for i in ids if i not in COMMON_IDS and len(i) > 4}


def page_texts():
    pages = {}
    for root, dirs, files in os.walk(DOCS_SRC):
        rel = os.path.relpath(root, DOCS_SRC)
        if rel.split(os.sep)[0] in ('pjproject', '_build') or \
                rel.startswith(os.path.join('api', 'generated')):
            dirs[:] = []
            continue
        for name in files:
            if name.endswith('.rst'):
                path = os.path.join(root, name)
                page = os.path.relpath(path, DOCS_SRC)[:-4].replace(os.sep, '/')
                with open(path, encoding='utf-8', errors='replace') as f:
                    pages[page] = f.read()
    return pages


def fetch_advisories(chs):
    """Match the changes to pjproject's published security advisories: by the
    advisory ID in a pull request's title, or by the fix commit that the
    advisory's description names."""
    try:
        out = subprocess.run(
            ['gh', 'api', '-X', 'GET', f'repos/{GH_REPO}/security-advisories',
             '-f', 'state=published', '-f', 'per_page=100', '--paginate',
             '--jq', '.[] | @json'],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return False
    if out.returncode:
        return False
    by_id, by_commit = {}, []
    for line in out.stdout.splitlines():
        a = json.loads(line)
        if a.get('state') != 'published':
            continue                    # never anything not yet disclosed
        desc = a.get('description') or ''
        adv = {
            'id': a['ghsa_id'],
            'severity': a.get('severity') or 'unknown',
            'summary': (a.get('summary') or '').strip(),
            'versions': '; '.join(v['vulnerable_version_range']
                                  for v in a.get('vulnerabilities') or []
                                  if v.get('vulnerable_version_range')),
            'workaround': section(desc, 'Workarounds'),
        }
        by_id[adv['id']] = adv
        for h in re.findall(r'/commit/([0-9a-f]{7,40})', desc):
            by_commit.append((h, adv))
    for c in chs:
        m = GHSA_RE.search(c.title)
        adv = by_id.get(m.group(0)) if m else None
        adv = adv or next((a for h, a in by_commit if c.sha.startswith(h)), None)
        if adv:
            c.advisory = adv
            if c.fork:
                c.title = f'{adv["summary"]} (security fix)'
    return True


def section(markdown, title, width=160):
    """The first paragraph of a "### title" section, shortened."""
    m = re.search(r'^#+\s*' + title + r'\s*\n+(.*?)(?:\n\s*\n|\n#|$)', markdown,
                  re.S | re.M)
    if not m:
        return ''
    text = ' '.join(m.group(1).split())
    return text if len(text) <= width else text[:width].rsplit(' ', 1)[0] + ' ...'


def converted_files():
    with open(UPSTREAM, 'rb') as f:
        return {s['file'] for s in tomllib.load(f)['source']}


def resolve_end(until, to):
    if until:
        end = git('rev-list', '-1', '--first-parent', f'--before={until} 23:59:59',
                  MASTER).strip()
        if not end:
            sys.exit(f'no commit on {MASTER} up to {until}')
        return end
    return git('rev-parse', to or MASTER).strip()


def step_range(until, to, fetch, log):
    """triaged, the end commit, and the changes between them."""
    if fetch:
        log('fetching pjproject from origin ...')
        git('fetch', '-q', 'origin')
    triaged = load_state()['triaged']
    end = resolve_end(until, to)
    if not git_ok('merge-base', '--is-ancestor', triaged, end):
        sys.exit(f'{end[:HASH_LEN]} does not come after triaged ({triaged})')
    if not git_ok('merge-base', '--is-ancestor', end, MASTER):
        sys.exit(f'{end[:HASH_LEN]} is not on {MASTER}')
    chs = changes(triaged, end)
    for c in chs:
        c.files = [f for f in git('show', '--format=', '--name-only', c.sha).split('\n') if f]
    return triaged, end, chs


def adv_tag(c):
    a = c.advisory
    if not a:
        return ''
    return f' [{a["id"]}, {a["severity"]}' + (f', affects {a["versions"]}' if a['versions'] else '') + ']'


def list_changes(until=None, to=None, fetch=True, log=print):
    """Print the changes to triage next. Changes nothing but the fetch."""
    state = load_state()
    triaged, end, chs = step_range(until, to, fetch, log)
    have_labels = fetch_labels(chs)
    have_advisories = fetch_advisories(chs)
    converted = converted_files()
    pages = page_texts()

    look, title, skip = [], [], []
    for c in chs:
        if c.files and all(SKIP_RE.search(f) for f in c.files):
            skip.append(c)
        elif (any(LOOK_RE.search(f) or f in converted for f in c.files)
              or LOOK_LABELS & set(c.labels)):
            look.append(c)
        else:
            title.append(c)

    end_info = git('log', '-1', '--format=%h %cs %s', end).strip()
    log(f'# pjproject changes to triage: {triaged[:HASH_LEN]}..{end[:HASH_LEN]}\n')
    log(f'End: {end_info}')
    log(f'End commit, for the pin and for "triaged": {end}\n')
    log(f'{len(chs)} changes: {len(look)} to look at, {len(title)} to judge by title '
        f'(read the PR if it may change behaviour a page describes), '
        f'{len(skip)} tests or CI only.')
    if not have_labels or not have_advisories:
        log('(no labels or security advisories: gh is not installed or not logged in)')
    log(f'\nOpen items from earlier syncs: {len(state["open"]) or "none"}')
    for o in state['open']:
        log(f'- {o["id"]} {o.get("title", "")}: {o.get("note", "")}')

    def head(c):
        labels = f' [{", ".join(c.labels)}]' if c.labels else ''
        return f'{c.id} {c.date} {c.title}{adv_tag(c)}{labels}'

    log(f'\n## To look at ({len(look)})')
    for c in look:
        log(f'\n### {head(c)}')
        shown = ', '.join(c.files[:8]) + (f' (+{len(c.files) - 8} more)' if len(c.files) > 8 else '')
        log(f'files: {shown}')
        if c.advisory and c.advisory['workaround']:
            log(f'advisory workaround: {c.advisory["workaround"]}')
        conv = [f for f in c.files if f in converted]
        if conv:
            log(f'converted file changed: {", ".join(conv)}: port it (sync-status)')
        headers = [f for f in c.files if '/include/' in f and f.endswith(('.h', '.hpp'))]
        found = []
        for ident in sorted(changed_ids(c.sha, headers)):
            pat = re.compile(r'\b' + re.escape(ident) + r'\b')
            hits = [p for p, t in pages.items() if pat.search(t)]
            if len(hits) > MAX_PAGES_PER_ID:
                where = f'{len(hits)} pages'
            else:
                where = ', '.join(sorted(hits)) or 'no page'
            found.append(f'  - {ident}: {where}')
        if found:
            log('declared on changed lines of public headers, and the pages that '
                'mention them:')
            log('\n'.join(found))

    log(f'\n## To judge by title ({len(title)})\n')
    for c in title:
        log(f'- {head(c)} ({len(c.files)} files)')

    log(f'\n## Tests or CI only ({len(skip)})\n')
    for c in skip:
        log(f'- {head(c)}')
    return 0


# --- apply ---------------------------------------------------------------

def apply(until=None, to=None, dry_run=False, fetch=True, log=print):
    """Move the pin to the end commit, set "triaged" to it, and add a section to
    pjproject-done.md with a row "to triage" for each change. With dry_run,
    print what it would do and change nothing (but the fetch)."""
    would = 'would ' if dry_run else ''
    branch = git('branch', '--show-current', cwd=REPO).strip()
    if branch == 'master' and not dry_run:
        sys.exit('this repository is on master: create a branch for the sync first, '
                 'e.g. "git switch -c sync/2026-12-25 master"')
    _, _, untriaged = load_done()
    if untriaged:
        sys.exit(f'pjproject-done.md still has {len(untriaged)} row(s) "{TO_TRIAGE}": '
                 'finish the last step first')
    if git('status', '--porcelain', '--untracked-files=no').strip():
        sys.exit('the pjproject submodule has uncommitted changes')
    triaged, end, chs = step_range(until, to, fetch, log)
    if not chs:
        sys.exit(f'no change on master after triaged ({triaged[:HASH_LEN]})')
    fetch_advisories(chs)
    end_date = git('log', '-1', '--format=%cs', end).strip()
    log(f'{"(dry run) " if dry_run else ""}step: {len(chs)} changes, '
        f'{triaged[:HASH_LEN]}..{end[:HASH_LEN]} (master up to {end_date})\n')

    # 1. The pin. Commits of its own (header comment fixes not merged into
    # pjproject yet) are kept by merging the end commit into their branch.
    log('pin:')
    if git_ok('merge-base', '--is-ancestor', end, 'HEAD'):
        log(f'  already contains {end[:HASH_LEN]}: unchanged')
    else:
        own = git('rev-list', 'HEAD', f'^{MASTER}').split()
        branch, merged_tree = None, None
        if own:
            branches = git('for-each-ref', '--points-at', 'HEAD',
                           '--format=%(refname:short)', 'refs/heads').split()
            if not branches:
                sys.exit(f'the pin has {len(own)} commit(s) not on master, and no local '
                         'branch points at it: check out its branch in the submodule')
            branch = 'docs-overhaul' if 'docs-overhaul' in branches else branches[0]
            mt = subprocess.run(['git', '-C', PJ_DIR, 'merge-tree', '--write-tree',
                                 '--name-only', '--no-messages', branch, end],
                                capture_output=True, text=True)
            lines = mt.stdout.split()
            if mt.returncode == 0 and lines:
                merged_tree = lines[0]
                if merged_tree == git('rev-parse', f'{end}^{{tree}}').strip():
                    log(f'  the {len(own)} commit(s) of {branch} not on master are all '
                        f'in {end[:HASH_LEN]} already')
                    branch = None
            elif mt.returncode == 1:
                log(f'  {would}merge {end[:HASH_LEN]} into {branch}: CONFLICTS in '
                    + ', '.join(lines[1:]))
                if dry_run:
                    log('  resolve them by hand after "sync-apply" stops at the merge')
            else:
                log('  (cannot test the merge: git 2.38 or newer is needed)')
        if branch:
            log(f'  {would}check out {branch} and merge {end[:HASH_LEN]} into it, '
                f'keeping its {len(own)} commit(s) not on master; the merge is the pin')
            if not dry_run:
                git('checkout', '-q', branch)
                r = subprocess.run(['git', '-C', PJ_DIR, 'merge', '--no-edit', end],
                                   capture_output=True, text=True)
                if r.returncode:
                    log(r.stdout + r.stderr)
                    sys.exit('the merge stopped on conflicts: resolve them in '
                             'docs/source/pjproject, commit the merge, then run '
                             'sync-apply again with the same options and --no-fetch')
        else:
            log(f'  {would}check out {end[:HASH_LEN]}')
            if not dry_run:
                git('checkout', '-q', '--detach', end)

    # 2. "triaged".
    log(f'\nsync/pjproject.toml: {would}set triaged to "{end[:HASH_LEN]}" '
        f'(was "{triaged[:HASH_LEN]}")')
    if not dry_run:
        with open(STATE, encoding='utf-8', newline='') as f:
            text = f.read()
        text, n = re.subn(r'^triaged = ".*"$', f'triaged = "{end[:HASH_LEN]}"', text,
                          count=1, flags=re.M)
        if n != 1:
            sys.exit('no line \'triaged = "..."\' in sync/pjproject.toml')
        with open(STATE, 'w', encoding='utf-8', newline='') as f:
            f.write(text)

    # 3. The rows.
    def cell(text):
        return text.replace('|', '\\|')
    rows = [f'\n## {datetime.date.today()}: master up to {end_date} ({end[:HASH_LEN]}), '
            f'{len(chs)} changes\n', '| Change | Title | Verdict | Pages |',
            '|---|---|---|---|']
    for c in chs:
        title = c.title + (f' ({c.advisory["id"]})' if c.advisory and
                           c.advisory['id'] not in c.title else '')
        rows.append(f'| {c.id} | {cell(title)} | {TO_TRIAGE} | |')
    log(f'\nsync/pjproject-done.md: {would}add a section of {len(chs)} rows '
        f'"{TO_TRIAGE}":')
    log('\n'.join(rows[:6] + (['...'] if len(rows) > 6 else [])))
    if not dry_run:
        with open(DONE, 'a', encoding='utf-8', newline='') as f:
            f.write('\n'.join(rows) + '\n')

    # 4. Converted files.
    converted = converted_files()
    conv = sorted({f'{f} (in {c.id})' for c in chs for f in c.files if f in converted})
    if conv:
        log('\nconverted files changed: ' + ', '.join(conv) +
            ': port them (python tools/docs.py sync-status)')

    log('\nNext: give each row its verdict, or move it to the open items in '
        'sync/pjproject.toml; update the pages; then build --full --clean and check.'
        if not dry_run else '\n(dry run: nothing changed)')
    return 0


if __name__ == '__main__':
    sys.exit(check())
