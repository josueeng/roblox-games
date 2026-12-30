// Estruturas compartilhadas entre ISPC, C++ e numpy (apenas float/int de 4 bytes, sem padding)
#define MAXLOD 10
struct Cam { float pos[3]; float right[3]; float up[3]; float fwd[3]; float tanx; float tany; };
struct Agent {
  float pos[3]; float R[9]; float size; float sq[3]; float bend[2];
  float col[3]; float emis;
  float eyeL; float eyeR; float happy; float gaze[2]; float eyeScale;
  float mOpen; float mW; float smile; float mRound; float mY;
  float hL[3]; float hR[3]; float hS;
  float hat; float hatTilt[2]; float hatCol[3];
  float irid; float blush; float pool;
  float ctr[3]; float bound; float fade;
};
struct Slab {
  float pos[3]; float R[9]; float hx; float hy; float hz; float rc; float rb;
  float col[3]; float metal; float emis; float coat;
  int tex; float uv[4]; float texGain; int lod; float bound; float fade;
};
struct Cap { float a[3]; float b[3]; float ra; float rb; float col[3]; float metal; float emis; float coat; float c[3]; float bound; };
struct Quad {
  float c[3]; float u[3]; float v[3]; float n[3];
  float uv[4]; int tex; int mode; int lod;
  float tint[3]; float gain; float opacity; float rad; float coat;
  float disp[3]; int nl; float bound; float aspect;
};
struct Glass { int np; float n[72]; float d[24]; float iorA; float iorB; float absorb[3]; float bevel; float glow[3]; float ctr[3]; float bound; float gain; };
struct Light { float c[3]; float u[3]; float v[3]; float n[3]; float hu; float hv; float col[3]; float soft; int mask; };
struct Beam { float a[3]; float b[3]; float sigma; float halo; float haloS; float col[3]; float gain; float fa; float fb; float noise; int inside; };
struct Fan { float o[3]; float e1[3]; float e2[3]; float n[3]; float a0; float a1; float r0; float r1; float w; float sigma; float gain; float soft; float open; float clipN[3]; float clipD; int inside; };
struct Blob { float c[2]; float r[2]; float col[3]; };
struct Scene {
  struct Cam cam;
  int nAgents; int nSlabs; int nQuads; int nGlass; int nLights; int nBeams; int nFans; int nBlobs; int nCaps;
  int floorOn; float floorY; float floorCol[3]; float floorRefl; float floorRough; float poolGain; float shadow; float fog;
  float bgTop[3]; float bgBot[3]; float envTop[3]; float envBot[3];
  float keyDir[3]; float keyCol[3]; float fillDir[3]; float fillCol[3]; float amb;
  float scrPos[3]; float scrN[3]; float scrCol[3];
  float time; float mapGlow;
};
