#include "DistrhoPlugin.hpp"
#include <cmath>
#include <cstring>
#include "Engine.hpp"
#if defined(__x86_64__) && defined(__GNUC__) && !defined(__clang__)
#define CINDER_FMA 1
#pragma GCC push_options
#pragma GCC target("avx2,fma,prefer-vector-width=128")
#define cinder cinder_fma
#include "Engine.hpp"
#undef cinder
#pragma GCC pop_options
#endif
#include "Build.hpp"
#include "Cabs.h"
#include <atomic>
#include <cstdio>
#include <memory>
#include <mutex>
#include <string>
#include <vector>
#if defined(__SSE2__)
#include <immintrin.h>
#endif
START_NAMESPACE_DISTRHO
// Band-limited resampling, for cab files recorded at another rate
static std::vector<float> resample(const std::vector<float>&x,double from,double to){if(from==to)return x;double r=from/to,cut=std::min(1.,to/from)*.95;std::vector<float>y(size_t(x.size()/r));
 for(size_t i=0;i<y.size();i++){double p=i*r,s=0;for(int k=int(p)-24;k<=int(p)+24;k++)if(k>=0&&k<int(x.size())){double t=p-k,w=.5+.5*std::cos(M_PI*t/25);double q=M_PI*t*cut;s+=x[k]*w*cut*(std::fabs(q)<1e-9?1:std::sin(q)/q);}y[i]=float(s*r);}return y;}
static bool readWav(const char*path,std::vector<float>&o,double&rate){FILE*f=std::fopen(path,"rb");if(!f)return false;unsigned char h[12];bool ok=false;int fmt=0,ch=0,bits=0;rate=0;
 if(std::fread(h,1,12,f)==12&&!std::memcmp(h,"RIFF",4)&&!std::memcmp(h+8,"WAVE",4)){unsigned char c[8];while(std::fread(c,1,8,f)==8){uint32_t n=c[4]|c[5]<<8|c[6]<<16|uint32_t(c[7])<<24;
   if(!std::memcmp(c,"fmt ",4)&&n>=16&&n<200){unsigned char b[200];if(std::fread(b,1,n,f)!=n)break;fmt=b[0]|b[1]<<8;ch=b[2]|b[3]<<8;rate=b[4]|b[5]<<8|b[6]<<16|uint32_t(b[7])<<24;bits=b[14]|b[15]<<8;if(fmt==0xfffe&&n>=26)fmt=b[24]|b[25]<<8;if(n&1)std::fgetc(f);}
   else if(!std::memcmp(c,"data",4)){if(!ch||ch>8||rate<8000||rate>400000)break;int B=bits/8;if(!((fmt==1&&(B==2||B==3||B==4))||(fmt==3&&B==4)))break;size_t N=std::min<size_t>(n/(B*ch),size_t(rate*.5));std::vector<unsigned char>d(N*B*ch);N=std::fread(d.data(),B*ch,N,f);
     for(size_t i=0;i<N;i++){const unsigned char*p=&d[i*B*ch];float v;if(fmt==3)std::memcpy(&v,p,4);else if(B==2)v=int16_t(p[0]|p[1]<<8)/32768.f;else if(B==3)v=(int32_t(uint32_t(p[0])<<8|uint32_t(p[1])<<16|uint32_t(p[2])<<24)>>8)/8388608.f;else v=int32_t(p[0]|p[1]<<8|p[2]<<16|uint32_t(p[3])<<24)/2147483648.f;o.push_back(v);}ok=N>16;break;}
   else std::fseek(f,n+(n&1),SEEK_CUR);}}std::fclose(f);for(float v:o)if(!(std::fabs(v)<1e4f))return false;return ok;}
struct Cab{std::vector<float>h;};
// the engine, in the version this processor runs best
struct Amp{std::unique_ptr<cinder::Engine>a;double*cbuf;
#ifdef CINDER_FMA
 std::unique_ptr<cinder_fma::Engine>b;
#endif
 Amp(){
#ifdef CINDER_FMA
  if(__builtin_cpu_supports("avx2")&&__builtin_cpu_supports("fma")){b.reset(new cinder_fma::Engine());std::memset((void*)b.get(),0,sizeof(cinder_fma::Engine));cbuf=b->cbuf;return;}
#endif
  a.reset(new cinder::Engine());std::memset((void*)a.get(),0,sizeof(cinder::Engine));cbuf=a->cbuf;}
#ifdef CINDER_FMA
#define BOTH(x) if(b)b->x;else a->x
#else
#define BOTH(x) a->x
#endif
 void init(double fs){BOTH(init(fs));}void update(){BOTH(update());}void process(float*x,int n){BOTH(process(x,n,-1));}};
