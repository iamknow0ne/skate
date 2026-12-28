#if !PAVE_WEB
using UnityEngine; using System.Collections; using System.IO; using Unity.Collections;
namespace Pave {
// Records what the player would hear, in step with the game's clock (Test.Run sets it to 60 frames a second), so a mix can be measured on a busy machine.
// SfxTest.Rec file.wav|seconds writes the sound, and file.wav.txt with the time of every shot, the speed, the surface and the voices in use
public class SfxTest : MonoBehaviour { string f; float len; StreamWriter log; int n; const int SR=48000;
  public static string Rec(string file,float secs){ var t=new GameObject("rec").AddComponent<SfxTest>(); t.f=file; t.len=secs; t.StartCoroutine(t.Go()); return "recording"; }
  IEnumerator Go(){ int ch=AudioSettings.speakerMode==AudioSpeakerMode.Mono?1:2,sr=AudioSettings.outputSampleRate; log=new StreamWriter(f+".txt"); Time.captureFramerate=60; yield return null; bool ok=AudioRenderer.Start(); log.WriteLine($"start {ok} rate {sr} ch {ch} volume {AudioListener.volume}"); var ms=new MemoryStream(); var w=new BinaryWriter(ms); System.Action<string,float,float> H=(a,v,d)=>log.WriteLine($"{n/(float)sr:F3} shot {a} {v:F3} +{d*1000:F0}ms"); Sfx.Heard+=H; Sfx.I.peakV=0; int fr=0; St o=St.Roll;
    while(n<len*sr){ yield return new WaitForEndOfFrame(); int k=AudioRenderer.GetSampleCountForCaptureFrame(); var b=new NativeArray<float>(k*ch,Allocator.Temp); AudioRenderer.Render(b); for(int i=0;i<b.Length;i++) w.Write(b[i]); b.Dispose(); n+=k; if(Sfx.st!=o||fr%15==0){ o=Sfx.st; log.WriteLine($"{n/(float)sr:F3} {Sfx.st} v={Sfx.sp:F2} {Sfx.sf} {Sfx.gn} voices={Sfx.I.voices} {Sfx.I.Say()}"); } fr++; yield return null; }
    AudioRenderer.Stop(); Sfx.Heard-=H; log.WriteLine($"peak voices {Sfx.I.peakV}"); log.Close(); var d=ms.ToArray(); using(var q=new BinaryWriter(File.Create(f))){ q.Write(new[]{'R','I','F','F'}); q.Write(36+d.Length); q.Write("WAVEfmt ".ToCharArray()); q.Write(16); q.Write((short)3); q.Write((short)ch); q.Write(sr); q.Write(sr*ch*4); q.Write((short)(ch*4)); q.Write((short)32); q.Write("data".ToCharArray()); q.Write(d.Length); q.Write(d); } File.AppendAllText("/tmp/pave_out.txt","RECORDED "+f+" "+n+"\n"); Destroy(gameObject); }
  // time and garbage of Sfx.Update alone
  public static string Cost(){ var s=Sfx.I; var m=typeof(Sfx).GetMethod("Update",System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic); var u=(System.Action)System.Delegate.CreateDelegate(typeof(System.Action),s,m); u(); long g=System.GC.GetAllocatedBytesForCurrentThread(); var w=System.Diagnostics.Stopwatch.StartNew(); for(int i=0;i<500;i++) u(); double t=w.Elapsed.TotalMilliseconds/500; return $"Sfx.Update {t:F4} ms, {(System.GC.GetAllocatedBytesForCurrentThread()-g)/500f:F1} bytes a frame"; }
}
}
#endif
