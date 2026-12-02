# Developer guide

This guide covers contributing models, maintaining the clients, and verifying changes.
For application examples, start with the [user guide](../user_guide/quickstart.md).

## Set up a development environment

Fork and clone the repository, then run these commands from its root:

```shell
git clone https://github.com/YOURFORK/pyfortinet.git
cd pyfortinet
uv sync --locked
uv run pytest tests/unit
uv run invoke --list
```

uv installs the project in editable mode and includes the default development dependency group.
Use `uv sync` when intentionally changing dependencies and include the updated `uv.lock`.
Keep the published `dev` extra and development dependency group aligned.

The Flit build backend and pip development extra are also supported:

```shell
python -m pip install -e ".[dev]"
```

Follow the existing module structure and keep synchronous and asynchronous behavior consistent.

### Supported Python versions

pyfortinet supports the CPython branches that still receive upstream bug or security fixes.
The minimum is **Python 3.11**, the oldest maintained branch as of December 2026: Python 3.9
reached end of life on 2025-10-31 and Python 3.10 on 2026-10-01. Python 3.11 is scheduled to
reach end of life on 2027-10-01; raise the minimum after that date. The `Tests` workflow
(`.github/workflows/tests.yml`) runs the offline suite on every supported version, currently
Python 3.11, 3.12, 3.13, and 3.14. See the
[Python release status](https://devguide.python.org/versions/) page.

When raising the minimum, update these together:

- `requires-python`, the version classifiers, and Ruff's `target-version` in `pyproject.toml`
- the `python-version` matrix in `.github/workflows/tests.yml`: remove the dropped version
- the `uv.lock` file, regenerated with `uv lock`
- holdbacks for the old minimum: `[tool.uv] constraint-dependencies` in `pyproject.toml` and the
  relint revision in `.pre-commit-config.yaml` (see "Update dependencies" below)
- the Python requirement in `README.md`, `docs/user_guide/installation.md`, and
  `docs/user_guide/quickstart.md`
- any version notes in this guide

Then apply Ruff's pyupgrade fixes for the new target and run the offline suite on the new minimum
and the newest supported version without changing the project environment:

```shell
uv run --isolated --python 3.11 pytest
uv run --isolated --python 3.14 pytest
```

When a new CPython version is released, add it to the workflow matrix together with its version
classifier. `tests/unit/common/test_tests_workflow.py` fails if the matrix, the classifiers, and the
`requires-python` minimum disagree.

Dropping Python 3.9 and 3.10 removed the interpreter-specific dependency holdbacks recorded in the
November 2026 Dependabot review, such as Requests 2.32.5, aiohttp 3.13.5, urllib3 2.6.3, and
filelock 3.19.1 and 4.1.0. The lockfile now resolves a single version of each package. That review
found none of its 66 alert ranges matching the Python 3.11 resolution, which was unchanged by the
version bump. This describes that review's alerts, not a guarantee against other vulnerabilities.
See the [repository Dependabot alerts](https://github.com/realvitya/pyfortinet/security/dependabot).

### Update dependencies

Locked packages use the newest release that installs on every supported Python version, from 3.11.0
on, and on both Windows and Linux. Upgrade the lockfile and the environment together:

```shell
uv lock --upgrade
uv sync --locked
```

If the newest release of a package excludes part of the supported range, uv can lock two versions
of it and list `resolution-markers` at the top of `uv.lock`. Keep one version per package instead:
add the package to `[tool.uv] constraint-dependencies` in `pyproject.toml`, with a comment naming
the release and its Python requirement. For example, pymdown-extensions 13 requires Python 3.11.5
or later, so the lockfile keeps 12.3. These constraints shape `uv.lock` only, not the published
package metadata. Upper bounds in `pyproject.toml`, such as `ruamel.yaml~=0.18` or `zensical<0.2`,
can also hold a package back. Before raising or removing one, read the new release's changelog
and run the offline suite against it. pyresilience has no upper bound:
`tests/unit/client/test_transport_resilience.py` exercises its real retry policy, and the suite
passes with pyresilience 0.4.0 through 0.5.1. Releases before 0.4.0 lack `RetryConfig(ignore_on=...)`.

The workflows pin one exact uv version and one `astral-sh/setup-uv` release. Bump both together
in every workflow; `tests/unit/common/test_tests_workflow.py` fails if the pins differ. uv 0.13
writes lockfile revision 5, which older uv releases (checked back to 0.9.8) still read.

Check that every locked package installs from wheels on both platforms. Only pytest-dependency,
a pure-Python test plugin published as a source distribution, is exempt:

```shell
for platform in x86_64-pc-windows-msvc x86_64-manylinux_2_28; do
  uv export --frozen --no-hashes --all-extras --all-groups --no-emit-project |
    uv pip compile - --python-platform "$platform" --python-version 3.11 \
      --only-binary :all: --no-binary pytest-dependency --quiet || echo "FAILED: $platform"
done
```

Also update the hook revisions in `.pre-commit-config.yaml`. Keep the ruff `rev` equal to the ruff
version in `uv.lock`, and keep each hook on a release that supports Python 3.11: relint stays on
3.3.1 because relint 3.4 and later require Python 3.12. Then run the offline suite,
`uv run invoke lint`, and `uv run invoke docs`.

## Verify changes

Run focused unit tests during development. For client behavior changes, run the unit suite;
for HTTP timeout or transport changes, also run the loopback transport tests:

```shell
uv run pytest tests/unit
uv run pytest tests/transport
```

Check changed Python files with `uv run ruff check <files>` and
`uv run ruff format --check <files>`. For broader checks, use
`uv run pre-commit run --files <files>` and inspect any changes made by hooks.

Default `uv run pytest` and `uv run invoke test` select offline checks. Selecting `tests`
explicitly also includes live tests. Read the [testing guide](testing.md) and
[lab setup guide](lab_setup.md) before an authorized live run.

### Continuous integration

The **Tests** workflow (`.github/workflows/tests.yml`) runs on pushes to `master` and on pull requests.
It has two jobs:

- **Offline tests**: for each supported Python version, runs `uv sync --locked`, then `uv run invoke test`.
  It runs only the offline unit and loopback transport suites. CI never runs lab tests, which need a
  FortiManager and `private/lab-config.yml`; run authorized lab checks locally.
- **Lint**: on Python 3.13, runs `uv sync --locked`, then `uv run invoke lint --all-files`, which runs every
  hook in `.pre-commit-config.yaml` on all tracked files. A hook that rewrites files, such as
  `end-of-file-fixer`, fails the job. Run the same command locally before pushing and commit any changes it
  makes.

A newer push to a pull request cancels its superseded run.

## Preview and build documentation

```shell
uv run invoke docs-serve
uv run invoke docs
```

Documentation builds use the same supported Python versions as the library. The pip alternative
is `python -m pip install -r docs/requirements.txt`.

The Invoke tasks first run the independent `docs/gen_ref_pages.py` generator, then invoke
`zensical serve` or `zensical build --strict`. Run them from the repository root.
The generator writes ignored Markdown under `docs/reference/`, preserves the published module
paths and identifiers, and removes stale generated pages after source files are renamed or removed.
It refuses to overwrite Markdown it does not own. Restart `docs-serve` after adding, renaming, or
removing source modules so the generated page list and navigation are refreshed.

For a direct build without Invoke:

```shell
uv run python docs/gen_ref_pages.py
uv run zensical build --strict
```

Keep `mkdocs.yml`: Zensical supports that configuration format. This project uses the `modern`
theme variant. The `classic` variant is available for sites that prefer the previous Material
appearance; it is not required for this project.

Both variants share the same HTML structure. Changing the variant does not change page URLs,
API identifiers, Python requirements, or the publishing workflow. The project's custom CSS
still applies, but check desktop and mobile layouts after theme changes or upgrades because
visual styling can differ. See the [Zensical theme variant guidance](https://zensical.org/docs/compatibility/mkdocs/migration/#theme-variant).

Search, cross-references, section indexes, and literate navigation use Zensical's compatibility
implementations; `gen-files` is no longer used.
The old Invoke task names `mkdocs` and `mkdocs-serve` remain aliases. The old
`--push-to-github` flag is removed; local documentation commands do not deploy.

### GitHub Pages

The documentation workflow builds source on Python 3.11 and validates pull requests. Pushes to
`master`, and manual runs selecting `master`, publish the generated `site/` contents to the
`gh-pages` branch. Pull requests and manual runs on other branches only build and test; they
cannot execute the credential or publication steps. Publication preserves the branch history
while replacing obsolete generated files. The publishing action adds `.nojekyll` to bypass Jekyll.

`gh-pages` remains generated output, not a source checkout. GitHub's branch-based Pages workflow
publishes that branch. Keep the `github-pages` environment restricted to `gh-pages`; the source
build job does not enter that environment or deploy an artifact directly from `master`.

Configure the repository before publishing:

1. In **Settings > Pages > Build and deployment**, select **Deploy from a branch**, then
   **gh-pages** and **/(root)**. Do not select **GitHub Actions** for this branch-output workflow.
2. In **Settings > Environments > github-pages**, keep the existing `gh-pages` deployment rule.
3. Create a dedicated SSH deploy key following the
   [publishing action's key setup instructions](https://github.com/peaceiris/actions-gh-pages#%EF%B8%8F-create-ssh-deploy-key).
   Add its public key under **Settings > Deploy keys** with **Allow write access**. Store its
   private key under **Settings > Secrets and variables > Actions > Repository secrets** as
   `DOCS_DEPLOY_KEY`. Keep the key files outside the repository and never include the private key
   in logs or commits. A deploy key grants write access to this repository, not just `gh-pages`;
   repository rules must permit its publishing push.
4. If Actions are restricted, allow `actions/checkout`, `astral-sh/setup-uv`, and
   `peaceiris/actions-gh-pages`. No broader default `GITHUB_TOKEN` write permission is needed.

A deploy key is used because GitHub documents that pushes made with `GITHUB_TOKEN` do not
trigger a Pages build. This workflow makes a normal authenticated push, allowing GitHub's
Pages publisher to deploy from the permitted branch. See
[GitHub's publishing-source documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
Remote Pages settings and credentials are not changed by editing or locally testing this workflow.

### Documentation sources

Maintain both documentation layers:

- User pages explain workflows using high-level objects, prerequisites, and expected results.
- Developer pages explain implementation, testing, schema sources, and verification limits.
- Google-style docstrings describe classes and methods with concise examples. Zensical renders
  the code reference with mkdocstrings; do not maintain a separate copy of the reference.

When public behavior changes, update the relevant examples and docstrings together.
Use the [API object guide](fmg_api_objects.md) to add a model. Keep raw request construction in
implementation or extension examples where it is needed to explain unsupported functionality.

## Build a package locally

```shell
uv build
```

Building does not publish a release. Publishing packages and deploying documentation are separate
maintainer operations.
