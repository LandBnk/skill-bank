---
name: create-pr
description: Use GitHub CLI to open a pull request, embed an MP4 walkthrough created with TSVG, and attach the PR to its Linear issue. Use when asked to create, open, or prepare a pull request for submission.
---

# Create a pull request

Open a draft by default. Use the requested base, head, and draft status, and follow the repository's PR template. For a draft of the text only, stop before pushing, uploading, or changing GitHub or Linear.

Use an authenticated GitHub CLI v2.99.0 or newer with push access. Check that `gh pr edit --help` lists `--attach`. If the CLI is too old, use an available compatible binary or report the upgrade needed.

## Identify the changes and issue

- Confirm the destination repository, base, head repository and branch, and intended commits. Start with the current branch and configured base or default branch. Inspect the working tree before including any uncommitted work. Keep unrelated changes out.
- Use `gh pr list` or `gh api` to look for an open PR with the exact head repository, head branch, and base. Reuse it when found. Preserve its title, draft status, and body outside the requested edits. After an ambiguous create result, look up the same head and base before trying again.
- Pin the head and base commits against the destination repository and inspect `git diff <base-sha>...<head-sha>`. Use that comparison for both the description and the TSVG. Run relevant checks and record the results.
- Resolve the Linear issue before opening the PR when possible. Prefer an issue URL or ID supplied by the user or already associated with the task. Otherwise, check the branch and commits being submitted for issue IDs. Verify each candidate against the change and get its canonical URL using the connected Linear lookup or a configured Linear API connection. If none can be identified or candidates conflict, ask which issue to use while preparing the walkthrough. Attach multiple issues when the user or task context clearly identifies them. If the user asks to skip Linear, proceed without a link.

## Build the TSVG walkthrough

- Load the installed `tsvg:tsvg` skill by name and author the walkthrough outside the tracked tree. A PR walkthrough defaults to `tsvg:codebase-explainer`. Load that skill for the default or use the user's requested style.
- Show the behavior change, the implementation behind it, and what was verified. Use file and line references from the submitted code, focused diffs, or actual UI screenshots where they help reviewers. Check the narration, frames, and bundled assets for sensitive or unrelated material before sharing.
- Include spoken narration by default, including on the first PR. Run `tsvg bake <source.tsvg>` when the selected voice engine is available and verify that it produced speech clips. A voice name in the document only selects the engine and voice for baking.
- If baking is unavailable or fails, use an installed local text-to-speech engine. On macOS, use `say` with an installed voice matching the narration language. Get the cue text and timings with `tsvg captions`, synthesize each line, and mix the clips into the exported MP4 with FFmpeg. Start each clip at its cue time and fit it within the cue to keep speech and captions aligned. If no voice works, report the blocker and proceed with the PR and Linear link. Publish a captions-only walkthrough when the user requests or accepts one.
- Run `tsvg check`, inspect the `tsvg preview` contact sheets, and export with `tsvg export <source.tsvg> -o <walkthrough.mp4> --layout landscape --width 1280 --captions`. Before uploading, use `ffprobe` to confirm the H.264 video and audio stream, and sample the audio during the narration cues with FFmpeg or listen to it. An audio stream alone can contain silence. Keep the MP4 within GitHub's upload limit. [GitHub attachment limits](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files)

## Open the PR and share the walkthrough

- Write a concise description with the change, checks run, and the Linear reference. Put `Relates to <canonical Linear issue URL>` on its own line for each issue by default. Use a closing reference such as `Fixes ENG-123` when requested. Preserve existing references when updating a PR. [Linear's GitHub linking keywords](https://linear.app/docs/github#magic-words)
- Push the intended commits and use `gh pr create` with explicit `--repo`, `--base`, `--head`, and `--body-file`. Add `--draft` by default. For an existing PR, read and edit its current body with `gh pr view` and `gh pr edit`.
- Put `![](./walkthrough.mp4)` on its own line in a **Walkthrough** section, with a blank line on each side. Place the body file beside the MP4. Pass the body file and `--attach /absolute/path/to/walkthrough.mp4` to `gh pr create` or `gh pr edit`. The CLI replaces the local reference with an inline player URL. Keep the video out of Git history. [Attach a video with GitHub CLI](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli#embedding-a-video)
- Before uploading, check that the PR head and merge base still match the reviewed comparison. If either changed, inspect the new diff and refresh the walkthrough where needed. Use `gh pr view --json url,baseRefName,headRefName,headRefOid,isDraft,body` to confirm the saved PR and inline video URL. Read the PR back before retrying a failed upload. If export or upload remains blocked, keep the local video if available, report the blocker, and continue with the PR and Linear steps that can succeed independently.

## Verify the PR attachment in Linear

1. After saving the PR, read the resolved issue with `attachments` included. Match the canonical GitHub repository and PR number. If the GitHub integration is still syncing, give it a short retry and check again before adding a fallback link.
2. If the PR still does not appear, add its canonical URL as a resource link using the connected Linear issue update with only `id` and `links` (for example, `links: [{ title: "GitHub PR #42", url: "https://github.com/OWNER/REPO/pull/42" }]`). If that action is unavailable, use an already configured Linear API connection with `attachmentCreate`. Reuse an existing link for the same PR. [Linear issue attachments](https://linear.app/developers/attachments)
3. Read the issue again and confirm the PR URL appears in its attachments or Resources. In the final response, include the PR URL, the inline video or local path, and the Linear issue URL. Say whether the attachment was verified as a native GitHub link or as a Resources link. If it could not be verified, state the blocker and preserve the verified PR and walkthrough results.

## Capture knowledge with Scribe

Once the PR is open or an existing open PR is confirmed, invoke the Skill Bank Scribe skill (`$scribe`) if Linear is in scope. Pass the PR URL, the resolved Linear issue if available, the decisions and rationale behind the change, the verification results, and any open questions.

- Skip a Linear update when the linked PR or the issue already captures the same information.
- Propose a comment for meaningful PR-specific context, such as what was verified, a rollout caveat, or work that remains open. Reference the relevant PR.
- Propose a targeted edit to the issue description for lasting changes to agreed behavior, scope, acceptance criteria, or durable findings. Consolidate those changes across PRs in the description.

Scribe shows the exact proposed comment or description edit and asks for approval before writing. Report any pending approval or unavailable skill in the final response.
