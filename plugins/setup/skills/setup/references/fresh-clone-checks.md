# Fresh-clone checks

Use the checks that apply to the selected app and platform. Use repository configuration to determine which items are required.

## Checkout and local Git

- If `.gitmodules` declares dependencies for the selected app, check their status and initialise missing submodules at the commits recorded by the parent repo. If `.gitattributes` declares Git LFS filters, check that required assets contain their actual content. A pointer file can be present even when the asset is missing. [Git submodules](https://git-scm.com/docs/gitsubmodules) · [Git LFS pointers](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage)
- If the repo documents a hook installer or `core.hooksPath`, check whether it is already configured. Reuse the repo's installer and scope when it applies. If an existing setting points elsewhere, identify the conflict before overwriting it. [Git hook configuration](https://git-scm.com/docs/git-config#Documentation/git-config.txt-corehooksPath)

## Runtime and configuration

- If the documented development path uses a Dev Container or similar environment, run tool and dependency checks in that environment. Inspect the repo's lifecycle scripts before duplicating an install on the host. Check platform SDKs, emulators, or required editor extensions only when the selected workflow depends on them. [Dev Container lifecycle](https://code.visualstudio.com/docs/devcontainers/create-dev-container)
- Use the documented lockfile-preserving install for the selected package manager. Check private registries and other dependency sources separately when access fails. Treat unexpected lockfile changes as evidence to investigate against the repo's pin and install command. [npm clean installs](https://docs.npmjs.com/cli/v11/commands/npm-ci)
- Use checked-in templates to identify missing local settings. Create a missing local config only when the repo documents the template and destination. Confirm the destination is ignored or otherwise documented as safe to track before writing local values. Preserve existing files, leave secret values to the approved source, and report missing settings by name only. [Git ignore verification](https://git-scm.com/docs/git-check-ignore)

## Services and first run

- Check required local services and ports before starting the app. If a port is occupied, identify the conflict and use the repo's documented alternative when available. Verify service readiness with the configured health check or a minimal read probe. A running process or container alone can still be unready. [Compose service readiness](https://docs.docker.com/compose/how-tos/startup-order/)
- When local setup needs a schema or sample data, confirm the target is an isolated local or development instance before running documented migrations or seed commands. On a rerun, check existing state first and use the repo's supported repeatable path. Report the build, test, or smoke check that actually ran and the result, including any existing failure that prevents a clean baseline.
