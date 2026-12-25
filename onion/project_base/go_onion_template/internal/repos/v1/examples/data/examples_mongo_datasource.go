package data

import (
	"context"

	"go.mongodb.org/mongo-driver/v2/bson"

	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
	"github.com/okf-tec/go-onion-template/internal/repos/v1/examples/models"
	"github.com/okf-tec/go-onion-template/internal/services"
)

// MongoExamplesDataSource implementa ExamplesDataSource sobre MongoDB usando BaseMongoCollection.
type MongoExamplesDataSource struct {
	base *services.BaseMongoCollection
}

// NewMongoExamplesDataSource crea un datasource respaldado por MongoService (DB por tenant).
func NewMongoExamplesDataSource(mongoService *services.MongoService) *MongoExamplesDataSource {
	return &MongoExamplesDataSource{
		base: services.NewBaseMongoCollection(mongoService, "examples"),
	}
}

func (ds *MongoExamplesDataSource) Create(ctx context.Context, doc models.ExampleInDB) (*models.ExampleInDB, error) {
	if _, err := ds.base.InsertOne(ctx, doc); err != nil {
		return nil, err
	}
	copied := doc
	return &copied, nil
}

func (ds *MongoExamplesDataSource) GetAll(
	ctx context.Context,
	filters filterparams.ExampleFilterParams,
) ([]models.ExampleInDB, int64, error) {
	extraFilter := bson.M{}
	if filters.Search != nil && *filters.Search != "" {
		pattern := bson.Regex{Pattern: *filters.Search, Options: "i"}
		extraFilter["$or"] = bson.A{
			bson.M{"name": pattern},
			bson.M{"description": pattern},
		}
	}

	sort := bson.D{{Key: "createdAt", Value: -1}}
	cursor, total, err := ds.base.FindAll(ctx, extraFilter, filters.BaseFilterParams, sort)
	if err != nil {
		return nil, 0, err
	}
	defer cursor.Close(ctx)

	results := make([]models.ExampleInDB, 0)
	if err := cursor.All(ctx, &results); err != nil {
		return nil, 0, err
	}

	return results, total, nil
}

func (ds *MongoExamplesDataSource) GetByID(ctx context.Context, id string) (*models.ExampleInDB, error) {
	var item models.ExampleInDB
	found, err := ds.base.FindByID(ctx, id, &item)
	if err != nil {
		return nil, err
	}
	if !found {
		return nil, nil
	}
	return &item, nil
}

func (ds *MongoExamplesDataSource) UpdateByID(
	ctx context.Context,
	id string,
	data models.UpdateExample,
	updatedAt int64,
) (*models.ExampleInDB, error) {
	fields := bson.M{
		"updatedAt": updatedAt,
	}
	if data.Name != nil {
		fields["name"] = *data.Name
	}
	if data.Description != nil {
		fields["description"] = *data.Description
	}

	matched, err := ds.base.UpdateByID(ctx, id, fields)
	if err != nil {
		return nil, err
	}
	if !matched {
		return nil, nil
	}

	return ds.GetByID(ctx, id)
}

func (ds *MongoExamplesDataSource) DeleteByID(ctx context.Context, id string, _ int64) (bool, error) {
	return ds.base.SoftDeleteByID(ctx, id)
}
