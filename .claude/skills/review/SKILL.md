---
name: review
description: Review a PyGithub pull request (or local branch / diff) and decide whether it can be approved or which changes are required. Reviews GitHub API changes (PyGithub classes wrapping endpoints) in depth against the OpenAPI spec and recorded replay data; identifies and highlights architectural changes for a maintainer decision on their direction. Use when asked to review a PR, check a contribution, or decide if a change is ready to merge.
---

# Reviewing PyGithub pull requests

Work through the steps in order; approve only when nothing is left.

Read [ARCHITECTURE.md](../../../ARCHITECTURE.md) first. It defines what correct code, API design, tests and replay data
look like. This skill says what to check and how to judge it; where a step says "check against ARCHITECTURE.md
<section>", every rule of that section applies. Procedures for specific situations are in separate files:

- [replay-data.md](replay-data.md) — telling recorded from made-up replay data.
- [ci-jobs.md](ci-jobs.md) — evaluating the "Check verbs", "Add schemas", "Implement schemas" and "Sort classes" jobs.
- `scripts/` — helper scripts for these procedures, run from the repository root.

A PR can contain two kinds of change, which are reviewed differently (step 2):

- **GitHub API changes** — PyGithub classes and methods wrapping specific GitHub REST API endpoints, built on the
  existing PyGithub architecture. These are **reviewed in depth** (steps 3–11).
- **Architectural changes** — changes to how PyGithub interacts with the GitHub REST API in general. These are
  **identified and highlighted, not reviewed in depth**: the maintainers first decide whether PyGithub should go in that
  direction at all.

## Ground truth

Check every claim about how the GitHub API behaves — in the PR, its description, its tests, or your own review —
against one of two sources:

1. **The GitHub OpenAPI spec** (`api.github.com.json` from `github/rest-api-description`). **Always** consult it for
   every endpoint and schema the PR touches:

   ```bash
   python scripts/openapi.py fetch api.github.com 2022-11-28 openapi.json      # same version as CI
   scripts/get-openapi-path.sh '/repos/{owner}/{repo}/pulls/{pull_number}' < openapi.json | jq '.patch'
   scripts/get-openapi-schema.sh '/components/schemas/pull-request' < openapi.json
   jq '.components.parameters["per-page"]' openapi.json                       # resolve $ref parameters
   ```

   Verify the path and its placeholders, the HTTP verb, path / query / body parameter names, types, enums and which are
   required, response status codes, the response schema per status, property names, types, nullability and
   `required` lists, and the schema names listed in class docstrings. When the REST docs and the spec disagree, the
   spec wins.
2. **Replay data recorded from the real GitHub API.** Anonymisation edits do not change that. Made-up responses —
   hand-written, or recorded responses edited beyond anonymisation — are not ground truth. Classify every replay data
   file the PR adds or changes following [replay-data.md](replay-data.md).

**Not ground truth**: the PR description and the author's claims, code comments, existing PyGithub code (a PR copying
an existing mistake is still wrong), other client libraries, and AI-generated explanations. Use them as hints, then
verify.

**Using ground truth:**

- Everything the PR implements must be backed by the spec or recorded replay data: attributes and their types,
  nullability, parameters, return types, status-code handling. Otherwise ask for evidence (a recording or the spec
  location).
- Tests asserting response content need recorded responses. Made-up responses only cover what the code *sends*.
- When the spec and a recorded response disagree (a `null` where the spec says non-nullable, a property missing from
  the spec, another status code), implement what the spec describes and tolerate what GitHub returns (e.g.
  `T | None`), point out the discrepancy, and suggest reporting it to `github/rest-api-description`.
- Cite the ground truth in findings: the spec path / schema (`/components/schemas/pull-request/properties/…`) or the
  replay data file and line.

## 1. Gather context

```bash
gh pr view <N> -R PyGithub/PyGithub --json title,body,author,files,commits,baseRefName,headRefName,statusCheckRollup
gh pr diff <N> -R PyGithub/PyGithub                     # local branch: git diff origin/main...HEAD
gh pr checks <N> -R PyGithub/PyGithub
gh pr view <N> -R PyGithub/PyGithub --comments          # earlier discussion
```

