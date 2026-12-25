package tenant

import (
	"net/http"
	"regexp"
	"strings"

	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
)

var tenantSlugRegex = regexp.MustCompile(`^[a-z0-9][a-z0-9_-]{1,62}$`)

var reservedTenants = map[string]struct{}{
	"admin":  {},
	"local":  {},
	"config": {},
}

// ValidateTenantSlug valida que el slug cumpla el formato permitido y no sea reservado.
func ValidateTenantSlug(slug string) bool {
	if _, isReserved := reservedTenants[slug]; isReserved {
		return false
	}
	return tenantSlugRegex.MatchString(slug)
}

// RequireTenant exige un header de tenant válido (X-Servin o alias X-Tenant-Nickname)
// e inyecta el AppContext en el request context.
func RequireTenant(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		slug := strings.TrimSpace(r.Header.Get(HeaderServin))
		if slug == "" {
			slug = strings.TrimSpace(r.Header.Get(HeaderTenantAlias))
		}
		if slug == "" {
			domainerrors.WriteError(w, domainerrors.BadRequest(
				"TENANT_REQUIRED",
				"missing X-Servin header",
				"el header X-Servin es obligatorio",
			))
			return
		}
		if !ValidateTenantSlug(slug) {
			domainerrors.WriteError(w, domainerrors.BadRequest(
				"TENANT_INVALID",
				"invalid tenant slug",
				"slug de tenant no válido o reservado",
			))
			return
		}

		branchID := strings.TrimSpace(r.Header.Get(HeaderBranch))
		if branchID == "" {
			branchID = strings.TrimSpace(r.Header.Get(HeaderBranchID))
		}

		ctx := WithTenant(r.Context(), AppContext{
			Nickname: slug,
			BranchID: branchID,
		})
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}
