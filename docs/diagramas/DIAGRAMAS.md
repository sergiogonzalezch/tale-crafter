# DIAGRAMAS — tale-crafter

> Consulta rápida mientras programas. Basado en el HOR v2 y en `INSTRUCTION.md`. Los diagramas están en **Mermaid** (se ven en GitHub, VS Code con extensión Mermaid y en `DIAGRAMAS.html`).

**Índice**

| Tipo | Diagrama | Fases donde se usa |
|---|---|---|
| Flujo | [F1 Primer uso y conexión de motores](#f1) | 6, 7, 15 |
| Flujo | [F2 Ingesta de documentos](#f2) | 9 |
| Flujo | [F3 Consulta RAG](#f3) | 10, 11 |
| Flujo | [F4 Del contenido confirmado a la imagen](#f4) | 12, 13 |
| Flujo | [F5 Ciclo de vida del contenido (estados)](#f5) | 3, 17 |
| Clases | [C1 Modelo de dominio](#c1) | 1, 2, 3 |
| Clases | [C2 Servicios, puertos y adaptadores](#c2) | 1, 7–13 |
| Secuencia | [S1 Primer arranque y conexión](#s1) | 7, 8, 15 |
| Secuencia | [S2 Subir y indexar un documento](#s2) | 9 |
| Secuencia | [S3 Consulta RAG con streaming](#s3) | 10 |
| Secuencia | [S4 Generación de imagen](#s4) | 12, 13 |
| Secuencia | [S5 Confirmar un contenido](#s5) | 3, 4 |
| Secuencia | [S6 Exportar la ficha](#s6) | 18 |
| Secuencia | [S7 Tronco de la fase 1 (con falsos)](#s7) | 1 |

---

# 1. Diagramas de flujo

<a id="f1"></a>
## F1 · Primer uso y conexión de motores

Regla: el sistema **nunca** inicia ni detiene los motores; solo se conecta a la dirección que el usuario indica.

```mermaid
flowchart TD
    A([Usuario abre la aplicación]) --> B{¿Existe un administrador?}
    B -- No --> C[Comando createadmin<br/>o pantalla de primer uso]
    B -- Sí --> D[Inicio de sesión]
    C --> D
    D --> E{¿Ajustes completos?}
    E -- Sí --> Z([Estudio listo])
    E -- No --> F[Asistente de primer uso]
    F --> G["Indicar dirección del motor de texto<br/>LM Studio o llama.cpp"]
    G --> H[Probar conexión]
    H --> I{¿Responde /v1/models?}
    I -- No --> J["Mensaje accionable:<br/>abre tu motor y revisa la dirección"]
    J --> G
    I -- Sí --> K[Elegir modelo de la lista]
    K --> L[Indicar dirección de ComfyUI]
    L --> M[Probar conexión de imagen]
    M --> N{¿Responde?}
    N -- No --> O["Modo sin imágenes<br/>o backend mock"]
    N -- Sí --> P[Guardar Ajustes]
    O --> P
    P --> Q{¿Modelo de embeddings descargado?}
    Q -- No --> R["Descargar a la carpeta del anfitrión<br/>con barra de progreso"]
    Q -- Sí --> Z
    R --> S{¿Descarga correcta?}
    S -- Sí --> Z
    S -- No --> T["Usar caché local si existe<br/>local_files_only"]
    T --> U{¿Hay caché?}
    U -- Sí --> Z
    U -- No --> V["Indexar deshabilitado<br/>mostrar cómo reintentar"]
    V --> Z
```

<a id="f2"></a>
## F2 · Ingesta de documentos

```mermaid
flowchart TD
    A([Usuario sube archivo o escribe nota]) --> B{¿Tipo y tamaño válidos?}
    B -- No --> X1[Error de validación 400]
    B -- Sí --> C[Calcular SHA-256]
    C --> D{¿Hash ya indexado en el proyecto?}
    D -- Sí --> X2["Responder: ya existe<br/>sin reindexar"]
    D -- No --> E[Guardar archivo con StoragePort]
    E --> F["Crear Document<br/>status = queued"]
    F --> G[Encolar tarea en Celery]
    G --> H[Responder 202 al cliente]
    G --> I[Worker llama al Motor de IA]
    I --> J[Extraer texto PDF, MD o TXT]
    J --> J2{"¿Documento permitido?<br/>moderación completa"}
    J2 -- No --> Q
    J2 -- Sí --> K["Trocear 1000-1500 caracteres<br/>solape 200"]
    K --> L[Vectorizar con el embedder integrado]
    L --> M["Guardar vectores en Qdrant<br/>colección del proyecto"]
    M --> N{¿Todo correcto?}
    N -- Sí --> O["Document.status = indexed"]
    N -- No --> P{¿Quedan reintentos?}
    P -- Sí --> I
    P -- No --> Q["Document.status = failed<br/>guardar error"]
```

<a id="f3"></a>
## F3 · Consulta RAG

```mermaid
flowchart TD
    A([Usuario pregunta o pide una categoría]) --> B["Filtro de entrada<br/>moderación y tamaño"]
    B --> C{¿Permitido?}
    C -- No --> X["Rechazo + fila en moderation_log"]
    C -- Sí --> D{"¿Categoría válida para la entidad<br/>y extensión válida para la categoría?"}
    D -- No --> X2[Error de dominio]
    D -- Sí --> E[Crear GenerationJob text_rag]
    E --> F{¿Caché semántica con similitud >= 0.95?}
    F -- Sí --> M[Devolver respuesta en caché]
    F -- No --> G[Vectorizar la pregunta]
    G --> H[Buscar en Qdrant]
    H --> I[Recuperar página padre de cada fragmento]
    I --> J[Ensamblar contexto 4000-8000 tokens]
    J --> K[Plantilla de prompt por categoría]
    K --> L["LLM en streaming por SSE"]
    L --> N["Filtro de salida por tramos<br/>antes de enviar cada uno"]
    N --> O[Guardar GeneratedText]
    O --> P["Guardar RagCitation inmutables<br/>fragmento, posición, puntuación"]
    P --> Q["Job completed"]
    M --> Q
    L -. error .-> R["Job failed<br/>con mensaje"]
```

<a id="f4"></a>
## F4 · Del contenido confirmado a la imagen

```mermaid
flowchart TD
    A([Usuario pulsa Generar imagen]) --> B{¿El EntityContent está confirmed?}
    B -- No --> X["Error de dominio:<br/>solo desde contenido confirmado"]
    B -- Sí --> C[LLM extrae atributos visuales]
    C --> D[Construir prompt de imagen]
    D --> E[Usuario revisa y edita el prompt]
    E --> F[Crear GenerationJob image_diffusion]
    F --> G[Responder 202]
    F --> H{IMAGE_BACKEND}
    H -- comfyui --> I["Cargar workflow FLUX.2 klein 4B<br/>y enviar por WebSocket"]
    H -- mock --> J[Imagen de prueba]
    H -- runpod --> K["Opcional fase 21"]
    I --> L{¿Terminó?}
    J --> L
    K --> L
    L -- No --> Y["Job failed<br/>guardar error"]
    L -- Sí --> M[Guardar archivo con StoragePort]
    M --> N[Crear MediaAsset]
    N --> O["Asignar EntityAsset<br/>rol gallery<br/>avatar y banner los elige el usuario"]
    O --> P["Job completed"]
```

<a id="f5"></a>
## F5 · Ciclo de vida del contenido (EntityContent)

```mermaid
stateDiagram-v2
    [*] --> pending: Generar o escribir
    pending --> pending: Editar
    pending --> confirmed: Confirmar
    pending --> discarded: Descartar
    confirmed --> confirmed: Editar
    confirmed --> discarded: Descartar o confirmar otro
    discarded --> confirmed: Recuperar
    discarded --> [*]: Eliminar
    confirmed --> [*]: Se usa para imagen y ficha
    note right of pending
        Máximo 5 pendientes por categoría.
        Un solo confirmado por categoría:
        al confirmar uno, los demás de su
        categoría pasan a discarded.
    end note
```

---

# 2. Diagramas de clases

<a id="c1"></a>
## C1 · Modelo de dominio (2.0, 3FN)

```mermaid
classDiagram
    direction LR
    class User {
        +UUID id
        +string email
        +string password_hash
        +int token_version
    }
    class Project {
        +UUID id
        +string name
        +string embedding_model
        +int embedding_dims
        UNIQUE(owner, name)
    }
    class Document {
        +UUID id
        +string filename
        +string file_type
        +string content_hash
        +status queued|indexed|failed
    }
    class Entity {
        +UUID id
        +entity_type
        +string name
        +string role_or_title
        +json tags
        +string summary
        UNIQUE(project, name)
    }
    class EntityContent {
        +UUID id
        +category
        +string body
        +state pending|confirmed|discarded
    }
    class GenerationJob {
        +UUID id
        +modality
        +status queued|processing|completed|failed
        +string prompt
        +json parameters
        +string error_message
    }
    class GeneratedText {
        +UUID id
        +category
        +string content
    }
    class RagCitation {
        +UUID id
        +UUID document_id
        +string chunk_text
        +float similarity_score
        +int rank_order
    }
    class MediaAsset {
        +UUID id
        +media_type
        +string storage_path
        +string mime_type
        +int file_size_bytes
        +json technical_metadata
    }
    class EntityAsset {
        +role avatar|banner|gallery
        +int display_order
    }
    class Dossier {
        +UUID id
        +string share_token
        +bool is_share_enabled
    }
    class DossierSection {
        +string section_title
        +string body_markdown
        +int display_order
    }
    class ModerationLog {
        +layer input|output|document
        +string reason
    }

    User "1" --> "*" Project : posee
    Project "1" --> "*" Document
    Project "1" --> "*" Entity
    Entity "1" --> "*" EntityContent
    Entity "1" --> "*" GenerationJob
    GenerationJob "1" --> "*" GeneratedText
    GeneratedText "1" --> "*" RagCitation
    RagCitation ..> Document : referencia blanda
    GenerationJob "1" --> "*" MediaAsset
    Entity "1" --> "*" EntityAsset
    MediaAsset "1" --> "*" EntityAsset
    Entity "1" --> "1" Dossier
    Dossier "1" --> "*" DossierSection
    DossierSection ..> MediaAsset : imagen destacada
    ModerationLog ..> GenerationJob : referencia blanda
```

<a id="c2"></a>
## C2 · Servicios, puertos y adaptadores

Los servicios dependen de **puertos** (`Protocol`); los adaptadores los implementan. Los falsos de las pruebas también.

```mermaid
classDiagram
    direction TB
    class ProjectService {
        +create(owner_id, name) Project
        +get_owned(owner_id, project_id) Project
    }
    class DocumentService {
        +register(owner_id, project_id, filename, file_type, storage_path) Document
    }
    class EntityService {
        +create(owner_id, project_id, entity_type, name) Entity
    }
    class TextGenerationService {
        +generate(owner_id, entity_id, category, extension) GeneratedText
    }
    class ContentService {
        +promote(generated_text_id) EntityContent
        +edit(content_id, body) EntityContent
        +confirm(content_id) EntityContent
        +discard(content_id) EntityContent
    }
    class ImageGenerationService {
        +request_image(content_id, prompt) GenerationJob
    }
    class ExportService {
        +export(entity_id, format) bytes
    }

    class EnginePort {
        <<Protocol>>
        +index_document(project_id, document_id, storage_path)
        +generate_text(project_id, entity, category, extension) TextResult
        +generate_image(prompt, parameters) ImageResult
    }
    class SourceTextPort {
        <<Protocol>>
        +get_source_text(owner_id, generated_text_id) SourceText
    }
    class StoragePort {
        <<Protocol>>
        +save(path, data)
        +open(path) bytes
    }
    class LLMClient {
        <<Protocol>>
        +stream_chat(messages) Iterator
        +list_models() list
    }
    class Embedder {
        <<Protocol>>
        +embed(texts) list
    }
    class VectorStore {
        <<Protocol>>
        +upsert(collection, vectors)
        +search(collection, vector, k) list
    }
    class ImageBackend {
        <<Protocol>>
        +generate(prompt, parameters) bytes
    }

    class HttpEngineAdapter
    class FakeEngine
    class LocalStorage
    class MinioStorage
    class OpenAICompatibleLLM
    class SentenceTransformerEmbedder
    class QdrantStore
    class ComfyUIBackend
    class MockImageBackend

    DocumentService --> EnginePort
    DocumentService --> ProjectService
    EntityService --> ProjectService
    TextGenerationService --> EnginePort
    TextGenerationService --> EntityService
    ContentService --> SourceTextPort
    SourceTextService ..|> SourceTextPort
    ImageGenerationService --> EnginePort
    ImageGenerationService --> ContentService
    ImageGenerationService --> StoragePort
    ExportService --> StoragePort

    HttpEngineAdapter ..|> EnginePort
    FakeEngine ..|> EnginePort
    LocalStorage ..|> StoragePort
    MinioStorage ..|> StoragePort
    OpenAICompatibleLLM ..|> LLMClient
    SentenceTransformerEmbedder ..|> Embedder
    QdrantStore ..|> VectorStore
    ComfyUIBackend ..|> ImageBackend
    MockImageBackend ..|> ImageBackend
```

Nota: `LLMClient`, `Embedder`, `VectorStore` e `ImageBackend` viven en el **Motor de IA**; `EnginePort` y `StoragePort` viven en el **Core**. Lo que cruza entre los dos servicios es solo HTTP (`contracts/`).

---

# 3. Diagramas de secuencia

<a id="s1"></a>
## S1 · Primer arranque y conexión

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant FE as Frontend
    participant CO as Core Django
    participant AI as Motor de IA
    participant LLM as Motor de texto (anfitrión)
    participant HF as Carpeta de modelos (anfitrión)

    U->>FE: Abre la app
    FE->>CO: GET /api/v1/settings/
    CO-->>FE: Ajustes vacíos
    FE->>U: Muestra el asistente
    U->>FE: Escribe dirección del motor de texto
    FE->>CO: POST /settings/connection/test
    CO->>AI: probar conexión
    AI->>LLM: GET /v1/models
    alt Motor encendido
        LLM-->>AI: lista de modelos
        AI-->>CO: ok + modelos
        CO-->>FE: ok + modelos
        U->>FE: Elige modelo
        FE->>CO: PUT /settings/
    else Motor apagado
        AI-->>CO: error ExternalServiceError
        CO-->>FE: mensaje accionable
    end
    AI->>HF: ¿Existe el modelo de embeddings?
    alt No existe
        AI->>HF: Descargar (progreso)
        FE->>AI: GET /embedder/status (consulta periódica)
        AI-->>FE: porcentaje
    else Existe
        HF-->>AI: usar caché local
    end
    FE->>U: Estudio listo
```

<a id="s2"></a>
## S2 · Subir e indexar un documento

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router (Core)
    participant DS as DocumentService
    participant ST as StoragePort
    participant Q as Celery + Redis
    participant AI as Motor de IA
    participant EM as Embedder
    participant VS as Qdrant

    U->>R: POST /projects/{id}/documents (archivo)
    R->>DS: register(...)
    DS->>ST: save(archivo)
    DS->>DS: crear Document queued
    DS->>Q: encolar indexación
    R-->>U: 202 Accepted
    Q->>AI: POST /ingest {document_id}
    AI->>AI: extraer texto y trocear
    AI->>EM: embed(chunks)
    EM-->>AI: vectores
    AI->>VS: upsert(colección del proyecto)
    alt Éxito
        AI-->>Q: ok
        Q->>DS: marcar indexed
    else Falla
        AI-->>Q: error
        Q->>Q: reintentar
        Q->>DS: marcar failed + mensaje
    end
    U->>R: GET /documents/{id}
    R-->>U: estado actual
```

<a id="s3"></a>
## S3 · Consulta RAG con streaming

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router (Core)
    participant TS as TextGenerationService
    participant AI as Motor de IA
    participant F as Filtros de moderación
    participant EM as Embedder
    participant VS as Qdrant
    participant LLM as Motor de texto

    U->>R: POST /entities/{id}/generate {categoría}
    R->>TS: generate(...)
    TS->>TS: validar categoría y extensión, y crear job
    TS->>AI: POST /query (SSE)
    AI->>F: moderar entrada
    F-->>AI: permitido
    AI->>EM: embed(pregunta)
    AI->>VS: search(vector, k)
    VS-->>AI: fragmentos
    AI->>AI: página padre y contexto
    AI->>LLM: chat completions (stream)
    loop tokens
        LLM-->>AI: token
        AI->>F: moderar tramo
        AI-->>TS: evento token
        TS-->>U: evento token
    end
    AI-->>TS: evento done + citas
    TS->>TS: guardar GeneratedText y RagCitation
    TS->>TS: job completed
    TS-->>U: evento done
```

<a id="s4"></a>
## S4 · Generación de imagen

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router (Core)
    participant IS as ImageGenerationService
    participant CS as ContentService
    participant AI as Motor de IA
    participant CF as ComfyUI (anfitrión)
    participant ST as StoragePort

    U->>R: POST /contents/{id}/image {prompt}
    R->>IS: request_image(...)
    IS->>CS: verificar estado confirmed
    alt No confirmado
        CS-->>IS: ValidationFailed
        IS-->>R: error de dominio
        R-->>U: 422
    else Confirmado
        IS->>IS: crear job image_diffusion
        R-->>U: 202 + job_id
        IS->>AI: POST /image
        AI->>CF: enviar workflow FLUX.2 klein 4B
        CF-->>AI: progreso por WebSocket
        CF-->>AI: imagen final
        AI-->>IS: bytes + metadatos
        IS->>ST: save(imagen)
        IS->>IS: crear MediaAsset y EntityAsset
        IS->>IS: job completed
    end
    U->>R: GET /jobs/{id}
    R-->>U: estado y recurso
```

<a id="s5"></a>
## S5 · Confirmar un contenido

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router
    participant CS as ContentService
    participant DB as Base de datos

    U->>R: POST /contents/{id}/confirm
    R->>CS: confirm(content_id)
    CS->>DB: BEGIN
    CS->>DB: leer contenido
    alt Ya está confirmed
        CS-->>R: Conflict
        R-->>U: 409
    else Es pending o discarded
        CS->>DB: marcar discarded los demás de la categoría
        CS->>DB: marcar confirmed
        CS->>DB: COMMIT
        CS-->>R: contenido confirmado
        R-->>U: 200
    end
```

<a id="s6"></a>
## S6 · Exportar la ficha

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router
    participant ES as ExportService
    participant DS as DossierService
    participant ST as StoragePort

    U->>R: GET /entities/{id}/export?format=html
    R->>ES: export(entity_id, format)
    ES->>DS: obtener dossier y secciones
    DS-->>ES: datos de la ficha
    ES->>ST: leer imágenes destacadas
    ST-->>ES: bytes
    ES->>ES: elegir estrategia por formato
    ES->>ES: generar archivo autocontenido
    ES-->>R: bytes + tipo de contenido
    R-->>U: descarga
    Note over ES: Nunca incluye secretos ni datos de otros usuarios
```

<a id="s7"></a>
## S7 · Tronco de la fase 1 (solo servicios y falsos)

```mermaid
sequenceDiagram
    autonumber
    participant T as test_trunk_flow
    participant PS as ProjectService
    participant DS as DocumentService
    participant ES as EntityService
    participant TS as TextGenerationService
    participant FE as FakeEngine
    participant DB as Base de datos (SQLite)

    T->>PS: create(owner, "Mundo")
    PS->>DB: insertar Project
    T->>DS: register(archivo)
    DS->>FE: index_document(...)
    FE-->>DS: ok
    DS->>DB: Document indexed
    T->>ES: create(personaje)
    ES->>DB: insertar Entity
    T->>TS: generate(entity, backstory)
    TS->>DB: crear GenerationJob
    TS->>FE: generate_text(...)
    FE-->>TS: texto + citas simuladas
    TS->>DB: GeneratedText + RagCitation
    TS->>DB: job completed
    T->>T: afirmar texto, citas y estados
```
