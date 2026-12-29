using UnityEngine; using System.Collections.Generic; using System.IO;
namespace Pave {
// Every flip there is, solved beforehand on the Mac for five air times and three moods each (Resources/flights.bytes), so that a phone has nothing to work out at the moment of the pop.
public static class Flights { struct Fl { public int roll,yaw,at; public float tc; } static byte[] d; static readonly List<Fl> all=new List<Fl>();
  static void Load(){ d=new byte[0]; var t=Resources.Load<TextAsset>("flights"); if(!t) return; d=t.bytes; int o=0,k=System.BitConverter.ToInt32(d,0); o=4; for(int i=0;i<k;i++){ all.Add(new Fl{roll=(sbyte)d[o],yaw=(sbyte)d[o+1],at=o+6}); int n=System.BitConverter.ToInt16(d,o+6); var f=all[i]; f.tc=n/240f; all[i]=f; o+=6+System.BitConverter.ToInt32(d,o+2); } }
  public static BoardBody Pick(int roll,int yaw,float tc,uint mood){ if(d==null) Load(); int best=-1; float b=9; for(int i=0;i<all.Count;i++){ var f=all[i]; if(f.roll!=roll||f.yaw!=yaw) continue; float e=Mathf.Abs(f.tc-tc)+((i+mood*7)%3)*.004f; if(e<b){ b=e; best=i; } } return best<0?null:BoardBody.Load(d,all[best].at,roll,yaw); }
#if UNITY_EDITOR
  public static string Bake(){ var L=new List<int[]>(); for(int f=-3;f<4;f++) for(int s=-3;s<4;s++){ int A=Mathf.Abs(f),S=Mathf.Abs(s); if(f==0&&s==0||A==3&&s!=0||S==3&&f!=0) continue; L.Add(new[]{f,s,0}); } foreach(int f in new[]{-1,1,-2,2}) foreach(int t in new[]{-1,1}) L.Add(new[]{f,0,t}); var ms=new MemoryStream(); var w=new BinaryWriter(ms); int k=0,bad=0; w.Write(0); double worst=0; string say=""; foreach(var l_ in L){ int f=l_[0],s=l_[1]; int kept=0; string miss=""; for(int turn=0;turn<2&&kept==0;turn++) foreach(float air in new[]{.30f,.36f,.42f,.48f,.56f}) for(int mood=0;mood<3;mood++){ var b=Skate.I.Plan(new Pop{flip=f,shuv=s,power=.8f,snap=.55f+.2f*mood},air,(uint)(mood*131+f*17+s*5+100),l_[2]); if(b.FP==null||!b.ok&&turn==0){ miss+=" "+air; continue; } kept++; if(!b.ok) bad++; worst=System.Math.Max(worst,b.err); var m=new MemoryStream(); var q=new BinaryWriter(m); b.Save(q); q.Flush(); w.Write((sbyte)-f); w.Write((sbyte)(l_[2]!=0?l_[2]*10:s)); w.Write((int)m.Length); w.Write(m.ToArray()); k++; } if(miss!="") say+=$" [{f},{s}{(l_[2]!=0?" turn "+l_[2]:"")}:{kept}{(bad>0?" bad "+bad:"")}]"; } w.Flush(); var o=ms.ToArray(); System.BitConverter.GetBytes(k).CopyTo(o,0); File.WriteAllBytes("Assets/Pave/Resources/flights.bytes",o); d=null; all.Clear(); return $"{k} flights, {o.Length/1024} KB, {bad} led by the feet, worst miss {worst*57.3:F2} deg, short of:{say}"; }
#endif
}
public partial class Skate {
#if UNITY_EDITOR
  // one flight as DoPop would order it, for a given air time on flat ground
  public BoardBody Plan(Pop p,float air,uint seed,int turn=0){ int wt=wantT; wantT=turn; float r,f; Height(p,"dalle",out r,out f); float lt=liftTo,a=flipDelay,c=flipDur; uint k=flips; liftTo=0; flips=seed; float tc; var j=Order(p,air,f,out tc); liftTo=lt; flips=k; flipDelay=a; flipDur=c; var b=new BoardBody(); b.Pop(j); wantT=wt; return b; }
#endif
}
}
