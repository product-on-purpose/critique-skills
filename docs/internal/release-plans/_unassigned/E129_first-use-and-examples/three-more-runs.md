# Three more recorded first runs, 2026-12-31

The maintainer approved these three runs after [the first one](first-run.md). Each is one session with the
same two prompts and one attempt. The replies below are unedited.

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Model | `claude-sonnet-5-6` | `claude-sonnet-5-6` | `claude-opus-5-6` |
| First reply opens with | A list | A table | A list |
| JSON in the first reply | Yes, folded away | Yes, below the table | No |
| Findings in the result | 7 | 7 | 7, the same ones |
| Reply to the second prompt | A plain table | A plain table | A plain table |
| Time, first prompt and second | 86 s and 7 s | 109 s and 7 s | 81 s and 8 s |

**Setup:** v0.4.2, installed with the marketplace commands into an empty Claude Code configuration, on Claude
Code 2.1.358. The page was `examples/accessibility/artifact.html`, saved as `dashboard.html`. The three ran side
by side, so the times are rough.

## What they show, with the first run

- **Every first reply was readable before any JSON.** That is four of four. Two opened with a table.
- **The second prompt gave a plain table every time.** That is also four of four.
- **All four results held the same seven findings:** six from the script, and `WCAG-2.4.5` from the model.
- **Run 1 found `jsonschema` missing and installed it itself.** The run went on to finish normally.
- **On Opus, Claude reordered the findings and disagreed with some severities.** It also left the JSON out,
  although the skill says to return it unedited. This matters to E131 (a skill that prints its own summary).

## What they do not show

The runs had no screen, and their tools were allowed in advance. So they do not show the permission prompts a
new user meets. They cover one page and one skill. Nobody has recorded the later steps, which are fixing the
page and reviewing it again.

## Run 1, prompt 1

> Critique dashboard.html for accessibility.

`dashboard.html` **fails the accessibility gate**, with four serious findings (severity 3) and three moderate ones (severity 2). The gate allows no severity 3 findings.

**Fix first (severity 3)**
- **Zoom is disabled (line 5):** remove `user-scalable=no`.
- **No way to skip to the content (`<body>`):** wrap the primary content in `<main>` or add a skip link.
- **Invalid page language (line 2):** change `lang="englandshire"` to a valid tag such as `en`.
- **Only one way to find pages (header `<nav>`):** add a site search or sitemap link. This one is low confidence, because your site may provide either outside this file.

**Then (severity 2)**
- **Narrow screens (line 21):** a fixed 400px width forces sideways scrolling at 320px.
- **Button border (line 29):** its contrast is 2.38:1, and it needs at least 3:1.
- **Clipped text (line 25):** `height: 60px; overflow: hidden` cuts off text when readers increase text spacing.

This review read only the markup and declared CSS, not the rendered page. It checks 27 of the 55 WCAG 2.2 A and AA criteria, so fixing these seven would not show that the page conforms.

<details>
<summary>Full critique envelope (unedited)</summary>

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
      "confidence": "low",
      "criterion": "WCAG-2.4.5",
      "evidence": "<a href=\"/districts\">District status</a> <a href=\"/crews\">Crew assignments</a>; the page has no search form, sitemap link, breadcrumb trail or related-links list",
      "fix": "Add a second independent mechanism, such as a site search or a link to a sitemap page. If the site already provides one outside this file, include it in the page markup.",
      "id": "F-003",
      "lane": "judged",
      "location": "\"html > body > header > nav\", <nav> primary navigation, line 15",
      "severity": 3,
      "violation": "The page exposes only one mechanism for locating pages in its set, the primary navigation menu, and does not mark itself as a step in a linear process."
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
    "timestamp": "2027-01-01T00:50:00Z"
  },
  "summary": {
    "by_severity": {"0": 0, "1": 0, "2": 3, "3": 4, "4": 0},
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 0
  }
}
```

</details>

## Run 1, prompt 2

> Show me the findings as a plain table, worst first: what is wrong, where it is, and how to fix it.

| # | Severity | What is wrong | Where it is | How to fix it |
|---|---|---|---|---|
| 1 | 3, serious | Readers can't zoom the page | Viewport `<meta>` tag, line 5 | Remove `user-scalable=no` |
| 2 | 3, serious | Keyboard and screen reader users have no way to skip to the main content | `<body>`, line 13 | Wrap the main content in `<main>`, or add a skip link as the first focusable element |
| 3 | 3, serious (low confidence) | The navigation menu is the only way to find other pages | Header `<nav>`, line 15 | Add a site search or sitemap link. If your site already has one, include it on this page |
| 4 | 3, serious | The page language is set to `englandshire`, which isn't a valid language tag | `<html>` tag, line 2 | Change it to `lang="en"` |
| 5 | 2, moderate | A 400px-wide block forces sideways scrolling on narrow screens | First `<div>` directly inside `<body>`, line 21 | Use a relative `max-width`, or add a media query that shrinks it |
| 6 | 2, moderate | The button's border is too faint: 2.38:1 contrast, minimum 3:1 | `<button>`, line 29 | Darken the border (`#a8a8a8` on white now) |
| 7 | 2, moderate | Text gets cut off when readers increase text spacing | Second `<div>` directly inside `<body>`, line 25 | Remove the fixed `height: 60px`, or change `overflow: hidden` to `visible` or `auto` |

