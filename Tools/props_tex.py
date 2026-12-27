# Repack the scanned props' textures for HDRP; originals move out of Assets.
import os,re,glob,shutil; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/Pave/Art/Props/'); S=os.path.join(P,'../../../../Geo/props_src/')
def rd(p,srgb=False):
    if p.endswith('exr'):
        import OpenEXR; f=OpenEXR.File(p); c=f.channels(); k=list(c)[0]; a=c[k].pixels.astype(np.float32); return np.clip(a[...,:3][...,::-1] if a.ndim==3 else a,0,1)
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED); a=a.astype(np.float32); m=65535 if a.max()>300 else 255 if not p.endswith('exr') else 1; return np.clip(a/m,0,1)
g1=lambda a:a if a.ndim==2 else a[...,0]
for d in sorted(os.listdir(P)):
    t=P+d+'/textures'
    if not os.path.isdir(t): continue
    f={}
    for n in os.listdir(t):
        m=re.match(r'(.+?)_(diff|nor_gl|rough|roughness|metal|metallic|alpha|opacity)_2k\.(png|jpg|exr)$',n)
        if m: f.setdefault(m[1],{})[{'roughness':'rough','metallic':'metal','opacity':'alpha'}.get(m[2],m[2])]=t+'/'+n
    for b,q in f.items():
        if 'diff' not in q: continue
        a=rd(q['diff'])[...,:3]; H,W=a.shape[:2]; fit=lambda x:cv2.resize(x,(W,H)) if x.shape[:2]!=(H,W) else x
        if 'alpha' in q: a=np.dstack([a,fit(g1(rd(q['alpha'])))])
        cv2.imwrite(f'{P}{d}/{b}_d.png',(a*255).astype(np.uint8))
        if 'nor_gl' in q: cv2.imwrite(f'{P}{d}/{b}_n.png',(rd(q['nor_gl'])[...,:3]*255).astype(np.uint8))
        r=fit(g1(rd(q['rough']))) if 'rough' in q else np.full((H,W),.6); me=fit(g1(rd(q['metal']))) if 'metal' in q else np.zeros((H,W)); cv2.imwrite(f'{P}{d}/{b}_m.png',(np.dstack([me*0,me*0+1,me,1-r])*255).astype(np.uint8))
    shutil.move(t,S+d); print(d,list(f))
