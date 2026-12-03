# Operations

## Health

From the local machine:

```bash
./scripts/deploy.sh --health
```

On VPS:

```bash
export PATH="$HOME/.local/bin:$PATH"
hermes doctor
hermes gateway status
docker info
```

## Logs

From the local machine, stream the gateway journal over SSH (uses `TARGET_*` and `SSH_*` from `.env`, Ctrl-C stops):

```bash
make logs
```

On VPS:

```bash
journalctl --user -u hermes-gateway -f
tail -f ~/.hermes/logs/gateway.log
tail -f ~/.hermes/logs/errors.log
```

## Site logins

Hermes cannot show a masked password prompt from Telegram or Discord.
Save site logins from the local machine instead (uses `TARGET_*` and `SSH_*` from `.env`):

```bash
make new-login
```

It runs `hermes vault add` on the VPS as the gateway user and needs a real terminal. It refuses `localhost`, `127.0.0.1`, and `::1` unless `ALLOW_LOCAL_TARGET=1`.

On VPS:

```bash
export PATH="$HOME/.local/bin:$PATH"
hermes vault list
hermes vault rm <handle>
```

## Update Hermes

**Do not run bare `hermes update` alone** — it can overwrite our Docker path sanitize and break Telegram sandboxes.

From the local machine (preferred):

```bash
./scripts/deploy.sh --update
```

On the VPS:

```bash
bash ~/hermes-setup/scripts/remote/hermes-update.sh
```

That runs `hermes update`, re-applies the Docker colon-path patch, repairs CLI links, refreshes artifacts, and restarts the gateway. Healthcheck also self-heals the patch if missing:

```bash
./scripts/deploy.sh --health
```

## Change model or secrets

1. Edit the local `.env` and/or `config/config.yaml.example`
2. `./scripts/deploy.sh --config-only`
3. Message the bot or check `hermes gateway status`

## Restart / stop

```bash
hermes gateway restart
hermes gateway stop
hermes gateway start
```

## S3 snapshot (skills + cron)

See [09-s3-snapshots](09-s3-snapshots.md). `make s3-snapshot` uploads custom skills and `jobs.json`, then starts a watcher so later VPS edits sync on their own. SQLite and secrets are not included.

## Backup / move VPS

Upstream supports export/import:

- [FAQ — exporting Hermes](https://hermes-agent.nousresearch.com/docs/reference/faq#exporting-hermes-to-another-machine)
- Prefer `hermes backup` for a full move; profile export alone omits credentials

Also keep the local `.env` and this git repo as the recoverable source of secrets + desired config.

## Disk / Docker hygiene

```bash
docker system df
# careful: only prune when you understand impact
# docker system prune
```

Agent sandboxes live under Docker; Hermes state under `~/.hermes/`.

## Cron / scheduled jobs

Once Telegram home is set, use natural-language cron via the agent or upstream cron docs:

- [Cron scheduling](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron)
