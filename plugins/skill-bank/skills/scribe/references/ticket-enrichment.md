# Enriching an existing ticket

Use this when the user supplies an existing issue ID or link and asks scribe to enrich, complete, triage, detail or clean it up. The typical case is a ticket created from a Slack message that holds only the original text, with no template structure, labels or priority. A bare `$scribe PT-123` with no other instruction also comes here when the ticket is missing template sections, the required labels or a priority. If the record is already complete, summarize it with its link and ask what the user wants. "Start" or "implement" language also triggers the [work-start workflow](linear-updates.md#start-work-on-a-ticket); one request can do both. If the ticket is assigned and its objective is unclear, first [clarify it with the developer](issue-templates.md#clarify-a-vague-assigned-ticket); labels and priority still go through the proposal below.

**The finished ticket lets a developer who never saw the Slack thread understand the problem, reproduce or picture it, find where to start in the code and know what done looks like.**

## 1. Gather what is already known

1. `get_issue` with labels, priority, status, project, parent, attachments and relations. Confirm the Seven12 workspace and the owning team.
2. `list_comments` for the discussion. Slack-synced replies usually appear there.
3. Open the attachments. A Slack message link is the original source; read the thread when a connector gives access, otherwise use the text copied into the ticket. Pass embedded screenshots to `extract_images` and describe what they show.
4. Run the [canonical record search](linear-updates.md#find-the-canonical-record) for duplicates, related tickets and earlier decisions on the same outcome.
5. When the session is in a repo that owns the affected surface, trace the code path from the screen or endpoint the user touches to the likely failure point or change site. Note file paths and symbols. Keep what you observed separate from what you infer.

## 2. Classify and pick the template

| The ticket describes | Template (see [Issue templates](issue-templates.md)) | Kind label |
| --- | --- | --- |
| Behavior that fails an agreed requirement or regressed | Create issue for bug | `Bug` |
| A change to an existing capability | Create issue for new enhancement or improvement | `Improvement` |
| A new capability, idea or PRD | Create issue for new idea/PRD | `Feature` |
| An open question to investigate | Create issue for discovery or research | `research` |
| An agreed test with a metric and window | Create issue for experiment | `research` |

Read the selected template with `get_template` and use its sections, in order, as the structure of the new description. If the kind is genuinely unclear, ask once.

## 3. Draft the enriched description

- **Title:** short and specific. A bug title is `[Area] observable failure`, such as `[Search] Results list is blank after clearing a filter`. Replace a title that is just the raw Slack text.
- **Order:** the template's sections in their own order, then `**Acceptance criteria**` if the template has none, then `**Open questions**`, then `**Source**`, then Agent notes last.
- **Body:** fill every template section from the evidence gathered in step 1. Write acceptance criteria as observable checks (checklist or Given/When/Then). A section with no evidence gets an explicit open question; never invent steps, data, users or requirements. Bug steps follow the [reproduction gate](issue-templates.md#bug-report-and-fix).
- **Priority line:** `**Priority:** High. <one-line reason>`, in the slot where the bug template shows `**Severity:**`. For a bug the reason covers user impact and frequency. See [Priority](issue-templates.md#priority).
- **Source:** end the human-readable part with a `**Source**` section that links the Slack message and names the reporter, followed by the original text and any reporter replies as quotes. The reporter's words survive the rewrite.
- **Agent notes:** when you traced code or have a concrete starting point, put implementation pointers (file paths, functions, suspected cause, related PRs, a suggested approach) in a collapsible section at the very end, each marked observed or suspected:

  ```
  >>> Agent notes

  - Observed: ...
  - Suspected: ...

  >>>
  ```

  Without a code trace, say so in one line and keep only what is observed.
- **Style:** sentence case, plain language, no em dashes.

## 4. Set every field

| Field | Rule |
| --- | --- |
| Labels | The [required label set](linear-labels.md#required-label-set): one app, one area, one kind and, for platform-specific bugs, each affected environment. Add with `addLabels`. Existing labels stay. Replacing a single-select child (for example area `search` to `parcels`) uses `removeLabels` for the displaced label and appears in the proposal. |
| Priority | Always set the `priority` field; no separate severity is tracked. For a bug, choose it by impact and frequency using the [priority table](issue-templates.md#priority). Keep a level the reporter stated ("critical" maps to Urgent); if your assessment differs, show both with reasons and ask which to keep. For other work, use the urgency, deadline or cycle stated in the source; with none stated, propose one with a reason and list it as a question. An enriched ticket never stays at "No priority" unless the user chooses that. |
| Project, parent, relations | Propose when the source or search establishes them. Mark a duplicate only after confirming the canonical ticket. |
| Status, assignee, cycle, estimate, due date | Leave unchanged unless the user asks or the work-start workflow applies. |

## 5. Ask, propose, save once

1. **Questions:** in chat, ask at most three short questions: the ones whose answers would most change the steps, labels or priority (for example the exact steps, the affected platform or whether a workaround exists). Every other gap goes into the description's open questions. Put the chat questions in the same message as the proposal; they do not block the other fields.
2. **Proposal:** show the ticket link, then current and proposed values for the title, description (the full proposed text), labels (added and removed), priority with its reason and any project or relation change. Propose one definite value per field. If an answer would change a value, say which, but approval applies the values shown. End with the approval question as its own paragraph, such as: Apply these updates to PT-123? The enrichment request selects the target; this reply approves the edit, as [Linear updates](linear-updates.md) requires.
3. **Save:** on approval, fetch the ticket again and merge into fresh content, preserving concurrent edits. Apply everything in one `save_issue` call with `id` and the approved `title`, `description` (or a `patch`), `addLabels`/`removeLabels`, `priority` and any approved `project`, `parentId` or relations.
4. **Verify:** read the ticket back and check each field: title, every template section, every label, the priority value (matching the description's priority line) and the project. If a field did not land, retry that field alone once, then report it. Reply with the link and the list of changed fields.

Answers that arrive later go through the same proposal and save, as a targeted `patch` that replaces the matching open question.
