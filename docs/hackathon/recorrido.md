# CareOps AI · Demostración para AWS desde Cero 2026

[Inicio y arranque con Docker](../../README.md)

## Antes de presentar

Abre [Entrar al entorno demo](http://localhost:8080/login) en una ventana privada. Usa el perfil **Técnico TI** y mantén la misma pestaña. Si necesitas repetir la prueba, **Reiniciar prueba** en el simulador descarta los cambios de la sesión. No introduzcas datos reales.

En [Estado de la API](http://localhost:8080/api-status) verifica la salud y el catálogo. Los incidentes que se inyectan en la interfaz pertenecen a la sesión del navegador. La API de lectura tiene su propia base de datos.

## Recorrido de 4 minutos y 50 segundos

| Tiempo | Acción y resultado observable |
| --- | --- |
| 00:00–00:20 | Alan Herrera presenta CareOps AI, la hackathon y el objetivo de restablecer la atención cuando falla la tecnología. |
| 00:20–00:50 | Compara el trabajo detenido en recepción con la alternativa para imprimir. |
| 00:50–01:06 | Explica cómo se comparan las consecuencias de cada falla y por qué el técnico debe validar y autorizar el plan. |
| 01:06–01:20 | En [Conexión con la API](http://localhost:8080/conexion.html), pulsa **Actualizar** y **Solo críticos**. De los nueve servicios quedan seis. Abre **Procesos** y consulta las dependencias de **Registration and scheduling**. |
| 01:20–02:10 | Muestra los códigos HTTP, los tiempos de respuesta y el [diagrama AWS](../architecture/aws.md). Distingue el entorno local del diseño pendiente. |
| 02:10–02:35 | En el [simulador](http://localhost:8080/simulator), inyecta citas y luego impresión. Pulsa **Comparar impacto** y abre el fallo de citas. |
| 02:35–03:00 | Pulsa **Iniciar investigación**. En **Agentes IA** selecciona **Diagnostic** y pulsa **Consultar dependencias**. El catálogo relaciona la agenda con el expediente y la base de datos. Cierra el panel y abre **Evidencias** para identificar el error de conexión del caso. |
| 03:00–03:35 | Propón la solución, valida el plan y aprueba la ejecución simulada según la secuencia siguiente. |
| 03:35–04:05 | Verifica el servicio, cambia al perfil de coordinación, confirma la operación, cierra el caso y muestra la auditoría. |
| 04:05–04:50 | Explica por qué recuperar la agenda exige comprobar que recepción puede volver a usarla. Cierra con el autor, el repositorio y los créditos. |

## Qué pulsar para recuperar citas

1. Selecciona **Proponer solución** y abre **Plan de recuperación → Abrir laboratorio**. Comprueba el identificador de citas.
2. Pulsa **Validar solución → Completar pruebas**. El resultado `3/3` pertenece al ensayo simulado. Revisa el riesgo y el plan de reversión.
3. Pulsa **Solicitar aprobación**. En [Aprobaciones](http://localhost:8080/approvals), busca el caso de citas. También existe una solicitud inicial de autenticación.
4. Pulsa **Aprobar**. Señala el botón deshabilitado, marca la confirmación y aprueba. Abre el incidente desde el historial.
5. Pulsa **Ejecutar recuperación de prueba** y confirma. Después selecciona **Verificar técnicamente** y abre **Verificación**. La confirmación operativa sigue pendiente.
6. En **Perfil de prueba**, cambia a **Coordinador operativo**. Pulsa **Confirmar recuperación operativa**, marca la casilla y confirma. Selecciona **Resolver → Cerrar incidente**.
7. Revisa **Auditoría** y el [dashboard](http://localhost:8080/dashboard). Deben quedar los cuatro incidentes de referencia y el de impresión. El impacto potencial pasa de 60 a 87 al inyectar ambos casos y baja a 62 al recuperar citas.

## Prueba alternativa

En una ejecución aparte, selecciona **Probar escenario de fallo** durante la validación. Comprueba que se requiere reintentar antes de solicitar aprobación. Si rechazas una propuesta, el formulario exige un motivo. El perfil de auditor permite revisar la evidencia sin autorizar el cambio.
