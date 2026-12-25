package tools

import "time"

// NowMillis devuelve el timestamp Unix actual en milisegundos.
func NowMillis() int64 {
	return time.Now().UnixMilli()
}
