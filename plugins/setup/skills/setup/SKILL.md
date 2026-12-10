---
name: setup
description: Onboard a developer after cloning a repository. Use for first-time local setup of a fresh clone or to finish an incomplete first-time setup. Discover the repo's prerequisites, install and configure what you can, and verify its standard development workflow.
---

# Setup

Write setup updates and the final checklist in plain, short sentences. Keep exact commands, versions, ticket numbers, and blockers verbatim. Apply this guidance to setup messages.

Bootstrap the clone once so the developer can run and validate the project. Start with the repo's documented default app, package, and platform. If the developer names a target, prepare that target and its shared dependencies. Resume an incomplete first setup from the checks that still need attention. Routine feature work in an already configured clone uses the repo's usual development workflow.

## Use GitHub tools

Use the connected GitHub tools for GitHub work in scope. Setup exposes GitHub's full MCP toolset through `https://api.githubcopilot.com/mcp/x/all`. Use the developer's authenticated GitHub connection and follow the host's approval settings for writes. When the host needs a token, use its credential prompt or, for the bundled Claude Code connection, `GITHUB_PAT_TOKEN` from the developer's environment. If GitHub access is missing, continue independent setup checks and report the access needed for the GitHub step.

## Discover what this repository needs

1. Identify the repository root and relevant package or app. Read the applicable agent instructions and setup entry point. Use this branch's runtime pins, CI, package manifests, and scripts to settle questions about which commands and versions apply. Treat a version used only in CI as a reference until repo guidance or compatibility evidence makes it a local requirement.
2. Use the [fresh-clone checks](references/fresh-clone-checks.md) to find missing checkout assets, the expected development environment, and platform-specific requirements. Record the initial Git status before running bootstrap. Identify missing runtimes, dependencies, local configuration, services, and access for the selected workflow. Include roles or test personas, sample data, and flags when they affect that workflow. Separate documented requirements from observed results.
3. Resolve the actual target of each service involved in a workflow that writes data or triggers an external action. Check the selected profile and effective configuration. A local URL, preview build, or test persona may still use production services. If isolation is required and the target is live, block that workflow. If the target cannot be established, show **Couldn’t verify** and leave the write workflow pending. Continue independent checks.
4. Run the repo's normal bootstrap commands to install dependencies and configure missing local prerequisites. Preserve existing configuration, local edits, and runtime pins. Check for required settings by name or through a non-secret authenticated probe, and keep credential values out of output and tracked files. Verify the documented run and validation path with the smallest available build, smoke test, or health check. Compare Git status with the initial checkout and investigate unexpected tracked changes, especially lockfiles. Report changes that remain and preserve pre-existing edits. Report sign-in, access grants, and changes to shared environments as next actions when they need another person's access or approval.

## Record what future sessions should know

Add or correct a rule when the setup reveals a stable fact future sessions need and the repository's existing guidance omits it or gets it wrong. Examples include a required runtime, a port tied to an allowlist, a package-specific check, or a backend restriction. Require support from repository configuration, a documented project decision, or direct verification. Leave unresolved discrepancies in the checklist.

Update the nearest canonical file for that rule. Put installation and run instructions in the existing setup docs (for example `SETUP.md` or the README). Put session findings in the repository's session log when it keeps one (for example `context.md`). Create or edit agent guidance (`AGENTS.md` and its aliases) only when the developer asks. Run the repository's documentation checks after changing tracked documentation. Prefer a link to the existing source over repeating commands or policy. Keep machine-specific state, personal account details, secrets, and temporary failures out of tracked rules. On reruns, update or reuse existing guidance without adding duplicate entries. For a read-only setup request, list proposed changes instead.

## Show the onboarding checklist

Show the platform and environment prepared, what setup completed, and the verified run and validation commands. For each remaining item show the affected workflow, status, and next action. For access blockers, include the person or team responsible when documented or confirmed. Highlight required items that need attention ahead of optional items and completed checks.

Use **Ready** after verification, **Needs setup** for an actionable local gap, **Blocked** for a confirmed unmet requirement that prevents progress, and **Couldn’t verify** when evidence is missing. A workflow is ready only once its required items are verified. Close with what can run, what is pending, and links to any guidance updated during setup.

## Hand off to the first development task

Every development branch must have a ticket number before implementation starts. Finish the onboarding checks even if the developer has no ticket yet. If they are ready to start work, look for the ticket in the request, development branch name, or existing issue link for that branch. Use the repo's ticket format or an issue tracker lookup to distinguish references from dates and slug text. Follow the repo's branch naming convention. If the ticket is missing, ambiguous, or conflicts with another reference, mark development **Blocked** and ask for the ticket number or link. A first-time setup request by itself ends at the checklist.
