package config

import (
	"os"

	"github.com/joho/godotenv"
)

// Config concentra la configuración de arranque del servidor.
type Config struct {
	Port     string
	Mode     string
	MongoURL string
	MongoDB  string
}

// Load carga variables desde .env (si existe) y aplica defaults sensatos.
func Load() Config {
	// En producción/contenedores .env puede no existir; ignorar el error.
	_ = godotenv.Load()

	return Config{
		Port:     getEnv("PORT", "8080"),
		Mode:     getEnv("MODE", "DEV"),
		MongoURL: getEnv("MONGO_URL", "mongodb://localhost:27017"),
		MongoDB:  getEnv("MONGO_DB", "MyDatabase"),
	}
}

func getEnv(key, fallback string) string {
	if value, ok := os.LookupEnv(key); ok && value != "" {
		return value
	}
	return fallback
}
