# ADR 0003 — Ciclo de contenido (fase 3)

**Fecha:** 17/12/2026 · **Estado:** aceptada · **Ampliada:** 18/12/2026 (eliminar descartados y extensión según la categoría)

## Transiciones

| Estado | Editar | Confirmar | Descartar | Eliminar (fase 11) |
|---|---|---|---|---|
| `pending` | sigue `pending` | `confirmed` | `discarded` | error |
| `confirmed` | sigue `confirmed` | error | `discarded` | error |
| `discarded` | error | `confirmed` (recuperar) | error | borrado lógico |

Una transición inválida lanza `Conflict`.

## Extensión según la categoría

La interfaz usa **Corta, Media y Larga**. En el código son `short`, `medium` y `long`; antes eran `synopsis`, `scene` y `chronicle`, y `scene` se confundía con la categoría. Cada celda indica el nombre que puede acompañar a la extensión en esa categoría, como «Media: momento».

| Categoría | Corta (`short`, 150–300 palabras) | Media (`medium`, 600–1.000) | Larga (`long`, 1.500–2.500) | Por defecto |
|---|---|---|---|---|
| Historia (`backstory`) | Resumen | Relato | Historia completa | Corta |
| Apariencia (`appearance`) | Descripción | no válida | no válida | Corta, sin preguntarla |
| Escena (`scene`) | no válida | Momento | Secuencia | Media |
| Lore (`lore`) | Apunte | Artículo | Crónica | Corta |

Nota: estos nombres son una ayuda para leer la interfaz, no valores del sistema. Otros sinónimos válidos: «semblanza» por resumen, «retrato» por descripción, «episodio» por secuencia y «leyenda» por apunte. Conviene no usar «Escena» como extensión, porque ya es una categoría.

Nota: el **tono** (como el mundo, épico, íntimo, oscuro o con humor) es una idea de la maqueta 3, sin decidir. No es un requisito ni tiene fase asignada. Si se aprueba, sería opcional, «como el mundo» por defecto, e independiente de la categoría y de la extensión.

## Decisiones

- **`SourceTextPort`.** `ContentService` vive en `entities` y necesita textos de `jobs`, que ya depende de `entities`. El puerto evita la importación circular; lo implementa `TextGenerationService`. Sustituye a la dependencia directa del diagrama C2.
- **Todos los métodos reciben `owner_id`**, aunque C2 no lo muestre (SEC-003).
- **Un solo contenido confirmado por entidad y categoría** (decisión del autor del proyecto). Es el que se usa en la imagen y la ficha. Al confirmar otro, el anterior y los pendientes pasan a `discarded`. Un índice único parcial lo garantiza en la base de datos.
- **El confirmado se puede editar** sin perder su estado, o descartar para generar otro.
- **Un descartado se recupera confirmándolo de nuevo**, y sustituye al confirmado actual. Amplía el diagrama F5 y la regla del cronograma, que no lo contemplaban. Para editar un descartado hay que recuperarlo antes.
- **Solo se elimina lo descartado** (BR-027, decisión del autor del proyecto), uno a uno o todos los de una categoría. Un pendiente o un confirmado se descarta antes, para no perder por error el texto que usan la imagen y la ficha. Es un borrado lógico con los campos que `EntityContent` ya tiene. Está decidido, pero sin construir.
- **Límite de 5 pendientes:** el sexto se rechaza con `Conflict`; no se descarta ninguno automáticamente.
- **Cada cambio bloquea la fila de la entidad**, para que dos peticiones simultáneas no superen el límite ni confirmen dos pendientes a la vez. SQLite ignora ese bloqueo.
- **El contenido sobrevive a su job.** `generated_text` pasa a `NULL` si se borra el texto de origen.
- **`TextExtension` es obligatoria en `generate`** (FR-011). Los rangos de palabras los aplicará el Story Engine (fase 11).
- **La extensión depende de la categoría** (BR-028, decisión del autor del proyecto). Una apariencia larga repite rasgos y confunde el prompt de la imagen; una escena corta se queda en resumen. `generate` rechaza las combinaciones no válidas con `ValidationFailed`, y la regla vive en `jobs/services/extension_rules.py`.
- **`v_entity_contents`**, aplazada en el ADR 0002, se crea aquí. Una migración que altere `entities_entitycontent` o `entities_entity` debe borrarla antes y recrearla después.
