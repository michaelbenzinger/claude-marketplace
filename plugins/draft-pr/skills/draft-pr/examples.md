# Examples

All examples are for Pantry, a made-up recipe-sharing app. They run from the smallest change to the largest, then one bad description.

## 1. Tiny fix

Three lines changed.

````markdown
fix(Search): keep the query when clearing filters

## Summary
Clearing filters on the search page no longer wipes what the person typed.

## Details
The Clear button reset the whole form instead of only the filters.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works: two sentences for a three-line change. Nothing in the diff would surprise a reviewer, so nothing else is said.

## 2. A bug with history

A small fix whose cause is an earlier PR, with one edge case worth stating.

````markdown
fix(Collections): don't make private recipes public when merging

## Summary
Merging two collections no longer makes the private recipes in one of them visible to followers of the other.

## Details
Since #412, merging keeps every recipe from both collections, but each recipe kept the visibility of the collection it landed in, not the one it came from. Merging a private "Drafts" collection into a public one published the drafts. Now each recipe keeps its own visibility, and a merge into a private collection changes nothing.

## Issue
[PAN-208](https://example.com/issues/PAN-208)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works:
- The Summary alone tells a product manager what was wrong for users.
- Details names the PR that led to it, so the reviewer can check that the fix doesn't undo what #412 was for.
- "a merge into a private collection changes nothing" answers the first question a reviewer would ask.

## 3. Several crash sites, one cause

````markdown
fix(Recipes): show a placeholder for recipes without a photo

## Summary
The recipe card, print view and share sheet no longer crash on recipes imported without a photo; they show the placeholder image instead.

## Details
The importer added in #388 accepts recipes with no photo, but these three places assumed every recipe has one (errors PANTRY-3F1, -3F4, -3G0). Each now falls back to the placeholder the editor already uses.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works: one Summary sentence covers all three places by what the user sees. Details gives the shared cause once instead of repeating it per file, and the error IDs let the reviewer confirm the fix matches the reports. Tests aren't mentioned, because nothing about them is unusual.

## 4. A schedule change with one callout

````markdown
chore(Digest): send the weekly digest on Sunday evening

> [!NOTE]
> The first Sunday digest goes out six days after the last Monday one, so subscribers get one digest a day early, once.

## Summary
**The weekly digest moves from Monday morning to Sunday evening.** Most people plan the week's meals on Sunday, and Monday's digest arrived after they'd already shopped.

## Details
The digest job's schedule changes from Monday 7am to Sunday 5pm. It still runs in each subscriber's own time zone, so nobody gets it in the middle of the night.

The "new this week" window moves with it and now ends Sunday afternoon, so recipes posted Sunday evening show up in the following week's digest instead of being skipped.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works: the callout holds the one side effect nobody would spot in a one-line schedule change. Details answers the two questions a reviewer would ask (time zones, and whether any recipes fall through the gap) before anyone has to comment.

## 5. A feature, stacked on another PR

````markdown
feat(MealPlan): suggest a swap when a recipe conflicts with a guest's allergy

> [!IMPORTANT]
> Stacked on #530 (the allergy lookup endpoint); merge that first.

## Summary
**When a host adds a recipe to a meal plan and a guest is allergic to one of its ingredients, Pantry now offers a similar recipe without it.** Hosts used to find out at the table, or not at all.

## Details
Right after a recipe is added, we ask #530's endpoint which guests are allergic to its ingredients, and offer the closest match from the host's saved recipes:

> **Swap for Lemon Herb Chicken?**
> Sam is allergic to peanuts, which are in Satay Chicken.
> [Keep Satay Chicken] [Swap]

Only recipes with tagged ingredients are checked. Untagged ones, about a fifth of saved recipes, never prompt; tagging them is a separate project. There's no feature flag: the prompt only appears when a guest has an allergy on file, which few hosts have set up yet.

Analytics records when the prompt is shown, accepted and dismissed.

### Before
Adding a recipe never mentioned allergies.

### After
(Screenshot of the swap prompt)

## Issue
[PAN-251](https://example.com/issues/PAN-251)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works:
- The callout carries the merge order, the one thing that breaks if missed.
- The quoted prompt shows the reviewer exactly what users will see, which is hard to picture from the component code.
- Details states the two judgment calls a reviewer would question: untagged recipes are left out, and there's no flag, each with its reason.
- It skips the list of components, hooks and helpers. A reviewer who wants those reads the diff.

## Bad: the same change as example 2

````markdown
fix(Collections): fix merge visibility bug

## Summary
This PR fixes a bug in `CollectionMerger` where the `visibility` attribute was being incorrectly assigned during the `merge!` method, which was causing issues for some users in certain situations.

## Details
- Updated `app/services/collection_merger.rb` to use `recipe.visibility` instead of `target.visibility`
- Updated `spec/services/collection_merger_spec.rb`
- Added tests for the new behavior
- Refactored `merge!` for readability
- No breaking changes

Note: should be fine to deploy anytime.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

What it costs the reviewer:
- The Summary describes code, not people. A product manager can't tell that private drafts were being published, which is the whole reason the PR matters.
- "Some users in certain situations" hides who was affected; the reviewer can't judge severity.
- The file list repeats what the diff shows, and "added tests" and "no breaking changes" are true of most PRs.
- "Refactored `merge!` for readability" is buried as a bullet, but it's the line that most changes how closely the reviewer must read. It deserves a sentence on what moved and why, or its own PR.
- It never says this came from #412, so the reviewer can't check the fix keeps what #412 was for.
