from pathlib import Path
import shutil
import subprocess

import pytest

from onion.actions.go import create_go_crud, create_go_repo, create_go_router
from onion.actions.project.copy_go_project import copy_go_project
from onion.mediators import Mediator


@pytest.fixture(autouse=True)
def reset_mediator():
    Mediator().output_folders.clear()
    yield
    Mediator().output_folders.clear()


def test_go_init_creates_project_and_rewrites_module(tmp_path: Path) -> None:
    target = copy_go_project(
        name="demo_service",
        module_path="github.com/acme/demo-service",
        output_dir=str(tmp_path),
    )

    assert target == tmp_path / "demo_service"
    assert (target / "go.mod").exists()
    assert (target / "internal" / "api" / "v1" / "router.go").exists()

    go_mod_content = (target / "go.mod").read_text(encoding="utf-8")
    assert "module github.com/acme/demo-service" in go_mod_content
    assert "github.com/okf-tec/go-onion-template" not in go_mod_content

    for go_file in target.rglob("*.go"):
        assert "github.com/okf-tec/go-onion-template" not in go_file.read_text(
            encoding="utf-8"
        )

    readme = target / "README.md"
    if readme.exists():
        assert "github.com/okf-tec/go-onion-template" not in readme.read_text(
            encoding="utf-8"
        )

    assert str(target) in Mediator().output_folders


def test_go_repo_and_mongo_creates_expected_files(tmp_path: Path) -> None:
    project = copy_go_project(
        name="inventory",
        module_path="github.com/acme/inventory",
        output_dir=str(tmp_path),
    )

    create_go_repo(
        entity_name="product",
        version=2,
        output_dir=str(project),
        with_mongo=True,
    )

    filter_params = (
        project / "internal" / "filterparams" / "v2" / "product_filter_params.go"
    )
    base_filter_params_v2 = (
        project / "internal" / "filterparams" / "v2" / "base_filter_params.go"
    )
    model = (
        project
        / "internal"
        / "repos"
        / "v2"
        / "products"
        / "models"
        / "product_model.go"
    )
    datasource = (
        project
        / "internal"
        / "repos"
        / "v2"
        / "products"
        / "data"
        / "products_datasource.go"
    )
    mongo_datasource = (
        project
        / "internal"
        / "repos"
        / "v2"
        / "products"
        / "data"
        / "products_mongo_datasource.go"
    )
    repository = (
        project
        / "internal"
        / "repos"
        / "v2"
        / "products"
        / "products_repository.go"
    )

    assert filter_params.exists()
    assert base_filter_params_v2.exists()
    assert model.exists()
    assert datasource.exists()
    assert mongo_datasource.exists()
    assert repository.exists()

    assert "github.com/acme/inventory" in repository.read_text(encoding="utf-8")


def test_go_router_registers_route_idempotently(tmp_path: Path) -> None:
    project = copy_go_project(
        name="orders_api",
        module_path="github.com/acme/orders-api",
        output_dir=str(tmp_path),
    )

    create_go_repo(entity_name="order", version=1, output_dir=str(project))
    create_go_router(entity_name="order", version=1, output_dir=str(project))
    create_go_router(entity_name="order", version=1, output_dir=str(project))

    controller = (
        project
        / "internal"
        / "api"
        / "v1"
        / "orders"
        / "orders_controller.go"
    )
    router = (
        project
        / "internal"
        / "api"
        / "v1"
        / "orders"
        / "orders_router.go"
    )
    version_router = project / "internal" / "api" / "v1" / "router.go"

    assert controller.exists()
    assert router.exists()
    assert version_router.exists()

    content = version_router.read_text(encoding="utf-8")
    assert content.count('v1.Mount("/orders",') == 1
    assert content.count('ordersapi "github.com/acme/orders-api/internal/api/v1/orders"') == 1
    assert content.count('ordersrepo "github.com/acme/orders-api/internal/repos/v1/orders"') == 1
    assert content.count('ordersdata "github.com/acme/orders-api/internal/repos/v1/orders/data"') == 1
    assert "// ONION:V1_ROUTERS" in content


@pytest.mark.skipif(shutil.which("go") is None, reason="go toolchain not installed")
def test_go_crud_mongo_e2e_builds_and_passes_tests(tmp_path: Path) -> None:
    project = copy_go_project(
        name="catalog_api",
        module_path="github.com/acme/catalog-api",
        output_dir=str(tmp_path),
    )

    create_go_crud(
        entity_name="product",
        version=1,
        output_dir=str(project),
        with_mongo=True,
    )

    for cmd in (["go", "vet", "./..."], ["go", "build", "./..."], ["go", "test", "./..."]):
        result = subprocess.run(
            cmd,
            cwd=project,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, (
            f"Command {' '.join(cmd)} failed with exit code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
