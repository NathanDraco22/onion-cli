from onion.utils.string_utils import get_entity_name_variations


def get_go_filter_params_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de FilterParams en Go para una entidad y versión dada."""
    _ = module_path
    v = get_entity_name_variations(entity_name)

    return f"""package filterparams

import (
\t"net/url"
\t"strings"
)

// {v.Name}FilterParams agrupa los filtros tipados del endpoint GET /api/v{version}/{v.plural_name}.
type {v.Name}FilterParams struct {{
\tBaseFilterParams
\tSearch *string
}}

// Parse{v.Name}FilterParams parsea paginación y filtro opcional de búsqueda.
func Parse{v.Name}FilterParams(q url.Values) ({v.Name}FilterParams, error) {{
\tbase, err := ParseBaseFilterParams(q)
\tif err != nil {{
\t\treturn {v.Name}FilterParams{{}}, err
\t}}

\tparams := {v.Name}FilterParams{{
\t\tBaseFilterParams: base,
\t}}

\tif q.Has("search") {{
\t\ttrimmed := strings.TrimSpace(q.Get("search"))
\t\tif trimmed != "" {{
\t\t\tparams.Search = &trimmed
\t\t}}
\t}}

\treturn params, nil
}}
"""
