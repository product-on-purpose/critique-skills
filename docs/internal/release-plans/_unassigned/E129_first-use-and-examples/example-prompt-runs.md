# Six example prompts, one live run each, 2026-12-31

The maintainer approved one run for each example prompt that nobody had tried. Each run used the exact prompt
from its page, had one attempt, and is recorded below unedited.

**Setup:** the files of release v0.4.2 without `bench/`, loaded with `--plugin-dir`. Model `claude-sonnet-5-6`, no
screen, no user settings, tools allowed in advance, and package installs blocked. Three ran at a time.

| Page | Time | The page's findings that the run found | Extra findings | What the reply looked like |
|---|---|---|---|---|
| argument | 66 s | All 3 | 5 | A summary, then JSON |
| clarity | 41 s | All 4 | 1 | A table, no JSON |
| docs | 38 s | Both | 0 | A table, then JSON |
| forms | 81 s | All 9 | 4 | A list, then JSON |
| microcopy | 51 s | All 10 | 1 | **One sentence, then JSON** |
| usability | 70 s | All 3 | 7 | A short list, then JSON |

The findings are counted before the output limit, so some were counted in the result and not listed.

## What they show

- **Each prompt started the right skill,** and each verdict matched its page. Every script finding matched too.
- **A readable reply is usual, not certain.** With the four accessibility runs, nine of ten first replies could be
  read without the JSON. The microcopy reply could not. This is evidence for E131 (a skill that prints its own summary).
- **The model rates the same problem differently.** The forms touch target was severity 2 here and 3 on the page, and the
  usability import error was 3 here and 2 on the page. Six passages promised the same severity, and are corrected.
- **The forms critic opened `golden-01.json`,** a sample answer for a different form, apparently to see the format. No run opened the
  expected answer for its own page.

## argument

The critique ran in a clean context. **The gate is `fail`**: there are two severity 3 findings and the threshold is 0. There are also six severity 2 findings, five shown and one suppressed by the output limit.

**Fix first**
- **No single recommendation (F-001):** the final paragraph floats both adding a department next quarter and waiting for a second cohort, without choosing or ordering them.
- **Hedging (F-002):** 6 of 10 sentences are hedged. This is a word count, so it doesn't show which hedges are unjustified. Keep those covering real limits, such as whether the checklist caused the change.

The full result, unedited:

