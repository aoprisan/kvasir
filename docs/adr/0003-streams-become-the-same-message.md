# 3. A stream becomes the message `create` would have returned

**Status:** accepted.

**Context.** Answers go back as they came (ADR 0001), but a stream only has pieces: the JSON a block starts with, and deltas. Rebuilding blocks from our types would lose the fields we don't know.

**Decision.**

- `raw` is the JSON of the start, byte for byte, except for the fields that got deltas. Texts are joined and encoded again, citations are added to the list, and tool input is the joined `partial_json` as it is. A block without deltas goes back untouched.
- Blocks are put in order of `index`, whatever order they end in.
- What can't become part of a block is kept in `Message.dropped`, so nothing disappears silently: deltas we don't know, blocks that never ended, and cut-off tool input. In the last case `raw` keeps the `{}` of the start, so that it stays valid JSON, while `Block.ToolUse.input` shows the broken text. `Request.reply` answers such a call with an error, so that it never runs (ADR 0009).
- Text without its end is kept. A tool call or thinking without its end is not: it can't be run or sent back.
- `Reader` is pure. `Claude.stream` takes a function and closes the connection itself, also if that function fails.
- We split the events ourselves (`sse.blood`). `http.SseParser` refuses a line over 1 MiB, and the result of a server tool, such as a fetched PDF, comes in one line.
- It goes through `http.Client.open`, not `http.HttpStream`: programs need no more services than for `create`, and the stub can test it.

**Consequences.**

- Escapes in joined texts can differ from what the server would write (`é` for `\u00e9`). The value is the same, and signatures are over values.
- The program chooses a layer that streams. With `http.ClientFetch` all events come at the end, and nothing warns about it.
- Only the opening is retried. `Error.is_temporary` tells the caller about a stream that broke later.
- There is no limit on the whole stream without a deadline: `timeout` is for each silence. Its size is limited to 256 MiB.
