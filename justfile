set positional-arguments

export PATH := env_var('HOME') + "/.blood/bin:" + env_var('PATH')

default: ci

# Install the pinned compiler, and fetch the packages of a new clone
setup:
    curl -fsSLo /tmp/blood-install.sh https://raw.githubusercontent.com/anomalyco/blood/v0.0.30/tools/install/install.sh
    sh /tmp/blood-install.sh --version 0.0.30
    blood pkg fetch

check:
    blood check

test *args:
    blood test {{args}}

ci: check test refusals

# Tools that must not compile, and what the compiler says
refusals:
    tools/refusals.sh

# Only our own files; without names it also reports on the http package
lint:
    blood lint *.blood examples

# The example against a fake server on this machine; needs python3 and clang, no key
e2e:
    tools/e2e.sh

# The example against the real API; needs ANTHROPIC_API_KEY and costs a little
example *args:
    blood run chat.main -- "$@"

# An answer of the real API while it is written; needs ANTHROPIC_API_KEY and costs a little
story *args:
    blood run story.main -- "$@"

# Claude keeps notes between runs, in notes.json; needs ANTHROPIC_API_KEY and costs a little
notes *args:
    blood run notes.main -- "$@"

# Claude works in a directory, KVASIR_DIR or this one, and asks before each step; needs ANTHROPIC_API_KEY and costs a little
code *args:
    blood run code.main -- "$@"

# Reviews read into a struct, from a file and in a batch; needs ANTHROPIC_API_KEY, costs a little, can take minutes
review:
    blood run review.main
