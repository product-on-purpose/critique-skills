# One recorded first run, 2026-12-31

This is the run that decision D5 in [the plan](plan.md) allowed: one session, two prompts, one attempt.
The two replies below are unedited. They are everything Claude said to the user.

| | |
|---|---|
| Plugin | The files of release v0.4.2, loaded with `--plugin-dir`. `/plugin install` was not run |
| Input | `examples/accessibility/artifact.html`, copied to an empty folder as `dashboard.html` |
| Model and CLI | `claude-sonnet-5-6`, Claude Code 2.1.358, run without a screen (`claude -p`) |
| Isolation | No user settings, no other installed plugins |
| Time | 50 seconds for the first prompt, 4 seconds for the second |

**What it does not show.** One run cannot show how often this happens. An interactive session also shows
progress lines and may ask for permission, and this one did neither. The plugin's own folder holds the
expected findings for this page. The critic listed the skill's files, and no command in the full
transcript opened one that holds expected findings.

## Prompt 1

> Critique dashboard.html for accessibility.

`dashboard.html` **fails** the accessibility gate, with four severity 3 findings and three severity 2. The review checks 27 of the 55 WCAG 2.2 A and AA criteria against the markup and CSS only, not a rendered page.

| ID | Severity | Problem | Fix |
|---|---|---|---|
| F-001 | 3 | Zoom is disabled by `user-scalable=no` (line 5) | Remove it |
| F-002 | 3 | There is no `<main>` landmark or skip link | Wrap the main content in `<main>` or add a skip link |
| F-003 | 3 | The two-link `<nav>` is the only way to find other pages (medium confidence) | Add search or a sitemap link |
| F-004 | 3 | `lang="englandshire"` is not a valid language tag | Use `lang="en"` |
| F-005 | 2 | A 400px fixed width forces horizontal scrolling on narrow screens (line 21) | Use a relative `max-width` |
| F-006 | 2 | The button border contrast is 2.38:1, below 3:1 (line 29) | Darken the border |
| F-007 | 2 | A fixed height with `overflow: hidden` can clip text when spacing is increased (line 25) | Remove the fixed height |

F-001 and F-004 are one-line fixes. F-003 applies only if this page belongs to a multi-page site and isn't a step in a process; the links to `/districts` and `/crews` suggest it is part of a site.

The full report, unedited:

