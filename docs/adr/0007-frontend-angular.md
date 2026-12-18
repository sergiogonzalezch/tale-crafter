# ADR 0007 — Frontend con Angular, spartan/ui y Tailwind CSS

**Fecha:** 17/12/2026 · **Estado:** aceptada

Sustituye a React 19 + Vite, que figuraba como decisión cerrada en `INSTRUCTION.md` y en el HOR (TEC-007). El frontend empieza en la fase 15, así que no hay código que migrar.

## Decisión

| Pieza | Elección |
|---|---|
| Framework | **Angular 22** + TypeScript: componentes standalone y signals, como SPA sin SSR |
| Componentes | **spartan/ui**: *brain* (comportamiento y accesibilidad, desde npm) y *helm* (estilos, copiados al repositorio) |
| Estilos | **Tailwind CSS 4** |
| Herramientas | Angular CLI, con Node 24 LTS |

El responsable del proyecto eligió Angular y, tras comparar varias librerías, spartan/ui.

## Motivos

- Angular incluye router, formularios, cliente HTTP e inyección de dependencias: menos librerías que elegir y mantener.
- spartan/ui está hecha para Tailwind 4, así que componentes y maquetación comparten un solo sistema de estilos.
- Los estilos quedan en el repositorio: el proyecto puede tener identidad visual propia sin pelear con el tema de una librería.
- Las tres piezas tienen licencia MIT, compatible con Apache 2.0 (ADR 0006).

## Alternativas descartadas

- **Angular Material:** es la más estable y la mantiene el equipo de Angular, pero su estética es muy marcada y convive peor con Tailwind. Es el plan B si spartan/ui deja de mantenerse.
- **Angular Aria con Tailwind:** obliga a construir casi todos los componentes.
- **PrimeNG:** desde la versión 22 ya no es MIT. Usa una licencia propia, comunitaria o comercial, con clave.
- **Taiga UI y NG-ZORRO:** completas y abiertas, pero con un sistema de estilos propio, ajeno a Tailwind.

## Reglas

- Solo se copian los componentes de *helm* que pida la fase en curso (YAGNI). Van en `frontend/src/app/shared/ui/`.
- El código copiado es del proyecto: se puede editar, pasa el lint y conserva el aviso de licencia MIT de spartan/ui.
- Los colores y demás valores del tema se definen una sola vez, como variables CSS en `frontend/src/styles/`.
- No se añade otra librería de componentes ni de estado global sin un ADR nuevo. Las dependencias que spartan/ui necesita, como el CDK de Angular, están permitidas.
- La inyección de dependencias propia de Angular está permitida. La regla de INSTRUCTION.md §2.1 se refiere al backend.
- No se usa `bypassSecurityTrustHtml` con contenido del usuario o del modelo. El saneado de Angular no bloquea las imágenes remotas, así que el visor de Markdown debe quitarlas (SEC-022).

## Consecuencias

- Cambian la carpeta `frontend/` (INSTRUCTION.md §4) y las rutas de las fases 15 a 18.
- El requisito de Node sube de la versión 20 a la 24: Angular 22 no admite Node 20.
- Las mejoras de *helm* no llegan solas: hay que incorporarlas a mano al código copiado.
- spartan/ui 1.11 admite Angular 21 y 22, pero aún no la 23. No se sube de versión mayor de Angular hasta que spartan/ui la admita.
- Angular no lee `.env` como Vite. Las banderas y el identificador de cliente de Google llegan del Core en tiempo de ejecución, sin recompilar; el endpoint se define en su fase.
- Las versiones exactas se confirman al empezar la fase 15.
