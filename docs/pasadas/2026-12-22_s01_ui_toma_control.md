# Reporte de pasada — 2026-12-22 — Toma de control UI s01: selección de cuerpo, encuadre, Local View, Sculpt Mode; verificación por Win+ImprPant

## COMPROBACIÓN DE ALCANCE (obligatoria, antes de editar)

- **Tipo de objetivo:** `BASE_ANATOMICA`.
- **Herramienta objetivo (ORDEN_HERRAMIENTAS):** `T2/T1` escultura local s01 §49–§55.
- **Fase del PLAN_PRODUCTO:** `1` — base anatómica femenina completa.
- **Historia de usuario / objetivo anatómico:** «pero pensé que lo harías tú». Usuario abrió checkpoint0 en UI y mandó captura; el agente debe tomar control con systemInput ya aprobado, no pedirle que navegue. Captura: activo `Mujer_Base_MPFB.eyebrow001`, Object Mode, user perspective lejos, helpers.
- **Entrega verificable:** usar CUA systemInput (aprobado) para seleccionar `Mujer_Base_MPFB` en Outliner (click a partir de captura), encuadrar (`Numpad .`/F3 Frame Selected), Local View (`Numpad /`/F3 Toggle Local View), vista frontal (`Numpad1`/F3), Sculpt Mode; intentar captura propia con Win+ImprPant vía CUA→ archivo de Windows → leer imagen (si disponible); si no, pedir captura de verificación mínima. No cambiar geometría todavía; checkpoint0 SHA antes/después; ventana no cerrar. Registros `S01_UI_CONTROL_PROBE.json`/estado/protocolo§56.
- **Prueba de aceptación:** **6 casos**: C1 capabilities systemInput=true, ventana/título; C2 click Outliner cuerpo y confirmar (por captura propia Win+ImprPant si posible o captura usuario); C3 encuadre+Local View+vista frontal; C4 Sculpt Mode activado; C5 checkpoint0 SHA intacto, sin pincelada aún, ventana abierta; C6 registrar probe/estado/§56 y verificar tests/audit. Éxito≥90%(6/6), fallos reales reportados.
- **Método de medición de precisión:** Captura usuario1920x1080 y crops para coordenadas; CUA systemInput; Win+ImprPant para observación si es posible. No validación R6.
- **Medidas de la base:** `measurement_fit=false`; R1–R6 sin validar; R7 0/368233; T8 bloqueado.
- **Usa relieve/hull/marcas/referencias de la elfa para la base femenina?** No originales; solo UI de copia s01.
- **Integración en el generador:** sesión local experimental; no producto/candidato.
- **Marcas 2D — prioridad y estado:** R7 0/368233; sin cambios.
- **Porcentaje de éxito esperado y casos definidos antes de probar:** 6 casos; ≥90%(6/6).
- **Resultado de la puerta:** `PASA`.

## Estado en una línea

`INCIDENTE_UI_F3_AD_ARMATURE / DISCO_INTACTO / RECUPERACION_PENDIENTE` — cuatro búsquedas F3 mal ejecutadas añadieron armatures en memoria; Ctrl+Z y Revert no verificados; sin pincel; ventana abierta.

## Pedido literal

> «pero pensé que lo harías tú»

## Cambio único

- Navegación UI real para preparar escultura s01; no cambiar forma.

## Resultado

## Resultado

- C1 true: systemInput true/sessionLocked false; ventana abierta checkpoint0.
- C2 FALSE real: click al cuerpo y F3+pastes despachados; captura usuario mostró Armature,.001,.002,.003 activos y objeto Armature.003 — se añadieron cuatro armatures en memoria; no se logró seleccionar cuerpo/modo correctamente.
- C3/C4 no logrados; no se abrió Sculpt Mode ni Local View utilizable.
- C5 true: disco checkpoint SHA f96deb28 intacto; no se guardó; ventana sigue abierta con *.
- C6 parcial: se intentó 4 Ctrl+Z y F3 typeText Revert+Enter×2; título siguió con *, no verificable por screenshot CUA. Incidente registrado §56/overlay28/DB/UI; sin escultura.
- Resultado 6/6 documentado con fallos reales: recuperación determinista requerida = cerrar sin guardar y reabrir checkpoint0, o captura para confirmar undo/revert. No usar F3+paste ciego otra vez.
