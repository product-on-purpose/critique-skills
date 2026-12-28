---
title: Gate in CI
description: Wiring a consumer repository's CI to fail a build on severity findings using the validator's gate mode
audience: engineer
level: intermediate
---

# Gate in CI

This page is for a repository that consumes critique-skills output, not for this repository's own
CI (see `AGENTS.md` for that). It shows how to fail a build on severity findings using
`contract/validate.py`'s `--gate` mode. For the schema and rules behind the exit codes below, see
[Critique contract](../reference/critique-contract.md).

## Before you gate anything

Gating needs a run envelope: JSON conforming to `#/$defs/envelope` in
`critique-contract.schema.json`, produced by running a `critique-<domain>` skill (or the
`critique-critic` subagent) against your artifact and saving its output. The examples below read it from
a path such as `critique/prd-envelope.json`. There are two ways to put it there.

**Run the scripted checks in the job.** This calls no model and needs no key. It covers only the
criteria a script can decide, not the ones a model judges. In the worked example below, add this step
after the `jsonschema` install, then point the gate step at the file it writes:

```yaml
      - name: Run the scripted checks
        run: |
          mkdir -p critique
          python .critique-skills/skills/critique-accessibility/scripts/checks.py docs/checkout-help.html > critique/checkout-help-envelope.json
```

Leave `--gate` off this step, so that a finding does not stop the job before the gate step can report
it. The commands were run against v0.4.1 under bash with GitHub Actions' default `-eo pipefail` flags.

**Run the full critique in your own session, and commit the envelope.** This includes the judged
criteria. Ask your agent, for example:

> Critique `docs/checkout-help.html` for accessibility, and save the envelope it returns, unedited, as
> `critique/checkout-help-envelope.json`.

Critique the file again after each change to it. **The gate does not check that the envelope matches the
current file**, so an old envelope can pass a page that has since changed.

An envelope quotes the file it critiqued, so treat it as you would treat that file.

## Exit codes

`python -m contract.validate <file> --gate [--threshold N] [--strict]` computes its exit code from
the envelope's `summary` object alone.

| Exit | Condition | What it means for your build |
|---|---|---|
| 0 | Clean: no severity 4, and severity-3 count at or below the threshold | Pass the job |
| 1 | Any severity 4 | Fail the job: the artifact has a critical defect |
| 2 | Severity-3 count above the threshold | Fail the job: too many severity-3 defects |
| 3 | Input is not a contract-valid document | Fail the job, but treat this as a pipeline problem, not an artifact defect; the envelope itself is malformed |
| 4 | Usage error: bad arguments, or a file that cannot be read or parsed | Fail the job; check the command and the file path |

Exit 1 takes precedence over exit 2, so a run with both a severity-4 finding and an over-threshold
severity-3 count exits 1. Without `--gate` the CLI exits 0 for a valid document and 1 for an invalid
one; pointing `--gate` at a disposition log is a usage error (exit 4), since a disposition log has
no `summary` and therefore no gate verdict to report. A GitHub Actions `run:` step already fails on
any nonzero exit code, so wiring the gate needs nothing beyond running the command.

`valid` on stdout means the envelope is well formed, not that the artifact passed. The exit code is
the verdict.

## Reading a failed gate

A gate that exits 1 or 2 lists the findings that failed it on stderr, so they appear in the job log.
Each one names the rule, the severity, where the problem is, the evidence, and the fix:

```
$ python -m contract.validate critique/checkout-help-envelope.json --gate --threshold 0
valid
gate failed (exit 1): 1 severity-4 finding, 0 severity-3 findings; 0 severity-3 allowed
  docs/checkout-help.html, checked by critique-accessibility 0.1.1

  1. severity 4  WCAG-1.1.1  (F-001)
     where:    "html > body > main > button > img", <img> element, line 12
     evidence: <img src="/icons/arrow-right.svg">
     problem:  No text alternative is present and the element is not marked decorative. [...]
     fix:      Add alt="" to the icon and aria-label="Complete purchase" to the enclosing button, [...]
```

`--report` adds a second form:

| Flag | What it adds |
|---|---|
| `--report text` | Nothing. This is the default shown above |
| `--report markdown` | Prints the same findings as Markdown on stdout, in place of `valid`, to redirect into a file or a comment |
| `--report github` | Prints a GitHub Actions error annotation for each finding, and appends the Markdown to the job summary |

What to expect from `--report github`:

- **An annotation lands on a line only when it can be trusted.** The finding must come from the
  scripted lane, which measures its line, and the file in the checkout must be byte for byte the
  version that was critiqued. A line-ending conversion at checkout is enough to change the bytes.
  Otherwise the annotation names the file alone, or no file when the envelope's path is not in the
  checkout. A judged finding's location is in the annotation's text instead.
- **GitHub shows ten error annotations per step.** When more findings failed the gate, the tenth
  annotation says how many are left. The log and the job summary list up to 50. The limit covers the
  whole step, so a loop over several envelopes shares it.
- **Exits 3 and 4 get an annotation too**, which says the gate could not reach a verdict, so a broken
  envelope does not look like a defect in the artifact.

No form of the report changes an exit code, and neither does a failure to write one, including a log
stream that closes early. Evidence quotes the artifact, which a pull request's author may control.
Every report therefore shows line breaks, control characters and hidden formatting characters as
visible escapes. It also disarms text that GitHub would read as a workflow command, and in Markdown
the formatting, links, mentions and issue references.

## A worked GitHub Actions example

