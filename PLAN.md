# Plan

Milestones 1 to 7 are done and tested against a fake server. Nothing has been run against the real API with a valid key.

1. **Retries and deadlines.** Done, except for the run against the real API: ADR 0002. `docs/wire.md`: 2 retries, 0.5 s doubling to 8 s, `retry-after`, `x-should-retry`, and a deadline over the whole call that also cuts the waiting. The arithmetic is a pure function. Test it with a simulated clock.
   Then, after asking, run `just example` once against the real API with a small model.
2. **Streaming.** Done: ADR 0003, over `http.Client` and not `http.HttpStream`. Events in, `Message` out. `http.HttpStream` reads the body and `http.SseParser` splits it. The reader is pure: bytes in, events out, cut anywhere. The finished message must be as good for `reply` as one from `create`, so decide first how `raw` is put together from deltas (ADR). A stream that ends without `message_stop` is an error.
   Test: every fixture cut at every byte gives the same message.
3. **Tool loop.** Done: ADR 0004. `run_tools(mut request, handler)` runs all calls of a turn one after the other, sends all results back in one user turn, resumes `pause_turn`, stops after `max_requests`. Tools come from an enum, with a derive that writes the JSON Schema.
   Left for later: running calls together (needs `std.tasks` and an ADR), and a loop that streams (`Request.run_calls` is the step for it).
4. **Typed answers.** Done: ADR 0005. `Claude.ask<T>`, with the schema of `kvasir.Schema`.
5. **The rest of a request.** Done: ADR 0006.
6. **The rules of 2026-10-21.** Done: `rules.blood`.
7. **Other endpoints.** Done: ADR 0007. Count tokens, models, batches with their results one by one, files.
8. **Release.** README and `CHANGELOG.md` are ready. Still to do, in this order:
   - run `just example`, `just story` and `just review` against the real API, and correct what differs;
   - tag `v0.1.0`, and put its commit in the install section of the README;
   - the awesome-blood lists.

Left for later: `speed`, MCP servers, tools that Claude searches for, and the memory, bash and editor tools. They work through `extra` and `ServerTool.Raw`.

Out of scope: other providers, an agent framework, Claude Code.
