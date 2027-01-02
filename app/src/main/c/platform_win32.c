/**
 * @file platform_win32.c
 * @brief Plataforma Windows: log, reloj, archivos, DPI y exportación.
 *
 * Los assets se buscan junto al ejecutable (`assets/`), de modo que el mismo
 * script de build puede copiarlos desde `app/src/main/assets`.
 * El personaje se guarda en `%APPDATA%\Trazo\personaje.txt`.
 */
#include "platform.h"

#define COBJMACROS
#include <windows.h>

#include <commdlg.h>
#include <objbase.h>
#include <shlobj.h>
#include <shellapi.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wincodec.h>

#include "image.h"

float plat_density = 1.0f;

static char g_dir[MAX_PATH];
static char g_pick_dir[MAX_PATH];
static char g_export[MAX_PATH];
static char g_root[MAX_PATH];

/** Raíz del workspace que contiene el repositorio privado real. El árbol
 * trazo/refs_privadas es un resto de ejecuciones antiguas y no debe usarse. */
static const char *private_refs_root(void) {
    return "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace";
}

static const char *repo_root(void) {
    if (g_root[0]) return g_root;
    char base[MAX_PATH];
    DWORD n = GetModuleFileNameA(NULL, base, sizeof(base));
    if (n > 0 && n < sizeof(base)) {
        char *slash = strrchr(base, '\\');
        if (slash) *slash = 0;
        for (int i = 0; i < 3; i++) {
            char probe[MAX_PATH];
            char refs[MAX_PATH];
            snprintf(probe, sizeof(probe), "%s\\tools\\refs_privadas.py",
                     base);
            snprintf(refs, sizeof(refs), "%s\\refs_privadas", base);
            if (GetFileAttributesA(probe) != INVALID_FILE_ATTRIBUTES &&
                GetFileAttributesA(refs) != INVALID_FILE_ATTRIBUTES) {
                snprintf(g_root, sizeof(g_root), "%s", base);
                return g_root;
            }
            slash = strrchr(base, '\\');
            if (!slash) break;
            *slash = 0;
        }
    }
    snprintf(g_root, sizeof(g_root), "%s",
             "C:\\Users\\Jesus\\Documents\\deepseek-harness\\"
             "default-workspace");
    return g_root;
}

void plat_log(const char *fmt, ...) {
    char buf[2048];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);
    OutputDebugStringA(buf);
    OutputDebugStringA("\n");
    fprintf(stderr, "%s\n", buf);
}

double plat_now(void) {
    static LARGE_INTEGER freq;
    static int init;
    LARGE_INTEGER t;
    if (!init) {
        QueryPerformanceFrequency(&freq);
        init = 1;
    }
    QueryPerformanceCounter(&t);
    return (double)t.QuadPart / (double)freq.QuadPart;
}

/** @brief Directorio del ejecutable (sin barra final). */
static void exe_dir(char *out, size_t cap) {
    GetModuleFileNameA(NULL, out, (DWORD)cap);
    char *slash = strrchr(out, '\\');
    if (slash) *slash = '\0';
}

const char *plat_exe_dir(void) {
    static char dir[MAX_PATH];
    static int ready = 0;
    if (!ready) { exe_dir(dir, sizeof(dir)); ready = 1; }
    return dir;
}

/** @brief Crea %APPDATA%\Trazo y guarda la ruta en `g_dir`. */
static void ensure_save_dir(void) {
    if (g_dir[0]) return;
    char base[MAX_PATH] = {0};
    if (!SUCCEEDED(SHGetFolderPathA(NULL, CSIDL_APPDATA, NULL, 0, base))) {
        const char *appdata = getenv("APPDATA");
        if (appdata) snprintf(base, sizeof(base), "%s", appdata);
    }
    snprintf(g_dir, sizeof(g_dir), "%s\\Trazo", base);
    CreateDirectoryA(g_dir, NULL);
}

