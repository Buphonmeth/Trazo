/**
 * @file main_win32.c
 * @brief Entrada de Windows: ventana, DPI, bucle y presentación del búfer.
 *
 * La app dibuja con el rasterizador software y este archivo copia el búfer
 * BGRA a la ventana con `StretchDIBits`, de modo que la pantalla y las fichas
 * exportadas comparten píxeles.
 */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "app.h"
#include "gfx.h"
#include "platform.h"
#include "screens.h"
#include "motor_t3.h"
#include "motor_reticula.h"
#include "motor_medida_triangulos.h"
#include "motor_inferencia_morfos.h"
#include "motor_ajuste_silueta.h"
#include "motor_pose_bench.h"
#include "motor_refina_pose.h"
#include "motor_registro_reticula.h"

static App *g_app;
static HWND g_hwnd;
static int g_w = 1520, g_h = 1000;
static bool g_running = true;
static float g_dens = 1.0f;

typedef void *DPI_CTX;
typedef DPI_CTX(WINAPI *SetCtxFn)(DPI_CTX);
typedef UINT(WINAPI *GetDpiFn)(HWND);

static void enable_dpi_awareness(void) {
    HMODULE user32 = GetModuleHandleA("user32.dll");
    if (!user32) return;
    SetCtxFn f = (SetCtxFn)(void *)GetProcAddress(user32,
                                                 "SetProcessDpiAwarenessContext");
    if (f) {
        if (f((DPI_CTX)(intptr_t)-4)) return;
        if (f((DPI_CTX)(intptr_t)-3)) return;
    }
    SetProcessDPIAware();
}

static float density_of(HWND h) {
    HMODULE user32 = GetModuleHandleA("user32.dll");
    if (user32) {
        GetDpiFn f = (GetDpiFn)(void *)GetProcAddress(user32, "GetDpiForWindow");
        if (f) {
            UINT dpi = f(h);
            if (dpi >= 96) return (float)dpi / 96.0f;
        }
    }
    return 1.0f;
}

/* Pantallas que animan su figura con a->now y deben seguir recibiendo
 * fotogramas. El resto sólo se redibuja con entrada del usuario, mientras
 * hay una animación de estado (splash, toast, espera, exportación) o en el
 * latido lento de estado de fondo. */
static bool app_busy_animation(const App *a) {
    if (!a) return false;
    if (!a->splash_done || a->ai_waiting || a->onnx_waiting ||
        a->refs_busy || a->mesh_spin || a->export_now ||
        a->toast_t > 0.0f || a->sheet_t > 0.0f || a->atelier_timer_run)
        return true;
    switch (a->screen) {
        case SC_STUDIO:
        case SC_AI:
        case SC_DIVERSITY:
        case SC_GALLERY:
        case SC_METHOD:
        case SC_REVIEW:
        case SC_AVATAR2D:
            return true;
        default:
            return false;
    }
}

static void resize_app(void) {
    RECT rc;
    GetClientRect(g_hwnd, &rc);
    g_w = rc.right > 0 ? rc.right : 1280;
    g_h = rc.bottom > 0 ? rc.bottom : 860;
    g_dens = density_of(g_hwnd);
    if (g_app) app_resize(g_app, g_w, g_h, g_dens);
}

static LRESULT CALLBACK wnd_proc(HWND h, UINT msg, WPARAM wp, LPARAM lp) {
    switch (msg) {
        case WM_SIZE:
        case WM_DPICHANGED:
            resize_app();
            return 0;
        case WM_MOUSEMOVE:
            if (g_app)
                app_input_move(g_app, (float)(short)LOWORD(lp),
                               (float)(short)HIWORD(lp));
            return 0;
        case WM_LBUTTONDOWN:
            SetCapture(h);
            if (g_app)
                app_input_down(g_app, (float)(short)LOWORD(lp),
                               (float)(short)HIWORD(lp));
            return 0;
        case WM_LBUTTONUP:
            ReleaseCapture();
            if (g_app)
                app_input_up(g_app, (float)(short)LOWORD(lp),
                             (float)(short)HIWORD(lp));
            return 0;
        case WM_MOUSEWHEEL:
            if (g_app)
                app_input_wheel(g_app,
                                -(float)GET_WHEEL_DELTA_WPARAM(wp) / 120.0f *
                                    48.0f);
            return 0;
        case WM_CHAR:
            if (g_app) app_char(g_app, (int)wp);
            return 0;
        case WM_KEYDOWN: {
            int key = (int)wp;
            if (key == VK_ESCAPE) key = 27;
            else if (key >= 'A' && key <= 'Z') key = key - 'A' + 'a';
            if (g_app) app_key(g_app, key);
            return 0;
        }
        case WM_SYSKEYDOWN:
            if (wp == VK_MENU && g_app) {
                app_key(g_app, 18);
                return 0;
            }
            break;
        case WM_CLOSE:
            g_running = false;
            return 0;
        case WM_ERASEBKGND:
            return 1;
        case WM_PAINT:
            ValidateRect(h, NULL);
            return 0;
        case WM_DESTROY:
            PostQuitMessage(0);
            return 0;
        default:
            break;
    }
    return DefWindowProcA(h, msg, wp, lp);
}

