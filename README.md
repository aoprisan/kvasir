# kvasir

A client for the [Claude API](https://platform.claude.com/docs), for [Blood](https://blood-lang.org).

```blood
let claude = kvasir.Claude.from_env()?
let request = kvasir.Request.new("claude-haiku-5-5", 1024)
request.user("What's a good name for a boat?")

let message = claude.create(request)?
if !message.is_refusal() { std.sys.Stdio.write_out(message.text())? }

// Carry on from the answer.
request.reply(message)
request.user("And for a smaller one?")
```

[`examples/chat.blood`](examples/chat.blood) is a whole program, with a tool. [`examples/story.blood`](examples/story.blood) prints the answer while it is written.

- An answer goes back exactly as it came (or not at all, if the API says to discard it), so signed thinking and blocks newer than this package survive the round trip.
- Images, documents, citations, caching, thinking, web search and code execution have types, and beta headers are added when they are needed. Anything else can still be sent: `request.extra.push(("metadata", r#"{"user_id":"u1"}"#))`. What this package has no field for in an answer is in `raw` and `usage_raw`.
- Errors that can pass are retried: twice, after about 0.5 s and 1 s, or when the server says. `claude.retry` changes that. An answer that took longer than `claude.timeout` isn't asked for again, since you would pay again: use `stream` for long ones.
- `claude.create_by(request, kvasir.Deadline.within(std.time.seconds(30)))` is over in 30 seconds, with all its tries and waits.
- `claude.stream(request) { event => .. }` shows the text while it is written, and then returns the same message as `create`. Provide `http.Client.Live` for it: `http.ClientFetch` waits for the whole answer.
- `claude.run_tools(mut request) { call => .. }` runs the tools Claude calls until the answer is finished (below). `claude.stream_tools` does the same and shows the text while it is written.
- Your code only `needs { http.Client, std.sys.Clock, std.sys.Random }`, so `http.Client.Stub`, `std.sys.Clock.Test` and `std.sys.Random.Fixed` test it without a key, a network or real waiting.

Tools are an enum. The doc comments and field types become what Claude reads:

```blood
@derive(std.Json, kvasir.Tools)
enum Skill {
    /// Today's weather for a city
    weather { city: str }
}

request.tools = kvasir.tools_of<Skill>()
let run = claude.run_tools(mut request) { call =>
    call.answer<Skill> { skill => match skill { .weather { city } => kvasir.Output.text(forecast(city)) } }
}?
```

Input that doesn't fit goes back to Claude as an error, and your function isn't called. A call that was cut off never runs. After an error or `max_requests`, call `run_tools` again with the same request: it carries on, and no call that has a result runs twice.

With more than about ten tools, let Claude search for them, which saves tokens: `request.defer_tools(["weather"])` hides all but those named. Tools of a remote MCP server run without your code:

```blood
request.mcp_servers.push(kvasir.McpServer {
    tools: .Only { names: ["search_events"] },
    ..kvasir.McpServer.new("calendar", "https://example.com/mcp").with_token(token)
})
```

This is in beta at Anthropic. What such a server returns is read by Claude and can try to steer it, so use servers you trust.

`claude.run_tools_at_once(mut request, kvasir.Limits {}, 4) { call => .. }` runs up to 4 calls of one answer at the same time. It is for tools that mostly wait and don't depend on each other, and needs `std.tasks.PoolTasks`.

A long conversation costs more with every answer, and at some point it is full. Claude can replace it with a summary, in a tool loop by itself:

```blood
let run = claude.run_tools_by(mut request, kvasir.Limits { compact_above: .Some(150_000) }) { call => .. }?
```

`claude.compact(mut request, "")` does it at once, for example when `message.context_tokens()` gets large in a chat. Only what the summary says is left then: images, documents and `Turn.System` are gone. `request.clear_tools = .Some(kvasir.ClearTools {})` is the cheaper way for loops with large results: the API leaves out the oldest ones. Both are in beta.

Claude can keep notes from one conversation to the next. They are in one value, so no path it makes up can reach a real file:

```blood
request.server_tools.push(.Memory)
let memory = kvasir.Memory.from_json(saved)?
let run = claude.run_tools(mut request) { call => memory.run(call) }?
save(memory.to_json())?
```

With tools of your own as well, send only the calls named `memory` there: `if call.name == "memory" { memory.run(call) } else { call.answer<Skill> { .. } }`.

Keep one memory for each user, since Claude trusts what it finds there. [`examples/notes.blood`](examples/notes.blood) keeps them in a file.

Claude can also work on this machine, with files and with a shell. Nothing happens before your function says `.Yes` to it:

```blood
let editor = kvasir.Editor.new("work")?
let shell = kvasir.Shell.new("work")
defer kvasir.Shell.close(move shell)
request.server_tools = [editor.tool(), .Bash]
let run = claude.run_tools(mut request) { call =>
    if call.name == "bash" { shell.run(call) { command => ask_me(command) } } else { editor.run(call) { edit => ask_me_about(edit) } }
}?
```

The editor stays in its directory. **The shell doesn't: a command can do all that your user can do**, and Claude can be talked into one by a file it reads. Run it in a container or a virtual machine. [`examples/code.blood`](examples/code.blood) asks on the terminal before each step.

Answers can be a type of your own, too:

```blood
@derive(std.Json, kvasir.Schema)
struct Review {
    /// From 1, bad, to 5
    stars: u32
    summary: str
}

if claude.ask<Review>(request)?.value is .Some(review) { shelve(review.stars) }
```

There is no value if Claude refuses or is cut off. `answer.message` says which.

Around that are `count_tokens`, `list_models`, batches (`create_batch`, `batch_results`) and files (`upload_file`). [`examples/review.blood`](examples/review.blood) uses most of them. Creating a batch or a file isn't repeated if nobody knows whether the first try worked, so you don't pay twice.

> **Early.** The tests run against a fake server; it hasn't been used with a valid key on the real API yet.
> Blood is pre-alpha, and **its TLS is unaudited**. Your API key travels over it, so use one with a low spending limit.
>
> Unofficial. Not affiliated with Anthropic.

For one interface over several providers, see [type-o](https://github.com/oorestisime/type-o).

## Install

`package.blood` of your program, then `blood pkg lock`:

```blood
Package {
    name: "app"
    toolchain: "0.0.30"
    deps: [
        Dep { name: "kvasir", source: .Git { url: "https://github.com/aoprisan/kvasir.git", tag: "v0.1.0" }, caps: [.Clock, .Env, .Fs, .Net, .Process, .Random, .Scheduler] }
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
        Dep { name: "tls", source: .Blood, caps: [.Fs] }
    ]
    grants: [
        Grant { source: .Blood, via: ["kvasir", "http", "schedule"], caps: [.Clock] }
        Grant { source: .Blood, via: ["kvasir", "http", "tls.io"], caps: [.Fs, .Net] }
    ]
}
```

Since 0.0.27 you choose the TLS: provide `tls.Unaudited`, Blood's own, next to `http.ClientFetch` or `http.Client.Live`, as in [`examples/`](examples).

## Work on it

In a new clone, run `just setup` first. `just ci` checks and tests, also that wrong tools don't compile. `just e2e` runs the examples against a fake server on your machine. `just example "a question"`, `just story "a question"`, `just notes "a question"`, `just code "a task"` and `just review` ask the real API and need `ANTHROPIC_API_KEY`; set `KVASIR_MODEL` for another model. GitHub runs `just ci`, `just lint` and `just e2e` on every push. The plan is in [PLAN.md](PLAN.md).

In the Norse myth, Kvasir was so wise that no question could stump him. Dwarves killed him and brewed his blood into the mead of poetry.

## Licence

[MIT](LICENSE)
