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
#include <chrono>
#include <condition_variable>
#include <thread>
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
// Port of mix.js: low cut, mud cut, chug control, presence, high cut
struct MixSet{double mud,chug,lc,hc;bool on;};
struct Mixer{double c[7][5],z[7][2]={},el=0,em=0,g=1,T=1,a=0,r=0,fs=48000;MixSet o{0,0,0,0,false};
 void q(int i,int t,double F,double dB,double Q){double A=std::pow(10,dB/40),w=2*M_PI*std::min(F,.45*fs)/fs,C=std::cos(w),al=std::sin(w)/2/Q,b0,b1,b2,a0=1+al,a2=1-al;if(t==0){b0=b2=(1+C)/2;b1=-1-C;}else if(t==1){b0=b2=(1-C)/2;b1=1-C;}else if(t==2){b0=al;b1=0;b2=-al;}else{b0=1+al*A;b1=-2*C;b2=1-al*A;a0=1+al/A;a2=1-al/A;}double*p=c[i];p[0]=b0/a0;p[1]=b1/a0;p[2]=b2/a0;p[3]=-2*C/a0;p[4]=a2/a0;}
 void set(const MixSet&n){o=n;q(0,0,o.lc,0,.54);q(1,0,o.lc,0,1.31);q(2,3,210,-1.1*o.mud,.75);q(3,2,170,0,.8);q(4,2,1500,0,.5);q(5,3,3000,.45*o.mud,.8);q(6,1,o.hc,0,.7);T=std::pow(10,(13-1.1*o.chug)/20);a=1-std::exp(-1/(.004*fs));r=1-std::exp(-1/(.07*fs));}
 void init(double f){fs=f;for(auto&q:z)q[0]=q[1]=0;el=em=0;g=1;o.on=false;o.lc=0;}
 // knobs glide, so automation doesn't step
 void glide(const MixSet&n){if(o.lc<=0){set(n);return;}auto m=[](double x,double y){return std::fabs(y-x)<1e-3*std::fabs(y)+1e-3?y:x+.25*(y-x);};MixSet k{m(o.mud,n.mud),m(o.chug,n.chug),m(o.lc,n.lc),m(o.hc,n.hc),n.on};if(k.mud!=o.mud||k.chug!=o.chug||k.lc!=o.lc||k.hc!=o.hc)set(k);o.on=n.on;}
 double f(int i,double x){double*p=c[i],y=p[0]*x+z[i][0];z[i][0]=p[1]*x-p[3]*y+z[i][1];z[i][1]=p[2]*x-p[4]*y;return y;}
 double go(double x){if(!o.on)return x;x=f(2,f(1,f(0,x)));double l=f(3,x),m=f(4,x),L=l*l,M=m*m;el+=(L-el)*(L>el?a:r);em+=(M-em)*(M>em?a:r);double q=T*std::sqrt((em+1e-14)/(el+1e-14)),t=q<1&&o.chug>0?std::max(.25,std::sqrt(q*std::sqrt(q))):1;g+=(t-g)*(t<g?a:r);return f(6,f(5,x+(g-1)*l));}};
