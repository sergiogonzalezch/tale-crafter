# INSTRUCTION.md — Inicializar y construir tale-crafter

> Documento para el **agente de código** y para el desarrollador. Se basa en el HOR de tale-crafter, versión 2 (revisada el 17/12/2026). Léelo completo antes de crear cualquier archivo y consúltalo antes de cada fase de `CRONOGRAMA.md`.

---

## 0. Cómo trabajar con este documento

1. Sigue el orden de `CRONOGRAMA.md`: una fase por semana. La **fase 1** es el *tronco de la lógica del servicio* (modelos + servicios + puertos con falsos, sin HTTP ni interfaz).
2. Si una regla de este documento choca con una petición, **gana este documento**; anota la excepción en `docs/adr/NNNN-titulo.md`.
3. Si algo no está en la fase actual, **no lo construyas** (YAGNI).
4. Antes de dar una tarea por terminada: `make test` y `make lint` en verde.

---

## 1. Decisiones ya cerradas (no se reabren)

| Tema | Decisión |
|---|---|
| Alcance | Proyecto open source, **local-first**. Compartir = **exportar la ficha**. El despliegue queda tras banderas (`SHARING_ENABLED`, etc.), apagadas. |
| Core | **Django 5 + Django REST Framework** (DR-001). |
| Motor de IA | **FastAPI**, servicio aparte. Habla con el Core por HTTP. |
| Datos | PostgreSQL 16 (SQLite para desarrollo y pruebas), Qdrant, Redis, MinIO o disco local. |
| Texto (LLM) | El usuario abre **su** motor (LM Studio o llama.cpp). El sistema solo usa una **API compatible con OpenAI** y una dirección configurable. Nunca arranca el motor. |
| Embeddings | **Embedder integrado** en el Motor de IA: `paraphrase-multilingual-MiniLM-L12-v2` (384 dim., CPU, `sentence-transformers`). Se descarga en el primer arranque a una carpeta del anfitrión; **no** va en la imagen de Docker. |
| Imagen | **FLUX.2 [klein] 4B** en ComfyUI (externo, por dirección). Backends: `comfyui`, `mock` (y `runpod` opcional). |
| Frontend | **Angular 22** + TypeScript (SPA), con **spartan/ui** para los componentes y **Tailwind CSS 4** para los estilos (ADR 0007). |
| Modelos pesados | Nunca en el repositorio ni en volúmenes de Docker. |

---

## 2. Principios y cómo se aplican aquí

Cada principio tiene una **regla comprobable**. Si no se puede comprobar, no es una regla.

### 2.1 KISS — mantenlo simple
- Una función o clase hace una cosa y cabe en una pantalla (≈ 40 líneas por método).
- Sin metaprogramación, sin decoradores mágicos propios, sin frameworks de inyección de dependencias (en el frontend se usa la propia de Angular).
- **Regla:** si una solución necesita un diagrama para entenderse, hay una más simple.

### 2.2 YAGNI — no lo construyas hasta necesitarlo
- No hay capa de repositorios: los servicios usan el ORM de Django directamente.
- No hay `BaseService`, `BaseRepository` ni jerarquías genéricas «por si acaso».
- No se crean campos, tablas, endpoints ni banderas que el cronograma no pida en la fase actual.
- **Regla:** cada archivo nuevo debe estar justificado por una tarea de `CRONOGRAMA.md`.

### 2.3 DRY — una sola fuente de verdad
- **Regla de tres:** se duplica una vez, se tolera dos veces; a la tercera se extrae a `common/`.
- Las reglas de negocio viven **solo en servicios**. Los routers y los serializadores no las repiten.
- Los contratos entre Core y Motor de IA viven **una sola vez** en `contracts/`.
- Banderas y configuración: solo en `config/flags.py` y `config/settings/`.
- DRY no significa abstraer a la fuerza: dos trozos parecidos con razones distintas para cambiar **no** se unifican.

### 2.4 SOLID