- Read the linked issue(s). Understand the problem being solved, not just the diff.
- Search for **related / overlapping PRs and issues** (`gh pr list -R PyGithub/PyGithub --search "<keyword>"`,
  `gh issue list … --search`) and reference them. If another PR covers part of this change, ask to drop that part and
  name the PR. If another PR (open or merged) covers all of it, recommend closing "in favour of #N" / "Fixed in #N".
- **Is the change needed at all?** Users may already achieve the goal: lazy objects (`Github(lazy=True)`, `withLazy`)
  avoid requests, `Github(per_page=…)` sets the page size of all `PaginatedList`s, `requests` honours `HTTP(S)_PROXY`,
  the API may not support the parameter at all, or an existing feature or docs example answers the use case. If so,
  point the author to it instead of reviewing the code.
- **Fix the root cause, not the symptom.** Class-specific logic in a general place (e.g. release-by-tag URL handling
  in `Requester`) is a fix at the wrong level; ask where the problem originates (e.g. `GitRelease` using a
  non-canonical lazy URL, a base class like `Variable` not initialised properly).
- **General problems are fixed generally.** A problem affecting most classes (e.g. missing nullable annotations) is
  fixed for all classes, usually via the OpenAPI tooling (`scripts/openapi.py`), not by hand in one class.
- **Semantic questions first.** When a PR changes the meaning of an existing value (e.g. `PaginatedList.totalCount` as
  iterated count vs. GitHub's capped `total_count`), resolve the intended semantics (link related issues) before
  reviewing the implementation.
- Look up every endpoint and schema the PR touches in the spec, and classify each new or changed replay data file
  (see "Ground truth").
- **Find prior art** (ARCHITECTURE.md "Prior art first"): `grep -rn` in `github/` and `tests/` for the same endpoint at
  another level (repo / org / enterprise), similar parameters (`Commit | str`, `Opt[list[…]]`), return shapes
  (`list_item=`, `NonCompletableGithubObject` result classes), streaming / downloads, deprecations, and their tests and
  replay data. Point the author to concrete prior art (file:line or method name).

## 2. Classify the changes: architecture vs. GitHub API

Assign every change to one of two kinds. The question is not which file is touched, but whether the change alters how
PyGithub talks to the GitHub REST API **in general**, or wraps **specific endpoints** using the existing mechanisms.

**GitHub API changes** — reviewed in depth in steps 3–11:

- New or changed PyGithub classes in `github/<Class>.py` wrapping endpoints or OpenAPI schemas: attributes,
  properties, `_initAttributes` / `_useAttributes`, methods calling endpoints, docstrings.
- Their deprecations, breaking changes and `doc/changes.rst` entries; their tests, replay data and `doc/examples/`.
- Endpoint-specific constants (e.g. a media type in `github/Consts.py` used by one method).
- Bulk changes produced by the **existing** OpenAPI tooling (`scripts/openapi.py apply …`).
- A new member of an existing shared base class (e.g. another `…Advisory(AdvisoryBase)`); flag it if in doubt.

**Architectural changes** — identified and highlighted, not reviewed in depth:

- The HTTP layer: `Requester` (request encoding, headers sent with every request incl. API version / media types,
  redirects, retries, rate limits, timeouts, connection pooling, streaming, base URL / host handling).
- The object model: `GithubObject`, `CompletableGithubObject`, `NonCompletableGithubObject`, `Attribute`, lazy loading
  and completion, `NotSet` / `Opt`, `PaginatedList`, the `GithubException` hierarchy and status-code mapping.
- **Sub-class relations between PyGithub classes**: one class deriving from another (`CommitSearchResult(Commit)`,
  `SubIssue(Issue)`), a new shared base class, or changing / removing a relation. This decides how schemas map onto
  classes, `isinstance` semantics, which attributes and methods are inherited (and whether they are valid for the
  schema and URL), completion behaviour, and what later base-class changes affect.
- Entry points and authentication: `Github` / `GithubIntegration` options, `Auth` classes, `GithubRetry`, and their
  pickling.
- Dependencies and packaging: runtime dependencies, extras, supported Python versions, `pyproject.toml`,
  `requirements/*.txt`, package layout, generated code, async support.
- Tooling and infrastructure: `scripts/openapi.py`, `scripts/sort_class.py`, CI workflows, pre-commit configuration,
  the test framework (`tests/Framework.py`, replay mechanism), doc build.
- The conventions themselves: ARCHITECTURE.md, or a new pattern applied across all classes, even when every edit is in
  a class file.
- Grey zones count as architectural: a `Requester` capability added for one endpoint (the class method itself is an
  API change), class-specific logic in a general place, and small bug fixes in the general layer.

**Do not review architectural changes in depth**: no line-level findings, no suggestion blocks, no test-mutation
checks on that code. Instead, prepare for each one:

1. **What changes** — components touched, behaviour before vs. after, in plain words.
2. **Who is affected** — every request / class, or only users opting in.
3. **Implications** visible from the diff: backward compatibility (changed defaults, behaviour, exceptions; need for a
   major release); whether today's behaviour stays the default or every request changes (and all replay data with
   it); dependencies and Python versions; maintenance cost and duplication (e.g. sync / async); `Requester` specifics
   (bypassing `__requestEncode` / `__requestRaw` and their error handling, rate-limit headers and retries; code
   guarded by `__connection_lock`; risky optimisations of correct-but-slow code); pickling of `Github`, `Requester`,
   `PaginatedList` or `Auth`; effects on tooling, CI and replay data.
