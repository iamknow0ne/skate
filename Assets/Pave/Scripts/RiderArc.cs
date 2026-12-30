using UnityEngine;
namespace Pave {
// Gravity. From the pop to the landing nothing holds him up, so his centre of mass has to fly the arc the jump gives it, whatever his limbs are doing: the push ends at the speed he leaves with, and he comes down at the speed he falls.
// The recordings were made at other heights; played over this jump they made him hang in the air. The hips are moved until the whole body's middle is where it must be, and the legs take up the difference
public partial class Rider { float cOff,cOff1,cRel,cRel1,cV,aY0,aV0,aYE,aVE,aC0,arcD; int aN; bool aWnd,aFly; public float ArcD=>arcD; public static bool Fall_=true; public static string Gravity(float on){ Fall_=on>0; return "gravity "+Fall_; }
  void Arc(ref Vector3 hips,float baseY,bool air,bool pop,bool wnd,float w01){ arcD=0; if(!Fall_||!init||aN<3||rag){ aWnd=aFly=false; return; } float off=cOff+Mathf.Clamp(cOff-cOff1,-.02f,.02f),y=hips.y+off,to=y,w=0;
    bool pw=wnd&&s.st==St.Roll&&s.Pend.kind<2&&bwl<.05f,fl=air&&!s.vert&&s.wall<=0&&bwl<.05f&&(!pop||s.Cur.kind<2);
    if(pw){ if(!aWnd){ aY0=cRel; aV0=Mathf.Clamp(cV,-1.2f,1.2f); aYE=TakeOff*(thigh+shin); aVE=s.PopSpeed(s.Pend); } float T=Skate.Wind,u=w01,u2=u*u,u3=u2*u; to=baseY+(2*u3-3*u2+1)*aY0+(u3-2*u2+u)*T*aV0+(3*u2-2*u3)*aYE+(u3-u2)*T*aVE; to=Mathf.Max(to,baseY+.70f*(thigh+shin)); w=1; }
    else if(fl){ if(!aFly) aC0=Mathf.Clamp(cRel,.8f,1.32f); to=baseY+Mathf.Lerp(aC0,Mathf.Min(aC0,Touch_*(thigh+shin)),Mathf.SmoothStep(0,1,airU)); w=1-gA; }
    aWnd=pw; aFly=fl; if(w<=0) return; arcD=Mathf.Clamp((to-y)*w,-.32f,.32f); hips.y+=arcD; hOut1=hips; }
  const float TakeOff=1.40f,Touch_=1.365f; // height of his middle, in leg lengths, as the tail leaves the ground and as the wheels touch down: legs almost long, both times
  void Weighed(float baseY,float dt){ float m=Mass().y; cOff1=cOff; cOff=m-B["pelvis"].position.y; float r=m-baseY; cV=aN>0?Mathf.Lerp(cV,(r-cRel)/dt,.6f):0; cRel=r; aN=init?Mathf.Min(aN+1,9):0; }
}
}
