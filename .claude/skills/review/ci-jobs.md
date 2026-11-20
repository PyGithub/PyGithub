# Evaluating "Check verbs", "Add schemas", "Implement schemas" and "Sort classes"

These jobs (`.github/workflows/ci.yml`) run `scripts/openapi.py` / `scripts/sort_class.py` against the target branch
(**base**) and the feature branch (**head**) and fail if the outputs differ. "Sort classes" checks that sorting the
head changes nothing; `main` is kept sorted by the same job on push.

The diff shows exactly **what the feature branch changes** in the scripts' view of the code base. Anything already
present on `main` (an unsorted class, a missing schema, an unimplemented property) does not show up unless the branch
changes it. Every entry is caused by the PR; the question is whether it is **intended and desirable**.

Evaluate all four jobs, whether green or red. Never just report pass / fail.

## Getting the output

```bash
gh pr checks <N> -R PyGithub/PyGithub                      # job names, states and links
gh run view <run-id> -R PyGithub/PyGithub --json jobs -q '.jobs[] | "\(.databaseId) \(.name) \(.conclusion)"'
.claude/skills/review/scripts/ci-job-log.sh <run-id> <job-id>            # the base / head difference
.claude/skills/review/scripts/ci-job-log.sh <run-id> <job-id> --full     # whole log, e.g. for tracebacks
```

If CI has not run (fork PRs awaiting approval), reproduce locally on base and head and compare the outputs (needs
`requirements/scripts.txt`):

```bash
python scripts/openapi.py fetch api.github.com 2022-11-28 openapi.json
python scripts/openapi.py index github openapi.json openapi.index
python scripts/openapi.py --verbose index --check-verbs github verbs.index  # Check verbs
python scripts/openapi.py suggest schemas openapi.json openapi.index        # Add schemas
python scripts/openapi.py --dry-run apply properties --tests github openapi.json openapi.index <Class> …
python scripts/sort_class.py --dry-run openapi.index <Class> …              # Sort classes
```

The `apply properties` line is "Implement schemas". For "Sort classes", any change on head counts, as base is sorted.

## Reading the diff

In `diff base head` output, `<` lines exist only on base, `>` lines only on head:

- `>` lines are findings the PR **introduces** (a new schema suggestion, a missing property, a verb mismatch, an
  unsorted member). They usually require a change.
- `<` lines are findings the PR **removes**: usually good (an implemented schema or property, a fixed `:calls:` verb).
  The job is still red because the output differs. Confirm the removal is intended (not caused by deleting a schema
  reference or a method) and say in the review that this part needs no action.
- Entries for classes or methods the diff does not visibly touch are still caused by the PR: a changed return type or
  new method changes which classes a schema is returned by, a changed base class affects all subclasses, a new class
  changes the class count (`Applying API schemas to 230 … classes` vs. `235`). Trace each entry to its cause. If the
  cause is outside the PR's scope (e.g. unrelated commits on the branch), that is a scope problem (SKILL.md step 3).

## Per job

- **Check verbs** compares the verb in each method's `:calls:` line with the HTTP verbs the method uses. Relevant if a
  method touched by the PR is listed: a wrong verb or path in `:calls:`, or a call the index does not recognise ("Not
  found any … call in …" / "Method … is known to call …"). Ask to fix the docstring, or for legitimate indirect calls
  the known-verbs section of `github/openapi.index.json`.
- **Add schemas** lists OpenAPI schemas that classes should declare in their docstring (`Class X: - should implement
  schema /components/schemas/…`). A `> Class X:` entry means the PR made a schema applicable to `X` (new class, new
  method returning it, changed return type): ask to add it to the docstring after checking it really matches (via
  "Methods returning the schema" / "Paths returning the class"). If it does not match, the PR's return type or class
  choice is probably wrong. A `<` entry means a suggestion was resolved; check it went to the right class.
- **Implement schemas** shows which properties the declared schemas would add to or change in each class (`Applying
  schema …` with a `Diff:` that is empty when the class matches). For entries the PR introduces:
  - a non-empty `Diff:` means missing attributes or differing types (e.g. nullability): ask to implement them
    (`python scripts/openapi.py apply properties --tests … <Class>`) or to justify omitting them;
  - `Schema not implemented: …/properties/<name>` means a nested object has no PyGithub class yet: ask for a dedicated
    class instead of `dict[str, Any]`, or accept it as a known gap for a later PR;
  - `<` entries mean the PR implemented missing properties; check they follow the conventions.
- **Sort classes** shows how class members would be reordered (ARCHITECTURE.md "Internal Class Order"). Any diff must
  be fixed (`python scripts/sort_class.py openapi.index <Class>`, or the `auto-fix` workflow on the fork). The script
  does not reorder regular methods, so a green job does not prove new methods sit next to related ones.

## Tool crashes

A traceback from `scripts/openapi.py` or `scripts/sort_class.py` (e.g. `AttributeError: 'Attribute' object has no
attribute 'left'` in `update_use_attrs` / `leave_FunctionDef`) is not a diff. Since base passes, code the PR adds or
changes triggers it: typically an unusual statement in `_useAttributes` (an `if` whose condition is not of the form
`"key" in attributes [and …]`) or `_initAttributes`, or class-level statements between methods. If that code deviates
from the conventions, ask the author to follow them. If it is legitimate, the script needs a fix (separate PR, by
maintainers) and the job can be ignored for this PR; say so explicitly.

## In the review

For each job state: relevant or not, why, and if relevant the concrete change, citing class / method and log lines.
For `<` entries, confirm they are fine, so the contributor knows the red job needs no action for them.
