# The bench

Every quality claim this library makes is a computed number or it is not made. The bench is what
computes it: a deterministic seeded-defect corpus, a scoring module that reads only manifests and
run envelopes, and a frozen baseline to compare against.

This document is the design, frozen at phase A4 step 1. The corpus and the modules do not exist
yet; the harness implementation stage builds them exactly as specified here. Sections marked
**(next stage)** describe an interface that is frozen but unbuilt.

- Domain-plugin API and the worked toy example: [`generator/README.md`](generator/README.md)
- Ground-truth record per artifact: [`generator/manifest.schema.json`](generator/manifest.schema.json)
- Output format every run produces: [`../contract/README.md`](../contract/README.md)
- Why the tolerance rules are shaped this way:
  [ADR 0015 (location tolerance: per artifact type)](../docs/internal/decisions/0015-location-tolerance-per-artifact-type.md)

## The pipeline, at a glance

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#eef2ff','primaryBorderColor':'#c7d2fe','lineColor':'#6366f1','fontFamily':'system-ui, sans-serif'}}}%%
flowchart LR
  seed["Root seed +<br/>generator version"]:::infra --> gen["bench/generator<br/>domain plugins"]:::gen
  gen --> corpus["bench/corpus/<br/>artifacts + manifests<br/>corpus.lock.json"]:::corpus
  corpus --> skillrun["Skill runs<br/>k=5, pinned model"]:::run
  corpus --> baserun["Baseline runs<br/>frozen generic prompt"]:::run
  skillrun --> env["Run envelopes<br/>contract-valid"]:::env
  baserun --> env
  corpus -. "ground truth" .-> metrics["bench/metrics<br/>recall, precision,<br/>consistency, clean FP"]:::metrics
  env --> metrics
  metrics --> results["results.json"]:::results
  results --> table["Published tables<br/>bench-results markers"]:::infra
  classDef infra fill:#f1f5f9,stroke:#cbd5e1,color:#334155;
  classDef gen fill:#ddd6fe,stroke:#a78bfa,color:#4c1d95;
  classDef corpus fill:#dcfce7,stroke:#86efac,color:#166534;
  classDef run fill:#e0f2fe,stroke:#7dd3fc,color:#075985;
  classDef env fill:#eef2ff,stroke:#c7d2fe,color:#3730a3;
  classDef metrics fill:#fef9c3,stroke:#fde047,color:#854d0e;
  classDef results fill:#fce7f3,stroke:#f9a8d4,color:#9d174d;
