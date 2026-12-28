# Every sound of the game, made from physics: struck wood and steel as decaying modes hit by a force of the right length,
# rolling and grinding as rough surfaces driving resonances. Loops are built on a circle, so they have no seam.
#   sound.py [name ...]   writes Assets/Pave/Resources/S/*.wav (PAVE_S=/some/dir writes there instead)
import numpy as np,os,sys,struct,zlib,hashlib; from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; ONLY=sys.argv[1:]; HERE=os.path.dirname(os.path.abspath(__file__)); O=os.environ.get('PAVE_S') or os.path.join(HERE,'../Assets/Pave/Resources/S'); os.makedirs(O,exist_ok=True)
r=np.random.RandomState(1)
N=lambda s:int(round(s*SR)); T=lambda s:np.arange(N(s))/SR; nz=lambda n:r.normal(size=n); U=lambda a,b:r.uniform(a,b)
db=lambda d:10**(np.asarray(d,float)/20)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a/(SR/2),min(b,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def cur(f,*p): return db(np.interp(np.log2(np.maximum(f,1)),np.log2([a for a,_ in p]),[b for _,b in p])) # a curve given as (Hz, dB) points
# ---- on a circle: everything below keeps x[0] the neighbour of x[-1]
BL=1792 # loop lengths and lead-ins are whole blocks of every codec
blocks=lambda s:int(round(s*SR/BL))*BL; fr=lambda n:np.fft.rfftfreq(n,1/SR)
def cf(x,H): return np.fft.irfft(np.fft.rfft(x)*H,len(x))
def cn(n,H): y=cf(nz(n),H); return y/y.std()
def slow(n,hz,amt): y=cn(n,1/(1+(fr(n)/hz)**4)*(fr(n)>0)); return db(amt*np.clip(y,-2.2,2.2)) # a wandering gain, amt dB
def ring(n,M,base=0): f=np.maximum(fr(n),1e-3); return base+sum(a/(1+1j*q*(f/c-c/f)) for c,q,a in M)
def tame(y,c=2.6): y=unit(y); return np.tanh(y/c) # rounds off the rare spikes, so a loop can be loud without clipping
def dust(n,rate,p=2.2): k=np.zeros(n); i=r.randint(0,n,max(1,int(rate*n/SR))); k[i]=np.exp(p*.5*nz(len(i)))*r.choice((-1,1),len(i)); return k
def wob(n,hz,ph): return np.cos(2*np.pi*max(1,round(hz*n/SR))*np.arange(n)/n+ph) # the nearest whole number of turns in the loop
unit=lambda x:x/x.std()
# ---- struck things
def hit(dur,M,tc,rough=0): # modes (Hz, decay s, level) struck by a push lasting tc seconds; a short push reaches the high modes, a long one only the low
    t=T(dur); y=sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*t+U(-.4,.4)) for f,d,a in M); m=max(3,N(tc)); p=np.sin(np.pi*(np.arange(m)+.5)/m)**2; p*=1+rough*nz(m); p/=np.abs(p).sum(); return fftconvolve(y*np.clip((dur-t)/(dur*.4),0,1),p)[:len(t)]
def burst(dur,a,b,at,dc,o=1): t=T(dur); return bp(nz(len(t)),a,b,o)*np.minimum(1,t/at)*np.exp(-np.maximum(0,t-at)/dc)
def put(y,x,at,g=1.): i=N(at); m=max(0,min(len(x),len(y)-i)); y[i:i+m]+=x[:m]*g; return y
def out(x,g=-30,far=1.): # the street answering: a few facades, then a thin blur
    y=np.concatenate([x,np.zeros(N(.22))]); e=lp(x,2600)
    for _ in range(5): put(y,e,U(.018,.13)*far,db(g+U(-5,3)))
    h=lp(nz(N(.2))*np.exp(-T(.2)/.045),2200); h/=np.sqrt((h**2).sum()); return put(y,fftconvolve(e,h),0,db(g+2))
