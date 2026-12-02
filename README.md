# Pre-entrega 4 — Sistema RAG híbrido en Pinecone Serverless

Proyecto en **Python 3.12** que indexa documentos técnicos en **Pinecone Serverless**, recupera fragmentos con una combinación de **vectores OpenAI + BM25**, evalúa resultados con un **Golden Set de cinco preguntas** y, opcionalmente, genera respuestas basadas en el contexto con OpenAI o Anthropic.

**Estado de verificación (2 de diciembre de 2026):** ingesta en Pinecone Serverless, reutilización del índice, recuperación híbrida y evaluación ejecutadas en Windows con **Python 3.12.10**. Se indexaron **8 documentos en 11 fragmentos**, el benchmark de 5 preguntas obtuvo **Precision@5 = 0.440** y **Recall@5 = 1.000**, y **13 pruebas automatizadas aprobaron**. Estos resultados corresponden exclusivamente al dataset y configuración de esta entrega.

## Arquitectura

### 1. Ingesta y almacenamiento

```text
8 documentos Markdown (data/*.md)
            ↓
RecursiveCharacterTextSplitter
     650 tokens / 75 overlap
            ↓
OpenAIEmbeddings (text-embedding-3-small; 1536 dimensiones)
            ↓
Pinecone Serverless  [INDEX_NAME]
  └─ namespace: curso-e4
     └─ metadata por chunk:
        source, documento_id, categoria, pagina=0, titulo,
        chunk_id, tokens y text (contenido original)
```

`pagina=0` significa **no aplica** para Markdown; no inventamos un número de página físico. El tamaño de 650 tokens es un máximo objetivo, de modo que un fragmento final puede ser más corto. El almacenamiento de `text` en metadatos lo efectúa `PineconeVectorStore` al insertar cada documento.

### 2. Recuperación híbrida y generación

```text
Consulta
   ├─ Embedding (mismo modelo que en ingesta) → Pinecone vectorial ─┐
   └─ BM25 léxico construido con los mismos chunks locales ────────┤
                                                                    ↓
                                               EnsembleRetriever (RRF)
                                                  60% vector + 40% BM25
                                                                    ↓
                                                  Top-5 fragmentos únicos
                                                                    ↓
                                      Prompt + ChatOpenAI / ChatAnthropic
                                                                    ↓
                                          Pydantic: respuesta + referencias
```

**Detalle de escalabilidad:** Pinecone almacena y busca vectores **en la nube**. BM25 permanece **local** y se reconstruye desde `data/` al ejecutar el programa, por simplicidad didáctica. Este diseño combina recuperación remota escalable con búsqueda léxica local; **no implica que BM25 sea distribuido ni que el sistema completo escale sin límites**. Para producción se podría usar un índice léxico compartido o búsqueda híbrida remota.

## Archivos

| Archivo | Propósito |
|---|---|
| `pinecone_setup.py` | Verifica y, si falta, crea un índice Serverless con dimensión 1536 y métrica cosine |
| `corpus.py` | Lee Markdown y produce chunks con IDs estables y metadatos |
| `ingest.py` | Genera embeddings y escribe vectores + texto en Pinecone; evita reindexaciones innecesarias |
| `retriever.py` | `RAGSystem` con `EnsembleRetriever` (BM25 + Pinecone), top-5 |
| `metrics.py` | Cálculo de Precision@k, Recall@k y medias macro |
| `evaluate.py` | Ejecuta cinco preguntas, muestra resultados y guarda un JSON local |
| `golden_set.json` | Preguntas y fuentes relevantes esperadas |
| `rag.py` | Generación asíncrona basada en contexto con Pydantic |
| `main.py` | CLI para recuperar fragmentos o generar una respuesta |
| `settings.py` | Configuración única y validación de credenciales |
| `schemas.py` | Esquema Pydantic de salida |
| `data/` | Ocho documentos Markdown de ejemplo sobre sistemas de pagos |
| `tests/` | Pruebas unitarias sin consumo de API |

## Requisitos

- Python **3.12** y acceso a Internet.
- Una **API key de Pinecone** y una **API key de OpenAI** (para embeddings). Si se quiere responder con Claude, añadir también una clave de Anthropic.
- Un proyecto de Pinecone donde se permitan índices Serverless; la disponibilidad de regiones, límites y costos depende del plan.
- El SDK de Pinecone se fija a versiones **7.x** compatibles con `langchain-pinecone==0.2.13` en `requirements.txt` para mantener estable la interfaz vectorial usada en el ejemplo. Las versiones posteriores pueden requerir adaptar la creación del índice.

