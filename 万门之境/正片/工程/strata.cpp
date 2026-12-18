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
// The world past the aperture, calibrated for a 840-metre square at y=1550.
int main(int argc,char**argv){
 int w=atoi(argv[1]),h=w;
 for(unsigned i=0;i<128*128*128;i++)tab[i]=float(hash3(i+36214))/2147483648.f-1;
 vector<unsigned char> pixels(w*h*6);atomic<int> task(0);
 auto work=[&](){
 while(true){int j=task++;if(j>=h)break;
 for(int i=0;i<w;i++){
  float u=(float(i)/w-.5f)*2.f,v=(.5f-float(j)/h)*2.f;
  float z=v+.0615; // geometric horizon displaced under the gate
  float n=field(u*2.33f,z*6.75f,19.f,7);
  float lower=field(u*3.96f+2.2,z*16.34f-.5,7.1,7);
  float fine=field(17.7*u+n,64*z-lower*.6,6.1,7);
  float ray=atan2f(u,z+.014);
  float scatter=.76f+.31f*field(ray*17,ray*4,9,5);
  float base=.21f+.40f*exp(-sq(z/.281)-sq(u/.29));
  float cold=base*(.81f+.64f*lower+.30f*fine+.20f*n);
  float horizon=.95f*exp(-sq(z/.04)-sq(u/.31));
  float hole=exp(-sq(u/.119)-sq((v-.009)/.189))*scatter;
  float veil=.68+.15*field(8*u,48*z,19,6);
  // serrated ridges nearly dissolve through the upper mist
  for(int k=0;k<5;k++){
   float ridge=field(10*u,41.2f*k+37,15,6)*.079-.061-k*.026+abs(u)*.24;
   if(z<ridge && z>-.28){
    float at=.72*exp(-sq((z-ridge)/.075));
    cold*=1-at*(.24f+k*.097f);horizon*=.38;hole*=.61;
   }
  }
  float peak=.78*exp(-sq(u/.036)-sq(v/.144))*veil;
  float colors[]={.281f*cold+.524f*hole+.77f*horizon+peak,.765f*cold+.557f*hole+.566f*horizon+peak*.62f,1.056f*cold+.543f*hole+.331f*horizon+.36f*peak};
  for(int k=0;k<3;k++){
   float c=max(.005f,colors[k])*.477f;int q=sat(srgb(c))*65535;
   int p=(j*w+i)*6+k*2;pixels[p]=q>>8;pixels[p+1]=q&255;
  }
 }}};
 vector<thread> group;for(int k=0;k<3;k++)group.emplace_back(work);for(auto&t:group)t.join();
 printf("P6\n%d %d\n65535\n",w,h);fwrite(pixels.data(),1,pixels.size(),stdout);
}
