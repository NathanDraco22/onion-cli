from string import Template
from onion.utils.string_utils import get_entity_name_variations


collection_class_template_content = Template(
    """from typing import Any

from pymongo import ReturnDocument

from filter_params.v${version}.${single_name}_filter_params import ${Name}FilterParams
from services import BaseMongoCollection


class ${Name_plural}Collection(BaseMongoCollection):
    collection_name = "${plural_name}"

    async def create_${single_name}(self, ${single_name}: dict[str, Any]) -> None:
        collection = self._get_collection()
        await collection.insert_one(${single_name})

    async def fetch_all_${plural_name}(
        self,
        filters: ${Name}FilterParams,
    ) -> tuple[list[dict[str, Any]], int]:
        collection = self._get_collection()
        query: dict[str, Any] = {"is_deleted": False}
        if filters.search is not None and filters.search.strip():
            term = filters.search.strip()
            query["$$or"] = [
                {"name": {"$$regex": term, "$$options": "i"}},
                {"description": {"$$regex": term, "$$options": "i"}},
            ]

        total = await collection.count_documents(query)
        cursor = (
            collection.find(query)
            .sort("created_at", -1)
            .skip(filters.offset)
            .limit(filters.limit)
        )
        result = await cursor.to_list(length=filters.limit)
        await cursor.close()
        return result, total

    async def fetch_${single_name}_by_id(self, ${single_name}_id: str) -> dict[str, Any] | None:
        collection = self._get_collection()
        return await collection.find_one({"id": ${single_name}_id, "is_deleted": False})

    async def update_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        ${single_name}: dict[str, Any],
    ) -> dict[str, Any] | None:
        collection = self._get_collection()
        return await collection.find_one_and_update(
            {"id": ${single_name}_id, "is_deleted": False},
            {"$$set": ${single_name}},
            return_document=ReturnDocument.AFTER,
        )

    async def delete_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        updated_at: int,
    ) -> bool:
        collection = self._get_collection()
        result = await collection.update_one(
            {"id": ${single_name}_id, "is_deleted": False},
            {"$$set": {"is_deleted": True, "updated_at": updated_at}},
        )
        return result.matched_count > 0
"""
)


def get_mongo_collection_class_template(
    singular_entity_name: str,
    version: int = 1,
) -> str:
    if not singular_entity_name or not isinstance(singular_entity_name, str):
        raise ValueError("name is not a valid string")

    variations = get_entity_name_variations(singular_entity_name)

    return collection_class_template_content.substitute(
        Name=variations.Name,
        Name_plural=variations.Name_plural,
        single_name=variations.single_name,
        plural_name=variations.plural_name,
        version=str(version),
    )
