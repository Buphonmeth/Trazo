/* TrazoMeasure: native ONNX Runtime measurement worker (no Python).
 * First integrated model: BiRefNet-general-lite ONNX -> dense person mask.
 * Usage: TrazoMeasure.exe <model.onnx> <image> <out_mask.bmp>
 * Exit 0 on success. The output is an 8-bit mask saved as 24-bit BMP.
 */
#define COBJMACROS
#include <windows.h>
#include <objbase.h>
#include <wincodec.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include "onnxruntime_c_api.h"

#define IN 1024
#define CHECK_ORT(expr) do { OrtStatus* _st=(expr); if(_st){ const char* _msg=ort->GetErrorMessage(_st); fprintf(stderr,"ORT_ERROR %s\n",_msg); ort->ReleaseStatus(_st); goto fail; } } while(0)

static IWICImagingFactory *g_wic;
static IWICImagingFactory *wic_factory(void) {
    if (!g_wic) {
        CoInitializeEx(NULL, COINIT_MULTITHREADED);
        CoCreateInstance(&CLSID_WICImagingFactory, NULL, CLSCTX_INPROC_SERVER, &IID_IWICImagingFactory, (void **)&g_wic);
    }
    return g_wic;
}
static int decode_image(const char *path, int *w, int *h, uint8_t **rgba) {
    IWICImagingFactory *f = wic_factory(); if (!f) return 0;
    wchar_t wpath[2048];
    if (MultiByteToWideChar(CP_ACP, 0, path, -1, wpath, 2048) <= 0) return 0;
    IWICBitmapDecoder *dec = NULL; IWICBitmapFrameDecode *frame = NULL; IWICFormatConverter *conv = NULL;
    if (FAILED(IWICImagingFactory_CreateDecoderFromFilename(f, wpath, NULL, GENERIC_READ, WICDecodeMetadataCacheOnLoad, &dec))) return 0;
    if (FAILED(IWICBitmapDecoder_GetFrame(dec, 0, &frame))) { IWICBitmapDecoder_Release(dec); return 0; }
    if (FAILED(IWICImagingFactory_CreateFormatConverter(f, &conv))) { IWICBitmapFrameDecode_Release(frame); IWICBitmapDecoder_Release(dec); return 0; }
    HRESULT hr = IWICFormatConverter_Initialize(conv, (IWICBitmapSource *)frame, &GUID_WICPixelFormat32bppRGBA, WICBitmapDitherTypeNone, NULL, 0.0, WICBitmapPaletteTypeCustom);
    UINT iw = 0, ih = 0;
    if (SUCCEEDED(hr)) hr = IWICFormatConverter_GetSize(conv, &iw, &ih);
    if (SUCCEEDED(hr) && iw > 0 && ih > 0 && iw <= 8192 && ih <= 8192) {
        size_t stride = (size_t)iw * 4; uint8_t *px = (uint8_t *)malloc(stride * ih);
        if (px && SUCCEEDED(IWICFormatConverter_CopyPixels(conv, NULL, (UINT)stride, (UINT)(stride * ih), px))) { *w=(int)iw; *h=(int)ih; *rgba=px; }
        else { free(px); hr=E_FAIL; }
    } else hr=E_FAIL;
    IWICFormatConverter_Release(conv); IWICBitmapFrameDecode_Release(frame); IWICBitmapDecoder_Release(dec);
    return SUCCEEDED(hr);
}
static int save_bmp_mask(const char *path, const uint8_t *mask, int w, int h) {
    FILE *fp = fopen(path, "wb"); if (!fp) return 0;
    int row = (w * 3 + 3) & ~3; int imgsize = row * h; int filesize = 54 + imgsize;
    uint8_t hdr[54]; memset(hdr, 0, 54); hdr[0]='B'; hdr[1]='M'; memcpy(hdr+2,&filesize,4); hdr[10]=54; hdr[14]=40; memcpy(hdr+18,&w,4); memcpy(hdr+22,&h,4); hdr[26]=1; hdr[28]=24; memcpy(hdr+34,&imgsize,4);
    if (fwrite(hdr,1,54,fp)!=54) { fclose(fp); return 0; }
    uint8_t *line = (uint8_t *)calloc((size_t)row,1); if(!line){fclose(fp);return 0;}
    for (int y=h-1; y>=0; --y) {
        for (int x=0; x<w; ++x) { uint8_t v=mask[(size_t)y*w+x]; line[x*3]=v; line[x*3+1]=v; line[x*3+2]=v; }
        fwrite(line,1,row,fp);
    }
    free(line); fclose(fp); return 1;
}
static inline float sample_rgba(const uint8_t *rgba, int w, int h, double sx, double sy, int c) {
    if (sx<0) sx=0; if (sy<0) sy=0; if (sx>w-1) sx=w-1; if (sy>h-1) sy=h-1;
    int x0=(int)floor(sx), y0=(int)floor(sy); int x1=x0+1, y1=y0+1; if(x1>=w)x1=w-1; if(y1>=h)y1=h-1; double fx=sx-x0, fy=sy-y0;
    const uint8_t *p00=rgba+((size_t)y0*w+x0)*4, *p10=rgba+((size_t)y0*w+x1)*4, *p01=rgba+((size_t)y1*w+x0)*4, *p11=rgba+((size_t)y1*w+x1)*4;
    double v=(p00[c]*(1-fx)+p10[c]*fx)*(1-fy)+(p01[c]*(1-fx)+p11[c]*fx)*fy;
    return (float)(v/255.0);
}
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: TrazoMeasure model.onnx image out_mask.bmp\n"); return 2; }
    const char *model=argv[1], *imgpath=argv[2], *outpath=argv[3];
    int W=0,H=0; uint8_t *rgba=NULL; if(!decode_image(imgpath,&W,&H,&rgba)){fprintf(stderr,"IMAGE_DECODE_FAIL\n");return 3;}
    printf("IMAGE %dx%d\n",W,H);
    float *input=(float*)malloc(sizeof(float)*3*IN*IN); if(!input){free(rgba);return 4;}
    static const float mean[3]={.485f,.456f,.406f}, stdv[3]={.229f,.224f,.225f};
    for(int y=0;y<IN;y++){
        double sy=(y+0.5)*H/IN-0.5;
        for(int x=0;x<IN;x++){
            double sx=(x+0.5)*W/IN-0.5;
            for(int c=0;c<3;c++) input[((size_t)c*IN+y)*IN+x]=(sample_rgba(rgba,W,H,sx,sy,c)-mean[c])/stdv[c];
        }
    }
    const OrtApiBase *base=OrtGetApiBase(); const OrtApi *ort=base->GetApi(ORT_API_VERSION); if(!ort){fprintf(stderr,"NO_ORT_API\n");return 5;}
    OrtEnv *env=NULL; OrtSessionOptions *so=NULL; OrtSession *session=NULL; OrtMemoryInfo *mi=NULL; OrtValue *iv=NULL,*ov=NULL;
    OrtStatus *st=NULL; OrtAllocator *alloc=NULL;
    wchar_t wmodel[2048]; if(MultiByteToWideChar(CP_ACP,0,model,-1,wmodel,2048)<=0){fprintf(stderr,"MODEL_PATH_FAIL\n");goto fail;}
    CHECK_ORT(ort->CreateEnv(ORT_LOGGING_LEVEL_WARNING,"TrazoMeasure",&env));
    CHECK_ORT(ort->CreateSessionOptions(&so));
    CHECK_ORT(ort->SetIntraOpNumThreads(so,4));
    CHECK_ORT(ort->SetSessionGraphOptimizationLevel(so,ORT_ENABLE_ALL));
    printf("MODEL_LOADING\n"); fflush(stdout);
    CHECK_ORT(ort->CreateSession(env,wmodel,so,&session));
    CHECK_ORT(ort->GetAllocatorWithDefaultOptions(&alloc));
    char *in_names[1]={NULL}, *out_names[1]={NULL};
    CHECK_ORT(ort->SessionGetInputName(session,0,alloc,&in_names[0]));
    CHECK_ORT(ort->SessionGetOutputName(session,0,alloc,&out_names[0]));
    printf("IO %s -> %s\n",in_names[0],out_names[0]); fflush(stdout);
    int64_t dims[4]={1,3,IN,IN};
    CHECK_ORT(ort->CreateCpuMemoryInfo(OrtArenaAllocator,OrtMemTypeDefault,&mi));
    CHECK_ORT(ort->CreateTensorWithDataAsOrtValue(mi,input,(size_t)3*IN*IN*sizeof(float),dims,4,ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT,&iv));
    printf("INFER_START\n"); fflush(stdout);
    CHECK_ORT(ort->Run(session,NULL,(const char* const*)in_names, (const OrtValue* const*)&iv,1,(const char* const*)out_names,1,&ov));
    float *out=NULL; CHECK_ORT(ort->GetTensorMutableData(ov,(void**)&out));
    size_t n=(size_t)IN*IN; double mx=-1e30,mn=1e30;
    for(size_t i=0;i<n;i++){ double s=1.0/(1.0+exp(-(double)out[i])); out[i]=(float)s; if(s>mx)mx=s; if(s<mn)mn=s; }
    if(mx-mn<1e-9) mx=mn+1e-9;
    uint8_t *mask=(uint8_t*)malloc((size_t)W*H); if(!mask){fprintf(stderr,"MALLOC_FAIL\n");goto fail;}
    int fg=0;
    for(int y=0;y<H;y++){
        double my=(y+0.5)*IN/H-0.5; int y0=(int)floor(my); if(y0<0)y0=0; if(y0>IN-1)y0=IN-1; int y1=y0+1; if(y1>=IN)y1=IN-1; double fy=my-y0; if(fy<0)fy=0;
        for(int x=0;x<W;x++){
            double mxx=(x+0.5)*IN/W-0.5; int x0=(int)floor(mxx); if(x0<0)x0=0; if(x0>IN-1)x0=IN-1; int x1=x0+1; if(x1>=IN)x1=IN-1; double fx=mxx-x0; if(fx<0)fx=0;
            double v=(out[(size_t)y0*IN+x0]*(1-fx)+out[(size_t)y0*IN+x1]*fx)*(1-fy)+(out[(size_t)y1*IN+x0]*(1-fx)+out[(size_t)y1*IN+x1]*fx)*fy;
            double norm=(v-mn)/(mx-mn); int q=(int)(norm*255.0+0.5); if(q<0)q=0; if(q>255)q=255; mask[(size_t)y*W+x]=(uint8_t)q; if(q>=128)fg++;
        }
    }
    if(!save_bmp_mask(outpath,mask,W,H)){fprintf(stderr,"SAVE_FAIL\n");goto fail;}
    if (argc >= 5) {
        FILE *jf=fopen(argv[4],"wb"); if(jf){
            int bx0=W,by0=H,bx1=-1,by1=-1;
            for(int y=0;y<H;y++)for(int x=0;x<W;x++)if(mask[(size_t)y*W+x]>=128){if(x<bx0)bx0=x;if(x>bx1)bx1=x;if(y<by0)by0=y;if(y>by1)by1=y;}
            int nrows=0; for(int y=0;y<H;y++){int l=-1,r=-1;for(int x=0;x<W;x++)if(mask[(size_t)y*W+x]>=128){if(l<0)l=x;r=x;}if(l>=0)nrows++;}
            fprintf(jf,"{\n\"model\":\"BiRefNet-general-lite ONNX (native ONNX Runtime C)\",\n\"width\":%d,\"height\":%d,\"foreground_px\":%d,\n\"bbox\":[%d,%d,%d,%d],\n\"rows\":[",W,H,fg,bx0,by0,bx1,by1);
            int first=1;
            for(int y=0;y<H;y++){int l=-1,r=-1;for(int x=0;x<W;x++)if(mask[(size_t)y*W+x]>=128){if(l<0)l=x;r=x;}if(l>=0){if(!first)fputc(',',jf);first=0;fprintf(jf,"[%d,%d,%d]",y,l,r);}}
            // Análisis para generar el modelo: centro, máximo y perfil por bandas normalizadas.
            double sx=0, sy=0; int maxw=0,maxwy=by0;
            for(int y=by0;y<=by1;y++){int l=-1,r=-1;for(int x=bx0;x<=bx1;x++)if(mask[(size_t)y*W+x]>=128){if(l<0)l=x;r=x;}if(l>=0){int w=r-l+1; if(w>maxw){maxw=w;maxwy=y;} for(int x=l;x<=r;x++) if(mask[(size_t)y*W+x]>=128){sx+=x;sy+=y;}}}
            fprintf(jf,"\n],\n\"centroid\":[%.2f,%.2f],\n\"max_row_width_px\":%d,\"max_row_width_y\":%d,\n\"bands_pct_height\":[",fg>0?sx/fg:0,fg>0?sy/fg:0,maxw,maxwy);
            for(int k=0;k<=20;k++){
                int y=by0+(int)llround((double)(by1-by0)*k/20.0); if(y<by0)y=by0; if(y>by1)y=by1;
                int l=-1,r=-1; for(int x=0;x<W;x++) if(mask[(size_t)y*W+x]>=128){if(l<0)l=x;r=x;}
                int w=(l>=0)?r-l+1:0; double norm=(double)w/(double)(bx1-bx0+1);
                if(k)fputc(',',jf); fprintf(jf,"[%d,%d,%d,%.4f]",k*5,y,w,norm);
            }
            fprintf(jf,"\n]}\n"); fclose(jf); printf("JSON_WRITTEN %s rows=%d bands=21 max_width=%d\n",argv[4],nrows,maxw);
        }
    }
    printf("MEASURE_OK %dx%d foreground_px=%d mask=%s\n",W,H,fg,outpath);
    free(mask); free(input); free(rgba); return 0;
fail:
    if(mask) free(mask); if(input)free(input); if(rgba)free(rgba); return 6;
}
