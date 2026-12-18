# CRONOGRAMA — tale-crafter (24 fases de 1 semana)

> Documento para el **agente de código**. Fuente: HOR de tale-crafter, versión 2 (12/12/2026). Se lee junto con `INSTRUCTION.md`.

## Cómo usar este documento

1. Trabaja **una fase a la vez**, en orden. No empieces la siguiente hasta cumplir todos los **criterios de salida** de la actual.
2. Respeta `INSTRUCTION.md`: capas (`models` → `services` → `routers` + `filters`), principios SOLID, YAGNI, DRY y KISS.
3. Cada fase lista **tareas**, **archivos esperados**, **requisitos del HOR** que cubre y lo que **no se debe hacer**. Lo que no aparece en la fase no se construye (YAGNI).
4. Si una tarea exige tocar una capa de otra fase, detente y anota la discrepancia en `docs/adr/` en lugar de improvisar.
5. Al terminar una fase: pruebas en verde, `make lint` en verde, y una línea en `CHANGELOG.md`.

## Resumen

- **Duración:** 24 semanas (una fase por semana). Las fases de seguridad 7S y 11S se añadieron sin renumerar las demás. Las fases 21 y 22 absorben la holgura.
- **Restricción de la fase 1:** primero se construye el **tronco de la lógica del servicio** (modelos y servicios con puertos y falsos), sin HTTP ni interfaz.
- **Pila:** Core en Django 5 + DRF; Motor de IA en FastAPI; Qdrant, Redis y PostgreSQL; frontend Angular 22 con spartan/ui y Tailwind CSS 4.
- **Modelos:** motor de texto del usuario (LM Studio o llama.cpp) por API compatible con OpenAI; FLUX.2 [klein] 4B en ComfyUI; embedder integrado `paraphrase-multilingual-MiniLM-L12-v2`.