| Principio | Cómo se cumple | Qué se comprueba |
|---|---|---|
| **S** — responsabilidad única | Un servicio por caso de uso o agregado (`ProjectService`, `ContentService`). Un router solo traduce HTTP. | Si un archivo mezcla HTTP, reglas y acceso externo, se divide. |
| **O** — abierto/cerrado | Se añade una modalidad (p. ej. otro backend de imagen) con un **nuevo adaptador**, sin tocar los servicios. | Añadir `runpod` no modifica `ImageService`. |
| **L** — sustitución de Liskov | Todo adaptador cumple el contrato de su puerto, incluidos errores. Los falsos de las pruebas también. | La misma batería de pruebas de contrato pasa con el real y con el falso. |
| **I** — segregación de interfaces | Puertos pequeños y específicos: `Embedder`, `VectorStore`, `LLMClient`, `ImageBackend`, `StoragePort`. | Ningún adaptador implementa métodos que no usa. |
| **D** — inversión de dependencias | Los servicios dependen de **puertos** (`typing.Protocol`), nunca de adaptadores concretos. El ensamblado se hace en un único lugar (`container.py`). | `import-linter` prohíbe que `services` importe `adapters`. |

---

## 3. Arquitectura en capas

### 3.1 Las cuatro capas

| Capa | Carpeta | Responsabilidad | Puede importar |
|---|---|---|---|
| **Modelos** | `models/` | Datos y restricciones: modelos Django (Core) o esquemas Pydantic (Motor). Sin lógica de negocio compleja. | solo `common` |
| **Servicios** | `services/` | **Toda** la lógica de negocio. Orquesta modelos y puertos. | `models`, `common`, puertos |
| **Routers** | `routers/` | HTTP: rutas, serializadores/validación de forma, llamada al servicio, respuesta. | `services`, `models`, `filters`, `common` |
| **Filtros** | `filters/` | Reducir o validar datos: filtros de listado (`django-filter`) en el Core; filtros de contenido (moderación, tamaño, tasa) en el Motor. | `models`, `common` |

Aparte, fuera de las cuatro capas y sin lógica de negocio:

- **Puertos** (`services/ports.py`): `Protocol` que describen lo que el servicio necesita del exterior.
- **Adaptadores** (`adapters/`): implementan los puertos hablando con LM Studio, Qdrant, ComfyUI, disco, etc.
- **Contenedor** (`config/container.py`): el único sitio que conoce los adaptadores concretos y construye los servicios.

### 3.2 Regla de dependencias

```
routers ──► services ──► models
   │            │
   ▼            ▼
filters      ports  ◄── adapters  (los adaptadores dependen del puerto, nunca al revés)
```

- `models` no importa nada de su app salvo `common`.
- `services` **no** importa `routers`, `filters` ni `adapters`.
- `routers` no contiene reglas de negocio: llama a **un** método de servicio.
- Una app no importa los modelos internos de otra: usa **su servicio público**.
- La dirección Core → Motor de IA es solo por HTTP (`EnginePort`), nunca por importación.

Estas reglas se **verifican automáticamente** con `import-linter` (ver §5.6).

---

## 4. Estructura de carpetas

