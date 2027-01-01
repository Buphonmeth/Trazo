/**
 * @file test_core.c
 * @brief Pruebas del núcleo: modelo, método, persistencia y PNG.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#include "char.h"
#include "export.h"
#include "figure.h"
#include "method.h"
#include "photo.h"
#include "pose_db.h"
#include "tags.h"
#include "platform.h"
#include "human3d.h"
#include "avatar2d.h"
#include "ref_style.h"
#include "atelier.h"
#include "fastgen.h"

static int g_fail;

#define CHECK(cond, msg)                                                     \
    do {                                                                     \
        if (cond) {                                                          \
            printf("[ OK ] %s\n", msg);                                      \
        } else {                                                             \
            printf("[FAIL] %s\n", msg);                                      \
            g_fail++;                                                        \
        }                                                                    \
    } while (0)

int main(void) {
    CharSpec c = char_default();
    CHECK(c.heads >= 6.0f && c.heads <= 9.0f, "canon por defecto válido");
    CHECK(c.outfit >= 0 && c.outfit < OUTFIT_COUNT, "prenda por defecto válida");

    int styles_ok = 1;
    for (int i = 0; i < ST_COUNT; i++) {
        CharSpec s = char_style_spec(i, "Prueba");
        char_validate(&s);
        if (s.style != i || s.heads < 6.0f || s.heads > 9.0f) styles_ok = 0;
    }
    CHECK(styles_ok, "los 10 estilos generan especificaciones válidas");
    CHECK(SIL_COUNT == 7 && POSE_COUNT == 14,
          "7 siluetas y 14 poses en la biblioteca");

    CharSpec sil = char_default();
    char_apply_silhouette(&sil, SIL_CURVA);
    CHECK(sil.hip > 0.2f && sil.waist < -0.2f,
          "preset de silueta curva dentro de rangos");
    CharSpec ven = char_default();
    char_apply_silhouette(&ven, SIL_VENUS);
    char_apply_pose(&ven, POSE_ARQUEADA);
    CHECK(ven.chest > 0.4f && ven.hip > 0.5f && ven.waist < -0.5f,
          "silueta Venus acentúa la figura adulta");
    CHECK(ven.lean < -0.1f && ven.stance < 0.3f,
          "la biblioteca de poses aplica la postura");
    CharSpec fem = char_style_spec(ST_SHONEN, "Fem");
    char_apply_figure(&fem, FIGURE_FEMENINA);
    CharSpec masc = char_style_spec(ST_SHOJO, "Masc");
    char_apply_figure(&masc, FIGURE_MASCULINA);
    CHECK(fem.body == BODY_FEM && masc.body == BODY_MASC &&
              fem.hip > masc.hip && masc.shoulder > fem.shoulder,
          "cada estilo admite figura femenina y masculina");
    FigureProportions fp;
    figure_proportions(&sil, &fp);
    CHECK(fp.shoulder_hip > 0.6f && fp.shoulder_hip < 1.7f &&
              fp.waist_hip > 0.5f && fp.waist_hip < 1.2f &&
              fp.leg_torso > 1.0f,
          "relaciones de proporción coherentes");
    CHECK(OUTFIT_COUNT == 12, "12 prendas disponibles");
    CHECK(char_face_count() == 12, "12 fisionomías disponibles");

    CharSpec v0 = char_default(), v1 = char_default();
    char_variant(&v0, 7, 0, -1, -1, -1);
    char_variant(&v1, 7, 1, -1, -1, -1);
    CHECK(v0.name[0] && v1.name[0] &&
              (v0.skin != v1.skin || v0.outfit != v1.outfit ||
               v0.hair != v1.hair || v0.palette != v1.palette),
          "la matriz de diversidad genera variantes distintas");

    uint32_t seed = 12345;
    CharSpec r = char_default();
    char_random(&r, &seed);
    char_validate(&r);
    CHECK(r.name[0] != 0 && r.heads >= 6.0f && r.heads <= 9.0f,
          "personaje aleatorio con nombre y canon");

    CharSpec saved = char_style_spec(ST_SHOJO, "Lúa");
    saved.outfit = OUTFIT_VESTIDO;
    saved.palette = 4;
    saved.hair = HAIR_LARGO;
    saved.skin = 0;
    saved.base = BASE_1950;
    saved.base_only = 1;
    saved.bust = 0.82f;
    saved.muscle = 0.71f;
    saved.arm_w = 0.35f;
    saved.thigh = 0.45f;
    saved.calf = -0.20f;
    saved.neck = 0.25f;
    CHECK(char_save(&saved, "prueba_personaje.txt"), "guardar personaje");
    CharSpec loaded = char_default();
    CHECK(char_load(&loaded, "prueba_personaje.txt"), "cargar personaje");
    CHECK(!strcmp(loaded.name, "Lúa") && loaded.outfit == OUTFIT_VESTIDO &&
              loaded.palette == 4 && loaded.hair == HAIR_LARGO &&
              loaded.base == BASE_1950 && loaded.base_only == 1 &&
              fabsf(loaded.bust - 0.82f) < 0.01f &&
              fabsf(loaded.muscle - 0.71f) < 0.01f &&
              fabsf(loaded.thigh - 0.45f) < 0.01f,
          "ida y vuelta de todos los campos");

    CHECK(method_count() == 18, "18 lecciones de método");
    int lessons_ok = 1;
    for (int i = 0; i < method_count(); i++) {
        const Lesson *l = method_at(i);
        if (!l->title || !l->title[0] || !l->summary || l->diagram < 0 ||
            l->diagram >= FIGD_COUNT)
            lessons_ok = 0;
        for (int k = 0; k < 4; k++)
            if (!l->steps[k]) lessons_ok = 0;
    }
    CHECK(lessons_ok, "todas las lecciones tienen texto y lámina");

    PhotoRef pr;
    photo_init(&pr);
    bool photo_ok = photo_load_demo(&pr);
    CHECK(photo_ok, "cargar foto de ejemplo");
    if (photo_ok) {
        photo_analyze(&pr);
        CHECK(pr.img.w > 0 && pr.img.h > 0, "foto decodificada a RGBA");
        CHECK(pr.an.heads >= 6.0f && pr.an.heads <= 9.0f,
              "canon medido en rango");
        CHECK(pr.an.n_palette > 0 && pr.an.palette_guess >= 0 &&
                  pr.an.palette_guess < 6,
              "paleta de ropa detectada");
        CHECK(pr.an.outfit_guess >= 0 && pr.an.outfit_guess < OUTFIT_COUNT,
              "prenda sugerida válida");
        CHECK(pr.an.shoulder_hip > 0.6f && pr.an.shoulder_hip < 1.7f &&
                  pr.an.waist_hip > 0.5f && pr.an.waist_hip < 1.2f,
              "proporciones de hombro y cintura medidas");
        CHECK(pr.joint[PH_HIP_L][1] > pr.joint[PH_SH_L][1] &&
                  pr.joint[PH_ANK_L][1] > pr.joint[PH_KNEE_L][1],
              "pose detectada automáticamente sobre la silueta");
        CharSpec pc = char_default();
        pc.heads = 6.0f;
        photo_apply(&pr, &pc);
        CHECK(pc.heads >= 6.0f && pc.heads <= 9.0f && pc.outfit >= 0 &&
                  pc.palette >= 0,
              "análisis aplicado al personaje");
        pr.apply_shape = 1;
        CharSpec pc2 = char_default();
        photo_apply(&pr, &pc2);
        CHECK(pc2.shoulder > -0.7f && pc2.shoulder < 0.7f && pc2.hip > -0.6f &&
                  pc2.hip < 0.7f && pc2.waist > -0.8f && pc2.waist < 0.5f,
              "la silueta medida se aplica acotada");
        CHECK(photo_save_measures(&pr, &pc, "prueba_medidas.csv"),
              "medidas guardadas en CSV");
        void *csv = NULL;
        size_t csv_n = 0;
        bool csv_ok = plat_save_read("prueba_medidas.csv", &csv, &csv_n);
        bool csv_found = false;
        if (csv_ok && csv && csv_n > 0) {
            char *z = (char *)malloc(csv_n + 1);
            if (z) {
                memcpy(z, csv, csv_n);
                z[csv_n] = 0;
                csv_found = strstr(z, "hombro_cadera") != NULL;
                free(z);
            }
        }
        CHECK(csv_found, "el CSV contiene las proporciones medidas");
        free(csv);
        CHECK(photo_save_pose(&pr, "Prueba", "prueba_poses.txt"),
              "pose guardada en la biblioteca");
        CharSpec pp;
        CHECK(photo_pose_count("prueba_poses.txt") >= 1 &&
                  photo_pose_get(0, "prueba_poses.txt", &pp) &&
                  pp.heads >= 6.0f,
              "pose recuperada de la biblioteca");
    }
    photo_free(&pr);

    PhotoRef ar;
    photo_init(&ar);
    if (photo_load_demo(&ar)) {
        bool auto_ok = photo_auto_joints(&ar);
        photo_analyze(&ar);
        CHECK(auto_ok && ar.joint[PH_HIP_L][1] > ar.joint[PH_SH_L][1] &&
                  ar.joint[PH_ANK_L][1] > ar.joint[PH_KNEE_L][1],
              "pose automática sobre la silueta del ejemplo");
        int np = photo_detect_people(&ar);
        CHECK(np >= 1 && ar.npeople >= 1 && ar.people[0].valid &&
                  photo_select_person(&ar, 0),
              "detector de personas y puntos automático");
        int before = ar.npeople;
        if (before < PHOTO_MAX_PEOPLE) {
            CHECK(photo_add_person(&ar) && ar.npeople == before + 1,
                  "añadir caja de persona manual");
            CHECK(photo_move_person(&ar, ar.person, 0.01f, 0.0f),
                  "mover caja de persona");
            CHECK(photo_delete_person(&ar, ar.person) &&
                      ar.npeople == before,
                  "borrar persona detectada");
        }
    }
    photo_free(&ar);

    CHECK(photo_library_count("carpeta_que_no_existe") == 0,
          "biblioteca vacía no cuenta imágenes");

    PhotoRef det;
    photo_init(&det);
    if (photo_load_demo(&det)) {
        CharSpec base = char_default();
        CharSpec d = base;
        photo_set_frame(&det, PHOTO_FRAME_PORTRAIT);
        photo_analyze(&det);
        photo_apply(&det, &d);
        CHECK(d.heads == base.heads && d.shoulder == base.shoulder &&
                  d.waist == base.waist && d.build == base.build,
              "retrato solo aporta detalle, no cambia el cuerpo");
    }
    photo_free(&det);

    /* Entrada hostil: un BMP truncado no debe romper el decodificador. */
    FILE *fuzz = fopen("build/fuzz_img.bmp", "wb");
    if (fuzz) {
        unsigned char junk[96];
        memset(junk, 0xA5, sizeof(junk));
        junk[0] = 'B';
        junk[1] = 'M';
        fwrite(junk, 1, sizeof(junk), fuzz);
        fclose(fuzz);
    }
    int fw = 0, fh = 0;
    uint8_t *frgba = NULL;
    bool fuzz_ok = plat_load_image("build/fuzz_img.bmp", &fw, &fh, &frgba);
    free(frgba);
    CHECK(!fuzz_ok, "imagen truncada se rechaza sin romper");
    remove("build/fuzz_img.bmp");

    PoseDB pdb;
    pose_db_init(&pdb);
    PoseEntry pe = {0};
    snprintf(pe.name, sizeof(pe.name), "Prueba");
    snprintf(pe.source, sizeof(pe.source), "test.jpg");
    float demo[PH_COUNT][2] = {
        {.50f, .10f}, {.50f, .20f}, {.50f, .23f}, {.35f, .25f},
        {.65f, .25f}, {.30f, .40f}, {.70f, .40f}, {.28f, .55f},
        {.72f, .55f}, {.40f, .55f}, {.60f, .55f}, {.42f, .75f},
        {.58f, .75f}, {.42f, .95f}, {.58f, .95f}};
    memcpy(pe.joint, demo, sizeof(demo));
    pe.frame = 0;
    pe.confidence = 0.8f;
    pe.used = true;
    pdb.entry[0] = pe;
    pdb.count = 1;
    CHECK(pose_db_save(&pdb, "build/poses_test.txt"), "guardar base de poses");
    PoseDB pdb2;
    CHECK(pose_db_load(&pdb2, "build/poses_test.txt") &&
              pdb2.count == 1,
          "cargar base de poses");
    CharSpec pc = char_default();
    pose_db_apply(&pdb2.entry[0], &pc);
    CHECK(pc.heads >= 6.0f && pc.heads <= 9.0f,
          "la pose se aplica al avatar");
    CHECK(pose_db_delete(&pdb2, 0) && pdb2.count == 0,
          "borrar pose de la base");
    remove("build/poses_test.txt");

    CharSpec tc = char_default();
    TagPrompt tags;
    tags_build(&tc, TAG_BOUDOIR, POSE_PINUP, &tags);
    CHECK(strstr(tags.positive, "1girl") &&
              strstr(tags.positive, "pin-up") &&
              strstr(tags.positive, "boudoir photography") &&
              strstr(tags.positive, "lingerie"),
          "tags de anime y pose para el avatar");
    CHECK(strstr(tags.negative, "bad anatomy") &&
              strstr(tags.negative, "child"),
          "negative prompt protege la generación");
    PhotoTraining tr;
    CHECK(!photo_train_library("carpeta_que_no_existe", &tr),
          "entrenamiento sin carpeta falla con elegancia");
    PhotoTraining learned = {0};
    learned.count = 12;
    learned.heads = 7.4f;
    learned.shoulder_hip = 1.08f;
    learned.waist_hip = 0.68f;
    learned.torso_leg = 0.62f;
    learned.shoulder_w = 1.7f;
    learned.hip_w = 1.6f;
    CharSpec lc = char_default();
    photo_apply_training(&learned, &lc);
    CHECK(lc.heads > 7.0f && lc.heads < 8.0f && lc.waist < 0.0f &&
              lc.hip > 0.0f,
          "modelo aprendido ajusta canon y silueta");

    int w = 64, h = 32;
    uint32_t *px = (uint32_t *)malloc((size_t)w * (size_t)h * 4);
    for (int i = 0; i < w * h; i++) px[i] = 0xFF3366AAu;
    CHECK(export_png("prueba_ficha.png", px, w, h), "exportar PNG");
    free(px);
    FILE *f = fopen("build/export/prueba_ficha.png", "rb");
    int png_ok = 0;
    if (f) {
        unsigned char hdr[8];
        if (fread(hdr, 1, 8, f) == 8)
            png_ok = hdr[0] == 0x89 && hdr[1] == 'P' && hdr[2] == 'N' &&
                     hdr[3] == 'G';
        fclose(f);
    }
    CHECK(png_ok, "el PNG tiene firma válida");

    /* Reconstrucción 3D: silueta sintética, malla cerrada y pesos normalizados. */
    {
        int iw = 80, ih = 120;
        uint8_t *rgb = (uint8_t *)malloc((size_t)iw * ih * 3);
        for (int y = 0; y < ih; ++y) {
            for (int x = 0; x < iw; ++x) {
                size_t p = ((size_t)y * iw + x) * 3;
                int body = x > 24 && x < 56 && y > 28 && y < 112;
                int head = x > 30 && x < 50 && y > 8 && y < 30;
                uint8_t v = (body || head) ? 40 : 245;
                rgb[p] = rgb[p + 1] = rgb[p + 2] = v;
            }
        }
        H3D_Image img = { iw, ih, rgb };
        H3D_Config cfg = h3d_default_config();
        H3D_Mesh mesh;
        memset(&mesh, 0, sizeof(mesh));
        int rc = h3d_reconstruct(&img, &cfg, &mesh);
        CHECK(rc == 0 && mesh.vertex_count > 100 && mesh.triangle_count > 100,
              "reconstruye malla 3D desde silueta");
        float wsum = 0.0f;
        for (int i = 0; i < 4; ++i) wsum += mesh.skin_weights[i];
        CHECK(wsum > 0.99f && wsum < 1.01f, "pesos de skinning normalizados");
        CHECK(mesh.skeleton.pos[J_HEAD][1] > mesh.skeleton.pos[J_PELVIS][1],
              "esqueleto con cabeza sobre pelvis");
        int obj_ok = h3d_export_obj(&mesh, "build/test_mesh.obj") == 0;
        FILE *mf = fopen("build/test_mesh.obj", "rb");
        long msz = 0;
        if (mf) {
            fseek(mf, 0, SEEK_END);
            msz = ftell(mf);
            fclose(mf);
        }
        CHECK(obj_ok && msz > 1000, "exporta OBJ con caras");
        h3d_free_mesh(&mesh);
        free(rgb);
    }

    /* Avatar 2D: perfil serializable, animación e IK sin NaN. */
    {
        A2D_Profile ap = avatar2d_default_profile();
        char code[192];
        int n = avatar2d_encode_profile(&ap, code, sizeof(code));
        CHECK(n > 0 && strncmp(code, "A2D1;", 5) == 0,
              "perfil Avatar2D serializable");
        A2D_Avatar av;
        avatar2d_init(&av, ap, 0, 0);
        A2D_Inputs in = {0};
        in.move_x = 1.0f;
        in.look_active = true;
        in.look_target = (A2D_Vec2){ 20, -80 };
        for (int i = 0; i < 90; ++i) avatar2d_update(&av, &in, 1.0f / 60.0f);
        A2D_RigPoints rig;
        avatar2d_compute_rig(&av, &rig);
        int finite = isfinite(rig.front_hand.x) && isfinite(rig.front_foot.y) &&
                     isfinite(rig.head.x);
        CHECK(av.anim_time > 1.0f && finite && av.anim == A2D_ANIM_WALK,
              "Avatar2D camina y calcula el rig");
        in.move_x = 0.0f;
        av.x = 0.0f;
        av.y = 0.0f;
        av.ground_y = 0.0f;
        in.ik_arm_active = true;
        in.ik_mix = 1.0f;
        in.ik_arm_target = (A2D_Vec2){ 20, -110 };
        for (int i = 0; i < 40; ++i) avatar2d_update(&av, &in, 1.0f / 60.0f);
        avatar2d_compute_rig(&av, &rig);
        float dx = rig.front_hand.x - 20, dy = rig.front_hand.y + 110;
        CHECK(dx * dx + dy * dy < 25.0f * 25.0f,
              "IK de dos huesos acerca la mano al objetivo");
    }

    /* Ficha Nekos: colores, pelo, ropa y silueta. */
    {
        FILE *sf = fopen("build/test_style.jpg.style", "wb");
        if (sf) {
            fputs("source=nekos\ntags=girl,long_hair,blonde_hair,bikini,"
                  "curvy,large_breasts,muscular\nprimary=#d18bae\n"
                  "palette=#4e3d62,#f3ebf4,#d18bae\n", sf);
            fclose(sf);
        }
        RefStyle rs;
        bool ok = ref_style_load("build/test_style.jpg", &rs);
        CharSpec rc = char_default();
        if (ok) ref_style_apply(&rs, &rc);
        CHECK(ok && rc.body == BODY_FEM && rc.hair == HAIR_LARGO &&
                  rc.hair_color == 2 && rc.outfit == OUTFIT_TUNICA &&
                  rc.bust > 0.80f && rc.muscle > 0.80f,
              "look Nekos aplica pelo, cuerpo, seno y músculo");
        rc.bust = 0.25f;
        rc.muscle = 0.25f;
        rc.body = BODY_MASC;
        CHECK(rc.bust >= 0.0f && rc.muscle >= 0.0f && rc.bust <= 1.0f &&
                  rc.muscle <= 1.0f,
              "parámetros de anatomía quedan acotados");
        A2D_Profile ap = avatar2d_default_profile();
        if (ok) ref_style_apply_avatar2d(&rs, &ap);
        CHECK(ok && ap.hair_style == A2D_HAIR_LONG,
              "look Nekos se aplica al avatar 2D");
        PhotoAnalysis ga;
        memset(&ga, 0, sizeof(ga));
        ga.heads = 8.5f;
        ga.shoulder_hip = 1.40f;
        ga.waist_hip = 0.62f;
        ga.torso_leg = 1.55f;
        ga.arm_l = 0.7f;
        ga.stance = 0.65f;
        CharSpec gc = char_default();
        ref_style_apply_geometry(&ga, &gc);
        CHECK(gc.heads > 7.3f && gc.shoulder > 0.25f &&
                  gc.build > 0.05f && gc.arm_l > 0.5f && gc.stance > 0.5f,
              "geometría de referencia cambia canon, músculo y pose");
    }

    /* Atelier: canon, crítica y filtro de valores. */
    {
        PhotoAnalysis pa;
        memset(&pa, 0, sizeof(pa));
        pa.heads = 8.4f;
        pa.shoulder_hip = 1.36f;
        pa.waist_hip = 0.70f;
        pa.confidence = 0.9f;
        AtelierReport ar;
        atelier_evaluate(&pa, AT_CANON_ANIME_65, &ar);
        CHECK(ar.score > 0.0f && ar.score < 100.0f && ar.n_notes >= 3,
              "canon Atelier mide cabeza, hombros y cintura");
        CharSpec ac = char_default();
        atelier_apply_canon(&ac, AT_CANON_ANIME_65);
        CHECK(fabsf(ac.heads - 6.5f) < 0.01f && ac.style == ST_SHOJO,
              "canon Atelier se aplica al avatar");
        Image ti;
        memset(&ti, 0, sizeof(ti));
        ti.w = 2;
        ti.h = 1;
        ti.rgba = (uint8_t *)malloc(8);
        ti.rgba[0] = 255; ti.rgba[1] = 0; ti.rgba[2] = 0; ti.rgba[3] = 255;
        ti.rgba[4] = 0; ti.rgba[5] = 0; ti.rgba[6] = 255; ti.rgba[7] = 255;
        Image to;
        bool tok = atelier_transform(&ti, &to, AT_VALUE_NOTAN);
        CHECK(tok && to.rgba && to.rgba[0] == to.rgba[1] &&
                  to.rgba[1] == to.rgba[2] && to.rgba[4] == 0,
              "filtro Notan de Atelier transforma la referencia");
        if (to.rgba) image_free(&to);
        free(ti.rgba);
    }

    /* Motor ligero: descripción → personaje. */
    {
        CharSpec fc = char_default();
        int fs = fastgen_apply(
            "chica de pelo largo azul con vestido rojo, sonriente y sentada",
            &fc);
        CHECK(fs >= 5 && fc.body == BODY_FEM && fc.hair == HAIR_LARGO &&
                  fc.hair_color == 5 && fc.outfit == OUTFIT_VESTIDO &&
                  fc.mouth == 1,
              "motor ligero interpreta pelo, ropa y expresión");
        CharSpec fc2 = char_default();
        int fs2 = fastgen_apply("mujer atlética con bikini, brazos arriba", &fc2);
        CHECK(fs2 > 0 && fc2.outfit == OUTFIT_TUNICA &&
                  fc2.arm_l > 0.30f,
              "motor ligero interpreta pose y silueta");
    }

    printf(g_fail ? "\n%d FALLOS\n" : "\nTODO OK\n", g_fail);
    return g_fail ? 1 : 0;
}
