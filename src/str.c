// A plucked string that rests on a wide, curved bridge, as on a sitar or tanpura.
#include <math.h>
#include <stdlib.h>
#define N 8192
static double L3(const double*b,int w,double d){int i=(int)d;double f=d-i;double a=b[(w-i+1+2*N)%N],q=b[(w-i+2*N)%N],r=b[(w-i-1+2*N)%N],s=b[(w-i-2+2*N)%N];
 return q+.5*f*(r-a+f*(2*a-5*q+4*r-s+f*(3*(q-r)+s-a)));}
// f: pitch for every sample. t60: seconds to fade. damp: 0 bright .. 1 dark. jaw: how much the bridge buzzes. soft: how soft the finger is
void pluck(const double*f,int n,double sr,double t60,double damp,double jaw,double soft,double pos,unsigned seed,double*out){
 double*b=calloc(N,8);int w=0;srand(seed);double f0=f[0],P=sr/f0;int m=(int)P;double*e=calloc(m+1,8),lp=0,lp2=0;
 for(int i=0;i<m;i++){double x=(double)i/m,tri=x<pos?x/pos:(1-x)/(1-pos);double z=(rand()/(double)RAND_MAX*2-1);lp+=(1-soft)*(z-lp);lp2+=(1-soft)*(lp-lp2);e[i]=(tri-.5)*.9+lp2*.35;}
 double mean=0;for(int i=0;i<m;i++)mean+=e[i];mean/=m;for(int i=0;i<m;i++)e[i]-=mean;
 for(int i=0;i<3;i++){double p=e[m-1];for(int k=0;k<m;k++){double c=e[k];e[k]=.5*(c+p);p=c;}}
 double y1=0,dc=0,xp=0,en=0;double a=damp;
 for(int i=0;i<n;i++){double fr=f[i],D=sr/fr-a/(1-a)+.55;double g=pow(10,-3/(fr*t60));
  double in=i<m?e[i]:0;double prev=b[(w-1+N)%N];en+=.0006*(fabs(prev)-en);
  double wrap=jaw*(prev>0?prev:0)*(sr/fr)*.011;double r=L3(b,w-1,D-wrap-1<2?2:D-wrap-1);
  y1=(1-a)*r+a*y1;double v=y1*g;double h=v-xp+.9995*dc;xp=v;dc=h;
  b[w]=(i<m?0:h)+in;out[i]=b[w];w=(w+1)%N;}
 free(b);free(e);}
void comb(const double*x,int n,double sr,double fr,double t60,double damp,double gain,double*out){double*b=calloc(N,8);int w=0;double y1=0,a=damp,D=sr/fr-a/(1-a)-1,g=pow(10,-3/(fr*t60));
 for(int i=0;i<n;i++){double r=L3(b,w-1,D-1);y1=(1-a)*r+a*y1;b[w]=x[i]*(1-g)+y1*g;out[i]+=gain*b[w];w=(w+1)%N;}free(b);}
