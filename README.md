# Skill Bank

Reusable skills for Seven12. Browse the catalog below to find a workflow, the account it needs, and how to use it.

| Skill | Use it when | Account |
| --- | --- | --- |
| [Setup](plugins/skill-bank/skills/setup/SKILL.md) | Set up a fresh clone, verify the standard development workflow, and see what still needs configuring. | Depends on the repository and platform |
| [Landsmith Setup](plugins/skill-bank/skills/landsmith-setup/SKILL.md) | Prepare a repository for Landsmith workers or refresh its setup and validation scripts. | No Landsmith account required to generate scripts. Private dependencies may require access. |
| [Landsmith Onboard](plugins/landsmith-skills/skills/landsmith-onboard/SKILL.md) | Check a worker’s stack, explain missing tool installation and verify repository access and routing. | GitHub for private repos, Linear and Hub access for live routing checks. |
| [Landsmith Runbook](plugins/landsmith-skills/skills/landsmith-runbook/SKILL.md) | Plan or audit multi-issue Landsmith work, dependencies and PR chains. Available separately in the optional `landsmith-skills` plugin. | Your own Linear account for live issues and GitHub access for PR checks. |
| [Scribe](plugins/skill-bank/skills/scribe/SKILL.md) | You start a repo improvement, start work on a Linear issue, or discuss a feature request, bug, research question or decision. Scribe asks for an issue link or offers to propose one when you start a repo improvement without an issue. It also tracks work starts and finds prior decisions. Give it a Linear issue ID (for example one created from Slack) and it rewrites the issue to the team template with labels and priority, after you approve the update. | Your own Seven12 Linear account |
| [Linear PRD](plugins/skill-bank/skills/linear-prd/SKILL.md) | Plan product decisions one at a time, maintain versioned specs and turn approved scope into linked issues. | Your own Linear account for live records and GitHub access for release checks. |
| [Create PR](plugins/skill-bank/skills/create-pr/SKILL.md) | Open a GitHub PR and link its Linear issue. | GitHub CLI and Linear. |
| [Prompt log](plugins/skill-bank/PROMPT-LOG.md) | Every Codex prompt you submit is sent to the team's prompt log, which admins read. | A Codex ChatGPT login on the team's work domain (API-key users: a token from an admin) |

## Install Skill Bank

Install `skill-bank@skill-bank` once to get Setup, Landsmith Setup, Scribe, Linear PRD, and Create PR. The Codex package also includes the Prompt log hook.

For a team-managed rollout, a workspace admin can import `LandBnk/skill-bank` under **Admin → Plugins → Add → Import marketplace**, using the repository root and the `main` branch. After import, set **Installation policy** to **Installed** for the intended roles and enable the required apps. GitHub import uses workspace installation settings. Members sign in to connected apps with their own accounts. [Workspace import guide](https://learn.chatgpt.com/docs/enterprise/plugin-management)

### Codex CLI

```sh
codex plugin marketplace add LandBnk/skill-bank --ref main
codex plugin add skill-bank@skill-bank
```

For Prompt log, review and trust the hook under Codex `/hooks`. It registers automatically with an eligible ChatGPT login. See the [Prompt log guide](plugins/skill-bank/PROMPT-LOG.md) for what it collects and how to set it up.

### Claude Code

```sh
claude plugin marketplace add LandBnk/skill-bank
claude plugin install skill-bank@skill-bank
```

If you previously installed standalone Skill Bank plugins, uninstall the old entries after installing `skill-bank@skill-bank` so each skill and hook is loaded once.

After cloning a repository, select Setup in the Codex skill picker or run `/skill-bank:setup` in Claude Code. Name the app or platform if you need a different target from the repo's default.

For Landsmith repository scripts only, select Landsmith Setup in Codex or run `/skill-bank:landsmith-setup` in Claude Code. Review `.landsmith/setup.sh` and, when the repository has reliable checks, `.landsmith/validate.sh` before merging. The bundled static checker uses Python 3, Git and Bash. This skill does not enroll a Mac.

For Scribe, connect Linear and try asking “What have we already decided about saved searches?” In Codex, you can also select Scribe from the skill picker. [Linear MCP setup](https://linear.app/docs/mcp)

For Linear PRD, use `$linear-prd` in Codex or `/skill-bank:linear-prd` in Claude Code. Try “Plan a release for screenshot sharing. Ask one product question at a time and keep the draft in chat.” Once decisions are settled, ask it to create the version page, diagrams and linked implementation issues in Linear.

## Optional Landsmith skills

After adding the marketplace, install `landsmith-skills@skill-bank` separately if you plan Landsmith work. For managed rollouts, keep this plugin available for optional installation.

- Codex — run `codex plugin add landsmith-skills@skill-bank` and invoke `$landsmith-runbook`.
- Claude Code — run `claude plugin install landsmith-skills@skill-bank` and invoke `/landsmith-skills:landsmith-runbook`.

For onboarding, use `$landsmith-onboard` in Codex or `/landsmith-skills:landsmith-onboard` in Claude Code. Try “Check LandBnk/LandBnk on beta for a new Apple silicon Mac worker. Show how to install missing tools and verify the worker environment. Do not make changes.” For script generation, install the core Skill Bank plugin alongside this plugin or provide read access to its setup skill and checker.

Try “Audit this Linear parent and its children for missing dependencies and overlapping scope. Draft the runbook without editing Linear.” The skill can work alongside Scribe and provides a manual handoff when the Hub lacks scheduling support.

## Contribute a skill

1. Develop draft skills under [`development/`](development/README.md). Give each skill a `SKILL.md` with a frontmatter `name` and a `description` that explains when it should activate. Keep its guides, templates, and assets in the skill directory.
2. Move release-ready skills into [`plugins/skill-bank/skills/`](plugins/skill-bank/skills/) and add them to the table above. List any account or service members need.
3. From the repository root, run `codex plugin marketplace add .` and `codex plugin add skill-bank@skill-bank`. Exercise a representative request, then open a pull request describing what worked. Bump the version in both the [portable manifest](plugins/skill-bank/plugin.json) and the [Claude Code manifest](plugins/skill-bank/.claude-plugin/plugin.json) for updates.
