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

- An answer goes back exactly as it came, so signed thinking and blocks newer than this package survive the round trip.
- Any field of the API can be sent, also one without a type here: `request.extra.push(("tool_choice", r#"{"type":"auto"}"#))`.
- Errors that can pass are retried: twice, after 0.5 s and 1 s, or when the server says. `claude.retry` changes that.
- `claude.create_by(request, kvasir.Deadline.within(30_000))` is over in 30 seconds, with all its tries and waits.
- `claude.stream(request) { event => .. }` shows the text while it is written, and then returns the same message as `create`. Provide `http.Client.Live` for it: `http.ClientFetch` waits for the whole answer.
- `claude.run_tools(mut request) { call => .. }` runs the tools Claude calls until the answer is finished (below).
- Your code only `needs { http.Client, std.sys.Clock }`, so `http.Client.Stub` and `std.sys.Clock.Test` test it without a key, a network or real waiting.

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

Input that doesn't fit goes back to Claude as an error, and your function isn't called. After an error or `max_requests`, call `run_tools` again with the same request: it carries on, and no call that has a result runs twice.

> **Early.** The tests run against a fake server; it hasn't been used with the real API yet.
> Blood is pre-alpha, and **its TLS is unaudited**. Your API key travels over it, so use one with a low spending limit.
>
> Unofficial. Not affiliated with Anthropic.

For one interface over several providers, see [type-o](https://github.com/oorestisime/type-o).

## Install

`package.blood` of your program, then `blood pkg lock`:

```blood
Package {
    name: "app"
    toolchain: "0.0.22"
    deps: [
        Dep { name: "kvasir", source: .Git { url: "https://github.com/aoprisan/kvasir.git", rev: "PUT A COMMIT HERE" }, caps: [.Clock, .Env, .Fs, .Net, .Process, .Random, .Scheduler] }
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    ]
    grants: [
        Grant { via: ["kvasir", "http", "schedule"], caps: [.Clock] }
        Grant { via: ["kvasir", "http", "tls"], caps: [.Fs] }
        Grant { via: ["kvasir", "http", "tls.io"], caps: [.Fs, .Net] }
    ]
}
```

## Work on it

`just ci` checks and tests, also that wrong tools don't compile. `just e2e` runs the examples against a fake server on your machine. `just example "a question"` and `just story "a question"` ask the real API and need `ANTHROPIC_API_KEY`; set `KVASIR_MODEL` for another model. The plan is in [PLAN.md](PLAN.md).

In the Norse myth, Kvasir was so wise that no question could stump him. Dwarves killed him and brewed his blood into the mead of poetry.
