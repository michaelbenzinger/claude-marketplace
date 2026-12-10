# Claude skills

A collection of Claude skills that help get work done.

## Plugins

- `text-me`: replies like a text message, in one to three plain sentences.
- `pr-walkthrough`: works through a PR's review comments one at a time, waiting on your approval for each change. Needs the GitHub CLI.
- `progressive-report`: writes reports in layers you dig into, rendered as an HTML page. Needs `python3` for the default HTML format.
- `draft-pr`: opens a draft PR with a description written for the developer reviewing it: what users see change, then the technical cause and fix. Needs the GitHub CLI.

## Install

```
/plugin marketplace add michaelbenzinger/claude-marketplace
/plugin install <plugin>@michaelbenzinger
/plugin marketplace update michaelbenzinger
```

## Use

Ask for what you want in plain words, like "walk me through the comments on PR 123", and Claude picks the matching skill. To call one directly, use its namespaced slash command, `/<plugin>:<skill>`:

```
/pr-walkthrough:pr-walkthrough 123
```