static void present(void) {
    int pw = 0, ph = 0;
    const uint32_t *px = gfx_soft_pixels(&pw, &ph);
    if (!px || pw <= 0 || ph <= 0) return;
    HDC dc = GetDC(g_hwnd);
    BITMAPINFO bi;
    memset(&bi, 0, sizeof(bi));
    bi.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    bi.bmiHeader.biWidth = pw;
    bi.bmiHeader.biHeight = -ph;
    bi.bmiHeader.biPlanes = 1;
    bi.bmiHeader.biBitCount = 32;
    bi.bmiHeader.biCompression = BI_RGB;
    StretchDIBits(dc, 0, 0, g_w, g_h, 0, 0, pw, ph, px, &bi, DIB_RGB_COLORS,
                  SRCCOPY);
    ReleaseDC(g_hwnd, dc);
}

int WINAPI WinMain(HINSTANCE inst, HINSTANCE prev, LPSTR cmd, int show) {
    (void)prev;
    (void)cmd;
    enable_dpi_awareness();
    /* La app debe cargar sus recursos aunque se lance desde dist o el Explorador:
     * fijar el cwd en la raíz del proyecto (dist\..), donde están assets/ y docs/. */
    {
        char exe[MAX_PATH];
        DWORD n = GetModuleFileNameA(NULL, exe, (DWORD)sizeof(exe));
        if (n > 0 && n < (DWORD)sizeof(exe)) {
            char *slash = strrchr(exe, '\\');
            if (slash) {
                *slash = '\0';
                char root[MAX_PATH + 8];
                snprintf(root, sizeof(root), "%s\\..", exe);
                SetCurrentDirectoryA(root);
            }
        }
    }
    bool selftest = getenv("TRAZO_SELFTEST") != NULL;
    bool auto_medir = getenv("TRAZO_APP_AUTO_FOTO") != NULL;
    /* Autotests de las piezas C. PENDIENTE: añadir aquí los de la inferencia
     * de desplazamientos 3D, dosis, rerender y rollback cuando existan; el de
     * medida por triángulo aún solo cubre el caso de identidad sintético. */
    if (selftest) {
        char ret_msg[512] = {0};
        /* Pieza 1+2: modelo, shape keys, skinning, proyección y pose/cámara. */
        if (!motor_t3_autotest("assets/models/motor/t3_modelo_motor_v1.bin"))
            printf("MOTOR_T3_FAIL\n");
        /* Banco sintético de pose: verdad de cámara/huesos/máscara y holdout. */
        if (!motor_pose_bench_autotest("assets/models/motor/t3_modelo_motor_v1.bin"))
            printf("MOTOR_POSE_BENCH_FAIL\n");
        /* Refinador de pose con correspondencias de contorno de la retícula. */
        if (!motor_refina_pose_autotest("assets/models/motor/t3_modelo_motor_v1.bin"))
            printf("MOTOR_REFINA_POSE_FAIL\n");
        /* Pieza 3: retícula observada, correspondencias y EDT. */
        if (!motor_reticula_autotest(ret_msg, (int)sizeof(ret_msg)))
            printf("MOTOR_RETICULA_FAIL %s\n", ret_msg);
        /* Pieza 4: medida por triángulo. No aplica cambios. */
        if (!motor_medida_triangulos_autotest("assets/models/motor/t3_modelo_motor_v1.bin"))
            printf("MOTOR_MEDIDA_TRIANGULOS_FAIL\n");
        /* CP4 acotado: inferencia de dos dosis de pierna; solo propuesta. */
        if (!motor_inferencia_morfos_autotest("assets/models/motor/t3_modelo_motor_v1.bin"))
            printf("MOTOR_INFERENCIA_MORFOS_FAIL\n");
        /* Ajuste residual de silueta: identidad, mejora y rollback. */
        if (!motor_ajuste_silueta_autotest("assets/models/motor/t3_modelo_motor_v1.bin"))
            printf("MOTOR_AJUSTE_SILUETA_FAIL\n");
        /* Registro anotado de la retícula conectado al modelo actual. */
        if (!motor_registro_reticula_autotest("assets/models/motor/t3_modelo_motor_v1.bin",
                                              "assets/models/motor/reticula_modelo_registro.bin"))
            printf("MOTOR_REGISTRO_RETICULA_FAIL\n");
        fflush(stdout);
    }

    WNDCLASSA wc;
    memset(&wc, 0, sizeof(wc));
    wc.style = CS_HREDRAW | CS_VREDRAW;
    wc.lpfnWndProc = wnd_proc;
    wc.hInstance = inst;
    wc.lpszClassName = "ATSWindow";
    wc.hCursor = LoadCursor(NULL, IDC_ARROW);
    wc.hbrBackground = (HBRUSH)GetStockObject(BLACK_BRUSH);
    wc.hIcon = LoadIconA(inst, MAKEINTRESOURCEA(1));
    if (!RegisterClassA(&wc)) return 1;

    RECT rc = {0, 0, 1520, 1000};
    AdjustWindowRect(&rc, WS_OVERLAPPEDWINDOW, FALSE);
    g_hwnd = CreateWindowA(wc.lpszClassName,
                           "Avatar Training Suite - Taller de personajes",
                           WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT,
                           rc.right - rc.left, rc.bottom - rc.top, NULL, NULL,
                           inst, NULL);
    if (!g_hwnd) return 1;
    ShowWindow(g_hwnd, (selftest || auto_medir) ? SW_HIDE : show);
    UpdateWindow(g_hwnd);
    resize_app();

    g_app = app_new();
    if (!g_app || !app_load(g_app)) {
        MessageBoxA(g_hwnd,
                    "No se pudo cargar Avatar Training Suite (¿falta assets/font.bin?).",
                    "Avatar Training Suite", MB_ICONERROR);
        return 1;
    }
    resize_app();
    gfx_set_clear_color(0x0C0E13FFu);
    if (auto_medir) {
        const char *img = getenv("TRAZO_APP_AUTO_FOTO");
        const char *joints = getenv("TRAZO_APP_AUTO_JOINTS");
        int ok = (img && img[0] && joints && joints[0])
                     ? scr_photo_auto_medir(g_app, img, joints) : 0;
        char result[1200];
        snprintf(result, sizeof(result),
                 "%s\\..\\docs\\references\\motor_proporciones\\t3_rgb_v2\\reticula_modelo_R1\\APP_AUTO_MEDIR.txt",
                 plat_exe_dir());
        FILE *f = fopen(result, "wb");
        if (f) {
            fprintf(f, "APP_AUTO_MEDIR_%s\nphoto=%s\njoints=%s\n", ok ? "OK" : "FAIL",
                    img ? img : "", joints ? joints : "");
            fclose(f);
        }
        printf("APP_AUTO_MEDIR_%s\n", ok ? "OK" : "FAIL");
        fflush(stdout);
        return ok ? 0 : 1;
    }

    double last = plat_now();
    double last_activity = last;
    double next_heartbeat = 0.0;
    int frames = 0;
    while (g_running) {
        MSG msg;
        bool had_msg = false;
        while (PeekMessageA(&msg, NULL, 0, 0, PM_REMOVE)) {
            had_msg = true;
            if (msg.message == WM_QUIT) {
                g_running = false;
                break;
            }
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }
        if (!g_running) break;
        double now = plat_now();
        if (had_msg) last_activity = now;
        bool busy = app_busy_animation(g_app);
        bool draw = selftest || busy || had_msg ||
                    (now - last_activity < 0.35) || (now >= next_heartbeat);
        if (!draw) {
            Sleep(8);
            continue;
        }
        float dt = (float)(now - last);
        last = now;
        if (dt > 0.25f) dt = 0.25f;

        app_update(g_app, dt);
        if (g_app->quit) {
            g_running = false;
            break;
        }
        gfx_begin(g_w, g_h);
        app_render(g_app);
        gfx_end();
        present();
        next_heartbeat = now + 0.5;
        if (selftest) {
            frames++;
            if (frames == 2) app_key(g_app, 112); /* F10: abre menú */
            if (frames == 3) app_key(g_app, 40);  /* flecha abajo */
            if (frames == 4) app_go(g_app, SC_PHOTO);
            if (frames == 5) app_key(g_app, 27);
            if (frames == 11) app_go(g_app, SC_GALLERY);
            if (frames == 14) app_go(g_app, SC_DIVERSITY);
            if (frames == 15) app_go(g_app, SC_LIBRARY);
            if (frames == 18) app_go(g_app, SC_METHOD);
            if (frames == 24) app_open_lesson(g_app, 2);
            if (frames == 30) app_go(g_app, SC_ABOUT);
            if (frames == 33) app_go(g_app, SC_3D);
            if (frames == 36) app_go(g_app, SC_STUDIO);
            if (frames == 37) { app_go(g_app, SC_MODULES); scr_modules_set_tab(0); }
            if (frames == 38) scr_modules_set_tab(1);
            if (frames == 39) scr_modules_set_tab(2);
            if (frames == 40) scr_modules_set_tab(3);
            if (frames == 41) scr_modules_set_tab(4);
            if (frames == 42) scr_modules_set_tab(5);
            if (frames == 44) app_request_sheet(g_app);
            if (frames >= 54) {
                printf("selftest OK: %d fotogramas, %dx%d, %.1f dp\n", frames,
                       g_w, g_h, (float)g_w / g_dens);
                fflush(stdout);
                break;
            }
        } else {
            Sleep(8);
        }
    }

    app_free(g_app);
    return 0;
}
