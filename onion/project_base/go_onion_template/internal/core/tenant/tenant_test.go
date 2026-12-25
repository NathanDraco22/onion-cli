package tenant_test

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"

	domainerrors "github.com/okf-tec/go-onion-template/internal/core/errors"
	"github.com/okf-tec/go-onion-template/internal/core/tenant"
)

func TestContextHelpers(t *testing.T) {
	emptyCtx := context.Background()
	if _, ok := tenant.FromContext(emptyCtx); ok {
		t.Fatal("esperado ok=false en contexto sin tenant")
	}
	if got := tenant.CurrentTenant(emptyCtx); got != "" {
		t.Fatalf("esperado tenant vacío, obtenido %q", got)
	}

	appCtx := tenant.AppContext{
		Nickname: "acme_corp",
		BranchID: "branch-1",
	}
	ctx := tenant.WithTenant(emptyCtx, appCtx)

	gotCtx, ok := tenant.FromContext(ctx)
	if !ok {
		t.Fatal("esperado ok=true después de WithTenant")
	}
	if gotCtx != appCtx {
		t.Fatalf("esperado %+v, obtenido %+v", appCtx, gotCtx)
	}
	if got := tenant.CurrentTenant(ctx); got != "acme_corp" {
		t.Fatalf("esperado acme_corp, obtenido %q", got)
	}
}

func TestResolveDatabase(t *testing.T) {
	ctxWithTenant := tenant.WithTenant(context.Background(), tenant.AppContext{Nickname: "tenant_db"})
	ctxEmpty := context.Background()

	if got := tenant.ResolveDatabase(ctxWithTenant, "explicit_db", "default_db"); got != "explicit_db" {
		t.Fatalf("esperado explicit_db, obtenido %q", got)
	}
	if got := tenant.ResolveDatabase(ctxWithTenant, "", "default_db"); got != "tenant_db" {
		t.Fatalf("esperado tenant_db, obtenido %q", got)
	}
	if got := tenant.ResolveDatabase(ctxEmpty, "", "default_db"); got != "default_db" {
		t.Fatalf("esperado default_db, obtenido %q", got)
	}
}

func TestRequireTenant_MissingHeader(t *testing.T) {
	handler := tenant.RequireTenant(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusOK)
	}))

	req := httptest.NewRequest(http.MethodGet, "/api/v1/examples", nil)
	rec := httptest.NewRecorder()
	handler.ServeHTTP(rec, req)

	if rec.Code != http.StatusBadRequest {
		t.Fatalf("esperado status 400, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}

	var got domainerrors.DomainError
	if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
		t.Fatalf("error JSON inválido: %v", err)
	}
	if got.Code != "TENANT_REQUIRED" {
		t.Fatalf("esperado code TENANT_REQUIRED, obtenido %q", got.Code)
	}
}

func TestRequireTenant_InvalidAndReservedSlugs(t *testing.T) {
	handler := tenant.RequireTenant(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusOK)
	}))

	cases := []string{
		"a",
		"ACME",
		"acme corp",
		"acme.corp",
		"-acme",
		"admin",
		"local",
		"config",
	}

	for _, slug := range cases {
		t.Run(slug, func(t *testing.T) {
			req := httptest.NewRequest(http.MethodGet, "/api/v1/examples", nil)
			req.Header.Set(tenant.HeaderServin, slug)
			rec := httptest.NewRecorder()
			handler.ServeHTTP(rec, req)

			if rec.Code != http.StatusBadRequest {
				t.Fatalf("slug %q: esperado status 400, obtenido %d (body: %s)", slug, rec.Code, rec.Body.String())
			}

			var got domainerrors.DomainError
			if err := json.Unmarshal(rec.Body.Bytes(), &got); err != nil {
				t.Fatalf("error JSON inválido: %v", err)
			}
			if got.Code != "TENANT_INVALID" {
				t.Fatalf("slug %q: esperado code TENANT_INVALID, obtenido %q", slug, got.Code)
			}
		})
	}
}

func TestRequireTenant_ValidAliasAndBranch(t *testing.T) {
	var captured tenant.AppContext
	var capturedOK bool

	handler := tenant.RequireTenant(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		captured, capturedOK = tenant.FromContext(r.Context())
		w.WriteHeader(http.StatusOK)
	}))

	req := httptest.NewRequest(http.MethodGet, "/api/v1/examples", nil)
	req.Header.Set(tenant.HeaderTenantAlias, "  acme-01  ")
	req.Header.Set(tenant.HeaderBranch, "  suc-centro  ")
	rec := httptest.NewRecorder()
	handler.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("esperado status 200, obtenido %d (body: %s)", rec.Code, rec.Body.String())
	}
	if !capturedOK {
		t.Fatal("esperado AppContext propagado en el request context")
	}
	if captured.Nickname != "acme-01" || captured.BranchID != "suc-centro" {
		t.Fatalf("AppContext inesperado: %+v", captured)
	}
}
