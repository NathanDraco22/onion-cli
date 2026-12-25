import sys
import typer
from typer import Typer
from typer import Argument, Option
from rich import print

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
from onion.mediators import Mediator
from onion.actions.create_repo import create_repo
from onion.actions.create_repo_with_mongo_collection import (
    create_repo_with_mongo_collection,
)
from onion.actions.create_router import create_router
from onion.actions.create_router_with_module import create_router_with_module
from onion.actions.create_router_with_repo_with_mongo import (
    create_router_with_repo_with_mongo,
)
from onion.actions.dart.create_datasource import create_datasource
from onion.actions.dart.create_repository import create_repository
from onion.actions.dart.create_cubit import create_cubit
from onion.actions.dart.create_flutter_module import create_flutter_module
from onion.actions.dart.create_model import create_model
from onion.actions.dart.create_view import create_view
from onion.actions.dart.create_service import create_service
from onion.actions.dart.create_response import create_list_response
from onion.actions.project.copy_fastapi_project import copy_fastapi_project
from onion.actions.project.copy_fastapi_full_project import copy_fastapi_full_project
from onion.actions.project.copy_go_project import copy_go_project
from onion.actions.go import create_go_repo, create_go_router, create_go_crud

from onion.utils.string_utils import is_plural_english
from onion.utils.dart.barrelfile_util import create_barrel_file

app = Typer()

project_app = Typer(
    help="overwrite app folder with FastAPI template"
)
app.add_typer(project_app, name="project")


def resolve_reactive(reactive: bool | None) -> bool:
    if reactive is not None:
        return reactive
    return typer.prompt("Use ReactiveRepository? [y/N]", default=False, type=bool)


