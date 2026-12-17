---
name: create-pr
description: Use GitHub CLI to open a pull request and link the associated Linear issue. Use when asked to create, open, or prepare a pull request for submission.
---

# Create a pull request

Open a draft by default. Use the requested base, head, and draft status, and follow the repository's PR template. For a draft of the text only, stop before pushing, uploading, or changing GitHub or Linear.

Use an authenticated GitHub CLI with access to the repository.

## Identify the changes and issue

- Confirm the destination repository, base, head repository and branch, and intended commits. Start with the current branch and configured base or default branch. Inspect the working tree before including any uncommitted work. Keep unrelated changes out.
- Use `gh pr list` or `gh api` to look for an open PR with the exact head repository, head branch, and base. Reuse it when found. Preserve its title, draft status, and body outside the requested edits. After an ambiguous create result, look up the same head and base before trying again.
- Pin the head and base commits against the destination repository and inspect `git diff <base-sha>...<head-sha>`. Use that comparison for the PR description. Run relevant checks and record the results.
- Resolve the Linear issue from an issue URL or ID supplied by the user or already associated with the task, branch, submitted commits, or existing PR. Limit Linear lookups to those specific URLs or IDs. Verify each candidate against the change and get its canonical URL. Attach multiple issues when the user or task context clearly identifies them. If candidates conflict, ask which issue to use.
- As soon as those sources yield no usable ticket for a new PR, ask “Open the PR without a Linear ticket number?” Invite the user to provide a ticket number or URL if they want it linked. Wait for their answer before opening the PR. If the user already asked to skip Linear or confirms proceeding without a ticket, omit the Linear reference and skip Linear attachment verification and post-PR Linear updates.

## Open the PR

- Write a concise description with the change, checks run, and the Linear reference. Put `Relates to <canonical Linear issue URL>` on its own line for each issue by default. Use a closing reference such as `Fixes ENG-123` when requested. Preserve existing references when updating a PR. [Linear's GitHub linking keywords](https://linear.app/docs/github#magic-words)
- Push the intended commits and use `gh pr create` with explicit `--repo`, `--base`, `--head`, and `--body-file`. Add `--draft` by default. For an existing PR, read and edit its current body with `gh pr view` and `gh pr edit`.

## Verify the PR attachment in Linear

1. After saving the PR, read the resolved issue with `attachments` included. Match the canonical GitHub repository and PR number. If the GitHub integration is still syncing, give it a short retry and check again before adding a fallback link.
2. If the PR still does not appear, add its canonical URL as a resource link using the connected Linear issue update with only `id` and `links` (for example, `links: [{ title: "GitHub PR #42", url: "https://github.com/OWNER/REPO/pull/42" }]`). If that action is unavailable, use an already configured Linear API connection with `attachmentCreate`. Reuse an existing link for the same PR. [Linear issue attachments](https://linear.app/developers/attachments)
3. Read the issue again and confirm the PR URL appears in its attachments or Resources. In the final response, include the PR URL and any available Linear links. Say whether the Linear attachment was verified as a native GitHub link or as a Resources link. If it could not be verified, state the blocker.

## Update the Linear ticket after publishing

For every newly opened or reused PR with Linear in scope, complete both writes below for each resolved ticket. The Create PR request authorizes this handoff. Use Scribe when available, or the connected Linear tools directly. Honor text-only requests and explicit instructions to skip Linear.

1. Read the latest ticket description. Use the actual PR diff to add or refresh a concise implementation note for this PR, preserving the objective, acceptance criteria, and outstanding work. Describe only the portion implemented for this ticket. Read back the saved description, or verify that the current note already covers the change.
2. Then post a brief, plain-language comment on that ticket. State what the linked PR implements and summarize the main changes in one or two sentences. For partial work, name the completed portion. Use the canonical PR link and omit code, commands, and diff excerpts. Describe merge or release status only if verified.

Check the ticket's comments for this PR before posting. Reuse an equivalent implementation comment and refresh your earlier one if its summary is stale. After an ambiguous write, read back before retrying. Verify the comment and report the PR and ticket links, identifying any write that is still pending.
