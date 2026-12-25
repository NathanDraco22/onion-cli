# go-onion-template

Template base de API REST en **Go 1.27** con **Arquitectura Onion** y convenciones **OKF TEC** (`chi/v5`, `mongo-driver/v2`, `godotenv`).

## Arquitectura

La dependencia fluye de afuera hacia adentro:

```text
cmd/server/main.go
  └── internal/api/v1/          (Routers y Controllers HTTP)
        └── internal/repos/v1/  (Repositories, Models y DataSources)
              ├── internal/services/      (MongoService, BaseMongoCollection)
              ├── internal/filterparams/  (FilterParams puros y validados)
              ├── internal/responses/     (ListResponse[T])
              ├── internal/core/errors/   (DomainError: detail/code/reason)
              ├── internal/core/policies/ (PolicyDecision inmutable)
              └── internal/tools/         (Utilidades puras como NowMillis)
```

- **Regla #2 (Policy Objects):** las decisiones de negocio puras viven en `internal/core/policies/`.
- **Regla #3 (Contrato de Errores):** `DomainError` responde `{ "detail", "code", "reason?" }`.
- **Regla #4 (FilterParams):** todos los filtros y paginación viajan en structs `*FilterParams` validados en `internal/filterparams/v1/`, sin importar `repos/` ni `services/`.

## Variables de entorno

Copia `.env.example` a `.env`:

| Variable | Default | Descripción |
| --- | --- | --- |
| `PORT` | `8080` | Puerto HTTP del servidor |
| `MODE` | `DEV` | Entorno (`DEV`, `PROD`, `TEST`) |
| `MONGO_URL` | `mongodb://localhost:27017` | URI de conexión a MongoDB |
| `MONGO_DB` | `MyDatabase` | Nombre de la base de datos por defecto |

> En modo `DEV`, si no se inicia MongoDB o no se define `USE_MONGO=true`, el servidor arranca igualmente usando `InMemoryExamplesDataSource` para pruebas rápidas.

## Comandos

```powershell
# Resolver dependencias
go mod tidy

# Ejecutar el servidor
go run ./cmd/server

# Ejecutar análisis estático
go vet ./...

# Compilar todo
go build ./...

# Ejecutar tests
go test -v ./...
```

## Estructura de carpetas

```text
go-onion-template/
├── cmd/
│   └── server/
│       └── main.go
├── internal/
│   ├── api/v1/
│   │   ├── router.go
│   │   └── examples/
│   │       ├── examples_controller.go
│   │       ├── examples_router.go
│   │       └── examples_router_test.go
│   ├── config/
│   │   └── config.go
│   ├── core/
│   │   ├── services_initializer.go
│   │   ├── errors/
│   │   │   └── domain_error.go
│   │   └── policies/
│   │       └── decision.go
│   ├── filterparams/v1/
│   │   ├── base_filter_params.go
│   │   ├── example_filter_params.go
│   │   └── example_filter_params_test.go
│   ├── repos/v1/examples/
│   │   ├── examples_repository.go
│   │   ├── data/
│   │   │   ├── examples_datasource.go
│   │   │   └── examples_mongo_datasource.go
│   │   └── models/
│   │       └── example_model.go
│   ├── responses/v1/
│   │   └── list_response.go
│   ├── services/
│   │   ├── base_mongo_collection.go
│   │   └── mongo_service.go
│   └── tools/
│       └── time_tools.go
├── .env.example
├── .gitignore
├── Dockerfile
├── go.mod
└── README.md
```

## Endpoints de ejemplo

- `GET /health` — verificación de estado del servidor
- `POST /api/v1/examples` — crear registro
- `GET /api/v1/examples?offset=0&limit=50&search=` — listar paginado (`ListResponse[ExampleInDB]`)
- `GET /api/v1/examples/{exampleID}` — obtener por ID
- `PATCH /api/v1/examples/{exampleID}` — actualizar parcialmente
- `DELETE /api/v1/examples/{exampleID}` — borrado lógico (`isDeleted: true`)
