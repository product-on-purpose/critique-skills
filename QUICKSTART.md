# QUICKSTART

Install the plugin, review one small web page, and fix what you agree with. It takes about ten minutes,
inside one Claude Code session. You need Claude Code and Python. You do not need an API key.

To see first what is sent to a model, or which skill fits your own file, read
[Before you run a critique](docs/reference/running-a-critique.md).

## 1. Install

**In Claude Code**, type these two lines, one at a time:

```
/plugin marketplace add product-on-purpose/agent-plugins
/plugin install critique-skills@product-on-purpose
```

If Claude Code asks you to reload or restart, do that before step 2.

**In a terminal**, install the one Python package that the checks need:

```
pip install "jsonschema>=4.20,<5"
```

If `pip` is not found, use `python -m pip install "jsonschema>=4.20,<5"`. If you skip this step, the
first run stops and names this command. The project is tested on Python 3.12 and 3.14.

> [!NOTE]
> The marketplace pins one released version, so you get that release and not the latest commit.
> To run the benchmark or the scripts yourself, clone the
> [repository](https://github.com/product-on-purpose/critique-skills) as well.

## 2. Review one page

Make an empty folder, and save this page in it as `dashboard.html`. Its faults are deliberate.

```html
<!DOCTYPE html>
<html lang="englandshire">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<title>Storm Response Dashboard</title>
<style>
.promo-banner { width: 400px; }
.status-box { height: 60px; overflow: hidden; }
.btn-secondary { border: 1px solid #a8a8a8; background-color: #ffffff; }
</style>
</head>
<body>
<header>
<nav>
<a href="/districts">District status</a>
<a href="/crews">Crew assignments</a>
</nav>
<h1>Storm response dashboard</h1>
</header>
<div class="promo-banner">
<p>Crews are staged in all four districts ahead of tonight's forecast.</p>
</div>

<div class="status-box" role="status">
<p>District 3 reported scattered outages affecting roughly two hundred customers near the river crossing, and crews are en route to restore service before the overnight low arrives.</p>
</div>

<button class="btn-secondary" type="button">Refresh status</button>
</body>
</html>
```

Open Claude Code in that folder and type:

> Critique dashboard.html for accessibility.

Claude picks the `critique-accessibility` skill from your words. If it does not, say "Use
critique-accessibility on dashboard.html." Claude may ask for permission to read the file and run a script.

## 3. Read what comes back

You usually get a short summary of the problems. The layout changes from run to run: it may be a table or
a list. A block of JSON may follow it. **You can ignore the JSON.** It is the same result in a form that
other programs can read.

**If you see mostly JSON, or want a plain table, ask for one:**

> Show me the findings as a plain table, worst first: what is wrong, where it is, and how to fix it.

These six problems come from a script, so every run should find them:

| Severity | What is wrong | Where | How to fix it |
|---|---|---|---|
| 3 | Readers cannot zoom the page | Viewport tag, line 5 | Remove `user-scalable=no` |
| 3 | There is no way to skip to the main content | `<body>`, line 13 | Wrap the main content in `<main>` |
| 3 | The page language is not a real language | `<html>` tag, line 2 | Use `lang="en"` |
| 2 | A fixed width forces sideways scrolling on a phone | Banner, line 21 | Use `max-width` |
| 2 | Text is cut off when a reader widens the spacing | Status box, line 25 | Remove the fixed height |
| 2 | The button's border is too faint | Button, line 29 | Use a darker border |

**Severity** runs from 0 to 4. 4 is the worst, and 3 means "fix this before release".

The model can add problems of its own, and those can differ between runs. In four recorded runs it added
the same one each time, with a note of doubt: the menu is the only way to find other pages.

## 4. Decide, and fix

**Nothing has changed your file.** You decide what to do about each problem, and you can disagree. Tell
Claude in plain words, for example:

> Fix the zoom, the page language and the cut-off text. Leave the rest.

Then check the result:

> Critique dashboard.html for accessibility again.

That is the whole loop: review, decide, fix, review again.

## Next

- **Use it on your own file.** [Before you run a critique](docs/reference/running-a-critique.md) says which
  skill fits which file.
- **Follow one page all the way to a clean result:**
  [Fix one page from start to finish](docs/tutorials/fix-one-page.md).
- **See every skill at work:** [the examples](examples/README.md).
- **Keep a record of your decisions,** for a team or an audit:
  [Dispositions](docs/how-to/dispositions.md).
- **Use the JSON in a program or a build:** [the critique contract](docs/reference/critique-contract.md) and
  [Gate in CI](docs/how-to/gate-in-ci.md).
