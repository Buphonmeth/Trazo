# Reporte de pasada — AAAA-MM-DD — <título>

## Estado en una línea

`EN_CURSO_GEOMETRIA | BLOQUEADO_GEOMETRIA | CANDIDATO_NO_APROBADO | APROBADO_POR_USUARIO | INVALIDO`

No usar «terminado/completo» salvo `APROBADO_POR_USUARIO`.

## Pedido literal del usuario

> copiar aquí la petición sin reinterpretarla.

## Alcance y qué NO se hará

- Referencia maestra de textura (elegida por el usuario): ruta + SHA-256.
- Zonas/detalles solicitados: lista concreta (o «todo lo visible», si lo dijo).
- Fuera de alcance (solo si el usuario lo autorizó): ...
- **Rasgos duros ya acordados por el usuario** (no sacrificar por otro proxy): ver `docs/RASGOS_DUROS.md`. Incluye busto grande con caída, glúteos llenos/proyección, muslos y pantorrillas llenos, cintura independiente y **R5: la cadera no crece tanto como las otras partes**. Copiar la lista activa antes de editar.
- **R7 inventario de marcas inferiores:** enumerar TODAS las marcas desde debajo de los senos hasta el borde inferior de la referencia; cada una debe quedar aplicada a la malla (geometría o textura UV). Verificar conteo entrada=atendidas.
- Nivel de curva al que corresponde cada referencia (6x/8x/10x/12x) o uso de control cualitativo: ...

## Mejoras de app propuestas al inicio

- Capacidades que faltan para esta pasada: ...
- Opciones presentadas al usuario (beneficio/coste/riesgo/recomendación): ...
- Decisión del usuario / si se continúa con la app actual: ...

## Cobertura de TODAS las referencias

| Grupo | Revisado (sí/no) | Qué aportó a este trabajo |
|---|---|---|
| Giro de tres vistas | | proporciones / silueta / validación |
| Azul vestida | | busto/caída/cintura/cadera |
| Rosa de combate | | piernas / pose dinámica / contorno |
| Video de giro | | continuidad / lateral |
| Ocho poses sin ropa | | forma multi-pose; todas revisadas |

## Estado de entrada

- Escena/archivo base y SHA-256: ...
- Estado en `docs/ESTADO_ACTUAL.md`: ...
- Bloqueo/anterior intento conocido: ...

## Geometría (obligatoria antes de textura)

- Método de correspondencia: rig+pose / reconstrucción.
- Cambios concretos y parámetros: ...
- Archivos candidatos (nunca sobrescribir aprobados): ...
- Medición de coincidencia: tabla por zona con IoU, borde mediano/p95, error de
  landmarks y umbral aplicado. Sin números no hay pase.
- Veredicto: PASA / NO PASA. Si NO PASA, detenerse y explicar el trabajo
  geométrico pendiente; no hornear.

## Mapeo y textura (solo si geometría PASA)

- Transformación única / cámara / UV: ...
- Correcciones desplazadas expresamente por el usuario: ninguna o (x,y) exactos.
- Filtros de color/contraste/selección: **ninguno**.
- Horneado UV, resolución, material original conservado: ...
- ¿Depende de pantalla/Window? Debe ser no.

## Verificación

- Render frontal (ruta + hash): ...
- Render girado 25–45° (ruta + hash): ...
- Todas las marcas pedidas localizadas (tabla/captura): ...
- Eco/doble contorno/bandas/manchas/costuras: ...
- Limitaciones o fallos residuales que permanecen: ...

## Archivos y reproducción

- Script(s): ...
- Escena última (enlace): ...
- Textura (enlace + hash): ...
- `docs/ESTADO_ACTUAL.md` actualizado: sí/no.

## Respuesta al usuario

- Empezar por el estado real y por lo que falta o falló; no por los logros.
- No decir «hecho/completo/todos los detalles» si el estado no es
  `APROBADO_POR_USUARIO`.
- Si no se tocó textura, decirlo explícitamente.
