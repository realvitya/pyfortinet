---
name: release
description: Prepare and tag a pyfortinet release stage, either a pre-release (vX.Y.Z-preN) or the final vX.Y.Z. Covers choosing the next version, bumping `__version__`, running offline checks, drafting release notes in the project's style, and, only with explicit approval, tagging, creating the GitHub release and dispatching the TestPyPI/PyPI publish workflows. Use this whenever the user wants to cut, tag, stage, bump, publish or prepare a release, pre-release or rc of pyfortinet, asks what the next version should be, or wants release notes or a changelog since the last tag, even if they don't mention a skill.
---

# Releasing pyfortinet

Releases happen in stages: one or more pre-releases (`vX.Y.Z-pre1`, `-pre2`, ...) and then the
final `vX.Y.Z`. Development between stages needs no ceremony; this skill is for the moment the user
wants to mark a stage. Preparing a stage (version bump, checks, notes, commit) is local and
reversible. Tagging, GitHub releases and package uploads are public and effectively permanent,
so they wait for the user's explicit go-ahead.

## How releases work in this repo

- **Version source:** `__version__` in `pyfortinet/__init__.py`. flit reads it
  (`dynamic = ['version', ...]` in `pyproject.toml`), and no other file holds the version.
- **Tag names:** final `vX.Y.Z`, stage `vX.Y.Z-preN`. `__version__` is the tag without the leading `v`.
- **PEP 440:** `X.Y.Z-preN` normalizes to `X.Y.ZrcN`. Built files, PyPI and `pip install pyfortinet==...`
  use the `rc` form. pip skips pre-releases unless `--pre` or an exact version is requested.
- **History:** `v0.0.2-pre1` and `-pre2` were tagged while `__version__` said `0.1.0`. Don't repeat
  that: the tag and `__version__` must match. Existing tags are lightweight. GitHub Releases exist only
  for `v0.0.1` (marked as a pre-release) and `v0.0.2`; the `-preN` stages were tag-only.
- **Default branch:** `master`. Tags go on a commit that is on `origin/master`.
- **CI:** no workflow runs the test suite, so local checks are the only safety net before a tag.
- **Publishing:** `.github/workflows/publish-test-pypi.yml` and `publish-pypi.yml` are `workflow_dispatch`
  only. They run `flit build` on the dispatched ref and upload through PyPI trusted publishing in the
  `release` environment, which may wait for approval in the GitHub UI.
- **Docs:** `deploy-docs.yml` publishes to GitHub Pages on every push to `master` that touches docs or
  code. It is not tied to releases.
- **Release notes:** the GitHub Release body is the changelog. There is no `CHANGELOG` file.

## Workflow

### 1. Establish the state

```bash
git fetch origin --tags --prune
git tag --sort=-v:refname | head -10
grep __version__ pyfortinet/__init__.py
git status --short
git log --oneline "$(git describe --tags --abbrev=0 origin/master)"..origin/master
```

Then work out the stage the user wants and propose a version:

- The last tag is a final `vX.Y.Z` and the user starts a new cycle: propose `-pre1` of the next
  version. Ask whether it is a patch (`X.Y.Z+1`) or a minor bump. While the project is at 0.0.x,
  breaking changes have shipped in patch releases, so let the user decide.
- The last tag is `-preN`: propose `-preN+1`, or the final `vX.Y.Z` if the user says it's ready.
- If nothing changed since the last tag, say so before going further.

Confirm the exact version in one short question, unless the user already named it.

### 2. Bump the version

Set `__version__ = "X.Y.Z-preN"` (or `"X.Y.Z"`) in `pyfortinet/__init__.py`, then confirm it is
valid PEP 440 and see the normalized form:

```bash
uv run python -c "import pyfortinet; from packaging.version import Version; print(pyfortinet.__version__, '->', Version(pyfortinet.__version__))"
```

### 3. Run checks

Match the depth to the stage. A pre-release exists to get early feedback, so keep it quick. The
final release is what most users install, so be thorough there.

Every stage:

```bash
uv sync --locked
uv run invoke test            # offline unit + loopback transport tests
uv build                      # sdist + wheel in dist/
```

Check that the files in `dist/` carry the normalized version (for example
`pyfortinet-0.0.3rc1-py3-none-any.whl`).

Final releases also get:

```bash
uv run invoke lint --all-files   # pre-commit hooks; installing them needs network the first time
uv run invoke docs               # strict docs build; needs Python 3.11+
uv run --python 3.9 invoke test  # Python 3.9 is still the supported minimum
```

- **Lab tests** (`uv run invoke lab-test`) need `private/lab-config.yml` and a reachable
  FortiManager, which usually exist only on the user's machine. Ask the user whether they have run
  them, and don't try to run them from a cloud session.