```
tale-crafter/
├── INSTRUCTION.md              # este documento
├── CRONOGRAMA.md               # fases (para el agente); versión HTML en docs/plan/
├── README.md  LICENSE  NOTICE  USO_RESPONSABLE.md
├── CHANGELOG.md  SECURITY.md  CONTRIBUTING.md
├── Makefile
├── .env.example  .gitignore  .editorconfig  .pre-commit-config.yaml
├── .github/workflows/ci.yml
├── docker/
│   ├── compose.yml             # infraestructura: postgres, redis, qdrant, minio, core, ai_engine, nginx
│   ├── compose.dev.yml         # solo servicios de apoyo para desarrollo
│   └── nginx/default.conf
├── docs/
│   ├── hof/                    # HOR (HOR_tale-crafter_v2.html)
│   ├── adr/                    # decisiones: 0001-capas.md, 0002-esquema-3fn.md, ...
│   ├── diagramas/              # DIAGRAMAS.md y DIAGRAMAS.html
│   ├── plan/                   # CRONOGRAMA.html
│   ├── instalacion.md  motores/  api/openapi.yaml
├── contracts/                  # paquete Python compartido (DRY): DTOs Core ↔ Motor
│   ├── pyproject.toml
│   └── tale_contracts/{engine.py, jobs.py, errors.py}
├── backend/
│   ├── core/                   # Django 5 + DRF
│   │   ├── manage.py  pyproject.toml
│   │   ├── config/
│   │   │   ├── settings/{base.py, local.py, test.py, prod.py}
│   │   │   ├── flags.py        # única lectura de banderas
│   │   │   ├── container.py    # único ensamblado de servicios + adaptadores
│   │   │   └── urls.py  asgi.py  wsgi.py
│   │   └── apps/
│   │       ├── common/         # errores, mixins, paginación, permisos, manejador de excepciones
│   │       ├── users/  projects/  documents/  entities/
│   │       ├── jobs/  media/  dossiers/  exporter/
│   │       └── sharing/        # tras bandera (fase 21)
│   │           # cada app:
│   │           #   models/  services/  routers/  filters/  adapters/(si aplica)  tests/
│   └── ai_engine/              # FastAPI
│       ├── pyproject.toml
│       ├── workflows/          # plantillas de ComfyUI (flux2_klein_4b.json)
│       └── app/
│           ├── main.py
│           ├── core/{config.py, flags.py, errors.py, container.py}
│           ├── models/         # esquemas Pydantic de entrada/salida
│           ├── services/       # ports.py, rag_service.py, ingest_service.py, ...
│           ├── routers/        # health, connection, ingest, query, image, discovery
│           ├── filters/        # moderation.py, rate_limit.py, size_limit.py
│           ├── adapters/       # llm_openai.py, embedder_st.py, vector_qdrant.py, image_comfy.py, image_mock.py
│           └── tests/
├── frontend/
│   ├── angular.json  package.json
│   └── src/
│       ├── styles/             # Tailwind y variables del tema
│       └── app/{core/{api,layout}, features/<feature>/{data-access,components,pages}, shared/{ui,util}}
│                               # shared/ui: componentes helm de spartan/ui, copiados
└── scripts/                    # preload_embedder.py y utilidades de desarrollo
```

### 4.1 Plantilla de una app del Core (`apps/<nombre>/`)

```
apps/entities/
├── __init__.py
├── apps.py
├── models/
│   ├── __init__.py             # reexporta los modelos
│   └── entity.py
├── services/
│   ├── __init__.py             # API pública de la app: solo lo que otras apps pueden usar
│   ├── entity_service.py
│   └── ports.py                # solo si esta app necesita algo externo
├── routers/
│   ├── __init__.py             # `urlpatterns`
│   ├── serializers.py
│   └── viewsets.py
├── filters/
│   └── entity_filter.py
├── adapters/                   # solo si hay puertos con implementación real aquí
├── migrations/
└── tests/
    ├── conftest.py
    ├── fakes.py                # adaptadores falsos de los puertos de esta app
    ├── test_entity_service.py  # lógica (la mayoría de las pruebas)
    └── test_entity_api.py      # contrato HTTP (pocas)
```

**Regla de crecimiento:** una carpeta con un solo archivo no necesita subcarpetas todavía; pero el nombre de la capa (`models/`, `services/`, `routers/`, `filters/`) existe desde el primer día para que nadie tenga que mover archivos después.

---

## 5. La plantilla: piezas base

### 5.1 Errores de dominio (`apps/common/errors.py`)

```python
class DomainError(Exception):
    """Error de negocio. Los routers lo traducen a HTTP en un solo lugar."""
    code = "domain_error"

    def __init__(self, message: str = "", **context):
        super().__init__(message or self.code)
        self.context = context


class NotFound(DomainError):          code = "not_found"
class Conflict(DomainError):          code = "conflict"
class ValidationFailed(DomainError):  code = "validation_failed"
class PermissionDenied(DomainError):  code = "permission_denied"
class ExternalServiceError(DomainError): code = "external_service_error"
```

Los servicios **lanzan** `DomainError`; nunca devuelven códigos HTTP ni importan DRF.

### 5.2 Mixins de modelo (`apps/common/models/mixins.py`)

