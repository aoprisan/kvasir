# 14. Nothing runs without a yes

**Status:** accepted. From the documentation of 2026-12-26, not tried with the real API.

**Context.** With `bash_20250124` and `text_editor_20250728`, Claude writes commands and edits, and the program carries them out. The documentation asks for isolation, checks, time limits, short outputs and one bash session that lasts, and leaves all of it to the program.

**Decision.**

- `Shell.run` and `Editor.run` need an `approve` function, and there is no way around it. `{ _ => .Yes }` is allowed, but it has to be written down. `approve` gets the command, or the edit with the text before and after.
- We don't judge commands. A list of good or bad words is easy to get around and looks like protection. The documentation of `Shell` says that isolation is the real wall.
- One bash per `Shell`. Each command goes through `eval` with no input, and a random mark after it says that it is done, with the exit code. At the time limit the whole process group is killed.
- `Shell` is linear: a program that doesn't close it doesn't compile. `defer` does it in one line.
- Commands get six variables of the environment, and not `ANTHROPIC_API_KEY`.
- `Editor` holds paths in one directory after following all links, opens only regular files, and looks again after the approval: if the file is another one by then, nothing is written.
- `create` replaces a file that exists, and `approve` sees that as a `Change`.

**Consequences.**

- A command can still read the key from this program's `/proc` entry or its files, if it runs as the same user. Only a container or another user prevents that.
- Between the last check of a path and the write, another process can swap a directory for a link.
- Before asking, `Editor` reads the file to show the change. Claude can learn from the error of an edit whether a text is in a file, without a yes.
- A process that leaves its group, as with `setsid`, survives the time limit.
- There are no images in the editor, and no commands at the same time.
