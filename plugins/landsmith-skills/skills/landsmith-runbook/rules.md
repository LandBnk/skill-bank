# Rules for creating and maintaining a runbook

Use one canonical runbook per Linear parent. Optimize time to a verified outcome, including review and rework. Keep the policy on the parent or in its existing linked runbook. Keep prerequisites in Linear.

## 1. Resolve before writing

1. Resolve the supplied parent by stable Linear ID, following moves and renames. If none was supplied, search the intended team and repository for the same outcome, release and linked design. Check completed work as well as open work.
2. Inspect the parent description, linked documents and child issues. Follow an existing canonical link. If multiple plans conflict or access prevents verification, report the ambiguity and keep the proposal read-only until resolved.
3. Match each planned output to an existing child by ID, then by deliverable, ownership and acceptance tests. Similar titles alone are insufficient. Preserve completed work, active branches, PRs, assignments, stricter gates and manual notes.
4. Choose the smallest authorized change using the table below. Immediately before writing, reread the target. If another writer changed it, recompute the difference. After a timeout, look up the result before retrying.

| Observed state | Action |
| --- | --- |
| Same policy, scope and dependencies | Return the existing link and current readiness. No edits or repeated comments. |
| Same outcome, changed requirement | Patch only affected sections, children and links. Identify affected downstream checks. |
| Parent exists without a runbook | Add one policy section in place. Reuse its children. |
| Existing linked runbook | Update that source and retain the link. Avoid a second copy on the parent. |
| Independent new outcome, no matching parent | When authorized, create one parent and use the closest [standard pattern](notations.md). |

## 2. Shorten the critical path

- Work backwards from acceptance evidence. Identify the smallest output each consumer needs. Add a blocking edge only when a task cannot start safely without that output. Preserve required external gates.
- Give shared contracts, migrations and generated files one owner. Extract a small contract first when it unlocks independent consumers. Keep implementation, its local tests and closely coupled edits together. Split when a separate result can be verified and reviewed independently.
- Map shared writes before parallelizing. Two tasks reading the same interface can run together. Two tasks rewriting that interface need separate ownership or an ordering edge.
- Estimate relative effort from available evidence. At equal priority, prefer ready work on the longest remaining dependency path, then work unlocking more consumers. Use stable issue ID only to break a tie. Respect existing queue fairness and priority. Never invent durations or change priority silently.
- Fill free eligible slots as soon as prerequisites qualify. Avoid waiting for unrelated tasks in the same planning group. Preserve worker affinity, admission checks and exact-revision verification as defined in [SKILL.md](SKILL.md).
- Reuse passing evidence only for unchanged inputs and matching revisions. On changes, recheck affected descendants and any shared integration checks. Retain required full-suite checks.

## 3. Validate and hand off

Check every edge direction, detect cycles, verify every required input has a producer, and identify unavailable workers or external blockers. Report the affected chain and keep unaffected work eligible. Reread any edits. A second identical request must produce zero new parents, documents, child issues, edges or comments.

Return the canonical link, changes made or proposed, ready work by available capacity, blocked work with reasons and the next verification gate. Distinguish a planning recommendation from an observed worker start.
