from pathlib import Path

from jinja2 import Environment, PackageLoader

from snakedeploy.logger import logger


class ScaffoldWorkflow:
    def __init__(
        self,
        agents_packages: list[str],
        agents_software_deployment_plugins: list[str],
        force: bool,
    ):
        self.agents_packages = agents_packages
        self.agents_software_deployment_plugins = agents_software_deployment_plugins
        self.force = force
        self.env = Environment(loader=PackageLoader("snakedeploy"))
        self.modified = {}

    def scaffold(self):
        (workflow_path := Path("workflow")).mkdir(exist_ok=True)

        self._scaffold_file(None, Path("config/config.yaml"))
        self._scaffold_file("scaffold_workflow/README.md.jinja", Path("README.md"))
        self._scaffold_file(
            "scaffold_workflow/AGENTS.md.jinja",
            Path("AGENTS.md"),
            packages=self.agents_packages,
            software_deployment_plugins=self.agents_software_deployment_plugins,
        )
        self._scaffold_file(
            "scaffold_workflow/Snakefile.jinja", workflow_path / "Snakefile"
        )

        if not any(self.modified.values()):
            logger.info(
                f"No files were modified ({', '.join(k for k, v in self.modified.items() if not v)} already present)."
            )

    def _scaffold_file(self, template_path: str | None, target_path: Path, **kwargs):
        if self.force or not target_path.exists():
            logger.info(f"Scaffolding {target_path}")
            target_path.parent.mkdir(parents=True, exist_ok=True)
            if template_path is not None:
                self.env.get_template(template_path).stream(**kwargs).dump(
                    str(target_path)
                )
            else:
                target_path.unlink(missing_ok=True)
                target_path.touch(exist_ok=True)
            self.modified[str(target_path)] = True
        else:
            self.modified[str(target_path)] = False
