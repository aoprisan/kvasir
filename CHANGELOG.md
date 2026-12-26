# Changelog

## 0.1.0, not released yet

The first version, for Blood 0.0.22 and version 2026-10-21 of the Claude API.

- Messages: `create`, `stream` and `run_tools`, with retries and deadlines.
- Tools from an enum and typed answers from a struct, with the JSON Schema written by a derive.
- Types for images, documents, search results, citations, caching, thinking, effort, task budgets, tool choice, web search, web fetch, code execution and fallbacks. Beta headers are added when they are needed.
- What API version 2026-10-21 refuses is refused before sending.
- Counting tokens, models, message batches and files.

Not tried with the real API yet, except for the answer to a wrong key.
