package domainerrors

import (
	"encoding/json"
	"errors"
	"net/http"
)

// DomainError representa el contrato estándar de errores HTTP de OKF TEC.
type DomainError struct {
	HTTPStatus int    `json:"-"`
	Detail     string `json:"detail"`
	Code       string `json:"code"`
	Reason     string `json:"reason,omitempty"`
}

func (e *DomainError) Error() string {
	if e.Reason != "" {
		return e.Code + ": " + e.Detail + " (" + e.Reason + ")"
	}
	return e.Code + ": " + e.Detail
}

// NotFound crea un error 404.
func NotFound(code, detail, reason string) *DomainError {
	return &DomainError{
		HTTPStatus: http.StatusNotFound,
		Code:       code,
		Detail:     detail,
		Reason:     reason,
	}
}

// BadRequest crea un error 400.
func BadRequest(code, detail, reason string) *DomainError {
	return &DomainError{
		HTTPStatus: http.StatusBadRequest,
		Code:       code,
		Detail:     detail,
		Reason:     reason,
	}
}

// Conflict crea un error 409.
func Conflict(code, detail, reason string) *DomainError {
	return &DomainError{
		HTTPStatus: http.StatusConflict,
		Code:       code,
		Detail:     detail,
		Reason:     reason,
	}
}

// Internal crea un error 500.
func Internal(code, detail, reason string) *DomainError {
	return &DomainError{
		HTTPStatus: http.StatusInternalServerError,
		Code:       code,
		Detail:     detail,
		Reason:     reason,
	}
}

// WriteJSON serializa payload como JSON con el status HTTP indicado.
func WriteJSON(w http.ResponseWriter, status int, payload any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(payload)
}

// WriteError responde un *DomainError respetando su HTTPStatus, o 500 INTERNAL_ERROR.
func WriteError(w http.ResponseWriter, err error) {
	var domErr *DomainError
	if errors.As(err, &domErr) {
		status := domErr.HTTPStatus
		if status == 0 {
			status = http.StatusInternalServerError
		}
		WriteJSON(w, status, domErr)
		return
	}

	WriteJSON(w, http.StatusInternalServerError, &DomainError{
		HTTPStatus: http.StatusInternalServerError,
		Code:       "INTERNAL_ERROR",
		Detail:     "Ocurrió un error interno en el servidor",
	})
}
