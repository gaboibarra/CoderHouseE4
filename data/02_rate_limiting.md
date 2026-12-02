# Rate limiting y errores HTTP 429 del gateway

## Problema operativo
Un gateway de pagos recibe muchas solicitudes concurrentes procedentes de aplicaciones móviles y comercios. El control de tasa evita que un solo cliente agote la capacidad del servicio. Cuando se supera una cuota configurada, el gateway devuelve HTTP 429 Too Many Requests. Este código significa que debe reducirse la velocidad de llamadas o esperar la ventana permitida; no debe confundirse con un error HTTP 500 del servidor ni con una denegación por credenciales inválidas.

## Política de cuotas
Las cuotas pueden establecerse por comercio, clave de aplicación, ruta de API o combinación de estos atributos. Una implementación con token bucket permite ráfagas limitadas sin perder el control sobre el promedio sostenido. Las cabeceras `Retry-After` y los indicadores de cuota remanente ayudan a los clientes a programar el próximo intento. Cuando no se dispone de `Retry-After`, un cliente puede utilizar backoff exponencial con jitter y límites explícitos de intentos para evitar una tormenta de reintentos.

## Reintentos seguros
No todas las operaciones pueden reintentarse de manera ciega. Un cargo de tarjeta es una operación con efectos económicos y debe enviarse con una clave de idempotencia. Si se recibe HTTP 429 antes de procesar una solicitud, el cliente espera y vuelve a intentar dentro de su presupuesto de tiempo. Ante errores de red en los que no es posible saber si el pago se ejecutó, primero se consulta el estado de la operación o se reutiliza la misma clave idempotente. No debe generarse una clave nueva en cada retry del mismo pago.

## Observabilidad
Los tableros separan tasas de HTTP 429, latencia p95, solicitudes por segundo y códigos 5xx. Se añaden dimensiones de cliente y endpoint sin exponer secretos. Un aumento simultáneo de 429 y latencia puede revelar saturación o una cuota mal configurada. Las alertas deben incluir periodo de evaluación y umbral para evitar falsas alarmas por picos aislados. Los registros permiten correlacionar la solicitud del comercio con el gateway sin conservar información sensible de la tarjeta.

## Operación y escalado
Antes de aumentar cuotas hay que analizar si los servicios dependientes —por ejemplo, la base de datos o un procesador externo— toleran la carga adicional. Las políticas de rate limiting se prueban con cargas controladas y se documentan los escenarios de degradación. Los límites del gateway no sustituyen los controles de concurrencia internos; simplemente reducen la presión de entrada. Durante un incidente, las decisiones de aumentar o reducir límites quedan auditadas y se revierten una vez recuperada la operación.
