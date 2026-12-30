#include <vector>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <omp.h>
extern "C" {
#include "shared.h"
}
struct TexH { uint32_t* data[MAXLOD]; int w[MAXLOD]; int h[MAXLOD]; int levels; };
struct CtxH { const Scene* S; const Agent* ag; const Slab* sl; const Quad* qd; const Glass* gl; const Light* li; const Beam* be; const Fan* fa; const Blob* bl; const Cap* cp; const TexH* tex; const float* spec; const float* fanlut; };
struct ListsH { const int* ag; int nAg; const int* sl; int nSl; const int* qd; int nQd; const int* cp; int nCp; };
extern "C" void renderTile(const CtxH*, const ListsH*, const ListsH*, float*, int,int,int,int,int,int,int,int,int,unsigned);
static bool inFr(const float (&N)[4][3], const float* cam, const float* c, float r){ for(int k=0;k<4;k++){ float d=0; for(int j=0;j<3;j++) d+=N[k][j]*(c[j]-cam[j]); if(d<-r) return false;} return true; }
extern "C" void renderScene(const Scene* S,const Agent* ag,const Slab* sl,const Quad* qd,const Glass* gl,const Light* li,const Beam* be,const Fan* fa,const Blob* bl,const Cap* cp,const TexH* tex,const float* spec,const float* fanlut,float* acc,int W,int H,int base,int spp,int total,unsigned seed,int threads){
  CtxH C{S,ag,sl,qd,gl,li,be,fa,bl,cp,tex,spec,fanlut};
  std::vector<int> aA,aS,aQ,aC; for(int i=0;i<S->nCaps;i++) aC.push_back(i); for(int i=0;i<S->nAgents;i++) if(ag[i].fade>0) aA.push_back(i); for(int i=0;i<S->nSlabs;i++) aS.push_back(i); std::vector<int> aR; for(int i=0;i<S->nQuads;i++) if(qd[i].opacity>0.002f){ aQ.push_back(i); if(qd[i].coat>-0.5f) aR.push_back(i); }
  ListsH All{aA.data(),(int)aA.size(),aS.data(),(int)aS.size(),aR.data(),(int)aR.size(),aC.data(),(int)aC.size()};
  const int TS=32; int nx=(W+TS-1)/TS, ny=(H+TS-1)/TS; const Cam& c=S->cam;
  #pragma omp parallel for schedule(dynamic,1) num_threads(threads)
  for(int k=0;k<nx*ny;k++){ int tx=k%nx, ty=k/nx; int x0=tx*TS,y0=ty*TS,x1=std::min(W,x0+TS),y1=std::min(H,y0+TS);
    float sx0=((x0-1.5f)/W*2-1)*c.tanx, sx1=((x1+1.5f)/W*2-1)*c.tanx, sy0=(1-(y0-1.5f)/H*2)*c.tany, sy1=(1-(y1+1.5f)/H*2)*c.tany;
    float N[4][3]; float len;
    for(int j=0;j<3;j++){ N[0][j]=c.right[j]-c.fwd[j]*sx0; N[1][j]=-c.right[j]+c.fwd[j]*sx1; N[2][j]=-c.up[j]+c.fwd[j]*sy0; N[3][j]=c.up[j]-c.fwd[j]*sy1; }
    for(int q=0;q<4;q++){ len=std::sqrt(N[q][0]*N[q][0]+N[q][1]*N[q][1]+N[q][2]*N[q][2]); for(int j=0;j<3;j++) N[q][j]/=len; }
    std::vector<int> a,s,q,cc; for(int i:aC) if(inFr(N,c.pos,cp[i].c,cp[i].bound)) cc.push_back(i); for(int i:aA) if(inFr(N,c.pos,ag[i].ctr,ag[i].bound)) a.push_back(i); for(int i:aS) if(inFr(N,c.pos,sl[i].pos,sl[i].bound)) s.push_back(i); for(int i:aQ) if(inFr(N,c.pos,qd[i].c,qd[i].bound)) q.push_back(i);
    ListsH L{a.data(),(int)a.size(),s.data(),(int)s.size(),q.data(),(int)q.size(),cc.data(),(int)cc.size()};
    renderTile(&C,&L,&All,acc,W,H,x0,y0,x1,y1,base,spp,total,seed); }
}
extern "C" void sizes(int* o){ o[0]=sizeof(Scene);o[1]=sizeof(Agent);o[2]=sizeof(Slab);o[3]=sizeof(Quad);o[4]=sizeof(Glass);o[5]=sizeof(Light);o[6]=sizeof(Beam);o[7]=sizeof(Fan);o[8]=sizeof(Blob);o[9]=sizeof(TexH);o[10]=sizeof(Cap); }
