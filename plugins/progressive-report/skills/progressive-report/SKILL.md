---
name: progressive-report
description: Writes a report, a write-up in up to three levels of detail that the reader digs into piece by piece, and by default renders it as a self-contained HTML page. Its length follows the stakes, from a few lines for a simple question or low-risk review to a long, layered plan for something risky. The top level is a quick skim of only what the reader needs to decide; indented lines under each piece hold the explanation, and a second indent holds nitty-gritty moved out of crowded detail. Use whenever the user asks for a progressive or layered report, or a "report I can dig into".
---

# Reports

Every report is written the same way: it gives the reader the whole picture in a few lines, and lets them open any group of it for more. It has up to three levels of detail:

| Level | Written as | Holds | Reader |
| --- | --- | --- | --- |
| Top | Lines with no indent | Only what the reader needs to understand the outcome and make decisions | Someone slightly technical, like a project manager, who still needs to catch what a developer must know |
| Detail 1 | Lines indented with one tab, under the group they explain | Most of the explanation: the how and the why, options considered, names, numbers | A developer who wants to check the work |
| Detail 2 | Lines indented with two tabs, under the detail 1 group they explain | Nitty-gritty moved out of a crowded detail 1: edge cases, exact code, formulas, sources | A developer reviewing closely |

The bundled HTML renderer (see [Delivering it](#delivering-it)) shows the top level as a page. Each group with detail under it can be opened: detail 1 opens as a page laid over it, and detail 2 as a small card by the group. Anywhere else, the file still reads top to bottom as an indented outline.

## Size it first

Before writing, decide how big the report should be.

- **Size follows stakes.** A simple question or a low-risk PR review takes a few lines: the verdict, one sentence on what changed, and any nits or caveats tucked under it. A detailed plan, a risky migration, or a security or data-loss discussion can run long. Never pad a short report to look thorough; if there's nothing for detail 1, write none.
- **The top level is a highlight reel** the reader skims in seconds. Short lines or bullets, one point each, no prose paragraphs. Verdict or decision first, then only what changes the reader's next action.
- **Detail 1 holds most of the explanation.** Detail 2 is not a default home for content: use it only to move nitty-gritty out of detail 1 once detail 1 is crowded, never when detail 1 is still short.

## Format

It's Markdown, with tabs for the levels:

- Lines with no blank line between them form a **group**, and a blank line starts the next group. A group can be one line, a few bullets, a heading with its bullets, a whole list, or a table.
- Lines indented with **one tab** are detail 1 for the group they sit in. Lines indented with **two tabs** are detail 2 for the detail 1 group they sit in. The reader opens a group's detail by clicking anywhere in the group.
- Put a group's detail right after its last line, then a blank line before the next group. Detail written under any line of a group belongs to the whole group, so if a line needs detail of its own, give it its own group with a blank line around it.
- Use a real tab character, never spaces. Spaces don't make a level.
- Every line in a group shows on its own line, the way you wrote it; don't hard-wrap sentences.
- Inside each level, use ordinary Markdown: blank lines between paragraphs, `# ` headings, `- ` bullets, `1. ` numbered lists, `| tables |`, `**bold**`, `*italic*`, `` `code` ``, `[links](https://…)`, and fenced code blocks with a language (```` ```ts ````) so they're syntax highlighted. Indent every line of a block, fences included, to its level.
- Tabs inside a code block at the top level are the code's own; they don't make a level.
- Leave out levels a group doesn't need.

## Writing each level

**Top level.** Often one to eight groups. A project manager with a little technical background should follow every line, but don't water down what a developer has to know: name the decision, the risk, the thing that changes for users, the thing that will surprise someone later.

Leave out anything the reader already knows or that adds nothing:

- Don't restate the request, the context they gave you, or the title.
- Don't include boilerplate like "We'll add tests", "This can be shipped safely", "Let me know if you have questions" or "Overall this is a solid plan". If testing or safety is notable (a test that can't be written, a migration that can't be rolled back), say that specifically.
- Don't list process steps the reader doesn't need to decide anything about.
- Don't hedge every line. Say what is true, and flag the one or two things that are genuinely uncertain.

**Detail 1.** The specifics behind a group: names of fields, endpoints, files or components; the shape of the data; options considered and why one won; numbers. Technical language is fine. Keep each group focused on its parent: if it's drifting into a new topic, that topic probably belongs at the top level.

**Detail 2.** Go as technical as you need.

In the detail levels, write in plain sentences rather than shorthand. A reader who opens a group should understand it without having read its siblings.

## Examples

A low-risk PR review, titled **"Review: fix sign-in button label"**:

```
Approve.
Fixes the typo in the sign-in button label and nothing else.
	Nit: the same typo is in the password-reset email; worth a follow-up.
```

That's the whole report: three lines, because nothing more would change what the reader does.

A higher-stakes plan, titled **"Plan: Offline mode for the field app"**. Its indents are real tabs.

```
Inspectors can fill in and sign checklists with no signal; they sync once back online.
	Checklists, photos and signatures are saved on the phone first, then sent in the background. Storage is SQLite through `expo-sqlite`; photos stay as files and upload one at a time, resized to 2048px on the long edge.
	A banner shows how many items are waiting to sync, and the app warns before sign-out if any are.

Decision needed: delete unsynced data from the phone after 30 days.
	Keeping it forever risks filling the phone on long trips. Thirty days covers the longest site visit on record (19 days).
	The alternative is warning at 30 days and never deleting, which needs a support process for full phones.

Risk: two inspectors editing one checklist offline. We keep both versions and flag it for the office.
	Each answer carries its edit time. On sync, if the server copy changed since this device last synced, both versions are kept and the checklist is marked "Needs review".
		Device clocks can be wrong, so "since this device last synced" compares against the server's time of that sync, saved on the phone, never against the device clock.

	Office staff resolve it on the web dashboard by picking a version per answer.

	We ruled out last-write-wins, which silently loses answers, and per-field merging, which can't tell which of two photos of the same defect is right.

Not on Android 9 and below (about 6% of inspectors); they keep today's online-only app.
	Background sync relies on `WorkManager` features missing there.
```

The plan's top level is four lines to skim: what ships, a decision, a risk, a limitation the reader would otherwise find out about too late. Only the conflict group has detail 2, because its detail 1 was already full.

## Before you send it

Reread the finished draft and fix it:

1. Read only the top level. If it takes more than a few seconds to skim, shorten lines, split prose into one-point lines, and move explanations down to detail 1.
2. Compare its length to the task. If a simple task produced a long report, cut it down.
3. Delete padding: restated context, boilerplate, and empty or token detail ("No other concerns", "None").
4. Check each detail 2. If its detail 1 is short, fold it back up. If a detail 1 is crowded with code, formulas or edge cases, move those down to detail 2.

## Delivering it

The default is an HTML page. A caller (the user, another skill, or a tool that shows reports its own way) can ask for a different format; then skip the HTML and deliver it the way they asked.

**HTML (default).** Save the report as a `.md` file, then render it with the bundled script, which needs only Python 3:

```bash
python3 "<this skill's folder>/scripts/render_report.py" report.md --title "Plan: Offline mode" --open
```

- It writes `report.html` next to the Markdown (or `-o PATH`) and prints the path. `--open` opens it in the default browser. Without `--title`, a leading `# Heading` becomes the title.
- The page is self-contained (inline CSS and JS, no network) and follows the reader's light or dark setting. A small plus sign marks each group with detail and turns 45° into an x while it's open. Clicking a group opens its detail; Esc goes back. Printed, every level is laid out in place as an indented outline.
- Save it somewhere the user will find it: next to the work it's about, or a temp folder when it's throwaway. Tell the user the path in one line.

**Markdown.** When the user prefers plain text, or the HTML can't be opened where they are: save the `.md` file and tell them where it is, or paste it in your reply inside a code block so the tabs survive. Say that the indented lines are optional detail.
