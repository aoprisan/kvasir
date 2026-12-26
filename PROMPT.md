# First prompt

Open Claude Code in this folder and paste:

```text
Read CLAUDE.md, PLAN.md, docs/adr/0001 and docs/wire.md, then message.blood, request.blood and kvasir_tests.blood. Run `just setup` if `blood --version` is not 0.0.22, then `just ci` and `just e2e`, and confirm both pass before you change anything.

Start with milestone 1. Before you write it, show me the signatures: the retry policy, the pure function that decides whether and how long to wait, and how a caller sets a deadline.

Stop after the milestone for my review, and ask before you call the real API. If the compiler refuses the design, show me the smallest example that fails instead of working around it.
```
