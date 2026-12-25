from pathlib import Path
from onion.mediators import Mediator
from onion.templates.datasource_template import (
    get_data_source_template,
    get_datasource_with_collection_template,
)
from onion.templates.domain_error_template import get_domain_error_template
from onion.templates.filter_params_template import (
    get_base_filter_params_template,
    get_filter_params_template,
)
from onion.templates.model_template import get_model_template
from onion.templates.module_init_file_template import get_init_file_template
from onion.templates.repository_template import (
    get_repository_with_relative_datasource_template,
)
from onion.templates.tenant_template import get_tenant_context_template
from onion.utils.dir_utils import (
    create_generated_output_directory,
    create_repos_directory,
    resolve_python_app_base_path,
)
from onion.utils.string_utils import (
    get_datasource_filename,
    get_entity_name_variations,
    get_model_filename,
    get_repository_filename,
)


def ensure_core_support_files(base_folder: Path) -> None:
    """Crea core/errors y core/tenant si no existen en el proyecto destino."""
    errors_dir = base_folder / "core" / "errors"
    errors_dir.mkdir(parents=True, exist_ok=True)
    domain_error_file = errors_dir / "domain_error.py"
    if not domain_error_file.exists():
        domain_error_file.write_text(get_domain_error_template(), encoding="utf-8")
    errors_init = errors_dir / "__init__.py"
    if not errors_init.exists():
        errors_init.write_text(
            "from .domain_error import DomainError, register_domain_error_handler\n\n"
            '__all__ = ["DomainError", "register_domain_error_handler"]\n',
            encoding="utf-8",
        )

    tenant_dir = base_folder / "core" / "tenant"
    tenant_dir.mkdir(parents=True, exist_ok=True)
    tenant_file = tenant_dir / "context.py"
    if not tenant_file.exists():
        tenant_file.write_text(get_tenant_context_template(), encoding="utf-8")
    tenant_init = tenant_dir / "__init__.py"
    if not tenant_init.exists():
        tenant_init.write_text(
            "from .context import (\n"
            "    TENANT_HEADER,\n"
            "    get_current_tenant,\n"
            "    require_current_tenant,\n"
            "    require_tenant,\n"
            "    set_current_tenant,\n"
            ")\n\n"
            "__all__ = [\n"
            '    "TENANT_HEADER",\n'
            '    "get_current_tenant",\n'
            '    "require_current_tenant",\n'
            '    "require_tenant",\n'
            '    "set_current_tenant",\n'
            "]\n",
            encoding="utf-8",
        )


def _create_filter_params(base_folder: Path, single_name: str, version: int) -> None:
    filter_dir = base_folder / "filter_params" / f"v{version}"
    filter_dir.mkdir(parents=True, exist_ok=True)

    base_fp_file = filter_dir / "base_filter_params.py"
    if not base_fp_file.exists():
        base_fp_file.write_text(get_base_filter_params_template(), encoding="utf-8")

    entity_fp_file = filter_dir / f"{single_name}_filter_params.py"
    entity_fp_file.write_text(
        get_filter_params_template(single_name, version),
        encoding="utf-8",
    )

    variations = get_entity_name_variations(single_name)
    init_file = filter_dir / "__init__.py"
    import_line = f"from .{single_name}_filter_params import {variations.Name}FilterParams"
    if not init_file.exists():
        init_file.write_text(
            "from .base_filter_params import BaseFilterParams\n"
            f"{import_line}\n",
            encoding="utf-8",
        )
    else:
        existing = init_file.read_text(encoding="utf-8")
        if import_line not in existing:
            suffix = "" if existing.endswith("\n") or not existing else "\n"
            init_file.write_text(f"{existing}{suffix}{import_line}\n", encoding="utf-8")

    Mediator().output_folders.append(
        f"{base_folder.name}/filter_params/v{version}/{single_name}_filter_params.py"
    )


def create_repo(
    input_name: str,
    version: int | None = None,
    use_mongo: bool = False,
) -> None:
    output_folder_path: Path

    variations = get_entity_name_variations(input_name)
    name = variations.single_name
    effective_version = version if version is not None else 1

    if version is None:
        output_folder_path = create_generated_output_directory(name)
        base_folder = resolve_python_app_base_path("generated_output")
    else:
        output_folder_path = create_repos_directory(variations.plural_name, version)
        base_folder = resolve_python_app_base_path("app")

    ensure_core_support_files(base_folder)
    _create_filter_params(base_folder, name, effective_version)

    # check "repos/{name}_repository.py" file
    repository_file_path = output_folder_path / get_repository_filename(name)

    # check "data" folder
    data_folder_path = output_folder_path / "data"
    data_folder_path.mkdir(exist_ok=True)

    # check "models" folder
    model_folder_path = output_folder_path / "models"
    model_folder_path.mkdir(exist_ok=True)

    # Siempre generar protocolo + InMemory datasource
    datasource_file_path = data_folder_path / get_datasource_filename(name)
    datasource_file_path.write_text(
        get_data_source_template(name, effective_version),
        encoding="utf-8",
    )

    if use_mongo:
        if version is None:
            raise ValueError("Version is required when using MongoDB.")
        mongo_ds_file_path = (
            data_folder_path / f"{variations.plural_name}_mongo_datasource.py"
        )
        mongo_ds_file_path.write_text(
            get_datasource_with_collection_template(name, version),
            encoding="utf-8",
        )

    model_file_path = model_folder_path / get_model_filename(name)
    model_file_path.write_text(get_model_template(name), encoding="utf-8")

    repository_file_path.write_text(
        get_repository_with_relative_datasource_template(name, effective_version),
        encoding="utf-8",
    )

    init_file_path = output_folder_path / "__init__.py"
    init_file_path.write_text(get_init_file_template(name), encoding="utf-8")

    Mediator().output_folders.append(
        f"{base_folder.name}/repos/v{effective_version}/{variations.plural_name}",
    )
