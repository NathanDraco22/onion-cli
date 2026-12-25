package examples

import (
	"encoding/json"
	"net/http"

	"github.com/go-chi/chi/v5"

	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
	examplesrepo "github.com/okf-tec/go-onion-template/internal/repos/v1/examples"
	"github.com/okf-tec/go-onion-template/internal/repos/v1/examples/models"
	responses "github.com/okf-tec/go-onion-template/internal/responses/v1"
)

// ExamplesController maneja las peticiones HTTP para /api/v1/examples.
type ExamplesController struct {
	repo examplesrepo.ExamplesRepository
}

// NewExamplesController crea un controller con el repositorio inyectado.
func NewExamplesController(repo examplesrepo.ExamplesRepository) *ExamplesController {
	return &ExamplesController{repo: repo}
}

// CreateExample crea un nuevo registro Example.
func (c *ExamplesController) CreateExample(w http.ResponseWriter, r *http.Request) {
	var input models.CreateExample
	if err := json.NewDecoder(r.Body).Decode(&input); err != nil {
		domainerrors.WriteError(w, domainerrors.BadRequest(
			"INVALID_JSON_BODY",
			"El cuerpo de la petición no es un JSON válido",
			err.Error(),
		))
		return
	}

	created, err := c.repo.Create(r.Context(), input)
	if err != nil {
		domainerrors.WriteError(w, err)
		return
	}

	domainerrors.WriteJSON(w, http.StatusCreated, created)
}

// GetAllExamples retorna una lista paginada de registros Example.
func (c *ExamplesController) GetAllExamples(w http.ResponseWriter, r *http.Request) {
	filters, err := filterparams.ParseExampleFilterParams(r.URL.Query())
	if err != nil {
		domainerrors.WriteError(w, err)
		return
	}

	items, total, err := c.repo.GetAll(r.Context(), filters)
	if err != nil {
		domainerrors.WriteError(w, err)
		return
	}

	domainerrors.WriteJSON(w, http.StatusOK, responses.NewListResponse(items, total))
}

// GetExampleByID obtiene un registro Example por su ID.
func (c *ExamplesController) GetExampleByID(w http.ResponseWriter, r *http.Request) {
	exampleID := chi.URLParam(r, "exampleID")
	item, err := c.repo.GetByID(r.Context(), exampleID)
	if err != nil {
		domainerrors.WriteError(w, err)
		return
	}
	if item == nil {
		domainerrors.WriteError(w, domainerrors.NotFound(
			"EXAMPLE_NOT_FOUND",
			"El registro Example solicitado no existe",
			exampleID,
		))
		return
	}

	domainerrors.WriteJSON(w, http.StatusOK, item)
}

// UpdateExampleByID actualiza parcialmente un registro Example.
func (c *ExamplesController) UpdateExampleByID(w http.ResponseWriter, r *http.Request) {
	exampleID := chi.URLParam(r, "exampleID")

	var input models.UpdateExample
	if err := json.NewDecoder(r.Body).Decode(&input); err != nil {
		domainerrors.WriteError(w, domainerrors.BadRequest(
			"INVALID_JSON_BODY",
			"El cuerpo de la petición no es un JSON válido",
			err.Error(),
		))
		return
	}

	updated, err := c.repo.UpdateByID(r.Context(), exampleID, input)
	if err != nil {
		domainerrors.WriteError(w, err)
		return
	}
	if updated == nil {
		domainerrors.WriteError(w, domainerrors.NotFound(
			"EXAMPLE_NOT_FOUND",
			"El registro Example solicitado no existe",
			exampleID,
		))
		return
	}

	domainerrors.WriteJSON(w, http.StatusOK, updated)
}

// DeleteExampleByID realiza el borrado lógico de un registro Example.
func (c *ExamplesController) DeleteExampleByID(w http.ResponseWriter, r *http.Request) {
	exampleID := chi.URLParam(r, "exampleID")
	deleted, err := c.repo.DeleteByID(r.Context(), exampleID)
	if err != nil {
		domainerrors.WriteError(w, err)
		return
	}
	if !deleted {
		domainerrors.WriteError(w, domainerrors.NotFound(
			"EXAMPLE_NOT_FOUND",
			"El registro Example solicitado no existe",
			exampleID,
		))
		return
	}

	w.WriteHeader(http.StatusNoContent)
}