// Port of mix.js: low cut, low-mid cut, dynamic palm-mute control, presence, top roll-off
struct Mixer{double c[7][5],z[7][2]={},el=0,em=0,g=1,R=1,a=0,r=0;bool on=false;
 void q(int i,int t,double F,double dB,double Q,double fs){double A=std::pow(10,dB/40),w=2*M_PI*F/fs,C=std::cos(w),al=std::sin(w)/2/Q,b0,b1,b2,a0=1+al,a2=1-al;if(t==0){b0=b2=(1+C)/2;b1=-1-C;}else if(t==1){b0=b2=(1-C)/2;b1=1-C;}else if(t==2){b0=al;b1=0;b2=-al;}else{b0=1+al*A;b1=-2*C;b2=1-al*A;a0=1+al/A;a2=1-al/A;}double*p=c[i];p[0]=b0/a0;p[1]=b1/a0;p[2]=b2/a0;p[3]=-2*C/a0;p[4]=a2/a0;}
 void set(double m,double fs){double h=60+m*6;q(0,0,h,0,.54,fs);q(1,0,h,0,1.31,fs);q(2,3,210,-1.1*m,.75,fs);q(3,2,150,0,.7,fs);q(4,2,1500,0,.5,fs);q(5,3,3000,.45*m,.8,fs);q(6,1,10500,0,.7,fs);R=std::pow(10,(11-1.7*m)/20);a=1-std::exp(-1/(.004*fs));r=1-std::exp(-1/(.06*fs));on=m>0;}
 double f(int i,double x){double*p=c[i],y=p[0]*x+z[i][0];z[i][0]=p[1]*x-p[3]*y+z[i][1];z[i][1]=p[2]*x-p[4]*y;return y;}
 double go(double x){if(!on)return x;x=f(2,f(1,f(0,x)));double l=f(3,x),m=f(4,x),L=l*l,M=m*m;el+=(L-el)*(L>el?a:r);em+=(M-em)*(M>em?a:r);double t=std::min(1.,R*std::sqrt((em+1e-14)/(el+1e-14)));g+=(t-g)*(t<g?a:r);return f(6,f(5,x+(g-1)*l));}};
// Port of Room in mix.js
struct Room{std::vector<double>D[8],A[2],P;double G[8],z[8]={},h=0,hc=0,d=0,a=0,L=0,R=0;size_t i[11]={};
 void init(double fs){static const int T[]={1103,1361,1549,1787,2011,2239,2473,2687};double k=fs/48000;for(int j=0;j<8;j++){D[j].assign(size_t(T[j]*k+.5),0.);G[j]=std::pow(10.,-3.*T[j]/48000/.55);z[j]=0;}A[0].assign(size_t(233*k+.5),0.);A[1].assign(size_t(709*k+.5),0.);P.assign(size_t(480*k+.5),0.);std::memset(i,0,sizeof i);h=0;hc=1-std::exp(-2*M_PI*350/fs);d=1-std::exp(-2*M_PI*4200/fs);}
 void set(double m){a=m>0?.05*std::pow(m/3,1.5):0;}
 double t(std::vector<double>&b,int n,double v){double y=b[i[n]];b[i[n]]=v;if(++i[n]==b.size())i[n]=0;return y;}
 void go(double x){if(a==0){L=R=0;return;}x=t(P,10,x);h+=(x-h)*hc;x-=h;for(int j=0;j<2;j++){double q=A[j][i[8+j]],w=x+.6*q;x=q-.6*w;t(A[j],8+j,w);}
  double s=0,y[8];for(int j=0;j<8;j++){double v=D[j][i[j]];z[j]+=(v-z[j])*d;y[j]=z[j]*G[j];s+=y[j];}s*=.25;for(int j=0;j<8;j++)t(D[j],j,x*(j&1?-1:1)+y[j]-s);L=a*(y[0]+y[2]-y[4]+y[6]);R=a*(y[1]-y[3]+y[5]+y[7]);}};
