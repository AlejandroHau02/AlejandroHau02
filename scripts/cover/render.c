/* Cover renderer: a rough stone is worked into a polished cube, then turns to dust and starts again.
   Signed-distance ray marching on the CPU plus point particles. Built and run by build.py.
   Usage: render WIDTH HEIGHT CX CY UNIT FPS FIRST LAST STEP  ->  f/NNNN.ppm */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "planes.h"
typedef struct{float x,y,z;}V;
#define v(a,b,c) ((V){a,b,c})
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-12f));} static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;} static inline float lp(float a,float b,float t){return a+(b-a)*t;}
static inline V lpv(V a,V b,float t){return add(a,mul(sub(b,a),t));}
static unsigned sd=1; static float rn(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd>>8)/16777216.f;} static float rs(){return rn()*2-1;}
static inline float hs(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/32767.5f-1;}
static float noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 float q[2];for(int k=0;k<2;k++)q[k]=lp(lp(hs(x,y,z+k),hs(x+1,y,z+k),a),lp(hs(x,y+1,z+k),hs(x+1,y+1,z+k),a),b);return lp(q[0],q[1],c);}
static float fbm(V p,int o){float s=0,a=.5;while(o--){s+=a*noise(p);p=add(mul(p,2.03f),v(7.1f,3.3f,5.7f));a*=.5f;}return s;}
/* ---- tiempo ---- */
#define T_END 9.8f
static const float HT[15]={.6,1.06,1.52, 2.04,2.34,2.64,2.94,3.24, 3.64,3.84,4.04,4.24,4.44,4.64,4.84};
#define D0 4.95f
#define D1 5.78f
#define E0 7.75f
#define E1 8.45f
#define F0 8.35f
#define F1 9.35f
static float ang(float t){return t<8.4f? -.16f+.075f*t : -.16f+.075f*(t-T_END);}
static float T,ca,sa;static int nc;
static inline V toO(V p){return v(p.x*ca+p.z*sa,p.y,-p.x*sa+p.z*ca);} static inline V toW(V p){return v(p.x*ca-p.z*sa,p.y,p.x*sa+p.z*ca);}
static void setT(float t){T=t;float a=ang(t);ca=cosf(a);sa=sinf(a);nc=0;if(t<F0)while(nc<15&&HT[nc]<=t)nc++;}
/* ---- piedra ---- */
#define G 176
#define GB 2.2f
static float *gr;
static float rockA(V p){float d=-9;for(int i=0;i<NP;i++)d=mx(d,PL[i][0]*p.x+PL[i][1]*p.y+PL[i][2]*p.z-PL[i][3]);
 d+=.13f*fbm(add(mul(p,1.5f),v(9,4,2)),2)+.075f*fabsf(noise(mul(p,3.3f)))+.045f*fbm(mul(p,7),2);return mx(d*.86f,-1-p.y);}
static float rock(V p){float s=(G-1)/(2*GB);float x=(p.x+GB)*s,y=(p.y+GB)*s,z=(p.z+GB)*s;if(x<0||y<0||z<0||x>=G-1||y>=G-1||z>=G-1){float a=mx(mx(fabsf(p.x),fabsf(p.y)),fabsf(p.z))-GB;return a+.25f;}
 int i=x,j=y,k=z;x-=i;y-=j;z-=k;float*q=gr+(k*G+j)*G+i;
 return lp(lp(lp(q[0],q[1],x),lp(q[G],q[G+1],x),y),lp(lp(q[G*G],q[G*G+1],x),lp(q[G*G+G],q[G*G+G+1],x),y),z);}
static int hitcut;
static float cuts(V p,float d,int n){hitcut=-1;for(int i=0;i<n;i++){float c=CU[i][0]*p.x+CU[i][1]*p.y+CU[i][2]*p.z-CU[i][3];if(c>d-.05f){V N=v(CU[i][0],CU[i][1],CU[i][2]);V u=nrm(crs(N,v(.4f,.8f,-.3f)));
   c+=.022f*noise(mul(p,5))+.011f*sinf(dot(p,u)*34+2*noise(mul(p,3)));c*=.9f;if(c>d){d=c;hitcut=i;}}}return d;}
