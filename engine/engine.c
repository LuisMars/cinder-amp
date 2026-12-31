// Cinder modular amp engine. One source for the native trainer and the web page (WASM).
// Each triode is solved at component level (Koren plate model + grid current, second-order companion model, Newton).
// The tone stacks are solved as real RC networks. The power stage is solved too: phase inverter, output valves, transformer, speaker load, feedback and supply sag.
#define MAXS 10
#define NN 22             // nodes per network
#define NC 13              // capacitors per network
#define TAPS 32            // resampler taps per phase
#ifdef __wasm__
#define EXPORT(n) __attribute__((export_name(#n)))
static double fabs(double x){return __builtin_fabs(x);} static double sqrt(double x){return __builtin_sqrt(x);}
static double fmax(double a,double b){return a>b?a:b;}
void*memset(void*p,int c,unsigned long n){char*q=p;while(n--)*q++=c;return p;}
void*memcpy(void*d,const void*s,unsigned long n){char*a=d;const char*b=s;while(n--)*a++=*b++;return d;}
#else
#define EXPORT(n)
#include <math.h>
#include <string.h>
#endif
#include "jvm_net.h"
#include "p65_net.h"
#include "rect_net.h"
typedef union{double d;unsigned long long u;}DU;
static inline double ex(double x){if(x<-700)return 0;if(x>700)x=700;double k=__builtin_floor(x*1.4426950408889634+.5);
 double r=x-k*0.6931471805599453;double p=1+r*(1+r*(.5+r*(1./6+r*(1./24+r*(1./120+r*(1./720+r*(1./5040+r*(1./40320+r/362880))))))));
 DU q;q.u=(unsigned long long)((long long)k+1023)<<52;return p*q.d;}
static inline double ln(double x){DU q;q.d=x;int e=(int)(q.u>>52)-1023;q.u=(q.u&0xfffffffffffffULL)|0x3ff0000000000000ULL;double m=q.d;
 if(m>1.4142135623730951){m*=.5;e++;}double t=(m-1)/(m+1),t2=t*t;
 return e*0.6931471805599453+2*t*(1+t2*(1./3+t2*(1./5+t2*(1./7+t2*(1./9+t2*(1./11+t2*(1./13+t2/15)))))));}
static inline double th(double x){if(x>20)return 1;if(x<-20)return -1;double e=ex(2*x);return (e-1)/(e+1);}
static double sn(double x){x-=6.283185307179586*__builtin_floor(x/6.283185307179586+.5);double s=1;if(x<0){x=-x;s=-1;}if(x>1.5707963267948966)x=3.141592653589793-x;
 double q=x*x;return s*x*(1-q/6*(1-q/20*(1-q/42*(1-q/72*(1-q/110*(1-q/156))))));}
static double cs(double x){return sn(x+1.5707963267948966);}



// ---- tubes: Koren plate models ------------------------------------------------
typedef struct{double mu,ex,kg,kp,kvb;}Tube;
static const Tube TB[5]={{100,1.4,1060,600,300},{44,1.113,1192.4,409.96,300},{73.56,1.238,1327.4,457.7,6667},{60,1.35,460,300,300},{21.5,1.3,1180,84,300}}; // 12AX7, 12AY7, 5751, 12AT7, 12AU7
static inline void tube(const Tube*t,double vg,double vp,double*ip,double*dg,double*dp,double*ig,double*di){
 if(vp<1e-3)vp=1e-3; double q=1/sqrt(t->kvb+vp*vp),u=t->kp*(1/t->mu+vg*q),s,d;
 if(u>30){s=u;d=1;}else{double e=ex(u);d=e/(1+e);s=u<-30?e:ln(1+e);}
 double E=vp/t->kp*s+1e-30,pw=ex((t->ex-1)*ln(E)),c=2*t->ex/t->kg*pw; *ip=2/t->kg*pw*E;
 *dg=c*vp*d*q; *dp=c*(s/t->kp-vp*d*vg*vp*q*q*q)+1e-9;
 double w=13.9*vg;if(w<-30){*ig=0;*di=0;return;} double L,gd;if(w>30){L=w;gd=1;}else{double e=ex(w);gd=e/(1+e);L=ln(1+e);}
 L=L/13.9+1e-30;double pg=ex(.354*ln(L))*6.06e-4;*ig=pg*L;*di=1.354*pg*gd;}
// ---- networks between tubes: any R/C netlist, solved with nodal analysis --------
// Node 0 ground, 1 input, 2 output (next grid). M maps [vin, cap states, grid current] to [vout, input current, new cap states].
static double RR=0; // 0 backward Euler, 1 trapezoidal; just under 1 is second order in practice and damps ringing
typedef struct{int nc;double (*M)[NC+2],v[NC],u[NC],vin,ig,gd,vg;}Net; // v: capacitor companion state, u: capacitor voltage
static void netbuild(Net*n,const double*e,int ne,double dt){
 static double A[NN][NN+NC+2];memset(A,0,sizeof A);n->nc=0;int ca[NC],cb[NC];double cg[NC];
 for(int i=0;i<ne;i++,e+=4){int c=(int)e[0],a=(int)e[1],b=(int)e[2];double g=c?e[3]*(1+RR)/dt:1/e[3];
  if(a){A[a][a]+=g;if(b)A[a][b]-=g;}if(b){A[b][b]+=g;if(a)A[b][a]-=g;}
  if(c){int k=n->nc++;ca[k]=a;cb[k]=b;cg[k]=g;if(a)A[a][NN+1+k]+=g;if(b)A[b][NN+1+k]-=g;}}
 double row1[NN+NC+2];memcpy(row1,A[1],sizeof row1);           // current into node 1
 memset(A[1],0,sizeof A[1]);A[1][1]=1;A[1][NN]=1;A[2][NN+1+n->nc]-=1; // v1 = vin; grid current leaves node 2
 for(int i=1;i<NN;i++)if(fabs(A[i][i])<1e-15)A[i][i]+=1e-12;
 for(int i=1;i<NN;i++){int p=i;for(int r=i;r<NN;r++)if(fabs(A[r][i])>fabs(A[p][i]))p=r;
  for(int j=0;j<NN+NC+2;j++){double t=A[i][j];A[i][j]=A[p][j];A[p][j]=t;}
  double d=1/A[i][i];for(int j=0;j<NN+NC+2;j++)A[i][j]*=d;for(int r=1;r<NN;r++)if(r!=i&&A[r][i]!=0){double f=A[r][i];for(int j=0;j<NN+NC+2;j++)A[r][j]-=f*A[i][j];}}
 int w=n->nc+2;for(int j=0;j<w;j++){n->M[0][j]=A[2][NN+j];double c=0;for(int k=1;k<NN;k++)c+=row1[k]*A[k][NN+j];n->M[1][j]=c-(j>=1&&j<=n->nc?row1[NN+j]:0);
  for(int k=0;k<n->nc;k++)n->M[2+k][j]=(ca[k]?A[ca[k]][NN+j]:0)-(cb[k]?A[cb[k]][NN+j]:0);}
 for(int k=0;k<NC;k++)n->v[k]=n->u[k]=0;n->ig=n->gd=n->vg=n->vin=0;}
