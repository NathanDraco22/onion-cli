from string import Template
from onion.utils.string_utils import get_entity_name_variations


data_source_template_content = Template(
    """from typing import Any, Protocol

from filter_params.v${version}.${single_name}_filter_params import ${Name}FilterParams


class ${Name_plural}DataSource(Protocol):
    \"\"\"Contrato de persistencia para ${Name}.\"\"\"

    async def create_${single_name}(self, ${single_name}: dict[str, Any]) -> dict[str, Any]: ...

    async def get_all_${plural_name}(
        self,
        filters: ${Name}FilterParams,
    ) -> tuple[list[dict[str, Any]], int]: ...

    async def get_${single_name}_by_id(self, ${single_name}_id: str) -> dict[str, Any] | None: ...

    async def update_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        ${single_name}: dict[str, Any],
    ) -> dict[str, Any] | None: ...

    async def delete_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        updated_at: int,
    ) -> bool: ...


class InMemory${Name_plural}DataSource:
    \"\"\"Implementación en memoria lista para uso local y pruebas.\"\"\"

    def __init__(self) -> None:
        self._items: dict[str, dict[str, Any]] = {}

    async def create_${single_name}(self, ${single_name}: dict[str, Any]) -> dict[str, Any]:
        stored = dict(${single_name})
        self._items[stored["id"]] = stored
        return dict(stored)

    async def get_all_${plural_name}(
        self,
        filters: ${Name}FilterParams,
    ) -> tuple[list[dict[str, Any]], int]:
        search_term = (filters.search or "").strip().lower()

        matched: list[dict[str, Any]] = []
        for item in self._items.values():
            if item.get("is_deleted", False):
                continue
            if search_term:
                name_match = search_term in str(item.get("name", "")).lower()
                desc_match = search_term in str(item.get("description", "")).lower()
                if not name_match and not desc_match:
                    continue
            matched.append(dict(item))

        matched.sort(key=lambda x: (-int(x.get("created_at", 0)), str(x.get("id", ""))))
        total = len(matched)
        start = filters.offset
        end = start + filters.limit
        return matched[start:end], total

    async def get_${single_name}_by_id(self, ${single_name}_id: str) -> dict[str, Any] | None:
        item = self._items.get(${single_name}_id)
        if item is None or item.get("is_deleted", False):
            return None
        return dict(item)

    async def update_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        ${single_name}: dict[str, Any],
    ) -> dict[str, Any] | None:
        item = self._items.get(${single_name}_id)
        if item is None or item.get("is_deleted", False):
            return None
        updated = {**item, **${single_name}}
        self._items[${single_name}_id] = updated
        return dict(updated)

    async def delete_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        updated_at: int,
    ) -> bool:
        item = self._items.get(${single_name}_id)
        if item is None or item.get("is_deleted", False):
            return False
        item["is_deleted"] = True
        item["updated_at"] = updated_at
        return True
"""
)


def get_data_source_template(singular_name: str, version: int = 1) -> str:
    if not singular_name or not isinstance(singular_name, str):
        raise ValueError("name is not a valid string")

    variations = get_entity_name_variations(singular_name)

    return data_source_template_content.substitute(
        Name=variations.Name,
        Name_plural=variations.Name_plural,
        plural_name=variations.plural_name,
        single_name=variations.single_name,
        version=str(version),
    )


datasource_with_collection_template_content = Template(
    """from typing import Any

from filter_params.v${version}.${single_name}_filter_params import ${Name}FilterParams
from services.mongo_collections.v${version} import ${Name_plural}Collection


class Mongo${Name_plural}DataSource:
    \"\"\"Implementación de ${Name_plural}DataSource respaldada por MongoDB.\"\"\"

    def __init__(self, collection: ${Name_plural}Collection | None = None) -> None:
        self._collection = collection or ${Name_plural}Collection.get_instance()

    async def create_${single_name}(self, ${single_name}: dict[str, Any]) -> dict[str, Any]:
        await self._collection.create_${single_name}(${single_name})
        return ${single_name}

    async def get_all_${plural_name}(
        self,
        filters: ${Name}FilterParams,
    ) -> tuple[list[dict[str, Any]], int]:
        return await self._collection.fetch_all_${plural_name}(filters)

    async def get_${single_name}_by_id(self, ${single_name}_id: str) -> dict[str, Any] | None:
        return await self._collection.fetch_${single_name}_by_id(${single_name}_id)

    async def update_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        ${single_name}: dict[str, Any],
    ) -> dict[str, Any] | None:
        return await self._collection.update_${single_name}_by_id(${single_name}_id, ${single_name})

    async def delete_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        updated_at: int,
    ) -> bool:
        return await self._collection.delete_${single_name}_by_id(${single_name}_id, updated_at)
"""
)


def get_datasource_with_collection_template(singular_name: str, version: int) -> str:
    if not singular_name or not isinstance(singular_name, str):
        raise ValueError("name is not a valid string")

    variations = get_entity_name_variations(singular_name)

    return datasource_with_collection_template_content.substitute(
        Name=variations.Name,
        Name_plural=variations.Name_plural,
        plural_name=variations.plural_name,
        single_name=variations.single_name,
        version=str(version),
    )
