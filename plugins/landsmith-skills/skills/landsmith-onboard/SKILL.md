---
name: landsmith-onboard
description: Onboard a GitHub repository to Landsmith from repository preparation through Hub access, Linear Repository routing and the first verified worker run. Explain how to install missing SDKs and tools for a new or incompatible worker. Use for new repos, readiness audits, partial onboarding and first-ticket troubleshooting. For script-only work use landsmith-setup. Machine enrollment and multi-ticket runbooks are separate.
---

# Onboard one repository

Start with live evidence. For “check readiness” or “what is missing”, stay read-only. For onboarding, prepare the patch and perform authorized configuration. Resume at the first incomplete step after verifying existing state. Keep independent checks moving when one service is unavailable. Never treat an unknown as a missing resource.

## Identify the target

Resolve owner/name, immutable GitHub repo ID, intended Linear team, Hub environment and trusted integration branch from the request, checkout, GitHub and team docs. Ask only about unresolved material choices. Read applicable AGENTS.md, contribution and environment docs, CI and dependency pins on that branch. Check for an open setup PR. Confirm branch existence and record its SHA. A default branch may be production. Check what pushes, PRs and merges trigger and which services tests contact. A staging branch alone does not isolate backend data. Exclude production credentials, real accounts, migrations, publishing and deployment.

## Check the worker stack and explain installation

Do this even for a new worker joining an already onboarded repo. For a tools-only request, stop after the installation guide and readiness report. No Linear issue, PR or Hub edits are needed. For a worker with multiple granted repos, identify the requested project and check for conflicting pins before suggesting changes.

1. Derive a requirement list by component from CI, SDK pins, lockfiles, setup and validation scripts and local run docs. Trace wrappers and include prerequisites for the intended run target. Separate tools needed for setup, tests and local execution from optional platform builds. Include the source path for each pin. Resolve discrepancies before recommending a version. Avoid guessing a version or installing every platform SDK.
2. Identify the actual worker OS, release, architecture, service account and launch environment from live evidence. If unknown, give read-only probes such as `uname -sm`, `sw_vers` on macOS or `cat /etc/os-release` on Linux. Ask for the missing target if the install differs. For each tool check its resolved path and version as the worker would see them. Classify as ready, missing, wrong version, unavailable on PATH, unsupported or unverified. Never infer a remote worker's state from the assistant's shell. When offline, provide the guide anyway with conditional steps and expected results.
3. For each gap, **show copyable commands in installation order** with where to run them, prerequisites, expected version and a verification command. Prefer the project's documented version manager or official pinned distribution. Verify instructions against the target OS and CPU using upstream docs and link them. For manual installers give exact selections. If a compatible build cannot be verified, flag it and suggest a supported worker. Explain how to select an existing compatible installation before downloading another. Preserve other projects' toolchains with side-by-side versions. Distinguish per-user SDK installation from project dependency restoration. Identify admin-only steps separately.
4. Show how to expose tools to the actual noninteractive worker using its documented launcher or service configuration. An interactive shell export only proves the current shell. If a restart is needed, drain active work first. Recheck executable paths and versions from a fresh worker process. Do not print the full environment. The guide is advisory unless the user authorizes installation. Never add machine installers, privilege escalation, shell profile edits or secrets to repository scripts.
5. Finish with project-specific dependency, validation and safe local run commands, their working directories and success criteria. Skip live services when backend isolation is unknown. Explain what remains blocked and how to retry. Never mark the worker ready based on instructions alone.

Example for a Flutter repo whose CI pins 3.47.9 and whose setup guide specifies a side-by-side Git install on a supported Mac with Git available. Recheck the pin and upstream availability before use. If the directory exists, verify it first and skip the clone. Run as the worker user.

```bash
mkdir -p "$HOME/development"
git clone --depth 1 --branch 3.47.9 https://github.com/flutter/flutter.git "$HOME/development/flutter-3.47.9"
export PATH="$HOME/development/flutter-3.47.9/bin:$PATH"
command -v flutter
flutter --version
command -v dart
dart --version
```

Expect Flutter 3.47.9 and that SDK's bundled Dart. In the repo root, use its documented dependency and test commands. For a matching Flutter project these may be `flutter pub get`, `flutter analyze lib test` and `flutter test`. Confirm no lockfile drift. Only require mobile build tooling when the selected target needs it.

## Prepare the code

Invoke landsmith-setup on that branch for a single root .landsmith/setup.sh and, when reliable checks exist, .landsmith/validate.sh. Preserve existing work. If unavailable, read plugins/skill-bank/skills/landsmith-setup/SKILL.md and its checker in LandBnk/skill-bank at the same reviewed revision. If neither is accessible, report that dependency and continue the access audit. Check worker compatibility, tracked executable modes, Bash syntax, required SDK versions and ignored outputs. Exercise setup twice in an isolated disposable checkout without worker credentials, compare lockfiles and generated files, then validate separately. Record skipped checks and causes. Never weaken a check to get a pass.

Keep the patch minimal and comply with local contribution requirements. If authorized to publish, reuse or open one review PR against the confirmed base. Otherwise return a reviewable patch. Do not merge without authorization. Re-read scripts and modes from the merged base before a live trial. A worker can ignore scripts present only on the ticket branch.

## Verify routing and access

Use current Hub dashboard controls or supported admin tooling confirmed for the deployed version. Treat release plans as unverified. Use connected GitHub and Linear tools for their respective checks. Never request tokens or print secrets. For inaccessible controls, give the operator the precise outstanding action and evidence needed. Do not claim completion from a label or a successful personal clone.

1. Verify the Landsmith GitHub App installation covers this repo and has the required contents and PR permissions. An unrelated connector installation proves nothing. Scope any approved access change to this repo.
2. Match the Hub catalog by repo ID and confirm owner/name and base ref. Check sync before adding anything. Do not overwrite a conflicting mapping or silently accept a production default.
3. Inspect the target team's single-select Repository group and accessible workspace labels. Check existing Hub bindings by team, group and label IDs, including renamed labels. Reuse a correct binding. For a new one use owner/name and map its ID to the catalog record. Never recreate a label merely to repair a binding. Read back changes.
4. Verify an enrolled, online worker has the explicit repo grant, pinned tools, available capacity and readiness to accept work. Respect machine labels when requested. Avoid broad grants, new enrollment and fleet-wide routing changes. Confirm authorization before expanding permissions or incurring external side effects outside the request.

## Prove the route

After prerequisites pass, use an authorized existing or new low-risk Linear issue. Check for a prior run before delegating. Set exactly one mapped Repository label, follow team model and effort conventions, and use one trigger. A suitable test is to document an existing local validation command in an appropriate developer guide, only if missing. Specify the base, allowed paths, expected checks and draft PR only. For read-only trials ask for a setup report and mark PR publication untested. Avoid empty changes.

Follow the Linear session and Hub run through completion. Verify resolved repo, base SHA, eligible worker, setup execution or evidenced fingerprint reuse, validation outcome and expected PR target and diff. If blocked, identify the failing stage and next action. Never retrigger blindly, merge the test PR or deploy as part of verification.

Include a per-worker tool table with required and observed versions, install steps and verification results. Report each stage as verified, pending, blocked or skipped with evidence and links. Separate patch prepared, merged, routable and live run verified. Include the next action and responsible role. On a repeat request, reuse existing evidence after checking for drift. Do not duplicate labels, grants, PRs or tickets.
