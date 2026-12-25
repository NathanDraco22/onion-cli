from pathlib import Path


def resolve_go_module(output_dir: Path, explicit_module: str | None = None) -> str:
    """Resuelve el module path de Go desde un argumento explícito o buscando go.mod."""
    if explicit_module is not None and explicit_module.strip():
        return explicit_module.strip()

    resolved_dir = output_dir.resolve()
    candidates = [resolved_dir, *resolved_dir.parents]

    for candidate in candidates:
        go_mod_path = candidate / "go.mod"
        if not go_mod_path.is_file():
            continue

        for raw_line in go_mod_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if line.startswith("module "):
                module_path = line[len("module ") :].strip()
                if module_path:
                    return module_path
                break

        raise ValueError(
            f"El archivo '{go_mod_path}' no contiene una directiva 'module <path>' válida."
        )

    raise ValueError(
        f"No se encontró 'go.mod' en '{resolved_dir}' ni en sus directorios padre. "
        "Pasa el módulo explícitamente o ejecuta el comando dentro de un proyecto Go."
    )