```

In text: a root seed and the generator version feed `bench/generator`, which builds the corpus of artifacts and manifests locked by `corpus.lock.json`. That corpus drives two kinds of runs, skill runs (k=5, pinned model) and baseline runs (a frozen generic prompt), both producing contract-valid run envelopes. The corpus's manifests, as ground truth, and those envelopes both feed `bench/metrics`, which computes recall, precision, consistency, and clean-artifact false-positive rate into `results.json`. The published tables in this repository, marked by the `bench-results` comments, are generated from that file, never hand-edited.

## Layout

```
bench/
  README.md                     this file
  generator/                    the deterministic corpus generator and its domain plugins
  metrics/                      recall, precision, consistency, and the location resolvers
  baseline/                     frozen generic prompt and its runner
  corpus/                       generated artifacts and their manifests
    <domain>/<recipe>.<ext>
    <domain>/<recipe>.manifest.json
    corpus.lock.json            root seed, generator version, sha256 of every manifest
    _frozen/<version>/<domain>/<recipe>.<ext>, <recipe>.manifest.json
                                 byte-identical snapshots the generator no longer produces in
                                 their original form, kept so old run envelopes stay scorable.
                                 See `bench/corpus/_frozen/README.md`.
  results/
    runs/<skill>/<artifact>/*.json       contract-valid run envelopes, run set `p3-2026-07-31`
    runs-cal1/<skill>/<artifact>/*.json  contract-valid run envelopes, run set `cal1-2026-08-01`
    probes/<set>/<artifact>/*.json       probe envelopes: validated, scored nowhere. Outside the
                                          `runs*` glob on purpose, so a probe cannot pool into a
                                          scored cell
    results.json                         the computed numbers for every committed run set,
                                          machine-readable (see `bench/results/README.md`,
                                          "Reproduction", for the actual scoring commands: this
                                          design section's per-run-set path convention below was
                                          never how the committed file is laid out on disk)
```

Nothing in `corpus/` is hand-edited, ever. It is generator output, and a hand edit breaks the
determinism check on the next CI run, which is the intended behaviour. `corpus/_frozen/` is the one
exception to "generator output": it holds past generator output the generator no longer produces,
kept byte-identical on purpose. `bench/generator/verify.py` excludes it from the determinism check
for exactly that reason; see `bench/corpus/_frozen/README.md`.

## Corpus design

30 scored artifacts: 26 across the six launch domains and 4 in the `forms` domain, added for
`critique-forms` (N2), plus 3 unscored `toy` fixtures. Accessibility grew from 4 to 5 artifacts on
2026-10-27 ([E67 (accessibility expansion)](../docs/internal/backlog/enhancements.md)), when
`critique-accessibility` added five more WCAG 2.2 AA criteria. Clarity grew from 4 to 6 on
2026-12-14 in the E80 corpus re-plan (output-bound lane slots, see "Output-bound budget" below).

| Domain | Skill | Status | Artifacts | Clean | Artifact type | Namespaces |
|---|---|---|---|---|---|---|
| clarity | critique-clarity | core | 6 | 1 | `markdown-prose` | `PLAIN`, `WILLIAMS` |
| accessibility | critique-accessibility | core | 5 | 1 | `html` | `WCAG` |
| usability | critique-usability | core | 4 | 1 | `html` | `NNG` |
| docs | critique-docs | stretch | 4 | 1 | `markdown-tree` | `DIATAXIS` |
| microcopy | critique-microcopy | stretch | 4 | 1 | `markdown-prose` | `NNG` |
| argument | critique-argument | stretch | 3 | 1 | `markdown-prose` | `TOULMIN` |
| forms | critique-forms | N2 (v0.2.0) | 4 | 1 | `html` | `FORMS` |
| toy | none | fixture | 3 | 1 | `markdown-prose` | `TOY` |

This satisfies S-03 AC-3 (at least 20 artifacts, at least 3 per core domain, at least 1 clean per
core domain) with margin, and S-05's per-skill floor of at least 3 artifacts including at least 1
clean. Clean artifacts are not padding: they are the only place a false positive can be observed
without a human adjudicating whether an unplanted finding is genuine.

`bench/generator/verify.py`'s `verify_composition` now enforces this margin, rather than relying on
a point-in-time recount. It is run by `python -m bench.generator verify --corpus bench/corpus`. It
applies AC-3's per-domain floor to every domain in this table except `toy`. S-05's spec (line 71)
holds every skill's contributed domain, core or stretch, to the identical floor, not only the three
launch-core ones. A domain that shrinks below 3 artifacts, or loses its one clean artifact, now
fails CI's corpus job.

`critique-microcopy`'s artifact type depended on S-05 OQ-2, which the microcopy pipeline has now
decided in [ADR 0018](../docs/internal/decisions/0018-microcopy-artifact-format-annotated-context.md):
annotated context, so the type is `markdown-prose` with one message block per paragraph and the
paragraph rule applies unchanged. The `string-list` alternative and its item-index rule are still
specified below, unused by any v0.1 domain, because both rules were written before the decision so
that it would not reopen this design.

### Invariants

The generator enforces these at build time and CI re-checks them. Several are load-bearing for the
tolerance rules, which is the point: a tolerance that depends on the corpus staying a certain shape
must be paired with a constraint that keeps it that shape.

| Invariant | Why |
|---|---|
| At most 6 paragraphs per section in `markdown-prose` and `markdown-tree` | Caps what a heading-only location can be credited for, see the tolerance rules |
| At most one planted defect per criterion per section, or per top-level `<section>` in HTML | Makes the greedy match assignment unambiguous in practice |
| Every element of an injectable class carries a content-derived `id`, in clean and seeded artifacts alike | An exact location is always available, and an `id` never signals a plant |
| Recipe ids and paths reveal nothing: no criterion, no count, no `clean` or `defect` token | The artifact path reaches the skill under test |
| No defect `description` shares a 6-token shingle with its artifact | S-03 AC-8: the defect must not be findable by string search |
| Every artifact has a schema-valid manifest, and `defects` is present even when empty | An empty array asserts "clean"; a missing key asserts only "not recorded" |
| Artifact bytes are UTF-8, no BOM, LF, one trailing newline, NFC | Byte-identity across platforms |

A frozen copy under `corpus/_frozen/` already satisfied every one of these invariants at the build
that produced it, and `bench/tests/test_frozen_corpus.py` re-checks the ones that still apply
(schema-valid manifest, hash matches its own bytes). It is exempt only from re-verification against
the current generator, because the current generator no longer produces it; see
`bench/corpus/_frozen/README.md`.

### Output-bound budget

A skill reports every severity 3 and 4 finding, but at most five below severity 3. ADR 0043
(output-bound lane slots, which lands with the E80 build in PR 194) gives the scripted lane at most
three of those five. A planted defect that cannot fit in its lane's slots can never appear in an
envelope, so it scores as a miss no skill caused. `bench/tests/test_corpus_output_budget.py` holds
every live seeded artifact to two budgets, by running each skill's own scripted lane on it:

| Budget | Why |
|---|---|
| At most 3 scripted findings below severity 3 | The scripted lane's slots. Counted from the lane's real output, so an unplanted finding or a plant that fires twice uses a slot too |
| Those scripted findings plus the judged-lane plants below severity 3: at most 5 | The whole bound. The judged lane is non-deterministic, so its plants are counted, not its findings |

The generator cannot check these at build time, because it does not run the skills. Before
2026-12-14, five artifacts broke the first budget and seven correctly detected plants could not be
emitted. The re-plan moved those plants to recipes with room: two into the new `clarity-005` and
`clarity-006` each, and one each into `accessibility-003`, `forms-002` and `microcopy-003`. The eight
changed artifacts' old bytes are frozen under `corpus/_frozen/v2/`.

### Prerequisites

Two repository-level changes the harness stage needed before the first corpus commit. Both have
since been made; they are kept here because they are load-bearing for corpus reproducibility and a
reader restoring this setup elsewhere still needs them.

**1. `.gitattributes`, committed 2026-08-04:**

```
bench/corpus/** -text
```

Without it, git normalizes line endings on checkout and every recorded `artifact_sha256` is wrong on
Windows. AC-1 cannot pass without this line.

**2. `pytest.ini`, whose `testpaths` originally named only `contract/tests`:**

```
testpaths = contract/tests bench/generator/tests bench/metrics/tests bench/baseline/tests bench/tests
```

The five unit-test scenarios S-03 AC-4 requires (perfect run, empty run, duplicate findings,
location-tolerance edge, clean-artifact false positive) live in `bench/metrics/tests`
(`test_score_ac4.py`, one test function per scenario) and are invisible to `pytest` until every one
of these paths is listed. `bench/baseline/tests` covers the post-processing rule (S-03 AC-5) and
`bench/tests` covers `bench/report.py`, the results-table generator (S-03 AC-6).

The `bench` tree is a package rooted at the repository root, matching `contract/`: every module has
an `__init__.py` and every entry point is `python -m bench.<module>`. `jsonschema` is already the
single permitted runtime dependency in `requirements.txt`, and the bench adds none.

### Content and licensing

Corpus text is original generated content about invented subject matter: a fictional municipal
utility, a fictional SaaS console, a fictional documentation set. It contains no reproduced rubric
text, no real product names, and no third-party prose, honouring the paraphrase policy in
[ADR 0006 (copyright paraphrase policy)](../docs/internal/decisions/0006-copyright-paraphrase-policy.md).
Criterion identifiers appear in manifests, never in artifacts.

> **Corpus license.** The contents of `bench/corpus/`, both the generated artifacts and their
> manifests, are licensed under the
> [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
> You may copy, redistribute, adapt, and build on them for any purpose, including commercially,
> provided you give appropriate credit to the critique-skills project and indicate whether changes
> were made. This differs from the rest of the repository, which is Apache-2.0. See
> [ADR 0005 (licensing: Apache-2.0 repo, CC-BY-4.0 corpus)](../docs/internal/decisions/0005-licensing-apache-and-cc-by.md).

---

## Location tolerance

This is the S-03 OQ-1 answer. Reasoning is in
[ADR 0015 (location tolerance: per artifact type)](../docs/internal/decisions/0015-location-tolerance-per-artifact-type.md);
the rules themselves are normative here.

A finding's `location` is free text, by
[ADR 0012 (location grammar)](../docs/internal/decisions/0012-location-grammar-freetext-plus-reserved-selector.md).
A manifest's location is structured. Scoring bridges them in two steps:

1. **Resolve.** Parse the finding's free text into a set of anchors, using the artifact itself as
   the vocabulary. The scorer re-derives the artifact's structure from its bytes, after checking
   them against `artifact_sha256`, so the manifest carries an anchor and not a line map.
2. **Compare.** Apply the artifact type's tolerance to decide whether a resolved anchor names the
   same place as the planted one.

Tolerance is keyed on `artifact_type`, not on the skill. Two skills critiquing the same artifact
type are scored by the same rule, which is what makes a cross-domain comparison mean anything.

### What a hit needs, and where each part comes from

Scoring one defect as hit or miss reads exactly these inputs, and the manifest is required to carry
every one of them that the artifact bytes cannot supply. Checked field by field against
`manifest.schema.json` at the contract freeze.

| Input | Source | Notes |
|---|---|---|
| Criterion to match | `defects[].criterion` | Exact string equality against `finding.criterion` |
| Which tolerance rule applies | `artifact_type` | Per artifact, not per domain or skill |
| The planted anchor | `defects[].location`, per `kind` | `paragraph`, `heading_path`, `css`, `element_id`, `item_index` and `item_key`, or `page_path` |
| The page, for `markdown-tree` | `artifact` | One artifact is one page |
| The vocabulary to resolve a finding into | The artifact bytes | Re-derived by the scorer after checking `artifact_sha256` |
| Which envelopes belong to this artifact | `artifact_sha256` against `run.artifact_sha256` | The join; the path is a convenience |
| The claims to score | `findings[].location` plus `instances[].location` | A finding with `n` instances is `n+1` claims |

Two fields are deliberately not inputs to matching. `defects[].severity_expected` never decides
whether a claim matches; since results version 1.3.0 it is compared afterwards, on matched pairs
only, to give `severity_agreement`. `defects[].description` is meta-language for a human reader,
never matched against anything, because matching on it would reward a skill for guessing the
generator's wording.

`sentence` is recorded and unscored, so a truth of kind `paragraph` needs only `paragraph`; the
enclosing section is re-derived from the artifact rather than read from the manifest, which is why
`heading_path` is optional on that kind rather than required.

**Tolerance is not a constant. It is a function of whether adjacency carries meaning.** Prose
paragraphs are adjacent in meaning, so a defect can honestly be described as sitting a paragraph
either side of where it was planted. Items in a string list are not adjacent in meaning: item 4 and
item 5 are unrelated strings, and crediting one for the other would be crediting a wrong answer.
That principle, not a taste for round numbers, sets every window below.

### The block parser (normative)

Used by `markdown-prose` and `markdown-tree`. The metrics module owns this definition; the
generator asserts its own addresses against it at build time. The generator's copy
(`bench/generator/blockparse.py`) is deliberately independent, and `bench/tests/test_block_parser_parity.py`
checks that the two agree, including the fence rule below: a fence closes only on the opener's
character at least as long as the opener, and an unclosed fence runs to the end of the document.

A blank line contains only whitespace. Blocks are maximal runs of non-blank lines separated by blank
lines, except that a fenced code block (opened by ``` or `~~~`) runs to its closing fence regardless
of blank lines inside it. A block is a **paragraph** unless, after up to 3 leading spaces, its first
line begins with any of:

`#` plus a space (ATX heading), `-` `*` `+` plus a space or a digit run plus `.` or `)` plus a space
(list), `>` (blockquote), ``` or `~~~` (fenced code), `|` (table row), `<` plus a letter, `/`, or `!`
(HTML block), or four spaces or a tab (indented code). A two-line block whose second line is all `=`
or all `-` is a setext heading, not a paragraph.

- **Paragraph index** is the 1-based position among paragraph blocks in document order.
- **Heading path** for a block is the titles of its enclosing ATX headings, outermost first, with
  the leading `#` markers, one following space, and any trailing `#` markers removed, then trimmed.
- **Heading comparison** normalizes: NFC, casefold, collapse internal whitespace to single spaces,
  trim, then strip trailing characters in `.,:;!?`.

### `markdown-prose` and `markdown-tree`

**Resolution.** From the normalized location text, extract:

| Anchor | Recognized as |
|---|---|
| Paragraph number | `paragraph <n>`, `para <n>`, `paragraph <ordinal>`, `<ordinal> paragraph` |
| Line number | `line <n>`, `lines <n>-<m>`, mapped to the paragraph blocks those lines fall in |
| Section by number | `section <n>`, meaning the nth level-2 heading in document order |
| Section by title | a heading title in backticks or quotes, or the longest heading title of at least 4 characters appearing as a substring of the location text and matching exactly one heading |

`<ordinal>` is a frozen table: `first` through `twentieth`, plus `last`. No locale, no inflection
library. When a section anchor is present, a paragraph ordinal is read as an ordinal **within that
section**; otherwise it is read document-wide. This is why the manifest records both the
document-wide `paragraph` and the `heading_path`.

**Tolerance, for a truth of kind `paragraph`.** Resolve the finding to a set of paragraph indices:

- a paragraph anchor at index `p` contributes `{p-1, p, p+1}`;
- a section anchor contributes every paragraph index under that heading, including nested
  subsections;
- when both are present, the window is **clipped to the named section**, because a finding that
  asserted a section should be held to it;
- when neither is present, the location is **unresolvable**.

HIT if `truth.paragraph` is in the resolved set.

**Tolerance, for a truth of kind `heading-path`.** HIT if the finding resolves a section anchor
whose normalized title equals the last element of `truth.heading_path` (and, when the finding gives
a fuller path, that path matches as a suffix), or if the finding resolves a paragraph index whose
block is immediately before or immediately after the heading in block order.

**Sentence index is recorded and not scored.** The manifest carries it for human review and for a
finer v0.2 tolerance. Requiring it in v0.1 would score a correct paragraph-level finding as a miss.

**Why heading-only locations are credited.** "Section 2, hero banner" is the methodology's own
example of a good location, so rejecting it would make the metric disagree with the constitution.
The over-credit it buys is bounded by the corpus invariant of at most 6 paragraphs per section: a
heading-only location can be worth at most a 1-in-6 guess, uniformly, by construction. **The
tolerance rule and the generator constraint are one design.** Changing either without the other
silently changes what every published number means.

`markdown-tree` adds one step in front: the finding must not name the wrong page. One artifact is
one page, so the page a truth sits on is the manifest's own `artifact`, and the manifest records a
`page_path` only for a truth of kind `page-path`, where the page is the whole of what the defect is
about. A page anchor in a finding is a path appearing in the location text, compared after
normalizing separators to `/` and with a trailing `.md` optional.

- For a truth of kind `page-path`, resolving the page **is** the match.
- For any other truth kind, a finding that resolves a page anchor must resolve it to this artifact,
  and is a MISS otherwise; a finding that names no page is not penalized for it, because it was
  handed one page and had no reason to name it. Then apply the `markdown-prose` rule.

The asymmetry matters: requiring every `markdown-tree` finding to name its page would score almost
every correct finding as a miss, and ignoring a page anchor entirely would credit a finding that
pointed at a different page.

### `html`

**Resolution.** Parse the artifact with `html.parser` into an element tree, recording for each
element its tag, `id`, classes, structural CSS path, and document position. Then extract:

| Anchor | Recognized as |
|---|---|
| Element id | a `#id` token, or a bare token equal to a known `id` |
| CSS selector | a quoted or backticked selector, resolved by a bounded engine: tag, `#id`, `.class`, descendant, child, and `:nth-of-type` only |
| Element by kind and ordinal | `the <ordinal> <noun>`, over a frozen noun table: link to `a`, image to `img`, button to `button`, heading to `h1` through `h6`, field to `input`, `select`, `textarea`, table to `table`, list to `ul`, `ol` |
| Element by content | a quoted string of at least 8 characters that is the text content of exactly one element |

A selector outside the bounded engine is unresolvable. The corpus never records one outside it, so
the bound costs no ground truth.

**Tolerance.** HIT if a resolved node is the truth node, an ancestor of it at element distance 1 or
2, or a descendant of it at distance 1.

The asymmetry is deliberate. Naming the containing `<figure>` for an `<img>` with a bad `alt` is a
navigable location; naming `<body>` is not, and two levels is where that line falls in the corpus's
own markup. Naming a child, the `<span>` inside the offending `<button>`, is still the same control.

Because the generator gives every injectable element a content-derived `id`, the exact-match path is
always available to a skill that wants it, and the tolerance is a fallback rather than the norm.

### `string-list`

**Resolution.** Parse the artifact into an ordered list of `(key, value)` pairs. Extract:

| Anchor | Recognized as |
|---|---|
| Item number | `item <n>`, `string <n>`, `message <n>`, `<ordinal> item` |
| Item key | a token equal to a known key, compared case-sensitively |
| Item content | a quoted substring of at least 8 characters matching exactly one value |

**Tolerance: zero.** HIT only if a resolved index equals `truth.item_index` exactly, or a resolved
key equals `truth.item_key` exactly. Adjacency in a string list carries no meaning, so there is no
neighbourhood to be generous about.

Every item has a position, so a truth is always kind `item-index` and carries `item_index`; a keyed
list records `item_key` beside it rather than instead of it. There is no `item-key` anchor kind, and
the two fields are two ways to name one item, not two kinds of item.

### Unresolvable locations

A location that yields no anchor, "throughout the document", "the copy generally", is a MISS for
recall and counts against precision. This is not a penalty bolted on: it is the methodology's own
Part 1 gate ("if a finding cannot name a location, the framework fails") expressed as arithmetic. A
skill that cannot say where has not made a falsifiable claim.

---

## Metrics

Computed by `bench/metrics/` from manifests plus contract-valid run envelopes, and from nothing
else. All arithmetic accumulates in integers; a ratio is formed once, at the end, and reported to
three decimal places.

### Claims and assignment

A **claim** is one `(criterion, location)` pair asserted by a run. A finding with no `instances`
contributes one claim. A finding with `n` instances contributes `n+1` claims, one per location.
This makes the contract's two expressions of a recurring breach, `n` separate findings or one
finding with an instance list, score identically, which the contract requires them to be
interchangeable for.

A planted defect is claimed by **at most one** claim. Assignment is greedy over a deterministic
order: candidate pairs are sorted by `(criterion, truth anchor key, claim anchor key, finding id)`,
and each candidate is taken when both sides are still unclaimed. Duplicate findings therefore earn
recall once and cost precision every time, which is the intended incentive. Greedy rather than
maximum-cardinality matching is a documented simplification, safe here because the corpus plants at
most one defect per criterion per section; if collisions are ever observed, maximum matching is a
v0.2 refinement that can only raise scores.

**Criterion match is exact string equality.** A finding that correctly identifies a defect under the
wrong criterion ID is a miss and a false positive. This is conservative on purpose: a criterion ID
is the library's unit of accountability, and crediting near-misses would make the ID meaningless.

### Recall

```
recall = matched planted defects / total planted defects
```

Over seeded artifacts only. A clean artifact contributes zero to both sides, so it is excluded from
the denominator rather than scored as a perfect or a failed run.

A planted defect is matched when some claim has the same criterion ID and a location that resolves
within that artifact type's tolerance to the planted location.

### Precision (conservative)

```
precision = claims matched to a planted defect / all claims emitted
```

Over every artifact, clean ones included. The denominator is claims derived from `findings[]` in the
envelope; suppressed findings are excluded, because a suppressed finding is never shown to a user
and cannot mislead one.

**A finding that is genuinely correct but was not planted counts against precision.** v0.1 has no
adjudication step, so there is no honest way to tell a real unplanted defect from a hallucinated
one. This understates skill quality by an unknown amount and is recorded as S-03 OQ-2, accepted for
v0.1 with human adjudication tooling on the v0.2 roadmap. It is stated in every results table rather
than in a footnote, because a number this conservative is only defensible if it is labelled.

### False positives on clean artifacts

```
clean_fp_rate = claims on clean artifacts / number of clean artifacts
```

Reported separately, as a mean claims-per-clean-artifact, because precision aggregated over the
whole corpus hides the behaviour that matters most to a user: what the skill says about a document
with nothing wrong with it. A skill with strong recall and a clean-artifact rate above 1 is a skill
that invents work.

### Consistency

k=5 runs of the same skill against the same artifact on the same pinned model.

```
consistency = mean over the 10 unordered pairs of J(A, B)
J(A, B)     = |M| / (|A| + |B| - |M|)
```

where `A` and `B` are the two runs' claim sets and `M` is a maximal matching between them under the
same predicate recall uses: same criterion ID, locations within tolerance. When both sets are empty,
`J = 1.0`: two runs that both correctly found nothing agree perfectly.

The matching must be **symmetric**, or the result is not a similarity measure. Candidate pairs are
sorted by `(criterion, min(key_a, key_b), max(key_a, key_b))` before the greedy pass, so
`J(A, B) = J(B, A)` by construction. This is the easiest thing in the module to get wrong and the
hardest to notice.

Two runs that name the same paragraph differently, "Section 2, second paragraph" and "line 84",
score as agreeing, because both resolve to the same anchor. This is the cost ADR 0012 anticipated
when it left `location` as free text, paid down by the resolver rather than left in the numbers.

A second figure is reported beside it:

```
consistency_exact = mean pairwise |A ∩ B| / |A ∪ B| on (criterion, canonical key) sets, zero tolerance
```

The canonical key is the paragraph index when one resolves, else `H:` plus the normalized heading
path, else `?:` plus the normalized location text; for HTML the element id, else the structural CSS
path; for string lists the item index, else the key. Unresolvable locations canonicalize to their
normalized text, so two runs that are both vague agree with each other: consistency measures
repeatability, not quality.

The gap between the two figures is the location-phrasing instability of the skill, and it is worth
publishing on its own.

### Baseline comparison (next stage)

`bench/baseline/prompt.txt` holds the frozen generic prompt text, unchanged for the life of v0.1.0.
`bench/baseline/` runs it against the same artifacts on the same pinned models and maps its free
output to the contract by a documented, fixed post-processing rule. Baseline envelopes carry
`skill: "baseline-generic"` and are scored by exactly the same code path as skill envelopes: same
resolver, same tolerance, same assignment. Any change to the prompt text or the mapping rule after
the first published run invalidates the comparison and requires a new run set.

### Results

`bench/results/results.json` carries every computed number for every committed run set, and the
README results table is generated from it by script with a drift check (S-03 AC-6). No number
appears in any document in this repository that is not present in the committed `results.json`,
and no table is hand-edited. The schema for that file is
[`bench/results/results.schema.json`](results/results.schema.json); the table below is generated
and checked by `bench/report.py`. Each run set is scored into its own file first, then concatenated
into the one committed `results.json` (`bench/results/README.md`, "Reproduction", has the full
per-run-set recipe); regenerating and checking the published table itself needs only:

```
python -m bench.report table --results bench/results/results.json      # regenerate
python -m bench.report table --results bench/results/results.json --check   # verify, exits 1 on drift
```

The block below the two marker comments is generated; hand edits inside it are overwritten by the
next `python -m bench.report table` run and flagged as drift by `--check` in the meantime. The
`unit-python` CI job runs that check against the committed files, for this block and for the
README scoreboard (`bench/tests/test_report.py`), so a results change that skips the regeneration
fails CI. The block's last table splits every skill cell by lane: the judged lane is the model's
findings and the scripted lane is `checks.py`'s.

<!-- bench-results:start -->
<!-- Generated by `python -m bench.report table`. Do not edit by hand: edit `bench/results/results.json` and regenerate. -->

Run set `pooled-2026-07-31-to-2026-12-19`, generated 2026-10-28T18:21:48Z.

**Baseline comparison (location-level, criterion ignored).** The fair cross-condition comparison, first because it is the one the baseline could actually have failed; not pinned at 0.000. A skill passes a tier by beating baseline recall at equal-or-better precision, or by tying recall and winning precision; a tier that wins one metric and loses the other reads "no pass on this tier", annotated with the sibling tier that qualifies the skill if one does. See bench/results/README.md, "Baseline comparison", and bench/results/verdicts.md, "The gate".

| Skill | Version | Domain | Model | Run set | Skill recall (location) | Baseline recall (location) | Skill precision (location) | Baseline precision (location) | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| critique-accessibility | 0.1.0 | accessibility | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.176 | 0.376 | 0.158 | 0.258 | below baseline |
| critique-accessibility | 0.1.1 | accessibility | claude-haiku-4-5-20251001 | cal1-2026-08-01 (baseline from p3-2026-07-31) | 0.988 | 0.376 | 0.875 | 0.258 | beats baseline |
| critique-accessibility | 0.2.0 | accessibility | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.936 | 0.464 | 0.904 | 0.287 | beats baseline |
| critique-accessibility | 0.2.2 | accessibility | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.945 | 0.545 | 0.860 | 0.314 | beats baseline |
| critique-accessibility | 0.1.0 | accessibility | claude-sonnet-5 | p3-2026-07-31 | 0.306 | 0.776 | 0.202 | 0.293 | below baseline |
| critique-accessibility | 0.1.1 | accessibility | claude-sonnet-5 | bench-2026-10-15 | 0.953 | 0.894 | 0.623 | 0.236 | beats baseline |
| critique-accessibility | 0.1.1 | accessibility | claude-sonnet-5 | cal1-2026-08-01 (baseline from p3-2026-07-31) | 0.965 | 0.776 | 0.672 | 0.293 | beats baseline |
| critique-accessibility | 0.2.0 | accessibility | claude-sonnet-5 | bench-2026-10-28 | 0.945 | 0.927 | 0.646 | 0.238 | beats baseline |
| critique-accessibility | 0.2.2 | accessibility | claude-sonnet-5 | bench-2026-12-19 | 0.936 | 0.918 | 0.628 | 0.243 | beats baseline |
| critique-argument | 0.1.0 | argument | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.825 | 0.525 | 0.579 | 0.189 | beats baseline |
| critique-argument | 0.1.1 | argument | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.800 | 0.650 | 0.582 | 0.283 | beats baseline |
| critique-argument | 0.1.3 | argument | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.675 | 0.525 | 0.540 | 0.221 | beats baseline |
| critique-argument | 0.1.0 | argument | claude-sonnet-5 | bench-2026-10-15 | 0.825 | 0.750 | 0.532 | 0.201 | beats baseline |
| critique-argument | 0.1.0 | argument | claude-sonnet-5 | p3-2026-07-31 | 0.775 | 0.725 | 0.470 | 0.228 | beats baseline |
| critique-argument | 0.1.1 | argument | claude-sonnet-5 | bench-2026-10-28 | 0.850 | 0.750 | 0.493 | 0.176 | beats baseline |
| critique-argument | 0.1.3 | argument | claude-sonnet-5 | bench-2026-12-19 | 0.775 | 0.750 | 0.492 | 0.192 | beats baseline |
| critique-clarity | 0.1.0 | clarity | claude-haiku-4-5-20251001 | bench-2026-08-17 | 0.806 | 0.620 | 0.551 | 0.352 | beats baseline |
| critique-clarity | 0.1.0 | clarity | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.780 | 0.540 | 0.419 | 0.329 | beats baseline |
| critique-clarity | 0.1.1 | clarity | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.800 | 0.560 | 0.580 | 0.318 | beats baseline |
| critique-clarity | 0.1.3 | clarity | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.860 | 0.740 | 0.462 | 0.238 | beats baseline |
| critique-clarity | 0.1.0 | clarity | claude-sonnet-5 | bench-2026-09-15 | 0.920 | 0.950 | 0.541 | 0.268 | no pass on this tier (qualifies via haiku) |
| critique-clarity | 0.1.0 | clarity | claude-sonnet-5 | p3-2026-07-31 | 0.890 | 0.880 | 0.434 | 0.335 | beats baseline |
| critique-clarity | 0.1.1 | clarity | claude-sonnet-5 | bench-2026-10-28 | 0.940 | 0.900 | 0.514 | 0.282 | beats baseline |
| critique-clarity | 0.1.3 | clarity | claude-sonnet-5 | bench-2026-12-19 | 0.980 | 0.990 | 0.412 | 0.196 | no pass on this tier (qualifies via haiku) |
| critique-docs | 0.1.0 | docs | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.933 | 0.933 | 0.875 | 0.275 | ties baseline |
| critique-docs | 0.1.1 | docs | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.885 | 0.833 | 0.821 | 0.446 | beats baseline |
| critique-docs | 0.1.2 | docs | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.917 | 0.700 | 0.880 | 0.362 | beats baseline |
| critique-docs | 0.1.0 | docs | claude-sonnet-5 | bench-2026-10-15 | 1.000 | 1.000 | 0.968 | 0.270 | ties baseline |
| critique-docs | 0.1.0 | docs | claude-sonnet-5 | p3-2026-07-31 | 1.000 | 1.000 | 1.000 | 0.238 | ties baseline |
| critique-docs | 0.1.1 | docs | claude-sonnet-5 | bench-2026-10-28 | 1.000 | 1.000 | 0.938 | 0.268 | ties baseline |
| critique-docs | 0.1.2 | docs | claude-sonnet-5 | bench-2026-12-19 | 1.000 | 1.000 | 0.968 | 0.254 | ties baseline |
| critique-forms | 0.1.0 | forms | claude-haiku-4-5-20251001 | bench-2026-10-03 | 0.933 | 0.438 | 0.458 | 0.287 | beats baseline |
| critique-forms | 0.1.1 | forms | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.905 | 0.381 | 0.430 | 0.238 | beats baseline |
| critique-forms | 0.1.2 | forms | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.905 | 0.467 | 0.419 | 0.280 | beats baseline |
| critique-forms | 0.1.0 | forms | claude-sonnet-5 | bench-2026-10-03 | 0.905 | 0.819 | 0.317 | 0.303 | beats baseline |
| critique-forms | 0.1.1 | forms | claude-sonnet-5 | bench-2026-10-28 | 0.943 | 0.810 | 0.352 | 0.301 | beats baseline |
| critique-forms | 0.1.2 | forms | claude-sonnet-5 | bench-2026-12-19 | 0.943 | 0.838 | 0.343 | 0.312 | beats baseline |
| critique-microcopy | 0.1.0 | microcopy | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.920 | 0.813 | 0.831 | 0.581 | beats baseline |
| critique-microcopy | 0.1.1 | microcopy | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.840 | 0.587 | 0.829 | 0.537 | beats baseline |
| critique-microcopy | 0.1.3 | microcopy | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.893 | 0.627 | 0.744 | 0.681 | beats baseline |
| critique-microcopy | 0.1.0 | microcopy | claude-sonnet-5 | bench-2026-10-15 | 0.960 | 0.987 | 0.900 | 0.357 | no pass on this tier (qualifies via haiku) |
| critique-microcopy | 0.1.0 | microcopy | claude-sonnet-5 | p3-2026-07-31 | 0.960 | 0.840 | 0.911 | 0.481 | beats baseline |
| critique-microcopy | 0.1.1 | microcopy | claude-sonnet-5 | bench-2026-10-28 | 0.947 | 0.973 | 0.910 | 0.349 | no pass on this tier (qualifies via haiku) |
| critique-microcopy | 0.1.3 | microcopy | claude-sonnet-5 | bench-2026-12-19 | 0.960 | 0.960 | 0.900 | 0.396 | ties baseline |
| critique-usability | 0.1.0 | usability | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.800 | 0.000 | 0.231 | 0.000 | beats baseline |
| critique-usability | 0.1.1 | usability | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.767 | 0.429 | 0.267 | 0.250 | beats baseline |
| critique-usability | 0.1.2 | usability | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.743 | 0.371 | 0.271 | 0.186 | beats baseline |
| critique-usability | 0.1.0 | usability | claude-sonnet-5 | bench-2026-09-15 | 0.800 | 0.857 | 0.169 | 0.194 | below baseline |
| critique-usability | 0.1.0 | usability | claude-sonnet-5 | p3-2026-07-31 | 0.857 | 0.829 | 0.169 | 0.181 | no pass on this tier (qualifies via haiku) |
| critique-usability | 0.1.1 | usability | claude-sonnet-5 | bench-2026-10-28 | 0.800 | 0.857 | 0.159 | 0.179 | below baseline |
| critique-usability | 0.1.2 | usability | claude-sonnet-5 | bench-2026-12-19 | 0.857 | 0.857 | 0.167 | 0.191 | below baseline |

**Full per-run figures.** Every skill, baseline, model, and domain in this run set; the location-level table above and the rubric-operationalization table below are both derived from these rows. Severity agreement pools both lanes and is mostly the scripted lane's by-design 1.000; the per-lane table at the end carries the judged-lane figure, which is the one that measures a model. It is n/a for `baseline-generic`, which has no criterion-level matches.

| Skill | Version | Model | Domain | Run set | Artifact type | Artifact-runs (k=5) | Recall | Precision | Clean FP rate | Consistency | Consistency (exact) | Unresolvable | Severity agreement |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | accessibility | bench-2026-10-28 | html | 25 | 0.000 | 0.000 | 5.800 | 0.322 | 0.158 | 52 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | accessibility | bench-2026-12-19 | html | 25 | 0.000 | 0.000 | 6.600 | 0.299 | 0.186 | 48 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | accessibility | p3-2026-07-31 | html | 20 | 0.000 | 0.000 | 5.000 | 0.175 | 0.172 | 66 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | accessibility | bench-2026-10-15 | html | 20 | 0.000 | 0.000 | 13.000 | 0.768 | 0.257 | 1 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | accessibility | bench-2026-10-28 | html | 25 | 0.000 | 0.000 | 13.600 | 0.765 | 0.287 | 1 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | accessibility | bench-2026-12-19 | html | 25 | 0.000 | 0.000 | 13.800 | 0.760 | 0.344 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | accessibility | p3-2026-07-31 | html | 20 | 0.000 | 0.000 | 8.200 | 0.653 | 0.326 | 8 | n/a |
| critique-accessibility | 0.1.0 | claude-haiku-4-5-20251001 | accessibility | p3-2026-07-31 | html | 20 | 0.176 | 0.158 | 1.000 | 0.362 | 0.351 | 71 | 1.000 |
| critique-accessibility | 0.1.0 | claude-sonnet-5 | accessibility | p3-2026-07-31 | html | 20 | 0.235 | 0.155 | 1.800 | 0.605 | 0.438 | 65 | 1.000 |
| critique-accessibility | 0.1.1 | claude-haiku-4-5-20251001 | accessibility | cal1-2026-08-01 | html | 20 | 0.976 | 0.865 | 0.600 | 0.625 | 0.625 | 3 | 0.964 |
| critique-accessibility | 0.1.1 | claude-sonnet-5 | accessibility | bench-2026-10-15 | html | 20 | 0.953 | 0.623 | 1.600 | 0.745 | 0.745 | 0 | 0.988 |
| critique-accessibility | 0.1.1 | claude-sonnet-5 | accessibility | cal1-2026-08-01 | html | 20 | 0.965 | 0.672 | 1.200 | 0.808 | 0.686 | 0 | 1.000 |
| critique-accessibility | 0.2.0 | claude-haiku-4-5-20251001 | accessibility | bench-2026-10-28 | html | 25 | 0.936 | 0.904 | 0.800 | 0.711 | 0.661 | 1 | 0.893 |
| critique-accessibility | 0.2.0 | claude-sonnet-5 | accessibility | bench-2026-10-28 | html | 25 | 0.945 | 0.646 | 2.200 | 0.735 | 0.680 | 0 | 0.981 |
| critique-accessibility | 0.2.2 | claude-haiku-4-5-20251001 | accessibility | bench-2026-12-19 | html | 25 | 0.945 | 0.860 | 1.200 | 0.643 | 0.628 | 3 | 0.904 |
| critique-accessibility | 0.2.2 | claude-sonnet-5 | accessibility | bench-2026-12-19 | html | 25 | 0.936 | 0.628 | 1.600 | 0.790 | 0.790 | 0 | 0.990 |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | argument | bench-2026-10-28 | markdown-prose | 15 | 0.000 | 0.000 | 4.600 | 0.625 | 0.389 | 1 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | argument | bench-2026-12-19 | markdown-prose | 15 | 0.000 | 0.000 | 4.400 | 0.654 | 0.375 | 3 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | argument | p3-2026-07-31 | markdown-prose | 15 | 0.000 | 0.000 | 7.000 | 0.600 | 0.363 | 2 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | argument | bench-2026-10-15 | markdown-prose | 15 | 0.000 | 0.000 | 8.000 | 0.807 | 0.570 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | argument | bench-2026-10-28 | markdown-prose | 15 | 0.000 | 0.000 | 9.600 | 0.746 | 0.610 | 1 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | argument | bench-2026-12-19 | markdown-prose | 15 | 0.000 | 0.000 | 8.400 | 0.785 | 0.432 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | argument | p3-2026-07-31 | markdown-prose | 15 | 0.000 | 0.000 | 7.600 | 0.718 | 0.538 | 1 | n/a |
| critique-argument | 0.1.0 | claude-haiku-4-5-20251001 | argument | p3-2026-07-31 | markdown-prose | 15 | 0.775 | 0.544 | 1.200 | 0.371 | 0.286 | 0 | 0.806 |
| critique-argument | 0.1.0 | claude-sonnet-5 | argument | bench-2026-10-15 | markdown-prose | 15 | 0.775 | 0.500 | 2.600 | 0.645 | 0.503 | 0 | 0.839 |
| critique-argument | 0.1.0 | claude-sonnet-5 | argument | p3-2026-07-31 | markdown-prose | 15 | 0.775 | 0.470 | 2.600 | 0.737 | 0.463 | 0 | 0.968 |
| critique-argument | 0.1.1 | claude-haiku-4-5-20251001 | argument | bench-2026-10-28 | markdown-prose | 15 | 0.775 | 0.564 | 1.800 | 0.343 | 0.205 | 1 | 0.871 |
| critique-argument | 0.1.1 | claude-sonnet-5 | argument | bench-2026-10-28 | markdown-prose | 15 | 0.775 | 0.449 | 3.000 | 0.611 | 0.527 | 0 | 0.935 |
| critique-argument | 0.1.3 | claude-haiku-4-5-20251001 | argument | bench-2026-12-19 | markdown-prose | 15 | 0.625 | 0.500 | 0.800 | 0.201 | 0.157 | 4 | 0.880 |
| critique-argument | 0.1.3 | claude-sonnet-5 | argument | bench-2026-12-19 | markdown-prose | 15 | 0.700 | 0.444 | 2.400 | 0.647 | 0.519 | 0 | 0.929 |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | clarity | bench-2026-08-17 | markdown-prose | 20 | 0.000 | 0.000 | 9.600 | 0.567 | 0.435 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | clarity | bench-2026-10-28 | markdown-prose | 20 | 0.000 | 0.000 | 8.000 | 0.481 | 0.396 | 2 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | clarity | bench-2026-12-19 | markdown-prose | 30 | 0.000 | 0.000 | 8.800 | 0.541 | 0.423 | 3 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | clarity | p3-2026-07-31 | markdown-prose | 20 | 0.000 | 0.000 | 8.800 | 0.463 | 0.289 | 6 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | clarity | bench-2026-09-15 | markdown-prose | 20 | 0.000 | 0.000 | 16.600 | 0.729 | 0.501 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | clarity | bench-2026-10-28 | markdown-prose | 20 | 0.000 | 0.000 | 15.200 | 0.713 | 0.547 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | clarity | bench-2026-12-19 | markdown-prose | 30 | 0.000 | 0.000 | 15.200 | 0.744 | 0.578 | 0 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | clarity | p3-2026-07-31 | markdown-prose | 20 | 0.000 | 0.000 | 10.000 | 0.672 | 0.468 | 0 | n/a |
| critique-clarity | 0.1.0 | claude-haiku-4-5-20251001 | clarity | bench-2026-08-17 | markdown-prose | 19 | 0.645 | 0.441 | 4.800 | 0.337 | 0.315 | 14 | 0.983 |
| critique-clarity | 0.1.0 | claude-haiku-4-5-20251001 | clarity | p3-2026-07-31 | markdown-prose | 20 | 0.710 | 0.382 | 8.600 | 0.309 | 0.263 | 18 | 0.958 |
| critique-clarity | 0.1.0 | claude-sonnet-5 | clarity | bench-2026-09-15 | markdown-prose | 20 | 0.800 | 0.471 | 5.400 | 0.450 | 0.361 | 0 | 0.938 |
| critique-clarity | 0.1.0 | claude-sonnet-5 | clarity | p3-2026-07-31 | markdown-prose | 20 | 0.770 | 0.376 | 9.400 | 0.466 | 0.415 | 1 | 0.935 |
| critique-clarity | 0.1.1 | claude-haiku-4-5-20251001 | clarity | bench-2026-10-28 | markdown-prose | 20 | 0.670 | 0.486 | 4.200 | 0.359 | 0.322 | 11 | 0.955 |
| critique-clarity | 0.1.1 | claude-sonnet-5 | clarity | bench-2026-10-28 | markdown-prose | 20 | 0.830 | 0.454 | 5.000 | 0.404 | 0.371 | 0 | 0.952 |
| critique-clarity | 0.1.3 | claude-haiku-4-5-20251001 | clarity | bench-2026-12-19 | markdown-prose | 30 | 0.830 | 0.446 | 4.000 | 0.323 | 0.295 | 13 | 0.952 |
| critique-clarity | 0.1.3 | claude-sonnet-5 | clarity | bench-2026-12-19 | markdown-prose | 30 | 0.950 | 0.399 | 5.600 | 0.409 | 0.363 | 0 | 0.968 |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | docs | bench-2026-10-28 | markdown-tree | 20 | 0.000 | 0.000 | 3.600 | 0.486 | 0.390 | 6 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | docs | bench-2026-12-19 | markdown-tree | 20 | 0.000 | 0.000 | 4.600 | 0.544 | 0.427 | 5 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | docs | p3-2026-07-31 | markdown-tree | 20 | 0.000 | 0.000 | 5.000 | 0.479 | 0.389 | 20 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | docs | bench-2026-10-15 | markdown-tree | 20 | 0.000 | 0.000 | 5.400 | 0.573 | 0.572 | 13 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | docs | bench-2026-10-28 | markdown-tree | 20 | 0.000 | 0.000 | 4.600 | 0.626 | 0.629 | 10 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | docs | bench-2026-12-19 | markdown-tree | 20 | 0.000 | 0.000 | 5.000 | 0.625 | 0.632 | 6 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | docs | p3-2026-07-31 | markdown-tree | 20 | 0.000 | 0.000 | 6.200 | 0.537 | 0.535 | 14 | n/a |
| critique-docs | 0.1.0 | claude-haiku-4-5-20251001 | docs | p3-2026-07-31 | markdown-tree | 20 | 0.933 | 0.875 | 0.000 | 0.842 | 0.675 | 3 | 1.000 |
| critique-docs | 0.1.0 | claude-sonnet-5 | docs | bench-2026-10-15 | markdown-tree | 20 | 1.000 | 0.968 | 0.000 | 0.967 | 0.840 | 0 | 1.000 |
| critique-docs | 0.1.0 | claude-sonnet-5 | docs | p3-2026-07-31 | markdown-tree | 20 | 1.000 | 1.000 | 0.000 | 1.000 | 0.933 | 0 | 1.000 |
| critique-docs | 0.1.1 | claude-haiku-4-5-20251001 | docs | bench-2026-10-28 | markdown-tree | 18 | 0.885 | 0.821 | 0.000 | 0.734 | 0.647 | 3 | 1.000 |
| critique-docs | 0.1.1 | claude-sonnet-5 | docs | bench-2026-10-28 | markdown-tree | 20 | 1.000 | 0.938 | 0.000 | 0.950 | 0.950 | 0 | 1.000 |
| critique-docs | 0.1.2 | claude-haiku-4-5-20251001 | docs | bench-2026-12-19 | markdown-tree | 17 | 0.958 | 0.920 | 0.000 | 0.856 | 0.685 | 1 | 1.000 |
| critique-docs | 0.1.2 | claude-sonnet-5 | docs | bench-2026-12-19 | markdown-tree | 20 | 1.000 | 0.968 | 0.000 | 0.967 | 0.840 | 0 | 1.000 |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | forms | bench-2026-10-03 | html | 20 | 0.000 | 0.000 | 6.400 | 0.324 | 0.182 | 44 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | forms | bench-2026-10-28 | html | 20 | 0.000 | 0.000 | 8.600 | 0.254 | 0.192 | 71 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | forms | bench-2026-12-19 | html | 20 | 0.000 | 0.000 | 7.200 | 0.301 | 0.158 | 71 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | forms | bench-2026-10-03 | html | 20 | 0.000 | 0.000 | 13.000 | 0.718 | 0.539 | 18 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | forms | bench-2026-10-28 | html | 20 | 0.000 | 0.000 | 12.600 | 0.651 | 0.612 | 16 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | forms | bench-2026-12-19 | html | 20 | 0.000 | 0.000 | 12.000 | 0.729 | 0.746 | 16 | n/a |
| critique-forms | 0.1.0 | claude-haiku-4-5-20251001 | forms | bench-2026-10-03 | html | 20 | 0.895 | 0.439 | 3.600 | 0.691 | 0.677 | 0 | 0.979 |
| critique-forms | 0.1.0 | claude-sonnet-5 | forms | bench-2026-10-03 | html | 20 | 0.790 | 0.277 | 9.800 | 0.651 | 0.630 | 0 | 1.000 |
| critique-forms | 0.1.1 | claude-haiku-4-5-20251001 | forms | bench-2026-10-28 | html | 20 | 0.886 | 0.421 | 2.600 | 0.657 | 0.657 | 0 | 0.989 |
| critique-forms | 0.1.1 | claude-sonnet-5 | forms | bench-2026-10-28 | html | 20 | 0.810 | 0.302 | 6.600 | 0.662 | 0.660 | 0 | 0.988 |
| critique-forms | 0.1.2 | claude-haiku-4-5-20251001 | forms | bench-2026-12-19 | html | 20 | 0.905 | 0.419 | 3.800 | 0.717 | 0.713 | 0 | 0.968 |
| critique-forms | 0.1.2 | claude-sonnet-5 | forms | bench-2026-12-19 | html | 20 | 0.914 | 0.332 | 7.600 | 0.704 | 0.680 | 0 | 0.990 |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | microcopy | bench-2026-10-28 | markdown-prose | 20 | 0.000 | 0.000 | 3.400 | 0.325 | 0.471 | 13 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | microcopy | bench-2026-12-19 | markdown-prose | 20 | 0.000 | 0.000 | 2.000 | 0.610 | 0.723 | 2 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | microcopy | p3-2026-07-31 | markdown-prose | 20 | 0.000 | 0.000 | 5.200 | 0.521 | 0.311 | 18 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | microcopy | bench-2026-10-15 | markdown-prose | 20 | 0.000 | 0.000 | 9.200 | 0.714 | 0.887 | 4 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | microcopy | bench-2026-10-28 | markdown-prose | 20 | 0.000 | 0.000 | 9.400 | 0.647 | 0.692 | 18 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | microcopy | bench-2026-12-19 | markdown-prose | 20 | 0.000 | 0.000 | 7.800 | 0.606 | 0.746 | 14 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | microcopy | p3-2026-07-31 | markdown-prose | 20 | 0.000 | 0.000 | 6.000 | 0.610 | 0.659 | 14 | n/a |
| critique-microcopy | 0.1.0 | claude-haiku-4-5-20251001 | microcopy | p3-2026-07-31 | markdown-prose | 20 | 0.840 | 0.759 | 0.000 | 0.768 | 0.768 | 0 | 0.905 |
| critique-microcopy | 0.1.0 | claude-sonnet-5 | microcopy | bench-2026-10-15 | markdown-prose | 20 | 0.947 | 0.887 | 0.000 | 0.924 | 0.924 | 0 | 0.944 |
| critique-microcopy | 0.1.0 | claude-sonnet-5 | microcopy | p3-2026-07-31 | markdown-prose | 20 | 0.920 | 0.873 | 0.200 | 0.853 | 0.853 | 0 | 0.957 |
| critique-microcopy | 0.1.1 | claude-haiku-4-5-20251001 | microcopy | bench-2026-10-28 | markdown-prose | 20 | 0.813 | 0.803 | 0.000 | 0.763 | 0.763 | 0 | 0.869 |
| critique-microcopy | 0.1.1 | claude-sonnet-5 | microcopy | bench-2026-10-28 | markdown-prose | 20 | 0.947 | 0.910 | 0.000 | 0.963 | 0.963 | 0 | 0.944 |
| critique-microcopy | 0.1.3 | claude-haiku-4-5-20251001 | microcopy | bench-2026-12-19 | markdown-prose | 20 | 0.827 | 0.689 | 0.000 | 0.752 | 0.752 | 0 | 0.855 |
| critique-microcopy | 0.1.3 | claude-sonnet-5 | microcopy | bench-2026-12-19 | markdown-prose | 20 | 0.960 | 0.900 | 0.000 | 0.951 | 0.951 | 0 | 0.958 |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | usability | bench-2026-10-28 | html | 20 | 0.000 | 0.000 | 3.200 | 0.443 | 0.434 | 9 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | usability | bench-2026-12-19 | html | 20 | 0.000 | 0.000 | 3.200 | 0.245 | 0.172 | 16 | n/a |
| baseline-generic | 1.0.0 | claude-haiku-4-5-20251001 | usability | p3-2026-07-31 | html | 20 | 0.000 | 0.000 | 7.000 | 0.032 | 0.024 | 107 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | usability | bench-2026-09-15 | html | 20 | 0.000 | 0.000 | 7.400 | 0.659 | 0.522 | 3 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | usability | bench-2026-10-28 | html | 20 | 0.000 | 0.000 | 7.600 | 0.626 | 0.558 | 1 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | usability | bench-2026-12-19 | html | 20 | 0.000 | 0.000 | 6.600 | 0.648 | 0.642 | 1 | n/a |
| baseline-generic | 1.0.0 | claude-sonnet-5 | usability | p3-2026-07-31 | html | 20 | 0.000 | 0.000 | 6.800 | 0.377 | 0.246 | 30 | n/a |
| critique-usability | 0.1.0 | claude-haiku-4-5-20251001 | usability | p3-2026-07-31 | html | 20 | 0.686 | 0.198 | 4.400 | 0.378 | 0.373 | 4 | 0.917 |
| critique-usability | 0.1.0 | claude-sonnet-5 | usability | bench-2026-09-15 | html | 20 | 0.800 | 0.169 | 7.000 | 0.573 | 0.487 | 9 | 0.964 |
| critique-usability | 0.1.0 | claude-sonnet-5 | usability | p3-2026-07-31 | html | 20 | 0.857 | 0.169 | 7.600 | 0.642 | 0.653 | 0 | 1.000 |
| critique-usability | 0.1.1 | claude-haiku-4-5-20251001 | usability | bench-2026-10-28 | html | 18 | 0.633 | 0.221 | 3.800 | 0.357 | 0.345 | 7 | 0.842 |
| critique-usability | 0.1.1 | claude-sonnet-5 | usability | bench-2026-10-28 | html | 20 | 0.800 | 0.159 | 7.600 | 0.474 | 0.439 | 11 | 1.000 |
| critique-usability | 0.1.2 | claude-haiku-4-5-20251001 | usability | bench-2026-12-19 | html | 20 | 0.629 | 0.229 | 3.800 | 0.371 | 0.369 | 6 | 0.909 |
| critique-usability | 0.1.2 | claude-sonnet-5 | usability | bench-2026-12-19 | html | 20 | 0.857 | 0.167 | 7.200 | 0.589 | 0.477 | 8 | 0.967 |

**Rubric operationalization (criterion-level).** Each skill's own recall and precision against its own cited criteria; not a baseline comparison. `baseline-generic` has no rubric to cite, so none of its claims can ever match a planted defect's criterion string and its criterion-level recall and precision are structurally 0.000 in every row, not measured; it is omitted from this table rather than shown as a comparison it cannot lose. See bench/results/README.md, "Baseline comparison".

| Skill | Version | Domain | Model | Run set | Recall | Precision |
|---|---|---|---|---|---|---|
| critique-accessibility | 0.1.0 | accessibility | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.176 | 0.158 |
| critique-accessibility | 0.1.1 | accessibility | claude-haiku-4-5-20251001 | cal1-2026-08-01 | 0.976 | 0.865 |
| critique-accessibility | 0.2.0 | accessibility | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.936 | 0.904 |
| critique-accessibility | 0.2.2 | accessibility | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.945 | 0.860 |
| critique-accessibility | 0.1.0 | accessibility | claude-sonnet-5 | p3-2026-07-31 | 0.235 | 0.155 |
| critique-accessibility | 0.1.1 | accessibility | claude-sonnet-5 | bench-2026-10-15 | 0.953 | 0.623 |
| critique-accessibility | 0.1.1 | accessibility | claude-sonnet-5 | cal1-2026-08-01 | 0.965 | 0.672 |
| critique-accessibility | 0.2.0 | accessibility | claude-sonnet-5 | bench-2026-10-28 | 0.945 | 0.646 |
| critique-accessibility | 0.2.2 | accessibility | claude-sonnet-5 | bench-2026-12-19 | 0.936 | 0.628 |
| critique-argument | 0.1.0 | argument | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.775 | 0.544 |
| critique-argument | 0.1.1 | argument | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.775 | 0.564 |
| critique-argument | 0.1.3 | argument | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.625 | 0.500 |
| critique-argument | 0.1.0 | argument | claude-sonnet-5 | bench-2026-10-15 | 0.775 | 0.500 |
| critique-argument | 0.1.0 | argument | claude-sonnet-5 | p3-2026-07-31 | 0.775 | 0.470 |
| critique-argument | 0.1.1 | argument | claude-sonnet-5 | bench-2026-10-28 | 0.775 | 0.449 |
| critique-argument | 0.1.3 | argument | claude-sonnet-5 | bench-2026-12-19 | 0.700 | 0.444 |
| critique-clarity | 0.1.0 | clarity | claude-haiku-4-5-20251001 | bench-2026-08-17 | 0.645 | 0.441 |
| critique-clarity | 0.1.0 | clarity | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.710 | 0.382 |
| critique-clarity | 0.1.1 | clarity | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.670 | 0.486 |
| critique-clarity | 0.1.3 | clarity | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.830 | 0.446 |
| critique-clarity | 0.1.0 | clarity | claude-sonnet-5 | bench-2026-09-15 | 0.800 | 0.471 |
| critique-clarity | 0.1.0 | clarity | claude-sonnet-5 | p3-2026-07-31 | 0.770 | 0.376 |
| critique-clarity | 0.1.1 | clarity | claude-sonnet-5 | bench-2026-10-28 | 0.830 | 0.454 |
| critique-clarity | 0.1.3 | clarity | claude-sonnet-5 | bench-2026-12-19 | 0.950 | 0.399 |
| critique-docs | 0.1.0 | docs | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.933 | 0.875 |
| critique-docs | 0.1.1 | docs | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.885 | 0.821 |
| critique-docs | 0.1.2 | docs | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.958 | 0.920 |
| critique-docs | 0.1.0 | docs | claude-sonnet-5 | bench-2026-10-15 | 1.000 | 0.968 |
| critique-docs | 0.1.0 | docs | claude-sonnet-5 | p3-2026-07-31 | 1.000 | 1.000 |
| critique-docs | 0.1.1 | docs | claude-sonnet-5 | bench-2026-10-28 | 1.000 | 0.938 |
| critique-docs | 0.1.2 | docs | claude-sonnet-5 | bench-2026-12-19 | 1.000 | 0.968 |
| critique-forms | 0.1.0 | forms | claude-haiku-4-5-20251001 | bench-2026-10-03 | 0.895 | 0.439 |
| critique-forms | 0.1.1 | forms | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.886 | 0.421 |
| critique-forms | 0.1.2 | forms | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.905 | 0.419 |
| critique-forms | 0.1.0 | forms | claude-sonnet-5 | bench-2026-10-03 | 0.790 | 0.277 |
| critique-forms | 0.1.1 | forms | claude-sonnet-5 | bench-2026-10-28 | 0.810 | 0.302 |
| critique-forms | 0.1.2 | forms | claude-sonnet-5 | bench-2026-12-19 | 0.914 | 0.332 |
| critique-microcopy | 0.1.0 | microcopy | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.840 | 0.759 |
| critique-microcopy | 0.1.1 | microcopy | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.813 | 0.803 |
| critique-microcopy | 0.1.3 | microcopy | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.827 | 0.689 |
| critique-microcopy | 0.1.0 | microcopy | claude-sonnet-5 | bench-2026-10-15 | 0.947 | 0.887 |
| critique-microcopy | 0.1.0 | microcopy | claude-sonnet-5 | p3-2026-07-31 | 0.920 | 0.873 |
| critique-microcopy | 0.1.1 | microcopy | claude-sonnet-5 | bench-2026-10-28 | 0.947 | 0.910 |
| critique-microcopy | 0.1.3 | microcopy | claude-sonnet-5 | bench-2026-12-19 | 0.960 | 0.900 |
| critique-usability | 0.1.0 | usability | claude-haiku-4-5-20251001 | p3-2026-07-31 | 0.686 | 0.198 |
| critique-usability | 0.1.1 | usability | claude-haiku-4-5-20251001 | bench-2026-10-28 | 0.633 | 0.221 |
| critique-usability | 0.1.2 | usability | claude-haiku-4-5-20251001 | bench-2026-12-19 | 0.629 | 0.229 |
| critique-usability | 0.1.0 | usability | claude-sonnet-5 | bench-2026-09-15 | 0.800 | 0.169 |
| critique-usability | 0.1.0 | usability | claude-sonnet-5 | p3-2026-07-31 | 0.857 | 0.169 |
| critique-usability | 0.1.1 | usability | claude-sonnet-5 | bench-2026-10-28 | 0.800 | 0.159 |
| critique-usability | 0.1.2 | usability | claude-sonnet-5 | bench-2026-12-19 | 0.857 | 0.167 |

**Per lane (criterion-level).** The same cells split by the lane that produced each finding: the judged lane is the model's, the scripted lane is `checks.py`'s. The rubric-operationalization table above is both lanes pooled. Each lane's recall is measured against every seeded defect, not only those under its own criteria, so it reads as that lane's share of the pooled recall; each lane's precision is over its own claims only. Severity agreement is the share of matched defects whose claim carries exactly the planted `severity_expected`. Read it on the judged lane: the corpus generator plants each scripted defect at the severity `checks.py`'s own anchor rule assigns, so scripted agreement is 1.000 by design and says nothing about a model. `baseline-generic` has no scripted lane and is omitted. See bench/results/README.md, "The numbers".

| Skill | Version | Model | Domain | Run set | Recall, judged | Precision, judged | Consistency, judged | Severity agreement, judged | Recall, scripted | Precision, scripted | Consistency, scripted | Severity agreement, scripted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| critique-accessibility | 0.1.0 | claude-haiku-4-5-20251001 | accessibility | p3-2026-07-31 | 0.047 | 0.133 | 0.090 | 1.000 | 0.129 | 0.169 | 0.881 | 1.000 |
| critique-accessibility | 0.1.0 | claude-sonnet-5 | accessibility | p3-2026-07-31 | 0.118 | 0.156 | 0.449 | 1.000 | 0.118 | 0.154 | 0.971 | 1.000 |
| critique-accessibility | 0.1.1 | claude-haiku-4-5-20251001 | accessibility | cal1-2026-08-01 | 0.212 | 0.581 | 0.286 | 0.833 | 0.765 | 1.000 | 1.000 | 1.000 |
| critique-accessibility | 0.1.1 | claude-sonnet-5 | accessibility | bench-2026-10-15 | 0.212 | 0.269 | 0.620 | 0.944 | 0.741 | 1.000 | 0.969 | 1.000 |
| critique-accessibility | 0.1.1 | claude-sonnet-5 | accessibility | cal1-2026-08-01 | 0.200 | 0.298 | 0.736 | 1.000 | 0.765 | 1.000 | 1.000 | 1.000 |
| critique-accessibility | 0.2.0 | claude-haiku-4-5-20251001 | accessibility | bench-2026-10-28 | 0.300 | 0.750 | 0.553 | 0.667 | 0.636 | 1.000 | 1.000 | 1.000 |
| critique-accessibility | 0.2.0 | claude-sonnet-5 | accessibility | bench-2026-10-28 | 0.309 | 0.374 | 0.611 | 0.941 | 0.636 | 1.000 | 1.000 | 1.000 |
| critique-accessibility | 0.2.2 | claude-haiku-4-5-20251001 | accessibility | bench-2026-12-19 | 0.309 | 0.667 | 0.378 | 0.706 | 0.636 | 1.000 | 1.000 | 1.000 |
| critique-accessibility | 0.2.2 | claude-sonnet-5 | accessibility | bench-2026-12-19 | 0.300 | 0.351 | 0.687 | 0.970 | 0.636 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.0 | claude-haiku-4-5-20251001 | argument | p3-2026-07-31 | 0.525 | 0.447 | 0.320 | 0.714 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.0 | claude-sonnet-5 | argument | bench-2026-10-15 | 0.525 | 0.404 | 0.602 | 0.762 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.0 | claude-sonnet-5 | argument | p3-2026-07-31 | 0.525 | 0.375 | 0.724 | 0.952 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.1 | claude-haiku-4-5-20251001 | argument | bench-2026-10-28 | 0.525 | 0.467 | 0.272 | 0.810 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.1 | claude-sonnet-5 | argument | bench-2026-10-28 | 0.525 | 0.356 | 0.576 | 0.905 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.3 | claude-haiku-4-5-20251001 | argument | bench-2026-12-19 | 0.375 | 0.375 | 0.123 | 0.800 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-argument | 0.1.3 | claude-sonnet-5 | argument | bench-2026-12-19 | 0.450 | 0.340 | 0.601 | 0.889 | 0.250 | 1.000 | 1.000 | 1.000 |
| critique-clarity | 0.1.0 | claude-haiku-4-5-20251001 | clarity | bench-2026-08-17 | 0.065 | 0.092 | 0.042 | 0.833 | 0.581 | 0.761 | 0.825 | 1.000 |
| critique-clarity | 0.1.0 | claude-haiku-4-5-20251001 | clarity | p3-2026-07-31 | 0.130 | 0.110 | 0.150 | 0.769 | 0.580 | 0.853 | 0.768 | 1.000 |
| critique-clarity | 0.1.0 | claude-sonnet-5 | clarity | bench-2026-09-15 | 0.200 | 0.200 | 0.277 | 0.750 | 0.600 | 0.857 | 0.907 | 1.000 |
| critique-clarity | 0.1.0 | claude-sonnet-5 | clarity | p3-2026-07-31 | 0.230 | 0.163 | 0.418 | 0.783 | 0.540 | 0.844 | 0.768 | 1.000 |
| critique-clarity | 0.1.1 | claude-haiku-4-5-20251001 | clarity | bench-2026-10-28 | 0.070 | 0.103 | 0.101 | 0.571 | 0.600 | 0.857 | 0.882 | 1.000 |
| critique-clarity | 0.1.1 | claude-sonnet-5 | clarity | bench-2026-10-28 | 0.200 | 0.182 | 0.243 | 0.800 | 0.630 | 0.863 | 0.881 | 1.000 |
| critique-clarity | 0.1.3 | claude-haiku-4-5-20251001 | clarity | bench-2026-12-19 | 0.110 | 0.106 | 0.071 | 0.636 | 0.720 | 0.878 | 0.950 | 1.000 |
| critique-clarity | 0.1.3 | claude-sonnet-5 | clarity | bench-2026-12-19 | 0.200 | 0.131 | 0.228 | 0.850 | 0.750 | 0.882 | 1.000 | 1.000 |
| critique-docs | 0.1.0 | claude-haiku-4-5-20251001 | docs | p3-2026-07-31 | 0.433 | 0.765 | 0.775 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-docs | 0.1.0 | claude-sonnet-5 | docs | bench-2026-10-15 | 0.500 | 0.938 | 0.950 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-docs | 0.1.0 | claude-sonnet-5 | docs | p3-2026-07-31 | 0.500 | 1.000 | 1.000 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-docs | 0.1.1 | claude-haiku-4-5-20251001 | docs | bench-2026-10-28 | 0.385 | 0.667 | 0.617 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-docs | 0.1.1 | claude-sonnet-5 | docs | bench-2026-10-28 | 0.500 | 0.882 | 0.925 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-docs | 0.1.2 | claude-haiku-4-5-20251001 | docs | bench-2026-12-19 | 0.458 | 0.846 | 0.783 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-docs | 0.1.2 | claude-sonnet-5 | docs | bench-2026-12-19 | 0.500 | 0.938 | 0.950 | 1.000 | 0.500 | 1.000 | 1.000 | 1.000 |
| critique-forms | 0.1.0 | claude-haiku-4-5-20251001 | forms | bench-2026-10-03 | 0.038 | 0.091 | 0.317 | 0.500 | 0.857 | 0.529 | 0.816 | 1.000 |
| critique-forms | 0.1.0 | claude-sonnet-5 | forms | bench-2026-10-03 | 0.038 | 0.026 | 0.507 | 1.000 | 0.752 | 0.530 | 0.928 | 1.000 |
| critique-forms | 0.1.1 | claude-haiku-4-5-20251001 | forms | bench-2026-10-28 | 0.038 | 0.065 | 0.390 | 0.750 | 0.848 | 0.560 | 0.995 | 1.000 |
| critique-forms | 0.1.1 | claude-sonnet-5 | forms | bench-2026-10-28 | 0.067 | 0.053 | 0.497 | 0.857 | 0.743 | 0.527 | 0.988 | 1.000 |
| critique-forms | 0.1.2 | claude-haiku-4-5-20251001 | forms | bench-2026-12-19 | 0.048 | 0.069 | 0.445 | 0.400 | 0.857 | 0.581 | 1.000 | 1.000 |
| critique-forms | 0.1.2 | claude-sonnet-5 | forms | bench-2026-12-19 | 0.057 | 0.045 | 0.498 | 0.833 | 0.857 | 0.581 | 1.000 | 1.000 |
| critique-microcopy | 0.1.0 | claude-haiku-4-5-20251001 | microcopy | p3-2026-07-31 | 0.373 | 0.583 | 0.623 | 0.786 | 0.467 | 1.000 | 1.000 | 1.000 |
| critique-microcopy | 0.1.0 | claude-sonnet-5 | microcopy | bench-2026-10-15 | 0.480 | 0.800 | 0.914 | 0.889 | 0.467 | 1.000 | 1.000 | 1.000 |
| critique-microcopy | 0.1.0 | claude-sonnet-5 | microcopy | p3-2026-07-31 | 0.453 | 0.773 | 0.846 | 0.912 | 0.467 | 1.000 | 1.000 | 1.000 |
| critique-microcopy | 0.1.1 | claude-haiku-4-5-20251001 | microcopy | bench-2026-10-28 | 0.373 | 0.651 | 0.732 | 0.714 | 0.440 | 1.000 | 0.970 | 1.000 |
| critique-microcopy | 0.1.1 | claude-sonnet-5 | microcopy | bench-2026-10-28 | 0.480 | 0.837 | 0.938 | 0.889 | 0.467 | 1.000 | 1.000 | 1.000 |
| critique-microcopy | 0.1.3 | claude-haiku-4-5-20251001 | microcopy | bench-2026-12-19 | 0.360 | 0.491 | 0.662 | 0.667 | 0.467 | 1.000 | 1.000 | 1.000 |
| critique-microcopy | 0.1.3 | claude-sonnet-5 | microcopy | bench-2026-12-19 | 0.493 | 0.822 | 0.944 | 0.919 | 0.467 | 1.000 | 1.000 | 1.000 |
| critique-usability | 0.1.0 | claude-haiku-4-5-20251001 | usability | p3-2026-07-31 | 0.286 | 0.101 | 0.304 | 0.800 | 0.400 | 0.636 | 0.900 | 1.000 |
| critique-usability | 0.1.0 | claude-sonnet-5 | usability | bench-2026-09-15 | 0.371 | 0.092 | 0.520 | 0.923 | 0.429 | 0.600 | 1.000 | 1.000 |
| critique-usability | 0.1.0 | claude-sonnet-5 | usability | p3-2026-07-31 | 0.429 | 0.098 | 0.597 | 1.000 | 0.429 | 0.600 | 1.000 | 1.000 |
| critique-usability | 0.1.1 | claude-haiku-4-5-20251001 | usability | bench-2026-10-28 | 0.233 | 0.106 | 0.225 | 0.571 | 0.400 | 0.600 | 1.000 | 1.000 |
| critique-usability | 0.1.1 | claude-sonnet-5 | usability | bench-2026-10-28 | 0.371 | 0.086 | 0.416 | 1.000 | 0.429 | 0.600 | 1.000 | 1.000 |
| critique-usability | 0.1.2 | claude-haiku-4-5-20251001 | usability | bench-2026-12-19 | 0.200 | 0.099 | 0.253 | 0.714 | 0.429 | 0.600 | 1.000 | 1.000 |
| critique-usability | 0.1.2 | claude-sonnet-5 | usability | bench-2026-12-19 | 0.429 | 0.097 | 0.548 | 0.933 | 0.429 | 0.600 | 1.000 | 1.000 |
<!-- bench-results:end -->

---

## Reproduction

The whole point of the corpus being generated rather than collected is that a sceptical reader can
rebuild it and check the numbers. The full sequence, from a clean checkout **(next stage: these
commands are frozen here and implemented in the harness stage)**:

```
git clone https://github.com/product-on-purpose/critique-skills.git
cd critique-skills

# 1. Rebuild the corpus from seed and confirm it matches what is committed.
python -m bench.generator build --out /tmp/corpus-check
python -m bench.generator verify --corpus bench/corpus

# 2. Confirm no manifest content leaked into any artifact.
python -m bench.generator leak-check --corpus bench/corpus

# 3. Score the committed envelopes against the corpus. Two run sets are committed
#    (`bench/results/runs/` and `bench/results/runs-cal1/`) and concatenated into one file; see
#    `bench/results/README.md`, "Reproduction", for the full per-run-set command sequence. Both are
#    scored in place: probe sets live under `bench/results/probes/`, outside the `runs*` glob, so
#    there is nothing to exclude by hand.
python -m bench.metrics score --corpus bench/corpus --runs bench/results/runs-cal1 \
    --out /tmp/results-cal1.json --run-set cal1-2026-08-01

# 4. Recompute the published table and confirm it matches the committed one.
python -m bench.report table --results bench/results/results.json --check
```

Step 3 is the one that matters: it takes the committed envelopes, which are the raw output of the
runs, and recomputes every published figure from them. If the recomputed `results.json` differs from
the committed one, the published numbers are wrong.

Requires Python 3.12 and `jsonschema`. No other third-party dependency is permitted without its own
ADR, per
[ADR 0009 (Python and Node toolchain split)](../docs/internal/decisions/0009-python-node-toolchain-split.md).

### What works today

Two checks run against this design rather than against the unbuilt harness. Both were run under Git
Bash on Windows from the repository root:

```
python -c "import json,jsonschema; jsonschema.Draft202012Validator.check_schema(json.load(open('bench/generator/manifest.schema.json'))); print('manifest schema OK')"

python -c "import json;a=json.load(open('contract/critique-contract.schema.json'));b=json.load(open('bench/generator/manifest.schema.json'));print('noEmDash pattern identical:', a['\$defs']['noEmDash']['pattern']==b['\$defs']['noEmDash']['pattern'])"
```

The second is the manual form of the drift check CI will run. `manifest.schema.json` copies six
definitions from the critique contract (`criterionId`, `sha256`, `artifactPath`, `prose`,
`noEmDash`, `trimmed`) so it validates standalone with no remote reference resolution. The contract
is authoritative; CI compares each copied pattern byte for byte and fails on divergence.

## What the bench does not measure

Stated here so that no reader has to infer it from an absence.

- **Severity agreement on the scripted lane.** Results version 1.3.0 (2026-10-14) scores
  `severity_agreement`: of the criterion-level matches, the share whose claim carries exactly the
  planted `severity_expected`. It needed no corpus regeneration, as planned. The scripted lane's
  figure is 1.000 by design, because the generator plants each scripted defect at the severity
  `checks.py`'s anchor rule assigns, so only the judged-lane figure measures a model's calibration.
- **Unplanted genuine findings.** Counted against precision, not adjudicated. S-03 OQ-2.
- **Evidence quality.** Whether `evidence` is a quotation rather than a characterization is a
  methodology field contract that no schema and no metric can check. It is review-lane, and
  `contract/README.md` says so.
- **Real-world artifacts.** The corpus is generated. It measures whether a skill finds defects of a
  known kind in prose of a known shape. It does not measure whether the rubric is the right rubric,
  and no benchmark can.