static inline double nethist(const Net*n,int r){double s=0;for(int k=0;k<n->nc;k++)s+=n->M[r][1+k]*n->v[k];return s;}
static inline void netcommit(Net*n,double vin,double ig){double o[NC];int c=n->nc;for(int k=0;k<c;k++){double s=n->M[2+k][0]*vin+n->M[2+k][1+c]*ig;for(int j=0;j<c;j++)s+=n->M[2+k][1+j]*n->v[j];o[k]=s;}for(int k=0;k<c;k++){n->u[k]=o[k];n->v[k]=o[k]+RR*(o[k]-n->v[k]);}}
// ---- triode with its input network and the network it drives --------------------
typedef struct{double Rk,Ck,Rp,Cp,Vb;int cf;const Tube*t;double vck,vcp,k,p,g;}Stage;
static int bad;static Stage S[MAXS];static Net W[MAXS+1];static int ns;static double MM[3][MAXS+1][NC+2][NC+2]; // networks at the base step, a quarter and a sixteenth
static inline void level(int l){for(int i=0;i<=ns;i++)W[i].M=MM[l][i];}
static double nadd[MAXS]; // correction volts at each grid
static inline double step(int j,double vin,double dt){Stage*s=S+j;Net*in=W+j;const Net*out=W+j+1;
 double a=in->M[0][0]*vin+nethist(in,0)+nadd[j],rg=in->M[0][in->nc+1]; // vg = a + rg*ig (rg<0)
 // load on the plate (or cathode, for a follower): the next network, linearised around its last grid current
 double Y=0,I=0; if(!(j+1<ns&&S[j+1].cf)){int c=out->nc;double rg2=out->M[0][c+1],b=out->M[1][c+1],h0=nethist(out,0),f=1/(1-rg2*out->gd);
  double ig0=(out->ig+out->gd*(h0-out->vg))*f; Y=out->M[1][0]+b*out->gd*out->M[0][0]*f; I=nethist(out,1)+b*ig0;}
 double g=s->g,k=s->k,p=s->p,Gk=s->Ck*(1+RR)/dt,Gp=s->Cp*(1+RR)/dt,ig=0,di=0,px=0,w=1;int it;
 for(it=0;it<80;it++){double ip,dg,dp;tube(s->t,g-k,p-k,&ip,&dg,&dp,&ig,&di);
  double r1=-(g-a-rg*ig),yk=1/s->Rk+Gk+(s->cf?Y:0),yp=1/s->Rp+Gp+(s->cf?0:Y);
  double r2=-(ip+ig-k/s->Rk-Gk*(k-s->vck)-(s->cf?Y*k+I:0)),r3=-((s->Vb-p)/s->Rp+Gp*((s->Vb-p)-s->vcp)-ip-(s->cf?0:Y*p+I));
  double a11=1-rg*di,a12=rg*di,a21=dg+di,a22=-dg-dp-di-yk,a23=dp,a31=-dg,a32=dg+dp,a33=-yp-dp;
  double m1=a22*a33-a23*a32,D=1/(a11*m1-a12*(a21*a33-a23*a31));
  double x1=(r1*m1-a12*(r2*a33-a23*r3))*D,x2=(a11*(r2*a33-a23*r3)-r1*(a21*a33-a23*a31))*D,x3=(a11*(a22*r3-r2*a32)-a12*(a21*r3-r2*a31)+r1*(a21*a32-a22*a31))*D;
  double m=fmax(fabs(x1),fmax(fabs(x2),fabs(x3)*.05)),l=m>5?5/m:1;if(it>12){if(x1*px<0)w=w>.1?w*.5:w;else if(w<1)w*=1.4;l*=w<1?w:1;}px=x1;g+=l*x1;k+=l*x2;p+=l*x3;if(m<5e-4&&w>=1||m<2e-6)break;}
 if(it==80)bad++;
 netcommit(in,vin,ig);in->ig=ig;in->gd=di;in->vg=g;s->vck=k+RR*(k-s->vck);s->vcp=s->Vb-p+RR*(s->Vb-p-s->vcp);s->g=g;s->k=k;s->p=p;return s->cf?k:p;}
// ---- power amp and speaker load (behavioural), graphic EQ -------------------------
typedef struct{double b0,b1,b2,a1,a2,z1,z2;}BQ;
static double qf(BQ*q,double x){double y=q->b0*x+q->z1;q->z1=q->b1*x-q->a1*y+q->z2;q->z2=q->b2*x-q->a2*y;return y;}
static void bq(BQ*q,int t,double f,double dB,double Q,double fs){ // 0 hp 1 lp 2 peak 3 loshelf 4 hishelf
 double A=ex(dB/40*2.302585092994046),w=6.283185307179586*f/fs,c=cs(w),al=sn(w)/2/Q,r=2*sqrt(A)*al,b0,b1,b2,a0,a1,a2;
 if(t<2){double s=t?-1:1;b0=b2=(1+s*c)/2;b1=-s*(1+s*c);a0=1+al;a1=-2*c;a2=1-al;}
 else if(t==2){b0=1+al*A;b1=a1=-2*c;b2=1-al*A;a0=1+al/A;a2=1-al/A;}
 else{double s=t==3?1:-1;b0=A*((A+1)-s*(A-1)*c+r);b1=s*2*A*((A-1)-s*(A+1)*c);b2=A*((A+1)-s*(A-1)*c-r);a0=(A+1)+s*(A-1)*c+r;a1=-s*2*((A-1)+s*(A+1)*c);a2=(A+1)+s*(A-1)*c-r;}
 q->b0=b0/a0;q->b1=b1/a0;q->b2=b2/a0;q->a1=a1/a0;q->a2=a2/a0;q->z1=q->z2=0;}

EXPORT(cfg) double*cfgbuf(void){static double c[1200];return c;}
static double DT;
// ---- power stage: phase inverter, push-pull output valves, transformer, reactive speaker, feedback, supply sag --------
// Pentodes: Koren form with the finite plate slope and grid current fitted to datasheets
typedef struct{double mu,ex,kg,kg2,kp,kvb,lam,gg,gx,pmax;}Pen;
static const Pen PT[8]={{9.558,1.341,1586.3,15479,33.63,11.75,.000597,1.8e-3,1.4,30},{11.13,1.36,872.93,3475.5,52.31,19.39,.00052,2.5e-3,1.4,25},{8.853,1.457,3959.9,30033,60.06,16.2,.000295,1.3e-3,1.4,14},
 {21.12,1.384,629.71,3358.1,94.04,18.86,.000381,2e-3,1.4,12},{8.436,1.341,902.47,25435,42.78,19.12,.000435,2.5e-3,1.4,40},{8.402,1.347,998.89,7038.7,43.68,19.13,.000435,2.5e-3,1.4,35},{8.439,1.343,1462.8,12134,42.96,18.77,.000352,1.8e-3,1.4,25},{8.788,1.348,884.74,7934.4,44.4,16.03,.000147,2.5e-3,1.4,25}}; // 6L6 EL34 6V6 EL84 KT88 6550 KT66 KT77