```json
{
  "findings": [
    {
      "confidence": "high",
      "criterion": "WCAG-1.4.4",
      "evidence": "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, user-scalable=no\">",
      "fix": "Remove user-scalable=no so readers can zoom the page.",
      "id": "F-001",
      "lane": "scripted",
      "location": "\"html > head > meta:nth-of-type(2)\", <meta> viewport element, line 5",
      "severity": 3,
      "violation": "The viewport meta tag sets user-scalable=no, disabling browser zoom entirely."
    },
    {
      "confidence": "high",
      "criterion": "WCAG-2.4.1",
      "evidence": "<body>; 2 focusable element(s) precede the first heading",
      "fix": "Add a <main> element wrapping the primary content, or a skip link as the first focusable element linking to it.",
      "id": "F-002",
      "lane": "scripted",
      "location": "\"html > body\", <body> opening tag, line 13",
      "severity": 3,
      "violation": "The page provides neither a main landmark (a <main> element or role=\"main\") nor a leading same-page skip link."
    },
    {
      "confidence": "medium",
      "criterion": "WCAG-2.4.5",
      "evidence": "The only navigation mechanism in the document is <nav> with two links, /districts and /crews; there is no search form, sitemap link, breadcrumb trail or related-links list.",
      "fix": "Add a second independent mechanism, such as a site search or a link to a sitemap, alongside the primary navigation.",
      "id": "F-003",
      "lane": "judged",
      "location": "\"body > header > nav\", <nav> element with the links 'District status' and 'Crew assignments', line 15",
      "severity": 3,
      "violation": "The page exposes fewer than two independent ways of locating pages in its set, and nothing marks it as a step in a linear process."
    },
    {
      "confidence": "high",
      "criterion": "WCAG-3.1.1",
      "evidence": "<html lang=\"englandshire\">",
      "fix": "Set lang to a well-formed BCP 47 tag identifying the page's default language, for example lang=\"en\".",
      "id": "F-004",
      "lane": "scripted",
      "location": "\"html\", <html> element, line 2",
      "severity": 3,
      "violation": "The <html> element's lang attribute 'englandshire' is not a well-formed BCP 47 language tag."
    },
    {
      "confidence": "high",
      "criterion": "WCAG-1.4.10",
      "evidence": "declared width: 400px",
      "fix": "Cap the element's width with a relative max-width (a percentage or viewport unit), or add a media query that shrinks it below 320px.",
      "id": "F-005",
      "lane": "scripted",
      "location": "\"html > body > div:nth-of-type(1)\", <div> element, line 21",
      "severity": 2,
      "violation": "A fixed width of 400px forces horizontal scrolling once the viewport narrows to 320px, with no responsive override."
    },
    {
      "confidence": "high",
      "criterion": "WCAG-1.4.11",
      "evidence": "boundary color #a8a8a8 against adjacent background #ffffff, contrast ratio 2.38:1",
      "fix": "Darken the border or outline color, or change the adjacent background, until the ratio reaches at least 3:1.",
      "id": "F-006",
      "lane": "scripted",
      "location": "\"html > body > button\", <button> element boundary, line 29",
      "severity": 2,
      "violation": "Component boundary contrast ratio 2.38:1 is below the 3:1 AA minimum."
    },
    {
      "confidence": "high",
      "criterion": "WCAG-1.4.12",
      "evidence": "height: 60px; overflow: hidden",
      "fix": "Remove the fixed height so the element grows with its content, or replace the clipped overflow with visible or auto.",
      "id": "F-007",
      "lane": "scripted",
      "location": "\"html > body > div:nth-of-type(2)\", <div> element, line 25",
      "severity": 2,
      "violation": "A fixed height combined with clipped overflow truncates this element's text once a reader applies wider line, paragraph, letter, or word spacing."
    }
  ],
  "run": {
    "artifact": "dashboard.html",
    "artifact_sha256": "e3e4ed279f5b6fa75489f509ac93619b3e1926cb80b40adb3633986c1e60d203",
    "contract_version": "1.1.0",
    "model": "claude-sonnet-5-6",
    "rubrics": ["WCAG"],
    "skill": "critique-accessibility",
    "skill_version": "0.2.3",
    "timestamp": "2026-12-31T20:45:01Z"
  },
  "summary": {
    "by_severity": {"0": 0, "1": 0, "2": 3, "3": 4, "4": 0},
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 0
  }
}
```

## Prompt 2

> Show me the findings as a plain table, worst first: what is wrong, where it is, and how to fix it.

| Severity | What is wrong | Where | How to fix |
|---|---|---|---|
| 3 | Users can't zoom the page | Viewport `<meta>` tag, line 5 | Remove `user-scalable=no` |
| 3 | Keyboard and screen reader users have no way to skip to the main content | `<body>`, line 13 | Wrap the main content in `<main>`, or add a skip link as the first focusable element |
| 3 | The page language is set to `englandshire`, which isn't a real language code | `<html>` tag, line 2 | Change it to `lang="en"` |
| 3 | The menu is the only way to find other pages (medium confidence) | Header `<nav>` with "District status" and "Crew assignments", line 15 | Add a site search or a sitemap link |
| 2 | Narrow screens have to scroll sideways | First `<div>` directly inside `<body>`, line 21 | Replace the fixed 400px width with a flexible one, such as `width: 100%; max-width: 400px` |
| 2 | Text can be cut off when a reader increases text spacing | Second `<div>` directly inside `<body>`, line 25 | Remove the fixed 60px height, or stop hiding the overflow |
| 2 | The button's border is too faint to see easily (2.38:1; needs 3:1) | `<button>` directly inside `<body>`, line 29 | Darken the border colour |
