using UnityEngine; using System.Collections.Generic;
namespace Pave {
// The board while his feet let it go: the solved flight of BoardBody, mirrored for goofy, switch and nollie, then the catch.
public partial class Skate {
  BoardBody fp; float fk=240; public bool fly; bool met; Quaternion fq=Quaternion.identity; float fyaw,flT0,setT=9,fhc; Vector3 foff,foff0,rho,rhoV,setP,setV; int fsx=1,fsz=1; uint flips; readonly Vector3[] ftL=new Vector3[2];
  public static string LastFlight=""; public static string FlightInfo()=>LastFlight; public BoardBody Flight=>fp;
  // tricks whose whole flight is worked out beforehand: everything but a no comply or a boneless with a flip or a shove-it on top
  static bool Whole(Pop p)=>p.kind<2||p.flip==0&&p.shuv==0;
  // canonical (regular, off the tail) to this skater
  Vector3 Cv(D3 a)=>new Vector3((float)a.x*fsx,(float)a.y,(float)a.z*fsz); Vector3 Cw(D3 a)=>new Vector3((float)a.x*fsz,(float)a.y*fsx*fsz,(float)a.z*fsx); Quaternion Cq(Dq a)=>new Quaternion((float)a.x*fsz,(float)a.y*fsx*fsz,(float)a.z*fsx,(float)a.w);
  // solving takes a few milliseconds, so it is done while he winds up (the last flight of each kind is where the next search starts); if the real pop turns out different it is solved again
  class Ahead_ { public Pop p; public int turn; public float air; public BoardBody b; public volatile bool done; } Ahead_ pre;
  static readonly int[][] Usual={ new[]{-1,0},new[]{1,0},new[]{0,1},new[]{0,-1},new[]{-1,1},new[]{-1,-1},new[]{1,1},new[]{1,-1},new[]{-1,2},new[]{1,-2},new[]{-2,0},new[]{2,0},new[]{0,2},new[]{0,-2},new[]{-3,0},new[]{3,0},new[]{0,3},new[]{0,-3},new[]{-2,1},new[]{2,-1} };
  void Warm(){ System.Action a=()=>{ foreach(var u in Usual){ var b=new BoardBody(); var p=new Pop{flip=u[0],shuv=u[1]}; b.Pop(BoardBody.Make(Fam(p),-u[0],u[1],.34+.02*Mathf.Abs(u[0])+.02*Mathf.Abs(u[1]),.12,.5,1)); } foreach(int d in new[]{-1,1}){ var b=new BoardBody(); b.Late(d,0,.21,0,.12,.12,1); b=new BoardBody(); b.Late(0,d,.21,0,.12,.12,1); } };
#if PAVE_WEB
    foreach(int d in new[]{-1,1}){ var b=new BoardBody(); b.Late(d,0,.21,0,.12,.12,1); b=new BoardBody(); b.Late(0,d,.21,0,.12,.12,1); }
#else
    System.Threading.Tasks.Task.Run(a);
#endif
  }
  // the half turn he is about to make, in the board's own terms (backside is +1), so that the flip can be solved with it. A full turn is left to the body alone
  public float PopSpeed(Pop p){ float r,f; Height(p,surf,out r,out f); return Mathf.Sqrt(2*G*r); }
  int wantT; int WantTurn(Pop p){ if(p.flip==0||p.shuv!=0||p.kind!=0||st==St.Grind) return 0; float x=Inp.c.move.x; if(turnW!=0&&Wind-turnAt<=LetGo&&Mathf.Abs(x)<.25f) x=Mathf.Clamp(turnW,-.79f,.79f); if(Mathf.Abs(x)<=Tw||wound&&Mathf.Abs(x)>.8f) return 0; return (x>0?1:-1)*(Mir?-1:1)*(p.nose?-1:1); }
  float Hold(float fold,float left)=>Mathf.Max(liftTo+.012f,fold*Mathf.Lerp(.18f,1,SS(-.01f,.21f,left))-.014f);
  BoardBody.Job Order(Pop p,float air,float fold,out float tc){ Flips(p,air); tc=flipDelay+flipDur; float ri,fo; Height(p,surf,out ri,out fo); var j=BoardBody.Make(Fam(p),-p.flip,p.shuv,tc,Hold(fold,air-tc),p.snap,(flips+1)*7919u+(uint)(Mathf.Clamp01(p.snap)*977)+(uint)(Mathf.Clamp01(p.power)*331),wantT,air); j.vy=Mathf.Sqrt(2*G*ri); return j; }
  void Presolve(Pop p){
#if !PAVE_WEB
    if(p.flip==0&&p.shuv==0) return; if(ax!=0){ int d=(Mir?-ax:ax)<0?-1:1; if(p.flip!=0&&(p.flip<0)==(d<0)&&Mathf.Abs(p.flip)<3) p.flip+=d; else if(p.flip==0&&Mathf.Abs(p.shuv)<3) p.shuv+=p.shuv>0?1:-1; } wantT=WantTurn(p); if(pre!=null&&pre.p.flip==p.flip&&pre.p.shuv==p.shuv&&pre.p.nose==p.nose&&pre.turn==wantT) return; float r,f; Height(p,surf,out r,out f); float lt=liftTo; liftTo=0; var a=new Ahead_{p=p,turn=wantT,air=2*Mathf.Sqrt(2*r/G)}; float tc; var j=Order(p,a.air,f,out tc); liftTo=lt; pre=a; System.Threading.Tasks.Task.Run(()=>{ var b=new BoardBody(); b.Pop(j); a.b=b; a.done=true; });
#endif
  }
  void Launch(Pop p){ fsx=Mir?-1:1; fsz=p.nose?-1:1; wantT=WantTurn(p); float tc; var j=Order(p,ttg,liftK,out tc); BoardBody b=null; if(p.kind==1){ b=new BoardBody(); b.Wrap(j); pre=null; Begin(b,0,(float)j.hc); return; } if(p.kind>1){ b=new BoardBody(); b.Step_(j,p.kind==3); pre=null; Begin(b,0,(float)j.hc); return; } if(pre!=null&&pre.turn==wantT&&pre.p.flip==p.flip&&pre.p.shuv==p.shuv&&Mathf.Abs(pre.air-ttg)<.035f){ for(int i=0;i<40&&!pre.done;i++) System.Threading.Thread.Sleep(1); if(pre.done&&pre.b.FP!=null&&Mathf.Abs((float)pre.b.J.hc-(float)j.hc)<.05f) b=pre.b; } pre=null;
#if PAVE_WEB
    b=(wantT!=0?Flights.Pick(-p.flip,wantT*10,tc,flips):null)??Flights.Pick(-p.flip,p.shuv,tc,flips);
#endif
    if(b==null){ b=new BoardBody(); b.Pop(j); } Begin(b,0,(float)j.hc);
#if PAVE_WEB
    if(fly){ fk=240*Mathf.Clamp(b.n/240f/tc,.84f,1.2f); flipDur=b.n/fk; }
#endif
  }
  void Begin(BoardBody b,float yaw0,float hc){ if(b.FP==null){ fly=false; own=cur.shuv!=0; return; } flips++; fk=240; fp=b; fly=true; met=false; own=false; caught=false; flT0=airT; fyaw=yaw0; fhc=hc-(float)b.J.hc; flipDelay=airT; flipDur=b.n/240f; Note(); Sample(0); }
  void Note(){ var b=fp; LastFlight=$"{(b.ok?"solved":"LED")} off {b.err*57.3:F2} deg, flick {b.flick.x:F0} {b.flick.y:F0} {b.flick.z:F0}, most {b.peakF:F0} N, {b.n/240f:F3} s, {(b.Ro[b.n]-b.Ro[b.n-6])*57.3*40:F0} deg/s, shoe-board overlap {b.wPen*1000:F1} mm, contact gap {b.wGap*1000:F1} mm"; }
  void Sample(float t){ float x=Mathf.Clamp(t*fk,0,fp.E); int i=Mathf.Min((int)x,fp.E-1); float a=x-i; var q0=fp.Q[i]; var q1=fp.Q[i+1]; fq=Quaternion.Slerp(Cq(q0),Cq(q1),a); var o0=fp.P[i]-q0.R(new D3(0,BoardBody.Cy,0)); var o1=fp.P[i+1]-q1.R(new D3(0,BoardBody.Cy,0)); var o=Vector3.Lerp(Cv(o0),Cv(o1),a); var w=rot*o; lift=w.y+fhc*SS(0,fp.n,x); foff=w-Vector3.up*w.y; flipA=(float)(fp.Ro[i]+(fp.Ro[i+1]-fp.Ro[i])*a)*57.29578f*fsx; shuvA=fyaw+(float)(fp.Ya[i]+(fp.Ya[i+1]-fp.Ya[i])*a)*57.29578f*fsx*fsz; pitch=-(float)(fp.El[i]+(fp.El[i+1]-fp.El[i])*a)*57.29578f*fsz;
    for(int k=0;k<2;k++){ int m=fsz>0?k:1-k; ftL[m]=rot*Vector3.Lerp(Cv(fp.FP[k][i]),Cv(fp.FP[k][i+1]),a)+Vector3.up*(fhc*SS(0,fp.n,x)); FootT[m]=rot*Vector3.Slerp(Cv(fp.FT[k][i]),Cv(fp.FT[k][i+1]),a); FootN[m]=rot*Vector3.Slerp(Cv(fp.FN[k][i]),Cv(fp.FN[k][i+1]),a); FootW[m]=cur.kind>1&&k==0&&!met?SS(.50f,.80f,x/fp.n):1; } }
  // at sample n the front shoe meets the grip (that is when it sounds), at E both stand on it and the board is quiet
  void Fly(Cmd c,float dt){ float t=airT-flT0; if(!met&&t*fk>=fp.n){ met=true; Snd("catch",.55f); } if(t*fk<fp.E){ Sample(t); return; } Sample(fp.E/fk); Catch(); }
  // what little is left of its motion dies in the legs: a stiff, critically damped hold
  const float Hold_=100; void Held(){ int n=met?fp.E:fp.n; met=true; var g=Quaternion.Euler(pitch,0,0)*Quaternion.Euler(0,shuvTo-fyaw,0); var d=fq*Quaternion.Inverse(g); float an; Vector3 av; d.ToAngleAxis(out an,out av); if(an>180) an-=360; rho=av*(an*Mathf.Deg2Rad); var w=(fp.Q[n]*fp.Q[n-1].C).Unit().Log()*240; rhoV=Cw(w); setP=Quaternion.Inverse(rot)*foff; setP.y=0; setV=Cv(fp.endV); setV.y=0; setT=0; fly=false; foff=rot*setP; }
  static void Damp(ref Vector3 x,ref Vector3 v,float w,float dt){ var j=(v+x*w)*dt; float e=Mathf.Exp(-w*dt); v=(v-j*w)*e; x=(x+j)*e; }
  void Settle(float dt){ if(setT>.25f){ if(FootW[0]>0) FootW[0]=FootW[1]=0; return; } setT+=dt; Damp(ref rho,ref rhoV,Hold_,dt); Damp(ref setP,ref setV,45,dt); setP.y=0; if(!caught) return; float an=rho.magnitude; var q=rot*Quaternion.AngleAxis(an*57.29578f,an>1e-5f?rho/an:Vector3.up)*Quaternion.Euler(pitch,0,0); float w=1-SS(.08f,.24f,setT); var o=foff+Vector3.up*lift; for(int m=0;m<2;m++){ float z=(m==0)==(fsz>0)?.158f:.176f; if(m==1) z=-z; ftL[m]=o+q*new Vector3(.004f*fsx,(float)BoardBody.Top(.004,z)+.0085f,z); FootT[m]=q*Quaternion.Euler(0,((m==0)==(fsz>0)?68:86)*fsx,0)*Vector3.forward; FootN[m]=q*Vector3.up; FootW[m]=w; } }
  void Feet(){ if(st!=St.Air){ FootW[0]=FootW[1]=0; return; } var o=pos-Vector3.up*lift; for(int m=0;m<2;m++) if(FootW[m]>0) FootP[m]=o+ftL[m]; }
  // a second flick while it is still going round: another quick push, another turn
  bool More(int d,float T){ int i=Mathf.Clamp((int)((airT-flT0)*fk),1,fp.n-1); var b=new BoardBody(); float left=ttg-T; if(!b.Again(fp,i,-cur.flip,cur.shuv,T,Hold(liftK,left),(flips+1)*7919u)) return false; Begin(b,fyaw,(float)b.J.hc); flT0=airT; return true; }
  // the board is on his feet and he flips it late
  void Later(int flip,int half,float T){ fsx=Mir?-1:1; fsz=1; var b=new BoardBody(); float yaw0=shuvA; b.Late(flip,half*fsx,T,-pitch,lift,Hold(liftK,ttg-T),(flips+1)*7919u); Begin(b,yaw0,(float)b.J.hc); }
}
}
