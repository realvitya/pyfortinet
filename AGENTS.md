# AGENTS.md

Guidance for coding agents (Claude Code, Codex, ...) working in this repository.

## Project overview

pyfortinet is a Python library for the **FortiManager (FMG) JSON-RPC API**. Callers work with
Pydantic models (addresses, services, policies, devices, ...) instead of hand-built JSON-RPC
payloads; the library handles login/logout, request construction, ADOM workspace locking, task
polling and typed GET responses. It ships a synchronous client (`FMG`, on `requests`) and an
asynchronous client (`AsyncFMG`, on optional `aiohttp`) with the same object API.

- Package: `pyfortinet` (Flit build, MIT, version in `pyfortinet/__init__.py`), published on PyPI.
- Python: **3.11 minimum**, the oldest maintained CPython branch (end of life 2027-10-01). Policy and the
  checklist for raising it: "Supported Python versions" in `docs/developer_guide/index.md`. CI tests
  3.11-3.14; when the minimum is raised or a new CPython is added, update the `python-version` matrix in
  `.github/workflows/tests.yml` with `requires-python` and the classifiers (`test_tests_workflow.py` checks).
- Docs site: <https://realvitya.github.io/pyfortinet/> (sources in `docs/`, built with Zensical).
- Default branch: `master`.
- Branches: open a new branch only when working on a specific issue or feature, and name it after that work
  (e.g. `feature/cli-20`, `fix/task-warning-state`). Otherwise stay on the current branch; do not create
  randomly named branches.