static bool read_all(FILE *f, void **out, size_t *size) {
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (n <= 0) return false;
    void *buf = malloc((size_t)n + 1);
    if (!buf) return false;
    if (fread(buf, 1, (size_t)n, f) != (size_t)n) {
        free(buf);
        return false;
    }
    ((char *)buf)[(size_t)n] = 0;
    *out = buf;
    *size = (size_t)n;
    return true;
}

bool plat_asset(const char *name, void **out, size_t *size) {
    char path[MAX_PATH];
    char dir[MAX_PATH];
    exe_dir(dir, sizeof(dir));
    const char *candidates[4] = {
        "%s\\assets\\%s",
        "%s\\..\\assets\\%s",
        "%s\\app\\src\\main\\assets\\%s",
        "app\\src\\main\\assets\\%s",
    };
    FILE *f = NULL;
    for (int i = 0; i < 4 && !f; i++) {
        if (i == 3) {
            snprintf(path, sizeof(path), candidates[i], name);
        } else {
            snprintf(path, sizeof(path), candidates[i], dir, name);
        }
        f = fopen(path, "rb");
    }
    if (!f) return false;
    bool ok = read_all(f, out, size);
    fclose(f);
    return ok;
}

bool plat_save_read(const char *name, void **out, size_t *size) {
    ensure_save_dir();
    char path[MAX_PATH];
    snprintf(path, sizeof(path), "%s\\%s", g_dir, name);
    FILE *f = fopen(path, "rb");
    if (!f) return false;
    bool ok = read_all(f, out, size);
    fclose(f);
    return ok;
}

bool plat_save_write(const char *name, const void *data, size_t size) {
    ensure_save_dir();
    char path[MAX_PATH], tmp[MAX_PATH];
    snprintf(path, sizeof(path), "%s\\%s", g_dir, name);
    snprintf(tmp, sizeof(tmp), "%s.tmp", path);
    FILE *f = fopen(tmp, "wb");
    if (!f) return false;
    bool ok = fwrite(data, 1, size, f) == size;
    fclose(f);
    if (!ok) {
        DeleteFileA(tmp);
        return false;
    }
    if (!MoveFileExA(tmp, path, MOVEFILE_REPLACE_EXISTING)) {
        DeleteFileA(tmp);
        return false;
    }
    return true;
}

bool plat_export_file(const char *name, const void *data, size_t size) {
    char dir[MAX_PATH];
    exe_dir(dir, sizeof(dir));
    snprintf(g_export, sizeof(g_export), "%s\\%s", dir, name);
    FILE *f = fopen(g_export, "wb");
    if (!f) {
        snprintf(g_export, sizeof(g_export), "%s", name);
        f = fopen(g_export, "wb");
        if (!f) return false;
    }
    bool ok = fwrite(data, 1, size, f) == size;
    fclose(f);
    return ok;
}

const char *plat_export_path(void) { return g_export; }

/* --- Imágenes ------------------------------------------------------------ */

static IWICImagingFactory *g_wic;
static int g_wic_tried;

static IWICImagingFactory *wic_factory(void) {
    if (!g_wic_tried) {
        g_wic_tried = 1;
        CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
        CoCreateInstance(&CLSID_WICImagingFactory, NULL, CLSCTX_INPROC_SERVER,
                         &IID_IWICImagingFactory, (void **)&g_wic);
    }
    return g_wic;
}

