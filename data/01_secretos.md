# Gestión de secretos y credenciales de API

## Objetivo
Este documento describe prácticas de protección de credenciales para una plataforma de pagos ficticia. Las claves de Pinecone, OpenAI y los procesadores de pago se consideran secretos de aplicación y nunca se incluyen en los repositorios. Los ejemplos educativos no usan valores reales. La política de mínimo privilegio limita quién puede leer cada secreto y evita que una credencial destinada a pruebas funcione también en producción. Todo cambio de permisos debe registrarse y revisarse periódicamente.

## Variables de entorno y desarrollo local
Durante el desarrollo se utiliza un archivo `.env` con las variables `PINECONE_API_KEY`, `OPENAI_API_KEY` y otras configuraciones sensibles. El archivo `.env` se excluye explícitamente mediante `.gitignore`. En cambio, `.env.example` se publica solo con nombres de variables y valores de ejemplo que no permiten autenticar solicitudes. El README explica cómo copiar `.env.example` a `.env` sin mostrar ni pegar las claves. También se ignoran entornos virtuales, archivos temporales y resultados que pudieran contener información privada.

## Producción y rotación
En producción no se recomienda depender de un `.env` almacenado en el servidor. Se utiliza un gestor de secretos que entrega credenciales a la aplicación en tiempo de ejecución, con control de acceso y auditoría. Las claves se rotan de forma programada y ante cualquier sospecha de exposición. Para rotar sin caída, se prepara una credencial nueva, se actualizan los servicios que la consumen, se comprueba la conectividad y recién después se revoca la credencial anterior. La revocación debe verificarse desde el panel del proveedor.

## Logs y errores
Nunca deben incluirse valores completos de encabezados `Authorization`, tokens JWT, claves API o contraseñas en logs técnicos. Los sistemas de observabilidad pueden guardar el tipo de error, identificador de traza, latencia, entorno y código HTTP, pero no secretos. Ante un `401` de autenticación, se revisa la configuración sin imprimir la variable en consola. Una credencial filtrada debe considerarse comprometida y revocarse; borrarla de un commit reciente no garantiza que desaparezca del historial Git.

## Riesgos de repositorio
El proceso de revisión de cambios incluye buscar cadenas con aspecto de secreto y verificar que `.env` no esté indexado por Git. Un archivo ignorado que ya se había agregado previamente requiere retirarlo del índice con `git rm --cached`. Para ejercicios de capacitación se pueden publicar capturas de comandos exitosos, siempre que no muestren claves, URLs internas privadas ni datos de usuarios. El contenido recuperado por un sistema RAG tampoco debe utilizarse para revelar valores de credenciales; las referencias documentales solo apuntan a archivos educativos.
