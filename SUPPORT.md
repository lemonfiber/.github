# Support

Where to take a question, a problem, or an idea. Four destinations, and you are
not expected to pick the right one — see the last section.

## A question

**[Discord](https://discord.nightworks.io)** — setup help, *is this normal?*,
anything conversational. It is the fastest way to reach a person. Everybody there
can read what you post, so take passwords, names and addresses out of it first.

## Something is broken

**Open an issue** on the repository it seems to come from. Say what you expected,
what happened instead, and which version you are on.

If a running stack is involved, a support bundle helps. `lemonfiber support`
says what one would hold, `lemonfiber support --write` makes it on your own
machine, and nothing sends it anywhere. Settings are replaced unless they are
known to be safe, and in the logs whatever looks like a password or a key is
replaced. Titles, the names of people and devices, and addresses can stay in.

An issue is public. Read `logs.txt` and `diagnosis.txt` first, and send the
bundle to the person helping you rather than attaching it.

## An idea, or "it should also do X"

**[Open it against the spec](https://github.com/lemonfiber/spec/issues/new).**
A feature request is a proposed change to what the product should do, and this
project settles that before code gets written — so the request starts in the
specification rather than in an implementation repository.

You do not need to write it as a requirement. Describe the problem and the
behaviour you would want; a maintainer shapes it from there.

## A security vulnerability

**Not through a public issue.** Use the private disclosure path in
[SECURITY.md](https://github.com/lemonfiber/.github/blob/main/SECURITY.md).

## If you cannot tell which of these it is

**File it anywhere.** Routing is a maintainer's job, not a reporter's, and a
misrouted report is far better than one nobody makes. Issues are transferred
rather than closed and refiled, so nothing is lost by guessing wrong.

## What this project does not offer

Paid support, an SLA, or a promised response time. It is maintained in the open,
by people who answer because they want to.
