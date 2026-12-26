# Changelog

## 0.1.0, 2026-12-26

The first version, for Blood 0.0.22 and version 2026-10-21 of the Claude API.

- Messages: `create`, `stream`, `run_tools` and `stream_tools`, with retries and deadlines.
- A tool call that was cut off never runs, and answers that the API says to discard don't go back to it.
- Tools from an enum and typed answers from a struct, with the JSON Schema written by a derive.
- Types for images, documents, search results, citations, caching, thinking, effort, task budgets, tool choice, web search, web fetch, code execution and fallbacks. Beta headers are added when they are needed.
- What API version 2026-10-21 refuses is refused before sending.
- Counting tokens, models, message batches and files.

Not tried with the real API yet, except for the answer to a wrong key.
