import asyncio
import importlib
import py_compile
import sys
from pathlib import Path

import pytest

from onion.actions.create_repo import create_repo
from onion.actions.create_router import create_router
from onion.actions.create_router_with_module import create_router_with_module
from onion.actions.create_router_with_repo_with_mongo import (
    create_router_with_repo_with_mongo,
)
from onion.actions.project.copy_fastapi_project import copy_fastapi_project
from onion.mediators import Mediator


@pytest.fixture(autouse=True)
def reset_mediator():
    Mediator().output_folders.clear()
    Mediator().user_output_folder = ""
    yield
    Mediator().output_folders.clear()
    Mediator().user_output_folder = ""


def test_copy_fastapi_project_excludes_pycache_and_includes_core(tmp_path: Path) -> None:
    target = tmp_path / "demo_api"
    copy_fastapi_project(str(target), force=True)

    app_dir = target / "app"
    assert app_dir.is_dir()
    assert not list(app_dir.rglob("__pycache__"))
    assert not list(app_dir.rglob("*.pyc"))

    domain_error_src = (app_dir / "core" / "errors" / "domain_error.py").read_text(
        encoding="utf-8"
    )
    assert "RequestValidationError" in domain_error_src
    assert "INVALID_FILTER_PARAM" in domain_error_src
    assert "INVALID_JSON_BODY" in domain_error_src
    assert "INTERNAL_ERROR" in domain_error_src
    assert (app_dir / "core" / "tenant" / "context.py").exists()
    assert "register_domain_error_handler" in (app_dir / "main.py").read_text(
        encoding="utf-8"
    )


def test_crud_mongo_auto_resolves_app_and_creates_parity_files(tmp_path: Path) -> None:
    project = tmp_path / "catalog_api"
    copy_fastapi_project(str(project), force=True)

    Mediator().user_output_folder = str(project)
    create_router_with_repo_with_mongo("product", version=1)

    app_dir = project / "app"
    assert (app_dir / "filter_params" / "v1" / "base_filter_params.py").exists()
    assert (app_dir / "filter_params" / "v1" / "product_filter_params.py").exists()
    assert (app_dir / "repos" / "v1" / "products" / "models" / "product_model.py").exists()
    assert (
        app_dir / "repos" / "v1" / "products" / "data" / "products_datasource.py"
    ).exists()
    assert (
        app_dir / "repos" / "v1" / "products" / "data" / "products_mongo_datasource.py"
    ).exists()
    assert (app_dir / "repos" / "v1" / "products" / "products_repository.py").exists()
    assert (
        app_dir / "api" / "v1" / "products" / "products_controller.py"
    ).exists()
    assert (app_dir / "api" / "v1" / "products" / "products_router.py").exists()
    assert (
        app_dir / "services" / "mongo_collections" / "v1" / "products_collection.py"
    ).exists()

    # No debe crear nada fuera de app/
    assert not (project / "repos").exists()
    assert not (project / "api").exists()
    assert not (project / "services").exists()

    # Compilación de sintaxis de todos los archivos generados
    for py_file in app_dir.rglob("*.py"):
        py_compile.compile(str(py_file), doraise=True)

    # Revisar contratos clave
    model_src = (
        app_dir / "repos" / "v1" / "products" / "models" / "product_model.py"
    ).read_text(encoding="utf-8")
    assert "created_at: int" in model_src
    assert "updated_at: int" in model_src
    assert "is_deleted: bool = False" in model_src

    repo_src = (
        app_dir / "repos" / "v1" / "products" / "products_repository.py"
    ).read_text(encoding="utf-8")
    assert "NotImplementedError" not in repo_src
    assert "uuid.uuid4()" in repo_src
    assert "DomainError" in repo_src

    controller_src = (
        app_dir / "api" / "v1" / "products" / "products_controller.py"
    ).read_text(encoding="utf-8")
    assert "MongoProductsDataSource()" in controller_src
    assert "ListResponse[ProductInDb]" in controller_src
    assert "DomainError.not_found" in controller_src

    router_src = (
        app_dir / "api" / "v1" / "products" / "products_router.py"
    ).read_text(encoding="utf-8")
    assert "Annotated[ProductFilterParams, Query()]" in router_src
    assert "status.HTTP_201_CREATED" in router_src
    assert "status.HTTP_204_NO_CONTENT" in router_src

    collection_src = (
        app_dir / "services" / "mongo_collections" / "v1" / "products_collection.py"
    ).read_text(encoding="utf-8")
    assert "is_deleted" in collection_src
    assert "find_one_and_delete" not in collection_src
    assert "self._get_collection()" in collection_src


