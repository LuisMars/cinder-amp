// Forward and backward pass of a gated dilated stack, one AVX-512 register per time step. n channels (<=16), layers with dilation 1,2,4..., 3 taps.
// Per layer weights, padded to 16 lanes: conv [3][n][2][16], bias [2][16], cond [ni][2][16], res [n][16], res bias [16], skip [n][16]
#include <immintrin.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
typedef __m512 V;
#define L(p) _mm512_loadu_ps(p)
#define ST(p,v) _mm512_storeu_ps(p,v)
#define B1(x) _mm512_set1_ps(x)
#define FMA _mm512_fmadd_ps
static inline V vexp(V x){x=_mm512_max_ps(_mm512_min_ps(x,B1(40)),B1(-40));V k=_mm512_roundscale_ps(_mm512_mul_ps(x,B1(1.44269504f)),0);V r=_mm512_fnmadd_ps(k,B1(.693359375f),x);r=_mm512_fnmadd_ps(k,B1(-2.12194440e-4f),r);
 V p=B1(1.3888889e-3f);p=FMA(p,r,B1(8.3333333e-3f));p=FMA(p,r,B1(4.1666667e-2f));p=FMA(p,r,B1(.16666667f));p=FMA(p,r,B1(.5f));p=FMA(p,r,B1(1));p=FMA(p,r,B1(1));return _mm512_scalef_ps(p,k);}
static inline V sig(V x){return _mm512_div_ps(B1(1),_mm512_add_ps(B1(1),vexp(_mm512_sub_ps(_mm512_setzero_ps(),x))));}
static inline V th(V x){return _mm512_fmsub_ps(B1(2),sig(_mm512_add_ps(x,x)),B1(1));}
int lsz(int n,int ni){return 16*(3*n*2+2+ni*2+n+1+n);}
static float*al(size_t n){float*p;if(posix_memalign((void**)&p,64,n*4+256))abort();return p;}
// H: (NL+1) x T x 16 , Z: NL x T x 16, A: NL x T x 32 (tanh, sigmoid)
void fwd(int B,int T,int n,int ni,int NL,const float*h0,const float*c,const float*W,float*S,float*H,float*A){int P=lsz(n,ni);
#pragma omp parallel for schedule(dynamic)
 for(int q=0;q<B;q++){_mm_setcsr(_mm_getcsr()|0x8040);size_t t16=(size_t)T*16;float*Hq=H+q*NL*t16,*Aq=A+q*NL*t16*2,*Sq=S+q*t16;const float*cq=c+(size_t)q*T*ni;float*cur=al(t16);memcpy(cur,h0+q*t16,t16*4);memset(Sq,0,t16*4);static const float zero[16];
  for(int l=0;l<NL;l++){const float*w=W+l*P,*wb=w+96*n,*wm=wb+32,*wr=wm+32*ni,*wrb=wr+16*n,*wk=wrb+16;int d=1<<l;float*h=Hq+l*t16,*a=Aq+l*t16*2;memcpy(h,cur,t16*4);
   for(int t=0;t<T;t++){V x=L(wb),y=L(wb+16);for(int j=0;j<3;j++){int u=t-(2-j)*d;if(u<0)continue;const float*s=h+(size_t)u*16,*v=w+j*n*32;for(int b=0;b<n;b++){V f=B1(s[b]);x=FMA(f,L(v+b*32),x);y=FMA(f,L(v+b*32+16),y);}}
    for(int b=0;b<ni;b++){V f=B1(cq[(size_t)t*ni+b]);x=FMA(f,L(wm+b*32),x);y=FMA(f,L(wm+b*32+16),y);}
    x=th(x);y=sig(y);ST(a+(size_t)t*32,x);ST(a+(size_t)t*32+16,y);float z[16]__attribute__((aligned(64)));_mm512_store_ps(z,_mm512_mul_ps(x,y));V s=L(Sq+(size_t)t*16),g=_mm512_add_ps(L(cur+(size_t)t*16),L(wrb));
    for(int b=0;b<n;b++){V f=B1(z[b]);s=FMA(f,L(wk+b*16),s);g=FMA(f,L(wr+b*16),g);}ST(Sq+(size_t)t*16,s);ST(cur+(size_t)t*16,g);}}
  free(cur);}}
