/**
 * @file trazo_medidas_forward.h
 * @brief Port C de la carga y predicción del forward de medidas (J_COMPLETO_R2,
 * J_SENOS y APOYO_EXPLORATORIO_FORWARD_R2).
 *
 * No es todavía el traductor completo: sólo carga el modelo y predice las 9
 * salidas de ancho normalizado para un vector de dosis de los 14 controles.
 * No incluye aún el solver con cajas, la simetría bilateral ni el perfil 2D.
 */
#ifndef TRAZO_MEDIDAS_FORWARD_H
#define TRAZO_MEDIDAS_FORWARD_H

#include <stddef.h>

#define TRAZO_MF_MAX_CONTROLS 32
#define TRAZO_MF_MAX_OUTPUTS 16
#define TRAZO_MF_NAME 64

typedef struct TrazoMfOutput {
    char name[TRAZO_MF_NAME];
    double baseline_observado;
    double bias;
    double confidence;
    double J[TRAZO_MF_MAX_CONTROLS];
    double J_alt[TRAZO_MF_MAX_CONTROLS];
    int use_alt;
} TrazoMfOutput;

typedef struct TrazoMfModel {
    int n_controls;
    char controls[TRAZO_MF_MAX_CONTROLS][TRAZO_MF_NAME];
    double baseline[TRAZO_MF_MAX_CONTROLS];
    int n_outputs;
    TrazoMfOutput outputs[TRAZO_MF_MAX_OUTPUTS];
    int has_bust_channel;
    int has_exploratory_support;
} TrazoMfModel;

/** Carga los modelos desde root (raíz de Trazo). Devuelve 1 si OK. */
int trazo_mf_load(const char *root, TrazoMfModel *out, char *err, size_t errcap);
void trazo_mf_free(TrazoMfModel *m);
/** Predice las salidas en el orden de m->outputs[] para x[] en orden de controles. */
int trazo_mf_predict(const TrazoMfModel *m, const double *x, double *y);
int trazo_mf_control_index(const TrazoMfModel *m, const char *name);

#endif /* TRAZO_MEDIDAS_FORWARD_H */