@project_app.command(help="create app folder from FastAPI template")
def fastapi_app(
    output_dir: str = Argument(
        default=".",
        help="project directory (default: current directory)",
    ),
    force: bool = Option(
        default=False,
        help="force overwrite if app folder exists",
    ),
):
    copy_fastapi_project(output_dir, force)

    print("[green]fastapi project created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@project_app.command(help="initialize complete FastAPI project from template")
def fastapi_init(
    output_dir: str = Argument(
        help="project directory",
    ),
    force: bool = Option(
        default=False,
        help="force overwrite if directory exists",
    ),
):
    copy_fastapi_full_project(output_dir, force)

    print("[green]fastapi project initialized :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@project_app.command("go-init", help="initialize complete Go/chi project from template")
def go_init(
    name: str = Argument(
        help="project name or directory path",
    ),
    module: str | None = Option(
        default=None,
        help="Go module path (e.g., github.com/okf-tec/my_service)",
    ),
    output_dir: str = Option(
        default=".",
        help="parent output directory (default: current directory)",
    ),
    force: bool = Option(
        default=False,
        help="force overwrite if directory exists",
    ),
):
    copy_go_project(name, module_path=module, output_dir=output_dir, force=force)

    print("[green]go project initialized :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create router, controller and module")
def crud(
    names: list[str] = Argument(help="module name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default="",
        help="output directory (default: current directory)",
    ),
):
    Mediator().user_output_folder = output_dir
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_router_with_module(name, version)

    print("[green]router and module created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create router, controller, module, mongo collection")
def crud_mongo(
    names: list[str] = Argument(help="module name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default="",
        help="output directory (default: current directory)",
    ),
):
    Mediator().user_output_folder = output_dir
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_router_with_repo_with_mongo(name, version)

    print(
        "[green]router, repository and mongo collection created :heavy_check_mark:[/green]"
    )
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create a module")
def repo(
    names: list[str] = Argument(help="module name"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default="",
        help="output directory (default: current directory)",
    ),
):
    Mediator().user_output_folder = output_dir
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_repo(name, version)

    print("[green]repository created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create a module with mongo collection")
def repo_mongo(
    names: list[str] = Argument(help="module name"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default="",
        help="output directory (default: current directory)",
    ),
):
    Mediator().user_output_folder = output_dir
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_repo_with_mongo_collection(name, version)

    print("[green]repository with mongo collection created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create a router")
def router(
    names: list[str] = Argument(help="router name"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default="",
        help="output directory (default: current directory)",
    ),
):
    Mediator().user_output_folder = output_dir
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_router(name, version)

    print("[green]router created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create datasource, repository and models for Dart/Flutter")
def dart(
    name: str = Argument(help="entity name (e.g., unit, product, client)"),
    output_dir: str = Option(
        default="./lib/src",
        help="project directory (default: current directory)",
    ),
    reactive: bool | None = Option(
        default=None,
        help="use ReactiveRepository mixin",
    ),
):
    if is_plural_english(name):
        raise Exception("plural names are not allowed")

    use_reactive = resolve_reactive(reactive)

    create_model(name, output_dir, lib_path=True)
    create_datasource(name, output_dir)
    create_repository(name, output_dir, use_reactive)

    print(
        "[green]dart datasource, repository and models created :heavy_check_mark:[/green]"
    )

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create models for Dart/Flutter (Base, Create, Update, InDb)")
def dart_model(
    name: str = Argument(help="entity name (e.g., unit, product, client)"),
    output_dir: str = Option(
        default=".",
        help="project directory (default: current directory)",
    ),
):
    if is_plural_english(name):
        raise Exception("plural names are not allowed")

    create_model(name, output_dir)

    print("[green]dart model created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create cubits for Dart/Flutter")
def dart_cubit(
    name: str = Argument(help="entity name (e.g., unit, product, client)"),
    output_dir: str = Option(
        default="lib/src/cubits",
        help="output directory for cubit files (default: lib/src/cubits)",
    ),
    read_only: bool = Option(
        default=False,
        help="only create read cubit",
    ),
    write_only: bool = Option(
        default=False,
        help="only create write cubit",
    ),
    reactive: bool | None = Option(
        default=None,
        help="use ReactiveRepository mixin",
    ),
    business_package: str | None = Option(
        default=None,
        help="Dart package with models/repositories (e.g., catalog_business)",
    ),
):
    if is_plural_english(name):
        raise Exception("plural names are not allowed")

    use_reactive = resolve_reactive(reactive)

    create_cubit(
        name,
        output_dir,
        read_only,
        write_only,
        use_reactive,
        business_package,
    )

    print("[green]dart cubit(s) created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create Flutter module with cubit, dialogs, view, widgets")
def flutter_module(
    name: str = Argument(help="entity name (e.g., unit, product, client)"),
    output_dir: str = Option(
        default=".",
        help="output directory where the module folder will be created (default: current directory)",
    ),
    reactive: bool | None = Option(
        default=None,
        help="use ReactiveRepository mixin",
    ),
    responsive: bool = Option(
        default=False,
        help="generate mobile/tablet/desktop screen variants",
    ),
    business_package: str | None = Option(
        default=None,
        help="Dart package with models/repositories (e.g., catalog_business)",
    ),
):
    if is_plural_english(name):
        raise Exception("plural names are not allowed")

    use_reactive = resolve_reactive(reactive)

    create_flutter_module(
        name,
        output_dir,
        use_reactive,
        responsive,
        business_package,
    )

    print("[green]flutter module created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create view screen for Dart/Flutter")
def dart_view(
    name: str = Argument(help="entity name (e.g., product, client)"),
    output_dir: str = Option(
        default=".",
        help="output directory (default: current directory)",
    ),
    responsive: bool = Option(
        default=False,
        help="generate mobile/tablet/desktop screen variants",
    ),
):
    if is_plural_english(name):
        raise Exception("plural names are not allowed")

    create_view(name, output_dir, responsive=responsive)

    print("[green]dart view created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("dart-service", help="create http and/or hive service(s) for Dart/Flutter")
def dart_service(
    services: str = Argument(help="service types to create (e.g., http, hive, or http,hive)"),
    output_dir: str = Option(
        default=".",
        help="output directory (default: current directory)",
    ),
):
    create_service(services, output_dir)

    print("[green]dart service(s) created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("dart-res", help="create list_response.dart response template for Dart/Flutter")
def dart_res(
    output_dir: str = Option(
        default=".",
        help="output directory (default: current directory)",
    ),
):
    create_list_response(output_dir)

    print("[green]dart response created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("go-crud", help="create Go router, controller, repo and filterparams")
def go_crud(
    names: list[str] = Argument(help="entity name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default=".",
        help="project directory (default: current directory)",
    ),
    module: str | None = Option(
        default=None,
        help="Go module path (optional, auto-detected from go.mod)",
    ),
):
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_go_crud(name, version, output_dir=output_dir, module_path=module, with_mongo=False)

    print("[green]go crud created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("go-crud-mongo", help="create Go router, controller, repo, filterparams and Mongo datasource")
def go_crud_mongo(
    names: list[str] = Argument(help="entity name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default=".",
        help="project directory (default: current directory)",
    ),
    module: str | None = Option(
        default=None,
        help="Go module path (optional, auto-detected from go.mod)",
    ),
):
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_go_crud(name, version, output_dir=output_dir, module_path=module, with_mongo=True)

    print("[green]go crud with mongo created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("go-repo", help="create Go repository, datasource, models and filterparams")
def go_repo(
    names: list[str] = Argument(help="entity name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default=".",
        help="project directory (default: current directory)",
    ),
    module: str | None = Option(
        default=None,
        help="Go module path (optional, auto-detected from go.mod)",
    ),
):
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_go_repo(name, version, output_dir=output_dir, module_path=module, with_mongo=False)

    print("[green]go repository created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("go-repo-mongo", help="create Go repository, Mongo datasource, models and filterparams")
def go_repo_mongo(
    names: list[str] = Argument(help="entity name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default=".",
        help="project directory (default: current directory)",
    ),
    module: str | None = Option(
        default=None,
        help="Go module path (optional, auto-detected from go.mod)",
    ),
):
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_go_repo(name, version, output_dir=output_dir, module_path=module, with_mongo=True)

    print("[green]go repository with mongo created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command("go-router", help="create Go router and controller and register in version router")
def go_router(
    names: list[str] = Argument(help="entity name or list of names"),
    version: int = Option(help="version example: 1"),
    output_dir: str = Option(
        default=".",
        help="project directory (default: current directory)",
    ),
    module: str | None = Option(
        default=None,
        help="Go module path (optional, auto-detected from go.mod)",
    ),
):
    for name in names:
        if is_plural_english(name):
            raise Exception("plural names are not allowed")

    for name in names:
        create_go_router(name, version, output_dir=output_dir, module_path=module)

    print("[green]go router created :heavy_check_mark:[/green]")
    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


@app.command(help="create barrel file (export.dart) in a directory")
def barrel(
    directory: str = Argument(help="directory to create barrel file"),
    filename: str = Option(
        default="export.dart",
        help="barrel filename (default: export.dart)",
    ),
):
    create_barrel_file(directory, filename)

    print("[green]barrel file created :heavy_check_mark:[/green]")

    for folder in Mediator().output_folders:
        print(f"[yellow]{folder}[/yellow]")


if __name__ == "__main__":
    app()
