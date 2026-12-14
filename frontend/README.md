# CareOps AI · Frontend para la Hackathon AWS desde Cero 2026

[Proyecto](../README.md) · [Demo para el jurado](../docs/hackathon/recorrido.md) · [Arquitectura AWS](../docs/architecture/aws.md)

La interfaz permite comparar dos interrupciones y seguir la recuperación de citas hasta su cierre con datos sintéticos y sin credenciales de AWS.

## Docker Compose

Desde la raíz del repositorio, con Docker Desktop en modo Linux, inicia los dos servicios. El backend ejecuta `careops-db` al arrancar y regenera el catálogo sintético en `/tmp/careops.db` sobre tmpfs. La base es efímera. Los incidentes interactivos de la demo permanecen en la sesión del navegador.

```powershell
docker compose up -d --build --wait
docker compose ps
```

Abre [la demo](http://localhost:8080/login), [el simulador](http://localhost:8080/simulator) o [el estado de la API](http://localhost:8080/api-status). No necesitas ejecutar Vite. Nginx sirve el frontend compilado y redirige las solicitudes de `/api/v1/` al backend por la red interna de Compose. Los puertos 8080 y 8000 se publican solo en la máquina local.

La compilación predeterminada usa `demo`. Para la vista de solo lectura define `$env:VITE_APP_MODE='api'` y vuelve a ejecutar el comando de construcción. Para restaurar la demo usa `$env:VITE_APP_MODE='demo'` y reconstruye. Si tu equipo usa inspección HTTPS, consulta el procedimiento con `compose.build-ca.yaml` en el [manual de desarrollo](../docs/development.md).

Usa `docker compose stop` para detener el stack y `docker compose start` para reiniciarlo sin recompilar.

## Inicio local

Con Node.js 24 y npm, ejecuta estos comandos desde la raíz.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Abre [el acceso demo](http://localhost:5173/login) y elige **Entrar al entorno demo**. Puedes ir al [dashboard](http://localhost:5173/dashboard) directamente. Los campos del formulario solo demuestran validación local. Nunca introduzcas credenciales ni datos personales reales. Recordar sesión guarda una preferencia de entrada directa.

## Guion de presentación

1. Como **Técnico TI**, abre el centro de simulación. La sesión incluye cuatro incidentes activos de referencia y un historial determinista. El botón de reinicio restaura esa base y descarta los cambios de la pestaña.
2. Inyecta ambos fallos y pulsa **Comparar impacto**. Citas afecta potencialmente a 25 personas y tres consultorios sin alternativa. Impresión afecta a dos usuarios y permite usar la impresora de recepción. Estas cifras son sintéticas y no se usan para triaje.
3. Abre el fallo de citas e inicia la investigación. Selecciona Diagnostic en Agentes IA y revisa Evidencias. Pulsa **Proponer solución** y abre el laboratorio desde Plan de recuperación.
4. Valida la solución, completa las pruebas y solicita aprobación. En Aprobaciones elige el ID de citas, revisa el riesgo y confirma explícitamente. Si rechazas se exige un motivo. Un fallo o rechazo devuelve el flujo a investigación al reintentar.
5. Abre el incidente aprobado desde el historial de solicitudes. Ejecuta la recuperación simulada y verifica técnicamente. Cambia el rol a **Coordinador operativo**, confirma el restablecimiento, resuelve y cierra. Revisa Auditoría y el dashboard. Al terminar quedan los cuatro casos iniciales y la impresión.
6. El auditor consulta los registros. El administrador puede ajustar en Configuración la vigencia de nuevas solicitudes a 15, 30 o 60 minutos. Los roles se simulan en el navegador. La autorización real debe aplicarse en el servidor.

## Rutas y componentes

| Rutas                           | Funciones                                                                                       |
| ------------------------------- | ----------------------------------------------------------------------------------------------- |
| /login, /dashboard              | Acceso, filtros, tendencias, severidad, disponibilidad, impacto por servicio, MTTR y acciones   |
| /incidents, /incidents/:id      | Registro, búsqueda, selección, orden, paginación, cronología, diez pestañas y verificación dual |
| /agents, /dependencies          | React Flow, nodos seleccionables, panel de detalle, zoom y relaciones del catálogo              |
| /services, /impact, /continuity | Catálogo de 24 servicios, vistas de tarjetas y tabla, matriz y alternativas administrativas     |
| /recovery-lab, /approvals       | Validación simulada, logs filtrables, revisión y confirmaciones                                 |
| /audit, /reports                | Eventos, evidencia, filtros, informe y descarga de JSON con datos de la sesión                  |
| /simulator, /settings           | Dos escenarios, reinicio, preferencias, perfiles, integraciones previstas y política            |
| /api-status                     | Consulta independiente del backend                                                              |

La navegación incluye búsqueda con Ctrl+K, menú móvil, selector de perfil, notificaciones, español e inglés y tema claro u oscuro. Los controles reutilizables incluyen botones shadcn/ui, etiquetas de estado, paneles, selectores, pestañas, diálogos y paneles laterales Radix, progreso, estados vacíos y avisos. Las tablas extensas permiten desplazamiento horizontal.

## Integración prevista con AWS

El [simulador](src/services/demo/model.ts) calcula las transiciones de cada incidente. El [cliente de la API](src/services/api.ts) consulta FastAPI mediante el [proxy de Nginx](nginx.conf) en Docker.

En Amazon EC2, el navegador seguiría consultando la API. El backend tendría que validar las aprobaciones, guardar decisiones en DynamoDB, archivar evidencias en S3 y enviar registros a CloudWatch. Los permisos IAM y las llamadas a Amazon Bedrock se gestionarían en el servidor. Las variables `VITE_*` son públicas y deben quedar libres de secretos.

## Datos y límites

El modo predeterminado `VITE_APP_MODE=demo` usa sessionStorage para eventos, rol y vigencia. Idioma y tema usan localStorage. Los títulos y motivos escritos en la demo pueden aparecer en la exportación. El historial local no es un registro inviolable. Las cifras de personal son aproximaciones por servicio. Las duraciones de agentes y pruebas son simuladas. La disponibilidad en el catálogo es una instantánea binaria del estado directo del servicio.

Con `VITE_APP_MODE=api` y `VITE_API_BASE_URL=http://localhost:8000/api/v1`, reinicia Vite. La vista de lectura consulta GET health, catalog/services e incidents con los contratos existentes. Las colecciones usan TanStack Query, Zod, cursores, cancelación y límite de 10 segundos. El error ofrece reintento sin cargar la demo. La vista API es independiente del simulador. No hay contratos de escritura para aplicar las recuperaciones.

Quedan pendientes la autenticación y recuperación real de contraseña, el aprovisionamiento de usuarios y servicios, la conexión a agentes, AWS y sandbox reales, la integración completa de detalles remotos y una auditoría formal WCAG. El proyecto reporta una restricción de acceso a Amazon Bedrock.

## Comprobaciones

Desde `frontend/`, con Node.js 24 y Vite iniciado, ejecuta estos comandos. Si solo usaste Docker, ejecuta primero `npm.cmd ci` y usa la dirección de Compose indicada debajo.

```powershell
npm.cmd run build
npm.cmd run lint
npm.cmd run format:check
npm.cmd test -- --pool=threads
npx.cmd playwright install chromium
$env:E2E_URL='http://localhost:5173'
npx.cmd playwright test demo.spec.ts printing.spec.ts --workers=1 --reporter=list
```

Sin E2E_URL, la configuración original de Playwright prepara Docker Compose y lo detiene al finalizar. Para verificar los contenedores ya iniciados sin detenerlos, define `$env:E2E_URL="http://localhost:8080"` y ejecuta `npx.cmd playwright test --workers=1 --reporter=list` desde frontend. La prueba de integración comprueba el estado real, las colecciones y las cabeceras HTTP del proxy.

La revisión terminó con 20 pruebas de Vitest y 6 pruebas de Chromium aprobadas sobre Docker. Vitest cubre el modelo de estados, vencimientos, contratos y consultas de salud. Playwright prueba los dos escenarios, registro, búsqueda, cambio de idioma y tema, error y reintento de API y navegación. Consulta la [captura del dashboard](../docs/hackathon/dashboard-aws.png) para comparar el estado inicial.
