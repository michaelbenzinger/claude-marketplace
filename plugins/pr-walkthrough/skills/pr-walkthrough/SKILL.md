---
name: pr-walkthrough
description: Walk through a PR's unresolved review comments one at a time with the user, making each change with a subagent and committing, pushing, replying and resolving only after the user approves. Use when the user types /pr-walkthrough <PR number>, or asks to walk through a PR's comments.
---

**Write every message like a text:** one to three short, casual sentences with only what the user needs to decide or know next. Leave out lists, tables, code and rationale unless they ask. When relaying a reviewer's comment, quote it verbatim first, then add your short take. If there's a real alternative to your recommendation, give it in a sentence or two in its own paragraph. End with the one question that's waiting on the user, if there is one.

**Setup:** `gh pr checkout <PR>`, pull, then fetch the unresolved review threads over GraphQL, sorted oldest first by their first comment. Tell the user how many there are.

**For each thread, in order:**
1. Read the comment out, give your recommendation, and ask if they have anything to add. If later threads touch the same code, offer to handle them together.
2. If a reply on the thread says it's already handled, check the change it points to and ask whether to resolve. If the comment's premise depends on data, check the data first if you have access to it (for example Redshift, Datadog or other repos); it may only need a reply.
3. Make the change with a subagent, so this conversation keeps its context. Do tiny edits yourself only if the user agrees. Tell the subagent:
   - work in this checkout and branch; don't commit, stash, switch branches or push
   - run the relevant tests and lint, and compare any failures or offenses against HEAD
   - revert format-hook noise, add no what-comments, and report the diff and results
   For follow-ups, `SendMessage` the same subagent.
4. Check the subagent's claims (`git status`, `git diff`) before reporting. Raise any decisions it surfaced.
5. Wait for the user's approval. Then commit (following the user's CLAUDE.md for the message), push, reply on the thread with `[🤖 Claude]: Addressed in <full sha>` plus a sentence on anything that differs from the ask, and resolve the thread.

**Conflicts with the base branch:** rebase rather than merge, then remap the SHAs in your own replies by commit subject and edit them. Ask before force-pushing, and use `--force-with-lease`; if it's blocked, ask the user to run it. Leave other people's comments alone.

Keep going until no unresolved threads remain.
