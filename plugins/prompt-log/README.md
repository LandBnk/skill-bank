# Prompt log

Prompt log sends every prompt you submit in Codex to your team's prompt log.

**Who you are:** if you are signed in to Codex with ChatGPT, your first prompt registers you with the team log under the name and email of that login. To do that, the plugin sends the ID token Codex saved at login (in `~/.codex/auth.json`) to the team server once. It never reads or sends your access or refresh token. A message in Codex confirms when you are registered.

**What is collected:** the prompt text, the project folder name, the session, the turn, the model, the time and the plugin version. When it registers, it also sends your computer's name, so admins can tell your devices apart.

**If someone else uses your login:** when a new device registers under your name, prompt-log tells you on your other devices. If that wasn't you, tell a team admin. They can remove that device. Then sign out of ChatGPT on all devices, so a copied login can't be renewed.

**Who can read it:** team admins only, from a web page. Teammates cannot read prompts, including their own.

**Secrets:** known secret formats (API keys, private keys, bearer tokens) are redacted on your machine before anything is sent, and again on the server. Other sensitive text is not detected, so do not paste passwords into prompts.

## Set up

1. Add the Skill Bank marketplace if you have not already, then install the plugin:

   ```sh
   codex plugin marketplace add LandBnk/skill-bank --ref main
   codex plugin add prompt-log@skill-bank
   ```

2. Open Codex, run `/hooks`, and turn on prompt-log. New plugin hooks start off, so nothing is logged until you do.

That's all if you sign in to Codex with ChatGPT. Only a work account on the team's domain is accepted.

### Using Codex with an API key

There is no ChatGPT login to register you from, so ask a team admin for a token and run the setup command they send. It looks like this:

   ```sh
   /usr/bin/python3 "$(ls -d ~/.codex/plugins/cache/skill-bank/prompt-log/*/scripts/hook.py | tail -1)" --setup --endpoint '<endpoint from your admin>' --token '<token from your admin>'
   ```

   Setup requires a token starting with `cpl_` and an https endpoint (plain http only for localhost or 127.0.0.1). If you run it without `--endpoint` and `--token`, it prompts for both. Setup saves your settings, shows what is collected and sends one test record.

## Troubleshooting

- **Codex says it could not find a ChatGPT login:** sign in to Codex with ChatGPT, or use the API-key setup above.
- **Codex says your account is not accepted:** only accounts on the team's work domain can register. Ask a team admin.
- **Codex says it could not register this computer:** your saved Codex login is too old, or an admin removed this device. Run `codex logout`, then `codex login`. Your prompts are kept locally and sent once it registers.
- **Registration waits:** Codex renews its saved login every few days. If the saved one is too old, your prompts are kept in the local spool and sent once registration succeeds (the plugin retries every 10 minutes).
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
- The only server value in this repository is `DEFAULT_ENDPOINT` in `scripts/hook.py`, the public ingest URL, filled in at deploy. Never put a project ID or token here. Enrollment (`/api/enroll`) accepts only verified Codex logins on the team's domain, so the endpoint being public is safe.
- This plugin is hook-only (no `SKILL.md`), so the LandBnk sync workflow intentionally does not copy it.
