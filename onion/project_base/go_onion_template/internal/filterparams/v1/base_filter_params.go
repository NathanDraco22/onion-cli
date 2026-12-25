package filterparams

import (
	"fmt"
	"net/url"
	"strconv"

	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
)

const (
	DefaultOffset int64 = 0
	DefaultLimit  int64 = 50
	MinLimit      int64 = 1
	MaxLimit      int64 = 100
)

// BaseFilterParams define la paginación estándar de todos los listados (Regla #4).
type BaseFilterParams struct {
	Offset int64
	Limit  int64
}

// ParseBaseFilterParams parsea y valida offset y limit desde query params.
func ParseBaseFilterParams(q url.Values) (BaseFilterParams, error) {
	params := BaseFilterParams{
		Offset: DefaultOffset,
		Limit:  DefaultLimit,
	}

	if raw := q.Get("offset"); raw != "" {
		offset, err := strconv.ParseInt(raw, 10, 64)
		if err != nil {
			return BaseFilterParams{}, domainerrors.BadRequest(
				"INVALID_FILTER_PARAM",
				"El parámetro 'offset' debe ser un número entero",
				fmt.Sprintf("valor recibido: %q", raw),
			)
		}
		if offset < 0 {
			return BaseFilterParams{}, domainerrors.BadRequest(
				"INVALID_FILTER_PARAM",
				"El parámetro 'offset' debe ser mayor o igual a 0",
				fmt.Sprintf("valor recibido: %d", offset),
			)
		}
		params.Offset = offset
	}

	if raw := q.Get("limit"); raw != "" {
		limit, err := strconv.ParseInt(raw, 10, 64)
		if err != nil {
			return BaseFilterParams{}, domainerrors.BadRequest(
				"INVALID_FILTER_PARAM",
				"El parámetro 'limit' debe ser un número entero",
				fmt.Sprintf("valor recibido: %q", raw),
			)
		}
		if limit < MinLimit || limit > MaxLimit {
			return BaseFilterParams{}, domainerrors.BadRequest(
				"INVALID_FILTER_PARAM",
				fmt.Sprintf("El parámetro 'limit' debe estar entre %d y %d", MinLimit, MaxLimit),
				fmt.Sprintf("valor recibido: %d", limit),
			)
		}
		params.Limit = limit
	}

	return params, nil
}
