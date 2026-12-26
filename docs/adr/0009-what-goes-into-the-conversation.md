# 9. `reply` decides what goes into the conversation

**Status:** accepted.

**Context.** A review before 0.1.0 found that a tool call which was cut off could run with `{}` as its input. `run_calls` read it from the request, and the request didn't know how the answer had ended. For a tool whose fields are all optional, `{}` means "everything". An empty answer, which is normal after tool results, also became an empty turn.

**Decision.** `Request.reply` has the whole `Message`, so the rules are there and hold for every loop:

- Only calls of an answer that stopped with `tool_use` stay open. All others get an error as their result at once, and so does a call whose input didn't arrive whole.
- A refusal and an answer that doesn't fit its schema are left out. The documentation says to discard both.
- An empty text is left out, and an answer with nothing in it adds no turn. The API gives a text at least one character, and says not to send an empty answer back.
- If another model took over partway, thinking and tool calls from before the last `fallback` block are left out, as the documentation says. They belong to an answer that was declined, so they must not run either.
- A call of a server tool without a result is left out, unless the answer stopped with `tool_use` or `pause_turn`, where the API carries on by itself. Otherwise the API refuses every later request.
- What is left goes back byte for byte (ADR 0001).

From the same review:

- A single event of a stream, a line of batch results and a whole answer can have 128 MiB. Before, a stream had 1 MiB and an answer 8 MiB, so a fetched PDF could fail after it was paid for, and a line of results had no limit.
- The boundary of an upload is most of the hash of the file. A search for a name that isn't in the file could be made to take minutes by the file.
- A 404 for a delete that is sent again counts as done, unless the API was only too busy before.
- A stream over `http.ClientFetch` that breaks off in the middle is not asked for again.
- `Message.stop_sequence` and `Message.usage_raw` were missing. What we don't know is kept, also there.

**Consequences.**

- After a refusal the request is as it was before, and can go to another model. To go on with the same one, take back or change the last question.
- An answer that somebody puts together by hand needs a stop reason, or its calls won't run.
