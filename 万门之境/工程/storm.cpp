// Locally authored storm ceiling. Ray-integrates an eroded stratocumulus layer in world space.
// Output a 16-bit RGB PPM, linear coverage encoded as sRGB. Compile with clang++ -std=c++17 -O3.
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdint>
#include <cstdlib>
using namespace std;
float sat(float x){return max(0.f,min(1.f,x));}
float sq(float x){return x*x;}
float smooth(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
unsigned hash3(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
float tab[128*128*128];
float lerp(float a,float b,float t){return a+(b-a)*t;}
float noise(float x,float y,float z){
 int a=floorf(x),b=floorf(y),c=floorf(z);x-=a;y-=b;z-=c;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 int i=a&127,j=(a+1)&127,l=(b&127)*128,m=((b+1)&127)*128,k=(c&127)*16384,n=((c+1)&127)*16384;
 return lerp(lerp(lerp(tab[i+l+k],tab[j+l+k],x),lerp(tab[i+m+k],tab[j+m+k],x),y),lerp(lerp(tab[i+l+n],tab[j+l+n],x),lerp(tab[i+m+n],tab[j+m+n],x),y),z);
}
float field(float x,float y,float z,int oct){
 float r=0,q=.60;
 for(int i=0;i<oct;i++){
  r+=noise(x,y,z)*q;
  float a=x*.80+y*.60,b=y*.80-x*.60;x=a*2.041+26;y=(b*.96+z*.28)*2.041;z=(z*.96-b*.28)*2.041;q*=.63;
 }return r;
}
float density(float x,float y,float z,int oct=8){
 float g=smooth(6.f,18.f,y);x*=1.f-.37f*g;float h=z-.10*sin(y*2.3)+.14*noise(x*.61,y*.61,z);
 float broad=field(x*.91,y*.81,h*1.27,3);
 float p=x+.53*broad;float q=y+.54*noise(y*1.64,x*1.64,h*.9);float r=h+.28*noise(y*1.3,h*1.6,x*1.3);
 float f=field(p*2.3,q*2.3,r*2.7,oct);
 float d=.8*broad+.63*f+.142-abs(h-3.47)*.63;
 return sat(d*2.4);
}
float srgb(float l){return l<=.0031308?12.92*l:1.055*powf(l,1.f/2.4f)-.055;}
int main(int argc,char**argv){
 int w=atoi(argv[1]),h=w*3/5;
 for(unsigned i=0;i<128*128*128;i++)tab[i]=float(hash3(i+36214))/2147483648.f-1;
 vector<unsigned char> pixels(w*h*6);atomic<int> task(0);
 auto work=[&](){
 while(true){int j=task++;if(j>=h)break;
 for(int i=0;i<w;i++){
  float vx=(i+.5f-w*.5f)*1.92f/w,vy=1,vz=(h*.5f-j-.5f)*1.92f/w;
  float co=.93979342f,si=.341743f;float x=vx,y=co-vz*si,z=si+vz*co;
  float dn=1.f/sqrt(x*x+y*y+z*z);x*=dn;y*=dn;z*=dn;
  float source=exp(-sq((vx+.121)/.156)-sq((vz-.334)/.193))*.354
             +exp(-sq((vx-.006)/.147)-sq((vz+.164)/.090))*.37
             +exp(-sq((vx-.188)/.19)-sq((vz-.016)/.23))*.064
             +exp(-sq((vx+.035)/.335)-sq((vz+.045)/.3))*.142;
  float illum=source+.072f;
  float tr=1,cc=0;
  if(z>.019){
   float t0=1.73/z,te=min(4.96f/z,44.f);
   float jitter=float(hash3(i+j*w))/4294967296.f;
   float step=max(.021f,t0*.0065f);
   for(float t=t0+step*jitter;t<te;t+=step){
    float xx=t*x,yy=t*y,zz=t*z;
    float d=density(xx,yy,zz);
    d*=1-.737*expf(-sq((vx+.012)/.15)-sq((vz+.174)/.036));
    if(d<=0)continue;
    float coverage=1-expf(-step*5.75*d);
    float lx=-.20-x*.30,ly=.52,lz=.69;
    float light=density(xx+lx*.105,yy+ly*.105,zz+lz*.105,5)*.92+density(xx+lx*.28,yy+ly*.28,zz+lz*.28,4)*1.07+density(xx+lx*.57,yy+ly*.57,zz+lz*.57,3)*1.27;
    float dif=expf(-light*1.85);
    float li=.0115+.024*smooth(1.76,4.5,zz)+.66*dif+.060*(1-d)+.064*expf(-light*.67);
    cc+=tr*coverage*li;tr*=1-coverage;
    if(tr<.009)break;
   }
  }
  float l=illum*(cc+tr*.87)+.0022+.003*exp(-sq(vx/.51));
  l+=.057*expf(-sq((vx+.021)/.14)-sq((vz+.175)/.038));
  l=lerp(l,.021+.045*exp(-sq(vx/.21)),.34*smooth(.21,0,z));
  l*=.52+.48*smooth(-.09,.085,z);
  float viewfade=1-.62*smooth(.35f,.842f,abs(vx));
  float w1=1.f/(.42+z*.65);
  float fine=field(20*x*w1,20*y*w1,29*z*w1,6);
  float strata=field(7*x*w1,9*y*w1,23*z*w1,6);
  l*=viewfade*(.715f+.12f*sat(-vz*5.f))*(1+.304f*fine+.308f*strata);
  l=max(l,.00197f);
  float red=.235+l*.30,blue=1.87-l*1.32;
  float rim=.38*expf(-sq((z-.055)/.008)-sq((vx+.224)/.158))+.055*expf(-sq((z-.046)/.011)-sq((vx-.423)/.12));
  float a[]={red*l+rim,l*.91f+rim*.098f,blue*l+rim*.023f};
  for(int c=0;c<3;c++){int n=(j*w+i)*6+c*2;int b=sat(srgb(a[c]))*65535;pixels[n]=b>>8;pixels[n+1]=b&255;}
 }}};
 vector<thread> pool;for(int i=0;i<6;i++)pool.emplace_back(work);
 for(auto&t:pool)t.join();
 printf("P6\n%d %d\n65535\n",w,h);fwrite(pixels.data(),1,pixels.size(),stdout);
}
