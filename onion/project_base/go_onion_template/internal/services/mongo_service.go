package services

import (
	"context"
	"fmt"

	"go.mongodb.org/mongo-driver/v2/bson"
	"go.mongodb.org/mongo-driver/v2/mongo"
	"go.mongodb.org/mongo-driver/v2/mongo/options"

	"github.com/okf-tec/go-onion-template/internal/core/tenant"
)

// MongoService administra la conexión y colecciones de MongoDB.
type MongoService struct {
	mongoURL  string
	defaultDB string
	client    *mongo.Client
}

// NewMongoService crea una instancia de MongoService sin abrir conexión aún.
func NewMongoService(mongoURL, defaultDB string) *MongoService {
	return &MongoService{
		mongoURL:  mongoURL,
		defaultDB: defaultDB,
	}
}

// Connect inicializa el cliente de MongoDB usando mongo-driver/v2.
func (s *MongoService) Connect(ctx context.Context) error {
	if s.client != nil {
		return nil
	}

	clientOpts := options.Client().ApplyURI(s.mongoURL)
	client, err := mongo.Connect(clientOpts)
	if err != nil {
		return fmt.Errorf("error conectando a MongoDB: %w", err)
	}

	if err := client.Ping(ctx, nil); err != nil {
		_ = client.Disconnect(ctx)
		return fmt.Errorf("error haciendo ping a MongoDB: %w", err)
	}

	s.client = client
	return nil
}

// Ping verifica que el servidor de MongoDB responda.
func (s *MongoService) Ping(ctx context.Context) error {
	if s.client == nil {
		return fmt.Errorf("cliente MongoDB no inicializado")
	}
	return s.client.Ping(ctx, nil)
}

// GetCollectionForContext retorna una colección resolviendo la DB por contexto (explicitDB > tenant > defaultDB).
func (s *MongoService) GetCollectionForContext(ctx context.Context, collectionName string, explicitDB ...string) *mongo.Collection {
	if s.client == nil {
		return nil
	}
	exp := ""
	if len(explicitDB) > 0 {
		exp = explicitDB[0]
	}
	dbName := tenant.ResolveDatabase(ctx, exp, s.defaultDB)
	return s.client.Database(dbName).Collection(collectionName)
}

// GetCollection retorna una colección de la base de datos por defecto.
func (s *MongoService) GetCollection(collectionName string) *mongo.Collection {
	return s.GetCollectionForContext(context.Background(), collectionName)
}

// CreateIndexes crea los índices base del proyecto en la base de datos por defecto.
func (s *MongoService) CreateIndexes(ctx context.Context) error {
	return s.CreateIndexesForTenant(ctx, s.defaultDB)
}

// CreateIndexesForTenant crea los índices base de examples en la base de datos del tenant indicada.
func (s *MongoService) CreateIndexesForTenant(ctx context.Context, databaseName string) error {
	if s.client == nil {
		return fmt.Errorf("cliente MongoDB no inicializado")
	}

	dbName := tenant.ResolveDatabase(ctx, databaseName, s.defaultDB)
	examplesColl := s.client.Database(dbName).Collection("examples")
	indexes := []mongo.IndexModel{
		{
			Keys:    bson.D{{Key: "id", Value: 1}},
			Options: options.Index().SetUnique(true),
		},
		{
			Keys: bson.D{{Key: "isDeleted", Value: 1}, {Key: "createdAt", Value: -1}},
		},
		{
			Keys: bson.D{{Key: "name", Value: 1}},
		},
	}

	if _, err := examplesColl.Indexes().CreateMany(ctx, indexes); err != nil {
		return fmt.Errorf("error creando índices en examples (%s): %w", dbName, err)
	}

	return nil
}

// Close cierra la conexión del cliente MongoDB.
func (s *MongoService) Close(ctx context.Context) error {
	if s.client == nil {
		return nil
	}
	err := s.client.Disconnect(ctx)
	s.client = nil
	return err
}
