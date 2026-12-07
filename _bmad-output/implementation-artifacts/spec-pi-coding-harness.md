---
title: 'Replace the Claude Code coding harness with Pi on Grok 4.7'
type: 'feature'
created: '2026-12-03'
status: 'in-progress'
route: 'dispatch'
baseline_commit: '5fdbaa9cc71a83b9da353a75b431364bddb63eea'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Hermes delegates coding to the bundled `claude-code` skill, which runs `claude -p` inside the agent sandbox. That path needs a Claude subscription token. Chat already uses Grok 4.7 on the VPS xAI OAuth login. Coding should use Pi on that same model, not Claude.

**Approach:** Install a pinned Pi CLI in the Agent-Reach sandbox image, point it at `xai/grok-4.7` with thinking `medium`, and teach Hermes to call `pi --print` instead of `claude -p`. Remove the Claude CLI, token forward, and `/root/.claude` mount. Do not add `XAI_API_KEY`. Do not change the chat model.

**Decisions:** Every path that implemented Claude Code switches to Pi, including factory. Pi is the harness because it can be customized later. This change does not copy laptop Pi skills or extensions. Unrelated Claude prompting links in the content-generation notes stay. The factory skill body is gitignored and not in this tree; docs and catalog change now, and the skill body changes only when those files are present. Do not keep the Claude CLI as a fallback. Login is one device-code `pi auth login xai --no-browser`, done by the operator, into host `~/.hermes/pi-agent`. That directory is the credential store. A Hermes or gateway restart, an image rebuild, and `make update` must not delete it or force another login. Access-token refresh is Pi's job. A new login is only needed if xAI revokes the refresh token. After the files are reviewed, apply on the VPS with `make setup-agent-reach` and `make push-config`. Do not run the login from this machine.

## Boundaries & Constraints

**Always:** Pi runs in the sandbox, not on the VPS host. Model is `grok-4.7`, provider `xai`, thinking `medium`, matching chat effort. Credentials stay out of git and out of `.env`. The published chat model stays `xai-oauth` / `grok-4.7` / `medium`. A custom skill in this repo, installed by `agent-reach-up.sh`, is what Hermes loads. `make update` must keep that skill and drop the bundled `claude-code` skill again, because upstream reseeds it. Sessions and Pi auth live on host `~/.hermes/pi-agent`, mounted at `/root/.pi/agent` for every sandbox. The up script creates that directory if missing, mode 700, and never replaces an existing `auth.json`.

**Never:** Do not set `XAI_API_KEY` or `LLM_MODEL`. Do not copy tokens into `config.yaml.example`, docs, or commits. Do not reuse `~/.hermes/auth.json` as Pi's `auth.json` — the stores are different and there is no documented import. Do not opt out of every bundled skill. Do not run `make deploy` or `make update`. Do not run the Pi login. Do not commit `skills/**` except each `README.md`. Do not invent a factory skill body that is not on disk. Do not leave a Claude CLI, token forward, or Claude session mount in the published contract. Do not store Pi auth only inside the container layer.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Published terminal config | `config/config.yaml.example` | No `CLAUDE_CODE_OAUTH_TOKEN`, no `CLAUDE_CONFIG_DIR`, no `claude-code` volume. Pi agent dir is mounted and `PI_CODING_AGENT_DIR` points at it | N/A |
| Runtime env | `CLAUDE_CODE_OAUTH_TOKEN` set or unset in the operator env | The name is not written to the VPS runtime env | N/A |
| Image | Agent-Reach Dockerfile | Installs pinned `@earendil-works/pi-coding-agent`, does not install `@anthropic-ai/claude-code` | N/A |
| Bundled skill | `agent-reach-up.sh` after a Hermes update reseed | `~/.hermes/skills/autonomous-ai-agents/claude-code` is absent; the Pi skill is present | Warn if the Pi skill source is missing; do not leave Claude as the only coding skill |
| Pi auth missing | Sandbox has `pi` but no host `auth.json` | Docs give the one-time login command into `~/.hermes/pi-agent`. Chat OAuth is untouched. Coding fails closed until that file exists | N/A |
| Gateway restart | Host `~/.hermes/pi-agent/auth.json` already present | The file is still there after gateway restart, image rebuild, and `agent-reach-up.sh`. No new login | N/A |

</frozen-after-approval>

## Code Map

