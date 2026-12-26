# 1. Answers go back as they came

**Status:** accepted.

**Context.** The API has no memory: each request carries the whole conversation, with Claude's own turns in it. Thinking blocks are signed, and new block kinds and fields appear without a new API version. The Rust client handles this with an `Other` variant and an `extra` map on each type, and tests that both survive the round trip.

**Decision.** A block keeps its JSON text as it arrived (`Received.raw`) next to the typed value (`Received.block`). `Request.reply` sends the text. The typed value is only for reading.

**Consequences.**

- Nothing can be lost or reordered on the way back, and a type may leave out fields it has no use for.
- Text is held twice. A conversation is small next to what the model costs.
- Changing `block` does not change what is sent. To edit a turn, build one from `Turn.Assistant { raw }`.
- Streaming must produce `raw` itself, since the API only sends pieces (milestone 2).