```python
import uuid
from django.db import models


class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
```

El borrado lógico (`is_deleted`, `deleted_at`) se añade en la fase 2 como mixin con su *manager*; no antes.

### 5.3 Modelo (capa `models/`)

```python
# apps/entities/models/entity.py
from django.db import models
from apps.common.models.mixins import UUIDModel, TimestampedModel


class Entity(UUIDModel, TimestampedModel):
    class Type(models.TextChoices):
        CHARACTER = "character"
        CREATURE = "creature"
        LOCATION = "location"
        FACTION = "faction"
        ITEM = "item"
        EVENT = "event"

    project = models.ForeignKey("projects.Project", on_delete=models.CASCADE, related_name="entities")
    entity_type = models.CharField(max_length=30, choices=Type.choices)
    name = models.CharField(max_length=200)
    role_or_title = models.CharField(max_length=150, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    summary = models.TextField(blank=True, default="")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["project", "name"], name="uq_entity_project_name")]
```

Los modelos solo describen datos y restricciones. Las reglas («qué categorías admite este tipo») van en servicios.

### 5.4 Puerto + servicio (capa `services/`)

```python
# apps/documents/services/ports.py
from typing import Protocol
from uuid import UUID


class EnginePort(Protocol):
    def index_document(self, *, project_id: UUID, document_id: UUID, storage_path: str) -> None: ...
```

```python
# apps/documents/services/document_service.py
from uuid import UUID
from apps.common.errors import NotFound, ValidationFailed
from apps.documents.models import Document
from apps.projects.services import ProjectService
from .ports import EnginePort

ALLOWED_TYPES = {"pdf", "md", "txt"}


class DocumentService:
    def __init__(self, *, engine: EnginePort, projects: ProjectService):
        self._engine = engine
        self._projects = projects

    def register(self, *, owner_id: UUID, project_id: UUID, filename: str, file_type: str, storage_path: str) -> Document:
        project = self._projects.get_owned(owner_id=owner_id, project_id=project_id)
        if file_type not in ALLOWED_TYPES:
            raise ValidationFailed("Tipo de archivo no soportado", file_type=file_type)
        doc = Document.objects.create(
            project=project, filename=filename, file_type=file_type,
            storage_path=storage_path, status=Document.Status.QUEUED,
        )
        self._engine.index_document(project_id=project.id, document_id=doc.id, storage_path=storage_path)
        return doc
```

Pautas del servicio:
- Dependencias **inyectadas por el constructor** (`engine`, `projects`), todas por palabra clave.
- Sin `request`, sin DRF, sin `HttpResponse`.
- Devuelve modelos o *dataclasses* simples; lanza `DomainError`.
- Las operaciones que modifican varias tablas van en `transaction.atomic()`.

### 5.5 Router + filtro (capas `routers/` y `filters/`)

```python
# apps/entities/filters/entity_filter.py
import django_filters as df
from apps.entities.models import Entity


class EntityFilter(df.FilterSet):
    q = df.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Entity
        fields = ["entity_type"]
```

```python
# apps/entities/routers/viewsets.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from apps.entities.filters.entity_filter import EntityFilter
from apps.entities.models import Entity
from config.container import entity_service
from .serializers import EntitySerializer, EntityCreateSerializer


class EntityViewSet(viewsets.GenericViewSet):
    serializer_class = EntitySerializer
    filterset_class = EntityFilter

    def get_queryset(self):
        # Solo recursos del propietario autenticado (SEC-003)
        return Entity.objects.filter(project__owner=self.request.user)

    def list(self, request, *args, **kwargs):
        page = self.paginate_queryset(self.filter_queryset(self.get_queryset()))
        return self.get_paginated_response(self.get_serializer(page, many=True).data)

    def create(self, request, *args, **kwargs):
        data = EntityCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        entity = entity_service().create(owner_id=request.user.id, **data.validated_data)
        return Response(self.get_serializer(entity).data, status=status.HTTP_201_CREATED)
```

El router **no** decide nada de negocio. Los errores `DomainError` se convierten en HTTP en un único manejador (`apps/common/routers/error_handler.py`) configurado en `REST_FRAMEWORK["EXCEPTION_HANDLER"]`.