static float field(V p,int k){V d=k==0?v(.30f,.80f,.15f):k==1?v(.45f,.75f,-.2f):v(.1f,-.9f,.2f);float r=(dot(p,d)/sqrtf(dot(d,d))+1.75f)/3.5f;return .68f*(k==2?r:1-r)+.32f*(.5f+.5f*(.7f*noise(mul(p,2.6f))+.3f*noise(mul(p,8))));}
static float prog(int k,float t){return k==0?lp(.02f,.98f,(t-D0)/(D1-D0)):k==1?lp(.02f,.98f,(t-E0)/(E1-E0)):lp(.02f,.98f,(t-F0)/(F1-F0));}
static float box(V p,float h,float r){float x=fabsf(p.x)-h+r,y=fabsf(p.y)-h+r,z=fabsf(p.z)-h+r;float o=sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0)+mx(z,0)*mx(z,0));return o+mn(mx(x,mx(y,z)),0)-r;}
/* ---- herramientas (espacio del objeto) ---- */
static V hp[15],ha[15];static V tp,tA,tS;static float tg;static int ton;
static float cyl(V p,V a,V ax,float h0,float h1,float r){V q=sub(p,a);float y=dot(q,ax);float x=sqrtf(mx(dot(q,q)-y*y,0))-r;float yy=fabsf(y-(h0+h1)/2)-(h1-h0)/2;return mn(mx(x,yy),0)+sqrtf(mx(x,0)*mx(x,0)+mx(yy,0)*mx(yy,0));}
static float chisel(V p){V q=sub(p,tp);float y=dot(q,tA);float r=y<.35f?lp(.012f,.07f,cl(y/.35f,0,1)):.07f;float x=sqrtf(mx(dot(q,q)-y*y,0))-r;float yy=fabsf(y-.5f)-.5f;return .8f*(mn(mx(x,yy),0)+sqrtf(mx(x,0)*mx(x,0)+mx(yy,0)*mx(yy,0)))-.004f;}
static float mhead(V p){return cyl(p,add(tp,mul(tA,1+tg)),nrm(add(tA,mul(tS,tg*.45f))),.03f,.55f,.2f)-.025f;}
static float mhand(V p){V ax=nrm(add(tA,mul(tS,tg*.45f)));V h=nrm(sub(tS,mul(ax,dot(tS,ax))));return cyl(p,add(add(tp,mul(tA,1+tg)),mul(ax,.29f)),h,.15f,1.25f,.052f)-.015f;}
static void tools(){ton=0;float t=T;if(t<HT[0]-.55f||t>HT[14]+.55f)return;ton=1;int i=0;while(i<14&&HT[i]<=t)i++; /* i: siguiente golpe */
 float lift=0;if(t<=HT[0]){tp=hp[0];tA=ha[0];float q=ss(HT[0]-.55f,HT[0]-.2f,t);lift=(1-q)*4;tg=.40f*ss(0,.22f,HT[0]-t);}
 else if(t>HT[14]){tp=hp[14];tA=ha[14];float q=(t-HT[14])/.5f;lift=q*q*6;tg=.6f*ss(0,.2f,t-HT[14]);}
 else{float a=HT[i-1],g=HT[i]-a,q=ss(.12f,.8f,(t-a)/g);tp=lpv(hp[i-1],hp[i],q);tA=nrm(lpv(ha[i-1],ha[i],q));float m=mn(t-a,HT[i]-t)/(g*.5f);float amp=g>.4f?.40f:g>.25f?.33f:.24f;tg=amp*ss(0,1,m);lift=.25f*sinf(3.14159f*q)*(g>.25f)*.6f;}
 tp=add(tp,mul(tA,lift));tS=nrm(sub(v(.5f,-1,.35f),mul(tA,dot(v(.5f,-1,.35f),tA))));}
static int mat;static float cutm;
static float map(V w){V p=toO(w);float d=9;mat=0;
 int cube=(T>=D0&&T<E1);if(cube){float b=box(p,1,.018f);if(T>E0)b=mx(b,(prog(1,T)-field(p,1))*.8f);d=b;mat=2;}
 if(T<D1||T>=F0){float r=rock(p);if(T<F0)r=cuts(p,r,nc);else hitcut=-1;if(T>D0&&T<D1)r=mx(r,(prog(0,T)-field(p,0))*.8f);if(T>=F0&&T<F1)r=mx(r,(field(p,2)-prog(2,T))*.8f);if(r<d){d=r;mat=1;cutm=hitcut>=0;}}
 if(ton){float a=chisel(p);if(a<d){d=a;mat=3;}a=mhead(p);if(a<d){d=a;mat=4;}a=mhand(p);if(a<d){d=a;mat=5;}}
 return d;}
