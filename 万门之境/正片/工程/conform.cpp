// Final DI: splice trim, spectral spill, a wet pitch, localized contrast around the threshold.
// Reads 432 unchanged RGB24 frames at 1280x630 and writes 432 at the same frame rate.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>
#include <cstdint>
using namespace std;
constexpr int W=1280,H=630,N=W*H;
unsigned char src[3*N];
float y[N],low[N],wide[N],warm[N],spill[N],choke[N],temp[N];
float sat(float x){return max(0.f,min(1.f,x));}
float sm(float x){x=sat(x);return x*x*(3.f-2.f*x);}
float sq(float x){return x*x;}
float roll(float a,float b,float x){return sm((x-a)/(b-a));}
void blur(float* p,int rad,int n){
 for(int t=0;t<n;t++){
  for(int j=0;j<H;j++){
   float sum=0;int start=W*j;
   for(int i=-rad;i<W;i++){
    if(i+rad<W)sum+=p[start+i+rad];
    if(i>rad)sum-=p[start+i-rad-1];
    if(i>=0)temp[start+i]=sum/(min(i+rad,W-1)-max(i-rad,0)+1);
   }
  }
  for(int i=0;i<W;i++){
   float sum=0;
   for(int j=-rad;j<H;j++){
    if(j+rad<H)sum+=temp[W*(j+rad)+i];
    if(j>rad)sum-=temp[W*(j-rad-1)+i];
    if(j>=0)p[W*j+i]=sum/(min(j+rad,H-1)-max(j-rad,0)+1);
   }
  }
 }
}
int main(){
 for(int f=1;f<=432;f++){
  if(fread(src,1,3*N,stdin)!=3*N)return 9;
  if(f<121){fwrite(src,1,3*N,stdout);continue;}
  float splice=1-sm((f-122.f)/34), field=roll(124,150,f)*(1-roll(178,207,f));
  float door=roll(204,224,f)*(1-roll(297,332,f)),far=roll(237,270,f)*(1-.663f*roll(340,410,f));
  float gate=roll(328,381,f);
  for(int k=0;k<N;k++){
   float r=src[3*k],g=src[3*k+1],b=src[3*k+2];
   float L=.2126f*r+.7152f*g+.0722f*b;
   y[k]=low[k]=wide[k]=L;
   float a=sat((r-b-7)/44.f)*sat((r-44)/60.f)*sat((g-22)/31.f);
   warm[k]=spill[k]=choke[k]=a;
  }
  blur(low,2,1);blur(wide,17,2);blur(spill,17,3);blur(choke,4,2);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   int n=j*W+i;
   float L=y[n],fine=L-low[n],local=L-wide[n];
   float puddle=field*roll(559,612,j)*sat((src[3*n+1]-src[3*n]+8)/31.f);
   float shaft=expf(-sq((i-639)/142.f)-sq((j-387)/114.f))*gate;
   float bank=expf(-sq((i-638)/212.f)-sq((j-230)/84.f))*gate;
   float top=1-roll(445,518,j);
   float cores=top*far*sat(warm[n]*1.22f)*sat(1-spill[n]*2.47f);
   float gleam=top*(.42f*far+.58f*door)*(sat(spill[n]*3.56f)*.71f+sat(choke[n]*1.36f)*.47f);
   float echo=(.395f*cores+.63f*gleam)*(1+.43f*sat(fine/14.f));
   float ray=(5.6f+7.16f*sat(local/32))*shaft*sat((L-22)/80.f);
   float base=roll(121,139,f);
   float detail=base*(.058f*fine+.043f*local)*sat((L-6)/22.f);
   detail+=shaft*(.114f*fine+.152f*local)+.127f*fine*puddle;
   for(int q=0;q<3;q++){
    float v=src[3*n+q];
    float join=q==0?1.934f:q==1?1.637f:1.951f;
    v-=splice*join*sat((246-v)/90.f);
    v+=detail+(q==0?26.52f:q==1?13.67f:3.8f)*echo*sat((248-v)/110.f);
    v+=(q==0?1.f:q==1?.91f:.748f)*ray*sat((235-v)/66.f);
    v+=(q==0?4.59f:q==1?8.61f:9.07f)*puddle*sat((L-12)/41);
    v+=bank*(q==0?2.32f:q==1?5.63f:8.73f)*sat((L-14)/19.f);
    v+=base*(q==0?.807f:q==1?1.16f:1.25f)*sat((47-L)/28.f);
    src[3*n+q]=(unsigned char)min(255.f,max(0.f,v+.5f));
   }
  }
  fwrite(src,1,3*N,stdout);
 }
}