static inline double atn(double x){double t=x/(1+sqrt(1+x*x)),q=t*t;return 2*t*(1-q*(1./3-q*(1./5-q*(1./7-q*(1./9-q*(1./11-q/13))))));}
static inline void pent(const Pen*m,double n,double vg,double vs,double vp,double*ip,double*gp,double*is){
 if(vs<1)vs=1;double u=m->kp*(1/m->mu+vg/vs),l=u>30?u:(u<-30?ex(u):ln(1+ex(u))),e=vs/m->kp*l+1e-30,w=2*n*ex(m->ex*ln(e));
 double v=vp>0?vp:0,a=atn(v/m->kvb);*ip=w/m->kg*a*(1+m->lam*v);*gp=w/m->kg*((1+m->lam*v)*m->kvb/(m->kvb*m->kvb+v*v)+a*m->lam)+1e-9;if(vp<0)*ip+=vp**gp;*is=w/m->kg2;}
static inline void gridi(const Pen*m,double n,double vg,double*ig,double*gd){double w=10*vg;if(w<-25){*ig=*gd=0;return;}double e=w>30?0:ex(w),L=(w>30?w:ln(1+e))*.1+1e-30,g=w>30?1:e/(1+e),p=n*m->gg*ex((m->gx-1)*ln(L));*ig=p*L;*gd=m->gx*p*g;}
static struct{int pi,cb;const Tube*t;const Pen*v;double n,B0,Rt,Rk,R1,R2,Cc,nr,vo,Rn,Ra,Rb,Cp,Gcut,Rr,Cr,Rsup,Rg,Rs,bias,Rko,Lp,Le,Re,Gt,Lt,Ct,Bpi; // circuit
 double k,p1,p2,dk,d1,d2,dV,dg[2],vg[2],ig[2],gd[2],Ta,Na,V,B,Vs,Vk,vs,dvs,sl,sd[2],Csh,s[11],u[11];}X; // s: companion state of every capacitor and inductor, u: its true voltage or current
