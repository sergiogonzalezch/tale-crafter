# tale-crafter

Estudio open source y *local-first* para crear mundos, personajes y lore a partir de tus propios documentos, con modelos locales (LM Studio o llama.cpp para texto, ComfyUI con FLUX.2 [klein] 4B para imágenes).

## Documentación

| Documento | Para qué sirve |
|---|---|
| `docs/hof/HOR_tale-crafter_v2.html` | Requisitos y decisiones del proyecto (HOR, versión 2) |
| `INSTRUCTION.md` | Reglas de construcción: capas, principios, plantilla |
| `CRONOGRAMA.md` · `docs/plan/CRONOGRAMA.html` | Plan de 22 fases de una semana (versión para el agente y para leer) |
| `docs/diagramas/DIAGRAMAS.md` · `.html` | Diagramas de flujo, clases y secuencia |
| `docs/adr/` | Decisiones técnicas de cada fase |
| `CHANGELOG.md` | Cambios por fase |

## Estado

En desarrollo: fases 1 a 3 de 22 completadas. Todavía no hay API ni interfaz; la lógica se comprueba con las pruebas.

| Fase | Contenido | Estado |
|---:|---|---|
| 1 | Tronco del servicio: proyecto → documento → entidad → texto con citas | Hecha |
| 2 | Esquema 3FN, borrado lógico y migraciones en SQLite y PostgreSQL | Hecha |
| 3 | Ciclo de contenido: pendiente, confirmado y descartado | Hecha |
| 4 | API v1 | Siguiente |
| 7 | Conexión con LM Studio o llama.cpp | Pendiente |
| 15 | Interfaz web | Pendiente |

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
| `make dev-up` / `make dev-down` | Inicia o detiene PostgreSQL, Redis y Qdrant en Docker |

Para `make dev-up` y `make test-pg`, define antes `POSTGRES_PASSWORD` en el entorno. Si el puerto 5432 está ocupado, define también `POSTGRES_PORT`. El resto de variables está en `.env.example`.

## Nota

El prototipo anterior vive en un repositorio aparte (`loremaster`); este proyecto lo rediseña.