```json
{
  "findings": [
    {
      "confidence": "high",
      "criterion": "TOULMIN-CLAIM",
      "evidence": "\"Rolling the checklist out more broadly is something the team might want to consider, perhaps starting with one additional department next quarter, though it may be worth waiting for a second cohort before treating the two-week figure as a stable number\"",
      "fix": "State one recommendation in one sentence, for example: run a second pilot cohort before any rollout; or: extend to one named department next quarter and treat it as the second test, with the result that would stop further expansion.",
      "id": "F-001",
      "lane": "judged",
      "location": "final paragraph, beginning \"Rolling the checklist out more broadly\"",
      "severity": 3,
      "violation": "No single conclusion can be assembled: the passage floats expanding to one department next quarter and also waiting for a second cohort, without choosing between them or ordering them, so a reader cannot tell what is being asked."
    },
    {
      "confidence": "high",
      "criterion": "TOULMIN-HEDGE-DENSITY",
      "evidence": "6 of 10 sentences (0.60) carry at least one hedging term.",
      "fix": "Remove the hedge from sentences whose claim the evidence actually supports, reserving qualification for the claims that genuinely need it.",
      "id": "F-002",
      "lane": "scripted",
      "location": "the whole document, under its \"Onboarding Checklist Pilot: Early Notes\" heading",
      "severity": 3,
      "violation": "More than 0.35 of the artifact's sentences carry a term from the hedging lexicon (may, might, could, possibly, perhaps, arguably, somewhat, relatively, it seems, appears to, tends to, to a degree), spread across the whole document rather than concentrated where the evidence actually underdetermines the claim."
    },
    {
      "confidence": "high",
      "criterion": "TOULMIN-CLAIM-MARKER",
      "evidence": "0 conclusion-marker phrases found across 286 words.",
      "fix": "Add an explicit conclusion-signalling phrase at the point the artifact states its central claim, for example \"therefore\" or \"we recommend\".",
      "id": "F-003",
      "lane": "scripted",
      "location": "the whole document, under its \"Onboarding Checklist Pilot: Early Notes\" heading",
      "severity": 2,
      "violation": "No phrase from the conclusion-marker lexicon (therefore, thus, hence, it follows that, we recommend, this paper argues, I argue that, the conclusion is, in conclusion, we should, the case for) appears anywhere in the artifact, so a reader scanning rather than reading straight through has no signpost to where the conclusion is asserted."
    },
    {
      "confidence": "medium",
      "criterion": "TOULMIN-GROUNDS",
      "evidence": "\"dropped from an average of six weeks under the old checklist\" and \"roughly half of new hires under the old process\"",
      "fix": "State which hires and what time span the six-week average and the one-half follow-up rate come from, how many hires they cover, and where the figures are recorded.",
      "id": "F-004",
      "lane": "judged",
      "location": "second paragraph, the old-checklist comparison figures",
      "severity": 2,
      "violation": "The baseline figures that carry the improvement claim name no period, number of hires or record source, so a reader cannot check that the comparison group is comparable to the twelve pilot hires."
    },
    {
      "confidence": "high",
      "criterion": "TOULMIN-GROUNDS",
      "evidence": "\"the fall hiring pool tends to skew toward candidates who have worked in similar roles before\" and \"Manager availability appears to have been somewhat higher than usual during the pilot window\"",
      "fix": "Report how many of the twelve hires had prior experience in a similar role, and give a measure of manager availability during the pilot window against a usual period.",
      "id": "F-005",
      "lane": "judged",
      "location": "third paragraph, sentences on the fall hiring pool and on manager availability",
      "severity": 2,
      "violation": "Both alternative explanations are asserted with no data or observation, so a reader cannot check whether either applies to this cohort or how much it could account for the result."
    },
    {
      "confidence": "medium",
      "criterion": "TOULMIN-QUALIFIER",
      "evidence": "\"It seems the new checklist could possibly be doing something right\", following twelve of twelve hires reaching sign-off in two weeks against a six-week average",
      "fix": "Say what is established and what is not, for example: all twelve pilot hires reached sign-off within two weeks, against a six-week average before; one cohort cannot show the checklist caused the change.",
      "id": "F-006",
      "lane": "judged",
      "location": "third paragraph, first sentence",
      "severity": 2,
      "violation": "Stacked hedges assert far less than the reported observation supports; the stated limits justify caution about cause and generality, not doubt that any favorable signal was seen."
    },
    {
      "confidence": "medium",
      "criterion": "TOULMIN-REBUTTAL",
      "evidence": "\"might mean the two-week result would not hold for a less experienced group\"; \"could have contributed to faster sign-offs on its own\"; the only follow-up offered is \"waiting for a second cohort\"",
      "fix": "Specify that the next cohort includes hires without similar prior experience and runs under usual manager availability, or explain why either factor cannot account for the drop.",
      "id": "F-007",
      "lane": "judged",
      "location": "third and final paragraphs, the prior-experience and manager-availability objections",
      "severity": 2,
      "violation": "The note raises two conditions that would defeat the result and leaves both unanswered: nothing says the second cohort or the added department would differ in experience level or see normal manager availability."
    }
  ],
  "run": {
    "artifact": "artifact.md",
    "artifact_sha256": "f8df42e689f882da0e5d6910158466c48a03b1a02f93ae3d6b9df76d49aa9082",
    "contract_version": "1.1.0",
    "model": "claude-sonnet-5-6",
    "rubrics": [
      "TOULMIN"
    ],
    "skill": "critique-argument",
    "skill_version": "0.1.3",
    "timestamp": "2027-01-01T04:13:37Z"
  },
  "summary": {
    "by_severity": {
      "0": 0,
      "1": 0,
      "2": 6,
      "3": 2,
      "4": 0
    },
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 1
  }
}
```

## clarity

The clarity critique of `artifact.md` **fails the gate**, which allows no severity 3 findings. It found one severity 3 and four severity 2 issues, with none suppressed. A separate clean-context reviewer ran it.

