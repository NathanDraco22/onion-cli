package examples_test

import (
	"bytes"
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"

	examplesapi "github.com/okf-tec/go-onion-template/internal/api/v1/examples"
	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
	"github.com/okf-tec/go-onion-template/internal/repos/v1/examples/models"
	responses "github.com/okf-tec/go-onion-template/internal/responses/v1"
)

type mockExamplesRepository struct {
	createFn     func(ctx context.Context, input models.CreateExample) (*models.ExampleInDB, error)
	getAllFn     func(ctx context.Context, filters filterparams.ExampleFilterParams) ([]models.ExampleInDB, int64, error)
	getByIDFn    func(ctx context.Context, id string) (*models.ExampleInDB, error)
	updateByIDFn func(ctx context.Context, id string, input models.UpdateExample) (*models.ExampleInDB, error)
	deleteByIDFn func(ctx context.Context, id string) (bool, error)
}

func (m *mockExamplesRepository) Create(ctx context.Context, input models.CreateExample) (*models.ExampleInDB, error) {
	return m.createFn(ctx, input)
}

func (m *mockExamplesRepository) GetAll(ctx context.Context, filters filterparams.ExampleFilterParams) ([]models.ExampleInDB, int64, error) {
	return m.getAllFn(ctx, filters)
}

func (m *mockExamplesRepository) GetByID(ctx context.Context, id string) (*models.ExampleInDB, error) {
	return m.getByIDFn(ctx, id)
}

func (m *mockExamplesRepository) UpdateByID(ctx context.Context, id string, input models.UpdateExample) (*models.ExampleInDB, error) {
	return m.updateByIDFn(ctx, id, input)
}

func (m *mockExamplesRepository) DeleteByID(ctx context.Context, id string) (bool, error) {
	return m.deleteByIDFn(ctx, id)
}

func TestExamplesRouter_CreateExample(t *testing.T) {
	repo := &mockExamplesRepository{
		createFn: func(_ context.Context, input models.CreateExample) (*models.ExampleInDB, error) {
			return &models.ExampleInDB{
				ID:          "exp-1",
				BaseExample: input.BaseExample,
				CreatedAt:   1000,
				UpdatedAt:   1000,
			}, nil
		},
	}

	router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
	body := bytes.NewBufferString(`{"name":"Demo","description":"Item de prueba"}`)
	req := httptest.NewRequest(http.MethodPost, "/", body)
	rec := httptest.NewRecorder()

	router.ServeHTTP(rec, req)

	if rec.Code != http.StatusCreated {
		t.Fatalf("esperado status 201, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}

	var got models.ExampleInDB
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
		t.Fatalf("respuesta JSON inválida: %v", err)
	}
	if got.ID != "exp-1" || got.Name != "Demo" {
		t.Fatalf("respuesta inesperada: %+v", got)
	}
}

func TestExamplesRouter_GetAllExamples_ListResponse(t *testing.T) {
	var capturedFilters filterparams.ExampleFilterParams
	repo := &mockExamplesRepository{
		getAllFn: func(_ context.Context, filters filterparams.ExampleFilterParams) ([]models.ExampleInDB, int64, error) {
			capturedFilters = filters
			return []models.ExampleInDB{
				{ID: "1", BaseExample: models.BaseExample{Name: "Uno"}},
			}, 1, nil
		},
	}

	router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
	req := httptest.NewRequest(http.MethodGet, "/?offset=10&limit=25&search=uno", nil)
	rec := httptest.NewRecorder()

	router.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("esperado status 200, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}
	if capturedFilters.Offset != 10 || capturedFilters.Limit != 25 || capturedFilters.Search == nil || *capturedFilters.Search != "uno" {
		t.Fatalf("filtros inesperados: %+v", capturedFilters)
	}

	var got responses.ListResponse[models.ExampleInDB]
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
		t.Fatalf("respuesta JSON inválida: %v", err)
	}
	if got.Count != 1 || len(got.Data) != 1 {
		t.Fatalf("ListResponse inesperada: %+v", got)
	}
}

func TestExamplesRouter_GetAllExamples_EmptyListIsArrayNotNull(t *testing.T) {
	repo := &mockExamplesRepository{
		getAllFn: func(_ context.Context, _ filterparams.ExampleFilterParams) ([]models.ExampleInDB, int64, error) {
			return nil, 0, nil
		},
	}

	router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
	req := httptest.NewRequest(http.MethodGet, "/", nil)
	rec := httptest.NewRecorder()

	router.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("esperado status 200, obtenido %d", rec.Code)
	}
	if !bytes.Contains(rec.Body.Bytes(), []byte(`"data":[]`)) {
		t.Fatalf("esperado data como [] y no null, body: %s", rec.Body.String())
	}
}

