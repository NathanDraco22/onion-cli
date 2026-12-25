from string import Template

mongo_service_template = Template("""import os
from typing import Any

from pymongo import AsyncMongoClient
from pymongo.asynchronous.collection import AsyncCollection


class MongoService:
    \"\"\"Servicio MongoDB con soporte DB-per-tenant resuelto dinámicamente.\"\"\"

    def __new__(cls):
        if not hasattr(cls, "instance"):
            cls.instance = super().__new__(cls)
        return cls.instance

    client: AsyncMongoClient[dict[str, Any]] | None = None

    def _get_client(self) -> AsyncMongoClient[dict[str, Any]]:
        if self.client is None:
            url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
            self.client = AsyncMongoClient(url)
        return self.client

    async def init_service(self) -> None:
        self._get_client()
        await self.create_indexes()

    def get_collection(
        self,
        collection_name: str,
        database_name: str | None = None,
    ) -> AsyncCollection[dict[str, Any]]:
        client = self._get_client()
        resolved_db = database_name or os.getenv("MONGO_DB", "MyDatabase")
        db = client.get_database(resolved_db)
        return db.get_collection(collection_name)

    async def create_indexes(self) -> None:
        pass

    async def close(self) -> None:
        if self.client is not None:
            await self.client.close()
            self.client = None
""")


def get_mongo_service_template() -> str:
    return mongo_service_template.template
