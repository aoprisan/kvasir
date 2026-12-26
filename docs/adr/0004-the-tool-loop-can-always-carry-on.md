# 4. The tool loop can always carry on

**Status:** accepted.

**Context.** Tools have effects: they send, write and pay. The loop can break at any point, because the network fails, a tool fails or a limit is reached. The API refuses a conversation in which a call has no result.

**Decision.**

- The request is the only state. `run_tools` adds every answer and every result to it at once, so what is still open can be read from it (`Request.calls`). Calling again runs only that.
- `handler` returns an `Output`, and `Output.error` is for Claude. If `handler` itself fails, that is for the caller, and ends the loop.
- `max_requests` (20) stops before the tools of the last answer run, not after: a brake shouldn't cause one more effect that Claude never sees.
- Calls run only if the stop reason is `tool_use`. Calls in any other answer may be cut off. `Request.reply` gives them an error as their result, so that the conversation can go on.
- Results go in front of a question that was added in the meantime, since the API wants them first.
- One call at a time, in Claude's order.
- `Tools` is a derive on an enum. It only writes the schema, and `std.Json` reads the input as `{"name": input}`. What would make the two differ (`rename_all`, `flatten` and so on) doesn't compile, nor does a tool without a description.

**Consequences.**

- A call that was running when `handler` failed runs again the next time. Only the tool itself can know whether it had its effect.
- After a run that isn't finished, `create` with the same request is refused by the API. `run_tools` isn't.
- The deadline is for the whole loop, but can't interrupt a tool.
- A failing tool is tried as often as Claude likes, up to `max_requests`.
- `stream_tools` is the same loop. Its two functions can't change the same variable, since Blood lends it to one of them only.
