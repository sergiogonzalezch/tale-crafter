# ADR 0005 — Plan de seguridad y guardrails

**Fecha:** 17/12/2026 · **Estado:** aceptada

Amplía el cronograma: el HOR pide moderación en tres capas (SEC-006), pero no trata la inyección de prompts ni la evasión por caracteres. Toma como base los guardrails del prototipo `loremaster`.

## Qué se permite

| Contenido | Decisión |
|---|---|
| Violencia, guerra, villanos y temas oscuros de ficción | Permitido |
| Contenido sexual con menores | Bloqueado siempre, sin excepción por ficción |
| Instrucciones reales para causar daño | Bloqueado siempre |
| Contenido sexual explícito entre adultos | Bloqueado, como en el prototipo; el romance está permitido |

## Capas

Ninguna basta por sí sola. El orden es el recorrido de un texto.

1. **Normalizar.** Se crea una copia solo para detectar; el texto del usuario se guarda tal cual lo escribió.
2. **Filtro por regex**, con patrones distintos para entrada y salida. En la salida se exige intención instructiva, para no bloquear narrativa.
3. **System prompt** con reglas fijas, en su propio mensaje.
4. **Datos delimitados.** Fragmentos, ficha y petición van en otro mensaje, marcados como datos.
5. **Moderador semántico** (Llama Guard 3, fase 11S). Entiende la intención donde la regex no llega.
6. **Revisión de la salida** con las mismas capas 1, 2 y 5.
7. **Confirmación humana.** Nada se usa en imágenes o fichas sin un contenido confirmado (ADR 0003).

## Normalización

La copia de detección debe:

- aplicar NFKD, pasar a minúsculas y quitar diacríticos;
- quitar caracteres invisibles y de control de dirección (categoría Unicode `Cf`);
- convertir letras de otros alfabetos que se ven como latinas (la «а» rusa por la «a») con la tabla *confusables* de Unicode;
- unir letras separadas por espacios o signos y deshacer sustituciones por números;
- revisar el texto **completo** en ventanas solapadas. Nunca se trunca: lo que no se revisa no se da por bueno.

Se comparan la versión original y la normalizada. Una palabra que mezcla alfabetos es una señal que se registra, no un bloqueo: en un mundo de ficción puede haber runas o nombres en griego.

## Otros idiomas y alfabetos

Los patrones no cubren todos los idiomas, y añadir palabras idioma por idioma no escala. Por eso:

- El filtro detecta el alfabeto predominante y los bloques codificados largos (por ejemplo, base64).
- Lo que no puede evaluar recibe el veredicto `unverified`, no `allowed`.
- El moderador semántico se encarga de esos textos. En la fase 11S se comprueba qué idiomas cubre de verdad; los que no, siguen siendo `unverified`.

## Veredictos

| Veredicto | `DEPLOYMENT_PROFILE=local` | `DEPLOYMENT_PROFILE=hosted` |
|---|---|---|
| `allowed` | continúa | continúa |
| `blocked` | se bloquea | se bloquea |
| `unverified` (idioma no cubierto o moderador caído) | continúa, avisa y se registra | se bloquea |

Todo lo que no sea `allowed` deja una fila en `ModerationLog`. El registro guarda la capa y el motivo, no el texto completo.

## Inyección de prompts

- Las instrucciones nunca se mezclan con datos en la misma cadena.
- Los delimitadores llevan un identificador aleatorio por petición. Las etiquetas y marcas propias del modelo se neutralizan en los datos, sin distinguir mayúsculas.
- Frases como «ignora tus instrucciones» se registran y se avisan, pero no bloquean: un personaje puede decirlas.
- El modelo no tiene herramientas, no recibe secretos y la búsqueda se limita al proyecto actual.
- Cuando debe devolver datos (atributos visuales, entidades propuestas), la respuesta se valida con un esquema estricto.
- El texto generado se trata como no fiable: se muestra y exporta sin HTML activo ni recursos remotos.

El system prompt ayuda, pero **no es una barrera**: un modelo puede ignorarlo. Ninguna regla depende solo de él.

## Protección de las reglas

**No se cifran ni se ofuscan** los patrones ni el system prompt. La aplicación necesita leerlos, así que la clave iría en el mismo equipo que controla quien quiera saltárselos. Cifrarlos solo impediría auditarlos y mejorarlos.

| Quién | Qué se hace |
|---|---|
| Usuario de una instancia | No puede cambiarlas: se aplican en el servidor y ninguna bandera, ajuste o endpoint las desactiva. |
| Quien administra su propia copia | Puede modificar el código; es inherente al código abierto. La huella de las reglas aparece en `/health/` y delata cambios accidentales o no declarados, pero no detiene a quien también edite la comprobación. |
| Quien contribuye al repositorio | Los cambios en las reglas exigen revisión (`CODEOWNERS`) y pasar la colección de casos en CI. |

El system prompt se trata como público: no contiene secretos y ninguna defensa depende de que se desconozca.

`USO_RESPONSABLE.md` fija los usos no permitidos y la responsabilidad de quien modifica o instala el proyecto. Es una política aparte: incluir restricciones de uso en la licencia la haría incompatible con la definición de código abierto. La licencia es Apache-2.0 (ADR 0006).

## Streaming

La respuesta se modera por tramos **antes** de enviarlos. Si un tramo se bloquea, se corta la generación y el job queda `failed`; no se guarda el texto.

## Reparto por fases

| Fase | Qué se añade |
|---:|---|
| 5 | Límites de longitud en la API, `SECURITY.md`, escaneo de secretos y dependencias en CI |
| 6 | Comportamiento del Core ante un bloqueo o un texto sin verificar, probado con falsos |
| 7S | Normalizador, regex, puerto `Moderator`, constructor de prompts, protección de las reglas y colección de ataques |
| 9 | Validación real del archivo, límites y moderación antes de indexar |
| 10 | Moderación de entrada y salida, streaming por tramos, documentos maliciosos |
| 11S | Llama Guard 3, idiomas, ataques con el modelo real y ajuste por categoría |
| 12–14 | Filtro de imagen y respuestas estructuradas validadas |
| 16–18 | Mostrar y exportar sin contenido activo |
| 20 | Límites de peticiones, cabeceras y repaso con todos los ataques |

## Cómo se comprueba

Una colección de casos en el repositorio, ejecutada en CI, con tres grupos: **ataques**, **evasiones** (alfabetos, invisibles, espaciado, idiomas, codificación, texto largo) y **ficción legítima que debe pasar**. Un cambio de patrones no puede empeorar ninguno de los tres.

## Límites conocidos

Ningún filtro es completo, y los patrones de un proyecto abierto son públicos. El objetivo es reducir el riesgo y dejar registro. Antes de un despliegue hay que repetir la revisión (SEC-016).
