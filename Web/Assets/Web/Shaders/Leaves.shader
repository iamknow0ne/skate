// Plane and lime leaves: light comes through them, and they stir a little.
Shader "Pave/Leaves" { Properties { _BaseMap("Leaves",2D)="white"{} _BaseColor("Tint",Color)=(1,1,1,1) [Normal]_BumpMap("Normal",2D)="bump"{} _Cutoff("Cutoff",Range(0,1))=.42 _Thru("Light through",Range(0,2))=.9 }
 SubShader { Tags{ "RenderType"="TransparentCutout" "Queue"="AlphaTest" "RenderPipeline"="UniversalPipeline" } Cull Off
  HLSLINCLUDE
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
   CBUFFER_START(UnityPerMaterial) float4 _BaseMap_ST; half4 _BaseColor; half _Cutoff; half _Thru; CBUFFER_END
   float3 Stir(float3 w){ float t=_Time.y; float g=sin(t*.7+w.x*.12+w.z*.09)*.5+.5; w.x+=(sin(t*1.9+w.x*1.3+w.y)*.022+sin(t*.6+w.z*.2)*.03)*(.35+g)*saturate(w.y*.2-.5); w.y+=sin(t*2.6+w.x*2.1+w.z*1.7)*.014*(.35+g); return w; }
   struct A{ float4 p:POSITION; float3 n:NORMAL; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V{ float4 c:SV_POSITION; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; half3 n:TEXCOORD2; half fog:TEXCOORD3; UNITY_VERTEX_INPUT_INSTANCE_ID };
   half4 Tex(float2 uv){ return SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,uv)*_BaseColor; }
  ENDHLSL
  Pass { Name "ForwardLit" Tags{ "LightMode"="UniversalForward" } AlphaToMask On HLSLPROGRAM
   #pragma vertex v
   #pragma fragment f
   #pragma multi_compile_instancing
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
   #pragma multi_compile_fragment _ _SHADOWS_SOFT
   #pragma multi_compile_fog
   V v(A i){ V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i,o); o.w=Stir(TransformObjectToWorld(i.p.xyz)); o.c=TransformWorldToHClip(o.w); o.uv=TRANSFORM_TEX(i.uv,_BaseMap); o.n=TransformObjectToWorldNormal(i.n); o.fog=ComputeFogFactor(o.c.z); return o; }
   half4 f(V i,FRONT_FACE_TYPE fr:FRONT_FACE_SEMANTIC):SV_Target{ half4 t=Tex(i.uv); half a=(t.a-_Cutoff)/max(fwidth(t.a),.0001)+.5; clip(a-.05); half3 n=normalize(i.n); half3 vd=GetWorldSpaceNormalizeViewDir(i.w); if(dot(n,vd)<0) n=-n; Light l=GetMainLight(TransformWorldToShadowCoord(i.w)); half sh=lerp(.10,1,l.shadowAttenuation); half nl=dot(n,l.direction); half dif=saturate(nl*.8+.2); half thru=saturate(-nl*.7+.3)*_Thru; thru*=.75+.9*pow(saturate(dot(-vd,l.direction)),3); half3 c=t.rgb*(dif*l.color*sh+SampleSH(n)*.95); c+=t.rgb*half3(1.18,1.12,.38)*thru*l.color*sh; c=MixFog(c,i.fog); return half4(c,saturate(a)); }
   ENDHLSL }
  Pass { Name "ShadowCaster" Tags{ "LightMode"="ShadowCaster" } ColorMask 0 HLSLPROGRAM
   #pragma vertex v
   #pragma fragment f
   #pragma multi_compile_instancing
   float3 _LightDirection;
   V v(A i){ V o=(V)0; UNITY_SETUP_INSTANCE_ID(i); o.w=Stir(TransformObjectToWorld(i.p.xyz)); o.c=TransformWorldToHClip(o.w-_LightDirection*-.0); o.c.z=ApplyShadowClamping(o.c).z; o.uv=TRANSFORM_TEX(i.uv,_BaseMap); return o; }
   half4 f(V i):SV_Target{ clip(Tex(i.uv).a-_Cutoff); return 0; }
   ENDHLSL }
  Pass { Name "DepthOnly" Tags{ "LightMode"="DepthOnly" } ColorMask R HLSLPROGRAM
   #pragma vertex v
   #pragma fragment f
   #pragma multi_compile_instancing
   V v(A i){ V o=(V)0; UNITY_SETUP_INSTANCE_ID(i); o.w=Stir(TransformObjectToWorld(i.p.xyz)); o.c=TransformWorldToHClip(o.w); o.uv=TRANSFORM_TEX(i.uv,_BaseMap); return o; }
   half4 f(V i):SV_Target{ clip(Tex(i.uv).a-_Cutoff); return i.c.z; }
   ENDHLSL }
  Pass { Name "DepthNormals" Tags{ "LightMode"="DepthNormals" } HLSLPROGRAM
   #pragma vertex v
   #pragma fragment f
   #pragma multi_compile_instancing
   V v(A i){ V o=(V)0; UNITY_SETUP_INSTANCE_ID(i); o.w=Stir(TransformObjectToWorld(i.p.xyz)); o.c=TransformWorldToHClip(o.w); o.uv=TRANSFORM_TEX(i.uv,_BaseMap); o.n=TransformObjectToWorldNormal(i.n); return o; }
   half4 f(V i):SV_Target{ clip(Tex(i.uv).a-_Cutoff); return half4(normalize(i.n),0); }
   ENDHLSL } } }
