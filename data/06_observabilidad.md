# Observabilidad, trazas y calidad de servicio

## Señales básicas
El equipo de tecnología observa latencia, tráfico, errores y saturación para comprender el estado de la plataforma. Se registran request count, response time p95, failure rate y códigos HTTP 4xx y 5xx. No deben mezclarse errores del cliente, como HTTP 429, con errores internos del servicio al presentar un indicador general. Los tableros diferencian métricas del gateway, del procesador de pagos, de PostgreSQL y de Redis para identificar dónde se origina una degradación.

## Trazabilidad distribuida
Cada solicitud recibe un identificador de correlación que atraviesa los servicios. Las trazas permiten seguir el recorrido desde la API hasta la base de datos y un procesador externo. La propagación del contexto de traza debe evitar incluir encabezados de autorización o datos sensibles. Los logs estructurados añaden método, ruta, estado HTTP, duración y operación, pero sustituyen cualquier secreto por una marca de ocultamiento. Los ID de pagos se exponen solo bajo reglas de privacidad definidas.

## Alertas de incidentes
Las alertas utilizan umbrales, ventanas temporales y datos históricos para reducir ruido. Un incremento de HTTP 429 junto con saturación del gateway sugiere revisar límites de tasa, volumen de solicitudes y política de backoff. Un incremento de HTTP 500 y tiempos p95 altos puede indicar fallas de un servicio dependiente o conexiones agotadas. Las alertas de Redis relacionan hit ratio y evictions; las de PostgreSQL incluyen deadlocks y esperas por locks.

## Operación y aprendizaje
Durante un incidente se registra una línea de tiempo, el impacto para comercios, las acciones tomadas y los cambios que se revierten. Después se documentan causas contribuyentes y mejoras preventivas. Los reportes no deben afirmar que un indicador aislado explica todo el incidente. Por ejemplo, una disminución de cache hit puede ocurrir por invalidación intencional, no necesariamente por una falla. Se comparan métricas antes y después de una intervención y se documentan las consultas que respaldan las conclusiones.

## Vinculación con recuperación documental
La observabilidad también es útil en sistemas RAG. Se pueden registrar consulta, fuentes recuperadas, latencia de Pinecone, latencia de embeddings, versión de corpus y resultados de Precision@5/Recall@5. Nunca se deben registrar claves API en los logs. La evaluación usa un golden set revisado, con fuentes relevantes explícitas, y mantiene separadas las métricas del recuperador y la calidad factual de la respuesta generada.
