# Reporte de pasada — 2027-01-02 — separación y aprobación de los contratos: herramienta T3-RGB C y targets R1–R6

## COMPROBACIÓN DE ALCANCE

- **Tipo de objetivo:** `PRODUCTO` / gobernanza de medición.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T10` — contrato de herramienta y contrato de targets; no cambia el motor.
- **Fase del PLAN_PRODUCTO:** `4`.
- **Historia de usuario / objetivo:** «como cambió el motor no deberían cambiar las metas de acuerdo a la herramienta?» y después: «pues a separar y aprobar los dos contratos». Se separa lo que se exige a la **herramienta** de lo que se exige a la **anatomía de la base**.
- **Entrega verificable:** dos contratos versionados y aprobados:
  - `docs/CONTRATO_HERRAMIENTA_T3_RGB_C.md` (metas de la herramienta C de foto);
  - `docs/CONTRATO_TARGETS_R1_R6.md` (targets y tolerancias anatómicos R1–R6).
- **Prueba de aceptación:** (1) contratos separados; (2) metas de herramienta definidas; (3) targets R1–R6 aprobados con criterio por regla; (4) se distingue aprobación de contrato de validación efectiva; (5) estado actualizado; (6) sin cambios de código/modelo. **6/6.**
- **Prueba en la app nativa:** no aplica; pasada documental. La app instalada sigue `BD526709…`.
- **Método de medición:** no se mide en esta pasada; se fijan criterios y tolerancias.
- **Medidas de la base:** T3 sigue NO APROBADO; `measurement_fit=false`; R1–R6 no validados; R7 0/368233; ninguna base aprobada; MVP no aprobado.
- **Resultado de la puerta:** `PASA` documental. Aprobar los contratos **no** valida la herramienta ni la base.

## Pedido literal

> como cambió el motor no deberían cambiar las metas de acuerdo a la herramienta?

> pues a separar y aprobar los dos contratos

## Qué se separó

### 1. Contrato de herramienta T3-RGB C

Fija las metas del motor C de medición por foto, **no** las de la anatomía:

- Entrada: foto local + 15 puntos manuales; bin T3 y registro v3; sin Internet/IA remota.
- Salidas: pose/cámara, máscara y retícula, IoU global/17 regiones, medida por triángulo, inferencia validada o abstención, candidato derivado y publicación en memoria compartida.
- Criterios: integridad mecánica y selftest; pose `ok=1` y RMS ≤15 px; cobertura ≥0,75; IoU ≥0,70 para ruta fina y ≥0,91 para la ruta por defecto; `apply_validate` sin regresión; matriz de casos y holdout con ≥90 % sin fallo crítico; `.blend/.glb` con rig/UV/morphs, reimportación y hashes coherentes.
- **Fuera:** R1–R6, R7, `measurement_fit`, el T3 oficial de vídeo real y la integración nativa T4/CP7.
- Estado de la herramienta: la integridad, selftest y el caso de foto están demostrados; **faltan matriz de casos con holdout, GLB/reimportación, prueba nativa con slider y cadencia de 60 FPS, y cierre de la procedencia de anotación del registro**. Aprobar el contrato no le da el PASS de suficiencia.

### 2. Contrato de targets anatómicos R1–R6

Fija las reglas de la base, separadas del motor:

- **R1–R3:** cualitativos con protocolo aprobado (referencias adultas sin ropa; frontal/lateral; R1 busto/volumen/caída/pliegue/pezón; R2 proyección sagital de glúteos; R3 masa y anchos de muslos/pantorrillas). Sin targets numéricos inventados. Aceptación por revisión y aprobación del usuario; sin evidencia suficiente → `INSUFICIENTE`.
- **R4:** cintura independiente; prueba funcional directa con controles de busto/cadera/glúteos/piernas; tolerancia ≤0,1 mm en ancho y profundidad de cintura. El proxy hip/shoulder (n=7, mediana 0,687, rango 0,588–0,745, pose 07 excluida) es referencia, no sustituto.
- **R5:** regla multicurva; la cadera no puede ser el mayor crecimiento; glúteos, muslos y pantorrillas no bajan >0,1 mm; rango de referencia hip/shoulder 0,588–0,745.
- **R6:** objetivo pose04/areola04_1: sep/hombros 0,777, sep/torso 0,637, pliegue interno 0,7211; tolerancias ±0,03/±0,03/±0,05, **con** envolventes de referencia (0,707–0,843; 0,394–0,637; 0,5922–0,7801). Prohibido `breast-dist-incr` positivo y abrir areola. Verificación frontal, 3/4 y lateral; método homogéneo antes de medir.
- **R7** sigue separado: 0/368233; si modifica geometría, debe cerrarse antes de congelar y medir R1–R6.

## Consecuencias

- **Aprobados los targets/criterios** en la versión 1.0; cualquier cambio de target, tolerancia, referencia o método exige nueva versión aprobada **antes** de medir.
- **R1–R6 siguen no validados**: la aprobación del contrato fija el criterio, no el resultado. No se aplicó ningún morph ni se congeló geometría en esta pasada.
- **Geometría final:** aún debe elegirse. El candidato actual `B299A498…` no está validado; las mediciones históricas de otros candidatos no son válidas para la geometría futura.
- **R6** sigue siendo el hueco principal (pliegue/volumen interno y normalización); R4/R5 requieren prueba funcional/multicurva en la geometría final.
- **La herramienta C** tiene contrato propio; su prueba de suficiencia (matriz/holdout, GLB, nativa, sync) sigue pendiente y no se confunde con R1–R6.
- **T3 sigue NO APROBADO; `measurement_fit=false`; R7 0/368233; ninguna base aprobada; MVP no aprobado.**

## Evidencia

- `docs/CONTRATO_HERRAMIENTA_T3_RGB_C.md` (v1.0, aprobado 2027-01-02).
- `docs/CONTRATO_TARGETS_R1_R6.md` (v1.0, aprobado 2027-01-02).
- `docs/RASGOS_DUROS.md`: el contrato de 2026-12-22 queda como histórico y se enlaza el vigente.
- Sin cambios de código, app, bin, manifiesto, registro ni candidato en esta pasada.

## Registro de alcance

- Capa PRODUCTO: separación de metas de herramienta y targets anatómicos; definición de criterios y tolerancias aprobados por el usuario.
- Activo reutilizable: dos contratos versionados que gobiernan las próximas mediciones.
- ¿Se abandonó alguna parte necesaria del flujo? No.
