# Plan

So far it sends a conversation and reads the answer, at once or as a stream, with retries and deadlines, and runs tools. It has not been run against the real API.

1. **Retries and deadlines.** Done, except for the run against the real API: ADR 0002. `docs/wire.md`: 2 retries, 0.5 s doubling to 8 s, `retry-after`, `x-should-retry`, and a deadline over the whole call that also cuts the waiting. The arithmetic is a pure function. Test it with a simulated clock.
   Then, after asking, run `just example` once against the real API with a small model.
2. **Streaming.** Done: ADR 0003, over `http.Client` and not `http.HttpStream`. Events in, `Message` out. `http.HttpStream` reads the body and `http.SseParser` splits it. The reader is pure: bytes in, events out, cut anywhere. The finished message must be as good for `reply` as one from `create`, so decide first how `raw` is put together from deltas (ADR). A stream that ends without `message_stop` is an error.
   Test: every fixture cut at every byte gives the same message.
3. **Tool loop.** Done: ADR 0004. `run_tools(mut request, handler)` runs all calls of a turn one after the other, sends all results back in one user turn, resumes `pause_turn`, stops after `max_requests`. Tools come from an enum, with a derive that writes the JSON Schema.
   Left for later: running calls together (needs `std.tasks` and an ADR), and a loop that streams (`Request.run_calls` is the step for it).
4. **Typed answers.** `ask<T>` with a JSON Schema from the same derive (`kvasir.Schema`).
5. **The rest of a request.** Types for documents and citations, images, `cache_control`, thinking and effort, tool choice, server tools (web search, web fetch, code execution), refusal fallbacks, task budgets. One pull request each. The client adds the beta header a feature needs. Code execution also needs the `container` of an answer sent back with the next request, also inside `run_tools`.
6. **The rules of 2026-10-21.** Refuse before sending what that version refuses (`docs/wire.md`).
7. **Other endpoints.** Count tokens, Models, Message Batches with results read line by line, Files.
8. **Release.** README, `CHANGELOG.md`, tag `v0.1.0`, then the awesome-blood lists.

Out of scope: other providers, an agent framework, Claude Code.
