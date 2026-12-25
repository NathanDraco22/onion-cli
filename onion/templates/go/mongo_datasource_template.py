from onion.utils.string_utils import get_entity_name_variations


def get_go_mongo_datasource_template(entity_name: str, version: int, module_path: str) -> str:
    """Genera el template de MongoDataSource en Go usando BaseMongoCollection."""
    v = get_entity_name_variations(entity_name)

    return f"""package data

import (
\t"context"

\t"go.mongodb.org/mongo-driver/v2/bson"

\tfilterparams "{module_path}/internal/filterparams/v{version}"
\t"{module_path}/internal/repos/v{version}/{v.plural_name}/models"
\t"{module_path}/internal/services"
)

// Mongo{v.Name_plural}DataSource implementa {v.Name_plural}DataSource sobre MongoDB usando BaseMongoCollection.
type Mongo{v.Name_plural}DataSource struct {{
\tbase *services.BaseMongoCollection
}}

// NewMongo{v.Name_plural}DataSource crea un datasource respaldado por MongoService (DB por tenant).
func NewMongo{v.Name_plural}DataSource(mongoService *services.MongoService) *Mongo{v.Name_plural}DataSource {{
\treturn &Mongo{v.Name_plural}DataSource{{
\t\tbase: services.NewBaseMongoCollection(mongoService, "{v.plural_name}"),
\t}}
}}

func (ds *Mongo{v.Name_plural}DataSource) Create(ctx context.Context, doc models.{v.Name}InDB) (*models.{v.Name}InDB, error) {{
\tif _, err := ds.base.InsertOne(ctx, doc); err != nil {{
\t\treturn nil, err
\t}}
\tcopied := doc
\treturn &copied, nil
}}

func (ds *Mongo{v.Name_plural}DataSource) GetAll(
\tctx context.Context,
\tfilters filterparams.{v.Name}FilterParams,
) ([]models.{v.Name}InDB, int64, error) {{
\textraFilter := bson.M{{}}
\tif filters.Search != nil && *filters.Search != "" {{
\t\tpattern := bson.Regex{{Pattern: *filters.Search, Options: "i"}}
\t\textraFilter["$or"] = bson.A{{
\t\t\tbson.M{{"name": pattern}},
\t\t\tbson.M{{"description": pattern}},
\t\t}}
\t}}

\tsort := bson.D{{{{Key: "createdAt", Value: -1}}}}
\tcursor, total, err := ds.base.FindAll(ctx, extraFilter, filters.BaseFilterParams, sort)
\tif err != nil {{
\t\treturn nil, 0, err
\t}}
\tdefer cursor.Close(ctx)

\tresults := make([]models.{v.Name}InDB, 0)
\tif err := cursor.All(ctx, &results); err != nil {{
\t\treturn nil, 0, err
\t}}

\treturn results, total, nil
}}

func (ds *Mongo{v.Name_plural}DataSource) GetByID(ctx context.Context, id string) (*models.{v.Name}InDB, error) {{
\tvar item models.{v.Name}InDB
\tfound, err := ds.base.FindByID(ctx, id, &item)
\tif err != nil {{
\t\treturn nil, err
\t}}
\tif !found {{
\t\treturn nil, nil
\t}}
\treturn &item, nil
}}

func (ds *Mongo{v.Name_plural}DataSource) UpdateByID(
\tctx context.Context,
\tid string,
\tdata models.Update{v.Name},
\tupdatedAt int64,
) (*models.{v.Name}InDB, error) {{
\tfields := bson.M{{
\t\t"updatedAt": updatedAt,
\t}}
\tif data.Name != nil {{
\t\tfields["name"] = *data.Name
\t}}
\tif data.Description != nil {{
\t\tfields["description"] = *data.Description
\t}}

\tmatched, err := ds.base.UpdateByID(ctx, id, fields)
\tif err != nil {{
\t\treturn nil, err
\t}}
\tif !matched {{
\t\treturn nil, nil
\t}}

\treturn ds.GetByID(ctx, id)
}}

func (ds *Mongo{v.Name_plural}DataSource) DeleteByID(ctx context.Context, id string, _ int64) (bool, error) {{
\treturn ds.base.SoftDeleteByID(ctx, id)
}}
"""