### 5.6 Verificación automática de capas (`import-linter`)

En `backend/core/pyproject.toml`:

```toml
[tool.importlinter]
root_packages = ["apps", "config"]

[[tool.importlinter.contracts]]
name = "Capas dentro de cada app"
type = "layers"
layers = ["routers", "services", "models"]  # relativos a cada contenedor
containers = ["apps.users", "apps.projects", "apps.documents", "apps.entities", "apps.jobs", "apps.media", "apps.dossiers", "apps.exporter"]

[[tool.importlinter.contracts]]
name = "Los servicios no conocen los adaptadores"
type = "forbidden"
source_modules = ["apps.*.services"]
forbidden_modules = ["apps.*.adapters"]

[[tool.importlinter.contracts]]
name = "Los filtros no conocen los servicios"
type = "forbidden"
source_modules = ["apps.*.filters"]
forbidden_modules = ["apps.*.services"]
```

`make lint` ejecuta `lint-imports`. Si falla, **se arregla el código**, no el contrato.

### 5.7 Ensamblado único (`config/container.py`)

```python
from functools import lru_cache
from django.conf import settings

from apps.projects.services import ProjectService
from apps.documents.services.document_service import DocumentService
from apps.documents.adapters.engine_http import HttpEngineAdapter


@lru_cache
def project_service() -> ProjectService:
    return ProjectService()


@lru_cache
def document_service() -> DocumentService:
    return DocumentService(engine=HttpEngineAdapter(base_url=settings.ENGINE_URL), projects=project_service())
```

Sin librerías de inyección. En las pruebas se construye el servicio a mano con falsos; `container.py` solo se usa en producción.

### 5.8 Banderas y configuración (`config/flags.py`)

```python
import os


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes"}


SHARING_ENABLED = _bool("SHARING_ENABLED")
COMMUNITY_ENABLED = _bool("COMMUNITY_ENABLED")
AUTH_GOOGLE_ENABLED = _bool("AUTH_GOOGLE_ENABLED")
TELEMETRY_ENABLED = _bool("TELEMETRY_ENABLED")
REGISTRATION_MODE = os.getenv("REGISTRATION_MODE", "closed")   # closed | invite | open
STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local")        # local | minio | s3
IMAGE_BACKEND = os.getenv("IMAGE_BACKEND", "comfyui")          # comfyui | runpod | mock
DEPLOYMENT_PROFILE = os.getenv("DEPLOYMENT_PROFILE", "local")  # local | hosted
```

Nadie más lee `os.environ` para banderas. Todas nacen **apagadas** o con el valor más seguro.

### 5.9 Pruebas

- **Pirámide:** muchas pruebas de servicios (rápidas, con falsos), pocas de API (contrato), algunas de adaptadores con servicios simulados.
- Los falsos viven junto a cada app (`tests/fakes.py`) e implementan el puerto completo.
- **Prueba de contrato compartida:** una batería que se ejecuta contra el adaptador real (cuando se puede) y contra el falso; ambos deben pasar (Liskov).
- Nombre: `test_<comportamiento>_<condición>` (p. ej. `test_confirm_discards_other_pending`).
- La prueba del tronco (`test_trunk_flow.py`) recorre el flujo completo y se mantiene en verde en todas las fases.

---

## 6. Convenciones

| Tema | Convención |
|---|---|
| Idioma | Código, comentarios y nombres en **inglés**; documentación y mensajes al usuario en **español**. |
| Identificadores | `UUID` como clave primaria. Fechas con zona horaria (UTC). |
| Nombres | Archivos y funciones `snake_case`; clases `PascalCase`; un servicio = `<Agregado>Service`. |
| Servicios | Métodos con verbos de negocio (`register`, `confirm`, `generate`), argumentos por palabra clave. |
| Errores | Solo `DomainError` y subclases desde servicios. Nunca `except Exception` sin relanzar o registrar. |
| Transacciones | En el servicio, con `transaction.atomic()`; nunca en el router. |
| Configuración | Variables de entorno → `config/settings/` y `config/flags.py`. Sin valores fijos en el código. |
| Secretos | Nunca en el repositorio. `.env.example` solo con marcadores. |
| Commits | Convencionales: `feat(entities): ...`, `fix(jobs): ...`, `test:`, `docs:`, `chore:`. |
| Migraciones | Una por cambio lógico, reversibles. Probadas con `migrate` y `migrate <app> zero`. |
| Dependencias | Cada librería nueva se justifica en el PR (¿qué problema resuelve que no resuelva la biblioteca estándar?). |