static bool decode_wic(const char *path, int *w, int *h, uint8_t **rgba) {
    IWICImagingFactory *f = wic_factory();
    if (!f) return false;
    wchar_t wpath[MAX_PATH];
    if (MultiByteToWideChar(CP_ACP, 0, path, -1, wpath, MAX_PATH) <= 0)
        return false;
    IWICBitmapDecoder *dec = NULL;
    if (FAILED(IWICImagingFactory_CreateDecoderFromFilename(
            f, wpath, NULL, GENERIC_READ, WICDecodeMetadataCacheOnLoad, &dec)))
        return false;
    IWICBitmapFrameDecode *frame = NULL;
    if (FAILED(IWICBitmapDecoder_GetFrame(dec, 0, &frame))) {
        IWICBitmapDecoder_Release(dec);
        return false;
    }
    IWICFormatConverter *conv = NULL;
    if (FAILED(IWICImagingFactory_CreateFormatConverter(f, &conv))) {
        IWICBitmapFrameDecode_Release(frame);
        IWICBitmapDecoder_Release(dec);
        return false;
    }
    HRESULT hr = IWICFormatConverter_Initialize(
        conv, (IWICBitmapSource *)frame, &GUID_WICPixelFormat32bppRGBA,
        WICBitmapDitherTypeNone, NULL, 0.0, WICBitmapPaletteTypeCustom);
    UINT iw = 0, ih = 0;
    if (SUCCEEDED(hr))
        hr = IWICFormatConverter_GetSize(conv, &iw, &ih);
    if (SUCCEEDED(hr) && iw > 0 && ih > 0 && iw <= 8192 && ih <= 8192) {
        size_t stride = (size_t)iw * 4;
        uint8_t *px = (uint8_t *)malloc(stride * (size_t)ih);
        if (px && SUCCEEDED(IWICFormatConverter_CopyPixels(
                      conv, NULL, (UINT)stride, (UINT)(stride * ih), px))) {
            *w = (int)iw;
            *h = (int)ih;
            *rgba = px;
            hr = S_OK;
        } else {
            free(px);
            hr = E_FAIL;
        }
    } else {
        hr = E_FAIL;
    }
    IWICFormatConverter_Release(conv);
    IWICBitmapFrameDecode_Release(frame);
    IWICBitmapDecoder_Release(dec);
    return SUCCEEDED(hr);
}

static bool decode_bmp_file(const char *path, int *w, int *h, uint8_t **rgba) {
    FILE *fp = fopen(path, "rb");
    if (!fp) return false;
    fseek(fp, 0, SEEK_END);
    long n = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    if (n <= 0 || n > 64 * 1024 * 1024) {
        fclose(fp);
        return false;
    }
    uint8_t *buf = (uint8_t *)malloc((size_t)n);
    if (!buf) {
        fclose(fp);
        return false;
    }
    bool ok = fread(buf, 1, (size_t)n, fp) == (size_t)n;
    fclose(fp);
    Image img;
    ok = ok && image_bmp_decode(buf, (size_t)n, &img);
    free(buf);
    if (!ok) return false;
    *w = img.w;
    *h = img.h;
    *rgba = img.rgba;
    return true;
}

bool plat_load_image(const char *path, int *w, int *h, uint8_t **rgba) {
    if (!path || !w || !h || !rgba) return false;
    *w = *h = 0;
    *rgba = NULL;
    if (decode_wic(path, w, h, rgba)) return true;
    return decode_bmp_file(path, w, h, rgba);
}

static bool asset_path(const char *name, char *out, size_t cap) {
    char dir[MAX_PATH];
    exe_dir(dir, sizeof(dir));
    const char *candidates[4] = {
        "%s\\assets\\%s",
        "%s\\..\\assets\\%s",
        "%s\\app\\src\\main\\assets\\%s",
        "app\\src\\main\\assets\\%s",
    };
    for (int i = 0; i < 4; i++) {
        if (i == 3)
            snprintf(out, cap, candidates[i], name);
        else
            snprintf(out, cap, candidates[i], dir, name);
        FILE *f = fopen(out, "rb");
        if (f) {
            fclose(f);
            return true;
        }
    }
    return false;
}

bool plat_asset_image(const char *name, int *w, int *h, uint8_t **rgba) {
    char path[MAX_PATH];
    if (!asset_path(name, path, sizeof(path))) return false;
    return plat_load_image(path, w, h, rgba);
}