static V grad(V p,float e){float a=map(add(p,v(e,-e,-e))),b=map(add(p,v(-e,-e,e))),c=map(add(p,v(-e,e,-e))),d=map(add(p,v(e,e,e)));return nrm(v(a-b-c+d,-a-b+c+d,-a+b-c+d));}
/* ---- camara y luz ---- */
static int W,H;static float CX,CY,FU;static V R,U,F,CP;
#define CD 13.f
static void cam(){V b=nrm(v(1,.72f,1));F=mul(b,-1);R=nrm(crs(F,v(0,1,0)));U=crs(R,F);CP=mul(b,CD);}
static int proj(V p,float*x,float*y,float*z){V q=sub(p,CP);*z=dot(q,F);if(*z<.5f)return 0;float s=FU*CD/ *z;*x=CX+dot(q,R)*s;*y=CY-dot(q,U)*s;return 1;}
static V Lk,Lr;
static V env(V d){float u=d.y*.5f+.5f;V c=lpv(v(.010f,.014f,.03f),v(.05f,.08f,.17f),u);float k=mx(dot(d,Lk),0);c=add(c,mul(v(.75f,.9f,1.15f),powf(k,14)*1.6f+powf(k,3)*.18f));float q=mx(dot(d,Lr),0);c=add(c,mul(v(.45f,.28f,1.0f),powf(q,6)*1.0f+powf(q,2)*.12f));return c;}
static float shadow(V p,V l){float r=1,t=.03f;for(int i=0;i<34;i++){float d=map(add(p,mul(l,t)));r=mn(r,9*d/t);if(r<.02f)return 0;t+=cl(d,.025f,.3f);if(t>5)break;}return cl(r,0,1);}
static float ao(V p,V n){float o=0,s=1;for(int i=1;i<=4;i++){float h=.09f*i;o+=(h-map(add(p,mul(n,h))))*s;s*=.62f;}return cl(1-1.5f*o,0,1);}
static float hitflash;static V hitpos;
static V glowc(){return v(.35f,.68f,1.25f);}
static V shade(V p,V rd,V*glow){ int m;map(p);m=mat;float fresh=cutm;V o=toO(p);V n=grad(p,m==1?.012f:.003f);
 V c=v(0,0,0);V h=nrm(sub(Lk,rd));
 if(m==1){float e=.013f;V q=mul(o,11);float f0=fbm(q,3);V g=v(fbm(add(q,v(11*e*3,0,0)),3)-f0,fbm(add(q,v(0,11*e*3,0)),3)-f0,fbm(add(q,v(0,0,11*e*3)),3)-f0);g=toW(g);n=nrm(sub(n,mul(g,fresh>.5f?.75f:.95f)));
  float a=.33f+.16f*fbm(mul(o,2.2f),3)+.12f*f0;float sp=noise(mul(o,38));a*=1+.22f*sp;if(fresh>.5f)a=a*1.12f+.06f;V al=mul(v(.86f,.93f,1.10f),a);
  float dk=mx(dot(n,Lk),0),sh=dk>0?shadow(add(p,mul(n,.02f)),Lk):0,oc=ao(p,n);
  c=mul(v(al.x*2.55f,al.y*2.6f,al.z*2.7f),dk*sh);c=add(c,mul(v(al.x*.55f,al.y*.40f,al.z*1.5f),mx(dot(n,Lr),0)*oc*1.25f));
  c=add(c,mul(v(al.x*.16f,al.y*.22f,al.z*.38f),oc*(.65f+.35f*n.y)));c=add(c,mul(v(.5f,.6f,.8f),powf(mx(dot(n,h),0),24)*sh*.12f));
  float rim=powf(1-mx(-dot(n,rd),0),4);c=add(c,mul(v(.10f,.16f,.34f),rim*oc));
  float k=9;if(T>D0&&T<D1)k=field(o,0)-prog(0,T);if(T>=F0&&T<F1)k=prog(2,T)-field(o,2);if(k<.09f){float g2=powf(cl(1-k/.09f,0,1),2);*glow=add(*glow,mul(glowc(),g2*1.7f));}
 }else if(m==2){V on=toO(n);V al;float top=ss(.5f,.9f,on.y);float gx=cl((o.x-o.z)*.25f+.5f,0,1);V tc=gx<.5f?lpv(v(.20f,.10f,.78f),v(.05f,.22f,.95f),gx*2):lpv(v(.05f,.22f,.95f),v(.15f,.52f,1.0f),gx*2-1);
  float sx=ss(.5f,.9f,on.x);float hy=o.y*.5f+.5f;V sc=lpv(lpv(v(.012f,.016f,.035f),v(.03f,.05f,.11f),hy),lpv(v(.025f,.03f,.07f),v(.20f,.10f,.55f),hy),sx);al=lpv(sc,tc,top);
  float vein=fabsf(fbm(add(mul(o,1.7f),v(3,1,8)),4));vein=ss(.02f,.0f,vein)*ss(-.15f,.35f,noise(mul(o,1.9f)));al=add(al,mul(v(.10f,.16f,.30f),vein*.28f));
  float dk=mx(dot(n,Lk),0),sh=dk>0?shadow(add(p,mul(n,.02f)),Lk):0,oc=ao(p,n);c=add(mul(al,1.15f*dk*sh+.30f),v(0,0,0));
  V r=sub(rd,mul(n,2*dot(rd,n)));float fr=.05f+.95f*powf(1-mx(-dot(n,rd),0),5);c=add(c,mul(env(r),fr*1.6f+.10f));c=mul(c,(.45f+.55f*oc)*1.75f);
  float a=fabsf(o.x),b=fabsf(o.y),d=fabsf(o.z);float mid=a>b?(b>d?b:(a>d?d:a)):(a>d?a:(b>d?d:b));float ed=ss(.955f,.995f,mid);float on2=ss(D1-.1f,D1+.5f,T);*glow=add(*glow,mul(v(.42f,.72f,1.25f),ed*(.5f+1.3f*on2)));
  float sw=(o.x-o.z)*.5f+o.y*.6f-lp(-2.6f,2.6f,(T-6.05f)/.9f);*glow=add(*glow,mul(v(.55f,.7f,1.0f),expf(-sw*sw*14)*.55f));
  if(T>E0){float k=field(o,1)-prog(1,T);if(k<.09f){float g2=powf(cl(1-k/.09f,0,1),2);*glow=add(*glow,mul(glowc(),g2*1.7f));}}
 }else{V al=m==3?v(.50f,.56f,.66f):m==4?v(.10f,.13f,.21f):v(.30f,.17f,.72f);float dk=mx(dot(n,Lk),0),sh=dk>0?shadow(add(p,mul(n,.02f)),Lk):0;V r=sub(rd,mul(n,2*dot(rd,n)));c=mul(al,1.7f*dk*sh+.28f);c=add(c,mul(env(r),m==3?.9f:.28f));c=add(c,mul(v(1,1,1),powf(mx(dot(n,h),0),50)*sh*.7f));}
 return c;}
