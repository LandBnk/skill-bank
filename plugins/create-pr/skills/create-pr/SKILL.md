---
name: create-pr
description: Open a GitHub pull request with a TSVG video walkthrough and attach the PR to its Linear issue. Use when asked to create, open, or prepare a pull request for submission.
---

# Create a pull request

Open a draft by default. Use the requested base, head, and draft status, and follow the repository's PR template. For a draft of the text only, stop before pushing, uploading, or changing GitHub or Linear.

## Identify the changes and issue

- Confirm the destination repository, base, head repository and branch, and intended commits. Start with the current branch and configured base or default branch. Inspect the working tree before including any uncommitted work. Keep unrelated changes out.
- Look for an open PR with the exact head repository, head branch, and base. Reuse it when found. Preserve its title, draft status, and body outside the requested edits. After an ambiguous create result, look up the same head and base before trying again.
- Pin the head and base commits against the destination repository and inspect `git diff <base-sha>...<head-sha>`. Use that comparison for both the description and the TSVG. Run relevant checks and record the results.
- Resolve the Linear issue before opening the PR when possible. Prefer an issue URL or ID supplied by the user or already associated with the task. Otherwise, check the branch and commits being submitted for issue IDs. Verify each candidate against the change and get its canonical URL using the connected Linear lookup or the signed-in issue page. If none can be identified or candidates conflict, ask which issue to use while preparing the walkthrough. Attach multiple issues when the user or task context clearly identifies them. If the user asks to skip Linear, proceed without a link.

## Build the TSVG walkthrough

- Load the installed `tsvg:tsvg` skill by name and follow its `new → edit → check → make` workflow. A PR walkthrough defaults to `tsvg:codebase-explainer`. Load that skill for the default or use the user's requested style. Generate the package outside the tracked tree.
- Show the behavior change, the implementation behind it, and what was verified. Use file and line references from the submitted code, focused diffs, or actual UI screenshots where they help reviewers. Check the narration, frames, and bundled assets for sensitive or unrelated material before sharing.
- Inspect the preview contact sheets, resolve layout and timing issues, and confirm the `.tsvg.zip` includes `index.html`. Use configured narration if available. Follow TSVG's captions-only workflow if voice baking is unavailable, and disclose that choice.

## Open the PR and share the walkthrough

- Write a concise description with the change, checks run, and the Linear reference. Put `Relates to <canonical Linear issue URL>` on its own line for each issue by default. Use a closing reference such as `Fixes ENG-123` when requested. Preserve existing references when updating a PR. [Linear's GitHub linking keywords](https://linear.app/docs/github#magic-words)
- Push the intended commits and open the PR with explicit base and head. Prefer connected GitHub tools when they support the operation. If using `gh`, write the Markdown to a file and pass `--body-file`.
- Publish the `.tsvg.zip` to a configured destination accessible to PR reviewers, or attach it using GitHub's web UI. If the description editor rejects ZIP files, upload in the PR comment composer, copy the resulting Markdown link, and leave the comment unposted. Add the link under **Walkthrough** and tell reviewers to unzip the archive and open `index.html`. Keep the archive out of Git history. [GitHub attachment formats and limits](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files)
- Before publishing the walkthrough, check that the PR head and merge base still match the reviewed comparison. If either changed, inspect the new diff and refresh the walkthrough where needed. Read back the PR to confirm the base, head, draft status, and saved walkthrough link. If packaging or upload is blocked, keep any local artifact and report exactly what is pending. Continue with the PR and Linear steps that can succeed independently.

## Verify the PR attachment in Linear

1. After saving the PR, read the resolved issue with `attachments` included or inspect Resources on the signed-in issue page. Match the canonical GitHub repository and PR number. If the GitHub integration is still syncing, give it a short retry and check again before adding a fallback link.
2. If the PR still does not appear, add its canonical URL as a resource link using the connected Linear issue update with only `id` and `links` (for example, `links: [{ title: "GitHub PR #42", url: "https://github.com/OWNER/REPO/pull/42" }]`). If that action is unavailable, use Linear's Add link control or an already configured Linear API connection with `attachmentCreate`. Reuse an existing link for the same PR. [Linear issue attachments](https://linear.app/developers/attachments)
3. Read the issue again and confirm the PR URL appears in its attachments or Resources. In the final response, include the PR URL, walkthrough link or local path, and the Linear issue URL. Say whether the attachment was verified as a native GitHub link or as a Resources link. If it could not be verified, state the blocker and preserve the verified PR and walkthrough results.

## Capture knowledge with Scribe

Once the PR is open or an existing open PR is confirmed, invoke the Skill Bank Scribe skill (`$scribe`) if Linear is in scope. Pass the PR URL, the resolved Linear issue if available, the decisions and rationale behind the change, the verification results, and any open questions. Scribe checks for existing knowledge and asks for approval of the exact edit before changing an existing Linear record. Report any pending approval or unavailable skill in the final response.
