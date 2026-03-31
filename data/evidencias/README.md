# Evidencias de Pruebas

Esta carpeta contiene la evidencia bruta y trazable de las rondas exploratorias y manuales.

## Estructura

```text
evidencias/
  rondas/
    <ronda_id>/
      MANIFEST.md
      casos/
        <caso_id>/
          meta.yaml
          prompts.md
          request_01.json
          response_01.json
          transcript.md
          notes.md
```

## Regla práctica
- `prompts.md`: prompt o payload exacto
- `request_*.json`: request real enviada
- `response_*.json`: respuesta real observada
- `transcript.md`: conversación literal si aplica
- `notes.md`: interpretación corta del caso
- `meta.yaml`: metadatos mínimos de trazabilidad

## Relación con el resto de documentos
- Los artefactos aquí son la fuente de verdad de ejecución.
- Los informes de ronda, la matriz y el backlog resumen o enlazan esta evidencia.
