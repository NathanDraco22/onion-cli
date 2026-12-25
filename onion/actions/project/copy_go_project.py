from pathlib import Path
import shutil

from onion.actions.project.copy_fastapi_full_project import force_remove_tree
from onion.mediators import Mediator

TEMPLATE_MODULE_PATH = "github.com/okf-tec/go-onion-template"


def copy_go_project(
    name: str,
    module_path: str | None = None,
    output_dir: str = ".",
    force: bool = False,
) -> Path:
    name_path = Path(name)
    if name_path.is_absolute() or name == ".":
        target_path = name_path
    else:
        target_path = Path(output_dir) / name

    if target_path.exists() and not force:
        raise Exception(
            f"Directory '{target_path}' already exists. Use --force to overwrite"
        )

    if target_path.exists():
        force_remove_tree(target_path)

    template_dir = Path(__file__).resolve().parents[2] / "project_base" / "go_onion_template"
    if not template_dir.exists():
        raise FileNotFoundError(f"Go template directory not found: '{template_dir}'")

    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(template_dir, target_path)

    project_name = target_path.name or target_path.resolve().name
    final_module = module_path or f"github.com/okf-tec/{project_name}"

    if final_module != TEMPLATE_MODULE_PATH:
        _rewrite_module_path(target_path, TEMPLATE_MODULE_PATH, final_module)

    Mediator().output_folders.append(str(target_path))
    return target_path


def _rewrite_module_path(project_dir: Path, old_module: str, new_module: str) -> None:
    files_to_update: list[Path] = list(project_dir.rglob("*.go"))
    for filename in ("go.mod", "README.md"):
        candidate = project_dir / filename
        if candidate.is_file():
            files_to_update.append(candidate)

    for file_path in files_to_update:
        content = file_path.read_text(encoding="utf-8")
        if old_module in content:
            file_path.write_text(
                content.replace(old_module, new_module),
                encoding="utf-8",
            )
