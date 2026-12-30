---
name: landsmith-runbook
description: Use when Scribe or another agent creates or revises multiple related Linear issues for Landsmith, when decomposing a Landsmith feature into independently testable tasks or planning parent delegation, parallel tasks, chained PRs or execution policies, or when explicitly asked to create, audit or follow a Landsmith runbook.
---

# Landsmith runbook

Delegate a feature once and keep each child independently reviewable. Linear blocking relationships determine order. The parent runbook defines execution policy. This skill guides agents. It does not install a scheduler.

Before creating or revising a plan, read [rules.md](rules.md) for reuse and scheduling decisions and [notations.md](notations.md) for the standard patterns and policy example. Resolve the canonical parent and compare existing work first. If the plan already matches, report the next eligible work without writing anything.

## Start with the request

- With Scribe, apply its intake, templates, label and approval guidance. Take ownership of decomposition and validation before issue creation. Return one consolidated plan to the calling workflow. Reuse Scribe’s context and avoid recursive invocations or duplicate writes. Explicit invocation also works for existing parents. If Scribe is unavailable, identify missing conventions and use verified team examples.
- Separate planning, editing and delegation. A request to draft or audit is read-only. Create or update issues only within the requested scope. Never start workers, change active assignments, merge PRs or publish branches merely to create a runbook.
- Read current Linear parent, children, external blockers, relations, statuses, repository labels, delegates and linked designs/PRs. Check the team's actual identity and relevant repository instructions. Reuse existing issues and preserve in-flight work. Report gaps if access is unavailable.
- Check deployed Hub and worker support before promising automation. For unsupported installations, produce the plan and a manual handoff listing eligible issues and wait reasons. Verify the actual base contains prerequisites before recommending manual starts. Never bulk-delegate blocked work to simulate orchestration.

## Author the work

Before writing, apply the coverage and parallelism checks in [rules.md](rules.md). Use the [child brief and worked example](notations.md#child-brief) to test whether a worker can act from the issue alone. Surface uncovered requirements and unsafe overlaps before calling a plan ready.

Write the parent outcome, limits, release target, verification evidence and policy. Give each executable child a single outcome, owned components, inputs and outputs, exclusions, measurable acceptance criteria, local checks and expected evidence. Include a verified repository label and the kind label the team uses, such as `Feature`. Keep one branch, worktree and PR per coding issue. Separate final integration verification from component tests.

Use actual Linear “blocked by” links for every prerequisite. Check cycles, missing or external dependencies, reversed links, duplicate ownership and simultaneous changes to shared interfaces. Assign shared contracts to one prerequisite. Split or serialize overlapping work. Never infer order from IDs, list position or parenthood. Reconcile existing instructions such as “wait for merge” with the requested policy. Flag conflicts before execution and preserve deliberate stricter gates.

Keep developer-selected model and effort labels. A child without its own choice uses the parent's model and effort, so don't copy the parent's label to it. Never pick, infer or change a model or effort. Flag a missing required choice before dispatch and continue planning unaffected work.

A machine label works the same way. The children of a parent with a label from the **Landsmith Worker** group stay on that Mac, so never give one of them a different machine label: the Hub holds such a child. Never pick a Mac.

## Make the parent runnable

The Hub reads two things on the parent: the `Runbook` label and the policy block. When edits are authorized, leave both in place. The result is the same whether Scribe or a developer called this skill.

1. **Label.** Look up `Runbook` among the labels the parent's team can use, and add it by its ID. Keep every other label. Don't write if the parent already has it.
   - If no such label exists, say so and go on. The Hub creates it on the team that owns the Repository labels. Never create it yourself.
   - If it is a label group or retired, warn and go on without it. Don't make a second one, rename it or restore it.
2. **Policy.** Put the [policy block](notations.md#parent-policy) in the parent's own description, with `merge: manual` unless the developer chose another value. The Hub doesn't read a linked document. A parent whose block already says the same needs no edit, and a missing `merge` already means manual.
3. **Delegate.** Never set, change or remove a delegate, on the parent or a child. On a parent that isn't delegated, the label starts nothing: the developer delegates the parent when it should run, and only the parent.
   - If the parent is already delegated to Landsmith, adding the label can start the runbook. Say that and ask before adding it.

## Apply the agreed rules

1. A coding prerequisite qualifies when its PR is open and local verification passed on that exact head, or its verified changes have already landed. Pending CI and pending review alone do not delay dependent starts. Preserve merge protections. Eligibility does not mean Done. If evidence is missing, stale or failed, hold descendants and explain why.
2. Schedule independent eligible tasks sequentially with one slot or concurrently with spare slots. Prefer the related Mac, then other eligible Macs when constrained. Respect worker admission, memory, concurrency, permissions, repository and model availability. Keep started tasks pinned. Reconcile existing runs before retries to prevent duplicate starts.
3. Chain a single dependent PR against its prerequisite branch. For multiple prerequisites, Landsmith builds a temporary integration branch from all verified heads and targets the dependent PR there. Track exact revisions, rebuild and retarget as inputs land, and clean up only after all references are gone. Keep integration branches out of direct release merges.
4. On upstream edits, immediately block new affected starts. Let active affected agents finish their current turn, preserve work, then synchronize in dependency order. Rebuild affected joins, update downstream branches and rerun affected local checks on fresh revisions before resuming. Keep unrelated work moving. Escalate ambiguous conflicts through existing approvals.
5. Report ready, running, waiting and intervention states on the parent when authorized. Distinguish local verification, review and merge status. Do not close a parent solely because its children became eligible.

## Example and handoff

For A already running, B and C blocked by A, and D blocked by both, retain A. After A opens a locally verified PR, B and C may start even with CI pending. Prefer two free slots on A’s Mac, otherwise use eligible spare capacity elsewhere. D waits for both verified PR heads and branches from their temporary integration branch. If B changes during D, finish D’s turn, refresh the join and revalidate D.

After authorized edits, reread Linear and verify parentage, dependency direction, labels, policies and unchanged active work. Return issue links, the next eligible group, blockers, evidence and unresolved decisions. Distinguish planned actions from confirmed execution.
