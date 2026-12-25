package policies

// PolicyDecision encapsula el resultado inmutable de una validación pura de negocio.
type PolicyDecision struct {
	Allowed bool
	Code    string
	Reason  string
}

// Allow retorna una decisión favorable.
func Allow() PolicyDecision {
	return PolicyDecision{
		Allowed: true,
	}
}

// Deny retorna una decisión denegada con código estable y motivo legible.
func Deny(code, reason string) PolicyDecision {
	return PolicyDecision{
		Allowed: false,
		Code:    code,
		Reason:  reason,
	}
}
