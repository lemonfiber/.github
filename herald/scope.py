"""The build log's scope (spec OPS-R24): writes the block of herald.toml that
herald/build-log.toml decides, or with --check says whether it is written.

herald v0.1.0 cannot leave a workflow out, so `quiet` takes every workflow name
but those `leave_out` names, as globs that match exactly the names left over.
"""

import json
import os
import pathlib
import re
import sys
import tomllib

SCOPES = ("quiet", "every-run", "failures-and-releases")
DEFAULTS = {
    "scope": "quiet",
    "leave_out": ["codeql", "stale", "scorecard", "sonar"],
    "releases": ["release"],
}
TRIGGERS = ["push", "release", "schedule", "workflow_dispatch"]
FAILED = ["failure", "timed_out", "startup_failure"]
NOT_FAILED = ["success", "neutral", "cancelled", "skipped", "action_required", "stale"]
NAME = re.compile(r"[a-z0-9][a-z0-9 _.]*")
BEGIN = "# >>> build log: herald/scope.py writes this block from herald/build-log.toml\n"
END = "# <<< build log\n"


def listed(values):
    return "[" + ", ".join(json.dumps(value) for value in values) + "]"


def setting(path):
    read = tomllib.loads(path.read_text(encoding="utf-8"))
    unknown = sorted(set(read) - set(DEFAULTS))
    if unknown:
        sys.exit(f"{path}: no setting {', '.join(unknown)}; it takes {', '.join(DEFAULTS)}")
    chosen = {**DEFAULTS, **read}
    if chosen["scope"] not in SCOPES:
        sys.exit(f"{path}: scope is {chosen['scope']!r}, not one of {', '.join(SCOPES)}")
    for key in ("leave_out", "releases"):
        names = chosen[key]
        if not isinstance(names, list) or not all(
            isinstance(name, str) and NAME.fullmatch(name) for name in names
        ):
            sys.exit(f"{path}: {key} is a list of lower-case workflow names of letters, digits, spaces, _ and .")
    return chosen


def complement(words):
    """Globs that together match every name but `words`, ignoring case."""
    trie = {}
    for word in words:
        node = trie
        for letter in word:
            node = node.setdefault(letter, {})
        node[""] = {}
    globs = []

    def walk(prefix, node):
        letters = sorted(key for key in node if key)
        if prefix and "" not in node:
            globs.append(prefix)
        globs.append(f"{prefix}[!{''.join(letters)}]*" if letters else f"{prefix}?*")
        for letter in letters:
            walk(prefix + letter, node[letter])

    walk("", trie)
    return globs


def route(identity, attributes):
    match = ", ".join(f"{key} = {listed(values)}" for key, values in attributes.items())
    return (
        "[[routes]]\n"
        f'id = "{identity}"\n'
        'sources = ["org"]\n'
        'kinds = ["run"]\n'
        'destination = "build"\n'
        'template = "herald:run"\n'
        f"match = {{ attributes = {{ {match} }} }}\n"
    )


def block(chosen):
    scope = chosen["scope"]
    parts = []
    if scope == "quiet" and chosen["leave_out"]:
        parts.append(f"[sources.org.runs]\nworkflows = {listed(complement(chosen['leave_out']))}\n")
    if scope == "failures-and-releases":
        parts.append(route("build-log", {"trigger": TRIGGERS, "conclusion": FAILED}))
        if chosen["releases"]:
            parts.append(route("build-log-releases", {
                "trigger": TRIGGERS,
                "workflow": chosen["releases"],
                "conclusion": NOT_FAILED,
            }))
    else:
        parts.append(route("build-log", {"trigger": TRIGGERS}))
    parts.append(route("red-pull-requests", {"trigger": ["pull_request"], "conclusion": FAILED}))
    return BEGIN + f"# scope = {json.dumps(scope)}\n\n" + "\n".join(parts) + END


def main(argv):
    check = argv[:1] == ["--check"]
    if check:
        argv = argv[1:]
    if len(argv) != 2:
        sys.exit("usage: scope.py [--check] <build-log.toml> <herald.toml>")
    settings, config = (pathlib.Path(arg) for arg in argv)
    text = config.read_text(encoding="utf-8")
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        sys.exit(f"{config}: holds no single build log block")
    start = text.index(BEGIN)
    end = text.index(END) + len(END)
    written = text[:start] + block(setting(settings)) + text[end:]
    tomllib.loads(written)
    if written == text:
        return 0
    if check:
        print(f"{config}'s build log block is not what {settings} asks: run herald/scope.py {settings} {config}")
        return 1
    config.write_text(written, encoding="utf-8")
    prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") == "true" else ""
    print(f"{prefix}{config}'s build log block is written from {settings}, which it did not match")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
