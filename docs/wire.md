# The Claude API, as far as kvasir uses it

Collected on 2026-12-25. **[docs]** is platform.claude.com, **[rs]** is the behaviour of `aoprisan/rust-claude-sdk` 0.4.0. **[live]** was seen in an answer of the real API on 2026-12-26, to a request with an invalid key; no request with a valid key has been sent. Anything marked [rs] alone still has to be checked against the documentation when its milestone comes.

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

`2023-06-01` is the version before it.

## Errors [rs][live]

`{"type":"error","error":{"type":"overloaded_error","message":".."},"request_id":".."}`. The request id is also in the header `request-id`, which wins. Another body (from a proxy, say) is `http_error`.

## Streams [docs]

From `build-with-claude/streaming`, read on 2026-12-25. `"stream": true` in the body gives server-sent events, with the kind in `type`:

`message_start`, then for each block `content_block_start`, any number of `content_block_delta` and `content_block_stop`, then one or more `message_delta`, then `message_stop`. `ping`, `error` and kinds we don't know can come at any point.

- `index` is the place of the block in the final `content`.
- Deltas: `text_delta` (`text`), `thinking_delta` (`thinking`, may be empty), `signature_delta` (`signature`), `input_json_delta` (`partial_json`). `citations_delta` (`citation`) is only in [rs].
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
| Wait | `retry-after` in seconds, maybe with a fraction; else 0.5 s, 1 s, 2 s, up to 8 s |
| Limit (ours) | above 60 s the call gives up instead of waiting (ADR 0002) |
| Streams | only opening one is retried, never after it is open |

An error can also come as an event in an open stream. It has no status; `overloaded_error`, `api_error` and `rate_limit_error` are temporary.

## Beta headers [rs]

| Feature | Value |
|---|---|
| Fallbacks, `default` | `server-side-fallback-2026-07-01` |
| Fallbacks, a list of models | `server-side-fallback-2026-06-01` |
| Task budgets | `task-budgets-2026-03-13` |
