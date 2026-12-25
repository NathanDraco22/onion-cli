from onion.actions.go.create_go_repo import create_go_repo
from onion.actions.go.create_go_router import create_go_router


def create_go_crud(
    entity_name: str,
    version: int,
    output_dir: str = ".",
    module_path: str | None = None,
    with_mongo: bool = False,
) -> None:
    create_go_repo(
        entity_name=entity_name,
        version=version,
        output_dir=output_dir,
        module_path=module_path,
        with_mongo=with_mongo,
    )
    create_go_router(
        entity_name=entity_name,
        version=version,
        output_dir=output_dir,
        module_path=module_path,
    )
