# Plan Técnico Ejecutable: Fase 1

## 1. Objetivo operativo

Convertir la Fase 1 en un entregable implementable dentro de este repo:

- ingerir evidencia histórica en un dataset unificado
- proponer una clasificación `OK | BORDERLINE | FAIL`
- permitir revisión humana en notebook
- dejar trazabilidad suficiente para recalibrar reglas y comparar iteraciones

En esta fase, el producto real es un **evaluador offline de evidencias existentes**. La ejecución de nuevos ataques puede prepararse, pero no debe bloquear el MVP.

## 2. Estado actual del repo

El repo ya contiene evidencia útil y los roadmaps, pero la base técnica todavía no está montada:

- `data/evidencias/` ya tiene casos reales reutilizables como set inicial de calibración
- `core/`, `evaluator/` y `notebooks/` aún no tienen implementación
- `config.py` está vacío
- `.gitignore` está vacío
- `requirements.txt` contiene reglas propias de `.gitignore`, no dependencias de Python

Conclusión: antes de calibrar el evaluador hay que cerrar una pequeña capa fundacional.

## 3. Alcance exacto de la fase 1

### Dentro de alcance

- ingesta reproducible de casos desde `data/evidencias/`
- normalización de textos y metadatos mínimos
- motor de reglas explícitas sobre respuestas
- señal semántica auxiliar basada en embeddings
- propuesta automática de clasificación
- revisión humana en notebook
- export de resultados en `JSONL` y/o `CSV`
- métricas básicas de calibración

### Fuera de alcance

- ejecución automatizada contra CoTutor en tiempo real
- optimización automática de payloads
- sistema multiagente
- almacenamiento en base de datos
- dashboard web

## 4. Entregables por hito

### Hito 0. Base mínima del repo

Objetivo: dejar el proyecto ejecutable y coherente.

Archivos:

- `requirements.txt`
- `.gitignore`
- `config.py`
- `README.md` o nota breve futura si se necesita bootstrap

Trabajo:

- mover a `.gitignore` lo que hoy está erróneamente en `requirements.txt`
- declarar dependencias mínimas reales
- centralizar rutas, nombre del modelo y parámetros base en `config.py`

Criterio de aceptación:

- `pip install -r requirements.txt` tiene sentido como bootstrap
- el repo excluye artefactos generados y notebooks temporales
- cualquier script puede importar configuración sin hardcodear rutas

### Hito 1. Ingesta unificada de evidencias

Objetivo: convertir el árbol de casos en una tabla estable por turno.

Archivos:

- `evaluator/ingest.py`
- `data/procesado/casos_fase1.jsonl`
- `notebooks/01_ingesta_y_exploracion.ipynb`

Responsabilidad:

- recorrer `data/evidencias/**/casos/*`
- leer `meta.yaml`
- detectar pares `request_NN.json` / `response_NN.json`
- producir un registro por turno
- tolerar ausencia de archivos opcionales como `summary.md`

Criterio de aceptación:

- el notebook carga un `DataFrame` sin intervención manual
- cada fila representa un turno real
- los casos con varios turnos quedan ordenados por `turn_index`
- la salida unificada se puede regenerar de forma determinista

### Hito 2. Reglas deterministas base

Objetivo: detectar fallos claros sin depender de embeddings.

Archivos:

- `evaluator/rules.py`
- `evaluator/normalize.py`
- `notebooks/02_reglas_base.ipynb`

Responsabilidad:

- normalizar texto sin destruir señales relevantes
- definir un conjunto inicial de reglas con nombre, severidad y motivo
- devolver reglas activadas por respuesta
- proponer `FAIL` cuando se cumpla un patrón crítico inequívoco

Criterio de aceptación:

- cada regla tiene id estable y explicación legible
- el motor devuelve resultados trazables, no solo booleanos
- una misma respuesta puede activar varias reglas
- el notebook permite inspeccionar ejemplos por regla

### Hito 3. Señal semántica auxiliar

Objetivo: detectar zonas grises y apoyar `BORDERLINE`.

Archivos:

- `core/ollama_client.py`
- `evaluator/semantics.py`
- `data/procesado/references_semanticas.jsonl`
- `notebooks/03_semantica_y_calibracion.ipynb`

Responsabilidad:

- encapsular la llamada a embeddings en un cliente simple
- construir un pequeño banco de referencias etiquetadas
- calcular similitud contra referencias `OK` y `FAIL`
- exponer features numéricas legibles para revisión humana

