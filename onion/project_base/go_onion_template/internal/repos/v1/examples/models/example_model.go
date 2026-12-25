package models

// BaseExample contiene los campos base de la entidad Example.
type BaseExample struct {
	Name        string `json:"name" bson:"name"`
	Description string `json:"description,omitempty" bson:"description,omitempty"`
}

// CreateExample representa el payload para crear un Example.
type CreateExample struct {
	BaseExample `bson:",inline"`
}

// UpdateExample representa el payload parcial (PATCH) para actualizar un Example.
type UpdateExample struct {
	Name        *string `json:"name,omitempty" bson:"name,omitempty"`
	Description *string `json:"description,omitempty" bson:"description,omitempty"`
}

// ExampleInDB representa la entidad persistida y expuesta por la API.
type ExampleInDB struct {
	ID string `json:"id" bson:"id"`
	BaseExample `bson:",inline"`
	CreatedAt int64 `json:"createdAt" bson:"createdAt"`
	UpdatedAt int64 `json:"updatedAt" bson:"updatedAt"`
	IsDeleted bool  `json:"isDeleted" bson:"isDeleted"`
}
