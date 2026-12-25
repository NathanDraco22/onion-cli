package filterparams_test

import (
	"errors"
	"net/url"
	"testing"

	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
)

func strPtr(s string) *string { return &s }

func TestParseExampleFilterParams(t *testing.T) {
	tests := []struct {
		name      string
		query     string
		wantOff   int64
		wantLim   int64
		wantSrch  *string
		wantError bool
	}{
		{
			name:    "defaults cuando no hay query params",
			query:   "",
			wantOff: 0,
			wantLim: 50,
		},
		{
			name:     "valores válidos con search",
			query:    "offset=20&limit=100&search=%20hola%20",
			wantOff:  20,
			wantLim:  100,
			wantSrch: strPtr("hola"),
		},
		{
			name:     "search vacío se ignora como nil",
			query:    "search=%20%20",
			wantOff:  0,
			wantLim:  50,
			wantSrch: nil,
		},
		{
			name:      "offset negativo falla",
			query:     "offset=-1",
			wantError: true,
		},
		{
			name:      "offset no numérico falla",
			query:     "offset=abc",
			wantError: true,
		},
		{
			name:      "limit cero falla",
			query:     "limit=0",
			wantError: true,
		},
		{
			name:      "limit mayor a 100 falla",
			query:     "limit=101",
			wantError: true,
		},
		{
			name:      "limit no numérico falla",
			query:     "limit=xyz",
			wantError: true,
		},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			values, err := url.ParseQuery(tc.query)
			if err != nil {
				t.Fatalf("query de prueba inválida: %v", err)
			}

			got, err := filterparams.ParseExampleFilterParams(values)
			if tc.wantError {
				if err == nil {
					t.Fatalf("se esperaba error para query %q", tc.query)
				}
				var domErr *domainerrors.DomainError
				if !errors.As(err, &domErr) {
					t.Fatalf("se esperaba *DomainError, obtenido %T: %v", err, err)
				}
				return
			}

			if err != nil {
				t.Fatalf("error inesperado: %v", err)
			}
			if got.Offset != tc.wantOff || got.Limit != tc.wantLim {
				t.Fatalf("paginación esperada (%d, %d), obtenida (%d, %d)",
					tc.wantOff, tc.wantLim, got.Offset, got.Limit)
			}
			if (got.Search == nil) != (tc.wantSrch == nil) {
				t.Fatalf("search esperado %v, obtenido %v", tc.wantSrch, got.Search)
			}
			if got.Search != nil && *got.Search != *tc.wantSrch {
				t.Fatalf("search esperado %q, obtenido %q", *tc.wantSrch, *got.Search)
			}
		})
	}
}