4. **Alternatives** — existing features (step 1), a smaller or opt-in variant, a class-level fix.
5. **Prior discussion** — linked issues, earlier PRs, maintainer comments. If a maintainer already decided the
   direction, cite the decision; the in-depth review of that code is then a separate task, done only when the user
   asks for it.
6. **Question for the maintainers** — the concrete decision needed (e.g. "Should PyGithub send an API version header
   with every request, and with which default?", "Should `CommitSearchResult` derive from `Commit`, or implement the
   `commit-search-result-item` schema separately?").

You may suggest an architectural direction yourself (e.g. a shared base class for new classes with largely
duplicated attributes, or dropping a relation the PR introduces). Present it as a suggestion to the maintainers with
its trade-offs; do not ask the contributor to implement it before the maintainers decide.

Then continue by PR type:

- **Pure GitHub API PR**: steps 3–11 for everything.
- **Pure architectural PR**: skip the in-depth steps; only point out blockers that need no direction decision (CI
  cannot run, duplicate PR, unrelated changes), then write the review (step 12).
- **Mixed PR**: review the API part in depth, highlight the architectural part, and propose a split (step 3) — or, if
  the API change does not need the architectural change, a rewrite using the existing architecture.

## 3. Scope and hygiene

**One PR, one scope.** Name the distinct concerns in the PR (e.g. a new endpoint + a `Requester` fix + a docs
improvement + a dependency bump) and propose a split:

- Independent concerns → separate PRs against `main`.
- A concern building on another (a `Requester` streaming capability, then `GitReleaseAsset.download_asset` using it; a
  deprecation, then the breaking change) → **stacked** PRs: the dependent PR's base branch is the branch it builds on.
  When that is impossible (both branches in a fork), the dependent PR targets `main`, states "Depends on #N", is
  reviewed on its own commits only, and is merged after #N.
- Architectural changes (step 2) are always a concern of their own, with the API PR stacked on top when it needs them.

Request removal of anything the PR's purpose does not need:

- Unrelated formatting, whitespace, re-quoted comments, broken license-header alignment, added blank lines.
- Unrelated functional changes — ask "Is this related to …?" and move them to a separate PR.
- Changes to unrelated method signatures / typing; dependency or tool version bumps that are not the point of the PR.
- Modified shared files that should be reverted (e.g. `tests/ReplayData/<Class>.setUp.txt`).
- `Copyright …` lines added to the license header: they are generated at release time; contributors do not add them.
- Leftovers: `print(...)`, `# TODO`, stub methods with `pass`, placeholder comments, a bare `return` at the end of a
  function, empty `if TYPE_CHECKING: pass`, unused imports, committed artifacts (`pytest.xml`, coverage files).
- Redundant methods equivalent to a combination of existing ones (`Repository.update_ruleset(id, …)` ≡
  `Repository.get_ruleset(id).edit(…)` when `get_ruleset` is lazy).
- **Generated contributions** (AI-written code, bulk docstring changes, tool-driven refactorings): ask "Is this
  auto-generated or hand-crafted?" and for the commands to reproduce it. Check extra carefully for wrong license
  headers, invented API parameters, mocked tests and claims about response fields without ground truth.

## 4. API design

Check against ARCHITECTURE.md "API Design Conventions" (prior art, where a method belongs, method names, arguments,
return values, consistency), comparing with the prior art from step 1. In addition:

- **Parameters match the spec**: remove parameters the endpoint does not define (and `per_page`, which is global), add
  missing spec parameters while touching the method, and match names, types and required-ness.
- **Attributes match the response schema**: names, types and nullability (see "Ground truth" for discrepancies).
- **Nested objects** get a dedicated class implementing their schema (bootstrap with
  `python scripts/openapi.py create class …`, see the `openapi` skill), listed in the class docstring.
- `Opt[NamedUser | str]` rather than `NamedUser | Opt[str]`.
- **No restricted enum values**: flag any new code that restricts a parameter to a hard-coded list of allowed values
  (`assert state in ["open", "closed"]`, `allowed_states = [...]`, `Literal[...]` checks at runtime). Existing code
  still does this in places; that is not prior art to follow.
- **GraphQL-backed methods** follow `Repository.get_discussions`: the caller can pass the GraphQL schema of returned
  objects (`…_graphql_schema: str = "…"`); the fields needed to construct the REST `url` (e.g. `number`) are always
  included so objects can be completed via REST; GraphQL's HTML `url` becomes `html_url`; all arguments of the field
  are supported (e.g. `orderBy`). Tests cover an empty schema, a custom schema, and completing a returned object.
- **Defaults keep current behaviour**: a new parameter of an existing method defaults to `NotSet` (nothing sent).
- **Keyword-only internal / trailing arguments** (e.g. `requester`) go after `*`, so public arguments can be added
  before them; `:param:` docs follow the signature order.
- **Accurate messages**: exception and log messages describe the actual situation.
- **Generality**: when the PR fixes one occurrence of a pattern, `grep` for the others and ask to fix all.
- **Status codes (interim)**: until the reworked, accept new code that uses `requestJson` +
  `return status == …` like existing code, and do not ask for alternatives; this keeps it findable for the rework. This
  overrides the `status == 204` rule in ARCHITECTURE.md "Return values". If the PR adds such a method, mention in the
  review that it will be covered by the rework.

## 5. Backward compatibility

Check against ARCHITECTURE.md "Backward compatibility" and "Deprecations".

- **Find every break**: for each changed public signature, property, return type and default, ask "does existing user
  code still run and behave the same?" For a changed default sent to the API, ask what GitHub does when the value is
  omitted. An attribute becoming `Attribute[T | None]` needs its property to return `T | None` too (a typing fix,
  not a break).
- **For every break**, request the split into "add new API + deprecate" and a later breaking PR. Only when no
  non-breaking step exists may the break stay; the PR must then say why and document "code like … should be replaced
  with …".
- **For every deprecation**, compare old and new code paths: same returned data, same laziness, same number of API
  calls. Check all `warnings.warn` calls in touched modules for `stacklevel=2`, and that tests assert the warning.
- `grep` the diff for `deprecated` and `DeprecationWarning` and compare with the PR description's list of deprecations
  and breaking changes; ask for missing entries.

## 6. Implementation conventions

Check against ARCHITECTURE.md "Naming and Structuring Conventions" and "Optional Parameters". In particular:

- Two-import pattern: `github.<File>.<Class>` at runtime (also in `isinstance` checks), short names from
  `if TYPE_CHECKING:` in annotations.
- Omitted values are `NotSet`, **not `None`** (`None` is sent as JSON `null`); request bodies use
  `NotSet.remove_unset_items({...})`, no `if is_defined(x): params["x"] = str(x)` chains or needless `str(...)`.
- `get_X(id)` constructs lazily from a URL. `NonCompletableGithubObject` is constructed without `completed=True`; a
  class without its own endpoint does not derive from `CompletableGithubObject`.
- One `assert` per parameter, in parameter order.
- `data.get("key")`, not `data.get("key", None)`; `isinstance(x, (A, B))`, not `isinstance(x, A) or isinstance(x, B)`.
- New media type constants in `github/Consts.py` go next to the existing ones.
- Methods use the `Requester` API (`requestJsonAndCheck`, …), not `requests` directly or `Requester` internals.
- `_useAttributes` sets every attribute declared in `_initAttributes`.
- **Member order**: run `python scripts/sort_class.py --dry-run openapi.index <Class> …` (index from
  `python scripts/openapi.py index github openapi.index`, needs `requirements/scripts.txt`); any diff is a required
  change. Check by hand what the script does not cover: a new attribute in all three places (`_initAttributes`,
  properties, `_useAttributes`), the order in classes subclassing another PyGithub class (`SubIssue(Issue)`),
  class-level statements between methods, and new regular methods placed next to related methods.

## 7. Documentation

Check against ARCHITECTURE.md "Documentation Conventions", "Class Docstring" and "Method Docstrings". In particular:

- `:calls:` lines: the verb and path with the **spec's placeholders** (`/orgs/{org}/…`), a link to the **exact** docs
  anchor of that endpoint, and the syntax `` :calls: `GET /path <url>`_ ``.
- Class docstrings: a blank line after `The OpenAPI schema can be found at` (Sphinx needs it), and before the closing
  `"""` when the docstring ends with prose.
- Parameter docs explain non-obvious interactions (e.g. `max_rate_limit_wait < secondary_rate_wait`).
- `doc/` is reStructuredText, not Markdown. Check the preview at `https://pygithub--<N>.org.readthedocs.build/en/<N>/`.
- GraphQL references link to existing anchors.
- **Example code works**: every snippet the PR adds or touches — in docstrings, in `@deprecated(...)`,
  `warnings.warn(...)` and exception messages, and in `doc/` — is valid Python using names, arguments and return types
  that exist after this PR. When in doubt, run it against replay data or a quick test.

## 8. Pickling

Check new state on PyGithub classes against ARCHITECTURE.md "Pickling". New state on `Github`, `Requester`,
`PaginatedList` or `Auth` classes is architectural (step 2). Do not request changes because objects pickled with
another release no longer unpickle.

## 9. Tests

A behavioural change without a test is not approvable; ask for one and offer help with recording replay data. Check
against ARCHITECTURE.md "Test Conventions".

**Challenge the tests: would they fail without the fix — for the right reason?** For each new or changed test, work
out what it would do if the contribution were missing or wrong:

- **Bug fixes**: without the fix, the test must fail with an assertion error or a replay data mismatch (the request no
  longer matches the recorded one). A test that would still pass does not cover the fix.
- **New methods, classes or parameters**: without them the test fails only with `AttributeError` / `ImportError` /
  `TypeError: unexpected keyword argument`, which proves nothing. Ask instead whether a **wrong** implementation would
  be caught: the new parameter not sent, a wrong attribute returned, a `_useAttributes` branch missing, a wrong URL.
- Typical misses: asserting `pull.id` instead of the attribute the change affects, asserting only a result's type,
  replay data that does not contain the new parameter (so the request would match with or without it).

Test it where that settles a doubt, and choose how case by case: often reading the assertions against the replay data
is enough; otherwise check out the PR (in a separate worktree) and run the test with the production change reverted,
or with a deliberate mistake in the implementation. Say in the review how you checked. Ask the author to strengthen
tests that would pass without the fix or survive a broken implementation.

In addition: tests asserting response content rely on recorded replay data (see "Ground truth"); new tests sit next
to related tests in the file; tests that only repeat what `setUp` or another test covers are removed; repo- and
org-level variants of an endpoint are both implemented and tested.

## 10. Replay data

Check against ARCHITECTURE.md "Replay Data". In particular:

- Every new / changed test has its `tests/ReplayData/<Class>.<test>.txt`; renamed tests have renamed files.
- If the PR changes what is sent, existing files containing the old request are updated; CI failures in untouched tests
  usually mean exactly this.
- No personal account names, tokens, emails, or org ids (e.g. in `Link` headers) leak.
- Each new or changed file is classified as recorded or made up ([replay-data.md](replay-data.md)).
- Requests use the spec's paths, verbs and parameter names and match what the code sends; response bodies match the
  endpoint's response schema. A made-up response deviating from the spec is wrong; a recorded one is a discrepancy to
  point out (see "Ground truth").

## 11. CI

Translate each failing check into a concrete request:

- **pre-commit / lint**: ask to run `pre-commit run --all-files`, or the `auto-fix` workflow on the fork
  (`https://github.com/<user>/PyGithub/actions/workflows/auto-fix.yml`), which applies pre-commit fixes and class
  sorting.
- **mypy** (`mypy github tests`) and **docs** (`sphinx-build doc build`): new errors and warnings are blocking.
- **Tests** on all supported Pythons and Windows. Optional dependencies / extras, once agreed (step 2), are tested with
  and without the extra, and installation docs are updated.
- **"Check verbs", "Add schemas", "Implement schemas", "Sort classes"**: evaluate the output, whether green or red,
  following [ci-jobs.md](ci-jobs.md).
- If CI does not run or fails for reasons fixed on `main`, ask to merge `main`.

Locally: `pytest tests/<Class>.py`, `pre-commit run --files <changed files>`, `mypy github tests`.

## 12. Writing the review

Style: friendly, short, concrete.

- Start with thanks and a one-line assessment ("Thanks for the contribution! Minor structural changes needed." /
  "LGTM!").
- **Architectural changes come first**, in a section "Architectural changes — maintainer decision needed" addressed to
  the maintainers, with the points from step 2. Stay neutral: present trade-offs, do not argue for or against the
  direction. Tell the contributor that this part awaits a maintainer decision and will be reviewed in detail
  afterwards, so they do not polish code that may change. No inline findings on architectural code.
- Then the GitHub API findings, each as an inline comment on the exact line. Prefer ```` ```suggestion ```` blocks
  with the exact replacement (also for replay data lines); use a plain comment with reasoning for structural changes
  ("Please move to `DeploymentBranchPolicy.delete` (removing `id` parameter).").
- For CI jobs from [ci-jobs.md](ci-jobs.md), state per job whether it is relevant and what to change.
- Ask where intent is unclear ("Is this related to …?", "What does GitHub do with `make_latest` omitted?", "Are these
  test files hand crafted?") rather than assuming.
- Link the failing CI step or the related PR / issue / docs page.
- Help the contributor get unstuck: explain how to record replay data on a fork, offer a patch or a PR against their
  branch, and ask them to "allow edits by maintainers" when a stale PR should be taken over.
- When recommending to close, name what supersedes or answers it ("Closing in favour of #N", "Fixed in #N", "Would
  this example work for you?").
- PRs removing deprecated API stay drafts until the next major release, and also delete the corresponding tests and
  replay data.
- Verdict:
  - **APPROVE** ("LGTM!") only when every step is clean, CI is green, and no architectural change awaits a
    maintainer decision.
  - **REQUEST_CHANGES** for anything in steps 3–11 that must change in the GitHub API part (including a requested
    split of architectural changes); say whether the changes are minor.
  - **COMMENT** for design discussion without a blocking request, in particular for a purely architectural PR awaiting
    the maintainers' decision.
- Do not post anything to GitHub unless the user asked for it; by default present the review (architectural changes,
  verdict, summary, inline findings with file:line and suggestions) to the user.
