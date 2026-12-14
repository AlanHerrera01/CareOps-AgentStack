# CareOps AI · Desarrollo para la Hackathon AWS desde Cero 2026

[Hackathon AWS desde Cero 2026](../README.md) · [Arquitectura AWS](architecture/aws.md) · [Guía del frontend](../frontend/README.md)

## Reproducir la versión del jurado

Desde la raíz ejecuta `docker compose up -d --build --wait`. Abre [Conexión con la API](http://localhost:8080/conexion.html) y sigue la [guía de la demo](hackathon/recorrido.md). Esta ruta usa el proxy de Nginx en el puerto 8080. El procedimiento siguiente permite desarrollar el backend por separado. Si Docker ya ocupa el puerto 8000, detén el entorno con `docker compose stop` antes de iniciar Uvicorn.

## Desarrollo del backend en Windows

Usa Python 3.12. Desde la raíz instala las dependencias y prepara SQLite antes de iniciar la API.

```powershell
py -3.12 -m venv backend\.venv
backend\.venv\Scripts\python -m pip install --upgrade pip
backend\.venv\Scripts\pip install -e "backend[dev]"
Set-Location backend
.\.venv\Scripts\careops-db.exe
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

En otra terminal, comprueba la API.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health
Start-Process http://127.0.0.1:8000/docs
```

Respuesta esperada en desarrollo local. En Docker el entorno es `production`.

```json
{
  "status": "ok",
  "service": "CareOps AI",
  "version": "0.1.0",
  "environment": "development"
}
```

Ejecuta estas comprobaciones desde `backend/`:

```powershell
.\.venv\Scripts\python -m ruff check app tests
.\.venv\Scripts\python -m ruff format --check app tests
.\.venv\Scripts\python -m mypy app tests
.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing
```

La cobertura incluye ramas y exige un mínimo del 95 %.

### Preparar SQLite

Desde `backend/`, `.\.venv\Scripts\careops-db.exe` aplica las migraciones y carga 9 servicios, 10 dependencias y 5 procesos sintéticos. Puedes repetir el comando sin duplicar el catálogo. La API y el comando deben usar el mismo directorio de trabajo. Si falta el esquema, las consultas devuelven `503` aunque la ruta de salud responda.

| Variable | Función | Valor local predeterminado |
| --- | --- | --- |
| `CAREOPS_DATABASE_URL` | Ruta de SQLite para SQLAlchemy | `sqlite+pysqlite:///./careops.db` |
| `CAREOPS_DATABASE_ECHO` | Registrar consultas SQL | `false` |

La aplicación acepta URL de SQLite. En Compose, la base se prepara en `/tmp/careops.db` sobre un volumen temporal. La [propuesta para DynamoDB](architecture/aws.md) requiere implementar un adaptador de persistencia y operaciones de escritura.

### Comprobar las consultas del video

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/catalog/services?tier=critical"
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/catalog/workflows"
Invoke-RestMethod "http://127.0.0.1:8000/api/v1/incidents"
```

El catálogo inicial contiene seis servicios críticos. Los incidentes generados por el simulador permanecen en el navegador. Consulta el [contrato de lectura](api/api-contract.md) para revisar filtros y paginación.

## Inspección HTTPS en Windows

En un equipo con el certificado público de Avast ya instalado, puedes compilar desde la raíz con BuildKit. Verifica que el certificado corresponde a tu instalación y mantén activa la validación TLS.

```powershell
$env:COMPOSE_DISABLE_ENV_FILE = "1"
$cert = Get-ChildItem Cert:\LocalMachine\Root | Where-Object Subject -Like 'CN=Avast Web/Mail Shield Root,*' | Select-Object -First 1
if (!$cert) { throw "Avast public root certificate not found" }
$env:CAREOPS_BUILD_CA = "-----BEGIN CERTIFICATE-----`n" + [Convert]::ToBase64String($cert.RawData,'InsertLineBreaks') + "`n-----END CERTIFICATE-----`n"
docker compose -f docker-compose.yml -f compose.build-ca.yaml up -d --build --wait
```

## Desarrollo y control de calidad

Consulta la [configuración de CI](../.github/workflows/ci.yml) y el [procedimiento de pruebas del frontend](../frontend/README.md). Los trabajos de CI cubren backend, frontend y pruebas en Chromium con Compose.

Cuando `CI` está definido, Playwright aplica la configuración para integración continua. Consulta [playwright.config.ts](../frontend/playwright.config.ts) para comprobar el comportamiento de `E2E_URL` y el ciclo de vida de Compose.

### Convenciones

Usa `snake_case` en Python, `camelCase` en TypeScript y `PascalCase` para clases y componentes. Los archivos TypeScript usan `kebab-case` y las variables de entorno, `UPPER_SNAKE_CASE`. Las rutas REST usan nombres plurales bajo `/api/v1`. Las pruebas siguen `test_<behavior>.py` y `<feature>.test.ts(x)`.

El proyecto sigue [Conventional Commits](https://www.conventionalcommits.org/) en la rama principal `main`. Ejemplo de mensaje para un cambio de documentación en la arquitectura de AWS.

```text
docs(architecture): document AWS deployment proposal
```

Los materiales audiovisuales de la presentación y el laboratorio anterior quedan fuera del repositorio. La compilación de Docker solo requiere los directorios de frontend y backend.
