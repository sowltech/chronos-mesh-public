from __future__ import annotations

from typer.testing import CliRunner

from chronos_mesh.cli import app


def test_agents_cli_list() -> None:
    result = CliRunner().invoke(app, ["agents", "list"])
    assert result.exit_code == 0
    assert "filesystem" in result.stdout


def test_agents_cli_propose() -> None:
    result = CliRunner().invoke(
        app,
        ["agents", "propose", "filesystem", "delete_file", "./example.txt"],
    )
    assert result.exit_code == 0
    assert "delete_file" in result.stdout
