# Release notes

Curated, user-facing highlights. For the full technical history, see `CHANGELOG.md`.

## Unreleased

Nothing yet.

## 0.4.2 - 2026-12-27

**The HTML checks stop flagging ordinary markup, and the first critique is easier to reach.**

This is a patch release. `critique-accessibility` moves to 0.2.3 and `critique-usability` to 0.1.3. No criterion was added.

### Five false alarms are gone

The scripted HTML checks reported these as defects, and no longer do:

- a submit, button or reset input named by its `value`, or an image button named by its `alt`
- an `<svg role="img">` named by its own `<title>`
- a visible label and accessible name that differ only by a trailing ellipsis, or by an SVG's `<title>`
- a table used for layout, which the check read as a data table with no headers
- a form field that is hidden, by its own `hidden` attribute or by a class such as `hidden` or `d-none`

If you gate a build on these checks, a page can pass now that failed before.

### The first critique is easier to reach

- `QUICKSTART.md` says that the first critique needs the `jsonschema` package, shows the result a run gives today, and gives a validator command that works after a plugin install.
- A file outside the current folder is still refused, and the message now prints the option to add.
- [Before you run a critique](docs/reference/running-a-critique.md) is a new page. It says which skill fits which file, what is sent to a model, and how long a run takes.
- [Gate in CI](docs/how-to/gate-in-ci.md) shows two ways to produce the file the gate reads. It also warns that the gate does not notice when a page has changed since its critique, so critique the page again after each change.

### If you installed with `npx skills add`

The README no longer offers that command. By its source code it copies one skill folder at a time, and the checks do not run from a skill folder copied on its own. Install the plugin, or clone the whole repository.

### What did not change

The published figures for `critique-accessibility` and `critique-usability` were measured on their previous versions, and the scoreboard labels them that way. The scripted output on every benchmark document is unchanged, so the figures carry forward ([ADR 0044](docs/internal/decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)).

`library.json` still declares Standard 0.18. Edition 0.19 was published on the day of this release, with a new major version of `agent-skills-toolkit`. Moving to it is a change to how this plugin is checked, so it gets its own pull request instead of delaying these fixes.

## 0.4.1 - 2026-12-25

**The plugin no longer carries a "Silver" label, and every critique works as before.**

This is a patch release. No skill version, criterion or published figure moves, so there is no hurry to update.

### What was removed

`agent-skills-toolkit`, the tool that checks how this plugin is built, used to sort plugins into Bronze, Silver and Gold tiers. It is retiring those tiers, so the badge, the `tier` fields in `library.json` and two component headers, and the wording that named the tier are gone. A script that reads `tier` from `library.json` needs to stop doing so.

### What is still checked

Every change must pass the toolkit's 13 core rules with 0 errors before it is merged. The new `askit.config.json` also names six rules, and a defect in any of them blocks a merge:

- **U4:** a skill's name matches its folder. This is a core rule that would otherwise only warn.
- **S3:** the component list in `library.json` matches the files.
- **S8:** a status in a skill's or the subagent's own file matches `library.json`.
- **S4:** one component calls another only where that is permitted.
- **S5:** every workflow step names a skill that exists.
- **G4:** the generated `INDEX.md` is up to date. CI's drift job already checked this, and the conformance gate now checks it too.

`library.json` now declares Standard 0.18, the edition that makes the tier optional.

## 0.4.0 - 2026-12-22

**A failed gate now tells you what failed, and a dash in your document no longer breaks a critique.**

This is a minor release. No skill version, criterion or published figure moves.

### A failed gate says why

`python -m contract.validate <file> --gate` used to print `valid` and an exit code, so someone whose build failed had to open the JSON to learn why. It now lists each finding that failed the gate, with its rule, severity, place, evidence and fix.

