---
name: sync-pjproject
description: Bring docs.pjsip.org up to date with the changes merged into pjproject master, or with a new pjproject release. Triage each change since the last sync, propose the doc work to the maintainer, then move the pjproject pin and update the pages. Use when asked to sync the docs with pjproject, to triage new pjproject pull requests, to move the pin, or to update the docs for a pjproject release.
---

# Sync the docs with pjproject

The docs describe the pjproject commit the submodule `docs/source/pjproject` is
pinned to. This skill moves the pin forward and brings the pages along, one step at
a time. It runs on demand, when the maintainer asks.

The state is in `sync/`:

- `pjproject.toml`: `triaged`, the master commit up to which every change has been
  triaged, and the open items (doc work found but not done yet).
- `pjproject-done.md`: one row per change whose triage is finished.
- `upstream-docs.toml`: the pages converted from pjproject files, and the commit
  each was last synced from.

`python tools/docs.py check` fails when a change up to `triaged` is not in
`pjproject-done.md` or the open items, and when the pin contains a change on master
after `triaged`.

Follow `CLAUDE.md` throughout: propose before changing, start only on a yes, stage,
and commit or push only when told. Pages follow the writing guide,
`docs/source/contributing/writing-guide.rst`.

## 1. Plan

1. Run `python tools/docs.py setup`, then `git status`: start from a clean tree, on
   a new branch from `master`, with any name, e.g. `sync/2026-12-25` (during the docs
   overhaul, work on `docs-overhaul` instead). `sync-apply` refuses to run on
   `master`.
2. Ask the maintainer how far to go, unless they said: a day
   (`--until YYYY-MM-DD`), a commit or a release tag (`--to REF`), or the tip of
   master (no option). Prefer steps of at most about 60 changes.
3. Run `python tools/docs.py sync-list --until YYYY-MM-DD` and keep its output. It
   changes nothing (it only fetches pjproject; `--no-fetch` skips that). It lists
   the open items from earlier steps, then the changes, each with its id (the pull
   request number, or the commit hash of a security fix merged from a private
   fork), date, title, labels and files, in three groups. A security fix that
   matches one of pjproject's published security advisories shows the advisory's
   ID, severity, affected versions and summary, and its workaround if it has one.
   - **To look at**: it touches public headers, build or configuration files, the
     pjsua app, the samples or the bindings, a converted file, or it is labeled as
     an enhancement or an API break. For public headers, the names declared on the
     changed lines and the pages that mention them.
   - **To judge by title**: the rest, mostly bug fixes in `.c` files.
   - **Tests or CI only**.

   The last line of the header is the end commit: the new pin and `triaged`.

## 2. Triage

Give each change one verdict: `no doc change`, `updated` (with the pages),
`new page`, `datasheet` (the features pages in `overview/`), `header comment`
(a comment found wrong, fixed in pjproject), or `open` (work found that cannot be
done in this step, with the reason, e.g. it needs a Mac).

- **Tests or CI only**: check the title; normally `no doc change`.
- **By title**: decide from the title and the files. Read the change when it may
  alter behaviour a page describes: a default, a timer, failover, an error or
  status an application sees, a limitation a page states, a platform or build
  option, a pjsua command or option. A bug fix needs no doc change, unless a page
  describes the bug, its workaround (look in `troubleshooting/`) or the limitation
  it removes.
- **To look at**: read the pull request and its diff, and check against the
  source at the end commit:

  ```sh
  gh pr view 5474 -R pjsip/pjproject
  gh pr diff 5474 -R pjsip/pjproject
  git -C docs/source/pjproject show 91d77e1b0       # a security fix from a fork
  git -C docs/source/pjproject show END:pjlib/include/pj/ssl_sock.h
  ```

  Search the authored pages (`docs/source`, not `pjproject/` or
  `api/generated/`) for the feature, its names, its macros and its options, not only
  for the names `sync-list` lists. Typical work:
  - a new API, option, configuration macro or codec: the page on that topic, and an
    entry in the features datasheet. For a low-level API (a callback or a setting of
    the PJSIP, PJMEDIA or PJNATH layer), a datasheet line that links the symbol is
    enough: readers get the details from the API reference. Write a guide section
    only when the maintainer asks for one;
  - a changed default or behaviour: every page that states the old one;
  - a renamed or removed API that a page uses (`check` also finds those in roles);
  - a new platform, build option or `configure` switch: Get Started;
  - a pjsua command or option: `samples/pjsua-cli-manual` and `samples/pjsua`;
  - a converted file (`README_Zephyr.md`): port it, see step 4;
  - an API reference comment that is wrong as text: a pjproject header comment fix
    (see "Editing pjproject" in `CLAUDE.md`).

For a security fix, say no more than its published advisory or its commit message
does. Use only published advisories (`sync-list` asks GitHub for those only): an
advisory still in draft or triage is about a fix not yet disclosed, and must not be
named anywhere, in the pages, in `sync/` or in a commit message. A workaround in an
advisory may deserve a line on the page that covers the feature, when it is useful
beyond the fix; propose it.

## 3. Propose

Show the maintainer a table of the changes that need doc work: id, title, pages,
and what changes on each. Below it, the open items carried over, and the number of
`no doc change` verdicts with their ids, so that each can be questioned. Then ask
whether to start. Wait for a yes.

## 4. Do the work

