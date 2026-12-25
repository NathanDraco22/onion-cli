domain_error_template = '''from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class DomainError(Exception):
    """Error de dominio estructurado según contrato {detail, code, reason}."""

    def __init__(
        self,
        status_code: int,
        code: str,
        detail: str,
        reason: str = "",
    ) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail
        self.reason = reason

    def to_dict(self) -> dict[str, Any]:
        return {
            "detail": self.detail,
            "code": self.code,
            "reason": self.reason,
        }

    @classmethod
    def bad_request(cls, code: str, detail: str, reason: str = "") -> "DomainError":
        return cls(status_code=400, code=code, detail=detail, reason=reason)

    @classmethod
    def not_found(cls, code: str, detail: str, reason: str = "") -> "DomainError":
        return cls(status_code=404, code=code, detail=detail, reason=reason)

    @classmethod
    def conflict(cls, code: str, detail: str, reason: str = "") -> "DomainError":
        return cls(status_code=409, code=code, detail=detail, reason=reason)

    @classmethod
    def internal(
        cls,
        code: str = "INTERNAL_ERROR",
        detail: str = "Ocurrió un error interno en el servidor",
        reason: str = "",
    ) -> "DomainError":
        return cls(status_code=500, code=code, detail=detail, reason=reason)


def _validation_error_code(errors: list[dict[str, Any]]) -> str:
    for err in errors:
        loc = err.get("loc", ())
        if loc and loc[0] == "query":
            return "INVALID_FILTER_PARAM"
        if err.get("type") == "json_invalid":
            return "INVALID_JSON_BODY"
    return "VALIDATION_ERROR"


def register_domain_error_handler(app: FastAPI) -> None:
    """Registra los handlers globales de error en la aplicación FastAPI."""

    @app.exception_handler(DomainError)
    async def domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_dict(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        errors = exc.errors()
        code = _validation_error_code(errors)
        first = errors[0] if errors else {}
        detail = str(first.get("msg", "Error de validación en la petición"))
        loc = ".".join(str(part) for part in first.get("loc", ()))
        return JSONResponse(
            status_code=400,
            content={
                "detail": detail,
                "code": code,
                "reason": loc,
            },
        )

    @app.exception_handler(Exception)
    async def internal_error_handler(_: Request, __: Exception) -> JSONResponse:
        err = DomainError.internal()
        return JSONResponse(
            status_code=err.status_code,
            content=err.to_dict(),
        )
'''


def get_domain_error_template() -> str:
    return domain_error_template
