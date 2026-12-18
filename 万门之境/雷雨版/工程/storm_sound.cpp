// Local stereo sound design. Custom noise bands, impacts and delay paths. 48k interleaved F32.
#include <cstdio>
#include <cmath>
#include <random>
#include <vector>
#include <algorithm>
using namespace std;
const int S=48000,N=8*S;
const double P=6.28318530718;
mt19937 rnd(1479);normal_distribution<double> normal(0.,1.);
double r(){return (double)rnd()/rnd.max();}
double white(){return normal(rnd);}
double sq(double x){return x*x;}
double sat(double x){return min(1.,max(0.,x));}
double sm(double x){x=sat(x);return x*x*(3-2*x);}
struct Band{
 double a,b,z1=0,z2=0,g;
 Band(double lo,double hi){a=1-exp(-P*hi/S);b=1-exp(-P*lo/S);g=1/sqrt(.5*(a-b)*(a-b)/(a+b));}
 double step(double v){z1+=(v-z1)*a;z2+=(v-z2)*b;return (z1-z2)*g;}
};
double sound[2][N];
void put(double t,double pan,double val){
 int i=t*S;if(i<0||i>=N-48)return;
 for(int c=0;c<2;c++){
  double p=(c?1:-1)*pan;sound[c][i+int(21*(1-p))]+=val*sqrt(1+p);
 }
}
void drop(double t,double pan,double gain,double base,double decay){
 double phi=0;
 for(int j=0;j<decay*4*S;j++){
  double d=(double)j/S;
  phi+=P*base*(1-.29*exp(-d/.0028))/S;
  double v=sin(phi)+.46*sin(1.78*phi)+.28*white();
  put(t+d,pan,gain*exp(-d/decay)*(v*sm(d/.0005)+white()*.37*exp(-d/.002)));
 }
}
void clank(double t,double amount,double pitch){
 Band hit(210,3500);
 for(int j=0;j<S*.71;j++){
  double d=(double)j/S;
  double v=.64*hit.step(white())*exp(-d/.0042);
  for(auto entry:vector<pair<double,double>>{{226,.047},{470,.05},{796,.091},{1303,.038},{1874,.108},{2859,.045},{4017,.02}}){
   auto [hz,dec]=entry;v+=sin(P*hz*d*pitch)*exp(-d/dec)*.32*pow(330/hz,.32);
  }
  put(t+d,-.26,v*amount*sm(d/.00063));
 }
}
void rumble(double t,double weight,double sustain,double pan,bool crack){
 Band lo(34,83),mid(79,196),high(190,590),snap(390,3700),deep(23,45);
 double x=0,y=0,m=0;
 for(int i=0;i<min((int)(5*S*sustain),(int)((8-t)*S));i++){
  double d=(double)i/S,z=d/sustain;
  double n=white();x+=.008*(lo.step(n)-x);y+=.049*(mid.step(n)-y);m+=.164*(high.step(n)-m);
  double body=(x*.9+.34*y+.11*m+.127*deep.step(n))*(.91+.17*sin(31*d)+.063*sin(59*d))*exp(-z);
  double impact=crack?(.21*snap.step(n)*exp(-d/.045)+.96*m*exp(-d/.082)+.54*sin(P*(54*d+.87*(1-exp(-d/.018))))*exp(-d/.197)):0;
  put(t+d,pan,(body*sm(d/(crack?.014:.137))+impact*sm(d/.0012))*weight);
 }
}
int main(){
 for(int c=0;c<2;c++){
  Band rain(790,6080),wind(130,760),smoke(56,277),mist(3610,10650),breeze(300,1000);
  double low=0;
  for(int j=0;j<N;j++){
   double t=(double)j/S;
   double gust=exp(-sq((t-2.86)/.69));double hush=1-.751*exp(-sq((t-3.755)/.239));
   double n=white(),f=.66+.18*sin(2.4*t+.3*c)+.18*sin(4.31*t+.68*c);
   low+=.043*(smoke.step(n)-low);
   sound[c][j]+=hush*((.65+.358*sm(t*.4))*(.024*rain.step(n)+.004*mist.step(n))*(.91+.135*f)+(.014+.031*gust)*wind.step(n)*(.69+.31*f)+low*(.043+.034*f+.036*gust)+.012*gust*breeze.step(white()));
  }
 }
 for(int j=0;j<3700;j++){
  double t=8*r(),gain=.0009+.017*pow(r(),7);gain*=1-.77*exp(-sq((t-3.755)/.234));
  drop(t,1.93*r()-.965,gain,545+r()*3170,.0025+.0075*r());
 }
 drop(.111,.23,.052,1872,.019);drop(.481,-.26,.061,1015,.016);drop(.531,.25,.026,2158,.018);drop(1.183,-.56,.052,2744,.016);
 clank(.641,.147,.834);clank(.706,.194,.983);clank(.997,.128,.722);clank(1.014,.073,.93);
 Band creak(425,1440);
 double phase=0;
 for(int i=0;i<S*2.48;i++){
  double t=double(i)/S;
  phase+=P*(139+14*sin(t*4)+2*sin(.74*t*38)+.83*white())/S;
  double w=exp(-sq((t-1.451)/.403))+.37*exp(-sq((t-.52)/.102));
  double v=(.02*creak.step(white())+.016*sin(phase*2)+.037*sin(phase)+.008*sin(3*phase))*(.61+.39*sin(27*t))+.023*sin(P*55*t);
  put(t,-.51,v*w);
 }
 rumble(.06,.116,1.37,.24,false);rumble(1.73,.133,1.67,-.19,false);rumble(2.513,.146,.54,.14,false);
 rumble(3.901,.132,.382,.23,false);rumble(3.958,.438,1.43,-.043,true);
 rumble(4.041,.228,.488,.58,true);rumble(4.183,.193,.537,-.719,true);
 rumble(4.227,.31,1.04,.099,false);rumble(4.37,.233,1.37,-.47,false);rumble(4.59,.237,.71,.511,false);
 rumble(5.36,.161,1.14,-.384,false);
 for(int c=0;c<2;c++){
  for(auto ab:vector<pair<double,double>>{{.041,.111},{.0821,.088},{.1521,.058},{.245,.039}}){
   int delay=(ab.first+c*.0034)*S;double rev=0;
   for(int j=delay;j<N;j++){
    rev+=.233*(sound[c][j-delay]-rev);sound[c][j]+=ab.second*rev;
   }
  }
 }
 for(int j=0;j<N;j++)for(int c=0;c<2;c++){
  float v=.733*tanh(1.18*sound[c][j])*sm(j/1100.)*sm((N-j)/37000.);
  fwrite(&v,4,1,stdout);
 }
}

