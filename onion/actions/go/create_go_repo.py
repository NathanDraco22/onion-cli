from pathlib import Path
import shutil

from onion.mediators import Mediator
from onion.templates.go import (
    get_go_datasource_template,
    get_go_filter_params_template,
    get_go_model_template,
    get_go_mongo_datasource_template,
    get_go_repository_template,
)
from onion.utils.go.module_util import resolve_go_module
from onion.utils.string_utils import get_entity_name_variations


def create_go_repo(
    entity_name: str,
    version: int,
    output_dir: str = ".",
    module_path: str | None = None,
    with_mongo: bool = False,
) -> None:
    base_dir = Path(output_dir)
    resolved_module = resolve_go_module(base_dir, module_path)
    variations = get_entity_name_variations(entity_name)
    single_name = variations.single_name
    plural_name = variations.plural_name

    created_files: list[str] = []

    filter_params_dir = base_dir / "internal" / "filterparams" / f"v{version}"
    filter_params_path = filter_params_dir / f"{single_name}_filter_params.go"
    _write_file(
        filter_params_path,
        get_go_filter_params_template(entity_name, version, resolved_module),
    )
    created_files.append(str(filter_params_path))

    if version != 1:
        version_base_params = filter_params_dir / "base_filter_params.go"
        v1_base_params = (
            base_dir / "internal" / "filterparams" / "v1" / "base_filter_params.go"
        )
        if not version_base_params.exists() and v1_base_params.exists():
            shutil.copy2(v1_base_params, version_base_params)
            created_files.append(str(version_base_params))

    repo_dir = base_dir / "internal" / "repos" / f"v{version}" / plural_name

    model_path = repo_dir / "models" / f"{single_name}_model.go"
    _write_file(
        model_path,
        get_go_model_template(entity_name, version, resolved_module),
    )
    created_files.append(str(model_path))

    datasource_path = repo_dir / "data" / f"{plural_name}_datasource.go"
    _write_file(
        datasource_path,
        get_go_datasource_template(entity_name, version, resolved_module),
    )
    created_files.append(str(datasource_path))

    if with_mongo:
        mongo_datasource_path = (
            repo_dir / "data" / f"{plural_name}_mongo_datasource.go"
        )
        _write_file(
            mongo_datasource_path,
            get_go_mongo_datasource_template(entity_name, version, resolved_module),
        )
        created_files.append(str(mongo_datasource_path))

    repository_path = repo_dir / f"{plural_name}_repository.go"
    _write_file(
        repository_path,
        get_go_repository_template(entity_name, version, resolved_module),
    )
    created_files.append(str(repository_path))

    Mediator().output_folders.extend(created_files)


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
