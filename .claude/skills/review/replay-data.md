# Recorded or made-up replay data?

Only replay data recorded from the real GitHub API is ground truth (see SKILL.md "Ground truth"). Classify every replay
data file the PR adds or changes. Do not judge untouched legacy files: they already contain copies and edits.

## Anonymisation is not made up

Recorded data is anonymised and normalised before it is committed (ARCHITECTURE.md "Replay Data"): organisations
renamed to `BeaverSoftware`, repositories to the test class' standard repo, tokens, emails and ids removed,
`Authorization` headers normalised. These edits keep the recording ground truth. Everything below has to be judged
with them in mind.

## Signs of a recording

Full GitHub response headers (`Date`, `Server: GitHub.com`, `X-GitHub-Request-Id`, `X-RateLimit-*`, `ETag`, …) and
complete bodies: all schema properties, `node_id`, `*_url` fields, realistic timestamps and ids, URLs consistent with
the request path.

## Signs of made-up data

- An empty or minimal header list.
- Bodies containing only the fields the test asserts.
- Round or sequential ids (`1`, `2`, `123`), URLs or ids inconsistent across requests.
- Properties that are not in the OpenAPI spec.
- **Copied blocks**: a request / response block, or just its headers, that also appears elsewhere — in the same file,
  in other files of the same test class (`tests/ReplayData/<Class>.*.txt`), or in any other replay data file — often
  with the body or status edited. Every real response has its own `Date`, `X-GitHub-Request-Id`, `ETag` and
  `X-RateLimit-Remaining`, so a repeated request id is a strong sign of a copy:

  ```bash
  .claude/skills/review/scripts/replay-request-ids.sh tests/ReplayData/<Class>.<test>.txt …
  ```

  It lists ids repeated within the file and other files sharing ids with it. `diff` the file against such a source to
  see what was changed. Not a copy: a test reusing another file via `self.replayData("Other.test.txt")`, or blocks
  inherited from `<Class>.setUp.txt`.
- **`Content-Length` does not match the body**:

  ```bash
  python .claude/skills/review/scripts/replay-content-length.py tests/ReplayData/<Class>.<test>.txt …
  ```

  Anonymisation changes the length legitimately: each `someuser` → `BeaverSoftware` rename adds 6 bytes per
  occurrence, a scrubbed email or token shortens the body. A difference explained by the renames in the body is fine
  (`Repository.testGetTeams.txt`: 1431 declared, 1453 actual). A difference anonymisation cannot explain — a body much
  shorter or longer than declared (`Authentication.testAppInstallationAuthAuthentication.txt`: 1962 declared, 140
  actual) — means the body was replaced or edited. Chunked responses (no `Content-Length`) and responses with
  `Content-Encoding` (`Content-Length` is the compressed size) give no signal; the script skips them.
- `Content-Length` / `Transfer-Encoding` headers changed by hand (e.g. to make an edited body look consistent).

When unsure, ask the author: "Was this replay data recorded against the GitHub API, or hand crafted?"

## Consequences

- Made-up responses only show what the author *expects* GitHub to return. They are acceptable for tests that exercise
  what the code *sends* (request path, query, body), not as evidence for response content: new classes, attributes,
  nullability or response handling need a recording.
- A made-up response that contradicts the spec is wrong; do not ask to change the implementation to match it.
