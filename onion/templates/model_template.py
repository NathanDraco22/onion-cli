from string import Template
from onion.utils.string_utils import get_entity_name_variations

model_template_file_content = Template(
    """from pydantic import BaseModel


class Base${Name}(BaseModel):
    name: str
    description: str = ""


class Create${Name}(Base${Name}):
    pass


class Update${Name}(BaseModel):
    name: str | None = None
    description: str | None = None


class ${Name}InDb(Base${Name}):
    id: str
    created_at: int
    updated_at: int
    is_deleted: bool = False
"""
)


def get_model_template(singular_name: str) -> str:
    variations = get_entity_name_variations(singular_name)
    return model_template_file_content.substitute(Name=variations.Name)