static void powerset(int keep){const double*c=cfgbuf()+24;X.pi=(int)c[0];X.t=TB+(int)c[1];X.v=PT+(int)c[2];X.n=c[3];X.B0=c[4];X.Rt=c[6];X.Rk=c[7];X.R1=c[8];X.R2=c[9];X.Cc=c[10];X.nr=sqrt(c[11]/c[12]);X.vo=sqrt(2*c[13]*c[12]);
 X.Rn=c[14];double pr=c[16]<0?0:c[16];X.Ra=c[15]*(1-pr)+30;X.Rb=c[15]*pr+30;X.Cp=c[16]<0?1e-15:c[25]>0?c[25]:.1e-6;X.cb=c[17]>0;X.Rr=c[19]*c[20]+1;X.Cr=c[19]>0?(c[26]>0?c[26]:4.7e-9):1;X.Rsup=c[21]*(.15+1.7*c[22]);X.Rg=c[23];X.Rs=5600/X.n;X.Bpi=25;
 X.Gcut=c[18]<0?0:250e3*(1-c[18])*(1-c[18])+300;
 double Z=c[12];X.Re=1*Z;X.Le=.0875e-3*Z;double w0=6.2832*c[24];X.Gt=1/(2.2*Z);X.Ct=1/(w0*.777*Z);X.Lt=.777*Z/w0;X.Lp=c[11]/(6.2832*(c[27]>0?c[27]:14));X.Csh=1/(6.2832*(c[28]>0?c[28]:28e3)*c[11]);
 // idle point: a fraction of the valve's rated plate dissipation, as a tech would set it
 double I=c[5]*X.v->pmax/X.B0*X.n,lo=-120,hi=0,ip,g,s;for(int i=0;i<40;i++){double m=(lo+hi)/2;pent(X.v,X.n,m,X.B0-10,X.B0,&ip,&g,&s);if(ip>I)hi=m;else lo=m;}pent(X.v,X.n,lo,X.B0-10,X.B0,&ip,&g,&s);
 if(X.cb){X.bias=0;X.Rko=-lo/(2*(ip+s));}else X.bias=lo;
 if(!keep){X.k=60;X.p1=X.p2=X.B0*.6;for(int i=0;i<11;i++)X.s[i]=X.u[i]=0;X.s[0]=X.s[1]=X.u[0]=X.u[1]=X.B0*.6-X.bias;X.vg[0]=X.vg[1]=X.bias;X.ig[0]=X.ig[1]=X.gd[0]=X.gd[1]=0;X.Ta=X.pi?X.B0*.2:40;X.Na=X.V=0;X.dk=X.d1=X.d2=X.dV=X.dg[0]=X.dg[1]=X.vs=X.dvs=X.sd[0]=X.sd[1]=0;X.sl=0;X.B=X.B0;X.Vs=X.B0-10;X.Vk=X.cb?-lo:0;}
}
typedef struct{double k,p1,p2,N,T,vg[2],ig[2],gd[2],V,Ia,Ib,sc,vs,sa,sb;}PS;
// one pass through the stage for a guess of the speaker voltage; nothing is committed
static void powerpass(double vin,double vfb,double h_,PS*o){double dt=h_/(1+RR);double k=X.k+X.dk,p1=X.p1+X.d1,p2=X.p2+X.d2,B1=X.Vs-X.Bpi,Gc=X.Cc/dt;
 double Lg[2]={X.gd[0],X.gd[1]},Li[2]={X.ig[0],X.ig[1]},Lv[2]={X.vg[0],X.vg[1]};int again=0;resolve:;double Y[2],J[2];for(int j=0;j<2;j++){double d=1+Lg[j]*X.Rs,gx=Lg[j]/d,i0=(Li[j]-Lg[j]*Lv[j])/d,D=Gc+1/X.Rg+gx;Y[j]=Gc*(1-Gc/D);J[j]=-Gc*X.s[j]-Gc*(-Gc*X.s[j]+X.bias/X.Rg-i0)/D;}
 double a=0,h=0;if(X.Rn>0){double Rq=1/(1/X.Rr+X.Cr/dt),Zn=X.Rn+Rq,Vh=Rq*X.Cr/dt*X.s[3],D=1/X.Ra+1/X.Rb+X.Cp/dt,H=X.Cp/dt*X.s[2],G=1/Zn+(1-1/(X.Ra*D))/X.Ra;a=1/G;h=((vfb-Vh)/Zn+H/(X.Ra*D))/G;}
 double Gx=X.Gcut>0?1/(X.Gcut+dt/4.7e-9):0,hx=X.s[4];if(!X.pi){double g=47e-12/dt;hx=(Gx*hx+g*X.s[10])/(Gx+g);Gx+=g;} // 47 pF across the plates keeps the feedback loop stable
 for(int it=0;it<40;it++){double i1,a1,b1,i2=0,a2=0,b2=0,g_,d_;
  if(X.pi){ // cathodyne: k is the top of the lower load
   tube(X.t,vin+X.Ta-k-X.Rk*((k/X.R2)+Y[1]*k+J[1]),p1-k,&i1,&a1,&b1,&g_,&d_);double f1=i1-k/X.R2-Y[1]*k-J[1],f2=(B1-p1)/X.R1-i1-Y[0]*p1-J[0],G2=1/X.R2+Y[1];
   double m11=-a1*(1+X.Rk*G2)-b1-G2,m12=b1,m21=a1*(1+X.Rk*G2)+b1,m22=-1/X.R1-b1-Y[0],D=1/(m11*m22-m12*m21),x1=(-f1*m22+f2*m12)*D,x2=(-f2*m11+f1*m21)*D,m=fmax(fabs(x1),fabs(x2)),l=m>40?40/m:1;k+=l*x1;p1+=l*x2;o->N=0;o->T=k;if(m<1e-3)break;continue;}
  double c0_=a+X.Rt+X.Rk;tube(X.t,vin+X.Ta-k,p1-k,&i1,&a1,&b1,&g_,&d_);double N=h+a*(k-h)/c0_;tube(X.t,X.Ta+N-X.Na-k,p2-k,&i2,&a2,&b2,&g_,&d_);double q=a/c0_;
  double f1=i1+i2-(k-h)/c0_,f2=(B1-p1)/X.R1-i1-Y[0]*p1-J[0]-Gx*(p1-p2-hx),f3=(B1-p2)/X.R2-i2-Y[1]*p2-J[1]+Gx*(p1-p2-hx);
  double e2=a2*(q-1)-b2,m11=-a1-b1+e2-1/c0_,m12=b1,m13=b2,m21=a1+b1,m22=-1/X.R1-b1-Y[0]-Gx,m23=Gx,m31=-e2,m32=Gx,m33=-1/X.R2-b2-Y[1]-Gx;
  double A=m22*m33-m23*m32,D=1/(m11*A-m12*(m21*m33-m23*m31)+m13*(m21*m32-m22*m31)),r1=-f1,r2=-f2,r3=-f3;
  double x1=(r1*A-m12*(r2*m33-m23*r3)+m13*(r2*m32-m22*r3))*D,x2=(m11*(r2*m33-m23*r3)-r1*(m21*m33-m23*m31)+m13*(m21*r3-r2*m31))*D,x3=(m11*(m22*r3-r2*m32)-m12*(m21*r3-r2*m31)+r1*(m21*m32-m22*m31))*D;
  double m=fmax(fabs(x1)*5,fmax(fabs(x2),fabs(x3))),l=m>40?40/m:1;k+=l*x1;p1+=l*x2;p2+=l*x3;o->N=N;o->T=N+(k-h)/c0_*X.Rt;if(m<1e-3)break;}
 o->k=k;o->p1=p1;o->p2=X.pi?k:p2;double pp[2]={p1,o->p2};
 for(int j=0;j<2;j++){double g=Gc+1/X.Rg,A=(Gc*(pp[j]-X.s[j])+X.bias/X.Rg)/g,R=1/g+X.Rs,vg=X.vg[j]+X.dg[j],ig,gd;for(int it=0;it<30;it++){gridi(X.v,X.n,vg-X.Vk,&ig,&gd);double x=(vg-A+R*ig)/(1+R*gd);if(x>5)x=5;if(x<-20)x=-20;vg-=x;if(fabs(x)<1e-5)break;}o->vg[j]=vg;o->ig[j]=ig;o->gd[j]=gd;}
 if(again<6&&(fabs(o->gd[0]-Lg[0])*fabs(o->vg[0]-Lv[0])*X.Rs>.02||fabs(o->gd[1]-Lg[1])*fabs(o->vg[1]-Lv[1])*X.Rs>.02)){again++;for(int j=0;j<2;j++){Lg[j]=o->gd[j];Li[j]=o->ig[j];Lv[j]=o->vg[j];}goto resolve;}
 double Zq=X.Re+X.Le/dt+1/(X.Gt+X.Ct/dt+dt/X.Lt),V0=-X.Le/dt*X.s[5]+(X.Ct/dt*X.s[6]-X.s[7])/(X.Gt+X.Ct/dt+dt/X.Lt),Gl=1/(Zq*X.nr*X.nr)+X.Csh/dt,Il=-V0/(Zq*X.nr)-X.Csh/dt*X.s[9],V=X.V+X.dV,ia,ib,ga,gb,sa,sb;
 for(int it=0;it<40;it++){pent(X.v,X.n,o->vg[0]-X.Vk,X.Vs-X.Vk-X.sd[0],X.B+V/2-X.Vk,&ia,&ga,&sa);pent(X.v,X.n,o->vg[1]-X.Vk,X.Vs-X.Vk-X.sd[1],X.B-V/2-X.Vk,&ib,&gb,&sb);double q=(X.s[8]+dt/X.Lp*V),im=q,gm=dt/X.Lp;double x=((ib-ia)/2-Gl*V-Il-im)/((ga+gb)/4+Gl+gm);if(x>150)x=150;if(x<-150)x=-150;V+=x;if(fabs(x)<1e-3)break;}
 o->V=V;o->Ia=ia;o->Ib=ib;o->sc=sa+sb;o->sa=sa;o->sb=sb;o->vs=V/X.nr;}
