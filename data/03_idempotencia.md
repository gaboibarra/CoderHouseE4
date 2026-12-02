# Idempotencia y prevención de cargos duplicados

## Concepto
La idempotencia significa que repetir una solicitud lógica no debe producir efectos adicionales indeseados. En pagos, un cliente puede perder la respuesta de red después de que un cargo se haya ejecutado. Si reenvía la misma operación sin un mecanismo de identificación, existe riesgo de cobrar dos veces. La API acepta una cabecera `Idempotency-Key`, cuyo valor identifica inequívocamente una intención de pago dentro de un comercio y una ventana de retención definida.

## Registro de solicitudes
El servidor guarda una asociación entre clave idempotente, comercio, huella del cuerpo de la solicitud y resultado final o estado en proceso. Si recibe otra vez la misma clave con el mismo contenido, devuelve el estado ya registrado o espera el resultado existente. Si la clave se repite con parámetros diferentes, devuelve un error de conflicto en lugar de ejecutar una operación nueva. La validación de la huella evita que una clave accidentalmente reutilizada esconda operaciones distintas.

## Garantías y límites
La clave de idempotencia debe ser difícil de colisionar y estable durante todos los reintentos de un pago. Un UUID aleatorio generado por la aplicación cliente es una opción habitual. La retención de claves se documenta, porque una clave eliminada por expiración puede dejar de ofrecer protección contra reenvíos posteriores. La idempotencia de API no reemplaza la conciliación con el procesador externo: cuando hay estados ambiguos, se consultan registros de la transacción y se resuelven eventuales discrepancias.

## Persistencia y transacciones
Para evitar condiciones de carrera, la comprobación de la clave y el registro inicial deben protegerse con una operación atómica o una restricción de unicidad en PostgreSQL. Dos solicitudes simultáneas con el mismo identificador no deben iniciar dos cargos. Puede utilizarse una tabla de operaciones con estado `pending`, `completed` o `failed`. Las actualizaciones se coordinan con el sistema de pagos y, cuando corresponde, con un patrón de outbox para publicar eventos de forma fiable.

## Monitoreo y soporte
Los paneles registran el número de reintentos deduplicados, conflictos por payload distinto, operaciones pendientes y conciliaciones manuales. No deben registrarse números completos de tarjeta ni tokens de acceso. Cuando un comercio reporta un cargo duplicado, el equipo revisa la clave idempotente, los identificadores de procesador y las marcas de tiempo, evitando asumir que la repetición de la llamada sea la única causa posible. La documentación de soporte ofrece ejemplos de cabeceras HTTP y explica cómo reutilizar la misma clave ante timeouts o HTTP 429.