func TestExamplesRouter_GetAllExamples_InvalidFilterParams(t *testing.T) {
	repo := &mockExamplesRepository{}
	router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))

	req := httptest.NewRequest(http.MethodGet, "/?limit=999", nil)
	rec := httptest.NewRecorder()

	router.ServeHTTP(rec, req)

	if rec.Code != http.StatusBadRequest {
		t.Fatalf("esperado status 400, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}

	var got domainerrors.DomainError
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
		t.Fatalf("error JSON inválido: %v", err)
	}
	if got.Code != "INVALID_FILTER_PARAM" {
		t.Fatalf("esperado code INVALID_FILTER_PARAM, obtenido %q", got.Code)
	}
}

func TestExamplesRouter_GetByID_NotFound(t *testing.T) {
	repo := &mockExamplesRepository{
		getByIDFn: func(_ context.Context, _ string) (*models.ExampleInDB, error) {
			return nil, nil
		},
	}

	router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
	req := httptest.NewRequest(http.MethodGet, "/missing-id", nil)
	rec := httptest.NewRecorder()

	router.ServeHTTP(rec, req)

	if rec.Code != http.StatusNotFound {
		t.Fatalf("esperado status 404, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}

	var got domainerrors.DomainError
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
		t.Fatalf("error JSON inválido: %v", err)
	}
	if got.Code != "EXAMPLE_NOT_FOUND" {
		t.Fatalf("esperado code EXAMPLE_NOT_FOUND, obtenido %q", got.Code)
	}
}

func TestExamplesRouter_UpdateExampleByID(t *testing.T) {
	repo := &mockExamplesRepository{
		updateByIDFn: func(_ context.Context, id string, input models.UpdateExample) (*models.ExampleInDB, error) {
			return &models.ExampleInDB{
				ID: id,
				BaseExample: models.BaseExample{
					Name: *input.Name,
				},
			}, nil
		},
	}

	router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
	req := httptest.NewRequest(http.MethodPatch, "/exp-1", bytes.NewBufferString(`{"name":"Actualizado"}`))
	rec := httptest.NewRecorder()

	router.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("esperado status 200, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}

	var got models.ExampleInDB
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
		t.Fatalf("respuesta JSON inválida: %v", err)
	}
	if got.ID != "exp-1" || got.Name != "Actualizado" {
		t.Fatalf("respuesta inesperada: %+v", got)
	}
}

func TestExamplesRouter_DeleteExampleByID(t *testing.T) {
	t.Run("ok", func(t *testing.T) {
		repo := &mockExamplesRepository{
			deleteByIDFn: func(_ context.Context, _ string) (bool, error) {
				return true, nil
			},
		}
		router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
		req := httptest.NewRequest(http.MethodDelete, "/exp-1", nil)
		rec := httptest.NewRecorder()

		router.ServeHTTP(rec, req)
		if rec.Code != http.StatusNoContent {
			t.Fatalf("esperado status 204, obtenido %d", rec.Code)
		}
	})

	t.Run("not found", func(t *testing.T) {
		repo := &mockExamplesRepository{
			deleteByIDFn: func(_ context.Context, _ string) (bool, error) {
				return false, nil
			},
		}
		router := examplesapi.NewExamplesRouter(examplesapi.NewExamplesController(repo))
		req := httptest.NewRequest(http.MethodDelete, "/missing", nil)
		rec := httptest.NewRecorder()

		router.ServeHTTP(rec, req)
		if rec.Code != http.StatusNotFound {
			t.Fatalf("esperado status 404, obtenido %d", rec.Code)
		}
	})
}
