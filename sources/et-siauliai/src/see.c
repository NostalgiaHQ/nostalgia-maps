// Draws a compiled map from given places into pictures, on the processor alone: no game, server or browser.
//   see map.bsp textures.bin out.ppm W H x y z pitch yaw
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef unsigned char u8; typedef struct { float p[3], st[2], lm[2], n[3]; u8 c[4]; } Vert;
typedef struct { int sh, fog, type, fv, nv, fi, ni, lmn, r[18]; } Surf;
typedef struct { char name[64]; int mode, w, h; } Head; // mode 0 solid 1 holes 2 add 3 sky 4 unseen 5 blend 6 dark glow-free
typedef struct { Head h; int levels; u8 *mip[12]; int mw[12], mh[12]; } Tex;
static u8 *rd(const char *f, long *n){ FILE *q=fopen(f,"rb"); if(!q){perror(f);exit(1);} fseek(q,0,2); *n=ftell(q); rewind(q); u8 *b=malloc(*n); fread(b,1,*n,q); fclose(q); return b; }
static Tex T[1024]; static int nT, W, H; static float *Z; static float *C; static u8 *lms; static float R[3][3], eye[3], F;
static void fetch(Tex *t, int l, float u, float v, float *o){ int w=t->mw[l], h=t->mh[l]; u=(u-floorf(u))*w-.5f; v=(v-floorf(v))*h-.5f; int x=floorf(u), y=floorf(v); float a=u-x, b=v-y; int x1=(x+1+w)%w, y1=(y+1+h)%h; x=(x+w)%w; y=(y+h)%h; u8 *m=t->mip[l]; for(int k=0;k<4;k++) o[k]=(m[(y*w+x)*4+k]*(1-a)+m[(y*w+x1)*4+k]*a)*(1-b)+(m[(y1*w+x)*4+k]*(1-a)+m[(y1*w+x1)*4+k]*a)*b; }
typedef struct { float x,y,z, a[10]; } P; // a: s t ls lt r g b
static void tri(P *q, Tex *t, int lm, int pass){
  float X[3],Y[3],I[3]; for(int i=0;i<3;i++){ I[i]=1/q[i].x; X[i]=W/2-q[i].y*I[i]*F; Y[i]=H/2-q[i].z*I[i]*F; }
  float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); int two=t->h.mode==1||t->h.mode==2||t->h.mode==5; if(fabsf(ar)<1e-6f||(!two&&ar<0)) return;
  float ta=fabsf((q[1].a[0]-q[0].a[0])*(q[2].a[1]-q[0].a[1])-(q[2].a[0]-q[0].a[0])*(q[1].a[1]-q[0].a[1]))*t->h.w*t->h.h;
  int x0=fmaxf(0,floorf(fminf(X[0],fminf(X[1],X[2])))), x1=fminf(W-1,ceilf(fmaxf(X[0],fmaxf(X[1],X[2])))), y0=fmaxf(0,floorf(fminf(Y[0],fminf(Y[1],Y[2])))), y1=fminf(H-1,ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2]))));
  float dq[3]; (void)dq; float I3=I[0]*I[1]*I[2];
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){
    float px=x+.5f, py=y+.5f, b0=((X[1]-px)*(Y[2]-py)-(X[2]-px)*(Y[1]-py))/ar, b1=((X[2]-px)*(Y[0]-py)-(X[0]-px)*(Y[2]-py))/ar, b2=1-b0-b1; if(b0<0||b1<0||b2<0) continue;
    float iz=b0*I[0]+b1*I[1]+b2*I[2]; int k=y*W+x; float bias=pass||t->h.mode==5?1.0008f:1; if(iz*bias<=Z[k]) continue; float w0=b0*I[0]/iz,w1=b1*I[1]/iz,w2=b2*I[2]/iz,a[7]; for(int j=0;j<7;j++) a[j]=w0*q[0].a[j]+w1*q[1].a[j]+w2*q[2].a[j];
    float den=ta*I3/(iz*iz*iz)/fabsf(ar); int l=0; while(den>1.6f&&l<t->levels-1){ den/=4; l++; }
    float c[4]; fetch(t,l,a[0],a[1],c); if(t->h.mode==1&&c[3]<128) continue; float L[3]={a[4],a[5],a[6]};
    if(lm>=0){ u8 *m=lms+lm*49152L; float u=fminf(fmaxf(a[2]*128-.5f,0),126.99f), v=fminf(fmaxf(a[3]*128-.5f,0),126.99f); int i=u,j=v; float s=u-i,r=v-j; float S[3]; for(int e=0;e<3;e++) S[e]=(m[(j*128+i)*3+e]*(1-s)+m[(j*128+i+1)*3+e]*s)*(1-r)+(m[((j+1)*128+i)*3+e]*(1-s)+m[((j+1)*128+i+1)*3+e]*s)*r; float mx=0; for(int e=0;e<3;e++){ L[e]=S[e]*4/255; if(L[e]>mx)mx=L[e]; } if(mx>1) for(int e=0;e<3;e++) L[e]/=mx; }
    float *o=C+k*3; if(t->h.mode==2){ for(int e=0;e<3;e++) o[e]+=c[e]*.6f; } else if(t->h.mode==5){ float al=c[3]/255; for(int e=0;e<3;e++) o[e]=o[e]*(1-al)+c[e]*L[e]*al; } else { Z[k]=iz; for(int e=0;e<3;e++) o[e]=c[e]*L[e]; } } }
