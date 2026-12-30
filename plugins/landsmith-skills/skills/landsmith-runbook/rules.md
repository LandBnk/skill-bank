# Rules for creating and maintaining a runbook

Use one canonical runbook per Linear parent. Optimize time to a verified outcome, including review and rework. Keep the policy block in the parent's description, the only place the Hub reads it. Longer notes may stay in an existing linked runbook. Keep prerequisites in Linear.

## 1. Resolve before writing

1. Resolve the supplied parent by stable Linear ID, following moves and renames. If none was supplied, search the intended team and repository for the same outcome, release and linked design. Check completed work as well as open work.
2. Inspect the parent description, linked documents and child issues. Follow an existing canonical link. If multiple plans conflict or access prevents verification, report the ambiguity and keep the proposal read-only until resolved.
3. Match each planned output to an existing child by ID, then by deliverable, ownership and acceptance tests. Similar titles alone are insufficient. Preserve completed work, active branches, PRs, assignments, stricter gates and manual notes.
4. Choose the smallest authorized change using the table below. Immediately before writing, reread the target. If another writer changed it, recompute the difference. After a timeout, look up the result before retrying.

| Observed state | Action |
| --- | --- |
| Same label, policy, scope and dependencies | Return the existing link and current readiness. No edits or repeated comments. |
| Same outcome, changed requirement | Patch only affected sections, children and links. Identify affected downstream checks. |
| Parent exists without a runbook | Add the `Runbook` label and one [policy block](notations.md#parent-policy) in place. Reuse its children. |
| Existing linked runbook | Update that source and retain the link. Put only the policy block on the parent, without a second copy of the rest. |
| Independent new outcome, no matching parent | When authorized, create one parent and use the closest [standard pattern](notations.md). |

## 2. Decide what deserves an issue

**Check coverage in both directions.** List the parent's observable outcomes, including failure paths and constraints. For each, identify one accountable child, the evidence it must produce and any contributors. Check existing code, tests and PRs before proposing new work. If access is limited, mark assumptions for verification. Every new child must serve an outcome or provide a named prerequisite. Use this mapping during planning, without maintaining a second tracker.

- **Reuse** when an existing issue owns the behavior. Add a missing acceptance check there if authorized. A missing test alone seldom needs a sibling issue.
- **Combine** proposed tasks when neither can demonstrate a useful result alone or their handoff costs more than doing the work together. Keep a narrow behavior and its tests in the same PR, even across layers.
- **Split** when results can be checked separately and doing so unlocks a consumer, isolates a risky change or enables independent review. Name the smallest interface, example payload and failure behavior the consumer can rely on. A file count or fixed time limit is a poor reason to split.
- **Investigate** only if an unanswered question changes a current decision. First look for existing evidence. If needed, propose a bounded investigation with one question, a stopping condition, evidence and a decision owner. Only consumers of the answer wait. For a non-code investigation, record the accepted finding and verify support for that gate before scheduling. Never invent a PR. Defer unknowns relevant only to future scope.

Before accepting a split, read each [child brief](notations.md#child-brief) without the conversation. Can a worker locate the inputs, identify what it may change, demonstrate success and explain what fails if its change is reverted? If another issue would break silently, expose the missing dependency or keep the coupled edits together.

## 3. Shorten the critical path

- Work backwards from acceptance evidence. Identify the smallest output each consumer needs. Add a blocking edge only when a task cannot start safely without that output. Preserve required external gates.
- Give shared contracts, migrations and generated files one owner. Extract a small contract first when it unlocks independent consumers. Keep implementation, its local tests and closely coupled edits together. Split when a separate result can be verified and reviewed independently.
- For each proposed parallel pair, ask what would fail if either finished first. Inspect writes beyond source paths, including shared test tenants, mutable fixtures, ports, migrations, generated outputs and feature flags. Separate resources or isolate fixtures where possible. If only verification conflicts, serialize those checks with a supported lock or explicit manual handoff. If safe isolation is unavailable, order the conflicting tasks and explain why.
- Challenge each proposed edge. Name the exact input missing without it. If the consumer can exercise a stable contract with a fixture, start that work early and verify the real producer at integration. Keep required approval and compatibility gates. Avoid redundant indirect links unless they express a separate requirement.
- Estimate relative effort from available evidence. At equal priority, prefer ready work on the longest remaining dependency path, then work unlocking more consumers. Use stable issue ID only to break a tie. Respect existing queue fairness and priority. Never invent durations or change priority silently.
- Fill free eligible slots as soon as prerequisites qualify. Avoid waiting for unrelated tasks in the same planning group. Preserve worker affinity, admission checks and exact-revision verification as defined in [SKILL.md](SKILL.md).
- Reuse passing evidence only for unchanged inputs and matching revisions. On changes, recheck affected descendants and any shared integration checks. Retain required full-suite checks.

## 4. Validate and hand off

Check every edge direction, detect cycles, verify every required input has a producer, and identify unavailable workers or external blockers. Report the affected chain and keep unaffected work eligible. Reread any edits. A second identical request must write nothing: no new parents, documents, child issues, edges or comments, and no repeated label or description.

Return the canonical link, changes made or proposed, ready work by available capacity, blocked work with reasons and the next verification gate. Distinguish a planning recommendation from an observed worker start.
