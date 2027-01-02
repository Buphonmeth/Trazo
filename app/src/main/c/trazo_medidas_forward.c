/**
 * @file trazo_medidas_forward.c
 * @brief Carga y predicción del forward de medidas en C (etapa 1 del port).
 */
#include "trazo_medidas_forward.h"

#include <stdio.h>
#include <string.h>

#include "trazo_json.h"

static void mf_err(char *err, size_t cap, const char *msg) {
    if (err && cap) snprintf(err, cap, "%s", msg);
}

static int parse_j_object(const TrazoJsonValue *jobj, const TrazoMfModel *m,
                          double *dest) {
    if (!jobj || jobj->type != TRAZO_JSON_OBJECT) return 0;
    for (int c = 0; c < m->n_controls; ++c) {
        const TrazoJsonValue *v = trazo_json_object_get(jobj, m->controls[c]);
        double d = 0.0;
        if (v) {
            if (!trazo_json_number(v, &d)) return 0;
        }
        dest[c] = d;
    }
    return 1;
}

int trazo_mf_load(const char *root, TrazoMfModel *out, char *err, size_t errcap) {
    if (!root || !out) return 0;
    memset(out, 0, sizeof(*out));
    char path[2048];
    snprintf(path, sizeof(path),
             "%s/docs/references/motor_proporciones/t3_rgb_v2/forward_R2/forward_completo_R2/J_COMPLETO_R2.json",
             root);
    TrazoJsonValue *doc = trazo_json_parse_file(path);
    if (!doc) { mf_err(err, errcap, "no se pudo leer/parsear J_COMPLETO_R2.json"); return 0; }

    const TrazoJsonValue *predictores = trazo_json_object_get(doc, "predictores");
    const TrazoJsonValue *base_obj = trazo_json_object_get(doc, "dosis_baseline_modelo");
    const TrazoJsonValue *salidas = trazo_json_object_get(doc, "salidas");
    if (!predictores || predictores->type != TRAZO_JSON_ARRAY ||
        !base_obj || base_obj->type != TRAZO_JSON_OBJECT ||
        !salidas || salidas->type != TRAZO_JSON_OBJECT) {
        trazo_json_free(doc);
        mf_err(err, errcap, "J_COMPLETO_R2 sin predictores/dosis_baseline_modelo/salidas");
        return 0;
    }
    size_t nc = trazo_json_array_size(predictores);
    if (nc < 1 || nc > TRAZO_MF_MAX_CONTROLS ||
        trazo_json_object_size(base_obj) != nc) {
        trazo_json_free(doc);
        mf_err(err, errcap, "número de predictores inválido o no coincide con baseline");
        return 0;
    }
    out->n_controls = (int)nc;
    for (size_t i = 0; i < nc; ++i) {
        const TrazoJsonValue *c = trazo_json_array_get(predictores, i);
        const char *name = trazo_json_string(c);
        if (!name || strlen(name) >= TRAZO_MF_NAME) {
            trazo_json_free(doc);
            mf_err(err, errcap, "predictor con nombre inválido");
            return 0;
        }
        snprintf(out->controls[i], TRAZO_MF_NAME, "%s", name);
        const TrazoJsonValue *bv = trazo_json_object_get(base_obj, name);
        if (!bv || !trazo_json_number(bv, &out->baseline[i])) {
            trazo_json_free(doc);
            mf_err(err, errcap, "predictor sin dosis baseline numérica");
            return 0;
        }
    }

    size_t no = trazo_json_object_size(salidas);
    if (no < 1 || no > TRAZO_MF_MAX_OUTPUTS - 1) {
        trazo_json_free(doc);
        mf_err(err, errcap, "número de salidas inválido");
        return 0;
    }
    for (size_t i = 0; i < no; ++i) {
        const char *name = trazo_json_object_key(salidas, i);
        const TrazoJsonValue *ov = trazo_json_object_get(salidas, name);
        if (!name || strlen(name) >= TRAZO_MF_NAME ||
            !ov || ov->type != TRAZO_JSON_OBJECT) {
            trazo_json_free(doc);
            mf_err(err, errcap, "salida con nombre/objeto inválido");
            return 0;
        }
        TrazoMfOutput *o = &out->outputs[out->n_outputs];
        memset(o, 0, sizeof(*o));
        snprintf(o->name, TRAZO_MF_NAME, "%s", name);
        const TrazoJsonValue *v = trazo_json_object_get(ov, "baseline_observado");
        if (!v || !trazo_json_number(v, &o->baseline_observado)) {
            trazo_json_free(doc);
            mf_err(err, errcap, "salida sin baseline_observado");
            return 0;
        }
        v = trazo_json_object_get(ov, "sesgo_medio_ofat");
        if (v) { if (!trazo_json_number(v, &o->bias)) {
            trazo_json_free(doc);
            mf_err(err, errcap, "sesgo_medio_ofat no numérico");
            return 0;
        } }
        v = trazo_json_object_get(ov, "confianza_modelo");
        if (v) { if (!trazo_json_number(v, &o->confidence)) {
            trazo_json_free(doc);
            mf_err(err, errcap, "confianza_modelo no numérica");
            return 0;
        } }
        v = trazo_json_object_get(ov, "J");
        if (!parse_j_object(v, out, o->J)) {
            trazo_json_free(doc);
            mf_err(err, errcap, "J de salida inválido");
            return 0;
        }
        v = trazo_json_object_get(ov, "J_exploratorio");
        if (v && v->type == TRAZO_JSON_OBJECT) {
            if (!parse_j_object(v, out, o->J_alt)) {
                trazo_json_free(doc);
                mf_err(err, errcap, "J_exploratorio inválido");
                return 0;
            }
            o->use_alt = 1;
        }
        out->n_outputs++;
    }
    trazo_json_free(doc);

    /* Canal de busto: sustituye/añade bust_width desde J_SENOS. */
    snprintf(path, sizeof(path),
             "%s/docs/references/motor_proporciones/t3_rgb_v2/forward_senos/J_SENOS.json",
             root);
    FILE *f = fopen(path, "rb");
    if (f) {
        fclose(f);
        TrazoJsonValue *sd = trazo_json_parse_file(path);
        const TrazoJsonValue *mod = sd ? trazo_json_object_get(sd, "modelo") : NULL;
        if (!mod || mod->type != TRAZO_JSON_OBJECT) {
            trazo_json_free(sd);
            mf_err(err, errcap, "J_SENOS.json inválido");
            trazo_mf_free(out);
            return 0;
        }
        int idx = -1;
        for (int i = 0; i < out->n_outputs; ++i)
            if (!strcmp(out->outputs[i].name, "bust_width")) idx = i;
        if (idx < 0) {
            if (out->n_outputs >= TRAZO_MF_MAX_OUTPUTS) {
                trazo_json_free(sd);
                mf_err(err, errcap, "sin sitio para bust_width");
                trazo_mf_free(out);
                return 0;
            }
            idx = out->n_outputs++;
        }
        TrazoMfOutput *o = &out->outputs[idx];
        memset(o, 0, sizeof(*o));
        snprintf(o->name, TRAZO_MF_NAME, "bust_width");
        const TrazoJsonValue *v = trazo_json_object_get(mod, "baseline_observado");
        if (!v || !trazo_json_number(v, &o->baseline_observado)) {
            trazo_json_free(sd);
            mf_err(err, errcap, "J_SENOS sin baseline_observado");
            trazo_mf_free(out);
            return 0;
        }
        v = trazo_json_object_get(mod, "sesgo_medio_ofat");
        if (v) { if (!trazo_json_number(v, &o->bias)) {
            trazo_json_free(sd); mf_err(err, errcap, "J_SENOS sesgo inválido"); trazo_mf_free(out); return 0;
        } }
        v = trazo_json_object_get(mod, "confianza_modelo");
        if (v) { if (!trazo_json_number(v, &o->confidence)) {
            trazo_json_free(sd); mf_err(err, errcap, "J_SENOS confianza inválida"); trazo_mf_free(out); return 0;
        } }
        v = trazo_json_object_get(mod, "J");
        if (!parse_j_object(v, out, o->J)) {
            trazo_json_free(sd);
            mf_err(err, errcap, "J_SENOS J inválido");
            trazo_mf_free(out);
            return 0;
        }
        trazo_json_free(sd);
        out->has_bust_channel = 1;
    }

    /* Apoyo exploratorio: sólo salidas cuyo J principal sea todo cero y cuyo
     * apoyo tenga exactamente el mismo conjunto de controles que el modelo. */
    snprintf(path, sizeof(path),
             "%s/docs/references/motor_proporciones/t3_rgb_v2/forward_R2/forward_completo_R2/APOYO_EXPLORATORIO_FORWARD_R2.json",
             root);
    f = fopen(path, "rb");
    if (f) {
        fclose(f);
        TrazoJsonValue *alt = trazo_json_parse_file(path);
        const TrazoJsonValue *alt_sal = alt ? trazo_json_object_get(alt, "salidas") : NULL;
        if (alt_sal && alt_sal->type == TRAZO_JSON_OBJECT) {
            for (int i = 0; i < out->n_outputs; ++i) {
                TrazoMfOutput *o = &out->outputs[i];
                int all_zero = 1;
                for (int c = 0; c < out->n_controls; ++c)
                    if (o->J[c] > 1e-15 || o->J[c] < -1e-15) { all_zero = 0; break; }
                if (!all_zero) continue;
                const TrazoJsonValue *ao = trazo_json_object_get(alt_sal, o->name);
                const TrazoJsonValue *aj = ao ? trazo_json_object_get(ao, "J") : NULL;
                if (!aj || aj->type != TRAZO_JSON_OBJECT ||
                    trazo_json_object_size(aj) != (size_t)out->n_controls)
                    continue;
                double tmp[TRAZO_MF_MAX_CONTROLS];
                if (!parse_j_object(aj, out, tmp)) continue;
                memcpy(o->J_alt, tmp, sizeof(double) * (size_t)out->n_controls);
                o->use_alt = 1;
                out->has_exploratory_support = 1;
            }
        }
        trazo_json_free(alt);
    }
    return 1;
}

void trazo_mf_free(TrazoMfModel *m) {
    if (m) memset(m, 0, sizeof(*m));
}

int trazo_mf_predict(const TrazoMfModel *m, const double *x, double *y) {
    if (!m || !x || !y || m->n_controls < 1 || m->n_outputs < 1) return 0;
    for (int i = 0; i < m->n_outputs; ++i) {
        const TrazoMfOutput *o = &m->outputs[i];
        const double *J = o->use_alt ? o->J_alt : o->J;
        double v = o->baseline_observado + o->bias;
        for (int c = 0; c < m->n_controls; ++c)
            v += J[c] * (x[c] - m->baseline[c]);
        y[i] = v;
    }
    return 1;
}

int trazo_mf_control_index(const TrazoMfModel *m, const char *name) {
    if (!m || !name) return -1;
    for (int c = 0; c < m->n_controls; ++c)
        if (!strcmp(m->controls[c], name)) return c;
    return -1;
}
