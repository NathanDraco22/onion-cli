from string import Template

from onion.utils.string_utils import get_entity_name_variations

base_filter_params_template = '''from pydantic import BaseModel, ConfigDict, Field


class BaseFilterParams(BaseModel):
    """Parámetros base de paginación para endpoints de listado."""

    model_config = ConfigDict(extra="forbid")

    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=100)
'''

entity_filter_params_template = Template(
    '''from .base_filter_params import BaseFilterParams


class ${Name}FilterParams(BaseFilterParams):
    """Filtros tipados para GET /api/v${version}/${plural_name}."""

    search: str | None = None
'''
)


def get_base_filter_params_template() -> str:
    return base_filter_params_template


def get_filter_params_template(singular_name: str, version: int) -> str:
    variations = get_entity_name_variations(singular_name)
    return entity_filter_params_template.substitute(
        Name=variations.Name,
        plural_name=variations.plural_name,
        version=str(version),
    )
