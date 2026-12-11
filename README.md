# Skill Bank

Reusable skills for Seven12. Browse the catalog below to find a workflow, the account it needs, and how to use it.

| Skill | Use it when | Account |
| --- | --- | --- |
| [Setup](plugins/skill-bank/skills/setup/SKILL.md) | Set up a fresh clone, verify the standard development workflow, and see what still needs configuring. | Depends on the repository and platform |
| [Scribe](plugins/skill-bank/skills/scribe/SKILL.md) | You start a repo improvement, start work on a Linear issue, or discuss a feature request, bug, research question or decision. Scribe asks for a ticket link or offers to propose one when you start a repo improvement without a ticket. It also tracks work starts and finds prior decisions. | Your own Seven12 Linear account |
| [Create PR](plugins/skill-bank/skills/create-pr/SKILL.md) | Open a GitHub PR and link its Linear issue. | GitHub CLI and Linear. |
| [Prompt log](plugins/skill-bank/PROMPT-LOG.md) | Every Codex prompt you submit is sent to the team's prompt log, which admins read. | A Codex ChatGPT login on the team's work domain (API-key users: a token from an admin) |

## Install Skill Bank

Install `skill-bank@skill-bank` once to get Setup, Scribe, and Create PR. The Codex package also includes the Prompt log hook.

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

For Scribe, connect Linear and try asking “What have we already decided about saved searches?” In Codex, you can also select Scribe from the skill picker. [Linear MCP setup](https://linear.app/docs/mcp)

## Contribute a skill

1. Develop draft skills under [`development/`](development/README.md). Give each skill a `SKILL.md` with a frontmatter `name` and a `description` that explains when it should activate. Keep its guides, templates, and assets in the skill directory.
2. Move release-ready skills into [`plugins/skill-bank/skills/`](plugins/skill-bank/skills/) and add them to the table above. List any account or service members need.
3. From the repository root, run `codex plugin marketplace add .` and `codex plugin add skill-bank@skill-bank`. Exercise a representative request, then open a pull request describing what worked. Bump the version in both the [portable manifest](plugins/skill-bank/plugin.json) and the [Claude Code manifest](plugins/skill-bank/.claude-plugin/plugin.json) for updates.

## Sync skills to LandBnk

The [sync workflow](.github/workflows/sync-landbnk-skills.yml) runs on every push to Skill Bank's `main` and supports manual runs from that branch. It discovers released skills under `plugins/skill-bank/skills/`, copies the complete tracked plugin bundle to `.agents/skill-bank/` in `LandBnk/LandBnk`, and links each skill into `.agents/skills/`. Keep draft skills in `development/`. Codex loads hooks through the installed plugin. LandBnk's existing `.claude/skills` link also exposes the shared skills to Claude Code.

The workflow opens or updates one draft PR from `codex/skill-bank-sync`. The generated directory and the links listed in its `skills.json` manifest are managed by the sync. Keep LandBnk-specific skills in their own directories under `.agents/skills/`. A name collision with a local directory or link fails the run.

### Enable the workflow

1. Create an organization-owned GitHub App with repository **Contents** and **Pull requests** set to **Read and write**. Install it on only `LandBnk/LandBnk` and generate a private key. [GitHub App authentication](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/trigger-a-workflow#triggering-a-workflow-from-a-workflow)
2. In Skill Bank, create the `landbnk-skill-sync` Actions environment and restrict its deployment branch policy to the branch `main`. Set the environment variable `SKILL_SYNC_APP_CLIENT_ID` and the environment secret `SKILL_SYNC_APP_PRIVATE_KEY` to the app's client ID and full PEM key. [GitHub Actions environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
3. With the workflow on Skill Bank's `main`, run **Sync skills to LandBnk** from the Actions tab. Review the draft PR and its checks in LandBnk.
