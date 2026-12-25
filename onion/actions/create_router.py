from pathlib import Path
from onion.mediators import Mediator
from onion.templates.router_template import (
    get_basic_router_template,
    get_api_router_with_module_template,
)
from onion.templates.controller_template import (
    get_basic_controller_template,
    get_controller_class_with_module_template,
)
from onion.templates.version_router_template import get_version_router_file_template
from onion.utils.string_utils import (
    singular_to_plural_english,
    get_entity_name_variations,
)


from onion.utils.dir_utils import resolve_python_app_base_path


def _get_base_path() -> Path:
    return resolve_python_app_base_path("app")


def create_router(
    input_name: str,
    version: int,
    use_module: bool = False,
    use_mongo: bool = False,
) -> None:
    print("Creating router...")
    name = get_entity_name_variations(input_name).single_name

    base_folder = _get_base_path()
    if not base_folder.exists():
        base_folder.mkdir()

    api_folder = base_folder / "api"
    if not api_folder.exists():
        api_folder.mkdir()

    version_folder = api_folder / f"v{version}"
    if not version_folder.exists():
        version_folder.mkdir()

    plural_name = singular_to_plural_english(name)

    module_folder = version_folder / plural_name
    if not module_folder.exists():
        module_folder.mkdir()

    router_file = module_folder / f"{plural_name}_router.py"
    if not router_file.exists():
        router_file.touch()

    controller_file = module_folder / f"{plural_name}_controller.py"
    if not controller_file.exists():
        controller_file.touch()

    router_content: str
    controller_content: str

    if use_module:
        router_content = get_api_router_with_module_template(name, version)
        controller_content = get_controller_class_with_module_template(
            name,
            version,
            use_mongo=use_mongo,
        )
    else:
        router_content = get_basic_router_template(name, version)
        controller_content = get_basic_controller_template(name)

    router_file.write_text(router_content)
    controller_file.write_text(controller_content)

    # check router.py file
    router_file = version_folder / "router.py"
    if not router_file.exists():
        router_file.touch()
        router_file.write_text(get_version_router_file_template(version))

    create_father_router_file(router_file, plural_name, version)

    Mediator().output_folders.append(f"{base_folder.name}/api/v{version}/{plural_name}")


def create_father_router_file(router_file: Path, plural_name: str, version: int):
    content = router_file.read_text(encoding="utf-8")
    fn_header = f"def register_v{version}_routers("
    if fn_header in content or "app.include_router(" in content:
        _update_flat_router_file(router_file, content, plural_name, version)
        return

    _update_legacy_router_file(router_file, content, plural_name, version)


def _update_flat_router_file(
    router_file: Path, content: str, plural_name: str, version: int
) -> None:
    router_name = f"{plural_name}_router"
    import_line = f"from .{plural_name}.{plural_name}_router import {router_name}"
    formatted_plural_name = plural_name.replace("_", "-")
    tuple_entry = f'        ("/{formatted_plural_name}", {router_name}),'
    include_line = (
        f'    app.include_router({router_name}, '
        f'prefix="/api/v{version}/{formatted_plural_name}", tags=["apiV{version}"])'
    )

    lines = content.splitlines()
    has_import = any(
        f"import {router_name}" in line or line.strip() == import_line
        for line in lines
    )
    has_entry = any(
        f", {router_name})" in line
        or f"app.include_router({router_name}" in line
        for line in lines
    )

    if not has_import:
        insert_idx = 0
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith(f"def register_v{version}_routers("):
                insert_idx = i
                break
            if stripped.startswith("from .") or stripped.startswith("from fastapi"):
                insert_idx = i + 1
        while insert_idx > 0 and lines[insert_idx - 1].strip() == "":
            insert_idx -= 1
        if insert_idx > 0 and lines[insert_idx - 1].rstrip().endswith("("):
            while insert_idx < len(lines) and ")" not in lines[insert_idx]:
                insert_idx += 1
            if insert_idx < len(lines):
                insert_idx += 1
        lines.insert(insert_idx, import_line)

    if not has_entry:
        # Prioridad 1: insertar en `routers: list[tuple[str, APIRouter]] = [`
        list_start = next(
            (
                i
                for i, line in enumerate(lines)
                if line.strip().startswith("routers") and line.rstrip().endswith("[")
            ),
            None,
        )
        if list_start is not None:
            list_end = next(
                (
                    i
                    for i in range(list_start + 1, len(lines))
                    if lines[i].strip() == "]"
                ),
                None,
            )
            if list_end is not None:
                lines.insert(list_end, tuple_entry)
                router_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
                return

        # Prioridad 2: insertar `app.include_router(...)` directo en register_vN_routers
        fn_idx = next(
            (
                i
                for i, line in enumerate(lines)
                if line.strip().startswith(f"def register_v{version}_routers(")
            ),
            None,
        )
        if fn_idx is None:
            lines.extend(["", f"def register_v{version}_routers(app: FastAPI) -> None:"])
            fn_idx = len(lines) - 1

        insert_at = len(lines)
        for i in range(fn_idx + 1, len(lines)):
            line = lines[i]
            if line.strip() and not line.startswith((" ", "\t")):
                insert_at = i
                break
        while insert_at > fn_idx + 1 and lines[insert_at - 1].strip() == "":
            insert_at -= 1
        if insert_at == fn_idx + 2 and lines[fn_idx + 1].strip() == "pass":
            lines[fn_idx + 1] = include_line
        else:
            lines.insert(insert_at, include_line)

    router_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _update_legacy_router_file(
    router_file: Path, content: str, plural_name: str, version: int
) -> None:
    import_line = (
        f"from .{plural_name}.{plural_name}_router import {plural_name}_router\n"
    )
    formatted_plural_name = plural_name.replace("_", "-")
    include_route_line = f"router_v{version}.include_router({plural_name}_router, prefix='/{formatted_plural_name}')\n"
    lines = content.splitlines(keepends=True)
    header: str = ""
    middle: str = ""
    imports_relative_lines = []
    route_include_lines = []
    for line in lines:
        if line.startswith("from fastapi"):
            header = line
        if line.startswith("from ."):
            imports_relative_lines.append(line)
        if line.startswith("router_"):
            if "APIRouter" in line:
                middle = line
                continue
            route_include_lines.append(line)

    imports_relative_lines = list(set([*imports_relative_lines, import_line]))
    route_include_lines = list(set([*route_include_lines, include_route_line]))
    imports_relative_lines.sort()
    route_include_lines.sort()

    output_lines = [
        header,
        "\n",
        *imports_relative_lines,
        "\n",
        middle,
        "\n",
        *route_include_lines,
        "\n",
    ]

    router_file.write_text("".join(output_lines), encoding="utf-8")
