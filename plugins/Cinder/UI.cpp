#include "DistrhoUI.hpp"
#include "Build.hpp"
#include "Font.h"
#include "Images.h"
#include "Cabs.h"
#include "Engine.hpp"
#include <atomic>
#include <cstring>
#include <memory>
#include <mutex>
#include <thread>
#include <array>
#include <functional>
#include <map>
#include <string>
#include <vector>
START_NAMESPACE_DISTRHO
// Measures what each choice would do to the current amp, on a thread of its own: gain, lows, mids, bite, punch in dB.
struct Meter{
 struct Job{int id;float v[pCount];};std::thread th;std::atomic<bool>stop{false},fresh{false};std::mutex mx;std::vector<std::pair<int,std::array<float,5>>>out;
 static void fft(std::vector<double>&re,std::vector<double>&im){const size_t n=re.size();for(size_t i=1,j=0;i<n;i++){size_t b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){std::swap(re[i],re[j]);std::swap(im[i],im[j]);}}
  for(size_t l=2;l<=n;l<<=1){const double w=-2*M_PI/l,wr=std::cos(w),wi=std::sin(w);for(size_t i=0;i<n;i+=l){double a=1,b=0;for(size_t k=0;k<l/2;k++){const size_t p=i+k,q=p+l/2;const double xr=re[q]*a-im[q]*b,xi=re[q]*b+im[q]*a;re[q]=re[p]-xr;im[q]=im[p]-xi;re[p]+=xr;im[p]+=xi;const double t=a*wr-b*wi;b=a*wi+b*wr;a=t;}}}}
 static std::array<float,5>one(cinder::Engine&e,const float*v,const std::vector<double>*ir){std::array<float,5>r{};Build B;std::vector<double>c(1200);if(!B.make(v,c.data(),2))return r;c[21]=0;std::memset((void*)&e,0,sizeof e);std::memcpy(e.cbuf,c.data(),sizeof(double)*B.n);if(!e.init(48000))return r;
  std::vector<float>x(4800);for(int i=0;i<4800;i++)x[i]=float(1e-4*std::sin(2*M_PI*700*i/48000.)*std::min(1.,i/900.));for(int i=0;i<4800;i+=480)e.process(&x[i],480,-1);double a=0,b=0;for(int i=2400;i<4800;i++){a+=x[i]*std::cos(2*M_PI*700*i/48000.);b+=x[i]*std::sin(2*M_PI*700*i/48000.);}r[0]=float(20*std::log10(std::hypot(a,b)+1e-12));
  const int n=int(sizeof RIFF/sizeof RIFF[0]),N=65536;std::vector<float>y(n);for(int i=0;i<n;i++)y[i]=RIFF[i]/32768.f;for(int i=0;i<n;i+=480)e.process(&y[i],std::min(480,n-i),-1);double s=0,p=0;for(float q:y){s+=q*q;p=std::max(p,double(std::fabs(q)));}
  std::vector<double>re(N),im(N);for(int i=0;i<n;i++)re[i]=y[i];fft(re,im);auto band=[&](double lo,double hi){double t=0;for(int i=int(lo*N/48000);i<hi*N/48000;i++)t+=(re[i]*re[i]+im[i]*im[i])*(ir?(*ir)[i]:1);return 10*std::log10(t+1e-20);};const double L=band(60,160),Z=band(300,1000),U=band(1500,5000),A=(L+Z+U)/3;r[1]=float(L-A);r[2]=float(Z-A);r[3]=float(U-A);r[4]=float(20*std::log10(p/std::sqrt(s/n+1e-20)+1e-9));return r;}
 void start(std::vector<Job>j){halt();out.clear();th=std::thread([this,j=std::move(j)]{std::unique_ptr<cinder::Engine>e(new cinder::Engine());std::vector<double>H[7];auto ir=[&](int k)->const std::vector<double>*{static const float*const T[]={nullptr,IR_c412,IR_c112,IR_c212,IR_c212v,IR_c412,IR_v30};static const int Z[]={0,4096,2048,2048,2048,4096,4096};if(k<1||k>6)return nullptr;if(H[k].empty()){std::vector<double>r(65536),q(65536);for(int i=0;i<Z[k];i++)r[i]=T[k][i];fft(r,q);H[k].resize(32768);for(int i=0;i<32768;i++)H[k][i]=r[i]*r[i]+q[i]*q[i];}return &H[k];};
   for(auto&q:j){if(stop)return;auto r=one(*e,q.v,ir(int(q.v[pCab]+.5f)));std::lock_guard<std::mutex>l(mx);out.push_back({q.id,r});fresh=true;}});}
 void halt(){stop=true;if(th.joinable())th.join();stop=false;}
 ~Meter(){halt();}};