static V flo(V p,V rd,float*al){float r=sqrtf(p.x*p.x+p.z*p.z);*al=1-ss(1.5f,7.2f,r);if(*al<=0)return v(0,0,0);
 float fx=p.x-floorf(p.x),fz=p.z-floorf(p.z);int k=((int)floorf(p.x)+(int)floorf(p.z))&1;float e=mn(mn(fx,1-fx),mn(fz,1-fz));float ln=1-ss(.008f,.022f,e);
 V c=k?v(.030f,.042f,.082f):v(.008f,.011f,.022f);c=add(c,mul(v(.03f,.045f,.09f),ln));float sh=r<4.5f?shadow(add(p,v(0,.01f,0)),Lk):1;float oc=1;if(r<2.6f){float d=map(add(p,v(0,.25f,0)));oc=cl(d/.25f,0,1)*.75f+.25f;}
 c=mul(c,(.22f+1.0f*sh)*oc);c=add(c,mul(c,.01f*(1+noise(mul(p,30)))));
 /* reflejo */ if(r<3.6f){V q=v(rd.x,-rd.y,rd.z);float t=.02f;for(int i=0;i<40;i++){float d=map(add(p,mul(q,t)));if(d<.006f){V g=v(0,0,0);V s=shade(add(p,mul(q,t)),q,&g);c=add(c,mul(add(s,g),.10f*(1-ss(0,2.2f,t))));break;}t+=mx(d,.012f);if(t>5)break;}}
 return c;}
/* ---- particulas ---- */
static float *im,*zb;
static void splat(float x,float y,float z,float r,V c,float a){int x0=floorf(x-r*2.2f),x1=ceilf(x+r*2.2f),y0=floorf(y-r*2.2f),y1=ceilf(y+r*2.2f);if(x1<0||y1<0||x0>=W||y0>=H)return;
 for(int j=mx(y0,0);j<=mn(y1,H-1);j++)for(int i=mx(x0,0);i<=mn(x1,W-1);i++){if(zb[j*W+i]<z-.03f)continue;float dx=i+.5f-x,dy=j+.5f-y;float w=expf(-(dx*dx+dy*dy)/(r*r))*a;float*q=im+(j*W+i)*3;q[0]+=c.x*w;q[1]+=c.y*w;q[2]+=c.z*w;}}
static void smoke(V p,float r,V c,float a){float x,y,z;if(a<=0||!proj(p,&x,&y,&z))return;r*=FU*CD/z;int x0=mx(floorf(x-r),0),x1=mn(ceilf(x+r),W-1),y0=mx(floorf(y-r),0),y1=mn(ceilf(y+r),H-1);
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float dx=(i-x)/r,dy=(j-y)/r,d=dx*dx+dy*dy;if(d>=1)continue;float zz=zb[j*W+i];float so=cl((zz-z+.35f)/.7f,0,1);if(so<=0)continue;float w=(1-d)*(1-d)*a*so*cl(.55f+1.1f*noise(v(i*.022f+p.x*3,j*.022f-T*.6f,p.z*3+T*.4f))+.5f*noise(v(i*.06f,j*.06f,T+p.x)),0,1.4f);w=mn(w,.95f);float*q=im+(j*W+i)*3;q[0]=lp(q[0],c.x,w);q[1]=lp(q[1],c.y,w);q[2]=lp(q[2],c.z,w);}}
#define NM 95000
static V mA[NM],mB[NM],mC[NM],mD[NM],vA[NM],vC[NM];static float sA[NM],sC[NM],eD[NM];static char kB[NM];static float br[NM];
static V turb(V p,float t){return v(noise(add(mul(p,1.3f),v(t,3,1))),noise(add(mul(p,1.3f),v(5,t,9))),noise(add(mul(p,1.3f),v(2,8,t))));}
static V surf(int k){for(;;){V p=v(rs()*2.1f,rs()*1.55f+.5f,rs()*2.1f);if(k==1){int a=rn()*3;float s=rn()<.5f?-1:1;p=v(rs(),rs(),rs());if(rn()<.28f){/* aristas */if(a==0){p.x=s;p.y=rn()<.5f?-1:1;}else if(a==1){p.y=s;p.z=rn()<.5f?-1:1;}else{p.z=s;p.x=rn()<.5f?-1:1;}}else{if(a==0)p.x=s;else if(a==1)p.y=s;else p.z=s;}return p;}
  float d=0;for(int i=0;i<9;i++){d=rock(p);if(k==0)d=cuts(p,d,15);float e=.02f;V g=v(0,0,0);float q;q=rock(add(p,v(e,0,0)));if(k==0)q=cuts(add(p,v(e,0,0)),q,15);g.x=q-d;q=rock(add(p,v(0,e,0)));if(k==0)q=cuts(add(p,v(0,e,0)),q,15);g.y=q-d;q=rock(add(p,v(0,0,e)));if(k==0)q=cuts(add(p,v(0,0,e)),q,15);g.z=q-d;p=sub(p,mul(nrm(g),d*.95f));}
  if(fabsf(d)<.02f)return p;}}
