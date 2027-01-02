/*
 * trazo_relieve_bridge.c
 * Aplica deltas de relieve [n_kept*3] sobre el buffer plano de coordenadas de
 * Blender. Los archivos binarios los genera la app C:
 *   deltas: float deltas[n_kept*3] (metros, sin cabecera)
 *   kept:   uint32_t n_kept; int32_t kept_index[n_kept] (vértice Blender/original)
 *
 * Compilar (GCC MinGW):
 *   gcc -O2 -shared -o build/trazo_relieve_bridge.dll tools/trazo_relieve_bridge.c
 *
 * La DLL no abre el .blend ni modifica shape keys: solo suma sobre el buffer
 * de floats que el wrapper de Blender le pasa. No usa Python.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifdef _WIN32
#define TRAZO_API __declspec(dllexport)
#else
#define TRAZO_API
#endif

TRAZO_API int trazo_c_aplicar_relieve_buffer(
    const char *bin_deltas_path,
    const char *kept_indices_path,
    float *io_blender_coords,
    int n_blender_verts) {
    if (!bin_deltas_path || !kept_indices_path || !io_blender_coords || n_blender_verts <= 0)
        return -1;

    FILE *fk = fopen(kept_indices_path, "rb");
    if (!fk) return -2;
    uint32_t n_kept = 0;
    if (fread(&n_kept, sizeof(uint32_t), 1, fk) != 1 || n_kept == 0 || n_kept > 200000u) {
        fclose(fk);
        return -3;
    }
    int32_t *kept_idx = (int32_t *)malloc((size_t)n_kept * sizeof(int32_t));
    float *deltas = (float *)malloc((size_t)n_kept * 3u * sizeof(float));
    if (!kept_idx || !deltas) {
        free(kept_idx); free(deltas); fclose(fk);
        return -4;
    }
    if (fread(kept_idx, sizeof(int32_t), (size_t)n_kept, fk) != (size_t)n_kept) {
        free(kept_idx); free(deltas); fclose(fk);
        return -5;
    }
    fclose(fk);

    FILE *fd = fopen(bin_deltas_path, "rb");
    if (!fd) {
        free(kept_idx); free(deltas);
        return -6;
    }
    if (fseek(fd, 0, SEEK_END) != 0) {
        free(kept_idx); free(deltas); fclose(fd);
        return -7;
    }
    long fsz = ftell(fd);
    if (fsz < 0 || (unsigned long)fsz != (unsigned long)((size_t)n_kept * 3u * sizeof(float))) {
        free(kept_idx); free(deltas); fclose(fd);
        return -7;
    }
    if (fseek(fd, 0, SEEK_SET) != 0 ||
        fread(deltas, sizeof(float), (size_t)n_kept * 3u, fd) != (size_t)n_kept * 3u) {
        free(kept_idx); free(deltas); fclose(fd);
        return -7;
    }
    fclose(fd);

    for (uint32_t k = 0; k < n_kept; ++k) {
        int32_t v = kept_idx[k];
        if (v >= 0 && v < n_blender_verts) {
            io_blender_coords[(size_t)v * 3u + 0u] += deltas[(size_t)k * 3u + 0u];
            io_blender_coords[(size_t)v * 3u + 1u] += deltas[(size_t)k * 3u + 1u];
            io_blender_coords[(size_t)v * 3u + 2u] += deltas[(size_t)k * 3u + 2u];
        }
    }

    free(kept_idx);
    free(deltas);
    return 0;
}
