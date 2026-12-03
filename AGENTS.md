<!-- bmad:context -->
<!-- Verified 2026-10-17 against 28be0cb. Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## Hermes

Infrastructure-as-code for Nous Research Hermes Agent on an Ubuntu VPS. This checkout is the control plane only. Hermes, the gateway, Docker sandboxes, and Firecrawl run on the VPS. Read `README.md` and the matching page under `docs/` before changing deploy, config, or extensions, and update that page when the workflow changes. Upstream: https://hermes-agent.nousresearch.com/docs/ and https://github.com/NousResearch/hermes-agent.

## Policy

- Never install Hermes, a gateway, or agent sandboxes on this machine. `scripts/deploy.sh` refuses `TARGET_HOST` of `localhost`, `127.0.0.1`, or `::1` unless `ALLOW_LOCAL_TARGET=1`. `make new-login` has the same guard. `skills-push`, `cron-push`, and `make ssh` do not. Do not point them at this machine either.
- Never commit or print secrets. Placeholders belong in `.env.sample` only. Do not paste tokens, keys, or Notion/Discord IDs into docs, commits, issues, or chat.
- Never put API keys in `config/config.yaml.example`. Secrets are filtered from `.env` into VPS `~/.hermes/.env`. `TARGET_*` and `SSH_*` stay on this machine.
- Never set `GATEWAY_ALLOW_ALL_USERS` or `DISCORD_ALLOW_ALL_USERS` to true. Messaging is deny-by-default. Discord stays off unless both `DISCORD_BOT_TOKEN` and `DISCORD_ALLOWED_USERS` are set.
- Hermes and its gateway run on the VPS host (systemd user unit `hermes-gateway`), not in a container. Docker is only for the agent terminal sandbox and Firecrawl/SearXNG. Do not reintroduce a Docker gateway runtime.
- Never run bare `hermes update`. It overwrites the Docker colon-path patch and breaks Telegram sandboxes. Use `make update`.
- Never half-configure Notion. Both `NOTION_API_KEY` and `NOTION_REPORTS_PARENT_PAGE_ID` are required, or Notion stays off.
- The agent sandbox gets `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_DEFAULT_REGION` through `terminal.docker_forward_env` so Hermes can read and write S3. They are the same keys as the S3 snapshot. Do not forward other `AWS_*` names or `S3_*`.
- Do not bake Notion page IDs or other tenant IDs into the repo. They belong in `.env` only.
- Do not run `make deploy`, `full`, `push-config`, `push-artifacts`, `skills-push`, `cron-push`, `update`, `setup-*`, or `s3-snapshot` unless the user asked. Those mutate the VPS. `make health` only when a remote check was asked.
- Never commit, merge, or push to `master`. Branch first, then open a pull request into `master`. Names and recovery are in `CODING_GUIDELINES.md`. Do not create a `develop` branch.
- Never commit or push before the user reviews. Finishing the edit is not approval. A skill that says to commit does not override this. At the end of the work, stop and send three things: a short summary of what changed, simple steps to test it, and one question — feedback, or ok to commit and push? Apply feedback before any commit. Commit and push only after they explicitly say yes. Then do any remaining work they named. When committing, follow `COMMIT_GUIDELINES.md`. Do not commit `skills/**`, `cron/**`, or `artifacts/**` except each `README.md`.
- Never silently fix or discard a pull request review comment, human or bot. For each one, reply in its thread saying whether you acted on it and why. If you acted, name the commit. If the change alters what the pull request does, also update the pull request description.

## Where things are

- Prefer `make` over raw `./scripts/deploy.sh` flags. `make help` lists targets.
- Remote payload is `~/hermes-setup/` (`REMOTE_DIR`). Runtime is `~/.hermes/`.
- Gateway is the systemd user unit `hermes-gateway`, with linger. Logs: `journalctl --user -u hermes-gateway -f` and `~/.hermes/logs/gateway.log`. `make logs` streams that journal from this machine.
- New extension: follow `extensions/README.md`. Add `extensions/<name>/`, an idempotent `scripts/remote/<name>-up.sh`, a `deploy.sh` flag, an `extensions/registry.yaml` entry, `docs/tools/<name>.md`, and keys in `.env.sample` and `config.yaml.example`. Hook `healthcheck.sh` and `hermes-update.sh` if it must survive `hermes update`.
- Skills catalog: `docs/08-skills.md`. Cron troubleshooting: `skills/productivity/cron-job-troubleshooting`. S3 scope: `docs/09-s3-snapshots.md`.

## Running and verifying

- `make lint` is `bash -n` on `scripts/**/*.sh`. `make test` runs pytest through `uv run --no-env-file` only: no `.env`, no SSH, no VPS. Do not run the suite with pip or `python3 -m pytest`. Every pull request push runs both in `.github/workflows/pr-checks.yml` and comments the result on the PR. Do not add deployment, health, Telegram, Docker, SSH, or network tests to that workflow, and do not test `notion_cli.py`. Run both before committing, and extend `tests/` in the same change if a guarded decision changes. Do not weaken or skip these tests to land a feature. `make check-env` only tests that `.env` exists and does not print secrets. See `docs/11-testing.md`.
- `make health` re-applies `scripts/remote/patch-hermes-docker.sh` only if the colon-path marker is missing, using the copy already on the VPS. It does not upload a new patch.
- Timezone comes from `TIMEZONE` in `.env`, default `Asia/Dubai`. Every deploy mode except `health` applies it. Do not hardcode another zone in scripts.

