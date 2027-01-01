/* TrazoCompare: comparador nativo de siluetas (referencia vs render), sin Python/ONNX. */
#define COBJMACROS
#include <windows.h>
#include <objbase.h>
#include <wincodec.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
static IWICImagingFactory *F;
static int load(const char *path,int *ow,int *oh,unsigned char **out){
 if(!F){CoInitializeEx(NULL,COINIT_APARTMENTTHREADED);CoCreateInstance(&CLSID_WICImagingFactory,NULL,CLSCTX_INPROC_SERVER,&IID_IWICImagingFactory,(void**)&F);} if(!F)return 0;
 wchar_t wp[2048];if(MultiByteToWideChar(CP_ACP,0,path,-1,wp,2048)<=0)return 0;
 IWICBitmapDecoder *d=NULL;IWICBitmapFrameDecode *fr=NULL;IWICFormatConverter *cv=NULL;
 if(FAILED(IWICImagingFactory_CreateDecoderFromFilename(F,wp,NULL,GENERIC_READ,WICDecodeMetadataCacheOnLoad,&d)))return 0;
 if(FAILED(IWICBitmapDecoder_GetFrame(d,0,&fr))){IWICBitmapDecoder_Release(d);return 0;}
 if(FAILED(IWICImagingFactory_CreateFormatConverter(F,&cv))){IWICBitmapFrameDecode_Release(fr);IWICBitmapDecoder_Release(d);return 0;}
 HRESULT hr=IWICFormatConverter_Initialize(cv,(IWICBitmapSource*)fr,&GUID_WICPixelFormat32bppRGBA,WICBitmapDitherTypeNone,NULL,0.0,WICBitmapPaletteTypeCustom);UINT w=0,h=0;
 if(SUCCEEDED(hr))hr=IWICFormatConverter_GetSize(cv,&w,&h);
 if(SUCCEEDED(hr)&&w&&h&&w<=8192&&h<=8192){unsigned char *px=malloc((size_t)w*h*4);if(px&&SUCCEEDED(IWICFormatConverter_CopyPixels(cv,NULL,w*4,w*h*4,px))){*ow=w;*oh=h;*out=px;}else free(px);}
 IWICFormatConverter_Release(cv);IWICBitmapFrameDecode_Release(fr);IWICBitmapDecoder_Release(d);return SUCCEEDED(hr)&&*out!=NULL;}
typedef struct{int w,h;double *m;} Mask;
static Mask make_mask(int w,int h,unsigned char *px){
 Mask m={w,h,calloc((size_t)w*h,sizeof(double))};double bg[3]={0,0,0};int n=0;
 for(int i=0;i<8;i++){int x=(i&1)?w-3:2,y=(i&2)?h-3:2;int j=y*w+x;bg[0]+=px[j*4];bg[1]+=px[j*4+1];bg[2]+=px[j*4+2];n++;}for(int c=0;c<3;c++)bg[c]/=n;
 for(int i=0;i<w*h;i++){double r=px[i*4]-bg[0],g=px[i*4+1]-bg[1],b=px[i*4+2]-bg[2];m.m[i]=sqrt(r*r+g*g+b*b)>28.0;}
 return m;}
static Mask normalize(Mask src,int W,int H){
 int x0=W,y0=H,x1=-1,y1=-1;for(int y=0;y<src.h;y++)for(int x=0;x<src.w;x++)if(src.m[y*src.w+x]){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
 Mask dst={W,H,calloc((size_t)W*H,sizeof(double))};if(x1<0)return dst;double bh=y1-y0+1,bw=x1-x0+1,sc=H/bh,cx=(x0+x1)/2.0;
 for(int y=0;y<H;y++){int sy=y0+(int)(y*bh/H);if(sy<y0)sy=y0;if(sy>y1)sy=y1;for(int x=0;x<W;x++){double sx=cx+(x-W/2.0)/sc;int ix=(int)floor(sx+0.5);if(ix>=x0&&ix<=x1&&src.m[sy*src.w+ix])dst.m[y*W+x]=1;}}
 return dst;}
static void distance_field(unsigned char *b,int W,int H,float *d){for(int i=0;i<W*H;i++)d[i]=b[i]?0.0f:1e9f;
 for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){float v=d[y*W+x];float a=d[(y-1)*W+x]+1,b1=d[y*W+x-1]+1,c=d[(y-1)*W+x-1]+1.414f,e=d[(y-1)*W+x+1]+1.414f;if(a<v)v=a;if(b1<v)v=b1;if(c<v)v=c;if(e<v)v=e;d[y*W+x]=v;}
 for(int y=H-2;y>0;y--)for(int x=W-2;x>0;x--){float v=d[y*W+x];float a=d[(y+1)*W+x]+1,b1=d[y*W+x+1]+1,c=d[(y+1)*W+x+1]+1.414f,e=d[(y+1)*W+x-1]+1.414f;if(a<v)v=a;if(b1<v)v=b1;if(c<v)v=c;if(e<v)v=e;d[y*W+x]=v;}}
