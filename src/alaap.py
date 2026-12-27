# A slow Bihag alaap: sitar over tanpura. Everything here is synthesised; no recordings are used.
import numpy as np, wave
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR=44100; rng=np.random.default_rng(7)
SA=138.59/1.0          # C#3
R=dict(S=1,R=9/8,G=5/4,m=4/3,M=45/32,P=3/2,D=5/3,N=15/8)
def f(n):              # ",N" low octave, "S'" high octave
    o=0
    while n[0]==',': o-=1;n=n[1:]
    while n[-1]=="'": o+=1;n=n[:-1]
    return SA*R[n]*2.0**o
def smooth(x): return x*x*(3-2*x)
def curve(path,n):     # path: [(note,hold,glide)...] hold s on the note, then glide s to the next one
    t=np.arange(n)/SR; y=np.zeros(n); a=0
    L=[np.log2(f(p[0])) for p in path]
    for i,p in enumerate(path):
        h,g=p[1],(p[2] if len(p)>2 else 0)
        s=(t>=a); y[s]=L[i]; a+=h
        if i+1<len(path):
            s=(t>=a)&(t<a+g); y[s]=L[i]+(L[i+1]-L[i])*smooth((t[s]-a)/g); a+=g
    # very slight, slow sway on long notes
    y+= (3.0/1200)*np.sin(2*np.pi*4.6*t+rng.uniform(0,6))*np.clip((t-.9)/1.2,0,1)*np.exp(-t/6)
    return 2.0**y
def pluck(path,dur,v=1.0,bright=1.0,H=26,decay=1.0,jaw=1.0,pos=.13):
    n=int(dur*SR); t=np.arange(n)/SR; fr=curve(path,n); ph=2*np.pi*np.cumsum(fr)/SR; out=np.zeros(n)
    f0=fr[0]
    for k in range(1,H+1):
        if f0*k>7500: break
        a=abs(np.sin(np.pi*k*pos))/k**(1.05/bright)
        T=decay*4.6/(1+.055*k**1.25)                    # upper partials die sooner
        env=np.exp(-t/T)
        # flat bridge: energy walks up the partials after the stroke, the singing "jawari" shimmer
        c=.10+.055*k; env=env*(.55+jaw*.95*np.exp(-((t-c)/(.16+.05*k))**2)+.25*jaw*np.exp(-((t-c*2.4)/(.5+.05*k))**2))
        out+=a*env*np.sin(k*ph*(1+0.00003*k*k)+rng.uniform(0,.6))
    att=np.clip(t/.006,0,1); out*=smooth(att)*np.clip((dur-t)/.35,0,1)
    m=int(.03*SR); nz=rng.standard_normal(m)*np.exp(-np.arange(m)/(.005*SR)); sos=butter(2,[900,3200],'band',fs=SR,output='sos'); out[:m]+=.05*sosfilt(sos,nz)
    return v*out
TOT=184; N=TOT*SR
sit=np.zeros(N); chi=np.zeros(N)
def add(buf,x,at):
    i=max(0,int(at*SR)); e=min(N,i+len(x)); buf[i:e]+=x[:e-i]
