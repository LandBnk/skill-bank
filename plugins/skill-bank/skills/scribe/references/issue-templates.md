# Issue templates and design references

Read the current issue template through Linear MCP before drafting. The table identifies the Seven12 workspace templates. If the owning team has an established template for this work, resolve it with `list_templates` for that team and `type: "issue"`.

| Work | Linear issue template | Template ID |
| --- | --- | --- |
| New idea or PRD | Create issue for new idea/PRD | `85008a37-9910-4016-9424-e4009f591264` |
| Enhancement | Create issue for new enhancement or improvement | `9f37cc1c-3140-474c-80ae-3dcbaaa78cda` |
| Product bug | Create issue for bug | `c10070a1-0fd5-4bc1-af01-01216850f39a` |
| Discovery | Create issue for discovery or research | Resolve from the team's available templates |
| Experiment | Create issue for experiment | Resolve from the team's available templates |

For a template without a recorded ID, list the owning team's issue templates and match its exact name. Use `get_template` with the selected ID to read the current structure and inspect defaults, including workflow status and any sub-issues. Check team-specific defaults against the destination team. If a default status doesn't belong to the team, use the team's valid intake status when known. If the intended template cannot be resolved or safely applied, use the guidance below to draft and report the missing template or conflicting default.

After the normal filing checks, pass the selected ID as `template` to `save_issue` with the owning team, completed title and description, the [required labels](linear-labels.md#required-label-set), an explicit `priority` and any validated overrides. The Seven12 templates default to "No priority", so a save without `priority` leaves the ticket unprioritized. Read the ticket back to verify the completed fields, labels, priority and destination. A chat or supplied document is enough to gather the inputs. The [optional intake workbook](../assets/linear-intake-templates.xlsx) remains available during the template rollout.

## Clarify a vague assigned ticket

When a relevant assigned ticket comes up during any Scribe task, read its description, assignee and relevant context. If the developer would have to infer the intended outcome or where the work ends, resolve the missing requirement with the assigned developer. Ask them in the current chat when they are participating. Otherwise, ask the requester to bring them into the conversation or relay their answers. Use a separate channel only with authorization for that outreach.

Ask only the follow-up questions that affect the scope or how to verify completion. Establish what should happen, the smallest useful outcome the developer can deliver, and how someone can tell it works. If the ticket bundles several goals, propose one deliverable and confirm with the developer what can be deferred. Route any unresolved product decision to its owner. Wait for answers that determine the objective or its acceptance criteria.

Once clarified, rewrite the description around one achievable objective in one sentence, with only the context and observable acceptance criteria needed to implement and verify it. Keep relevant links, constraints and reproduction details. Mention agreed exclusions only when they help bound the work. Save and verify the description using [Linear updates](linear-updates.md). For draft-only requests, return the description in chat.

## Feature request or enhancement

Use **Create issue for new idea/PRD** for a proposal or PRD. Record the decision stage and source, distinguishing a proposed idea, an approved experiment and a delivery commitment. Capture a concise title, problem and audience, why now, goals, non-goals, user flows, must/should/could requirements, observable acceptance criteria, success metric, open questions, and milestones or links as available. Put unresolved details in open questions. Avoid guessing the date or owner.

For **Create issue for new enhancement or improvement**, capture user story, context, current behavior, intended change, affected surfaces, acceptance criteria, in/out of scope, dependencies and open questions. Change the existing requirement with approval when the outcome already exists. A longer PRD may be a Linear document under the appropriate ticket, project or initiative, with references to delivery work.

## Bug report and fix

Use **Create issue for bug**. Title it with the area and observable failure. Fill in summary, affected surface and environment (screen, version, device or browser), starting conditions, numbered actions, expected and actual result, [priority](#priority) with the reason, frequency, evidence and optional suspected area. Base the priority on impact and frequency. Distinguish suspected cause from what the reporter observed. Record fix verification after the fix, with the tested build, original reproduction sequence, observed result and relevant regression checks.

**Mandatory filing check:** another teammate must be able to follow the concrete actions from the stated starting point to the observed failure. A one-action bug can be complete. Turn a sufficiently specific narrative into numbered steps. Blank rows, “TBD,” “it breaks,” example text from a template and an uninspected attachment do not supply those actions. A recording can supply the steps if the actual actions are visible. If essential actions are missing, retain the draft in chat and ask, “Where did you start, and exactly what did you do immediately before the failure?” Wait before creating a bug or filing a fix as a workaround for the gate. For an intermittent bug, capture the sequence that preceded the failure and the observed frequency. Do not claim an independent reproduction unless it happened.

This gate applies to filing bug reports. A read-only lookup or a requested correction to an unrelated field on an existing bug can use its normal workflow. When [enriching an existing bug](ticket-enrichment.md) that lacks the actions, ask the same question and leave the steps as a visible open question rather than inventing them. To verify a fix, repeat the known sequence on the fixed build and record the observed result when supplied.

## Priority

Seven12 uses Linear's `priority` field in place of severity. Scribe does not track a separate severity. Every ticket scribe files or enriches gets:

1. The `priority` field set explicitly. It is the source of truth.
2. One description line, `**Priority:** <level>. <one-line reason>`, in the slot where the bug template shows `**Severity:**`. For a bug the reason names the user impact and how often it happens. The level in the line always matches the field.

For bugs, choose the level by impact:

| `priority` | Bug impact |
| --- | --- |
| `1` (Urgent) | A core flow is unusable for most users with no workaround: the app will not open, sign-in or payment fails, or data is lost or exposed. |
| `2` (High) | A key feature fails or shows wrong results (for example wrong land value or jantri data) for many users, or the workaround is hard to find. |
| `3` (Medium) | A feature partly fails, or fails only for some users or platforms, and a reasonable workaround exists. |
| `4` (Low) | A cosmetic, copy or layout problem, or a rare edge case with little user impact. |

Judge impact first, then frequency: a failure on every attempt keeps its level, and a rare one can drop a level. State both in the reason. When a reporter's words name a level ("critical", "urgent", "severity: high", "low priority"), map it to the same-named or matching priority (critical to Urgent) and keep it unless the user agrees to change it. If the live [How we run Linear](rule-adoption.md) guide defines its own priority rules, they take precedence over this table.

For features, enhancements, discovery and experiments, set `priority` from the urgency, deadline or cycle stated in the source. When none is stated, propose a level with its reason and confirm it with the user. Use `1` (Urgent) only for a committed deadline or work that blocks other teams.

## Discovery and experiments

Use **Create issue for discovery or research** when the team asks someone to investigate an open question. Capture the question, existing evidence, proposed method or participants, evidence needed and the decision the findings will inform. Reuse the existing study when it covers the question. Put findings, methods and supporting sources in the [research document](product-research.md) and link it from the owning ticket when appropriate.

Use **Create issue for experiment** when the team agrees to run a specific test. Record the hypothesis, audience, proposed variants or baseline, primary metric, guardrails, measurement window, decision criteria and approval source. Keep suggested tests in the existing discovery record or discussion until the team agrees to run one. Link the readout and record the resulting decision when available.

## Design links for UI work

For changes to a screen, component, layout or interaction, look in the chat, provided file, owning ticket, parent spec and relevant links for a design that covers the change. Reuse it and preserve the specific frame when available. If missing, ask once, for example “Can you share the design link for the mobile date picker?” Combine this with a needed confirmation.

If a UI bug is also missing reproduction steps, ask for the sequence first. Collect the design link or add the reminder when the report is ready to file. If the file is pending, continue capture with one checklist item under Design, such as `- [ ] Add the mobile date-picker design or prototype link.` Put it on the feature ticket, UI-specific sub-issue, or the shared specification that owns the design. When a link arrives, replace the reminder. Show the link/reminder as part of any existing-record edit. Apply this rule to UI features and UI bugs.