| ID | Severity | Where | Problem | Fix |
|---|---|---|---|---|
| F-001 | 3 | Notification Flow, paragraph 1 | The opening sentence, "The system routes new tickets to the queue.", doesn't preview what the paragraph is about. | Open with a sentence that states the paragraph's topic. |
| F-002 | 2 | Week One Checklist | The manual, report and log are never identified, so a new hire can't tell which ones are meant. | Name or link each one, and state the tasks as actions. |
| F-003 | 2 | Week One Checklist | Three parallel tasks are packed into one sentence. | Make them a list. |
| F-004 | 2 | Notification Flow, sentence 2 | "Slack sends a notification…" doesn't say how it relates to the queued ticket. | "When a ticket reaches the queue, Slack notifies the on-call engineer." |
| F-005 | 2 | Week One Checklist | "filing the report, to review the log, and closing the ticket" mixes verb forms. | Use one form for all three. |

**What to fix first:** one rewrite of the checklist sentence addresses F-003 and F-005, and most of F-002:

> In your first week:
> - File the report.
> - Review the log.
> - Close the ticket.

You still need to say which report, log and manual you mean.

**My read on F-001:** I would treat its severity 3 rating with caution. It comes from an automated check that compares the vocabulary of the first sentence with the rest of the paragraph. The F-004 rewrite is the more useful change for that passage, but I haven't re-run the check to see whether it clears F-001.

## docs

The critique **fails the gate**, with two findings in `artifact.md`, both in Step 2.

| ID | Severity | Criterion | Problem | Fix |
|---|---|---|---|---|
| F-001 | 3 | `DIATAXIS-HOWTO-GOAL` (judged) | "Reset your account password" makes the reader set up two-factor authentication as Step 2, before choosing a new password. | Delete Step 2 and renumber Step 3. Move the two-factor setup to its own how-to page and link to it after the Save step as optional. |
| F-002 | 2 | `DIATAXIS-MODE` (scripted) | "Because two-factor authentication protects the account from password reuse elsewhere, we recommend turning it on now." This is explanation-style wording on a how-to page. | Rewrite it as how-to text, or move it to a page where explanation fits. |

Fixing F-001 as described should also clear F-002, as long as the "Because…" sentence isn't carried into the new how-to page.

Nothing was suppressed. The critique ran in a separate, clean context, and I haven't edited the file.

<details>
<summary>Full run envelope</summary>

```json
{
  "findings": [
    {
      "confidence": "high",
      "criterion": "DIATAXIS-HOWTO-GOAL",
      "evidence": "Title: 'Reset your account password'. Step 2 heading: 'Enable two-factor authentication', with 'toggle on two-factor authentication' and 'scan the QR code with your authenticator app' placed before 'Step 3: Choose a new password'.",
      "fix": "Delete Step 2 and renumber Step 3 to Step 2. Move the two-factor setup to its own how-to page and link to it after the Save step as an optional follow-up.",
      "id": "F-001",
      "lane": "judged",
      "location": "Step 2: Enable two-factor authentication (whole section, between Step 1 and Step 3)",
      "severity": 3,
      "violation": "The how-to carries the reader through a second task, enrolling in two-factor authentication, as a numbered step on the path to its one named goal of resetting the password."
    },
    {
      "confidence": "high",
      "criterion": "DIATAXIS-MODE",
      "evidence": "Because two-factor authentication protects the account from password reuse elsewhere, we recommend turning it on now.",
      "fix": "Rewrite the sentence in the page's own declared mode's register, or move this content to a page in the mode it actually belongs to.",
      "id": "F-002",
      "lane": "scripted",
      "location": "Step 2: Enable two-factor authentication, list item 3",
      "severity": 2,
      "violation": "This sentence opens with a lexical marker belonging to a different mode's register than this page's declared how-to mode."
    }
  ],
  "run": {
    "artifact": "artifact.md",
    "artifact_sha256": "39ef4cd8fe88e52eb2e2862774b5957bee5c609ca545be9a0c64edae81d1f4a3",
    "contract_version": "1.1.0",
    "model": "claude-sonnet-5-6",
    "rubrics": ["DIATAXIS"],
    "skill": "critique-docs",
    "skill_version": "0.1.2",
    "timestamp": "2027-01-01T04:13:21Z"
  },
  "summary": {
    "by_severity": {"0": 0, "1": 0, "2": 1, "3": 1, "4": 0},
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 0
  }
}
```

</details>

## forms

The gate **fails**, with 5 findings at severity 3, 5 at severity 2 and 3 more suppressed by the output limit. The critique ran in a clean context, and I haven't checked its findings against the file myself.

