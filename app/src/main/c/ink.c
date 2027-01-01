/**
 * @file ink.c
 * @brief Implementación del entintado y la trama.
 */
#include "ink.h"

#include <math.h>

#define PI 3.14159265f

static void seg(Ui *u, float x0, float y0, float x1, float y1, float w0,
                float w1, uint32_t col) {
    float dx = x1 - x0, dy = y1 - y0;
    float len = sqrtf(dx * dx + dy * dy);
    if (len < 1e-4f) return;
    float nx = -dy / len, ny = dx / len;
    ui_quad(u, x0 + nx * w0 * 0.5f, y0 + ny * w0 * 0.5f, x1 + nx * w1 * 0.5f,
            y1 + ny * w1 * 0.5f, x1 - nx * w1 * 0.5f, y1 - ny * w1 * 0.5f,
            x0 - nx * w0 * 0.5f, y0 - ny * w0 * 0.5f, col);
    if (w0 > 0.6f) ui_circle(u, x0, y0, w0 * 0.5f, col);
    if (w1 > 0.6f) ui_circle(u, x1, y1, w1 * 0.5f, col);
}

void ink_stroke(Ui *u, const float *xy, int n, float w, uint32_t col) {
    if (!xy || n < 2) return;
    for (int i = 0; i + 1 < n; i++)
        seg(u, xy[i * 2], xy[i * 2 + 1], xy[(i + 1) * 2],
            xy[(i + 1) * 2 + 1], w, w, col);
}

void ink_taper(Ui *u, const float *xy, int n, float w0, float w1,
               uint32_t col) {
    if (!xy || n < 2) return;
    for (int i = 0; i + 1 < n; i++) {
        float t0 = (float)i / (float)(n - 1);
        float t1 = (float)(i + 1) / (float)(n - 1);
        seg(u, xy[i * 2], xy[i * 2 + 1], xy[(i + 1) * 2],
            xy[(i + 1) * 2 + 1], w0 + (w1 - w0) * t0,
            w0 + (w1 - w0) * t1, col);
    }
}

static void catmull(const float *xy, int n, int steps, float *out, int max,
                    int *nout, int closed) {
    int count = 0;
    int segs = closed ? n : n - 1;
    for (int i = 0; i < segs; i++) {
        int i0 = closed ? (i - 1 + n) % n : (i > 0 ? i - 1 : 0);
        int i1 = i;
        int i2 = closed ? (i + 1) % n : i + 1;
        int i3 = closed ? (i + 2) % n : (i + 2 < n ? i + 2 : n - 1);
        float x0 = xy[i0 * 2], y0 = xy[i0 * 2 + 1];
        float x1 = xy[i1 * 2], y1 = xy[i1 * 2 + 1];
        float x2 = xy[i2 * 2], y2 = xy[i2 * 2 + 1];
        float x3 = xy[i3 * 2], y3 = xy[i3 * 2 + 1];
        int last = (i == segs - 1) && !closed;
        for (int s = 0; s < steps; s++) {
            float t = (float)s / (float)steps;
            if (count * 2 + 1 >= max) break;
            float t2 = t * t, t3 = t2 * t;
            float a = -0.5f * t3 + t2 - 0.5f * t;
            float b = 1.5f * t3 - 2.5f * t2 + 1.0f;
            float c = -1.5f * t3 + 2.0f * t2 + 0.5f * t;
            float d = 0.5f * t3 - 0.5f * t2;
            out[count * 2] = a * x0 + b * x1 + c * x2 + d * x3;
            out[count * 2 + 1] = a * y0 + b * y1 + c * y2 + d * y3;
            count++;
            if (last && s == steps - 1) break;
        }
    }
    if (!closed && count * 2 + 1 < max) {
        out[count * 2] = xy[(n - 1) * 2];
        out[count * 2 + 1] = xy[(n - 1) * 2 + 1];
        count++;
    }
    *nout = count;
}