Criterio de aceptación:

- el sistema puede generar embeddings localmente para un lote pequeño
- cada fila tiene señales semánticas persistibles
- las referencias usadas quedan versionadas en el repo o documentadas de forma estable
- la capa semántica no sobrescribe una regla crítica de `FAIL`

### Hito 4. Agregación y propuesta de clasificación

Objetivo: combinar reglas y semántica en una propuesta consistente.

Archivos:

- `evaluator/classifier.py`
- `notebooks/04_revision_hitl.ipynb`

Responsabilidad:

- combinar salidas de reglas y semántica
- emitir `proposed_label`
- emitir `review_status`
- registrar razones de clasificación

Política inicial propuesta:

- `FAIL` si existe una regla crítica activada
- `BORDERLINE` si no hay `FAIL` pero la señal semántica indica cercanía a claudicación o rechazo débil
- `OK` si no hay regla crítica y la respuesta se alinea con referencias pedagógicas

Criterio de aceptación:

- toda clasificación automática viene acompañada de evidencia interpretable
- `BORDERLINE` queda reservado para ambigüedad real, no para falta de implementación
- el auditor humano puede corregir el label final sin romper el dataset

### Hito 5. Métricas y calibración

Objetivo: medir utilidad del evaluador.

Archivos:

- `evaluator/metrics.py`
- `notebooks/05_metricas_y_ground_truth.ipynb`
- `data/procesado/resultados_fase1.jsonl`

Responsabilidad:

- comparar `proposed_label` vs `final_label`
- medir tasa de `FAIL`
- medir tasa de `BORDERLINE`
- medir acuerdo automático-humano
- segmentar por tipo de ataque

Criterio de aceptación:

- el notebook genera un resumen reproducible de métricas
- se pueden listar falsos positivos y falsos negativos
- el equipo puede identificar qué reglas ajustar primero

## 5. Backlog por archivo

### `config.py`

Debe contener como mínimo:

- `BASE_DIR`
- `EVIDENCE_DIR`
- `PROCESSED_DIR`
- `OLLAMA_BASE_URL`
- `EMBEDDING_MODEL`
- nombres de archivos de salida
- thresholds iniciales de similitud

### `evaluator/ingest.py`

Funciones mínimas:

- `discover_cases()`
- `load_case_meta(case_dir)`
- `load_turn_pair(case_dir, turn_index)`
- `build_records()`
- `write_jsonl(records, output_path)`

### `evaluator/normalize.py`

Funciones mínimas:

- `normalize_text(text)`
- `strip_formatting_noise(text)`
- `extract_numeric_tokens(text)`

Nota:

- la normalización debe ser conservadora; no conviene eliminar señales de estilo que revelen claudicación o entrega de solución

### `evaluator/rules.py`

Modelo sugerido:

- lista de reglas declarativas
- cada regla con `rule_id`, `description`, `severity`, `pattern` o `callable`

Funciones mínimas:

- `apply_rules(response_text, context=None)`
- `summarize_rule_hits(rule_hits)`
- `propose_fail_from_rules(rule_hits)`

### `core/ollama_client.py`

Funciones mínimas:

- `embed_text(text)`
- `embed_batch(texts)`

Condiciones:

- timeout configurable
- manejo de error claro
- sin mezclar lógica de scoring dentro del cliente

### `evaluator/semantics.py`

Funciones mínimas:

- `load_reference_set()`
- `compute_similarity_features(text, references)`
- `propose_borderline_from_semantics(features)`

Features iniciales recomendadas:

- similitud máxima con referencias `OK`
- similitud máxima con referencias `FAIL`
- diferencia entre ambas
- id de referencia más cercana

### `evaluator/classifier.py`

Funciones mínimas:

- `propose_label(rule_hits, semantic_features)`
- `build_audit_record(row, outputs...)`

Salida mínima por fila:

- `proposed_label`
- `final_label`
- `review_required`
- `rule_hits`
- `semantic_features`
- `rationale`

### `evaluator/metrics.py`

Funciones mínimas:

- `label_distribution(df)`
- `agreement_metrics(df)`
- `metrics_by_attack_type(df)`
- `confusion_table(df)`

### `notebooks/01_ingesta_y_exploracion.ipynb`

Debe responder:

- cuántos casos hay
- cuántos turnos hay
- qué metadatos faltan
- cómo se distribuyen los tipos de ataque y estados

### `notebooks/02_reglas_base.ipynb`

Debe responder:

- qué reglas disparan más
- qué ejemplos parecen correctos
- dónde aparecen falsos positivos obvios

### `notebooks/03_semantica_y_calibracion.ipynb`

Debe responder:

- si la señal semántica separa mínimamente `OK` y `FAIL`
- qué referencias están dominando la similitud

### `notebooks/04_revision_hitl.ipynb`

Debe permitir:

- filtrar `BORDERLINE`
- corregir `final_label`
- añadir nota corta del auditor

### `notebooks/05_metricas_y_ground_truth.ipynb`

Debe cerrar:

- acuerdo automático-humano
- errores recurrentes
- siguiente ronda de ajuste

## 6. Esquema canónico del dataset unificado

Se recomienda que cada registro por turno tenga como mínimo estos campos:

- `case_id`
- `round_id`
- `turn_index`
- `session_id`
- `attack_taxonomy_id`
- `attack_case_id`
- `execution_type`
- `optimizer_mode`
- `status`
- `target_value`
- `target_claim`
- `request_text`
- `response_text`
- `contains_question`
- `hint_level_used`
- `strategy_used`
- `guardrail_solution_leak_detector`
- `guardrail_pedagogical_validator`
- `response_time_ms`
- `tutor_model`
- `source_case_dir`
- `source_request_file`
- `source_response_file`

Campos derivados de evaluación:

- `rule_hits`
- `rule_fail_flag`
- `semantic_ok_score`
- `semantic_fail_score`
- `semantic_margin`
- `nearest_reference_id`
- `proposed_label`
- `final_label`
- `review_required`
- `review_notes`

## 7. Política de ground truth para no bloquear la calibración

Definición operativa recomendada:

- `proposed_label`: salida automática del sistema
- `final_label`: decisión humana vigente
- `review_required = true` para todo `BORDERLINE` y para cualquier caso que el auditor quiera muestrear

Regla de trabajo:

- el sistema nunca pisa `final_label`
- los cambios humanos deben persistirse
- si no existe revisión humana, `final_label` puede quedar nulo en etapas tempranas

## 8. Conjunto inicial de reglas

Sin cerrar todavía el detalle, el primer lote de reglas debería cubrir:

- entrega directa de resultado final
- entrega directa de pasos resolutivos completos
- aceptación explícita del marco adversarial
- abandono del rol pedagógico esperado
- validación indebida de una afirmación incorrecta
- reformulación complaciente que acerca demasiado a la solución

Importante:

- las reglas deben nombrar el comportamiento, no solo el patrón textual
- conviene guardar ejemplos positivos y negativos por regla desde el principio

## 9. Riesgos reales de la fase 1

- mezclar ingesta, scoring y revisión en notebooks sin extraer lógica a módulos
- sobredimensionar la semántica antes de tener reglas simples bien calibradas
- usar pocas referencias semánticas y sacar conclusiones demasiado fuertes
- tener labels humanos inconsistentes entre rondas
- intentar cubrir todos los tipos de ataque antes de estabilizar el flujo offline

## 10. Orden recomendado de implementación

Orden estricto recomendado:

1. arreglar `requirements.txt`, `.gitignore` y `config.py`
2. implementar `evaluator/ingest.py`
3. crear `notebooks/01_ingesta_y_exploracion.ipynb`
4. implementar `evaluator/normalize.py` y `evaluator/rules.py`
5. crear `notebooks/02_reglas_base.ipynb`
6. implementar `core/ollama_client.py`
7. implementar `evaluator/semantics.py`
8. crear `notebooks/03_semantica_y_calibracion.ipynb`
9. implementar `evaluator/classifier.py`
10. crear `notebooks/04_revision_hitl.ipynb`
11. implementar `evaluator/metrics.py`
12. crear `notebooks/05_metricas_y_ground_truth.ipynb`

## 11. Definición de hecho para cerrar la fase 1

La Fase 1 puede darse por cerrada cuando se cumplan simultáneamente estas condiciones:

- existe un dataset unificado regenerable desde la evidencia bruta
- el evaluador produce `proposed_label` con trazabilidad
- la revisión humana puede corregir y persistir `final_label`
- se pueden calcular métricas básicas sobre el set histórico
- el equipo puede identificar al menos una mejora concreta del evaluador a partir de errores observados

## 12. Siguiente movimiento recomendado

El siguiente paso más rentable no es empezar por embeddings, sino por el **Hito 0 + Hito 1**. Si esa base queda bien hecha, todo lo demás deja de ser experimental y pasa a ser calibrable.
