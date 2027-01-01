// Looks into a compiled GoldSrc map without the game.
//   bsptool render <map.bsp> <sky.raw|-> <cameras.txt>   one picture a line: <out.ppm> w h x y z yaw pitch fov   (fov 0: from above, yaw is the units across)
//   bsptool nav <map.bsp> <out.bin>                       walks the real player hull from both teams' spawns; prints times, writes the reached ground
//   bsptool holes <map.bsp> <reached.bin>                 looks around from the reached ground for walls with nothing painted on them, which the game shows as holes
//   bsptool sight <map.bsp> <reached.bin>                 how soon the two teams can see each other, and from where
#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

typedef struct { int32_t ofs, len; } Lump;
typedef struct { float n[3], d; int32_t type; } Plane;
typedef struct { uint16_t plane, side; int32_t edge; uint16_t edges, tex; uint8_t styles[4]; int32_t light; } Face;
typedef struct { float v[2][4]; int32_t mip, flags; } TexInfo;
typedef struct { float mins[3], maxs[3], origin[3]; int32_t head[4], leafs, face, faces; } Model;
typedef struct { int32_t plane; int16_t c[2]; } Clip;
enum { ENT, PLANES, TEX, VERT, VIS, NODES, TEXI, FACES, LIGHT, CLIPN, LEAF, MARK, EDGES, SEDGE, MODELS };
static uint8_t *B; static Lump *L;
#define AT(l) ((void *)(B + L[l].ofs))
#define N(l, t) (L[l].len / (int)sizeof(t))

typedef struct { char cls[40]; int model; float org[3]; int mode, amt; } Ent;
static Ent E[4096]; static int nE;
static void ents(void) {
  char *s = AT(ENT), *end = s + L[ENT].len; Ent *e = NULL;
  while (s < end && *s) {
    if (*s == '{') { e = &E[nE++]; memset(e, 0, sizeof *e); e->model = -1; e->amt = 255; s++; }
    else if (*s == '"') {
      char k[256], v[2048]; int i = 0; s++; while (*s != '"') { if (i < 255) k[i++] = *s; s++; } k[i] = 0; s++; while (*s != '"') s++; s++; i = 0; while (*s != '"') { if (i < 2047) v[i++] = *s; s++; } v[i] = 0; s++;
      if (!strcmp(k, "classname")) snprintf(e->cls, 40, "%s", v); if (!strcmp(k, "model") && v[0] == '*') e->model = atoi(v + 1);
      if (!strcmp(k, "origin")) sscanf(v, "%f %f %f", e->org, e->org + 1, e->org + 2); if (!strcmp(k, "rendermode")) e->mode = atoi(v); if (!strcmp(k, "renderamt")) e->amt = atoi(v);
    } else s++;
  }
}
static int starts(const char *s, const char *p) { return !strncasecmp(s, p, strlen(p)); }

