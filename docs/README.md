# CareOps AI · Hackathon AWS desde Cero 2026

**Alan Herrera** · Proyecto individual · Código Facilito y Amazon Web Services

En el Centro Médico San Gabriel, ficticio, coinciden dos fallas. La agenda deja a 25 personas y tres consultorios sin alternativa. Dos usuarios pueden recurrir a otra impresora. CareOps AI ayuda a priorizar citas y a verificar que recepción vuelva a trabajar.

[Presentación en PDF](hackathon/pitch.pdf) · [Ficha del jurado](hackathon/submission.md) · [Guion de la demo](hackathon/recorrido.md)

## Seguir la presentación

Para probar la aplicación sigue el [arranque con Docker](../README.md). La demo usa datos ficticios y permite entrar sin cuenta de AWS.

| Minuto | Qué observar | Dónde comprobarlo |
| --- | --- | --- |
| 00:00 | Alan presenta el proyecto. El caso de recepción explica cómo se elige la prioridad. | [Presentación](hackathon/pitch.pdf) |
| 01:06 | El filtro devuelve seis servicios críticos. El proceso de citas requiere dos servicios. | [Catálogo local](http://localhost:8080/conexion.html) y [contrato HTTP](api/api-contract.md) |
| 01:20 | Docker ejecuta Nginx y FastAPI. Desde 01:44 se explica el diseño para la nube. | [Arquitectura AWS y evidencias pendientes](architecture/aws.md) |
| 02:10 | El simulador agrega dos incidentes. El impacto potencial pasa de 60 a 87 personas. | [Modelo de datos](architecture/data-model.md) |
| 02:35 | Se investiga el fallo de conexión y el técnico revisa el plan. | [Seis agentes simulados](architecture/agent-architecture.md) |
| 03:35 | TI comprueba el servicio y coordinación confirma que la agenda funciona. Quedan cinco casos abiertos. | [Verificación y cierre](hackathon/recorrido.md) |
| 04:05 | El cierre explica por qué las citas tenían prioridad y qué queda por implementar. | [Requisitos](requirements/requirements.md) |

## Revisar la implementación

La API lee el catálogo en SQLite. El navegador conserva los incidentes de la demostración, sus aprobaciones y su auditoría. La integración con EC2, DynamoDB, S3, CloudWatch, IAM y Bedrock forma parte de la propuesta.

- Para ejecutar pruebas, consulta [desarrollo local](development.md), [frontend](../frontend/README.md) y [estructura del repositorio](architecture/repository-structure.md).
- Para explorar el diseño, revisa [arquitectura general](architecture/overview.md), [decisiones técnicas](adr/README.md) e [investigación sobre integraciones](architecture/external-integrations.md).
- Para evaluar los límites del prototipo, consulta el [modelo de amenazas](security/threat-model.md).

Los anexos técnicos en inglés conservan el diseño de las fases anteriores. Cada guía identifica qué parte se puede comprobar en la edición de la hackathon.