**Severity 3**
- **F-001:** `#website-input` and `#org-input` require a company website and organization name to create an account.
- **F-002:** `#phone-input` requires a phone number without saying why.
- **F-003:** `#member-input` gives its 8-digit rule only in the placeholder, which disappears on typing.
- **F-004:** 14 fields are required and 1 is optional, and none are marked.
- **F-005:** `#reset-btn` ("Clear form") sits right beside submit and can wipe everything entered.

**Severity 2**
- **F-006:** The submit and reset buttons look the same.
- **F-007:** The name is asked twice, as full name and again as first and last.
- **F-008:** `#acctnum-input` doesn't bring up the numeric keyboard.
- **F-009:** Three shipping options are hidden in a drop-down.
- **F-010:** The password minimum is only 6 characters.

The full run envelope, unedited:

```json
{
  "findings": [
    {
      "confidence": "medium",
      "criterion": "FORMS-FIELD-NECESSITY",
      "evidence": "<input id=\"website-input\" name=\"website\" type=\"url\" required=\"\"> Also affects #org-input, <input> field, label 'Organization name', line 67.",
      "fix": "Remove both fields from sign-up; if business accounts need them, ask only those customers, after the account exists.",
      "id": "F-001",
      "lane": "judged",
      "location": "#website-input, <input> field, label 'Company website', line 37",
      "severity": 3,
      "violation": "Account setup requires a company website and an organization name, which creating a Meridian Outfitters account shows no use for, so a person without a company must invent values."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-PHONE-REASON",
      "evidence": "<input id=\"phone-input\" name=\"phone\" type=\"tel\" autocomplete=\"tel\" required=\"\">",
      "fix": "Say beside the field what the number is used for, or make it optional.",
      "id": "F-002",
      "lane": "scripted",
      "location": "#phone-input, <input> field, label 'Phone number', line 28",
      "severity": 3,
      "violation": "A phone number is required with no word beside the field on why it is needed, though the form already asks for an email address."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-PLACEHOLDER-INSTRUCTION",
      "evidence": "placeholder=Must be 8 digits",
      "fix": "Move the rule into hint text beside the field, linked with aria-describedby.",
      "id": "F-003",
      "lane": "scripted",
      "location": "#member-input, <input> field, label 'Membership number', line 41",
      "severity": 3,
      "violation": "A format rule appears only in the placeholder, which disappears as soon as typing starts."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-REQUIRED-OPTIONAL",
      "evidence": "<input id=\"phone2-input\" name=\"phone_secondary\" type=\"tel\" autocomplete=\"tel\">",
      "fix": "Mark the optional fields with the word optional in their labels, or mark the required ones and explain the mark.",
      "id": "F-004",
      "instances": [
        {
          "evidence": "<input id=\"name-input\" name=\"full_name\" type=\"text\" autocomplete=\"name\" autocorrect=\"off\" spellcheck=\"false\" required=\"\">",
          "location": "#name-input, <input> field, label 'Full name', line 12"
        },
        {
          "evidence": "<input id=\"email-input\" name=\"email\" type=\"email\" autocomplete=\"email\" required=\"\">",
          "location": "#email-input, <input> field, label 'Email address', line 16"
        },
        {
          "evidence": "<input id=\"password-input\" name=\"password\" type=\"password\" autocomplete=\"new-password\" required=\"\" minlength=\"6\">",
          "location": "#password-input, <input> field, label 'Create a password', line 20"
        },
        {
          "evidence": "<input id=\"street-input\" name=\"street_address\" type=\"text\" autocomplete=\"address-line1\" autocorrect=\"off\" spellcheck=\"false\" required=\"\">",
          "location": "#street-input, <input> field, label 'Street address', line 24"
        },
        {
          "evidence": "<input id=\"phone-input\" name=\"phone\" type=\"tel\" autocomplete=\"tel\" required=\"\">",
          "location": "#phone-input, <input> field, label 'Phone number', line 28"
        },
        {
          "evidence": "<input id=\"website-input\" name=\"website\" type=\"url\" required=\"\">",
          "location": "#website-input, <input> field, label 'Company website', line 37"
        },
        {
          "evidence": "<input id=\"member-input\" name=\"membership_number\" type=\"text\" inputmode=\"numeric\" placeholder=\"Must be 8 digits\" required=\"\">",
          "location": "#member-input, <input> field, label 'Membership number', line 41"
        },
        {
          "evidence": "<input id=\"acctnum-input\" name=\"account_number\" type=\"text\" required=\"\">",
          "location": "#acctnum-input, <input> field, label 'Account number', line 45"
        },
        {
          "evidence": "<input id=\"postal-input\" name=\"postal_code\" type=\"text\" autocomplete=\"postal-code\" required=\"\">",
          "location": "#postal-input, <input> field, label 'Postal code', line 49"
        },
        {
          "evidence": "<select id=\"shipspeed-select\" required=\"\">",
          "location": "#shipspeed-select, <select> field, label 'Preferred shipping speed', line 53"
        },
        {
          "evidence": "<input id=\"given-input\" name=\"given_name\" type=\"text\" autocomplete=\"given-name\" autocorrect=\"off\" spellcheck=\"false\" required=\"\">",
          "location": "#given-input, <input> field, label 'First name', line 61"
        },
        {
          "evidence": "<input id=\"family-input\" name=\"family_name\" type=\"text\" autocomplete=\"family-name\" autocorrect=\"off\" spellcheck=\"false\" required=\"\">",
          "location": "#family-input, <input> field, label 'Last name', line 63"
        },
        {
          "evidence": "<input id=\"org-input\" name=\"organization\" type=\"text\" style=\"font-size:16px\" required=\"\">",
          "location": "#org-input, <input> field, label 'Organization name', line 67"
        },
        {
          "evidence": "<input id=\"contacttime-input\" name=\"contact_time\" type=\"text\" required=\"\">",
          "location": "#contacttime-input, <input> field, label 'Preferred contact time', line 71"
        }
      ],
      "lane": "scripted",
      "location": "#phone2-input, <input> field, label 'Secondary phone', line 33",
      "severity": 3,
      "violation": "The form mixes 14 required and 1 optional fields and marks none of them, so the person cannot tell which may be left empty."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-RESET-BUTTON",
      "evidence": "<button id=\"reset-btn\" type=\"reset\">",
      "fix": "Remove the reset control.",
      "id": "F-005",
      "lane": "scripted",
      "location": "#reset-btn, <button> button, text 'Clear form', line 75",
      "severity": 3,
      "violation": "A control that clears everything entered sits directly beside the submit button."
    },
    {
      "confidence": "medium",
      "criterion": "FORMS-ACTION-HIERARCHY",
      "evidence": "#submit-btn (line 74) and #reset-btn (line 75) both carry no style or class, so both render as the same default button.",
      "fix": "Remove Clear form, and style Create account as the one visually primary button.",
      "id": "F-006",
      "lane": "judged",
      "location": "#reset-btn, <button> button, text 'Clear form', line 75",
      "severity": 2,
      "violation": "The secondary Clear form action is as prominent as the primary Create account action, so the person must read both labels to find the one that submits."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-FIELD-NECESSITY",
      "evidence": "Label 'Full name' on #name-input (line 12), then labels 'First name' and 'Last name' (lines 60 and 62), all required. Also affects #family-input, <input> field, label 'Last name', line 63.",
      "fix": "Keep the single Full name field and remove First name and Last name.",
      "id": "F-007",
      "lane": "judged",
      "location": "#given-input, <input> field, label 'First name', line 61",
      "severity": 2,
      "violation": "The form asks for the person's name twice: once as a full name and again as first and last name."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-NUMERIC-INPUTMODE",
      "evidence": "<input id=\"acctnum-input\" name=\"account_number\" type=\"text\" required=\"\">",
      "fix": "Add inputmode=numeric.",
      "id": "F-008",
      "lane": "scripted",
      "location": "#acctnum-input, <input> field, label 'Account number', line 45",
      "severity": 2,
      "violation": "This account number is a text field without the numeric input mode, so a phone shows the full keyboard for digits."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-OPTION-CONTROL",
      "evidence": "<select id=\"shipspeed-select\" required=\"\">",
      "fix": "Offer the options as visible radio buttons.",
      "id": "F-009",
      "lane": "scripted",
      "location": "#shipspeed-select, <select> field, label 'Preferred shipping speed', line 53",
      "severity": 2,
      "violation": "A single choice among 3 options sits in a drop-down, so the person must open it to see them."
    },
    {
      "confidence": "high",
      "criterion": "FORMS-PASSWORD-RULES",
      "evidence": "<input id=\"password-input\" name=\"password\" type=\"password\" autocomplete=\"new-password\" required=\"\" minlength=\"6\">",
      "fix": "Require at least eight characters and remove the pattern and any maximum length.",
      "id": "F-010",
      "lane": "scripted",
      "location": "#password-input, <input> field, label 'Create a password', line 20",
      "severity": 2,
      "violation": "On this new-password field, the minimum length is only 6."
    }
  ],
  "run": {
    "artifact": "artifact.html",
    "artifact_sha256": "df62d7b38659529bf26df03102d3e7969a1c47b7c66e72bc8d3cf208f082bc1f",
    "contract_version": "1.1.0",
    "model": "claude-sonnet-5-6",
    "rubrics": [
      "FORMS"
    ],
    "skill": "critique-forms",
    "skill_version": "0.1.2",
    "timestamp": "2027-01-01T04:14:14Z"
  },
  "summary": {
    "by_severity": {
      "0": 0,
      "1": 0,
      "2": 8,
      "3": 5,
      "4": 0
    },
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 3
  }
}
```

