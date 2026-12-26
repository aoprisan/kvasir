#!/bin/sh
# Builds the examples and runs them against fake_claude.py. The chat is once answered, once refused, and
# once refused at first and answered on the retry. The story has to show its first piece while the server
# still holds back the rest. The review goes through files, typed answers and a batch.
# The notes are written in one run and read in the next. The code example has to ask before each step.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
pids=""
trap 'kill $pids 2>/dev/null || :; rm -rf "$tmp"' EXIT
python3 tools/fake_claude.py 8097 & pids="$!"
python3 tools/fake_claude.py 8096 529 & pids="$pids $!"
python3 tools/fake_claude.py 8095 529 1 & pids="$pids $!"
python3 tools/fake_claude.py 8094 200 0 "$tmp/go" & pids="$pids $!"
blood build chat.main -o "$tmp/example"
blood build story.main -o "$tmp/story"
blood build review.main -o "$tmp/review"
blood build notes.main -o "$tmp/notes"
blood build code.main -o "$tmp/code"
sleep 1
export NO_PROXY=127.0.0.1 ANTHROPIC_API_KEY=test
ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/example" > "$tmp/out"
cat "$tmp/out"
grep -q 'The tool says: Sibiu' "$tmp/out"
if ANTHROPIC_BASE_URL=http://127.0.0.1:8096 "$tmp/example" 2> "$tmp/err"; then echo "the error was not reported"; exit 1; fi
grep -q 'status: .*529' "$tmp/err"
ANTHROPIC_BASE_URL=http://127.0.0.1:8095 "$tmp/example" > "$tmp/out"
grep -q 'The tool says: Sibiu' "$tmp/out"
ANTHROPIC_BASE_URL=http://127.0.0.1:8094 "$tmp/story" > "$tmp/out" 2> "$tmp/err" & story="$!"
pids="$pids $story"
tries=0
until grep -q 'The first piece' "$tmp/out"; do
    tries=$((tries + 1))
    if [ "$tries" -gt 50 ]; then echo "the story came without its first piece on time"; cat "$tmp/err"; exit 1; fi
    sleep 0.1
done
if grep -q 'last one' "$tmp/out"; then echo "the server didn't hold back the rest"; exit 1; fi
touch "$tmp/go"
wait "$story"
grep -q 'The first piece and the last one.' "$tmp/out"
grep -q '(7 tokens)' "$tmp/err"
ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/review" > "$tmp/out"
cat "$tmp/out"
grep -q 'about 21 tokens' "$tmp/out"
grep -q 'first: 5 of 5, liked the bread' "$tmp/out"
grep -q 'second: 4 of 5, liked the view, the waiters' "$tmp/out"
export KVASIR_NOTES="$tmp/notes.json"
ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/notes" > "$tmp/out"
grep -q 'Noted.' "$tmp/out"
ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/notes" > "$tmp/out"
cat "$tmp/out"
grep -q 'I remember: likes tea' "$tmp/out"
# A file that is broken must not be taken for an empty memory, and overwritten.
echo '{"/memories/tea' > "$KVASIR_NOTES"
if ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/notes" 2> "$tmp/err"; then echo "the broken notes were not reported"; exit 1; fi
grep -q '{"/memories/tea' "$KVASIR_NOTES"
# Claude writes a script and runs it, but only after a yes to each, and nothing without one.
mkdir "$tmp/work"
export KVASIR_DIR="$tmp/work"
if ! ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/code" "Greet me" < /dev/null > "$tmp/out"; then cat "$tmp/out"; exit 1; fi
grep -q 'I stopped: This was not allowed' "$tmp/out"
[ -z "$(ls "$tmp/work")" ]
printf 'y\ny\n' | ANTHROPIC_BASE_URL=http://127.0.0.1:8097 "$tmp/code" "Greet me" > "$tmp/out"
cat -v "$tmp/out"
grep -q 'It says: hello from' "$tmp/out"
grep -qF 'sh hello.sh \u{1b}[8mbash' "$tmp/out"
echo "e2e: ok"
