# Skill Bank

Reusable skills for Seven12. Browse the catalog below to find a workflow, the account it needs, and how to use it.

| Skill | Use it when | Account |
| --- | --- | --- |
| [Setup](plugins/setup/skills/setup/SKILL.md) | Set up a fresh clone, verify the standard development workflow, and see what still needs configuring. | Depends on the repository and platform |
| [Scribe](plugins/scribe/skills/scribe/SKILL.md) | A product discussion raises a feature request, bug, research question or decision that belongs in Linear. Scribe finds prior work and asks before changing an existing record. | Your own Seven12 Linear account |
| [Create PR](plugins/create-pr/skills/create-pr/SKILL.md) | Open a GitHub PR with a narrated inline video and attach the PR to its Linear issue. | GitHub CLI v2.99.0+, Linear, the TSVG plugin, FFmpeg, and a TSVG or system voice |
| [TSVG](plugins/tsvg/skills/tsvg/SKILL.md) | Create and edit narrated TSVG videos using the style catalog, Tech Explainer or Codebase Explainer. | Node.js and Chrome. FFmpeg and Kokoro are used for local narration. |

## Install a skill

For a team-managed rollout, a workspace admin can import `LandBnk/skill-bank` in **Admin → Plugins → Add → Import marketplace**, using the repository root and the `main` branch. Set installation for the intended roles and enable each skill's required apps. Members sign in to those apps with their own accounts. [Workspace import guide](https://learn.chatgpt.com/docs/enterprise/plugin-management)

To install Create PR, use the commands for your tool. You’ll need Git access to the private `LandBnk/skill-bank` repository.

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

To install Setup, use `setup@skill-bank`. After cloning a repository, open the new checkout and run `$setup` in Codex or `/setup:setup` in Claude Code. Name the app or platform if you need a different target from the repo's default. Setup activates the bundled Caveman chat style on each run. Say `stop caveman` to switch back to normal prose.

To install TSVG, use `tsvg@skill-bank` in the install command for your tool. The plugin includes the CLI, templates, and both explainer skills. It is sourced from [upstream TSVG](https://github.com/Panth977/tsvg/tree/d5828f94c1ef3cf2e34f0f10feb021e643e6ee7a).

For Scribe, connect Linear and try asking, “What have we already decided about saved searches?” In Codex, you can also select Scribe from the skill picker. [Linear MCP setup](https://linear.app/docs/mcp)

## Contribute a skill

1. Create `plugins/<name>/plugin.json` with the plugin's name, version and description. The [Scribe manifest](plugins/scribe/plugin.json) is a working example.
2. Put the workflow in `plugins/<name>/skills/<name>/SKILL.md`. Give it a frontmatter `name` and a `description` that explains when it should activate. Include any referenced guides, templates or assets in the same skill directory.
3. Add the plugin to the [Codex marketplace](.agents/plugins/marketplace.json), the [Claude Code marketplace](.claude-plugin/marketplace.json), and the table above. Name the account or service, if any, that members will need.
4. From the repository root, try `codex plugin marketplace add .` and install the new entry by its `name@skill-bank`. Exercise a representative request, then open a pull request describing what worked. For updates, bump the plugin version and describe the change.

## Sync skills to LandBnk

The [sync workflow](.github/workflows/sync-landbnk-skills.yml) runs on every push to Skill Bank's `main` and supports manual runs from that branch. It finds skills at `plugins/<plugin>/skills/<skill>/SKILL.md`, copies their tracked plugin bundles to `.agents/skill-bank/` in `LandBnk/LandBnk`, and links each skill into `.agents/skills/`. Keeping plugin bundles together preserves relative paths to assets and tools such as the TSVG CLI. LandBnk's existing `.claude/skills` link also exposes the shared skills to Claude Code.

The workflow opens or updates one draft PR from `codex/skill-bank-sync`. The generated directory and the links listed in its `skills.json` manifest are managed by the sync. Keep LandBnk-specific skills in their own directories under `.agents/skills/`. A name collision with a local directory or link fails the run.

### Enable the workflow

1. Create an organization-owned GitHub App with repository **Contents** and **Pull requests** set to **Read and write**. Install it on only `LandBnk/LandBnk` and generate a private key. [GitHub App authentication](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/trigger-a-workflow#triggering-a-workflow-from-a-workflow)
2. In Skill Bank, create the `landbnk-skill-sync` Actions environment and restrict its deployment branch policy to the branch `main`. Set the environment variable `SKILL_SYNC_APP_CLIENT_ID` and the environment secret `SKILL_SYNC_APP_PRIVATE_KEY` to the app's client ID and full PEM key. [GitHub Actions environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
3. With the workflow on Skill Bank's `main`, run **Sync skills to LandBnk** from the Actions tab. Review the draft PR and its checks in LandBnk.
