"""The build log's scope (spec OPS-R24): writes the block of herald.toml that
herald/build-log.toml decides, or with --check says whether it is written.

`quiet` leaves the workflows `leave_out` names out of the organisation's runs.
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
ROOT = pathlib.Path(__file__).resolve().parent.parent
SETTINGS = pathlib.Path("herald/build-log.toml")
CONFIG = pathlib.Path("herald/herald.toml")


def listed(values):
    return "[" + ", ".join(json.dumps(value) for value in values) + "]"


def setting():
    read = tomllib.loads((ROOT / SETTINGS).read_text(encoding="utf-8"))
    unknown = sorted(set(read) - set(DEFAULTS))
    if unknown:
        sys.exit(f"{SETTINGS}: no setting {', '.join(unknown)}; it takes {', '.join(DEFAULTS)}")
    chosen = {**DEFAULTS, **read}
    if chosen["scope"] not in SCOPES:
        sys.exit(f"{SETTINGS}: scope is {chosen['scope']!r}, not one of {', '.join(SCOPES)}")
    for key in ("leave_out", "releases"):
        names = chosen[key]
        if not isinstance(names, list) or not all(
            isinstance(name, str) and NAME.fullmatch(name) for name in names
        ):
            sys.exit(f"{SETTINGS}: {key} is a list of lower-case workflow names of letters, digits, spaces, _ and .")
    return chosen


SOURCES = ["org", "plugins"]


def route(identity, attributes):
    match = ", ".join(f"{key} = {listed(values)}" for key, values in attributes.items())
    return (
        "[[routes]]\n"
        f'id = "{identity}"\n'
        f"sources = {listed(SOURCES)}\n"
        'kinds = ["run"]\n'
        'destination = "build"\n'
        'template = "herald:run"\n'
        f"match = {{ attributes = {{ {match} }} }}\n"
    )


def block(chosen):
    scope = chosen["scope"]
    parts = []
    if scope == "quiet" and chosen["leave_out"]:
        parts.extend(
            f"[sources.{source}.runs]\nworkflows = {{ not = {listed(chosen['leave_out'])} }}\n" for source in SOURCES
        )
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
    if argv not in ([], ["--check"]):
        sys.exit("usage: scope.py [--check]")
    check = bool(argv)
    text = (ROOT / CONFIG).read_text(encoding="utf-8")
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        sys.exit(f"{CONFIG}: holds no single build log block")
    start = text.index(BEGIN)
    end = text.index(END) + len(END)
    written = text[:start] + block(setting()) + text[end:]
    tomllib.loads(written)
    if written == text:
        return 0
    if check:
        print(f"{CONFIG}'s build log block is not what {SETTINGS} asks: run herald/scope.py")
        return 1
    (ROOT / CONFIG).write_text(written, encoding="utf-8")
    prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") == "true" else ""
    print(f"{prefix}{CONFIG}'s build log block is written from {SETTINGS}, which it did not match")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
