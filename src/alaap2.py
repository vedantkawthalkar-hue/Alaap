# A slow Bihag alaap, second version: modelled strings instead of stacked tones. No recordings are used.
import numpy as np, wave, json, ctypes as C
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, iirpeak, lfilter
SR=44100; rng=np.random.default_rng(3); BR=butter(1,2600,fs=SR,output='sos');lib=C.CDLL('./str.so'); dp=np.ctypeslib.ndpointer(np.float64); d=C.c_double
lib.pluck.argtypes=[dp,C.c_int,d,d,d,d,d,d,C.c_uint,dp]; lib.comb.argtypes=[dp,C.c_int,d,d,d,d,d,dp]
SA=130.81; R=dict(S=1,R=9/8,G=5/4,m=4/3,M=45/32,P=3/2,D=5/3,N=15/8)
def f(n):
    o=n.count("'")-n.count(',');return SA*R[n.strip(",'")]*2.0**o
sm=lambda x:x*x*x*(x*(6*x-15)+10)
def curve(path,n):
    t=np.arange(n)/SR;y=np.zeros(n);a=0;L=[np.log2(f(p[0])) for p in path]
    for i,p in enumerate(path):
        h,g=p[1],(p[2] if len(p)>2 else 0);y[t>=a]=L[i];a+=h
        if i+1<len(path):
            s=(t>=a)&(t<a+g);y[s]=L[i]+(L[i+1]-L[i])*sm((t[s]-a)/g);a+=g
    return 2.0**y
def string(path,dur,v,t60=11.0,damp=.10,jaw=1.15,soft=.70,pos=.14,edge=.48):
    n=int(dur*SR);o=np.zeros(n);c=curve(path,n);t=np.arange(n)/SR
    lib.pluck(c,n,SR,t60,damp,jaw,soft,pos,int(rng.integers(1e9)),o)
    # what we hear is the push on the bridge, which carries more of the upper notes than the string's own movement
    sl=np.diff(o,prepend=0)*SR/(2*np.pi*420);o=.35*o+edge*sl;o=sosfilt(BR,o)
    o/=np.sqrt(np.mean(o[:int(.5*SR)]**2))+1e-9
    # a longer note is touched, so it swells a hair after the stroke and lets go gently
    return o*v*np.clip(t/.004,0,1)*np.clip((dur-t)/.7,0,1)
TOT=196;N=TOT*SR;sit=np.zeros(N);tan=np.zeros(N)
def add(b,x,at):
    i=max(0,int(at*SR));e=min(N,i+len(x))
    if e>i:b[i:e]+=x[:e-i]
P=[]
def st(g,v,*p):P.append((g,v,list(p)))
def rest(s):P.append((s,0,None))
# fewer notes than before; one small tune (Ni Sa Ga, ma Ga, Re Sa) keeps coming back so it feels like a song
st(6.0,.80,('S',6));rest(1.6)
st(2.8,.62,(',N',2.6));st(6.2,.80,('S',6));rest(1.8)
st(2.6,.62,(',N',2.4));st(2.6,.68,('S',2.4));st(6.4,.84,('G',6));rest(1.4)
st(3.6,.66,('m',1.1,.9),('G',2));st(6.6,.74,('G',1.0,.9),('R',.3,.9),('S',4));rest(2.4)
st(3.2,.62,(',P',3));st(3.2,.64,(',N',3));st(6.2,.78,('S',6));rest(1.8)
st(2.6,.64,('S',2.4));st(2.6,.70,('G',2.4));st(2.8,.66,('m',2.6));st(6.8,.86,('P',6.6));rest(1.6)
st(4.6,.70,('P',1.2,.8),('m',.5,.8),('G',2));st(6.6,.74,('m',.9,.9),('G',.7,.9),('R',.3,.9),('S',3));rest(2.4)
st(2.6,.66,('G',2.4));st(2.6,.68,('P',2.4));st(5.8,.80,('N',5.6));rest(1.0)
st(7.6,.84,("S'",7.4));rest(1.8)
st(5.0,.72,("S'",1.0,1.0),('N',3));st(5.4,.70,('N',.9,1.0),('D',.3,.9),('P',3));rest(1.6)
st(4.6,.68,('P',1.1,.9),('m',.5,.8),('G',2));st(3.4,.62,('m',.9,.9),('G',2));st(7.0,.72,('G',.9,1.0),('R',.3,1.0),('S',4));rest(2.2)
st(2.8,.58,(',N',2.6));st(2.8,.62,('S',2.6));st(6.2,.74,('G',6));st(6.4,.64,('G',.8,1.0),('R',.3,1.0),('S',4));rest(1.2);st(10,.66,('S',10))
t=8.0;notes=[]
for g,v,p in P:
    if p:
        g2=g+rng.uniform(-.08,.12);add(sit,string(p,g2+2.2,v*rng.uniform(.95,1.03)),t);notes.append((t,p[0][0]));t+=g2
    else:t+=g
