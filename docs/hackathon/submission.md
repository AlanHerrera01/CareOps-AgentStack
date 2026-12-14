# CareOps AI · Ficha para el jurado

**Hackathon AWS desde Cero 2026** · Código Facilito y Amazon Web Services  
**Participación individual** · Alan Herrera  
**Categoría** · Resiliencia tecnológica sanitaria, AIOps e inteligencia artificial multiagente

[Diapositivas](pitch.pdf) · [Proyecto](../../README.md) · [Reproducir la demo](recorrido.md)

En el minuto 01:06 se consulta el catálogo y en el 01:44 se presentan los servicios propuestos para AWS.

## Qué propone CareOps AI

Cuando dos servicios fallan al mismo tiempo, la disponibilidad técnica cuenta solo parte de la historia. CareOps AI ayuda a decidir qué restaurar primero según las personas que podrían esperar, los procesos afectados y las alternativas del personal.

En el caso de citas, 25 personas y tres consultorios dependen del servicio. En el de impresión, dos usuarios disponen de otra impresora. El prototipo da prioridad a citas. Para cerrar el incidente, el técnico revisa la validación y coordinación confirma que recepción puede gestionar citas otra vez.

## Cómo evaluar el proyecto

| Criterio | Peso | Qué revisar |
| --- | ---: | --- |
| Uso de AWS | 35 % | Minuto 01:20. El [diseño de AWS](../architecture/aws.md) explica el destino de los contenedores, datos, evidencias, registros y permisos. Solo se ha verificado el entorno local. |
| Impacto tecnológico | 25 % | Minuto 02:10. El simulador compara la interrupción de citas con el fallo de impresión. |
| Innovación | 25 % | Minuto 02:35. Los agentes simulados organizan la investigación. Se separan la autorización, la verificación de TI y la confirmación operativa. |
| Software funcional y entregables | 15 % | Minuto 03:35. Revisa la auditoría, el cambio de estado y el dashboard. El [README del frontend](../../frontend/README.md) incluye las pruebas reproducibles. |

## Evidencia y alcance

La sesión grabada parte de cuatro incidentes activos, suma dos y cierra el de citas. El registro `EV-INC-1049-12` documenta el cierre de `INC-1049`. Los identificadores corresponden a esa sesión. El video utiliza una voz guía sintética y datos ficticios.

El [repositorio de GitHub](https://github.com/AlanHerrera01/CareOps-AgentStack) y la copia local pueden corresponder a revisiones distintas. Para reproducir el video, usa una versión que incluya `frontend/src/features/simulator/Simulator.tsx` y `frontend/src/features/dashboard/Dashboard.tsx`. La aplicación se sirve en [localhost](http://localhost:8080/login) después de arrancar Docker.

El video de 4:50, el guion de locución y los subtítulos se entregan por separado.