static double power(double vin,double h){double dt=h;PS o;double g=X.vs+X.dvs;powerpass(vin,g,dt,&o);
 if(X.Rn>0){double r=o.vs-g,lo=0,hi=0;int hl=0,hh=0; // more feedback, less output: r falls as g rises, so keep the root bracketed
  for(int it=0;it<40&&fabs(r)>6e-2;it++){if(r>0){lo=g;hl=1;}else{hi=g;hh=1;}double g2=g+r/(1-X.sl);
   if(hl&&hh){if(hi-lo<1e-4)break;if(!(g2>lo&&g2<hi)||it>6)g2=.5*(lo+hi);}else if(it>4)g2=g+(r>0?1:-1)*(1<<(it<12?it-4:8));
   powerpass(vin,g2,dt,&o);double r2=o.vs-g2;if(fabs(g2-g)>1e-5){double s=(r2-r)/(g2-g)+1;if(s>.5)s=.5;if(s<-60)s=-60;X.sl=s;}g=g2;r=r2;}}
 dt=h/(1+RR);double n[11],*u=X.s;for(int i=0;i<11;i++)n[i]=u[i];
 double G=1/(X.Gt+X.Ct/dt+dt/X.Lt),Zq=X.Re+X.Le/dt+G,V0=-X.Le/dt*u[5]+(X.Ct/dt*u[6]-u[7])*G,is=(o.vs-V0)/Zq,vt=G*(is+X.Ct/dt*u[6]-u[7]);n[5]=is;n[6]=vt;n[7]=u[7]+dt/X.Lt*vt;n[8]=u[8]+dt/X.Lp*o.V;n[9]=o.V;X.dV=.7*(o.V-X.V);X.V=o.V;
 if(X.Rn>0){double Rq=1/(1/X.Rr+X.Cr/dt),i=(o.vs-o.N-Rq*X.Cr/dt*u[3])/(X.Rn+Rq);n[3]=Rq*(i+X.Cr/dt*u[3]);double D=1/X.Ra+1/X.Rb+X.Cp/dt;n[2]=(o.N/X.Ra+X.Cp/dt*u[2])/D;}
 if(X.Gcut>0)n[4]=u[4]+dt/4.7e-9/(X.Gcut+dt/4.7e-9)*(o.p1-o.p2-u[4]);
 double pp[2]={o.p1,o.p2};for(int j=0;j<2;j++){double x=o.vg[j]+X.Rs*o.ig[j];n[j]=pp[j]-x;X.dg[j]=.7*(o.vg[j]-X.vg[j]);X.vg[j]=o.vg[j];X.ig[j]=o.ig[j];X.gd[j]=o.gd[j];}
 n[10]=o.p1-o.p2;for(int i=0;i<11;i++){X.u[i]=n[i];u[i]=n[i]+RR*(n[i]-u[i]);}dt=h;
 X.dk=.7*(o.k-X.k);X.d1=.7*(o.p1-X.p1);X.d2=.7*(o.p2-X.p2);X.k=o.k;X.p1=o.p1;X.p2=o.p2;double sl=dt/.022;if(sl>.5)sl=.5;X.Ta+=(o.T-X.Ta)*sl;X.Na+=(o.N-X.Na)*sl;
 X.B+=dt/50e-6*((X.B0-X.B)/X.Rsup-(o.Ia+o.Ib+o.sc));X.Vs+=(X.B-8-X.Vs)*(dt/.006>.5?.5:dt/.006);if(X.cb)X.Vk+=dt/250e-6*(o.Ia+o.Ib+o.sc-X.Vk/X.Rko);
 {double q=dt/(dt+1.2e-5);X.sd[0]+=q*(1000/X.n*o.sa-X.sd[0]);X.sd[1]+=q*(1000/X.n*o.sb-X.sd[1]);}X.dvs=o.vs-X.vs;X.vs=o.vs;return o.vs/X.vo;}
// ---- the amp ----------------------------------------------------------------------
// cfg: 0 oversampling, 1 stages, 2 power type (0 none 1 soft 2 hard), 3 clip volts, 4 asymmetry, 5 presence dB, 6 presence Hz, 7 resonance dB,
// 17 boost (0 off 1 diode overdrive 2 treble booster 3 clean), 18 drive, 19 tone, 20 level, 21 gate threshold (0 off),
// 8 speaker hump dB, 9 speaker treble dB, 10 cut Hz (0 off), 11..15 graphic EQ dB, 16 output gain, 24..49 power stage (see powerset), from 64 per stage: Rk Ck Rp Cp Vb follower tube nElements {isCap a b value}...,
// then the last network: nElements {...}
static int OS,pw;static double c0,clip,asym,og;static BQ F[14];static int nf0,nf1;
static double kn[16*TAPS*2],kd[16*TAPS*2],ub[2*TAPS],db[16*TAPS*2];static int ui,di_;
EXPORT(io) float*iobuf(void){static float b[48000];return b;}
EXPORT(bad) int badcount(void){return bad;}
static double vp_,yp_,pv_,py_;
static double chain(double v,double dt);
// Anti-aliasing. A valve driven into clipping swings its plate in far less than one sample, and sampling that edge folds
// harmonics back into the audio. When a step moves a plate too far, rewind and solve the same instant in 4 or 16 finer
// steps, then take the mean over the sample. Quiet samples get the same mean from two points, so timing stays aligned.
// The mean is weighted by a triangle two samples wide (second order), which puts deep notches where images would fold down.
static double b1_,b2_;
// the correction runs through its own copy of the tone network, so it cannot disturb the valves it is computed from
static int nnon,nni,nnj;static Net WC;static double corr(double v){Net*o=&WC;o->M=MM[0][nnj];o->nc=W[nnj].nc;double y=o->M[0][0]*v+nethist(o,0);netcommit(o,v,0);return y;}
static void rescale(double q){for(int i=0;i<ns;i++){Stage*s=S+i;double x=s->Vb-s->p;s->vck=s->k+(s->vck-s->k)*q;s->vcp=x+(s->vcp-x)*q;}for(int i=0;i<=ns;i++)for(int j=0;j<W[i].nc;j++)W[i].v[j]=W[i].u[j]+(W[i].v[j]-W[i].u[j])*q;}
static double fine(double v){static Stage S0[MAXS];static double B[MAXS+1][NC+3],U[MAXS+1][NC];for(int i=0;i<ns;i++)S0[i]=S[i];for(int i=0;i<=ns;i++){double*b=B[i];Net*n=W+i;for(int j=0;j<n->nc;j++){b[j]=n->v[j];U[i][j]=n->u[j];}b[NC]=n->ig;b[NC+1]=n->gd;b[NC+2]=n->vg;}
 double y=chain(v,DT),J=0,o;for(int i=0;i<ns;i++){double d=fabs(S[i].p-S0[i].p);if(d>J)J=d;}
 if(J<2.5){double B1=yp_/6+y/3;o=b1_+.5*(yp_+y)-B1;b1_=B1;yp_=y;vp_=v;return o;}
 for(int i=0;i<ns;i++)S[i]=S0[i];for(int i=0;i<=ns;i++){double*b=B[i];Net*n=W+i;for(int j=0;j<n->nc;j++){n->v[j]=b[j];n->u[j]=U[i][j];}n->ig=b[NC];n->gd=b[NC+1];n->vg=b[NC+2];}
 int l=J<24?1:2,m=l==1?4:8;double a=0,B1=0,q=yp_;level(l);rescale(1./m);for(int i=1;i<=m;i++){y=chain(vp_+(v-vp_)*i/m,DT/m);a+=.5*(q+y);B1+=(i-1)*.5*(q+y)+q/6+y/3;q=y;}level(0);rescale(m);yp_=y;vp_=v;a/=m;B1/=m*m;o=b1_+a-B1;b1_=B1;return o;}
