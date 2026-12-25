package examples

import (
	"context"
	"strings"

	"github.com/google/uuid"

	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
	"github.com/okf-tec/go-onion-template/internal/repos/v1/examples/data"
	"github.com/okf-tec/go-onion-template/internal/repos/v1/examples/models"
	"github.com/okf-tec/go-onion-template/internal/tools"
)

// ExamplesRepository define las operaciones de dominio para Example.
type ExamplesRepository interface {
	Create(ctx context.Context, input models.CreateExample) (*models.ExampleInDB, error)
	GetAll(ctx context.Context, filters filterparams.ExampleFilterParams) ([]models.ExampleInDB, int64, error)
	GetByID(ctx context.Context, id string) (*models.ExampleInDB, error)
	UpdateByID(ctx context.Context, id string, input models.UpdateExample) (*models.ExampleInDB, error)
	DeleteByID(ctx context.Context, id string) (bool, error)
}

type examplesRepository struct {
	ds data.ExamplesDataSource
}

// NewExamplesRepository construye una instancia de ExamplesRepository con DI.
func NewExamplesRepository(ds data.ExamplesDataSource) ExamplesRepository {
	return &examplesRepository{ds: ds}
}

func (r *examplesRepository) Create(ctx context.Context, input models.CreateExample) (*models.ExampleInDB, error) {
	input.Name = strings.TrimSpace(input.Name)
	input.Description = strings.TrimSpace(input.Description)
	if input.Name == "" {
		return nil, domainerrors.BadRequest(
			"EXAMPLE_NAME_REQUIRED",
			"El campo 'name' es obligatorio",
			"no puede estar vacío",
		)
	}

	now := tools.NowMillis()
	doc := models.ExampleInDB{
		ID:          uuid.NewString(),
		BaseExample: input.BaseExample,
		CreatedAt:   now,
		UpdatedAt:   now,
		IsDeleted:   false,
	}

	return r.ds.Create(ctx, doc)
}

func (r *examplesRepository) GetAll(
	ctx context.Context,
	filters filterparams.ExampleFilterParams,
) ([]models.ExampleInDB, int64, error) {
	return r.ds.GetAll(ctx, filters)
}

func (r *examplesRepository) GetByID(ctx context.Context, id string) (*models.ExampleInDB, error) {
	return r.ds.GetByID(ctx, id)
}

func (r *examplesRepository) UpdateByID(
	ctx context.Context,
	id string,
	input models.UpdateExample,
) (*models.ExampleInDB, error) {
	if input.Name != nil {
		trimmed := strings.TrimSpace(*input.Name)
		if trimmed == "" {
			return nil, domainerrors.BadRequest(
				"EXAMPLE_NAME_REQUIRED",
				"El campo 'name' no puede estar vacío",
				"validación de actualización parcial",
			)
		}
		input.Name = &trimmed
	}
	if input.Description != nil {
		trimmed := strings.TrimSpace(*input.Description)
		input.Description = &trimmed
	}

	return r.ds.UpdateByID(ctx, id, input, tools.NowMillis())
}

func (r *examplesRepository) DeleteByID(ctx context.Context, id string) (bool, error) {
	return r.ds.DeleteByID(ctx, id, tools.NowMillis())
}