// ---- pictures
static int W, H; static float *Zb, *Col; static float TG[256], LG[1024];
typedef struct { float x, y, z, s, t; } V;
static uint8_t *Sky; static int SkyN; static float cam[3], fwd[3], rgt[3], upv[3], fx, fy; static int ortho;
typedef struct { int w, h; uint8_t *px[4], *pal; char name[16]; } Tx; static Tx *tx;
typedef struct { uint8_t *d; int w, h; float s0, t0; } Lm;
static void shade(const V *p, const Tx *t, const Lm *lm, float alpha, int cut, int water) {
  // p: screen x, y; z is 1/depth; s, t are divided by depth
  float a = (p[1].x - p[0].x) * (p[2].y - p[0].y) - (p[2].x - p[0].x) * (p[1].y - p[0].y); if (fabsf(a) < 1e-9f) return;
  int y0 = (int)ceilf(fminf(p[0].y, fminf(p[1].y, p[2].y)) - .5f), y1 = (int)floorf(fmaxf(p[0].y, fmaxf(p[1].y, p[2].y)) - .5f); if (y0 < 0) y0 = 0; if (y1 >= H) y1 = H - 1;
  for (int y = y0; y <= y1; y++) {
    float yc = y + .5f, xa = FLT_MAX, xb = -FLT_MAX;
    for (int i = 0; i < 3; i++) { const V *u = p + i, *v = p + (i + 1) % 3; if ((u->y <= yc) != (v->y <= yc)) { float x = u->x + (yc - u->y) * (v->x - u->x) / (v->y - u->y); if (x < xa) xa = x; if (x > xb) xb = x; } }
    int x0 = (int)ceilf(xa - .5f), x1 = (int)ceilf(xb - .5f) - 1; if (x0 < 0) x0 = 0; if (x1 >= W) x1 = W - 1;
    for (int x = x0; x <= x1; x++) {
      float xc = x + .5f, w1 = ((xc - p[0].x) * (p[2].y - p[0].y) - (p[2].x - p[0].x) * (yc - p[0].y)) / a, w2 = ((p[1].x - p[0].x) * (yc - p[0].y) - (xc - p[0].x) * (p[1].y - p[0].y)) / a, w0 = 1 - w1 - w2;
      float z = w0 * p[0].z + w1 * p[1].z + w2 * p[2].z; int at = y * W + x; if (z <= Zb[at]) continue;
      float s = (w0 * p[0].s + w1 * p[1].s + w2 * p[2].s), q = (w0 * p[0].t + w1 * p[1].t + w2 * p[2].t); if (!ortho) { s /= z; q /= z; }
      int m = 0; if (!ortho) { float texel = 1 / (z * fx); while (m < 3 && texel > 1.1f) { texel /= 2; m++; } } else if (fx < 1) m = fx < .3f ? 2 : 1;
      int tw = t->w >> m, th = t->h >> m; float us = s / (1 << m) - .5f, vt = q / (1 << m) - .5f; int iu = (int)floorf(us), iv = (int)floorf(vt); float fu = us - iu, fv = vt - iv, c[3] = {0, 0, 0}, solid = 0;
      for (int k = 0; k < 4; k++) { int uu = ((iu + (k & 1)) % tw + tw) % tw, vv = ((iv + (k >> 1)) % th + th) % th; float w = ((k & 1) ? fu : 1 - fu) * ((k >> 1) ? fv : 1 - fv); int id = t->px[m][vv * tw + uu]; if (cut && id == 255) continue; solid += w; for (int j = 0; j < 3; j++) c[j] += w * TG[t->pal[id * 3 + j]]; }
      if (cut) { if (solid < .5f) continue; for (int j = 0; j < 3; j++) c[j] /= solid; }
      if (lm->d) {
        float ls = (s - lm->s0) / 16, lt = (q - lm->t0) / 16; if (ls < 0) ls = 0; if (lt < 0) lt = 0; if (ls > lm->w - 1) ls = lm->w - 1; if (lt > lm->h - 1) lt = lm->h - 1; int a0 = (int)ls, b0 = (int)lt, a1 = a0 + 1 < lm->w ? a0 + 1 : a0, b1 = b0 + 1 < lm->h ? b0 + 1 : b0; float fa = ls - a0, fb = lt - b0;
        for (int j = 0; j < 3; j++) { float g = (lm->d[(b0 * lm->w + a0) * 3 + j] * (1 - fa) + lm->d[(b0 * lm->w + a1) * 3 + j] * fa) * (1 - fb) + (lm->d[(b1 * lm->w + a0) * 3 + j] * (1 - fa) + lm->d[(b1 * lm->w + a1) * 3 + j] * fa) * fb; c[j] *= LG[(int)(g * 4)]; }
      } else if (!water) for (int j = 0; j < 3; j++) c[j] *= .02f;
      if (alpha >= 1) Zb[at] = z; for (int j = 0; j < 3; j++) Col[at * 3 + j] = Col[at * 3 + j] * (1 - alpha) + c[j] * alpha;
    }
  }
}
static void drawModel(int m, int mode, int amt, int pass) {
  Model *M = (Model *)AT(MODELS) + m; Face *F = AT(FACES); TexInfo *TI = AT(TEXI); Plane *P = AT(PLANES); float *Ve = AT(VERT); uint16_t *Ed = AT(EDGES); int32_t *Se = AT(SEDGE); uint8_t *Li = AT(LIGHT);
  for (int i = M->face; i < M->face + M->faces; i++) {
    Face *f = F + i; TexInfo *ti = TI + f->tex; Tx *t = tx + ti->mip; int water = t->name[0] == '!', see = water || (mode == 2 || mode == 5); if (starts(t->name, "sky") || starts(t->name, "aaatrigger") || starts(t->name, "null")) continue; if (see != pass) continue;
    Plane *p = P + f->plane; float sgn = f->side ? -1 : 1, dist = sgn * (p->n[0] * cam[0] + p->n[1] * cam[1] + p->n[2] * cam[2] - p->d); if (!ortho && dist < 0 && !water) continue; if (ortho && sgn * p->n[2] <= 0) continue;
    float v[64][5], smin = 1e9, tmin = 1e9, smax = -1e9, tmax = -1e9; int n = f->edges > 60 ? 60 : f->edges;
    for (int k = 0; k < n; k++) { int e = Se[f->edge + k]; float *q = Ve + 3 * (e >= 0 ? Ed[e * 2] : Ed[-e * 2 + 1]); memcpy(v[k], q, 12); double s = (double)q[0] * ti->v[0][0] + (double)q[1] * ti->v[0][1] + (double)q[2] * ti->v[0][2] + ti->v[0][3], u = (double)q[0] * ti->v[1][0] + (double)q[1] * ti->v[1][1] + (double)q[2] * ti->v[1][2] + ti->v[1][3]; v[k][3] = s; v[k][4] = u; if (s < smin) smin = s; if (s > smax) smax = s; if (u < tmin) tmin = u; if (u > tmax) tmax = u; }
    Lm lm = {0}; if (f->light >= 0 && f->styles[0] != 255 && !(ti->flags & 1)) { lm.s0 = floorf(smin / 16) * 16; lm.t0 = floorf(tmin / 16) * 16; lm.w = (int)(ceilf(smax / 16) - floorf(smin / 16)) + 1; lm.h = (int)(ceilf(tmax / 16) - floorf(tmin / 16)) + 1; lm.d = Li + f->light; }
    V o[70]; int c = 0; float cs[70][5];
    for (int k = 0; k < n; k++) { float *q = v[k], d[3] = {q[0] - cam[0], q[1] - cam[1], q[2] - cam[2]}; float a = d[0] * rgt[0] + d[1] * rgt[1] + d[2] * rgt[2], b = d[0] * upv[0] + d[1] * upv[1] + d[2] * upv[2], e = d[0] * fwd[0] + d[1] * fwd[1] + d[2] * fwd[2]; cs[k][0] = a; cs[k][1] = b; cs[k][2] = e; cs[k][3] = q[3]; cs[k][4] = q[4]; }
    for (int k = 0; k < n; k++) { float *a = cs[k], *b = cs[(k + 1) % n]; int ia = ortho || a[2] > 2, ib = ortho || b[2] > 2; float q[5]; for (int pass2 = 0; pass2 < 2; pass2++) { if (pass2 == 0) { if (!ia) continue; memcpy(q, a, 20); } else { if (ia == ib) continue; float u = (2 - a[2]) / (b[2] - a[2]); for (int j = 0; j < 5; j++) q[j] = a[j] + (b[j] - a[j]) * u; } V *z = o + c++; if (ortho) { z->x = W / 2.f + q[0] * fx; z->y = H / 2.f - q[1] * fx; z->z = 1 / (1 + q[2]); z->s = q[3]; z->t = q[4]; } else { float iz = 1 / q[2]; z->x = W / 2.f + q[0] * iz * fx; z->y = H / 2.f - q[1] * iz * fy; z->z = iz; z->s = q[3] * iz; z->t = q[4] * iz; } } }
    for (int k = 2; k < c; k++) { V tr[3] = {o[0], o[k - 1], o[k]}; shade(tr, t, &lm, water ? .75f : mode == 2 ? amt / 255.f : 1, t->name[0] == '{', water); }
  }
}
static int render(const char *skyf, const char *cams) {
  for (int i = 0; i < 256; i++) TG[i] = powf(i / 255.f, .8f);
  for (int i = 0; i < 1024; i++) { float f = powf(i / 1023.f, 2.5f); f = f <= .05f ? f / .05f * .125f : .125f + (f - .05f) / .95f * .875f; LG[i] = powf(f, .4f); }
  if (strcmp(skyf, "-")) { FILE *f = fopen(skyf, "rb"); if (fread(&SkyN, 4, 1, f) != 1) return 1; Sky = malloc(SkyN * SkyN * 18); if (!fread(Sky, 1, SkyN * SkyN * 18, f)) return 1; fclose(f); }
  int32_t *to = AT(TEX); tx = calloc(to[0], sizeof(Tx)); for (int i = 0; i < to[0]; i++) { uint8_t *m = (uint8_t *)to + to[i + 1]; if (to[i + 1] < 0) continue; memcpy(tx[i].name, m, 16); uint32_t *h = (uint32_t *)(m + 16); tx[i].w = h[0]; tx[i].h = h[1]; if (!h[2]) { printf("texture %s is not in the map\n", tx[i].name); continue; } for (int k = 0; k < 4; k++) tx[i].px[k] = m + h[2 + k]; tx[i].pal = m + h[5] + (h[0] / 8) * (h[1] / 8) + 2; }
  FILE *cf = fopen(cams, "r"); char out[1024]; int w, h; float yaw, pitch, fov;
  while (fscanf(cf, "%1023s %d %d %f %f %f %f %f %f", out, &w, &h, cam, cam + 1, cam + 2, &yaw, &pitch, &fov) == 9) {
    const int S = 2; W = w * S; H = h * S; Zb = calloc(W * H, 4); Col = calloc(W * H, 12); ortho = fov == 0; float y = yaw * M_PI / 180, p = pitch * M_PI / 180;
    if (ortho) { fx = W / yaw; fwd[0] = fwd[1] = 0; fwd[2] = -1; rgt[0] = 1; rgt[1] = rgt[2] = 0; upv[0] = upv[2] = 0; upv[1] = 1; }
    else { fwd[0] = cosf(y) * cosf(p); fwd[1] = sinf(y) * cosf(p); fwd[2] = sinf(p); rgt[0] = sinf(y); rgt[1] = -cosf(y); rgt[2] = 0; upv[0] = -cosf(y) * sinf(p); upv[1] = -sinf(y) * sinf(p); upv[2] = cosf(p); fx = fy = W / 2.f / tanf(fov * M_PI / 360); }
    if (Sky && !ortho) for (int i = 0; i < W * H; i++) { float a = (i % W + .5f - W / 2.f) / fx, b = (H / 2.f - i / W - .5f) / fy, d[3]; for (int j = 0; j < 3; j++) d[j] = fwd[j] + a * rgt[j] + b * upv[j]; float ax = fabsf(d[0]), ay = fabsf(d[1]), az = fabsf(d[2]), s, t; int k;
      if (ax >= ay && ax >= az) { k = d[0] > 0 ? 0 : 2; s = d[0] > 0 ? -d[1] / ax : d[1] / ax; t = d[2] / ax; } else if (ay >= az) { k = d[1] > 0 ? 1 : 3; s = d[1] > 0 ? d[0] / ay : -d[0] / ay; t = d[2] / ay; } else { k = d[2] > 0 ? 4 : 5; s = -d[1] / az; t = d[2] > 0 ? -d[0] / az : d[0] / az; }
      float us = (s + 1) / 2 * SkyN - .5f, vt = (1 - t) / 2 * SkyN - .5f; us = fmaxf(0, fminf(SkyN - 1.001f, us)); vt = fmaxf(0, fminf(SkyN - 1.001f, vt)); int u0 = us, v0 = vt; float fu = us - u0, fv = vt - v0; uint8_t *q = Sky + k * SkyN * SkyN * 3; for (int j = 0; j < 3; j++) { float c0 = q[(v0 * SkyN + u0) * 3 + j] * (1 - fu) + q[(v0 * SkyN + u0 + 1) * 3 + j] * fu, c1 = q[((v0 + 1) * SkyN + u0) * 3 + j] * (1 - fu) + q[((v0 + 1) * SkyN + u0 + 1) * 3 + j] * fu; Col[i * 3 + j] = (c0 * (1 - fv) + c1 * fv) / 255; } }
    for (int pass = 0; pass < 2; pass++) { drawModel(0, 0, 255, pass); for (int i = 0; i < nE; i++) if (E[i].model > 0 && !starts(E[i].cls, "trigger") && !starts(E[i].cls, "func_buyzone") && !starts(E[i].cls, "func_bomb_target") && !starts(E[i].cls, "func_ladder")) drawModel(E[i].model, E[i].mode, E[i].amt, pass); }
    uint8_t *o = malloc(w * h * 3); for (int yy = 0; yy < h; yy++) for (int x = 0; x < w; x++) for (int j = 0; j < 3; j++) { float s = 0; for (int k = 0; k < S * S; k++) { float c = Col[((yy * S + k / S) * W + x * S + k % S) * 3 + j]; s += c > 1 ? 1 : c; } o[(yy * w + x) * 3 + j] = s / (S * S) * 255 + .5f; }
    FILE *f = fopen(out, "wb"); fprintf(f, "P6 %d %d 255\n", w, h); fwrite(o, 1, w * h * 3, f); fclose(f); free(o); free(Zb); free(Col);
  }
  return 0;
}