## Run 2, prompt 1

> Critique dashboard.html for accessibility.

`dashboard.html` **fails the accessibility gate**, with 4 findings at severity 3 and 3 at severity 2. This came from a clean-context critic that checked 27 of the 55 WCAG 2.2 A and AA criteria by reading the markup and CSS. The page wasn't rendered or tried with a keyboard, so fixing these won't by itself show that it conforms.

| ID | Severity | Problem | Fix |
|---|---|---|---|
| F-001 | 3 | Zoom is disabled by `user-scalable=no` (line 5) | Remove it |
| F-002 | 3 | There is no `<main>` landmark or skip link | Wrap the main content in `<main>`, or add a skip link |
| F-003 | 3 | The nav menu is the only visible way to find pages | Add search or a sitemap link |
| F-004 | 3 | `lang="englandshire"` isn't a valid language tag | Use `lang="en"` |
| F-005 | 2 | A `<div>` with a fixed 400px width forces sideways scrolling on narrow screens | Use a relative `max-width` or a media query |
| F-006 | 2 | The button border contrast is 2.38:1, below the 3:1 minimum | Darken the border |
| F-007 | 2 | A 60px box with `overflow: hidden` clips text when spacing is increased | Let the box grow with its content |

**Check F-003 before acting on it.** The critic marked it low confidence because it saw only this page. If the site already has search or a sitemap elsewhere, dismiss it.

F-001 and F-004 are one-line fixes, so I'd start there.

