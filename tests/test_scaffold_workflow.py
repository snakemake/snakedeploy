import sys

from snakedeploy.client import main


def _run_scaffold_workflow(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["snakedeploy", "scaffold-workflow", *args])
    main()


def test_scaffold_workflow_creates_default_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    _run_scaffold_workflow(monkeypatch)

    assert (tmp_path / "README.md").exists()
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "workflow" / "Snakefile").read_text() == (
        'configfile: "config/config.yaml"'
    )
    assert "best practices" in (tmp_path / "README.md").read_text()
    assert "software deployment plugin conda" in (tmp_path / "AGENTS.md").read_text()


def test_scaffold_workflow_renders_agent_preferences(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    _run_scaffold_workflow(
        monkeypatch,
        "--agents-preferred-packages",
        "polars",
        "altair",
        "--agents-software-deployment-plugins",
        "conda",
        "apptainer",
    )

    agents_file = (tmp_path / "AGENTS.md").read_text()
    assert "plugins conda,apptainer" in agents_file
    assert "polars,altair." in agents_file


def test_scaffold_workflow_preserves_files_unless_forced(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    workflow_path = tmp_path / "workflow"
    workflow_path.mkdir()
    files = {
        tmp_path / "README.md": "existing README",
        tmp_path / "AGENTS.md": "existing agents instructions",
        workflow_path / "Snakefile": "existing Snakefile",
    }
    for path, content in files.items():
        path.write_text(content)

    _run_scaffold_workflow(monkeypatch)

    for path, content in files.items():
        assert path.read_text() == content

    _run_scaffold_workflow(monkeypatch, "--force")

    assert "best practices" in (tmp_path / "README.md").read_text()
    assert "Snakemake" in (tmp_path / "AGENTS.md").read_text()
    assert (
        'configfile: "config/config.yaml"' in (workflow_path / "Snakefile").read_text()
    )