static int cmpflt(const void*a,const void*b){float x=*(float*)a,y=*(float*)b;return(x>y)-(x<y);}
static void bands(Mask m,int W,int H,double out[21]){for(int k=0;k<=20;k++){int y=k*(H-1)/20,l=W,r=-1;for(int x=0;x<W;x++)if(m.m[y*W+x]){if(l==W)l=x;r=x;}out[k]=(r>=l)?(double)(r-l+1)/W:0;}}

static int save_overlay_bmp(const char *path,double *r,double *m,int W,int H){
 FILE*fp=fopen(path,"wb");if(!fp)return 0;int row=(W*3+3)&~3;int imgsize=row*H;int filesize=54+imgsize;unsigned char hdr[54];memset(hdr,0,54);hdr[0]='B';hdr[1]='M';memcpy(hdr+2,&filesize,4);hdr[10]=54;hdr[14]=40;memcpy(hdr+18,&W,4);memcpy(hdr+22,&H,4);hdr[26]=1;hdr[28]=24;memcpy(hdr+34,&imgsize,4);if(fwrite(hdr,1,54,fp)!=54){fclose(fp);return 0;}unsigned char*line=calloc(row,1);if(!line){fclose(fp);return 0;}
 for(int y=H-1;y>=0;y--){for(int x=0;x<W;x++){int i=y*W+x;unsigned char R=0,G=0,B=0;if(r[i]&&m[i]){G=210;B=60;}else if(r[i]){R=230;}else if(m[i]){B=230;G=190;}line[x*3]=B;line[x*3+1]=G;line[x*3+2]=R;}fwrite(line,1,row,fp);}free(line);fclose(fp);return 1;}