---

## 7. Cómo añadir una funcionalidad (receta)

1. Identifica la **fase** y el **requisito** del HOR que lo pide. Si no existe, no se hace.
2. **Modelo:** añade o ajusta el modelo y su migración. Solo los campos necesarios.
3. **Servicio:** escribe primero la prueba del servicio (con falsos) y luego el método. Reglas de negocio aquí.
4. **Puerto/adaptador:** solo si hace falta hablar con algo externo; el puerto va en `services/ports.py`, el adaptador en `adapters/`.
5. **Filtro:** si hay listados, un `FilterSet` o filtro de contenido.
6. **Router:** serializadores + viewset delgado + registro en `urls`.
7. **Contenedor:** registra el servicio en `config/container.py`.
8. **Prueba de API:** una prueba de contrato para el endpoint.
9. **Documentación:** actualiza el OpenAPI y, si hubo una decisión no obvia, un ADR.
10. `make test` y `make lint`.

### Definición de «hecho»

- [ ] Pruebas nuevas y existentes en verde.
- [ ] `make lint` (ruff + import-linter) en verde.
- [ ] Ninguna regla de negocio fuera de `services/`.
- [ ] Ninguna importación prohibida entre capas.
- [ ] Sin código sin uso, sin campos «por si acaso».
- [ ] Criterios de salida de la fase cumplidos.

---

## 8. Inicializar el proyecto (fase 1, día 1)

> Requisitos: Python 3.12, Node 24 LTS (solo desde la fase 15), Docker, Git, `make`.

### 8.1 Repositorio y entorno

```bash
mkdir tale-crafter && cd tale-crafter
git init -b main
mkdir -p docker docs/{hof,adr,diagramas,plan,api,motores} contracts/tale_contracts scripts backend frontend
cp /ruta/INSTRUCTION.md /ruta/CRONOGRAMA.md .
cp /ruta/HOR_tale-crafter_v2.html docs/hof/

python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
```

### 8.2 Core (Django)

```bash
pip install "django>=5.2,<5.3" djangorestframework django-filter drf-spectacular pytest pytest-django \
            ruff import-linter psycopg[binary] bcrypt
mkdir -p backend/core && cd backend/core
django-admin startproject config .
mkdir -p config/settings apps
mv config/settings.py config/settings/base.py
touch config/settings/__init__.py config/flags.py config/container.py
```

Crea las apps con la plantilla de §4.1 (sin generar `views.py` ni `admin.py`):

```bash
for app in common users projects documents entities jobs media dossiers exporter; do
  mkdir -p apps/$app/{models,services,routers,filters,tests}
  touch apps/$app/__init__.py apps/$app/{models,services,routers,filters,tests}/__init__.py
done
```

Cada app necesita su `apps.py` (`name = "apps.<app>"`); regístralas en `INSTALLED_APPS`.

### 8.3 `pyproject.toml` del Core (herramientas)

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM", "C90"]

[tool.ruff.lint.mccabe]
max-complexity = 8            # KISS: funciones simples

