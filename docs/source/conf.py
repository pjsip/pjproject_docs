# Configuration file for the Sphinx documentation builder.
# https://www.sphinx-doc.org/en/master/usage/configuration.html
#
# The API reference is generated from the pjproject submodule (Doxygen, then
# breathe-apidoc) on Read the Docs, or locally with "-D pj_full_build=1".
# The submodule is used at the commit it is pinned to: move the pin to change
# which pjproject the docs describe.

import datetime
import filecmp
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from sphinx.errors import ConfigError


DOCS_SRC = os.path.dirname(os.path.abspath(__file__))
PJ_DIR = os.path.join(DOCS_SRC, 'pjproject')
API_DIR = os.path.join(DOCS_SRC, 'api', 'generated')

# The components with an API reference, in the order Doxygen must process them.
PJ_COMPONENTS = ['pjlib', 'pjlib-util', 'pjnath', 'pjmedia', 'pjsip']

# Appended to each component's docs/doxygen.cfg: only the XML output is used.
DOXYGEN_OVERRIDES = b"""
GENERATE_HTML = NO
GENERATE_LATEX = NO
"""

# Doxygen XML files with characters that make XML parsing fail: (component, file).
SANITIZE_XML_FILES = [
    ('pjmedia', 'group__PJMED__G7221__CODEC.xml'),
    ('pjnath', 'group__nat__intro.xml'),
]

# Files from breathe-apidoc that the docs do not use.
UNUSED_APIDOC_FILES = ['filelist.rst', 'grouplist', 'structlist.rst',
                       'unionlist.rst']


def run(cmd, cwd, **kwargs):
    shown = ['python' if c == sys.executable else c for c in cmd]
    print(f'==> ({os.path.relpath(cwd, DOCS_SRC)}) {" ".join(shown)}', flush=True)
    subprocess.run(cmd, cwd=cwd, check=True, **kwargs)


