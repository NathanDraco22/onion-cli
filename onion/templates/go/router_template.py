from onion.utils.string_utils import get_entity_name_variations


def get_go_router_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de Router chi para una entidad."""
    _ = version
    _ = module_path
    v = get_entity_name_variations(entity_name)
    camel_name = v.Name[0].lower() + v.Name[1:] if v.Name else v.single_name
    id_param = f"{camel_name}ID"

    return f"""package {v.plural_name}

import "github.com/go-chi/chi/v5"

// New{v.Name_plural}Router registra los endpoints CRUD para {v.Name}.
func New{v.Name_plural}Router(controller *{v.Name_plural}Controller) chi.Router {{
\tr := chi.NewRouter()

\tr.Post("/", controller.Create{v.Name})
\tr.Get("/", controller.GetAll{v.Name_plural})
\tr.Get("/{{{id_param}}}", controller.Get{v.Name}ByID)
\tr.Patch("/{{{id_param}}}", controller.Update{v.Name}ByID)
\tr.Delete("/{{{id_param}}}", controller.Delete{v.Name}ByID)

\treturn r
}}
"""


def get_go_version_router_template(version: int, module_path: str | None = None) -> str:
    """Genera el archivo internal/api/v{v}/router.go con marcador ONION:V{v}_ROUTERS."""
    resolved_module = module_path or "github.com/okf-tec/go-onion-template"
    return f"""package v{version}

import (
\t"github.com/go-chi/chi/v5"

\t"{resolved_module}/internal/core/tenant"
)

// RegisterV{version}Routers monta todos los routers de la versión v{version} en el mux principal.
func RegisterV{version}Routers(r chi.Router) {{
\tr.Route("/api/v{version}", func(v{version} chi.Router) {{
\t\tv{version}.Use(tenant.RequireTenant)

\t\t// ONION:V{version}_ROUTERS
\t}})
}}
"""
