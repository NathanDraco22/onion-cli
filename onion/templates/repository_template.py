from string import Template
from onion.utils.string_utils import get_entity_name_variations


repository_template_content = Template(
    """from filter_params.v${version}.${single_name}_filter_params import ${Name}FilterParams


class ${Name_plural}Repository:
    async def create_${single_name}(self, create_${single_name}: Create${Name}) -> ${Name}InDb:
        # TODO: implement create
        raise NotImplementedError()

    async def get_all_${plural_name}(self, filters: ${Name}FilterParams) -> tuple[list[${Name}InDb], int]:
        # TODO: implement get all
        raise NotImplementedError()

    async def get_${single_name}_by_id(self, ${single_name}_id: str) -> ${Name}InDb | None:
        # TODO: implement get by id
        raise NotImplementedError()

    async def update_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        ${single_name}: Update${Name},
    ) -> ${Name}InDb | None:
        # TODO: implement update
        raise NotImplementedError()

    async def delete_${single_name}_by_id(self, ${single_name}_id: str) -> bool:
        # TODO: implement delete
        raise NotImplementedError()
"""
)


def get_repository_template(singular_name: str, version: int = 1) -> str:
    if not singular_name or not isinstance(singular_name, str):
        raise ValueError("name is not a valid string")

    variations = get_entity_name_variations(singular_name)

    return repository_template_content.substitute(
        Name=variations.Name,
        Name_plural=variations.Name_plural,
        plural_name=variations.plural_name,
        single_name=variations.single_name,
        version=str(version),
    )


repository_with_relative_datasource_template_content = Template(
    """import uuid

from core.errors import DomainError
from filter_params.v${version}.${single_name}_filter_params import ${Name}FilterParams
from tools.time_tools import TimeTools

from .data.${plural_name}_datasource import ${Name_plural}DataSource
from .models.${single_name}_model import Create${Name}, Update${Name}, ${Name}InDb


class ${Name_plural}Repository:
    \"\"\"Repositorio de dominio para ${Name} con inyección de dependencias.\"\"\"

    def __init__(self, ${plural_name}_ds: ${Name_plural}DataSource) -> None:
        self.${plural_name}_ds = ${plural_name}_ds

    async def create_${single_name}(self, create_${single_name}: Create${Name}) -> ${Name}InDb:
        name = create_${single_name}.name.strip()
        description = create_${single_name}.description.strip()
        if not name:
            raise DomainError.bad_request(
                code="${NAME_UPPER}_NAME_REQUIRED",
                detail="El campo 'name' es obligatorio",
                reason="no puede estar vacío",
            )

        now = TimeTools.get_now_in_milliseconds()
        doc = ${Name}InDb(
            id=str(uuid.uuid4()),
            name=name,
            description=description,
            created_at=now,
            updated_at=now,
            is_deleted=False,
        )
        created = await self.${plural_name}_ds.create_${single_name}(doc.model_dump())
        return ${Name}InDb.model_validate(created)

    async def get_all_${plural_name}(
        self,
        filters: ${Name}FilterParams,
    ) -> tuple[list[${Name}InDb], int]:
        results, total = await self.${plural_name}_ds.get_all_${plural_name}(filters)
        models = [${Name}InDb.model_validate(result) for result in results]
        return models, total

    async def get_${single_name}_by_id(self, ${single_name}_id: str) -> ${Name}InDb | None:
        result = await self.${plural_name}_ds.get_${single_name}_by_id(${single_name}_id)
        if result is None:
            return None
        return ${Name}InDb.model_validate(result)

    async def update_${single_name}_by_id(
        self,
        ${single_name}_id: str,
        ${single_name}: Update${Name},
    ) -> ${Name}InDb | None:
        payload = ${single_name}.model_dump(exclude_none=True)
        if "name" in payload:
            trimmed = str(payload["name"]).strip()
            if not trimmed:
                raise DomainError.bad_request(
                    code="${NAME_UPPER}_NAME_REQUIRED",
                    detail="El campo 'name' no puede estar vacío",
                    reason="validación de actualización parcial",
                )
            payload["name"] = trimmed
        if "description" in payload:
            payload["description"] = str(payload["description"]).strip()

        payload["updated_at"] = TimeTools.get_now_in_milliseconds()
        result = await self.${plural_name}_ds.update_${single_name}_by_id(
            ${single_name}_id,
            payload,
        )
        if result is None:
            return None
        return ${Name}InDb.model_validate(result)

    async def delete_${single_name}_by_id(self, ${single_name}_id: str) -> bool:
        return await self.${plural_name}_ds.delete_${single_name}_by_id(
            ${single_name}_id,
            TimeTools.get_now_in_milliseconds(),
        )
"""
)


def get_repository_with_relative_datasource_template(
    singular_name: str,
    version: int = 1,
) -> str:
    if not singular_name or not isinstance(singular_name, str):
        raise ValueError("name is not a valid string")

    variations = get_entity_name_variations(singular_name)

    return repository_with_relative_datasource_template_content.substitute(
        Name=variations.Name,
        Name_plural=variations.Name_plural,
        NAME_UPPER=variations.single_name.upper(),
        plural_name=variations.plural_name,
        single_name=variations.single_name,
        version=str(version),
    )
