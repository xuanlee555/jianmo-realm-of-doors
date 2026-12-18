// Local stereo sound design. Custom noise bands, impacts and delay paths. 48k interleaved F32.
#include <cstdio>
#include <cmath>
#include <random>
#include <vector>
#include <algorithm>
using namespace std;
const int S=48000,N=18*S;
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
 for(int i=0;i<min((int)(5*S*sustain),(int)((18-t)*S));i++){
  double d=(double)i/S,z=d/sustain;
  double n=white();x+=.008*(lo.step(n)-x);y+=.049*(mid.step(n)-y);m+=.164*(high.step(n)-m);
  double body=(x*.9+.34*y+.11*m+.127*deep.step(n))*(.91+.17*sin(31*d)+.063*sin(59*d))*exp(-z);
  double impact=crack?(.21*snap.step(n)*exp(-d/.045)+.96*m*exp(-d/.082)+.54*sin(P*(54*d+.87*(1-exp(-d/.018))))*exp(-d/.197)):0;
  put(t+d,pan,(body*sm(d/(crack?.014:.137))+impact*sm(d/.0012))*weight);
 }
}

// Distant wood and brass answer at uneven intervals rather than as a regular rhythm.
double gauss(double x,double c,double width){return exp(-sq((x-c)/width));}
void chime(double t,double pitch,double amp,double pan,double tail){
 for(auto cr:vector<pair<double,double>>{{1,.73},{2.016,.132},{2.71,.119},{3.97,.071},{5.18,.034}}){
  double w=cr.first,hz=pitch*w;
  for(int j=0;j<min(int(4.1*S*tail),(int)((18-t)*S));j++){
   double d=double(j)/S;double env=sm(d/(.013+.033*tail))*exp(-d*(.87+.29*w)/tail);
   double a=P*d*hz+.0012*hz*sin(2.11*d);
   put(t+d,pan,amp*env*cr.second*(sin(a)+.28*sin(a*1.006)));
  }
 }
}
void iron(double t,double amp,double f,double pan){
 Band bite(300,3500),rattle(900,6100);double phase=0;
 for(int j=0;j<.73*S;j++){
  double d=double(j)/S;
  double low=.82*sin(P*f*d)*exp(-d*24)+.43*sin(P*2.691*f*d)*exp(-d*31);
  double edge=.25*rattle.step(white())*exp(-d*129)+.53*bite.step(white())*exp(-d*65);
  put(t+d,pan,amp*sm(d/.0012)*(low+edge));
 }
}
int main(){
 // Reuse the original lossless 8-second design. The edit crossfades only in its tail.
 vector<float>a(S*8*2);
 if(fread(a.data(),sizeof(float),a.size(),stdin)!=a.size())return 3;
 for(int c=0;c<2;c++){
  Band rain(740,5910),wind(115,669),smoke(54,241),mist(3100,10980),hiss(530,1630),swell(79,102);
  double low=0;
  for(int j=S*5;j<N;j++){
   double t=double(j)/S;
   double fx=gauss(t,6.73,.827)+.94*gauss(t,10.96,1.47)+.57*gauss(t,14.29,1.18);
   double atten=(1-.54*gauss(t,8.1,.472)-.45*gauss(t,13.33,.69)-.38*sm((t-14.41)/2.5));
   double n=white(),f=.66+.18*sin(2.4*t+.3*c)+.18*sin(4.31*t+.68*c);
   low+=.041*(smoke.step(n)-low);
   double bed=(.025*rain.step(n)+.004*mist.step(n))*(.82+.227*f)+(.016+.017*fx)*wind.step(n)*(.69+.31*f)+low*(.052+.026*f+.03*fx)+.011*fx*hiss.step(white());
   sound[c][j]+=atten*bed;
   sound[c][j]+=.009*swell.step(white())*gauss(t,14.66,2.1);
  }
 }
 for(int j=0;j<6310;j++){
  double t=5+13*r();
  drop(t,1.93*r()-.965,(.00083+.016*pow(r(),7))*(1-.59*gauss(t,8.04,.51)-.5*sm((t-14.)/2.)),545+r()*3170,.0025+.0075*r());
 }
 rumble(6.46,.079,1.18,.38,false);rumble(7.19,.056,.67,-.57,false);
 drop(7.63,-.548,.046,1103,.018);
 iron(7.956,.167,157,-.371);iron(8.041,.098,465,-.336);iron(8.314,.066,117,-.49);
 Band scrape(648,2267),scratch(210,701);double phase=0;
 for(int i=0;i<S*3.77;i++){
  double t=double(i)/S;
  double v=107+36*sin(3.5*t)+19*sin(8.46*t)+6*sin(23*t)+2.5*white();
  phase+=P*v/S;
  double w=gauss(t,.54,.22)+.815*gauss(t,1.01,.14)+.68*gauss(t,1.63,.29)+.36*gauss(t,2.48,.16);
  double grit=.026*scrape.step(white())+.032*scratch.step(white());
  double ring=.056*sin(phase)+.035*sin(phase*2.013)+.013*sin(phase*4.13)+.004*sin(phase*8.23);
  put(7.99+t,-.61+.144*sin(1.84*t),(grit+ring)*w*(.81+.19*sin(36*t)));
 }
 chime(8.617,207.652,.046,-.424,3.8);
 chime(9.51,311.127,.032,-.21,2.679);
 double modes[]={103.826,155.56,207.652,311.127,415.306,466.163,622.254};
 for(int i=0;i<17;i++){
  double t=9.786+i*.20833+r()*.083;
  double pan=-.72+1.471*i/16.0+.15*(r()-.5);
  iron(t,.048+.056*r(),105+174*r(),pan);
  if(i%2==0)chime(t+.054,modes[rnd()%7],.014+.011*r(),pan,1.77+r());
 }
 rumble(10.76,.094,1.53,.39,false);
 rumble(12.81,.104,2.36,-.114,false);
 rumble(13.62,.273,1.16,-.066,false);rumble(13.89,.16,1.36,.346,false);
 rumble(14.546,.116,1.339,-.36,false);
 // Low falling pressure and a slowly resolving open fifth.
 double angle=0;
 for(int i=S*7;i<N;i++){
  double t=double(i)/S;
  double env=.033*gauss(t,8.88,.881)+.037*gauss(t,11.99,1.54)+.133*gauss(t,14.02,.77)+.036*gauss(t,15.07,1.91);
  angle+=P*(51.913+7.83*gauss(t,13.5,.61))/S;
  put(t,.0,env*(sin(angle)+.29*sin(angle*2.011)+.11*sin(angle*3.0)));
 }
 chime(14.381,103.826,.068,.116,4.7);chime(14.927,155.563,.042,-.317,3.8);
 chime(15.316,207.652,.033,.257,3.68);chime(15.974,415.305,.015,-.072,3.976);chime(16.612,622.254,.012,.318,3.782);
 // The gate's distant reply, heard through the weather.
 drop(8.861,-.31,.044,2135,.011);drop(9.302,-.42,.024,1800,.012);
 clank(9.725,.071,.783);iron(10.262,.096,244,-.523);
 clank(11.638,.041,.526);iron(12.027,.101,387,.5);
 chime(12.228,622.25,.017,.437,2.04);
 chime(16.27,311.125,.027,-.168,1.84);
 for(int c=0;c<2;c++)for(auto ab:vector<pair<double,double>>{{.048,.119},{.0961,.098},{.1521,.098},{.245,.063},{.418,.043}}){
  int delay=(ab.first+c*.0047)*S;double rev=0;
  for(int j=delay;j<N;j++){rev+=.194*(sound[c][j-delay]-rev);sound[c][j]+=ab.second*rev;}
 }
 for(int j=0;j<N;j++)for(int c=0;c<2;c++){
  double t=double(j)/S;float mix=sm((t-5.71)/1.53)*P*.25;
  double sample=(j<8*S?a[2*j+c]*cos(mix):0)+sin(mix)*.733*tanh(1.18*sound[c][j]);
  float v=sample*sm((18-t)/1.203)*(1-.18*gauss(t,11.204,1.32)-.1*gauss(t,16.271,.827));fwrite(&v,4,1,stdout);
 }
}
