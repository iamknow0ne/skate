"""The browser version's light: a small panorama for ambient light and reflections, a sharp one to look at, and detail maps in URP's layout."""
import numpy as np, OpenEXR, Imath, os, cv2
from PIL import Image

def noise(x,y,seed):
    r=np.random.default_rng(seed).random((256,256)).astype(np.float32); m=cv2.BORDER_WRAP; x=np.mod(x,256).astype(np.float32); y=np.mod(y,256).astype(np.float32); x0=np.floor(x); y0=np.floor(y); fx=x-x0; fy=y-y0; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); i=lambda p,q:r[(q.astype(int))%256,(p.astype(int))%256]
    return (i(x0,y0)*(1-fx)+i(x0+1,y0)*fx)*(1-fy)+(i(x0,y0+1)*(1-fx)+i(x0+1,y0+1)*fx)*fy
def fbm(x,y,seed,o=6):
    v=0; w=.5
    for k in range(o): v=v+w*noise(x+17.3*k,y+9.1*k,seed+k); x=x*2.03; y=y*2.03; w*=.5
    return v
def clouds(a):
    """Fair-weather cumulus and a little high cirrus, seen on flat layers, lit from the sun's side."""
    H,W=a.shape[:2]; th=((np.arange(W)+.5)/W-.5)*2*np.pi; ph=(.5-(np.arange(H//2)+.5)/H)*np.pi; T,P=np.meshgrid(th,ph); d=np.stack([np.sin(T)*np.cos(P),np.sin(P),np.cos(T)*np.cos(P)],-1); el=np.maximum(d[...,1],.012); sun=np.array([-.7178,.6626,-.2139]); mu=np.clip((d*sun).sum(-1),0,1)
    out=a[:H//2].copy(); ss=lambda lo,hi,x:(lambda t:t*t*(3-2*t))(np.clip((x-lo)/(hi-lo),0,1))
    x,z=d[...,0]/el,d[...,2]/el; wx=fbm(x*.5,z*.5,40,3)*2; c=fbm(x*.35+wx+3,z*1.3+7,60); ci=ss(.50,.78,c)*.38*ss(.05,.25,d[...,1]); white=np.array([1.0,.965,.93])*.92; out=out*(1-ci[...,None])+white*ci[...,None]
    def layer(sx,sz): u,v=(x+sx)*1.15,(z+sz)*1.15; b=fbm(u*.42,v*.42,5,2); return fbm(u+2.2*fbm(u,v,90,3),v+2.2*fbm(u+5,v+3,91,3),11,8)*.72+b*.42
    n0=layer(0,0); den=ss(.585,.70,n0); lit=np.clip((n0-layer(-.05*sun[0]*-1,-.05*sun[2]*-1))*7+.62,0,1); thick=ss(.60,.86,n0); shade=.42+.58*lit*(1-.45*thick)
    col=(np.array([1.0,.955,.90])*1.02)[None,None]*shade[...,None]+np.array([.20,.25,.33])*(1-shade[...,None])*.75; col=col*(1+.8*mu[...,None]**12*(1-thick[...,None])); hz=1-ss(.015,.14,d[...,1]); A=(den*(1-.55*hz))[...,None]; h0=a[H//2-12].mean(0); col=col*(1-hz[...,None]*.65)+h0*hz[...,None]*.65*1.05
    out=out*(1-A)+col*A; g=a.copy(); g[:H//2]=out.astype(np.float32); return g
K=1/9000.; f=OpenEXR.InputFile('Web/Ref/sky.exr'); w=f.header()['dataWindow']; W,H=w.max.x+1,w.max.y+1
a=np.stack([np.frombuffer(f.channel(c,Imath.PixelType(Imath.PixelType.FLOAT)),'<f4').reshape(H,W) for c in 'RGB'],-1)*K
a=np.nan_to_num(np.clip(a,0,4)); lum=a[:H//2].mean(-1,keepdims=True); a[:H//2]=np.clip(lum+(a[:H//2]-lum)*1.45,0,4)*1.12; a=clouds(a); D='Web/Assets/Web/Resources/Sky'; os.makedirs(D,exist_ok=True)
print('zenith',a[40].mean(0),'horizon',a[H//2-30:H//2-6].mean((0,1)),'ground',a[-200].mean(0),'max',a.max(),'p99',np.percentile(a,99))
M=1.2; g=(np.clip(a/M,0,1)**(1/2.2)*255+np.random.default_rng(1).uniform(0,1,a.shape)).clip(0,255).astype(np.uint8); os.makedirs('Web/Assets/StreamingAssets',exist_ok=True)
Image.fromarray(g).save('Web/Assets/StreamingAssets/sky.jpg',quality=90,subsampling=0); Image.fromarray(g).resize((2048,1024),Image.LANCZOS).save('Web/Assets/StreamingAssets/sky_small.jpg',quality=88)
s=cv2.resize(a.astype(np.float32),(512,256),interpolation=cv2.INTER_AREA); h=OpenEXR.Header(512,256); h['channels']={c:Imath.Channel(Imath.PixelType(Imath.PixelType.FLOAT)) for c in 'RGB'}; o=OpenEXR.OutputFile(D+'/env.exr',h); o.writePixels({c:s[...,i].tobytes() for i,c in enumerate('RGB')}); o.close()
hz=a[H//2-40:H//2-8].reshape(-1,3); open(D+'/fog.txt','w').write(' '.join('%.4f'%x for x in np.median(hz,0)))
def det(src,dst,sc,nrm):
    p=np.asarray(Image.open(src).convert('RGBA'),np.float32)/255; r=p[...,0]*2-1; e=np.clip(np.abs(r)*sc,0,1)**(2 if nrm else 1.45); b=.55; fac=np.where(r<0,(1-e)**2,((b+(1-b)*e)/b)**2)
    Image.fromarray((np.clip(fac*.5,0,1)*255).astype(np.uint8)).save(dst+'_da.png')
    if nrm: x,y=p[...,3]*2-1,p[...,1]*2-1; z=np.sqrt(np.clip(1-x*x-y*y,0,1)); Image.fromarray(((np.stack([x,y,z],-1)*.5+.5)*255).astype(np.uint8)).save(dst+'_dn.png')
T='Web/Assets/Web/Tex/'; os.makedirs(T,exist_ok=True); G='Assets/Pave/Art/'
import glob
for n,sc,nr in (('patine_det_m',1.3,0),('serge_det_m',.8,1),('maille_det_m',.8,1)):
    q=glob.glob(G+'**/'+n+'.png',recursive=True); print(n,q); det(q[0],T+n[:-6],sc,nr)
c=cv2.resize(a.astype(np.float32),(64,32),interpolation=cv2.INTER_AREA); c=np.minimum(c,1.0); open(D+'/coarse.txt','w').write('\n'.join(' '.join('%.4f'%x for x in r.reshape(-1)) for r in c))
