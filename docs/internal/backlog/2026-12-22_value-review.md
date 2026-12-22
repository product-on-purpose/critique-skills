# Value review, 2026-12-22: what would help users most

**The best next step is to make the scripted checks right on real documents, and only then to make
the plugin easier to adopt.** On the benchmark the scripted checks raise no false alarm on any clean
document, and about four in five of their findings match a planted defect. On real pages and
documents, close to half of the scripted findings a reviewer judged were wrong. A GitHub Action or a
slash command would only bring more people to that result sooner.

Four reviewers looked at the repository on 2026-12-22: a new user's first hour, the usefulness of the
output, the engineering and backlog, and the wider field. They were subagents, not people. This page
ranks what they found. Each item is an entry in [enhancements.md](enhancements.md) or
[new-components.md](new-components.md), which hold the detail.

## What was found

**Reproduced by the author of this page**

- `critique-clarity`'s scripted gate failed 10 of 10 of this project's own documents, including
  `README.md` and `SECURITY.md`. A gate that nothing passes carries no information.
- `critique-argument` failed the gate on 4 of 4 documents that argue nothing, such as `QUICKSTART.md`,
  because they contain no conclusion words.
- `critique-accessibility` reports `<input type="submit" value="Sign in">` as an unlabelled field, an
  SVG with a `<title>` as having no text alternative, "See all..." as not matching "See all HTML
  references", and a field hidden by `class="hidden"` as unlabelled.
- An em dash in a flagged sentence stopped a critique completely. That is fixed in v0.4.0.
- When two runs of a skill are compared, what both report is right far more often. On Haiku,
  precision for the model's findings rises from 0.28 to 0.50, and true findings per document fall from 0.75 to 0.55. On
  Sonnet it rises from 0.23 to 0.32, and they fall from 0.96 to 0.87. This used committed
  results and cost nothing. The corpus counts a real but unplanted problem as wrong, so true
  precision is higher than these figures.
- `critique-accessibility` took 57 seconds on a page with 4,000 style rules and 2,000 elements. A page
  nested 1,500 levels deep stops three skills.
- The repository has 3 stars. `pm-skills`, by the same maintainer, has 887.

**Reported by a reviewer, not reproduced here**

- Of 226 scripted findings judged by hand on 21 real pages, 27 real documents and 6 constructed
  screens, 51 were worth fixing, 69 were true but trivial, and 106 were wrong. One agent made those
  judgements.
- No other cross-domain critique library was found that publishes its own recall, precision and
  consistency, losses included. That is what sets this one apart.

## The ranked backlog

Size is S (a session or less), M (one to three sessions) or L (more).

| Rank | Item | What a user gets | Size | Needs |
|---|---|---|---|---|
| 1 | E112 (false alarms in the HTML checks) | Findings on real pages they can trust | S | Nothing |
| 2 | E114 (a set of real documents, judged by hand) | A published error rate for real documents, not only planted ones | M | The maintainer to check a sample |
| 3 | E113 (a clarity gate that good writing can pass) | A usable clarity gate | M | E114, then a paid re-measure |
| 4 | E89 (unassessed input) | "Not assessed" instead of a false pass or a false fail | M | Gate G4 |
| 5 | E116 (first-run fixes) | A first critique that works by following the page | S | Nothing |
| 6 | N6 (a `/critique` command) | One command instead of choosing among seven skills | M | Gate G7 |
| 7 | E115 (agreement between runs) | A short list of findings that two runs agree on | M | Nothing |
| 8 | E104 (a GitHub Action) | A gate in CI from one line | M | Nothing, but best after 1 and 4 |
| 9 | E119 (introduce it from the sibling libraries) | People who would use it hear of it | S | The maintainer's yes |
| 10 | E99 (disposition-log helper) | Accept or reject findings without writing JSON | S | Nothing |
| 11 | E120 (accepted findings as a checklist or issues) | Findings end up where work is tracked | S | Best after E99 |
| 12 | E105 (baseline gate) | A gate on a page that is not clean yet | M | Nothing |
| 13 | E121 (remember a rejected finding) | The same finding is not argued twice | M | E99 |
| 14 | E123 (judge the unplanted findings) | An honest precision figure | S | About two hours of the maintainer's time |
| 15 | E92, E93 and E110 (location scoring) | Published figures that are measured correctly | M | Gate G5 |
| 16 | E118 (group repeated findings) | Ten copies of one problem become one finding | M | A paid re-measure |
| 17 | E49 (a first tutorial) | A guided first use | M | Best after 5 and 6 |
| 18 | E117, E124, E125 (file names, slow pages, cheaper re-measures) | Fewer dead ends, and faster fixes | S each | Nothing |

**Why this order.** Items 1 to 4 decide whether the output is worth reading. Items 5 to 9 decide
whether anyone reaches it. Items 10 to 13 decide whether they come back. A new skill is not on the
list: seven skills with few users do not need an eighth, and E114 would change how the next is built.

## Larger bets

These are the ideas with the most room to make the library different, not only better. All but the
last two have an entry.

- **Findings with a track record.** Print, beside each finding, how often that rule was right when
  measured, and how many runs agreed. No tool the review looked at does this. E115 is the first half;
  the per-rule figure needs E114's data.
- **Bench your own reviewer (E57).** Let anyone score their own prompt, model or tool against this
  corpus. The honest scoreboard then becomes something others use.
- **Say what was not checked (E122).** `critique-accessibility` covers 27 of 55 criteria. Listing the
  other 28 in each result stops a clean result being read as compliance.
- **Know the reader (not filed).** A small project file that names the audience and the accepted terms,
  so clarity and microcopy stop flagging words the reader knows.
- **Critique only the change (not filed).** Report only findings on lines a pull request touched. It is
  close to E105, and which is better depends on how teams use the Action.

## Considered and not recommended

- **A general pull-request reviewer, a browser-based accessibility scanner, or a compliance badge.**
  Strong products own the first two, and a badge would claim more than 27 of 55 criteria support.
- **Rewriting the document automatically.** The library's rule is that a person decides.
- **An MCP server.** It would help people outside Claude Code, but nobody has asked, and the Action
  reaches more of them for the same work.
- **N10 (a changelog skill).** Its own entry calls it the weakest of the five.

## What this review does not know

- Whether anyone outside this project uses the plugin, and what for. All 36 issues are the maintainer's.
- Whether the wrong-finding rate holds under a second judge. E114 exists to settle that.
- How the model's findings do on real documents. No paid run was made, so only the scripted half was
  examined.
