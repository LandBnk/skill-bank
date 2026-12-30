# Working templates

Use the smallest relevant sections. Replace examples and placeholders. Prefer the team's own template where it covers the same goals.

## Decision conversation

“Decision 3 — What should happen when an upload fails? A blocks every run. B warns on every failure. C blocks only requested evidence after retries. I recommend C because optional evidence can fail without hiding a missing deliverable.”

A reply of C confirms the stated behavior. It leaves the number of retries open unless already specified. Do not import this example as policy.

## PRD page

- **Title** — Status · version · short user outcome
- **Context** — Who experiences the problem, current behavior, example issue and evidence. Name the parent and owner.
- **Outcome** — What becomes possible, how to observe it and how to measure improvement. Label unknown baselines.
- **Scope** — Included, excluded, deferred and explicit non-goals. Include affected platforms and compatibility where relevant.
- **Decision log** — One row per choice. Keep IDs stable across edits.

| ID | State | Behaviour and constraints | Why or source | Issue | Verification |
| --- | --- | --- | --- | --- | --- |
| D3 | Confirmed | Requested evidence blocks on final failure | Developer decision | Link | Exhaust retries and observe a blocked result |

- **Flows** — Place each diagram beside the behavior it explains. Use stable node IDs, short labels and explicit failure branches. Mark proposed versus current behavior. Use small top-down diagrams with quoted punctuation. Use a sequence diagram for messages and a dependency graph for parallel work.
- **Operational boundaries** — Access, storage, sensitive data, retries, duplicate events, cleanup, backwards compatibility, rollout and recovery where relevant. Separate recommendations from agreed product behavior.
- **Verification and progress** — Happy path, negative case, regression, observable pass condition, linked issue and evidence. List release blockers and open decisions with who can resolve them.

Example dependency diagram. Match every edge to a real prerequisite.

```mermaid
flowchart TD
  A["Shared contract"] --> B["Worker behavior"]
  A --> C["Hub behavior"]
  B --> D["End-to-end check"]
  C --> D
```

## Implementation issue

Use a verb and visible result in the title. Add the canonical spec link and decision IDs.

**User story** — As a [role], I want [capability] so I can [outcome].

**Context and priority** — Cite the symptom, impact, evidence and reason for priority.

**Acceptance criteria**

- [ ] Given [starting state], when [action], then [visible result].
- [ ] When [failure], [recovery] leaves [invariant] intact.
- [ ] Verify [regression] and attach [evidence].

**Boundaries** — State what this issue owns and what another issue owns. Include design references for UI. For bugs include numbered reproduction steps, environment, expected and actual outcomes.

**Dependencies** — Identify actual blockers and parallel work. Add native relationships after IDs exist. Include any unresolved question.
