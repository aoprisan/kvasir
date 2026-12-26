# 13. A summary replaces the turns, when the program says so

**Status:** accepted.

**Context.** The API has two ways to summarize a conversation. In one the program asks for the summary and puts it in place of the turns (`compaction`). In the other the API does it inside an ordinary answer, at a number of tokens (`compact_20260112`). It recommends the first. Next to both, it can leave out old results of tools and old thinking by rule.

**Decision.**

- `Claude.compact` is the first way. It replaces all turns with the signed block, byte for byte, and only if there is a summary. Without one, the request is as it was.
- The request for it is the conversation itself, without what the API refuses there: `context_management`, stop sequences, an output schema, and a forced tool. `system`, tools and thinking stay, or the cache is lost.
- It asks for 16,000 tokens at least, 64,000 with the two highest efforts, as the documentation says, and always as a stream.
- It fails before sending if a call has no result.
- The tool loop does it only if `Limits.compact_above` is set, since details get lost. It does so after the tools ran, never in a paused turn, and doesn't try again when no summary came or the conversation is too long even with one.
- `Message.context_tokens` counts the last time the model was asked, not the sum. What summaries cost is only in `usage.iterations`, so `Run.usage` adds it.
- `ClearTools` and `KeepThinking` have types. The second way works through `extra`, and its block in a stream is read.

**Consequences.**

- No turn is kept word for word. To keep some, the thinking in them has to stay valid, which has rules of its own.
- An error during the summary ends the loop. The request stays usable, with all results in it.
- The full conversation is gone. A program that wants to keep it has to copy the request first.
