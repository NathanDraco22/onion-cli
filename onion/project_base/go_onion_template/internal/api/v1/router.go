package v1

import (
	"github.com/go-chi/chi/v5"

	examplesapi "github.com/okf-tec/go-onion-template/internal/api/v1/examples"
	"github.com/okf-tec/go-onion-template/internal/core/tenant"
	examplesrepo "github.com/okf-tec/go-onion-template/internal/repos/v1/examples"
)

// RegisterV1Routers monta todos los routers de la versión v1 en el mux principal.
func RegisterV1Routers(r chi.Router, examplesRepo examplesrepo.ExamplesRepository) {
	r.Route("/api/v1", func(v1 chi.Router) {
		v1.Use(tenant.RequireTenant)

		examplesController := examplesapi.NewExamplesController(examplesRepo)
		v1.Mount("/examples", examplesapi.NewExamplesRouter(examplesController))

		// ONION:V1_ROUTERS
	})
}