int main(int argc,char**argv){if(argc<4){printf("usage: TrazoCompare ref_image model_render report.json\n");return 2;}int w1,h1,w2,h2;unsigned char *p1=NULL,*p2=NULL;if(!load(argv[1],&w1,&h1,&p1)||!load(argv[2],&w2,&h2,&p2)){fprintf(stderr,"IMAGE_DECODE_FAIL\n");return 3;}Mask r0=make_mask(w1,h1,p1),m0=make_mask(w2,h2,p2); if(argc>=6){int mw,mh;unsigned char *mp=NULL; if(load(argv[4],&mw,&mh,&mp)){free(r0.m);r0.w=mw;r0.h=mh;r0.m=calloc((size_t)mw*mh,sizeof(double));for(int i=0;i<mw*mh;i++){double lum=(mp[i*4]+mp[i*4+1]+mp[i*4+2])/3.0;r0.m[i]=lum>128;}free(mp);} if(load(argv[5],&mw,&mh,&mp)){free(m0.m);m0.w=mw;m0.h=mh;m0.m=calloc((size_t)mw*mh,sizeof(double));for(int i=0;i<mw*mh;i++){double lum=(mp[i*4]+mp[i*4+1]+mp[i*4+2])/3.0;m0.m[i]=lum>128;}free(mp);}} long fr=0,fm=0; for(int i=0;i<w1*h1;i++) if(r0.m[i]) fr++; for(int i=0;i<w2*h2;i++) if(m0.m[i]) fm++; const int W=512,H=512;Mask r=normalize(r0,W,H),m=normalize(m0,W,H);
 unsigned char *br=calloc(W*H,1),*bm=calloc(W*H,1);for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;if(r.m[i]&&(!r.m[i-1]||!r.m[i+1]||!r.m[i-W]||!r.m[i+W]))br[i]=1;if(m.m[i]&&(!m.m[i-1]||!m.m[i+1]||!m.m[i-W]||!m.m[i+W]))bm[i]=1;}
 long inter=0,uni=0;for(int i=0;i<W*H;i++){if(r.m[i]&&m.m[i])inter++;if(r.m[i]||m.m[i])uni++;}
 double bestIou=(double)inter/(uni?uni:1), bestS=1.0; int bestDx=0;
 for(int si=0;si<=12;si++){double sc=0.90+0.01*si; for(int dx=-40;dx<=40;dx+=4){long ii=0,uu=0; for(int y=0;y<H;y++){for(int x=0;x<W;x++){int sx=(int)(W/2.0+(x-W/2.0-dx)/sc+0.5),sy=(int)(H/2.0+(y-H/2.0)/sc+0.5);int mv=(sx>=0&&sx<W&&sy>=0&&sy<H)?m.m[sy*W+sx]:0;if(r.m[y*W+x]&&mv)ii++;if(r.m[y*W+x]||mv)uu++;}} double vi=(double)ii/(uu?uu:1);if(vi>bestIou){bestIou=vi;bestS=sc;bestDx=dx;}}}

 float *dr=malloc(W*H*4),*dm=malloc(W*H*4);distance_field(br,W,H,dr);distance_field(bm,W,H,dm);float *errs=malloc(W*H*2*4);int ne=0;for(int i=0;i<W*H;i++){if(br[i])errs[ne++]=dm[i];if(bm[i])errs[ne++]=dr[i];}qsort(errs,ne,4,cmpflt);float med=ne?errs[ne/2]:0,p95=ne?errs[(int)(ne*0.95)]:0;double rb[21],mb[21];bands(r,W,H,rb);bands(m,W,H,mb);FILE*f=fopen(argv[3],"w");if(!f){fprintf(stderr,"REPORT_FAIL\n");return 4;}char rj[2048],mj[2048];for(int i=0;i<2047&&argv[1][i];i++){rj[i]=argv[1][i];if(rj[i]=='\\')rj[i]='/';}rj[0]=rj[0];int rrlen=(int)strlen(argv[1]);if(rrlen<2048){memcpy(rj,argv[1],rrlen+1);for(int i=0;i<rrlen;i++)if(rj[i]=='\\')rj[i]='/';}int mjlen=(int)strlen(argv[2]);if(mjlen<2048){memcpy(mj,argv[2],mjlen+1);for(int i=0;i<mjlen;i++)if(mj[i]=='\\')mj[i]='/';}fprintf(f,"{\n\"tool\":\"TrazoCompare native C\",\"reference\":\"%s\",\"model_render\":\"%s\",\n\"normalization\":\"each mask bbox height to 512, center x aligned, bbox top to y0\",\n\"reference_foreground_px\":%ld,\"model_foreground_px\":%ld,\"iou\":%.4f,\n\"boundary_error_px_median\":%.3f,\"boundary_error_px_p95\":%.3f,\n\"best_alignment\":{\"scale\":%.3f,\"dx_px\":%d,\"iou\":%.4f},\n\"bands_ref\":[",rj,mj,fr,fm,(double)inter/(uni?uni:1),med,p95,bestS,bestDx,bestIou);for(int k=0;k<=20;k++){if(k)fputc(',',f);fprintf(f,"%.4f",rb[k]);}fprintf(f,"],\n\"bands_model\":[");for(int k=0;k<=20;k++){if(k)fputc(',',f);fprintf(f,"%.4f",mb[k]);}fprintf(f,"]\n}\n");fclose(f);char opath[2100];snprintf(opath,sizeof(opath),"%s.overlay.bmp",argv[3]);save_overlay_bmp(opath,r.m,m.m,W,H);printf("COMPARE_OK iou=%.4f boundary_median=%.3f p95=%.3f report=%s overlay=%s\n",(double)inter/(uni?uni:1),med,p95,argv[3],opath);return 0;}