print('melody ends',round(t,1),'of',TOT)
cyc=6.4;T0=.2
while T0<TOT-2:
    for j,(n,v) in enumerate(((',P',.8),('S',.75),('S',.72),(',S',1.0))):add(tan,string([(n,12)],11,v,t60=13,damp=.08,jaw=1.5,soft=.86,pos=.5),T0+cyc*(.0,.26,.49,.72)[j]+rng.uniform(-.03,.03))
    T0+=cyc
rms=lambda x:np.sqrt(np.mean(x**2))
# strings under the frets, answering softly
sym=np.zeros(N);src=sosfilt(butter(2,[220,3000],'band',fs=SR,output='sos'),sit)
for n in('S','R','G','m','P','D','N',"S'","G'","P'"):lib.comb(src,N,SR,f(n),4.5,.25,1.0,sym)
sit/=rms(sit);sym/=rms(sym);tan/=rms(tan)
# gourd and wooden top
def body(x):
    y=x*.55
    for fr,q,g in((165,3,.45),(265,4,.40),(430,4,.35),(720,3,.22),(1250,2.5,.12)):b,a=iirpeak(fr,q,fs=SR);y=y+g*lfilter(b,a,x)
    return y
lead=body(sit+.16*sym);tn=body(tan)
n=int(4.2*SR);tt=np.arange(n)/SR
def room(s):
    r=np.random.default_rng(s).standard_normal(n);lo=sosfilt(butter(1,1400,fs=SR,output='sos'),r)*np.exp(-tt/.85);hi=sosfilt(butter(1,1400,'high',fs=SR,output='sos'),r)*np.exp(-tt/.30)*.5
    r=(lo+hi)*np.clip((tt-.018)/.05,0,1);r=sosfilt(butter(2,170,'high',fs=SR,output='sos'),r);return r/np.sqrt(np.sum(r**2))
pan=lambda x,p:np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)])
mix=pan(lead,-.06)+pan(tn,.10)*.26
wet=np.stack([fftconvolve(mix[c],room(21+c))[:N] for c in(0,1)]);mix=mix*.80+wet*.55
mix=sosfilt(butter(1,5200,fs=SR,output='sos'),mix,axis=1);mix=sosfilt(butter(2,7500,fs=SR,output='sos'),mix,axis=1);mix=sosfilt(butter(2,75,'high',fs=SR,output='sos'),mix,axis=1)
# round off the front of each stroke so nothing pokes out
e=np.sqrt(sosfiltfilt(butter(1,9,fs=SR,output='sos'),np.mean(mix**2,0)).clip(1e-12));th=np.percentile(e,75);mix*=np.where(e>th,(th/e)**.45,1)
env=np.ones(N);a=6*SR;env[:a]=sm(np.linspace(0,1,a));b=11*SR;env[-b:]=sm(np.linspace(1,0,b));mix*=env;mix*=.8/abs(mix).max()
w=wave.open('alaap2.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix.T*32767).astype('<i2').tobytes());w.close()
np.save('lead.npy',lead.astype('f4'));json.dump(notes,open('notes.json','w'))
