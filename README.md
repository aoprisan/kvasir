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

[`examples/chat.blood`](examples/chat.blood) is a whole program, with a tool.

- An answer goes back exactly as it came, so signed thinking and blocks newer than this package survive the round trip.
- Any field of the API can be sent, also one without a type here: `request.extra.push(("tool_choice", r#"{"type":"auto"}"#))`.
- Your code only `needs { http.Client }`, so `http.Client.Stub` tests it without a key or a network.

> **Early.** The tests run against a fake server; it hasn't been used with the real API yet. No streaming and no retries so far.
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

`just ci` checks and tests. `just e2e` runs the example against a fake server on your machine. `just example "a question"` asks the real API and needs `ANTHROPIC_API_KEY`; set `KVASIR_MODEL` for another model. The plan is in [PLAN.md](PLAN.md).

In the Norse myth, Kvasir was so wise that no question could stump him. Dwarves killed him and brewed his blood into the mead of poetry.
