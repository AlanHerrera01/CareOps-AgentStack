# Arquitectura de CareOps AI para la Hackathon AWS desde Cero 2026

[Inicio](../../README.md) · [Ficha de evaluación](../hackathon/submission.md) · [Decisiones técnicas](../adr/README.md)

## Ejecución que muestra el video

El [archivo de Compose](../../docker-compose.yml) inicia FastAPI y prepara la base sintética con `careops-db`. Nginx espera a que la comprobación de salud del backend sea satisfactoria. El [proxy de Nginx](../../frontend/nginx.conf) sirve la interfaz y dirige las consultas de `/api/v1/` al servicio interno `backend:8000`.

```mermaid
flowchart LR
    U[Navegador] --> N[Nginx en localhost 8080]
    N -->|Interfaz| R[React y TypeScript]
    R -->|Demo| S[Sesión del navegador]
    R -->|Consulta de API| N
    N -->|/api/v1/| F[FastAPI]
    F -->|Lectura| DB[(SQLite en tmpfs)]
```

La ruta de demostración usa [reglas de transición locales](../../frontend/src/services/demo/model.ts). El [adaptador de API](../../frontend/src/services/api.ts) consulta colecciones paginadas y valida las respuestas. El estado de salud de FastAPI por sí solo no demuestra que el catálogo esté disponible. Comprueba también [servicios](http://localhost:8080/api/v1/catalog/services) y [procesos](http://localhost:8080/api/v1/catalog/workflows).

## Configuración de EC2 y CloudWatch Logs

El [archivo de Compose para AWS](../../compose.aws.yaml) selecciona la vista de solo lectura y configura el controlador de Docker `awslogs` para ambos contenedores. El sitio de consulta usa el catálogo de SQLite. El simulador interactivo del video se ejecuta por separado con Compose local.

Para validar la configuración desde la raíz sin crear infraestructura, utiliza una versión de Compose compatible con `!override` y ejecuta este comando.

```sh
docker compose --env-file .env.example -f docker-compose.yml -f compose.aws.yaml config --quiet
```

Para ejecutarla en una instancia EC2 ya preparada, guarda una copia de la [plantilla](../../.env.example) en `.env.aws`. Ajusta `AWS_REGION` y `CAREOPS_LOG_GROUP` al grupo de CloudWatch Logs existente. El motor de Docker necesita acceso al servicio y permisos para crear flujos y escribir eventos mediante el rol de la instancia. Verifica esos requisitos antes de arrancar los contenedores. El envío de registros puede generar costos.

```sh
docker compose --env-file .env.aws -f docker-compose.yml -f compose.aws.yaml up -d --build --wait
docker compose --env-file .env.aws -f docker-compose.yml -f compose.aws.yaml ps
curl -fsS http://127.0.0.1:8080/api/v1/health
curl -fsS http://127.0.0.1:8080/api/v1/catalog/workflows
```

Los puertos siguen limitados a la propia instancia. Para acceder desde otro equipo hace falta un túnel autorizado o un proxy HTTPS. Comprueba que las consultas aparezcan en CloudWatch Logs y registra la fecha y la región antes de reportar la integración como operativa. La validación local de Compose solo comprueba la configuración.

## Evolución prevista en AWS

![El perímetro continuo corresponde al despliegue local y el discontinuo a los servicios de AWS previstos](aws.png)

Para demostrar una integración, el jurado debe poder seguir el mismo incidente desde la solicitud hasta la evidencia. Esta tabla describe el trabajo pendiente y qué resultado permitiría verificarlo.

| Servicio | Cambio propuesto | Evidencia que faltaría presentar |
| --- | --- | --- |
| Amazon EC2 | Ejecutar la aplicación en contenedores y preparar un punto de entrada HTTPS. Compose publica hoy solo en la interfaz local. | Aplicación accesible desde otra máquina y contenedores saludables en la instancia |
| Amazon DynamoDB | Añadir operaciones de escritura autorizadas al backend y conservar cada transición con su versión y responsable. | El incidente y su aprobación siguen disponibles desde otra sesión |
| Amazon S3 | Guardar el informe y el resultado de validación bajo el identificador del incidente. | Objeto consultable con acceso autorizado y referencia en la auditoría |
| Amazon CloudWatch | Verificar la recepción de registros de Nginx y FastAPI con el archivo de Compose para AWS. Añadir métricas de disponibilidad y errores. | Consulta que relacione un evento y su identificador de correlación |
| AWS IAM | Asignar al componente de ejecución los permisos necesarios para sus operaciones y recursos. | Rol y permisos revisables con datos sensibles ocultos |
| Amazon Bedrock | Conectar el adaptador de modelos una vez habilitado el acceso. | Invocación comprobable con datos sintéticos y salida validada |

El bloqueo de Bedrock corresponde al estado reportado por el proyecto. Gemini API figura como alternativa temporal prevista para la plataforma. La demo de citas reproduce los seis agentes mediante reglas locales. El laboratorio independiente de conectores tiene adaptadores propios que no participan en este flujo.

## Límites para una recuperación real

Antes de habilitar cambios de infraestructura, el servidor tendría que autenticar al operador, verificar el rol y la vigencia de la aprobación, comprobar que el plan aprobado coincide con el validado y registrar el resultado. El entorno de ensayo necesitaría aislamiento propio. Los contenedores actuales sirven la aplicación y la API.

Para una presentación pública, oculta credenciales, identificadores de cuenta y datos personales. Mantén la etiqueta de simulación en cualquier paso sin ejecución verificada.

[Iconografía oficial utilizada en el diagrama](https://aws.amazon.com/architecture/icons/)