[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings.test"
python_files = ["test_*.py"]
addopts = "-q"
```

(Añade a continuación el bloque `[tool.importlinter]` de §5.6.)

### 8.4 Ajustes de prueba (`config/settings/test.py`)

```python
from .base import *  # noqa

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # solo pruebas
SECRET_KEY = "test-only-not-a-secret"
```

### 8.5 Makefile

Versión inicial; el `Makefile` del repositorio añade `test-pg`, `schema` y `docs`.

```make
.PHONY: test lint fmt run dev-up dev-down
test:
	cd backend/core && pytest
lint:
	cd backend/core && ruff check . && lint-imports
fmt:
	cd backend/core && ruff format .
run:
	cd backend/core && python manage.py runserver
dev-up:
	docker compose -f docker/compose.dev.yml up -d
dev-down:
	docker compose -f docker/compose.dev.yml down
```

### 8.6 Calidad automática

`.pre-commit-config.yaml`: `ruff`, `ruff-format`, comprobación de archivos grandes y un escáner de secretos (p. ej. `gitleaks`).
`.github/workflows/ci.yml`: instala dependencias, ejecuta `make lint`, `make test` y `make test-pg` (PostgreSQL).
`.gitignore`: `.env`, `.venv/`, `__pycache__/`, `node_modules/`, `/media/` (con barra inicial, para no excluir la app `apps/media`), `*.gguf`, `*.safetensors`.
`.env.example`: solo marcadores (`SECRET_KEY=change-me`) y las banderas de §5.8 con sus valores por defecto.

### 8.7 Motor de IA y frontend

No se crean en la fase 1. El Motor de IA se inicializa en la fase 7 con la **misma plantilla de capas**. El frontend se inicializa en la fase 15 con Angular CLI y la estructura de §4: `data-access` habla con la API, `components` solo presenta y `pages` une ambos. Las reglas de uso de spartan/ui y Tailwind están en el ADR 0007.

### 8.8 Primer commit

```bash
git add -A && git commit -m "chore: plantilla inicial del proyecto"
```

---

## 9. Qué se construye primero (fase 1)

Orden recomendado, cada paso con su prueba:

1. `common/errors.py` y `common/models/mixins.py`.
2. `Project` + `ProjectService` (`create`, `get_owned`, nombre único por propietario).
3. `Document` + `DocumentService.register` con `EnginePort` falso.
4. `Entity` + `EntityService.create` con regla de categorías por tipo.
5. `GenerationJob`, `GeneratedText`, `RagCitation` + `TextGenerationService.generate` (crea el job, llama al `EnginePort`, guarda texto y citas, marca el estado).
6. `test_trunk_flow.py`: proyecto → documento → entidad → texto con citas, todo con falsos.

Sin routers, sin serializadores, sin Qdrant, sin LLM real, sin interfaz.

---

## 10. Lo que NO se hace (lista corta de YAGNI)

- Capa de repositorios, *unit of work*, CQRS, *event sourcing*, buses de eventos.
- `BaseService` o clases genéricas de CRUD.
- Contenedor de inyección de dependencias o *service locator*.
- Código específico por motor de texto (LM Studio vs llama.cpp): hay un solo cliente OpenAI-compatible.
- Iniciar, detener o gestionar los motores del usuario.
- Incluir modelos en imágenes de Docker o en volúmenes.
- Soporte de varios embedders o varios modelos de imagen a la vez.
- Telemetría, feeds públicos, comunidad, audio y vídeo.
- Optimización prematura: primero correcto, luego medir.

---

## 11. Seguridad (ADR 0005)

- Todo texto que llega al modelo pasa por el constructor de prompts: las instrucciones y los datos nunca se mezclan.
- Entradas, documentos y salidas pasan por el puerto `Moderator`. Lo que no se puede evaluar es `unverified`, nunca `allowed`.
- Ninguna bandera, ajuste o endpoint desactiva los filtros. El system prompt no contiene secretos.
- Un cambio en las reglas no puede empeorar la colección de casos: ataques, evasiones y ficción legítima.
- Toda dependencia nueva debe ser compatible con Apache 2.0 (ADR 0006).

---

## 12. Referencias

- `CRONOGRAMA.md` — qué se construye en cada semana y sus criterios de salida.
- `docs/diagramas/DIAGRAMAS.md` (y `.html`) — diagramas de flujo, de clases y de secuencia para consulta mientras se programa.
- `docs/adr/` — decisiones tomadas en cada fase; prevalecen sobre los ejemplos de este documento.
- `docs/hof/HOR_tale-crafter_v2.html` — requisitos completos (FR, NFR, SEC, BR, RK, PD).
