# 8. Spans of time are `std.time.Duration`

**Status:** accepted.

**Context.** Timeouts and waits were numbers of milliseconds, with `_ms` in their names. `10_000` is easy to misread, and the compiler can't tell a number of seconds from a number of milliseconds. After 0.1.0 a change would break programs.

**Decision.**

- `Claude.timeout`, `Retry.first`, `cap` and `asked_cap`, `Failure.wait`, `Deadline.within` and `Deadline.left` are durations.
- `span.blood` has the little arithmetic that std lacks, and is the only file that touches raw nanoseconds. We looked at the package `sponn` for it. It would replace a few lines, fails where we want to stop at the longest span, and every program that uses us would have to fetch it.
- `http` still counts in milliseconds. A timeout is rounded up on its way there, and is at least 1: a 0 would mean "no limit".

**Consequences.**

- `Claude.timeout` no longer has 0 for "no limit". A program that wants none gives a long one.
- A printed error shows a wait in nanoseconds: `Duration { ns: 2000000000 }`.
- `std.time.seconds` and `std.time.millis` trap on a number of more than 292 years. Check numbers that come from outside first.