PUNCH=dict(pops=1.8,popm=2.2,poph=2.4,trks=1.6,trkm=2.,trkh=2.2,lock=2.,lockp=1.8,lockr=1.8,lockw=2.,lockwr=1.8,tap=1.6,wood=1.6,joint=1.5,clatter=1.8,bail=1.4) # the first millisecond is far louder than the rest; a microphone rounds it off, and so does this
def save(name,x,peak=-1.,loop=False,rate=SR):
    x=np.asarray(x,float); x=x-x.mean(0) if loop else hp(x,38)
    if not loop: # trim the silent end, no click at either end
        e=np.abs(x) if x.ndim==1 else np.abs(x).max(1); k=np.nonzero(e>e.max()*db(-66))[0]; x=x[:min(len(x),k[-1]+N(.01))].copy(); m=min(N(.012),len(x)//3); w=np.linspace(1,0,m)**2; x[-m:]*=w if x.ndim==1 else w[:,None]; x[0]=0
    if rate!=SR: m=len(x)*rate//SR; X=np.fft.rfft(x,axis=0)[:m//2+1]; X[-1]=0; x=np.fft.irfft(X,m,axis=0)
    x=x/np.abs(x).max(); k=PUNCH.get(name.rstrip('0123456789'),0); x=(np.tanh(k*x)/np.tanh(k) if k else x)*db(peak); lead=0
    if loop: lead=2*BL; x=np.concatenate([x[-lead:],x]) # browsers spoil the first samples of a file, so the loop starts after a lead-in
    c=1 if x.ndim==1 else x.shape[1]; d=(np.clip(x,-1,1)*32766+r.uniform(-.5,.5,x.shape)+r.uniform(-.5,.5,x.shape)).round().clip(-32767,32767).astype('<i2').tobytes(); ck=lambda i,b:i+struct.pack('<I',len(b))+b
    b=ck(b'fmt ',struct.pack('<HHIIHH',1,c,rate,rate*c*2,c*2,16))+ck(b'data',d)+(ck(b'smpl',struct.pack('<9I',0,0,10**9//rate,60,0,0,0,1,0)+struct.pack('<6I',0,0,lead,len(x)-1,0,0)) if loop else b'')
    p=os.path.join(O,name+'.wav'); open(p,'wb').write(b'RIFF'+struct.pack('<I',len(b)+4)+b'WAVE'+b)
    m=p+'.meta'; g=next((l.split()[1] for l in open(m) if l.startswith('guid')),None) if os.path.exists(m) else hashlib.md5(('pave '+name).encode()).hexdigest() # decoded once at the start; ADPCM on disk, the long bed in Vorbis
    open(m,'w').write(f"fileFormatVersion: 2\nguid: {g}\nAudioImporter:\n  externalObjects: {{}}\n  serializedVersion: 8\n  defaultSettings:\n    serializedVersion: 2\n    loadType: 0\n    sampleRateSetting: 0\n    sampleRateOverride: 44100\n    compressionFormat: {1 if name=='city' else 2}\n    quality: {.7 if name=='city' else 1}\n    conversionMode: 0\n    preloadAudioData: 1\n  platformSettingOverrides: {{}}\n  forceToMono: 0\n  normalize: 1\n  loadInBackground: 0\n  ambisonic: 0\n  3D: 1\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n")
def want(name): # each sound has its own dice, so changing one leaves the others as they were
    global r; r=np.random.RandomState(zlib.crc32(name.encode())); return not ONLY or any(name.startswith(o) for o in ONLY)

# ================= the board
# 81 cm of maple 10.5 mm thick, E 12 GPa: free bending at 68 Hz and up, twist at 77 Hz steps, bending across the width from 645 Hz. A 20 cm plate hardly radiates below 250 Hz
BEND=[68,188,368,608,909,1270,1690,2170,2710,3310,3970]; TWIST=[154,231,308,462,616,770]; ACROSS=[645,1777,3480]; TAIL=[243,1523,4264]
rad=lambda f:(f/260)**2/(1+(f/260)**2)
def deck(j=.03,q=1.,hi=0.): return [(f*(1+j*r.normal()),q*min(.034,.015*(600/f)**.62),rad(f)*w*U(.6,1.25)*(f/900)**(hi*.35)) for L,w in((BEND,1.),(TWIST,.4),(ACROSS,.8),(TAIL,1.1)) for f in L] # hi above 0 favours the high modes
HANG=[(3120,.011,1.),(4680,.008,.8),(6900,.006,.6),(1980,.012,.5)] # an aluminium hanger held in rubber
def metal(M,j=.03): return [(f*(1+j*r.normal()),d*U(.8,1.2),a*U(.6,1.2)) for f,d,a in M]
def rattle(y,at,n,span,g): # washers, nuts and bearings shaking after a blow
    for _ in range(n): put(y,hit(.02,[(U(3200,7800),U(.0008,.0025),1),(U(1700,2900),.002,.5)],.00012),at+span*U(0,1)**1.6,g*U(.25,1))
top=lambda y:np.abs(y).max()
# tail on stone, from a lazy pop to as hard as he can. A hard one is a shorter contact, so more crack
for p,nm in enumerate(('pops','popm','poph')):
    for i in range(3):
        if not want(f'{nm}{i}'): continue
        y=np.zeros(N(.32)); put(y,hit(.30,deck(.025,1.45,.5+p*.5),(.00085,.00055,.00036)[p],.15),.0006); m=top(y); c=burst(.05,1300,6500,.00025,(.0036,.0032,.0030)[p]); put(y,c/top(c),.0004,m*(.32,.50,.70)[p]); t=T(.12)
        put(y,np.sin(2*np.pi*(118*t+34*.02*(1-np.exp(-t/.02))))*np.exp(-t/.021)*np.minimum(1,t/.0015),.0005,m*(.16,.18,.20)[p]); c=burst(.05,700,3600,.002,.010); put(y,c/top(c),.006,m*.10); rattle(y,.007,6+2*p,.05,m*.05); save(f'{nm}{i}',out(y,-31))
# one truck coming down: two hard wheels a moment apart, the hanger and washers clack, the deck answers
for p,nm in enumerate(('trks','trkm','trkh')):
    for i in range(3):
        if not want(f'{nm}{i}'): continue
        y=np.zeros(N(.24)); dt=U(.0012,.0055); x=hit(.22,deck(.05,.75,p*.5),(.0017,.0013,.0010)[p],.1); x/=top(x); a=hit(.05,metal([(1150,.007,.9),(1830,.006,1),(2650,.005,.8),(3900,.004,.5)],.05),(.0006,.00045,.0003)[p]); a/=top(a); c=burst(.03,900,6000,.0004,.003); c/=top(c)
        for w,g in((0,1),(dt,U(.55,.95))): put(y,x,.0008+w,g); put(y,a,.0010+w,g*(.35,.5,.65)[p]); put(y,c,.0008+w,g*(.16,.26,.36)[p])
        rattle(y,.006,5+3*p,.06,.07); save(f'{nm}{i}',out(y,-33))
# his weight arriving through the deck: flex, knees, soles
for i in range(3):
    if want(f'flex{i}'): t=T(.3); y=np.sin(2*np.pi*(U(62,72)*t+26*.05*(1-np.exp(-t/.05))))*np.exp(-t/.048)*np.minimum(1,t/.004); a=hit(.3,[(BEND[1],.05,1),(BEND[2],.028,.6)],.006); y+=a/top(a)*.5; c=burst(.3,220,1300,.003,.016); save(f'flex{i}',y+c/top(c)*.4)
# a sole meeting the grip: soft rubber, 4 ms of contact, so the wood only murmurs
for i in range(5):
    if want(f'sole{i}'): y=hit(.13,deck(.05,.8),U(.0034,.005)); y/=top(y)/.75; c=burst(.13,250,1500,.0022,U(.007,.011)); y+=c/top(c)*.6; c=burst(.13,2200,6500,.0015,.005); y+=c/top(c)*.10; save(f'sole{i}',y)
# suede dragged over 80-grit: thousands of small tears, brighter as the shoe speeds up, gone when it leaves the edge
def scrape(d,f0,f1,at=.018,rel=.008,grain=2600): # d seconds, from f0 to f1 Hz
    n=N(d+.03); t=np.arange(n)/SR; u=np.clip(t/d,0,1); x=unit(fftconvolve(dust(n,grain,1.7),nz(40)*np.exp(-np.arange(40)/9))[:n])+nz(n)*.5; lo=bp(x,f0*.55,f0*1.7,1); hi=bp(x,f1*.55,f1*1.6,1); y=tame(lo/lo.std()*(1-u)+hi/hi.std()*u,1.8); g=lp(nz(n+4000),60)[4000:]; y*=np.minimum(1,t/at)**1.5*(.55+.45*u)*np.clip((d-t)/rel,0,1)*(1+.3*np.clip(g/g.std(),-2,2)); return y/top(y)
for i in range(3):
    if want(f'drag{i}'): save(f'drag{i}',scrape(U(.085,.105),1700,3600))
    if want(f'flick{i}'): save(f'flick{i}',scrape(U(.042,.056),2600,5200,.008,.004,3600))
def soft(dur,*a): c=burst(dur,*a); return c/top(c)
# foot down, then the sole scuffs back while the board rolls past
for i in range(4):
    if want(f'push{i}'): d=U(.15,.21); y=np.zeros(N(.32)); put(y,soft(.1,70,240,.003,.022,2),0,1.); put(y,soft(.08,300,2400,.0015,.009),0,.6); put(y,lp(scrape(d,1000,1500,.05,.05,1500),3800,1),.012,.8); save(f'push{i}',y)
for i in range(3):
    if want(f'step{i}'): y=np.zeros(N(.16)); put(y,soft(.16,80,260,.003,.02,2),0); put(y,soft(.16,300,2000,.003,.014),0,.45); a=hit(.16,deck(.05,.7),.004); put(y,a/top(a),0,.4); put(y,scrape(.05,1500,1900,.02,.02,1200),.02,.12); save(f'step{i}',y)
for i in range(3): # wheels crossing a joint between slabs, one truck
    if want(f'joint{i}'):
        y=np.zeros(N(.09)); a=hit(.085,deck(.06,.55,.2),U(.0011,.0016),.1); a/=top(a); c=hit(.085,metal([(1250,.004,.5),(1900,.0035,.45),(2850,.003,.3)],.07),.0007); c/=top(c)
        for w,g in((0,1),(U(.0008,.004),U(.4,.9))): put(y,a+c*.4,w,g); put(y,soft(.05,150,420,.0008,.008,2),w,g*.3)
        save(f'joint{i}',y)
for i in range(3): # tail or nose touching down; the deck against a kerb
    if want(f'tap{i}'): y=hit(.2,deck(.04,1.,.3),U(.0009,.0013),.1); y/=top(y); y+=soft(.2,900,5000,.0004,.003)*.2; rattle(y,.005,4,.03,.05); save(f'tap{i}',out(y,-34))
    if want(f'wood{i}'): y=hit(.24,deck(.05,1.1,.1),.0014,.15); y/=top(y); y+=soft(.24,90,240,.002,.02,2)*.4+soft(.24,500,3500,.001,.012)*.25; rattle(y,.006,8,.09,.07); save(f'wood{i}',out(y,-32))

# ================= locking in
PIPE=[(2635,.030,1.),(7453,.010,.5),(1240,.022,.5),(1790,.022,.45),(3650,.018,.5)] # 60 mm coping pipe, bedded in concrete
RAIL=[(312,.08,.3),(548,.10,.45),(861,.12,.7),(1243,.13,.9),(1702,.12,1.),(2232,.11,.9),(2838,.09,.8),(3512,.08,.7),(5016,.06,.7),(6380,.05,.4)] # a free 42 mm tube rings
def lockin(kind,wood):
    y=np.zeros(N(1.0 if kind=='rail' else .34)); Z=lambda a:a/top(a); D=Z(hit(.25,deck(.04,.85,.4),.0008 if wood else .0011,.1)); H=Z(hit(.1,metal(HANG),.00016)); J=Z(hit(.1,metal([(1450,.006,.8),(2300,.005,.8)]),.0003)); C=soft(.04,1500,10000,.0002,.0028)
    for w,g in((0,1),) if wood else ((0,1),(U(.006,.018),U(.45,.85))):
        if wood: put(y,D,w,g); put(y,soft(.04,900,6000,.0004,.004),w,.3)
        else: put(y,H*.8+J*.5,w,g); put(y,C,w,g*.55); put(y,D,w,g*.75)
        if kind=='pipe': put(y,Z(hit(.2,metal(PIPE,.02),.0002)),w,g*.6)
        if kind=='rail': put(y,Z(hit(.95,metal(RAIL,.02),.0009 if wood else .0002)),w,g*.42)
    put(y,soft(.12,70,230,.002,.024,2),.001,.25); rattle(y,.008,8,.07,.06); return out(y,-32)
for i in range(2):
    for nm,k,w in(('lock','stone',0),('lockp','pipe',0),('lockr','rail',0),('lockw','stone',1),('lockwr','rail',1)):
        if want(f'{nm}{i}'): save(f'{nm}{i}',lockin(k,w))

# ================= rolling. The road's roughness reads out at speed v: f = v/length. The contact patch (3.5 mm) smooths what is shorter
def body(n): return ring(n,[(188,5,.5),(320,3,.7),(368,7,.5),(608,7,.6),(909,7,.55),(1270,7,.5),(1850,5,.55),(3200,6,.35)],.35)
def tyre(n,v,soft=.0035): f=fr(n); return rad(np.maximum(f,1))*(f>25)/(1+(f*soft/v)**2)**.55
def turn(n,v,a): h=v/(np.pi*.054); return 1+a*(.7*wob(n,h,U(0,6))+.45*wob(n,2*h,U(0,6))+.2*wob(n,3*h,U(0,6)))
def roll(v,sec,grain,gain,air,grit,am,rot=.13): # grain: size of the stones in the surface (m), gain: how much they stand out, air: hiss of the contact, grit: ticks a second
    n=blocks(sec); f=fr(n); k=f/v; H=body(n)*tyre(n,v)*(1/(1+(k*.03)**1.1)+gain*np.exp(-(np.log(np.maximum(k,1e-3)*grain)/.42)**2/2)); d=int(.362/v*SR); s=0
    for w in range(2): a=cn(n,H); s=s+a*turn(n,v,rot)+(np.roll(a,d)*.75+cn(n,H)*.66)*turn(n,v,rot)
    s=unit(s)*slow(n,2.5,am)*slow(n,11,am*.7); h=cn(n,cur(f,(300,-40),(900,-14),(2200,-2),(4500,0),(9000,-9),(16000,-26))); s=s+h*air*slow(n,18,1.6)
    g=cf(dust(n,grit,2.4),ring(n,[(U(2100,2700),5,1),(U(3600,4500),6,.8),(U(900,1300),4,.7)],.12)*cur(f,(300,-30),(1200,-3),(3000,0),(7000,-6),(14000,-22))); return tame(s+g/top(g)*2.6,3.2)
SURF={'gran':(.0040,.5,.20,16,.9),'conc':(.0022,.25,.15,5,.7),'asph':(.0085,1.5,.46,170,1.2)}
for nm,(gr,ga,air,grit,am) in SURF.items():
    for q,v,s in(('a',2.0,3.4),('b',5.5,3.0)):
        if want(f'r_{nm}_{q}'): save(f'r_{nm}_{q}',roll(v,s,gr,ga,air,grit*v/5.5,am),-3,True)
for q,v,s in(('a',2.0,3.6),('b',5.0,3.0)): # cobbles 11 cm apart: every wheel drops into every gap
    if not want(f'r_pave_{q}'): continue
    n=blocks(s); y=np.zeros(n); c=int(n/SR*v/.112); d=int(.362/v*SR)
    for w in range(2): k=np.zeros(n); i=((np.arange(c)+.17*nz(c)+U(0,1))*n/c).astype(int)%n; k[i]=np.exp(.45*nz(c)); y+=k+np.roll(k,d)*.8
    m=N(.0016); p=np.zeros(n); p[:m]=np.sin(np.pi*np.arange(m)/m)**2; y=cf(y,np.fft.rfft(p)); y=unit(cf(y,ring(n,[(150,3,.9),(231,4,.8),(368,6,.7),(608,6,.7),(909,6,.6),(1270,6,.5),(1850,5,.45),(2650,6,.3)],.15)*rad(np.maximum(fr(n),1))**.6)); y+=unit(roll(v,s,.006,1,.2,60,.8))*.38; save(f'r_pave_{q}',tame(y*slow(n,3,1.2)),-1.5,True)
if want('r_hollow'): n=blocks(3.); s=cn(n,ring(n,[(92,6,1),(138,7,.9),(211,7,.7),(296,8,.5),(431,8,.3)])*cur(fr(n),(30,-40),(70,0),(500,-6),(1200,-30))); save('r_hollow',s*slow(n,4,1.6),-3,True) # the bowl's shell and the air in it
if want('whirr'): # wheels spinning free: seven balls a bearing, 2.6 passes a turn, heard as a thin flutter in the hiss
    n=blocks(2.); v=5.; h=v/(np.pi*.054); f=fr(n); s=0
    for w in range(4): b=2.62*h*U(.96,1.04); a=np.clip(.45+.4*wob(n,b,U(0,6))+.25*wob(n,2*b,U(0,6)),0,2)**1.6*(1+.3*wob(n,h,U(0,6))); s=s+cn(n,ring(n,[(U(2500,3200),7,1),(U(4300,5200),8,.9),(U(6500,7600),8,.5)],.12)*cur(f,(600,-30),(2000,-4),(5000,0),(9000,-8),(15000,-24)))*a
    save('whirr',s,-6,True)

# ================= grinding and sliding, at about 4 m/s
def grind(sec,rate,M,base,C,bite,noise,lo):
    n=blocks(sec); f=fr(n); x=unit(dust(n,rate,2.6))+nz(n)*noise; y=unit(cf(x*slow(n,22,bite)*slow(n,5,bite*.6),ring(n,M,base)*cur(f,*C))); g=cn(n,ring(n,[(188,4,.8),(368,5,.8),(608,6,.6)],.1)*cur(f,(60,-30),(150,0),(700,-4),(1600,-24)))*slow(n,30,bite*.8); return tame((unit(tame(y,3.4))+g*lo)*slow(n,3,.8),3.4)
wide=lambda M,q:[(f*U(.985,1.015),q*U(.8,1.2),a*U(.7,1.2)) for f,_,a in M]
if want('g_stone'): save('g_stone',grind(3.,800,wide(HANG,11)+[(1100,4,.7),(1550,5,.6),(2300,5,.6)],.22,((120,-26),(400,-8),(1100,0),(3500,0),(7000,-7),(14000,-20)),2.6,.5,.55),-1.5,True)
if want('g_pipe'): save('g_pipe',grind(3.,1700,wide(PIPE,26)+wide(HANG,14),.14,((200,-24),(800,-6),(2400,0),(6000,-2),(11000,-9),(16000,-22)),1.7,.9,.30),-2,True)
if want('g_rail'): save('g_rail',grind(3.,1500,wide(RAIL,55)+wide(HANG,14)[:2],.07,((150,-18),(500,-4),(1500,0),(6000,-3),(11000,-12),(16000,-24)),1.6,.9,.20),-2,True)
if want('s_stone'): save('s_stone',grind(3.,1100,[(243,5,.8),(368,7,.8),(608,8,1),(909,8,.8),(1523,7,.5)],.20,((90,-20),(260,-1),(900,0),(2200,-6),(5000,-14),(12000,-30)),2.4,.9,.5),-2,True)
if want('s_rail'): save('s_rail',grind(3.,2200,[(368,7,.5),(608,8,.7),(909,8,.7)]+[(f,q,a*.6) for f,q,a in wide(RAIL,40)],.13,((90,-22),(400,-3),(1200,0),(3500,-5),(8000,-13),(14000,-28)),1.5,1.4,.35),-2,True)
def urethane(sec,tone,noise,f0,ch): # hard wheels let go and grab again about a thousand times a second, in bunches
    n=blocks(sec); f=fr(n); y=0
    for w in range(2):
        g=cn(n,1/(1+(f/6)**4)*(f>0)); h=f0*(1+.13*w)*(1+.055*g+.012*cn(n,1/(1+(f/70)**4)*(f>0))); ph=np.cumsum(h)/SR; ph*=round(ph[-1])/ph[-1]; s=2*(ph%1)-1-.6*np.sin(2*np.pi*ph); on=np.clip(.62+.55*cn(n,1/(1+(f/9)**4)*(f>0)),0,1.3); c=np.clip(.62+.5*cn(n,np.exp(-((f-ch)/(ch*.3))**2)),0,1.6)
        y=y+unit(cf(s,ring(n,[(1250,3,.8),(2300,4,1),(3700,5,.7)],.15)*cur(f,(500,-20),(1100,0),(4500,-3),(9000,-16),(15000,-34))))*on*c*tone+cn(n,ring(n,[(900,3,.8),(1650,3,1),(2900,4,.8)],.25)*cur(f,(250,-22),(900,0),(3000,-2),(8000,-12),(15000,-28)))*c*noise
    return tame(y*slow(n,14,1.5))
if want('u_smooth'): save('u_smooth',urethane(2.4,1.,.75,1040,120),-2,True)
if want('u_rough'): save('u_rough',urethane(2.4,.28,1.,820,150),-2,True)

# ================= falling
def thud(dur=.3): t=T(dur); return np.sin(2*np.pi*(U(48,62)*t+30*.03*(1-np.exp(-t/.03))))*np.exp(-t/.05)*np.minimum(1,t/.004)+soft(dur,180,900,.003,.022)*.7+soft(dur,900,3200,.002,.010)*.25
def cloth(d,lo=350,hi=2600,fl=26): n=N(d); u=np.arange(n)/n; g=lp(nz(n+9000),fl)[9000:]; y=bp(nz(n),lo,hi,1)*np.sin(np.pi*u**.7)**1.4*(.3+np.abs(g)/g.std()*.6); return y/top(y)
def slap(): return soft(.06,650,2600,.0008,.0075)+soft(.06,2500,7000,.0005,.003)*.35
for i in range(3):
    if want(f'bail{i}'): y=np.zeros(N(1.15)); a=U(.05,.09); b=a+U(.09,.14); put(y,slap(),.002,.7); put(y,thud(),a); put(y,slap(),a+U(.02,.05),.45); put(y,thud(),b,U(.5,.75)); d=U(.45,.65); put(y,lp(scrape(d,900,650,.04,d*.75,1500),2600,1),a+.03,.3); put(y,cloth(.4),b,.25); save(f'bail{i}',out(y,-32)) # hand, hip, shoulder, then the clothes sliding to a stop
    if want(f'clatter{i}'): # the board on its own: bounces closer together, wood then wheels then truck
        y=np.zeros(N(1.9)); t=U(.05,.10); g=1.; dt=U(.19,.25); Z=lambda a:a/top(a)
        for b in range(9):
            c=r.randint(3)
            if c==0: put(y,Z(hit(.28,deck(.05,1.35),U(.0006,.001),.1)),t,g)
            elif c==1: [put(y,Z(hit(.2,deck(.06,.8,-.2),.0012))*.7+Z(hit(.2,metal([(1830,.006,.5),(2650,.005,.4)],.05),.0004))*.4,t+w,g*.8) for w in(0,U(.002,.012))]
            else: put(y,Z(hit(.1,metal(HANG),.0002))*.5+Z(hit(.1,deck(.05,.8),.0009))*.6,t,g*.85); put(y,scrape(U(.05,.12),1500,1100,.01,.04,1300),t+.004,g*.14)
            rattle(y,t+.004,5,.05,g*.07); t+=dt*U(.75,1.2); dt*=.80; g*=U(.68,.88)
            if t>1.6: break
        save(f'clatter{i}',out(y,-30))
    if want(f'cloth{i}'): save(f'cloth{i}',cloth(U(.16,.26)),-3)
if want('wind'): n=blocks(6.); f=fr(n); y=cn(n,cur(f,(20,-22),(60,-4),(140,0),(400,-7),(1200,-17),(4000,-32),(12000,-55)))*slow(n,3.5,2.6)*slow(n,.6,2.0)+cn(n,cur(f,(300,-20),(900,-3),(1800,0),(4500,-12),(12000,-36)))*.22*slow(n,5,3.); save('wind',y,-3,True) # air at the ears: most of it low, buffeting

# ================= people. A voice is a train of glottal pulses, each ringing the formants the mouth has at that moment
VOW={'a':(750,1300,2500,3400),'e':(560,1800,2550,3500),'o':(400,800,2600,3300),'c':(540,1000,2500,3400),'u':(320,800,2300,3200),'i':(290,2150,3000,3600),'x':(500,1450,2450,3400),'l':(340,1300,2600,3300)}
def voice(track,size=1.,breath=.12,effort=1.): # track: (time, pitch Hz, vowel, level) points
    tt=[p[0] for p in track]; D=tt[-1]; n=N(D+.06); y=np.zeros(n); L=N(.028); t=np.arange(L)/SR; FM=np.array([VOW[p[2]] for p in track],float)*size; at=0.; dr=0.; noise=bp(nz(n),500,5500,1); ev=np.zeros(n)
    while at<D:
        f0=np.interp(at,tt,[p[1] for p in track]); g=np.interp(at,tt,[p[3] for p in track]); F=[np.interp(at,tt,FM[:,k]) for k in range(4)]; dr=.9*dr+.012*r.normal(); q=f0*(1+dr*.5+.006*r.normal()); a=g*(1+.07*r.normal()); i=int(at*SR)
        for k,(f,b,w) in enumerate(zip(F,(75,95,140,200),(1.,.62*effort,.34*effort,.2*effort))): s=np.exp(-np.pi*b*1.4*t)*np.sin(2*np.pi*f*t)*np.minimum(1,t/(.0011/(1+k*.4)))*w; m=min(L,n-i); y[i:i+m]+=a*s[:m]
        m=min(L,n-i); ev[i:i+m]+=a*np.exp(-t[:m]/.003); at+=1/max(q,60)
    y=y/top(y)+noise/noise.std()*np.minimum(ev/max(ev.max(),1e-9),1)*breath*.5; return hp(y,120,1)
word=lambda *p,size=1.,**k:voice(p,size,**k)
def ohh(f,d,s): return word((0,f*.82,'c',.0),(.05,f*.95,'o',.8),(d*.35,f*1.22,'o',1),(d*.7,f*1.05,'o',.7),(d,f*.8,'u',0),size=s,breath=.2,effort=1.2)
def ouais(f,d,s): return word((0,f*.9,'u',0),(.05,f,'u',.8),(.13,f*1.25,'e',1),(d*.6,f*1.12,'e',.85),(d,f*.75,'x',0),size=s,breath=.16,effort=1.5)
def ouh(f,d,s): return word((0,f*1.1,'u',0),(.03,f*1.25,'u',1),(d*.4,f*1.05,'u',.8),(d,f*.62,'u',0),size=s,breath=.3)
def aie(f,d,s): return word((0,f,'a',0),(.03,f*1.2,'a',1),(d*.45,f*1.15,'a',.9),(d*.7,f*.95,'i',.6),(d,f*.8,'i',0),size=s,breath=.2,effort=1.3)
def ohla(f,d,s): return word((0,f,'o',0),(.04,f*1.05,'o',.9),(d*.35,f*.95,'o',.7),(d*.42,f*.9,'l',.35),(d*.5,f*1.1,'a',1),(d*.75,f*.9,'a',.7),(d,f*.65,'a',0),size=s,breath=.2,effort=1.2)
def clap(): c=U(850,1500); y=np.zeros(N(.12)); put(y,soft(.1,c*.6,c*1.7,.0005,.007),.001); put(y,soft(.1,1800,6000,.0003,.004),.001,.4); return y
def claps(y,at,n,dt,g): 
    for k in range(n): put(y,clap(),at+k*dt+U(-.03,.03),g*U(.6,1)*(1 if k<n-2 else .7))
def whistle(d): n=N(d); u=np.arange(n)/n; f=np.interp(u,(0,.25,.5,1),(1500,2650,2300,2900)); return (np.sin(2*np.pi*np.cumsum(f)/SR)+bp(nz(n),1800,3400,1)*.25)*np.sin(np.pi*u**.6)**.6
def crowd(name,parts,L=2.2,rate=24000):
    if want(name): y=np.zeros(N(L)); parts(y); y=lp(hp(y,170,1),5200,1); save(name,out(y,-17,1.4),rate=rate) # twelve metres away, off the stone
crowd('nice0',lambda y:(put(y,ohh(178,.52,1.),.06,1),put(y,ohh(262,.44,1.15),.16,.5),claps(y,.75,4,.24,.4)))
crowd('nice1',lambda y:(put(y,ouais(205,.42,1.02),.05,1),put(y,ouais(186,.36,.97),.24,.55),claps(y,.62,5,.21,.35),claps(y,.70,4,.27,.25)))
crowd('nice2',lambda y:(put(y,whistle(.42),.10,.32),put(y,ouais(290,.40,1.16),.32,.6),claps(y,.5,6,.22,.45)))
crowd('nice3',lambda y:(put(y,ohh(165,.34,.98),.04,.9),put(y,ohh(190,.55,.98),.44,1),put(y,ohh(275,.4,1.16),.5,.45)))
crowd('ouch0',lambda y:(put(y,ouh(255,.42,1.),.10,1),put(y,ouh(330,.38,1.15),.16,.6)),1.4)
crowd('ouch1',lambda y:(put(y,ohla(200,.62,1.),.14,1),put(y,ouh(300,.4,1.14),.08,.45)),1.6)
crowd('ouch2',lambda y:(put(y,aie(235,.40,1.),.08,.9),put(y,ouh(190,.5,.96),.14,.7)),1.4)
def sentence(d,f,s): # speech without words: five syllables a second, pitch falling to the end
    p=[(0,f,'x',0)]; at=.04
    while at<d-.12: l=U(.13,.24); v='aeocuix'[r.randint(7)]; fa=f*(1.12-.28*at/d)*U(.92,1.12); st=U(.55,1); p+= [(at,fa,v,.12*st),(at+l*.35,fa*U(.98,1.06),v,st),(at+l*.8,fa*.97,v,st*.7)]; at+=l
    p+=[(d,f*.75,'x',0)]; y=voice(p,s,.14)
    for _ in range(int(d*2.2)): put(y,soft(.09,3000,7500,.015,.02),U(0,d-.1),U(.05,.16))
    return y
for i,(f,s,f2,s2) in enumerate(((118,1.,205,1.15),(196,1.14,132,.98))): # two people talking on a bench
    if want(f'chat{i}'): y=np.zeros(N(4.6)); put(y,sentence(U(1.3,1.8),f,s),.02); put(y,sentence(U(.5,.8),f2,s2),2.0,.8); put(y,sentence(U(1.,1.4),f,s),2.95,.85); save(f'chat{i}',out(lp(y,4200,1),-18,1.4),rate=16000)

# ================= the city
def pas(d,c,w): t=T(d); x=(t-c)/w; return 1/(1+x*x),x # level and place of something going by
if want('scoot'): # a 125 cc single going past: 4500 turns a minute, a bang every other turn, pitch falling as it goes away
    d=6.; e,x=pas(d,2.9,.75); n=N(d); f=39*(1+.10*np.clip(T(d)/3,0,1))*(1-.030*x/np.sqrt(1+x*x)); ph=np.cumsum(f)/SR; j=lp(nz(n),40); s=sum(np.sin(2*np.pi*ph*k+k*1.7)*a for k,a in zip(range(1,25),(.5,.9,1,.8,.75,.6,.6,.45,.4,.35,.33,.3,.25,.22,.2,.18,.16,.14,.12,.11,.1,.09,.08,.07)))*(1+.25*j/j.std()); y=lp(s/s.std(),2400,1)+(bp(nz(n),500,3800,1)*3.2+bp(nz(n),90,300,1)*1.5)*(.6+.4*np.sin(2*np.pi*ph)); y*=e*np.minimum(1,T(d)/.8)*np.clip((d-T(d))/1.2,0,1); save('scoot',y,rate=24000)
for i in range(2):
    if want(f'car{i}'): d=5.; e,x=pas(d,2.3,U(.55,.8)); n=N(d); y=(bp(nz(n),350,1500,1)+lp(nz(n),180)*.9+hp(nz(n),1800,1)*.10*e)*e*np.minimum(1,T(d)/.7)*np.clip((d-T(d))/1.2,0,1); save(f'car{i}',y,rate=16000)
if want('metro'): # line 3 under the square: more felt than heard, bogies over a joint
    d=7.; t=T(d); n=N(d); e=np.clip(t/2.2,0,1)**2*np.clip((d-t)/2.6,0,1)**1.5; y=bp(nz(n),28,75)*1.2+bp(nz(n),75,170)*.35; b=np.zeros(n); at=.9
    while at<d-1: put(b,soft(.25,32,95,.012,.05,2),at,1); put(b,soft(.25,32,95,.012,.05,2),at+.13,.8); at+=.83
    save('metro',(y/y.std()*.25+b*.55)*e,rate=12000)
if want('horn'): d=.55; t=T(d); y=sum(np.sin(2*np.pi*f*h*t)/h**1.1 for f in(418,502) for h in range(1,9))*np.minimum(1,np.minimum(t/.015,np.clip((d-t)/.06,0,1))); save('horn',out(lp(y,1700,1),-9,1.6),rate=16000)
def chirp(): s=U(.045,.095); t=T(s); f=U(3000,4300); y=np.sin(2*np.pi*np.cumsum(f*(1+U(.12,.3)*np.sin(np.pi*(t/s)**.7*U(.9,1.3))))/SR)*np.sin(np.pi*t/s)**.8*(1+.5*np.sin(2*np.pi*U(90,160)*t)); return y+.25*y*np.abs(y)
for i in range(3): # house sparrows
    if want(f'bird{i}'):
        y=np.zeros(N(2.)); at=.02
        for k in range(r.randint(3,8)): put(y,chirp(),at,U(.5,1)); at+=U(.13,.34)
        save(f'bird{i}',out(y,-20,1.3),rate=24000)
if want('pigeon'): # coo, with the wings before it
    y=np.zeros(N(2.6)); [put(y,soft(.06,500,3000,.010,.012),.02+k*.085*(1+.02*k),.5*(1-k/9)) for k in range(7)]
    for at,d,f in((.95,.28,410),(1.3,.55,470),(1.95,.30,400)): t=T(d); u=t/d; g=np.sin(2*np.pi*np.cumsum(f*(1+.10*np.sin(np.pi*u)))/SR); put(y,(g+.2*g*np.abs(g))*np.sin(np.pi*u)**.6*(1+.45*np.sin(2*np.pi*27*t)),at,.8)
    save('pigeon',out(lp(y,3000,1),-22),rate=16000)
if want('city'): # the bed: far traffic on three sides, cars on the ring, people, a little air in the trees
    n=blocks(36.); f=fr(n); pan=lambda x,p:np.stack([x*np.sqrt(.5-p/2),x*np.sqrt(.5+p/2)],1); roar=lambda:cn(n,cur(f,(25,-24),(50,-5),(90,0),(250,-5),(700,-12),(1300,-15),(3000,-28),(8000,-46),(15000,-70)))
    c=roar()*.6; mix=np.stack([(c+roar()*.8)*slow(n,.22,1.6),(c+roar()*.8)*slow(n,.22,1.6)],1)
    def add(x,at,p,g): i=(N(at)+np.arange(len(x)))%n; np.add.at(mix,i,pan(x,p)*g)
    for k in range(10): d=U(6,10); e,x=pas(d,d/2,U(.8,1.4)); m=len(e); y=(bp(nz(m),300,1100,1)*1.1+lp(nz(m),160)*1.2)*e*np.sin(np.pi*np.arange(m)/m)**.5; add(y/y.std(),36*(k+U(0,.8))/10,U(-.8,.8),U(.22,.5))
    vo=np.zeros((n,2))
    for k in range(26): y=lp(sentence(U(.8,2.6),*((U(105,140),1.) if r.rand()<.5 else (U(180,230),1.15))),2600,1); i=(N(U(0,36))+np.arange(len(y)))%n; np.add.at(vo,i,pan(y/y.std(),U(-.9,.9))*U(.3,1))
    h=np.zeros(n); m=N(1.1); h[:m]=nz(m)*np.exp(-np.arange(m)/SR/.22); h/=np.sqrt((h**2).sum()); H=np.fft.rfft(h)*cur(f,(100,-12),(300,0),(2000,-3),(6000,-20)); w=np.stack([cf(vo[:,0]*.8+vo[:,1]*.4,H),cf(vo[:,1]*.8+vo[:,0]*.4,H*np.exp(-2j*np.pi*f*.011))],1); mix+=(vo*.45+w*.75)*.085
    for k in range(9): y=np.zeros(N(1.6)); [put(y,chirp(),U(0,1.3),U(.4,1)) for _ in range(r.randint(2,6))]; add(lp(y,6000,1),U(0,36),U(-.9,.9),U(.05,.13))
    leaf=np.stack([cn(n,cur(f,(700,-26),(2500,-4),(5000,0),(11000,-10)))*slow(n,.35,3.) for _ in(0,1)],1); save('city',mix+leaf*.020,-3,True,32000)
if want('water'): n=blocks(4.); f=fr(n); save('water',np.stack([cn(n,cur(f,(120,-20),(300,-2),(700,0),(2400,-6),(8000,-22)))*slow(n,5,1.6)+cf(dust(n,40,2),ring(n,[(U(500,700),14,1),(U(800,1200),16,1)],0))*.12 for _ in(0,1)],1),-4,True)
if want('ui'): t=T(.07); save('ui',(np.sin(2*np.pi*880*t)+.4*np.sin(2*np.pi*1320*t))*np.minimum(1,t/.002)*np.exp(-t/.014),-8)
if want('good'): t=T(.9); save('good',sum(np.sin(2*np.pi*f*t)*np.exp(-np.maximum(0,t-d)/.18)*np.clip((t-d)/.004,0,1) for f,d in((523,0),(659,.07),(784,.14))),-9)