// Port of Room in mix.js
struct Room{std::vector<double>D[8],A[2],P;double G[8],z[8]={},h=0,hc=0,d=0,a=0,L=0,R=0;size_t i[11]={};
 void init(double fs){static const int T[]={1103,1361,1549,1787,2011,2239,2473,2687};double k=fs/48000;for(int j=0;j<8;j++){D[j].assign(size_t(T[j]*k+.5),0.);G[j]=std::pow(10.,-3.*T[j]/48000/.55);z[j]=0;}A[0].assign(size_t(233*k+.5),0.);A[1].assign(size_t(709*k+.5),0.);P.assign(size_t(480*k+.5),0.);std::memset(i,0,sizeof i);h=0;hc=1-std::exp(-2*M_PI*350/fs);d=1-std::exp(-2*M_PI*4200/fs);}
 void set(double m){a=m>0?.05*std::pow(m/3,1.5):0;}
 double t(std::vector<double>&b,int n,double v){double y=b[i[n]];b[i[n]]=v;if(++i[n]==b.size())i[n]=0;return y;}
 void go(double x){if(a==0){L=R=0;return;}x=t(P,10,x);h+=(x-h)*hc;x-=h;for(int j=0;j<2;j++){double q=A[j][i[8+j]],w=x+.6*q;x=q-.6*w;t(A[j],8+j,w);}
  double s=0,y[8];for(int j=0;j<8;j++){double v=D[j][i[j]];z[j]+=(v-z[j])*d;y[j]=z[j]*G[j];s+=y[j];}s*=.25;for(int j=0;j<8;j++)t(D[j],j,x*(j&1?-1:1)+y[j]-s);L=a*(y[0]+y[2]-y[4]+y[6]);R=a*(y[1]-y[3]+y[5]+y[7]);}};