class CinderPlugin:public Plugin{
 float v[pCount];Amp e;double cfg[1200]={};std::vector<int>sig;std::atomic<bool>dirty{true};bool live=false;int fade=0;float g=0;
 std::vector<float>ring;int rp=0;Cab cabs[7];std::vector<float>own;double ownRate=0;std::string path;std::mutex mx;Mixer mixer;Room room;float buf[256];double outg=0;
public:
 CinderPlugin():Plugin(pCount,NPRE,1){for(int i=0;i<pCount;i++)v[i]=PRE[0].v[i];setup(getSampleRate());}
protected:
 const char*getLabel()const override{return "CinderModularAmp";}
 const char*getDescription()const override{return "Modular tube guitar amp, solved at component level";}
 const char*getMaker()const override{return "Cinder";}
 const char*getLicense()const override{return "Private build";}
 uint32_t getVersion()const override{return d_version(1,6,0);}
 int64_t getUniqueId()const override{return d_cconst('C','d','M','A');}
 void initParameter(uint32_t i,Parameter&p)override{p.hints=kParameterIsAutomatable;p.ranges.min=0;p.ranges.max=1;p.ranges.def=PRE[0].v[i];
  auto en=[&](int n,auto name){p.hints|=kParameterIsInteger;p.ranges.max=n-1;auto*q=new ParameterEnumerationValue[n];for(int k=0;k<n;k++){q[k].value=k;q[k].label=name(k);}p.enumValues.count=n;p.enumValues.restrictedMode=true;p.enumValues.values=q;};
  auto sw=[&](const char*n,const char*s){p.name=n;p.symbol=s;p.hints|=kParameterIsBoolean|kParameterIsInteger;};
  if(i<8){p.name=String("Tube ")+String(int(i+1));p.symbol=String("tube")+String(int(i+1));en(NT+1,[](int k){return k?TUBEP[k-1].n:"Empty";});}
  else if(i<15){p.name=String("Network ")+String(int(i-6));p.symbol=String("net")+String(int(i-6));en(NN_,[](int k){return NETP[k].n;});}
  else if(i==pStack){p.name="Tone stack";p.symbol="stack";en(NS_,[](int k){return STACKP[k].n;});}
  else if(i==pPos){p.name="Tone stack position";p.symbol="stackpos";static const char*const L[]={"After last tube","Into tube 2","Into tube 3","Into tube 4","Into tube 5","Into tube 6","Into tube 7","Into tube 8"};en(8,[](int k){return L[k];});}
  else if(i==pFollow)sw("Cathode follower","follower");else if(i==pMaster)sw("Master volume fitted","masteron");
  else if(i==pPower){p.name="Power amp";p.symbol="power";en(NP_,[](int k){return POWP[k].n;});}
  else if(i==pEQ)sw("Graphic EQ","eqon");
  else if(i==pBoost){p.name="Pedal";p.symbol="pedal";en(NB_,[](int k){return BOOSTP[k].n;});}
  else if(i==pGate)sw("Noise gate","gateon");
  else if(i==pCab){p.name="Cab";p.symbol="cab";en(NC_,[](int k){return CABP[k].n;});}
  else if(i==pMix)sw("Record mix","mixeq");
  else if(i==pIn){p.name="Input trim";p.symbol="input";p.unit="dB";p.ranges.min=-24;p.ranges.max=24;}
  else if(i==pOut){p.name="Output";p.symbol="output";p.unit="dB";p.ranges.min=-60;p.ranges.max=12;}
  else if(i==pQual){p.name="Quality";p.symbol="quality";static const char*const L[]={"2x, light","4x","8x, heavy"};en(3,[](int k){return L[k];});}
  else if(i==pMud){p.name="Mud cut";p.symbol="mudcut";p.ranges.max=10;}
  else if(i==pVb){p.name="Supply";p.symbol="supply";p.unit="V";p.ranges.min=200;p.ranges.max=420;}
  else if(i>=pVal&&i<pVal+8){p.name=String("Valve type ")+String(int(i-pVal+1));p.symbol=String("valve")+String(int(i-pVal+1));en(NV+1,[](int k){return k?TRIP[k-1].n:"Stock";});}
  else if(i==pPV){p.name="Output valves";p.symbol="outvalves";en(NW+1,[](int k){return k?PENP[k-1].n:"Stock";});}
  else if(i==pTrim)sw("Bias and Sag knobs","trims");else if(i==pRoom){p.name="Room";p.symbol="room";p.ranges.max=10;}else if(i==pHf){p.name="Treble bleed";p.symbol="bleed";p.unit="pF";p.ranges.max=5000;}
  else{p.name=KNOB[i-pKnob];p.symbol=String("k")+String(int(i-pKnob));p.ranges.max=10;}}
 float getParameterValue(uint32_t i)const override{return v[i];}
 void setParameterValue(uint32_t i,float x)override{if(v[i]!=x){v[i]=x;dirty=true;}}
 void initProgramName(uint32_t i,String&n)override{n=PRE[i].n;}
 void loadProgram(uint32_t i)override{for(int k=0;k<pCount;k++)if(k!=pIn&&k!=pQual&&k!=pMud&&k!=pRoom&&k!=pMix)v[k]=PRE[i].v[k];dirty=true;}
 void initState(uint32_t,State&s)override{s.key="cab";s.label="Cab impulse response";s.defaultValue="";s.hints=kStateIsFilenamePath;}
 void setState(const char*k,const char*val)override{if(std::strcmp(k,"cab"))return;std::vector<float>x;double r=0;if(val&&*val&&readWav(val,x,r)){std::lock_guard<std::mutex>l(mx);own=x;ownRate=r;path=val;fit(5,own,ownRate);}}
 void fit(int i,const std::vector<float>&x,double r){auto y=resample(x,r,getSampleRate());size_t n=std::min<size_t>(y.size(),size_t(getSampleRate()*.0854));y.resize(n);for(size_t k=n*3/4;k<n;k++){double c=std::cos((k-n*.75)/(n*.25)*M_PI/2);y[k]*=float(c*c);}double s=0;for(float q:y)s+=q*q;s=1/std::sqrt(s+1e-20)*std::sqrt(48000/getSampleRate());for(float&q:y)q*=float(s);
  std::vector<float>h(size_t(getSampleRate()*.0854)+8,0.f);for(size_t k=0;k<n;k++)h[h.size()-1-k]=y[k];cabs[i].h.swap(h);}
 void setup(double fs){auto V=[](const float*a,size_t n){return std::vector<float>(a,a+n);};std::lock_guard<std::mutex>l(mx);fit(1,V(IR_c412,4096),48e3);fit(2,V(IR_c112,2048),48e3);fit(3,V(IR_c212,2048),48e3);fit(4,V(IR_c212v,2048),48e3);fit(6,V(IR_v30,4096),48e3);if(own.empty())cabs[5].h=cabs[1].h;else fit(5,own,ownRate);
  ring.assign(2*cabs[1].h.size(),0.f);rp=0;mixer=Mixer();room.init(fs);setLatency(31);dirty=true;live=false;}
 void sampleRateChanged(double fs)override{setup(fs);}
 void activate()override{dirty=true;live=false;}
 // everything that changes the circuit's shape, and so needs a new bias point
 void signature(std::vector<int>&o){o.clear();for(int i=0;i<=pBoost;i++)o.push_back(int(v[i]+.5f));o.push_back(int(v[pQual]+.5f));o.push_back(int(v[pVb]));o.push_back(int(v[pHf]));for(int i=0;i<=8;i++)o.push_back(int(v[pVal+i]+.5f));}
 std::vector<int>ns;
 void rebuild(){int os=2<<int(v[pQual]+.5f);if(getSampleRate()>80e3&&os>2)os/=2;Build b;if(!b.make(v,cfg,os)){live=false;return;}std::memcpy(e.cbuf,cfg,sizeof(double)*b.n);if(!live||fade<0){e.init(getSampleRate());sig=ns;live=true;}else e.update();}
 void run(const float**in,float**out,uint32_t n)override{
#if defined(__SSE2__)
  const unsigned cs=_mm_getcsr();_mm_setcsr(cs|0x8040);
#endif
  if(dirty.exchange(false)){signature(ns);if(live&&ns!=sig)fade=std::max(1,int(getSampleRate()*.006));else{fade=0;rebuild();}outg=std::pow(10.,v[pOut]/20)*.4;mixer.set(v[pMix]>.5f?v[pMud]:0,getSampleRate());room.set(v[pMix]>.5f?v[pRoom]:0);}
  const float tr=std::pow(10.f,v[pIn]/20);int ci=int(v[pCab]+.5f);std::unique_lock<std::mutex>lk(mx,std::try_to_lock);const int L=int(cabs[1].h.size());
  for(uint32_t o=0;o<n;o+=256){int m=int(std::min<uint32_t>(256,n-o));for(int i=0;i<m;i++)buf[i]=in[0][o+i]*tr;if(live)e.process(buf,m);else std::memset(buf,0,sizeof buf);
   for(int i=0;i<m;i++){float t=1;if(fade>0){t=0;if(--fade==0){fade=-1;}}else if(fade<0)t=0;g+=(t-g)*(fade?.02f:.004f);double y=buf[i]*g;if(!(std::fabs(y)<1e6)){y=0;live=false;dirty=true;}
    if(ci&&lk.owns_lock()){ring[rp]=ring[rp+L]=float(y);rp=rp+1==L?0:rp+1;const float*__restrict a=&ring[rp];const float*__restrict h=cabs[ci].h.data();float s=0;for(int k=0;k<L;k++)s+=a[k]*h[k];y=s;}
    y=mixer.go(y);room.go(y);out[0][o+i]=float((y+room.L)*outg);out[1][o+i]=float((y+room.R)*outg);}
   if(fade<0){rebuild();fade=0;}}
#if defined(__SSE2__)
  _mm_setcsr(cs);
#endif
 }
 DISTRHO_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CinderPlugin)
};
Plugin*createPlugin(){return new CinderPlugin();}
END_NAMESPACE_DISTRHO
