# Caché Redis: TTL, invalidación y datos obsoletos

## Uso previsto
Redis proporciona una caché de baja latencia para catálogos, límites no sensibles y configuraciones consultadas con frecuencia. El servicio principal conserva PostgreSQL como fuente de verdad para operaciones persistentes. No deben guardarse números de tarjeta ni claves de acceso en valores de caché sin un análisis de seguridad específico. Cada clave tiene un prefijo que identifica aplicación, entorno y versión de esquema, para evitar colisiones entre despliegues o inquilinos.

## TTL y expiración
El tiempo de vida o TTL limita cuánto puede mantenerse un valor sin actualizarse. Un TTL corto reduce el riesgo de servir configuraciones antiguas, pero aumenta consultas a la base de datos. Un TTL largo mejora la tasa de aciertos, aunque puede prolongar inconsistencias. El TTL se determina según el costo de un dato obsoleto y la frecuencia real de actualización. Las métricas de cache hit, miss y evictions ayudan a seleccionar parámetros basados en evidencia.

## Invalidación explícita
Cuando se modifica un dato de referencia, el servicio que confirma el cambio puede publicar un evento para invalidar la clave de Redis asociada. También puede actualizarse una versión global de la clave o utilizar cache-aside con eliminación después del commit en PostgreSQL. La invalidación debe ocurrir solo cuando el cambio persistente ya fue confirmado; invalidar antes de confirmar expone una ventana de inconsistencia. Si falla el evento de invalidación, el TTL actúa como límite temporal de obsolescencia, pero no reemplaza el manejo de fallas.

## Stampede y concurrencia
Una clave popular que expira durante un pico de tráfico puede causar que muchos clientes consulten simultáneamente PostgreSQL. Esto se denomina cache stampede. Se utilizan TTL con jitter, renovación anticipada para claves críticas o bloqueos controlados para disminuir el pico. Un bloqueo distribuido debe tener vencimiento y no puede asumirse que otorgue transacciones globales. Se evalúan específicamente los impactos sobre latencia p95 y consumo de conexiones a la base.

## Operación segura
Los tableros registran memoria, evictions, conectividad, errores y proporción de hit/miss. Un fallo de Redis no debe impedir operaciones de pago que puedan resolverse de forma segura con la fuente primaria, aunque puede aumentar la latencia. Se deben establecer políticas de degradación y límites de carga para no saturar PostgreSQL si toda la caché queda fuera de servicio. Cada incidente se documenta indicando claves involucradas, despliegues recientes y si hubo lecturas obsoletas observables.
