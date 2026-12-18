# ADR 0001 — Decisiones del tronco (fase 1)

**Fecha:** 17/12/2026 · **Estado:** aceptada

## Excepciones a `INSTRUCTION.md`

- **Contrato de capas (§5.6).** Con `containers`, `import-linter` espera nombres relativos. `apps.*.routers` impedía arrancar `lint-imports`; se usa `["routers", "services", "models"]`. La regla no cambia.
- **`.gitignore` (§8.6).** `media/` también excluía la app `apps/media`. Se limita a `/media/` y `/backend/core/media/`.
- **`default_auto_field`.** Se quita de cada `apps.py`: `UUIDField` no es un valor válido para Django y rompe las tablas intermedias de `User`. La clave UUID la aporta `UUIDModel`.

## Decisiones

- **`User` mínimo con UUID.** El cronograma no lo lista en la fase 1, pero los servicios reciben `owner_id: UUID` y `AUTH_USER_MODEL` debe fijarse antes de la primera migración. La autenticación sigue en la fase 5.
- **Sin migraciones.** Llegan en la fase 2; las pruebas crean las tablas directamente.
- **Un `EnginePort` por app.** `documents` solo ve `index_document` y `jobs` solo `generate_text` (segregación de interfaces). `FakeEngine` implementa ambos.
- **`StoragePort` aún sin consumidor en servicios.** `DocumentService.register` recibe `storage_path` (§5.4), así que quien llama guarda antes el archivo.
- **`category_rules.py` se adelanta de la fase 3**, porque la fase 1 ya exige la regla. Solo contiene las exclusiones documentadas: `location` sin `backstory` e `item` sin `scene`.
- **Extensión del texto.** `generate` no la recibe hasta la fase 3.
- **Fallos del motor.** El documento queda `failed` y se devuelve; el job queda `failed` con su mensaje y el error se relanza.
- **`config/container.py` no se crea** hasta que exista un adaptador real que ensamblar.