class CinderPlugin:public Plugin{
 float v[pCount];double cfg[1200]={};std::vector<int>sig,ns;std::atomic<bool>dirty{true},kern{true};bool live=false;float g=0;
 // two engines: one plays while a thread builds and settles the other, so a new amp never stalls the audio
 Amp amp[2];int now=0;std::thread th;std::mutex jm;std::condition_variable jc;std::atomic<int>job{0};std::atomic<bool>quit{false};float jv[pCount];std::vector<int>js;double jcfg[1200]={};bool jok=false;int wait=0,fade=0;
 // cab: slots at the session's rate, and two mixed-down kernels to crossfade between
 static constexpr int OWN2=NC_;std::vector<float>slot[NC_+1],K[2],ring,own[2];double ownRate[2]={0,0};bool has[2]={false,false};std::mutex mx;int kc=0,L=0,rp=0,xf=0,xn=1;
 Mixer mixer;Room room;float buf[256];double og=0,ig=0,rm=0;float pk[3]={-90,-90,0};float hold[2]={0,0};
public:
 CinderPlugin():Plugin(pAll,NPRE,2){for(int i=0;i<pCount;i++)v[i]=PRE[0].v[i];js.reserve(128);sig.reserve(128);ns.reserve(128);setup(getSampleRate());th=std::thread([this]{work();});}
 ~CinderPlugin()override{quit=true;jc.notify_all();th.join();}
protected:
 const char*getLabel()const override{return "CinderModularAmp";}
 const char*getDescription()const override{return "Modular tube guitar amp, solved at component level";}
 const char*getMaker()const override{return "Cinder";}
 const char*getLicense()const override{return "Copyright LuisMars, all rights reserved";}
 uint32_t getVersion()const override{return d_version(1,9,0);}
 int64_t getUniqueId()const override{return d_cconst('C','d','M','A');}
 void initParameter(uint32_t i,Parameter&p)override{if(i>=pCount){static const char*const N[]={"Input peak","Output peak","Chug reduction"},*const S[]={"inpeak","outpeak","chuggr"};p.hints=kParameterIsAutomatable|kParameterIsOutput;p.name=N[i-pCount];p.symbol=S[i-pCount];p.unit="dB";p.ranges.min=i==pGR?-24:-90;p.ranges.max=i==pGR?0:24;p.ranges.def=p.ranges.min;return;}
  p.hints=kParameterIsAutomatable;p.ranges.min=0;p.ranges.max=1;p.ranges.def=PRE[0].v[i];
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
  else if(i==pMicB){p.name="Second mic";p.symbol="mic2";en(NC_,[](int k){return k?CABP[k].n:"Off";});}
  else if(i==pBlend){p.name="Mic blend";p.symbol="blend";p.ranges.max=10;}else if(i==pPhase)sw("Second mic phase","phase2");
  else if(i==pLoCut){p.name="Low cut";p.symbol="locut";p.unit="Hz";p.ranges.min=20;p.ranges.max=200;}else if(i==pHiCut){p.name="High cut";p.symbol="hicut";p.unit="Hz";p.ranges.min=4000;p.ranges.max=20000;}
  else if(i==pChug){p.name="Chug control";p.symbol="chug";p.ranges.max=10;}else if(i==pDbu){p.name="Interface level";p.symbol="dbu";p.unit="dBu";p.ranges.min=0;p.ranges.max=26;}else if(i==pNN)sw("Learned correction","learned");
  else{p.name=KNOB[i-pKnob];p.symbol=String("k")+String(int(i-pKnob));p.ranges.max=10;}}
 static bool global(int k){return k==pIn||k==pQual||k==pMud||k==pRoom||k==pMix||(k>=pLoCut&&k<=pDbu);}
 float getParameterValue(uint32_t i)const override{return i<pCount?v[i]:pk[i-pCount];}
 void setParameterValue(uint32_t i,float x)override{if(i>=pCount||v[i]==x)return;v[i]=x;if(i==pCab||i==pMicB||i==pBlend||i==pPhase)kern=true;else if(i!=pIn&&i!=pOut&&i!=pMud&&i!=pRoom&&i!=pMix&&(i<pLoCut||i==pNN))dirty=true;}
 void initProgramName(uint32_t i,String&n)override{n=PRE[i].n;}
 void loadProgram(uint32_t i)override{for(int k=0;k<pCount;k++)if(!global(k))v[k]=PRE[i].v[k];dirty=true;kern=true;}
 void initState(uint32_t i,State&s)override{s.key=i?"cab2":"cab";s.label=i?"Second mic impulse response":"Cab impulse response";s.defaultValue="";s.hints=kStateIsFilenamePath;}
 void setState(const char*k,const char*val)override{const int w=!std::strcmp(k,"cab")?0:!std::strcmp(k,"cab2")?1:-1;if(w<0)return;std::vector<float>x;double r=0;if(val&&*val&&readWav(val,x,r)){auto y=fit(x,r,getSampleRate());std::lock_guard<std::mutex>l(mx);own[w]=x;ownRate[w]=r;has[w]=true;slot[w?OWN2:5].swap(y);kern=true;}}
 // to the session's rate, faded out, unit energy, reversed for the convolution
 static std::vector<float>fit(const std::vector<float>&x,double r,double fs){auto y=resample(x,r,fs);size_t n=std::min<size_t>(y.size(),size_t(fs*.0854));y.resize(n);for(size_t k=n*3/4;k<n;k++){double c=std::cos((k-n*.75)/(n*.25)*M_PI/2);y[k]*=float(c*c);}double s=0;for(float q:y)s+=q*q;s=1/std::sqrt(s+1e-20)*std::sqrt(48000/fs);for(float&q:y)q*=float(s);
  std::vector<float>h(size_t(fs*.0854)+8,0.f);for(size_t k=0;k<n;k++)h[h.size()-1-k]=y[k];return h;}
 void setup(double fs){auto V=[](const float*a,size_t n){return std::vector<float>(a,a+n);};std::lock_guard<std::mutex>l(mx);
#define SLOT(i,n) slot[i]=fit(V(IR_##n,sizeof IR_##n/4),48e3,fs)
  SLOT(1,c412);SLOT(2,c112);SLOT(3,c212);SLOT(4,c212v);SLOT(6,v30);SLOT(7,v30b);SLOT(8,v30p);SLOT(9,dv77);SLOT(10,e606);
#undef SLOT
  slot[5]=has[0]?fit(own[0],ownRate[0],fs):slot[6];slot[OWN2]=has[1]?fit(own[1],ownRate[1],fs):slot[6];L=int(slot[1].size());K[0].assign(L,0.f);K[1].assign(L,0.f);ring.assign(2*L,0.f);rp=0;xf=0;xn=std::max(1,int(fs*.02));mixer.init(fs);room.init(fs);setLatency(31);}
 void impulse(std::vector<float>&k){std::fill(k.begin(),k.end(),0.f);k[L-1]=1;}
 // one kernel from two microphones, at constant loudness
 void mixdown(std::vector<float>&k){const int a=int(v[pCab]+.5f),b=int(v[pMicB]+.5f);const float*A=slot[a].data(),*B=slot[b==5?OWN2:b].data();if(!b){std::memcpy(k.data(),A,sizeof(float)*L);return;}const float w=v[pBlend]/10,x=1-w,y=v[pPhase]>.5f?-w:w;double s=0,t=0;for(int i=0;i<L;i++){k[i]=x*A[i]+y*B[i];s+=double(k[i])*k[i];t+=double(A[i])*A[i];}const float q=float(std::sqrt(t/std::max(s,t*.01)));for(int i=0;i<L;i++)k[i]*=q;}
 void sampleRateChanged(double fs)override{idle();live=false;setup(fs);fresh();}
 void activate()override{idle();live=false;fresh();}
 void idle(){while(job==1)std::this_thread::sleep_for(std::chrono::milliseconds(1));job=0;fade=0;wait=0;}
 // not on the audio thread: settle the amp and load the cab before the first sample
 void fresh(){std::fill(ring.begin(),ring.end(),0.f);dirty=false;kern=false;signature(ns,v);boot();{std::lock_guard<std::mutex>l(mx);if(int(v[pCab]+.5f))mixdown(K[kc]);else impulse(K[kc]);}xf=0;mixer.init(getSampleRate());mixer.glide(want());ig=inGain();og=outGain();rm=v[pMix]>.5f?v[pRoom]:0;room.set(rm);g=0;pk[0]=pk[1]=-90;pk[2]=0;}
 int oversample(float q)const{int os=2<<int(q+.5f);return getSampleRate()>80e3&&os>2?os/2:os;}
 void boot(){Build b;live=b.make(v,cfg,oversample(v[pQual]));if(!live)return;Amp&a=amp[now];std::memcpy(a.cbuf,cfg,sizeof(double)*b.n);a.init(getSampleRate());sig=ns;}
 MixSet want()const{return{v[pMud],v[pChug],v[pLoCut],v[pHiCut],v[pMix]>.5f};}
 // 0 dBFS is 4.36 V peak inside the amp, which is 12 dBu
 double inGain()const{return std::pow(10.,(v[pIn]+v[pDbu]-12)/20);} double outGain()const{return std::pow(10.,v[pOut]/20)*.4;}
 // everything that changes the circuit's shape, and so needs a new bias point
 static void signature(std::vector<int>&o,const float*v){o.clear();for(int i=0;i<=pBoost;i++)o.push_back(int(v[i]+.5f));o.push_back(int(v[pQual]+.5f));o.push_back(int(v[pVb]));o.push_back(int(v[pHf]));o.push_back(int(v[pNN]+.5f));for(int i=0;i<=8;i++)o.push_back(int(v[pVal+i]+.5f));}
 void work(){while(!quit){{std::unique_lock<std::mutex>l(jm);jc.wait_for(l,std::chrono::milliseconds(25),[this]{return quit||job==1;});}if(quit)return;if(job!=1)continue;
#if defined(__SSE2__)
   _mm_setcsr(_mm_getcsr()|0x8040);
#endif
   Build b;jok=b.make(jv,jcfg,oversample(jv[pQual]));if(jok){Amp&a=amp[1-now];std::memcpy(a.cbuf,jcfg,sizeof(double)*b.n);a.init(getSampleRate());}job=2;}}
 // fast-math removes ordinary NaN tests, so look at the exponent bits
 static float clean(float x){uint32_t b;std::memcpy(&b,&x,4);return (b&0x7f800000u)==0x7f800000u?0.f:std::min(16.f,std::max(-16.f,x));}
 static bool sane(float x){uint32_t b;std::memcpy(&b,&x,4);return (b&0x7f800000u)<0x49800000u;}
 void run(const float**in,float**out,uint32_t n)override{
#if defined(__SSE2__)
  const unsigned cs=_mm_getcsr();_mm_setcsr(cs|0x8040);
#endif
  if(!live&&dirty.exchange(false)){signature(ns,v);boot();}
  if(job==0&&dirty.exchange(false)){signature(ns,v);if(ns!=sig){std::memcpy(jv,v,sizeof jv);js=ns;wait=0;job=1;jc.notify_one();}else{Build b;if(b.make(v,cfg,oversample(v[pQual]))){std::memcpy(amp[now].cbuf,cfg,sizeof(double)*b.n);amp[now].update();}}}
  if(job==1){wait+=int(n);if(wait>getSampleRate()*.15)while(job==1)std::this_thread::sleep_for(std::chrono::microseconds(200));} // only an offline render gets here
  if(job==2&&!fade)fade=std::max(1,int(getSampleRate()*.006));
  if(!xf&&kern){std::unique_lock<std::mutex>lk(mx,std::try_to_lock);if(lk.owns_lock()){kern=false;if(int(v[pCab]+.5f))mixdown(K[1-kc]);else impulse(K[1-kc]);kc=1-kc;xf=xn;}}
  const double ti=inGain(),to=outGain(),s1=1-std::exp(-1/(.005*getSampleRate())),tr=v[pMix]>.5f?v[pRoom]:0;float gr=1;
  for(uint32_t o=0;o<n;o+=256){const int m=int(std::min<uint32_t>(256,n-o));for(int i=0;i<m;i++){ig+=(ti-ig)*s1;const float x=clean(in[0][o+i]);hold[0]=std::max(hold[0],std::fabs(x));buf[i]=float(x*ig);}if(live)amp[now].process(buf,m);else std::memset(buf,0,sizeof buf);
   mixer.glide(want());if(rm!=tr){rm=std::fabs(tr-rm)<.01?tr:rm+.25*(tr-rm);room.set(rm);}
   for(int i=0;i<m;i++){float t=1;if(fade>0){t=0;if(fade>1)fade--;}g+=(t-g)*(t<g?.03f:.004f);double y=buf[i]*g;if(!sane(buf[i])){y=0;live=false;dirty=true;}
    ring[rp]=ring[rp+L]=float(y);rp=rp+1==L?0:rp+1;y=conv(K[kc].data());if(xf){const double w=double(xf)/xn;y=y*(1-w)+w*conv(K[1-kc].data());xf--;}
    y=mixer.go(y);room.go(y);og+=(to-og)*s1;out[0][o+i]=float((y+room.L)*og);out[1][o+i]=float((y+room.R)*og);hold[1]=std::max(hold[1],std::fabs(out[0][o+i]));gr=std::min(gr,float(mixer.g));}
   if(fade==1&&job==2){if(jok)now=1-now;sig=js;live=live||jok;fade=0;job=0;dirty=true;}}
  const float dk=float(20*double(n)/getSampleRate());for(int k=0;k<2;k++){const float d=hold[k]>1e-5f?20*std::log10(hold[k]):-90;pk[k]=std::max(d,std::max(-90.f,pk[k]-dk));hold[k]=0;}pk[2]=v[pMix]>.5f?std::max(-24.f,20*std::log10(std::max(gr,1e-3f))):0;
#if defined(__SSE2__)
  _mm_setcsr(cs);
#endif
 }
 float conv(const float*__restrict h)const{const float*__restrict a=&ring[rp];float s=0;for(int k=0;k<L;k++)s+=a[k]*h[k];return s;}
 DISTRHO_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CinderPlugin)
};
Plugin*createPlugin(){return new CinderPlugin();}
END_NAMESPACE_DISTRHO
