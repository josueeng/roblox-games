#include "shared.h"
typedef float<3> vec3; typedef float<2> vec2; typedef float<4> vec4;
struct Tex { uniform unsigned int32 * uniform data[MAXLOD]; uniform int w[MAXLOD]; uniform int h[MAXLOD]; uniform int levels; };
struct Ctx {
  const uniform Scene * uniform S;
  const uniform Agent * uniform agents; const uniform Slab * uniform slabs; const uniform Quad * uniform quads;
  const uniform Glass * uniform glass; const uniform Light * uniform lights; const uniform Beam * uniform beams;
  const uniform Fan * uniform fans; const uniform Blob * uniform blobs; const uniform Cap * uniform caps; const uniform Tex * uniform tex;
  const uniform float * uniform spec;   // 256*3
  const uniform float * uniform fanlut; // 16*512*3
};
struct Lists { const uniform int * uniform ag; uniform int nAg; const uniform int * uniform sl; uniform int nSl; const uniform int * uniform qd; uniform int nQd; const uniform int * uniform cp; uniform int nCp; };

static inline float en(float x){ return exp(-clamp(x,0.0f,32.0f)); }
static inline float sq0(float x){ return sqrt(max(x,1e-18f)); }
static inline float dot(vec3 a, vec3 b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
static inline uniform float dot(uniform vec3 a, uniform vec3 b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
static inline vec3 cross(vec3 a, vec3 b){ vec3 r={a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; return r; }
static inline float len(vec3 a){ return sq0(dot(a,a)); }
static inline vec3 nrm(vec3 a){ return a*(1.0f/sq0(dot(a,a)+1e-20f)); }
static inline vec3 refl(vec3 d, vec3 n){ return d-n*(2.0f*dot(d,n)); }
static inline float sat(float x){ return clamp(x,0.0f,1.0f); }
static inline float sstep(float a,float b,float x){ float t=sat((x-a)/(b-a)); return t*t*(3.0f-2.0f*t); }
static inline float mixf(float a,float b,float t){ return a+(b-a)*t; }
static inline vec3 mix3(vec3 a,vec3 b,float t){ return a+(b-a)*t; }
static inline uniform vec3 V3(const uniform float * uniform a){ uniform vec3 r={a[0],a[1],a[2]}; return r; }
static inline vec3 mk(float x,float y,float z){ vec3 r={x,y,z}; return r; }

static inline unsigned int hash(unsigned int x){ x^=x>>16; x*=0x7feb352dU; x^=x>>15; x*=0x846ca68bU; x^=x>>16; return x; }
static inline float u01(unsigned int h){ return (h>>8)*(1.0f/16777216.0f); }

// ---------- texturas RGBA8 (sRGB, premultiplicadas em linear) ----------
static inline float s2l(float c){ return c*(c*(c*0.305306011f+0.682171111f)+0.012522878f); }
static inline vec4 dec(unsigned int32 p){
  const uniform float k=1.0f/255.0f;
  vec4 r={ s2l((float)(int)(p&255)*k), s2l((float)(int)((p>>8)&255)*k), s2l((float)(int)((p>>16)&255)*k), (float)(int)(p>>24)*k }; return r; }
static inline vec4 texS(const uniform Tex * uniform T, uniform int lod, float u, float v){
  uniform int L=clamp(lod,0,T->levels-1); uniform int w=T->w[L], h=T->h[L];
  const uniform unsigned int32 * uniform D=T->data[L];
  float x=clamp(u*w-0.5f,0.0f,(uniform float)(w-1)), y=clamp(v*h-0.5f,0.0f,(uniform float)(h-1));
  int xi=(int)x, yi=(int)y; float fx=x-xi, fy=y-yi; int x1=min(xi+1,w-1), y1=min(yi+1,h-1);
  #pragma ignore warning(perf)
  unsigned int32 a=D[yi*w+xi], b=D[yi*w+x1], c=D[y1*w+xi], d=D[y1*w+x1];
  vec4 A=dec(a),B=dec(b),C=dec(c),E=dec(d);
  return (A*(1-fx)+B*fx)*(1-fy)+(C*(1-fx)+E*fx)*fy; }
static inline float texA(const uniform Tex * uniform T, uniform int lod, float u, float v){
  uniform int L=clamp(lod,0,T->levels-1); uniform int w=T->w[L], h=T->h[L];
  const uniform unsigned int32 * uniform D=T->data[L];
  float x=clamp(u*w-0.5f,0.0f,(uniform float)(w-1)), y=clamp(v*h-0.5f,0.0f,(uniform float)(h-1));
  int xi=(int)x, yi=(int)y; float fx=x-xi, fy=y-yi; int x1=min(xi+1,w-1), y1=min(yi+1,h-1);
  #pragma ignore warning(perf)
  unsigned int32 a=D[yi*w+xi], b=D[yi*w+x1], c=D[y1*w+xi], d=D[y1*w+x1];
  const uniform float k=1.0f/255.0f;
  return (((float)(int)(a>>24)*(1-fx)+(float)(int)(b>>24)*fx)*(1-fy)+((float)(int)(c>>24)*(1-fx)+(float)(int)(d>>24)*fx)*fy)*k; }
static inline vec3 specW(const uniform Ctx &C, float s){
  float x=clamp(s*255.0f,0.0f,254.99f); int i=(int)x; float f=x-i;
  #pragma ignore warning(perf)
  vec3 a={C.spec[i*3],C.spec[i*3+1],C.spec[i*3+2]};
  #pragma ignore warning(perf)
  vec3 b={C.spec[i*3+3],C.spec[i*3+4],C.spec[i*3+5]};
  return a*(1-f)+b*f; }

// ---------- agente (prisminha com capacete) ----------
static inline float sdTri(float px,float py,uniform float r){
  const uniform float k=1.7320508f; px=abs(px)-r; py=py+r/k;
  bool c=px+k*py>0; float qx=select(c,(px-k*py)*0.5f,px); float qy=select(c,(-k*px-py)*0.5f,py);
  qx-=clamp(qx,-2.0f*r,0.0f); float l=sq0(qx*qx+qy*qy); return select(qy>0,-l,l); }
struct ALoc { vec3 q; vec3 l; float dBody; float dHat; float dHand; };
static inline float agentMap(const uniform Agent * uniform a, vec3 p, ALoc &o){
  uniform float is=1.0f/a->size;
  vec3 w=(p-V3(a->pos))*is;
  vec3 l={a->R[0]*w.x+a->R[3]*w.y+a->R[6]*w.z, a->R[1]*w.x+a->R[4]*w.y+a->R[7]*w.z, a->R[2]*w.x+a->R[5]*w.y+a->R[8]*w.z};
  float hs=a->hS;
  float dh=min(len(l-V3(a->hL)),len(l-V3(a->hR)))-0.088f*hs;
  if (hs<=0.01f) dh=1e3f;
  vec3 q=l; q.x=(q.x-a->bend[0]*l.y)*(1.0f/a->sq[0]); q.z=(q.z-a->bend[1]*l.y)*(1.0f/a->sq[2]); q.y=q.y*(1.0f/a->sq[1]);
  uniform float ms=min(a->sq[0],min(a->sq[1],a->sq[2]));
  float d2=sdTri(q.x,q.y-0.373f,0.3f); float dz=abs(q.z)-0.055f;
  float mx=max(d2,0.0f), mz=max(dz,0.0f);
  float body=sq0(mx*mx+mz*mz)+min(max(d2,dz),0.0f)-0.2f;
  float hat=1e3f;
  if (a->hat>0.02f){
    uniform float hz=a->hat; vec3 h=q; h.y-=0.76f+ (1.0f-hz)*0.55f; 
    uniform float ct=cos(a->hatTilt[0]), st=sin(a->hatTilt[0]), cu=cos(a->hatTilt[1]), su=sin(a->hatTilt[1]);
    float hx=ct*h.x+st*h.y, hy=-st*h.x+ct*h.y; float hz2=cu*h.z+su*hy, hy2=-su*h.z+cu*hy;
    h.x=hx; h.y=hy2; h.z=hz2;
    float r=sq0(h.x*h.x+h.z*h.z*0.86f);
    vec3 dc=h; dc.y=dc.y*0.96f+0.045f;
    float dome=max(len(dc)-0.262f,-(h.y-0.0f));
    float rr=sq0(dc.y*dc.y+h.z*h.z); float ridge=max(max(abs(h.x)-0.042f,rr-0.288f),-(h.y-0.0f))-0.006f;
    float bz=h.z-0.045f; float br=sq0(h.x*h.x+bz*bz*0.82f)-0.325f; float by=abs(h.y-0.004f)-0.006f;
    float bx=max(br,0.0f), bb=max(by,0.0f); float brim=sq0(bx*bx+bb*bb)+min(max(br,by),0.0f)-0.016f;
    hat=min(min(dome,ridge),brim);
  }
  o.q=q; o.l=l; o.dBody=body*ms; o.dHat=hat*ms; o.dHand=dh;
  return min(min(body,hat)*ms,dh)*a->size; }
static inline bool sph(vec3 o,vec3 d,uniform vec3 c,uniform float r,float &t0,float &t1){
  vec3 oc=o-c; float b=dot(oc,d); float cc=dot(oc,oc)-r*r; float h=b*b-cc; if (h<0) return false; h=sq0(h); t0=-b-h; t1=-b+h; return true; }

struct Hit { float t; int kind; int id; vec3 n; };  // 0 nada 1 chao 2 bloco 3 agente
static inline void hitAgent(const uniform Agent * uniform a, uniform int id, vec3 o, vec3 d, Hit &h){
  float t0,t1; if (!sph(o,d,V3(a->ctr),a->bound,t0,t1)) return;
  t0=max(t0,0.0f); t1=min(t1,h.t); if (t0>=t1) return;
  uniform float sh=abs(a->bend[0])+abs(a->bend[1]); uniform float k=0.92f/(1.0f+0.8f*sh); uniform float eps=0.0007f*a->size;
  float t=t0; bool hit=false; ALoc L;
  for (uniform int i=0;i<56;i++){
    float m=agentMap(a,o+d*t,L);
    if (m<eps){ hit=true; break; }
    t+=m*k; if (t>t1) break;
  }
  if (hit && t<h.t){ h.t=t; h.kind=3; h.id=id; }
}
static inline vec3 agentN(const uniform Agent * uniform a, vec3 p){
  uniform float e=0.0022f*a->size; ALoc L;
  const uniform vec3 k1={1,-1,-1},k2={-1,-1,1},k3={-1,1,-1},k4={1,1,1};
  vec3 n=k1*agentMap(a,p+k1*e,L)+k2*agentMap(a,p+k2*e,L)+k3*agentMap(a,p+k3*e,L)+k4*agentMap(a,p+k4*e,L);
  return nrm(n); }

// ---------- blocos arredondados (celular, pecas do site, placa) ----------
static inline float slabMap(const uniform Slab * uniform s, vec3 l){
  float dx=abs(l.x)-(s->hx-s->rc), dy=abs(l.y)-(s->hy-s->rc);
  float mx=max(dx,0.0f),my=max(dy,0.0f); float d2=sq0(mx*mx+my*my)+min(max(dx,dy),0.0f)-s->rc;
  float w1=d2+s->rb, w2=abs(l.z)-(s->hz-s->rb); float a=max(w1,0.0f),b=max(w2,0.0f);
  return min(max(w1,w2),0.0f)+sq0(a*a+b*b)-s->rb; }
static inline vec3 toL(const uniform float * uniform R, vec3 w){ vec3 l={R[0]*w.x+R[3]*w.y+R[6]*w.z,R[1]*w.x+R[4]*w.y+R[7]*w.z,R[2]*w.x+R[5]*w.y+R[8]*w.z}; return l; }
static inline vec3 toW(const uniform float * uniform R, vec3 l){ vec3 w={R[0]*l.x+R[1]*l.y+R[2]*l.z,R[3]*l.x+R[4]*l.y+R[5]*l.z,R[6]*l.x+R[7]*l.y+R[8]*l.z}; return w; }
static inline void hitSlab(const uniform Slab * uniform s, uniform int id, vec3 o, vec3 d, Hit &h){
  vec3 lo=toL(s->R,o-V3(s->pos)), ld=toL(s->R,d);
  vec3 inv={1.0f/select(abs(ld.x)<1e-7f,1e-7f,ld.x),1.0f/select(abs(ld.y)<1e-7f,1e-7f,ld.y),1.0f/select(abs(ld.z)<1e-7f,1e-7f,ld.z)};
  float ax=(-s->hx-lo.x)*inv.x,bx=(s->hx-lo.x)*inv.x,ay=(-s->hy-lo.y)*inv.y,by=(s->hy-lo.y)*inv.y,az=(-s->hz-lo.z)*inv.z,bz=(s->hz-lo.z)*inv.z;
  float t0=max(max(min(ax,bx),min(ay,by)),min(az,bz)), t1=min(min(max(ax,bx),max(ay,by)),max(az,bz));
  t0=max(t0,0.0f); t1=min(t1,h.t); if (t0>=t1) return;
  float t=t0; bool hit=false;
  for (uniform int i=0;i<40;i++){ float m=slabMap(s,lo+ld*t); if (m<0.0004f){hit=true;break;} t+=m; if (t>t1) break; }
  if (hit && t<h.t){ h.t=t; h.kind=2; h.id=id; }
}
static inline vec3 slabN(const uniform Slab * uniform s, vec3 l){
  const uniform float e=0.0008f; const uniform vec3 k1={1,-1,-1},k2={-1,-1,1},k3={-1,1,-1},k4={1,1,1};
  return nrm(k1*slabMap(s,l+k1*e)+k2*slabMap(s,l+k2*e)+k3*slabMap(s,l+k3*e)+k4*slabMap(s,l+k4*e)); }

// ---------- hastes conicas de pontas redondas (ferramentas, cabos, lapis) ----------
static inline float capMap(const uniform Cap * uniform s, vec3 p){
  uniform vec3 A=V3(s->a), B=V3(s->b); uniform vec3 ba=B-A; uniform float l2=dot(ba,ba)+1e-9f; vec3 pa=p-A; float h=sat(dot(pa,ba)*(1.0f/l2));
  return len(pa-ba*h)-(s->ra+(s->rb-s->ra)*h); }
static inline void hitCap(const uniform Cap * uniform s, uniform int id, vec3 o, vec3 d, Hit &h){
  float t0,t1; if (!sph(o,d,V3(s->c),s->bound,t0,t1)) return; t0=max(t0,0.0f); t1=min(t1,h.t); if (t0>=t1) return;
  float t=t0; bool hit=false; for (uniform int i=0;i<48;i++){ float m=capMap(s,o+d*t); if (m<0.0005f){hit=true;break;} t+=m*0.92f; if (t>t1) break; }
  if (hit && t<h.t){ h.t=t; h.kind=4; h.id=id; } }

static void hitSolid(const uniform Ctx &C, const uniform Lists &Ls, vec3 o, vec3 d, float tmax, uniform bool floorOk, Hit &h){
  h.t=tmax; h.kind=0; h.id=-1;
  if (floorOk && C.S->floorOn!=0){ float tf=(C.S->floorY-o.y)/select(abs(d.y)<1e-7f,-1e-7f,d.y); if (d.y<0 && tf>1e-4f && tf<h.t){ h.t=tf; h.kind=1; } }
  for (uniform int i=0;i<Ls.nSl;i++){ uniform int k=Ls.sl[i]; hitSlab(&C.slabs[k],k,o,d,h); }
  for (uniform int i=0;i<Ls.nAg;i++){ uniform int k=Ls.ag[i]; hitAgent(&C.agents[k],k,o,d,h); }
  for (uniform int i=0;i<Ls.nCp;i++){ uniform int k=Ls.cp[i]; hitCap(&C.caps[k],k,o,d,h); }
}

// ---------- luz ambiente, estudio, fundo ----------
static inline vec3 envL(const uniform Ctx &C, vec3 o, vec3 d, uniform int mask){
  const uniform Scene * uniform S=C.S; float t=0.5f+0.5f*d.y; vec3 L=V3(S->envBot)*(1-t)+V3(S->envTop)*t;
  for (uniform int i=0;i<S->nLights;i++){ const uniform Light * uniform l=&C.lights[i]; if ((l->mask&mask)==0) continue;
    float dn=dot(d,V3(l->n)); float tt=dot(V3(l->c)-o,V3(l->n))/select(abs(dn)<1e-6f,1e-6f,dn);
    if (tt>0){ vec3 p=o+d*tt-V3(l->c); float a=abs(dot(p,V3(l->u)))*(1.0f/l->hu), b=abs(dot(p,V3(l->v)))*(1.0f/l->hv);
      float m=sstep(1.0f,1.0f-l->soft,a)*sstep(1.0f,1.0f-l->soft,b); L=L+V3(l->col)*m; } }
  return L; }
static inline vec3 bgCol(const uniform Ctx &C, vec3 d){
  const uniform Scene * uniform S=C.S; const uniform Cam * uniform c=&S->cam;
  float f=dot(d,V3(c->fwd)); float g=1.0f/max(f,0.15f);
  float sx=dot(d,V3(c->right))*g/c->tanx, sy=dot(d,V3(c->up))*g/c->tany;
  float t=sstep(-1.05f,1.05f,sy); vec3 L=V3(S->bgBot)*(1-t)+V3(S->bgTop)*t;
  for (uniform int i=0;i<S->nBlobs;i++){ const uniform Blob * uniform b=&C.blobs[i]; float x=(sx-b->c[0])/b->r[0], y=(sy-b->c[1])/b->r[1]; float r2=x*x+y*y; L=L+V3(b->col)*en(r2); }
  float back=sstep(0.25f,0.0f,f); return L*(1.0f-0.75f*back); }

// ---------- feixes volumetricos ----------
static inline float n1(float x){ int i=(int)floor(x); float f=x-i; f=f*f*(3-2*f); float a=u01(hash((unsigned int)(i+4096))), b=u01(hash((unsigned int)(i+4097))); return a+(b-a)*f; }
static inline vec3 volume(const uniform Ctx &C, vec3 o, vec3 d, float tmax, uniform int inside){
  vec3 L={0,0,0}; const uniform Scene * uniform S=C.S;
  for (uniform int i=0;i<S->nBeams;i++){ const uniform Beam * uniform b=&C.beams[i]; if (b->inside!=inside) continue;
    uniform vec3 A=V3(b->a); uniform vec3 D=V3(b->b)-A; uniform float Ln=sqrt(D.x*D.x+D.y*D.y+D.z*D.z)+1e-6f; D=D*(1.0f/Ln);
    vec3 w=o-A; float bb=dot(d,D), d0=dot(d,w), e0=dot(D,w); float dn=max(1.0f-bb*bb,1e-4f);
    float s=clamp((e0-bb*d0)/dn,0.0f,Ln); float t=clamp(s*bb-d0,0.0f,tmax); s=clamp(dot(o+d*t-A,D),0.0f,Ln);
    vec3 x=w+d*t-D*s; float r2=dot(x,x); float is=1.0f/b->sigma;
    float g=en(r2*is*is*0.5f); float hl=b->halo/(1.0f+r2*(1.0f/(b->haloS*b->haloS))); hl=hl*hl*1.0f/max(b->halo,1e-3f);
    float f=sstep(0.0f,max(b->fa,1e-4f),s)*sstep(0.0f,max(b->fb,1e-4f),Ln-s+ select(b->fb<1e-3f,1.0f,0.0f));
    float nz=1.0f+b->noise*(n1(s*3.1f-S->time*1.7f)+0.6f*n1(s*9.0f+S->time*2.3f)-0.8f);
    float hd=min(1.0f/sq0(dn),4.0f); L=L+V3(b->col)*(b->gain*(g*hd+hl)*f*nz); }
  for (uniform int i=0;i<S->nFans;i++){ const uniform Fan * uniform f=&C.fans[i]; if (f->inside!=inside) continue;
    float dn=dot(d,V3(f->n)); float t=dot(V3(f->o)-o,V3(f->n))/select(abs(dn)<1e-4f,1e-4f,dn);
    if (t>0 && t<tmax){ vec3 p=o+d*t-V3(f->o); 
      float cl=dot(o+d*t,V3(f->clipN))-f->clipD;
      if (cl>=0){
      float x=dot(p,V3(f->e1)), y=dot(p,V3(f->e2)); float r=sq0(x*x+y*y)+1e-5f; float an=atan2(y,x);
      float sp=f->a1-f->a0; float s=(an-f->a0)/sp; float bl=sat(f->w/(r*abs(sp)))*15.0f;
      float sx=(s*0.5f+0.25f)*511.0f; 
      if (sx>0 && sx<511.0f){ int ix=min((int)sx,510); float fx=sx-ix; int ib=min((int)bl,14); float fb=bl-ib;
        #pragma ignore warning(perf)
        vec3 c00={C.fanlut[(ib*512+ix)*3],C.fanlut[(ib*512+ix)*3+1],C.fanlut[(ib*512+ix)*3+2]};
        #pragma ignore warning(perf)
        vec3 c01={C.fanlut[(ib*512+ix+1)*3],C.fanlut[(ib*512+ix+1)*3+1],C.fanlut[(ib*512+ix+1)*3+2]};
        #pragma ignore warning(perf)
        vec3 c10={C.fanlut[(ib*512+512+ix)*3],C.fanlut[(ib*512+512+ix)*3+1],C.fanlut[(ib*512+512+ix)*3+2]};
        #pragma ignore warning(perf)
        vec3 c11={C.fanlut[(ib*512+513+ix)*3],C.fanlut[(ib*512+513+ix)*3+1],C.fanlut[(ib*512+513+ix)*3+2]};
        vec3 cc=(c00*(1-fx)+c01*fx)*(1-fb)+(c10*(1-fx)+c11*fx)*fb;
        float fall=f->w/(f->w+r*abs(sp)*f->soft); float ed=sstep(f->r1,f->r1*0.72f,r)*sstep(f->r0*0.2f,f->r0+1e-4f,r);
        float nz=1.0f+0.22f*(n1(r*2.3f-S->time*1.3f+s*2.0f)+n1(r*6.1f-S->time*2.1f-s*5.0f)-1.0f);
        L=L+cc*(f->gain*fall*ed*nz*min(1.0f/max(abs(dn),0.12f),5.0f)*f->sigma); } } } }
  return L; }

// ---------- sombreamento ----------
static inline vec3 screenLight(const uniform Ctx &C, vec3 p, vec3 n){
  const uniform Scene * uniform S=C.S; vec3 v=V3(S->scrPos)-p; float d2=dot(v,v)+0.25f; vec3 w=v*(1.0f/sq0(d2));
  float f=sat(0.35f+0.65f*dot(n,w))*sat(0.15f-dot(w,V3(S->scrN))); return V3(S->scrCol)*(f/d2); }
static inline vec3 shadeAgent(const uniform Ctx &C, const uniform Agent * uniform a, vec3 p, vec3 d){
  const uniform Scene * uniform S=C.S; ALoc L; agentMap(a,p,L); vec3 N=agentN(a,p); 
  int part=select(L.dHand<min(L.dBody,L.dHat),2,select(L.dHat<L.dBody,1,0));
  vec3 q=L.q; float NV=sat(-dot(N,d)); vec3 nl=toL(a->R,N);
  vec3 base=V3(a->col);
  if (a->irid>0){ float s=sat(0.15f+0.75f*(1.0f-NV)+0.18f*sin(q.y*5.0f+q.x*3.0f+S->time*1.6f)); vec3 sp=specW(C,s); base=mix3(base,sp*0.62f+0.18f,a->irid*sstep(0.0f,0.75f,1.0f-NV)); }
  if (part==1) base=V3(a->hatCol);
  float key=0.5f+0.5f*dot(N,V3(S->keyDir)); key=key*key; float fil=0.5f+0.5f*dot(N,V3(S->fillDir)); fil=fil*fil;
  float ao=0.62f+0.38f*sstep(-0.05f,0.45f,q.y); float amb=S->amb*(0.62f+0.38f*N.y);
  vec3 lit=(V3(S->keyCol)*key+V3(S->fillCol)*fil+amb)*ao; vec3 col=base*lit;
  vec3 sl=screenLight(C,p,N); col=col+(base*0.7f+0.12f)*sl;
  float edge=pow(1.0f-NV,1.7f);
  if (part!=1){ // corpo e maos: gel luminoso
    vec3 sb=base*base*0.75f+base*0.35f; col=col+sb*(edge*0.55f*(0.5f+S->amb));
    float gr=select(part==0,0.55f+0.45f*sstep(0.95f,0.05f,q.y),0.8f); col=col+base*(a->emis*gr); }
  else { float bg=sstep(0.06f,0.04f,abs(q.x)); col=col*(0.92f+0.08f*bg)+base*(a->emis*0.15f); }
  float coat=1.0f;
  if (part==0 && q.z>0 && nl.z>0.12f){ // rosto
    float fy=q.y; float gx=a->gaze[0]*0.045f, gy=a->gaze[1]*0.035f; float mask=0; float dark=0; float hi=0; float tongue=0; float ex=0;
    for (uniform int e=0;e<2;e++){ uniform float sg=e==0?-1.0f:1.0f; uniform float op=e==0?a->eyeL:a->eyeR;
      float x=(q.x-sg*0.128f-gx*0.9f)*(1.0f/a->eyeScale), y=(fy-0.415f-gy)*(1.0f/a->eyeScale);
      uniform float hh=max(0.079f*op,0.0085f); uniform float hw=0.047f*(1.0f+0.10f*(1.0f-op));
      float ey=sq0((x/hw)*(x/hw)+(y/hh)*(y/hh)); float m1=sstep(1.05f,0.95f,ey);
      float ax=x/0.062f; float arc=y-(0.026f-0.040f*ax*ax); float m2=sstep(0.0155f,0.0115f,abs(arc))*sstep(1.06f,0.94f,abs(ax));
      float m=mixf(m1,m2,a->happy); dark=max(dark,m);
      float hx=x+0.014f-gx*0.25f, hy=y-0.030f*op; float h1=sstep(1.1f,0.8f,sq0(hx*hx+hy*hy)/0.0165f); float hx2=x-0.016f,hy2=y+0.030f*op; float h2=sstep(1.2f,0.7f,sq0(hx2*hx2+hy2*hy2)/0.008f)*0.6f;
      hi=max(hi,max(h1,h2)*m1*(1.0f-a->happy)*sstep(0.35f,0.7f,op)); 
      float bx=q.x-sg*0.225f, by=fy-0.322f; ex=max(ex,en(bx*bx*520.0f+by*by*1150.0f)); }
    float mw=0.085f*a->mW; float mx=(q.x-gx*0.7f)/mw; float my=fy-(0.292f+a->mY*0.03f)-gy*0.6f; float k=sq0(max(1.0f-mx*mx,0.0f)); float op=a->mOpen;
    float up=a->smile*0.030f*mx*mx+op*a->mRound*0.045f*k; float lo=a->smile*0.030f*mx*mx-(max(0.0135f,op*0.098f*(0.55f+0.45f*a->mRound)))*k-a->smile*0.012f*k; 
    float mm=sstep(-0.004f,0.003f,min(up-my,my-lo)+0.0025f)*select(abs(mx)<1,1.0f,0.0f); 
    float mh=max(up-lo,1e-4f); tongue=mm*sstep(0.42f,0.30f,(my-lo)/mh)*sstep(0.12f,0.35f,op);
    col=col+(mk(1.0f,0.42f,0.45f)*0.35f+base*0.25f-col*0.25f)*(ex*a->blush);
    vec3 ink=mk(0.010f,0.014f,0.030f); vec3 tn=mk(0.75f,0.12f,0.16f); col=mix3(col,ink,max(dark,mm)); col=mix3(col,tn,tongue*0.9f); col=mix3(col,mk(1.3f,1.3f,1.35f),hi); coat=1.0f-0.35f*max(dark,mm);
  }
  float F=0.045f+0.955f*pow(1.0f-NV,5.0f); vec3 r=refl(d,N); vec3 ev=envL(C,p,r,1); col=col+ev*(F*coat*select(part==1,0.9f,1.0f));
  return col*a->fade; }
static inline vec3 shadeSlab(const uniform Ctx &C, const uniform Slab * uniform s, vec3 p, vec3 d){
  const uniform Scene * uniform S=C.S; vec3 l=toL(s->R,p-V3(s->pos)); vec3 nl=slabN(s,l); vec3 N=toW(s->R,nl); float NV=sat(-dot(N,d));
  float key=0.5f+0.5f*dot(N,V3(S->keyDir)); key=key*key; float fil=0.5f+0.5f*dot(N,V3(S->fillDir)); fil=fil*fil;
  vec3 base=V3(s->col); vec3 lit=V3(S->keyCol)*key+V3(S->fillCol)*fil+S->amb*(0.7f+0.3f*N.y);
  vec3 col=base*(lit*(1.0f-s->metal)+s->emis);
  if (s->tex>=0){ float fr=sstep(0.55f,0.8f,nl.z); if (fr>0){ float u=0.5f+0.5f*l.x/s->hx, v=0.5f-0.5f*l.y/s->hy; vec4 t=texS(&C.tex[s->tex],s->lod,s->uv[0]+(s->uv[2]-s->uv[0])*u,s->uv[1]+(s->uv[3]-s->uv[1])*v);
      vec3 tc={t.x,t.y,t.z}; col=col*(1.0f-t.w*fr)+tc*(s->texGain*fr); } }
  float f5=pow(1.0f-NV,5.0f); vec3 F0=base*s->metal+0.045f*(1.0f-s->metal); vec3 F=F0+(1.0f-F0)*f5; vec3 r=refl(d,N); col=col+envL(C,p,r,1)*F*s->coat;
  return col*s->fade; }
static inline vec3 shadeCap(const uniform Ctx &C, const uniform Cap * uniform s, vec3 p, vec3 d){
  const uniform Scene * uniform S=C.S; const uniform float e=0.0008f; const uniform vec3 k1={1,-1,-1},k2={-1,-1,1},k3={-1,1,-1},k4={1,1,1};
  vec3 N=nrm(k1*capMap(s,p+k1*e)+k2*capMap(s,p+k2*e)+k3*capMap(s,p+k3*e)+k4*capMap(s,p+k4*e)); float NV=sat(-dot(N,d));
  float key=0.5f+0.5f*dot(N,V3(S->keyDir)); key=key*key; float fil=0.5f+0.5f*dot(N,V3(S->fillDir)); fil=fil*fil;
  vec3 base=V3(s->col); vec3 lit=V3(S->keyCol)*key+V3(S->fillCol)*fil+S->amb*(0.7f+0.3f*N.y); vec3 col=base*(lit*(1.0f-s->metal)+s->emis)+(base*0.7f+0.1f)*screenLight(C,p,N)*(1.0f-s->metal);
  float f5=pow(1.0f-NV,5.0f); vec3 F0=base*s->metal+0.045f*(1.0f-s->metal); vec3 F=F0+(1.0f-F0)*f5; col=col+envL(C,p,refl(d,N),1)*F*s->coat; return col; }
static inline vec3 floorDirect(const uniform Ctx &C, vec3 p){
  const uniform Scene * uniform S=C.S; vec3 L=V3(S->floorCol); float sh=1.0f; vec3 pool={0,0,0};
  for (uniform int i=0;i<S->nAgents;i++){ const uniform Agent * uniform a=&C.agents[i]; float dx=p.x-a->pos[0], dz=p.z-a->pos[2]; uniform float h=max(a->pos[1]-S->floorY,0.0f)/a->size; float r2=(dx*dx+dz*dz)/(a->size*a->size);
    float g=1.0f/(1.0f+r2*2.6f+h*h*2.0f); pool=pool+V3(a->col)*(a->pool*g*g); sh*=1.0f-S->shadow*en(r2*7.0f/(1.0f+h*3.0f))/(1.0f+h*4.0f)*a->fade; }
  return L*sh+pool*S->poolGain; }

// um segmento do raio: quadros com alpha (ja ordenados), volume e solidos. Devolve luz e transmitancia restante
static void segment(const uniform Ctx &C, const uniform Lists &Ls, vec3 o, vec3 d, float tmax, uniform bool floorOk, uniform int inside, vec3 &L, float &T, Hit &h){
  hitSolid(C,Ls,o,d,tmax,floorOk,h); L=mk(0,0,0); T=1.0f; vec3 add={0,0,0};
  for (uniform int i=0;i<Ls.nQd;i++){ uniform int k=Ls.qd[i]; const uniform Quad * uniform q=&C.quads[k];
    uniform vec3 n=V3(q->n); float dn=dot(d,n); float idn=1.0f/select(abs(dn)<1e-6f,1e-6f,dn); float t=dot(V3(q->c)-o,n)*idn;
    uniform vec3 U=V3(q->u), V=V3(q->v); uniform float iu=1.0f/dot(U,U), iv=1.0f/dot(V,V);
    if (q->mode<2){ if (t>1e-4f && t<h.t){ vec3 p=o+d*t-V3(q->c); float a=dot(p,U)*iu, b=dot(p,V)*iv;
        if (abs(a)<=1.0f && abs(b)<=1.0f){ vec4 c={1,1,1,1};
          if (q->tex>=0){ c=texS(&C.tex[q->tex],q->lod,q->uv[0]+(q->uv[2]-q->uv[0])*(0.5f+0.5f*a),q->uv[1]+(q->uv[3]-q->uv[1])*(0.5f-0.5f*b)); }
          float m=1.0f; if (q->rad>0){ uniform float as=q->aspect; float x=abs(a)*as-(as-q->rad), y=abs(b)-(1.0f-q->rad); float mx=max(x,0.0f),my=max(y,0.0f); float dd=sq0(mx*mx+my*my)+min(max(x,y),0.0f)-q->rad; m=select(dd<=0,1.0f,0.0f); }
          float al=c.w*q->opacity*m; vec3 rgb={c.x,c.y,c.z}; rgb=rgb*V3(q->tint)*(q->gain*q->opacity*m);
          if (q->mode==1) L=L+rgb*T; else { if (q->coat>0){ float ns=select(dn<0,1.0f,-1.0f); vec3 nn=n*ns; float f=0.04f+0.96f*pow(max(1.0f-abs(dn),0.0f),5.0f); rgb=rgb+envL(C,o+d*t,refl(d,nn),1)*(f*q->coat*al); } L=L+rgb*T; T*=1.0f-al; } } } }
    else { // pilha de dispersao: letras formadas pela soma das cores do espectro
      uniform int NL=q->nl; vec3 DV=V3(q->disp); float dt=dot((vec3)DV,(vec3)n)*idn; vec3 s={0,0,0}; float amax=0;
      vec3 p0=o+d*t-V3(q->c); float a0=dot(p0,U)*iu,b0=dot(p0,V)*iv; vec3 dp=d*dt-DV; float da=dot(dp,U)*iu, db=dot(dp,V)*iv;
      for (uniform int j=0;j<NL;j++){ uniform float f=(j+0.5f)/NL-0.5f; float a=a0+da*f,b=b0+db*f; float tj=t+dt*f;
        if (abs(a)<=1.0f && abs(b)<=1.0f && tj>1e-4f && tj<h.t){ float al=texA(&C.tex[q->tex],q->lod,q->uv[0]+(q->uv[2]-q->uv[0])*(0.5f+0.5f*a),q->uv[1]+(q->uv[3]-q->uv[1])*(0.5f-0.5f*b));
          uniform int si=(int)(255.0f*(j+0.5f)/NL); uniform vec3 sc=V3(C.spec+si*3); s=s+sc*al; } }
      L=L+s*V3(q->tint)*(q->gain*q->opacity/NL*T); }
  }
  L=L+volume(C,o,d,h.t,inside)*T;
}
static vec3 tracePath(const uniform Ctx &C, const uniform Lists &Ls, const uniform Lists &All, vec3 o, vec3 d, unsigned int &rs, uniform bool envMiss){
  const uniform Scene * uniform S=C.S; vec3 R={0,0,0}; vec3 thr={1,1,1}; 
  for (uniform int sg=0;sg<2;sg++){
    vec3 L; float T; Hit h; if (sg==0) segment(C,Ls,o,d,400.0f,true,0,L,T,h); else segment(C,All,o,d,400.0f,false,0,L,T,h); R=R+thr*L; thr=thr*T;
    vec3 p=o+d*h.t;
    if (h.kind==0){ vec3 b=bgCol(C,d); if (envMiss && sg==0) b=b+envL(C,o,d,2); R=R+thr*b; break; }
    if (h.kind==2){ vec3 c={0,0,0}; foreach_unique(id in h.id) c=shadeSlab(C,&C.slabs[id],p,d); R=R+thr*c; break; }
    if (h.kind==3){ vec3 c={0,0,0}; foreach_unique(id in h.id) c=shadeAgent(C,&C.agents[id],p,d); R=R+thr*c; break; }
    if (h.kind==4){ vec3 c={0,0,0}; foreach_unique(id in h.id) c=shadeCap(C,&C.caps[id],p,d); R=R+thr*c; break; }
    // chao
    vec3 fd=floorDirect(C,p); float dist=h.t; float fg=en(dist*S->fog); vec3 b=bgCol(C,d); 
    float c=abs(d.y); float F=S->floorRefl*(0.06f+0.94f*pow(1.0f-c,4.0f)); 
    R=R+thr*(fd*fg+b*(1.0f-fg)); thr=thr*(F*fg); 
    rs=hash(rs+0x9e3779b9U); float r1=u01(rs); rs=hash(rs+0x7f4a7c15U); float r2=u01(rs); float rr=S->floorRough*sq0(-2.0f*log(max(r1,1e-6f)));
    vec3 n=nrm(mk(rr*cos(6.2831853f*r2),1.0f,rr*sin(6.2831853f*r2))); d=refl(d,n); d.y=max(d.y,0.002f); d=nrm(d); o=p+mk(0,1e-3f,0);
    if (max(thr.x,max(thr.y,thr.z))<0.004f) break;
  }
  return R; }

// ---------- prisma de vidro ----------
static inline float gEnter(const uniform Glass * uniform g, vec3 o, vec3 d, int &pi){
  float t0=-1e9f,t1=1e9f; int k=-1;
  for (uniform int i=0;i<g->np;i++){ uniform vec3 n={g->n[i*3],g->n[i*3+1],g->n[i*3+2]}; float dn=dot(d,n); float s=g->d[i]-dot(o,n);
    if (dn<-1e-7f){ float t=s/dn; if (t>t0){t0=t;k=i;} } else if (dn>1e-7f){ t1=min(t1,s/dn); } else if (s<0) t1=-1e9f; }
  pi=k; return select(t0<t1 && t0>1e-4f,t0,1e9f); }
static inline float gExit(const uniform Glass * uniform g, vec3 o, vec3 d, int &pi){
  float t1=1e9f; int k=0; for (uniform int i=0;i<g->np;i++){ uniform vec3 n={g->n[i*3],g->n[i*3+1],g->n[i*3+2]}; float dn=dot(d,n); if (dn>1e-7f){ float t=(g->d[i]-dot(o,n))/dn; if (t<t1){t1=t;k=i;} } }
  pi=k; return max(t1,0.0f); }
static inline vec3 gNorm(const uniform Glass * uniform g, vec3 p, int pi){
  #pragma ignore warning(perf)
  vec3 n0={g->n[pi*3],g->n[pi*3+1],g->n[pi*3+2]}; vec3 n=n0; uniform float r=g->bevel;
  for (uniform int i=0;i<g->np;i++){ uniform vec3 m={g->n[i*3],g->n[i*3+1],g->n[i*3+2]}; float ds=g->d[i]-dot(p,m); if (i!=pi && ds<r){ float w=1.0f-max(ds,0.0f)/r; n=n+m*(w*w*0.9f); } }
  return nrm(n); }
static inline float fres(float ci, float eta, float &ct){ // eta=n1/n2
  float s2=eta*eta*(1.0f-ci*ci); if (s2>=1.0f){ ct=0; return 1.0f; } ct=sq0(1.0f-s2); float rs=(eta*ci-ct)/(eta*ci+ct), rp=(ci-eta*ct)/(ci+eta*ct); return 0.5f*(rs*rs+rp*rp); }

static inline vec3 lim(vec3 v, uniform float m){ float k=max(v.x,max(v.y,v.z)); float f=select(k>m,m/max(k,1e-6f),1.0f); return v*f; }
static vec3 traceAll(const uniform Ctx &C, const uniform Lists &Ls, const uniform Lists &All, vec3 o, vec3 d, float lam, unsigned int &rs){
  const uniform Scene * uniform S=C.S;
  float gt=1e9f; int gi=-1, gp=0;
  for (uniform int i=0;i<S->nGlass;i++){ const uniform Glass * uniform g=&C.glass[i]; float a,b; if (sph(o,d,V3(g->ctr),g->bound,a,b)){ int k; float t=gEnter(g,o,d,k); if (t<gt){gt=t;gi=i;gp=k;} } }
  vec3 R={0,0,0};
  cif (gi<0){ R=tracePath(C,Ls,All,o,d,rs,false); return R; }
  vec3 L; float T; Hit h; segment(C,Ls,o,d,gt,true,0,L,T,h); R=L;
  cif (h.kind!=0){ vec3 L2=tracePath(C,Ls,All,o,d,rs,false); return L2; }
  foreach_unique(id in gi){ const uniform Glass * uniform g=&C.glass[id];
    float ior=g->iorA+(g->iorB-g->iorA)*lam; vec3 p=o+d*gt; vec3 n=gNorm(g,p,gp); if (dot(n,d)>-0.02f){ 
      #pragma ignore warning(perf)
      vec3 nf={g->n[gp*3],g->n[gp*3+1],g->n[gp*3+2]}; n=nf; }
    float ci=-dot(d,n); float ct; float F=fres(ci,1.0f/ior,ct); vec3 rd=refl(d,n);
    vec3 re=tracePath(C,All,All,p+n*2e-3f,rd,rs,false)+envL(C,p,rd,2); R=R+lim(re,6.0f)*(T*F);
    vec3 d1=nrm(d*(1.0f/ior)+n*(ci/ior-ct)); vec3 thr=specW(C,lam)*(T*(1.0f-F)); vec3 po=p-n*2e-3f;
    for (uniform int b=0;b<6;b++){
      int k; float t2=gExit(g,po,d1,k); 
      vec3 Li; float Ti; Hit hi; segment(C,All,po,d1,t2,false,1,Li,Ti,hi); R=R+thr*(lim(Li,7.0f)+V3(g->glow)*min(t2,2.0f));
      if (hi.kind!=0){ vec3 c={0,0,0}; vec3 pp=po+d1*hi.t; if (hi.kind==3){ foreach_unique(q in hi.id) c=shadeAgent(C,&C.agents[q],pp,d1); } else if (hi.kind==2){ foreach_unique(q in hi.id) c=shadeSlab(C,&C.slabs[q],pp,d1); } else if (hi.kind==4){ foreach_unique(q in hi.id) c=shadeCap(C,&C.caps[q],pp,d1); } R=R+thr*c*Ti; break; }
      thr=thr*Ti; vec3 ab=V3(g->absorb); thr=thr*mk(en(ab.x*t2),en(ab.y*t2),en(ab.z*t2));
      vec3 p2=po+d1*t2; vec3 n2=gNorm(g,p2,k); if (dot(n2,d1)<0.02f){
        #pragma ignore warning(perf)
        vec3 nf={g->n[k*3],g->n[k*3+1],g->n[k*3+2]}; n2=nf; }
      float c2=dot(d1,n2); float ct2; float F2=fres(c2,ior,ct2);
      if (F2<0.999f){ vec3 d2=nrm(d1*ior+n2*(ct2-ior*c2)); vec3 oo=p2+n2*2e-3f; vec3 q=tracePath(C,All,All,oo,d2,rs,true); R=R+thr*lim(q,3.2f)*(1.0f-F2); }
      thr=thr*F2; if (max(thr.x,max(thr.y,thr.z))<0.012f) break;
      d1=nrm(d1-n2*(2.0f*c2)); po=p2-n2*2e-3f;
    }
  }
  return R; }

export void renderTile(const uniform Ctx * uniform Cp, const uniform Lists * uniform Lp, const uniform Lists * uniform Ap, uniform float * uniform acc,
   uniform int W, uniform int H, uniform int x0, uniform int y0, uniform int x1, uniform int y1, uniform int base, uniform int spp, uniform int total, uniform unsigned int seed){
  const uniform Ctx &C=*Cp; const uniform Cam * uniform c=&C.S->cam;
  foreach (y=y0 ... y1, x=x0 ... x1){
    unsigned int h0=hash((unsigned int)(y*W+x)*2654435761U+seed*7919U); float jx=u01(h0), jy=u01(hash(h0+1U)), jl=u01(hash(h0+2U)); unsigned int off=hash(h0+3U);
    vec3 sum={0,0,0};
    for (uniform int s=0;s<spp;s++){ uniform int i=base+s; 
      float ax=jx+i*0.7548776662f, ay=jy+i*0.5698402910f; ax-=floor(ax); ay-=floor(ay);
      // filtro tenda (raio 0.75) para bordas macias
      float fx=ax*2.0f-1.0f, fy=ay*2.0f-1.0f; fx=(fx<0?sq0(fx+1.0f)-1.0f:1.0f-sq0(1.0f-fx))*0.85f; fy=(fy<0?sq0(fy+1.0f)-1.0f:1.0f-sq0(1.0f-fy))*0.85f;
      float sx=((x+0.5f+fx)/W)*2.0f-1.0f, sy=1.0f-((y+0.5f+fy)/H)*2.0f;
      vec3 d=nrm(V3(c->fwd)+V3(c->right)*(sx*c->tanx)+V3(c->up)*(sy*c->tany)); vec3 o=V3(c->pos);
      unsigned int pm=((unsigned int)i*(uniform unsigned int)(total>13?13:1)+(off%(unsigned int)total))%(unsigned int)total; float lam=((float)(int)pm+jl)/total;
      unsigned int rs=hash(h0^((unsigned int)i*0x9E3779B1U)); vec3 L=traceAll(C,*Lp,*Ap,o,d,lam,rs);
      L.x=clamp(L.x,0.0f,24.0f); L.y=clamp(L.y,0.0f,24.0f); L.z=clamp(L.z,0.0f,24.0f); if (isnan(L.x+L.y+L.z)) L=mk(0,0,0);
      sum=sum+L; }
    int k=(y*W+x)*3; 
    #pragma ignore warning(perf)
    acc[k]+=sum.x;
    #pragma ignore warning(perf)
    acc[k+1]+=sum.y;
    #pragma ignore warning(perf)
    acc[k+2]+=sum.z;
  }
}
