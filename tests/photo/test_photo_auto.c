#include "photo.h"
#include "image.h"

#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc < 2) {
        printf("USO: test_photo_auto <imagen>\n");
        return 2;
    }
    PhotoRef p;
    memset(&p, 0, sizeof(p));
    photo_init(&p);
    p.frame = PHOTO_FRAME_FULL;
    if (!photo_load(&p, argv[1])) {
        printf("PHOTO_LOAD_FAIL %s\n", argv[1]);
        return 3;
    }
    int ok = photo_auto_joints(&p) ? 1 : 0;
    printf("PHOTO_AUTO ok=%d img=%dx%d\n", ok, p.img.w, p.img.h);
    if (!ok) {
        photo_free(&p);
        return 4;
    }
    int outside = 0;
    for (int j = 0; j < PH_COUNT; ++j) {
        float x = p.joint[j][0], y = p.joint[j][1];
        if (!(x >= 0.0f && x <= 1.0f && y >= 0.0f && y <= 1.0f)) outside++;
        printf("PHOTO_J %02d x=%.4f y=%.4f px=(%.1f,%.1f)\n", j, (double)x,
               (double)y, (double)(x * (float)p.img.w),
               (double)(y * (float)p.img.h));
    }
    printf("PHOTO_LR shoulders=%s hips=%s knees=%s ankles=%s elbows=%s wrists=%s\n",
           p.joint[3][0] < p.joint[4][0] ? "OK" : "INVERTED",
           p.joint[9][0] < p.joint[10][0] ? "OK" : "INVERTED",
           p.joint[11][0] < p.joint[12][0] ? "OK" : "INVERTED",
           p.joint[13][0] < p.joint[14][0] ? "OK" : "INVERTED",
           p.joint[5][0] < p.joint[6][0] ? "OK" : "INVERTED",
           p.joint[7][0] < p.joint[8][0] ? "OK" : "INVERTED");
    printf("PHOTO_OUTSIDE=%d\n", outside);
    photo_free(&p);
    return outside ? 5 : 0;
}
