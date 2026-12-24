# Runbook notation and reusable patterns

Use these symbols in planning discussions and summaries. They are human-readable shorthand. Derive them from current Linear relationships each time. Never parse them as commands or maintain a second dependency graph in the parent policy.

## Legend

| Notation | Meaning | Linear action |
| --- | --- | --- |
| `A → B` | A supplies input required by B | Set B blocked by A |
| `A ∥ B` | Independent work, eligible together if capacity permits | No edge between A and B |
| `A → (B ∥ C)` | Fan-out after one shared prerequisite | B and C each blocked by A |
| `(B ∥ C) → D` | Join requiring both inputs | D blocked by B and C. Never treat this as first finisher wins. |
| `( ... )` | Grouping for readability | No parent, issue or barrier implied |
| `EXT-42 → A` | External issue required by A | Link the actual external issue. Preserve its ownership. |
| `A@sha` | Exact checked revision of A | Record the PR and full head SHA with local check results |

Use actual issue identifiers in reports. Replace letters with existing issues before creating anything. For ambiguous expressions, list each direct prerequisite in plain language. A missing edge is safe only after checking shared writes and contracts.

## Choose a pattern

| Pattern | Example | Use when |
| --- | --- | --- |
| Single task | `A` | One reviewable change. Reuse the issue without adding a parent solely for orchestration. |
| Chain | `A → B → C` | Each output depends on the previous one. Chain PRs against their immediate prerequisite. |
| Independent tasks | `A ∥ B ∥ C` | Scope and writes are disjoint. Fill eligible slots as they open. |
| Fork and join | `A → (B ∥ C) → D` | A defines a contract. D consumes both implementations through a temporary integration branch. |
| Unequal paths | `A → B → D` and `A → C` | Start D as soon as B qualifies, even if C is still running. |
| Partial join | `(A ∥ B) → D` and `B → E` | E can start after B while D waits for A. |

## Reusable parent policy

Reuse an existing equivalent policy. When a policy is needed, adapt this example to the deployed Hub schema. Until support is verified, treat it as documentation. Keep issue IDs and dependency lists in Linear.

```yaml
runbook:
  prerequisites: pr_open_and_local_verification_passed
  branching: chained_prs
  parallel_join: temporary_integration_branch
  upstream_change: finish_turn_then_sync_and_revalidate
  placement: prefer_same_mac_then_eligible_capacity
  concurrency: available_worker_slots
```

## Worked example

For `A → (B ∥ C) → D`, suppose B takes 30 minutes and C takes 10. With two eligible slots, the middle section takes about 30 minutes instead of 40, excluding integration and setup. With one slot, both still qualify after A but execute one at a time. Do not add a B-to-C dependency to describe limited capacity.

If B already has a locally verified open PR and C is running, reuse both. D waits for C. Build the join from the two verified heads when eligible. A repeated planning request changes nothing.
