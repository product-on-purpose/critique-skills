---
id: E129
title: "A first use anyone can follow, and a library of examples"
type: plan
status: draft
created: 2026-12-29
updated: 2026-12-31
linked-effort: docs/internal/backlog/enhancements.md
linked-release: null
requires-human-review: true
---

# Plan: a first use anyone can follow, and a library of examples (E129, E130)

**The documentation is complete enough, but it is not easy enough.** A new user can find how to install
the plugin and how to start a critique. The pages then hand them JSON, and ask them to write more JSON by
hand. This plan makes the first use short and plain (E129), and then builds examples that show the
plugin at work (E130). The maintainer asked for both on 2026-12-29. The five decisions below were ruled on 2026-12-31.

## How the pages were reviewed

On 2026-12-29 one Claude model played three first-time readers. Each started at `README.md` and
followed only the links the pages offer. No plugin was installed and no critique was run, so whether a
reader succeeds is **inferred**. The defects listed under "What is wrong" are **verified** against the
files, except where a line says otherwise.

| Reader | Words before the first useful action (approximate) | Would they reach their goal? (inferred) |
|---|---|---|
| A product manager with a memo to improve | 600 to the install command, 1,100 to a prompt | Unlikely. They get a data record and no plain-English route |
| A developer with a sign-up form | 600 to the install command, 1,250 to a prompt | Probably. Each finding names a place and a fix |
| Someone deciding in five minutes | 800 to the sample finding | Mostly. They see one finding's fields, not what appears on screen |

## What the recorded run changed

Step 1 of Part 1 ran on 2026-12-31, and [the whole exchange is here](first-run.md). **The first reply opened
with a readable table and put the JSON below it, without being asked.** So a new user may get a readable
result at once, which is better than this plan assumed. Four things follow:

- **Defect 1 is smaller than it looked, but the pages are still wrong.** `QUICKSTART.md` tells the reader to
  expect "not a paragraph of prose", and never mentions a table.
- **The follow-up prompt stays, as a fallback.** No skill asks for the table, and one skill page says to
  return the output verbatim. One run cannot show that the table always appears.
- **A live run can find more than the example page shows.** This one returned seven findings: the six
  scripted ones, and one judged finding at severity 3 on `WCAG-2.4.5`. A page that tells a new user what
  to expect must promise only the scripted ones.
- **E131 (a skill that prints its own summary) becomes a question of reliability,** not of a missing feature.

**Three more runs followed the same day, on the maintainer's yes** ([recorded here](three-more-runs.md)). Every
first reply was readable before any JSON, in four of four runs. Its layout varied, and the second prompt gave
a plain table every time. So the pages promise a readable summary, and teach the second prompt for a table.

**Part 1 is written on that basis:** the quickstart, the README's "Try it" block and install steps, and the
tutorial. Step 6, the glossary, is not written. The reader test has not been run again. No run has recorded
the fix and the second review, and the tutorial warns that the second review may still fail on `WCAG-2.4.5`.

**Done on 2026-12-31, with no model run:** the eight small errors, a ninth in `docs/tutorials/README.md`,
and Part 2 steps 1 to 4. Each example page opens with "At a glance", carries a prompt that needs no checkout,
and has a corrected document that follows its decision log. A live run has now confirmed
each prompt ([recorded here](example-prompt-runs.md)). One of the ten recorded first replies was mostly JSON, so the
pages now say what to type when that happens.

## What already works, and stays

- [Before you run a critique](../../../../reference/running-a-critique.md) answers which skill to use,
  what is sent to a model and how long a run takes. The reader test rated it the best beginner page.
- The README's sample finding, and the "Try" and "Not this skill" lines on each skill card.
- The quickstart's expected results, which match what the script prints today.
- The labels that separate what a script found from what a model judged.

## What is wrong

### The path a new user takes

1. **No beginner page shows a readable result.** `QUICKSTART.md` step 3 says a run returns an envelope,
   "not a paragraph of prose", and never says that the user can ask for a plain table.
