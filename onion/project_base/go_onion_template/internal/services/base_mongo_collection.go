package services

import (
	"context"
	"errors"

	"go.mongodb.org/mongo-driver/v2/bson"
	"go.mongodb.org/mongo-driver/v2/mongo"
	"go.mongodb.org/mongo-driver/v2/mongo/options"

	filterparams "github.com/okf-tec/go-onion-template/internal/filterparams/v1"
	"github.com/okf-tec/go-onion-template/internal/tools"
)

// BaseMongoCollection provee operaciones CRUD comunes respetando soft delete, timestamps en ms y multi-tenant por contexto.
type BaseMongoCollection struct {
	mongoService   *MongoService
	collectionName string
	explicitDB     string
}

// NewBaseMongoCollection configura una colección MongoDB resuelta dinámicamente por contexto de tenant.
func NewBaseMongoCollection(mongoService *MongoService, collectionName string, explicitDB ...string) *BaseMongoCollection {
	exp := ""
	if len(explicitDB) > 0 {
		exp = explicitDB[0]
	}
	return &BaseMongoCollection{
		mongoService:   mongoService,
		collectionName: collectionName,
		explicitDB:     exp,
	}
}

func (b *BaseMongoCollection) resolveCollection(ctx context.Context) (*mongo.Collection, error) {
	if b.mongoService == nil {
		return nil, errors.New("mongoService no inicializado")
	}
	coll := b.mongoService.GetCollectionForContext(ctx, b.collectionName, b.explicitDB)
	if coll == nil {
		return nil, errors.New("cliente MongoDB no inicializado")
	}
	return coll, nil
}

// InsertOne inserta un documento en la colección.
func (b *BaseMongoCollection) InsertOne(ctx context.Context, doc any) (*mongo.InsertOneResult, error) {
	coll, err := b.resolveCollection(ctx)
	if err != nil {
		return nil, err
	}
	return coll.InsertOne(ctx, doc)
}

// FindByID busca un documento activo (isDeleted: false) por id (UUID) y lo decodifica en out.
// Retorna (false, nil) si no existe.
func (b *BaseMongoCollection) FindByID(ctx context.Context, id string, out any) (bool, error) {
	coll, err := b.resolveCollection(ctx)
	if err != nil {
		return false, err
	}
	filter := bson.M{
		"id":        id,
		"isDeleted": false,
	}
	err = coll.FindOne(ctx, filter).Decode(out)
	if err != nil {
		if errors.Is(err, mongo.ErrNoDocuments) {
			return false, nil
		}
		return false, err
	}
	return true, nil
}

// FindAll consulta documentos activos aplicando filtro adicional y paginación desde BaseFilterParams.
// Retorna el cursor abierto (el caller debe cerrarlo) y el conteo total.
func (b *BaseMongoCollection) FindAll(
	ctx context.Context,
	extraFilter bson.M,
	pagination filterparams.BaseFilterParams,
	sort bson.D,
) (*mongo.Cursor, int64, error) {
	coll, err := b.resolveCollection(ctx)
	if err != nil {
		return nil, 0, err
	}
	filter := bson.M{"isDeleted": false}
	for k, v := range extraFilter {
		filter[k] = v
	}

	total, err := coll.CountDocuments(ctx, filter)
	if err != nil {
		return nil, 0, err
	}

	findOpts := options.Find().
		SetSkip(pagination.Offset).
		SetLimit(pagination.Limit)
	if len(sort) > 0 {
		findOpts.SetSort(sort)
	}

	cursor, err := coll.Find(ctx, filter, findOpts)
	if err != nil {
		return nil, 0, err
	}

	return cursor, total, nil
}

// UpdateByID aplica una actualización $set sobre un documento activo y actualiza updatedAt.
// Retorna (false, nil) si no existe el documento activo.
func (b *BaseMongoCollection) UpdateByID(ctx context.Context, id string, fields bson.M) (bool, error) {
	coll, err := b.resolveCollection(ctx)
	if err != nil {
		return false, err
	}
	if fields == nil {
		fields = bson.M{}
	}
	fields["updatedAt"] = tools.NowMillis()

	filter := bson.M{
		"id":        id,
		"isDeleted": false,
	}
	update := bson.M{"$set": fields}

	res, err := coll.UpdateOne(ctx, filter, update)
	if err != nil {
		return false, err
	}
	return res.MatchedCount > 0, nil
}

// SoftDeleteByID marca un documento activo como eliminado (isDeleted: true) y actualiza updatedAt.
// Retorna (false, nil) si no existe el documento activo.
func (b *BaseMongoCollection) SoftDeleteByID(ctx context.Context, id string) (bool, error) {
	coll, err := b.resolveCollection(ctx)
	if err != nil {
		return false, err
	}
	filter := bson.M{
		"id":        id,
		"isDeleted": false,
	}
	update := bson.M{
		"$set": bson.M{
			"isDeleted": true,
			"updatedAt": tools.NowMillis(),
		},
	}

	res, err := coll.UpdateOne(ctx, filter, update)
	if err != nil {
		return false, err
	}
	return res.MatchedCount > 0, nil
}
