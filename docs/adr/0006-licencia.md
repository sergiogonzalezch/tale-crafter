# ADR 0006 — Licencia del proyecto

**Fecha:** 17/12/2026 · **Estado:** aceptada

Resuelve la licencia que el HOR dejaba pendiente (PD-014).

## Decisión

El código y la documentación usan **Apache License 2.0**. Titular: `sergiogonzalezch`.

## Motivos

- Está aprobada por la OSI (NFR-016) y es fácil de adoptar.
- Excluye garantías y limita la responsabilidad.
- Obliga a indicar los archivos modificados y no cede el nombre del proyecto.
- Incluye una licencia expresa de patentes.

## Alternativas descartadas

- **MIT:** más corta, pero no obliga a indicar los cambios ni menciona patentes.
- **GPL-3.0:** no cubre los servicios web cerrados.
- **AGPL-3.0:** los cubre, pero dificulta la adopción.

## Consecuencias

- Terceros pueden crear versiones cerradas, también comerciales.
- Las dependencias nuevas deben ser compatibles. En la fase 9, el lector de PDF no puede ser AGPL (por ejemplo, PyMuPDF con su licencia abierta).
- Los modelos de IA conservan sus propias licencias y no se distribuyen aquí (BR-020).