// ---- learned correction: a small causal network watches the guitar and every valve, and adds a few volts to the last valve -----
// It is trained for one circuit. The tone controls, power amp and everything after it stay solved parts.
#define NL 10
#define NH 12
#define NI 8
// Every bend it makes creates harmonics, so it runs R times per sample with its look-back stretched R times. That is the
// same filter with its images moved up out of the way, and it needs no other weights.
static int nnf;static float nrest;// nnf: fill every ring with this one sample, so the network starts at rest instead of clicking
static int nnp,nnR,nnw,nnc,nnd,nnq;static float nh[16<<NL][NH],nh16[16<<NL][16]; // one ring per layer, 16<<l long
#define RING(l,i) nh[(16<<(l))+(((i))&((16<<(l))-1))]
static double ne0,ne1,ne_,nx_,nz[MAXS],nacc[MAXS],nq[64];
// One per amp: weights, valves it expects, what it listens to (guitar plus valves), where its volts go in (-1: after the last valve),
// how often it runs in units of 48 kHz at up to 4x quality, and the usual voltage at each valve
static const struct{const float*w;int ns,ni,at,rate;float sc[7];}AMPN[]={{0,0,0,0,0,{0}},{NNW,5,6,-1,4,{1/1.4f,1/21.f,1/28.f,1/63.f,1/45.5f}},{NNW2,7,7,6,2,SC2},{NNW3,5,6,-1,2,SC3}};
#define NAMPN 3
// Four lanes at a time. The running sums stay in registers, so each weight is read once and nothing is written back until the end of a layer
typedef float V4 __attribute__((vector_size(16)));typedef int I4 __attribute__((vector_size(16)));
static inline V4 ld(const float*p){V4 v;__builtin_memcpy(&v,p,16);return v;}
static inline void sto(float*p,V4 v){__builtin_memcpy(p,&v,16);}
static inline V4 sp(float x){V4 v={x,x,x,x};return v;}
static inline V4 vth(V4 x){const V4 h=sp(4.97f);I4 a=x>h,b=x<-h;x=(V4)(((I4)x&~a&~b)|((I4)h&a)|((I4)(-h)&b));const V4 q=x*x;return x*(135135+q*(17325+q*(378+q)))/(135135+q*(62370+q*(3150+q*28)));}
static float nnrun(const float*c){const float*w=AMPN[nnon].w;V4 h0,h1,h2,k0=sp(0),k1=k0,k2=k0;
#define D3(a0,a1,a2,in,n,bias) {for(int b=0;b<(n);b++,w+=NH){const V4 q=sp((in)[b]);a0+=q*ld(w);a1+=q*ld(w+4);a2+=q*ld(w+8);}if(bias){a0+=ld(w);a1+=ld(w+4);a2+=ld(w+8);w+=NH;}}
 h0=h1=h2=sp(0);D3(h0,h1,h2,c,nni,1)
 for(int l=0;l<NL;l++){int d=nnR<<l;float*H=RING(l,nnp);sto(H,h0);sto(H+4,h1);sto(H+8,h2);if(nnf)for(int i=1;i<(16<<l);i++)memcpy(RING(l,nnp+i),H,sizeof(float)*NH);const float*x[3]={RING(l,nnp-2*d),RING(l,nnp-d),H};
  V4 g0=sp(0),g1=g0,g2=g0,g3=g0,g4=g0,g5=g0;
#define G6(f) {const V4 q=sp(f);g0+=q*ld(w);g1+=q*ld(w+4);g2+=q*ld(w+8);g3+=q*ld(w+12);g4+=q*ld(w+16);g5+=q*ld(w+20);w+=2*NH;}
  for(int j=0;j<3;j++)for(int b=0;b<NH;b++)G6(x[j][b])
  g0+=ld(w);g1+=ld(w+4);g2+=ld(w+8);g3+=ld(w+12);g4+=ld(w+16);g5+=ld(w+20);w+=2*NH;for(int b=0;b<nni;b++)G6(c[b])
  float z[NH];sto(z,vth(g0)*(.5f+.5f*vth(.5f*g3)));sto(z+4,vth(g1)*(.5f+.5f*vth(.5f*g4)));sto(z+8,vth(g2)*(.5f+.5f*vth(.5f*g5)));D3(h0,h1,h2,z,NH,1) D3(k0,k1,k2,z,NH,0)}
 float S_[NH],p[NH];sto(S_,vth(k0));sto(S_+4,vth(k1));sto(S_+8,vth(k2));V4 p0=sp(0),p1=p0,p2=p0;D3(p0,p1,p2,S_,NH,1) p0=vth(p0);p1=vth(p1);p2=vth(p2);p0=p0*ld(w)+p1*ld(w+4)+p2*ld(w+8);nnp++;return w[NH]+p0[0]+p0[1]+p0[2]+p0[3];}
// The same shape with 16 channels, for the networks trained from 2.3 on
static float nnrun16(const float*c){const float*w=AMPN[nnon].w;V4 h[4],k[4]={sp(0),sp(0),sp(0),sp(0)};
#define D4(a,in,n,bias) {V4 r0=a[0],r1=a[1],r2=a[2],r3=a[3];for(int b=0;b<(n);b++,w+=16){const V4 q=sp((in)[b]);r0+=q*ld(w);r1+=q*ld(w+4);r2+=q*ld(w+8);r3+=q*ld(w+12);}if(bias){r0+=ld(w);r1+=ld(w+4);r2+=ld(w+8);r3+=ld(w+12);w+=16;}a[0]=r0;a[1]=r1;a[2]=r2;a[3]=r3;}
 for(int i=0;i<4;i++)h[i]=sp(0);D4(h,c,nni,1)
 for(int l=0;l<NL;l++){int d=nnR<<l;
#define R16(i) nh16[(16<<l)+((i)&((16<<l)-1))]
  float*H=R16(nnp);for(int i=0;i<4;i++)sto(H+4*i,h[i]);if(nnf)for(int i=1;i<(16<<l);i++)memcpy(R16(nnp+i),H,sizeof(float)*16);const float*x[3]={R16(nnp-2*d),R16(nnp-d),H};float z[16];V4 g[2][4];
  // the two halves one after the other: eight running sums at once would not fit in the registers
  for(int o=0;o<2;o++){V4 r0=sp(0),r1=r0,r2=r0,r3=r0;const float*v=w+16*o;
#define G4(f) {const V4 q=sp(f);r0+=q*ld(v);r1+=q*ld(v+4);r2+=q*ld(v+8);r3+=q*ld(v+12);v+=32;}
   for(int j=0;j<3;j++)for(int b=0;b<16;b++)G4(x[j][b])
   r0+=ld(v);r1+=ld(v+4);r2+=ld(v+8);r3+=ld(v+12);v+=32;for(int b=0;b<nni;b++)G4(c[b])
   g[o][0]=r0;g[o][1]=r1;g[o][2]=r2;g[o][3]=r3;}
  w+=32*(49+nni);for(int i=0;i<4;i++)sto(z+4*i,vth(g[0][i])*(.5f+.5f*vth(.5f*g[1][i])));
  D4(h,z,16,1) D4(k,z,16,0)}
 float S_[16];V4 p[4];for(int i=0;i<4;i++){sto(S_+4*i,vth(k[i]));p[i]=sp(0);}D4(p,S_,16,1) V4 y=sp(0);for(int i=0;i<4;i++)y+=vth(p[i])*ld(w+4*i);nnp++;return w[16]+y[0]+y[1]+y[2]+y[3];}