static V camp(float a,float b,float d){return add(add(mul(R,a),mul(U,b)),mul(F,d));}
static V emblem(){float q=rn(),w=rs()*.011f;float s=rn()<.5f?-1:1;V p; /* compas sobre la piedra, escuadra debajo */
 V hin=v(0,2.42f,0);if(q<.50f){V e=v(1.72f*s,-.92f,0);float u=powf(rn(),.92f);float th=.055f*(1-u*.9f);float side=rn()<.5f?-1:1;V d=nrm(sub(e,hin));V nn=v(-d.y,d.x,0);p=add(add(hin,mul(sub(e,hin),u)),mul(nn,side*th+w));}
 else if(q<.58f){float a=rn()*6.2832f,r=.13f+w;p=add(hin,v(cosf(a)*r,sinf(a)*r,0));}
 else if(q<.66f){float a=-1.5708f+rs()*.462f,r=1.75f+w;p=add(hin,v(cosf(a)*r,sinf(a)*r,0));}
 else{V c=v(0,-2.22f,0);V e=v(2.15f*s,-.98f,0);float u=rn();float in=rn();V d=nrm(sub(e,c));V nn=v(-d.y*s,d.x*s,0);if(in<.08f){u=1;p=add(add(c,sub(e,c)),mul(nn,rn()*.17f));}else p=add(add(c,mul(sub(e,c),in<.54f?u:lp(.075f,1,u))),mul(nn,(in<.54f?0:.17f)+w));}
 if(q<.66f)return camp(p.x,p.y,rs()*.02f);float k=(CD-3.f)/CD;return camp(p.x*k,p.y*k,-3+rs()*.02f);}
static void initp(){sd=9173;for(int i=0;i<NM;i++){mA[i]=surf(0);mC[i]=surf(1);mD[i]=surf(2);kB[i]=i<30000;mB[i]=emblem();
  V o=nrm(v(mA[i].x,mA[i].y*.6f+.3f,mA[i].z));vA[i]=add(mul(o,.5f+1.3f*rn()*rn()),v(rs()*.35f,.35f+rn()*.6f,rs()*.35f));o=nrm(v(mC[i].x,mC[i].y*.5f,mC[i].z));vC[i]=add(mul(o,.5f+1.6f*rn()*rn()),v(rs()*.4f,.2f+rn()*.5f,rs()*.4f));
  sA[i]=D0+(field(mA[i],0)-.02f)/.96f*(D1-D0);sC[i]=E0+(field(mC[i],1)-.02f)/.96f*(E1-E0);eD[i]=F0+(field(mD[i],2)-.02f)/.96f*(F1-F0);br[i]=.35f+rn()*rn()*1.5f;}}
static V colp(float f,float b){V c=lpv(v(.34f,.44f,.66f),v(.62f,.80f,1.15f),f);return mul(c,b);}
#define ND 3600
#define NK 19
static struct{V p,vel;float l,b;}du[15][ND];static struct{V p,vel,ax;float s,w;V k[8];}ck[15][NK];
static void inith(){sd=4711;for(int h=0;h<15;h++){V n=v(CU[h][0],CU[h][1],CU[h][2]);float a=ang(HT[h]);ca=cosf(a);sa=sinf(a);V nw=toW(n);
  /* punto de impacto: material retirado mas cercano a la camara */ V best=mul(n,CU[h][3]);float bs=-1e9;V cv=toO(mul(F,-1));
  V pool[400];int np=0;for(int q=0;q<400000&&np<400;q++){V p=v(rs()*2.1f,rs()*1.55f+.5f,rs()*2.1f);float c=dot(n,p)-CU[h][3];if(c<0||c>.5f)continue;float d=rock(p);if(d>0)continue;if(cuts(p,d,h)>0)continue;pool[np++]=p;float s=dot(p,cv)*.8f-c*1.5f+dot(p,n)*.3f;if(s>bs){bs=s;best=p;}}
  if(!np)pool[np++]=best;V m=v(0,0,0);for(int i=0;i<np;i++)m=add(m,mul(pool[i],1.f/np));hp[h]=lpv(best,m,.45f);
  V side=dot(toW(hp[h]),R)<-.25f?mul(R,-1):R;ha[h]=nrm(add(add(mul(n,.35f),v(0,.75f,0)),toO(add(mul(side,dot(side,R)<0?.42f:.85f),mul(F,-.35f)))));
  float g=h<3?1.35f:1;for(int i=0;i<ND;i++){V p=toW(pool[(int)(rn()*np)]);V r=nrm(v(rs(),rs(),rs()));float sp=rn();du[h][i].p=p;du[h][i].vel=add(add(mul(nw,(.3f+1.7f*sp*sp)*g),mul(r,.2f+.75f*sp*g)),v(0,.35f+rn()*.8f,0));du[h][i].l=.45f+rn()*1.1f;du[h][i].b=.3f+rn()*rn()*1.5f;}
  for(int i=0;i<NK;i++){V r=nrm(v(rs(),rs(),rs()));ck[h][i].p=toW(pool[(int)(rn()*np)]);float sp=rn();ck[h][i].vel=add(add(mul(nw,.5f+1.0f*sp),mul(r,.4f)),v(0,.35f+rn()*.8f,0));ck[h][i].s=(.022f+.12f*powf(rn(),3.2f))*(h<8?1.15f:.9f);ck[h][i].w=rs()*6;ck[h][i].ax=nrm(v(rs(),rs(),rs()));
   for(int k=0;k<8;k++){ck[h][i].k[k]=v((k&1?1:-1)*(.55f+.5f*rn()),(k&2?1:-1)*(.35f+.45f*rn()),(k&4?1:-1)*(.5f+.5f*rn()));}}}}