# ---------- the melody. each stroke: (seconds until the next stroke, loudness, path). ~ silence between phrases is part of it
def st(gap,v,*path): return (gap,v,list(path))
P_=[]
def rest(s): P_.append((s,0,None))
# 1. settle on Sa, from below
P_+= [st(4.6,.8,('S',4.2))]; rest(2.2)
P_+= [st(2.6,.7,(',N',2.0)),st(5.2,.85,('S',4.8))]; rest(2.4)
# 2. low Pa, Ni, Sa
P_+= [st(3.2,.75,(',P',2.8)),st(3.0,.75,(',N',1.6,.7),('S',.1,.5),(',N',1)),st(5.6,.85,('S',5))]; rest(2.8)
# 3. first light of Ga
P_+= [st(1.9,.7,(',N',1.6)),st(1.9,.7,('S',1.6)),st(5.4,.9,('G',2.2,.55),('m',.25,.6),('G',3))]; rest(2.0)
P_+= [st(3.6,.75,('G',.9,.8),('R',.25,.8),('S',2)),st(5.0,.7,('S',4.6))]; rest(2.8)
# 4. Ga ma Pa
P_+= [st(1.8,.7,('S',1.5)),st(2.6,.8,('G',2.2)),st(2.4,.75,('m',.5,.6),('G',1.6)),st(5.8,.95,('G',.35,.7),('P',5))]; rest(2.0)
P_+= [st(4.6,.8,('P',1.0,.6),('M',.3,.6),('P',.35,.9),('G',1.6)),st(3.4,.7,('m',.7,.7),('G',2)),st(3.4,.75,('G',.7,.8),('R',.2,.8),('S',1.6)),st(4.6,.65,(',N',.5,.6),('S',4))]; rest(3.2)
# 5. up to Ni and high Sa, the brightest place
P_+= [st(2.0,.75,('G',1.8)),st(1.9,.75,('m',.4,.5),('P',1.4)),st(5.2,.9,('P',.3,.8),('N',4.2))]; rest(1.6)
P_+= [st(6.6,.95,('N',.8,.9),("S'",5.4))]; rest(2.4)
# 6. the long way down
P_+= [st(4.4,.8,("S'",.9,.8),('N',2.6)),st(4.4,.75,('N',.6,.9),('D',.2,.7),('P',2.6))]; rest(1.6)
P_+= [st(4.6,.8,('M',.35,.6),('P',.6,.9),('G',.5,.5),('m',.3,.6),('G',1.8)),st(3.8,.7,('G',.8,.9),('R',.2,.9),('S',1.8))]; rest(2.6)
# 7. home again, lower and slower
P_+= [st(2.8,.65,(',N',2.4)),st(3.4,.65,(',P',3.0)),st(3.0,.65,(',N',2.6)),st(7.5,.8,('S',7.2))]; rest(2)
P_+= [st(3.6,.55,('G',.9,1.0),('R',.2,1.0),('S',1.4)),st(9,.6,('S',8.6))]
t=9.0; notes=[]
for gap,v,p in P_:
    if p:
        g=gap+rng.uniform(-.06,.10); ring=g+1.3
        add(sit,pluck(p,ring,v*rng.uniform(.93,1.04),bright=.92),t); notes.append((t,p[0][0],p[-1][0])); t+=g
    else:
        # one very soft touch of the high drone strings in the quiet, now and then
        if gap>2.3: 
            for j,(nn,d) in enumerate((("S'",0),("P",.0))): add(chi,pluck([(nn,3)],3.4,.10,bright=.8,decay=.8),t+.5+j*.07)
        t+=gap
print('melody ends',round(t,1),'of',TOT)
# ---------- tanpura: Pa, Sa, Sa, low Sa, round and round
tan=np.zeros(N); cyc=5.2; T0=0.0; i=0
while T0<TOT-1:
    for j,(n,v) in enumerate(((',P',.62),('S',.60),('S',.58),(',S',.80))):
        tt=T0+cyc*(.00,.27,.50,.73)[j]+rng.uniform(-.02,.02)
        if tt<TOT-1: add(tan,pluck([(n,9)],8.5,v,bright=1.12,H=34,decay=1.7,jaw=1.7,pos=.45),tt)
    T0+=cyc
# ---------- strings under the frets that answer when their note is played
def comb(x,fr,rt):
    d=int(round(SR/fr)); g=10**(-3*d/SR/rt); a=np.zeros(d+2); a[0]=1; a[d]=-g*.55; a[d+1]=-g*.45; return lfilter([1],a,x)*(1-g)
sosl=butter(2,[250,5000],'band',fs=SR,output='sos'); dry=sosfilt(sosl,sit)
sym=sum(comb(dry,f(n),3.2) for n in ('S','G','m','P','N',"S'","G'"))
def rms(x): return np.sqrt(np.mean(x**2))
sit/=np.percentile(abs(sit),99.9); tan/=np.percentile(abs(tan),99.9); sym*=rms(sit)/rms(sym)
lead=sit+.22*sym+chi*.5
# ---------- a large quiet room
n=int(3.6*SR); tt=np.arange(n)/SR
def room(seed):
    r=np.random.default_rng(seed).standard_normal(n)*np.exp(-tt/.75); r[:int(.022*SR)]=0
    r=sosfilt(butter(2,3000,fs=SR,output='sos'),r); r=sosfilt(butter(1,180,'high',fs=SR,output='sos'),r); return r/np.sqrt(np.sum(r**2))
def pan(x,p): return np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)])
mix=pan(lead,-.08)*.62+pan(tan,.12)*.20
wet=np.stack([fftconvolve(mix[c],room(11+c))[:N] for c in(0,1)]); mix=mix+.42*wet
mix=sosfilt(butter(2,5200,fs=SR,output='sos'),mix,axis=1); mix=sosfilt(butter(1,70,'high',fs=SR,output='sos'),mix,axis=1)
env=np.ones(N); a=int(5*SR); env[:a]=smooth(np.linspace(0,1,a)); b=int(9*SR); env[-b:]=smooth(np.linspace(1,0,b)); mix*=env
mix*=.80/np.max(abs(mix))
w=wave.open('alaap.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T*32767).astype('<i2').tobytes()); w.close()
np.save('lead.npy',(lead*.62).astype('f4')); import json; json.dump(notes,open('notes.json','w'))
