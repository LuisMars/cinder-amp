#include "Engine.hpp"
#include "Build.hpp"
#include <cstdio>
#include <vector>
#include <fstream>
#include <sstream>
int main(int a,char**b){std::ifstream f(b[1]);std::string l;int n=0,bad=0;while(std::getline(f,l)){std::stringstream s(l);std::vector<float>v(pCount);for(auto&x:v)s>>x;std::string bar;s>>bar;std::vector<double>w;double d;while(s>>d)w.push_back(d);
 double c[1200];Build B;B.make(v.data(),c,4);bool ok=B.n==(int)w.size();double worst=0;for(int i=0;ok&&i<B.n;i++){double e=std::fabs(c[i]-w[i])/(std::fabs(w[i])+1e-15);if(w[i]==0)e=std::fabs(c[i])>1e-15;if(e>1e-5&&n<4)printf("  l%d i%d got %g want %g\n",n,i,c[i],w[i]);if(e>worst)worst=e;}if(!ok||worst>1e-5){if(bad++<4)printf("line %d size %d/%zu worst %g\n",n,B.n,w.size(),worst);}n++;}
 printf("compared %d builds, %d differ\n",n,bad);return bad;}
