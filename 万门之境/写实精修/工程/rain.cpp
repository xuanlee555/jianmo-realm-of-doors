// Camera-matched weather pass. Pipe RGB24 from lossless frames via FFmpeg.
// A finite world-space volume, plus denser runoff near the first door.
#include <algorithm>
#include <array>
#include <random>
#include <cstdio>
#include <cmath>
#include <fstream>
#include <vector>
using namespace std;
constexpr int W=1280,H=630,N=W*H;
struct V{float x,y,z;
 V operator+(V p)const{return{x+p.x,y+p.y,z+p.z};}
 V operator-(V p)const{return{x-p.x,y-p.y,z-p.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 float dot(V p)const{return x*p.x+y*p.y+z*p.z;}
};
float sat(float t){return min(1.f,max(0.f,t));}
float sq(float a){return a*a;}
float wrap(float x,float size){return x-floorf(x/size)*size;}
struct Cam{int frame;float mm,focus,stop,bolt;V p,center,n;float m[16];
 V project(V q)const{
 V a={q.x*m[0]+q.y*m[1]+q.z*m[2]+m[3],q.x*m[4]+q.y*m[5]+q.z*m[6]+m[7],-q.x*m[8]-q.y*m[9]-q.z*m[10]-m[11]};
 float f=mm*W/36.f/a.z;
 return{W*.5f+a.x*f,H*.5f-a.y*f,a.z};}
 bool occluded(V q)const{
  float A=(p-center).dot(n)-.088,B=(q-center).dot(n)-.088;
  if(B>=0)return false;
  V delta=(p+(q-p)*(A/(A-B)))-center;
  return abs(delta.z)<1.298 && abs(delta.x)<.606;
 }
};
struct Drop{float x,y,z,v,wind,depth,seed,diam,alpha;};
vector<Drop> drops;
unsigned char rgb[N*3];float opacity[N],halo[N];
float nearZ[N],edgeCloud[N];
struct Quad{V v[4];};
void tri(V a,V b,V c){
 float den=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y);
 if(fabs(den)<.1f)return;
 int xl=max(0,int(floor(min(min(a.x,b.x),c.x))));int xr=min(W-1,int(ceil(max(max(a.x,b.x),c.x))));
 int yl=max(0,int(floor(min(min(a.y,b.y),c.y))));int yr=min(H-1,int(ceil(max(max(a.y,b.y),c.y))));
 for(int j=yl;j<=yr;j++)for(int i=xl;i<=xr;i++){
  float x=i+.5f,y=j+.5f;
  float p=((b.y-c.y)*(x-c.x)+(c.x-b.x)*(y-c.y))/den;
  float q=((c.y-a.y)*(x-c.x)+(a.x-c.x)*(y-c.y))/den;
  float r=1-p-q;if(p<0||q<0||r<0)continue;
  nearZ[j*W+i]=max(nearZ[j*W+i],p*a.z+q*b.z+r*c.z);
 }
}
void line(float x,float y,float dx,float dy,float w,float lum,float iz){
 if(dy<1)return;
 float slope=dx/dy,ww=w*sqrtf(1+slope*slope);
 int y0=max(0,int(y)),y1=min(int(y+dy+1),H);
 for(int j=y0;j<y1;++j){
  float t=sat((j+.5f-y)/dy);float u=x+dx*t;
  float a=lum*(.11f+.89f*sat(min(t,1-t)*5.8f))*(.78f+.32f*t);
  int lo=max(0,int(u-ww-1)),hi=min(W,int(u+ww+2));
  for(int i=lo;i<hi;i++){
   float val=sat(1-sq((i+.5f-u)/ww));
   float ratio=nearZ[j*W+i]/iz;
   if(ratio<1.005f)opacity[j*W+i]+=a*val*val*sat((1.005f-ratio)*36);
  }
 }
}
void mist(){
 // smooth highlights into an optical halo through the rain
 for(int k=0;k<N;k++)halo[k]=sat(((int)rgb[3*k+1]-130)/113.f);
 vector<float> blur(N);
 for(int pass=0;pass<3;pass++){
  int r=13+pass;
  for(int j=0;j<H;++j){
   float v=0;
   for(int i=-r;i<W;i++){
    if(i+r<W)v+=halo[j*W+i+r];
    if(i-r-1>=0)v-=halo[j*W+i-r-1];
    if(i>=0)blur[j*W+i]=v/(r*2+1);
   }
  }
  for(int i=0;i<W;++i){
   float v=0;
   for(int j=-r;j<H;j++){
    if(j+r<H)v+=blur[(j+r)*W+i];
    if(j-r-1>=0)v-=blur[(j-r-1)*W+i];
    if(j>=0)halo[j*W+i]=v/(r*2+1);
   }
  }
 }
}
int main(int argc,char**argv){
 ifstream in(argv[1]);int selected=argc>2?atoi(argv[2]):0;
 vector<Cam> cam;Cam t;
 while(in>>t.frame>>t.mm>>t.focus>>t.stop>>t.bolt>>t.p.x>>t.p.y>>t.p.z>>t.center.x>>t.center.y>>t.center.z>>t.n.x>>t.n.y>>t.n.z){
  for(float&v:t.m)in>>v;cam.push_back(t);
 }
 if(cam.size()!=120)return 1;
 ifstream hull("工程/门面遮挡.bin",ios::binary);
 int count,nf;hull.read((char*)&count,4);hull.read((char*)&nf,4);
 if(!hull||count!=1393||nf!=120)return 37;
 vector<Quad> polys(count);
 mt19937 gen(688);
 auto rnd=[&](){return (float)gen()/gen.max();};
 for(int n=0;n<1070000;n++)drops.push_back({rnd(),rnd(),rnd(),5.9f+3.45f*rnd(),rnd(),rnd(),rnd(),.0006f+.00135f*rnd(),rnd()});
 for(int k=0;k<120;k++){
  if(selected && k+1!=selected)continue;
  Cam c=cam[k],prev=cam[max(0,k-1)];
  if(fread(rgb,1,3*N,stdin)!=3*N)return 2;
  fill(nearZ,nearZ+N,0.f);
  hull.seekg(8+k*count*sizeof(Quad));hull.read((char*)polys.data(),count*sizeof(Quad));
  if(!hull)return 38;
  for(auto&q:polys){
   tri(q.v[0],q.v[1],q.v[2]);tri(q.v[0],q.v[2],q.v[3]);
  }
  fill(opacity,opacity+N,0.f);mist();
  V flash=c.project({14,389,102});
  V lamp=c.project({-37.49f,48.5f,9.17f});
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   int pixel=j*W+i;
   edgeCloud[pixel]=expf(-sq((i-flash.x)/223)-sq((j-flash.y)/311));
  }
  float f=k/24.f;float gust=1.73f+.46f*sin(f*2.3f)+1.55f*expf(-sq((f-3.74)/.61));
  float amount=.74f+.31f*sat((f-.2f)*.39f)+.37f*expf(-sq((f-3.85)/.65f));
  float focal=c.mm*W/36.f;
  for(int n=0;n<(int)drops.size();n++){
   Drop d=drops[n];bool spray=n>=1050000;
   float speed=d.v*(spray?.657f:1.f);
   float vx=(d.wind*.65f+.59f)*gust,vy=(d.depth-.61f)*1.63f;
   float dx=(d.wind*.65f+.59f)*(1.73f*f-.20f*cosf(f*2.3f)+1.55f*.54f*erff((f-3.74f)/.61f));
   V pos={wrap(32*d.x+dx,32)-16,wrap(d.y*21+f*vy,21)-1,wrap(d.z*21-f*speed,21)};
   if(spray)pos={wrap(3*d.x+dx,3)-6.55f,wrap(1.5f*d.y+f*vy,1.5f)+5.75f,wrap(d.z*2.9f-f*speed,2.9f)+3.76f};
   if(pos.y<c.p.y-.15f||pos.z<c.p.z-2||pos.z>c.p.z+pos.y-c.p.y+5)continue;
   V p=c.project(pos);float z=p.z;
   float th=spray?.62f:3.42f/(.63f+z*z);
   if(z<.16f||d.seed>th||z>18||p.x<-140||p.x>W+80||p.y<0||p.y>H+680)continue;
   if(c.occluded(pos))continue;
   V v={vx,vy,-speed};
   V before=pos-v*(1.f/24);
   V tail=prev.project(before);
   float shutter=.269f+.051f*d.alpha;
   float sx=(p.x-tail.x)*shutter,sy=(p.y-tail.y)*shutter;
   if(sy<.92||sy>1200)continue;
   float r=focal*d.diam/z;
   float circle=abs((1.f/z-1.f/c.focus)*focal*.001f*c.mm/c.stop);
   float width=sqrtf(1.15f+r*r*.468f+circle*circle*.168f);
   float energy=(6.2f+22*d.alpha*d.alpha+31*powf(d.alpha,12.f))*(.79f+.45f*sat(r));
   float falloff=sat((19-z)*.113f)*sat((th-d.seed)/(.24f*th))*sat((z-.16f)*3.12f);
   if(spray)falloff*=.82f*sat((1.56f-z)*1.5f);
   int m=min(max((int)p.y,0),H-1)*W+min(max((int)p.x,0),W-1);
   float backlit=1.75f*expf(-sq((p.x-lamp.x)/171)-sq((p.y-lamp.y)/114));
   float glints=.5f+1.2f*sat(halo[m]*7.f);
   float layer=1.28f+(.23f+.78f*edgeCloud[m])*c.bolt+backlit+.18f*glints;
   float shine=layer*(1.12f-.30f*sat(z/17.f))*(.98f+.2f*sinf(pos.y*3.7f+pos.z)-.107f*cosf(pos.x*1.29f+pos.z*2));
   if(z<1.38f)width*=1.13f;
   float value=energy*amount*falloff*shine/(.64f+.331f*width);
   if(value>.39f)line(p.x-sx,p.y-sy,sx,sy,width,value,1.f/z);
  }
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   int n=j*W+i;
   float vignette=1-.146f*sq(.54f*sq((i-641.f)/640)+.43f*sq((j-315.f)/315));
   float air=(1.36f+1.13f*amount+.5f*sinf(i*.012f+f+j*.006f))*(1+.65f*c.bolt);
   float trans=1-sat(nearZ[n]*5.1f);
   float storm=(.63f+1.8f*c.bolt)*edgeCloud[n]*trans;
   float frontGlow=expf(-sq((i-lamp.x)/76)-sq((j-lamp.y)/59));
   float gl=min(135.f,opacity[n]+halo[n]*(33.f-12*c.bolt)+air*.64f+storm*4.f+6.3f*frontGlow*trans);
   
   for(int q=0;q<3;q++){
    float v=rgb[3*n+q];v+=2.1f*sat(1-v/104.f);
    v*=1.f-.12f*c.bolt*(1.f-edgeCloud[n]);
    float lum=q==0?.666f:q==1?.847f:1.f;
    v=(v+gl*lum*(1-v/268.f))*vignette;
    rgb[3*n+q]=min(255.f,max(v+.5f,0.f));
   }
  }
  fwrite(rgb,1,3*N,stdout);
 }
}