static float nnout(const float*c){return 30*(nnon>2?nnrun16(c):nnrun(c));}
static void nnstep(double x){const float*sc=AMPN[nnon].sc;nx_+=x;for(int k=0;k<nni-1;k++)nacc[k]+=S[k].cf?S[k].k:S[k].p;
 if(++nnc>=nnw){float c[NI];c[0]=(float)(nx_/nnw*(8/4.36));nx_=0;for(int k=0;k<nni-1;k++){c[1+k]=(float)(nacc[k]/nnw-nz[k])*sc[k];nacc[k]=0;}nnc=0;ne0=ne1;ne1=nnout(c)-nrest;}
 nq[nnq&63]=ne0+(ne1-ne0)*(nnc+1)/nnw;ne_=nq[(nnq-nnd)&63];nnq++;}
static double chain(double v,double dt){for(int j=0;j<ns;j++)v=step(j,v,dt);Net*o=W+ns;double y=o->M[0][0]*v+nethist(o,0);netcommit(o,v,0);return y;}
static void nets(double dt,int keep,int l){level(l);const double*c=cfgbuf()+64;for(int i=0;i<=ns;i++){if(i<ns)c+=7;int n=(int)*c++;double v[NC],u[NC],s[4];if(keep){memcpy(v,W[i].v,sizeof v);memcpy(u,W[i].u,sizeof u);s[0]=W[i].ig;s[1]=W[i].gd;s[2]=W[i].vg;}
 netbuild(W+i,c,n,dt);if(keep){memcpy(W[i].v,v,sizeof v);memcpy(W[i].u,u,sizeof u);W[i].ig=s[0];W[i].gd=s[1];W[i].vg=s[2];}c+=4*n;}}
static void boostinit(const double*c);
static struct{double vf,vs,s[4];}Q;static int bt;static BQ BF[4];static double bg,bd,bl,Rh,Rlo,gth,genv,gg;static int gop;
static void filters(double F_){const double*c=cfgbuf();double z[14][2];for(int i=0;i<14;i++){z[i][0]=F[i].z1;z[i][1]=F[i].z2;}int n=0;
 pw=(int)c[2];clip=1/c[3];if(pw==3)powerset(1);asym=c[4];og=c[16];bg=c[18];if(bt==4){double y[4][2];for(int i=0;i<4;i++){y[i][0]=BF[i].z1;y[i][1]=BF[i].z2;}bq(BF,0,40,0,.7,F_);bq(BF+1,2,87,18*c[19],1.1,F_);bq(BF+2,2,1150,20*c[19],.9,F_);bq(BF+3,1,5200,0,.7,F_);for(int i=0;i<4;i++){BF[i].z1=y[i][0];BF[i].z2=y[i][1];}}bd=51e3+500e3*c[18];bl=c[20];Rh=220+20e3*(1-c[19]);Rlo=220+20e3*c[19];gth=c[21];
 for(int i=0;i<5;i++){static const double f[5]={80,240,750,2200,6600};bq(F+n++,2,f[i],c[11+i],.9,F_);}
 if(pw==3)bq(F+n++,4,c[6],c[5],.707,F_);else if(pw){bq(F+n++,0,20,0,.707,F_);bq(F+n++,3,110,c[7],.707,F_);bq(F+n++,4,c[6],c[5],.707,F_);bq(F+n++,1,c[10]>0?c[10]:22000,0,.5,F_);}
 nf0=n;if(pw==3)bq(F+n++,1,11000,0,.707,F_);else if(pw){bq(F+n++,2,100,c[8],1.2,F_);bq(F+n++,4,3000,c[9],.6,F_);bq(F+n++,0,28,0,.707,F_);bq(F+n++,1,15000,0,.707,F_);}nf1=n;
 for(int i=0;i<14;i++){F[i].z1=z[i][0];F[i].z2=z[i][1];}}
EXPORT(init) int init(double fs){const double*c=cfgbuf();OS=(int)c[0];ns=(int)c[1];bad=0;double F_=fs*OS;DT=1/F_;memset(S,0,sizeof S);
 if(ns<1||ns>MAXS)return 0;const double*q=c+64;
 for(int i=0;i<ns;i++){Stage*s=S+i;s->Rk=q[0];s->Ck=q[1];s->Rp=q[2];s->Cp=q[3];s->Vb=q[4];s->cf=(int)q[5];s->t=TB+(int)q[6];s->p=s->cf?s->Vb:s->Vb*.65;s->k=s->cf?s->Vb*.6:1.5;s->g=s->cf?s->k:0;q+=8+4*(int)q[7];}
 RR=0;nets(5e-3,0,0);for(int i=0;i<3000;i++)chain(0,5e-3);nets(1e-4,1,0);for(int i=0;i<300;i++)chain(0,1e-4);RR=.9;nets(DT,1,0);for(int i=0;i<400;i++)c0=chain(0,DT);nets(DT/4,1,1);nets(DT/8,1,2);level(0);vp_=0;yp_=c0;pv_=py_=b2_=0;b1_=c0/2; // bias point

 memset(F,0,sizeof F);boostinit(c);if((int)c[2]==3)powerset(0);filters(F_);if(pw==3){double r_=RR;RR=0;for(int i=0;i<1500;i++)power(0,4e-4);for(int i=0;i<300;i++)power(0,2e-5);RR=r_;for(int i=0;i<400;i++)power(0,DT);}

 int L=TAPS*OS;double sum=0;for(int i=0;i<L;i++){double x=(i-(L-1)/2.)/OS,h=(fabs(x)<1e-9?1:sn(3.141592653589793*.94*x)/(3.141592653589793*.94*x)),u=6.283185307179586*(i+.5)/L;
  h*=.35875-.48829*cs(u)+.14128*cs(2*u)-.01168*cs(3*u);kn[i]=h;sum+=h;}
 for(int i=0;i<L;i++)kn[i]/=sum;{double a=pw==3?1./6:1./12;for(int i=0;i<L;i++)kd[i]=kn[i]*(1+2*a)-a*((i?kn[i-1]:0)+(i<L-1?kn[i+1]:0));}memset(ub,0,sizeof ub);{for(int k=0;k<ns;k++)nz[k]=S[k].cf?S[k].k:S[k].p;memset(nh,0,sizeof nh);memset(nh16,0,sizeof nh16);nnp=nnc=nnq=0;nx_=0;memset(nacc,0,sizeof nacc);memset(nq,0,sizeof nq);memset(&WC,0,sizeof WC);ne0=ne1=ne_=0;nnon=(int)c[55];if(nnon<0||nnon>NAMPN||ns!=AMPN[nnon].ns)nnon=0;nni=AMPN[nnon].ni;nnj=AMPN[nnon].at<0?ns:AMPN[nnon].at;memset(nadd,0,sizeof nadd);{double t=fs*OS;int r=(int)(c[56]>0?c[56]:OS<8&&nnon?AMPN[nnon].rate:4);nnw=(int)(t/(48000.*r)+.5);if(nnw<1)nnw=1;nnR=(int)(t/nnw/48000+.5);if(nnR<1)nnR=1;if(nnR>4)nnR=4;double full=t/48000;nnd=(int)(1.5*(full-nnw)+.5);if(nnd>60)nnd=60;}if(nnon){float z[NI]={0};nnf=1;nrest=0;nrest=nnout(z);nnf=0;if(AMPN[nnon].at>=0){ne0=ne1=ne_=nrest;for(int k=0;k<64;k++)nq[k]=nrest;nrest=0;}}}memset(db,0,sizeof db);ui=di_=0;return ns;}
