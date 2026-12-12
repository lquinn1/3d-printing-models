// SPDX-License-Identifier: MIT
// Minimal CPU renderer for the hero image: z-buffer raster, shadow map (PCF),
// sky/ground ambient, key + fill light, screen-space AO and edge outlines.
// Supersampled; the Python driver downsamples.
//
// usage: raster scene.bin out.ppm W H ex ey ez tx ty tz fov_deg
// scene.bin: int32 N, then N * (9 float xyz, 3 float rgb)
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } v3;
static v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static v3 norm(v3 a) { float l = sqrtf(dot(a, a)); return l > 0 ? mul(a, 1.0f / l) : a; }
static float clampf(float v, float a, float b) { return v < a ? a : (v > b ? b : v); }

static int N;
static v3 *P, *C, *Nrm;

// ---------------------------------------------------------------- shadow map
#define SM 4096
static float *smap;
static v3 Ldir, Lu, Lv;           // light direction (towards light) and map axes
static float su0, sv0, sscale;    // map origin and pixels per mm

static void sm_project(v3 p, float *u, float *v, float *d) {
    *u = (dot(p, Lu) - su0) * sscale;
    *v = (dot(p, Lv) - sv0) * sscale;
    *d = dot(p, Ldir);            // larger = closer to the light
}

static void build_shadow(void) {
    smap = malloc(sizeof(float) * SM * SM);
    for (int i = 0; i < SM * SM; i++) smap[i] = -1e30f;
    float umin = 1e30, umax = -1e30, vmin = 1e30, vmax = -1e30;
    for (int i = 0; i < 3 * N; i++) {
        if (P[i].z < -4.0f) continue;          // fit the map to the objects, not the floor
        float u = dot(P[i], Lu), v = dot(P[i], Lv);
        if (u < umin) umin = u; if (u > umax) umax = u;
        if (v < vmin) vmin = v; if (v > vmax) vmax = v;
    }
    float pad = 0.08f * fmaxf(umax - umin, vmax - vmin);
    umin -= pad; vmin -= pad; umax += pad; vmax += pad;
    su0 = umin; sv0 = vmin;
    float span = fmaxf(umax - umin, vmax - vmin);
    sscale = (SM - 2) / span;
    for (int t = 0; t < N; t++) {
        float u[3], v[3], d[3];
        for (int k = 0; k < 3; k++) sm_project(P[3 * t + k], &u[k], &v[k], &d[k]);
        int x0 = (int)fmaxf(0, floorf(fminf(u[0], fminf(u[1], u[2]))));
        int x1 = (int)fminf(SM - 1, ceilf(fmaxf(u[0], fmaxf(u[1], u[2]))));
        int y0 = (int)fmaxf(0, floorf(fminf(v[0], fminf(v[1], v[2]))));
        int y1 = (int)fminf(SM - 1, ceilf(fmaxf(v[0], fmaxf(v[1], v[2]))));
        float area = (u[1] - u[0]) * (v[2] - v[0]) - (u[2] - u[0]) * (v[1] - v[0]);
        if (fabsf(area) < 1e-12f) continue;
        for (int y = y0; y <= y1; y++)
            for (int x = x0; x <= x1; x++) {
                float px = x + 0.5f, py = y + 0.5f;
                float w0 = ((u[1] - px) * (v[2] - py) - (u[2] - px) * (v[1] - py)) / area;
                float w1 = ((u[2] - px) * (v[0] - py) - (u[0] - px) * (v[2] - py)) / area;
                float w2 = 1 - w0 - w1;
                if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                float dd = w0 * d[0] + w1 * d[1] + w2 * d[2];
                float *s = &smap[y * SM + x];
                if (dd > *s) *s = dd;
            }
    }
}