bool plat_pick_image(char *out_path, size_t cap) {
    char cwd[MAX_PATH]; DWORD cwd_n = GetCurrentDirectoryA(MAX_PATH, cwd);
    OPENFILENAMEA ofn;
    memset(&ofn, 0, sizeof(ofn));
    ofn.lStructSize = sizeof(ofn);
    ofn.hwndOwner = GetActiveWindow();
    ofn.lpstrFilter =
        "Imágenes o video (*.jpg;*.jpeg;*.png;*.bmp;*.mp4;*.mov;*.avi)\0*.jpg;*.jpeg;*.png;*.bmp;*.mp4;*.mov;*.avi\0"
        "Todos los archivos\0*.*\0";
    ofn.lpstrFile = out_path;
    ofn.nMaxFile = (DWORD)cap;
    ofn.lpstrInitialDir = g_pick_dir[0] ? g_pick_dir : NULL;
    ofn.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_HIDEREADONLY;
    out_path[0] = 0;
    BOOL ok = GetOpenFileNameA(&ofn);
    /* El diálogo común cambia el CWD del proceso al directorio elegido. La app
     * resuelve artefactos/estado relativos al proyecto: restaurar siempre. */
    if (cwd_n > 0 && cwd_n < MAX_PATH) SetCurrentDirectoryA(cwd);
    return ok != 0;
}

bool plat_pick_measure_file(char *out_path, size_t cap) {
    char cwd[MAX_PATH]; DWORD cwd_n = GetCurrentDirectoryA(MAX_PATH, cwd);
    OPENFILENAMEA ofn;
    memset(&ofn, 0, sizeof(ofn));
    ofn.lStructSize = sizeof(ofn);
    ofn.hwndOwner = GetActiveWindow();
    ofn.lpstrFilter =
        "Mediciones tomadas (*.json)\0*.json\0"
        "Todos los archivos\0*.*\0";
    ofn.lpstrFile = out_path;
    ofn.nMaxFile = (DWORD)cap;
    ofn.lpstrInitialDir = g_pick_dir[0] ? g_pick_dir : NULL;
    ofn.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_HIDEREADONLY;
    out_path[0] = 0;
    BOOL ok = GetOpenFileNameA(&ofn);
    if (cwd_n > 0 && cwd_n < MAX_PATH) SetCurrentDirectoryA(cwd);
    return ok != 0;
}

void plat_set_pick_dir(const char *dir) {
    g_pick_dir[0] = 0;
    if (dir && dir[0]) snprintf(g_pick_dir, sizeof(g_pick_dir), "%s", dir);
}

static int has_image_ext(const char *name) {
    const char *dot = strrchr(name, '.');
    if (!dot) return 0;
    return !_stricmp(dot, ".jpg") || !_stricmp(dot, ".jpeg") ||
           !_stricmp(dot, ".png") || !_stricmp(dot, ".bmp");
}

int plat_list_images(const char *dir, char out[][512], int max) {
    if (!dir || !dir[0] || max <= 0) return 0;
    char pattern[MAX_PATH];
    snprintf(pattern, sizeof(pattern), "%s\\*", dir);
    WIN32_FIND_DATAA fd;
    HANDLE h = FindFirstFileA(pattern, &fd);
    if (h == INVALID_HANDLE_VALUE) return 0;
    int n = 0;
    do {
        if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
        if (!has_image_ext(fd.cFileName)) continue;
        snprintf(out[n], 512, "%s\\%s", dir, fd.cFileName);
        n++;
    } while (n < max && FindNextFileA(h, &fd));
    FindClose(h);
    return n;
}

bool plat_open_file(const char *path) {
    if (!path || !path[0]) return false;
    /* Las URLs no se pueden comprobar con GetFileAttributes; los archivos y
     * carpetas sí. Si no existe, devolver false en vez de un éxito falso. */
    bool is_url = (strncmp(path, "http://", 7) == 0 ||
                   strncmp(path, "https://", 8) == 0);
    if (!is_url && GetFileAttributesA(path) == INVALID_FILE_ATTRIBUTES) return false;
    HINSTANCE r = ShellExecuteA(NULL, "open", path, NULL, NULL, SW_SHOWNORMAL);
    return (INT_PTR)r > 32;
}