def pj_describe():
    """Return the pinned pjproject commit as "git describe" shows it."""
    try:
        return subprocess.run(
            ['git', 'describe', '--tags', '--always'], cwd=PJ_DIR,
            capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return 'unknown commit'


def sync_tree(new, dest):
    """Make dest a copy of new, rewriting only the files whose content differs.

    Unchanged files keep their timestamps, so that Sphinx and Breathe do not take
    them as changed and an incremental build after regenerating stays incremental.
    Doxyfile.xml, which records the temporary output path, is written only once.
    """
    keep = set()
    for d, dirs, files in os.walk(new):
        rel = os.path.relpath(d, new)
        os.makedirs(os.path.join(dest, rel), exist_ok=True)
        for fn in files:
            r = os.path.normpath(os.path.join(rel, fn))
            keep.add(r)
            src, dst = os.path.join(new, r), os.path.join(dest, r)
            if os.path.exists(dst) and (fn == 'Doxyfile.xml' or
                                        filecmp.cmp(src, dst, shallow=False)):
                continue
            shutil.copyfile(src, dst)
    for d, dirs, files in os.walk(dest, topdown=False):
        rel = os.path.relpath(d, dest)
        for fn in files:
            if os.path.normpath(os.path.join(rel, fn)) not in keep:
                os.remove(os.path.join(d, fn))
        if d != dest and not os.listdir(d):
            os.rmdir(d)


def generate_api_reference():
    if not shutil.which('doxygen'):
        raise ConfigError('Doxygen is needed for a full build, but it is not '
                          'on PATH')

    # Generate into a temporary directory, then sync into place (sync_tree).
    with tempfile.TemporaryDirectory() as tmp:
        for comp in PJ_COMPONENTS:
            comp_dir = os.path.join(PJ_DIR, comp)
            out = os.path.join(tmp, 'doxygen', comp)
            os.makedirs(out)
            out = out.replace(os.sep, '/')
            with open(os.path.join(comp_dir, 'docs', 'doxygen.cfg'), 'rb') as f:
                cfg = (f.read() + DOXYGEN_OVERRIDES +
                       f'OUTPUT_DIRECTORY = "{out}"\n'.encode())
            run(['doxygen', '-'], input=cfg, cwd=comp_dir,
                stdout=subprocess.DEVNULL)

        for comp, fname in SANITIZE_XML_FILES:
            path = os.path.join(tmp, 'doxygen', comp, 'xml', fname)
            if not os.path.exists(path):
                print(f'Warning: {comp}/docs/xml/{fname} does not exist')
                continue
            with open(path, 'rb') as f:
                txt = f.read().decode('utf-8', errors='ignore')
            with open(path, 'wt', encoding='utf-8') as f:
                f.write(txt)

        qualify_pjsua2_names(os.path.join(tmp, 'doxygen', 'pjsip', 'xml'))

        for comp in PJ_COMPONENTS:
            sync_tree(os.path.join(tmp, 'doxygen', comp, 'xml'),
                      os.path.join(PJ_DIR, comp, 'docs', 'xml'))

        for comp in PJ_COMPONENTS:
            api_name = comp.replace('-', '_')
            xml_dir = os.path.join(PJ_DIR, comp, 'docs', 'xml')
            out_dir = os.path.join(tmp, 'apidoc', api_name)
            run([sys.executable, '-m', 'breathe.apidoc', '-f', '-g', 'group', '-m',
                 '-p', api_name, '-o', out_dir, os.path.relpath(xml_dir, DOCS_SRC)],
                cwd=DOCS_SRC)

            for fname in UNUSED_APIDOC_FILES:
                try:
                    os.remove(os.path.join(out_dir, fname))
                except FileNotFoundError:
                    pass

            set_group_titles(xml_dir, os.path.join(out_dir, 'group'))
            sync_tree(out_dir, os.path.join(API_DIR, api_name))


def qualify_pjsua2_names(xml_dir):
    """Declare the PJSUA2 typedefs and typedef'd structs in namespace pj.

    Breathe names a typedef rendered in a group page without its namespace
    (MediaPort, not pj::MediaPort), although Doxygen gives the qualified name.
    And with TYPEDEF_HIDES_STRUCT, Doxygen itself drops the namespace of a
    "typedef struct X {...} X;" in namespace pj. Put the namespace back, so that
    every PJSUA2 symbol is pj::Name and the types they use link.
    """
    groups = {}
    for fname in os.listdir(xml_dir):
        if fname.startswith('group__') and fname.endswith('.xml'):
            with open(os.path.join(xml_dir, fname), encoding='utf-8') as f:
                groups[fname] = f.read()

    # Typedefs: use Doxygen's qualified name as the name.
    def qualify_typedef(m):
        name, qname = m.group(2), m.group(3)
        if not name or not qname.endswith('::' + name):
            return m.group(0)
        return m.group(1) + qname + m.group(0)[len(m.group(1)) + len(name):]
    typedef_re = re.compile(r'(<memberdef kind="typedef"[^>]*>.*?<name>)(.*?)'
                            r'</name>\s*<qualifiedname>(.*?)</qualifiedname>',
                            re.S)
    for fname in groups:
        groups[fname] = typedef_re.sub(qualify_typedef, groups[fname])

    # Structs, unions and classes of a namespace pj header without pj::.
    compound_re = re.compile(r'<compounddef id="(\w+)" kind="(?:struct|union|'
                             r'class)"[^>]*>\s*<compoundname>([^:<]+)'
                             r'</compoundname>')
    location_re = re.compile(r'<location file="([^"]*/include/pjsua2/[^"]*)"')
    renamed = {}
    for fname in os.listdir(xml_dir):
        if not fname.startswith(('struct', 'union', 'class')):
            continue
        path = os.path.join(xml_dir, fname)
        with open(path, encoding='utf-8') as f:
            txt = f.read()
        m, loc = compound_re.search(txt), location_re.search(txt)
        if not (m and loc and os.path.exists(loc.group(1))):
            continue
        with open(loc.group(1), encoding='utf-8', errors='ignore') as f:
            if 'namespace pj' not in f.read():
                continue
        refid, name = m.groups()
        renamed[refid] = name
        txt = txt.replace(f'<compoundname>{name}</compoundname>',
                          f'<compoundname>pj::{name}</compoundname>')
        txt = txt.replace(f'<qualifiedname>{name}::',
                          f'<qualifiedname>pj::{name}::')
        with open(path, 'wt', encoding='utf-8') as f:
            f.write(txt)
    for fname in groups:
        for refid, name in renamed.items():
            groups[fname] = groups[fname].replace(
                f'<innerclass refid="{refid}" prot="public">{name}<',
                f'<innerclass refid="{refid}" prot="public">pj::{name}<')

    for fname, txt in groups.items():
        with open(os.path.join(xml_dir, fname), 'wt', encoding='utf-8') as f:
            f.write(txt)


def set_group_titles(xml_dir, rst_dir):
    """Give each group page the title from its @defgroup.

    breathe-apidoc titles every group page "Group <RAW_ID>" (e.g. "Group
    PJMED_STRM"). Replace that with the group's title (e.g. "Streams").
    """
    if not os.path.isdir(rst_dir):
        return
    for fname in sorted(os.listdir(rst_dir)):
        if not (fname.startswith('group__') and fname.endswith('.rst')):
            continue
        xml_path = os.path.join(xml_dir, fname[:-4] + '.xml')
        if not os.path.exists(xml_path):
            continue
        try:
            title_el = ET.parse(xml_path).getroot().find('.//compounddef/title')
        except ET.ParseError as e:
            print(f'Warning: cannot parse {xml_path}: {e}')
            continue
        if title_el is None or not (title_el.text or '').strip():
            continue
        title = title_el.text.strip()
        rst_path = os.path.join(rst_dir, fname)
        with open(rst_path, 'rt', encoding='utf-8') as f:
            lines = f.read().splitlines()
        if len(lines) >= 2 and lines[0].startswith('Group '):
            lines[0] = title
            lines[1] = '=' * len(title)
            with open(rst_path, 'wt', encoding='utf-8') as f:
                f.write('\n'.join(lines) + '\n')


def on_config_inited(app, config):
    if config.pj_full_build or is_in_rtd:
        generate_api_reference()


def setup(app):
    # Not a rebuild trigger: a prose build after a full build stays incremental.
    app.add_config_value('pj_full_build', False, '', bool)
    app.connect('config-inited', on_config_inited)

    # sphinx-reredirects declares "redirects" as invalidating the whole build
    # state, so every page move (a change to redirects.txt) forced a full re-read
    # of all pages. Redirects do not change how any page is read, and the
    # extension writes the redirect pages on every build, so drop that. Uses
    # Sphinx's private option table; requirements.txt pins the Sphinx version.
    from sphinx.config import _Opt
    opt = app.config._options.get('redirects')
    if opt is not None and opt.rebuild:
        app.config._options['redirects'] = _Opt(opt.default, '', opt.valid_types,
                                                opt.description)


is_in_rtd = os.environ.get('READTHEDOCS', None) == 'True'


# -- Project information -----------------------------------------------------

project = 'PJSIP Documentation'
copyright = f'{datetime.date.today().year}, Teluu'
author = 'Teluu Team'

if not os.path.isfile(os.path.join(PJ_DIR, 'version.mak')):
    raise ConfigError(f'pjproject not found in {PJ_DIR}. Run '
                      '"git submodule update --init" in the repository.')

with open(os.path.join(PJ_DIR, 'version.mak'), 'rt', encoding='utf-8') as f:
    vers = dict(re.findall(r'^export (PJ_VERSION_[A-Z]+)[ \t]*:=[ \t]*(.*)$',
                           f.read(), re.M))
pj_version = f"{vers['PJ_VERSION_MAJOR']}.{vers['PJ_VERSION_MINOR']}"
if vers.get('PJ_VERSION_REV', ''):
    pj_version += f".{vers['PJ_VERSION_REV']}"
if vers.get('PJ_VERSION_SUFFIX', ''):
    pj_version += f"{vers['PJ_VERSION_SUFFIX']}"

print(f'Using pjproject version {pj_version} ({pj_describe()})')

# The full version, including alpha/beta/rc tags
release = pj_version

# Suffix of every page's HTML title: kept short, as search results cut long titles
html_title = 'PJSIP Documentation'


# -- General configuration ---------------------------------------------------

extensions = [
    'breathe',
    'sphinx_rtd_theme',
    'sphinx_copybutton',
    'sphinx.ext.extlinks',
    'sphinxcontrib.googleanalytics',
    'sphinx_reredirects',
]

source_suffix = ['.rst']


def load_redirects(path):
    """Read redirects.txt: "old/page new/page[#anchor]" per line.

    Returns the "redirects" setting of sphinx-reredirects. Chains are
    followed, so a page that moves again only needs a new line.
    """
    pairs = {}
    with open(path, 'rt', encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            try:
                old, new = line.split()
            except ValueError:
                raise ConfigError(f'{path}:{n}: expected "old new"')
            if os.path.exists(os.path.join(DOCS_SRC, old + '.rst')):
                raise ConfigError(f'{path}:{n}: {old} still exists, so it '
                                  'cannot be redirected')
            pairs[old] = new

    redirects = {}
    for old, new in pairs.items():
        seen = {old}
        page, _, anchor = new.partition('#')
        while page in pairs:
            if page in seen:
                raise ConfigError(f'{path}: redirect loop at {page}')
            seen.add(page)
            page, _, anchor2 = pairs[page].partition('#')
            anchor = anchor2 or anchor
        if not (page.startswith('api/generated/') or
                os.path.exists(os.path.join(DOCS_SRC, page + '.rst'))):
            raise ConfigError(f'{path}: {old} redirects to {page}, which '
                              'does not exist')
        redirects[old] = f'/{page}.html' + (f'#{anchor}' if anchor else '')
    return redirects


# Old URLs of moved and removed pages
redirects = load_redirects(os.path.join(DOCS_SRC, 'redirects.txt'))

breathe_projects = {
    "pjlib": "pjproject/pjlib/docs/xml",
    "pjlib_util": "pjproject/pjlib-util/docs/xml",
    "pjnath": "pjproject/pjnath/docs/xml",
    "pjmedia": "pjproject/pjmedia/docs/xml",
    "pjsip": "pjproject/pjsip/docs/xml",
}

# Google Analytics, for the published site only
googleanalytics_id = 'G-P9HXGF45PJ'
googleanalytics_enabled = is_in_rtd

html_theme_options = {
    'navigation_depth': 3,
    'collapse_navigation': False,
}

# Add any paths that contain templates here, relative to this directory.
templates_path = ['_templates']

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = ['pjproject/*', '*_8c']

extlinks = {
    'pr': ('https://github.com/pjsip/pjproject/pull/%s', '#%s'),
    'issue': ('https://github.com/pjsip/pjproject/issues/%s', '#%s'),
    # A change with no pull request: a security fix merged from a private fork
    'commit': ('https://github.com/pjsip/pjproject/commit/%s', '%s'),
    'sourcedir' : ('https://github.com/pjsip/pjproject/tree/master/%s', '%s'),
    'source': ('https://github.com/pjsip/pjproject/blob/master/%s', '%s'),

    # already in Sphinx. Will emit annoying warning if redefined.
    #'rfc': ('https://datatracker.ietf.org/doc/html/rfc%s', 'RFC %s'),
}

# -- Options for HTML output -------------------------------------------------

html_theme = 'sphinx_rtd_theme'

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ['_static']

# These paths are either relative to html_static_path
# or fully qualified paths (eg. https://...)
html_css_files = [
    'css/custom.css',
]

# Canonical URL: every version of a page names its "latest" copy as the
# canonical one, so search engines treat the older versions as duplicates
# of the current documentation instead of separate pages. The production
# URL is given outright rather than taken from Read the Docs, whose
# canonical URL for a pull-request preview is on the preview host.
# Local builds emit no canonical link.
if is_in_rtd:
    html_baseurl = 'https://docs.pjsip.org/en/latest/'
