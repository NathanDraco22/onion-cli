tenant_context_template = '''from contextvars import ContextVar

from fastapi import Header

from core.errors import DomainError

TENANT_HEADER = "X-Servin"

_current_tenant: ContextVar[str | None] = ContextVar("current_tenant", default=None)


def set_current_tenant(tenant_id: str | None) -> None:
    """Asigna el identificador de tenant (servin) en el contexto actual."""
    _current_tenant.set(tenant_id)


def get_current_tenant() -> str | None:
    """Obtiene el identificador de tenant (servin) del contexto actual."""
    return _current_tenant.get()


def require_current_tenant() -> str:
    """Obtiene el tenant actual o lanza DomainError si no está definido."""
    tenant_id = _current_tenant.get()
    if not tenant_id:
        raise DomainError.bad_request(
            code="TENANT_REQUIRED",
            detail=f"El header {TENANT_HEADER} es obligatorio",
            reason="missing_tenant_context",
        )
    return tenant_id


async def require_tenant(
    x_servin: str | None = Header(default=None, alias=TENANT_HEADER),
) -> str:
    """Dependencia FastAPI que valida y fija el tenant en ContextVar."""
    tenant_id = (x_servin or "").strip()
    if not tenant_id:
        raise DomainError.bad_request(
            code="TENANT_REQUIRED",
            detail=f"El header {TENANT_HEADER} es obligatorio",
            reason="missing_x_servin_header",
        )
    set_current_tenant(tenant_id)
    return tenant_id
'''


def get_tenant_context_template() -> str:
    return tenant_context_template