2. **Acting on a finding means writing JSON.** Step 4 of `QUICKSTART.md` asks for a file with a
   64-character hash, then a validator that needs `PYTHONPATH`. It never says the simplest thing: tell
   Claude which findings to fix.
3. **The README's install block mixes three things.** One `bash` block holds commands typed into Claude
   Code, commands typed into a terminal, and a different way to install. It does not say Python is needed.
4. **The README explains itself before it helps.** Badges, a status note about consistency floors and
   a positioning section come before the install command. The page is about 3,800 words long.
5. **There is no tutorial.** `docs/tutorials/README.md` says "None yet", and says that six skills
   shipped. There are seven. This is E49 (a first tutorial).

The plugin does have a readable report, `python -m contract.validate --gate --report markdown`. It is
not the answer to item 1. It lists only the findings that failed the gate, so on the quickstart's own
sample it prints "Gate passed" and nothing else. Only the CI guide mentions it.

### The examples

6. **No example is quick.** Each skill's page runs from about 1,700 to 2,400 words, and the prompt
   comes late. The three pages the reader test read show no on-screen output and no corrected document.
7. **A plugin user cannot follow them as written.** Their paths assume a checkout of this repository.
8. **Two pages promise output the scripts no longer give.** The `forms` and `microcopy` pages promise
   eight scripted findings, and each script now lists seven. The `forms` page also says "the exact JSON
   below" and prints none. E128 (stale sample envelopes) covers the same cause in `skills/`.
9. **Nothing shows a before and after with a real second run,** or a run that finds nothing to fix.

### Small errors

| Where | Error |
|---|---|
| `README.md`, Documentation section | Says the criteria explorer has 96 IDs. There are 125 |
| `README.md`, comment in the skill shelf | Says the scoreboard is above. It is below |
| `site/src/content/docs/index.mdx` | Says six domains and leaves out forms |
| `site/src/content/docs/index.mdx` | Says the worst consistency is 0.309. The README says 0.201 |
| `docs/how-to/dispositions.md` | Shows a clarity run that reports an accessibility criterion |
| `examples/docs/README.md` | Says the output was printed on 2026-12-19, above a timestamp from August |
| `examples/README.md` | Calls the quickstart five minutes. The quickstart says ten |
| `QUICKSTART.md` | Names three next pages as code text, not links |

## The work

### Part 1: first use (E129)

1. **Capture one real run first.** Nobody has recorded what a new user sees on screen. Install the
   plugin, paste the prompt, and save the whole exchange, including the request for a plain table.
   Every later page quotes this, so nothing is written from a guess. It is one model run.
2. **Correct the small errors** in the table above. This needs no decision.
3. **Rewrite `QUICKSTART.md` around the plain path:** install, critique one file, ask for a table, tell
   Claude which findings to fix, run it again. The disposition log moves to its how-to page.
4. **Split the README's install block** into numbered steps that say where to type each command.
5. **Write the first tutorial** (E49), on a document the reader would recognise as their own kind of work.
6. **Add a one-page glossary** of the words the pages cannot avoid, such as finding, severity and gate.

### Part 2: the library of examples (E130)

Every example answers four questions on its first screen: what went in, what was typed, what came back,
and what changed.

| Step | What | Model runs |
|---|---|---|
| 1 | A short first screen for each of the seven existing pages. The detail stays below it | 0 |
| 2 | One prompt per example that works from an installed plugin, with no checkout | 0 to write, 1 each to confirm |
| 3 | Correct the `forms` and `microcopy` counts, and add a test that compares each page's count with its script | 0 |
| 4 | A corrected document for each example, with the scripted checks run again on it | 0 |
| 5 | A clean result: one document where the skill finds nothing to fix | 0 for the scripted half |
| 6 | One sign-up form through forms, accessibility and usability, showing what each skill adds | 3 |
| 7 | A one-to-two-page memo for a product manager, with a summary they could forward | 1 or 2 |
| 8 | The seven live flagship runs | 7, under E83's phase 4 |