bool plat_open_project_doc(const char *relative_path) {
    if (!relative_path || !relative_path[0]) return false;
    char exe[MAX_PATH], path[MAX_PATH * 2];
    exe_dir(exe, sizeof(exe));
    snprintf(path, sizeof(path), "%s\\..\\%s", exe, relative_path);
    if (plat_open_file(path)) return true;
    snprintf(path, sizeof(path), "%s\\..\\..\\%s", exe, relative_path);
    return plat_open_file(path);
}

bool plat_open_folder(const char *path) {
    if (!path || !path[0]) return false;
    DWORD attr = GetFileAttributesA(path);
    if (attr == INVALID_FILE_ATTRIBUTES || !(attr & FILE_ATTRIBUTE_DIRECTORY))
        return false;
    HINSTANCE r = ShellExecuteA(NULL, "open", path, NULL, NULL, SW_SHOWNORMAL);
    return (INT_PTR)r > 32;
}

bool plat_start_tool(const char *args) {
    if (!args || !args[0]) return false;
    const char *root =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace";
    const char *py =
        "C:\\Users\\Jesus\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\"
        "dependencies\\python\\python.exe";
    char script[512];
    const char *rest = "";
    snprintf(script, sizeof(script), "%s", args);
    char *sp = strchr(script, ' ');
    if (sp) {
        *sp = 0;
        rest = args + (sp - script) + 1;
    }
    char cmd[2048];
    snprintf(cmd, sizeof(cmd), "\"%s\" \"%s\\%s\" %s", py, root, script, rest);
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    memset(&si, 0, sizeof(si));
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESHOWWINDOW;
    si.wShowWindow = SW_HIDE;
    memset(&pi, 0, sizeof(pi));
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW, NULL,
                        root, &si, &pi))
        return false;
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return true;
}

bool plat_run_tool(const char *args) {
    if (!args || !args[0]) return false;
    const char *root =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace";
    const char *bins[3] = {
        "C:\\Users\\Jesus\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\"
        "dependencies\\python\\python.exe",
        "python.exe", "py.exe"};
    char cmd[2048];
    char script[512];
    const char *rest = "";
    snprintf(script, sizeof(script), "%s", args);
    char *sp = strchr(script, ' ');
    if (sp) {
        *sp = 0;
        rest = args + (sp - script) + 1;
    }
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    memset(&si, 0, sizeof(si));
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESHOWWINDOW;
    si.wShowWindow = SW_HIDE;
    for (int i = 0; i < 3; i++) {
        snprintf(cmd, sizeof(cmd), "\"%s\" \"%s\\%s\" %s", bins[i], root,
                 script, rest);
        memset(&pi, 0, sizeof(pi));
        if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE,
                            CREATE_NO_WINDOW, NULL, root, &si, &pi))
            continue;
        DWORD wait = WaitForSingleObject(pi.hProcess, 600000);
        DWORD code = 1;
        GetExitCodeProcess(pi.hProcess, &code);
        CloseHandle(pi.hThread);
        CloseHandle(pi.hProcess);
        if (wait == WAIT_OBJECT_0 && code == 0) return true;
    }
    return false;
}

