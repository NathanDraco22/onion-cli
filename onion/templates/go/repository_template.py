from onion.utils.string_utils import get_entity_name_variations


def get_go_repository_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de Repository en Go con DI del DataSource."""
    v = get_entity_name_variations(entity_name)
    camel_plural = v.Name_plural[0].lower() + v.Name_plural[1:] if v.Name_plural else v.plural_name
    error_prefix = v.single_name.upper()

    return f"""package {v.plural_name}

import (
\t"context"
\t"strings"

\t"github.com/google/uuid"

\tdomainerrors "{module_path}/internal/core/errors"
\tfilterparams "{module_path}/internal/filterparams/v{version}"
\t"{module_path}/internal/repos/v{version}/{v.plural_name}/data"
\t"{module_path}/internal/repos/v{version}/{v.plural_name}/models"
\t"{module_path}/internal/tools"
)

// {v.Name_plural}Repository define las operaciones de dominio para {v.Name}.
type {v.Name_plural}Repository interface {{
\tCreate(ctx context.Context, input models.Create{v.Name}) (*models.{v.Name}InDB, error)
\tGetAll(ctx context.Context, filters filterparams.{v.Name}FilterParams) ([]models.{v.Name}InDB, int64, error)
\tGetByID(ctx context.Context, id string) (*models.{v.Name}InDB, error)
\tUpdateByID(ctx context.Context, id string, input models.Update{v.Name}) (*models.{v.Name}InDB, error)
\tDeleteByID(ctx context.Context, id string) (bool, error)
}}

type {camel_plural}Repository struct {{
\tds data.{v.Name_plural}DataSource
}}

// New{v.Name_plural}Repository construye una instancia de {v.Name_plural}Repository con DI.
func New{v.Name_plural}Repository(ds data.{v.Name_plural}DataSource) {v.Name_plural}Repository {{
\treturn &{camel_plural}Repository{{ds: ds}}
}}

func (r *{camel_plural}Repository) Create(ctx context.Context, input models.Create{v.Name}) (*models.{v.Name}InDB, error) {{
\tinput.Name = strings.TrimSpace(input.Name)
\tinput.Description = strings.TrimSpace(input.Description)
\tif input.Name == "" {{
\t\treturn nil, domainerrors.BadRequest(
\t\t\t"{error_prefix}_NAME_REQUIRED",
\t\t\t"El campo 'name' es obligatorio",
\t\t\t"no puede estar vacío",
\t\t)
\t}}

\tnow := tools.NowMillis()
\tdoc := models.{v.Name}InDB{{
\t\tID:          uuid.NewString(),
\t\tBase{v.Name}: input.Base{v.Name},
\t\tCreatedAt:   now,
\t\tUpdatedAt:   now,
\t\tIsDeleted:   false,
\t}}

\treturn r.ds.Create(ctx, doc)
}}

func (r *{camel_plural}Repository) GetAll(
\tctx context.Context,
\tfilters filterparams.{v.Name}FilterParams,
) ([]models.{v.Name}InDB, int64, error) {{
\treturn r.ds.GetAll(ctx, filters)
}}

func (r *{camel_plural}Repository) GetByID(ctx context.Context, id string) (*models.{v.Name}InDB, error) {{
\treturn r.ds.GetByID(ctx, id)
}}

func (r *{camel_plural}Repository) UpdateByID(
\tctx context.Context,
\tid string,
\tinput models.Update{v.Name},
) (*models.{v.Name}InDB, error) {{
\tif input.Name != nil {{
\t\ttrimmed := strings.TrimSpace(*input.Name)
\t\tif trimmed == "" {{
\t\t\treturn nil, domainerrors.BadRequest(
\t\t\t\t"{error_prefix}_NAME_REQUIRED",
\t\t\t\t"El campo 'name' no puede estar vacío",
\t\t\t\t"validación de actualización parcial",
\t\t\t)
\t\t}}
\t\tinput.Name = &trimmed
\t}}
\tif input.Description != nil {{
\t\ttrimmed := strings.TrimSpace(*input.Description)
\t\tinput.Description = &trimmed
\t}}

\treturn r.ds.UpdateByID(ctx, id, input, tools.NowMillis())
}}

func (r *{camel_plural}Repository) DeleteByID(ctx context.Context, id string) (bool, error) {{
\treturn r.ds.DeleteByID(ctx, id, tools.NowMillis())
}}
"""
