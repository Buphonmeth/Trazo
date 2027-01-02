#include "trazo_auto_landmarks.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void rect(uint8_t *m, int w, int x0, int y0, int x1, int y1) {
    for (int y = y0; y <= y1; ++y)
        for (int x = x0; x <= x1; ++x)
            if (x >= 0 && x < w) m[(size_t)y * (size_t)w + (size_t)x] = 255;
}

static void base_body(uint8_t *m, int w) {
    for (int y = 20; y < 72; ++y)
        for (int x = 120; x < 200; ++x)
            if (((x - 160) * (x - 160)) / (40.0 * 40.0) +
                ((y - 46) * (y - 46)) / (26.0 * 26.0) <= 1.0)
                m[(size_t)y * (size_t)w + (size_t)x] = 255;
    rect(m, w, 148, 70, 172, 96);
    rect(m, w, 120, 96, 200, 230);
    rect(m, w, 112, 230, 208, 260);
    rect(m, w, 130, 260, 150, 460);
    rect(m, w, 170, 260, 190, 460);
    rect(m, w, 2, 2, 8, 8);
}

static int run_case(const char *name, int w, int h, int arms, int raised,
                    int side, float sx, float sy, int expect_ok) {
    uint8_t *m = (uint8_t *)calloc((size_t)w * (size_t)h, 1);
    uint8_t *clean = (uint8_t *)calloc((size_t)w * (size_t)h, 1);
    if (!m || !clean) { free(m); free(clean); return 2; }
    base_body(m, w);
    if (arms == 1) rect(m, w, 200, 110, 319, 135); /* right T arm */
    if (arms == 2) rect(m, w, 0, 110, 120, 135);   /* left T arm */
    if (raised == 1) rect(m, w, 200, 20, 220, 110); /* right arm raised */
    trazo_clean_largest_component(m, w, h, clean);
    float ex = 0, ey = 0, wx = 0, wy = 0;
    int ok = trazo_track_single_arm_medial(
        clean, w, h, sx, sy, 160.0f, 71, 260, 439,
        side, &ex, &ey, &wx, &wy);
    printf("ARM_CASE %s ok=%d elbow=(%.1f,%.1f) wrist=(%.1f,%.1f)\n",
           name, ok, (double)ex, (double)ey, (double)wx, (double)wy);
    int pass = (ok == expect_ok);
    if (expect_ok && ok) {
        if (side > 0 && arms == 1 && (wx < 270.0f || wy < 105.0f || wy > 140.0f)) pass = 0;
        if (side < 0 && arms == 2 && (wx > 50.0f || wy < 105.0f || wy > 140.0f)) pass = 0;
        if (raised == 1 && (wy > 50.0f || wx < 195.0f || wx > 225.0f)) pass = 0;
    }
    free(m);
    free(clean);
    return pass ? 0 : 1;
}

static void detector_case(const char *name, int w, int h, int arms, int raised) {
    uint8_t *m = (uint8_t *)calloc((size_t)w * (size_t)h, 1);
    if (!m) return;
    base_body(m, w);
    if (arms == 1) rect(m, w, 200, 110, 319, 135);
    if (arms == 2) rect(m, w, 0, 110, 120, 135);
    if (arms == 3) {
        rect(m, w, 200, 110, 319, 135);
        rect(m, w, 0, 110, 120, 135);
    }
    if (raised == 1) rect(m, w, 200, 20, 220, 110);
    float pts[MOTOR_T3_NJOINTS * 2];
    TrazoAutoLandmarksInfo info;
    int ok = trazo_auto_detect_landmarks(m, w, h, pts, &info);
    printf("DETECTOR_CASE %s ok=%d elbowR=(%.1f,%.1f) elbowL=(%.1f,%.1f) "
           "wristR=(%.1f,%.1f) wristL=(%.1f,%.1f) shR=(%.1f,%.1f) shL=(%.1f,%.1f)\n",
           name, ok, (double)pts[5 * 2], (double)pts[5 * 2 + 1],
           (double)pts[6 * 2], (double)pts[6 * 2 + 1],
           (double)pts[7 * 2], (double)pts[7 * 2 + 1],
           (double)pts[8 * 2], (double)pts[8 * 2 + 1],
           (double)pts[3 * 2], (double)pts[3 * 2 + 1],
           (double)pts[4 * 2], (double)pts[4 * 2 + 1]);
    free(m);
}

int main(void) {
    int fails = 0;
    fails += run_case("T_right", 320, 480, 1, 0, +1, 200.0f, 105.0f, 1);
    fails += run_case("T_left",  320, 480, 2, 0, -1, 120.0f, 105.0f, 1);
    fails += run_case("raised_right", 320, 480, 0, 1, +1, 200.0f, 105.0f, 1);
    fails += run_case("no_arms", 320, 480, 0, 0, +1, 200.0f, 105.0f, 0);
    detector_case("T_right", 320, 480, 1, 0);
    detector_case("T_both", 320, 480, 3, 0);
    detector_case("raised_right", 320, 480, 0, 1);
    detector_case("no_arms", 320, 480, 0, 0);
    printf("ARM_TRACK_%s fails=%d\n", fails ? "FAIL" : "PASS", fails);
    return fails ? 1 : 0;
}