void bwd(int B,int T,int n,int ni,int NL,const float*c,const float*W,const float*dS,const float*H,const float*A,float*dh0,float*G,int wg){int P=lsz(n,ni);size_t t16=(size_t)T*16;
 // transposed weights
 float*X=al((size_t)NL*(3*32*16+2*16*16));for(int l=0;l<NL;l++){const float*w=W+l*P,*wr=w+96*n+32+32*ni,*wk=wr+16*n+16;float*x=X+l*(3*32*16+512);memset(x,0,(3*32*16+512)*4);for(int j=0;j<3;j++)for(int o=0;o<32;o++)for(int b=0;b<n;b++)x[(j*32+o)*16+b]=w[(j*n+b)*32+o];for(int o=0;o<n;o++)for(int b=0;b<n;b++){x[1536+o*16+b]=wr[b*16+o];x[1536+256+o*16+b]=wk[b*16+o];}}
 int nt=omp_get_max_threads();float*GG=al((size_t)nt*NL*P);memset(GG,0,(size_t)nt*NL*P*4);
#pragma omp parallel for schedule(dynamic)
 for(int q=0;q<B;q++){_mm_setcsr(_mm_getcsr()|0x8040);float*dh=dh0+q*t16;memset(dh,0,t16*4);const float*cq=c+(size_t)q*T*ni,*dq=dS+q*t16;float*da=al(t16*2);
  for(int l=NL-1;l>=0;l--){const float*x=X+l*2048,*h=H+(q*(size_t)NL+l)*t16,*a=A+(q*(size_t)NL+l)*t16*2;int d=1<<l;float*g=GG+((size_t)omp_get_thread_num()*NL+l)*P,*gb=g+96*n,*gm=gb+32,*gr=gm+32*ni,*grb=gr+16*n,*gk=grb+16;
   for(int t=0;t<T;t++){const float*s=dq+(size_t)t*16,*r=dh+(size_t)t*16;V z=_mm512_setzero_ps();for(int o=0;o<n;o++){z=FMA(B1(r[o]),L(x+1536+o*16),z);z=FMA(B1(s[o]),L(x+1792+o*16),z);}
    V u=L(a+(size_t)t*32),v=L(a+(size_t)t*32+16);ST(da+(size_t)t*32,_mm512_mul_ps(_mm512_mul_ps(z,v),_mm512_fnmadd_ps(u,u,B1(1))));ST(da+(size_t)t*32+16,_mm512_mul_ps(_mm512_mul_ps(z,u),_mm512_mul_ps(v,_mm512_sub_ps(B1(1),v))));}
   if(wg){int t=0;for(;t+4<=T;t+=4){const float*s=dq+(size_t)t*16,*r=dh+(size_t)t*16,*e=da+(size_t)t*32;float z[64]__attribute__((aligned(64)));V S0[4],R0[4],E0[4],E1[4];for(int i=0;i<4;i++){_mm512_store_ps(z+16*i,_mm512_mul_ps(L(a+(size_t)(t+i)*32),L(a+(size_t)(t+i)*32+16)));S0[i]=L(s+16*i);R0[i]=L(r+16*i);E0[i]=L(e+32*i);E1[i]=L(e+32*i+16);}
     for(int b=0;b<n;b++){V p=L(gk+b*16),y=L(gr+b*16);for(int i=0;i<4;i++){V f=B1(z[16*i+b]);p=FMA(f,S0[i],p);y=FMA(f,R0[i],y);}ST(gk+b*16,p);ST(gr+b*16,y);}
     V p=L(grb),y0=L(gb),y1=L(gb+16);for(int i=0;i<4;i++){p=_mm512_add_ps(p,R0[i]);y0=_mm512_add_ps(y0,E0[i]);y1=_mm512_add_ps(y1,E1[i]);}ST(grb,p);ST(gb,y0);ST(gb+16,y1);
     for(int b=0;b<ni;b++){V p=L(gm+b*32),y=L(gm+b*32+16);for(int i=0;i<4;i++){V f=B1(cq[(size_t)(t+i)*ni+b]);p=FMA(f,E0[i],p);y=FMA(f,E1[i],y);}ST(gm+b*32,p);ST(gm+b*32+16,y);}
     for(int j=0;j<3;j++){int u=t-(2-j)*d;if(u<0)continue;const float*hh=h+(size_t)u*16;float*gw=g+j*n*32;for(int b=0;b<n;b++){V p=L(gw+b*32),y=L(gw+b*32+16);for(int i=0;i<4;i++){V f=B1(hh[16*i+b]);p=FMA(f,E0[i],p);y=FMA(f,E1[i],y);}ST(gw+b*32,p);ST(gw+b*32+16,y);}}}}
   // dh stays for the residual path; add what flows through the convolution
   for(int t=0;t<T;t++){V z=L(dh+(size_t)t*16);for(int j=0;j<3;j++){int u=t+(2-j)*d;if(u>=T)continue;const float*e=da+(size_t)u*32,*y=x+j*512;for(int o=0;o<n;o++){z=FMA(B1(e[o]),L(y+o*16),z);z=FMA(B1(e[16+o]),L(y+(16+o)*16),z);}}ST(dh+(size_t)t*16,z);}}
  free(da);}
 if(wg){memset(G,0,(size_t)NL*P*4);for(int k=0;k<nt;k++)for(int i=0;i<NL*P;i++)G[i]+=GG[(size_t)k*NL*P+i];}free(GG);free(X);}
