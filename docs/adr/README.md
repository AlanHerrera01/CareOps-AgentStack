# CareOps AI · Decisiones de arquitectura para AWS desde Cero 2026

[Inicio](../../README.md) · [Arquitectura AWS y evidencias](../architecture/aws.md) · [Demostración](../hackathon/recorrido.md)

Los registros de decisiones técnicas (ADR) explican por qué se eligió cada alternativa. El estado **aceptado** indica una decisión de diseño. Para conocer qué se ejecuta en la hackathon, consulta el [despliegue local](../../docker-compose.yml) y la [ficha del jurado](../hackathon/submission.md).

## Lectura recomendada para evaluar AWS

- **Contenedores y cómputo.** El ADR 0005 documenta la base de Docker utilizada en local. Amazon EC2 es el alojamiento propuesto.
- **Datos y evidencia.** Los ADR 0012 a 0014 delimitan la API actual y SQLite. La persistencia en DynamoDB y el archivo de evidencias en S3 requieren nuevas integraciones.
- **Identidad y observabilidad.** Los ADR 0004 y 0011 describen registros y autorización. CloudWatch e IAM forman parte del diseño futuro. El rol de demostración se selecciona en el navegador.
- **Agentes.** Los ADR 0007 a 0010 conservan decisiones sobre adaptadores y ensayos. La interfaz simula los agentes. El acceso a Amazon Bedrock figura como bloqueado en la demo.

## Índice de decisiones aceptadas

| ADR | Decisión |
| --- | --- |
| [0001](0001-monorepo-and-clean-architecture.md) | Monorepositorio y límites entre capas |
| [0002](0002-backend-and-frontend-runtime.md) | FastAPI y React con Vite |
| [0003](0003-pinned-toolchain.md) | Versiones de herramientas y entornos reproducibles |
| [0004](0004-configuration-logging-and-errors.md) | Configuración tipada, registros JSON y errores |
| [0005](0005-hardened-containers.md) | Contenedores sin privilegios y sistema de archivos de solo lectura |
| [0006](0006-quality-gates-and-e2e.md) | Controles de calidad y pruebas de extremo a extremo |
| [0007](0007-python-adk-runtime.md) | Entorno Python ADK para agentes |
| [0008](0008-gemini-model-strategy.md) | Modelos de Gemini y respuestas estructuradas |
| [0009](0009-mcp-transport-and-trust.md) | Transporte MCP y confianza en herramientas |
| [0010](0010-sandbox-strategy.md) | Alternativas de aislamiento con Sandcovery y Docker |
| [0011](0011-human-in-the-loop.md) | Aprobación humana de cambios de estado |
| [0012](0012-versioned-api-contract.md) | Contratos versionados de API |
| [0013](0013-sqlite-persistence-and-migrations.md) | Persistencia en SQLite y migraciones explícitas |
| [0014](0014-read-only-api-and-pagination.md) | API de consulta y paginación por cursor |

## Registrar una decisión nueva

Usa el siguiente número disponible, la fecha ISO, el estado, el contexto, la decisión, sus consecuencias y las alternativas descartadas. Enlaza el código y las pruebas relacionados. Conserva el texto de los ADR aceptados. Si una decisión cambia, crea otro registro que indique cuál reemplaza y actualiza el índice. Los estados posibles son `Proposed`, `Accepted`, `Superseded` y `Deprecated`.
