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

## Parent policy

Copy this block into the parent's description as it is:

```yaml
runbook:
  merge: manual
```

`merge` is the only setting the Hub reads.

| Value | Who merges |
| --- | --- |
| `manual` | A person merges every pull request. This is the default. |
| `auto_after_approval` | The Hub, after the required approval |
| `auto_after_checks` | The Hub, after the required checks |

- Write an `auto_` value only if the developer chose it. Check first that the deployed Hub supports it, and say so if it doesn't.
- Keep exactly one block, fenced as `yaml`, with `runbook:` as its first line. A second block or another value holds the runbook.
- No block, or no `merge` in it, means manual. The Hub ignores other keys, so don't add any. Leave the ones in an existing block unless an edit was asked for.
- Order, chained pull requests, joins and placement aren't settings. They follow from the blockers in Linear and the [agreed rules](SKILL.md#apply-the-agreed-rules). Keep issue IDs and dependency lists out of the block.

## Worked example

For `A → (B ∥ C) → D`, suppose B takes 30 minutes and C takes 10. With two eligible slots, the middle section takes about 30 minutes instead of 40, excluding integration and setup. With one slot, both still qualify after A but execute one at a time. Do not add a B-to-C dependency to describe limited capacity.

If B already has a locally verified open PR and C is running, reuse both. D waits for C. Build the join from the two verified heads when eligible. A repeated planning request changes nothing.

## Child brief

Fit these fields into the existing Linear template. Use repository paths and commands verified in the target project. Flag any missing information instead of guessing.

| Field | What the worker needs |
| --- | --- |
| Outcome | Action, observable result and parent requirement served |
| Inputs | Direct prerequisite, exact output consumed and an example or contract link |
| Ownership | Writable components, shared resources, exclusions and isolation plan |
| Verification | Local check, expected success and relevant failure case, evidence to attach |
| Handoff | Result for downstream consumers and any compatibility or rollback constraint |

## Worked example — audit a model selection plan

A parent requires a developer to select a model, an invalid effort to consume zero slots and actual usage to be visible. The catalog (A) is complete. Worker execution (B) and label sync (C) exist. Inspect their acceptance criteria before adding work. In this example, no existing issue owns admission or reporting. D and E below stand for those responsibilities. If a matching issue already exists, use its ID instead.

| Required result | Planning decision | Evidence |
| --- | --- | --- |
| Developer can select an approved combination | Reuse C for publication and B for the actual invocation. D owns the selection handoff. | Selected label resolves to the exact model and effort observed by the worker. |
| Invalid effort consumes no slot | D owns admission validation. Keep the rejection test with D. | Invalid input produces zero reservations and no worker call. |
| Verified usage is visible | Reuse B for measured usage output. Add reporting (E) only if no existing view covers it. | Recorded usage agrees with the view. Unavailable data remains unknown. |

If D needs B and C, while E reads only B’s verified output, retain `A → (B ∥ C)` and plan `(B ∥ C) → D` and `B → E`. E need not wait for C. If B and C both reset the same test workspace, give them isolated fixtures or coordinate those checks before allowing concurrent verification. Keep final cross-component checks with the parent’s designated verification owner. A future question about native switching adds no dependency here.

On a second pass, match D and E to the previously created issues by output and scope. With unchanged requirements and evidence, return the existing plan and write nothing.
