from onion.utils.string_utils import get_entity_name_variations


def get_go_datasource_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de DataSource interface e implementación en memoria en Go."""
    v = get_entity_name_variations(entity_name)

    return f"""package data

import (
\t"context"
\t"sort"
\t"strings"
\t"sync"

\tfilterparams "{module_path}/internal/filterparams/v{version}"
\t"{module_path}/internal/repos/v{version}/{v.plural_name}/models"
)

// {v.Name_plural}DataSource define el contrato de persistencia para {v.Name}.
type {v.Name_plural}DataSource interface {{
\tCreate(ctx context.Context, doc models.{v.Name}InDB) (*models.{v.Name}InDB, error)
\tGetAll(ctx context.Context, filters filterparams.{v.Name}FilterParams) ([]models.{v.Name}InDB, int64, error)
\tGetByID(ctx context.Context, id string) (*models.{v.Name}InDB, error)
\tUpdateByID(ctx context.Context, id string, data models.Update{v.Name}, updatedAt int64) (*models.{v.Name}InDB, error)
\tDeleteByID(ctx context.Context, id string, updatedAt int64) (bool, error)
}}

// InMemory{v.Name_plural}DataSource es una implementación en memoria lista para uso local y pruebas.
type InMemory{v.Name_plural}DataSource struct {{
\tmu    sync.RWMutex
\titems map[string]models.{v.Name}InDB
}}

// NewInMemory{v.Name_plural}DataSource crea un datasource en memoria vacío.
func NewInMemory{v.Name_plural}DataSource() *InMemory{v.Name_plural}DataSource {{
\treturn &InMemory{v.Name_plural}DataSource{{
\t\titems: make(map[string]models.{v.Name}InDB),
\t}}
}}

func (ds *InMemory{v.Name_plural}DataSource) Create(_ context.Context, doc models.{v.Name}InDB) (*models.{v.Name}InDB, error) {{
\tds.mu.Lock()
\tdefer ds.mu.Unlock()

\tds.items[doc.ID] = doc
\tcopied := doc
\treturn &copied, nil
}}

func (ds *InMemory{v.Name_plural}DataSource) GetAll(
\t_ context.Context,
\tfilters filterparams.{v.Name}FilterParams,
) ([]models.{v.Name}InDB, int64, error) {{
\tds.mu.RLock()
\tdefer ds.mu.RUnlock()

\tsearchTerm := ""
\tif filters.Search != nil {{
\t\tsearchTerm = strings.ToLower(*filters.Search)
\t}}

\tmatched := make([]models.{v.Name}InDB, 0, len(ds.items))
\tfor _, item := range ds.items {{
\t\tif item.IsDeleted {{
\t\t\tcontinue
\t\t}}
\t\tif searchTerm != "" {{
\t\t\tnameMatch := strings.Contains(strings.ToLower(item.Name), searchTerm)
\t\t\tdescMatch := strings.Contains(strings.ToLower(item.Description), searchTerm)
\t\t\tif !nameMatch && !descMatch {{
\t\t\t\tcontinue
\t\t\t}}
\t\t}}
\t\tmatched = append(matched, item)
\t}}

\tsort.Slice(matched, func(i, j int) bool {{
\t\tif matched[i].CreatedAt == matched[j].CreatedAt {{
\t\t\treturn matched[i].ID < matched[j].ID
\t\t}}
\t\treturn matched[i].CreatedAt > matched[j].CreatedAt
\t}})

\ttotal := int64(len(matched))
\tstart := filters.Offset
\tif start >= total {{
\t\treturn []models.{v.Name}InDB{{}}, total, nil
\t}}

\tend := start + filters.Limit
\tif end > total {{
\t\tend = total
\t}}

\treturn matched[start:end], total, nil
}}

func (ds *InMemory{v.Name_plural}DataSource) GetByID(_ context.Context, id string) (*models.{v.Name}InDB, error) {{
\tds.mu.RLock()
\tdefer ds.mu.RUnlock()

\titem, ok := ds.items[id]
\tif !ok || item.IsDeleted {{
\t\treturn nil, nil
\t}}
\tcopied := item
\treturn &copied, nil
}}

func (ds *InMemory{v.Name_plural}DataSource) UpdateByID(
\t_ context.Context,
\tid string,
\tdata models.Update{v.Name},
\tupdatedAt int64,
) (*models.{v.Name}InDB, error) {{
\tds.mu.Lock()
\tdefer ds.mu.Unlock()

\titem, ok := ds.items[id]
\tif !ok || item.IsDeleted {{
\t\treturn nil, nil
\t}}

\tif data.Name != nil {{
\t\titem.Name = *data.Name
\t}}
\tif data.Description != nil {{
\t\titem.Description = *data.Description
\t}}
\titem.UpdatedAt = updatedAt

\tds.items[id] = item
\tcopied := item
\treturn &copied, nil
}}

func (ds *InMemory{v.Name_plural}DataSource) DeleteByID(_ context.Context, id string, updatedAt int64) (bool, error) {{
\tds.mu.Lock()
\tdefer ds.mu.Unlock()

\titem, ok := ds.items[id]
\tif !ok || item.IsDeleted {{
\t\treturn false, nil
\t}}

\titem.IsDeleted = true
\titem.UpdatedAt = updatedAt
\tds.items[id] = item
\treturn true, nil
}}
"""
