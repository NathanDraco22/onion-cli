from pathlib import Path
from onion.mediators import Mediator


def resolve_python_app_base_path(fallback: str = "app") -> Path:
    user_folder = Mediator().user_output_folder
    if not user_folder:
        return Path(fallback)
    candidate = Path(user_folder)
    if candidate.name != "app" and (candidate / "app").is_dir():
        return candidate / "app"
    return candidate


def _get_base_path(fallback: str) -> Path:
    return resolve_python_app_base_path(fallback)


def create_repos_directory(name: str, version: int) -> Path:
    base_folder = _get_base_path("app")
    if not base_folder.exists():
        base_folder.mkdir(parents=True, exist_ok=True)

    # check "repos" folder
    module_folder_path = base_folder / "repos"
    if not module_folder_path.exists():
        module_folder_path.mkdir()

    # check "repos/v{version}" folder
    version_folder_path = module_folder_path / f"v{version}"
    if not version_folder_path.exists():
        version_folder_path.mkdir()

    # check "repos/v{version}/{name}" folder
    output_folder_path = version_folder_path / name
    if not output_folder_path.exists():
        output_folder_path.mkdir()

    return output_folder_path


def create_generated_output_directory(name: str) -> Path:
    base_folder = _get_base_path("generated_output")
    if not base_folder.exists():
        base_folder.mkdir(parents=True, exist_ok=True)

    # check "generated/{name}" folder
    output_folder_path = base_folder / name
    if not output_folder_path.exists():
        output_folder_path.mkdir()

    return output_folder_path
