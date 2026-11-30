# New-component backlog

> Proposals to ADD a component (skill, command, subagent, hook, chain, and so on) to this plugin
> (Standard sec 7.1). Each item records the proposed `name`, component type, target `tier`,
> `agent-targets`, rationale, and status, and passes a why-gate before it is accepted. Changes to
> components that already exist live in [enhancements.md](enhancements.md) instead.

## The why-gate

A proposal enters this file only after answering four questions on the record. Two of them are
sharper here than in the family default, because of what this project has committed to publicly:

1. **Is it warranted?** Which published standard does it critique against, with a URL or an ISBN?
   `ROADMAP.md`'s "Deliberately not doing" section rules out taste-based criteria with no citable
   source.
2. **Does it duplicate an existing component?** Six critique skills ship today. A proposal that is
   really a mode of one of them is an enhancement, not a component.
3. **Can it be measured?** A seeded-defect corpus and a results table are load-bearing here, not
   polish. `ROADMAP.md` says plainly that a skill which cannot be measured against ground truth does
   not ship, regardless of how well its rubric reads. A proposal must name the artifact type it
   would be seeded into and confirm the corpus generator can actually produce it.
4. **What does it cost across the catalog?** Every new skill edits the joint-routing eval and, in
   practice, the descriptions of the shipped skills it competes with for routing.

