// Renderer, materials and the post chain (camera motion blur + depth of field, bloom, anamorphic streak, grade).
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
export const BLUE = new THREE.Color(0x1f7bff);
export const W = innerWidth, H = innerHeight;
export function makeRenderer() {
  const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  r.setSize(W, H, false); r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.outputColorSpace = THREE.LinearSRGBColorSpace;
  document.body.append(r.domElement); return r;
}
// studio of strip lights, the only thing the metal reflects
export function makeEnv(r) {
  const s = new THREE.Scene(); s.background = new THREE.Color(0x010204);
  const strip = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  strip(0, 9, 3, 16, 2.2, 0xe9f1ff, 9); strip(-9, 3, 5, 1.2, 9, 0xffffff, 7); strip(9, 2, 4, 1.6, 9, 0xbcd4ff, 5);
  strip(4, 5, 9, 5, .5, 0xffffff, 8); strip(-4, -3, 9, 9, .7, 0x2f7bff, 3.2); strip(0, 1.5, 11, 14, .35, 0xffffff, 5); strip(0, -8, 2, 14, 2, 0x16407f, 1.2);
  const p = new THREE.PMREMGenerator(r), t = p.fromScene(s, .015).texture; return t;
}
export async function loadFont(url) { const j = await new TTFLoader().loadAsync(url); return new Font(j); }
// one mesh per letter, so letters can be animated. Returns group with .letters, .width
export function text3D(font, str, size, mat, { depth = .22, track = .04, bevel = .022, puff = 0 } = {}) {
  const g = new THREE.Group(); g.letters = []; let x = 0; const k = size / font.data.resolution;
  for (const ch of str) {
    const gl = font.data.glyphs[ch] || font.data.glyphs['?']; const adv = gl.ha * k;
    if (ch !== ' ') {
      const geo = new TextGeometry(ch, { font, size, depth: depth * size, curveSegments: 10, bevelEnabled: true, bevelThickness: bevel * size, bevelSize: bevel * size * .7, bevelSegments: 3, ...(puff ? { bevelThickness: puff * size, bevelSize: puff * size * .42, bevelOffset: -puff * size * .3, bevelSegments: 7 } : {}) });
      const m = new THREE.Mesh(geo, mat); m.position.x = x; m.userData = { x, ch }; g.add(m); g.letters.push(m);
    }
    x += adv + track * size;
  }
  g.width = x - track * size; g.letters.forEach(m => { m.userData.x -= g.width / 2; m.position.x = m.userData.x; }); return g;
}
// brushed silver, revealed by a light front that travels in world x
export function metal(env, { rough = .2 } = {}) {
  const m = new THREE.MeshStandardMaterial({ color: 0xc9d0da, metalness: 1, roughness: rough, envMap: env, envMapIntensity: 1 });
  m.u = { uSize: { value: 1 }, uFront: { value: 99 }, uLit: { value: 1 }, uSweep: { value: -99 }, uSweepK: { value: 0 } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, m.u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;varying float vLY;').replace('#include <project_vertex>', '#include <project_vertex>\nvLY=transformed.y;vWP=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;varying float vLY;uniform float uSize,uFront,uLit,uSweep,uSweepK;')
      .replace('#include <opaque_fragment>', `
        float d=uFront-vWP.x; float on=smoothstep(-.3,1.4,d);
        float edge=exp(-d*d*2.2);
        float cy=clamp(vLY/(uSize*.72),0.,1.);float fr=smoothstep(.7,.95,abs(vNormal.z));
        float ch=mix(1.5,.95,smoothstep(0.,.46,1.-cy));ch=mix(ch,.34,smoothstep(.46,.50,1.-cy));ch=mix(ch,1.25,smoothstep(.50,1.,1.-cy));
        outgoingLight*=mix(1.,ch,fr);outgoingLight+=vec3(.012,.05,.16)*fr*(1.-cy)*uLit;
        outgoingLight*=mix(.0,1.,on)*uLit; outgoingLight+=vec3(.05,.3,1.)*edge*.5*pow(1.-abs(dot(normal,normalize(vViewPosition))),1.);
        float sd=(vWP.x+vWP.y*.45-uSweep); outgoingLight+=(outgoingLight*2.6+vec3(.10,.14,.2))*exp(-sd*sd*3.5)*uSweepK;
        #include <opaque_fragment>`);
  }; return m;
}
// liquid chrome: reflections ripple because the normal is pushed around by slow noise
export const LT = { value: 0 };
const NZ = `vec3 lq(vec3 p,float t){return vec3(sin(p.y*1.7+t+sin(p.x*1.1-t*.6)*1.6)+.5*sin(p.x*3.1-t*1.3+p.z),sin(p.x*1.5-t*.8+sin(p.y*1.9+t*.5)*1.5)+.5*sin(p.y*3.7+t+p.x*1.2),sin(p.x*1.3+p.y*1.2+t*.7));}`;
export function liquid(env, { amp = .16, freq = 1, rough = .04, color = 0xe4e9f2, em = 0x000000, blob = 0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ color, metalness: 1, roughness: rough, envMap: env, envMapIntensity: 1.25, emissive: em });
  m.u = { uAmp: { value: amp }, uFreq: { value: freq }, uT: LT, uLit: { value: 1 }, uSw: { value: -99 }, uBlob: { value: blob } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, m.u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
varying vec3 vWP;uniform float uT,uBlob;${NZ}
float hh(vec3 n){return dot(lq(n*1.35,uT*.9),vec3(.10,.09,.12))+.05*sin(n.x*5.+n.y*4.+uT*1.7);}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
if(uBlob>0.){vec3 n0=normalize(position);vec3 tx=normalize(cross(n0,vec3(.31,.9,.2)));vec3 ty=cross(n0,tx);float e=.02;
vec3 p0=n0*(1.+uBlob*hh(n0)),p1=normalize(n0+tx*e),p2=normalize(n0+ty*e);p1*=1.+uBlob*hh(p1);p2*=1.+uBlob*hh(p2);objectNormal=normalize(cross(p1-p0,p2-p0));}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
if(uBlob>0.){vec3 n0=normalize(position);transformed=n0*length(position)*(1.+uBlob*hh(n0));}`)
      .replace('#include <project_vertex>', `#include <project_vertex>
vec4 wp4=vec4(transformed,1.);
#ifdef USE_INSTANCING
wp4=instanceMatrix*wp4;
#endif
vWP=(modelMatrix*wp4).xyz;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP;uniform float uAmp,uFreq,uT,uLit,uSw;${NZ}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
normal=normalize(normal+uAmp*lq(vWP*uFreq,uT));`)
      .replace('#include <opaque_fragment>', `float sd=vWP.x+vWP.y*.5-uSw;outgoingLight=outgoingLight*uLit+(outgoingLight*2.+.12)*exp(-sd*sd*1.6);
#include <opaque_fragment>`); };
  return m;
}
export function makeEnv2(r) { // high-contrast studio: black with hard white and blue shapes
  const s = new THREE.Scene(); s.background = new THREE.Color(0x000103);
  s.add(new THREE.Mesh(new THREE.SphereGeometry(30, 48, 32), new THREE.ShaderMaterial({ side: 1, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){float y=p.y;vec3 c=mix(vec3(.30,.36,.46),vec3(1.05,1.12,1.25),smoothstep(.05,.75,y));c=mix(c,vec3(.012,.018,.035),smoothstep(.10,-.04,y));c=mix(c,vec3(.10,.20,.52),smoothstep(-.12,-.75,y));c*=.75+.35*sin(atan(p.x,p.z)*3.+1.);gl_FragColor=vec4(c,1.);}' })));
  const R = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  R(0, 9, 2, 14, 3, 0xffffff, 3); R(-8, 4, 6, 1.4, 7, 0xffffff, 2.8); R(8, 3, 6, 1, 9, 0xdbe8ff, 2.8); R(3, 1.5, 10, 6, .5, 0xffffff, 2.6); R(-4, -1, 10, 7, .5, 0x2a78ff, 3.5); R(6, -5, 6, 6, 2, 0x0f4dff, 4); R(-7, -5, 3, 6, 2.4, 0x1238b0, 3); R(-2, 5, 9, 8, .4, 0xffffff, 3); R(0, -9, 0, 12, 4, 0x16377e, 1.4); R(9, 0, -4, 3, 8, 0x3d8bff, 4); R(-9, 0, -4, 2, 8, 0xffffff, 3);
  return new THREE.PMREMGenerator(r).fromScene(s, .02).texture; }
export function panelMat(tex) {
  return new THREE.ShaderMaterial({
    transparent: true, uniforms: { map: { value: tex }, uA: { value: 1 }, uDim: { value: 1 }, uSheen: { value: -2 }, uSheenK: { value: .05 }, uGain: { value: 1 } },
    vertexShader: `varying vec2 vUv;varying vec3 vN,vV;void main(){vUv=uv;vec4 p=modelViewMatrix*vec4(position,1.);vN=normalMatrix*normal;vV=-p.xyz;gl_Position=projectionMatrix*p;}`,
    fragmentShader: `varying vec2 vUv;varying vec3 vN,vV;uniform sampler2D map;uniform float uA,uDim,uSheen,uSheenK,uGain;
      void main(){vec4 c=texture2D(map,vUv,-.6);if(c.a*uA<.012)discard;
      float f=1.-abs(dot(normalize(vN),normalize(vV)));float s=vUv.x+vUv.y*.35-uSheen;
      vec3 col=c.rgb*uGain*uDim+vec3(.75,.86,1.)*(exp(-s*s*22.)*uSheenK+pow(f,3.)*.035);
      gl_FragColor=vec4(col,c.a*uA);}`
  });
}
export function canvasTex(w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: false });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return { c, g, t };
}
const VS = `varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export function makePost(r) {
  const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...o });
  const main = rt(W, H, { samples: 4, depthBuffer: true, depthTexture: new THREE.DepthTexture(W, H, THREE.FloatType) }), a = rt(W, H);
  const b1 = rt(W >> 2, H >> 2), b2 = rt(W >> 2, H >> 2), c1 = rt(W >> 3, H >> 3), c2 = rt(W >> 3, H >> 3), s1 = rt(W >> 3, H >> 3), s2 = rt(W >> 3, H >> 3);
  const q = (fs, u) => new FullScreenQuad(new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false }));
  const mb = q(`varying vec2 vUv;uniform sampler2D tC,tD;uniform mat4 iVP,pVP;uniform float focus,aper,near,far,maxC;uniform vec2 res;
    float lin(float d){float z=d*2.-1.;return 2.*near*far/(far+near-z*(far-near));}
    float coc(float d){return clamp(aper*abs(1./focus-1./lin(d))*focus,0.,maxC);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
    void main(){float d=texture2D(tD,vUv).x;vec4 w=iVP*vec4(vUv*2.-1.,min(d,.99999)*2.-1.,1.);w/=w.w;vec4 p=pVP*w;vec2 v=(vUv-(p.xy/p.w*.5+.5));
      float vl=length(v*res);if(vl>150.)v*=150./vl;vl=min(vl,150.);float c=coc(d);float j=h(gl_FragCoord.xy);
      if(vl<.8&&c<.7){gl_FragColor=texture2D(tC,vUv);return;}
      vec3 s=vec3(0.);float ws=0.;const int N=22;
      for(int i=0;i<N;i++){float f=(float(i)+j)/float(N);float an=float(i)*2.39996+j*1.5;float rr=sqrt(f);
        vec2 o=vec2(cos(an),sin(an))*rr*c/res+v*(fract(float(i)*.618+j)-.5);
        vec2 uv=vUv+o;float sc=coc(texture2D(tD,uv).x);float wt=smoothstep(rr*c-2.,rr*c+1.,max(sc,vl))+.04;
        s+=min(texture2D(tC,uv).rgb,vec3(6.))*wt;ws+=wt;}
      gl_FragColor=vec4(s/ws,1.);}`,
    { tC: { value: main.texture }, tD: { value: main.depthTexture }, iVP: { value: new THREE.Matrix4 }, pVP: { value: new THREE.Matrix4 }, focus: { value: 10 }, aper: { value: 0 }, maxC: { value: 22 }, near: { value: .05 }, far: { value: 120 }, res: { value: new THREE.Vector2(W, H) } });
  const br = q(`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;void main(){vec3 s=vec3(0.);for(int x=0;x<2;x++)for(int y=0;y<2;y++){vec3 c=min(texture2D(t,vUv+(vec2(x,y)-.5)*px*2.).rgb,vec3(8.));float l=max(c.r,max(c.g,c.b));s+=c*smoothstep(.8,2.2,l);}gl_FragColor=vec4(s*.25,1.);}`, { t: { value: a.texture }, px: { value: new THREE.Vector2(1 / W, 1 / H) } });
  const bl = q(`varying vec2 vUv;uniform sampler2D t;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-8;i<=8;i++){float f=float(i);float g=exp(-f*f/24.);s+=texture2D(t,vUv+d*f).rgb*g;w+=g;}gl_FragColor=vec4(s/w,1.);}`, { t: { value: null }, d: { value: new THREE.Vector2 } });
  const fin = q(`varying vec2 vUv;uniform sampler2D t,tb,tc,ts,tv,tH;uniform float hud,vig;uniform vec3 lift,gain;uniform float sat,con;uniform float bloom,streak,fade,ca,flash,seed;
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
    vec3 sh(vec3 x){vec3 k=vec3(.86);return mix(x,k+(1.-k)*(1.-exp(-(x-k)/(1.-k))),step(k,x));}
    void main(){vec2 c=vUv-.5;float r2=dot(c,c);vec2 o=c*r2*ca;
      vec3 x=vec3(texture2D(t,vUv+o).r,texture2D(t,vUv).g,texture2D(t,vUv-o).b);
      x+=texture2D(tb,vUv).rgb*bloom+texture2D(tc,vUv).rgb*bloom*1.1+texture2D(ts,vUv).rgb*vec3(.25,.55,1.)*streak+texture2D(tv,vUv).rgb;
      x+=vec3(.9,.95,1.)*flash*exp(-r2*5.);
      x*=1.-smoothstep(.10,.60,r2)*vig; x=sh(x*fade);vec4 hu=texture2D(tH,vUv);x=mix(x,hu.rgb,hu.a*hud*fade); x=mix(12.92*x,1.055*pow(max(x,0.),vec3(1./2.4))-.055,step(.0031308,x));
      gl_FragColor=vec4(x+(h(gl_FragCoord.xy)-.5)*(1.6/255.),1.);}`,
    { t: { value: a.texture }, tb: { value: b1.texture }, tc: { value: c1.texture }, ts: { value: s1.texture }, tv: { value: null }, tH: { value: null }, hud: { value: 1 }, vig: { value: .5 }, lift: { value: new THREE.Vector3(.0008, .0022, .0065) }, gain: { value: new THREE.Vector3(1.0, 1.0, 1.04) }, sat: { value: 1.12 }, con: { value: 1.07 }, bloom: { value: .5 }, streak: { value: .3 }, fade: { value: 1 }, ca: { value: .006 }, flash: { value: 0 }, seed: { value: 0 } });
  const v1 = rt(W >> 2, H >> 2), v2 = rt(W >> 2, H >> 2);
  // volumetric light: march from each pixel towards the light; anything solid in between blocks it
  const vol = q(`varying vec2 vUv;uniform sampler2D tD;uniform vec2 L;uniform vec3 col;uniform float k,size,asp,time;
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h(vec2(i,3.)),h(vec2(i+1.,3.)),f);}
    void main(){if(k<.001){gl_FragColor=vec4(0.);return;}vec2 d=L-vUv;float j=h(gl_FragCoord.xy),s=0.,w=1.,ws=0.;
      for(int i=0;i<44;i++){vec2 u=vUv+d*(float(i)+j)/44.*.96;float o=1.;if(u.x>0.&&u.y>0.&&u.x<1.&&u.y<1.)o=step(.99995,texture2D(tD,u).x);vec2 e=(u-L)*vec2(asp,1.);s+=o*exp(-dot(e,e)/(size*size))*w;ws+=w;w*=.972;}
      vec2 a=(vUv-L)*vec2(asp,1.);float an=atan(a.y,a.x),sm=.55+.45*n1(an*7.+time*.35)+.35*n1(an*19.-time*.5);
      gl_FragColor=vec4(col*k*sm*pow(s/ws,2.3),1.);}`, { tD: { value: main.depthTexture }, L: { value: new THREE.Vector2 }, col: { value: new THREE.Vector3(.13, .38, 1.) }, k: { value: 0 }, size: { value: .5 }, asp: { value: W / H }, time: { value: 0 } });
  const blur = (src, tmp, dst, dx, dy) => { const u = bl.material.uniforms; u.t.value = src.texture; u.d.value.set(dx, 0); r.setRenderTarget(tmp); bl.render(r); u.t.value = tmp.texture; u.d.value.set(0, dy); r.setRenderTarget(dst); bl.render(r); };
  return {
    u: { vol: vol.material.uniforms, mb: mb.material.uniforms, fin: fin.material.uniforms },
    render(scene, cam, prevVP) {
      r.setRenderTarget(main); r.clear(); r.render(scene, cam);
      const m = mb.material.uniforms; m.iVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).invert(); m.pVP.value.copy(prevVP); m.near.value = cam.near; m.far.value = cam.far;
      r.setRenderTarget(a); mb.render(r); r.setRenderTarget(b2); br.render(r);
      blur(b2, c2.width ? b1 : b1, b2, 1 / b1.width, 1 / b1.height); // tight glow ends in b2
      blur(b2, c2, c1, 2.2 / c1.width, 2.2 / c1.height); blur(b2, s2, s1, 5.5 / s1.width, .35 / s1.height);
      r.setRenderTarget(v1); vol.render(r); blur(v1, v2, v1, .9 / v1.width, .9 / v1.height); fin.material.uniforms.tv.value = v1.texture;
      fin.material.uniforms.tb.value = b2.texture; r.setRenderTarget(null); fin.render(r);
    }
  };
}

// ---- GPU particles: a drifting volume of motes, and one-shot sparks
const seeds = (n, s) => { let a = s; const R = () => (a = (a * 16807) % 2147483647) / 2147483647, f = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) f[i] = R(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('sd', new THREE.BufferAttribute(f, 4)); return g; };
const PFS = `varying float a;varying vec3 vc;void main(){float d=length(gl_PointCoord-.5)*2.;float k=exp(-d*d*9.)+.22*smoothstep(1.,.75,d);gl_FragColor=vec4(vc*a*k,1.);}`;
const pmat = (vs, u) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: u, fragmentShader: PFS, vertexShader: `attribute vec4 sd;uniform float t,k,px;varying float a;varying vec3 vc;${vs}` });
export function motes(n, box, vel, { size = .05, color = 0x9cc4ff, k = 1, seed = 7 } = {}) {
  const p = new THREE.Points(seeds(n, seed), pmat(`uniform vec3 box,vel,col;void main(){vec3 q=(fract(sd.xyz+vel*t/box*(.5+sd.w))-.5)*box;q+=.25*vec3(sin(t*.9+sd.y*40.),cos(t*.7+sd.x*40.),sin(t*.8+sd.z*40.));vec4 m=modelViewMatrix*vec4(q,1.);float z=-m.z;
    gl_PointSize=clamp(px*${size.toFixed(3)}*(.4+1.6*sd.w*sd.w)/z,1.2,70.);a=k*(.35+.65*pow(.5+.5*sin(t*(1.+3.*sd.y)+sd.x*30.),3.))*smoothstep(.4,2.,z);vc=mix(col,vec3(1.),step(.85,sd.y)*.7);gl_Position=projectionMatrix*m;}`,
    { t: LT, k: { value: k }, px: { value: H }, box: { value: new THREE.Vector3(...box) }, vel: { value: new THREE.Vector3(...vel) }, col: { value: new THREE.Color(color) } })); p.frustumCulled = false; return p; }
export function sparks(n, { speed = 9, up = 0, grav = 0, size = .05, seed = 11 } = {}) {
  const u = { t: { value: -1 }, k: { value: 1 }, px: { value: H } }, p = new THREE.Points(seeds(n, seed), pmat(`void main(){float th=sd.x*6.2832,c=sd.y*2.-1.,s=sqrt(1.-c*c);vec3 d=vec3(cos(th)*s,sin(th)*s,c);d.y=mix(d.y,abs(d.y),${up.toFixed(2)});float e=1.-exp(-t*2.6);
    vec3 q=d*(.15+pow(sd.z,.6))*${speed.toFixed(2)}*e;q.y-=${grav.toFixed(2)}*t*t;q+=.3*sin(vec3(t*2.)+sd.xyz*30.)*t;vec4 m=modelViewMatrix*vec4(q,1.);gl_PointSize=clamp(px*${size.toFixed(3)}*(.35+1.5*sd.w*sd.w)/-m.z,1.2,60.);
    a=k*smoothstep(0.,.03,t)*exp(-t*(1.+2.2*sd.w))*3.;vc=mix(vec3(.25,.55,1.),vec3(1.),sd.y);gl_Position=projectionMatrix*m;}`, u)); p.frustumCulled = false; p.u = u; p.at = a => { p.visible = a >= 0 && a < 4; u.t.value = a; }; return p; }
export function spot(p, pos, look, { color = 0xcfe0ff, k = 900, angle = .6, size = 2048, far = 60, pen = .6 } = {}) { const l = new THREE.SpotLight(color, k, 0, angle, pen, 2); l.position.set(...pos); l.target.position.set(...look); l.castShadow = true; l.shadow.mapSize.set(size, size); l.shadow.camera.near = 1; l.shadow.camera.far = far; l.shadow.bias = -.0006; l.shadow.normalBias = .02; l.shadow.radius = 3; p.add(l, l.target); return l; }
// a surface that only shows light falling on it, with shadows cut out
export function litPlane(w, h, color = 0x5f7090, rough = .55) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); m.receiveShadow = true; return m; }

export function studio(r, light = false) { // neutral softboxes; the only colour is one thin blue strip
  const s = new THREE.Scene(); s.background = new THREE.Color(light ? 0xb9bec8 : 0x020203); const R = (x, y, z, w, h, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  R(0, 10, 1, 12, 5, 0xffffff, 5); R(-10, 2, 3, 2.2, 12, 0xffffff, 5); R(10, 3, 1, 1.2, 12, 0xffffff, 6); R(4, 6, 9, 7, 2, 0xffffff, 1.6); R(-6, -3, 9, 6, .4, 0x2f7dff, 3); R(0, -10, 0, 14, 6, 0x8f98a8, .35); R(0, 3, -11, 16, 1.2, 0xffffff, 3);
  return new THREE.PMREMGenerator(r).fromScene(s, .03).texture; }
export function rrShape(w, h, r) { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, 1.5 * Math.PI); return s; }
export function rrPlane(w, h, r) { const g = new THREE.ShapeGeometry(rrShape(w, h, r), 24), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) u.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5); return g; }
export function slab(w, h, r, d, b = .04) { const g = new THREE.ExtrudeGeometry(rrShape(w - 2 * b, h - 2 * b, r - b), { depth: d - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 6, curveSegments: 28 }); g.translate(0, 0, -d / 2); return g; }