In GitHub Actions, add `--report github` to also get error annotations on the pull request and a readable section in the job summary. `--report markdown` prints the same report as Markdown. Exit codes mean what they did before. [Gate in CI](docs/how-to/gate-in-ci.md#reading-a-failed-gate) has an example.

### A dash no longer stops a critique

The finding format bans em dashes and en dashes. When a scripted check quoted a sentence that held one, the whole result was rejected, and you got an internal error instead of findings. Every skill now rewrites the dash in its quotation. One case remains: a file whose own name contains a dash is still refused.

### The gate's exit code is harder to upset

- Exit 1 now only ever means a severity-4 finding. A log reader that closes early, a full disk, or a malformed document could previously end the command with exit 1.
- A file name chosen by a pull request can no longer act as a GitHub Actions command.

## 0.3.3 - 2026-12-21

**A critique now keeps room for both kinds of finding.**

This is a patch release. Every skill's version moves, because every skill now shows a different set of findings below severity 3. No criterion was added.

### Each lane gets its own places below severity 3

A critique keeps every finding at severity 3 or 4, and at most five below that. Those five places used to go to whichever findings ranked first, whatever produced them. On a long document the scripted checks could take all five, so nothing the model judged was shown. Elsewhere, the model's findings could push out a scripted one that the next run would keep. Now scripted findings fill at most three of the five places and the model's findings fill the rest ([ADR 0043](docs/internal/decisions/0043-output-bound-lane-slots.md)). Scripted findings now repeat exactly from run to run in 13 of the 14 measured skill and tier combinations.

The new versions are `critique-accessibility` 0.2.2; `critique-argument`, `critique-clarity` and `critique-microcopy` 0.1.3; and `critique-docs`, `critique-forms` and `critique-usability` 0.1.2.

### What the published figures now say

Every skill was re-measured on both pinned model tiers at its new version, so every figure on the scoreboard and the site is measured, not carried. Two results are worth reading before relying on a skill:

- `critique-clarity` on Sonnet no longer beats the rubric-free baseline. Its recall is 0.980 against the baseline's 0.990, though its precision is twice the baseline's. The benchmark's clarity documents changed in the same period, and on the two that did not change, clarity's precision held.
- `critique-argument` on Haiku is the least consistent cell this library has measured, at 0.201. Its recall fell on both tiers. The new slots cannot have caused it, because no argument finding was ever cut by the limit. Its cause is not established, and E109 investigates it.

The consistency floors were re-derived from the new measurements, to 0.409 on Sonnet and 0.323 on Haiku ([ADR 0038](docs/internal/decisions/0038-consistency-threshold-v2-per-tier-floors.md)).

### For contributors and maintainers

- Each `SKILL.md` declares `metadata.chain: critique-critic`, the subagent it delegates to.
- `bench/results/README.md` records the re-measure: which changes between the two run sets could and could not be separated, and two open issues in the run.

## 0.3.2 - 2026-12-18

**Three scripted checks stop reporting things the document does not hold.**

This is a patch release. Four skill versions move, each because a scripted check now reports differently on some real input. No criterion was added.

### `critique-accessibility` 0.2.1: no contrast verdict against a background it cannot see

An element whose `background:` shorthand held a CSS variable or a gradient was measured against the page's default white, so white text could be reported at a contrast ratio of 1.00:1. The scripted lane now treats that background as one it cannot determine, as it already did for `background-color: var(...)`, and leaves the element to the judged lane.

### `critique-clarity` and `critique-argument` 0.1.2: tables and code are no longer graded as prose

Both skills now read one shared prose view of a markdown document. Front matter, code blocks, HTML comments, link definitions, rules and tables are left out, and list items are read one at a time. Every finding still quotes the source exactly and points to where it is. On a product requirements document with tables, the findings shown fell from 29 to 15.

### `critique-microcopy` 0.1.2: input in the wrong format is reported, not graded

A document that is neither annotated screens nor a list of short message strings now gets no findings and a one-line notice saying it was not evaluated. The skill asks for annotated screens or a list of messages instead of grading a document's prose as if it were interface copy.

### What the published figures mean for these versions

Re-measuring these four skills would have reproduced identical scripted output on every benchmark document, so their published figures are carried forward from the version that measured them and labelled with that version on the site and in the README. A test re-checks, on every change, that the scripted output on those documents, what the model is given, and the shared scoring pipeline are all unchanged ([ADR 0044](docs/internal/decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)). `critique-microcopy`'s carry is marked as an exception, because its new instruction is text the model reads; it never applies to the benchmark's documents.

### For contributors and maintainers

- A bench dry run prints how long the grid will take, and `--artifacts` and `--criteria` narrow a run to named items (E96).
- The bench corpus was re-planned so every planted defect fits the scripted lane's three slots, ahead of E80; no published figure moved.

## 0.3.1 - 2026-11-30

**Three Windows fixes, gate exit codes that mean what they say, and large documents checked in seconds.**

This is a patch release. No skill's findings changed on any input, so no skill version moved, and no criterion was added. The skill fixes that do change findings wait for v0.4.0, where each will be re-measured before its version moves.

### If you run the skills on Windows

**Skills no longer crash when a finding quotes a character outside Latin-1.** On a Windows pipe, the scripted runner, the merge step and the revision loop printed through the console's cp1252 encoding, so an arrow or similar character in a quoted finding raised an error, and you got a traceback instead of an envelope. They now write UTF-8 everywhere. Output on Linux and macOS is unchanged.

**Contract documents saved or piped the Windows way are read correctly.** Windows PowerShell 5.1's `>` redirect writes UTF-16, which the validator, `merge.py --findings` and `revision_loop.py` could not read. A pipe into `merge.py` on a Windows console turned `café` into `cafÃ©`. Both now read correctly. An artifact saved as UTF-16 is still refused, because its hash covers its bytes, but the message now names the encoding and how to fix it.

**The worked examples hold on a Windows clone.** Each example artifact checked out with Windows line endings, so the printed `artifact_sha256` did not reproduce. It does now, and every example prints the output its command produces today.

### `--gate` exit codes no longer mistake a usage error for a quality failure

A mistyped flag on any skill's `checks.py --gate` exited 2, which `--gate` uses for "severity-3 findings above the threshold". A file the validator could not decode exited 1, which means "a severity-4 finding". A CI job reading those codes would fail a build for the wrong reason. Both now print one `usage error:` line and exit 4 under `--gate`. A check function that raises is reported as one `internal error:` line with exit code 3 instead of a traceback.

### Large documents check in seconds

On a 1.5 MB document, `critique-microcopy`'s scripted lane took 40 seconds and `critique-clarity`'s took 13. The cause was the contract validator's duplicate check, which compared every pair of findings. It now runs in linear time and accepts and rejects exactly what it did before, so the same documents take about 3 seconds and every output is byte-identical.

### A cross-library recipe, run live

`examples/recipes/cross-library-composition.md` critiques a `pm-skills` product requirements document with `critique-clarity`, then turns your decisions into a revision brief for the document's owner. Its envelope came from one recorded live run, committed unedited with its provenance beside it.

### For contributors and maintainers

- CI runs the unit tests and the fresh-install smoke test on Windows and on Python 3.14, as well as on Linux with Python 3.12.
- A release fails unless its tag points at a commit on `main`.
- `node scripts/bump-version.mjs <version>` moves every version-bearing file in one step. This release was the first one cut with it.
- `node scripts/check.mjs` warns when a document promises something "until" a version that has already shipped.
- A test holds SECURITY.md's "no network, no subprocess" claim to the shipped code, and `CONTRIBUTING.md`'s list of CI jobs is held to `ci.yml`.
- Dependabot opens one grouped update PR a week per ecosystem. `requirements.txt` still asks for `jsonschema>=4.20,<5`, the same range every install instruction prints, and a test now holds the two together.

### Still open, stated rather than buried

Four skill fixes are built and held for v0.4.0, because each changes what a skill reports and needs a re-measure first. `critique-clarity` and `critique-argument` still read markdown tables, code blocks and list items as prose (E82). `critique-accessibility` reads a `background:` shorthand holding `var()` as no background (E85). `critique-microcopy` still grades a document that is not in its format (E86). And below severity 3, scripted findings can still crowd judged findings out of the output (E80).

## 0.3.0 - 2026-11-13

**A revision loop you can run, a merge step that no longer trusts the model's copy of the scripted checks, and five more accessibility criteria.**

Every skill's version moved in this release, and every one of them was re-measured on both pinned tiers before it moved.

### The revision loop is a workflow you can invoke

**`critique-revision-loop` runs critique, your decisions, and a revision brief, then compares the next run against the last.** Critique an artifact with any of the seven skills and record accept, reject or defer on each finding. The loop then either stops or writes a revision brief: one item per finding you accepted, with its criterion, location and fix. Revise the artifact yourself, hand it back, and the loop re-critiques it and reports what changed per criterion and per severity.

**It stops on its own.** The loop stops when no finding at severity 3 or above remains, after the third iteration, or when you accepted nothing. It never edits your artifact: the brief is for you, or for a tool you choose to run on your own authority. See `docs/explanation/revision-loop-boundary.md` for exactly where that line sits.

**Every step except the critique itself is a script.** `skills/_shared/revision_loop.py` runs the stop-check, the brief, the resume and the comparison with no model call, and the same inputs always produce the same brief.

### The contract is at 1.1.0

The finding contract gains three things, and every envelope, example and disposition log from 1.0.0 still validates.

- A disposition log can record which `iteration` of the loop it belongs to.
- The revision brief is a fourth document type, validated like the other three.
- `selector` is marked deprecated. It still validates, so nothing that sets it breaks.

Envelopes from every skill now carry `contract_version: 1.1.0`.

### The ones that affect what you can trust

**The merge step now runs each skill's scripted checks itself.** Before this release, the model wrote one file holding both the scripted and the judged findings, and the merge step trusted it. A model could drop a scripted finding, or relabel a judged finding as scripted, and the envelope recorded either as fact, at high confidence. Now `merge.py` runs the skill's own `checks.py` and takes the scripted lane only from that output. A finding's lane comes from the skill's declaration, never from the model. A judged finding with no stated confidence now defaults to `medium`, not `high`.

**A judged finding whose prose is an object now fails the merge instead of being stringified.** A location written as an object used to become that object's Python representation, which was contract-valid text and read as nonsense.

**Every skill was re-measured on Sonnet and Haiku, in one run set, `bench-2026-10-28`.** That is why every version moved: `critique-accessibility` to 0.2.0 and the other six to 0.1.1. Two published verdicts changed, both on Sonnet. `critique-microcopy` now reads "no pass on this tier (qualifies via haiku)": the baseline's location recall rose to 0.973 against the skill's 0.947, while the skill still wins precision 0.910 to 0.349. `critique-usability` now reads "below baseline".

**The consistency floors were re-derived from the shipped versions.** The floor moved from 0.450 to 0.404 on Sonnet, and from 0.309 to 0.357 on Haiku. One shipped skill now sits below a floor: `critique-argument` on Haiku, at 0.343. Its ship verdict stands, because a floor gates a new skill when it ships and a re-measure does not reopen a shipped one. We say so rather than leave the number to be found.

**`critique-argument`'s hedge-density check has a documented false-positive class.** It fires on arguments that hedge only their genuinely uncertain claims, and its README now says so, with the two fixtures that show it.

### `critique-accessibility` checks 27 of WCAG 2.2's 55 Level A and AA criteria

It adds five success criteria it can check from markup and declared CSS: 1.3.4 Orientation, 1.3.5 Identify Input Purpose, 2.4.7 Focus Visible, 2.5.8 Target Size (Minimum) and 4.1.3 Status Messages. Its benchmark corpus was corrected along the way. Every earlier artifact, including the clean one, carried real defects nobody had planted, such as form fields with no `autocomplete` token, so a correct finding on them counted against the skill's precision. The old corpus is kept frozen beside the new one, so earlier results stay reproducible.

### Smaller changes

- The `--gate` exit codes are exercised on every shipped skill, and the CI recipe for other repositories covers any of them (`docs/how-to/gate-in-ci.md`).
- Each skill's README states the version that ships, and a test holds it there.
- The benchmark harness keeps the response of a cell it refuses or that fails contract validation, and it records how many attempts each cell took.
- The documentation site's diagram labels no longer clip.

### What changed in the plan

**Disposition telemetry and cross-library composition moved to v0.4.0+.** Both were v0.3.0 gate conditions. Telemetry needs months of real-use dispositions, and the cross-library workflow was not built, so holding v0.3.0 for them would have kept the fixes above from anyone installing the plugin. **BYOR (bring your own rubric) moved to v0.4.0+ earlier,** on 2026-11-03. **The declared conformance tier stays Convergent,** although no Gold check is now blocked.

### Still open, stated rather than buried

- `critique-argument` on Haiku is below the consistency floor, as described above.
- Consistency still has no uncertainty estimate, because the variance method cannot band it.
- Haiku's acceptance bands are 2.3 times wider than Sonnet's, so the cheap tier is the weaker test.

## 0.2.0 - 2026-10-15

**One new skill, a documentation site, and the receipts behind every published number made whole.**

None of the six original skills changed what it checks or how it critiques, and none of their versions moved.

### A seventh skill: `critique-forms`

**`critique-forms` reviews HTML forms for how easy they are to fill in, especially on a phone.** It
checks input types and the keyboards they bring up, autofill, field widths, how required and optional
fields are marked, password rules, button labels, and layout. Try it with something like "check how
easy this sign-up form is to fill in on a phone". For WCAG conformance, use `critique-accessibility`.
For the wording of error messages, use `critique-microcopy`.

Its 24 criteria share one namespace, `FORMS`. Most of them were stated independently by two or more of
the 16 sources behind the skill, so the library wrote one rubric rather than crediting each finding to
a single publisher. Each criterion still names its own sources.

**Its numbers, including the weak ones.** On the benchmark's seeded forms, it found 98 of 105 planted
defects on haiku, where the generic baseline prompt found 46. On sonnet it found 95, where the baseline
found 86. Most of that comes from deterministic checks that need no model, which find 18 of the 21
planted defects on their own. The part that needs judgment is weak: the model named 4 of 15 judged
instances on each tier. On sonnet, its precision beats the baseline's only narrowly, 0.317 against
0.303, and that margin is smaller than the variation between repeated runs. The verdict and the checks behind it are in
[ADR 0037](docs/internal/decisions/0037-critique-forms-ship-verdict.md).

### The documentation site

**Every skill, criterion and measured result can now be read on the documentation site at
[product-on-purpose.github.io/critique-skills](https://product-on-purpose.github.io/critique-skills/).**
There is a page per skill, an explorer for every criterion ID, and a filterable table of every
measured benchmark result. The site is built from this repository's own files, so nothing lives only
there. The README is now a short front door that links into it.

### The ones that affect what you can trust

**Every skill now has Sonnet figures from the current benchmark harness.** Four runs on 2026-10-14
measured `critique-accessibility`, `critique-argument`, `critique-docs` and `critique-microcopy` on
the more expensive tier, each with the generic baseline prompt beside it. They are published as
evidence, and they do not replace the scoreboard's figures.

**The current harness does not reproduce our original Sonnet figures, and we say so beside them.**
The benchmark was rewritten to run the skill you install, instead of a prompt the benchmark assembled
itself. Run that way, `critique-clarity`'s location precision on Sonnet read 0.541. Its published band
of run-to-run variation is 0.403 to 0.466, and our own rule counts a miss wider than the band itself
as a failure. Most
of the move comes from a change in output shape: the skill now reports a repeated problem as one
finding instead of listing each repeat separately. Of the four skills measured on 2026-10-14,
`critique-microcopy` landed inside its published bands, `critique-argument` and
`critique-accessibility` each missed one figure narrowly, and `critique-docs` missed by one stray
finding. The original figures remain the measurement of record, with that caveat stated beside them.

**The bar for run-to-run consistency is now set per tier.** A skill's findings have to agree with
themselves across repeated runs on the same file. The single bar of 0.309 came from one early
measurement. It is now 0.450 on Sonnet, and it stays 0.309 on Haiku until the core skills have current
Haiku data. Every shipped skill clears both, so no skill changed status.

**Severity is now scored.** Every seeded defect has always recorded the severity it was planted at,
and until now nothing read it. The results now say how often a skill's finding carries that same
severity. Read the judged half: the scripted half agrees perfectly by construction. On the judged
half, Haiku agrees less often than Sonnet wherever the two differ.

**The benchmark runs each skill against a clean copy of the plugin.** Before this release, the skill
under test ran from inside this repository, with the expected answers for every test file a few
folders away and with permission to write there. Each run now gets a fresh copy with the benchmark
folder and every example folder removed. A run that changes or deletes a file in its copy fails, and
so does a run set that changes anything in the repository outside its own output folder.

**Every benchmark run records which Claude Code version it ran under.** The build machine installs
one pinned version, and every run writes down the version it found before its first model call. The
versions behind earlier runs are recorded as inferred from publish dates, and labeled that way.

**`critique-accessibility` now says what it does not check.** It checks 22 of WCAG 2.2's 55 Level A
and AA success criteria, and its scope statement used to claim the A and AA criteria required for AA
conformance. It now says that a report with no findings is not a conformance claim. Its reference
file lists the other 33 criteria with the reason each one is not checked, and a test keeps that list
and the skill's own criteria from drifting apart. No check changed.

### What changed in the plan

- **`critique-deck` is dropped.** A critique of markdown slide source sees the words, but not the
  visual presentation that makes a slideshow work.
- **The proposed checkout skill is now `critique-payment-checkout`.** It waits on a research pass
  that decides how much of a checkout a static page can show.
- **The library follows version 0.17 of the Advanced Skill Library Standard.** Each skill now
  declares its version where the Standard says to look for it, and no version number changed.

### Still open, stated rather than buried

- **`critique-usability` still does not beat the generic baseline on Sonnet.** Re-measured through
  the current harness, it trails on both location metrics, by gaps smaller than either side's
  run-to-run spread.
- **`critique-accessibility` checks 22 of WCAG 2.2's 55 Level A and AA success criteria.** Five of
  the others can be checked from static markup and are planned, with a paid re-measure. Most of the
  rest need a rendered page, live interaction, media files or several pages, which a static review
  does not have.
- **`critique-dataviz` has no date.** It depends on a chart-spec corpus generator that nobody has
  scoped yet.

### The part worth admitting

**From its first live run until this release, the benchmark ran every skill with the answer keys
within reach.** The expected findings for every test file sat inside the folder the benchmark handed
to the skill. Nothing told a run to look there, and each run worked from a different folder. But
nothing recorded which files a run opened, so we cannot prove that none did. That includes the run
behind `critique-forms`' published figures, on 2026-10-03.

The same fix turned up a sharper case, one we introduced ourselves. On 2026-10-14, an example added
to `critique-forms` was a byte-for-byte copy of one of its own test files, with the expected findings
beside it. No measurement ran `critique-forms` after that date, so no published number was affected.
The example stays in the plugin, because the test files and their answers are public in this
repository anyway, but the benchmark can no longer see it.

## 0.1.6 - 2026-08-16

**Three things that had never actually been run, run for the first time. All three were broken.**

No criterion changed, no skill's judgment changed, and no published number moved.

### The one that affects you

**A critique could hang instead of finishing.** Each skill can hand the work to a separate reviewer that starts with a clean slate, which is how the library keeps a critique honest about work you wrote yourself. That reviewer was told where to find the skill's own scripts using a path that only worked if you happened to be sitting in the library's own folder. From anywhere else it could not find them.

It did not stop and say so. It went looking, and when the obvious places did not turn one up it began searching your drives. In our test it scanned two entire drives and never came back.

The reviewer is now told exactly where the skill lives, and told in as many words to stop and say it does not know rather than go looking. Searching for a missing path is not a fallback; it is the failure.

If you have ever had a critique sit there doing nothing, this is very likely why, and it is fixed.

### The ones that affect what you can trust

**Every published score now shows its spread.** The results tables report one number per skill per tier, and each of those is five separate runs pooled together. Those five runs disagree with each other more than the single number suggests. One accessibility figure published as 0.306 came from runs measuring 0.529, 0.294, 0.353, 0.118 and 0.235.

That spread is now published alongside the scores, computed from the same committed evidence with no new runs. Read it before treating any single figure here as precise. Two things it makes visible: the cheaper model tier is noticeably less consistent than the more expensive one, and the run-to-run agreement figure has no error bar at all, which we now say plainly rather than leave implied.

**The command that reproduces our numbers could never have run.** The benchmark workflow is the thing that lets someone else check our figures on infrastructure we do not control. It had one missing setting that made it exit immediately, before reaching a model, on every attempt. It had never been tried, because trying it costs money and it only ever runs on request. Fixed, and there is now a test that fails if it regresses.

### Still open, stated rather than buried

The benchmark can currently only reproduce the cheaper tier's half of our published figures. The expensive tier hits a second version of the same searching problem, in a different place, and no run on it has completed yet. Until that is resolved the published figures remain the ones we measured originally, and nothing here claims otherwise.

### The part worth admitting

The reviewer's broken path was the *same mistake* the previous release fixed one layer up. That release moved a script "because that path resolves", rewrote six files to match, and left the reviewer's own instructions pointing at the old location. Its own recorded lesson was that the instruction a run follows is the one it actually reads, and it did not apply that lesson to itself. There is now a test that checks the commands rather than the prose around them.

## 0.1.5 - 2026-08-09

**The skills stop doing arithmetic in their heads.**

No criterion was added, removed, or re-scored. No run envelope was touched. What changed is the last step of how a critique is assembled.

### The problem

Every critique ends by combining what the automated checks found with what the model judged, ranking it, keeping the important findings, counting what was left out, and tallying the result. Until now the skills were told to do that in prose, by hand, every time.

They were not reliable at it. Measured against a small model, **only 2 runs in 7 produced a usable report.** The critiques themselves were fine. The bookkeeping was wrong: a tally that did not add up, or a field filled in where it should have been left empty. Good work, discarded over arithmetic.

The counting is now done by a script that ships with each skill, which also refuses to hand back a report that does not pass its own validation. **After the change: 3 of 4 runs usable, and none of the remaining failures were bookkeeping.**

### The part worth admitting

The first two attempts at this fix did not work, and we only found out by running the skills the way you actually use them: from an ordinary folder, with the plugin installed somewhere else. The script could not be found from there, and each time a skill could not find it, it fell back to writing a readable summary instead of a structured report.

That is a worse failure than the one being fixed, because a readable summary looks fine to a person and is unusable by anything automated. The script now sits in the same place as the checks each skill already runs, which is a path that has worked in every release so far.

### Also

The benchmark tool that produces our published numbers no longer inherits whatever else you happen to have installed when it runs, so two people running it now measure the same thing.

## 0.1.4 - 2026-08-09

**The API key is gone from this project entirely, including from our own benchmark tool.**

No skill behavior changed. No criterion was added, removed, or re-scored. No run envelope was touched.

### What changed

The last release explained that you never needed an API key to use these skills, and split the packaging so it stopped looking like you did. One thing stayed behind: our own benchmark tool, the one that produces the published performance numbers, still called a paid API and still needed a key to run.

That is gone too. The benchmark now reaches the model through Claude Code itself, signing in from a Claude subscription rather than a key. The API client package has been deleted from this repository, along with the separate dependency file that carried it.

**There is now no API key anywhere in this project, for you or for us.** Installing it pulls exactly one small open-source package, which is all it ever needed.

### Why this is more than tidiness

We publish numbers about how well our own skills perform. The tool that produces those numbers exists so that somebody who does not trust us can re-run the measurement and check. That argument only works if re-running it is actually practical, and requiring a separate paid API account put a bill between a skeptical reader and the receipt. Now it costs whatever your existing Claude subscription already costs.

### Also

We found and corrected three documents that still described the old arrangement. One of them was our security policy, which is public, and which was telling readers we required a key we no longer use.

## 0.1.3 - 2026-08-07

**This library never needed an API key from you, and now it stops looking like it does.**

No skill behavior changed. No criterion was added, removed, or re-scored. No run envelope was touched.

### The problem

Installing this plugin's one Python dependency, with the obvious command, also installed an Anthropic API client you have no use for.

That was our packaging mistake, not a requirement. The dependency file listed two things: the small open-source package the skills actually need, and an API client that only our own benchmark tool uses. Anyone reading that reasonably concluded they were expected to bring an API key.

**You are not.** A skill is a set of instructions that the AI assistant you are already using reads and follows. It never places a call of its own, so there is nothing to authenticate and nothing to pay for beyond whatever you already have.

The two are now separate files. The default one installs a single package. We verified it by running every skill on a machine with the API client deliberately absent: all six work.

### The explanation, for anyone who wants it

There is a new page, [The benchmark harness, and why it does not affect you](docs/explanation/the-benchmark-harness.md). It opens by answering the question directly and telling you that you can stop reading there.

If you carry on, it explains the one tool in this repository that *can* use an API key: what it does, why a library about honest measurement keeps it around, and why it has never actually been run. Short version: we publish numbers about how well our own skills perform, and that tool exists so somebody who does not trust us can re-run the measurement and check. It is a receipt, not a feature.

### Also

The check on whether the right skill gets picked, out of the six, now runs on both of the AI models we measure against. Both score 18 out of 18.

## 0.1.2 - 2026-08-07

**The release where we stopped reasoning about the runtime and started asking it.** Every fix below came from running something and reading the answer, and two of them contradicted a confident conclusion written down earlier in this repository.

**No skill behavior changed.** No criterion was added, removed, or re-scored; no run envelope was touched; the measured numbers in `bench/results/` are the v0.1.0 numbers. If you are reading these notes to see whether the figures moved, they did not.

**If you installed v0.1.1, upgrade.** It shipped a subagent nobody wrote.

### The subagent nobody wrote

Claude Code finds subagents by looking for markdown files in the `agents/` folder, and it loads every one it finds. This plugin had a `README.md` in there, describing the folder. So it was being loaded as a subagent, called `README`, with no description and no purpose. Silently, with no warning.

We found it by loading the plugin and asking what subagents it had. The answer came back with two names where there should have been one.

The cause was not ours. The family quality standard this library is graded against **required** a documentation file in that folder, so following the rule created the problem. That rule is withdrawn upstream, and the file is gone. What it explained has moved into the architecture documentation, along with the lesson: `agents/` holds subagent definitions and nothing else.

### Telling two skills apart

`critique-accessibility` and `critique-usability` both review interfaces, and neither said what it did *not* cover. So "check the colour contrast on this landing page" went to the usability skill, when contrast is an accessibility question.

Worth saying how this was found: not by review. The case had been written into our own test fixture as an obvious one that could not possibly go wrong. It went wrong. Both descriptions now name the other.

### Two new things that check the library rather than describe it

**A "does it actually run" check.** Every other test in this project installs its dependencies first, so none of them saw what a real install looks like: a download and nothing else. That blind spot is exactly how v0.1.1 shipped a crash. There is now a check that runs every skill the way a brand-new user's machine would, with nothing installed, and requires it to fail with a clear instruction rather than a wall of Python errors. Then it installs the dependency and requires everything to work. Both halves matter; checking only the second is what missed the original bug.

**We now measure whether the right skill gets picked.** Six skills that all do critique is a real problem: when you ask for "feedback on this document," something has to choose. Until now nothing tested that choice. It is now measured, by loading all six descriptions the way you get them and asking. **18 out of 18.**

One finding from that worth passing on: the choice is not perfectly repeatable. The same question can get different answers on different days, so a single run proves nothing. The measurement runs each question several times and reports how often the answers agreed.

### Conformance

Outstanding issues above our declared quality tier went from five to zero. Four of the five were bugs in the grader, not in this library, and are fixed upstream. Nothing now blocks the top tier. We are staying at the current one anyway, because claiming a tier is a promise to keep meeting it, not a score to bank.

## 0.1.1 - 2026-08-05

**What outside eyes found in the first release.** v0.1.0 went public and was listed in the
`product-on-purpose` marketplace on 2026-08-04. Two external validators were then pointed at it, the
first time this library had been checked by anything it did not write itself. This release is what
they found, plus the open items the v0.1.0 handover had carried.

**No skill behavior changed.** No criterion was added, removed, or re-scored; no run envelope was
touched; the measured numbers in `bench/results/` are the v0.1.0 numbers, unchanged. If you are
reading these notes to decide whether the figures moved, they did not.

**If you installed v0.1.0, upgrade.** The most important fix here is that a fresh install could
crash before it read anything.

### The install crash

`critique-skills` needs one Python package, `jsonschema`. Claude Code's `/plugin install` clones a
repository; it does not install Python packages. In v0.1.0 that package was imported the moment any
skill's scripted lane loaded, so on a machine without it you got a raw Python traceback on the very
first command of the five-minute quickstart, with no indication of what to do about it. The remedy
was documented, but only in `QUICKSTART.md`, which is not a file an agent reads before running a
skill.

Now the import happens only when it is actually needed, and if the package is missing you get three
lines naming the exact command to run instead of a traceback. The prerequisite is also stated in
every skill's protocol and in the `critique-critic` subagent, where an agent will actually encounter
it. Related: the subagent's documented commands said `python`, which does not exist on stock Linux
or macOS; they now say `python3`.

### Telling the six skills apart

Six sibling skills in one namespace, all of them about critique, is a routing problem, and nothing
in the pipeline was testing for it: each skill's trigger fixture is validated in isolation, so no
instrument ever compared one description against another. Three pairs turned out to be genuinely
hard to separate. `critique-argument` and `critique-clarity` both claimed proposals and memos, and
each one's own fixture asserted that generic requests like "give me feedback on this document"
should fire **it**. `critique-microcopy` and `critique-usability` both claimed error states.
`critique-accessibility` and `critique-docs` both used the phrase "heading structure" while meaning
different things by it.

Each description now says what it does **not** cover and names the sibling that does. That had to go
in the description rather than the body, because the body is not read until after a skill has
already been chosen.

There is also a new `evals/joint-routing.eval.json`: 18 queries meant to be scored with all six
descriptions in view at once, including four lifted verbatim from the skills' own fixtures where
each is currently claimed by a different skill. It is deliberately not scored in CI, and the fixture
says why in its own file.

### Evidence that had quietly stopped being true

Every example artifact in `skills/*/examples/` records a sha256 of its own contents. On any Windows
checkout, all 22 of those recorded hashes were wrong, and had been since they were written: git
stores the files with Unix line endings and Windows checkouts convert them, which changes the bytes
and therefore the hash. The repository was correct; every Windows copy of it was not; and because
nothing read the hashes, nothing noticed. The v0.1.0 handover had listed this as something that
*would* happen if anything ever checked. It had already happened.

Both halves are fixed: the line endings are now pinned, and there is a test that recomputes every
recorded hash so this cannot silently rot again.

### New documentation

- **An architecture pair.** [`docs/explanation/architecture.md`](docs/explanation/architecture.md)
  is the shape: five parts, how one critique runs, and what the design refuses to do.
  [`docs/explanation/architecture-detail.md`](docs/explanation/architecture-detail.md) is the
  reasoning behind each choice, and what would count as changing the architecture rather than
  fixing a bug.
- **A provenance record for the calibration run set**, which three separate documents had flagged as
  missing. It is explicit about being written after the fact by a session that was not present, and
  lists what it cannot establish rather than inferring it. It also corrects a previously published
  count and records two anomalies nobody had noticed.

### Conformance

Above-tier findings went from five to zero, mostly by fixing the grader rather than this
repository: four of the five were defects in `agent-skills-toolkit`, which grades every plugin in
the family, and are fixed upstream. Nothing blocks Gold now. The declared tier stays Convergent
(Silver), because declaring Gold is a commitment to keep meeting it, not a score to claim once.

## 0.1.0 - 2026-08-03

**Critique that has to show its work.** Ask a general-purpose model to review your document, page,
or argument and you get fluent commentary that changes between runs, cites no standard, and has no
way to be wrong. `critique-skills` answers that for one job: every finding a skill in this library
produces names a permanent criterion ID that traces to a published external standard, not to the
model's own taste, carries a severity on a shared 0-4 scale, points at a location specific enough to
navigate to unaided, and quotes or measures its evidence rather than characterizing it. And the
library publishes its own performance instead of asserting it: every skill below is scored against a
seeded-defect corpus with known ground truth, five times per artifact, on two pinned model tiers,
against the same rubric-free generic prompt a skill has to beat to ship.

**Six skills, all shipping active, each against a real published standard:**

- **`critique-accessibility`** (WCAG 2.2 AA) - contrast, alt text, heading structure, link text,
  keyboard and screen-reader access. Location-level recall 0.988 (Haiku) / 0.965 (Sonnet) against a
  baseline of 0.376 / 0.776, precision 0.875 / 0.672 against 0.258 / 0.293 - see the calibration
  story below for why this is version 0.1.1, not 0.1.0.
- **`critique-clarity`** (Federal Plain Language Guidelines, Williams' *Style*) - readability,
  passive voice, sentence length, nominalization density, audience fit. Location-level recall 0.780
  (Haiku) / 0.890 (Sonnet), beating baseline on both tiers.
- **`critique-usability`** (Nielsen's 10 heuristics; HTML/markdown UI specs and mockups, not live
  applications) - location-level recall 0.800 on Haiku against a baseline that found nothing at all;
  the Sonnet tier is a real but narrow win, recall +0.028 at a small precision cost.
- **`critique-docs`** (Diataxis) - ties the baseline on location-level recall but needs a third as
  many claims to do it (32 claims at 0.875 precision versus the baseline's 102 at 0.275): it ships on
  precision, not on finding defects the generic prompt misses.
- **`critique-microcopy`** (NN/g error-message guidelines) - beats baseline on both tiers, both
  metrics, cleanly: location-level recall 0.920 / 0.960 against 0.813 / 0.840.
- **`critique-argument`** (Toulmin model) - beats baseline on both tiers, both metrics, but carries
  the thinnest consistency margin in the slate: 0.371 against the 0.309 stretch-gate floor on Haiku,
  a margin a different set of five runs could plausibly move.

**The calibration story, in two sentences.** `critique-accessibility` 0.1.0 shipped, then lost to
the unrubricked generic prompt on location-level recall on both pinned tiers (0.176 against 0.376 on
Haiku, 0.306 against 0.776 on Sonnet) - the skill was finding the right defects and then failing to
say where. Version 0.1.1 fixed exactly that reporting defect and nothing else, recall moved to 0.988
and 0.965, and both versions are published side by side in the results tables because a results page
that deletes its own failure once fixed is an advertisement, not a measurement.

**Worked examples for every skill.** `examples/` ships nine self-contained pages: one walkthrough
per skill above, an artifact, its critique, and a human's disposition on each finding, plus three
cross-cutting recipes covering a CI quality gate, a multi-round revision loop, and delegating to the
clean-context `critique-critic` subagent. Every page states plainly which parts you can reproduce
bit-for-bit yourself (the scripted lane) and which are curated from this library's own validated
golden fixtures (the judged lane); nothing in the folder presents authored content as a live run.
Start at `examples/README.md`, organized by what you are trying to do rather than by file.

**Known limitations, stated so you do not have to infer them:**

- The corpus is generated by a deterministic seeded generator, not collected from real documents; it
  measures whether a skill finds defects of a known kind, planted deliberately, not real-world
  performance.
- Precision is a conservative lower bound: a genuinely correct finding that was not planted counts
  against a skill rather than for it.
- The results only cover two pinned model tiers (`claude-haiku-4-5-20251001`, `claude-sonnet-5`) on
  a single date; these numbers decay and are not a claim about any other model.
- k=5 carries real sampling noise; `critique-argument`'s Haiku margin over the consistency floor is
  0.062, small enough that a different five runs could move it either way.
- The accessibility calibration corpus is unusually id-rich, and the fixed skill's location strategy
  leans on element ids first; how much of the 0.176-to-0.988 gain survives on markup without ids is
  not yet measured.
- The measurement grid's provenance is documented after the fact
  (`docs/internal/execution/P3-provenance.md`) rather than from a committed, independently
  reproducible harness log, and the calibration run's own provenance record is still an open item
  for v0.2.
- No human acceptance data exists yet; disposition-based acceptance rate is a v0.2 measure, not a
  v0.1.0 one.

Full numbers, every unflattering one stated first: `bench/results/README.md`. Per-skill ship
reasoning: `bench/results/verdicts.md`. Install path: the product-on-purpose marketplace, which
pins this release's tag, or `npx skills add product-on-purpose/critique-skills`; see
`QUICKSTART.md` for a no-branch first run, or `examples/README.md` for a worked walkthrough of
every skill.