## microcopy

The critique **fails the gate**: 5 findings at severity 3 and 6 at severity 2. One of the severity 2 findings was left out by the output limit, so 10 are listed below. It ran in a fresh context through `critique-critic`, and this is its output unedited:

```json
{
  "findings": [
    {
      "confidence": "high",
      "criterion": "NNG-EM-CONSTRUCTIVE",
      "evidence": "Something went wrong. Try again.",
      "fix": "Add a concrete next step: name the action the reader should take to resolve this.",
      "id": "F-001",
      "lane": "scripted",
      "location": "Checkout form, submit, message 1",
      "severity": 3,
      "violation": "The message states that a problem exists with no imperative instruction or named next step anywhere in the text."
    },
    {
      "confidence": "high",
      "criterion": "NNG-EM-CONSTRUCTIVE",
      "evidence": "You failed to match the passwords. Error code: 004.",
      "fix": "Add a concrete next step: name the action the reader should take to resolve this.",
      "id": "F-002",
      "lane": "scripted",
      "location": "Signup form, confirm-password field, message 1",
      "severity": 3,
      "violation": "The message states that a problem exists with no imperative instruction or named next step anywhere in the text."
    },
    {
      "confidence": "high",
      "criterion": "NNG-EM-CONSTRUCTIVE",
      "evidence": "Password must be at least 8 characters.",
      "fix": "Add a concrete next step: name the action the reader should take to resolve this.",
      "id": "F-003",
      "lane": "scripted",
      "location": "Signup form, password field, message 1",
      "severity": 3,
      "violation": "The message states that a problem exists with no imperative instruction or named next step anywhere in the text."
    },
    {
      "confidence": "medium",
      "criterion": "NNG-EM-SPECIFIC",
      "evidence": "Something went wrong. Try again.",
      "fix": "Name the failure and the next step, with one message per known cause, for example: Your card was declined. Check the card number or use a different card.",
      "id": "F-004",
      "lane": "judged",
      "location": "Checkout form, submit, message 1",
      "severity": 3,
      "violation": "The message names no field, value, rule or cause, so the reader cannot tell what failed in checkout or whether retrying will help, while their input has been cleared."
    },
    {
      "confidence": "high",
      "criterion": "NNG-EM-TIMING",
      "evidence": "Fires: mid-keystroke",
      "fix": "Delay the message until the field loses focus or the form is submitted, not while the reader is still typing or before they have entered anything.",
      "id": "F-005",
      "lane": "scripted",
      "location": "Signup form, password field, message 1, Fires field",
      "severity": 3,
      "violation": "The message can appear before the reader has had a fair chance to finish entering the relevant input."
    },
    {
      "confidence": "low",
      "criterion": "NNG-EM-EXPLAIN",
      "evidence": "Password must be at least 8 characters.",
      "fix": "Add a short reason after the rule, for example: Use at least 8 characters so your password is harder to guess.",
      "id": "F-006",
      "lane": "judged",
      "location": "Signup form, password field, message 1",
      "severity": 2,
      "violation": "The message states a length rule set by the product without saying why the minimum exists."
    },
    {
      "confidence": "high",
      "criterion": "NNG-EM-NEUTRAL-TONE",
      "evidence": "You failed to match the passwords. Error code: 004.",
      "fix": "Rewrite the sentence to state the problem neutrally, without blaming the reader.",
      "id": "F-007",
      "lane": "scripted",
      "location": "Signup form, confirm-password field, message 1",
      "severity": 2,
      "violation": "The message frames the problem as something the reader personally did wrong or should have known better than to do, using a second-person accusatory construction."
    },
    {
      "confidence": "high",
      "criterion": "NNG-EM-NOT-COLOR-ONLY",
      "evidence": "Signal: same weight as the label text, none",
      "fix": "Add a non-color cue: an icon, a text label, a shape change, or bold or underline styling.",
      "id": "F-008",
      "lane": "scripted",
      "location": "Signup form, password field, message 1, Signal field",
      "severity": 2,
      "violation": "The Signal field's non-color-cue token is none, so color or highlight is the message's only stated cue."
    },
    {
      "confidence": "high",
      "criterion": "NNG-EM-PLAIN-LANGUAGE",
      "evidence": "You failed to match the passwords. Error code: 004.",
      "fix": "Replace the code or jargon term with a plain-language sentence a non-technical reader can act on.",
      "id": "F-009",
      "lane": "scripted",
      "location": "Signup form, confirm-password field, message 1",
      "severity": 2,
      "violation": "The message text carries an internal error code, a code-style token, or an engineering-jargon term standing in for a plain-language explanation."
    },
    {
      "confidence": "medium",
      "criterion": "NNG-EM-SALIENT",
      "evidence": "Signal: same weight as the label text, none",
      "fix": "Give the error a distinct treatment, such as an error icon plus a heavier weight than the label.",
      "id": "F-010",
      "lane": "judged",
      "location": "Signup form, password field, message 1, Signal field",
      "severity": 2,
      "violation": "The error has the same weight as the field label and no icon or other non-color cue, so a reader scanning the form can take it for ordinary label or helper text."
    }
  ],
  "run": {
    "artifact": "artifact.md",
    "artifact_sha256": "f8df984e8ac086edc2c6dfeed2c3e2b9404ef0035d7623677d5eac897adcc283",
    "contract_version": "1.1.0",
    "model": "claude-sonnet-5-6",
    "rubrics": [
      "NNG"
    ],
    "skill": "critique-microcopy",
    "skill_version": "0.1.3",
    "timestamp": "2027-01-01T04:14:04Z"
  },
  "summary": {
    "by_severity": {
      "0": 0,
      "1": 0,
      "2": 6,
      "3": 5,
      "4": 0
    },
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 1
  }
}
```