## Conventions that differ from defaults

- The model lives in `config/config.yaml.example` (`model.default`), not `.env`. Do not set `LLM_MODEL`. Do not pin Sonnet.
- A new runtime var must be added to `build_runtime_env` in `scripts/lib/runtime-env.sh`, documented in `docs/03-configuration.md`, and placeholdered in `.env.sample`. Then the user runs `make push-config` and `/new`. Do not forward `TARGET_*`, `SSH_*`, `SKIP_*`, or `PIN_CRON_FORCE`. Runtime env files are mode `600`.
- Bash scripts start with `#!/usr/bin/env bash` and `set -euo pipefail`, source `scripts/lib/common.sh`, and use `log`, `warn`, `die`, `load_dotenv`, and `require_vars`, with a `# shellcheck source=...` comment. Local scripts live in `scripts/`. VPS scripts live in `scripts/remote/` and must be idempotent. The header comment says where the script runs. No narration comments.
- New SSH in scripts uses `BatchMode=yes` and `StrictHostKeyChecking=accept-new`. Do not prompt for passwords. `make ssh` and `make new-login` are interactive and do not set `BatchMode`. `new-login` allows key auth only.
- Makefile targets need a `##` help comment and `.PHONY`.
- Python only where this tree already has it: `scripts/lib/cron_validate.py`, `scripts/lib/pin_decision.py`, `tests/`, `extensions/notion/bin/notion_cli.py`, and `firecrawl/lite/app.py`. No new app framework.
- Separate `USER.md` and `MEMORY.md` entries with a line containing only `§`. `CV.md` is on demand, not injected every turn. Mnemosyne is the memory store. These files are seeds. Push with `make push-artifacts`, then `/new`. That target also syncs the payload, applies timezone, and restarts the gateway.
- A skill is a directory with `SKILL.md` frontmatter `name`, `description`, and `version`. `make skills-push` mirrors custom skills only, prunes remote packages missing locally, and excludes `README.md`. If `S3_BUCKET` is set it also runs an S3 snapshot. `make skills-pull` replaces local `./skills` with `rsync --delete`. Pull only when the VPS is the source of truth. Builtins are not in this tree. A description change updates the folder `README.md` and `docs/08-skills.md`. Long-form genres load `editorial-os`.
- Cron edits go `make cron-pull`, then `cron/jobs.json`, then `make cron-push`. Pull overwrites the local file. Push replaces the remote set. Jobs need a unique `id`, a `name`, and a `schedule` object. The validator does not require unique names. No tokens in `jobs.json`. If `S3_BUCKET` is set, push also snapshots to S3. After a model change, fix `drift_skip` with `make push-config`, not by hand-editing the gateway. The same pin runs on `make deploy` and `make update`. It skips a job that already names a different model. `PIN_CRON_FORCE` in local `.env` is not forwarded. On the VPS, run `PIN_CRON_FORCE=1 bash scripts/remote/pin-cron-models.sh`.
- `SKIP_FIRECRAWL=1`, `SKIP_MNEMOSYNE=1`, and `SKIP_AGENT_REACH=1` apply only to full `make deploy`, not to `make setup-*`. Notion is skipped unless both `NOTION_*` vars are set. `make setup-notion` still syncs the payload and applies timezone when Notion itself is skipped.
- S3 is a one-way mirror of custom skills and `cron/jobs.json` only. Not SQLite, sessions, logs, or secrets. The bucket must already exist and be private. The script does not create it or check that it is private.
- Leave `memory_enabled` and `user_profile_enabled` false so seeds are not double-injected. Web search is SearXNG. Extract is Firecrawl. Do not switch the default `FIRECRAWL_MODE` from `lite` to `full`. Keep Firecrawl and SearXNG bound to `127.0.0.1`.
- Telegram session IDs contain `:`. Preserve `scripts/remote/patch-hermes-docker.sh` on every upgrade path. `make update`, bootstrap, and `make push-config` re-apply it. `make health` re-applies it only if the marker is already missing on the VPS.
- No inbound ports for default Telegram long-poll or Discord Gateway. Both are outbound.
- The `docker` group is root-equivalent. Do not widen `docker_forward_env` without a skill that needs the var inside the sandbox.

## Known pitfalls

- Do not run `hermes doctor --fix` to repair a broken `hermes` command. It can loop the `~/.local/bin/hermes` symlink. `make push-config` relinks it.

<!-- /bmad:context -->

Run `make install-hooks` once per clone. A commit then refuses to proceed unless `make lint` and `make test` pass. Do not use `git commit --no-verify` to skip that gate.
