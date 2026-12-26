#!/bin/sh
# What `blood check` must refuse, and what it must say. A bad file can't live in the workspace, so the
# cases are checked one after the other in a copy of it.
set -eu
cd "$(dirname "$0")/.."
root=$PWD
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

blood check > "$tmp/said" 2>&1 || { cat "$tmp/said"; exit 1; }
cp -R "$root"/*.blood "$root/package.lock" "$root/examples" "$tmp"
cd "$tmp"
failed=0

# expect NAME TEXT < CODE: the check must say TEXT; "ok: check" if the code is fine.
expect() {
    { echo "namespace triage"; cat; } > examples/case.blood
    blood check > said 2>&1 || :
    grep -qF -- "$2" said && return
    echo "refusals: $1: expected: $2"
    cat said
    failed=1
}

# In front of every case with an enum of tools.
tools='@derive(std.Json, kvasir.Tools) enum Case'
struct='@derive(std.Json, kvasir.Schema) struct Case'

expect a-tool 'ok: check' <<CODE
$tools {
    /// Says it
    say { text: str, times: Option<u32> }
}
CODE
expect no-description 'say: say what the tool does in a doc comment above the variant' <<CODE
$tools { say { text: str } }
CODE
expect not-an-enum 'tools are an enum with one variant per tool' <<'CODE'
@derive(std.Json, kvasir.Tools) struct Case { text: str }
CODE
expect no-input-names 'say: give the input names: `say { city: str }`' <<CODE
$tools {
    /// Says it
    say(str)
}
CODE
expect bad-name "say: a tool's name is 1 to 128 letters, digits, \`_\` or \`-\`" <<CODE
$tools {
    /// Says it
    @std.Json(rename: "say it") say
}
CODE
expect names-that-differ "\`@std.Json(rename_all: ..)\` isn't supported in a schema" <<CODE
@std.Json(rename_all: "snake_case")
$tools {
    /// Says it
    SayIt
}
CODE
expect no-schema 'no impl of `kvasir.Schema` for' <<CODE
$struct { by_name: Map<str, u32> }
CODE
expect inside-itself 'a type that contains itself has no schema here' <<CODE
$struct { more: Vec<Case> }
CODE
expect inside-an-option 'a type that contains itself has no schema here' <<CODE
$struct { more: Option<Vec<Case>> }
CODE
expect inside-each-other 'a type that contains itself has no schema here' <<CODE
$struct { more: Vec<Other> }
@derive(std.Json, kvasir.Schema) struct Other { back: Vec<Case> }
CODE
expect twice-is-fine 'ok: check' <<CODE
$struct { a: Leaf, b: Vec<Leaf>, c: Option<Vec<Leaf>> }
@derive(std.Json, kvasir.Schema) struct Leaf { n: u32 }
CODE
expect enum-with-fields 'A: only an enum without fields has a schema' <<'CODE'
@derive(std.Json, kvasir.Schema) enum Case { A { x: u64 }, B }
CODE

# Calls at the same time can't change one variable, and nothing would stop for an error of theirs.
at_once='fn case(mut request: kvasir.Request) needs { std.tasks.Tasks }'
expect at-once 'ok: check' <<CODE
$at_once { request.run_calls_at_once(4) { call => kvasir.Output.text(call.name) } }
CODE
expect at-once-changes-a-variable 'parallel callbacks can only read captures' <<CODE
$at_once {
    let memory = kvasir.Memory.new()
    request.run_calls_at_once(4) { call => memory.run(call) }
}
CODE
expect at-once-fails 'handle this failure inside the callback' <<CODE
struct Bad {}
$at_once fails { Bad } {
    request.run_calls_at_once(4) { _ => fail Bad {} }
}
CODE

# A shell that nobody closes would live on after the program is done with it.
shell='fn case(call: kvasir.Call) needs { std.sys.Clock, std.sys.Env, std.sys.Process, std.sys.Random }'
expect shell 'ok: check' <<CODE
$shell {
    let shell = kvasir.Shell.new("/")
    defer kvasir.Shell.close(move shell)
    let _ = shell.run(call) { _ => .Yes }
}
CODE
expect shell-left-open 'must be consumed before scope exit' <<CODE
$shell {
    let shell = kvasir.Shell.new("/")
    let _ = shell.run(call) { _ => .Yes }
}
CODE

[ "$failed" = 0 ] || exit 1
echo "refusals: ok"
