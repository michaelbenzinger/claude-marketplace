# Examples

All examples are for Pantry, a made-up recipe-sharing app. They run from the smallest change to the largest, then two bad descriptions: one too vague to review, one that only lists files.

## 1. Tiny fix

Three lines changed.

````markdown
fix(Search): keep the query when clearing filters

## Summary
Clearing filters on the search page no longer wipes what the person typed.

## Details
The Clear button called `form.reset()`, which also cleared the `q` field. It now resets only the filter fields and leaves `q` alone.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works: one sentence on what users see, one on the code. A reviewer knows exactly which call to look for in the diff, and nothing else is said because nothing else would surprise them.

## 2. A crash with a precise cause

````markdown
fix(MealPlan): stop the week view crashing after a recipe is deleted

## Summary
Deleting a recipe no longer breaks the meal plan for anyone who had it planned. The deleted day now shows "Recipe removed" with a button to pick another.

## Details
Deleting a recipe leaves its meal plan entries behind, and their `recipe` association is then `nil`. The week view rendered `entry.recipe.title` for every entry, so one orphaned entry raised `NoMethodError` and took down the whole page.

Entries now render a "Recipe removed" state when `entry.recipe` is `nil`. I kept the orphaned entries instead of deleting them with the recipe (`dependent: :destroy`), because the planned date and servings are still useful when the person picks a replacement.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works:
- The Summary tells anyone what users saw and what they'll see now.
- Details names the exact value (`entry.recipe` is `nil`) and the exact call that fails (`entry.recipe.title`), so a reviewer can verify the fix covers every place that call is made.
- It answers the obvious alternative, deleting the entries with the recipe, before a reviewer asks.

## 3. A bug with history

A small fix whose cause is an earlier PR.

````markdown
fix(Collections): don't make private recipes public when merging

## Summary
Merging two collections no longer makes the private recipes in one of them visible to followers of the other.

## Details
#412 changed `Collection#merge!` to move every recipe into the target collection, and set each moved recipe's `visibility` to `target.visibility`. Merging a private "Drafts" collection into a public one published the drafts.

Moved recipes now keep their own `visibility`. A merge into a private collection still changes nothing, because private collections hide every recipe regardless of its own setting.

## Issue
[PAN-208](https://example.com/issues/PAN-208)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works:
- Details names the PR, method and assignment that caused it, so the reviewer can check the fix doesn't undo what #412 was for.
- The last sentence answers the first question a reviewer would ask: does the opposite merge leak anything?

## 4. A schedule change with one callout

````markdown
chore(Digest): send the weekly digest on Sunday evening

> [!NOTE]
> The first Sunday digest goes out six days after the last Monday one, so subscribers get one digest a day early, once.

## Summary
**The weekly digest moves from Monday morning to Sunday evening.** Most people plan the week's meals on Sunday, and Monday's digest arrived after they'd already shopped.

## Details
The `WeeklyDigestJob` cron entry changes from Monday 07:00 to Sunday 17:00. It still enqueues one job per time zone and runs at that local time, so nobody gets it in the middle of the night.

The "new this week" query used a fixed Monday-to-Monday window. It now ends at the run time, so recipes posted Sunday evening land in the following week's digest instead of falling between two windows.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

Why it works: the callout holds the one side effect nobody would spot in a one-line cron change. Details names the job and the query window, the two things a reviewer needs to check that no recipe is skipped or sent twice.

## 5. A feature, stacked on another PR

````markdown
feat(MealPlan): suggest a swap when a recipe conflicts with a guest's allergy

> [!IMPORTANT]
> Stacked on #530 (the allergy lookup endpoint); merge that first.

## Summary
**When a host adds a recipe to a meal plan and a guest is allergic to one of its ingredients, Pantry now offers a similar recipe without it.** Hosts used to find out at the table, or not at all.

> **Swap for Lemon Herb Chicken?**
> Sam is allergic to peanuts, which are in Satay Chicken.
> [Keep Satay Chicken] [Swap]

## Details
After an entry is saved, the client calls #530's `GET /allergies/conflicts` with the recipe's ingredient tags and the plan's guest IDs. If any guest conflicts, `findSwap` picks the host's saved recipe with the most tags in common that has none of the conflicting allergens, and the prompt offers it.

- Only tagged ingredients are checked. Untagged recipes, about a fifth of saved ones, never prompt; tagging them is a separate project.
- There's no feature flag: the prompt needs a guest with an allergy on file, which few hosts have set up yet.
- The check runs after save, not before, so a slow or failed lookup never blocks adding a recipe.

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
- The Summary shows exactly what users will see; Details explains how the swap is chosen, by name (`findSwap`) and by rule.
- The bullets are the three judgment calls a reviewer would question, each with its reason.
- It skips the list of components and hooks. The diff shows those.

## Bad: too vague to review (the same change as example 2)

````markdown
fix(MealPlan): fix meal plan error

## Summary
Fixes an issue where some users saw an error on the meal plan page.

## Details
Deleted recipes could cause problems in the meal plan. This PR handles that case so the page loads correctly and shows a helpful message instead.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

What it costs the reviewer:
- "Some users" and "an error" hide who was affected and how badly: the whole page crashed for anyone with the recipe planned.
- "Could cause problems" doesn't say what was `nil` or which call failed, so the reviewer can't check whether the fix covers every place `entry.recipe` is read.
- It never mentions keeping the orphaned entries, the one decision a reviewer would want to weigh in on.

## Bad: a file list (the same change as example 3)

````markdown
fix(Collections): fix merge visibility bug

## Summary
This PR fixes a bug in `CollectionMerger` where the `visibility` attribute was being incorrectly assigned during the `merge!` method, which was causing issues for some users in certain situations.

## Details
- Updated `app/models/collection.rb` to use `recipe.visibility` instead of `target.visibility`
- Updated `spec/models/collection_spec.rb`
- Added tests for the new behavior
- Refactored `merge!` for readability
- No breaking changes

🤖 Generated with [Claude Code](https://claude.com/claude-code)
````

What it costs the reviewer:
- The Summary describes code, not people. Nobody can tell that private drafts were being published, which is the whole reason the PR matters.
- The file list repeats the diff, and "added tests" and "no breaking changes" are true of most PRs.
- "Refactored `merge!` for readability" is buried as a bullet, but it's what most changes how closely the reviewer must read. It deserves a sentence on what moved and why, or its own PR.
- It never says this came from #412, so the reviewer can't check the fix keeps what #412 was for.