The validator ships inside the critique-skills repository itself, not as a separate package, so a
consumer's CI checks out a pinned copy of it the same way this repository checks out
`agent-skills-toolkit` in its own CI (`.github/workflows/ci.yml`, job `conformance`). Pin `ref` to a
released tag or a specific commit; a moving branch is not reproducible. The example pins `v0.4.1`,
the latest release when this page was last revised. The
[releases page](https://github.com/product-on-purpose/critique-skills/releases) lists newer tags.

```yaml
name: critique-gate

on:
  pull_request:
    branches: [main]

jobs:
  critique-gate:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1

      - name: Checkout critique-skills (pinned)
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          repository: product-on-purpose/critique-skills
          ref: v0.4.1
          path: .critique-skills

      - name: Setup Python
        uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7.0.0
        with:
          python-version: '3.12'

      - name: Install the validator's one runtime dependency
        run: pip install "jsonschema>=4.20,<5"

      - name: Gate on the critique envelope
        env:
          PYTHONPATH: ${{ github.workspace }}/.critique-skills
        run: python -m contract.validate critique/prd-envelope.json --gate --threshold 0 --report github
```

`contract/validate.py`'s only runtime dependency is `jsonschema`, and installing it directly is
still the leanest thing to do. `requirements.txt` contains nothing else either, so both commands get
you the same one package: the `anthropic` package was removed from this repository entirely on
2026-08-08, because the benchmark harness now reaches a model through the Claude Code CLI rather than
an API client and so needs no key and no SDK (ADR 0030). `PYTHONPATH` points at the pinned checkout so
`python -m contract.validate` resolves as a package without installing anything into your own
repository. This shape, running the module against a path outside the checkout while
`PYTHONPATH` points at it, was verified directly in this repository before writing this page.

## Any shipped skill, or several at once

The workflow above names no skill. The gate reads the envelope's `summary` alone, and every
`critique-<domain>` skill writes the same envelope shape, so the same step gates the output of any
shipped skill. Only the envelope path changes.

This repository's own tests hold that claim for every shipped skill
(`contract/tests/test_gate_shipped_skills.py`). They run the gate on each skill's committed sample
envelopes, which reach exit 0 and exit 2 for every skill. They raise one finding in one sample per
skill to severity 4 and check that the result is still contract-valid and exits 1. They also run
the command above from a directory outside the checkout, with `PYTHONPATH` pointing at it, as the
workflow does. No model is called.

To gate several envelopes in one job, for example one from `critique-accessibility` and one from
`critique-clarity`, replace the last step with a loop over the directory that holds them:

```yaml
      - name: Gate on every critique envelope
        env:
          PYTHONPATH: ${{ github.workspace }}/.critique-skills
        run: |
          status=0
          for envelope in critique/*.json; do
            echo "Gating ${envelope//[^a-zA-Z0-9._\/-]/?}"
            python -m contract.validate "$envelope" --gate --threshold 0 --report github || status=$?
          done
          exit "$status"
```

The step fails if any envelope fails, and it exits with the code of the last envelope that failed,
so read the log for each envelope's own result. The `echo` line replaces unusual characters in the
file name with `?`, so a name chosen by a pull request cannot be read as a workflow command. If the pattern matches no file, the validator
receives the literal pattern, cannot read it, and exits 4, so a missing envelope fails the job
rather than passing it. The loop was run under bash with GitHub Actions' default `-eo pipefail`
flags against three sample envelopes. It exited 1 with a severity-4 envelope present, 2 once that
file was removed, 0 with only the clean envelope left, and 4 with none.

### Trying the gate on a shipped skill's sample

The golden files under `skills/critique-<domain>/examples/` are test fixtures, not envelopes. Each
wraps its envelope in an `expected_envelope` key beside the artifact it was written for, so `--gate`
on the file itself exits 3. From a checkout of this repository, extract the envelope first:

```
python -c "import json, sys; json.dump(json.load(open(sys.argv[1], encoding='utf-8'))['expected_envelope'], open(sys.argv[2], 'w', encoding='utf-8'))" skills/critique-docs/examples/golden-02.json sample-envelope.json
python -m contract.validate sample-envelope.json --gate
```

That sample carries one severity-3 finding, so the gate prints `valid`, lists the finding, and exits 2.

## Threshold configuration

The default severity-3 threshold is 0: any severity-3 finding fails the gate unless you say
otherwise. Two independent knobs set it.

**`--threshold N`** on the command line overrides whatever the envelope carries, for that one
invocation. Using the worked example from [Critique contract](../reference/critique-contract.md#envelope-walkthrough)
(one severity-3 finding, `severity_3_threshold: 0` in the envelope):

```
$ python -m contract.validate critique/prd-envelope.json --gate
valid
$ echo $?
2

$ python -m contract.validate critique/prd-envelope.json --gate --threshold 1
valid
$ echo $?
0
```

The list of failing findings that the first command also prints is left out here.

**`summary.severity_3_threshold`**, stored on the envelope itself, is what the exit code falls back
to when `--threshold` is not given. Storing it there is what keeps the exit code computable from
`summary` alone. But the thing that writes that value is the skill under test, and a run may declare
a threshold generous enough to pass itself; the counts cannot be faked, since the validator
reconciles them against `findings[]`, but the pass mark can be. When a gate passes only because of
an envelope's own declared threshold, the validator prints a warning naming the threshold and the
count it excused. `--strict` promotes that warning to an error (exit 3).

**Pass `--threshold` explicitly whenever the envelope is not yours.** A consumer repository is
almost always gating on someone else's envelope, so the worked example above passes `--threshold 0`
rather than trusting whatever the producing skill wrote. Add `--strict` to the command if you want
any self-declared-threshold pass caught outright rather than logged as a warning.

## See also

- [Critique contract](../reference/critique-contract.md), the full field and rule reference the
  exit codes above are drawn from.
- [Severity scale](../reference/severity-scale.md), what severities 0 through 4 mean.
- [Dispositions](dispositions.md), recording accept, reject, or defer once the gate has run.
