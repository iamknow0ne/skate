// Dust, smoke, splinters and sparks. Dust is lit by the sun (with its shadows) and the sky, and thins out where it meets a surface; sparks glow. One pass, for both the Mac game (HDRP) and the browser (URP).
Shader "Pave/Particle" {
  Properties { _MainTex("Sheet",2D)="white"{} _Tint("Tint",Color)=(1,1,1,1) _Glow("Glow (nits)",Float)=0 _Soft("Soft edge (m)",Float)=.12 _Solid("Solid",Range(0,1))=0 _Near("Near fade (m)",Float)=.35 }
  SubShader { PackageRequirements { "com.unity.render-pipelines.high-definition" } Tags { "RenderPipeline"="HDRenderPipeline" "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
    Pass { Name "ForwardOnly" Tags { "LightMode"="ForwardOnly" } Blend One OneMinusSrcAlpha, Zero OneMinusSrcAlpha ZWrite Off Cull Off ColorMask RGBA 0 ColorMask 0 1
      HLSLPROGRAM
      #pragma target 4.5
      #pragma only_renderers d3d11 vulkan metal
      #pragma vertex vert
      #pragma fragment frag
      #define PUNCTUAL_SHADOW_LOW
      #define DIRECTIONAL_SHADOW_LOW
      #define AREA_SHADOW_LOW
      #define SHADOW_AUTO_FLIP_NORMAL 0
      #define SHADOW_DATA_NOT_GUARANTEED_SCALAR
      #define LIGHTLOOP_DISABLE_TILE_AND_CLUSTER
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Filtering.hlsl"
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/EntityLighting.hlsl"
      #include "Packages/com.unity.render-pipelines.high-definition/Runtime/Material/Builtin/BuiltinData.hlsl"
      #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/CommonLighting.hlsl"
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/CommonShadow.hlsl"
      #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Sampling/Sampling.hlsl"
      #include "Packages/com.unity.render-pipelines.high-definition/Runtime/Lighting/LightLoop/HDShadow.hlsl"
      TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); float4 _Tint; float _Glow,_Soft,_Solid,_Near;
      struct A { float3 p:POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 h:SV_POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
      V vert(A i){ V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.w=TransformObjectToWorld(i.p); o.h=TransformWorldToHClip(o.w); o.c=i.c; o.uv=i.uv; return o; }
      float4 frag(V i):SV_Target0 { UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i); float4 t=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv); float a=t.a*i.c.a*_Tint.a; float z=LinearEyeDepth(LoadCameraDepth(i.h.xy),_ZBufferParams); if(_Soft>0) a*=saturate((z-i.h.w)/_Soft); a*=saturate((i.h.w-.08)/_Near); clip(a-.002); float ex=GetCurrentExposureMultiplier(); float3 al=t.rgb*i.c.rgb*_Tint.rgb;
        if(_Glow>0) return float4(al*(_Glow*ex*a),0);
        float3 v=normalize(i.w),L=0; if(_DirectionalShadowIndex>=0){ DirectionalLightData d=_DirectionalLightDatas[_DirectionalShadowIndex]; HDShadowContext sc=InitShadowContext(); float s=GetDirectionalShadowAttenuation(sc,i.h.xy,i.w,-d.forward,d.shadowIndex,-d.forward); float m=saturate(dot(v,-d.forward)); L=d.color*(s*lerp(.21+.34*m*m*m*m,.27,_Solid)); }
        float3 am=.5*(SampleSH9(_AmbientProbeData,float3(0,1,0))+SampleSH9(_AmbientProbeData,-v)); L+=max(0,am)*.8; return float4(al*L*(ex*a*(1-.22*a*(1-_Solid))),a); }
      ENDHLSL } }
  SubShader { PackageRequirements { "com.unity.render-pipelines.universal" } Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
    Pass { Name "Forward" Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Off
      HLSLPROGRAM
      #pragma vertex vert
      #pragma fragment frag
      #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
      #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
      TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex); CBUFFER_START(UnityPerMaterial) float4 _MainTex_ST,_Tint; float _Glow,_Soft,_Solid,_Near; CBUFFER_END
      struct A { float3 p:POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; }; struct V { float4 h:SV_POSITION; float4 c:COLOR; float2 uv:TEXCOORD0; float3 w:TEXCOORD1; };
      V vert(A i){ V o; o.w=TransformObjectToWorld(i.p); o.h=TransformWorldToHClip(o.w); o.c=i.c; o.uv=i.uv; return o; }
      half4 frag(V i):SV_Target { float4 t=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv); float a=t.a*i.c.a*_Tint.a*saturate((i.h.w-.08)/_Near); float3 al=t.rgb*i.c.rgb*_Tint.rgb; if(_Glow>0) return half4(al*(_Glow/9000*a),0);
        Light d=GetMainLight(TransformWorldToShadowCoord(i.w)); float3 v=normalize(i.w-_WorldSpaceCameraPos); float m=saturate(dot(v,d.direction)); float3 L=d.color*d.shadowAttenuation*lerp(.62+1.0*m*m*m*m,.85,_Solid)+SampleSH(float3(0,1,0))*.8; return half4(al*L*a*(1-.22*a*(1-_Solid)),a); }
      ENDHLSL } }
}