class CinderUI:public UI{
 float v[pCount];int drag=-1;double dy=0,dv=0;struct Hit{float x,y,w,h;std::function<void()>f;int knob;};std::vector<Hit>hits;struct Item{std::string a,b;int id;bool head;};std::vector<Item>menu;std::string mt,why;std::function<void(int)>mf;std::function<void(float*,int)>ap;Meter meter;std::map<int,std::array<float,5>>dm;int so=-1;bool circ=false;std::map<int,std::array<float,3>>pk;NanoImage iBg,iP0,iP1,iKn,iCap,iV[9];int scroll=0,cur=-1;bool open=false;std::string cab;double lastT=0;int lastK=-1;
 static constexpr float WW=1120,HH=800;float s=1,ox=0,oy=0;
 Color paper{19,13,13},ink{241,232,228},mut{184,168,164},ln{92,76,75},red{255,122,104},leg{240,207,203},wh{255,255,255},blk{18,10,11};FontId reg=-1,bold=-1;
public:
 CinderUI():UI(DISTRHO_UI_DEFAULT_WIDTH,DISTRHO_UI_DEFAULT_HEIGHT){reg=createFontFromMemory("r",FONT_REG,sizeof FONT_REG,false);bold=createFontFromMemory("b",FONT_BOLD,sizeof FONT_BOLD,false);for(int i=0;i<pCount;i++)v[i]=PRE[0].v[i];setGeometryConstraints(700,500,true);auto I=[&](const unsigned char*d,size_t n){return createImageFromMemory(d,uint(n),0);};iBg=I(IMG_bg,sizeof IMG_bg);iP0=I(IMG_peds0,sizeof IMG_peds0);iP1=I(IMG_peds1,sizeof IMG_peds1);iKn=I(IMG_knob,sizeof IMG_knob);iCap=I(IMG_cap,sizeof IMG_cap);iV[0]=I(IMG_v_6L6,sizeof IMG_v_6L6);iV[1]=I(IMG_v_EL34,sizeof IMG_v_EL34);iV[2]=I(IMG_v_6V6,sizeof IMG_v_6V6);iV[3]=I(IMG_v_EL84,sizeof IMG_v_EL84);iV[4]=I(IMG_v_KT88,sizeof IMG_v_KT88);iV[5]=I(IMG_v_6550,sizeof IMG_v_6550);iV[6]=I(IMG_v_KT66,sizeof IMG_v_KT66);iV[7]=I(IMG_v_KT77,sizeof IMG_v_KT77);iV[8]=I(IMG_v_pre,sizeof IMG_v_pre);}
protected:
 void parameterChanged(uint32_t i,float x)override{if(i<pCount){v[i]=x;repaint();}}
 void programLoaded(uint32_t p)override{if(p<NPRE)for(int k=0;k<pCount;k++)if(k!=pIn&&k!=pQual&&k!=pMud&&k!=pRoom&&k!=pMix)v[k]=PRE[p].v[k];repaint();}
 void stateChanged(const char*k,const char*x)override{if(!std::strcmp(k,"cab")){setCab(x);repaint();}}
 void setCab(const char*x){cab=x?x:"";size_t p=cab.find_last_of("/\\");if(p!=std::string::npos)cab=cab.substr(p+1);}
 int iv(int i)const{return int(v[i]+.5f);}
 void set(int i,float x){editParameter(i,true);v[i]=x;setParameterValue(i,x);editParameter(i,false);repaint();}
 void preset(int p){for(int k=0;k<pCount;k++)if(k!=pIn&&k!=pQual&&k!=pMud&&k!=pRoom&&k!=pMix&&v[k]!=PRE[p].v[k])set(k,PRE[p].v[k]);}
 int match()const{for(int p=0;p<NPRE;p++){bool ok=true;for(int k=0;k<pCount&&ok;k++)if(k!=pIn&&k!=pOut&&k!=pQual&&k!=pMix&&k!=pMud&&k!=pRoom&&std::fabs(v[k]-PRE[p].v[k])>.01f)ok=false;if(ok)return p;}return -1;}
 // f applies the choice; a applies it to a copy of the parameters, for measuring
 void show(const char*t,const char*w,std::vector<Item>m,int c,std::function<void(int)>f,std::function<void(float*,int)>a){mt=t;why=w;menu=std::move(m);cur=c;mf=f;ap=a;open=true;scroll=0;so=-1;dm.clear();std::vector<Meter::Job>j;Meter::Job q;q.id=-1;std::memcpy(q.v,v,sizeof v);j.push_back(q);for(auto&i:menu)if(i.id!=99){std::memcpy(q.v,v,sizeof v);q.id=i.id;ap(q.v,i.id);j.push_back(q);}meter.start(std::move(j));repaint();}
 void uiIdle()override{if(meter.fresh.exchange(false)){std::lock_guard<std::mutex>l(meter.mx);for(auto&q:meter.out)dm[q.first]=q.second;repaint();}}
 void txt(float x,float y,float sz,const char*t,Color c,int al_=ALIGN_LEFT|ALIGN_MIDDLE,float w=0){fontSize(sz);fillColor(c);textAlign(al_);if(w>0){std::string q=t;Rectangle<float>b;while(q.size()>3){textBounds(0,0,q.c_str(),nullptr,b);if(b.getWidth()<=w)break;q.pop_back();if(q.size()>3){q.pop_back();q+=".";}}text(x,y,q.c_str(),nullptr);}else text(x,y,t,nullptr);}
 void hit(float x,float y,float w,float h,std::function<void()>f,int k=-1){hits.push_back({x,y,w,h,f,k});}

