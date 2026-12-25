package core

import (
	"context"

	"github.com/okf-tec/go-onion-template/internal/config"
	"github.com/okf-tec/go-onion-template/internal/services"
)

// Services agrupa los servicios de infraestructura inicializados.
type Services struct {
	Mongo *services.MongoService
}

// InitServices conecta y prepara los servicios configurados.
func InitServices(ctx context.Context, cfg config.Config) (*Services, error) {
	mongoSvc := services.NewMongoService(cfg.MongoURL, cfg.MongoDB)
	if err := mongoSvc.Connect(ctx); err != nil {
		return nil, err
	}
	if err := mongoSvc.CreateIndexes(ctx); err != nil {
		_ = mongoSvc.Close(ctx)
		return nil, err
	}

	return &Services{
		Mongo: mongoSvc,
	}, nil
}

// CloseServices libera ordenadamente los recursos de infraestructura.
func CloseServices(ctx context.Context, s *Services) error {
	if s == nil || s.Mongo == nil {
		return nil
	}
	return s.Mongo.Close(ctx)
}