**This extends E83 (best-in-class examples) and does not replace it.** The rulings made there on
2026-11-15 still hold: a live run gets one attempt and is committed unedited, realistic documents come
from sibling libraries where one exists, flagships sit beside the walkthroughs, and the maintainer
decides on the findings and is named.

## Decisions

**All five were ruled A on 2026-12-31, on the maintainer's delegation.** The maintainer read the options and
the recommendations, and asked the agent to proceed on its best judgment. The maintainer did not rule on
each one separately, so any of them can be reopened. D3's later change is filed as E131 (a skill that
prints its own readable summary). D5 allows one recorded run of two prompts, and nothing after it.

**D1. How much of the README changes?** A: keep its structure and the three doors, and put a short "Try
it" block above them. B: restructure the page. C: change only the install block. **Recommendation: A**,
medium confidence. The three doors are an earlier ruling, and `scripts/check-readme-links.mjs` holds
them to the site's front page.

**D2. Which skill does a new user run first?** A: `critique-accessibility`, whose findings are concrete
and easy to check. B: `critique-clarity`, as today. C: `critique-forms`. **Recommendation: A**, medium
confidence. [Before you run a critique](../../../../reference/running-a-critique.md) already warns that
clarity's checks are strict, and E113 (a passable clarity gate) is still open. A first run should not
need that warning.

**D3. Should a skill print a readable summary itself?** A: not yet. The pages teach a follow-up prompt,
and the change is filed for later. B: change the skills now. **Recommendation: A**, high confidence for
the order. B is probably the better product, but it changes what the model is told, so it moves
versions and needs a ruling on measurement
([ADR 0044](../../../decisions/0044-carry-scores-forward-when-the-benchmark-sees-no-change.md)).
The transcript from Part 1 will show how much it matters.

**D4. Where do the examples live?** A: in the seven existing folders, with a gallery page at
`examples/README.md`. B: in a new folder. **Recommendation: A**, high confidence. The site already
publishes those folders, and a second set would drift from the first.

**D5. How many model runs may this use?** A: one run now for the transcript, then ask again with a count.
B: approve steps 2, 6 and 7 together, about 11 to 12 runs. C: B and E83's seven flagships.
**Recommendation: A**, high confidence. The first transcript may change what the others should show.

## How we will know it worked

Run the same reader test again, on the same terms, and compare it with the table at the top. The target:

- The first useful action comes within 200 words of the top of the README.
- Each reader reaches their goal without meeting JSON, a hash or `PYTHONPATH`.
- One person who has never used the plugin follows the quickstart, and says where they stopped. A model
  playing a reader cannot replace this.

The prompt, to be reused as it stands:

> Play three readers in turn, each starting at README.md and following only the links the pages offer:
> (1) a product manager with a memo to improve, who does not know what JSON, an "envelope" or a "gate"
> is; (2) a front-end developer with an HTML sign-up form; (3) someone deciding in five minutes whether
> this is worth installing. Read whole every page you land on. For each reader, record the path taken,
> the words read before the first useful action, every unexplained term, every point where you were
> unsure what to do, and whether they reached the goal. Do not read internal docs, the changelog, the
> benchmark or source code. Separate what you verified from what you inferred.

## What this plan does not know

- How often a run opens with a readable table. It did in the one run recorded.
- Whether each suggested prompt starts the right skill. The accessibility prompt did.
- Whether the install steps work on a machine that has never had Python.
- The accessibility, argument and usability example pages were not read whole in this review.
- Whether real users stop where the model readers did. Nobody has reported it.

## Related items

- E49 (a first tutorial): becomes step 5 of Part 1.
- E83 (best-in-class examples): keeps the live flagship runs.
- E99 (a helper for disposition logs) and E120 (accepted findings as a checklist): either would shorten
  the last step of a first use. Neither blocks this plan.
- E128 (stale sample envelopes): do it with step 3 of Part 2, because both have one cause.
- E113 (a passable clarity gate): decides when clarity is a good first example again.