static V rota(V p,V a,float t){float c=cosf(t),s=sinf(t);return add(add(mul(p,c),mul(crs(a,p),s)),mul(a,dot(a,p)*(1-c)));}
#define SS 2
static float *hi,*hz;
static void tri(V a,V b,V c,V col){float x[3],y[3],z[3];V q[3]={a,b,c};for(int i=0;i<3;i++){if(!proj(q[i],x+i,y+i,z+i))return;x[i]*=SS;y[i]*=SS;}float ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]);if(fabsf(ar)<1e-4f)return;
 int x0=mx(floorf(mn(x[0],mn(x[1],x[2]))),0),x1=mn(ceilf(mx(x[0],mx(x[1],x[2]))),W*SS-1),y0=mx(floorf(mn(y[0],mn(y[1],y[2]))),0),y1=mn(ceilf(mx(y[0],mx(y[1],y[2]))),H*SS-1);
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float px=i+.5f,py=j+.5f;float u=((x[1]-px)*(y[2]-py)-(x[2]-px)*(y[1]-py))/ar,w=((x[2]-px)*(y[0]-py)-(x[0]-px)*(y[2]-py))/ar,r=1-u-w;if(u<0||w<0||r<0)continue;float zz=u*z[0]+w*z[1]+r*z[2];float*Z=hz+j*W*SS+i;if(zz<*Z){*Z=zz;float*o=hi+(j*W*SS+i)*3;o[0]=col.x;o[1]=col.y;o[2]=col.z;}}}
static void chips(){static const int f[12][3]={{0,2,3},{0,3,1},{4,5,7},{4,7,6},{0,1,5},{0,5,4},{2,6,7},{2,7,3},{0,4,6},{0,6,2},{1,3,7},{1,7,5}};
 for(int h=0;h<15;h++){float t=T-HT[h];if(t<0||T>D1+.3f)continue;for(int i=0;i<NK;i++){V p=ck[h][i].p,q=ck[h][i].vel;float s=ck[h][i].s;float dl=D0+.05f+.5f*(i%17)/17.f;s*=1-ss(dl,dl+.3f,T);if(s<.004f)continue;
   float fl=-1+ck[h][i].s*.55f;/* caida + un rebote */float gg=7.5f;float tl=(q.y+sqrtf(mx(q.y*q.y+2*gg*(p.y-fl),0)))/gg;float tt=t,y,rot;float hx;if(t<tl){y=p.y+q.y*t-.5f*gg*t*t;hx=t;rot=t;}else{float vy=(gg*tl-q.y)*.28f;tt=t-tl;float t2=2*vy/gg;hx=tl+.35f*(1-expf(-tt*4))*.6f;if(tt<t2)y=fl+vy*tt-.5f*gg*tt*tt;else y=fl;rot=tl+mn(tt,t2)*.6f;}
   V c=v(p.x+q.x*hx*.75f,y,p.z+q.z*hx*.75f);V k[8];for(int j=0;j<8;j++)k[j]=add(c,mul(rota(ck[h][i].k[j],ck[h][i].ax,rot*ck[h][i].w),s));
   for(int j=0;j<12;j++){V a=k[f[j][0]],b=k[f[j][1]],d=k[f[j][2]];V n=nrm(crs(sub(b,a),sub(d,a)));V ce=mul(add(a,add(b,d)),1/3.f);if(dot(n,sub(ce,c))<0)n=mul(n,-1);if(dot(n,F)>0)continue;float dk=mx(dot(n,Lk),0);tri(a,b,d,add(mul(v(.90f,.98f,1.12f),dk*.95f+.05f),mul(v(.18f,.12f,.5f),mx(dot(n,Lr),0)*.6f)));}}}}
