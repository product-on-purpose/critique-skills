---
title: critique-skills examples
description: Every worked walkthrough and cross-cutting recipe in this repository, organized by what you're trying to do
audience: both
level: beginner
---

# critique-skills examples

Eleven pages, each self-contained and runnable or verifiable against files sitting right next to it.
Seven are one-skill walkthroughs: an artifact, one skill's critique of it, and a human's disposition
on each finding. Four are recipes: how the pieces of this library click together across a CI
pipeline, a multi-round revision, the clean-context subagent every skill delegates to, and a
sibling library's output. Start
with whichever row below matches what you are actually trying to do; the seven walkthroughs assume
you have done the [QUICKSTART](../QUICKSTART.md), and each one explains the JSON files it uses. The four recipes assume you have already read at least one of
them.

Each walkthrough opens with **At a glance**: what went in, what to type, what came back, and what changed.
Read that part first. The rest of each page is there when you want the detail.

If Claude answers with mostly JSON, type: "Show me the findings as a plain table, worst first."

## Honesty labeling, explained once

Every page in this folder keeps two different kinds of content visibly apart, and restates which is
which at the point it matters, not only here:

- **Scripted lane, bit-for-bit reproducible.** Findings or output described as `lane: scripted`
  come from a deterministic script, a skill's own `scripts/checks.py`, or `contract/validate.py`
  for envelope and disposition-log checks. Run the exact command printed on the page yourself and
  you get the same output, field for field; only a timestamp or a file path ever differs.
- **Judged lane, curated from a validated golden fixture.** Findings described as `lane: judged`
  come from a model reading an artifact's meaning against a rubric. No walkthrough ran that model
  call live and pasted in the result; each one is copied verbatim from the skill's own golden
  envelope, a fixture checked into that skill's test suite and validated with
  `python -m contract.validate` before it was accepted. A fresh judged-lane run against the same
  artifact should find the same main problems, but it can rate them differently, word them differently,
  and add others. Each page says what one live run of its prompt found. Because of this, every golden envelope
  that carries a judged-lane finding reads `run.model: "illustrative"`: no measured model run ever
  produced these bytes, and that sentinel says so in the field itself rather than only in this
  prose. The one exception is the cross-library recipe, whose envelope is the unedited output of
  one live run, dated and with its model and CLI version recorded in `provenance.json` beside it.
- **Curated illustration.** Disposition logs, findings-tour commentary, and (inside `recipes/`) one
  fictional consumer repository are authored for these pages, not sampled from a live run. Each page
  says so at the point it matters.

Nothing here presents authored content as a live run, and nothing here hides which parts are which.

## Critique a document

| I want to... | Go to | What you'll see |
|---|---|---|
| Critique an HTML page for accessibility (WCAG 2.2) | [`accessibility/`](accessibility/README.md) | A small internal dashboard failing contrast, alt text, and heading-structure checks: six scripted findings and a disposition log. |
| Critique argumentative prose (Toulmin model) | [`argument/`](argument/README.md) | An onboarding-pilot memo checked for claim, grounds, warrant, backing, qualifier, and rebuttal, including the scripted lane's hedge-density and claim-marker checks. |
| Critique prose for clarity (Federal Plain Language Guidelines, Williams' Style) | [`clarity/`](clarity/README.md) | A three-sentence checklist and notification paragraph where two rubrics, and two lanes, each catch a genuinely different problem in the same few words. |
| Critique a docs page against Diataxis | [`docs/`](docs/README.md) | A how-to page for resetting a password that quietly widens into a second task: one severity-3 judged finding and one severity-2 scripted finding, both tracing to the same root cause. |
| Critique an HTML sign-up form for completion cost (Baymard, GOV.UK, web.dev, NN/g) | [`forms/`](forms/README.md) | A fourteen-field account sign-up form: four scripted severity-3 findings plus a judged touch-target finding on an undersized button, copied verbatim from the skill's own golden fixture. |
| Critique error messages and other microcopy (NN/g) | [`microcopy/`](microcopy/README.md) | Three annotated signup and checkout error strings, both lanes, run against this skill's richest golden fixture. |
| Critique a UI spec for usability (Nielsen's heuristics) | [`usability/`](usability/README.md) | A "Team workspace settings" spec: an unconfirmed delete-workspace control, a mislabeled button, and an unhelpful bulk-import error message. |

## See how the pieces fit together

| I want to... | Go to | What you'll see |
|---|---|---|
| Wire a quality gate into CI | [`recipes/gate-in-ci.md`](recipes/gate-in-ci.md) | A fictional storefront repo's CI job running `contract/validate.py --gate`: one run that fails the build on a seeded defect, one that passes after the fix, both exit codes real. |
| Run a full revision loop: critique, disposition, revise, re-critique | [`recipes/revision-loop.md`](recipes/revision-loop.md) | Two severity-3 findings from a real golden fixture, a human's accept decisions, a revision that answers both, and a re-critique that converges to zero, plus the three-iteration bound and why it exists. |
| Critique a sibling library's output | [`recipes/cross-library-composition.md`](recipes/cross-library-composition.md) | A `pm-skills` PRD through one live `critique-clarity` run, dispositions and a revision brief, including the 8 findings that misread tables and the judged findings the output bound hid. |
| Delegate critique to a clean-context subagent | [`recipes/critic-delegation.md`](recipes/critic-delegation.md) | What clean-context critique means, how to invoke `critique-critic` directly, steering-strip evidence pulled from recorded bench runs, and the inline fallback a skill uses when no subagent tool is available. |

[`recipes/README.md`](recipes/README.md) is that folder's own entry point if you want the recipes'
shared framing before picking one.

## See also

- [Methodology](../docs/explanation/methodology.md), the design behind clean-context critique, the
  human-in-the-loop contract, and the revision-loop bound the recipes above build on.
- [Critique contract](../docs/reference/critique-contract.md), the field-by-field envelope reference
  every `envelope.json` in this folder conforms to.
- [Dispositions](../docs/how-to/dispositions.md), the full shape and purpose of the disposition-log
  format used in every walkthrough above.
- [Severity scale](../docs/reference/severity-scale.md), the 0-4 scale every finding's severity
  comes from.
- [QUICKSTART](../QUICKSTART.md), the ten-minute path if you have not run a critique in this repository at all
  yet.