static float shadow_at(v3 p, v3 n) {
    float u, v, d;
    v3 q = add(p, mul(n, 0.6f));                      // normal offset
    sm_project(q, &u, &v, &d);
    float lit = 0; int cnt = 0;
    for (int dy = -2; dy <= 2; dy++)
        for (int dx = -2; dx <= 2; dx++) {
            int x = (int)u + dx, y = (int)v + dy;
            cnt++;
            if (x < 0 || y < 0 || x >= SM || y >= SM) { lit += 1; continue; }
            if (d + 0.8f >= smap[y * SM + x]) lit += 1;
        }
    return lit / cnt;
}

// -------------------------------------------------------------------- camera
int main(int argc, char **argv) {
    if (argc < 12) { fprintf(stderr, "usage\n"); return 1; }
    FILE *f = fopen(argv[1], "rb");
    int32_t n; if (fread(&n, 4, 1, f) != 1) return 1; N = n;
    P = malloc(sizeof(v3) * 3 * N); C = malloc(sizeof(v3) * N); Nrm = malloc(sizeof(v3) * N);
    for (int t = 0; t < N; t++) {
        float b[12]; if (fread(b, 4, 12, f) != 12) return 1;
        for (int k = 0; k < 3; k++) P[3 * t + k] = V(b[3 * k], b[3 * k + 1], b[3 * k + 2]);
        C[t] = V(b[9], b[10], b[11]);
        Nrm[t] = norm(cross(sub(P[3 * t + 1], P[3 * t]), sub(P[3 * t + 2], P[3 * t])));
    }
    fclose(f);
    int W = atoi(argv[3]), H = atoi(argv[4]);
    v3 eye = V(atof(argv[5]), atof(argv[6]), atof(argv[7]));
    v3 tgt = V(atof(argv[8]), atof(argv[9]), atof(argv[10]));
    float fov = atof(argv[11]) * (float)M_PI / 180.0f;

    Ldir = norm(V(-0.62f, -0.55f, 1.15f));
    Lu = norm(cross(V(0, 0, 1), Ldir)); Lv = cross(Ldir, Lu);
    build_shadow();
    fprintf(stderr, "shadow map done (%d tris)\n", N);

    v3 fw = norm(sub(tgt, eye));
    v3 rt = norm(cross(fw, V(0, 0, 1)));
    v3 up = cross(rt, fw);
    float fpx = (H / 2.0f) / tanf(fov / 2);

    float *zb = malloc(sizeof(float) * W * H);       // 1/z (larger = closer)
    int32_t *id = malloc(sizeof(int32_t) * W * H);
    for (int i = 0; i < W * H; i++) { zb[i] = 0; id[i] = -1; }

    for (int t = 0; t < N; t++) {
        float sx[3], sy[3], iz[3]; int behind = 0;
        for (int k = 0; k < 3; k++) {
            v3 d = sub(P[3 * t + k], eye);
            float z = dot(d, fw);
            if (z < 1) { behind = 1; break; }
            sx[k] = W / 2.0f + fpx * dot(d, rt) / z;
            sy[k] = H / 2.0f - fpx * dot(d, up) / z;
            iz[k] = 1.0f / z;
        }
        if (behind) continue;
        int x0 = (int)fmaxf(0, floorf(fminf(sx[0], fminf(sx[1], sx[2]))));
        int x1 = (int)fminf(W - 1, ceilf(fmaxf(sx[0], fmaxf(sx[1], sx[2]))));
        int y0 = (int)fmaxf(0, floorf(fminf(sy[0], fminf(sy[1], sy[2]))));
        int y1 = (int)fminf(H - 1, ceilf(fmaxf(sy[0], fmaxf(sy[1], sy[2]))));
        float area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0]);
        if (fabsf(area) < 1e-9f) continue;
        for (int y = y0; y <= y1; y++)
            for (int x = x0; x <= x1; x++) {
                float px = x + 0.5f, py = y + 0.5f;
                float w0 = ((sx[1] - px) * (sy[2] - py) - (sx[2] - px) * (sy[1] - py)) / area;
                float w1 = ((sx[2] - px) * (sy[0] - py) - (sx[0] - px) * (sy[2] - py)) / area;
                float w2 = 1 - w0 - w1;
                if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                float z = w0 * iz[0] + w1 * iz[1] + w2 * iz[2];
                int i = y * W + x;
                if (z > zb[i]) { zb[i] = z; id[i] = t; }
            }
    }
    fprintf(stderr, "raster done\n");

    uint8_t *img = malloc(3 * W * H);
    v3 fill = norm(V(0.8f, 0.5f, 0.6f));
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            int i = y * W + x;
            float r, g, b;
            if (id[i] < 0) {                               // background gradient
                float k = (float)y / H;
                r = 0.93f - 0.10f * k; g = 0.95f - 0.09f * k; b = 0.98f - 0.07f * k;
            } else {
                int t = id[i];
                float z = 1.0f / zb[i];
                v3 ray = add(fw, add(mul(rt, (x + 0.5f - W / 2.0f) / fpx), mul(up, -(y + 0.5f - H / 2.0f) / fpx)));
                v3 p = add(eye, mul(ray, z));
                v3 nn = Nrm[t];
                if (dot(nn, ray) > 0) nn = mul(nn, -1);   // two-sided
                float sky = 0.5f + 0.5f * nn.z;
                float amb = 0.30f * sky + 0.14f * (1 - sky);
                float key = fmaxf(0, dot(nn, Ldir)) * shadow_at(p, nn);
                float fl = fmaxf(0, dot(nn, fill)) * 0.22f;
                v3 h = norm(sub(Ldir, norm(ray)));
                float spec = powf(fmaxf(0, dot(nn, h)), 40) * 0.18f * (key > 0 ? 1 : 0);
                v3 c = C[t];
                float lum = amb + 0.78f * key + fl;
                r = c.x * lum + spec; g = c.y * lum + spec; b = c.z * lum + spec;

                // screen-space AO
                float occ = 0; int cnt = 0; const int R = 14;
                static const int ox[8] = {1, 0, -1, 0, 1, -1, 1, -1}, oy[8] = {0, 1, 0, -1, 1, 1, -1, -1};
                for (int s = 1; s <= 3; s++)
                    for (int k = 0; k < 8; k++) {
                        int xx = x + ox[k] * R * s / 3, yy = y + oy[k] * R * s / 3;
                        if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
                        cnt++;
                        float zz = zb[yy * W + xx];
                        if (zz <= 0) continue;
                        float dz = 1.0f / zz;
                        float diff = z - dz;                  // neighbour closer to camera
                        if (diff > 1.0f && diff < 40.0f) occ += 1.0f - diff / 40.0f;
                    }
                float ao = cnt ? 1.0f - 0.55f * occ / cnt : 1.0f;
                r *= ao; g *= ao; b *= ao;

                // outlines: depth jump or crease to a neighbour
                int edge = 0;
                for (int k = 0; k < 4 && !edge; k++) {
                    int xx = x + ox[k], yy = y + oy[k];
                    if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
                    int j = yy * W + xx;
                    if (id[j] < 0) { edge = 1; break; }
                    float dz = fabsf(1.0f / zb[j] - z);
                    if (dz > 0.012f * z) edge = 1;
                    else if (id[j] != t && dot(Nrm[id[j]], Nrm[t]) < 0.6f && dot(Nrm[id[j]], Nrm[t]) > -0.6f) edge = 1;
                }
                if (edge) { r *= 0.35f; g *= 0.35f; b *= 0.35f; }
            }
            img[3 * i] = (uint8_t)(255 * clampf(powf(clampf(r, 0, 1), 1 / 1.1f), 0, 1));
            img[3 * i + 1] = (uint8_t)(255 * clampf(powf(clampf(g, 0, 1), 1 / 1.1f), 0, 1));
            img[3 * i + 2] = (uint8_t)(255 * clampf(powf(clampf(b, 0, 1), 1 / 1.1f), 0, 1));
        }
    FILE *o = fopen(argv[2], "wb");
    fprintf(o, "P6\n%d %d\n255\n", W, H);
    fwrite(img, 1, 3 * W * H, o);
    fclose(o);
    fprintf(stderr, "wrote %s\n", argv[2]);
    return 0;
}
