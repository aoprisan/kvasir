# Changelog

## 0.2.0, 2027-01-01

- For Blood 0.0.30. The library is the same, but your program now has to provide a `tls.Tls` layer, such as `tls.Unaudited`, next to its `http` layer. It needs `tls` in `deps` for that, and no longer in `grants`.

## 0.1.0, 2026-12-26

The first version, for Blood 0.0.23 and version 2026-10-21 of the Claude API.

- Messages: `create`, `stream`, `run_tools` and `stream_tools`, with retries and deadlines.
- A tool call that was cut off never runs, and answers that the API says to discard don't go back to it.
- Tools from an enum and typed answers from a struct, with the JSON Schema written by a derive.
- Types for images, documents, search results, citations, caching, thinking, effort, task budgets, tool choice, web search, web fetch, code execution and fallbacks. Beta headers are added when they are needed.
- What API version 2026-10-21 refuses is refused before sending.
- Counting tokens, models, message batches and files.
- Remote MCP servers: `Request.mcp_servers`, `Message.mcp_tools`.
- Tools that Claude searches for: `Request.defer_tools`, `Tool.deferred`, `ServerTool.ToolSearch`, `Part.ToolReference`.
- The memory tool: `Memory`, `ServerTool.Memory`, and `examples/notes.blood`.
- The bash and text editor tools: `Shell`, `Editor` and `examples/code.blood`. Your program approves each step.
- Long conversations: `Claude.compact`, `Limits.compact_above`, `Message.context_tokens`, `Request.clear_tools` and `Request.keep_thinking`.
- Two tools with the same name are refused before sending.
- Calls at the same time: `Claude.run_tools_at_once`, `Request.run_calls_at_once`.

Not tried with the real API yet, except for the answer to a wrong key.