 // ---- drawing: a schematic on paper, an engraved faceplate
 void B_(){fontFaceId(bold);} void N_(){fontFaceId(reg);}
 void L(std::initializer_list<float>p){beginPath();auto i=p.begin();float x=*i++,y=*i++;moveTo(x,y);while(i!=p.end()){x=*i++;y=*i++;lineTo(x,y);}stroke();}
 void zig(float x,float y,float h){beginPath();moveTo(x,y);const float q=h/6;for(int i=0;i<6;i++)lineTo(x+(i%2?-4.f:4.f),y+q*(i+.5f));lineTo(x,y+h);stroke();}
 void gnd(float x,float y){L({x-7,y,x+7,y});L({x-4.5f,y+3.5f,x+4.5f,y+3.5f});L({x-2,y+7,x+2,y+7});}
 void arrow(float x,float y,float from){L({from,y,x,y});L({x+4,y-3.5f,x,y,x+4,y+3.5f});}
 void rect_(float x,float y,float w,float h,Color c){beginPath();rect(x,y,w,h);fillColor(c);fill();}
 std::string val(double r){char b[16];if(r>=1e6)std::snprintf(b,16,"%gM",r/1e6);else if(r>=1e3)std::snprintf(b,16,"%gk",r/1e3);else std::snprintf(b,16,"%g",r);return b;}
 // two centred lines, broken at a space
 float label(float cx,float y,float w,const std::string&t,Color c){B_();fontSize(14);fillColor(c);textAlign(ALIGN_CENTER|ALIGN_MIDDLE);Rectangle<float>r;textBounds(0,0,t.c_str(),nullptr,r);if(r.getWidth()<=w-4){text(cx,y,t.c_str(),nullptr);N_();return y+16;}
  size_t best=std::string::npos;for(size_t i=0;i<t.size();i++)if(t[i]==' '&&(best==std::string::npos||std::abs(int(i)*2-int(t.size()))<std::abs(int(best)*2-int(t.size()))))best=i;if(best==std::string::npos){txt(cx,y,13,t.c_str(),c,ALIGN_CENTER|ALIGN_MIDDLE,w-2);N_();return y+16;}
  txt(cx,y,14,t.substr(0,best).c_str(),c,ALIGN_CENTER|ALIGN_MIDDLE,w-2);txt(cx,y+15,14,t.substr(best+1).c_str(),c,ALIGN_CENTER|ALIGN_MIDDLE,w-2);N_();return y+31;}
 float link(float x,float y,const char*t,int on,std::function<void()>f){B_();fontSize(15);fillColor(ink);textAlign(ALIGN_LEFT|ALIGN_MIDDLE);Rectangle<float>r;textBounds(0,0,t,nullptr,r);const float w=r.getWidth();text(x,y,t,nullptr);N_();strokeColor(on==1?red:ln);strokeWidth(2);L({x,y+11,x+w,y+11});hit(x-4,y-16,w+8,34,f);return x+w+24;}
 static constexpr const char*WT="Each valve stage adds gain and decides how the note clips. A 10k to 39k cathode runs cold and bites; a small cathode capacitor trims lows.";
 void pickTube(int i){std::vector<Item>m;bool any=false;for(int j=0;j<8;j++)if(j!=i&&iv(pTube+j))any=true;if(iv(pTube+i)&&any)m.push_back({"Pull this valve","leaves the socket empty",0,false});for(int k=0;k<NT;k++){std::string a=TUBEP[k].n;m.push_back({a,TUBEP[k].d,k+1,false});}std::string q="V"+std::to_string(i+1)+" circuit";show(q.c_str(),WT,m,iv(pTube+i),[=](int k){set(pTube+i,k);if(iv(pVal+i))set(pVal+i,0);},[=](float*q,int k){q[pTube+i]=float(k);q[pVal+i]=0;});}
 void pickType(int i){const int st=TUBEP[iv(pTube+i)-1].type,ty=iv(pVal+i)?iv(pVal+i)-1:st;std::vector<Item>m;for(int k=0;k<NV;k++)m.push_back({std::string(TRIP[k].n)+(k==st?", stock":""),TRIP[k].d,k,false});std::string s_="V"+std::to_string(i+1)+" valve type";show(s_.c_str(),"Less gain in the first stage cleans up better. Later stages change how hard the amp clips.",m,ty,[=](int k){set(pVal+i,k==st?0:k+1);},[=](float*q,int k){q[pVal+i]=k==st?0.f:float(k+1);});}
 void pickOut(){const int st=POWP[iv(pPower)].v,ty=iv(pPV)?iv(pPV)-1:st;std::vector<Item>m;for(int j=0;j<NW;j++)m.push_back({std::string(PENP[j].n)+(j==st?", stock":""),PENP[j].d,j,false});show("Output valves","Bias is reset for each type. They matter most when the amp is loud.",m,ty,[=](int j){set(pPV,j==st?0:j+1);},[=](float*q,int j){q[pPV]=j==st?0.f:float(j+1);});}
 void pickCab(){const int k=iv(pCab);std::vector<Item>m;for(int j:{0,1,6,2,3,4,5})m.push_back({j==5&&!cab.empty()?"Your cab: "+cab:CABP[j].n,CABP[j].d,j,false});m.push_back({"Load a cab file...","WAV impulse response",99,false});show("Speaker cab","The biggest single change you can make to the sound.",m,k,[=](int j){if(j==99||(j==5&&cab.empty())){requestStateFile("cab");set(pCab,5);}else set(pCab,j);},[](float*q,int j){q[pCab]=float(j);});}
 void img(const NanoImage&im,float x,float y,float w,float h,float sx,float sy,float sw,float sh,float alpha=1){const float kx=w/sw,ky=h/sh;const Size<uint>z=im.getSize();beginPath();rect(x,y,w,h);fillPaint(imagePattern(x-sx*kx,y-sy*ky,z.getWidth()*kx,z.getHeight()*ky,0,im,alpha));fill();}
 void whole(const NanoImage&im,float x,float y,float w,float h,float a=1){const Size<uint>z=im.getSize();img(im,x,y,w,h,0,0,z.getWidth(),z.getHeight(),a);}
 std::array<float,3>mem(int j){static const float D[5][3]={{5,5,5},{1,6,5},{0,5,5},{0,5,5},{7,6,4}};if(j==iv(pBoost)&&j)return{{v[pKnob+K_Boost_drive],v[pKnob+K_Boost_drive+1],v[pKnob+K_Boost_drive+2]}};auto i=pk.find(j);if(i!=pk.end())return i->second;return{{D[j][0],D[j][1],D[j][2]}};}
 // one drive pedal at a time; each keeps its own knobs
 void stomp(int j){const int c=iv(pBoost);if(c)pk[c]=mem(c);if(j){const auto a=mem(j);set(pBoost,j);for(int z=0;z<3;z++)set(pKnob+K_Boost_drive+z,a[z]);}else set(pBoost,0);}
 void onNanoDisplay()override{const float W=getWidth(),H=getHeight();s=std::min(W/WW,H/HH);ox=(W-WW*s)/2;oy=(H-HH*s)/2;hits.clear();rect_(0,0,W,H,Color(10,7,6));save();translate(ox,oy);scale(s,s);lineCap(ROUND);lineJoin(ROUND);whole(iBg,0,0,WW,HH);
  const int p=match();const std::string nm=p<0?"Your own build":PRE[p].n;N_();
  B_();txt(24,24,24,"Cinder",ink);strokeWidth(2);strokeColor(ink);L({134,18,128,24,134,30});hit(114,4,34,40,[=]{preset(((p<0?1:p)+NPRE-1)%NPRE);});float q=link(156,24,nm.c_str(),0,[=]{std::vector<Item>m;for(int i=0;i<NPRE;i++)m.push_back({PRE[i].n,PRE[i].note,i,false});show("Amps","Start from a whole amp, then swap parts. The Cinder amps are mine; the rest follow real circuits.",m,p,[this](int i){preset(i);},[](float*q,int i){for(int k=0;k<pCount;k++)if(k!=pIn&&k!=pOut&&k!=pQual&&k!=pMix&&k!=pMud&&k!=pRoom)q[k]=PRE[i].v[k];});});strokeColor(ink);strokeWidth(2);L({q-8,18,q-2,24,q-8,30});hit(q-20,4,34,40,[=]{preset((p+1)%NPRE);});
  txt(q+22,24,14,p<0?"Click any part to swap it. Drag up and down, double-click resets, Shift is fine.":PRE[p].note,mut,ALIGN_LEFT|ALIGN_MIDDLE,1010-q-30);
  static const char*const Q[]={"Quality 2x","Quality 4x","Quality 8x"};link(1024,24,Q[iv(pQual)],0,[=]{set(pQual,(iv(pQual)+1)%3);});
  valves();panel();
  float x=24;x=link(x,563,"Pedals",circ?0:1,[=]{circ=false;repaint();});x=link(x,563,"Circuit",circ?1:0,[=]{circ=true;repaint();});
  if(!circ)floor();else{rect_(0,582,WW,218,Color(14,9,9,0.985f));chain();x+=40;x=link(x,563,"Cathode follower",iv(pFollow),[=]{set(pFollow,!iv(pFollow));});std::string pos=iv(pPos)?"Tone stack into V"+std::to_string(iv(pPos)+1):"Tone stack last";x=link(x,563,pos.c_str(),0,[=]{std::vector<Item>m{{"After the last valve","The usual place for high gain",0,false}};for(int k=1;k<8;k++)m.push_back({"Into V"+std::to_string(k+1),"Shapes the distortion",k,false});show("Tone stack position","After the gain it shapes the finished sound. Before the gain it shapes the distortion.",m,iv(pPos),[=](int k){set(pPos,k);},[](float*q,int k){q[pPos]=float(k);});});
   int fr=-1;for(int i=0;i<8&&fr<0;i++)if(!iv(pTube+i))fr=i;if(fr>=0)x=link(x,563,"Add a valve",0,[=]{pickTube(fr);});}
  float r=1096;auto rl=[&](const char*t,int on,std::function<void()>f){B_();fontSize(15);textAlign(ALIGN_LEFT|ALIGN_MIDDLE);Rectangle<float>b;textBounds(0,0,t,nullptr,b);r-=b.getWidth();link(r,563,t,on,f);r-=24;};rl("Record mix",iv(pMix),[=]{set(pMix,!iv(pMix));});if(iv(pPower))rl("Bias and Sag",iv(pTrim),[=]{set(pTrim,!iv(pTrim));});rl("Graphic EQ",iv(pEQ),[=]{set(pEQ,!iv(pEQ));});rl("Master",iv(pMaster),[=]{set(pMaster,!iv(pMaster));});
  if(open)drawMenu();restore();}
 // valves on the chassis: the real number and type for this build
 void valves(){scissor(60,89,1000,180);std::vector<int>T;for(int i=0;i<8;i++)if(iv(pTube+i))T.push_back(i);const PowP&w=POWP[iv(pPower)];const int np=w.v<0?0:int(w.per)*2;const float pw=np*88.f,sp=std::min(97.f,(930-pw)/std::max<size_t>(T.size(),1));
  for(size_t j=0;j<T.size();j++){const float x=84+sp*j+(sp-91)/2;whole(iV[8],x,95,91.2f,163.2f);const int i=T[j];hit(x+15,140,61,120,[=]{pickTube(i);});}
  const int ty=iv(pPV)?iv(pPV)-1:w.v;for(int i=0;i<np;i++){const float x=1034-pw+88*i;whole(iV[ty],x,88,91.2f,163.2f);hit(x+10,92,71,165,[=]{pickOut();});}resetScissor();}
 // stompboxes
 void floor(){static const int T[]={1,4,2,3,0};static const char*const N[]={"Overdrive","HM-2 style","Treble booster","Clean boost","Noise gate"};static const float X[]={-1,0,1},Z[]={1.35f,1.75f,1.35f};static const char*const KN[]={"Drive","Tone","Level"};
  for(int i=0;i<5;i++){const float w=147,h=220.5f,x=80+i*204.f,y=580,U=35;const int t=T[i];const bool on=t?iv(pBoost)==t:iv(pGate);if(on)img(iP1,x-10,y,w+20,h,(x-10)*1.5f,0,(w+20)*1.5f,h*1.5f);
   const bool three=t==1||t==4;const Color c=i==0||i==4?Color(232,226,208):Color(28,14,12);if(three){for(int k=0;k<3;k++)pknob(x+(2.1f+X[k])*U,y+(3.4f-Z[k]*.985f)*U-3,t,k,KN[k],15,c);}else pknob(x+2.1f*U,y+(3.4f-1.62f*.985f)*U,t,2,t?"Level":"Threshold",22,c);
   txt(x+w/2,y+h-6,13,N[i],ink,ALIGN_CENTER|ALIGN_MIDDLE);hit(x+32,y+3.95f*U,w-64,72,[=]{if(t)stomp(on?0:t);else set(pGate,!iv(pGate));});}}
 void spr(float x,float y,float r,float t){const int f=int(t*63+.5f);const float z=r*144/107;img(iKn,x-z,y-z,2*z,2*z,(f%8)*108.f+.5f,(f/8)*108.f+.5f,107,107);}
 void pknob(float x,float y,int t,int k,const char*n,float r,Color c){const bool cur_=!t||iv(pBoost)==t;const int id=t?pKnob+K_Boost_drive+k:pKnob+K_Gate;const float val_=t?mem(t)[k]:v[id];spr(x,y,r,val_/10);char b[16];const bool dr=drag==id&&cur_;std::snprintf(b,16,"%.1f",val_);B_();txt(x,y+r+8,12,dr?b:n,c,ALIGN_CENTER|ALIGN_MIDDLE);N_();if(cur_)hit(x-r-2,y-r-2,2*r+4,2*r+16,[]{},id);}
 // the faceplate
 void panel(){int K[NK];Build b;const int n=b.knobs(v,K);std::vector<int>g[7];static const char*const T[]={"","Preamp","Tone","Power amp","Graphic EQ, Hz","Mix","Level"};
  for(int i=0;i<n;i++){const int k=K[i];int q=1;if(k==K_Boost_drive||k==K_Boost_tone||k==K_Boost_level||k==K_Gate)continue;else if(k==K_Treble||k==K_Mid||k==K_Bass||k==K_Tone)q=2;else if(k==K_Master||k==K_Presence||k==K_Resonance||k==K_Deep||k==K_Depth_punch||k==K_Cut||k==K_Bias||k==K_Sag)q=3;else if(k>=K_80_Hz&&k<K_80_Hz+5)q=4;g[q].push_back(pKnob+k);}
  if(iv(pMix))g[5]={pMud,pRoom};g[6]={pIn,pOut};
  auto row=[&](std::initializer_list<int>l,float y){int c=0,m=0;for(int q:l)if(!g[q].empty()){c+=int(g[q].size());m++;}const float kw=std::min(78.f,(950-(m-1)*26.f)/std::max(c,1));float x=85;for(int q:l){if(g[q].empty())continue;const float w=kw*g[q].size();txt(x+w/2,y+8,14,T[q],leg,ALIGN_CENTER|ALIGN_MIDDLE);strokeColor(Color(255,255,255,0.5f));strokeWidth(1);L({x,y+18,x+w,y+18});for(size_t i=0;i<g[q].size();i++)if(q==4)slider(x+kw*(i+.5f),y+26,g[q][i],kw);else knob(x+kw*(i+.5f),y+50,g[q][i],23,kw);x+=w+26;}};
  row({1,2,3},270);row({4,5,6},385);}
 void slider(float x,float y,int i,float w){const float t=v[i]/10,h=50;beginPath();roundedRect(x-2.5f,y,5,h,2.5f);fillColor(Color(8,2,3));fill();whole(iCap,x-21,y+h*(1-t)-15,42,30);std::string n=KNOB[i-pKnob];n=n.substr(0,n.find(' '))+(n.find("kHz")!=std::string::npos?"k":"");B_();txt(x,y+h+13,14,n.c_str(),wh,ALIGN_CENTER|ALIGN_MIDDLE);N_();char s_[16];std::snprintf(s_,16,"%.1f",v[i]);txt(x,y+h+27,13,s_,leg,ALIGN_CENTER|ALIGN_MIDDLE);hit(x-w/2,y-8,w,h+42,[]{},i);}
 // the signal path, left to right
 static constexpr float CY=656;
 void chain(){Build b;b.v=v;b.resolve();struct E{int t,i;float w;};std::vector<E>e;e.push_back({0,0,.72f});const int np=iv(pPos);bool toned=false;for(int j=0;j<b.na;j++){const int i=b.act[j];if(j&&i==b.at){e.push_back({3,0,.72f});toned=true;}if(j)e.push_back({1,i,.68f});e.push_back({2,i,1});}(void)np;if(!toned)e.push_back({3,0,.72f});e.push_back({4,0,1.15f});e.push_back({5,0,.72f});
  float sum=0;for(auto&q:e)sum+=q.w;const float u_=std::min(118.f,1088/sum);float x=16;const float y=CY;const float tx=y+80;
  for(auto&q:e){const float w=q.w*u_,cx=x+w/2,z=std::min(1.f,w/(q.w*92));strokeColor(ink);strokeWidth(2);
   if(q.t==0){const int k=iv(pBoost);if(k){L({x,y,cx-18,y});beginPath();moveTo(cx-18,y-22);lineTo(cx-18,y+22);lineTo(cx+17,y);closePath();stroke();L({cx+17,y,x+w,y});L({cx-23,y,cx-23,y-36,cx+23,y-36,cx+23,y});rect_(cx-7,y-43,14,14,paper);L({cx-5,y-42,cx+4,y-36,cx-5,y-30,cx-5,y-42});L({cx+5,y-42,cx+5,y-30});}else L({x,y,x+w,y});
    float r=label(cx,tx,w,BOOSTP[k].n,ink);txt(cx,r,13,iv(pGate)?"pedal, gated":"pedal",mut,ALIGN_CENTER|ALIGN_MIDDLE,w);hit(x,CY-70,w,230,[=]{std::vector<Item>m;for(int j=0;j<NB_;j++)m.push_back({BOOSTP[j].n,BOOSTP[j].d,j,false});show("Pedal in front","For tight metal, use the overdrive with Drive low and Level high.",m,k,[=](int j){stomp(j);},[=](float*q,int j){q[pBoost]=float(j);const auto a=mem(j);if(j)for(int z=0;z<3;z++)q[pKnob+K_Boost_drive+z]=a[z];});});}
   if(q.t==1){const int k=iv(pNet+q.i-1);const NetP&N=NETP[k];bool c=false,pt=false,r_=false;for(int j=0;j<N.c;j++){c|=N.e[j].t==0;pt|=N.e[j].t==5;r_|=N.e[j].t==1||N.e[j].t==2;}const float a=cx-w*.2f,d=cx+w*.22f;if(c){L({x,y,a-3,y});L({a-3,y-10,a-3,y+10});L({a+3,y-10,a+3,y+10});L({a+3,y,x+w,y});}else L({x,y,x+w,y});if(pt||r_){L({d,y,d,y+5});zig(d,y+5,24);gnd(d,y+32);L({d,y+29,d,y+32});if(pt)arrow(d+6,y+17,d+17);}
    float r=label(cx,tx,w,N.n,ink);txt(cx,r,13,"coupling",mut,ALIGN_CENTER|ALIGN_MIDDLE,w);const int i=q.i;hit(x,CY-70,w,230,[=]{std::vector<Item>m;for(int j=0;j<NN_;j++)m.push_back({NETP[j].n,NETP[j].d,j,false});std::string t="Coupling into V"+std::to_string(i+1);show(t.c_str(),"A small series capacitor removes bass before it distorts, which is what makes high gain tight. A divider sets how hard the next valve is hit.",m,k,[=](int j){set(pNet+i-1,j);},[=](float*q,int j){q[pNet+i-1]=float(j);});});}
   if(q.t==2){const int i=q.i;const TubeP&t=TUBEP[iv(pTube+i)-1];const float r=24*std::max(.8f,z),c=x+w*.44f;L({x,y,c-r,y});beginPath();circle(c,y-3,r);stroke();for(int j=0;j<4;j++)L({c-r*.66f+j*r*.36f,y,c-r*.5f+j*r*.36f,y});L({c-10,y-16,c+10,y-16});L({c,y-16,c,y-36});zig(c,y-59,23);L({c,y-59,c,y-62});L({c,y-34,x+w,y-34,x+w,y});beginPath();moveTo(c-9,y+17);quadTo(c-9,y+11,c,y+11);quadTo(c+9,y+11,c+9,y+17);stroke();L({c,y+11,c,y+26});zig(c,y+26,22);gnd(c,y+49);
    txt(c+9,y-48,12,val(t.rp).c_str(),ink);txt(c+9,y+37,12,val(t.rk).c_str(),ink);txt(std::max(x,c-r-15),y-22,12,("V"+std::to_string(i+1)).c_str(),ink);float yy=label(cx,tx,w,t.n,ink);const int st=t.type,ty=iv(pVal+i)?iv(pVal+i)-1:st;txt(cx,yy,14,TRIP[ty].n,ty==st?mut:red,ALIGN_CENTER|ALIGN_MIDDLE);strokeColor(ln);strokeWidth(1.5f);L({cx-17,yy+9,cx+17,yy+9});
    hit(x,CY-70,w,yy-9-(CY-70),[=]{pickTube(i);});hit(x,yy-9,w,26,[=]{pickType(i);});}
   if(q.t==3){const int k=iv(pStack);if(STACKP[k].kind){const float a=cx-7,d=cx+20;L({x,y,a-13,y,a-13,y-52,a,y-52,a,y-46});zig(a,y-46,22);L({a,y-24,a,y+12});zig(a,y+12,22);L({a,y+34,a,y+42});gnd(a,y+42);arrow(a+6,y-35,d);L({d,y-35,d,y,x+w,y});arrow(a+6,y+23,a+16);L({a+16,y+23,a+16,y+38,a,y+38});}else L({x,y,x+w,y});
    float r=label(cx,tx,w,STACKP[k].n,ink);txt(cx,r,13,"tone",mut,ALIGN_CENTER|ALIGN_MIDDLE,w);hit(x,CY-70,w,230,[=]{std::vector<Item>m;for(int j=0;j<NS_;j++)m.push_back({STACKP[j].n,STACKP[j].d,j,false});show("Tone stack","Slope and capacitor values decide how deep the scoop is and how much signal is lost.",m,k,[=](int j){set(pStack,j);},[](float*q,int j){q[pStack]=float(j);});});}
   if(q.t==4){const int k=iv(pPower),st=POWP[k].v,ty=iv(pPV)?iv(pPV)-1:st;if(k){const float a=x+w*.12f,c=a+24,l=c+34;L({x,y,a,y});for(int g=-1;g<2;g+=2){const float yy=y+g*30;beginPath();circle(c,yy,15);stroke();L({a,y,a,yy,c-9,yy});L({c-7,yy+g*6,c+7,yy+g*6});L({c-6,yy,c+7,yy});L({c,yy+g*6,c,y+g*52,l,y+g*52,l,y+g*39});}
     beginPath();moveTo(l,y-39);for(int j=0;j<6;j++)arcTo_(l,y-39+13*j,13,1);stroke();L({l+12,y-34,l+12,y+34});L({l+16,y-34,l+16,y+34});const float m=l+27;beginPath();moveTo(m,y-19.5f);for(int j=0;j<3;j++)arcTo_(m,y-19.5f+13*j,13,-1);stroke();L({m,y-19.5f,m+6,y-19.5f,m+6,y,x+w,y});L({m,y+19.5f,m,y+28});gnd(m,y+28);}else L({x,y,x+w,y});
    float yy=label(cx,tx,w,POWP[k].n,ink);if(k){txt(cx,yy,14,PENP[ty].n,ty==st?mut:red,ALIGN_CENTER|ALIGN_MIDDLE);strokeColor(ln);strokeWidth(1.5f);L({cx-17,yy+9,cx+17,yy+9});}hit(x,CY-70,w,yy-9-(CY-70),[=]{std::vector<Item>m;for(int j=0;j<NP_;j++)m.push_back({POWP[j].n,POWP[j].d,j,false});show("Power amp","It decides feel: how early it compresses, how firm the lows stay, and what Presence and Resonance do.",m,k,[=](int j){set(pPower,j);if(iv(pPV))set(pPV,0);},[](float*q,int j){q[pPower]=float(j);q[pPV]=0;});});
    if(k)hit(x,yy-9,w,26,[=]{pickOut();});}
   if(q.t==5){const int k=iv(pCab);if(k){L({x,y,cx-15,y});beginPath();rect(cx-15,y-15,11,30);stroke();L({cx-4,y-15,cx+17,y-35,cx+17,y+35,cx-4,y+15});}else{L({x,y,x+w-8,y});L({x+w-14,y-5,x+w-8,y,x+w-14,y+5});}
    const std::string cn=k==5&&!cab.empty()?cab:CABP[k].n;float r=label(cx,tx,w,cn,ink);txt(cx,r,13,"cab",mut,ALIGN_CENTER|ALIGN_MIDDLE,w);
    hit(x,CY-70,w,230,[=]{pickCab();});}
   x+=w;}}
 void arcTo_(float x,float y,float d,int side){const float k=d*.62f*side;bezierTo(x+k,y,x+k,y+d,x,y+d);}
 void range(int i,float&a,float&b,float&d){a=0;b=10;d=5;if(i==pIn){a=-24;b=24;d=0;}if(i==pOut){a=-60;b=12;d=-12;}if(i==pRoom)d=3;if(i==pMud)d=1.5f;if(i==pKnob+K_Gate)d=2.5f;}
 void knob(float x,float y,int i,float r,float w){float a,b,d;range(i,a,b,d);const float t=(v[i]-a)/(b-a);strokeColor(wh);strokeWidth(1.3f);lineCap(BUTT);for(int q=0;q<11;q++){const float g=(-140+28*q-90)*float(M_PI)/180,e=q%5?3.f:6.f;L({x+std::cos(g)*(r+4),y+std::sin(g)*(r+4),x+std::cos(g)*(r+4+e),y+std::sin(g)*(r+4+e)});}
  spr(x,y,r,t);lineCap(ROUND);
  char s_[40];std::string nm=i==pIn?"Input":i==pOut?"Output":i==pMud?"Mud cut":i==pRoom?"Room":KNOB[i-pKnob];if(nm.rfind("Boost ",0)==0){nm=nm.substr(6);nm[0]=char(std::toupper(nm[0]));}B_();txt(x,y+r+15,14,nm.c_str(),wh,ALIGN_CENTER|ALIGN_MIDDLE,w-1);N_();std::snprintf(s_,40,(i==pIn||i==pOut)?"%.1f dB":"%.1f",v[i]);txt(x,y+r+30,13,s_,leg,ALIGN_CENTER|ALIGN_MIDDLE);hit(x-w/2,y-r-8,w,2*r+46,[]{},i);}
 void drawMenu(){hits.clear();hit(-3000,-3000,9000,9000,[this]{shut();});rect_(0,48,WW,HH-48,paper);B_();txt(24,76,22,mt.c_str(),ink);N_();link(1056,76,"Close",0,[this]{shut();});txt(24,102,14,why.c_str(),mut,ALIGN_LEFT|ALIGN_MIDDLE,1060);
  static const char*const C[]={"Gain","Lows","Mids","Bite","Punch"};static const float F[]={24,8,8,8,6};const auto now=dm.find(-1);const bool all=dm.size()>=menu.size();txt(24,132,13,all?"Change in dB against what is fitted now, on a palm-muted riff. Click a column to sort.":"Measuring every option...",mut);for(int c=0;c<5;c++)link(640+c*94.f,132,C[c],so==c,[=]{so=so==c?-1:c;scroll=0;repaint();});strokeColor(ink);strokeWidth(2);L({24,152,1096,152});
  std::vector<int>o(menu.size());for(size_t i=0;i<o.size();i++)o[i]=int(i);if(so>=0)std::stable_sort(o.begin(),o.end(),[&](int a,int b){auto x=dm.find(menu[a].id),y=dm.find(menu[b].id);return(x==dm.end()?-1e9f:x->second[so])>(y==dm.end()?-1e9f:y->second[so]);});
  const int vis=15;const float rh=42;scroll=std::max(0,std::min(scroll,int(menu.size())-vis));for(int r=0;r<vis&&r+scroll<int(o.size());r++){const Item&m=menu[o[r+scroll]];const float y=154+r*rh;const bool on=m.id==cur;if(on)rect_(24,y+1,1072,rh-2,Color(255,255,255,0.07f));B_();txt(32,y+13,16,m.a.c_str(),on?red:ink,ALIGN_LEFT|ALIGN_MIDDLE,590);N_();txt(32,y+30,13,m.b.c_str(),mut,ALIGN_LEFT|ALIGN_MIDDLE,590);
   const auto d=dm.find(m.id);if(now!=dm.end()&&d!=dm.end())for(int c=0;c<5;c++){const float q=d->second[c]-now->second[c],x=640+c*94.f;const bool z=std::fabs(q)<.25f;char b[16];std::snprintf(b,16,z?"same":"%+.1f",q);txt(x,y+13,14,b,z?mut:ink);rect_(x+36,y+23,1,8,ln);if(!z){const float w=std::min(36.f,std::fabs(q)/F[c]*36);rect_(q<0?x+36-w:x+36,y+24,w,6,ink);}}
   strokeColor(Color(255,255,255,0.13f));strokeWidth(1);L({24,y+rh-.5f,1096,y+rh-.5f});const int id=m.id;hit(24,y,1072,rh,[this,id]{auto f=mf;shut();f(id);repaint();});}
  if(int(menu.size())>vis){const float h=vis*rh;rect_(1104,154,4,h,ln);rect_(1104,154+h*scroll/menu.size(),4,h*vis/menu.size(),ink);}}
 void shut(){open=false;meter.halt();repaint();}
 bool onMouse(const MouseEvent&e)override{if(e.button!=1)return false;if(!e.press){if(drag>=0){editParameter(drag,false);drag=-1;}return false;}float x=(e.pos.getX()-ox)/s,y=(e.pos.getY()-oy)/s;for(int i=int(hits.size())-1;i>=0;i--){auto&h=hits[i];if(x>=h.x&&x<h.x+h.w&&y>=h.y&&y<h.y+h.h){if(h.knob>=0){float a,b,d;range(h.knob,a,b,d);if(lastK==h.knob&&e.time-lastT<350){set(h.knob,d);lastK=-1;return true;}lastK=h.knob;lastT=e.time;drag=h.knob;dy=e.pos.getY();dv=v[drag];editParameter(drag,true);}else{auto f=h.f;f();}return true;}}return false;}
 bool onMotion(const MotionEvent&e)override{if(drag<0)return false;float a,b,d;range(drag,a,b,d);double k=(e.mod&kModifierShift)?900:180;dv+=(dy-e.pos.getY())/s/(drag>=pKnob+K_80_Hz&&drag<pKnob+K_80_Hz+5&&k<900?48.:k)*(b-a);dy=e.pos.getY();float x=float(std::max<double>(a,std::min<double>(b,dv)));v[drag]=x;setParameterValue(drag,x);repaint();return true;}
 bool onScroll(const ScrollEvent&e)override{if(open){scroll-=e.delta.getY()>0?1:-1;repaint();return true;}float x=(e.pos.getX()-ox)/s,y=(e.pos.getY()-oy)/s;for(auto&h:hits)if(h.knob>=0&&x>=h.x&&x<h.x+h.w&&y>=h.y&&y<h.y+h.h){float a,b,d;range(h.knob,a,b,d);set(h.knob,std::max(a,std::min(b,v[h.knob]+(e.delta.getY()>0?1:-1)*(b-a)/100)));return true;}return false;}
 DISTRHO_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(CinderUI)
};
UI*createUI(){return new CinderUI();}
END_NAMESPACE_DISTRHO
