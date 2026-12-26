# Plan

Milestones 1 to 7 are done and tested against a fake server. Nothing has been run against the real API with a valid key.

1. **Retries and deadlines.** Done, except for the run against the real API: ADR 0002. `docs/wire.md`: 2 retries, 0.5 s doubling to 8 s, `retry-after`, `x-should-retry`, and a deadline over the whole call that also cuts the waiting. The arithmetic is a pure function. Test it with a simulated clock.
   Then, after asking, run `just example` once against the real API with a small model.
2. **Streaming.** Done: ADR 0003, over `http.Client` and not `http.HttpStream`. Events in, `Message` out. `http.HttpStream` reads the body and `http.SseParser` splits it. The reader is pure: bytes in, events out, cut anywhere. The finished message must be as good for `reply` as one from `create`, so decide first how `raw` is put together from deltas (ADR). A stream that ends without `message_stop` is an error.
   Test: every fixture cut at every byte gives the same message.
3. **Tool loop.** Done: ADR 0004. `run_tools(mut request, handler)` runs all calls of a turn one after the other, sends all results back in one user turn, resumes `pause_turn`, stops after `max_requests`. Tools come from an enum, with a derive that writes the JSON Schema.
   `stream_tools` is the same loop with a stream. Left for later: async tools, which work through `Part.Raw` and a loop of your own.
4. **Typed answers.** Done: ADR 0005. `Claude.ask<T>`, with the schema of `kvasir.Schema`.
5. **The rest of a request.** Done: ADR 0006.
6. **The rules of 2026-10-21.** Done: `rules.blood`.
7. **Other endpoints.** Done: ADR 0007. Count tokens, models, batches with their results one by one, files.
8. **Hardening.** Done: ADR 0009. The code was reviewed for what a broken server, a hostile file or an unusual answer can do to a program.
9. **Release.** README and `CHANGELOG.md` are done, for the tag `v0.1.0`. Still to do:
   - run `just example`, `just story`, `just notes`, `just code` and `just review` against the real API, and correct what differs in `v0.1.1`;
   - the awesome-blood lists.

10. **More tools.** Done: MCP servers and tool search (ADR 0010), the memory tool (ADR 0011), calls at the same time (ADR 0012), keeping long conversations small (ADR 0013), and the bash and text editor tools (ADR 0014). A summary that keeps the last turns, or that is written in the background, is left for later.

Left for later: `speed`, which works through `extra`.

Out of scope: other providers, an agent framework, Claude Code.
