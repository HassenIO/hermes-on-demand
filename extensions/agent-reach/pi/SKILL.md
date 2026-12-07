---
name: pi
description: Delegate coding work to Pi in the sandbox. Use instead of Claude Code for clone, edit, review, refactor, and factory agents. Runs grok-4.7.
version: 1.0.0
platforms: [linux]
metadata:
  hermes:
    tags: [coding, pi, grok, factory]
    category: software-development
    requires_toolsets: [terminal]
---

# Pi

Hand coding work to the Pi CLI inside the Docker terminal sandbox. Do not call `claude` or the `claude-code` skill. Those are not installed.

Pi uses `xai` / `grok-4.7` at thinking `medium`. Auth is the host directory mounted at `/root/.pi/agent`. It is not an API key and not Hermes `auth.json`. If `pi auth` has no `xai` login, say so and stop. Do not invent a key.

## One-shot task

```bash
pi --print --model xai/grok-4.7:medium --session-id task-1 "Summarize the README"
```

`--session-id` resumes that session on the next call. Use a stable id per task. Long work goes in the background. Foreground commands die at the terminal timeout.

## Login missing

The operator logs in once on the VPS. A gateway restart does not clear it. The command is in `docs/tools/claude-code.md`.
