package data

import (
	"context"
	"sort"
	"strings"
	"sync"

	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
	"github.com/okf-tec/go-onion-template/internal/repos/v1/examples/models"
)

// ExamplesDataSource define el contrato de persistencia para Example.
type ExamplesDataSource interface {
	Create(ctx context.Context, doc models.ExampleInDB) (*models.ExampleInDB, error)
	GetAll(ctx context.Context, filters filterparams.ExampleFilterParams) ([]models.ExampleInDB, int64, error)
	GetByID(ctx context.Context, id string) (*models.ExampleInDB, error)
	UpdateByID(ctx context.Context, id string, data models.UpdateExample, updatedAt int64) (*models.ExampleInDB, error)
	DeleteByID(ctx context.Context, id string, updatedAt int64) (bool, error)
}

// InMemoryExamplesDataSource es una implementación en memoria lista para uso local y pruebas.
type InMemoryExamplesDataSource struct {
	mu    sync.RWMutex
	items map[string]models.ExampleInDB
}

// NewInMemoryExamplesDataSource crea un datasource en memoria vacío.
func NewInMemoryExamplesDataSource() *InMemoryExamplesDataSource {
	return &InMemoryExamplesDataSource{
		items: make(map[string]models.ExampleInDB),
	}
}

func (ds *InMemoryExamplesDataSource) Create(_ context.Context, doc models.ExampleInDB) (*models.ExampleInDB, error) {
	ds.mu.Lock()
	defer ds.mu.Unlock()

	ds.items[doc.ID] = doc
	copied := doc
	return &copied, nil
}

func (ds *InMemoryExamplesDataSource) GetAll(
	_ context.Context,
	filters filterparams.ExampleFilterParams,
) ([]models.ExampleInDB, int64, error) {
	ds.mu.RLock()
	defer ds.mu.RUnlock()

	searchTerm := ""
	if filters.Search != nil {
		searchTerm = strings.ToLower(*filters.Search)
	}

	matched := make([]models.ExampleInDB, 0, len(ds.items))
	for _, item := range ds.items {
		if item.IsDeleted {
			continue
		}
		if searchTerm != "" {
			nameMatch := strings.Contains(strings.ToLower(item.Name), searchTerm)
			descMatch := strings.Contains(strings.ToLower(item.Description), searchTerm)
			if !nameMatch && !descMatch {
				continue
			}
		}
		matched = append(matched, item)
	}

	sort.Slice(matched, func(i, j int) bool {
		if matched[i].CreatedAt == matched[j].CreatedAt {
			return matched[i].ID < matched[j].ID
		}
		return matched[i].CreatedAt > matched[j].CreatedAt
	})

	total := int64(len(matched))
	start := filters.Offset
	if start >= total {
		return []models.ExampleInDB{}, total, nil
	}

	end := start + filters.Limit
	if end > total {
		end = total
	}

	return matched[start:end], total, nil
}

func (ds *InMemoryExamplesDataSource) GetByID(_ context.Context, id string) (*models.ExampleInDB, error) {
	ds.mu.RLock()
	defer ds.mu.RUnlock()

	item, ok := ds.items[id]
	if !ok || item.IsDeleted {
		return nil, nil
	}
	copied := item
	return &copied, nil
}

func (ds *InMemoryExamplesDataSource) UpdateByID(
	_ context.Context,
	id string,
	data models.UpdateExample,
	updatedAt int64,
) (*models.ExampleInDB, error) {
	ds.mu.Lock()
	defer ds.mu.Unlock()

	item, ok := ds.items[id]
	if !ok || item.IsDeleted {
		return nil, nil
	}

	if data.Name != nil {
		item.Name = *data.Name
	}
	if data.Description != nil {
		item.Description = *data.Description
	}
	item.UpdatedAt = updatedAt

	ds.items[id] = item
	copied := item
	return &copied, nil
}

func (ds *InMemoryExamplesDataSource) DeleteByID(_ context.Context, id string, updatedAt int64) (bool, error) {
	ds.mu.Lock()
	defer ds.mu.Unlock()

	item, ok := ds.items[id]
	if !ok || item.IsDeleted {
		return false, nil
	}

	item.IsDeleted = true
	item.UpdatedAt = updatedAt
	ds.items[id] = item
	return true, nil
}
