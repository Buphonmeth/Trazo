#include "trazo_auto_landmarks.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static void rect(uint8_t *m, int w, int x0, int y0, int x1, int y1) {
    for (int y = y0; y <= y1; ++y)
        for (int x = x0; x <= x1; ++x)
            if (x >= 0 && x < w) m[(size_t)y * (size_t)w + (size_t)x] = 255;
}

static void body(uint8_t *m, int w, int arms) {
    /* cabeza, cuello, torso, caderas y dos piernas */
    for (int y = 20; y < 72; ++y)
        for (int x = 86; x < 154; ++x)
            if (((x - 120) * (x - 120)) / (34.0 * 34.0) +
                ((y - 46) * (y - 46)) / (26.0 * 26.0) <= 1.0)
                m[(size_t)y * (size_t)w + (size_t)x] = 255;
    rect(m, w, 108, 70, 132, 96);
    rect(m, w, 80, 96, 160, 230);
    rect(m, w, 72, 230, 168, 260);
    rect(m, w, 86, 260, 108, 460);
    rect(m, w, 132, 260, 154, 460);
    if (arms) {
        rect(m, w, 54, 116, 72, 240);
        rect(m, w, 168, 116, 186, 240);
    }
    /* ruido suelto para comprobar el filtro de componente mayor */
    rect(m, w, 2, 2, 8, 8);
}

int main(void) {
    const int w = 240, h = 480;
    uint8_t *m = (uint8_t *)calloc((size_t)w * h, 1);
    for (int arms = 0; arms <= 1; ++arms) {
        memset(m, 0, (size_t)w * h);
        body(m, w, arms);
        float pts[MOTOR_T3_NJOINTS * 2];
        TrazoAutoLandmarksInfo info;
        int ok = trazo_auto_detect_landmarks(m, w, h, pts, &info);
        printf("AUTO_TEST arms=%d ok=%d top=%d bot=%d neck=%d sh=%d crotch=%d split=%d armrows=%d\n",
               arms, ok, info.y_top, info.y_bot, info.y_neck, info.y_shoulder,
               info.y_crotch, info.legs_split_found, info.arms_split_rows);
        if (!ok) { free(m); return 1; }
        int bad = 0;
        for (int j = 0; j < MOTOR_T3_NJOINTS; ++j) {
            float x = pts[j * 2], y = pts[j * 2 + 1];
            if (!(x >= 0 && x < w && y >= 0 && y < h)) bad++;
            printf("  j%02d=(%.1f,%.1f)\n", j, (double)x, (double)y);
        }
        printf("AUTO_TEST_INVALID=%d\n", bad);
        if (bad) { free(m); return 2; }
    }
    free(m);
    printf("AUTO_TEST_PASS\n");
    return 0;
}
