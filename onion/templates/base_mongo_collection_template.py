from string import Template

base_mongo_collection_template = Template("""from typing import Any, Self

from pymongo.asynchronous.collection import AsyncCollection

from core.tenant import get_current_tenant
from services.mongo_service import MongoService


class BaseMongoCollection:
    \"\"\"Colección base con resolución dinámica multi-tenant por ContextVar.\"\"\"

    collection_name: str = ""
    _instance: "BaseMongoCollection | None" = None

    def __init__(self, mongo_service: MongoService | None = None) -> None:
        self._mongo_service = mongo_service or MongoService()

    def _get_collection(self) -> AsyncCollection[dict[str, Any]]:
        tenant_id = get_current_tenant()
        return self._mongo_service.get_collection(
            self.collection_name,
            database_name=tenant_id,
        )

    @classmethod
    def get_instance(cls) -> Self:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance  # type: ignore
""")


def get_base_mongo_collection_template() -> str:
    return base_mongo_collection_template.template
