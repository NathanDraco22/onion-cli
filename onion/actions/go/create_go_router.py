from pathlib import Path
import re

from onion.mediators import Mediator
from onion.templates.go import (
    get_go_controller_template,
    get_go_router_template,
    get_go_version_router_template,
)
from onion.utils.go.module_util import resolve_go_module
from onion.utils.string_utils import get_entity_name_variations


def create_go_router(
    entity_name: str,
    version: int,
    output_dir: str = ".",
    module_path: str | None = None,
) -> None:
    base_dir = Path(output_dir)
    resolved_module = resolve_go_module(base_dir, module_path)
    variations = get_entity_name_variations(entity_name)
    plural_name = variations.plural_name
    name_plural = variations.Name_plural

    api_dir = base_dir / "internal" / "api" / f"v{version}" / plural_name
    controller_path = api_dir / f"{plural_name}_controller.go"
    router_path = api_dir / f"{plural_name}_router.go"

    _write_file(
        controller_path,
        get_go_controller_template(entity_name, version, resolved_module),
    )
    _write_file(
        router_path,
        get_go_router_template(entity_name, version, resolved_module),
    )

    version_router_path = base_dir / "internal" / "api" / f"v{version}" / "router.go"
    _update_version_router(
        version_router_path=version_router_path,
        version=version,
        module_path=resolved_module,
        plural_name=plural_name,
        name_plural=name_plural,
    )

    Mediator().output_folders.extend(
        [
            str(controller_path),
            str(router_path),
            str(version_router_path),
        ]
    )


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _update_version_router(
    version_router_path: Path,
    version: int,
    module_path: str,
    plural_name: str,
    name_plural: str,
) -> None:
    if version_router_path.exists():
        content = version_router_path.read_text(encoding="utf-8")
    else:
        content = get_go_version_router_template(version, module_path=module_path)

    required_imports = [
        f'{plural_name}api "{module_path}/internal/api/v{version}/{plural_name}"',
        f'{plural_name}repo "{module_path}/internal/repos/v{version}/{plural_name}"',
        f'{plural_name}data "{module_path}/internal/repos/v{version}/{plural_name}/data"',
    ]

    content = _ensure_imports(content, required_imports)
    content = _ensure_route_mount(content, version, plural_name, name_plural)
    _write_file(version_router_path, content)


def _ensure_imports(content: str, imports: list[str]) -> str:
    missing = [imp for imp in imports if imp not in content]
    if not missing:
        return content

    import_block_match = re.search(r"import\s*\((.*?)\)", content, flags=re.DOTALL)
    if import_block_match:
        block_body = import_block_match.group(1)
        new_lines = "".join(f"\t{imp}\n" for imp in missing)
        separator = "" if (not block_body or block_body.endswith("\n")) else "\n"
        updated_block = f"import ({block_body}{separator}{new_lines})"
        return (
            content[: import_block_match.start()]
            + updated_block
            + content[import_block_match.end() :]
        )

    single_import_match = re.search(r'^import\s+(".*?")\s*$', content, flags=re.MULTILINE)
    if single_import_match:
        existing = single_import_match.group(1)
        lines = [f"\t{existing}"] + [f"\t{imp}" for imp in missing]
        replacement = "import (\n" + "\n".join(lines) + "\n)"
        return (
            content[: single_import_match.start()]
            + replacement
            + content[single_import_match.end() :]
        )

    package_match = re.search(r"^package\s+\w+\s*$", content, flags=re.MULTILINE)
    if package_match:
        import_block = "import (\n" + "".join(f"\t{imp}\n" for imp in missing) + ")\n"
        insert_pos = package_match.end()
        return content[:insert_pos] + "\n\n" + import_block + content[insert_pos:]

    return content


def _ensure_route_mount(
    content: str,
    version: int,
    plural_name: str,
    name_plural: str,
) -> str:
    if f'"/{plural_name}"' in content:
        return content

    marker = f"// ONION:V{version}_ROUTERS"
    mount_block = (
        f"\t\t{plural_name}Repo := {plural_name}repo.New{name_plural}Repository("
        f"{plural_name}data.NewInMemory{name_plural}DataSource())\n"
        f"\t\t{plural_name}Controller := {plural_name}api.New{name_plural}Controller("
        f"{plural_name}Repo)\n"
        f'\t\tv{version}.Mount("/{plural_name}", '
        f"{plural_name}api.New{name_plural}Router({plural_name}Controller))\n"
    )

    if marker in content:
        marker_line_pattern = re.compile(rf"^([ \t]*){re.escape(marker)}", re.MULTILINE)
        match = marker_line_pattern.search(content)
        if match:
            return (
                content[: match.start()]
                + mount_block
                + content[match.start() :]
            )
        return content.replace(marker, f"{mount_block}{marker}", 1)

    return content