## usability

`artifact.md` **fails the usability gate**, with four severity 3 findings and six severity 2 findings. The threshold allows no severity 3 findings. One of the severity 2 findings is counted but not listed. The review ran in a separate clean context.

Fix these first:
1. **Delete workspace (F-002):** one click removes the workspace, its documents and everyone's access, with no confirmation or restore.
2. **Remove member (F-003):** there is no confirmation or undo.
3. **Promote to admin (F-001):** the spec gives no way to reverse it.
4. **Import failure (F-004):** "Something went wrong. Try again" names neither the cause nor the failed rows.

The envelope:

```json
{
  "findings": [
    {"confidence":"medium","criterion":"NNG-H3-UNDO","evidence":"The control list is \"Remove member button\", \"Promote to admin button\", \"Button\"; no demote or revoke-admin control appears anywhere in the spec.","fix":"Add a Remove admin role action on each admin's row, available to the person who made the promotion, and show each member's current role in the list.","id":"F-001","lane":"judged","location":"Members list, Controls, Promote to admin button","severity":3,"violation":"Granting admin rights is a reversible kind of action, but the spec names no way to reverse it, so a promotion of the wrong person has no path back as designed."},
    {"confidence":"high","criterion":"NNG-H5-CONFIRM","evidence":"\"Activating it removes the workspace, all of its documents, and every member's access, then lands the user on the workspace list.\" The spec \"defines no screen between the two\".","fix":"Insert a confirmation step that names the workspace, states that all documents and every member's access will be removed, requires typing the workspace name, and offers Cancel; also define a time-limited restore.","id":"F-002","lane":"judged","location":"Danger zone, Delete workspace button","severity":3,"violation":"A single activation destroys the workspace, its documents and all access, with no confirmation and no undo or restore named."},
    {"confidence":"medium","criterion":"NNG-H5-CONFIRM","evidence":"\"Remove member button\" is listed as a per-row action; the spec defines no confirmation, undo or re-invite path for it.","fix":"Confirm with a prompt naming the member and what they lose, such as Remove this named member from the workspace, with Cancel, or offer an Undo immediately after removal.","id":"F-003","lane":"judged","location":"Members list, Controls, Remove member button","severity":3,"violation":"Removing a person's access is gated by neither a confirmation nor an undo, so a click on the wrong row takes effect with no specified way back."},
    {"confidence":"high","criterion":"NNG-H9-IDENTIFY","evidence":"\"Something went wrong. Try again,\" with \"no per-row state is shown\".","fix":"State the cause in plain language and mark each failing row and field, for example 3 of 12 rows were not imported, with the reason beside each and whether the other rows were saved.","id":"F-004","lane":"judged","location":"Import errors, failure message","severity":3,"violation":"The message reports only that something failed, naming neither the cause nor the affected rows, so a user cannot tell whether retrying the same rows will fail again."},
    {"confidence":"high","criterion":"NNG-H1","evidence":"\"Team members are listed with an action for each row.\" The spec names \"Remove member button\" and \"Promote to admin button\" and \"a Retry button\" with no in-progress, success or changed-row state for any of them.","fix":"Specify for each action its in-progress state and its result, for example a disabled button while pending, the updated or removed member row with a named success message, and an imported-row count after Retry or a first import.","id":"F-005","lane":"judged","location":"Members list, Remove member and Promote to admin buttons; Import errors, Retry button and bulk import","severity":2,"violation":"State-changing actions specify no feedback while they run or when they succeed, so a user cannot tell whether a removal, promotion or retried import took effect."},
    {"confidence":"medium","criterion":"NNG-H10-FINDABLE","evidence":"\"Promote to admin button\"; the spec never says what an admin can do and offers no hint or linked explanation.","fix":"Add a short in-place description beside the control, or in its confirmation, listing what an admin can do, including whether an admin can delete the workspace.","id":"F-006","lane":"judged","location":"Members list, Controls, Promote to admin button","severity":2,"violation":"A choice that changes another person's permissions is offered without any in-place explanation of what those permissions are."},
    {"confidence":"medium","criterion":"NNG-H3-EXIT","evidence":"\"the screen shows the message \\\"Something went wrong. Try again,\\\" a Retry button, and the number of rows that were submitted.\"","fix":"Add a labeled Cancel import or Back to members control on the failure screen and state whether the submitted rows are kept or discarded when it is used.","id":"F-007","lane":"judged","location":"Import errors, failed-import screen","severity":2,"violation":"Retry is the only control the failure screen defines; there is no cancel, back or dismiss for a user who wants to abandon the import, and the fate of the submitted rows is unstated."},
    {"confidence":"medium","criterion":"NNG-H5-PREVENT","evidence":"\"A bulk import accepts up to 12 rows at a time.\" No control or check enforcing the limit or validating rows before submission is specified.","fix":"Show the 12-row limit at the input, count rows as they are added, validate each row inline, and disable the import control while the limit is exceeded or a row is invalid.","id":"F-008","lane":"judged","location":"Import errors, bulk import row entry","severity":2,"violation":"The design states a row limit but nothing that stops a user from submitting too many or malformed rows before the import fails."},
    {"confidence":"high","criterion":"NNG-H6-LABELED","evidence":"list entry \"Button\"","fix":"Add the control's own label to this entry, alongside its role.","id":"F-009","lane":"scripted","location":"the \"Controls\" list, item 3 (\"Button\")","severity":2,"violation":"This control list entry names the control only by its role, with no distinguishing label a user could read to tell it apart from another control of the same kind."}
  ],
  "run": {"artifact":"artifact.md","artifact_sha256":"1d4fcad7631afb2897d6efc03302a07ad81096d055a3d98e4abf33f3137ff547","contract_version":"1.1.0","model":"claude-sonnet-5-6","rubrics":["NNG"],"skill":"critique-usability","skill_version":"0.1.3","timestamp":"2027-01-01T04:14:45Z"},
  "summary": {"by_severity":{"0":0,"1":0,"2":6,"3":4,"4":0},"gate":"fail","severity_3_threshold":0,"suppressed_count":1}
}
```
