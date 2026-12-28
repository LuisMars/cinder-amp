#include <stdio.h>
#include <math.h>
#include "engine.c"
int main(int a,char**v){char nm[99];int n;while(scanf("%98s %d",nm,&n)==2){double*c=cfgbuf();for(int i=0;i<n;i++)scanf("%lf",c+i);c[0]=4;init(48000);double fs=192000;
 powerset(0);X.Re=c[36];X.Le=0;X.Gt=1e6;for(int i=0;i<1500;i++)power(0,4e-4);for(int i=0;i<3000;i++)power(0,DT);
 double ip,g,s;pent(X.v,X.n,X.vg[0]-X.Vk,X.Vs-X.Vk-X.sd[0],X.B-X.Vk,&ip,&g,&s);printf("%-9s PI %3.0f/%3.0f k%3.0f  HT%4.0f Vg %4.0f idle %3.0f mA/valve ",nm,X.p1,X.p2,X.k,X.B,X.vg[0]-X.Vk,ip/X.n*1e3);
 double clean=0,cd=0;for(double A=.02;A<60;A*=1.12){double S=0,C=0,E=0,M=0;int N=19200;for(int i=0;i<N*3;i++){double w=6.283185307179586*400*i/fs,y=power(A*sin(w),DT)*X.vo;if(i>=2*N){S+=y*sin(w);C+=y*cos(w);E+=y*y;M+=y;}}
  double f=2*(S*S+C*C)/N/N,e=E/N-M*M/N/N,th_=sqrt(fmax(0,(e-f)/f));double W=e/c[36];if(th_<.05){clean=W;cd=A;}if(A*1.12>=60)printf("clean %4.0f W at %.1f V in, cranked %4.0f W, HT %3.0f\n",clean,cd,W,X.B);}}}