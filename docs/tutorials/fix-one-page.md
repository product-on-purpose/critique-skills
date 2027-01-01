---
title: Fix one page from start to finish
description: Review a small web page, decide which findings to act on, fix them, and check the result
audience: both
level: beginner
---

# Fix one page from start to finish

In this tutorial you review one small web page and clear the six problems that a script can prove. On the
way you turn one finding down, because deciding is your job and not the tool's. It takes about fifteen minutes.

You need the plugin installed and `dashboard.html` saved in an empty folder.
[The quickstart](../../QUICKSTART.md) covers both in steps 1 and 2.

## 1. Ask for a review

Open Claude Code in the folder and type:

> Critique dashboard.html for accessibility.

Then ask for the result in a form that is easy to work from:

> Show me the findings as a plain table, worst first: what is wrong, where it is, and how to fix it.

You should see six or seven rows. Your wording will differ from the wording on this page.

## 2. Sort the findings

Go down the table and ask one question of each row: **is this true of my page?** Look at the line it names.

| Finding | Is it true? | Decision |
|---|---|---|
| Readers cannot zoom | Yes. Line 5 says `user-scalable=no` | Fix |
| No way to skip to the main content | Yes. The page has no `<main>` | Fix |
| The page language is not a real language | Yes. Line 2 says `englandshire` | Fix |
| A fixed width forces sideways scrolling | Yes. Line 8 sets `width: 400px` | Fix |
| Text is cut off when a reader widens the spacing | Yes. Line 9 fixes the height and hides the rest | Fix |
| The button's border is too faint | Yes. It measures 2.38:1, and the minimum is 3:1 | Fix |
| The menu is the only way to find other pages | **Not from this page alone** | Turn down |

The first six come from a script, which measures the markup. The last one, if you see it, comes from the
model. It saw one file, so it cannot know whether the site has a search page or a site map. For this
tutorial, say that the site has one. The finding is then wrong, and you turn it down.

## 3. Fix what you agreed with

Tell Claude what you decided:

> Fix all of them except the one about finding other pages. The site has a search page, so that one does not
> apply. Change nothing else.

Seven small edits are enough:

| Line | Before | After |
|---|---|---|
| 2 | `lang="englandshire"` | `lang="en"` |
| 5 | `initial-scale=1, user-scalable=no` | `initial-scale=1` |
| 8 | `width: 400px` | `max-width: 400px` |
| 9 | `height: 60px; overflow: hidden` | `min-height: 60px` |
| 10 | `#a8a8a8` | `#767676` |
| After 20 | nothing | `<main>` |
| After 29 | nothing | `</main>` |

Claude may choose different edits that work as well. Compare your page with
[the corrected page](../../examples/accessibility/fixed.html) if you want to check.

## 4. Review it again

> Critique dashboard.html for accessibility again.

**The six script findings should be gone.** On the corrected page linked above, the script reports nothing.

**The review may still say that the page fails.** The model will probably raise the seventh finding again,
because it still cannot see the rest of the site. Telling it about the search page does not help: each
review sets aside what people say about a file, so that nobody can talk it into a pass. You have already
answered that finding, so you are done.

If one of the six is still there, read the line it names. The edit probably missed it.

## What you have done

You ran a review, checked each finding against the page, turned one down for a reason, and confirmed the
fixes. Use the same four steps on any file.

**A clean result is not a certificate.** This skill checks 27 of the 55 accessibility criteria at levels A
and AA, and it reads the file without opening it in a browser.

## Next

- [Before you run a critique](../reference/running-a-critique.md), to choose a skill for your own file.
- [The worked example for this page](../../examples/accessibility/README.md), which explains the findings.
- [Dispositions](../how-to/dispositions.md), to keep a record of what you decided and why.