The full report, as returned:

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
      "confidence": "low",
      "criterion": "WCAG-2.4.5",
      "evidence": "<nav> with <a href=\"/districts\">District status</a> and <a href=\"/crews\">Crew assignments</a>; the page has no search form, sitemap link, breadcrumb trail or related-links list",
      "fix": "Add a second independent route, such as a site search form or a link to a sitemap page that lists this dashboard.",
      "id": "F-003",
      "lane": "judged",
      "location": "\"html > body > header > nav\", <nav> element holding the links 'District status' and 'Crew assignments', line 15",
      "severity": 3,
      "violation": "The page exposes only one way of locating pages, its primary navigation menu, and nothing marks it as a step in a linear process. This is judged from one static page, so a mechanism provided elsewhere on the site would not be visible here."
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
    "timestamp": "2027-01-01T00:50:22Z"
  },
  "summary": {
    "by_severity": {"0": 0, "1": 0, "2": 3, "3": 4, "4": 0},
    "gate": "fail",
    "severity_3_threshold": 0,
    "suppressed_count": 0
  }
}
```

## Run 2, prompt 2

> Show me the findings as a plain table, worst first: what is wrong, where it is, and how to fix it.

| # | Severity | What is wrong | Where it is | How to fix it |
|---|---|---|---|---|
| 1 | 3 | Users can't zoom the page | Viewport `<meta>` tag, line 5 | Remove `user-scalable=no` |
| 2 | 3 | No way to skip to the main content | `<body>`, line 13 | Wrap the main content in `<main>`, or add a skip link as the first focusable element |
| 3 | 3 | The page language is set to `englandshire`, which isn't a valid tag | `<html>` tag, line 2 | Change it to `lang="en"` |
| 4 | 3 (low confidence) | The nav menu is the only visible way to find pages | Header `<nav>` with "District status" and "Crew assignments", line 15 | Add search or a sitemap link, unless the site already has one elsewhere |
| 5 | 2 | A fixed 400px width forces sideways scrolling on narrow screens | First `<div>` directly under `<body>`, line 21 | Use a relative `max-width` or a media query |
| 6 | 2 | Text gets cut off when readers increase text spacing | Second `<div>` directly under `<body>` (60px high, `overflow: hidden`), line 25 | Remove the fixed height, or let the overflow show or scroll |
| 7 | 2 | The button's border is too faint (2.38:1, needs 3:1) | `<button>` directly under `<body>`, line 29 | Darken the border |

Severity 3 is worse than 2. The order among findings with the same severity is my suggestion for what to fix first.

## Run 3, prompt 1

> Critique dashboard.html for accessibility.

I'll check these findings against the source before I summarise them.

`dashboard.html` fails the accessibility review, with seven findings. I checked each against the source: four are clear problems, and three are overstated or debatable. The most urgent is a status message that gets cut off on phones.

### Fix these
1. **Status message gets cut off (line 25, WCAG 1.4.12).** `.status-box` has `height: 60px; overflow: hidden`. The review rated this moderate and only flagged it for readers who increase text spacing. I'd put it first: by my estimate the text wraps past two lines on a phone, so the outage details are hidden at default settings too.
   - **Fix:** use `min-height: 60px` and remove `overflow: hidden`.
2. **Zoom is disabled (line 5, WCAG 1.4.4).** `user-scalable=no` blocks pinch zoom in browsers that honour it.
   - **Fix:** remove it from the viewport tag.
3. **Invalid page language (line 2, WCAG 3.1.1).** `lang="englandshire"` isn't a valid language tag, so screen readers may use the wrong pronunciation.
   - **Fix:** use `lang="en"`, or `en-GB` or `en-US` as appropriate.
4. **Fixed-width banner (line 8, WCAG 1.4.10).** At `width: 400px`, the banner forces sideways scrolling on a 320px screen.
   - **Fix:** use `max-width: 400px` instead.

### Less certain
- **No `<main>` or skip link (line 13, WCAG 2.4.1).** The review rated this serious. I'd call it an easy improvement, because only two links come before the `<h1>`, and that heading arguably already gives people a way past them. Wrap the content after the header in `<main>`.
- **Faint button border (line 10, WCAG 1.4.11).** `#a8a8a8` on white is 2.38:1, below the 3:1 minimum. That minimum may not apply here, since the "Refresh status" label can identify the button without its border. Darkening it to `#767676` settles the question.
- **Only one way to find other pages (line 15, WCAG 2.4.5).** This was also rated serious, but it applies to the whole site and can't be judged from one file. Ignore it if the site has search, a sitemap or similar elsewhere.

### What this doesn't cover
This was a check of the code only, covering 27 of the 55 WCAG 2.2 A and AA criteria, so fixing everything here doesn't prove conformance. The page also has no script, so I couldn't tell whether "Refresh status" works or whether screen readers announce the update. Test that in the running page with a keyboard and a screen reader.

I haven't changed the file. Do you want me to apply the four fixes, plus `<main>` and the darker border?

## Run 3, prompt 2

> Show me the findings as a plain table, worst first: what is wrong, where it is, and how to fix it.

| # | What is wrong | Where | How to fix it |
|---|---|---|---|
| 1 | The outage message is cut off when it wraps past about two lines, likely on phones | Status box, lines 9 and 25 | Replace `height: 60px; overflow: hidden` with `min-height: 60px` |
| 2 | Pinch zoom is disabled | Viewport tag, line 5 | Remove `user-scalable=no` |
| 3 | The page language is invalid, so screen readers may mispronounce the text | `<html>` tag, line 2 | Change `lang="englandshire"` to `lang="en"` |
| 4 | The banner is wider than a small phone screen, forcing sideways scrolling | Banner, lines 8 and 21 | Change `width: 400px` to `max-width: 400px` |
| 5 | There is no main landmark or skip link (arguable, since the heading comes after only two links) | `<body>`, line 13 | Wrap the content after the header in `<main>` |
| 6 | The button border is faint: 2.38:1 against a 3:1 minimum (arguable, since the label may be enough to identify the button) | "Refresh status" button, lines 10 and 29 | Darken the border to `#767676` |
| 7 | The navigation is the only visible way to find other pages (can't be confirmed from one file) | `<nav>`, line 15 | Add site search or a sitemap link, unless the site already has another route |

The order is mine. The review tool rated 2, 3, 5 and 7 as serious and 1, 4 and 6 as moderate. I moved 1 to the top because it can hide outage details, and put 5 to 7 last because they are less certain.
