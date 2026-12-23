---
description: HTTP API reference for compiling and searching context rules (Beta).
status: beta
---

# Rules API (Beta)

HTTP and Python HTTP SDK contract for compiling mandatory user constraints into durable Rules and retrieving applicable active rules by task context. The [CLI](../cli/ov.md#ov-compile) supports rule compilation. The TypeScript and Go SDKs have no dedicated rule methods. All operations target the authenticated user's library at `viking://user/<user_id>/memories/rules/` and use the [standard response envelope](overview.md).

## Endpoints

| Method | Path | Status | Summary |
|---|---|---|---|
| `POST` | `/api/v1/compile` | `202 Accepted` | Submit rule instructions or text sources for background compilation |
| `POST` | `/api/v1/rules/search` | `200 OK` | Retrieve active rules applicable to the current task context |

## Rules

### Compile Rules

`POST /api/v1/compile` · Auth: `USER / ADMIN`

Queues an asynchronous compilation task (`202 Accepted`) that extracts mandatory constraints and plans rule mutations over the caller's `active` and `paused` rules. Requires a working Compiler model (defaults to server VLM; override via `rules.compiler`); ordinary session commits do not trigger compilation.

Set `to` to the current user's rules root (`viking://~/memories/rules` or `viking://user/<user_id>/memories/rules`). Omit `skill`, `args` and `compile_name`. Each accepted request creates a separate task. Sending `Idempotency-Key` returns HTTP 400 (`INVALID_ARGUMENT`) without creating a task.

**Parameters**

| Parameter | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `to` | Body | string | Yes | — | Current user's rules root, `viking://~/memories/rules` |
| `instruction` | Body | `string \| null` | Conditional | `null` | Rule text or explicit lifecycle instruction (≤ 64,000 chars; non-empty after trimming when `from` is empty) |
| `from` | Body | `array` | Conditional | `[]` | Up to 16 text-parseable sources (at least one of `instruction` or `from` required; a `path`, `source_name` or temp file with an image, audio or video extension fails the task; the rules source reader skips binary files that it reaches and lists them in `source_limits.binary` (an import of a new source runs first and can process media on its own; `fail` stops later rules compiler calls); Python SDK accepts raw `viking://`, URL, or local paths in `options["sources"]`) |
| `on_source_limit` | Body | `"warn" \| "fail" \| null` | No | Server setting | Override `rules.on_source_limit` for this compile. Accepted only for rule compilation; other Compile requests return HTTP 400. Python SDK: `options={"on_source_limit": "fail"}` |

`warn` continues with the available text and reports any limits. `fail` stops before rule recall, model calls, or rule writes if the report shows a limit. The server checks limits after source collection, so it may already have ingested new sources. The server setting `rules.on_source_limit` in `ov.conf` defaults to `warn`.

The compiler sends source text to the model in batches. The accepted plan of each batch holds at most 64 operations; an answer with more goes back to the model for repair, so a batch can take more than one answer. By default a batch is as large as the model context window allows. The server setting `rules.compiler_batch_tokens` (default `0`, otherwise at least `256`) sets a smaller target size in tokens for the instruction and source text of one batch. With a value above `0`, the compiler cuts source text only at Markdown headings, and in a section larger than the target, at blank lines. It keeps tables (with a one-line caption) and fenced code blocks whole, up to the size the context window allows. Plain text longer than the target with no blank line is cut at the nearest line or sentence end that fits. Requests with an instruction and no sources keep the default batches.

Each HTTP `from[]` item uses one of three forms:
- Existing resource: `"viking://resources/standards"` or `{"resource_uri": "viking://resources/standards"}`
- New remote source: `{"path": "https://example.com/standards.md"}` (see [Resources API](resources.md))
- New local source: `{"temp_file_id": "upload-id", "source_name": "standards.md"}` (upload via `POST /api/v1/resources/temp_upload`; ZIP directories first)

Compiler-planned operations (no direct ID-based mutation or archived-rule restore API): `NEW`, `UPDATE`, `REPLACE` (archives old rule), `NOOP`, `UNCERTAIN`/`REJECT`, `PAUSE`, `RESTORE`, and `ARCHIVE` (must be authorized by `instruction`).

**Request**

```bash
curl -X POST http://localhost:1933/api/v1/compile \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key" \
  -d '{"to":"viking://~/memories/rules","instruction":"Open-source repositories must include a complete project license text."}'
```

**Response** (`202 Accepted`)

```json
{
  "status": "ok",
  "result": {
    "task_id": "rule_compile_example",
    "task_type": "rule_compile",
    "status": "pending",
    "resource_id": "viking://user/alice/memories/rules",
    "stage": "queued",
    "result": null,
    "error": null
  }
}
```

Poll `GET /api/v1/tasks/{task_id}` ([System & Ops API](system-and-ops.md)) until `result.status` reaches `"completed"` (handling `"failed"` and `"cancelled"`), then wait for `write_result.task_id` (if present) before searching:

```json
{
  "status": "ok",
  "result": {
    "task_id": "rule_compile_example",
    "task_type": "rule_compile",
    "status": "completed",
    "result": {
      "rules_root": "viking://user/alice/memories/rules",
      "source_uris": [],
      "plan_reason": "Create the project license requirement.",
      "batch_count": 1,
      "operations": [
        {
          "operation": "NEW",
          "atomic_id": "project-license",
          "uri": "viking://user/alice/memories/rules/repository-license/project-license.md"
        }
      ],
      "written_uris": [
        "viking://user/alice/memories/rules/repository-license/abstract.md",
        "viking://user/alice/memories/rules/repository-license/project-license.md"
      ],
      "write_result": {"task_id": "write_example"}
    },
    "error": null
  }
}
```

**Response fields**: Initial response returns a background task (`task_id`, `task_type`, `status`, `resource_id`, `stage`). Completed `task.result` includes `rules_root`, `source_uris`, `plan_reason`, `batch_count`, `batches[]`, `operations[]`, `written_uris[]`, `write_result`, `source_limits`, and `corrections`. Rules accept only evidence that exactly matches the input. `corrections` reports every compiler call (`model_calls`; `attempts[]` with `batch`, `attempt`, `mode`, `seconds`, `response_chars`, `problems[]` of `index`/`rule`/`kind`, `raw_mutations` for a full-plan answer (the number of operations in the answer, or `null` when the answer has no operation list), and `error_type` when a call returns no answer) and every applied quote correction (`corrected_quotes[]` with `batch`, `attempt`, `index`, `rule`, `field`, `original`, `used`). `mode` is `full` for a complete plan and `quotes` for a quote-only correction request. `batches[]` has one entry per batch: `batch`, `source_tokens` (estimate), `first_heading` (first Markdown heading in the batch, or `null` when it has none), `operations` (operations in the accepted plan), `max_answer_operations` (most operations in any full-plan answer for the batch, or `null` when an answer could not be counted), `saturated` (`true` when `max_answer_operations` is `null` or at least 64, or the batch reason contains `NOT COVERED:`; the batch may have left requirements out), `protected_block_cut` (`true` when a table or code block was larger than the context window allows and was cut; `null` for the default batches, which are made without a look at tables or code blocks), `seconds`, and `reason`. A failed task also includes `source_limits` and `corrections` in `task.result`. Errors: `400 INVALID_ARGUMENT` (missing input, overlong text, unknown fields). Source checks run in the background task, after the `202` response: media sources, and sources that give no readable text after binary files are skipped, fail the task. Background failures appear in `task.error` with code `RULE_COMPILE_FAILED`.

`task.result.source_limits` contains:

| Field | Type | Description |
|---|---|---|
| `limited` | boolean | `true` if `cut`, `skipped`, `directories` or `unreadable` has entries. `binary` does not set it. All lists are empty for an instruction-only compile |
| `cut` | array | One `{uri, kept_chars, total_chars}` object per file whose formatted text was cut |
| `skipped` | array | URIs of sources or files skipped after the character budget ran out |
| `directories` | array | One `{uri, limit}` object per capped directory listing |
| `unreadable` | array | URIs of listed children whose read failed after the character budget ran out, and files refused by extension whose URI contains `#` or `?` |
| `binary` | array | URIs of files that the reader reached and skipped as binary (the listing and budget limits above still apply): a known binary extension (images, audio, video, PDF, Office, archives), or text that contains a NUL character, which includes UTF-16 and UTF-32 text with ASCII letters. Reported only; does not set `limited`. A file that OV refuses by extension and whose URI contains `#` or `?` is listed in `unreadable` instead, because the extension check cuts the URI at `#` and `?` (T2-13) |

The source text budget is 128,000 characters. Each file's count includes its generated source header. The blank lines that join file chunks inside a directory do not count while cutting that directory's text. The joined directory text, including those separators, uses the budget available to later sources. Blank lines between top-level sources do not count. The directory cap is 128 listing entries per source, including subdirectories.

**SDK**: Python `client.rule_compile(instruction=..., options={"sources": ...})` · TypeScript N/A · Go N/A

### Search Rules

`POST /api/v1/rules/search` · Auth: `USER / ADMIN`

Semantically recalls Scenarios, filters unrelated situations, and returns matching active Rules with full constraint text (`200 OK`). Call as the same user after compilation and index tasks complete; public requests do not accept `limit`, `scenario_limit`, or `target_uri`.

**Parameters**

| Parameter | In | Type | Required | Default | Description |
|---|---|---|---|---|---|
| `task_context` | Body | `string` | Yes | — | Non-empty task goal, object, planned actions, and known facts (≤ 64,000 chars) |
| `rule_probability_threshold` | Body | `number` | No | `0.65` | Inclusive `[0, 1]` score cutoff (pass via `options` in Python SDK) |

**Request**

```bash
curl -X POST http://localhost:1933/api/v1/rules/search \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key" \
  -d '{"task_context":"License review: README declares open source; next, inspect LICENSE text.","rule_probability_threshold":0.65}'
```

**Response**

```json
{
  "status": "ok",
  "result": {
    "rules": [],
    "scenarios": [],
    "rendered": "# Applicable OpenViking Rules\n...\nMatched 0 active Rule(s).",
    "scenario_selection": null,
    "delivery": {"complete": true, "rule_count": 0, "rendered_chars": 730}
  }
}
```

**Response fields**: `rules[]` (`atomic_id`, `revision`, `scenario_id`, `probability`, `uri`, full stored Markdown `content`), `scenarios[]` (Scenario IDs passed to rule loading), `rendered` (application protocol and complete rule blocks, present even with zero matches), `delivery` (`complete`, `rule_count`, `rendered_chars`; `complete: true` means no truncation, not full-library recall), `scenario_selection` (`object | null`), and optional `judge` (`"jev_noul"` or `"pass"`) / `warning` (when Jev is unconfigured or fails, candidates pass through with `probability: 1.0` and `warning`). Empty results are not a compliance verdict; handle request/read errors explicitly rather than treating them as an empty rule set. Errors: `400 INVALID_ARGUMENT` (blank/overlong context, out-of-range threshold, unknown fields).
**SDK**: Python `client.rule_search(task_context, options={"rule_probability_threshold": ...})` · TypeScript N/A · Go N/A

## Related Documentation

- [Rules Guide (Beta)](../../features/rules.md)
- [System, Tasks & Observability API](system-and-ops.md)
- [Server Configuration](../config/server.md)
- [HTTP API & SDK Conventions](overview.md)
