import pytest

from snakedeploy.deploy import WorkflowDeployer
from snakedeploy.exceptions import UserError


def test_existing_destination_keeps_original_error(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    dest = tmp_path / "deployment"
    snakefile = dest / "workflow/Snakefile"
    snakefile.parent.mkdir(parents=True)
    snakefile.write_text("existing workflow")

    with (
        pytest.raises(UserError, match="already exists"),
        WorkflowDeployer(source=str(source), dest=dest) as deployer,
    ):
        deployer.deploy(name="example")

    assert snakefile.read_text() == "existing workflow"
