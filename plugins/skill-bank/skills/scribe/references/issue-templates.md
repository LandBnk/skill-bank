# Issue templates and design references

Use the team's current template through Linear MCP. `list_templates(team, type)` returns the team and workspace choices; `get_template(id)` gives the actual fields and defaults. Inspect the selected template before using its defaults. The packaged [intake workbook](../assets/linear-intake-templates.xlsx) is a fillable alternative for a teammate. A chat or supplied document is enough to proceed.

## Clarify a vague assigned issue

When a relevant assigned issue comes up during any Scribe task, read its description, assignee and relevant context. If the developer would have to infer the intended outcome or where the work ends, resolve the missing requirement with the assigned developer. Ask them in the current chat when they are participating. Otherwise, ask the requester to bring them into the conversation or relay their answers. Use a separate channel only with authorization for that outreach.

Ask only the follow-up questions that affect the scope or how to verify completion. Establish what should happen, the smallest useful outcome the developer can deliver, and how someone can tell it works. If the ticket bundles several goals, propose one deliverable and confirm with the developer what can be deferred. Route any unresolved product decision to its owner. Wait for answers that determine the objective or its acceptance criteria.

Once clarified, rewrite the description around one achievable objective in one sentence, with only the context and observable acceptance criteria needed to implement and verify it. Keep relevant links, constraints and reproduction details. Mention agreed exclusions only when they help bound the work. Save and verify the description using [Linear updates](linear-updates.md). For draft-only requests, return the description in chat.

## Feature request or enhancement

Seven12's **Create issue for new idea/PRD** is an issue template. Preserve the distinction between an idea, an approved experiment and a delivery commitment. Capture a concise title, problem and audience, why now, goals, non-goals, user flows, must/should/could requirements, observable acceptance criteria, success metric, open questions, milestones or links, and the decision source as available. Put unresolved details in open questions. Avoid guessing the date or owner.

For **Create issue for new enhancement or improvement**, capture user story, context, acceptance criteria, in/out of scope, dependencies and open questions. Change the existing requirement with approval when the outcome already exists. A longer PRD may be a Linear document under the appropriate issue, project or initiative, with references to delivery work.

## Bug report and fix

Use **Create issue for bug**. Title it with the area and observable failure. Fill in summary, affected surface and environment (screen, version, device or browser), starting conditions, numbered actions, expected and actual result, severity with the reason, frequency, evidence and optional suspected area. Base severity on impact and frequency. Distinguish suspected cause from what the reporter observed.

**Mandatory filing check:** another teammate must be able to follow the concrete actions from the stated starting point to the observed failure. A one-action bug can be complete. Turn a sufficiently specific narrative into numbered steps. Blank rows, “TBD,” “it breaks,” example text from a template and an uninspected attachment do not supply those actions. A recording can supply the steps if the actual actions are visible. If essential actions are missing, retain the draft in chat and ask, “Where did you start, and exactly what did you do immediately before the failure?” Wait before creating a bug or filing a fix as a workaround for the gate. For an intermittent bug, capture the sequence that preceded the failure and the observed frequency. Do not claim an independent reproduction unless it happened.

This gate applies to filing bug reports. A read-only lookup or a requested correction to an unrelated field on an existing bug can use its normal workflow. To verify a fix, repeat the known sequence on the fixed build and record the observed result when supplied.

## Design links for UI work

For changes to a screen, component, layout or interaction, look in the chat, provided file, owning issue, parent spec and relevant links for a design that covers the change. Reuse it and preserve the specific frame when available. If missing, ask once, for example “Can you share the design link for the mobile date picker?” Combine this with a needed confirmation.

If a UI bug is also missing reproduction steps, ask for the sequence first. Collect the design link or add the reminder when the report is ready to file. If the file is pending, continue capture with one checklist item under Design, such as `- [ ] Add the mobile date-picker design or prototype link.` Put it on the feature issue, UI-specific sub-issue, or the shared specification that owns the design. When a link arrives, replace the reminder. Show the link/reminder as part of any existing-record edit. Apply this rule to UI features and UI bugs.
