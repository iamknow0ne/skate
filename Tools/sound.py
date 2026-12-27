# Every sound is built from physics-flavoured synthesis: noise through resonances, and struck modes for wood and steel.
import numpy as np,os,wave; from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000; r=np.random.RandomState(11); O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Resources/S/'); os.makedirs(O,exist_ok=True)
N=lambda s:int(s*SR); nz=lambda n:r.normal(size=n); T=lambda s:np.arange(N(s))/SR
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(b,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def loop(x,f=.35): n=N(f); w=np.linspace(0,1,n); w=np.sqrt(w) if x.ndim==1 else np.sqrt(w)[:,None]; y=x[:-n].copy(); y[:n]=x[:n]*w+x[-n:]*w[::-1]; return y
def modes(s,F,D,A,det=0): t=T(s); return sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*(1+det*r.normal())*t+r.uniform(0,6)) for f,d,a in zip(F,D,A))
def env(s,a,d): t=T(s); return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def room(x,s=.5,g=.10,b=5200): h=lp(nz(N(s)),b)*np.exp(-T(s)/(s/5)); h/=np.sqrt((h**2).sum()); y=fftconvolve(x,h)[:len(x)+N(s)//2]; y[:len(x)]+=x/g*1.0; return y*g
def save(n,x,p=.9):
    x=x/np.abs(x).max()*p; x=np.clip(x,-1,1); c=1 if x.ndim==1 else x.shape[1]; w=wave.open(O+n+'.wav','wb'); w.setnchannels(c); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
WOOD=[212,418,655,930,1390,1880,2510,3300]
# rolling: rumble through the deck, urethane hiss, bearing whirr, grit ticks
def rolling(rough,hiss,tick,s=5):
    n=N(s); body=bp(nz(n),70,260)*1.0*rough+bp(nz(n),260,700)*.55*rough; deck=sum(bp(nz(n),f*.94,f*1.06,1)*a for f,a in zip(WOOD[:5],(.5,.45,.4,.25,.2)))*rough; h=bp(nz(n),1800,7500,1)*hiss; am=1+.35*lp(nz(n),9)/lp(nz(n),9).std()*.5; k=np.zeros(n); i=r.randint(0,n,int(tick*s)); k[i]=r.uniform(.2,1,len(i))**3; k=fftconvolve(k,bp(nz(400),2200,9000)*np.exp(-np.arange(400)/60))[:n]; return loop((body+deck+h)*am+k*.9)
save('roll_smooth',rolling(.8,.22,14)); save('roll_rough',rolling(1.1,.55,130)); 
n=N(5); x=rolling(1.3,.3,60,5.0); save('roll_paves',x)
# pop: tail on stone, deck bending modes, short slap
for i in range(3):
    d=1+.03*(i-1); x=modes(.34,[q*d for q in(330,612,905,1480,2230,3150,4700)],(.055,.04,.032,.02,.013,.009,.005),(1,.95,.8,.75,.6,.5,.35)); k=N(.34); x[:k]+=bp(nz(k),900,9000)*env(.34,.0004,.0045)*2.4; x+=bp(nz(k),90,320)*env(.34,.001,.028)*1.3; save(f'pop{i}',room(x,.55,.16))
    x=modes(.4,[q*d for q in(150,236,402,640,1010,1700)],(.075,.06,.045,.03,.018,.01),(1.1,1,.8,.6,.45,.3)); k=N(.4); j=N(.011+i*.004); c=bp(nz(k),700,6500)*env(.4,.0005,.008); x+=c*1.3; x[j:]+=(c*1.1)[:-j]; x+=bp(nz(k),60,190)*env(.4,.002,.05)*1.9; save(f'land{i}',room(x,.5,.15))
x=modes(.2,(480,760,1180,1900),(.022,.018,.012,.008),(1,.8,.6,.4))+bp(nz(N(.2)),500,5200)*env(.2,.001,.014)*1.2; save('catch',x)
x=modes(.12,(180,340,720),(.018,.012,.007),(1,.8,.5))+bp(nz(N(.12)),300,4200)*env(.12,.0004,.006)*1.1; save('joint',x); save('cobble',x[::1]+bp(nz(len(x)),120,900)*env(.12,.001,.02)*1.4)
x=modes(.25,(260,520,890,1500),(.05,.035,.02,.012),(1,.8,.5,.3))+bp(nz(N(.25)),400,4000)*env(.25,.0005,.012); save('wood',room(x,.4,.2)); save('tap',x[:N(.12)]*np.linspace(1,0,N(.12)))
# shoe on the ground, then the scuff of a push
x=bp(nz(N(.42)),250,3800,1)*(env(.42,.006,.02)+.55*np.interp(T(.42),(0,.05,.16,.36,.42),(0,.2,1,.25,0)))+bp(nz(N(.42)),60,170)*env(.42,.004,.035)*1.4; save('push',x); save('step',bp(nz(N(.2)),200,2600,1)*env(.2,.003,.03)+bp(nz(N(.2)),60,150)*env(.2,.003,.03)*1.6)
# grinds: aluminium on stone growls, on steel it rings; wood on stone rasps
def rasp(F,Q,s=4,rate=90,w=.6):
    n=N(s); src=nz(n)*(1+w*np.sign(lp(nz(n),rate)))+.0; y=sum(bp(src,f*(1-q),f*(1+q),1)*a for f,q,a in zip(F,Q,1/np.arange(1,len(F)+1)**.45)); y*=1+.3*lp(nz(n),14)/.02*.012; return loop(y)
save('grind_stone',rasp((190,430,980,2100,3900,6100),(.35,.3,.3,.35,.3,.3),4,120)+.0); a=rasp((820,1370,2260,3480,5120,7300),(.03,.025,.03,.03,.04,.05),4,160); b=rasp((240,640,1900,4200),(.4,.35,.3,.3),4,120); save('grind_metal',a/a.std()*.8+b/b.std()*.55); save('slide_wood',rasp((160,350,760,1500,2900),(.4,.35,.35,.4,.4),4,70)); save('slide_wheel',rasp((900,1650,2900,5200),(.2,.22,.3,.4),3,220,.8))
x=modes(.35,(520,1240,2380,3900,5600),(.05,.04,.03,.02,.012),(1,.9,.7,.5,.3))+bp(nz(N(.35)),700,8000)*env(.35,.0005,.018)*1.5+bp(nz(N(.35)),80,250)*env(.35,.001,.04); save('lock',room(x,.5,.18)); x=modes(1.1,(610,1430,2520,3860,5450,7200),(.32,.28,.22,.16,.10,.06),(1,.9,.7,.5,.35,.2))*.8; x[:N(.3)]+=bp(nz(N(.3)),700,9000)*env(.3,.0005,.012)*1.4; save('lockm',room(x,.6,.18))
x=bp(nz(N(.8)),50,150)*env(.8,.004,.09)*2.2+bp(nz(N(.8)),200,1500,1)*env(.8,.01,.08); j=N(.16); x[j:]+=(bp(nz(N(.8)),60,220)*env(.8,.004,.07)*1.3+bp(nz(N(.8)),700,5000,1)*env(.8,.03,.12)*.6)[:-j]; save('bail',room(x,.5,.2)); k=np.zeros(N(1.6))
for i,t_ in enumerate((0,.17,.33,.42,.62,.78,.9)): q=modes(.3,[f*r.uniform(.9,1.15) for f in(300,560,880,1500,2400)],(.05,.035,.025,.016,.01),(1,.9,.7,.5,.4))+bp(nz(N(.3)),800,7000)*env(.3,.0004,.006)*1.2; k[N(t_):N(t_)+len(q)]+=q*(.95**i)*r.uniform(.35,1)
save('clatter',room(k,.6,.16))
n=N(8); t=np.arange(n)/SR; w=lp(nz(n),420,1)+bp(nz(n),420,1600,1)*.4; g=lp(nz(n),.7); g=g/g.std(); save('wind',loop(w*(1+.3*g),.8))
# the square: far traffic, a two-tone horn, voices without words, sparrows, a bell
n=N(46); st=lambda x,p:np.stack([x*np.sqrt(.5-p/2),x*np.sqrt(.5+p/2)],1); a=np.stack([lp(nz(n),260,2)*1.0+bp(nz(n),260,900,1)*.16 for _ in(0,1)],1); sw=1+.25*np.stack([np.sin(2*np.pi*np.arange(n)/SR/k) for k in(11.5,15.3)],1); a*=sw; a/=a.std(); mix=a*.55
for _ in range(9): c=r.uniform(3,41); wd=r.uniform(2.5,5); tt=np.arange(n)/SR; e=np.exp(-((tt-c)/wd)**2); x=(bp(nz(n),90,420,1)*1.6+bp(nz(n),700,2600,1)*.28)*e; p=np.tanh((tt-c)/wd*1.3)*r.choice((-1,1)); mix+=np.stack([x*np.sqrt(.5-p*.45),x*np.sqrt(.5+p*.45)],1)/.09*.045*1.2
vo=np.zeros((n,2))
for _ in range(120):
    s=r.uniform(.12,.4); f0=r.uniform(105,235); i=r.randint(0,n-N(.6)); t=T(s); ph=2*np.pi*np.cumsum(f0*(1+.06*np.sin(2*np.pi*r.uniform(1,4)*t+r.uniform(0,6))))/SR; src=np.sign(np.sin(ph))*.3+np.sin(ph); fm=[(r.uniform(300,750),1),(r.uniform(900,2100),.45)]; y=sum(bp(src,f*.86,f*1.14,1)*g_ for f,g_ in fm)*np.sin(np.pi*t/s)**.7; vo[i:i+len(y)]+=st(y,r.uniform(-.8,.8))*r.uniform(.2,1)
mix+=room(vo[:,0],.8,.25)[:n,None]*np.array([.5,.45])/max(vo.std(),1e-6)*.05
for _ in range(34):
    i=r.randint(0,n-N(1.2)); p=r.uniform(-.9,.9); f=r.uniform(3100,5200); g_=r.uniform(.05,.2)
    for k in range(r.randint(2,8)): s=r.uniform(.035,.075); t=T(s); y=np.sin(2*np.pi*np.cumsum(f*(1+.16*np.sin(np.pi*t/s*r.uniform(.8,1.6))))/SR)*np.sin(np.pi*t/s); j=i+N(k*r.uniform(.09,.15)); 
    mix[j:j+len(y)]+=st(y,p)*g_
for c in(19.,34.5): s=.42; t=T(s); y=sum(np.sin(2*np.pi*f*h_*t)/h_**1.6 for f in(392,494) for h_ in range(1,6))*np.minimum(1,np.minimum(t/.02,(s-t)/.05)); y=lp(room(y,1.1,.5),1500); i=N(c); mix[i:i+len(y)]+=st(y,.4)*.022
save('city',loop(mix,2.),.55)
x=np.sin(2*np.pi*880*T(.07))*env(.07,.002,.016)+np.sin(2*np.pi*1320*T(.07))*env(.07,.002,.01)*.4; save('ui',x,.4); t=T(.9); save('good',sum(np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-d)/.18)*(t>d) for f,d in((523,0),(659,.07),(784,.14))),.35)
n=N(6); x=np.stack([bp(nz(n),200,2400,1)*(1+.4*lp(nz(n),5)/.02*.01) for _ in(0,1)],1); save('water',loop(x,.8),.5)
print(sorted(os.listdir(O)))
