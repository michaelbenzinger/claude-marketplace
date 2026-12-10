---
name: draft-pr
description: Create a draft pull request for the current branch, with a description written for the human reviewer: what changes, and what they might miss in the diff. Use when the user asks to open, create or draft a PR.
argument-hint: [base-branch] [issue-id-or-url]
---

Create a draft PR. `$ARGUMENTS` may hold a base branch (default `main`) and an issue ID or URL.

## Steps

1. Read `git diff <base>...HEAD` and `git log <base>...HEAD`. Also read whatever explains why the change exists: the issue, if one was given and a tool can fetch it; PRs, issues and error IDs named in commits; earlier PRs that touched the same code, when the cause traces back to one.
2. Write the title and body as below, then reread them (see Reread). Use a title the user gave as is.
3. Show the user the title and body and wait for their approval, revising as they ask. Skip this only when the user said they don't need to approve the description.
4. Push the branch if needed.
5. Run `gh pr create --draft`, passing the body through a HEREDOC.

## The description

The reader is a reviewer who will scrutinize the description and then the diff, where some things are easy to miss. Tell them what changes, then point out what the diff alone won't make obvious.

- **Title**: conventional commit, `type(Scope): 4-7 words`. Types: fix, feat, chore, refactor, test, docs, ci.
- **`## Summary`**: what changes for users and why, in 1-3 sentences a product manager could read alone. Lead with behavior, not mechanism. On a big PR, bold the first sentence.
- **`## Details`**: the cause (and its history, when an earlier change led to it), then the approach in plain words, then anything from the list below that passes the test. Name a file, function or field only when it is the point.
- **Callout**: put a `> [!IMPORTANT]` or `> [!NOTE]` above Summary only for the one thing a reviewer must not miss, like merge order or a do-not-merge. Rarely more than one.
- **Before / After**: only for visible changes. Leave placeholders for screenshots the user will add.
- **Issue**: if one was given, end with `## Issue` holding only its link (or the tracker's own heading, like `## Linear`).
- Use these headings even when the repo's pull request template uses others. End with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`.

**Look for what would surprise a reviewer.** Scan the diff for: behavior changes beyond the stated goal; flag-on vs flag-off behavior; merge or deploy order, stacked PRs, things that only work after merge; migrations, backfills, irreversible data changes; permission or API changes; the main tradeoff or rejected alternative; anything deliberately left out. This is a list to check, not sections to fill: most PRs hit none or one. **Include an item only if the reviewer would ask about it in a comment, or be burned by not knowing it.** Leave out what's implied or true of every PR ("added tests", "no breaking changes"); mention testing only when it's notable, like a path that couldn't be tested. A short description that leaves things out beats a complete one nobody reads.

**Size follows the change.** A one-line fix gets two sentences. A risky change can run longer, but every sentence still earns its place. For rare nitty-gritty on a large PR (a long list of edge cases), use a collapsed `<details>` block at the end of Details.

Write in plain, short sentences in the user's voice. No run-ons cramming in extra facts, no hedging, no restating the title.

See [examples.md](examples.md) for good descriptions at several sizes and one bad one. Read it before writing.

## Reread

1. Read only the Summary. Would a product manager know what's different?
2. Is anything missing that would surprise the reviewer? Is anything there they wouldn't miss? Cut it.
3. Is the length proportional to the change?
