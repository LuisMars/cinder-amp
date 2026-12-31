// Turns the plugin's parameters into the engine's netlist. A port of compile() in parts.js, checked against it.
#pragma once
#include "Tables.h"
#include <algorithm>
#include <cmath>
enum{pTube=0,pNet=8,pStack=15,pPos,pFollow,pMaster,pPower,pEQ,pBoost,pGate,pCab,pMix,pIn,pOut,pQual,pVb,pMud,pKnob,pVal=pKnob+NK,pPV=pVal+8,pTrim,pRoom,pHf,pMicB,pBlend,pPhase,pLoCut,pHiCut,pChug,pDbu,pNN,pCount,pInPk=pCount,pOutPk,pGR,pAll};
struct Build{
 double*c;int n;const float*v;
 int iv(int i)const{return int(v[i]+.5f);} double K(int k)const{return v[pKnob+k]/10.;} static double aud(double x){return (std::pow(10.,2*x)-1)/99;}
 // pot curves measured on a real amp, see bend() and bassPot() in parts.js
 static double lawf(double a,double x){
  if(a<-5){static const double T[11]={0,.03,.175,.307,.44,.52,.64,.743,.847,.853,.86};const double u=std::min(9.999,std::max(0.,x*10));const int i=int(u);x=T[i]+(T[i+1]-T[i])*(u-i);a=-a;} // TRAVEL in parts.js
  return (std::exp(a*x)-1)/(std::exp(a)-1);}
 static double bend(double a,double x){return .5+.5*std::tanh(a*(2*x-1))/std::tanh(a);} static double bassPot(double x){return (std::exp(3.7*x)-1)/(std::exp(3.7)-1);}
 int act[8],na,at;
 void resolve(){na=0;for(int i=0;i<8;i++)if(iv(pTube+i))act[na++]=i;at=-1;int p=iv(pPos);if(p>0)for(int j=1;j<na;j++)if(act[j]>=p){at=act[j];break;}}
 double cg;double e[64][4];int ne,cur,nx,top;
 void R(int a,int b,double x){double q[4]={0,double(a),double(b),std::max(x,1.)};std::copy(q,q+4,e[ne++]);}
 void C(int a,int b,double x){if(x!=0){double q[4]={1,double(a),double(b),x};std::copy(q,q+4,e[ne++]);}}
 void els(const El*l,int cnt,bool skipFirstC,bool plain){for(int i=0;i<cnt;i++){const El&q=l[i];if(skipFirstC&&i==0&&q.t==0)continue;
  if(q.t==0){int x=nx++;C(cur,x,q.a);cur=x;}else if(q.t==1){int x=nx++;R(cur,x,q.a);if(!plain)C(cur,x,q.b);cur=x;}else if(q.t==2)R(cur,0,q.a);else if(q.t==3)C(cur,0,q.a);
  else if(q.t==4){int x=nx++;R(cur,x,q.a);C(x,0,q.b);}else{int x=nx++;double g=q.l!=0?lawf(q.l,K(q.k)):aud(K(q.k));top=cur;R(cur,x,q.a*(1-g));R(x,0,q.a*g);C(cur,x,q.b);cur=x;}}}
 void net(const El*l,int cnt,const StackP*s){ne=0;nx=3;cur=1;top=0;if(s&&s->kind==1){els(s->pre,s->c,false,true);
   double c1=s->v[0],c2=s->v[1],c3=s->v[2],rt=s->v[3],rb=s->v[4],rm=s->v[5],rs=s->v[6];int a=nx++,w=nx++,d=nx++,S=nx++,ee=nx++,f=nx++;
   double t=(rt!=250e3||rb!=250e3)?bend(1.05,std::pow(K(K_Treble),s->pt)):aud(K(K_Treble)),b=lawf(s->pb,K(K_Bass)),m=s->fix?0:bend(1.27,std::pow(K(K_Mid),s->pm));
   C(cur,a,c1);R(cur,S,rs);R(a,w,rt*(1-t));R(w,d,rt*t);C(S,d,c2);R(d,ee,rb*b);if(s->fix){C(S,ee,c3);R(ee,0,rm);}else{R(ee,f,rm*(1-m));R(f,0,rm*m);C(S,f,c3);}cur=w;if(s->cc>0){int x=nx++;C(cur,x,s->cc);cur=x;}els(l,cnt,true,false);}
  else els(l,cnt,false,false);
  if(s&&s->kind==2){int T=nx++,B=nx++;double t=K(K_Tone);C(top?top:1,T,500e-12);R(T,cur,1e6*(1-t));R(cur,B,1e6*t);C(B,0,4.7e-9);}}
 void put(){c[n++]=ne;for(int i=0;i<ne;i++)for(int j=0;j<4;j++)c[n++]=e[i][j];}
 void grid(){R(cur,2,10);C(2,0,cg);put();}
 int type(int i){int q=iv(pVal+i);return q?q-1:TUBEP[iv(pTube+i)-1].type;}
 void tube(const TubeP&t,double vb,int ty,double hf=0){double q[7]={t.rk,t.ck,t.rp,t.cp+hf*1e-12,vb,0,double(ty)};for(double x:q)c[n++]=x;}
 void follow(const TubeP&t){double q[7]={100e3,0,100,0,v[pVb],1,0};for(double x:q)c[n++]=x;ne=0;R(1,2,t.rp*62e3/(t.rp+62e3));C(2,0,15e-12);put();}
 bool make(const float*vals,double*cfg,int os){v=vals;c=cfg;resolve();if(!na)return false;const StackP&st=STACKP[iv(pStack)];const PowP&w=POWP[iv(pPower)];int bo=iv(pBoost);
  std::fill(c,c+64,0.);const int kn=w.kn;const bool tr=iv(pTrim),sh=w.sf>0;double deep=kn&2?K(K_Resonance):kn&4?K(K_Deep):kn&8?K(K_Depth_punch):0;
  c[0]=os;c[2]=w.v<0?0:3;c[3]=40;c[5]=sh?w.sd*K(K_Presence):0;c[6]=sh?w.sf:3000;c[16]=1;
  if(iv(pEQ))for(int i=0;i<5;i++)c[11+i]=(K(K_80_Hz+i)-.5)*24;c[17]=BTYPE[bo];c[18]=aud(K(K_Boost_drive));c[19]=K(K_Boost_tone);c[20]=BTYPE[bo]==3?K(K_Boost_level):std::pow(K(K_Boost_level),1.5);c[21]=iv(pGate)?std::pow(10.,(-84+44*K(K_Gate))/20):0;
  if(w.v>=0){const double q[29]={w.pi,w.pt,double(iv(pPV)?iv(pPV)-1:w.v),w.per,w.B,w.id*(tr?.4+1.2*K(K_Bias):1),w.Rt,w.Rk,w.R1,w.R2,w.Cc,w.Ra,w.Z,w.W,w.nf,w.Rf,(kn&1)&&!sh?(w.pl!=0?lawf(w.pl,K(K_Presence)):K(K_Presence)):-1,w.cb,kn&16?K(K_Cut):-1,w.rs,w.dl!=0?lawf(w.dl,deep):aud(deep),w.sag,tr?K(K_Sag):.5,w.Rg,w.sp,w.Cp,w.Cr,w.Lp,w.Csh};std::copy(q,q+29,c+24);}
  n=64;int ns=0;bool fo=iv(pFollow);
  for(int j=0;j<na;j++){int i=act[j];const TubeP&t=TUBEP[iv(pTube+i)-1];const int ty=type(i);cg=120e-12*(.2+.8*TMU[ty]);if(!j){tube(t,v[pVb]*.93,ty);ns++;ne=0;R(1,3,34e3);R(3,0,1e6);cur=3;grid();}
   else{bool here=i==at&&st.kind;if(here&&fo&&st.kind==1){follow(TUBEP[iv(pTube+act[j-1])-1]);ns++;}tube(t,v[pVb],ty,j==na-1?double(v[pHf]):0);ns++;const NetP&q=NETP[iv(pNet+i-1)];net(q.e,q.c,here?&st:nullptr);grid();}}
  if(fo&&at<0){follow(TUBEP[iv(pTube+act[na-1])-1]);ns++;}
  const El M[2]={{0,0,22e-9,0},{5,K_Master,1e6,0,w.ml}},N[2]={{0,0,22e-9,0},{2,0,1e6,0}};net(iv(pMaster)?M:N,2,(at<0&&st.kind==1)?&st:nullptr);R(cur,2,1);R(2,0,1e6);put();c[1]=ns;c[55]=v[pNN]>.5f?trained(v):0;return true;}
 // the learned correction fits one circuit, see trained() in parts.js
 static bool like(const float*v,const int*T,const int*N,int n){auto q=[&](int i){return int(v[i]+.5f);};for(int i=0;i<8;i++){if(q(pTube+i)!=(i<n?T[i]:0))return false;if(i&&i<n&&q(pNet+i-1)!=N[i-1])return false;if(i<n&&q(pVal+i)>1)return false;}return true;}
 static int trained(const float*v){auto q=[&](int i){return int(v[i]+.5f);};const StackP&st=STACKP[q(pStack)];const bool tone=q(pFollow)&&!q(pPos)&&st.kind==1;const int hf=q(pHf),vb=q(pVb);
  if(tone&&hf==0&&vb==360&&like(v,JVT,JVN,4))return 1;if(tone&&hf==1090&&vb==340&&like(v,RVT,RVN,4))return 3;
  return like(v,PVT,PVN,7)&&!q(pFollow)&&q(pPos)==6&&q(pStack)==P5150&&hf==80&&vb==390?2:0;}
 // which knobs do anything in this build, in panel order
 int knobs(const float*vals,int*o){v=vals;resolve();bool u[NK]={};const StackP&st=STACKP[iv(pStack)];const PowP&w=POWP[iv(pPower)];int bo=iv(pBoost);
  if(bo){u[K_Boost_level]=true;if(BTYPE[bo]==1||BTYPE[bo]==4)u[K_Boost_drive]=u[K_Boost_tone]=true;}
  for(int j=1;j<na;j++){const NetP&q=NETP[iv(pNet+act[j]-1)];for(int i=0;i<q.c;i++)if(q.e[i].t==5)u[q.e[i].k]=true;}
  if(st.kind==1){u[K_Treble]=u[K_Bass]=true;if(!st.fix)u[K_Mid]=true;}if(st.kind==2&&at>=0)u[K_Tone]=true;if(iv(pMaster))u[K_Master]=true;
  const int kb[]={K_Presence,K_Resonance,K_Deep,K_Depth_punch,K_Cut};for(int i=0;i<5;i++)if(w.kn>>i&1)u[kb[i]]=true;if(iv(pEQ))for(int i=0;i<5;i++)u[K_80_Hz+i]=true;if(iv(pGate))u[K_Gate]=true;if(iv(pTrim)&&w.v>=0)u[K_Bias]=u[K_Sag]=true;
  int c_=0;for(int i=0;i<NK;i++)if(u[i])o[c_++]=i;return c_;}
};
