# ADR 0002 — Esquema 3FN, claves y cascadas (fase 2)

**Fecha:** 17/12/2026 · **Estado:** aceptada

## Claves

- Toda tabla propia usa UUID como clave primaria. Se conservan los nombres de tabla de Django (`projects_project`, etc.).
- `owner` y `project` no se repiten en tablas descendientes: se derivan de la entidad padre (BR-013).
- **Nombres únicos con índice parcial** (`WHERE NOT is_deleted`) en proyectos y entidades. Permite reutilizar el nombre de un registro borrado (RK-005, IM-001).
- `share_token` es único y `NULL` mientras no haya enlace, para que varias fichas privadas no choquen.
- Las enumeraciones llevan `CHECK` en la base de datos. Añadir un valor exige una migración pequeña, no tablas nuevas.
- `tags`, `parameters` y `technical_metadata` son JSON a propósito (RK-008): se leen y escriben enteros y ninguna otra columna depende de su contenido.

## Borrado físico (`ON DELETE`)

| Relación | Política |
|---|---|
| usuario → proyecto → documento / entidad | CASCADE |
| entidad → job → texto → cita; job → activo | CASCADE |
| entidad / activo → asignación; entidad → ficha → sección | CASCADE |
| sección → imagen destacada | SET NULL |
| cita → documento (`document_id`) | referencia blanda, sin FK (BR-006) |
| moderación → job (`job_id`) | referencia blanda, sin FK (BR-007) |

## Borrado lógico

- Lo tienen `Project`, `Document` y `Entity`. `objects` excluye los borrados; `all_objects` los incluye.
- Borrar un proyecto marca sus documentos y entidades con la misma fecha (BR-008).
- Jobs, textos, activos y fichas no llevan marca propia: solo se llega a ellos a través de su entidad, y los textos son inmutables (BR-003).

## Excepciones al cronograma

- **`v_entity_contents` pasa a la fase 3.** Lee de `EntityContent`, que se crea en esa fase.
- **`User` queda como en la fase 1.** `token_version` y el correo único llegan con la autenticación (fase 5).
- `ModerationLog` vive en `jobs` y `AppSetting` en `common`; el cronograma no les asigna app.

## Consecuencias

- **SQLite y la vista.** Django rehace la tabla al modificarla en SQLite y eso falla si una vista depende de ella. Una migración que altere `media_mediaasset`, `jobs_generationjob` o `entities_entity` debe borrar `v_image_records` antes y recrearla después.
- Las migraciones iniciales se generaron app por app en orden de dependencias. Generadas juntas, Django las parte en dos y la reversión falla por el motivo anterior.
- Django pasa a `>=5.2`: `CheckConstraint(condition=...)` no existe en 5.0.
