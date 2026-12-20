from fastapi import APIRouter, FastAPI

from .examples.examples_router import examples_router


def register_v1_routers(app: FastAPI) -> None:
    base_prefix = "/api/v1"
    routers: list[tuple[str, APIRouter]] = [
        ("/examples", examples_router),
    ]
    for route_prefix, router in routers:
        app.include_router(
            router,
            prefix=f"{base_prefix}{route_prefix}",
            tags=["apiV1"],
        )
