# The Claude API, as far as kvasir uses it

Collected on 2026-12-25 and 26. **[docs]** is platform.claude.com, **[rs]** is the behaviour of `aoprisan/rust-claude-sdk` 0.4.0. **[live]** was seen in an answer of the real API on 2026-12-26, to a request with an invalid key; no request with a valid key has been sent. Anything marked [rs] alone still has to be checked against the documentation when its milestone comes.

## Request

`POST https://api.anthropic.com/v1/messages`, JSON.

| Header | Value | Source |
|---|---|---|
| `x-api-key` | the key. [rs] sends `Authorization: Bearer` instead and says the API takes both | [rs][live] |
| `anthropic-version` | `2026-10-21`, the latest | [docs] |
| `anthropic-beta` | names joined by commas, only if needed | [rs] |

## What version 2026-10-21 refuses with a 400 [docs]

- `temperature`, `top_p` and `top_k`, on every model.
- A `document` block directly in an assistant message.
- A `text` block with a non-empty `citations` in a user message, also inside a `search_result`.

`Claude.check` in `rules.blood` finds these before sending.

`2023-06-01` is the version before it.

## Errors [rs][live]

`{"type":"error","error":{"type":"overloaded_error","message":".."},"request_id":".."}`. The request id is also in the header `request-id`, which wins. Another body (from a proxy, say) is `http_error`.

## Streams [docs]

From `build-with-claude/streaming`, read on 2026-12-25. `"stream": true` in the body gives server-sent events, with the kind in `type`:

`message_start`, then for each block `content_block_start`, any number of `content_block_delta` and `content_block_stop`, then one or more `message_delta`, then `message_stop`. `ping`, `error` and kinds we don't know can come at any point.

- `index` is the place of the block in the final `content`.
- Deltas: `text_delta` (`text`), `thinking_delta` (`thinking`, may be empty), `signature_delta` (`signature`), `input_json_delta` (`partial_json`). `citations_delta` (`citation`).
- `redacted_thinking`, results of server tools and `fallback` arrive whole in the start.
- `usage` in `message_delta` is a total, not an addition.
- The call of a strict tool can stay open, without a `content_block_stop`. **Run tools only if the stop reason is `tool_use`.**
- Resumable messages (beta): a `content_block_stop` with `incomplete: true` is not part of the message.

## Tools [docs]

From `agents-and-tools/tool-use/` (`handle-tool-calls`, `parallel-tool-use`, `define-tools`, `strict-tool-use`, `tool-runner`) and `build-with-claude/handling-stop-reasons`, read on 2026-12-26.

- Every `tool_use` needs a `tool_result`, all in the one user turn right after it, before any text. Otherwise: 400.
- A call that wasn't run gets a result with `is_error: true` that says so.
- `tool_use`: run the calls. `pause_turn`: send the answer back with no user turn after it. After any other stop reason, don't run the calls in it.
- Next to `tool_use` there can be a `server_tool_use` that waits. It goes back unchanged and gets no result.
- `max_tokens` in the middle of a call: ask again with a higher `max_tokens`.
- `container` in an answer has to be sent with the next request.
- A tool's name is 1 to 128 of `a-zA-Z0-9_-`.
- `tool_choice` `any` and `tool` are refused by the newest models, and in a loop would never let it end.

## Retries [rs]

| | |
|---|---|
| Retried | lost connections, timeouts, 408, 409, 429, every 5xx (529 is "overloaded") |
| `x-should-retry` | `true` or `false` wins over the status. [live]: a 401 comes with `false` |
| Wait | `retry-after-ms`, else `retry-after` in seconds, maybe with a fraction, or as a date; else 0.5 s, 1 s, 2 s, up to 8 s, each less up to a quarter at random. From `_base_client.py` of the official Python SDK, read on 2026-12-26 |
| Limit (ours) | above 60 s the call gives up instead of waiting (ADR 0002) |
| Streams | only opening one is retried, never after it is open |

An error can also come as an event in an open stream. It has no status; `overloaded_error`, `api_error` and `rate_limit_error` are temporary.

## Beta headers [docs]

| Feature | Value |
|---|---|
| Fallbacks, `default` or a list; a `fallback` block that is sent back | `server-side-fallback-2026-07-01` |
| Task budgets | `task-budgets-2026-03-13` |
| Thinking shown as updates | `thinking-display-updates-2026-08-18` |
| Thinking shown as titles | `thinking-display-titles-2026-12-01` |

Structured outputs, effort, server tools, caching, batches and files need none.

## The rest of a request [docs]

From the pages under `build-with-claude/` and `agents-and-tools/`, read on 2026-12-26.

- *Images and documents*: `source` is `base64`, `url`, `file` (`file_id`), for documents also `text` and `content` (a list of text blocks). Citations are on for all documents of a request or for none, and not together with `output_config.format`.
- *Search results*: `source`, `title` and `content` of text blocks, in user turns and in tool results. In a tool result, all blocks are search results or none.
- *Caching*: `cache_control` is `{"type":"ephemeral"}`, with `"ttl":"1h"` for an hour. At most 4 marks; the one on top of the request takes one. A prompt that is too short isn't cached, without an error. Entries of an hour come before those of five minutes.
- *Thinking*: `adaptive`, `enabled` (`budget_tokens` from 1024, less than `max_tokens`), `disabled`, `between_tools` (Sonnet 5.5). *Effort*: `output_config.effort`. *Task budget*: `output_config.task_budget`, from 20,000 tokens.
- *Fallbacks*: `"default"` or 1 to 3 entries. Not in batches.
- *System messages in `messages`*: right after a user turn, and last or before an assistant turn. Not on every model.
- *Server tools*: `web_search_20260318`, `web_fetch_20260318`, `code_execution_20260521`. Haiku 4.5 needs older ones.
- *Structured outputs*: every object has `additionalProperties: false`. Recursion, `oneOf`, numeric limits and nullable types are refused. Only an answer that ends with `end_turn` has to fit.

## Other endpoints [docs]

| | |
|---|---|
| `POST /v1/messages/count_tokens` | takes `messages, model, cache_control, output_config, speed, system, thinking, tool_choice, tools`; gives `input_tokens`. No server tools, and no `url` or `file` sources |
| `GET /v1/models`, `/v1/models/{id}` | `capabilities` is a tree of `{"supported": bool}` |
| `POST`, `GET /v1/messages/batches`, `GET`, `DELETE /{id}`, `POST /{id}/cancel`, `GET /{id}/results` | up to 100,000 requests or 256 MB; `custom_id` is 1 to 64 of `a-zA-Z0-9_-`; results as JSON lines in any order |
| `POST`, `GET /v1/files`, `GET`, `DELETE /{id}`, `GET /{id}/content` | up to 500 MB, as a form with `file` and `expires_in_seconds` (3600 to 7,776,000). Only files that Claude made can be downloaded |

Lists take `limit` (1 to 1000, 20 if missing). Models and batches go on with `after_id` and give `data, has_more, first_id, last_id`; files go on with `page` and give `data, next_page`.

Not on the pages: whether `count_tokens` refuses the other fields of a message or ignores them. We leave them out.
