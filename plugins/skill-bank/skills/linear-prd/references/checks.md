# Release maintenance and quality checks

## Evidence

Use local lifecycle terms. For Landsmith keep ⚪ Pending, 🟡 Being built and 🟢 Built consistent across icon, page title, home and Versions. List active work first, then pending, then completed newest first. Check the current build marker independently from the latest published version.

| Evidence | What it supports |
| --- | --- |
| Approved plan or backlog | Pending |
| Verified work underway | Being built |
| Required scope integrated and acceptance checks passed | Built |
| Published release and matching tag or artifact | Published for that version |
| Verified deployment for an environment | Deployed there |

For a refresh, compare the previous release with the new tag and match included PRs to Linear issues, including bug fixes. Keep later merges in an unreleased list. Check reversions, cherry-picks and missing evidence. Distinguish deployments without version bumps. Preserve uncertainty when dates or tags disagree. Never infer a release from issue status alone.

## Read-back checklist

1. Verify workspace, parent path, access, unique version, live URLs, links in both directions and a single canonical page. Check diagram syntax, branch labels and agreement with the text.
2. Confirm every decision has coverage. Compare issue IDs, counts, parents, owners, states, priorities, labels and dependency direction with the plan. Check that every path to integration can start and no cycle exists.
3. Confirm the index, status icon, roadmap, spec and issue scope agree. Check current build and latest release against evidence. Preserve unrelated edits. Keep historical records intact.
4. On partial failure, list confirmed objects, repair only missing pieces and repeat verification. Do not recreate successful records.

## Practice cases

- “Continue with C.” Find the latest open choice. If there are two plausible conversations ask which one. Never guess.
- “Create this release” twice should yield the same parent and page. A matching title with different scope warrants investigation.
- “Can these releases run in parallel?” Identify shared contracts, ordering and verification gates. Answer without moving issues.
- “Update release notes.” Include a fix present in the release range. Keep a later merged fix out of the published list.
