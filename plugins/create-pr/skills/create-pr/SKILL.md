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
- Resolve the Linear issue before opening the PR when possible. Prefer an issue URL or ID supplied by the user or already associated with the task. Otherwise, check the branch and commits being submitted for issue IDs. Verify each candidate against the change and get its canonical URL using the connected Linear lookup or a configured Linear API connection. If none can be identified or candidates conflict, ask which issue to use. Attach multiple issues when the user or task context clearly identifies them. If the user asks to skip Linear, proceed without a link.

## Open the PR

- Write a concise description with the change, checks run, and the Linear reference. Put `Relates to <canonical Linear issue URL>` on its own line for each issue by default. Use a closing reference such as `Fixes ENG-123` when requested. Preserve existing references when updating a PR. [Linear's GitHub linking keywords](https://linear.app/docs/github#magic-words)
- Push the intended commits and use `gh pr create` with explicit `--repo`, `--base`, `--head`, and `--body-file`. Add `--draft` by default. For an existing PR, read and edit its current body with `gh pr view` and `gh pr edit`.

## Verify the PR attachment in Linear

1. After saving the PR, read the resolved issue with `attachments` included. Match the canonical GitHub repository and PR number. If the GitHub integration is still syncing, give it a short retry and check again before adding a fallback link.
2. If the PR still does not appear, add its canonical URL as a resource link using the connected Linear issue update with only `id` and `links` (for example, `links: [{ title: "GitHub PR #42", url: "https://github.com/OWNER/REPO/pull/42" }]`). If that action is unavailable, use an already configured Linear API connection with `attachmentCreate`. Reuse an existing link for the same PR. [Linear issue attachments](https://linear.app/developers/attachments)
3. Read the issue again and confirm the PR URL appears in its attachments or Resources. In the final response, include the PR URL and any available Linear links. Say whether the Linear attachment was verified as a native GitHub link or as a Resources link. If it could not be verified, state the blocker.

## Capture knowledge with Scribe

Once the PR is open or an existing open PR is confirmed, invoke the Skill Bank Scribe skill (`$scribe`) if Linear is in scope. Pass the PR URL, the resolved Linear issue if available, the decisions and rationale behind the change, the verification results, and any open questions.

- Skip a Linear update when the linked PR or the issue already captures the same information.
- Propose a comment for meaningful PR-specific context, such as what was verified, a rollout caveat, or work that remains open. Reference the relevant PR.
- Propose a targeted edit to the issue description for lasting changes to agreed behavior, scope, acceptance criteria, or durable findings. Consolidate those changes across PRs in the description.

Scribe shows the exact proposed comment or description edit and asks for approval before writing. Report any pending approval or unavailable skill in the final response.