static void view(Vert *v, P *o){ float d[3]={v->p[0]-eye[0],v->p[1]-eye[1],v->p[2]-eye[2]}; float *q=&o->x; for(int i=0;i<3;i++) q[i]=R[i][0]*d[0]+R[i][1]*d[1]+R[i][2]*d[2]; o->a[0]=v->st[0];o->a[1]=v->st[1];o->a[2]=v->lm[0];o->a[3]=v->lm[1]; float c[3],m=0; for(int i=0;i<3;i++){c[i]=v->c[i]*4/255.f; if(c[i]>m)m=c[i];} for(int i=0;i<3;i++) o->a[4+i]=m>1?c[i]/m:c[i]; }
int main(int n, char **A){
  long z; u8 *d=rd(A[1],&z), *t=rd(A[2],&z); W=atoi(A[4]);H=atoi(A[5]); for(int i=0;i<3;i++) eye[i]=atof(A[6+i]); float p=atof(A[9])*M_PI/180,y=atof(A[10])*M_PI/180; float cp=cosf(p),sp=sinf(p),cy=cosf(y),sy=sinf(y);
  float r[3][3]={{cp*cy,cp*sy,-sp},{-sy,cy,0},{sp*cy,sp*sy,cp}}; memcpy(R,r,sizeof r); F=W/2/tanf(45*M_PI/180);
  for(u8 *q=t;q<t+z;){ Tex *x=&T[nT++]; memcpy(&x->h,q,sizeof(Head)); q+=sizeof(Head); int w=x->h.w,h=x->h.h; x->mip[0]=q; x->mw[0]=w;x->mh[0]=h; q+=w*h*4; x->levels=1; while(w>1&&h>1){ int a=w/2,b=h/2; u8 *s=x->mip[x->levels-1],*o=malloc(a*b*4); for(int j=0;j<b;j++)for(int i=0;i<a;i++)for(int k=0;k<4;k++) o[(j*a+i)*4+k]=(s[(j*2*w+i*2)*4+k]+s[(j*2*w+i*2+1)*4+k]+s[((j*2+1)*w+i*2)*4+k]+s[((j*2+1)*w+i*2+1)*4+k])/4; x->mip[x->levels]=o; x->mw[x->levels]=w=a; x->mh[x->levels]=h=b; x->levels++; } }
  int *L=(int*)(d+8); lms=d+L[14*2]; Vert *V=(Vert*)(d+L[20]); int *I=(int*)(d+L[22]); Surf *S=(Surf*)(d+L[26]); int nS=L[27]/104, nSh=L[3]/72; char *sh=(char*)(d+L[2]); Z=calloc(W*H,4); C=calloc(W*H*3,4); Tex *sky[6]={0}; const char *sn[6]={"rt","lf","bk","ft","up","dn"};
  Tex **M=calloc(nSh,sizeof(Tex*)); for(int i=0;i<nSh;i++) for(int j=0;j<nT;j++) if(!strcasecmp(sh+i*72,T[j].h.name)) M[i]=&T[j]; for(int j=0;j<nT;j++) for(int k=0;k<6;k++) if(!strncmp(T[j].h.name,"sky_",4)&&!strcmp(T[j].h.name+4,sn[k])) sky[k]=&T[j];
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ float a=(W/2-x-.5f)/F,b=(H/2-y-.5f)/F,v[3]; for(int i=0;i<3;i++) v[i]=R[0][i]+a*R[1][i]+b*R[2][i]; float ax=fabsf(v[0]),ay=fabsf(v[1]),az=fabsf(v[2]),s,q; int k; if(ax>=ay&&ax>=az){k=v[0]>0?0:1;s=v[0]>0?-v[1]/ax:v[1]/ax;q=-v[2]/ax;}else if(ay>=az){k=v[1]>0?2:3;s=v[1]>0?v[0]/ay:-v[0]/ay;q=-v[2]/ay;}else{k=v[2]>0?4:5;s=-v[1]/az;q=v[0]/az;} float c[4]={150,170,190,0}; if(sky[k]) fetch(sky[k],0,fminf(.998f,fmaxf(.002f,(s+1)/2)),fminf(.998f,fmaxf(.002f,(q+1)/2)),c); memcpy(C+(y*W+x)*3,c,12); }
  /* what can blow up is a model of its own, kept relative to its origin: give each its place back */
  int *Md=(int*)(d+L[14]); int nM=L[15]/40; float (*off)[3]=calloc(nS,12); char *en=d+L[0],*ee=en+L[1];
  for(char *p=en;p<ee;){ char *q=memchr(p,'}',ee-p); if(!q) break; *q=0; char *m=strstr(p,"\"model\" \"*"),*o=strstr(p,"\"origin\" \""); if(m&&o){ int k=atoi(m+10); float v[3]; if(k>0&&k<nM&&sscanf(o+10,"%f %f %f",v,v+1,v+2)==3) for(int i=Md[k*10+6];i<Md[k*10+6]+Md[k*10+7];i++) memcpy(off[i],v,12); } p=q+1; }
  long drawn=0; for(int pass=0;pass<2;pass++) for(int i=0;i<nS;i++){ Surf *s=S+i; Tex *x=M[s->sh]; if(!x||x->h.mode==4||x->h.mode==3||s->type==2) continue; if((x->h.mode==2||x->h.mode==5)!=pass) continue; int any=0;
    for(int k=0;k+2<s->ni;k+=3){ P q[3],o[5]; int m=0; for(int e=0;e<3;e++) { Vert t_=V[s->fv+I[s->fi+k+e]]; float *xyz=(float*)&t_; for(int j=0;j<3;j++) xyz[j]+=off[i][j]; view(&t_,q+e); }; for(int e=0;e<3;e++){ P *a=q+e,*b=q+(e+1)%3; if(a->x>4) o[m++]=*a; if((a->x>4)!=(b->x>4)){ float f=(4-a->x)/(b->x-a->x); P c; float *ca=&c.x,*aa=&a->x,*bb=&b->x; for(int j=0;j<13;j++) ca[j]=aa[j]+(bb[j]-aa[j])*f; o[m++]=c; } } for(int e=2;e<m;e++){ P w[3]={o[0],o[e-1],o[e]}; tri(w,x,s->lmn,pass); } if(m){float a=fabsf(q[0].y/q[0].x),b=fabsf(q[0].z/q[0].x); if(a<1.1&&b<.8)any=1;} } if(any) drawn+=s->ni/3; }
  FILE *f=fopen(A[3],"wb"); fprintf(f,"P6 %d %d 255\n",W,H); for(int i=0;i<W*H*3;i++) fputc(C[i]<0?0:C[i]>255?255:(int)C[i],f); fclose(f); printf("%ld triangles in surfaces in view\n",drawn); return 0; }
