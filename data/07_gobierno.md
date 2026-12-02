# Gobierno de datos, acceso y namespaces de búsqueda

## Separación de ambientes
Un sistema de recuperación en la nube debe separar datos de desarrollo, prueba y producción. Pinecone ofrece namespaces para particionar vectores dentro de un mismo índice. Cada consulta e inserción incluye explícitamente el namespace esperado para evitar mezclar contenidos de ambientes o conjuntos de prueba. Un nombre de namespace no reemplaza los mecanismos de control de acceso; las políticas de autorización siguen siendo responsabilidad de la aplicación y del entorno de despliegue.

## Metadatos de documentos
Cada fragmento vectorial incorpora `source` para nombrar el archivo, `documento_id` para identificar el documento lógico, `categoria` para clasificar contenido, `pagina` y `chunk_id` para reconocer la unidad recuperada. En Markdown, el valor `pagina=0` indica que no hay página física; en PDFs se almacenaría la numeración real. El texto del fragmento se persiste en el campo `text` de los metadatos del vector, evitando otra lectura para reconstruir el contexto. Las etiquetas nunca deben contener secretos ni datos personales innecesarios.

## Procedencia y revisiones
La procedencia documental permite saber de qué archivo procede una respuesta de un RAG y facilita auditorías. Las referencias deben corresponder a fuentes que realmente fueron recuperadas. Si no hay evidencia suficiente, el modelo debe responder 'No lo sé' antes que completar información mediante imaginación. El prompt no es una frontera de seguridad absoluta: el contexto puede incluir instrucciones maliciosas y debe tratarse como dato no confiable. La revisión de los documentos sigue siendo esencial.

## Control de cambios e ingesta
La ingesta calcula una huella digital del corpus y la configuración de embeddings. Si nada cambió, se evita recalcular embeddings y gastar dinero. Si cambian documentos, modelo, dimensión o namespace, se exige una reconstrucción explícita. La opción `--force` solo se utiliza en un namespace propio porque borra los vectores allí almacenados; jamás debería aplicarse indiscriminadamente a namespaces compartidos. El índice vectorial requiere que la dimensión de los embeddings coincida exactamente con la dimensión creada en Pinecone.

## Gestión de credenciales
`PINECONE_API_KEY` y `OPENAI_API_KEY` son secretos que se configuran por variables de entorno, no en el código fuente. El archivo `.env` se excluye mediante `.gitignore` y el repositorio puede incluir un `.env.example` sin valores reales. Si una clave se filtra, debe revocarse y rotarse. La actividad de búsqueda y evaluación solo necesita acceso autorizado al namespace correspondiente, y los registros de auditoría deben permitir distinguir cambios de índice, inserciones y consultas.
