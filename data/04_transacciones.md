# Transacciones PostgreSQL y tratamiento de deadlocks

## Persistencia financiera
PostgreSQL guarda órdenes, intentos de pago, conciliaciones y estados operativos de una plataforma ficticia. Las transacciones SQL agrupan cambios que deben confirmarse juntos o revertirse si alguno falla. Para un pago se actualiza el registro de la operación y se puede insertar un evento en una tabla outbox. Es importante que los identificadores sean únicos y que los estados evolucionen de forma controlada; no deben aceptarse transiciones contradictorias sin trazabilidad.

## Qué es un deadlock
Un deadlock ocurre cuando dos transacciones mantienen bloqueos y esperan recursos que la otra posee. PostgreSQL detecta el ciclo y aborta una de las transacciones, que recibe un error de tipo `deadlock_detected` o código SQLSTATE `40P01`. El cliente debe revertir esa transacción y puede reintentar la unidad de trabajo completa cuando sea seguro hacerlo. Reintentar únicamente la última sentencia dentro de una transacción abortada no recupera el estado válido.

## Prevención
Para reducir deadlocks, los procesos adquieren bloqueos en un orden consistente, mantienen transacciones cortas y crean índices adecuados para evitar exploraciones costosas. Una transacción no debe esperar una API externa mientras sostiene filas bloqueadas. Se investigan consultas, tiempos de espera y relaciones entre tablas. Una cola de tareas o la serialización de operaciones de un mismo pago pueden disminuir carreras, pero deben evaluarse los costos en throughput y latencia.

## Manejo de reintentos
Un reintento tras deadlock utiliza backoff con jitter y un presupuesto acotado. La lógica de negocio debe ser idempotente para evitar dobles cargos si el procesamiento también involucra servicios externos. En general, las llamadas de cobro externas no se ejecutan dentro de una transacción SQL prolongada. Las operaciones de base de datos y los mensajes hacia otros servicios se coordinan mediante estados explícitos, outbox y consumidores preparados para eventos duplicados.

## Auditoría y métricas
Se monitorean deadlocks por minuto, duración p95 de transacciones, sesiones esperando locks y saturación del pool de conexiones. También se registran excepciones SQLSTATE, nombre de transacción y trazas sin datos de tarjetas. Ante un aumento repentino de 40P01, el equipo compara despliegues recientes, planes de consultas, orden de adquisición de locks y volumen de concurrencia. Una alerta de infraestructura no prueba por sí sola que haya pagos duplicados: debe correlacionarse con la información del procesador y los registros de idempotencia.