## Instalación en Windows PowerShell

Abrí la carpeta del repositorio en VS Code:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python --version
```

Se comprobó la instalación y la ejecución sobre **Python 3.12.10**.

![Instalación de dependencias](docs/capturas/01_dependencias.png)

![Versión de Python](docs/capturas/02_python_version.png)

Creá el archivo privado de variables:

```powershell
Copy-Item .env.example .env
```

Completalo con tus propias claves y valores (sin subirlo a Git):

```dotenv
PINECONE_API_KEY=TU_CLAVE_PINECONE
OPENAI_API_KEY=TU_CLAVE_OPENAI
ANTHROPIC_API_KEY=
INDEX_NAME=coderhouse-e4-rag
PINECONE_NAMESPACE=curso-e4
PINECONE_CLOUD=aws
PINECONE_REGION=us-east-1
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSION=1536
TOP_K=5
LLM_PROVIDER=openai
OPENAI_MODEL=gpt-4o-mini
ANTHROPIC_MODEL=claude-haiku-4-5
```

Para conseguir `PINECONE_API_KEY`, ingresá a la consola oficial de Pinecone. Elegí una región Serverless admitida por tu proyecto y actualizá `PINECONE_REGION` si corresponde. **Una API key de OpenAI es independiente de una suscripción a ChatGPT.** Las solicitudes de embedding, las consultas al modelo y Pinecone pueden tener costo.

## Crear el índice y poblarlo

```powershell
python ingest.py
```

El script:

1. Lee `data/*.md` y prepara los fragmentos.
2. Verifica el índice y lo crea si no existe; si existe, valida dimensión **1536** y métrica **cosine**.
3. Usa el namespace `PINECONE_NAMESPACE` tanto para escribir como para consultar.
4. Sube el texto original en metadata (`text`) y las etiquetas `source`, `documento_id`, `pagina`, `categoria`, `chunk_id`.
5. Guarda un estado local en `.rag_state/` (excluido de Git) y evita reembeddings cuando el corpus está igual.

Repetí para probar la persistencia:

```powershell
python ingest.py
```

**Resultado de la primera ejecución:** se procesaron **8 documentos**, se generaron **11 fragmentos** y se creó/validó el índice `coderhouse-e4-rag` de **1536 dimensiones**, con la inserción de los vectores en el namespace `curso-e4`.

![Primera ingesta y creación del índice](docs/capturas/03_ingesta_pinecone.png)

**Resultado de la segunda ejecución:** el script detectó que el índice ya estaba poblado y mostró que **no se recalcularon embeddings**.

![Reutilización de Pinecone sin recalcular embeddings](docs/capturas/04_persistencia.png) Si modificaste archivos de `data/` o su configuración, el script requiere una reconstrucción explícita:

```powershell
python ingest.py --force
```

**Advertencia:** `--force` borra los vectores **del namespace configurado** antes de reconstruirlo. Usalo únicamente si ese namespace es tuyo y no está compartido con otros proyectos. No borra el índice completo.

## Ver el top-5 de recuperación híbrida

```powershell
python main.py --retrieve-only --question "¿Qué significa HTTP 429 y cómo aplicar Retry-After?"
```

Esto muestra las cinco fuentes/chunks recuperados sin invocar el LLM. Se harán consultas de embeddings y Pinecone, por lo que pueden generar costos pequeños.

**Resultado observado:** se recuperaron **5 fragmentos**. El primero correspondió a `02_rate_limiting`, apropiado para la consulta HTTP 429/Retry-After. Los otros resultados incluyeron idempotencia, observabilidad, transacciones y Redis.

![Recuperación híbrida top-5](docs/capturas/05_recuperacion_hibrida.png)

## Evaluación con Golden Set

```powershell
python evaluate.py
```

El archivo `golden_set.json` contiene **cinco preguntas** y, para cada una, los IDs de **todos los documentos considerados relevantes**. `evaluate.py` recupera top-5 por consulta y calcula:

- **Precision@5:** número de **fragmentos** del top-5 cuyo `documento_id` pertenece al conjunto relevante, dividido por 5.
- **Recall@5:** número de **documentos relevantes distintos** encontrados entre los top-5 fragmentos, dividido por el total de documentos relevantes para esa pregunta.
- **Promedio macro:** promedio simple de cada métrica sobre las cinco preguntas.

De esta forma, los cinco lugares recuperados cuentan para la precisión aunque haya varios fragmentos del mismo archivo; para recall, un documento encontrado varias veces se cuenta una sola vez. Son dos medidas relacionadas pero con distinta unidad de conteo, decisión que documentamos explícitamente para no confundir resultados.

### Resultados obtenidos (ejecución real)

La evaluación se ejecutó con **5 preguntas** del `golden_set.json` y `top_k=5`.

| Métrica | Valor |
|---|---:|
| Preguntas evaluadas | **5** |
| Precision@5 promedio (macro) | **0.440 (44%)** |
| Recall@5 promedio (macro) | **1.000 (100%)** |

Salida final observada:

```text
=== REPORTE GLOBAL ===
Preguntas: 5
Precision@5 promedio: 0.440
Recall@5 promedio: 1.000
```

![Evaluación real de Precision y Recall](docs/capturas/06_evaluacion.png)

**Interpretación:** en estas cinco preguntas se encontraron todas las fuentes relevantes etiquetadas en el Golden Set dentro de los cinco resultados, pero varios fragmentos recuperados no pertenecían a fuentes marcadas como relevantes. El valor de Precision@5 es una media sobre **fragmentos** y Recall@5 se calcula sobre **documentos relevantes distintos**, de acuerdo con las definiciones anteriores.

El script también guarda el detalle local en `results/evaluacion.json` (excluido de Git). Este benchmark es pequeño, por lo que los valores no permiten afirmar un desempeño general ni demuestran la calidad factual de respuestas generadas por un LLM.

## Generación RAG opcional (End-to-End)

```powershell
python main.py --provider openai --question "¿Cómo proteger las claves API?"
python main.py --provider anthropic --question "¿Cómo proteger las claves API?"
```

`rag.py` arma el contexto a partir del top-5, instruye al LLM a contestar solo con esos fragmentos y a decir **«No lo sé»** si no se encuentra la respuesta. `PydanticOutputParser` transforma el resultado a `RAGResponse(respuesta, referencias)`; se revisa que las fuentes citadas existan entre los fragmentos recuperados. Este control detecta referencias inexistentes, **pero no garantiza** que la interpretación del texto sea correcta.

Pregunta trampa sugerida:

```powershell
python main.py --provider openai --question "¿Cuál es el salario del CEO de esta empresa?"
```

Salida **esperada**, que debe comprobarse con una ejecución real:

```json
{"respuesta":"No lo sé","referencias":[]}
```

## Tests

```powershell
python -m pytest -v
```

**Resultado real:** `13 passed in 0.53s`, ejecutado con **Python 3.12.10**.

![Pruebas automatizadas aprobadas](docs/capturas/07_pytest.png)

Los tests verifican el corpus y chunking, las funciones de evaluación y los esquemas Pydantic. No requieren claves API para generar respuestas ni llamadas al índice de Pinecone; no reemplazan la prueba de integración realizada con `ingest.py`, `main.py --retrieve-only` y `evaluate.py`.

## Seguridad y limitaciones

- No subir `.env`, `.venv/`, `.rag_state/`, ni resultados generados con datos privados.
- **No compartir capturas que muestren credenciales.** `.env.example` sí se comparte sin valores reales.
- Pinecone guarda vectores, metadatos y texto de los documentos en la **nube**, no en tu disco. No subir documentos confidenciales ni datos personales no autorizados.
- El BM25 es local; el vector store está en Pinecone. Recuperar los documentos desde `data/` permite reconstruir ambas partes.
- `EnsembleRetriever` fusiona rankings con reciprocal rank fusion, no suma directamente los scores de BM25 y coseno.
- Los top-5 son fragmentos, no necesariamente cinco archivos diferentes.
- La evaluación mide recuperación, no calidad factual final de la generación.

## Referencias técnicas

- [Pinecone — índices Serverless](https://sdk.pinecone.io/python/how-to/indexes/serverless.html)
- [LangChain — PineconeVectorStore](https://reference.langchain.com/python/langchain-pinecone/vectorstores/PineconeVectorStore)
- [LangChain — BM25Retriever](https://reference.langchain.com/python/langchain-community/retrievers/bm25/BM25Retriever)
- [LangChain — EnsembleRetriever](https://reference.langchain.com/python/langchain-classic/retrievers/ensemble/EnsembleRetriever)