Not implemented yet (stated in the README): direct FortiGate connections, token/API-key/SAML
authentication, workflow-mode session approval. See [Roadmap](#roadmap).

## Commands

Use `uv`. All commands run from the repository root.

```bash
uv sync --locked                     # install project + dev group (editable)
uv run pytest                        # offline suite: tests/unit + tests/transport (~2300 tests, seconds)
uv run pytest tests/unit/firewall    # one domain
uv run pytest tests/unit/client/test_batch_requests.py -k name
uv run ruff check pyfortinet tests
uv run ruff format --check pyfortinet tests
uv run invoke --list                 # test, lab-test, lint, docs, docs-serve, build, clean
uv run invoke docs                   # generate API reference + `zensical build --strict`
uv run --isolated --python 3.14 pytest  # offline suite on another interpreter, .venv untouched
uv build                             # local package build (does not publish)
```

- `ruff check` and `ruff format --check` are clean across `pyfortinet` and `tests`; keep them clean.
  The ruff hook `rev` in `.pre-commit-config.yaml` matches the ruff version in `uv.lock`; bump them together.
- CI: `.github/workflows/tests.yml` runs `uv sync --locked` + `uv run invoke test` on Python 3.11, 3.12, 3.13 and
  3.14, and `uv run invoke lint --all-files` (every pre-commit hook) once, on pushes to `master` and on pull
  requests. It never runs `tests/lab`.
  Both workflows pin uv 0.13.12 via `astral-sh/setup-uv@v10.4.1`; bump them together (`test_tests_workflow.py`).
- `pre-commit` (`uv run invoke lint`) also runs pymarkdown (MD line length 120), detect-secrets
  and relint. Markdown files, including this one, must keep lines <= 120 characters (table rows are exempt).
- Use `uv sync` (not `--locked`) only when intentionally changing dependencies, and commit
  `uv.lock`. Keep `[project.optional-dependencies].dev` and `[dependency-groups].dev` identical.
- Dependency upgrades (`uv lock --upgrade`): every locked package must support Python 3.11.0 and install
  from wheels on Windows and Linux, with one version per package (no `resolution-markers` in `uv.lock`).
  Hold back releases that need a newer Python with `[tool.uv] constraint-dependencies` (now
  `pymdown-extensions<13`); pre-commit hooks too (relint stays on 3.3.x). Procedure and platform check:
  "Update dependencies" in `docs/developer_guide/index.md`.

### Live lab tests: never run without explicit permission

`tests/lab/` talks to a real FortiManager using `private/lab-config.yml` (gitignored, not present in
cloud sessions). These tests create/delete objects, and `--run-baseline-tests` installs configuration
on FortiGates. Do not run `invoke lab-test` or `pytest tests/lab` unless the user explicitly asks
for that run. Plain `uv run pytest` never selects them. Writing new lab tests is fine; they can be
collected offline with `--collect-only --lab_config nonexistent.yml`.

## Architecture

```text
pyfortinet/
  __init__.py          # exports FMG, AsyncFMG, FMGBase, AsyncFMGBase, *Response, FMGSettings
  settings.py          # FMGSettings (pydantic-settings): URL, creds, adom, verify, timeout, retry, discard flags
  exceptions.py        # FMGException hierarchy
  fmg_api/
    __init__.py        # FMGBaseObject / FMGObject / FMGExecObject: model base classes, URL building
    fmgbase.py         # FMGBase: low-level dict client, auth, decorators, FMGResponse, FMGLockContext
    async_fmgbase.py   # AsyncFMGBase: async mirror of fmgbase.py
    fmg.py             # FMG(FMGBase): high-level object API (get/add/update/set/delete/clone/exec/refresh)
    async_fmg.py       # AsyncFMG(AsyncFMGBase): async mirror of fmg.py
    _requests.py       # pure request builders shared by sync/async (prepare_get, prepare_batch, ...)
    _responses.py      # pure JSON-RPC envelope parsing (rpc_result, login_token, workspace_mode)
    _resilience.py     # HTTP transport with timeouts/retries (pyresilience) for requests and aiohttp
    _tasks.py          # task-id extraction and terminal states
    error_table.py     # FMG status code -> exception class / message (API_ERRORS)
    common.py          # Scope, F filter DSL (F(name__like="x%") & ~F(...)), text_to_filter
    firewall/          # Address, AddressGroup, Service*, VIP, IPPool*, Proxy*, ProfileGroup, ...
    dvmdb.py dvmcmd.py # devices, VDOMs, ADOMs; device add/delete tasks
    policy.py          # PolicyPackage, Policy
    dynamic.py         # normalized interfaces and mappings
    system.py          # device-level interface/zone/admin (+ _system_interface.py field set)
    securityconsole.py # InstallDeviceTask
    task.py            # Task / TaskLine models
```

### Layers

1. **Low-level clients** (`FMGBase` / `AsyncFMGBase`) accept raw dicts (`{"url": ..., "data": ...}`)
   and return `FMGResponse` / `AsyncFMGResponse`. Methods are wrapped by decorators, outermost first:
   `@error_handling` (returns a failed response instead of raising when `raise_on_error=False`),
   `@auth_required` (re-login once on auth errors), `@lock` (on lock-required errors, lock the ADOM
   parsed from the URL or object scope and retry).
2. **High-level clients** (`FMG` / `AsyncFMG`) accept model classes (collection GET), model instances
   (item operations / filters) or dicts (passed through to the base). GET results become models bound
   to the client (`obj._fmg`) with the request scope retained, so `obj.update()`, `.refresh()`,
   `.delete()` work. `async with FMG(...) as fmg` yields a separate `AsyncFMG`.
3. **Models** subclass `FMGObject` (config resources) or `FMGExecObject` (exec/task operations).
   - `_url` template, e.g. `/pm/config/{scope}/obj/firewall/address/{address}`.
   - `_master_keys` is a **dict** mapping URL placeholder -> model field (`{"address": "name"}`).
   - `get_url(method=...)` is a method; `{scope}` becomes `global` or `adom/<name>`. A trailing
     unresolved selector is dropped for get/add/set/update; a missing required one raises `FMGInvalidURL`.
   - `fmg_scope` set explicitly on an object beats the `scope=` argument, which beats `settings.adom`.
   - `_version` is descriptive only; it does not gate firmware.
4. **Workspace**: `FMGLockContext` (`fmg.lock`) detects workspace mode per ADOM, locks/unlocks,
   commits on `close()` unless `discard_on_close`; `discard_on_error=True` by default.
   `fmg.lock_adom(...)` is an explicit context manager. Global Database rules are in
   `docs/developer_guide/workspace_verification.md`.

### Behavioral contracts (tests enforce these)

- GET of an absent object is a **successful empty result** (`success=True`, `.data == []`,
  `.first() is None`), never an error. Permission/transport/malformed errors stay errors.
- `response.success` / `bool(response)` = request success, not object presence.
- Writes serialize with `model_dump(by_alias=True, exclude_none=True)`. `None` = omitted from payload;
  `[]` = explicitly sent. Do not inject defaults into partial updates.
- Batch writes take a nonempty list of all-dicts or all-models (`prepare_batch`).
- Transport retries apply to read requests only.

## Coding conventions

- **Sync/async parity is mandatory.** Any behavior change in `fmgbase.py`/`fmg.py` must be mirrored in
  `async_fmgbase.py`/`async_fmg.py`. Put shared logic into the pure helper modules (`_requests.py`,
  `_responses.py`, `_tasks.py`) rather than duplicating it.
- Minimum Python 3.11: no 3.12+ syntax (PEP 695 `type` aliases or generic class syntax). `from __future__`
  is not used.
- Modern annotations, enforced by Ruff's pyupgrade rules for the `py311` target: `X | None`, `A | B`,
  `list[str]`, `dict[str, Any]`, `type[X]`, `typing.Self`. `Union[...]` remains only where a member is a
  quoted forward reference (`Union[str, "ServiceGroup"]`).
- Line length 120, double quotes, Google-style docstrings with short runnable examples (docstrings are
  rendered into the API reference by mkdocstrings).
- Model fields: almost always `... | None = None` so collection GETs, partial replies and partial
  updates work. Accept both spellings and serialize the API one:

  ```python
  display_name: str | None = Field(
      None, validation_alias=AliasChoices("display-name", "display_name"), serialization_alias="display-name"
  )
  ```

- URL-only fields and response metadata use `Field(..., exclude=True)` so they never reach payloads.
- If a model has a field named after a builtin (`list`, `type`, `filter`, ...), annotate other fields
  with `builtins.list[...]` etc. Python 3.14 deferred annotations otherwise break import;
  `tests/unit/common/test_model_annotations.py` rebuilds every model to catch this.
- Firewall package: export public classes via the explicit `__all__` in `firewall/__init__.py`;
  shared value normalization lives in `firewall/_values.py`, literal choice types in `firewall/types.py`.
- New exceptions subclass `FMGException`; map new FMG status codes in `error_table.py`.
- Field definitions should come from Fortinet's schema/API reference for a named firmware. Record the
  source and what was or was not verified on a device. Do not claim runtime support because a model
  validates locally. Frozen schema references live in `tests/unit/fixtures/*.json`.
- Full model-authoring guide: `docs/developer_guide/fmg_api_objects.md`.

## Testing conventions

- Offline tests live in `tests/unit/<domain>/`, mirroring the package. Unit tests must not touch the
  network or read the lab config.
- `tests/unit/conftest.py` provides `client` (parametrized over `FMG` and `AsyncFMG`, pre-authenticated),
  `post` (mocks `client._post`; set `post.return_value` to the JSON-RPC result dict) and `resolve()`
  (awaits async results). Write a test once and it runs against both clients:

  ```python
  def test_example(client, post):
      post.return_value = {"data": [{"name": "a"}], "status": {"code": 0}}
      result = resolve(client.get(Address))
      assert post.call_args.kwargs["request"]["params"][0]["url"] == "/pm/config/adom/root/obj/firewall/address"
  ```

- `tests/transport/` uses loopback sockets to test real HTTP timeouts.
- `.run/*.run.xml` are shared PyCharm configs. `tests/unit/common/test_run_configurations.py` fails if a
  config targets a path that no longer exists. When renaming or deleting test files, update `.run/` too.
  Adding a config for a new test module is welcome (copy a sibling file).
- Lab tests: request the `lab` (high-level) or `base_lab` (low-level) fixture, create objects through
  `lab.object(Model, "label", ...)` or `reserve(url)` **before** writing, register parents before
  children, never adopt pre-existing objects. See `docs/developer_guide/testing.md`.

## Documentation

- User guide: `docs/user_guide/` (workflows with high-level objects). Developer guide:
  `docs/developer_guide/`. Navigation is in `mkdocs.yml` (Zensical reads it); add new pages to `nav`.
- `docs/reference/` is generated by `docs/gen_ref_pages.py` and gitignored. Do not edit it.
- README intro between the `--8<--` markers is included into `docs/index.md`.
- When public behavior changes, update docstrings, user guide examples and developer notes together.
- Docs deploy to GitHub Pages from `master` via `.github/workflows/deploy-docs.yml`; PyPI publishing is a
  manual workflow. Do not trigger either. `.github/workflows/tests.yml` only tests and lints (see Commands).

## Roadmap

Open GitHub issues the user intends to complete (check the issue for current details first):

- **#11 High-level helpers in a parent class** (e.g. `create_or_update()`). The `FMG(FMGBase)` split
  already exists in `fmg.py`/`fmgbase.py`; add helpers to both `FMG` and `AsyncFMG`.
- **#12 Multi-request (batch) responses** (e.g. a `MultiResponse`). Start at `prepare_batch`,
  `rpc_result` (returns a list for more than one result), `FMGResponse`, and
  `tests/unit/client/test_batch_requests.py`.
- **#13 Cloud / SSO / API-key authentication.** `FMGBase.open()` / `_get_token()` (TODO there) and
  `FMGSettings`. FMG API-key admins authenticate with an `Authorization: Bearer` header instead of a
  login session, so logout and token refresh behave differently.
- **#14 Per-object workspace locks** (policy packages, devices) instead of whole-ADOM locks.
  `FMGLockContext`, the `lock` decorator, `lock_adom()`.
- **#15 Per-model default field sets for GET** (`fmg.get(Model, field_set="min")`). `prepare_get(fields=...)`
  in `_requests.py` and the `FMG.get` / `AsyncFMG.get` signatures.
- **#16 Error messages with hints** (e.g. "Invalid URL" usually means an unresolved URL variable).
  `error_table.py`, `rpc_result`, the exception classes.
- **#19 Schema JSON -> Pydantic model generator.** The `syntax` GET option returns table schemas; a frozen
  sample is `tests/unit/fixtures/system_device_schema.json`. Output should follow the model conventions above.
- **#20 CLI** (e.g. `pyfmg get device -f "name like sitea-%" --brief`, table output). `typer` is already a
  runtime dependency and `rich` an optional one; `[project.scripts]` in `pyproject.toml` has a commented
  placeholder.

Also visible in the code: many `# TODO: Define the X class` reference fields in `policy.py`, `system.py`
and `dynamic.py` are still plain `str`/`list[str]`, and `pm_config_cli.py` is an empty stub.

### Planned: FortiGate (FGT) API library

The user plans a FortiGate client that mirrors the FMG design. Nothing exists yet. Intended direction,
to be confirmed with the user before large structural work:

- New subpackage `pyfortinet/fgt_api/` alongside `fmg_api/`, with the same layering: `FGTSettings`,
  low-level `FGTBase`/`AsyncFGTBase`, high-level `FGT`/`AsyncFGT`, `FGTObject` model base, pure
  request/response helpers, tests under `tests/unit/fgt/...`, and a matching user/developer guide section.
- Key differences from FMG to design around (verify against the FortiOS REST API reference for the target
  firmware): plain REST, not JSON-RPC (`GET`/`POST`/`PUT`/`DELETE` on `/api/v2/cmdb/<path>[/<mkey>]` for
  config, `/api/v2/monitor/...` for status and actions); API-token auth via `Authorization: Bearer`;
  `vdom` query parameter instead of ADOM scope; no workspace/locking; filtering via `filter=` query
  strings (`==`, `!=`, `=@`, ...), so the `F` DSL needs an FGT-specific generator; response envelope with
  `status`, `http_status`, `results`, `error` codes.
- CMDB paths and field names largely match FortiOS CLI tables and FMG's `/pm/config/.../obj/<path>`
  objects. Consider sharing field definitions between FMG and FGT models (e.g. a common field mixin, as
  `system.py` already does with `_system_interface.InterfaceFields`) while keeping FMG-only parts such as
  `dynamic_mapping` and scope handling out of the FGT side. Move genuinely shared code out of `fmg_api`
  only when the second user exists, and keep existing public import paths working.
- Keep `pyfortinet/__init__.py` exports and the FMG API backward compatible.

## FMG API references

Useful examples and how-tos when a request shape is unclear:

- <https://how-to-fortimanager-api.readthedocs.io/en/latest/>
- <https://docs.fortinet.com/document/fortimanager/7.6.0/api-best-practices/889159/best-practices>

## Safety and hygiene

- Never commit credentials, lab configs, real hostnames or customer data. `private/`, `lab-config.yml`
  and `.relint.yml` are gitignored; detect-secrets runs in pre-commit (`verysecret` is the allowed
  placeholder).
- Use `example.invalid` / RFC 5737 addresses (`192.0.2.0/24`) in tests and docs.
- TLS verification defaults to on; keep it that way in examples.