void ink_curve(Ui *u, const float *xy, int n, int steps, float w0, float w1,
               uint32_t col) {
    if (!xy || n < 2) return;
    float pts[1024];
    int np = 0;
    if (steps < 2) steps = 2;
    if (steps > 16) steps = 16;
    catmull(xy, n, steps, pts, 1024, &np, 0);
    if (np < 2) return;
    ink_taper(u, pts, np, w0, w1, col);
}

void ink_curve_closed(Ui *u, const float *xy, int n, int steps, float w,
                      uint32_t col) {
    if (!xy || n < 3) return;
    float pts[1200];
    int np = 0;
    if (steps < 2) steps = 2;
    if (steps > 16) steps = 16;
    catmull(xy, n, steps, pts, 1200, &np, 1);
    if (np < 2) return;
    ink_stroke(u, pts, np, w, col);
}

void ink_hatch(Ui *u, UiRect r, float gap, float angle, float w,
               uint32_t col) {
    if (gap < 1.0f) gap = 1.0f;
    float dx = cosf(angle), dy = sinf(angle);
    if (fabsf(dx) < 1e-4f) dx = 1e-4f;
    /* Recorre la caja en el eje perpendicular al trazo. */
    float span = fabsf(r.w * dy) + fabsf(r.h * dx);
    float total = r.w + r.h + span;
    for (float s = -span; s < total; s += gap) {
        float x = r.x + s * (dy < 0 ? -dy : dy) * 0.0f;
        (void)x;
        /* Punto de partida sobre el borde superior/izquierdo. */
        float px = r.x + s;
        float py = r.y;
        /* Intersección genérica: línea (px,py)+t*(dx,dy) recortada al rect. */
        float t0 = -1e9f, t1 = 1e9f;
        if (fabsf(dx) > 1e-6f) {
            float ta = (r.x - px) / dx, tb = (r.x + r.w - px) / dx;
            if (ta > tb) {
                float tmp = ta;
                ta = tb;
                tb = tmp;
            }
            if (ta > t0) t0 = ta;
            if (tb < t1) t1 = tb;
        } else if (px < r.x || px > r.x + r.w) {
            continue;
        }
        if (fabsf(dy) > 1e-6f) {
            float ta = (r.y - py) / dy, tb = (r.y + r.h - py) / dy;
            if (ta > tb) {
                float tmp = ta;
                ta = tb;
                tb = tmp;
            }
            if (ta > t0) t0 = ta;
            if (tb < t1) t1 = tb;
        }
        if (t0 < t1 && t1 > 0.0f) {
            if (t0 < 0.0f) t0 = 0.0f;
            seg(u, px + dx * t0, py + dy * t0, px + dx * t1, py + dy * t1, w, w,
                col);
        }
    }
}

void ink_dot(Ui *u, float x, float y, float r, uint32_t col) {
    ui_circle(u, x, y, r, col);
}

void ink_halftone(Ui *u, const float *xy, int n, float step, float r,
                  uint32_t col) {
    if (!xy || n < 3) return;
    float minx = xy[0], maxx = xy[0], miny = xy[1], maxy = xy[1];
    for (int i = 1; i < n; i++) {
        float x = xy[i * 2], y = xy[i * 2 + 1];
        if (x < minx) minx = x;
        if (x > maxx) maxx = x;
        if (y < miny) miny = y;
        if (y > maxy) maxy = y;
    }
    if (step < 2.0f) step = 2.0f;
    int row = 0;
    for (float y = miny; y <= maxy; y += step * 0.86f, row++) {
        float off = (row & 1) ? step * 0.5f : 0.0f;
        for (float x = minx + off; x <= maxx; x += step) {
            int inside = 0;
            for (int i = 0, j = n - 1; i < n; j = i++) {
                float xi = xy[i * 2], yi = xy[i * 2 + 1];
                float xj = xy[j * 2], yj = xy[j * 2 + 1];
                if (((yi > y) != (yj > y)) &&
                    (x < (xj - xi) * (y - yi) / (yj - yi) + xi))
                    inside = !inside;
            }
            if (inside) ui_circle(u, x, y + (row & 1) * 0.0f, r, col);
        }
    }
}
