using UnityEngine;
namespace Pave {
// Momentum. The performances are cut together; a body is not. At each cut the pose and the speed of every joint are carried over, and what separates them from the new performance dies away like a critically damped spring.
public partial class Rider { const int NR=8,NV=10; float glT=9,glY=12,glDt; int glK=9,hist; Vector3 v0_,hX,hV,hOut1,hOut2,hSrc; readonly Quaternion[] rX=new Quaternion[NR],rO1=new Quaternion[NR],rO2=new Quaternion[NR],rS=new Quaternion[NR]; readonly Vector3[] rx=new Vector3[NR],rv=new Vector3[NR],vx=new Vector3[NV],vv=new Vector3[NV],vO1=new Vector3[NV],vO2=new Vector3[NV],vS=new Vector3[NV],vN=new Vector3[NV];
  static Vector3 Lg(Quaternion q){ if(q.w<0) q=new Quaternion(-q.x,-q.y,-q.z,-q.w); float s=Mathf.Sqrt(q.x*q.x+q.y*q.y+q.z*q.z); if(s<1e-6f) return new Vector3(q.x,q.y,q.z)*2; return new Vector3(q.x,q.y,q.z)*(2*Mathf.Atan2(s,q.w)/s); }
  static Quaternion Xp(Vector3 r){ float a=r.magnitude; return a<1e-6f?Quaternion.identity:Quaternion.AngleAxis(a*57.29578f,r/a); }
  // how fast the old movement lets go: quickly where the feet have work to do, slowly when he is just rolling
  static float Rate(int id)=>id==4?20:id==3?Mathf.Clamp(4.6f/Skate.Wind,15,24):id==1?17:id==2?13:id==6?17:id==5?14:id==7?12:10.5f;
  Vector3 Vv(int i)=>i<2?pA.ua[i]:i<4?pA.fa[i-2]:i<6?pA.leg[i-4]:i<8?pA.toe[i-6]:pA.knee[i-8];
  void Glide(ref Vector3 hips,int id,bool flipd,Vector3 v,float dt){ if(!init) hist=0; if(hist>0&&Vector3.Dot(basP*Vector3.forward,bas*Vector3.forward)<0) About(); basP=bas; for(int i=0;i<NV;i++) vN[i]=Vv(i); bool cut=init&&hist>0&&(id!=src||flipd); src=id; glT+=dt;
    if(cut){ glT=0; glK=0; glY=Rate(id); float q=hist>1?1/Mathf.Max(glDt,.004f):0; // this frame: go on exactly as before
      hV=q>0?(hOut1-hOut2)*q:v; hV=v0_+Vector3.ClampMagnitude(hV-v0_,3); hX=hOut1+hV*dt-hips; if(hX.magnitude>.6f){ hX=Vector3.zero; hV=(hips-hSrc)/dt; }
      for(int i=0;i<NR;i++){ rv[i]=Vector3.ClampMagnitude(Lg(rO1[i]*Quaternion.Inverse(rO2[i]))*q,11); rx[i]=Lg(Xp(rv[i]*dt)*rO1[i]*Quaternion.Inverse(pA.q[i])); }
      for(int i=0;i<NV;i++){ vv[i]=Vector3.ClampMagnitude((vO1[i]-vO2[i])*q,8); vx[i]=vO1[i]+vv[i]*dt-vN[i]; } }
    else if(glK==0){ // the frame after: now the new performance's own speed is known, what is left is the difference
      glK=1; float q=1/dt; hV-=(hips-hSrc)*q; hV=Vector3.ClampMagnitude(hV,3); for(int i=0;i<NR;i++) rv[i]-=Vector3.ClampMagnitude(Lg(pA.q[i]*Quaternion.Inverse(rS[i]))*q,11); for(int i=0;i<NV;i++) vv[i]-=Vector3.ClampMagnitude((vN[i]-vS[i])*q,8); Die(dt); }
    else if(glT<1.2f) Die(dt); else { hX=hV=Vector3.zero; for(int i=0;i<NR;i++) rx[i]=rv[i]=Vector3.zero; for(int i=0;i<NV;i++) vx[i]=vv[i]=Vector3.zero; }
    hSrc=hips; v0_=v; for(int i=0;i<NR;i++) rS[i]=pA.q[i]; for(int i=0;i<NV;i++) vS[i]=vN[i];
    hips+=hX; for(int i=0;i<NR;i++) pA.q[i]=Xp(rx[i])*pA.q[i]; for(int i=0;i<NV;i++){ var o=vN[i]+vx[i]; if(i<4||i>5){ if(o.sqrMagnitude<.09f) o=vN[i]; o.Normalize(); } vN[i]=o; } for(int i=0;i<2;i++){ pA.ua[i]=vN[i]; pA.fa[i]=vN[2+i]; pA.leg[i]=vN[4+i]; pA.toe[i]=vN[6+i]; pA.knee[i]=vN[8+i]; }
    hOut2=hOut1; hOut1=hips; for(int i=0;i<NR;i++){ rO2[i]=rO1[i]; rO1[i]=pA.q[i]; wq[i]=bas*pA.q[i]; } for(int i=0;i<NV;i++){ vO2[i]=vO1[i]; vO1[i]=vN[i]; } for(int i=0;i<2;i++){ wu[i]=bas*pA.ua[i]; wf[i]=bas*pA.fa[i]; wl_[i]=bas*pA.leg[i]; } glDt=dt; hist=Mathf.Min(hist+1,3); }
  // he rides on backwards: the board's axes have turned right round under him, so everything remembered in them turns the other way and he stays exactly where he was
  Quaternion basP=Quaternion.identity; void About(){ var y=new Quaternion(0,1,0,0); for(int i=0;i<NR;i++){ rO1[i]=y*rO1[i]; rO2[i]=y*rO2[i]; rS[i]=y*rS[i]; var r=rx[i]; rx[i]=new Vector3(-r.x,r.y,-r.z); r=rv[i]; rv[i]=new Vector3(-r.x,r.y,-r.z); } for(int i=0;i<NV;i++){ vO1[i]=R(vO1[i]); vO2[i]=R(vO2[i]); vS[i]=R(vS[i]); vx[i]=R(vx[i]); vv[i]=R(vv[i]); } } static Vector3 R(Vector3 v)=>new Vector3(-v.x,v.y,-v.z);
  // the arms and the head come after the trunk
  void Die(float dt){ float w=glY,e=0; void D(ref Vector3 x,ref Vector3 u){ var j=(u+x*w)*dt; u=(u-j*w)*e; x=(x+j)*e; } void W(float k){ w=glY*k; e=Mathf.Exp(-w*dt); } W(1); D(ref hX,ref hV); for(int i=0;i<4;i++) D(ref rx[i],ref rv[i]); for(int i=4;i<NV;i++) D(ref vx[i],ref vv[i]); W(.72f); for(int i=4;i<NR;i++) D(ref rx[i],ref rv[i]); W(.6f); for(int i=0;i<4;i++) D(ref vx[i],ref vv[i]); }
}
}
