# 5. A typed answer can be missing

**Status:** accepted.

**Context.** `output_config.format` makes Claude answer in JSON that fits a schema. The API promises that only for an answer that ends normally. After a refusal, or cut off by `max_tokens`, the text can be anything.

**Decision.**

- `Claude.ask<T>` returns `Answer { value: Option<T>, message }`. A missing value is not an `Error`: the request worked and was paid for, and `message` says why nothing is there.
- `value` is only read if the stop reason is `end_turn`, also when the text happens to be valid JSON. A list that was cut off could otherwise pass as a whole one.
- The last text block counts, since server tools can put others before it.
- The schema is the one `Schema` derives for tools. `std.Json` reads the answer, as it reads tool input.
- `Request.typed<T>` and `Message.read<T>` are the two halves, for streams and batches.

**Consequences.** Every caller has to write what happens without a value. `ask` doesn't ask again by itself, because that costs money.
