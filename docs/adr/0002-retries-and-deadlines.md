# 2. Retries are ours, and a deadline is a point in time

**Status:** accepted.

**Context.** `http` has `execute_with_retry`, but it can't follow `docs/wire.md`: its list of statuses is fixed and lacks 409 and 529, it reads `retry-after` only as whole seconds and only for 429 and 503, and it doesn't know `x-should-retry`.

**Decision.**

- Our own loop in `Claude.create_by`. `Retry.wait` does the arithmetic: error, retries so far and time left in, with a random byte, wait or "give up" out. It has no clock, so it is tested with plain values, and the loop with `std.sys.Clock.Test`.
- `Deadline` holds a moment, not a length. The tool loop and streams can then share one over many requests.
- `create` has no deadline, `create_by` takes one. Each try gets the shorter of `timeout` and the time left.
- If the wait would use up the time left, the last error is reported at once: it says more than "timed out", and `wait` in it tells the caller when to come back.
- Our own waits lose up to a quarter at random, as in the official Python SDK, so that programs which failed together don't all come back together. The server's waits stay as they are: `retry-after-ms`, then `retry-after` in seconds or as a date, compared with the `date` of the same answer.
- A `create` that used up `timeout` isn't sent again. Claude would need as long again, and three tries would cost three answers and half an hour. The official SDKs do retry it, but refuse long answers without a stream. A connection that wasn't made in time counts as lost, and is tried again.
- What can't come out differently isn't retried. A bad URL or plain HTTP is `Setup`, an answer we can't read is `Garbled`, and `Cancelled` is new.

**Consequences.**

- `create` now also `needs { std.sys.Clock, std.sys.Random }`.
- A lost connection may still have been answered, and billed, on the server. We retry it anyway, as the Rust client does. `Retry { max: 0 }` turns that off.
- The server's `retry-after` is followed up to 60 s (`Retry.asked_cap`). If it asks for more, the error is reported at once with that wait in it, so `create` never blocks for hours. The Rust client has no such limit.
