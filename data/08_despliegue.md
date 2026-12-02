# Despliegues seguros, escalabilidad y recuperación

## Infraestructura
Los servicios de la plataforma de pagos se despliegan mediante imágenes de contenedor versionadas. Cada versión usa variables de entorno para seleccionar endpoints y modelos, sin incluir credenciales dentro de la imagen. La configuración de recursos contempla límites de CPU y memoria, tamaño del pool de conexiones y concurrencia estimada. Un incremento de réplicas de una API no garantiza mayor rendimiento si la base de datos o el procesador externo ya están saturados.

## Pruebas previas
Antes de un despliegue se ejecutan pruebas unitarias, validación de configuración, revisión de dependencias y pruebas de integración en un ambiente aislado. Las pruebas de carga evalúan el comportamiento de latencia p95 y códigos HTTP bajo tráfico creciente. El pipeline de CI/CD evita imprimir variables secretas. Se realiza un despliegue gradual y se comparan métricas con el estado anterior para decidir si continuar o revertir la versión.

## Resiliencia
Los clientes HTTP establecen timeout y presupuestos de reintento para evitar bloqueos indefinidos. Los reintentos se reservan para fallas transitorias y se combinan con idempotencia cuando una operación puede tener efectos externos. Los circuit breakers evitan continuar enviando tráfico a un servicio claramente degradado. Los despliegues mantienen un mecanismo de rollback probado y planes de continuidad para dependencias esenciales. El equipo registra incidentes, lecciones aprendidas y acciones correctivas.

## Nube y almacenamiento vectorial
Pinecone Serverless separa la operación del índice vectorial del proceso local que prepara el corpus. El cliente crea o consulta el índice remoto y selecciona un namespace. Los embeddings se calculan con un modelo de dimensión compatible y se insertan con metadatos de procedencia. El sistema debe poder reconstruir un índice a partir de los archivos versionados del directorio `data/` y del README sin necesidad de copiar una base de datos local. Es necesario supervisar costos de almacenamiento, consultas y generación de embeddings.

## Evaluación de recuperación
Un índice disponible no garantiza que las consultas recuperen los documentos correctos. Un benchmark pequeño con preguntas representativas y fuentes relevantes identificadas permite calcular Precision@5 y Recall@5. Esas métricas se reportan como evidencia de recuperación, no como evaluación definitiva de todas las respuestas de un LLM. Al comparar configuración híbrida con una búsqueda puramente semántica, se deben mantener constantes el corpus, el conjunto de preguntas y la definición de relevancia para que las diferencias tengan significado.
