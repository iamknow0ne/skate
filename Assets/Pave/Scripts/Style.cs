using UnityEngine;
namespace Pave {
// How a skater carries himself. Every number is read off slow-motion footage (see docs/motion.md):
// hip heights are a share of leg length, leans are degrees from upright, hand heights are metres above the shoulder.
public struct Form { public string name,note; public float squat,loadLean,popLean,airLean,landLean,popF,popB,airF,airB,landF,landB,split,splay,landHy,hold,poke,late,tilt,ride;
  static Form F(string n,string t,float sq,float ll,float pl,float al,float dl,float pf,float pb,float af,float ab,float lf,float lb,float sp,float sy,float lh,float h,float pk,float lt,float ti,float ri)=>new Form{name=n,note=t,squat=sq,loadLean=ll,popLean=pl,airLean=al,landLean=dl,popF=pf,popB=pb,airF=af,airB=ab,landF=lf,landB=lb,split=sp,splay=sy,landHy=lh,hold=h,poke=pk,late=lt,tilt=ti,ride=ri};
  public static readonly Form[] All={
    //            squat load pop air land | hands at pop, in the air, on landing (front, back) | feet split, knees out | landing hips, how long he stays low | nose poke, front foot late, tilt
    F("smooth",   "upright, wide feet, stands tall as he rolls away",  .46f,40,10,22,13, -.02f,.04f, -.03f,-.20f, -.40f,-.42f, 1.10f,1.0f, .70f,.12f, -8,.03f, 2,.955f),
    F("compact",  "folds right down, hands low, stays low",            .42f,50,26,50,48, -.06f,-.02f,-.42f,-.38f, -.46f,-.42f,  .82f,.35f,.54f,.55f,-12,.03f, 6,.925f),
    F("technical","arms thrown high, knees to the chest",              .51f,46,18,52,40,  .26f,.28f, -.25f,-.40f, -.36f,.02f,  1.00f,.6f, .61f,.24f,-14,.02f, 9,.94f),
    F("loose",    "easy crouch, catches with the back foot first",     .56f,32,14,24,22, -.12f,.04f, -.16f,-.06f, -.30f,-.26f, 1.00f,.5f, .66f,.28f, -4,.10f, 3,.955f),
    F("power",    "everything goes up, then a deep landing",           .44f,42, 5,46,44,  .46f,.44f,  .04f,-.22f, -.04f,.40f,  1.15f,.8f, .43f,.36f,-18,.02f, 4,.945f) };
  public static int cur=0; public static string Use(int i){ cur=i; return Now.name; } public static Form Now=>All[Mathf.Clamp(cur,0,All.Length-1)];
  // free feet while the board flips: distance along the board and below the hips, over a 0.49 s pop
  static readonly float[] T={0,.04f,.09f,.14f,.19f,.25f,.31f};
  static readonly float[] fx={.10f,.22f,.33f,.40f,.42f,.35f,.21f},fy={.72f,.62f,.50f,.45f,.42f,.40f,.42f},fk={0,-.02f,-.07f,-.11f,-.10f,-.04f,0},fh={0,.04f,.15f,.25f,.26f,.16f,.04f};
  static readonly float[] bx={-.26f,-.27f,-.30f,-.34f,-.36f,-.33f,-.25f},by={.80f,.91f,.86f,.72f,.58f,.46f,.42f},bz={0,-.01f,-.04f,-.06f,-.06f,-.02f,0};
  static float C(float[] y,float t){ if(t<=0) return y[0]; for(int i=1;i<T.Length;i++) if(t<T[i]){ float u=(t-T[i-1])/(T[i]-T[i-1]); float m0=i>1?(y[i]-y[i-2])/(T[i]-T[i-2]):0,m1=i<T.Length-1?(y[i+1]-y[i-1])/(T[i+1]-T[i-1]):0,h=T[i]-T[i-1]; float u2=u*u,u3=u2*u; return (2*u3-3*u2+1)*y[i-1]+(u3-2*u2+u)*h*m0+(-2*u3+3*u2)*y[i]+(u3-u2)*h*m1; } return y[T.Length-1]; }
  // x along travel, y below the hips, z towards the toes. flip: -1 kick, +1 heel, 0 shove-it
  public Vector3 Foot(bool front,float t,int flip){ if(flip==0) return front?new Vector3(.17f,C(fy,t),.03f*Mathf.Sin(Mathf.Clamp01(t/.3f)*3.14f)):new Vector3(-.23f,C(by,t),-.13f*Mathf.Sin(Mathf.Clamp01(t/.22f)*3.14f)); return front?new Vector3(C(fx,t)*split,C(fy,t),C(flip<0?fk:fh,t)):new Vector3(C(bx,t)*split,C(by,t),C(bz,t)); } }
}
