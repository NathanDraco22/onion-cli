package responses

// ListResponse envuelve listas paginadas según el contrato OKF TEC.
type ListResponse[T any] struct {
	Count int64 `json:"count"`
	Data  []T   `json:"data"`
}

// NewListResponse garantiza que Data nunca sea nil al serializar a JSON.
func NewListResponse[T any](data []T, count int64) ListResponse[T] {
	if data == nil {
		data = []T{}
	}
	return ListResponse[T]{
		Count: count,
		Data:  data,
	}
}
