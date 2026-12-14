# CareOps AI · Hackathon AWS desde Cero 2026

**Recuperación inteligente. Resiliencia centrada en las personas.**

Proyecto individual de **Alan Herrera** para la hackathon organizada por **Código Facilito** en colaboración con **Amazon Web Services (AWS)**.

[Presentación](docs/hackathon/pitch.pdf) · [Guía de la demo](docs/hackathon/recorrido.md) · [Arquitectura AWS](docs/architecture/aws.md) · [Ficha para el jurado](docs/hackathon/submission.md)

## ¿Qué falla debe atender primero el equipo de TI?

En el Centro Médico San Gabriel, ficticio, se interrumpen dos servicios. El personal de recepción pierde el acceso a las citas. Al mismo tiempo, una impresora deja de funcionar.

| Incidente | Impacto potencial | Alternativa | Prioridad |
| --- | --- | --- | --- |
| Agendamiento de citas | 25 personas y 3 consultorios | Sin alternativa disponible | Alta |
| Impresión administrativa | 2 usuarios | Impresora de recepción | Baja |

CareOps AI relaciona cada fallo con los procesos que dependen del servicio. El equipo puede comparar el impacto, evaluar una solución y decidir si autoriza el cambio. Para cerrar el caso de citas, TI verifica el servicio y coordinación confirma que recepción puede volver a trabajar.

![Panel de CareOps AI con 24 servicios y cuatro incidentes activos antes de iniciar la simulación](docs/hackathon/dashboard-aws.png)

## Configuración para Amazon EC2

La [plantilla de entorno](.env.example) y el [archivo de Compose para AWS](compose.aws.yaml) configuran la interfaz de consulta y el envío de registros a Amazon CloudWatch Logs. La [guía de AWS](docs/architecture/aws.md) incluye los requisitos y las comprobaciones del despliegue. Los archivos de video se entregan por separado.

## Probar el caso de citas con Docker

Desde la raíz del proyecto, con Docker y Compose, ejecuta lo siguiente en una terminal.

```sh
docker compose up -d --build --wait
docker compose ps
```

1. Abre [CareOps AI](http://localhost:8080/login) y pulsa **Entrar al entorno demo**. No necesitas cuenta de AWS, correo ni contraseña.
2. Como **Técnico TI**, abre el [Centro de pruebas](http://localhost:8080/simulator). Inyecta primero el fallo de citas y después el de impresión.
3. Pulsa **Comparar impacto**, selecciona citas e inicia la investigación. Sigue el [guion paso a paso](docs/hackathon/recorrido.md) hasta la aprobación y el cierre.
4. Consulta [Auditoría](http://localhost:8080/audit) y vuelve al [dashboard](http://localhost:8080/dashboard). En la grabación quedan cinco incidentes activos. Se empezó con cuatro, se añadieron dos y se cerró uno.

Las direcciones `localhost` funcionan en la máquina que ejecuta Docker. Para detener los contenedores usa `docker compose stop`. Para iniciarlos de nuevo usa `docker compose start`. Si falla la instalación de dependencias por inspección HTTPS, consulta la [guía de desarrollo](docs/development.md).

Desde [Conexión con la API](http://localhost:8080/conexion.html) puedes repetir la consulta del minuto 01:06. Pulsa **Actualizar**, filtra por **Solo críticos** y consulta las dependencias de cada proceso. El panel muestra las rutas, los códigos HTTP y los tiempos medidos por el navegador.

## Qué funciona hoy

| Componente | Qué puede comprobar el jurado |
| --- | --- |
| Interfaz React y TypeScript | Navegación, filtros, grafos, cambios de rol, historial de la sesión y exportación JSON |
| Simulador | Dos incidentes reproducibles, seis agentes simulados, validación, autorización humana y doble verificación |
| Nginx y FastAPI | [Estado de la API](http://localhost:8080/api-status), [salud](http://localhost:8080/api/v1/health) y consultas de solo lectura |
| SQLite | Catálogo sintético de 9 servicios y 5 procesos, regenerado al iniciar el contenedor |

El simulador conserva los incidentes de sus **24 servicios** en la sesión del navegador. La API consulta un catálogo independiente. Por eso [la lista de incidentes de la API](http://localhost:8080/api/v1/incidents) puede estar vacía mientras el dashboard muestra casos activos.

Todos los datos son sintéticos. Las estimaciones son operativas y carecen de uso clínico. Los roles representan perfiles de demostración. Las pruebas del sandbox y las recuperaciones se simulan sin intervenir infraestructura real.

## Arquitectura propuesta para AWS

**El despliegue comprobado es local con Docker Compose.** La propuesta para AWS separa las responsabilidades que hoy resuelve el prototipo en una sola máquina.

| Servicio | Uso previsto en CareOps AI |
| --- | --- |
| Amazon EC2 | Alojar los contenedores de la aplicación |
| Amazon DynamoDB | Conservar estados, decisiones y aprobaciones entre sesiones |
| Amazon S3 | Almacenar evidencias de validación e informes por incidente |
| Amazon CloudWatch | Recibir registros de contenedores mediante el controlador awslogs. Falta verificar la recepción y añadir métricas |
| AWS IAM | Delimitar los permisos de cada componente |
| Amazon Bedrock | Integrar modelos mediante un adaptador futuro. El proyecto reporta una restricción de acceso en la cuenta |

Consulta el [diagrama y las evidencias necesarias para verificar AWS](docs/architecture/aws.md). La ejecución local usa Docker sin credenciales de AWS.

## Documentación y entregables

Consulta el [índice de la hackathon](docs/README.md) y la [configuración de EC2 y CloudWatch](docs/architecture/aws.md).

- [Frontend y pruebas](frontend/README.md), [desarrollo local](docs/development.md) y [contrato de la API](docs/api/api-contract.md).
- [Decisiones de arquitectura](docs/adr/README.md), [modelo de datos](docs/architecture/data-model.md) y [modelo de amenazas](docs/security/threat-model.md).

[Licencia MIT](LICENSE)