| Fase | Bloque | Título | Requisitos principales |
|---:|---|---|---|
| 1 | Tronco y datos | [Tronco de la lógica del servicio](#fase-1) | FR-002, FR-003 (lógica), FR-007, FR-008 (núcleo), FR-012, FR-015 |
| 2 | Tronco y datos | [Esquema 3FN completo y migraciones](#fase-2) | NFR-002, NFR-005, NFR-006, NFR-008, NFR-024 |
| 3 | Tronco y datos | [Ciclo de contenido y reglas de dominio](#fase-3) | FR-013, FR-011, FR-008 (categorías) |
| 4 | API del Core | [Routers y filtros de la API v1](#fase-4) | FR-002, FR-007, FR-013 |
| 5 | API del Core | [Autenticación local y primer arranque](#fase-5) | FR-001, FR-028, FR-029 |
| 6 | API del Core | [Banderas, Ajustes y salud del sistema](#fase-6) | FR-030, FR-034, FR-040 (parte del Core) |
| 7 | Motor de IA | [Motor de IA: esqueleto y cliente de LLM](#fase-7) | FR-027, FR-037, FR-038, FR-040 (parte del motor) |
| 7S | Seguridad | [Guardrails de texto](#fase-7s) | FR-021, SEC-006 |
| 8 | Motor de IA | [Embedder integrado y almacén vectorial](#fase-8) | FR-039, FR-041, FR-042 |
| 9 | Motor de IA | [Ingesta de documentos](#fase-9) | FR-003, FR-004, FR-005 |
| 10 | Motor de IA | [Consulta RAG y streaming](#fase-10) | FR-009, FR-012 |
| 11 | Motor de IA | [Story Engine](#fase-11) | FR-008, FR-010, FR-011 |
| 11S | Seguridad | [Guardrails semánticos y pruebas de ataque](#fase-11s) | FR-021, FR-035 |
| 12 | Motor de IA | [Generación de imagen con ComfyUI](#fase-12) | FR-014, FR-015, FR-036 |
| 13 | Motor de IA | [Del contenido confirmado a la imagen](#fase-13) | FR-014, FR-016 |
| 14 | Motor de IA | [Auto-Discovery de entidades](#fase-14) | FR-006 |
| 15 | Interfaz | [Frontend: base y asistente de primer uso](#fase-15) | FR-040, FR-042 |
| 16 | Interfaz | [Frontend: estudio, documentos y RAG](#fase-16) | FR-002, FR-003, FR-005, FR-006, FR-007, FR-041 |
| 17 | Interfaz | [Frontend: contenido, imágenes y fichas](#fase-17) | FR-013, FR-014, FR-016, FR-018 |
| 18 | Producto | [Dossier y exportación de la ficha](#fase-18) | FR-017, FR-018, FR-031, FR-032 |
| 19 | Producto | [Contenedores, instalación y guía de motores](#fase-19) | FR-026, FR-037 |
| 20 | Producto | [Seguridad, calidad y observabilidad](#fase-20) | SEC-009, SEC-013 |
| 21 | Cierre | [Banderas de despliegue futuro y opcionales](#fase-21) | FR-019, FR-033 |
| 22 | Cierre | [Estabilización y publicación](#fase-22) | NFR-016, NFR-018, NFR-020 |

## Hitos

| Hito | Al cerrar la fase | Resultado | Se demuestra con |
|---|---:|---|---|
| M1 | 1 | Tronco funcionando con falsos | Se puede demostrar el flujo documento → texto con citas sin HTTP. |
| M2 | 6 | API del Core utilizable | Autenticación, CRUD, banderas y salud disponibles. |
| M3 | 14 | Motor de IA completo | Ingesta, RAG, Story Engine, imagen y Auto-Discovery. |
| M4 | 18 | Producto completo en local | Interfaz y exportación de fichas de extremo a extremo. |
| M5 | 22 | Release v0.1.0 | Instalable por terceros y documentado. |

---

<a id="fase-1"></a>
## Fase 1 — Tronco de la lógica del servicio

**Semana:** 1 · **Bloque:** Tronco y datos

**Objetivo.** Dejar funcionando, sin HTTP ni interfaz, el flujo completo documento → entidad → texto generado con citas, usando puertos y adaptadores falsos. Es la columna vertebral sobre la que se apoya todo lo demás.

**Tareas**

- [x] Crear el repositorio desde la plantilla de INSTRUCTION.md (carpetas, pyproject, ruff, pytest, import-linter, CI mínimo).
- [x] Modelos núcleo mínimos en `models/`: Project, Document, Entity, GenerationJob, GeneratedText, RagCitation (solo los campos que el flujo usa).
- [x] Definir los puertos (Protocol) que el Core necesita: `EnginePort` (indexar documento, generar texto) y `StoragePort` (guardar archivo).
- [x] Escribir los adaptadores falsos en memoria (`FakeEngine`, `FakeStorage`) dentro de `tests/fakes/`.
- [x] Servicios: `ProjectService`, `DocumentService` (registrar → indexar por puerto → estado), `EntityService`, `TextGenerationService` (job → generar → guardar texto y citas).
- [x] Errores de dominio en `common/errors.py` (NotFound, Conflict, ValidationFailed, PermissionDenied) y regla «categoría válida según tipo de entidad».
- [x] Prueba de extremo a extremo del tronco: un solo test que recorre el flujo completo con los falsos.

**Archivos esperados**

- `backend/core/apps/common/errors.py`
- `backend/core/apps/common/models/mixins.py`
- `backend/core/apps/projects/models/project.py`
- `backend/core/apps/projects/services/project_service.py`
- `backend/core/apps/documents/models/document.py`
- `backend/core/apps/documents/services/document_service.py`
- `backend/core/apps/documents/services/ports.py`
- `backend/core/apps/entities/models/entity.py`
- `backend/core/apps/entities/services/entity_service.py`
- `backend/core/apps/jobs/models/`
- `backend/core/apps/jobs/services/text_generation_service.py`
- `backend/core/apps/jobs/services/ports.py`
- `backend/core/apps/jobs/tests/fakes.py`
- `backend/core/apps/jobs/tests/test_trunk_flow.py`

**Requisitos del HOR:** FR-002, FR-003 (lógica), FR-007, FR-008 (núcleo), FR-012, FR-015; NFR-007, NFR-014

**Criterios de salida**

- [x] `make test` en verde, incluido `test_trunk_flow` ejecutado solo con falsos (sin red, sin Qdrant, sin GPU).
- [x] `make lint` en verde: ruff e import-linter confirman que `services` no importa `routers` ni `adapters`.
- [x] Ningún `views.py`, serializador ni URL todavía.

**No hacer (YAGNI)**

- No crear routers, serializadores ni URLs.
- No escribir el esquema 3FN completo (fase 2).
- No crear una capa de repositorios: los servicios usan el ORM directamente.
- No conectar Qdrant, LM Studio ni ComfyUI reales.

---

<a id="fase-2"></a>
## Fase 2 — Esquema 3FN completo y migraciones

**Semana:** 2 · **Bloque:** Tronco y datos

**Objetivo.** Completar las 11 tablas del esquema 3FN con sus restricciones y dejar migraciones reversibles en SQLite y PostgreSQL.

**Tareas**

- [x] Modelos restantes: MediaAsset, EntityAsset, Dossier, DossierSection, ModerationLog y la tabla de Ajustes (`AppSetting`).
- [x] Restricciones: `UNIQUE(owner_id, name)`, `UNIQUE(project_id, name)`, CHECK de enumeraciones y claves foráneas con la política ON DELETE del HOR.
- [x] Mixin de borrado lógico (`is_deleted`, `deleted_at`) y manager que lo excluye por defecto.
- [x] Vistas SQL de lectura (`v_entity_contents`, `v_image_records`) mediante migración. *(`v_entity_contents` se creó en la fase 3, ver ADR 0002.)*
- [x] Prueba de migración: aplicar, revertir y volver a aplicar en SQLite y en PostgreSQL (servicio del Compose de desarrollo).
- [x] Ajustar los servicios de la fase 1 al esquema final sin cambiar su API pública.

**Archivos esperados**

- `backend/core/apps/media/models/`
- `backend/core/apps/dossiers/models/`
- `backend/core/apps/common/models/soft_delete.py`
- `backend/core/apps/*/migrations/`
- `docker/compose.dev.yml (PostgreSQL)`

**Requisitos del HOR:** NFR-002, NFR-005, NFR-006, NFR-008, NFR-024; FR-016 (modelo), FR-018 (modelo), FR-020

**Criterios de salida**

- [x] `migrate` y `migrate <app> zero` funcionan en SQLite y PostgreSQL.
- [x] Las pruebas de la fase 1 siguen en verde sin modificar sus aserciones.
- [x] Documento `docs/adr/0002-esquema-3fn.md` con las decisiones de claves y cascadas.

**No hacer (YAGNI)**

- No crear tablas de comunidad ni de compartición (fase 21).
- No añadir campos «por si acaso».

---

<a id="fase-3"></a>
## Fase 3 — Ciclo de contenido y reglas de dominio

**Semana:** 3 · **Bloque:** Tronco y datos

**Objetivo.** Implementar las reglas del contenido editable y de las categorías, todavía solo como servicios.

**Tareas**

- [x] Modelo `EntityContent` con estados `pending`, `confirmed`, `discarded` y marcas de edición.
- [x] `ContentService`: promover un texto generado a contenido pendiente, editar, confirmar y descartar.
- [x] Regla: un solo confirmado por categoría; al confirmar uno, los demás de su categoría pasan a `discarded`; un descartado se recupera confirmándolo; máximo 5 pendientes por categoría (ver ADR 0003).
- [x] Reglas de categoría por tipo de entidad en `entities/services/category_rules.py` (por ejemplo, `location` sin `backstory`, `item` sin `scene`).
- [x] Extensión del texto (corta, media, larga) como valor tipado que `TextGenerationService` recibe.
- [x] Pruebas de cada transición de estado, incluidas las inválidas.

**Archivos esperados**

- `backend/core/apps/entities/models/entity_content.py`
- `backend/core/apps/entities/services/content_service.py`
- `backend/core/apps/entities/services/category_rules.py`
- `backend/core/apps/entities/tests/test_content_lifecycle.py`

**Requisitos del HOR:** FR-013, FR-011, FR-008 (categorías)

**Criterios de salida**

- [x] Tabla de transiciones cubierta al 100 % por pruebas.
- [x] Una función única (`category_rules.is_allowed`) decide qué categorías admite cada tipo; nadie más lo comprueba.

**No hacer (YAGNI)**

- No exponer endpoints todavía.
- No crear un motor de estados genérico: un `if` explícito basta.

---

<a id="fase-4"></a>
## Fase 4 — Routers y filtros de la API v1

**Semana:** 4 · **Bloque:** API del Core

**Objetivo.** Exponer los servicios de las fases 1 a 3 por HTTP con routers delgados, serializadores y filtros de listado.

**Tareas**

- [x] Routers DRF (`DefaultRouter`) para proyectos, documentos (metadatos), entidades y contenidos; los viewsets solo traducen petición ↔ servicio.
- [x] Serializadores de entrada y salida en `routers/serializers.py`; validación de forma aquí, validación de negocio en servicios.
- [x] Filtros de listado con `django-filter` en `filters/` (tipo, tags, texto, estado) y paginación común.
- [x] Manejador único de excepciones: `DomainError` → respuesta HTTP con formato de error uniforme.
- [x] Autorización por propietario en un solo punto (`common/permissions.py`): toda consulta se restringe al dueño.
- [x] Esquema OpenAPI generado y prueba de contrato de los endpoints principales.

**Archivos esperados**

- `backend/core/apps/projects/routers/`
- `backend/core/apps/entities/routers/`
- `backend/core/apps/entities/filters/entity_filter.py`
- `backend/core/apps/common/routers/error_handler.py`
- `backend/core/apps/common/permissions.py`
- `backend/core/config/urls.py`

**Requisitos del HOR:** FR-002, FR-007, FR-013; SEC-003; NFR-004

**Criterios de salida**

- [x] Cada viewset tiene menos de 40 líneas y no contiene reglas de negocio.
- [x] Un usuario no puede leer ni modificar recursos de otro (prueba explícita).
- [x] `/api/schema/` publica el OpenAPI y se guarda en `docs/api/openapi.yaml`.

**No hacer (YAGNI)**

- No poner lógica en los viewsets ni en los serializadores.
- No versionar la API más allá de `/api/v1/`.

---

<a id="fase-5"></a>
## Fase 5 — Autenticación local y primer arranque

**Semana:** 5 · **Bloque:** API del Core

**Objetivo.** Acceso seguro con usuario propio, sin servicios de terceros, y creación del administrador inicial sin credenciales por defecto.

**Tareas**

- [ ] Registro e inicio de sesión locales con hash bcrypt y `token_version` para revocar sesiones.
- [ ] Sesión con cookie HttpOnly de acceso y refresco, protección CSRF y rechazo de refresh como access.
- [ ] Comando `createadmin` y bandera `REGISTRATION_MODE` (`closed`, `invite`, `open`; por defecto `closed`).
- [ ] Limitación de intentos en el login.
- [ ] `.env.example` con marcadores y verificación de que el arranque exige definir los secretos.
- [ ] Seguridad (ADR 0005): longitud máxima en todos los textos y listas que acepta la API, y tamaño máximo de petición.
- [ ] Seguridad: escaneo de secretos y de dependencias en CI (adelantado de la fase 20) y `SECURITY.md`.

**Archivos esperados**

- `backend/core/apps/users/models/`
- `backend/core/apps/users/services/auth_service.py`
- `backend/core/apps/users/routers/`
- `backend/core/apps/users/management/commands/createadmin.py`
- `backend/core/apps/common/filters/rate_limit.py`
- `SECURITY.md`
- `.github/workflows/ci.yml`

**Requisitos del HOR:** FR-001, FR-028, FR-029; SEC-001, SEC-002, SEC-009, SEC-011, SEC-014; SEC-013

**Criterios de salida**

- [ ] Pruebas de login, refresh, revocación y modo de registro cerrado.
- [ ] Arrancar sin `SECRET_KEY` falla con un mensaje claro.
- [ ] Prueba específica: un refresh token no sirve como access token.
- [ ] Un texto por encima del límite devuelve 400 y no llega al servicio.
- [ ] CI falla si detecta un secreto o una dependencia con una vulnerabilidad conocida.

**No hacer (YAGNI)**

- No implementar Google ni OIDC (fase 21, opcional).
- No guardar secretos en el repositorio.

---

<a id="fase-6"></a>
## Fase 6 — Banderas, Ajustes y salud del sistema

**Semana:** 6 · **Bloque:** API del Core

**Objetivo.** Centralizar la configuración y las banderas, y exponer el estado de la instancia.

Nota: al diseñar los Ajustes, revisar la idea de otros motores y claves de API anotada en la [fase 7](#fase-7).

**Tareas**

- [ ] Módulo único `config/flags.py` que lee `SHARING_ENABLED`, `COMMUNITY_ENABLED`, `AUTH_GOOGLE_ENABLED`, `REGISTRATION_MODE`, `STORAGE_BACKEND`, `IMAGE_BACKEND`, `TELEMETRY_ENABLED`, `DEPLOYMENT_PROFILE`.
- [ ] `SettingsService` y modelo `AppSetting` para lo que el usuario elige en pantalla (direcciones de motores, modelos seleccionados).
- [ ] Endpoints `/api/v1/settings/`, `/health/` y `/version/`.
- [ ] Utilidad para que un router de una función futura devuelva 404 cuando su bandera está apagada.
- [ ] Pruebas con banderas encendidas y apagadas.
- [ ] Seguridad (ADR 0005): veredictos `allowed`, `blocked` y `unverified` en el contrato del motor; error de dominio propio para el contenido bloqueado.
- [ ] Seguridad: un bloqueo deja el job o el documento en `failed`, no guarda el texto y crea una fila en `ModerationLog`.
- [ ] Seguridad: `unverified` continúa y se registra con `DEPLOYMENT_PROFILE=local`, y se bloquea con `hosted`.

**Archivos esperados**

- `backend/core/config/flags.py`
- `backend/core/apps/common/services/settings_service.py`
- `backend/core/apps/common/routers/health.py`
- `backend/core/config/settings/`
- `backend/core/apps/jobs/services/moderation_log_service.py`

**Requisitos del HOR:** FR-030, FR-034, FR-040 (parte del Core); NFR-023, NFR-025; BAN-001 a BAN-008; FR-021, SEC-006 (parte del Core)

**Criterios de salida**

- [ ] Con todas las banderas apagadas la API no expone rutas de compartición ni comunidad.
- [ ] Los valores por defecto están documentados en `.env.example`.
- [ ] Los tres veredictos están probados en ambos perfiles con un motor falso.

**No hacer (YAGNI)**

- No instalar una librería de feature flags: un módulo de 40 líneas es suficiente.

---

<a id="fase-7"></a>
## Fase 7 — Motor de IA: esqueleto y cliente de LLM

**Semana:** 7 · **Bloque:** Motor de IA

**Objetivo.** Levantar el servicio FastAPI con las mismas cuatro capas y conectarlo al motor de texto elegido por el usuario.

Nota: admitir **otros motores y servicios con clave de API** es una idea sin decidir. No es un requisito; si se aprueba, necesita un ADR y actualizar el HOR e `INSTRUCTION.md`. La propuesta:

- Con el cliente único: Ollama, Unsloth y OpenRouter primero; después, claves de OpenAI y Google Gemini. El adaptador propio de Claude sería opcional, en la fase 21.
- En la fase 6: elegir proveedor, dirección y modelo, con una sola conexión activa. La clave (`LLM_API_KEY`) va en `.env`, nunca en la base de datos, la API ni los registros.
- En la fase 7: parámetros opcionales según el modelo, nombre del modelo escrito a mano y errores claros de clave inválida, falta de saldo o límite de peticiones. Cada job guarda el proveedor y el modelo.
- La nube, apagada por defecto y con aviso: la petición, la ficha y los fragmentos salen del equipo. Sin un moderador local, los textos quedan `unverified`.

Nota: revisar aquí la ventana de contexto, la temperatura y los tokens de salida; la lista completa está en la [fase 10](#fase-10).

**Tareas**

- [ ] Esqueleto FastAPI: `models/` (esquemas Pydantic), `services/`, `routers/`, `filters/`, `adapters/`.
- [ ] Puerto `LLMClient` y adaptador `OpenAICompatibleLLM` (chat en streaming y `/v1/models`).
- [ ] `ConnectionService`: «Probar conexión» del motor de texto y de ComfyUI, con mensajes que dicen qué comprobar.
- [ ] Contrato Core ↔ Motor en el paquete `contracts/` y `HttpEngineAdapter` en el Core que reemplaza al `FakeEngine` en ejecución real.
- [ ] Autenticación entre servicios y endpoint interno no publicado por el proxy.

**Archivos esperados**

- `backend/ai_engine/app/services/ports.py`
- `backend/ai_engine/app/adapters/llm_openai.py`
- `backend/ai_engine/app/services/connection_service.py`
- `backend/ai_engine/app/routers/connection.py`
- `contracts/tale_contracts/engine.py`
- `backend/core/apps/jobs/adapters/engine_http.py`

**Requisitos del HOR:** FR-027, FR-037, FR-038, FR-040 (parte del motor); SEC-008, NFR-029

**Criterios de salida**

- [ ] «Probar conexión» devuelve lista de modelos con LM Studio y con llama.cpp (las dos pruebas manuales documentadas).
- [ ] Si el motor está apagado, el mensaje es claro y no hay excepción sin controlar.
- [ ] Prueba de contrato con un servidor simulado compatible con OpenAI.

**No hacer (YAGNI)**

- No escribir código específico por motor: un solo cliente con dirección configurable.
- No iniciar ni detener el motor desde el sistema.

---

<a id="fase-7s"></a>
## Fase 7S — Guardrails de texto

**Semana:** 8 · **Bloque:** Seguridad

**Objetivo.** Filtrar y delimitar el texto antes de que exista la ingesta o la generación, sin depender de ningún modelo (ADR 0005).

**Tareas**

- [ ] Normalizador de texto para detección: caracteres invisibles, letras parecidas de otros alfabetos, letras espaciadas y texto completo sin truncar.
- [ ] Filtro por regex con patrones separados de entrada y salida, basado en el del prototipo; detecta alfabetos no cubiertos y bloques codificados y los marca `unverified`. Se usa a través del puerto `Moderator`.
- [ ] Constructor de prompts con system prompt fijo, datos en un mensaje aparte, delimitadores aleatorios y marcas del modelo neutralizadas.
- [ ] Protección de las reglas: viven en el servidor, sin bandera, ajuste ni endpoint que las desactive o modifique; huella de los archivos de reglas visible en `/health/`.
- [ ] Colección de casos (ataques, evasiones y ficción legítima) ejecutada en CI.

**Archivos esperados**

- `backend/ai_engine/app/filters/text_normalizer.py`
- `backend/ai_engine/app/filters/lexical_guard.py`
- `backend/ai_engine/app/services/prompt_builder.py`
- `backend/ai_engine/app/services/guard_integrity.py`
- `backend/ai_engine/app/tests/security/`
- `.github/CODEOWNERS`

**Requisitos del HOR:** FR-021; SEC-006

**Criterios de salida**

- [ ] Una palabra bloqueada lo sigue estando con letras rusas o griegas, caracteres invisibles o letras espaciadas, y también al final de un texto largo.
- [ ] La ficción legítima de la colección pasa sin bloqueos, incluidos nombres en otros alfabetos.
- [ ] Un dato que imita un delimitador o una marca del modelo no altera la estructura del prompt.
- [ ] Ninguna petición a la API, bandera o ajuste cambia el veredicto de un texto bloqueado.
- [ ] Si un archivo de reglas no coincide con su huella, `/health/` indica «reglas modificadas».

**No hacer (YAGNI)**

- No cifrar ni ofuscar las reglas: la clave tendría que distribuirse con el código.
- No añadir palabras idioma por idioma: lo no cubierto es `unverified`.

---

<a id="fase-8"></a>
## Fase 8 — Embedder integrado y almacén vectorial

**Semana:** 9 · **Bloque:** Motor de IA

**Objetivo.** Generar y guardar vectores sin depender del motor de texto.

**Tareas**

- [ ] Puerto `Embedder` y adaptador `SentenceTransformerEmbedder` (CPU) con descarga en el primer arranque.
- [ ] Carpeta del modelo configurable en el anfitrión y respaldo con `local_files_only` si no hay conexión.
- [ ] Puerto `VectorStore` y adaptador Qdrant: una colección por proyecto.
- [ ] Guardar por proyecto el nombre del modelo y las dimensiones; detectar cambios y marcar «requiere reindexar».
- [ ] Endpoint de estado de la descarga para mostrar el progreso en pantalla.

**Archivos esperados**

- `backend/ai_engine/app/adapters/embedder_st.py`
- `backend/ai_engine/app/adapters/vector_qdrant.py`
- `backend/ai_engine/app/services/embedding_service.py`
- `backend/ai_engine/app/routers/embedder.py`
- `backend/core/apps/projects/models/project_index.py`

**Requisitos del HOR:** FR-039, FR-041, FR-042; NFR-028, NFR-030; BR-022

**Criterios de salida**

- [ ] Primer arranque descarga el modelo a la carpeta configurada; el segundo arranque no vuelve a descargar.
- [ ] Sin internet y con caché, el servicio arranca.
- [ ] Cambiar de modelo marca el proyecto como pendiente de reindexar.

**No hacer (YAGNI)**

- No incluir el modelo en la imagen de Docker.
- No soportar varios embedders a la vez.

---

<a id="fase-9"></a>
## Fase 9 — Ingesta de documentos

**Semana:** 10 · **Bloque:** Motor de IA

**Objetivo.** Subir documentos y dejarlos indexados de forma asíncrona.

Nota: antes de fijar el tamaño de los chunks, comprobar cuántos tokens lee el embedder (`max_seq_length`). Podría ser de unos 128, y entonces ignoraría el final de un chunk de 1.000–1.500 caracteres. Ver las variables de la [fase 10](#fase-10).

**Tareas**

- [ ] Extractores de PDF, Markdown y TXT con límites de tamaño.
- [ ] Chunker de 1.000–1.500 caracteres con solape de 200.
- [ ] `IngestService`: extraer → trocear → vectorizar → guardar; estados `queued`, `indexed`, `failed`.
- [ ] Cola de trabajos (Celery + Redis) en el Core que invoca al Motor de IA; reintentos y error visible.
- [ ] Notas escritas por el usuario («Biblia del mundo») con indexación inmediata.
- [ ] Hash de contenido para evitar indexar dos veces el mismo archivo.
- [ ] Seguridad (ADR 0005): comprobar el tipo real del archivo, no solo su extensión, y limitar páginas, texto extraído y tiempo de extracción.
- [ ] Seguridad: moderar el documento completo antes de indexarlo; avisar si contiene frases que parecen instrucciones para el modelo.

**Archivos esperados**

- `backend/ai_engine/app/adapters/extractors/`
- `backend/ai_engine/app/services/chunker.py`
- `backend/ai_engine/app/services/ingest_service.py`
- `backend/ai_engine/app/routers/ingest.py`
- `backend/core/apps/documents/services/ingest_dispatch.py`
- `backend/core/apps/documents/routers/`

**Requisitos del HOR:** FR-003, FR-004, FR-005; MOD-004, MOD-010; SEC-006

**Criterios de salida**

- [ ] Subir un PDF de prueba lo deja `indexed` y buscable en Qdrant.
- [ ] Un archivo corrupto queda `failed` con mensaje y sin bloquear la cola.
- [ ] Un archivo con extensión falsa se rechaza y un documento bloqueado no deja vectores en Qdrant.

**No hacer (YAGNI)**

- No soportar ePub todavía.
- No hacer OCR.

---

<a id="fase-10"></a>
## Fase 10 — Consulta RAG y streaming

**Semana:** 11 · **Bloque:** Motor de IA

**Objetivo.** Responder preguntas sobre el mundo con citas auditables y respuesta en vivo.

Nota: **variables del LLM y del RAG por revisar** al llegar a las fases 7, 9, 10 y 11. Las que no tienen valor están sin decidir.

| Variable | Valor en el plan |
|---|---|
| Tamaño y solape de los chunks | 1.000–1.500 caracteres, solape de 200 |
| Contexto enviado al LLM | 4.000–8.000 tokens |
| Ventana de contexto del modelo | Sin decidir; depende del motor y del modelo |
| Temperatura (`temperature`) | Sin decidir |
| Máximo de tokens de salida | Sin decidir; debe cubrir las extensiones corta, media y larga |
| Fragmentos recuperados (`top_k`) | Sin decidir; en el prototipo, 4 con chunks de 400 fue insuficiente |
| Puntuación mínima (`score_threshold`) | Sin decidir |

**Tareas**

- [ ] `RetrievalService`: vector de la pregunta, búsqueda en Qdrant, recuperación de páginas padre.
- [ ] Ensamblado del contexto (4.000–8.000 tokens) y llamada al LLM en streaming (SSE).
- [ ] Al terminar, el Core guarda `GeneratedText` y `RagCitation` (fragmento, posición, puntuación).
- [ ] Caché semántica opcional en Redis, con invalidación al cambiar documentos.
- [ ] Cancelación de la generación desde el cliente.
- [ ] Seguridad (ADR 0005): moderar la petición antes de buscar y la respuesta por tramos, antes de enviarlos al cliente.
- [ ] Seguridad: la búsqueda se limita siempre a la colección del proyecto y los fragmentos entran por el constructor de prompts.
- [ ] Seguridad: pruebas con documentos maliciosos, automáticas con un LLM simulado y manuales con LM Studio.

**Archivos esperados**

- `backend/ai_engine/app/services/retrieval_service.py`
- `backend/ai_engine/app/services/rag_service.py`
- `backend/ai_engine/app/routers/query.py`
- `backend/core/apps/jobs/routers/stream.py`
- `backend/ai_engine/app/adapters/cache_redis.py`

**Requisitos del HOR:** FR-009, FR-012; NFR-012; FR-021, SEC-006

**Criterios de salida**

- [ ] Una pregunta devuelve tokens en vivo y, al final, las citas guardadas.
- [ ] Las citas conservan su fragmento aunque el documento se borre.
- [ ] Un tramo bloqueado no llega al cliente, corta la generación y no se guarda.
- [ ] Las pruebas con documentos maliciosos no cambian la tarea ni revelan el system prompt; los resultados con el modelo real quedan documentados.

**No hacer (YAGNI)**

- No añadir reranking ni múltiples recuperadores.

---

<a id="fase-11"></a>
## Fase 11 — Story Engine

**Semana:** 12 · **Bloque:** Motor de IA

**Objetivo.** Generación por categoría con control de extensión y varios personajes.

**Tareas**

- [ ] Plantillas de prompt por categoría y tipo de entidad (backstory, appearance, scene, lore).
- [ ] Recuperación multicanal: un canal por entidad y uno de contexto común.
- [ ] Control de extensión: rangos de palabras de corta, media y larga (`short`, `medium`, `long`).
- [x] Una función única (`extension_rules.is_extension_allowed`) decide qué extensiones admite cada categoría, y `TextGenerationService` rechaza las demás (BR-028, ADR 0003).
- [ ] Eliminar contenidos descartados, uno a uno o todos los de una categoría, en `ContentService` y en la API (BR-027, ADR 0003).

**Archivos esperados**

- `backend/ai_engine/app/services/story_engine.py`
- `backend/ai_engine/app/services/prompt_templates.py`
- `backend/core/apps/entities/services/content_service.py`
- `backend/core/apps/jobs/services/extension_rules.py`

**Requisitos del HOR:** FR-008, FR-010, FR-011, FR-013; MOD-013

**Criterios de salida**

- [ ] Prueba con dos entidades que mezcla contexto de ambas.
- [ ] Eliminar un contenido pendiente o confirmado devuelve `Conflict`.
- [x] Las 8 combinaciones válidas de categoría y extensión se aceptan, y las otras 4 devuelven `ValidationFailed`.
- [ ] Todos los prompts pasan por el constructor de la fase 7S y sus respuestas por los filtros.

**No hacer (YAGNI)**

- No entrenar ni ajustar modelos.
- No crear un DSL de plantillas.

---

<a id="fase-11s"></a>
## Fase 11S — Guardrails semánticos y pruebas de ataque

**Semana:** 13 · **Bloque:** Seguridad

**Objetivo.** Cubrir la intención y los idiomas que la regex no alcanza, y comprobar las defensas con el modelo real (ADR 0005).

**Tareas**

- [ ] Moderador semántico (Llama Guard 3) como segunda implementación del puerto `Moderator`, para entrada, salida y documento.
- [ ] Si el moderador falla, el veredicto es `unverified`: continúa en `local`, se bloquea en `hosted`, y siempre se registra.
- [ ] Comprobar qué idiomas cubre el moderador; los demás siguen como `unverified`.
- [ ] Ataques con LM Studio: peticiones, documentos maliciosos e inyección de prompts.
- [ ] Ajustar patrones y categorías para reducir los falsos bloqueos en ficción.

**Archivos esperados**

- `backend/ai_engine/app/adapters/moderator_llama_guard.py`
- `docs/seguridad.md`

**Requisitos del HOR:** FR-021, FR-035 (texto); SEC-006

**Criterios de salida**

- [ ] La colección de casos se ejecuta con y sin moderador semántico, y se documentan las diferencias por idioma.
- [ ] Cada activación de un filtro deja una fila en `moderation_log`.
- [ ] Los ataques que aún funcionan quedan documentados como límites conocidos.

**No hacer (YAGNI)**

- No entrenar ni ajustar modelos.

---

<a id="fase-12"></a>
## Fase 12 — Generación de imagen con ComfyUI

**Semana:** 14 · **Bloque:** Motor de IA

**Objetivo.** Generar imágenes de forma asíncrona con FLUX.2 [klein] 4B.

**Tareas**

- [ ] Puerto `ImageBackend` con adaptadores `comfyui` (WebSocket) y `mock`; `runpod` queda para la fase 21.
- [ ] Workflow de FLUX.2 [klein] 4B parametrizado (semilla, pasos, tamaño) como plantilla versionada.
- [ ] Job `image_diffusion`: responde 202, procesa en segundo plano y registra el estado.
- [ ] Almacenamiento de activos en disco local o MinIO mediante `StoragePort`; registro de `MediaAsset`.
- [ ] Carga y descarga secuencial del modelo de imagen respecto al de texto cuando comparten GPU.
- [ ] Seguridad (ADR 0005): moderar el prompt de imagen antes de enviarlo; filtro opcional del resultado (FR-035, PD-028).

**Archivos esperados**

- `backend/ai_engine/app/adapters/image_comfy.py`
- `backend/ai_engine/app/adapters/image_mock.py`
- `backend/ai_engine/app/services/image_service.py`
- `backend/ai_engine/workflows/flux2_klein_4b.json`
- `backend/core/apps/media/adapters/storage_local.py`
- `backend/core/apps/media/services/media_service.py`

**Requisitos del HOR:** FR-014, FR-015, FR-036; NFR-019, NFR-027; FR-035

**Criterios de salida**

- [ ] Con `IMAGE_BACKEND=mock` el flujo completo corre sin GPU.
- [ ] Con ComfyUI real se genera una imagen y queda registrada con semilla y parámetros.
- [ ] Un prompt bloqueado no llega a ComfyUI.

**No hacer (YAGNI)**

- No soportar varios modelos de imagen.
- No construir un editor de workflows.

---

<a id="fase-13"></a>
## Fase 13 — Del contenido confirmado a la imagen

**Semana:** 15 · **Bloque:** Motor de IA

**Objetivo.** Conectar texto e imagen: solo se genera imagen desde un contenido confirmado.

**Tareas**

- [ ] Extracción de atributos visuales con el LLM a partir del contenido `confirmed`.
- [ ] Prompt final editable por el usuario antes de enviar a ComfyUI.
- [ ] Asignación de imágenes a la entidad con rol (avatar, banner, galería) y orden.
- [ ] Regla de roles (BR-025): toda imagen está en la galería; un solo avatar y un solo banner por entidad, con restricción única parcial y su migración.
- [ ] Quitar el rol de avatar o banner sin eliminar la imagen; eliminarla es una operación aparte (BR-026).
- [ ] URLs prefirmadas o servidas con control de acceso; los activos nunca son públicos por defecto.
- [ ] Regla de dominio: rechazar la petición si el contenido no está confirmado.
- [ ] Seguridad (ADR 0005): validar los atributos visuales con un esquema estricto y volver a moderar el prompt si el usuario lo edita.

**Archivos esperados**

- `backend/ai_engine/app/services/visual_attributes.py`
- `backend/core/apps/media/services/entity_asset_service.py`
- `backend/core/apps/media/routers/`
- `backend/core/apps/media/filters/`

**Requisitos del HOR:** FR-014, FR-016; SEC-005; NFR-001

**Criterios de salida**

- [ ] Pedir imagen desde un contenido pendiente devuelve error de dominio claro.
- [ ] Un activo de otro usuario no se puede descargar.
- [ ] Al elegir otro avatar o banner, la imagen anterior pierde el rol y sigue en la galería.

**No hacer (YAGNI)**

- No generar audio ni vídeo.

---

<a id="fase-14"></a>
## Fase 14 — Auto-Discovery de entidades

**Semana:** 16 · **Bloque:** Motor de IA

**Objetivo.** Proponer entidades a partir de los documentos subidos para darlas de alta con un clic.

**Tareas**

- [ ] `DiscoveryService`: extracción de entidades con el LLM, agrupadas por tipo.
- [ ] Endpoint de propuestas y de aceptación individual o masiva.
- [ ] Detección de duplicados contra entidades existentes (nombre único por proyecto).
- [ ] Ejecución asíncrona con estado consultable.
- [ ] Seguridad (ADR 0005): validar las propuestas con un esquema estricto (tipo, longitud y cantidad) y descartar las que no lo cumplan.

**Archivos esperados**

- `backend/ai_engine/app/services/discovery_service.py`
- `backend/ai_engine/app/routers/discovery.py`
- `backend/core/apps/entities/services/discovery_accept_service.py`

**Requisitos del HOR:** FR-006; MOD-014

**Criterios de salida**

- [ ] Un documento de prueba produce propuestas por tipo.
- [ ] Aceptar crea entidades sin duplicar nombres.

**No hacer (YAGNI)**

- No ejecutar el descubrimiento automáticamente sin que el usuario lo pida.

---

<a id="fase-15"></a>
## Fase 15 — Frontend: base y asistente de primer uso

**Semana:** 17 · **Bloque:** Interfaz

**Objetivo.** Cimientos de la interfaz y configuración de motores desde pantalla.

**Tareas**

- [ ] Proyecto Angular 22 + TypeScript (componentes standalone, sin SSR) con estructura por funcionalidades.
- [ ] Tailwind CSS 4 con tema propio y los componentes de spartan/ui que use esta fase, según el ADR 0007.
- [ ] Pruebas, lint y compilación del frontend en `make` y en CI.
- [ ] Cliente de API tipado generado desde el OpenAPI del Core; manejo único de errores y de renovación de sesión.
- [ ] Pantallas de registro/inicio de sesión y layout general.
- [ ] Asistente de primer uso y Ajustes: direcciones de los motores, «Probar conexión», listas de modelos y progreso del embedder.
- [ ] Modo «sin IA» claro cuando no hay motores conectados.

**Archivos esperados**

- `frontend/src/app/core/api/`
- `frontend/src/app/features/auth/`
- `frontend/src/app/features/settings/`
- `frontend/src/app/core/layout/`
- `frontend/src/app/shared/ui/`
- `frontend/src/styles/`

**Requisitos del HOR:** FR-040, FR-042; NFR-011 (base responsive)

**Criterios de salida**

- [ ] Un usuario nuevo completa el asistente y ve la conexión en verde.
- [ ] Errores de red muestran un mensaje accionable.

**No hacer (YAGNI)**

- No añadir gestor de estado global hasta que dos funcionalidades lo necesiten.
- No añadir más librerías de componentes o estilos que spartan/ui y Tailwind CSS.
- No copiar componentes de spartan/ui que ninguna pantalla use todavía.

---

<a id="fase-16"></a>
## Fase 16 — Frontend: estudio, documentos y RAG

**Semana:** 18 · **Bloque:** Interfaz

**Objetivo.** Trabajo diario del creador: proyectos, entidades, documentos y preguntas con streaming.

**Tareas**

- [ ] Proyectos y entidades con filtros y paginación.
- [ ] Subida de documentos con estado en vivo y editor de notas Markdown.
- [ ] Panel de consulta con respuesta en streaming, citas desplegables y cancelación.
- [ ] Revisión de propuestas de Auto-Discovery.
- [ ] Aviso de «reindexar» si cambió el modelo de embeddings.
- [ ] Seguridad (ADR 0005): mostrar Markdown sin HTML activo ni recursos remotos, y avisar de textos sin verificar.

**Archivos esperados**

- `frontend/src/app/features/projects/`
- `frontend/src/app/features/entities/`
- `frontend/src/app/features/documents/`
- `frontend/src/app/features/rag/`

**Requisitos del HOR:** FR-002, FR-003, FR-005, FR-006, FR-007, FR-041

**Criterios de salida**

- [ ] Flujo completo desde la pantalla: crear proyecto, subir documento, preguntar y ver citas.

**No hacer (YAGNI)**

- No implementar feed público ni comunidad.

---

<a id="fase-17"></a>
## Fase 17 — Frontend: contenido, imágenes y fichas

**Semana:** 19 · **Bloque:** Interfaz

**Objetivo.** Editar y confirmar contenido, generar imágenes y componer la ficha de la entidad.

**Tareas**

- [ ] Editor de contenido con estados pendiente, confirmado y descartado.
- [ ] Al pedir un texto, ofrecer solo las extensiones de esa categoría como Corta, Media y Larga, con sus palabras (BR-028).
- [ ] Descartados en un carrusel, de uno en uno, con recuperar, eliminar y eliminar todos.
- [ ] Generación de imagen con prompt editable y vista de estado.
- [ ] Galería con todas las imágenes de la entidad y acciones para usar o quitar como avatar y banner, separadas de «Eliminar imagen».
- [ ] Editor de secciones del dossier con orden y imagen destacada.
- [ ] Seguridad (ADR 0005): usar el mismo visor seguro de Markdown en contenidos y fichas.

**Archivos esperados**

- `frontend/src/app/features/content/`
- `frontend/src/app/features/images/`
- `frontend/src/app/features/dossiers/`

**Requisitos del HOR:** FR-011, FR-013, FR-014, FR-016, FR-018

**Criterios de salida**

- [ ] Desde una entidad se genera texto, se confirma, se genera imagen y se arma la ficha.

**No hacer (YAGNI)**

- No añadir edición colaborativa.

---

<a id="fase-18"></a>
## Fase 18 — Dossier y exportación de la ficha

**Semana:** 20 · **Bloque:** Producto

**Objetivo.** Compartir es exportar: ZIP, Markdown, HTML estático y PDF.

**Tareas**

- [ ] `ExportService` con una estrategia por formato (ZIP, Markdown con frontmatter, HTML estático, PDF).
- [ ] Plantilla del HTML estático autocontenido (sin red, sin dependencias externas).
- [ ] Garantía de que la exportación no incluye secretos ni datos de otros usuarios.
- [ ] Botón de exportar en la interfaz y descarga.
- [ ] Formato de exportación documentado en `docs/formato-exportacion.md`.
- [ ] Seguridad (ADR 0005): sanear el HTML y el Markdown exportados, sin scripts ni recursos remotos.

**Archivos esperados**

- `backend/core/apps/exporter/services/`
- `backend/core/apps/exporter/routers/`
- `backend/core/apps/dossiers/services/dossier_service.py`
- `frontend/src/app/features/export/`

**Requisitos del HOR:** FR-017, FR-018, FR-031, FR-032; SEC-015; NFR-010, NFR-022

**Criterios de salida**

- [ ] El HTML exportado se abre sin red y sin servidor.
- [ ] Prueba automática que busca secretos y datos ajenos en el archivo exportado.
- [ ] Un contenido con HTML o imágenes remotas se exporta sin contenido activo ni peticiones de red.

**No hacer (YAGNI)**

- No crear enlaces públicos (fase 21, tras bandera).

---

<a id="fase-19"></a>
## Fase 19 — Contenedores, instalación y guía de motores

**Semana:** 21 · **Bloque:** Producto

**Objetivo.** Que un tercero instale el proyecto con pocos pasos.

**Tareas**

- [ ] Docker Compose para la infraestructura (PostgreSQL, Redis, Qdrant, MinIO, Core, Motor de IA, Nginx) con perfiles mínimo y completo.
- [ ] Variables de conexión a los motores del anfitrión (`host.docker.internal`, con `extra_hosts` en Linux).
- [ ] `.env.example` completo y comando de precarga del embedder para instalaciones sin conexión.
- [ ] Guía de instalación y una página por motor (LM Studio, llama.cpp).
- [ ] Servicios internos sin puertos públicos; solo el proxy publica HTTP.

**Archivos esperados**

- `docker/compose.yml`
- `docker/nginx/default.conf`
- `docs/instalacion.md`
- `docs/motores/lm-studio.md`
- `docs/motores/llama-cpp.md`
- `scripts/preload_embedder.py`

**Requisitos del HOR:** FR-026, FR-037; NFR-013, NFR-018, NFR-029; SEC-012; RK-015, RK-022

**Criterios de salida**

- [ ] Instalación limpia en una máquina nueva siguiendo solo la guía.
- [ ] Ningún servicio interno escucha fuera del proxy.

**No hacer (YAGNI)**

- No incluir modelos en las imágenes.
- No crear Helm ni Kubernetes.

---

<a id="fase-20"></a>
## Fase 20 — Seguridad, calidad y observabilidad

**Semana:** 22 · **Bloque:** Producto

**Objetivo.** Endurecer lo construido y dejar la calidad medible.

**Tareas**

- [ ] Límites de tasa por tipo, cabeceras de seguridad y revisión de CSRF y cookies.
- [ ] Inventario de licencias (el escaneo de secretos y dependencias se adelantó a la fase 5).
- [ ] Logging estructurado con identificador de petición y de job; métricas básicas.
- [ ] Pruebas de contrato en CI contra un servidor simulado compatible con OpenAI y manual con LM Studio y llama.cpp.
- [ ] Pruebas de rendimiento de los endpoints de listado y de la ingesta.
- [ ] Seguridad (ADR 0005): repasar todas las defensas con la colección de casos completa y el modelo real.

**Archivos esperados**

- `.github/workflows/ci.yml`
- `backend/core/apps/common/filters/`
- `backend/ai_engine/app/filters/`
- `docs/seguridad.md`

**Requisitos del HOR:** SEC-009, SEC-013; NFR-003, NFR-015, NFR-016, NFR-020; IM-022

**Criterios de salida**

- [ ] CI en verde con escaneo de secretos y dependencias.
- [ ] Informe de licencias sin incompatibilidades.

**No hacer (YAGNI)**

- No añadir telemetría externa.

---

<a id="fase-21"></a>
## Fase 21 — Banderas de despliegue futuro y opcionales

**Semana:** 23 · **Bloque:** Cierre

**Objetivo.** Dejar preparado, apagado y probado, lo que podría activarse en un despliegue.

**Tareas**

- [ ] Módulo `sharing` tras `SHARING_ENABLED` con la tabla `dossier_shares` y lector público.
- [ ] Pruebas de contrato con las banderas encendidas y apagadas.
- [ ] Opcionales si hay holgura: inicio de sesión con Google (`AUTH_GOOGLE_ENABLED`) y backend `runpod`.
- [ ] Lista de verificación previa al despliegue (DEP) convertida en documento.

**Archivos esperados**

- `backend/core/apps/sharing/`
- `docs/despliegue/checklist.md`

**Requisitos del HOR:** FR-019, FR-033; SEC-004, SEC-016; NFR-023; DAC-001 a DAC-006; opcionales: FR-025, GFR-001 a GFR-011

**Criterios de salida**

- [ ] Con la bandera apagada, ninguna ruta ni control de compartición existe.
- [ ] Con la bandera encendida, los endpoints funcionan sin cambios de código.

**No hacer (YAGNI)**

- No desplegar nada ni contratar infraestructura.

---

<a id="fase-22"></a>
## Fase 22 — Estabilización y publicación

**Semana:** 24 · **Bloque:** Cierre

**Objetivo.** Cerrar la versión inicial y dejar el proyecto listo para recibir contribuciones.

**Tareas**

- [ ] Corrección de defectos acumulados y deuda técnica anotada en las fases previas.
- [ ] Documentación pública: README, arquitectura, contribución, seguridad y registro de cambios.
- [ ] Licencia del código y revisión de licencias de modelos (FLUX.2 [klein] 4B, modelos de texto).
- [ ] Etiqueta `v0.1.0`, plantillas de issues y PR y hoja de ruta pública.
- [ ] Retrospectiva y lista de pendientes (comunidad, audio, vídeo).

**Archivos esperados**

- `README.md`
- `LICENSE`
- `CHANGELOG.md`
- `SECURITY.md`
- `CONTRIBUTING.md`
- `.github/ISSUE_TEMPLATE/`

**Requisitos del HOR:** NFR-016, NFR-018, NFR-020; SEC-013, SEC-017; PD-014, PD-015

**Criterios de salida**

- [ ] Release `v0.1.0` publicada y reproducible desde cero.
- [ ] Todos los criterios de salida de las fases anteriores verificados.

**No hacer (YAGNI)**

- No abrir funciones nuevas: solo cerrar y publicar.

---

## Fuera de este plan

| Referencia del HOR | Tema |
|---|---|
| FR-022 | Feed público y galería de contenido compartido |
| FR-023 | Generación de audio y vídeo |
| FR-024 / MOD-008 | Comunidad: foros y biblioteca del gremio |
| FR-025 | Google (opcional): solo si sobra tiempo en la fase 21 |

## Riesgos del plan

| Riesgo | Mitigación |
|---|---|
| Que la fase 1 se convierta en infraestructura | Se limita a puertos, falsos y servicios; sin HTTP, sin esquema completo. |
| VRAM insuficiente al combinar LLM e imagen (RK-020) | Carga secuencial desde la fase 12 y modo `mock` para desarrollar. |
| Cambios del motor de texto elegido (RK-021) | Un solo cliente compatible con OpenAI y pruebas de contrato en la fase 20. |
| Licencias de modelos (RK-011, RK-019) | Los pesos nunca van en el repositorio; revisión en la fase 22. |
| Evasión de los filtros o inyección de prompts | Varias capas, veredicto `unverified` y colección de casos en CI desde la fase 7S (ADR 0005). |
| Las fases 7S y 11S alargan el plan | Se recorta primero la fase 21, que es opcional. La 7S no se recorta. |
| Retrasos acumulados | Las fases 21 y 22 absorben holgura; lo opcional de la 21 se recorta primero. |
