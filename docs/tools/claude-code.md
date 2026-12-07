# Pi

Hermes hands coding work (clone, edit, review, refactor) to the Pi CLI through the `pi` skill. The skill runs `pi --print` with the terminal tool. With the Docker backend that means `pi` runs **inside the agent sandbox**, not on the VPS host.

This replaced the bundled Claude Code skill. `claude` is not in the image.

## Pieces

| Piece | Where |
|-------|-------|
| CLI (pinned `PI_VERSION`) | `extensions/agent-reach/docker/Dockerfile` → image `hermes-terminal:agent-reach` |
| Auth and sessions | VPS `~/.hermes/pi-agent/`, mounted at `/root/.pi/agent`, with `PI_CODING_AGENT_DIR=/root/.pi/agent` |
| Skill | `extensions/agent-reach/pi/SKILL.md`, installed by `scripts/remote/agent-reach-up.sh` |

Chat stays on Hermes `xai-oauth`. Pi has its own xAI login. Do not set `XAI_API_KEY`. Do not copy `~/.hermes/auth.json` into the Pi directory.

## Setup

1. Rebuild the sandbox image: `make setup-agent-reach`.
2. Push config: `make push-config`, then `/new` in Telegram.
3. Log in once, on the VPS, into the host directory. `pi` is not installed on the host, so the login is a one-off container. A gateway restart does not delete that directory.

```bash
mkdir -p ~/.hermes/pi-agent
chmod 700 ~/.hermes/pi-agent
docker run --rm -it \
  -v "$HOME/.hermes/pi-agent:/root/.pi/agent" \
  -e PI_CODING_AGENT_DIR=/root/.pi/agent \
  hermes-terminal:agent-reach \
  pi auth login xai --no-browser
```

Approve the printed URL with the same SuperGrok or X Premium+ account. Pi stores the refresh token in `~/.hermes/pi-agent/auth.json` and refreshes the access token itself. Log in again only if xAI revokes that refresh token.

Do not run the login without the mount. That writes the token into the container layer, and the next sandbox will not see it.

## Verify

Ask the bot: "Use pi to run `pi --version` and tell me the result." Then try a small task, for example summarizing a public repo's README.

## Limits

- **Resources.** `container_memory: 1280` fits one agent with its install, build, and tests. `timeout: 180` caps foreground commands only; run long agents in the background, as the [factory](factory.md) skill does.
- **Usage.** Coding runs count against the xAI subscription, same family as chat, separate token store.
- **Exposure.** Anything in the sandbox can read `~/.pi/agent`. The directory is mode 700 on the host.
- **GitHub.** `GITHUB_TOKEN`, if set, is already forwarded, so `gh` and `git push` work from the sandbox.
- **Customization.** Pi skills and extensions belong in `~/.hermes/pi-agent` if you want them in every sandbox. This repo does not copy a laptop Pi config.