// ---- ways
static int contents(int m, int hull, const float *p) { Clip *C = AT(CLIPN); Plane *P = AT(PLANES); int n = ((Model *)AT(MODELS))[m].head[hull]; while (n >= 0) { Plane *q = P + C[n].plane; float d = q->n[0] * p[0] + q->n[1] * p[1] + q->n[2] * p[2] - q->d; n = C[n].c[d < 0]; } return n; }
static int solids[512], nS;
static int blocked(float x, float y, float z) { float p[3] = {x, y, z}; for (int i = 0; i < nS; i++) if (contents(solids[i], 1, p) == -2) return 1; return 0; }
#define G 16
#define LV 6
typedef struct { float z; float t[2]; int32_t from[2]; } Cell;
static Cell *C; static int nx, ny; static float ox, oy;
static int cellAt(int ix, int iy, float z, int make) { Cell *c = C + (iy * nx + ix) * LV; for (int i = 0; i < LV; i++) { if (c[i].z == -99999) { if (!make) return -1; c[i].z = z; c[i].t[0] = c[i].t[1] = 1e9; return (iy * nx + ix) * LV + i; } if (fabsf(c[i].z - z) < 12) return (iy * nx + ix) * LV + i; } return -1; }
static float fall(float x, float y, float z) { if (blocked(x, y, z)) return -99999; float a = z; while (!blocked(x, y, a - 4)) { a -= 4; if (a < -4000) return -99999; } return a; }
typedef struct { float t; int c; } Q; static Q *hp; static int nh, cap;
static void push(float t, int c) { if (nh == cap) hp = realloc(hp, (cap = cap ? cap * 2 : 65536) * sizeof(Q)); int i = nh++; while (i && hp[(i - 1) / 2].t > t) { hp[i] = hp[(i - 1) / 2]; i = (i - 1) / 2; } hp[i] = (Q){t, c}; }
static Q pop(void) { Q r = hp[0], l = hp[--nh]; int i = 0; for (;;) { int k = i * 2 + 1; if (k >= nh) break; if (k + 1 < nh && hp[k + 1].t < hp[k].t) k++; if (hp[k].t >= l.t) break; hp[i] = hp[k]; i = k; } hp[i] = l; return r; }
static int nav(const char *out) {
  Model *M = AT(MODELS); solids[nS++] = 0; for (int i = 0; i < nE; i++) if (E[i].model > 0 && (starts(E[i].cls, "func_wall") || starts(E[i].cls, "func_breakable") || starts(E[i].cls, "func_pushable"))) solids[nS++] = E[i].model;
  ox = M->mins[0]; oy = M->mins[1]; nx = (M->maxs[0] - ox) / G + 1; ny = (M->maxs[1] - oy) / G + 1; C = malloc((size_t)nx * ny * LV * sizeof(Cell)); for (int i = 0; i < nx * ny * LV; i++) { C[i].z = -99999; C[i].from[0] = C[i].from[1] = -1; }
  const char *team[2] = {"info_player_deathmatch", "info_player_start"};
  for (int k = 0; k < 2; k++) { int count = 0, bad = 0;
    for (int i = 0; i < nE; i++) if (!strcmp(E[i].cls, team[k])) { count++; float *o = E[i].org; if (blocked(o[0], o[1], o[2])) { bad++; printf("  spawn stuck: %s %.0f %.0f %.0f\n", team[k], o[0], o[1], o[2]); continue; } int ix = (o[0] - ox) / G, iy = (o[1] - oy) / G; float z = fall(ox + ix * G, oy + iy * G, o[2]); if (z < -9999) continue; int c = cellAt(ix, iy, z, 1); if (c >= 0) { C[c].t[k] = 0; push(0, c); } }
    printf("%s: %d spawns, %d stuck\n", k ? "CT" : "T", count, bad);
    while (nh) { Q q = pop(); Cell *c = C + q.c; if (q.t > c->t[k]) continue; int ix = q.c / LV % nx, iy = q.c / LV / nx; float x = ox + ix * G, y = oy + iy * G;
      for (int d = 0; d < 8; d++) { static const int dx[8] = {1, -1, 0, 0, 1, 1, -1, -1}, dy[8] = {0, 0, 1, -1, 1, -1, 1, -1}; int jx = ix + dx[d], jy = iy + dy[d]; if (jx < 0 || jy < 0 || jx >= nx || jy >= ny) continue; float X = ox + jx * G, Y = oy + jy * G, len = G * (d > 3 ? 1.4142f : 1) / 250.f, z = c->z; static const float up[] = {0, 18, 45, 60}; static const float extra[] = {0, .01f, .35f, .7f};
        for (int u = 0; u < 4; u++) { if (u && blocked(x, y, z + up[u])) break; if (blocked(X, Y, z + up[u])) continue; if (d > 3 && (blocked(X, y, z + up[u]) || blocked(x, Y, z + up[u]))) continue; float nz = fall(X, Y, z + up[u]); if (nz < -9999 || z - nz > 220) break; int n = cellAt(jx, jy, nz, 1); if (n < 0) break; float t = q.t + len + extra[u]; if (t < C[n].t[k] - 1e-5f) { C[n].t[k] = t; C[n].from[k] = q.c; push(t, n); } break; } } } }
  for (int i = 0; i < nE; i++) if (!strcmp(E[i].cls, "func_bomb_target")) { Model *m = M + E[i].model; float best[2] = {1e9, 1e9}, mid[2] = {1e9, 1e9}, cx = (m->mins[0] + m->maxs[0]) / 2, cy = (m->mins[1] + m->maxs[1]) / 2, near = 1e9; for (int c = 0; c < nx * ny * LV; c++) if (C[c].z > -9999) { float x = ox + c / LV % nx * G, y = oy + c / LV / nx * G; if (x < m->mins[0] || x > m->maxs[0] || y < m->mins[1] || y > m->maxs[1] || C[c].z > m->maxs[2] + 36 || C[c].z < m->mins[2]) continue; float r = hypotf(x - cx, y - cy); for (int k = 0; k < 2; k++) if (C[c].t[k] < best[k]) best[k] = C[c].t[k]; if (r < near && C[c].t[0] < 1e8 && C[c].t[1] < 1e8) { near = r; mid[0] = C[c].t[0]; mid[1] = C[c].t[1]; } } printf("site at %.0f %.0f: T edge %.1f s, middle %.1f s | CT edge %.1f s, middle %.1f s\n", cx, cy, best[0], mid[0], best[1], mid[1]); }
  FILE *f = fopen(out, "wb"); int reach = 0; for (int c = 0; c < nx * ny * LV; c++) if (C[c].z > -9999 && (C[c].t[0] < 1e8 || C[c].t[1] < 1e8)) { float r[5] = {ox + c / LV % nx * G, oy + c / LV / nx * G, C[c].z, C[c].t[0], C[c].t[1]}; fwrite(r, 4, 5, f); reach++; } fclose(f); printf("%d cells of ground reached\n", reach); return 0;
}
// ---- holes
typedef struct { int32_t plane; int16_t c[2], mins[3], maxs[3]; uint16_t face, faces; } Node;
typedef struct { int32_t contents, vis; int16_t box[6]; uint16_t mark, marks; uint8_t amb[4]; } Leaf;
// Follows a line to the first thing in its way. hit: how far along (0..1) and through which node it went in.
static int line(int n, float a, float b, const float *p, const float *q, int node, float *at, int *through) {
  while (n >= 0) {
    Node *N0 = (Node *)AT(NODES) + n; Plane *P = (Plane *)AT(PLANES) + N0->plane; float u[2]; const float t[2] = {a, b};
    for (int i = 0; i < 2; i++) { float d = -P->d; for (int j = 0; j < 3; j++) d += P->n[j] * (p[j] + (q[j] - p[j]) * t[i]); u[i] = d; }
    if (u[0] >= 0 && u[1] >= 0) n = N0->c[0]; else if (u[0] < 0 && u[1] < 0) n = N0->c[1];
    else { float m = a + (b - a) * u[0] / (u[0] - u[1]); int side = u[0] < 0, r = line(N0->c[side], a, m, p, q, node, at, through); if (r) return r; node = n; n = N0->c[!side]; a = m; }
  }
  int c = ((Leaf *)AT(LEAF))[-n - 1].contents; if (c != -2 && c != -6) return 0; *at = a; *through = node; return c;
}
static int painted(int node, const float *x) {
  Node *N0 = (Node *)AT(NODES) + node; Face *F = AT(FACES); float *Ve = AT(VERT); uint16_t *Ed = AT(EDGES); int32_t *Se = AT(SEDGE); float *nn = ((Plane *)AT(PLANES))[N0->plane].n;
  for (int i = N0->face; i < N0->face + N0->faces; i++) { int pos = 1, neg = 1; for (int k = 0; k < F[i].edges; k++) { int e = Se[F[i].edge + k]; float *a = Ve + 3 * (e >= 0 ? Ed[e * 2] : Ed[-e * 2 + 1]), *b = Ve + 3 * (e >= 0 ? Ed[e * 2 + 1] : Ed[-e * 2]), d[3], g[3]; for (int j = 0; j < 3; j++) { d[j] = b[j] - a[j]; g[j] = x[j] - a[j]; } float l = sqrtf(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]), c = (nn[0] * (d[1] * g[2] - d[2] * g[1]) + nn[1] * (d[2] * g[0] - d[0] * g[2]) + nn[2] * (d[0] * g[1] - d[1] * g[0])) / (l + 1e-6f); if (c < -1.5f) pos = 0; if (c > 1.5f) neg = 0; } if (pos || neg) return 1; }
  return 0;
}
typedef struct { int k[3], n; float eye[3], x[3]; } Hole;
static int byCount(const void *a, const void *b) { return ((Hole *)b)->n - ((Hole *)a)->n; }
static int holes(const char *ground) {
  FILE *f = fopen(ground, "rb"); if (!f) return perror(ground), 1; float r[5]; Model *M = AT(MODELS); static Hole Ho[4096]; int nHo = 0, count = 0, rays = 0, seen = 0; uint32_t rnd = 7;
  while (fread(r, 4, 5, f) == 5) { if (count++ % 13) continue;
    for (int i = 0; i < 500; i++) { float d[3], l; do { for (int j = 0; j < 3; j++) { rnd = rnd * 1664525u + 1013904223u; d[j] = (rnd >> 8) / 8388608.f - 1; } l = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]; } while (l > 1 || l < .01f); l = 8000 / sqrtf(l); float p[3] = {r[0], r[1], r[2] + 17}, q[3] = {p[0] + d[0] * l, p[1] + d[1] * l, p[2] + d[2] * l}, t = 1; int th = -1, c = line(M->head[0], 0, 1, p, q, -1, &t, &th); rays++; if (c != -2 || th < 0) continue;
      int hid = 0; for (int e = 0; e < nE && !hid; e++) if (E[e].model > 0 && starts(E[e].cls, "func_wall")) { float t2 = 1; int h2; if (line(M[E[e].model].head[0], 0, 1, p, q, -1, &t2, &h2) && t2 <= t + .0005f) hid = 1; }
      float x[3]; for (int j = 0; j < 3; j++) x[j] = p[j] + (q[j] - p[j]) * t; if (hid || painted(th, x)) continue; seen++; int k[3] = {floorf(x[0] / 128), floorf(x[1] / 128), floorf(x[2] / 128)}, h = 0; while (h < nHo && memcmp(Ho[h].k, k, 12)) h++; if (h == nHo) { if (nHo == 4096) continue; memcpy(Ho[h].k, k, 12); memcpy(Ho[h].eye, p, 12); memcpy(Ho[h].x, x, 12); nHo++; } Ho[h].n++; } }
  fclose(f); qsort(Ho, nHo, sizeof(Hole), byCount); printf("%d of %d looks end at an unpainted wall, %d places\n", seen, rays, nHo);
  for (int i = 0; i < nHo && i < 25; i++) printf("  hole %d x at %.0f %.0f %.0f, seen from %.0f %.0f %.0f\n", Ho[i].n, Ho[i].x[0], Ho[i].x[1], Ho[i].x[2], Ho[i].eye[0], Ho[i].eye[1], Ho[i].eye[2]); return 0;
}
// ---- first sight
typedef struct { float p[3], t; } Spot;
static int byTime(const void *a, const void *b) { float d = ((Spot *)a)->t - ((Spot *)b)->t; return (d > 0) - (d < 0); }
static int sees(const float *p, const float *q) { Model *M = AT(MODELS); float t; int h; if (line(M->head[0], 0, 1, p, q, -1, &t, &h)) return 0; for (int e = 0; e < nE; e++) if (E[e].model > 0 && starts(E[e].cls, "func_wall") && E[e].mode == 0 && line(M[E[e].model].head[0], 0, 1, p, q, -1, &t, &h)) return 0; return 1; }
static int sight(const char *ground) {
  FILE *f = fopen(ground, "rb"); if (!f) return perror(ground), 1; static Spot S[2][40000]; int c[2] = {0, 0}; float r[5];
  while (fread(r, 4, 5, f) == 5) for (int k = 0; k < 2; k++) if (r[3 + k] < 14 && c[k] < 40000 && (int)floorf(r[0] / 16) % 3 == 0 && (int)floorf(r[1] / 16) % 3 == 0) S[k][c[k]++] = (Spot){{r[0], r[1], r[2] + 17}, r[3 + k]};
  fclose(f); for (int k = 0; k < 2; k++) qsort(S[k], c[k], sizeof(Spot), byTime); float best = 1e9; Spot got[8][2]; int n = 0;
  // the second at which both stand where they see each other; then the next earliest from elsewhere
  for (; n < 5; n++) { best = 1e9; Spot a, b; for (int i = 0; i < c[0] && S[0][i].t < best; i++) for (int j = 0; j < c[1] && S[1][j].t < best; j++) { int old = 0; for (int k = 0; k < n; k++) if (hypotf(S[0][i].p[0] - got[k][0].p[0], S[0][i].p[1] - got[k][0].p[1]) < 500 && hypotf(S[1][j].p[0] - got[k][1].p[0], S[1][j].p[1] - got[k][1].p[1]) < 500) old = 1; if (old || !sees(S[0][i].p, S[1][j].p)) continue; best = fmaxf(S[0][i].t, S[1][j].t); a = S[0][i]; b = S[1][j]; } if (best > 1e8) break; got[n][0] = a; got[n][1] = b; printf("first sight %.1f s: T at %.0f %.0f, CT at %.0f %.0f, %.0f apart\n", best, a.p[0], a.p[1], b.p[0], b.p[1], hypotf(a.p[0] - b.p[0], a.p[1] - b.p[1])); }
  return 0;
}
int main(int n, char **a) {
  if (n < 4) return fprintf(stderr, "usage: see the top of the source\n"), 2; FILE *f = fopen(a[2], "rb"); if (!f) return perror(a[2]), 1; fseek(f, 0, SEEK_END); long s = ftell(f); rewind(f); B = malloc(s); if (fread(B, 1, s, f) != (size_t)s) return 1; fclose(f); if (*(int *)B != 30) return fprintf(stderr, "not a GoldSrc map\n"), 1; L = (Lump *)(B + 4); ents();
  if (!strcmp(a[1], "sight")) return sight(a[3]); if (!strcmp(a[1], "holes")) return holes(a[3]); return !strcmp(a[1], "nav") ? nav(a[3]) : render(a[3], a[4]);
}