bool plat_run_morph(float muscle, float bust, float hip) {
    const char *root =
        "C:\\Users\\Jesus\\Documents\\deepseek-harness\\default-workspace\\trazo";
    const char *blender =
        "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe";
    const char *result = "app\\src\\main\\assets\\anatomia\\morph_custom.bmp";
    char out[MAX_PATH];
    snprintf(out, sizeof(out), "%s\\%s", root, result);
    DeleteFileA(out);
    char cmd[2048];
    snprintf(cmd, sizeof(cmd),
             "\"%s\" --background --python \"%s\\tools\\blender_mpfb_morph.py\" "
             "-- --muscle %.3f --bust %.3f --hip %.3f",
             blender, root, (double)muscle, (double)bust, (double)hip);
    STARTUPINFOA si; PROCESS_INFORMATION pi;
    memset(&si, 0, sizeof(si)); si.cb = sizeof(si);
    si.dwFlags = STARTF_USESHOWWINDOW; si.wShowWindow = SW_HIDE;
    memset(&pi, 0, sizeof(pi));
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW, NULL,
                        root, &si, &pi))
        return false;
    DWORD wait = WaitForSingleObject(pi.hProcess, 240000);
    DWORD code = 1; GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    WIN32_FILE_ATTRIBUTE_DATA fad;
    return wait == WAIT_OBJECT_0 && code == 0 &&
           GetFileAttributesExA(out, GetFileExInfoStandard, &fad) != 0;
}

bool plat_run_refs_script(void) {
    const char *root = private_refs_root();
    char cmd[2048];
    const char *bins[4] = {
        "C:\\Users\\Jesus\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\"
        "dependencies\\python\\pythonw.exe",
        "pythonw.exe", "python.exe", "py.exe"};
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    memset(&si, 0, sizeof(si));
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESHOWWINDOW;
    si.wShowWindow = SW_HIDE;
    for (int i = 0; i < 4; i++) {
        snprintf(cmd, sizeof(cmd),
                 "\"%s\" \"%s\\trazo\\tools\\refs_privadas.py\" similar "
                 "--config \"%s\\refs_privadas\\busqueda.txt\" "
                 "--quiet --opaque",
                 bins[i], root, root);
        memset(&pi, 0, sizeof(pi));
        if (CreateProcessA(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW,
                           NULL, root, &si, &pi)) {
            CloseHandle(pi.hThread);
            CloseHandle(pi.hProcess);
            return true;
        }
    }
    return false;
}

bool plat_refs_busy(void) {
    char path[MAX_PATH];
    snprintf(path, sizeof(path), "%s\\refs_privadas\\.cache\\search.lock",
             private_refs_root());
    WIN32_FILE_ATTRIBUTE_DATA fad;
    if (!GetFileAttributesExA(path, GetFileExInfoStandard, &fad)) return false;
    FILETIME now;
    GetSystemTimeAsFileTime(&now);
    ULARGE_INTEGER a, b;
    a.LowPart = fad.ftLastWriteTime.dwLowDateTime;
    a.HighPart = fad.ftLastWriteTime.dwHighDateTime;
    b.LowPart = now.dwLowDateTime;
    b.HighPart = now.dwHighDateTime;
    unsigned long long age = (b.QuadPart - a.QuadPart) / 10000000ull;
    return age < 1800ull;
}

bool plat_refs_status(char *out, size_t cap, bool *busy) {
    if (out && cap) out[0] = 0;
    if (busy) *busy = plat_refs_busy();
    char path[MAX_PATH];
    snprintf(path, sizeof(path), "%s\\refs_privadas\\.cache\\run.log",
             private_refs_root());
    FILE *f = fopen(path, "rb");
    if (!f) return false;
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    long start = size > 6000 ? size - 6000 : 0;
    fseek(f, start, SEEK_SET);
    char buf[6001];
    size_t n = fread(buf, 1, 6000, f);
    fclose(f);
    buf[n] = 0;
    /* Última línea con contenido, sin separadores de ejecución. */
    char *last = NULL;
    char *line = buf;
    for (char *p = buf;; p++) {
        if (*p == '\n' || *p == 0) {
            char end = *p;
            *p = 0;
            while (*line == '\r' || *line == ' ') line++;
            if (*line && strncmp(line, "---", 3) != 0) last = line;
            if (end == 0) break;
            line = p + 1;
        }
    }
    if (last && out && cap) snprintf(out, cap, "%s", last);
    return true;
}

bool plat_open_refs_log(void) {
    char path[MAX_PATH];
    snprintf(path, sizeof(path), "%s\\refs_privadas\\.cache\\run.log",
             private_refs_root());
    return plat_open_file(path);
}

