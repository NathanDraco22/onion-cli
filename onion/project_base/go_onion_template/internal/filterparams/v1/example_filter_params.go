package filterparams

import (
	"net/url"
	"strings"
)

// ExampleFilterParams agrupa los filtros tipados del endpoint GET /api/v1/examples.
type ExampleFilterParams struct {
	BaseFilterParams
	Search *string
}

// ParseExampleFilterParams parsea paginación y filtro opcional de búsqueda.
func ParseExampleFilterParams(q url.Values) (ExampleFilterParams, error) {
	base, err := ParseBaseFilterParams(q)
	if err != nil {
		return ExampleFilterParams{}, err
	}

	params := ExampleFilterParams{
		BaseFilterParams: base,
	}

	if q.Has("search") {
		trimmed := strings.TrimSpace(q.Get("search"))
		if trimmed != "" {
			params.Search = &trimmed
		}
	}

	return params, nil
}
