package tenant

import (
	"context"
	"strings"
)

const (
	// HeaderServin es el header principal para identificar el tenant (DB por tenant).
	HeaderServin = "X-Servin"
	// HeaderTenantAlias es el alias soportado para el header de tenant.
	HeaderTenantAlias = "X-Tenant-Nickname"
	// HeaderBranch es el header principal para identificar la sucursal.
	HeaderBranch = "X-Branch"
	// HeaderBranchID es el alias soportado para el header de sucursal.
	HeaderBranchID = "X-Branch-Id"
)

// AppContext almacena la información de tenant y sucursal asociada a la petición.
type AppContext struct {
	Nickname string
	BranchID string
}

type contextKey struct{}

// WithTenant inyecta el AppContext en el context.Context.
func WithTenant(ctx context.Context, appCtx AppContext) context.Context {
	return context.WithValue(ctx, contextKey{}, appCtx)
}

// FromContext extrae el AppContext desde el context.Context.
func FromContext(ctx context.Context) (AppContext, bool) {
	if ctx == nil {
		return AppContext{}, false
	}
	appCtx, ok := ctx.Value(contextKey{}).(AppContext)
	return appCtx, ok
}

// CurrentTenant retorna el nickname del tenant activo en el contexto, o cadena vacía.
func CurrentTenant(ctx context.Context) string {
	appCtx, ok := FromContext(ctx)
	if !ok {
		return ""
	}
	return appCtx.Nickname
}

// ResolveDatabase resuelve el nombre de base de datos con prioridad:
// explicitDB > CurrentTenant(ctx) > defaultDB.
func ResolveDatabase(ctx context.Context, explicitDB, defaultDB string) string {
	if db := strings.TrimSpace(explicitDB); db != "" {
		return db
	}
	if db := strings.TrimSpace(CurrentTenant(ctx)); db != "" {
		return db
	}
	return strings.TrimSpace(defaultDB)
}
