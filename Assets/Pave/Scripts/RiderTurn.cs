using UnityEngine;
namespace Pave {
// Half and full turns, and the strides. Both play whole recorded movements; here is only which one, and how far along it he is.
public partial class Rider {
  // a turn asked for: the performance in which the shoulders lead that way. A nollie or a goofy stance swaps the two, because the clip is mirrored for it
  void Swing(bool load,bool wnd,bool air,bool pop){ if(!wnd&&!load&&!(pop&&s.st==St.Air)||s.st==St.Grind||tk==null&&!load&&!wnd) return; float t=pop?s.YawTo:Mathf.Abs(Inp.c.move.x)>Skate.TurnMin?Inp.c.move.x:wnd?s.TurnW:0; if(pop&&t==0&&s.TurnW!=0) t=s.TurnW; bool nose=wnd?s.windNose:pop?s.popNose:s.fl.nose; int fam=wnd?Skate.Fam(s.Pend):pop?s.fam:-1; if(fam>=7) return;
    if(t!=0){ bool bs=(t>0)^s.Mir,fs=!(bs^nose); if(tk!=null&&tk.Half&&tk.Front==fs) return; if(pop&&s.airT>.13f) return; if(tk!=null) src=-1; tk=Take.Turn(fs,fam>0); }
    else if(tk!=null&&tk.Half&&(wnd||load||s.airT>.12f&&airU<.45f)){ tk=Take.Pick(Perf(fam,wnd?s.Pend.flip:pop?s.Cur.flip:0,nose),0); src=-1; } }
  // a laser flip is a heelflip for the body; a nollie and a fakie have performances of their own
  int Perf(int fam,int flip,bool nose)=>fam==5&&flip>0?11:fam==4&&flip>0?13:fam==-1&&nose?12:fam;
  // frames of each way to push: reaching for the ground, planted, toe-off, the leg coming through, back over the board
  struct Way { public string n; public float r0,r1,t,s,e; } static readonly Way[] W={ new Way{n="push2",r0=3,r1=15.5f,t=28,s=50,e=57},new Way{n="push",r0=6.5f,r1=12,t=19.5f,s=33,e=44},new Way{n="push3",r0=10,r1=24.5f,t=30.5f,s=43,e=46} }; int w0,w1; int phW=-1;
  static int Next(){ float r=Random.value; return r<.5f?0:r<.75f?1:2; } public static int way=-1; public static string Way_(int k){ way=k; return "push "+k; }
  void Stride(float sp){ float u=Mathf.Clamp01(s.pushU); int ph=s.pushPh; Ride(pB,sp); if(ph!=phW||s.pushT<.02f){ if(ph==0) w0=way<0?Next():way; if(ph==1&&phW==2) w0=w1; if(ph==2) w1=way<0?Next():way; phW=ph; } var a=W[w0]; var P=Take.Get(a.n);
    if(ph==0){ P.At(Mathf.Lerp(a.r0,a.r1,Mathf.SmoothStep(0,1,u)),pA); pB.Mix(pA,Mathf.SmoothStep(0,1,u*1.15f)); pA.Set(pB); }
    else if(ph==1) P.At(Mathf.Lerp(a.r1,a.t,u),pA);
    else if(ph==2){ var b=W[w1]; P.At(Mathf.Lerp(a.t,a.s,Mathf.Min(1,u/.66f)),pA); Take.Get(b.n).At(Mathf.Lerp(b.r0,b.r1,Mathf.InverseLerp(.42f,1,u)),pC); pA.Mix(pC,SS(.40f,.90f,u)); }
    else { phW=3; P.At(Mathf.Lerp(a.t,a.e,Mathf.Min(1,u*1.1f)),pA); pA.Mix(pB,SS(.52f,1,u)*.85f); }
    // arms: loose, and against the legs, as in walking. The arm on the pushing side comes forward while that leg goes back; the drag comes from Weigh
    float q=Mathf.SmoothStep(0,1,u),a_=ph==0?-.7f*q:ph==1?Mathf.Lerp(-.7f,1,q):ph==2?Mathf.Lerp(1,-.7f,q):Mathf.Lerp(1,0,q),w_=.82f*(ph==0?q:ph==3?1-SS(.45f,1,u):1);
    void Ar(int i,Vector3 up_,Vector3 fo){ pA.ua[i]=Vector3.Slerp(pA.ua[i],up_.normalized,w_); pA.fa[i]=Vector3.Slerp(pA.fa[i],fo.normalized,w_); } Ar(1,new Vector3(.26f,-1,a_*.52f-.06f),new Vector3(.02f,-1,a_*.55f+.34f)); Ar(0,new Vector3(-.30f,-1,-a_*.46f-.04f),new Vector3(-.06f,-1,-a_*.45f+.36f)); }
}
}