1. **Apply the step**, with the same `--until` or `--to` as `sync-list`, first as a
   dry run:

   ```sh
   python tools/docs.py sync-apply --until YYYY-MM-DD --dry-run
   python tools/docs.py sync-apply --until YYYY-MM-DD --no-fetch
   ```

   It moves the pin to the end commit, sets `triaged` in `sync/pjproject.toml`, and
   adds the step's section to `sync/pjproject-done.md`, with a row per change whose
   verdict is `to triage` (`check` fails until each has its verdict). It refuses to
   start while rows of an earlier step are still `to triage`, and on `master`.

   When the pin has commits of its own that are not on master (the submodule's
   `docs-overhaul` branch, with header comment fixes whose pjproject pull request is
   still open), it merges the end commit into that branch and pins the merge, so
   that the fixes stay in the API reference; once they are all in master, it pins
   the end commit itself. The dry run tells which, and whether the merge conflicts.
   If it does, `sync-apply` stops at the merge: resolve the conflicts keeping both
   sides (pjproject's change and the comment fix), commit the merge in the
   submodule, and run `sync-apply` again with `--no-fetch`. The submodule branch
   must be pushed before the docs that pin it (ask first).
2. **Update the pages.** Name the release and the pull request of every change
   described: before the release, "in pjproject ``master`` after 2.18
   (:pr:`5474`)", exactly that phrase, with "``master`` after 2.18" on one line, so
   that the release step finds it; after it, "since 2.19 (:pr:`5474`)". Cite the
   pull request in every such sentence, never the release alone, and give the release
   with every pull request cited. A security fix merged from a fork has no pull request:
   the release alone is then enough, or its commit, ":commit:`ff5e4209a`". A bug fix
   is "fixed in 2.19 (:pr:`5474`)"; a reference list gives the release after the link,
   ":pr:`5474` (2.19)". Find a release from the pull request's merge commit
   (`gh pr view N --json mergeCommit`, then `git tag --contains`), never by searching
   commit messages for "(#N)" (see the writing guide, "Writing"). Check snippets compile (see the writing guide).
3. **Converted files**: run `python tools/docs.py sync-status`; port each changed
   section to its page by meaning, map new sections in `sync/upstream-docs.toml`,
   and set `synced` to the end commit (see `CLAUDE.md`, "Pages converted from
   pjproject files"). When the "Footprint" section changes, also update the flash and
   RAM figures in "Why PJSIP" on the home page, `docs/source/index.rst`: the "SIP over
   TLS, single thread" row of `get-started/zephyr/memory-footprint`, its flash and its
   RAM for one call.
4. **Record the triage**:
   - in the step's section of `sync/pjproject-done.md`, replace each `to triage`
     with the verdict, and fill in the pages;
   - a change whose work stays open: remove its row, and add it to the open items
     in `sync/pjproject.toml`; remove the open items finished in this step, and add
     their rows to this step's section.
5. Run `python tools/docs.py build --full --clean` (the header comments changed),
   then `python tools/docs.py check`; both must pass. Stage the changes, including
   the submodule pin.
6. Report what changed. Commit only when told, with the subject
   `Sync the docs with pjproject master up to YYYY-MM-DD (END)` and one bullet per
   doc change, the last one: `N changes need no doc change (sync/pjproject-done.md)`.

## Release mode

When pjproject tags a release, say 2.19 (tags are on master), the docs of that
release are published as a version of the site, from a tag of the same name in this
repository. The maintainer asks for it in words such as "update the docs for the 2.19
release". Do the steps in order; each numbered stop is the maintainer's decision.

1. **Sync up to the tag**, as above, with `sync-list --to 2.19` and
   `sync-apply --to 2.19`, which pins the tag's commit (or a merge of it, while the
   pin's branch has commits of its own). If the tag is not there, fetch it:
   `git -C docs/source/pjproject fetch --tags origin`. Do not check out the tag in
   the submodule by hand: that skips the triage, and `check` then fails.
2. **Find what was written as unreleased**, and change it to the release:

   ```sh
   grep -rn '``master`` after 2.18' docs/source --include=*.rst
   ```

   "in pjproject ``master`` after 2.18 (:pr:`N`)" becomes "since 2.19 (:pr:`N`)".
   Read each sentence: some also say "as of" a date, or what the last release
   lacks, and need more than the phrase replaced. Search also for
   "``master`` as of", which dates a page's facts. The proposal table of the sync
   lists these pages too.
3. **Check the version number** on `overview/` (the features datasheet and the
   release notes links) and the Get Started pages. The site's own version comes
   from pjproject's `version.mak`: after the build, confirm that it prints
   "Using pjproject version 2.19".
4. **Build, check and stage**, then report. Stop: commit only when told, with the
   subject `Update the docs for pjproject 2.19` and the bullets of a sync commit.
5. **Publish**, only when the maintainer says so, and say what each command will do
   before running it:
   - The commit must be on `master` first, since Read the Docs builds `latest` from
     it: the maintainer merges the branch, or tells you to. Never push to `master`
     without being told.
   - Tag that `master` commit with the release number and push the tag:
     `git tag 2.19 <commit>` and `git push origin 2.19`. The earlier tags (`2.17`,
     `2.18`) show the form: no `v` prefix, not annotated.
   - Tell the maintainer the one step that is theirs: activate version `2.19` on
     https://readthedocs.org/projects/pjsip/versions/, and where the build log is
     (https://readthedocs.org/projects/pjsip/builds/).
6. **If the build of the tag fails**, fix the problem on a branch as any change, and
   once it is on `master` and the maintainer says so, move the tag:
   `git tag -f 2.19 <commit>` and `git push -f origin 2.19`. A moved tag is a forced
   push: ask each time.

After the release, new features are written "in pjproject ``master`` after 2.19".