bool plat_open_refs_folder(void) {
    char path[MAX_PATH];
    snprintf(path, sizeof(path), "%s\\refs_privadas\\imagenes",
             private_refs_root());
    return plat_open_folder(path);
}


/* Medición nativa de referencias: lanza TrazoMeasure.exe (ONNX Runtime C, sin Python). */
bool plat_prepare_reference_db(void) {
    bool ok = plat_start_tool("trazo\\tools\\trazo_reference_db.py");
    plat_log("prepare reference db: started=%d", ok ? 1 : 0);
    return ok;
}

bool plat_measure_reference_local(void) {
    char image[1024];
    if (!plat_pick_image(image, sizeof(image))) return false;
    char args[1800];
    snprintf(args, sizeof(args), "trazo\\tools\\trazo_intake.py --image \"%s\"", image);
    bool ok = plat_run_tool(args);
    plat_log("measure reference local: ok=%d image=%s", ok ? 1 : 0, image);
    if (ok) {
        char dir[MAX_PATH], out[MAX_PATH];
        exe_dir(dir, sizeof(dir));
        snprintf(out, sizeof(out), "%s\\..\\docs\\references\\local_intake", dir);
        plat_open_folder(out);
    }
    return ok;
}

bool plat_measure_native(void) {
    char image[1024];
    if (!plat_pick_image(image, sizeof(image))) return false;
    char dir[MAX_PATH]; exe_dir(dir, sizeof(dir));
    char worker[MAX_PATH], model[MAX_PATH], outdir[MAX_PATH], mask[MAX_PATH], json[MAX_PATH];
    snprintf(worker, sizeof(worker), "%s\\measure\\TrazoMeasure.exe", dir);
    snprintf(model, sizeof(model), "%s\\measure\\birefnet-general-lite.onnx", dir);
    snprintf(outdir, sizeof(outdir), "%s\\measure_output", dir);
    snprintf(mask, sizeof(mask), "%s\\last_mask.bmp", outdir);
    snprintf(json, sizeof(json), "%s\\last_measure.json", outdir);
    if (GetFileAttributesA(worker) == INVALID_FILE_ATTRIBUTES ||
        GetFileAttributesA(model) == INVALID_FILE_ATTRIBUTES) {
        plat_log("measure native: falta measure\\TrazoMeasure.exe o el modelo BiRefNet");
        return false;
    }
    CreateDirectoryA(outdir, NULL);
    char cmd[4096];
    snprintf(cmd, sizeof(cmd), "\"%s\" \"%s\" \"%s\" \"%s\" \"%s\"",
             worker, model, image, mask, json);
    STARTUPINFOA si; ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    PROCESS_INFORMATION pi; ZeroMemory(&pi, sizeof(pi));
    if (!CreateProcessA(worker, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW,
                        NULL, dir, &si, &pi)) {
        plat_log("measure native: CreateProcess failed (%lu)", GetLastError());
        return false;
    }
    DWORD wr = WaitForSingleObject(pi.hProcess, 180000);
    DWORD code = 1;
    if (wr == WAIT_OBJECT_0) GetExitCodeProcess(pi.hProcess, &code);
    else TerminateProcess(pi.hProcess, 99);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    plat_log("measure native: exit=%lu mask=%s json=%s", (unsigned long)code, mask, json);
    if (code == 0) plat_open_folder(outdir);
    return code == 0;
}


static int trazo_run_wait(char *cmd, DWORD timeout_ms) {
    STARTUPINFOA si; ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    PROCESS_INFORMATION pi; ZeroMemory(&pi, sizeof(pi));
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW, NULL, NULL, &si, &pi)) {
        plat_log("run_wait CreateProcess failed (%lu): %s", GetLastError(), cmd);
        return -1;
    }
    DWORD wr = WaitForSingleObject(pi.hProcess, timeout_ms); DWORD code = 1;
    if (wr == WAIT_OBJECT_0) GetExitCodeProcess(pi.hProcess, &code); else TerminateProcess(pi.hProcess, 99);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess); return (int)code;
}

