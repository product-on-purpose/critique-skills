---
title: Before you run a critique
description: Which skill fits which file, what is sent to a model, and how long a run takes
audience: both
level: beginner
---

# Before you run a critique

This page answers three questions people ask before a first run. For the run itself, start to finish,
see [`QUICKSTART.md`](../../QUICKSTART.md).

## Which skill fits which file

| You have | Use | It does not cover |
|---|---|---|
| An HTML page or fragment, and the question is who can use it | `critique-accessibility` | 28 of WCAG 2.2's 55 Level A and AA criteria, so a clean report is not a conformance claim |
| An HTML page with a form, and the question is how easy the form is to complete | `critique-forms` | Accessibility conformance, and the wording of error messages |
| A UI spec, wireframe write-up or page mockup, in HTML or markdown | `critique-usability` | A live or running application |
| Error messages, empty states and other short interface text | `critique-microcopy` | The screen around the message. Notes on where each message appears and when let it check more |
| A memo, PRD, proposal or policy, and the question is how readable it is | `critique-clarity` | Whether the argument holds, and tables, code or HTML |
| A document that asks the reader to accept a conclusion | `critique-argument` | Whether its facts are true |
| A documentation page, in markdown | `critique-docs` | The published site, and whether code samples work |

Three points that the table cannot show:

- **Every skill reads a file, never a live page.** Save a page as HTML first. Styles in a separate
  stylesheet are not read, so a color or size set there is not checked.
- **`critique-argument` expects an argument.** A page that argues nothing, such as an install guide,
  gets findings for the claim it does not make.
- **`critique-clarity` is strict.** Its scripted checks report at least one severity-3 finding on most
  ordinary documents, including this project's own README. Read its findings as suggestions before you
  use its verdict to fail a build.

## What is sent to a model

**The plugin itself sends nothing over the network.** Its scripts run on your machine, and a test fails
if any of them imports a network module ([`SECURITY.md`](../../SECURITY.md)).

**The agent you are already using reads your file.** A skill is a set of instructions that your agent
follows. When you ask for a critique, the text of your file goes to the model behind your session, the
same as when you ask that agent to read any other file. The skill's instructions and rubric go with it.
In Claude Code, a separate `critique-critic` subagent does the reading. Your account and its data
settings apply as they do to the rest of the session. No API key is needed.

**The result quotes your file.** Each finding carries evidence copied from it. Check an envelope before
you commit or share one made from a private document.

**To send nothing to a model, run the scripted checks alone.** They need Python and `jsonschema`, and
they cover the criteria a script can decide. From the folder that holds your file:

```
python "<plugin folder>/skills/critique-accessibility/scripts/checks.py" page.html
```

`<plugin folder>` is where the plugin is installed, or a checkout of this repository. If you run the
command yourself in a terminal, nothing leaves your machine. If you ask an agent to run it, the agent
reads the result, which quotes your file.

## How long a run takes

**For one skill on a short document, a typical run took under two minutes on Claude Haiku 4.5 and four to
five on Claude Sonnet 5.** These are the measured times for one complete run, from the benchmark of 2026-12-19 (run set `bench-2026-12-19`):

| Model | Runs | Middle run | Eight in ten runs took |
|---|---|---|---|
| Claude Haiku 4.5 | 150 | 1 min 43 s | 46 s to 2 min 43 s |
| Claude Sonnet 5 | 150 | 4 min 28 s | 2 min 4 s to 6 min 8 s |

The documents were small, 7 KB at most, so expect more on a long one. The times include the
benchmark's own setup for each run, such as loading the plugin. Other models were not measured.

**The scripted checks alone usually take under a second.** A very large page can take much longer:
`critique-accessibility` took 57 seconds on a page with 4,000 style rules and 2,000 elements.

**A run uses your session's normal allowance.** How many tokens it uses has not been measured.
