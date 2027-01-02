# Sondas del detector de foto (GCC, sin Python)

Compilar desde la raíz del repositorio con el GCC del proyecto (MinGW64). Los
binarios se escriben en `build/`, que está ignorado por Git.

## 1. Máscara sintética 240×480 con y sin brazos

```powershell
gcc -std=c11 -O2 -I app/src/main/c tests/photo/test_auto_landmarks.c -o build/test_auto_landmarks.exe -lm
./build/test_auto_landmarks.exe
```

Comprueba 15 puntos dentro de imagen, entrepierna correcta y filtro de
componente mayor. Resultado esperado: `AUTO_TEST_PASS`, `AUTO_TEST_INVALID=0`.

## 2. Rastreo de brazos por cresta (T derecha/izquierda, levantado, sin brazos)

```powershell
gcc -std=c11 -O2 -I app/src/main/c tests/photo/test_arm_track.c -o build/test_arm_track.exe -lm
./build/test_arm_track.exe
```

Resultado esperado: `ARM_TRACK_PASS fails=0`, con muñecas laterales en T,
brazo levantado por encima de la cabeza y `no_arms ok=0` en la sonda directa.

## 3. Foto real (requiere pasar una imagen)

```powershell
gcc -std=c11 -O2 -I app/src/main/c tests/photo/test_photo_auto.c `
  app/src/main/c/photo.c app/src/main/c/image.c app/src/main/c/char.c app/src/main/c/platform_win32.c `
  -o build/test_photo_auto.exe -lm -lole32 -lwindowscodecs -lgdi32 -lshell32 -luser32 -lcomdlg32
./build/test_photo_auto.exe docs/references/imagenes/referencia_rosa_combate.jpg
```

La foto de referencia concreta no se versiona (está en `docs/references/`,
ignorado). La sonda imprime los 15 puntos, `PHOTO_AUTO ok=1`, la comprobación
L/R y `PHOTO_OUTSIDE=0`. En la pasada de integración del rastreo de brazos dio
muñeca izquierda levantada en (125,105) y derecha en (329,350) para la imagen
de 422×760 usada en las pruebas.

## Límites

Son sondas geométricas: no son validación anatómica ni desbloquean R1–R6/R7 o
`measurement_fit`. El resultado depende de la máscara y de la silueta; mangas
colgantes, manos tocando torso/cabeza o brazos completamente pegados pueden
caer al respaldo de bloques por fila.