N1 to N4 entered on 2026-09-11 from the backlog-expansion intake (N5 followed on 2026-09-25, on the maintainer's proposal), and all four are
carried from `ROADMAP.md`, so their warrant is already public. What this file adds is the recorded
gate verdict, the dependency each one actually has, and an honest note on which of them is blocked
on infrastructure rather than on effort.

**Sequencing, as it stands on 2026-09-14.** `ROADMAP.md` names all three skills under v0.2.0 and
orders them deck, forms, dataviz. Two maintainer rulings have since changed that. v0.2.0 was ruled
Option A plus Option C on 2026-09-11, and on 2026-09-14 the survey was deferred and **forms was
prioritized ahead of deck**. The order is now:

| | Skill | Release | Why |
|---|---|---|---|
| 1 | **N2 critique-forms** | **v0.2.0** | Reuses the shipped `html` artifact type and resolver; no new corpus machinery |
| 2 | N1 critique-deck | v0.3.0 | Needs a new corpus module for a domain that does not exist |
| 3 | N3 critique-dataviz | unscheduled | Needs a chart-spec generator mode that does not exist and is unscoped |
| 4 | N5 critique-checkout | unscheduled | Proposed 2026-09-25; builds on N2's field criteria and corpus module, so it follows forms |

`ROADMAP.md` still states the old order and is deliberately not edited here; see
[the shape options brief](../release-plans/v0.2.0-shape-options.md).

**Updated 2026-10-15.** N2 shipped on 2026-10-06. On 2026-10-15 the maintainer dropped N1
(critique-deck) and renamed N5 to `critique-payment-checkout`. The open skill proposals are now N5
(critique-payment-checkout, issue #84) and N3 (critique-dataviz, issue #85). The table above stays
as the record of 2026-09-14.

**Updated 2026-11-29.** N6 (a `/critique` command), N7 (critique-requirements), N8
(critique-i18n-readiness), N9 (an advisory scripted-lane hook) and N10 (critique-changelog) entered
from the build brainstorm. All five wait on the maintainer's why-gate ruling.

---

## N1 - critique-deck (assertion-evidence presentation critique)

- **Proposed name:** `critique-deck`
- **Component type:** skill.
- **Target tier:** convergent (Silver), matching the six shipped skills.
- **Agent-targets:** claude, codex.
- **Rationale:** assertion-evidence critique of markdown decks. `ROADMAP.md:52` names it first and
  lowest-risk of the second wave because the corpus work is straightforward: it reuses the existing
  `markdown-tree` and `markdown-prose` location grammar rather than needing a new artifact type.
- **Why-gate verdict:** PASSES on all four. Warranted (assertion-evidence is a citable published
  method); not a duplicate (no shipped skill critiques deck structure); measurable (it reuses an
  existing artifact type, so the generator already produces its shape); and the cost is understood
  and is the reason for going first. This is the reference implementation that proves the skill
  template and prices the cross-skill routing work before two more skills have to pay it.
- **Evidence:** `ROADMAP.md:52`; `skills/` (no `critique-deck` directory); `bench/corpus/` (no
  `deck/` domain among accessibility, argument, clarity, docs, microcopy, toy, usability);
  `evals/README.md:20-21,35-38` (the joint-routing cases and their hand-scoring).
- **Done looks like:** the skill and its references, a corpus module, joint-routing cases including
  edits to the six existing descriptions, golden examples, and k=5 measurement on both pinned tiers
  present in the README scoreboard.
- **Size:** L. **Release:** v0.3.0.
- **Ruling 2026-09-11, superseded:** brought into v0.2.0 as Option C's one new skill.
- **DEPRIORITIZED 2026-09-14 by the maintainer, behind N2 (critique-forms).** Deck was sequenced
  first because `ROADMAP.md:52` calls it the lowest-risk of the wave. That reasoning does not
  survive inspection: deck needs a **new corpus module** for a domain that does not exist, while
  forms reuses `critique-accessibility`'s shipped `html` artifact type and its element, CSS and id
  resolver. On the measure that actually matters here, how much new infrastructure a skill needs,
  **forms is the lower-risk starter and deck is not**. The swap is better sequencing, not a
  concession.
- **Blocks:** nothing. The `ROADMAP.md` sequence that had deck blocking forms was convention, not
  a technical dependency, and is superseded.
- **Depends on:** E30 (skill-template gaps) hard, E2 (sonnet unblock) for two-tier k=5, and a new
  corpus module for the deck domain.
- **DROPPED 2026-10-15 by the maintainer.** A markdown deck is a markdown file of slide text with a
  separator line between slides. A renderer such as Marp or Slidev applies a theme to turn it into
  slides. A critique of that source sees the words and their order, but not the visual presentation
  and structure that make most of a slideshow work. The maintainer ruled that a text-only critique is
  not worth building. A critique of rendered slides would be a different proposal: it needs a
  rendered-slide artifact type that the corpus generator cannot produce, the same class of blocker as
  N3's chart-spec mode. The rename to `critique-slides`, proposed the same day, is moot, and no issue
  was filed.
- **Status:** dropped 2026-10-15 (recorded 2026-09-11).

## N2 - critique-forms (form usability, Wroblewski and Baymard)

- **Proposed name:** `critique-forms`
- **Component type:** skill.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude, codex.
- **Rationale:** form-usability critique sourced to Wroblewski's form-design work and Baymard's
  research. `ROADMAP.md:53` sequences it second because HTML forms have a strong scriptable share
  and it reuses `critique-accessibility`'s existing `html` artifact type and its element, CSS and
  id resolver rather than building new tooling.
- **Why-gate verdict:** PASSES on all four. Warranted (both sources are citable and published); not
  a duplicate (`critique-accessibility` checks WCAG conformance, not form usability, and the two are
  different criterion sets applied to the same artifact); measurable (the `html` artifact type and
  its resolver already exist); and its cost is the lowest of the three because the infrastructure is
  reuse rather than new build.
- **Evidence:** `ROADMAP.md:53`; `skills/` (no `critique-forms` directory).
- **Done looks like:** the same bar as N1.
- **Size:** L. **Release:** v0.2.0.
- **PRIORITIZED 2026-09-14 by the maintainer, ahead of N1 (critique-deck).** Forms is now the one
  new skill v0.2.0 contains. The dependency on N1 below was removed with it: it was the
  `ROADMAP.md` sequence restated, not a technical constraint. Forms reuses the shipped `html`
  artifact type and `critique-accessibility`'s resolver, so unlike deck it needs no new corpus
  machinery, which makes it the cheaper skill to prove the template on.
- **Blocks:** nothing directly.
- **Depends on:** E30 (skill-template gaps) hard, and E2 (sonnet unblock) for two-tier k=5. **Both
  closed** (E2 2026-09-13, E30 2026-09-25), so nothing listed here gates N2 any longer.
  **No longer depends on N1.**
- **CRITERION REGISTRY DRAFTED 2026-09-25**, for review before anything is scaffolded:
  [criterion-registry-draft.md](../release-plans/_unassigned/N2_critique-forms/criterion-registry-draft.md).
  17 proposed criteria (12 scripted, 5 judged) from 17 Baymard articles and 3 Wroblewski articles,
  all read 2026-09-25. It also measures two things this entry assumed. "Reuse" removes new
  infrastructure, not new work: the forms corpus module is a new build. And the why-gate's
  not-a-duplicate test weighed only accessibility, when usability and microcopy already own label
  presence, error content and validation timing. Six decisions are listed there for the maintainer.
- **REVISION 2, 2026-09-25**, after the maintainer ruled all six decisions: rebuilt from 75 sources
  and 470 verified findings (Wroblewski's book in full, Silver, GOV.UK, web.dev, NN/g, Baymard
  benchmarks, peer-reviewed studies, A/B tests), with a committed
  [bibliography](../release-plans/_unassigned/N2_critique-forms/sources.md). 25 proposed criteria,
  18 scripted and 7 judged, each graded by its strongest evidence. Three decisions remain: the
  namespace (reframed as a governance question), two expert-only criteria, and E67.
- **ALL DECISIONS RULED 2026-09-25** (second round): namespace `FORMS` per
  [ADR 0035](../decisions/0035-synthesized-rubric-namespace.md); the two scripted expert-only rules
  kept and grouping deferred; accessibility expanded first (E67). The registry is 24 criteria, 18
  scripted and 6 judged.
- **Status:** registry ruled 2026-09-25. **Spec drafted 2026-09-25**:
  [spec.md](../release-plans/_unassigned/N2_critique-forms/spec.md), 13 acceptance criteria. All three
  open questions were ruled the same day: D1 (real-forms threshold), D2 (consistency gate for a
  v0.2.0 skill) and D3 (keep `FORMS-AUTOCOMPLETE`). **Committed 2026-09-27** (PR 54, `8249f61`);
  the build is next, stopping before the paid k=5 dispatch.
- **Build decisions, ruled 2026-09-30 by the maintainer.** The build runs through
  `askit-build-skill` in fallback mode, as E11 (askit adoption) ruled. It wraps the template's 17
  steps and runs askit's toolkit steps against the pinned toolkit. The AC-8 joint-routing runs are
  pre-approved: local `claude -p` calls, k=3, on sonnet and haiku. The paid k=5 dispatch still needs
  its own approval. E62 (Standard version pin) moved first, so forms is written with
  `metadata.version`.
- **BUILT 2026-10-03** in PR 60 (`11c4a65`), registered `experimental` under
  [ADR 0036](../decisions/0036-experimental-status-until-ship-verdict.md). The maintainer approved
  one paid k=5 dispatch, and run `37091134037` measured the skill and the frozen baseline on both
  tiers on 2026-10-03; its run directory landed in PR 69.
- **SHIPPED 2026-10-06.** The maintainer ruled SHIP on AC-12 in
  [ADR 0037](../decisions/0037-critique-forms-ship-verdict.md) (PR 70). The activation change, PR 73, moved
  the skill to `active` and published its 12 entries in `bench/results/results.json`, which meets
  AC-11. The spec is fulfilled. It goes out with v0.2.0. Follow-ups: E73 (make the merge step run
  the scripted lane itself), `golden-05` from this run's judged findings, more judged seeds in the
  `forms` corpus, and a worked walkthrough in `examples/`.

## N3 - critique-dataviz (chart critique, Tufte and Cairo)

- **Proposed name:** `critique-dataviz`
- **Component type:** skill.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude, codex.
- **Rationale:** chart and data-graphic critique sourced to Tufte and Cairo. `ROADMAP.md:54` records
  that this has the strongest demand signal of the three second-wave skills and goes last anyway,
  because it is the only one blocked on infrastructure rather than on sequencing.
- **Why-gate verdict:** PASSES on warrant, non-duplication and cost. **CONDITIONAL on
  measurability**, which is the gate that matters here. The corpus cannot currently produce a
  chart-spec artifact: the `artifact_type` enum, mirrored at `bench/results/results.schema.json:88`,
  admits only `markdown-prose`, `markdown-tree`, `html` and `string-list`. Under `ROADMAP.md`'s own
  rule that an unmeasurable skill does not ship, this proposal is accepted into the backlog but
  cannot be scheduled until the generator mode exists. **That generator mode needs its own spec and
  should be sized separately from the skill.** Treating the two as one item is what makes this read
  as an unschedulable XL rather than two tractable pieces.
- **Evidence:** `ROADMAP.md:54`; `bench/corpus/` (no `dataviz/` domain, no chart-spec generator
  present); `bench/results/results.schema.json:88` (the `artifact_type` enum).
- **Done looks like:** a new chart-spec generator mode with its own spec, then the skill at the same
  bar as N1.
- **Size:** XL as a single unit; roughly L plus M if split at the generator boundary.
- **Release:** unscheduled.
- **Ruling 2026-09-11:** moved out of any numbered release and held in the backlog on the
  maintainer's instruction. It is intended for after v0.2.0, but the timing is deliberately not
  set, because the chart-spec generator it depends on has not been scoped and dating the skill
  before its blocker is sized would be a guess. It stays here, accepted and unscheduled, rather
  than dropped: this is the item whose presence in the v0.2.0 exit gate made that gate
  unclosable, and taking it out of the gate is what the ruling above buys.
- **Blocks:** nothing directly.
- **Depends on:** a chart-spec corpus generator mode that does not exist, plus E30 and E2.
- **Status:** backlog (recorded 2026-09-11), accepted with the measurability condition above.
- **Tracked as:** issue #85 for the skill, with the chart-spec generator mode as its sub-issue #86
  (filed 2026-10-15).

## N4 - Revision loop as a first-class, invokable chain

- **Proposed name:** the revision-loop chain (name not yet chosen; this is the chain contract plus
  its entry point, not a seventh critique skill).
- **Component type:** chain, with the contract at `agents/_chain-permitted.yaml`.
- **Target tier:** the chain itself is the artifact Gold checks G1 and G3 evaluate; the plugin stays
  at convergent until that coverage exists.
- **Agent-targets:** claude (chain contracts are a Claude-side construct at this tier).
- **Rationale:** critique, disposition, revise, re-critique exists today only as a documented recipe
  at `examples/recipes/revision-loop.md`, with a three-iteration bound, a
  converge-on-zero-severity-3/4 rule, and every revise step hand-authored. `ROADMAP.md:78` names
  making it a real chain as the first v0.3.0 item.
- **Why-gate verdict:** PASSES, with one open question that must be ruled before building rather
  than during. The recipe's revise step is performed by a human today. **Who performs `revise` in an
  automated chain is not decided anywhere in the repository**, and it collides directly with the
  "Deliberately not doing" entry for auto-fix: skills report findings and a human disposes them. A
  chain that revised on its own authority would contradict a published scope commitment. That
  ruling is tracked as E52 (who performs revise) and gates this proposal.
- **Evidence:** `ROADMAP.md:78`; `examples/recipes/revision-loop.md` (the mermaid diagram, the
  three-iteration bound, and the line recording that the revised v2 memo was authored for the
  recipe).
- **Done looks like:** an invokable chain with a defined convergence rule, plus
  `agents/_chain-permitted.yaml` so Gold check G3 has something real to evaluate instead of passing
  vacuously.
- **Size:** L. **Release:** v0.3.0.
- **Blocks:** E55 (chain and hook evaluation coverage, Gold G1 and G3).
- **Depends on:** E52 (rule who performs revise).
- **Status:** backlog (recorded 2026-09-11).
- **E52 ruled 2026-10-25:** the chain pauses at revise and hands over a revision brief, under
  [ADR 0040 (the revision loop pauses with a revision brief)](../decisions/0040-revision-loop-pauses-with-a-revision-brief.md).
  This item's spec fixes the brief's field names, the disposition log's iteration field, and one G3
  eval per chain edge.
- **Spec:** [N4's spec (the revision-loop chain)](../release-plans/_unassigned/N4_revision-loop-chain/spec.md),
  ruled 2026-10-30.
- **Built 2026-11-12,** in two pull requests: PR 130 (contract 1.1.0, ADR 0042) and PR 131 (the
  workflow, `skills/_shared/revision_loop.py`, the chain contract, and seven executed eval sets).
  Decision D6's `metadata.chain: critique-critic` frontmatter key was ruled out for now on
  2026-11-13. The critic reads a skill's `SKILL.md` in full, frontmatter included, so the key
  changes what a run reads, and the gate does not need it: the contract's edges alone give G3
  seven real edges. The key lands with each skill's next version move, as the spec's D6 ruling
  records.

## N5 - critique-payment-checkout (checkout and payment flow critique, its own research base)

- **Proposed name:** `critique-payment-checkout`, renamed from `critique-checkout` on 2026-10-15.
- **Component type:** skill.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude, codex.
- **Rationale:** proposed by the maintainer on 2026-09-25 while ruling the N2 (critique-forms)
  registry: checkout is important enough, and its research base large enough, to be a skill of its
  own rather than a corner of forms. Checkout is where form friction costs money directly, and it is
  the most heavily measured part of form design: Baymard's checkout benchmark, published field-count
  and guest-checkout A/B tests, and form-analytics abandonment data.
- **What it takes from forms.** The two card-specific criteria drafted for N2 move here: card-number
  format and card-expiry format. Address line 2 and the phone-reason rule apply to any address or
  phone field and stay with forms unless the maintainer rules otherwise.
- **Why-gate verdict: PASSES on warrant and measurability, CONDITIONAL on duplication.**
  Warranted: Baymard's free checkout research is the largest single source read for N2, and the
  2026-09-25 research pass is tagging every checkout finding `scope: checkout` for this skill.
  Measurable: a checkout page is `html`, the same artifact type as forms, so it needs a corpus
  module but no new infrastructure. **Duplication is the open question**: a checkout page is a form,
  so the boundary must be drawn before either skill ships. Forms owns field-level mechanics on any
  form. Checkout owns what exists only in a purchase: payment fields, guest versus account
  checkout, cost and delivery transparency before commitment, the order summary, and the flow
  across steps.
- **Cost across the catalog:** an eighth skill, contested for routing with forms first and with
  usability and microcopy after. Every contested pair needs a boundary clause in both descriptions
  (the E30 checklist step).
- **Evidence:** the maintainer's ruling on N2 decision 3, 2026-09-25;
  [the N2 registry draft](../release-plans/_unassigned/N2_critique-forms/criterion-registry-draft.md);
  the local research record under `_local/research/critique-forms/` (gitignored; copies of
  copyrighted sources are never committed).
- **Done looks like:** the same bar as N1 and N2, preceded by its own criterion registry and a
  research base the maintainer has reviewed.
- **Size:** L. **Release:** unscheduled.
- **Blocks:** nothing.
- **Depends on:** N2 (critique-forms), whose field criteria and corpus module it builds on and
  whose boundary it must respect.
- **Seeded 2026-09-25:** 38 findings from the N2 research pass are tagged checkout-only, and the
  main ones are listed in the N2 draft's "Seeds for N5" section. The maintainer asked for a large
  research base of its own, so this proposal needs a checkout-specific pass before a registry.
- **Renamed 2026-10-15 by the maintainer.** In a coding agent's skill list, `critique-checkout`
  reads as `git checkout`. The research mandate below also makes payment a larger share of the
  skill. The new name passes the Standard's naming rules: it is kebab-case, 25 characters long, and
  carries the `critique-` prefix. It is the catalog's first two-word domain.
- **Scope, ruled 2026-10-15.** The skill covers the five concerns in the why-gate verdict above,
  from cart review to order confirmation, plus subscription and free-trial sign-up. In the
  maintainer's words, it covers "more if research uncovers it accordingly". Native in-app purchase
  sheets stay out unless the research finds a reason to include them, because the platform draws
  them and the page author cannot change them.
- **Research pass, ruled 2026-10-15.** The pass starts at N2's scale plus a regulatory sweep, about
  90 sources; N2 read 75 sources and verified 470 findings. During the pass it assesses whether a
  far larger pass is viable: a floor of 200 sources across eight strands, each run until three
  sources in a row add no new finding. The strands are checkout usability research, deceptive
  design, price transparency and consumer law by jurisdiction, payment authentication, checkout
  accessibility, wallets and buy-now-pay-later, international payment methods and formats, and
  processor and platform guidance. The report gives that viability verdict beside its findings.
- **Observability, ruled with the research pass.** Every finding is tagged by where it can be
  observed: in static HTML, across several pages, or only at runtime. The why-gate's claim that this
  skill needs no new infrastructure holds only if most findings are observable in static HTML. If
  they are not, that claim needs a new ruling before anyone drafts a criterion registry.
- **Recency, proposed 2026-10-15 and ruled as proposed on 2026-10-17.** Each source records its
  publication date and, where it differs, the date its data was collected. Each finding is classed
  by how fast its subject changes:
  - A **durable** finding, about perception or cognition, counts at any age once a later study
    replicates it.
  - A **platform-bound** finding, about devices, browsers, wallets, autofill or authentication,
    counts only as background when its evidence is more than five years old, unless a newer source
    confirms it.
  - A **legal** finding counts only against the text in force. It records the effective date and any
    court ruling against the rule.
- **Source capture, requested 2026-10-15 by the maintainer.** The pass saves a local copy of every
  source it can, and never commits the copies, as N2 did under
  [ADR 0006 (copyright paraphrase policy)](../decisions/0006-copyright-paraphrase-policy.md). A web
  page is kept as its raw HTML plus a markdown conversion, and a PDF is kept as downloaded. Each copy
  gets a SHA-256 checksum in a manifest. Only the bibliography is committed. A paywalled or
  license-restricted document is cited but not captured.
- **"Resources", read 2026-10-15.** The maintainer asked for an unusually deep base of research and
  resources. "Resources" is read as the library of saved sources described under "Source capture",
  not as extra reference files shipped inside the skill. This was the stated default when the
  question was put a second time, and the maintainer did not choose otherwise. One word from the
  maintainer reverses it.
- **ROADMAP placement, ruled 2026-10-15.** `ROADMAP.md` lists the skill under "Unscheduled". It gets
  a release once the research report is in.
- **How the pass runs, ruled 2026-10-16.** The maintainer answered "Use a workflow": the research
  pass runs as a multi-agent workflow rather than one long agent. The recency policy above is still
  proposed, so the workflow plan presents it as the default to rule on before the pass starts.
- **Run plan, ruled 2026-10-17.** The maintainer chose the recommended option on all four
  questions the plan put:
  - **Recency:** the policy above, as proposed.
  - **Agents:** eleven, above the session's guideline of fewer than ten, by the maintainer's
    choice. Nine Sonnet agents research the strands, one Sonnet agent checks fidelity, and one Opus
    agent writes the report. Consumer law runs as two agents, EU and UK, then US and the rest,
    because primary legal texts are long.
  - **Jurisdictions:** US federal law plus California, the EU and the UK in depth. Australia,
    Canada and India get one primary source each.
  - **Extraction model:** Sonnet, not Haiku, because every finding carries four classifications
    and a rule that figures are copied verbatim.
- **What the pass measures.** Each strand logs how many new findings each source adds, in reading
  order, against the 38 checkout findings N2 already holds. That curve is the evidence for the
  200-source verdict. The three-in-a-row rule is therefore measured in this pass, not used to stop
  it.
- **Tracked as:** issue #84 (filed 2026-10-15).
- **Status:** proposed 2026-09-25; renamed and scoped 2026-10-15. The research pass launched on
  2026-10-17.

## N6 - A `/critique` command that runs a named skill, or every applicable skill, on a file

- **Proposed name:** `/critique` (a plugin slash command, `commands/critique.md`).
- **Component type:** command. The plugin ships none today.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude.
- **Rationale:** a skill is chosen by matching its description, so a person cannot say "run
  accessibility and forms on this page" and be sure both run. A command takes the skill as an
  argument: `/critique accessibility page.html`, or `/critique page.html` to run every skill whose
  artifact claim fits the file. It reuses each skill's existing protocol and the critic delegation,
  so it adds no new critique. An install self-check (Python version, `jsonschema`, each lane runs),
  modelled on `scripts/smoke.py`, could ship as a `doctor` mode. Two of the 2026-11-29 brainstorm's
  five agents proposed this independently.
- **Why-gate verdict: proposed, not yet ruled.**
  - Warranted: not applicable. It critiques nothing itself, so it cites no standard, and that should
    be recorded rather than read as a failure.
  - Duplication: none. N4's revision loop takes one skill as its input, and nothing fans out across
    skills.
  - Measurable: not by the seeded corpus. Its dispatch table gets unit tests with no model call, and
    its routing gets cases in the existing joint-routing eval sets.
  - Cost across the catalog: it lowers routing contention, because an explicit skill argument settles
    what overlapping descriptions cannot.
- **The open question:** [ADR 0004 (plugin surface: skills and a critic subagent)](../decisions/0004-plugin-surface-skills-and-critic-subagent.md)
  calls deferring commands "a scope choice, not a rejection", to be added once the surface "has real
  usage to design commands around". Whether that condition is met is the maintainer's call.
- **Size:** M, plus an ADR. **Release:** unscheduled.
- **Blocks:** nothing.
- **Depends on:** the maintainer's ruling on ADR 0004's condition. E87 (gate exit codes) should land
  first if the command reports gate results.
- **Status:** proposed 2026-11-29, from the build brainstorm.
- **Tracked as:** issue #182 (filed 2026-11-29).

## N7 - critique-requirements (requirement quality, ISO/IEC/IEEE 29148 and EARS)

- **Proposed name:** `critique-requirements`
- **Component type:** skill.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude, codex.
- **Rationale:** a requirement can read clearly and still be untestable, compound, missing its
  actor, or hedged with "as appropriate" and "user-friendly". No shipped skill checks that.
  Candidate sources: ISO/IEC/IEEE 29148:2018 (requirements engineering, the characteristics of a
  well-formed requirement), the INCOSE Guide to Writing Requirements, and EARS (Easy Approach to
  Requirements Syntax; Mavin and others, IEEE RE 2009). **None of these citations has been verified
  yet**, and ISO 29148 is paywalled, so a research pass must confirm what a free, citable source
  supports before a registry is drafted.
- **Why-gate verdict: proposed, not yet ruled.**
  - Warranted: likely, pending the citation check above.
  - Duplication: close to `critique-clarity`, but not a duplicate. Clarity judges whether prose
    reads easily; this judges whether a requirement can be verified, is singular, and names who must
    do what. Clarity's description would need a boundary clause.
  - Measurable: yes, as `markdown-prose`, an existing artifact type. Scriptable defects include
    "and/or", "etc.", escape clauses, vague quantifiers, a missing "shall" or "must", and compound
    requirements. The judged lane would carry untestable intent.
  - Cost across the catalog: it contends with `critique-clarity` and `critique-argument` for PRD and
    spec prose, so both descriptions and the joint-routing eval change.
- **Size:** L. **Release:** unscheduled.
- **Blocks:** nothing.
- **Depends on:** a citation and research pass, then a new `requirements` corpus module and the
  maintainer's go for a paid k=5 dispatch.
- **Status:** proposed 2026-11-29, from the build brainstorm. The pass's other component ideas
  entered the same day as N8 to N10, when the maintainer asked for an issue for every build
  candidate.
- **Tracked as:** issue #183 (filed 2026-11-29).

## N8 - critique-i18n-readiness (translatability, W3C Internationalization guidance)

- **Proposed name:** `critique-i18n-readiness`
- **Component type:** skill.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude, codex.
- **Rationale:** UI text that reads well in one language can still break in translation: sentences
  assembled from fragments, hard-coded plurals, embedded date and number formats, fixed-width
  labels, and markup with no `lang` or `dir`. No shipped skill checks translatability.
  `critique-microcopy` judges wording, and `critique-accessibility` checks only `lang` (WCAG 3.1.1).
  Candidate sources: W3C Internationalization techniques and best practices, Unicode CLDR plural
  rules, and Unicode MessageFormat 2. **None of these citations has been verified.**
- **Why-gate verdict: proposed, not yet ruled.** Warranted, pending the citation check. Not a
  duplicate, given the boundary above. Measurable as `string-list` and `html`, both existing types,
  with a mostly scriptable defect set. Contends with `critique-microcopy` for UI strings, whose
  description would need a boundary clause.
- **Size:** L. **Release:** unscheduled.
- **Blocks:** nothing.
- **Depends on:** a citation and research pass, a new corpus module, and a paid k=5 dispatch on the
  maintainer's go.
- **Status:** proposed 2026-11-29, from the build brainstorm.
- **Tracked as:** issue #184 (filed 2026-11-29).

## N9 - An advisory hook that runs the scripted lanes after an edit

- **Proposed name:** a PostToolUse hook in `hooks/hooks.json`.
- **Component type:** hook. The plugin ships none today.
- **Target tier:** the plugin stays at convergent; see the cost below.
- **Agent-targets:** claude.
- **Rationale:** a skill runs only when invoked. A hook on `Write` and `Edit` could run the matching
  skill's scripted lane, deterministic and with no model call, on an edited `.html` or `.md` file,
  and surface any severity 3 or 4 finding as hook output while the author is still working.
- **Why-gate verdict: proposed, not yet ruled.**
  - Warranted: not applicable. It delivers the existing scripted lanes and critiques nothing new.
  - Duplication: none. The CI recipe covers a consumer's pipeline, not the edit loop.
  - Measurable: by hook-script unit tests, not by the seeded corpus.
  - Cost: shipping any hook makes Gold check G1 (hook documentation) apply, which reopens the
    2026-11-13 ruling to keep `tier: convergent`. It must stay advisory and never rewrite a file,
    which is ROADMAP's no-auto-fix commitment.
- **Size:** M. **Release:** unscheduled.
- **Blocks:** nothing.
- **Depends on:** the maintainer's ruling on the tier consequence, and evidence of demand, which is
  unproven.
- **Status:** proposed 2026-11-29, from the build brainstorm.
- **Tracked as:** issue #185 (filed 2026-11-29).

## N10 - critique-changelog (Keep a Changelog)

- **Proposed name:** `critique-changelog`
- **Component type:** skill.
- **Target tier:** convergent (Silver).
- **Agent-targets:** claude, codex.
- **Rationale:** a changelog has a published format: change-type sections, reverse chronological
  order, ISO dates, an Unreleased section, and a link per version. Candidate sources: Keep a
  Changelog 1.1.0 and Semantic Versioning 2.0.0. **Neither citation has been re-verified for this
  entry**, though this repository's own CHANGELOG cites both.
- **Why-gate verdict: proposed, not yet ruled, and the weakest of the pass.** Warranted and not a
  duplicate (`critique-docs` applies Diataxis, which does not cover release documents). Measurable
  as `markdown-prose`, with the highest scriptable share of any candidate. Low routing contention.
  The open question is value: most of its criteria are what a linter does, and the audience is
  narrow. Folding it into a wider release-documents skill is the alternative to weigh.
- **Size:** M. **Release:** unscheduled.
- **Blocks:** nothing.
- **Depends on:** the maintainer's ruling on whether it is worth a skill at all.
- **Status:** proposed 2026-11-29, from the build brainstorm.
- **Tracked as:** issue #186 (filed 2026-11-29).