EXPORT(update) void update(void){nets(DT/4,1,1);nets(DT/8,1,2);nets(DT,1,0);filters(1/DT);}
// ---- pedal in front. 1: overdrive with a diode pair in the op-amp feedback loop (4.7k, 47 nF, 51k + 500k, 51 pF, then 1k / 220 nF and an active tone control)

static void boostinit(const double*c){memset(&Q,0,sizeof Q);memset(BF,0,sizeof BF);bt=(int)c[17];bd=51*1e3+500*1e3*c[18];bl=c[20];Rh=220+20*1e3*(1-c[19]);Rlo=220+20*1e3*c[19];gth=c[21];genv=0;gg=0;gop=0;}
// one capacitor charged through a resistor, same second-order companion as the valves
static inline double pole(double x,double*z,double tau){double a=DT/(1+RR)/tau,v=(*z+a*x)/(1+a);*z=v+RR*(v-*z);return v;}
static inline double sfilt(double x,double*z,double tz,double tp){double v=pole(x,z,tp);return v+tz/tp*(x-v);} // (1+s tz)/(1+s tp)
static inline double boost(double x){if(!bt)return x;double*z=Q.s;
 if(bt==3)return x*bl*4;
 if(bt==4){double w=(x-pole(x,z,1/(6.2832*70)))*(15+500*bg);w=w+.3;{double a=0,d=w-Q.vf;for(int i=0;i<8;i++){double q=Q.vf+d*(i+.5)/8;a+=q/sqrt(sqrt(1+q*q*q*q/.13));}Q.vf=w;w=a/8;}w=qf(BF+3,qf(BF+2,qf(BF+1,qf(BF,w))));return w*bl*.9;}
 if(bt==2){double w=(x-pole(x,z,1/(6.2832*1800)))*18+.25;w=w>0?3*th(w/3):1.6*th(w/1.6);return (w-pole(w,z+1,.01))*bl;}
 double i=(x-pole(x,z,4700*47*1e-9))/4700,v=Q.vf,C=51*1e-12*(1+RR)/DT; // current into the loop
 for(int n=0;n<30;n++){double u=v/.0475;if(u>40)u=40;if(u<-40)u=-40;double e=ex(u),f=v/bd+C*(v-Q.vs)+2.5*1e-9*(e-1/e)-i,d=1/bd+C+2.5*1e-9/.0475*(e+1/e),q=f/d;if(q>.1)q=.1;if(q<-.1)q=-.1;v-=q;if(fabs(q)<1e-7)break;}
 Q.vf=v;Q.vs=v+RR*(v-Q.vs);double w=pole(x+v,z+1,1000*220*1e-9);
 w=sfilt(w,z+2,220*1e-9*(1000+Rh),220*1e-9*Rh);w=sfilt(w,z+3,220*1e-9*Rlo,220*1e-9*(Rlo+1000));return w*bl;}
static double pfine(double v){double V0=X.V;static __typeof__(X) Y;Y=X;double y=power(v,DT),J=fabs(X.V-V0),o;if(J<25){double B1=py_/6+y/3;o=b2_+.5*(py_+y)-B1;b2_=B1;py_=y;pv_=v;return o;}
 X=Y;int m=J<120?4:8;for(int i=0;i<11;i++)X.s[i]=X.u[i]+(X.s[i]-X.u[i])/m;double a=0,B1=0,q=py_;for(int i=1;i<=m;i++){y=power(pv_+(v-pv_)*i/m,DT/m);a+=.5*(q+y);B1+=(i-1)*.5*(q+y)+q/6+y/3;q=y;}for(int i=0;i<11;i++)X.s[i]=X.u[i]+(X.s[i]-X.u[i])*m;py_=y;pv_=v;a/=m;B1/=m*m;o=b2_+a-B1;b2_=B1;return o;}
static inline double core(double v){if(nnon&&nnj<ns)nadd[nnj]=corr(ne_);double w=fine(boost(v))-c0;if(nnon&&nnj==ns)w+=corr(ne_);int i=0;for(;i<nf0;i++)w=qf(F+i,w);
 if(pw==3)w=pfine(w);else if(pw){double a=w*clip+asym;w=pw==2?a/sqrt(sqrt(1+a*a*a*a)):th(a);}else w*=clip;for(;i<nf1;i++)w=qf(F+i,w);return w*og;}
// probe>=0 writes that stage's plate voltage instead (CF: cathode)
EXPORT(process) void process(float*x,int n,int probe){int L=TAPS*OS;
 for(int i=0;i<n;i++){ub[ui]=ub[ui+TAPS]=x[i]*4.36;double key=fabs(x[i]);ui=(ui+1)%TAPS; // 0 dBFS peak = 4.36 V
  double pr=0;
  for(int o=0;o<OS;o++){double v=0;const double*u=ub+ui;for(int j=0;j<TAPS;j++)v+=u[j]*kn[(TAPS-1-j)*OS+o];
   double y=core(v*OS);if(nnon)nnstep(v*OS);if(probe>=0)pr=S[probe].cf?S[probe].k:S[probe].p;db[di_]=db[di_+L]=y;di_++;if(di_==L)di_=0;}
  if(probe>=0){x[i]=pr;continue;} double y=0;const double*d=db+di_;for(int j=0;j<L;j++)y+=d[j]*kd[j];
  if(gth>0){genv=key>genv?key:genv*.99982;gop=genv>gth*(gop?.5:1);double t=gop?1:0;gg+=(t-gg)*(gop?.03:.0004);y*=gg;}x[i]=y;}}
