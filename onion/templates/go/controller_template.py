from onion.utils.string_utils import get_entity_name_variations


def get_go_controller_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de Controller HTTP en Go (chi) para una entidad."""
    v = get_entity_name_variations(entity_name)
    camel_name = v.Name[0].lower() + v.Name[1:] if v.Name else v.single_name
    id_param = f"{camel_name}ID"
    error_prefix = v.single_name.upper()

    return f"""package {v.plural_name}

import (
\t"encoding/json"
\t"net/http"

\t"github.com/go-chi/chi/v5"

\tdomainerrors "{module_path}/internal/core/errors"
\tfilterparams "{module_path}/internal/filterparams/v{version}"
\t{v.plural_name}repo "{module_path}/internal/repos/v{version}/{v.plural_name}"
\t"{module_path}/internal/repos/v{version}/{v.plural_name}/models"
\tresponses "{module_path}/internal/responses/v{version}"
)

// {v.Name_plural}Controller maneja las peticiones HTTP para /api/v{version}/{v.plural_name}.
type {v.Name_plural}Controller struct {{
\trepo {v.plural_name}repo.{v.Name_plural}Repository
}}

// New{v.Name_plural}Controller crea un controller con el repositorio inyectado.
func New{v.Name_plural}Controller(repo {v.plural_name}repo.{v.Name_plural}Repository) *{v.Name_plural}Controller {{
\treturn &{v.Name_plural}Controller{{repo: repo}}
}}

// Create{v.Name} crea un nuevo registro {v.Name}.
func (c *{v.Name_plural}Controller) Create{v.Name}(w http.ResponseWriter, r *http.Request) {{
\tvar input models.Create{v.Name}
\tif err := json.NewDecoder(r.Body).Decode(&input); err != nil {{
\t\tdomainerrors.WriteError(w, domainerrors.BadRequest(
\t\t\t"INVALID_JSON_BODY",
\t\t\t"El cuerpo de la petición no es un JSON válido",
\t\t\terr.Error(),
\t\t))
\t\treturn
\t}}

\tcreated, err := c.repo.Create(r.Context(), input)
\tif err != nil {{
\t\tdomainerrors.WriteError(w, err)
\t\treturn
\t}}

\tdomainerrors.WriteJSON(w, http.StatusCreated, created)
}}

// GetAll{v.Name_plural} retorna una lista paginada de registros {v.Name}.
func (c *{v.Name_plural}Controller) GetAll{v.Name_plural}(w http.ResponseWriter, r *http.Request) {{
\tfilters, err := filterparams.Parse{v.Name}FilterParams(r.URL.Query())
\tif err != nil {{
\t\tdomainerrors.WriteError(w, err)
\t\treturn
\t}}

\titems, total, err := c.repo.GetAll(r.Context(), filters)
\tif err != nil {{
\t\tdomainerrors.WriteError(w, err)
\t\treturn
\t}}

\tdomainerrors.WriteJSON(w, http.StatusOK, responses.NewListResponse(items, total))
}}

// Get{v.Name}ByID obtiene un registro {v.Name} por su ID.
func (c *{v.Name_plural}Controller) Get{v.Name}ByID(w http.ResponseWriter, r *http.Request) {{
\t{id_param} := chi.URLParam(r, "{id_param}")
\titem, err := c.repo.GetByID(r.Context(), {id_param})
\tif err != nil {{
\t\tdomainerrors.WriteError(w, err)
\t\treturn
\t}}
\tif item == nil {{
\t\tdomainerrors.WriteError(w, domainerrors.NotFound(
\t\t\t"{error_prefix}_NOT_FOUND",
\t\t\t"El registro {v.Name} solicitado no existe",
\t\t\t{id_param},
\t\t))
\t\treturn
\t}}

\tdomainerrors.WriteJSON(w, http.StatusOK, item)
}}

// Update{v.Name}ByID actualiza parcialmente un registro {v.Name}.
func (c *{v.Name_plural}Controller) Update{v.Name}ByID(w http.ResponseWriter, r *http.Request) {{
\t{id_param} := chi.URLParam(r, "{id_param}")

\tvar input models.Update{v.Name}
\tif err := json.NewDecoder(r.Body).Decode(&input); err != nil {{
\t\tdomainerrors.WriteError(w, domainerrors.BadRequest(
\t\t\t"INVALID_JSON_BODY",
\t\t\t"El cuerpo de la petición no es un JSON válido",
\t\t\terr.Error(),
\t\t))
\t\treturn
\t}}

\tupdated, err := c.repo.UpdateByID(r.Context(), {id_param}, input)
\tif err != nil {{
\t\tdomainerrors.WriteError(w, err)
\t\treturn
\t}}
\tif updated == nil {{
\t\tdomainerrors.WriteError(w, domainerrors.NotFound(
\t\t\t"{error_prefix}_NOT_FOUND",
\t\t\t"El registro {v.Name} solicitado no existe",
\t\t\t{id_param},
\t\t))
\t\treturn
\t}}

\tdomainerrors.WriteJSON(w, http.StatusOK, updated)
}}

// Delete{v.Name}ByID realiza el borrado lógico de un registro {v.Name}.
func (c *{v.Name_plural}Controller) Delete{v.Name}ByID(w http.ResponseWriter, r *http.Request) {{
\t{id_param} := chi.URLParam(r, "{id_param}")
\tdeleted, err := c.repo.DeleteByID(r.Context(), {id_param})
\tif err != nil {{
\t\tdomainerrors.WriteError(w, err)
\t\treturn
\t}}
\tif !deleted {{
\t\tdomainerrors.WriteError(w, domainerrors.NotFound(
\t\t\t"{error_prefix}_NOT_FOUND",
\t\t\t"El registro {v.Name} solicitado no existe",
\t\t\t{id_param},
\t\t))
\t\treturn
\t}}

\tw.WriteHeader(http.StatusNoContent)
}}
"""
