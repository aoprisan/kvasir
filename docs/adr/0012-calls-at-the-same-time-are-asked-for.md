# 12. Calls at the same time are asked for, and can't fail

**Status:** accepted.

**Context.** Claude can call several tools in one answer. The API leaves the order to the program: independent lookups can run together, but tools with side effects or a shared state shouldn't. The documentation of the computer and browser tools wants theirs one after the other.

**Decision.**

- `run_tools` and `stream_tools` stay as they are, one call after the other. It is the safe order, and only the program knows what its tools do.
- `run_tools_at_once` takes a limit, and runs up to that many calls on other threads. `run_calls_at_once` is its step, for a loop of your own.
- Its handler can't fail. In Blood a function can't catch the errors of a closure whose type it doesn't know, and stopping would lose the results of the calls still running. What goes wrong is an `Output.error`, which Claude reads.
- The compiler refuses a handler that changes a variable from outside, such as a `Memory`.
- Results are added in the order of the calls, so the same conversation gives the same request and the prompt cache isn't lost.
- All results are added after the last call is done. Until then the request is unchanged.

**Consequences.**

- An answer takes as long as its slowest calls, not as long as all of them.
- If the program ends in the middle, no result of that answer is kept, and all its calls run again.
- There is no variant that streams: it would be a fourth loop for a few lines, `stream_by`, `reply` and `run_calls_at_once`.
