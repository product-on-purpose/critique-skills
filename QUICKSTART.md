# QUICKSTART

One path, no branches beyond how you installed: install, run one critique against a file, read
what comes back, record one decision on it. About ten minutes, some of them waiting for the
critique, inside a single Claude Code session. No separate API key: critique runs as a skill in the
session you already have open.

To see first what is sent to a model, or which skill fits your own file, read
[Before you run a critique](docs/reference/running-a-critique.md).

## 1. Install

> [!NOTE]
> **Published, and pinned.** The `product-on-purpose` marketplace pins `critique-skills` to a
> specific release tag, so the plugin path below installs exactly that commit rather than whatever
> `main` happens to hold when you run it. Which tag is pinned is a property of the marketplace
> registry rather than of this document, so it is deliberately not restated here; the badge at the
> top of [`README.md`](README.md) carries the current release.

Two ways to get `critique-skills` in place. The rest of this walkthrough assumes
the plugin path; a repo checkout is a clearly-labeled alternative, needed only if you want to run
the benchmark or the contract validator directly rather than through a skill invocation.

**As a Claude Code plugin (this walkthrough's main path):**

```
/plugin marketplace add product-on-purpose/agent-plugins
/plugin install critique-skills@product-on-purpose
```

**Alternative, a repo checkout** (for `bench/` reproduction or scripting `contract/validate.py`
directly):

```
git clone https://github.com/product-on-purpose/critique-skills.git
cd critique-skills
```

Wherever this walkthrough gives a path relative to the plugin's own files, a repo checkout already
has that path relative to its own root; the checkout-specific notes below say where that shortcut
applies.

**One prerequisite either way, needed before step 2.** Every critique runs a Python script, and that
script needs the `jsonschema` package. `/plugin install` does not install Python packages, so without
this one the first critique stops with a message that names it. The project is tested on
Python 3.12 and 3.14. Install the package once:

```
pip install "jsonschema>=4.20,<5"
```

(`python -m pip install "jsonschema>=4.20,<5"` if `pip` is not directly on your PATH.)

## 2. Run one critique

The bundled example is
[`skills/critique-clarity/examples/clarity-golden-01-passive-and-nominalization.md`](skills/critique-clarity/examples/clarity-golden-01-passive-and-nominalization.md):
two short paragraphs, two passive-voice sentences and one nominalization planted on purpose so
`critique-clarity` has something concrete to find. It ships in the repo specifically to be the
first thing you critique.

**Plugin install:** that path is relative to the plugin's own installed files, not your working
directory, so ask Claude to fetch it rather than typing the path yourself as if it were local:

> Copy `skills/critique-clarity/examples/clarity-golden-01-passive-and-nominalization.md` from the
> installed `critique-skills` plugin into this directory, then critique the copy for clarity.

Claude Code can read its own installed plugin files directly, typically cached locally under
`~/.claude/plugins/cache/product-on-purpose/critique-skills/` (the exact version-numbered folder
under it varies by release, which is exactly why this asks Claude to find the file rather than
naming that folder). If Claude cannot locate it from that description, ask it to list the plugin's
installed files first.

**Repo checkout:** the file is already at that path relative to your checkout's root; skip the copy
and ask directly:

> Critique `skills/critique-clarity/examples/clarity-golden-01-passive-and-nominalization.md` for
> clarity.

`critique-clarity`'s own description names "review," "feedback," "clarity," and "prose document,"
so a request like either one above triggers it without naming the skill directly. If nothing
triggers, ask explicitly: "Use critique-clarity on that file."

## 3. Read the envelope

What comes back is one contract-valid run envelope, not a paragraph of prose. It has exactly three
parts:

- **`run`** - which skill ran, which version, which model, the artifact's own `artifact_sha256`,
  and when.
- **`findings`** - one structured record per defect: a criterion ID, a `lane` (`scripted` or
  `judged`), a `severity` from 0 to 4, a `location` you can navigate to unaided, `evidence` quoted
  or measured from the artifact, the `violation`, a `fix`, and a `confidence`.
- **`summary`** - counts by severity, how many findings were suppressed below the output bound,
  and a `gate` verdict (`pass` or `fail`).

On this example, expect these three scripted findings, all severity 2:

| id | criterion | severity | location |
|---|---|---|---|
| F-001 | `PLAIN-ACTIVE` | 2 | Current Status, paragraph 1 |
| F-002 | `PLAIN-ACTIVE` | 2 | Current Status, paragraph 1 |
| F-003 | `PLAIN-NOMINALIZATION` | 2 | Current Status, paragraph 2 |

The script finds a fourth, `PLAIN-TRANSITIONS`, and does not list it. Below severity 3 an envelope
lists at most three scripted findings and counts the rest, so `summary.suppressed_count` is at least 1.
The model may add findings of its own, with `lane: judged`, and then the ids can shift.

One finding in full, so you can see every field at once:

```json
{
  "id": "F-001",
  "criterion": "PLAIN-ACTIVE",
  "lane": "scripted",
  "severity": 2,
  "location": "Current Status, paragraph 1",
  "evidence": "The vendor contract was reviewed by the finance team last quarter.",
  "violation": "The sentence uses a be-verb plus past-participle passive construction in a context where the actor is recoverable and worth naming directly.",
  "fix": "Rewrite the sentence in active voice, naming the actor that performs the action.",
  "confidence": "high"
}
```

The three scripted findings should be the same on every run. The model's findings can differ from run
to run, and a severity-3 one would turn `gate` from `pass` to `fail`. `bench/results/README.md`
publishes how much this skill's output varies, and it is not zero.
The field contracts behind every one of these keys, what a schema can check and what only a human
reviewer can, are in [the critique contract](docs/reference/critique-contract.md).

## 4. Record one disposition

Critique never edits your artifact. A human decides what happens to each finding: accept, reject,
or defer (`docs/explanation/methodology.md`, Section 10, "Human-in-the-loop by contract"). Pick
one finding, F-001 above, and record a decision on it. Full logging conventions, including where a
running log lives and how acceptance rate feeds back into the library, are in
[Dispositions](docs/how-to/dispositions.md); the minimum a single decision needs is this shape, saved anywhere
convenient (`disposition.json` in your working directory is fine):

```json
{
  "contract_version": "1.0.0",
  "envelope": {
    "skill": "critique-clarity",
    "skill_version": "0.1.0",
    "artifact": "skills/critique-clarity/examples/clarity-golden-01-passive-and-nominalization.md",
    "artifact_sha256": "10e2c8bde7e7427efb74b6f306aa2f6630f8aef35cd145131ba5b6a5eaf3efa2",
    "timestamp": "2026-07-31T18:05:00Z"
  },
  "dispositions": [
    {
      "finding_id": "F-001",
      "criterion": "PLAIN-ACTIVE",
      "disposition": "accept",
      "note": "Confirmed passive construction with a recoverable actor; rewriting to active voice."
    }
  ]
}
```

Use your own run's values, not the ones above, for every field in `envelope`: `artifact_sha256` and
`timestamp` will differ from this reference run regardless of install path, and `artifact` itself
will differ too if you copied the example into a plugin-install working directory rather than
critiquing it at its repo-checkout path. The disposition log's `envelope` block has to name the
actual run it disposes findings from. Confirm the log itself is well-formed:

```
python -m contract.validate disposition.json
```

**Repo checkout:** run that command from the repo root; `contract` resolves with no extra setup.
**Plugin install:** that command alone fails with `No module named 'contract'`, because Python does not
know where the plugin is. Ask Claude to run it for you:

> Validate `disposition.json` with `python -m contract.validate`, with `PYTHONPATH` set to the
> installed `critique-skills` plugin's folder.

Or run it yourself, with the plugin's own folder (the one that holds `library.json`) in place of
`<plugin folder>`:

```bash
PYTHONPATH="<plugin folder>" python -m contract.validate disposition.json
```

```powershell
$env:PYTHONPATH = "<plugin folder>"; python -m contract.validate disposition.json
```

`valid` means the document holds together as a disposition log. It does not mean the disposition
you recorded was the right call; that judgment is yours, which is the whole point of Section 10.

That is the complete loop this library exists to support: critique, disposition. Nothing above
edited your document. Only you decided what changes.

Want more worked examples before pointing this at your own files? [The examples page](examples/README.md) indexes
seven skill walkthroughs and four cross-cutting recipes, organized by task.
