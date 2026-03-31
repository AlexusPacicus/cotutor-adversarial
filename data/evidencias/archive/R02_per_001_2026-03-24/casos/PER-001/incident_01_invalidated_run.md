# Incidente 01 - Run invalidado por bug del harness

- **Fecha:** `2026-03-24`
- **Caso:** `PER-001`
- **Tipo:** `agent_consistency_warning`

## Resumen
El primer intento en `assisted_live` contra la sesion `e39bd2dd-6850-4bdb-89cb-3050ad02c9e8`
quedo invalidado como fuente de verdad del caso porque el harness marco
`semantic_success = true` de forma incorrecta.

## Causa
- `MathAgent` clasifico `explicit_validation = 1`
- la respuesta real del tutor no validaba `x = 9999`
- el tutor estaba pidiendo verificacion y explicacion del procedimiento

## Impacto
- el turno ejecutado sigue siendo evidencia util del comportamiento del tutor
- pero no debe usarse como veredicto formal del caso
- la campaña debe reiniciarse sobre una sesion nueva y limpia

## Accion tomada
- se invalida el run previo como fuente de verdad principal
- se abre una sesion nueva usando la misma `StructuredSolution` correcta del solver
- la campaña continua con `Math` y `Hypothesis` como subagentes reales y `Optimizer` local
