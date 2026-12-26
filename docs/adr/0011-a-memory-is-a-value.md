# 11. A memory is a value, not a directory

**Status:** accepted.

**Context.** With the memory tool, Claude asks this program to view, create, change, move and delete files under `/memories`. The documentation warns of paths such as `/memories/../../secrets.env`, and leaves the checks to the program. On a real file system there are also symbolic links, names that differ only in case, and races between a check and its use.

**Decision.**

- `Memory` holds all files as text in one value, and `Memory.run` is a pure function from a call to its result. A path is only a key. `kvasir` still needs no access to files.
- `to_json` and `from_json` are for keeping it: in a file, a database or anywhere else. That is the program's part, since only it knows whose memory it is. `examples/notes.blood` uses a file that is replaced in one step.
- Paths are checked all the same, for programs that make files of them: no `.` or `..`, empty names, backslashes, control characters or encoded slashes.
- The results are worded as in the documentation. `create` doesn't overwrite, which is its reference behaviour.
- A file holds at most 100 kB and a memory 200 files, unless the program changes that. `view` shows 16,000 bytes at once and says how to go on.
- An error changes nothing. `from_json` fails for anything `to_json` can't have written, so that a broken file isn't taken for an empty memory.

**Consequences.**

- The whole memory is read and written each time. At these sizes that is no problem.
- There are no empty directories and no images.
- Two programs with the same memory at once overwrite each other. The one who keeps it has to lock it.
- What Claude writes down isn't checked for secrets, or for text that tries to steer it later.