static void particles(){float x,y,z;
 /* polvo de cada golpe */ for(int h=0;h<15;h++){float t=T-HT[h];if(t<0||t>1.7f)continue;for(int i=0;i<ND;i++){float l=du[h][i].l;if(t>l)continue;float dr=2.6f,e=(1-expf(-dr*t))/dr;V p=add(du[h][i].p,mul(du[h][i].vel,e));p.y-=.55f*t*t;V u=turb(p,T*.8f);p=add(p,mul(u,.45f*t));if(p.y<-1)p.y=-1+.02f*rn();if(!proj(p,&x,&y,&z))continue;float a=(1-t/l);splat(x,y,z,.62f,colp(du[h][i].b*.5f,du[h][i].b*.55f),a*mn(1,t*30+.4f));}
  float s=t/1.25f;if(s<1){V n=toW(v(CU[h][0],CU[h][1],CU[h][2])),b=toW(hp[h]);for(int i=0;i<7;i++){sd=h*131+i*17+5;rn();rn();V o=v(rs(),rs()*.6f+.25f,rs());V p=add(b,mul(add(mul(n,.8f),mul(o,.75f)),(1-expf(-3.2f*t))*.9f));p.y+=.15f*t;smoke(p,(.22f+.75f*(1-expf(-3*t)))*(h<3?1.25f:h<8?1:.8f),v(.20f,.245f,.34f),.6f*powf(1-s,1.5f));}}
  if(t<.1f){V b=toW(hp[h]);if(proj(b,&x,&y,&z)){splat(x,y,z-3,9,v(.35f,.6f,1.1f),.4f*(1-t/.1f));}}}
 /* la corteza se deshace -> compas y escuadra */ if(T>D0&&T<E1+.6f)for(int i=0;i<NM;i++){float t=T-sA[i];if(t<0)continue;V s=toW(mA[i]);float e=(1-expf(-1.9f*t))/1.9f;V p=add(s,mul(vA[i],e*1.5f));p=add(p,mul(turb(p,T*.7f),.75f*ss(0,.9f,t)));if(p.y<-1)p.y=-1;float a;
   if(kB[i]){float q=ss(D0+.55f+.25f*(i%97)/97.f,D1+.55f+.35f*(i%89)/89.f,T);q=q*q*(3-2*q);p=lpv(p,mB[i],q);p=add(p,mul(turb(mul(mB[i],2),T*.5f),.012f*q));a=mn(1,t*8)*lp(1.5f,.21f,q)*(1-ss(E0-.15f,E0+.5f,T));if(T>E0-.15f){float o=T-E0+.15f;p=add(p,mul(add(vC[i],mul(turb(p,T),1.4f)),o*o*.9f));}
    if(a<=0||!proj(p,&x,&y,&z))continue;splat(x,y,z,.62f,lpv(colp(.55f,br[i]),mul(p.y>.1f||1?v(.62f,.60f,1.25f):v(0,0,0),br[i]),q*.65f),a);}
   else{float l=.9f+.9f*(i%101)/101.f;if(t>l)continue;a=mn(1,t*8)*powf(1-t/l,1.3f);if(!proj(p,&x,&y,&z))continue;splat(x,y,z,.62f,colp(.45f,br[i]),a*1.25f);}}
 /* piedra pulida -> polvo -> piedra bruta */ if(T>E0)for(int i=0;i<NM;i++){float t=T-sC[i];if(t<0)continue;float A=ang(sC[i]),c0=cosf(A),s0=sinf(A);V o=mC[i];V s=v(o.x*c0-o.z*s0,o.y,o.x*s0+o.z*c0);float e=(1-expf(-1.7f*t))/1.7f;V p=add(s,mul(vC[i],e*1.7f));p=add(p,mul(turb(p,T*.6f),.95f*ss(0,.7f,t)));
   float q=cl((T-(eD[i]-.75f))/.75f,0,1);q=q*q*(3-2*q);V d=toW(mD[i]);V w=v(p.x*cosf(q*.9f)-p.z*sinf(q*.9f),p.y,p.x*sinf(q*.9f)+p.z*cosf(q*.9f));p=lpv(w,d,q*q);float a=mn(1,t*8)*(1-ss(eD[i]+.02f,eD[i]+.28f,T));if(a<=0||!proj(p,&x,&y,&z))continue;splat(x,y,z-.05f,.62f,lpv(mul(v(.40f,.50f,1.2f),br[i]),colp(.5f,br[i]),ss(0,.6f,t)),a*.62f);}
 /* motas en el aire (ciclicas) */ sd=555;for(int i=0;i<260;i++){float a=rs()*4.5f,b=rs()*2.8f,c=rs()*2,ph=rn(),sp=1+(int)(rn()*2);float u=ph+sp*T/T_END;u-=floorf(u);V p=v(a+.35f*sinf(6.2832f*(u+ph)),b+.7f*(u-.5f),c);float k=sinf(3.14159f*u);k*=k;if(!proj(p,&x,&y,&z))continue;splat(x,y,z,.6f+.5f*ph,v(.35f,.5f,.8f),.55f*k*(.3f+ph));}}
