# 10. MCP servers and tools that Claude searches for

**Status:** accepted.

**Context.** With many tools, their definitions fill the context and Claude picks worse. The API can hide tools until Claude searches for them, and can call the tools of remote MCP servers by itself. An MCP server is written in two places of a request, `mcp_servers` and `tools`, and each server needs exactly one entry in both. From the documentation as of 2026-12-26; not tried with the real API.

**Decision.**

- `Request.mcp_servers` holds an `McpServer`, and both entries are written from it, so they can't disagree. Settings that it has no field for go through `extra`, `ServerTool.Raw` and `betas`.
- Which tools are allowed is an enum: `All`, `Only` or `Except`. The API's two levels of defaults can say the same thing in several ways, and an allowlist by mistake is easy to write as its opposite.
- The beta header is the newest one, `mcp-client-2026-11-21`, the only one that passes on images. It stays as long as the conversation has MCP blocks. The API refuses two versions, so one that the caller chose replaces ours.
- The token is a `Token`: printing a request doesn't show it. An address without `https://` is refused before sending, since the token would travel in the clear.
- `Request.defer_tools(except)` hides the tools and adds the search. All tools deferred, a cache mark on a deferred tool, and two servers of one name are refused before sending, as the API would.
- Names of servers are only checked for being there. What else is allowed differs between models.
- `Message.mcp_tools` gives the list of tools a server had, for `McpServer.pinned`. Within a conversation this isn't needed: the list goes back with the answer that has it.

**Consequences.**

- Blocks of MCP and of the search stay `Block.Other`, with their JSON in `raw`.
- A request's `to_json` has the token in it, as it must. Don't log it.
- An MCP client in this program, for servers on the same machine, is something else and not planned here.
