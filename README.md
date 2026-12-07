# Skill Bank

Reusable skills for Seven12. Browse the catalog below to find a workflow, the account it needs, and how to use it.

| Skill | Use it when | Account |
| --- | --- | --- |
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

To install TSVG, use `tsvg@skill-bank` in the install command for your tool. The plugin includes the CLI, templates, and both explainer skills. It is sourced from [upstream TSVG](https://github.com/Panth977/tsvg/tree/d5828f94c1ef3cf2e34f0f10feb021e643e6ee7a).

For Scribe, connect Linear and try asking, “What have we already decided about saved searches?” In Codex, you can also select Scribe from the skill picker. [Linear MCP setup](https://linear.app/docs/mcp)

## Contribute a skill

1. Create `plugins/<name>/plugin.json` with the plugin's name, version and description. The [Scribe manifest](plugins/scribe/plugin.json) is a working example.
2. Put the workflow in `plugins/<name>/skills/<name>/SKILL.md`. Give it a frontmatter `name` and a `description` that explains when it should activate. Include any referenced guides, templates or assets in the same skill directory.
3. Add the plugin to the [Codex marketplace](.agents/plugins/marketplace.json), the [Claude Code marketplace](.claude-plugin/marketplace.json), and the table above. Name the account or service, if any, that members will need.
4. From the repository root, try `codex plugin marketplace add .` and install the new entry by its `name@skill-bank`. Exercise a representative request, then open a pull request describing what worked. For updates, bump the plugin version and describe the change.
