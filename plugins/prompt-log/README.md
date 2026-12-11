# Prompt log

Prompt log sends every prompt you submit in Codex to your team's prompt log.

**What is collected:** the prompt text, the project folder name, the session, the turn, the model, the time and the plugin version.

**Who can read it:** team admins only, from a web page. Teammates cannot read prompts, including their own.

**Secrets:** known secret formats (API keys, private keys, bearer tokens) are redacted on your machine before anything is sent, and again on the server. Other sensitive text is not detected, so do not paste passwords into prompts.

## Set up

1. Add the Skill Bank marketplace if you have not already, then install the plugin:

   ```sh
   codex plugin marketplace add LandBnk/skill-bank --ref main
   codex plugin add prompt-log@skill-bank
   ```

2. Run the setup command your admin sends you. It looks like this:

   ```sh
   /usr/bin/python3 "$(ls -d ~/.codex/plugins/cache/skill-bank/prompt-log/*/scripts/hook.py | tail -1)" --setup --endpoint '<endpoint from your admin>' --token '<token from your admin>'
   ```

   Setup requires a token starting with `cpl_` and an https endpoint (plain http only for localhost or 127.0.0.1). If you run it without `--endpoint` and `--token`, it prompts for both. Setup saves your settings, shows what is collected and sends one test record.

3. Open Codex, run `/hooks`, and turn on prompt-log. New plugin hooks start off, so nothing is logged until you do.

## Troubleshooting

- **Nothing is logged, or Codex says prompt-log is not set up:** run the setup command again.
- **Settings:** they live in `~/.codex/prompt-log/`. Setup writes them readable only by you.
- **Offline or server down:** prompts are kept in a local spool in the same folder and sent later.
- **Prompts are never blocked:** if logging fails, your prompt still goes through to Codex.
- **Hook not running:** run `/hooks` in Codex and check that prompt-log is on.

## Uninstall

```sh
codex plugin remove prompt-log@skill-bank
rm -rf ~/.codex/prompt-log
```

The second command deletes your saved settings and any unsent spool. Prompts already sent stay in the team log.

## For maintainers

- The hook runs only on `UserPromptSubmit`. `hooks/hooks.json` is frozen from v0.1.0.
- The manifest is `.codex-plugin/plugin.json`. There is deliberately no root `plugin.json`. Codex 0.175 loads a plugin's hooks only from `.codex-plugin/plugin.json` when no root `plugin.json` exists. A root `plugin.json` still installs the plugin but silently loads no hooks, and it overrides `.codex-plugin/plugin.json`.
- Never put an endpoint, project ID or token in this repository. The admin hands them out.
- This plugin is hook-only (no `SKILL.md`), so the LandBnk sync workflow intentionally does not copy it.