- **Baseline lab tests** (`--baseline`) install configuration to devices. Never run them unless
  the user explicitly asks for that run.

Report failures as they are, with the relevant output. A failure blocks the tag unless the user
decides to ship anyway. Don't quietly fix unrelated problems inside a release commit; mention them
instead.

### 4. Draft release notes

Gather what changed since the comparison point. For a pre-release, compare against the previous
tag. For a final release, compare against the previous final so the notes cover the whole cycle.

```bash
git log --no-merges --format='%h %s' PREV_TAG..HEAD
gh api 'repos/realvitya/pyfortinet/pulls?state=closed&base=master&per_page=100' \
  --jq '.[] | select(.merged_at != null) | [.number, .merged_at, .title] | @tsv'
```

Commit subjects are often terse, so read the diffs (`git diff PREV_TAG..HEAD -- pyfortinet/`) to
find what a library user would notice. Follow the structure of the v0.0.2 release:

```markdown
# pyfortinet vX.Y.Z

One or two sentences on what this release is about.

## Added
- New models, client features and options, named by their public class or argument.

## Fixed
- User-visible bugs, described by symptom.

## Changed
- Behavior, defaults, docs or dependency changes users should know about.

## Upgrade notes
- Renames, removals, changed defaults, Python support. Leave this section out if there are none.

**Full changelog:** [PREV_TAG…vX.Y.Z](https://github.com/realvitya/pyfortinet/compare/PREV_TAG...vX.Y.Z)
```

Write for people who use the library: no commit hashes, and no internal refactors, test changes or
CI changes unless they affect users. Drop empty sections. For a pre-release, title it
`# pyfortinet vX.Y.Z-preN` and add a line saying it is a pre-release for testing.

Save the draft to `private/release-notes/<tag>.md` (`private/` is git-ignored) and show it to the
user for edits.

### 5. Commit the version bump

Commit the version change on the current working branch with a message like
`release: v0.0.3-pre1`, and push that branch. If the branch isn't `master`, the change has to reach
`master` (usually through a PR the user merges) before tagging. Say this plainly, and open a PR only
if the user asks.

### 6. Tag and create the GitHub release (needs explicit go-ahead)

Before asking, confirm the target commit is on `origin/master` and has the matching version:

```bash
git show origin/master:pyfortinet/__init__.py | grep __version__
git rev-parse origin/master
```

Then ask the user to approve this exact step, naming the tag and the commit. For a pre-release,
also ask whether they want a GitHub pre-release or only a tag (earlier stages were tag-only).

To create the tag and the release together on the server:

```bash
gh api repos/realvitya/pyfortinet/releases \
  -f tag_name=vX.Y.Z-preN -f target_commitish=FULL_SHA -f name=vX.Y.Z-preN \
  -F prerelease=true -F body=@private/release-notes/vX.Y.Z-preN.md
```

Use `-F prerelease=false` for a final release. For a tag only, run
`git tag vX.Y.Z-preN FULL_SHA && git push origin vX.Y.Z-preN`. If the session's git proxy refuses
the tag push, create the tag through the API with `POST repos/realvitya/pyfortinet/git/refs`, using
`-f ref=refs/tags/<tag>` and `-f sha=FULL_SHA`.

Don't move or delete a pushed tag. If a stage turns out wrong, cut the next stage instead.

### 7. Publish to TestPyPI and PyPI (needs explicit go-ahead for each)

A version can be uploaded to PyPI only once. Even after deletion, that version number can never be
reused, so ask before each upload. Publish to TestPyPI first:

```bash
gh api -X POST repos/realvitya/pyfortinet/actions/workflows/publish-test-pypi.yml/dispatches -f ref=vX.Y.Z-preN
gh api 'repos/realvitya/pyfortinet/actions/workflows/publish-test-pypi.yml/runs?per_page=3' \
  --jq '.workflow_runs[] | [.id, .head_branch, .status, .conclusion, .html_url] | @tsv'
```

Give the user the run URL. The `release` environment may need their approval on GitHub. If the
dispatch call is refused, point them to the workflow page
(`https://github.com/realvitya/pyfortinet/actions/workflows/publish-test-pypi.yml`) to run it from
the tag with "Run workflow".

Once it succeeds, they can check the install. TestPyPI may be blocked by a cloud session's network
policy; if so, the user runs this on their machine:

```bash
uv pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ "pyfortinet==X.Y.ZrcN"
```

Then dispatch `publish-pypi.yml` the same way. For pre-releases, ask whether to publish them to
PyPI at all. It is safe, because pip installs a pre-release only when asked, but it is the user's
call.

### 8. Wrap up

Report the version, the tag and commit, the release URL, the workflow runs and their results, and
any checks that were skipped or failed. Suggest the next stage, for example: "next: `-pre2`, or the
final `vX.Y.Z` once lab tests pass".