/* Opción A: comparador nativo multívista. Pide 3 pares referencia/render; el
 * worker nativo produce la máscara de la referencia y TrazoCompare mide IoU,
 * error de borde y bandas contra el render. */
bool plat_compare_views(void) {
    char dir[MAX_PATH]; exe_dir(dir, sizeof(dir));
    char outdir[MAX_PATH], measure[MAX_PATH], compare[MAX_PATH], model[MAX_PATH];
    snprintf(outdir, sizeof(outdir), "%s\\compare_output", dir);
    snprintf(measure, sizeof(measure), "%s\\measure\\TrazoMeasure.exe", dir);
    snprintf(compare, sizeof(compare), "%s\\compare\\TrazoCompare.exe", dir);
    snprintf(model, sizeof(model), "%s\\measure\\birefnet-general-lite.onnx", dir);
    CreateDirectoryA(outdir, NULL);
    if (GetFileAttributesA(compare) == INVALID_FILE_ATTRIBUTES || GetFileAttributesA(measure) == INVALID_FILE_ATTRIBUTES) {
        plat_log("compare views: falta compare\\TrazoCompare.exe o measure\\TrazoMeasure.exe"); return false;
    }
    const char *views[3] = {"frontal", "perfil", "espalda"};
    int okc = 0, failc = 0;
    for (int i = 0; i < 3; ++i) {
        char msg[512]; snprintf(msg, sizeof(msg), "Vista %d de 3: %s.\n\nSelecciona la imagen de REFERENCIA (recorte de una sola vista).", i+1, views[i]);
        if (MessageBoxA(NULL, msg, "Comparar vistas", MB_OKCANCEL | MB_ICONINFORMATION) != IDOK) break;
        char ref[1024], render[1024];
        if (!plat_pick_image(ref, sizeof(ref))) break;
        snprintf(msg, sizeof(msg), "Vista %s.\n\nSelecciona ahora la imagen del MODELO (render de la malla).", views[i]);
        if (MessageBoxA(NULL, msg, "Comparar vistas", MB_OKCANCEL | MB_ICONINFORMATION) != IDOK) break;
        if (!plat_pick_image(render, sizeof(render))) break;
        char refmask[MAX_PATH], refjson[MAX_PATH], report[MAX_PATH];
        snprintf(refmask, sizeof(refmask), "%s\\ref_%s_mask.bmp", outdir, views[i]);
        snprintf(refjson, sizeof(refjson), "%s\\ref_%s_measure.json", outdir, views[i]);
        snprintf(report, sizeof(report), "%s\\view_%s.json", outdir, views[i]);
        char cmd[4096];
        snprintf(cmd, sizeof(cmd), "\"%s\" \"%s\" \"%s\" \"%s\" \"%s\"", measure, model, ref, refmask, refjson);
        int c1 = trazo_run_wait(cmd, 180000);
        if (c1 != 0) { failc++; plat_log("compare views: measure failed %d for %s", c1, views[i]); continue; }
        snprintf(cmd, sizeof(cmd), "\"%s\" \"%s\" \"%s\" \"%s\" \"%s\" \"none\"", compare, ref, render, report, refmask);
        int c2 = trazo_run_wait(cmd, 120000);
        if (c2 == 0) { okc++; plat_log("compare views: OK %s report %s", views[i], report); }
        else { failc++; plat_log("compare views: compare failed %d for %s", c2, views[i]); }
    }
    if (okc > 0) plat_open_folder(outdir);
    plat_log("compare views: ok=%d fail=%d", okc, failc);
    return okc > 0 && failc == 0;
}


void plat_insets(int *top, int *bottom, int *left, int *right) {
    if (top) *top = 0;
    if (bottom) *bottom = 0;
    if (left) *left = 0;
    if (right) *right = 0;
}
