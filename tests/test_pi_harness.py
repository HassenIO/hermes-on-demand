"""Pi replaces Claude Code in the sandbox image and the Agent-Reach up script."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / "scripts" / "remote" / "agent-reach-up.sh"
DOCKERFILE = ROOT / "extensions" / "agent-reach" / "docker" / "Dockerfile"


def run_install(home: Path, skill_src: Path) -> subprocess.CompletedProcess[str]:
    text = UP.read_text()
    start = text.index("install_pi_harness() {")
    lines = text[start:].splitlines(keepends=True)
    fn_lines = []
    for line in lines:
        fn_lines.append(line)
        if line == "}\n":
            break
    fn = "".join(fn_lines)
    script = f"set -euo pipefail\nwarn() {{ echo \"warn: $*\" >&2; }}\n{fn}\ninstall_pi_harness \"$1\" \"$2\"\n"
    return subprocess.run(
        ["bash", "-c", script, "install_pi_harness", str(home), str(skill_src)],
        capture_output=True,
        text=True,
        env={"PATH": os.environ.get("PATH", "/usr/bin:/bin")},
    )


def test_image_installs_pi_not_claude() -> None:
    text = DOCKERFILE.read_text()
    assert "@earendil-works/pi-coding-agent@" in text
    assert "PI_VERSION=1.7.0" in text
    assert "@anthropic-ai/claude-code" not in text
    assert "CLAUDE_CODE_VERSION" not in text
    assert "pi --version" in text


def test_up_script_keeps_host_auth_across_runs(tmp_path: Path) -> None:
    skill = tmp_path / "SKILL.md"
    skill.write_text("---\nname: pi\n---\n")
    home = tmp_path / "hermes"
    claude = home / "skills" / "autonomous-ai-agents" / "claude-code"
    claude.mkdir(parents=True)
    (claude / "SKILL.md").write_text("claude")
    auth = home / "pi-agent" / "auth.json"
    auth.parent.mkdir()
    auth.write_text('{"xai":{"type":"oauth"}}\n')
    auth.chmod(0o600)

    first = run_install(home, skill)
    assert first.returncode == 0, first.stderr
    assert not claude.exists()
    assert (home / "skills" / "software-development" / "pi" / "SKILL.md").read_text().startswith("---")
    settings = home / "pi-agent" / "settings.json"
    assert '"defaultModel": "grok-4.7"' in settings.read_text()
    settings.write_text('{"defaultModel":"custom"}\n')

    second = run_install(home, skill)
    assert second.returncode == 0, second.stderr
    assert auth.read_text() == '{"xai":{"type":"oauth"}}\n'
    assert settings.read_text() == '{"defaultModel":"custom"}\n'
    assert "rm -rf" not in UP.read_text().split("install_pi_harness")[0]
    assert 'rm -rf "${hermes_home}/pi-agent"' not in UP.read_text()
    assert "pi --version" in UP.read_text()
    assert "claude still installed" in UP.read_text()


def test_missing_skill_source_still_removes_claude(tmp_path: Path) -> None:
    home = tmp_path / "hermes"
    claude = home / "skills" / "autonomous-ai-agents" / "claude-code"
    claude.mkdir(parents=True)
    (claude / "SKILL.md").write_text("claude")
    result = run_install(home, tmp_path / "missing.md")
    assert result.returncode == 0, result.stderr
    assert "Pi skill source missing" in result.stderr
    assert not claude.exists()
    assert (home / "pi-agent").is_dir()
