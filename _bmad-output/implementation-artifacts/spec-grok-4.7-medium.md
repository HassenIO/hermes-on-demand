---
title: 'Switch the configured chat model to Grok 4.7 medium'
type: 'feature'
created: '2026-12-03'
status: 'in-progress'
baseline_commit: 'ff8a135f974f24347db9f6d7012347d247b7bff3'
route: 'dispatch'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The published chat model is Anthropic `claude-opus-5-5`. It should be Grok 4.7 at reasoning effort medium.

**Approach:** Pin `model.default` to `grok-4.7`, `model.provider` to `xai-oauth`, and `agent.reasoning_effort` to `medium`. Chat and cron both use that pair. Login is `hermes auth add xai-oauth --no-browser` on the VPS. Do not push the VPS from this change. Claude Code and factory stay; only chat and cron text stops naming Claude as the model.

## Boundaries & Constraints

**Always:** The model lives in `config/config.yaml.example`. Provider is `xai-oauth`. Do not set `LLM_MODEL` or `XAI_API_KEY`. No token in the example. Remote scripts keep reading `model.provider` from the example. OpenRouter stays required for Mnemosyne embeddings. Docs that name the chat or cron model name Grok, not Claude. Applying cron means a later on-VPS `PIN_CRON_FORCE=1` pin after config push, because `cron/jobs.json` is not in git and explicit job models are otherwise left alone.

**Never:** Do not run `make deploy`, `push-config`, `cron-push`, `update`, or any other VPS write in this change. Do not remove the Claude Code token forward, `/root/.claude` mount, factory docs, or the Claude Code image install. Do not point web search at xAI. Do not edit `skills/**` or planning artifacts. Do not use `grok-4.7-latest` or `x-ai/grok-4.7`. Do not hardcode `model.provider` in `scripts/remote/`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Published chat model | `config/config.yaml.example` | `provider` is `xai-oauth`, `default` is `grok-4.7`, `reasoning_effort` is `medium` | N/A |
| Cron already pinned elsewhere | Job `model` differs from `grok-4.7` | Stays until an operator runs the force pin. Docs say that, and do not tell them to leave it | N/A |
| Install scripts | `scripts/remote/*.sh` | No literal `model.provider` set, no restored `openrouter` literal | Invariant test fails the build |
| Embeddings | Runtime env filter | `OPENROUTER_API_KEY` and Mnemosyne embedding vars still written | N/A |
| Claude Code | Terminal block | `CLAUDE_CODE_OAUTH_TOKEN` forward and `claude-code` mount unchanged | N/A |

</frozen-after-approval>

## Code Map

- `config/config.yaml.example:6-12` — set `provider: xai-oauth`, `default: grok-4.7`, and `agent.reasoning_effort: medium`. Do not touch `docker_forward_env` or the `claude-code` volume.
- `docs/03-configuration.md:105-147`, `docs/01-prerequisites.md:36-47` — OAuth login is `hermes auth add xai-oauth --no-browser`. No tunnel. Keep the OpenRouter embedding requirement. Cron apply text must say `PIN_CRON_FORCE=1`, not "leave the other model".
- `docs/00-overview.md:17,28`, `docs/troubleshooting.md:64-70`, `docs/content-generation.md:61`, `docs/tasks/large-content-generation.md:48`, `README.md:8` — chat and cron name Grok. Drop Claude as the model name.
- `tests/test_config_invariants.py:88-110` — lock `grok-4.7`, `xai-oauth`, and `reasoning_effort: medium`. Keep the no-literal-provider check.
- `scripts/remote/pin-cron-models.sh`, `scripts/lib/pin_decision.py` — reuse. Force is already `PIN_CRON_FORCE=1`. Do not change the skip rule. `scripts/remote/mnemosyne-up.sh:126` restores provider from the example.
- Catalog: xAI id `grok-4.7`; efforts include `medium`; xAI default is `high`. Provider id is `xai-oauth`. Device-code login does not need an SSH tunnel.

## Tasks & Acceptance

**Execution:**
- [x] `config/config.yaml.example` — set `xai-oauth`, `grok-4.7`, and `agent.reasoning_effort: medium`; replace the Claude model comment — published chat model
- [x] `docs/03-configuration.md`, `docs/01-prerequisites.md`, `docs/00-overview.md`, `docs/troubleshooting.md`, `docs/content-generation.md`, `docs/tasks/large-content-generation.md`, `README.md` — name Grok for chat and cron, and document the OAuth plus force-pin procedure — operators follow these pages
- [x] `tests/test_config_invariants.py` — assert `grok-4.7`, `xai-oauth`, and effort `medium` — stops a later edit restoring Claude as the model

**Acceptance Criteria:**
- Given the example config, when invariants run, then the chat model is `grok-4.7` at effort `medium` on `xai-oauth`, and `LLM_MODEL` is absent.
- Given the runtime env filter, when it runs, then `XAI_API_KEY` is not required and `OPENROUTER_API_KEY` is still written.
- Given the cron docs, when an operator follows them after a config push, then the force pin moves every job, including one that already names another model.
- Given the Claude Code terminal block, when this change is applied, then the token forward and `/root/.claude` mount are unchanged.

## Implementation Notes

- Published model is `xai-oauth` / `grok-4.7` / `agent.reasoning_effort: medium`.
- Cron skip rule was not changed. Docs now require `PIN_CRON_FORCE=1` after config push.
- Claude Code forwards, mounts, and factory docs were not edited.
- `make lint` and `make test` passed (119 tests). No VPS command was run.

## Spec Change Log

## Review Triage Log

## Design Notes

There is no `grok-4.7-medium` model. Hermes treats an unset effort as medium, but xAI's default for `grok-4.7` is `high`, so the example must set `medium`.

```yaml
model:
  provider: xai-oauth
  default: grok-4.7
agent:
  reasoning_effort: medium
```

## Verification

**Commands:**
- `make lint` — expected: `bash -n` clean
- `make test` — expected: `uv run --no-env-file` pytest passes, including the model assertions

**Manual checks (if no CLI):**
- Diff has no `.env`, `cron/jobs.json`, or VPS command.
