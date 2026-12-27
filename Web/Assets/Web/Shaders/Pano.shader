Shader "Pave/Pano" { Properties { [NoScaleOffset] _MainTex("Sky",2D)="grey"{} _Sun("Sun direction",Vector)=(-.7178,.6626,-.2139,0) }
 SubShader { Tags{ "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline" } Cull Off ZWrite Off
  Pass { HLSLPROGRAM
   #pragma vertex v
   #pragma fragment f
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); float4 _Sun;
   struct A{ float4 p:POSITION; }; struct V{ float4 c:SV_POSITION; float3 d:TEXCOORD0; };
   V v(A i){ V o; o.c=TransformObjectToHClip(i.p.xyz); o.d=i.p.xyz; return o; }
   half4 f(V i):SV_Target{ float3 d=normalize(i.d); float2 uv=float2(atan2(d.x,d.z)*.15915494+.5,asin(clamp(d.y,-1,1))*.31830989+.5); half3 c=SAMPLE_TEXTURE2D_LOD(_MainTex,sampler_MainTex,uv,0).rgb*1.2; float s=dot(d,normalize(_Sun.xyz)); c+=smoothstep(.99994,.99998,s)*18*half3(1,.93,.82)+pow(saturate(s),900)*.8; return half4(c,1); }
   ENDHLSL } } }