def test_crud_non_mongo_wires_in_memory_and_is_idempotent(tmp_path: Path) -> None:
    project = tmp_path / "orders_api"
    copy_fastapi_project(str(project), force=True)

    Mediator().user_output_folder = str(project)
    create_router_with_module("order", version=1)
    create_router("order", version=1, use_module=True, use_mongo=False)

    app_dir = project / "app"
    controller_src = (
        app_dir / "api" / "v1" / "orders" / "orders_controller.py"
    ).read_text(encoding="utf-8")
    assert "InMemoryOrdersDataSource()" in controller_src

    version_router = (app_dir / "api" / "v1" / "router.py").read_text(encoding="utf-8")
    assert version_router.count('("/orders", orders_router)') == 1
    assert version_router.count("from .orders.orders_router import orders_router") == 1


def test_generated_in_memory_repository_crud_flow(tmp_path: Path, monkeypatch) -> None:
    pytest.importorskip("pydantic", reason="pydantic not installed in onion-cli env")
    pytest.importorskip("fastapi", reason="fastapi not installed in onion-cli env")

    project = tmp_path / "runtime_api"
    app_dir = project / "app"
    app_dir.mkdir(parents=True)

    # Crear respuestas mínimas y tools
    (app_dir / "tools").mkdir()
    (app_dir / "tools" / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "tools" / "time_tools.py").write_text(
        "from datetime import datetime\n"
        "class TimeTools:\n"
        "    @staticmethod\n"
        "    def get_now_in_milliseconds() -> int:\n"
        "        return int(datetime.now().timestamp() * 1000)\n",
        encoding="utf-8",
    )

    Mediator().user_output_folder = str(app_dir)
    create_repo("widget", version=1, use_mongo=False)

    monkeypatch.syspath_prepend(str(app_dir))
    for mod in list(sys.modules):
        if mod.startswith(("core", "filter_params", "repos", "tools")):
            del sys.modules[mod]

    models_mod = importlib.import_module("repos.v1.widgets.models.widget_model")
    ds_mod = importlib.import_module("repos.v1.widgets.data.widgets_datasource")
    repo_mod = importlib.import_module("repos.v1.widgets.widgets_repository")
    fp_mod = importlib.import_module("filter_params.v1.widget_filter_params")

    async def scenario() -> None:
        ds = ds_mod.InMemoryWidgetsDataSource()
        repo = repo_mod.WidgetsRepository(ds)

        created = await repo.create_widget(
            models_mod.CreateWidget(name="  Bolt  ", description="Steel M8")
        )
        assert created.name == "Bolt"
        assert created.description == "Steel M8"
        assert created.is_deleted is False
        assert isinstance(created.created_at, int)

        items, total = await repo.get_all_widgets(
            fp_mod.WidgetFilterParams(search="steel")
        )
        assert total == 1
        assert items[0].id == created.id

        updated = await repo.update_widget_by_id(
            created.id,
            models_mod.UpdateWidget(name="Hex Bolt"),
        )
        assert updated is not None
        assert updated.name == "Hex Bolt"

        deleted = await repo.delete_widget_by_id(created.id)
        assert deleted is True

        assert await repo.get_widget_by_id(created.id) is None
        items_after, total_after = await repo.get_all_widgets(
            fp_mod.WidgetFilterParams()
        )
        assert total_after == 0
        assert items_after == []

    asyncio.run(scenario())
