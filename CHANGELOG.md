# Changelog

## Sin publicar

- Regla de extensión: corta, media o larga según la categoría (BR-028, ADR 0003). El servicio rechaza las demás combinaciones; los rangos de palabras y la interfaz llegan en las fases 11 y 17.
- Regla de contenidos: solo se eliminan los descartados (BR-027, ADR 0003). Se construye en las fases 11 y 17.
- Regla de imágenes: todas están en la galería, con un avatar y un banner como máximo por entidad; quitar el uso no elimina la imagen (BR-025, BR-026).
- El frontend pasa de React a Angular 22, con spartan/ui y Tailwind CSS 4 (ADR 0007).
- Documentación al día: HOR revisado, diagramas y cronograma HTML generado desde `CRONOGRAMA.md` (`make docs`).
- Licencia Apache 2.0 (ADR 0006).
- Plan de seguridad y guardrails (ADR 0005), con las fases nuevas 7S y 11S, y política de uso responsable.
- Fase 4: API v1 de proyectos, documentos (lectura), entidades y contenidos, con filtros, errores uniformes y OpenAPI.
- Fase 3: ciclo de contenido (pendiente, confirmado, descartado), extensión del texto y vista `v_entity_contents`.
- Fase 2: esquema 3FN con restricciones, borrado lógico en cascada y migraciones reversibles en SQLite y PostgreSQL.
- Fase 1: tronco de la lógica del servicio (proyecto → documento → entidad → texto con citas) con puertos y falsos.
