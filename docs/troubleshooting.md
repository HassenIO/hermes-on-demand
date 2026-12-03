# Troubleshooting

## Deploy: SSH fails

```
Permission denied (publickey,password).
```

`make ssh` can succeed and `make push-config` (and every other deploy target) can still fail. They do not log in the same way.

`make ssh` is interactive. It can ask for a key passphrase or a password. Deploy, `make push-config`, `make logs`, and `make health` use `BatchMode=yes`. They cannot prompt. There is no `ssh-askpass` on this machine, so a locked key is not unlocked for them. SSH offers the public key, the VPS accepts it, the signature is never sent, and the login fails.

Unlock the key in the same terminal, then prove a non-interactive login before you deploy:

```bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519          # or SSH_IDENTITY_FILE from .env
ssh-add -l                         # must list that key, not "The agent has no identities"
ssh -o BatchMode=yes "$TARGET_USER@$TARGET_HOST" true
make push-config
```

`ssh-add` asks for the passphrase once. The `ssh` line must print nothing and exit 0. If that fails, deploy will fail too.

The agent lives in that shell. A new terminal does not have it unless you start the agent there again, or your desktop already exported `SSH_AUTH_SOCK`.

If `ssh-add -l` shows the key and BatchMode still fails, the VPS does not trust that public key. `make ssh`, then confirm the matching `.pub` line is in `~/.ssh/authorized_keys` for `TARGET_USER` (not `~/authorized_keys`). `~/.ssh` must be mode `700` and `authorized_keys` mode `600`, owned by that user.

Also check `TARGET_USER`, `TARGET_HOST`, and `SSH_IDENTITY_FILE` if the key is not the default `~/.ssh/id_ed25519`.

## Deploy: sudo password required

Bootstrap needs passwordless sudo for apt/Docker/linger, or a one-time interactive fix:

```bash
ssh "$TARGET_USER@$TARGET_HOST"
sudo apt update
# finish any docker install prompts
sudo loginctl enable-linger "$USER"
```

Then from the local machine: `./scripts/deploy.sh` or `--health`.

## `hermes: command not found` on VPS

```bash
export PATH="$HOME/.local/bin:$PATH"
# or re-login after install
source ~/.bashrc
hermes doctor
```

## Gateway refuses to start: container hermes exists

Deploy, bootstrap, and health refuse the host gateway while a container named `hermes` exists. It is the removed Docker gateway runtime, and two gateways would share one `state.db`. Follow [Leaving the old Docker gateway runtime](02-deploy.md#leaving-the-old-docker-gateway-runtime), then re-run `make deploy`.

Read `~/.hermes/logs/gateway.log` and `errors.log`, or `journalctl --user -u hermes-gateway -f`, for gateway errors. From the local machine, `make logs` streams the same journal.

## Gateway running but bot silent

1. Token correct? Regenerate via BotFather if unsure  
2. Your numeric id in `TELEGRAM_ALLOWED_USERS`?  
3. `hermes gateway status` and `journalctl --user -u hermes-gateway -f`  
4. Re-push env: `./scripts/deploy.sh --config-only`  
5. Official: re-run platform setup only if needed — we prefer file-based config

## Bot works in DM, not in groups

See [Telegram — groups](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/telegram):

1. BotFather Group Privacy / admin  
2. Remove and re-add bot after privacy change  
3. Group allowlists  
4. `require_mention` settings  

## Model / empty replies

```bash
hermes doctor
hermes config get model
# model should be grok-4.7 with provider xai-oauth
# reasoning_effort should be medium
```

- OAuth expired or revoked? Log in again: `hermes auth add xai-oauth --no-browser`. Open the printed URL. No SSH tunnel.
- Browser login works but chat returns HTTP 403? xAI blocked that subscription tier from OAuth. Say so before switching to an API key.
- Model id exact: `grok-4.7` (not `grok-4.7-latest`, and not the OpenRouter `x-ai/grok-4.7` form)
- Cron still on another model? On the VPS, after config push: `PIN_CRON_FORCE=1 bash scripts/remote/pin-cron-models.sh`
- Embeddings failing instead? Those use OpenRouter: check `OPENROUTER_API_KEY` in `~/.hermes/.env`

## Browser logins: vault `Permission denied`

Hermes cannot show a masked password prompt from Telegram or Discord, so save site logins from the local machine with `make new-login`.
It runs `hermes vault add` on the VPS as the same user the gateway runs as. Type the email and password into its masked prompt; they never land on this machine.

```bash
make new-login
```

On the VPS directly:

```bash
hermes vault add
hermes vault list
```

If the gateway reports `Permission denied` on `~/.hermes/vault/vault.json.enc`, the vault files belong to another user (left over from the old Docker runtime). Give them back, then reply in the thread:

```bash
sudo chown "$(id -u):$(id -g)" ~/.hermes/vault/vault.json.enc ~/.hermes/vault/vault.key
```

## Docker terminal failures

```bash
docker info
groups   # should include docker (re-login after group add)
hermes config get terminal.backend   # docker
```

### `too many colons` / exit 125 on `docker run`

Telegram session IDs contain `:`. Without our patch, Hermes uses them as host paths in `-v` and Docker fails.

```bash
# From the local machine:
./scripts/deploy.sh --health          # re-applies patch if missing
# Or on VPS:
bash ~/hermes-setup/scripts/remote/patch-hermes-docker.sh
hermes gateway restart
```

After `hermes update`, always use `./scripts/deploy.sh --update` (not bare update).

If the user was just added to `docker`, start a new SSH session or:

```bash
sg docker -c 'hermes gateway restart'
```

## Gateway dies after SSH logout

If the Docker runtime is the writer, logout does not matter: the container uses `restart: unless-stopped`, not linger. Do not `hermes gateway install` or `hermes gateway start` while container `hermes` is up.

On the host-unit path, linger is missing:

```bash
loginctl show-user "$USER" | grep Linger
sudo loginctl enable-linger "$USER"
hermes gateway install
hermes gateway start
```

## Restart loop / flood of Telegram restart messages

Do **not** add custom `ExecStopPost` kill drop-ins. Remove them and reload systemd — see [Messaging gateway — service management](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/).

## Recovery order (upstream)

1. `hermes doctor`  
2. Check `~/.hermes/.env` and `config.yaml`  
3. `hermes gateway status` / restart  
4. `./scripts/deploy.sh --config-only` from the local machine  
5. Official `hermes setup` only as last resort (interactive)
