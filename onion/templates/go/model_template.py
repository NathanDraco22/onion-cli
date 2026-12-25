from onion.utils.string_utils import get_entity_name_variations


def get_go_model_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de modelos Go (Base, Create, Update, InDB) para una entidad."""
    _ = version
    _ = module_path
    v = get_entity_name_variations(entity_name)

    return f"""package models

// Base{v.Name} contiene los campos base de la entidad {v.Name}.
type Base{v.Name} struct {{
\tName        string `json:"name" bson:"name"`
\tDescription string `json:"description,omitempty" bson:"description,omitempty"`
}}

// Create{v.Name} representa el payload para crear un {v.Name}.
type Create{v.Name} struct {{
\tBase{v.Name} `bson:",inline"`
}}

// Update{v.Name} representa el payload parcial (PATCH) para actualizar un {v.Name}.
type Update{v.Name} struct {{
\tName        *string `json:"name,omitempty" bson:"name,omitempty"`
\tDescription *string `json:"description,omitempty" bson:"description,omitempty"`
}}

// {v.Name}InDB representa la entidad persistida y expuesta por la API.
type {v.Name}InDB struct {{
\tID string `json:"id" bson:"id"`
\tBase{v.Name} `bson:",inline"`
\tCreatedAt int64 `json:"createdAt" bson:"createdAt"`
\tUpdatedAt int64 `json:"updatedAt" bson:"updatedAt"`
\tIsDeleted bool  `json:"isDeleted" bson:"isDeleted"`
}}
"""
