# Task runner for lemonfiber/.github. `just` with no argument lists these.
default:
    @just --list

# Turn on the repository's own git hooks. Once per clone.
#
# There is no package manager here, so there is no `npm ci` or `composer install`
# to hang `core.hooksPath` on the way the other repos do — it is this recipe or
# nothing, and `ci` depends on it so that running the checks once turns the hooks
# on for good. The setting is per-clone local config and no commit can carry it.
#
# Turn on this clone's git hooks. Once per clone.
hooks:
    git config core.hooksPath .githooks
    @echo "hooks on: .githooks/commit-msg, .githooks/pre-push"

# Every gate CI runs over the contents of this repository, in the order CI runs
# them, plus the hooks that answer for the commit message.
#
# This repository is markdown and workflow files, so what CI reads here is the
# hygiene set and nothing else. What is not here, and what covers each:
#
#   commitlint, dco, spec-check                `.githooks/commit-msg` refuses all
#                                              three before the push, and `hooks`
#                                              above is what turns it on
#   shared-files, pins, workflow-pins          need a lemonfiber/spec checkout and
#                                              the forge to compare against
#   actionlint, markdown, invite               need tools this repository does not
#                                              otherwise ask for; `npx
#                                              markdownlint-cli2 "**/*.md"` and
#                                              `actionlint` are the two commands
#   osv-scanner, gitleaks, label, scorecard    forge-side
#
# Spelling and links, which is what CI reads in this tree — not the whole of CI —
# and whether herald's config holds the build log block its scope file asks.
ci: hooks typos links build-log

# Whether herald/herald.toml's build log block is what herald/build-log.toml asks.
build-log:
    python3 -I herald/scope.py --check herald/build-log.toml herald/herald.toml

# Spell check.
typos:
    typos

# Link check.
links:
    lychee --no-progress .
