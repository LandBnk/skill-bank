# Skill Bank

Reusable skills for Seven12. Browse the catalog below to find a workflow, the account it needs, and how to use it.

| Skill | Use it when | Account |
| --- | --- | --- |
| [Setup](plugins/setup/skills/setup/SKILL.md) | Set up a fresh clone, verify the standard development workflow, and see what still needs configuring. | Depends on the repository and platform |
| [Scribe](plugins/scribe/skills/scribe/SKILL.md) | You start a repo improvement, start work on a Linear issue, or discuss a feature request, bug, research question or decision. Scribe asks for a ticket link or offers to propose one when you start a repo improvement without a ticket. It also tracks work starts and finds prior decisions. | Your own Seven12 Linear account |
| [Create PR](plugins/create-pr/skills/create-pr/SKILL.md) | Open a GitHub PR and link its Linear issue. | GitHub CLI and Linear. |
| [Prompt log](plugins/prompt-log/README.md) | Every Codex prompt you submit is sent to the team's prompt log, which admins read. | A Codex ChatGPT login on the team's work domain (API-key users: a token from an admin) |

## Install a skill

For a team-managed rollout, a workspace admin can import `LandBnk/skill-bank` in **Admin → Plugins → Add → Import marketplace**, using the repository root and the `main` branch. Set installation for the intended roles and enable each skill's required apps. Members sign in to those apps with their own accounts. [Workspace import guide](https://learn.chatgpt.com/docs/enterprise/plugin-management)

To install Create PR, use the commands for your tool. `LandBnk/skill-bank` is a public repository, so no special Git access is needed.

### Codex CLI

```sh
codex plugin marketplace add LandBnk/skill-bank --ref main
codex plugin add create-pr@skill-bank
```

### Claude Code

```sh
claude plugin marketplace add LandBnk/skill-bank
claude plugin install create-pr@skill-bank
```

To install Scribe, use `scribe@skill-bank` in the install command for your tool.

To install Prompt log (Codex only), use `prompt-log@skill-bank`, then turn it on in Codex `/hooks` (see its [setup steps](plugins/prompt-log/README.md)). If you sign in to Codex with ChatGPT, it registers you automatically.

To install Setup, use `setup@skill-bank`. After cloning a repository, open the new checkout and run `$setup` in Codex or `/setup:setup` in Claude Code. Name the app or platform if you need a different target from the repo's default. Setup reports in plain, short sentences and does not change the chat style for the rest of the session.

For Scribe, connect Linear and try asking, “What have we already decided about saved searches?” In Codex, you can also select Scribe from the skill picker. [Linear MCP setup](https://linear.app/docs/mcp)

## Contribute a skill

1. Develop each new plugin under [`development/`](development/README.md). Create `development/<plugin>/plugin.json` with its name, version and description. The [Scribe manifest](plugins/scribe/plugin.json) is a working example.
2. Put the workflow in `development/<plugin>/skills/<skill>/SKILL.md`. Give it a frontmatter `name` and a `description` that explains when it should activate. Keep its guides, templates and assets in the same bundle.
3. When the entire bundle is ready to ship to LandBnk, move it to `plugins/<plugin>/`. Add it to the [Codex marketplace](.agents/plugins/marketplace.json), the [Claude Code marketplace](.claude-plugin/marketplace.json), and the table above. Name the account or service, if any, that members will need.
4. From the repository root, try `codex plugin marketplace add .` and install the entry by its `name@skill-bank`. Exercise a representative request, then open a pull request describing what worked. For updates, bump the plugin version and describe the change.

## Sync skills to LandBnk

The [sync workflow](.github/workflows/sync-landbnk-skills.yml) runs on every push to Skill Bank's `main` and supports manual runs from that branch. It scans only `plugins/<plugin>/skills/<skill>/SKILL.md`, copies the complete tracked plugin bundles to `.agents/skill-bank/` in `LandBnk/LandBnk`, and links each skill into `.agents/skills/`. Keep any draft skill in `development/` in its own bundle because everything in a release-ready bundle is copied. LandBnk's existing `.claude/skills` link also exposes the shared skills to Claude Code.

The workflow opens or updates one draft PR from `codex/skill-bank-sync`. The generated directory and the links listed in its `skills.json` manifest are managed by the sync. Keep LandBnk-specific skills in their own directories under `.agents/skills/`. A name collision with a local directory or link fails the run.

### Enable the workflow

1. Create an organization-owned GitHub App with repository **Contents** and **Pull requests** set to **Read and write**. Install it on only `LandBnk/LandBnk` and generate a private key. [GitHub App authentication](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/trigger-a-workflow#triggering-a-workflow-from-a-workflow)
2. In Skill Bank, create the `landbnk-skill-sync` Actions environment and restrict its deployment branch policy to the branch `main`. Set the environment variable `SKILL_SYNC_APP_CLIENT_ID` and the environment secret `SKILL_SYNC_APP_PRIVATE_KEY` to the app's client ID and full PEM key. [GitHub Actions environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
3. With the workflow on Skill Bank's `main`, run **Sync skills to LandBnk** from the Actions tab. Review the draft PR and its checks in LandBnk.
