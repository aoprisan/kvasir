# 6. A field gets a type, and keeps its way around it

**Status:** accepted.

**Context.** A request has many fields, and more come every month. Some need a beta header, and some are refused since version 2026-10-21.

**Decision.**

- What is documented has a field on `Request`, a `Part` or a `ServerTool`. Everything else still goes through `extra`, `Part.Raw` and `ServerTool.Raw`.
- A field that is set both ways is `Error.Setup`. Two equal names in one JSON object would leave it to the server which one counts.
- `Request` knows which beta headers its fields need. A `fallback` block from an earlier answer needs one too, without `fallbacks` in the request.
- Limits that differ from model to model (thinking, effort, tool choice) are left to the API. A list here would be wrong with the next model.
- What version 2026-10-21 refuses for every model is refused before sending, but not for a client that sets an older `api_version`.
- `Request.reply` takes over the `container` of an answer, so `run_tools` works with code execution.

**Consequences.** The names of server tools and beta headers have dates in them and will need updates; they are in `parts.blood` and `request.blood`. Older models need an older server tool, as `Raw`.