- `extensions/agent-reach/docker/Dockerfile:55-60` — Claude npm install. Replace with pinned `@earendil-works/pi-coding-agent@1.7.0`. Do not add a second image tag. Agent-Reach stays the default sandbox image.
- `config/config.yaml.example:25-61` — drop Claude forward, `CLAUDE_CONFIG_DIR`, and `/root/.hermes/claude-code:/root/.claude`. Add mount `/root/.hermes/pi-agent:/root/.pi/agent` and `PI_CODING_AGENT_DIR=/root/.pi/agent`. Keep factory state mount, AWS forwards, and `container_memory: 1280`.
- `scripts/lib/runtime-env.sh:146-147` — stop emitting `CLAUDE_CODE_OAUTH_TOKEN`. Do not emit `XAI_API_KEY`.
- `scripts/remote/agent-reach-up.sh` — image smoke should require `pi --version` and not `claude`. Install the Pi skill. Remove the bundled `claude-code` skill directory if present. Create `~/.hermes/pi-agent` mode 700 if missing; never delete it or overwrite `auth.json`. Idempotent. `scripts/remote/hermes-update.sh:59-63` already reruns this script, so do not add a second hook.
- `extensions/agent-reach/` — new committed `SKILL.md` for the Pi delegate (not under gitignored `skills/**`). Skill tells Hermes to run `pi --print --model xai/grok-4.7:medium` in the sandbox, with `--session-id` for resume. No PTY path.
- `docs/tools/claude-code.md`, `docs/tools/factory.md`, `docs/tools/README.md`, `docs/03-configuration.md`, `docs/08-skills.md`, `.env.sample` Claude block, `skills/software-development/README.md` — replace every Claude-as-harness instruction with Pi. Keep chat Grok docs. Leave the content-generation Claude prompting links. If `skills/software-development/factory/` is present, switch its agent command from `claude -p` to `pi --print`; do not create that skill from scratch.
- `tests/test_config_invariants.py:124-132`, `tests/test_runtime_env.py:206-210` — lock the mount and the absent Claude token. Do not weaken other invariants.
- Do not change `model.provider` in remote scripts. Do not change Firecrawl, Notion, Mnemosyne, or cron pin behavior.

## Tasks & Acceptance

**Execution:**
- [x] `extensions/agent-reach/docker/Dockerfile` — install pinned Pi, remove Claude CLI — sandbox coding binary
- [x] `extensions/agent-reach/` Pi `SKILL.md` and `scripts/remote/agent-reach-up.sh` — install the skill and delete bundled `claude-code` on each image refresh — Hermes must not keep the old harness after `make update`
- [x] `config/config.yaml.example`, `scripts/lib/runtime-env.sh`, `.env.sample` — Pi mount and env; drop Claude token plumbing — published contract
- [x] `docs/tools/claude-code.md`, `docs/tools/factory.md`, and the catalog pages — document Pi as the only coding harness, including factory — operators follow these pages
- [x] `tests/test_config_invariants.py`, `tests/test_runtime_env.py` — lock the matrix rows — stops a later edit restoring Claude
- [ ] VPS apply — after the files pass `make lint` and `make test`, run `make setup-agent-reach` and `make push-config` — puts Pi on the host and restarts the gateway. Do not run the login.

**Acceptance Criteria:**
- Given the example config and runtime-env filter, when tests run, then Claude token, Claude config dir, and Claude volume are absent, and the Pi agent dir mount is present.
- Given `agent-reach-up.sh`, when it finishes on a host that already had the bundled skill, then that skill directory is gone and the Pi skill file is installed.
- Given host `~/.hermes/pi-agent/auth.json` exists, when the gateway restarts or `agent-reach-up.sh` runs again, then that file is unchanged and no login is required.
- Given the files pass lint and test, when apply runs, then the VPS image has `pi` and not `claude`, and the config mount is the host Pi dir. The operator still runs the one-time login. No secret is in the git diff.

## Implementation Notes

- Pinned `@earendil-works/pi-coding-agent@1.7.0`. The image upgrades Node to 22.19.0 only when the base image is older, because Pi requires that.
- `make lint` and `make test` passed (123 tests).
- Factory skill body is not in this tree, so it was not rewritten. Docs now say the agent command is `pi --print`.
- VPS apply did not run. SSH to the target host was rejected. Login was not run.

## Spec Change Log

## Review Triage Log

## Design Notes

Hermes `xai-oauth` in `~/.hermes/auth.json` is not Pi's credential file. Pi's xAI login is its own device-code OAuth (`type: oauth` under provider `xai` in `~/.pi/agent/auth.json`). Laptop Pi 1.7.0 already uses `xai` / `grok-4.7` / `medium`. The sandbox should match that, not Hermes's provider id `xai-oauth`.

Print mode is the Claude `-p` equivalent: `pi --print --model xai/grok-4.7:medium`. Resume with `--session-id`, stored under the mounted agent dir. Do not mount the laptop `~/.pi/agent` into the image build.

`pi` is installed in the image, not on the VPS host. The one-time login must write into the host directory, so the documented command is a one-off container with that directory mounted, not a login whose home is the container layer. Gateway restart does not recreate that host directory.

## Verification

**Commands:**
- `make lint` — expected: `bash -n` clean
- `make test` — expected: pytest via `uv run --no-env-file` passes, including the new invariants

**Manual checks (if no CLI):**
- Diff has no token and no `XAI_API_KEY`. Apply is a later command, not a committed secret.
