package examples

import "github.com/go-chi/chi/v5"

// NewExamplesRouter registra los endpoints CRUD para Example.
func NewExamplesRouter(controller *ExamplesController) chi.Router {
	r := chi.NewRouter()

	r.Post("/", controller.CreateExample)
	r.Get("/", controller.GetAllExamples)
	r.Get("/{exampleID}", controller.GetExampleByID)
	r.Patch("/{exampleID}", controller.UpdateExampleByID)
	r.Delete("/{exampleID}", controller.DeleteExampleByID)

	return r
}
