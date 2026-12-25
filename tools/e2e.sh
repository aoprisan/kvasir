#!/bin/sh
# Builds the example and runs it against fake_claude.py: once answered, once refused, and once
# refused at first and answered on the retry.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
pids=""
trap 'kill $pids 2>/dev/null || :; rm -rf "$tmp"' EXIT
python3 tools/fake_claude.py 8097 & pids="$!"
python3 tools/fake_claude.py 8096 529 & pids="$pids $!"
python3 tools/fake_claude.py 8095 529 1 & pids="$pids $!"
blood build chat.main -o "$tmp/example"
sleep 1
export NO_PROXY=127.0.0.1 ANTHROPIC_API_KEY=test
ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/example" > "$tmp/out"
cat "$tmp/out"
grep -q 'The tool says: Sibiu' "$tmp/out"
if ANTHROPIC_BASE_URL=http://127.0.0.1:8096 "$tmp/example" 2> "$tmp/err"; then echo "the error was not reported"; exit 1; fi
grep -q 'status: .*529' "$tmp/err"
ANTHROPIC_BASE_URL=http://127.0.0.1:8095 "$tmp/example" > "$tmp/out"
grep -q 'The tool says: Sibiu' "$tmp/out"
echo "e2e: ok"
