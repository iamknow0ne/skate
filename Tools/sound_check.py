# check.py: loudness and timing table of every sound; check.py sheet out.jpg name ... draws waveform and spectrogram of each; check.py mix rec.wav judges a recording of the game.
import numpy as np,os,sys,glob,struct; from scipy.signal import lfilter; from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); O=os.environ.get('PAVE_S') or os.path.join(HERE,'../Assets/Pave/Resources/S')
def rd(p):
    b=open(p,'rb').read(); i=12; c=sr=0; d=None; lp=None; bits=16
    while i+8<=len(b):
        k=b[i:i+4]; m=struct.unpack('<I',b[i+4:i+8])[0]; q=b[i+8:i+8+m]
        if k==b'fmt ': c,sr=struct.unpack('<HI',q[2:8]); bits=struct.unpack('<H',q[14:16])[0]
        if k==b'data': d=q
        if k==b'smpl' and m>=60: lp=struct.unpack('<2I',q[44:52])
        i+=8+m+(m&1)
    x=np.frombuffer(d[:len(d)//(bits//8*c)*(bits//8*c)],'<f4' if bits==32 else '<i2').reshape(-1,c).astype(float); return sr,x if bits==32 else x/32768,lp
def kw(x,sr): # BS.1770 weighting
    G=3.99984; Q=.7071752; K=np.tan(np.pi*1681.974/sr); Vh=10**(G/20); Vb=Vh**.4996667; a0=1+K/Q+K*K; b=[(Vh+Vb*K/Q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/Q+K*K)/a0]; x=lfilter(b,[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0],x,axis=0); Q=.5003270; K=np.tan(np.pi*38.13547/sr); a0=1+K/Q+K*K; return lfilter([1,-2,1],[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0],x,axis=0)
def lufs(x,sr,win=.4): # gated loudness and the loudest 0.4 s
    y=(kw(np.vstack([x,np.zeros((int(sr*win),x.shape[1]))]),sr)**2).sum(1); c=np.concatenate([[0],np.cumsum(y)]); w=int(sr*win); i=np.arange(0,len(y)-w+1,int(sr*.1)); e=(c[i+w]-c[i])/w; L=lambda z:-.691+10*np.log10(max(z,1e-12)); g=e[e>10**((-70+.691)/10)]
    if len(g)==0: return -99.,-99.
    return L(g[g>g.mean()*.1].mean()),L(e.max())
def look(p):
    sr,x,lp=rd(p); m=x.mean(1); w=max(1,int(sr*.002)); e=np.sqrt(np.convolve(m**2,np.ones(w)/w,'same')); k=e.argmax(); P=e[k]; a=k
    while a>0 and e[a]>P*.1: a-=1
    d=np.nonzero(e[k:]>P*.1)[0]; F=np.abs(np.fft.rfft(m))**2; f=np.fft.rfftfreq(len(m),1/sr); c=np.cumsum(F)/F.sum(); q=[f[np.searchsorted(c,z)] for z in(.1,.5,.9)]; L=lufs(x,sr); s=''
    if lp: y=x[lp[0]:lp[1]+1]; s=f'seam {np.abs(y[0]-y[-1]).max()/max(np.abs(np.diff(y,axis=0)).max(),1e-9):.2f} of its largest step'
    return f"{os.path.basename(p)[:-4]:11s}{sr//1000:3d}k {len(x)/sr:6.2f}s peak {20*np.log10(max(np.abs(x).max(),1e-9)):6.1f} rms {20*np.log10(max(x.std(),1e-9)):6.1f} LUFS {L[0]:6.1f} max {L[1]:6.1f} rise {(k-a)/sr*1000:5.1f}ms -20dB after {d[-1]/sr*1000:6.0f}ms  energy 10/50/90% {q[0]:5.0f} {q[1]:5.0f} {q[2]:5.0f} Hz {s}"
def mix(p): # a recording of the game (SfxTest.Rec) against its log: loudness by the half second, and how far each shot stands out
    sr,x,_=rd(p); L=lufs(x,sr); print(f"{len(x)/sr:.1f}s peak {20*np.log10(np.abs(x).max()+1e-9):.1f} dBFS, {int((np.abs(x)>=.999).sum())} samples at full scale, LUFS {L[0]:.1f}, loudest 0.4 s {L[1]:.1f}"); y=(kw(x,sr)**2).sum(1); c=np.concatenate([[0],np.cumsum(y)]); lv=lambda a,b:-.691+10*np.log10(max((c[min(len(y),max(0,int(b*sr)))]-c[min(len(y),max(0,int(a*sr)))])/max(1,(b-a)*sr),1e-12))
    q=[l.split() for l in open(p+'.txt')]; st=[(float(l[0]),' '.join(l[1:])) for l in q if l and l[0][0].isdigit() and l[1]!='shot']; sh=[(float(l[0])+float(l[4][1:-2])/1000,l[2],float(l[3])) for l in q if len(l)>4 and l[1]=='shot']; t=0
    while t<len(x)/sr-.5: i=max([0]+[k for k,z in enumerate(st) if z[0]<=t+.3]); a=x[int(t*sr):int((t+.5)*sr)]; print(f"{t:5.1f} {lv(t,t+.5):6.1f} LUFS peak {20*np.log10(np.abs(a).max()+1e-9):6.1f} L-R {lv(t,t+.5) and 20*np.log10((a[:,0].std()+1e-9)/(a[:,-1].std()+1e-9)):5.1f}  {st[i][1] if st else ''}  | {' '.join(f'{n}@{u:.2f}' for u,n,v in sh if t<=u<t+.5)}"); t+=.5
    for u,n,v in sh:
        if n in('joint','sole','cloth'): continue
        a=x[int(u*sr):int((u+.08)*sr)]; 
        if len(a)>99: print(f"  {n:8s} at {u:6.3f} gain {v:.2f}: {lv(u-.12,u-.02):6.1f} before, {lv(u,u+.06):6.1f} LUFS in its first 60 ms, peak {20*np.log10(np.abs(a).max()+1e-9):5.1f}")
RAMP=np.array([(0,0,8),(40,11,84),(101,21,110),(159,42,99),(212,72,66),(245,125,21),(250,193,39),(252,255,164)],float)
def pic(x,sr,W,H,rng=75,win=None,top=16000):
    m=x.mean(1); n=win or (512 if len(m)<sr*.8 else 1024 if len(m)<sr*3 else 2048); h=len(m)/W; w=np.hanning(n); pad=np.concatenate([np.zeros(n//2),m,np.zeros(n)]); S=np.stack([np.abs(np.fft.rfft(pad[int(i*h):int(i*h)+n]*w,4*n)) for i in range(W)],1); f=np.fft.rfftfreq(4*n,1/sr); y=60*(top/60)**(np.arange(H)[::-1]/(H-1)); j=np.minimum(np.searchsorted(f,y),len(f)-1); D=20*np.log10(S[j]+1e-9); D=np.clip((D-D.max())/rng+1,0,1)*7; i=np.minimum(D.astype(int),6); return (RAMP[i]*(1-(D-i))[...,None]+RAMP[i+1]*(D-i)[...,None]).astype(np.uint8)
def sheet(out,names,W=440,H=240,cols=4):
    if len(names)<3: W=1700//len(names); H=420; cols=len(names)
    rows=-(-len(names)//cols); im=Image.new('RGB',(cols*(W+8),rows*(H+70)),(255,255,255)); g=ImageDraw.Draw(im)
    for k,nm in enumerate(names):
        p=nm if nm.endswith('.wav') else os.path.join(O,nm+'.wav'); sr,x,_=rd(p); X=k%cols*(W+8); Y=k//cols*(H+70); m=x.mean(1); im.paste(Image.fromarray(pic(x,sr,W,H)),(X,Y+66)); b=np.linspace(0,len(m),W+1).astype(int)
        for i in range(W): s=m[b[i]:max(b[i+1],b[i]+1)]; g.line((X+i,Y+42-s.max()*22,X+i,Y+42-s.min()*22),fill=(30,60,110))
        g.text((X+4,Y+2),f'{os.path.basename(nm)}  {len(m)/sr*1000:.0f} ms',fill=(0,0,0))
        for f in(100,300,1000,3000,10000): y=Y+66+H-1-int(np.log(f/60)/np.log(16000/60)*(H-1)); g.line((X,y,X+6,y),fill=(255,255,255)); g.text((X+8,y-6),str(f),fill=(255,255,255))
        for q in range(1,4): g.line((X+W*q//4,Y+66+H-5,X+W*q//4,Y+66+H),fill=(255,255,255))
    im.save(out,quality=90)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='mix': mix(sys.argv[2])
    elif len(sys.argv)>1 and sys.argv[1]=='sheet': sheet(sys.argv[2],sys.argv[3:])
    else:
        L=sys.argv[1:] or sorted(glob.glob(O+'/*.wav')); L=[p if p.endswith('.wav') else os.path.join(O,p+'.wav') for p in L]
        for p in L: print(look(p))
        print(len(L),'clips',round(sum(os.path.getsize(p) for p in L)/1e6,2),'MB')
