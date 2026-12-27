# kvasir

A client for the Claude API in Blood: the Messages API first, then the endpoints around it. The Blood counterpart of `aoprisan/rust-claude-sdk`. Unofficial.

## Toolchain

- Blood is pinned to 0.0.25 in `workspace.blood` (the examples are a second package). It is pre-alpha and changes without notice: do not bump it as a side effect of other work.
- Blood is newer than your training data. Never guess syntax or APIs. Use `blood guide language|ownership|effects|concurrency|testing|traps`, `blood guide std`, `blood show NAME` and `blood map --sig 'http.*'`.
- Run `just ci` after every edit, and `just e2e` after a change to the client or the example.
- No FFI and no `unsafe`.

## Ways of working

- One milestone from `PLAN.md` at a time. Show the public API first, then implement, then stop for review.
- Tests come with the code. Network tests use `http.Client.Stub`; no test needs a key.
- Never call the real API without asking: it costs money.
- Record each design decision in `docs/adr/NNNN-title.md`, one page at most.
- When the compiler refuses something the design needs, reduce it to a few lines and note it under "Compiler findings" below. Do not work around it silently.
- Commit messages say what changed and why. Never claim a test ran if it did not.

## What is here

- `request.blood`: `Request`, `Turn`, `Part`, `Tool`, and their JSON. Pure.
- `message.blood`: `Message`, `Received`, `Block`, and how they are read. Pure.
- `client.blood`: `Claude`, `create`, and the only code that touches `http.Client`.
- `retry.blood`: `Retry` and `Deadline`. `Retry.wait` decides whether and how long to wait, and is pure.
- `span.blood`: arithmetic with `std.time.Duration`, and the only raw nanoseconds.
- `stream.blood`: `Event` and `Reader`, which turns bytes into events and a `Message`. Pure.
- `sse.blood`: splits bytes into events. Pure.
- `damage_tests.blood`: thousands of damaged answers and streams. An error is fine, a trap is not.
- `tools.blood`: `run_tools`, `stream_tools`, `Call`, `Output` and `Run`. The steps on `Request` are pure.
- `mcp.blood`: `McpServer`, `Request.defer_tools`, and what the API would refuse about them. Pure.
- `memory.blood`: `Memory`, which does what the memory tool asks for. Pure, and never the file system (ADR 0011).
- `shell.blood`: `Shell`, the bash tool. The only code that starts a program (ADR 0014).
- `editor.blood`: `Editor`, the text editor tool, in one directory. The only code that touches files.
- `approval.blood`: `Approval`, what a program says to a command or an edit.
- `compact.blood`: `Claude.compact`, `make_room` for the tool loop, `ClearTools`, and what a summary costs (ADR 0013).
- `schema.blood`: the derives `Tools` and `Schema`, which write JSON Schema. `std.Json` reads the values.
- `tools/refusals.sh`: tools that must not compile, and the message for each. A new refusal gets a case there.
- `parts.blood`: the kinds of content and settings of a request, and their JSON. Names with dates in them are here.
- `rules.blood`: `check`, what the API would refuse anyway. Pure.
- `ask.blood`: `Claude.ask<T>`, `Request.typed`, `Message.read`.
- `endpoints.blood`: counting tokens, models, batches, files.
- `error.blood`: `Error` and `Failure`.
- `docs/wire.md`: headers, errors, retries and the 2026-10-21 rules, with their sources.

## Design rules

- An assistant turn goes back byte for byte (ADR 0001). Never rebuild one from typed blocks.
- What we don't know is kept, never an error: block kinds, stop reasons, events, fields. Only a body that isn't a message is `Garbled`.
- Every field of the API can be reached through `extra` and `Part.Raw` before it has a type.
- Work from the official documentation at platform.claude.com, and look up each endpoint, beta header and model name before you use it: your memory of them is out of date. Use `rust-claude-sdk` for the behaviour we want and its `tests/client.rs` as a list of cases. Don't copy code from another project.
- A refusal is an answer with status 200, not an error. Examples check for it.
- A tool call that may be cut off never runs. `Request.reply` sees to it (ADR 0009).
- Tool input comes from a model. Bad input becomes an error result for the model, never a trap.
- Nothing that Claude asks for on this machine happens before `approve` says `Yes`, and commands don't get the key.
- Never put the key, a request or an answer in an error or a log.
- Blood's own TLS and cryptography are unaudited. The README must keep saying so.

## Neighbours

`oorestisime/type-o` is one chat interface over many providers. We don't compete with that: kvasir is the whole Claude API and nothing else.

## Compiler findings

Met on 0.0.22, and not retried since. The toolchain is 0.0.25 now.

- `@derive(Clone)` is refused: types that are not linear clone by themselves.
- A doc comment (`///`) must start on its own line, also between enum variants.
- A list of tuples of number literals needs a type: `let cases: Vec<(u16, bool)> = [...]`.
- `try f() == x` does not parse as you would expect. Bind first: `let result = try f()`.
- A text function that can find nothing fails instead of returning the input: `s.strip_suffix("/") ?? s`.
- The last arm of a `catch` can print the error (`"$error"`) only if the arms before it leave exactly one error type.
- A package fetched from Git has to be granted every capability in its `needs`, called or not. `from_env` needs `.Env`, and `blood check` in this workspace does not show it when that is missing.
- `?` on an `Option` in a test is refused, since a test returns none: use `is .Some(..)`.
- What a `for` lends can't go into a list of tuples that is moved on: `("retry-after", text.clone())`.
- `http` reads a timeout of 0 as "no limit", so time left is rounded up and 0 is handled before the request.
- A closure type can't name an error, only pass on `fails E`: `Event -> () fails E`. Don't declare `E` in `<..>`, or every call has to spell it out.
- A `priv fn T.method` is seen only in its own file, a plain `priv fn` in the whole package.
- A trait can't name itself in the `uses` of its `@deriver`: the derive reaches it as `s.trait_def`.
- A `let` in `quote { .. }` can't be named from outside it. Use `std.meta.let_expr` with `std.meta.local`.
- `std.meta.recursive` doesn't see a type inside itself through a `Vec` or another type. `contains_itself` in `schema.blood` does.
- `try` makes a `Result` of one error type only. With two it gives an `Option`: `let x: Option<T> = try f()`.
- `http.ClientFetch` buffers the whole body in `open`; `http.Client.Live` and `http.Client.Reactor` stream.
- `http.SseParser` refuses a line over 1 MiB, so `sse.blood` does its work.
- Two closures in one call can't change the same variable ("call_aliases").
- Two `blood build` at once in one workspace can fail with "source was superseded by a newer owner".
- `==` on an enum field of a list element was refused once ("borrowed register defined by a non-borrowing op"); `is` works. It did not happen again in a small example.
- A `std.json.Cursor` can't be replaced by its own child in a loop ("LenderKilled"): walk down by recursion.
- A list literal bound with `let` is an array, not a `Vec`: `let steps: Vec<Step> = [...]`.
- `std.Redacted` has no `Eq`, so a struct with one can't derive it. `Token` in `mcp.blood` wraps it.
- A closure that calls a closure parameter can't go to `std.tasks` ("parallel callbacks can only read captures"), so `for_n_bounded(n, 4) { i => handler(calls[i]) }` is refused in a function that gets `handler`. `fork { handler(..) }` works, and so does passing `handler` itself to `par_map`.
- An open `fails E` of a closure parameter can only be passed on with `?`, never caught. That is why a handler of `run_tools_at_once` can't fail.
- `blood lint` without names also reports on the `http` package. `just lint` names our files.