static float aces(float x){x*=.46f;return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int c,char**a){W=atoi(a[1]);H=atoi(a[2]);CX=atof(a[3]);CY=atof(a[4]);FU=atof(a[5]);float fps=atof(a[6]);int f0=atoi(a[7]),f1=atoi(a[8]),st=atoi(a[9]);
 cam();Lk=nrm(v(.95f,1.25f,-.15f));Lr=nrm(v(-.75f,.25f,.55f));gr=malloc(4*G*G*G);for(int k=0;k<G;k++)for(int j=0;j<G;j++)for(int i=0;i<G;i++){float s=2*GB/(G-1);gr[(k*G+j)*G+i]=rockA(v(i*s-GB,j*s-GB,k*s-GB));}
 im=malloc(12*W*H);zb=malloc(4*W*H);hi=malloc(12*W*H*SS*SS);hz=malloc(4*W*H*SS*SS);initp();inith();float*bl=malloc(12*W*H),*b2=malloc(12*W*H);unsigned char*o=malloc(3*W*H);
 for(int f=f0;f<f1;f+=st){setT(f/fps);tools();
  /* sacudida */ float sx=0,sy=0;for(int h=0;h<15;h++){float t=T-HT[h];if(t>=0&&t<.22f){float k=(h<3?1.1f:.6f)*(1-t/.22f);sx+=k*sinf(t*95+h);sy+=k*.8f*cosf(t*80+h*2);}}float cx=CX,cy=CY;CX+=sx*FU/80;CY+=sy*FU/80;
  for(int j=0;j<H*SS;j++)for(int i=0;i<W*SS;i++){float px=((i+.5f)/SS-CX)/FU,py=(CY-(j+.5f)/SS)/FU;V rd=nrm(add(mul(F,CD),add(mul(R,px),mul(U,py))));V col=v(.0023f,.0033f,.0072f);float z=1e9;V g=v(0,0,0);
    float hd=expf(-(px*px+py*py)*.10f);col=add(col,mul(v(.006f,.010f,.026f),hd));
    int hit=0;float b=dot(CP,rd),cc=dot(CP,CP)-30.f;float ds=b*b-cc;float t=0;if(ds>0&&fabsf(px)<4.6f){t=-b-sqrtf(ds);float te=-b+sqrtf(ds);if(rd.y<0)te=mn(te,(-1-CP.y)/rd.y);for(int k=0;k<110&&t<te;k++){float d=map(add(CP,mul(rd,t)));if(d<.0025f){hit=1;break;}t+=mx(d,.004f);}}
    if(hit){V p=add(CP,mul(rd,t));col=shade(p,rd,&g);col=add(col,g);z=t*dot(rd,F);}
    else if(rd.y<0){float tf=(-1-CP.y)/rd.y;V p=add(CP,mul(rd,tf));float al;V q=flo(p,rd,&al);col=lpv(col,q,al);z=tf*dot(rd,F);}
    float*q=hi+(j*W*SS+i)*3;q[0]=col.x;q[1]=col.y;q[2]=col.z;hz[j*W*SS+i]=z;}
  chips();
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float s[3]={0,0,0},z=1e9;for(int k=0;k<SS*SS;k++){int u=(j*SS+k/SS)*W*SS+i*SS+k%SS;for(int e=0;e<3;e++){float w=hi[u*3+e];s[e]+=w/(1+w);}z=mn(z,hz[u]);}for(int e=0;e<3;e++){float w=s[e]/(SS*SS);im[(j*W+i)*3+e]=w/(1-w+1e-5f);}zb[j*W+i]=z;}
  particles();CX=cx;CY=cy;
  /* resplandor */ for(int k=0;k<W*H*3;k++)bl[k]=mx(im[k]-1.5f,0);float sg=FU*.13f;int r=sg*2.5f;float kr[256],su=0;for(int k=-r;k<=r;k++)su+=kr[k+r]=expf(-k*k/(2*sg*sg));for(int k=0;k<=2*r;k++)kr[k]/=su;
  memset(b2,0,12*W*H);for(int j=0;j<H;j++)for(int k=-r;k<=r;k++){float w=kr[k+r];for(int i=mx(0,-k);i<mn(W,W-k);i++)for(int e=0;e<3;e++)b2[(j*W+i)*3+e]+=w*bl[(j*W+i+k)*3+e];}
  memset(bl,0,12*W*H);for(int j=0;j<H;j++)for(int k=-r;k<=r;k++){if(j+k<0||j+k>=H)continue;float w=kr[k+r];float*A=bl+j*W*3,*B=b2+(j+k)*W*3;for(int i=0;i<W*3;i++)A[i]+=w*B[i];}
  for(int k=0;k<W*H*3;k++)o[k]=powf(aces(im[k]+bl[k]*.8f),1/2.2f)*255+.5f;
  char n[64];sprintf(n,"f/%04d.ppm",f);FILE*q=fopen(n,"wb");fprintf(q,"P6\n%d %d\n255\n",W,H);fwrite(o,1,3*W*H,q);fclose(q);}
 return 0;}
