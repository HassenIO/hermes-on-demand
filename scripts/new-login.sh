#!/usr/bin/env bash
# Save a website login in the Hermes vault on the VPS (interactive `hermes vault add`).
# Local control plane only. The password is typed into the remote masked prompt;
# it never touches this machine's disk, .env, or the command line.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=lib/common.sh
source "$ROOT/scripts/lib/common.sh"
# shellcheck source=lib/runtime-env.sh
source "$ROOT/scripts/lib/runtime-env.sh"

load_dotenv "$ROOT/.env"
require_vars TARGET_HOST TARGET_USER
refuse_local_target

[[ -t 0 && -t 1 ]] || die "new-login needs an interactive terminal (masked password prompt)"

SSH_PORT="${SSH_PORT:-22}"
# Interactive like `make ssh`: no BatchMode, so a key passphrase can be typed.
# Key auth only, so it never falls back to a server password prompt.
SSH_OPTS=(-t -o PreferredAuthentications=publickey -o StrictHostKeyChecking=accept-new -p "$SSH_PORT")
if [[ -n "${SSH_IDENTITY_FILE:-}" ]]; then
  SSH_OPTS+=(-i "$SSH_IDENTITY_FILE")
fi

log "hermes vault add on ${TARGET_USER}@${TARGET_HOST}"
ssh "${SSH_OPTS[@]}" "${TARGET_USER}@${TARGET_HOST}" \
  'PATH="$HOME/.local/bin:$PATH" hermes vault add'
