# tale-crafter

Estudio open source y *local-first* para crear mundos, personajes y lore a partir de tus propios documentos, con modelos locales (LM Studio o llama.cpp para texto, ComfyUI con FLUX.2 [klein] 4B para imágenes).

## Documentación

| Documento | Para qué sirve |
|---|---|
| `docs/hof/HOR_tale-crafter_v2.html` | Requisitos y decisiones del proyecto (HOR, versión 2) |
| `INSTRUCTION.md` | Reglas de construcción: capas, principios, plantilla |
| `CRONOGRAMA.md` | Plan vigente, de 24 fases de una semana |
| `docs/plan/CRONOGRAMA.html` | El mismo plan para leer en el navegador (`make docs` lo regenera) |
| `USO_RESPONSABLE.md` | Usos no permitidos y responsabilidades |
| `docs/diagramas/DIAGRAMAS.md` · `.html` | Diagramas de flujo, clases y secuencia |
| `docs/adr/` | Decisiones técnicas de cada fase |
| `CHANGELOG.md` | Cambios por fase |

## Estado

En desarrollo: fases 1 a 4 de 24 completadas. Hay una primera API; el inicio de sesión, el motor de IA y la interfaz llegan después.

| Fase | Contenido | Estado |
|---:|---|---|
| 1 | Tronco del servicio: proyecto → documento → entidad → texto con citas | Hecha |
| 2 | Esquema 3FN, borrado lógico y migraciones en SQLite y PostgreSQL | Hecha |
| 3 | Ciclo de contenido: pendiente, confirmado y descartado | Hecha |
| 4 | API v1: proyectos, documentos (lectura), entidades y contenidos | Hecha |
| 5 | Autenticación local | Siguiente |
| 7 | Conexión con LM Studio o llama.cpp | Pendiente |
| 7S | Guardrails de texto | Pendiente |
| 15 | Interfaz web (Angular, spartan/ui y Tailwind CSS) | Pendiente |

Por ahora el motor de IA se simula en las pruebas: no hacen falta LM Studio, ComfyUI ni GPU.

## Desarrollo

Requisitos: Python 3.12, Git y `make`. Docker solo hace falta para PostgreSQL.

```bash
git clone https://github.com/sergiogonzalezch/tale-crafter.git
cd tale-crafter
python -m venv .venv            # con Python 3.12
source .venv/bin/activate       # en Windows: .venv\Scripts\activate
pip install -r backend/core/requirements.txt
make test
```

| Comando | Qué hace |
|---|---|
| `make test` | Pruebas en SQLite |
| `make test-pg` | Las mismas pruebas en PostgreSQL |
| `make lint` | Estilo (ruff) y reglas de capas (import-linter) |
| `make fmt` | Formatea el código |
| `make run` | Inicia la API en `http://127.0.0.1:8000` |
| `make schema` | Regenera `docs/api/openapi.yaml` |
| `make docs` | Regenera `docs/plan/CRONOGRAMA.html` desde `CRONOGRAMA.md` |
| `make dev-up` / `make dev-down` | Inicia o detiene PostgreSQL, Redis y Qdrant en Docker |

Para `make dev-up` y `make test-pg`, define antes `POSTGRES_PASSWORD` en el entorno. Si el puerto 5432 está ocupado, define también `POSTGRES_PORT`. El resto de variables está en `.env.example`.

### Probar la API

Define `SECRET_KEY` en el entorno (cualquier valor sirve en local). Después crea la base de datos y un usuario:

```bash
python backend/core/manage.py migrate
python backend/core/manage.py createsuperuser
make run
```

En otra terminal, con ese usuario:

```bash
curl -u USUARIO -H "Content-Type: application/json" -d '{"name": "Mi mundo"}' http://127.0.0.1:8000/api/v1/projects/
curl -u USUARIO http://127.0.0.1:8000/api/v1/projects/
```

El contrato completo está en `docs/api/openapi.yaml`. La autenticación básica es solo para desarrollo, hasta la fase 5.

## Uso responsable

Quien usa, modifica o instala tale-crafter es responsable de ese uso y de sus cambios. Los usos no permitidos están en [`USO_RESPONSABLE.md`](USO_RESPONSABLE.md).

## Licencia

Copyright 2026 sergiogonzalezch. El código y la documentación se publican con la licencia [Apache 2.0](LICENSE), sin garantías. Si distribuyes una versión modificada, conserva los avisos de `LICENSE` y `NOTICE` e indica qué archivos cambiaste.

Los modelos de IA no forman parte del repositorio y tienen sus propias licencias. `USO_RESPONSABLE.md` expresa la política del proyecto y no añade condiciones a la licencia.

## Nota

El prototipo anterior vive en un repositorio aparte (`loremaster`); este proyecto lo rediseña.
