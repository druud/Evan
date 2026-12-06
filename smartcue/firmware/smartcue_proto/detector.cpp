// Port of detect() in tools/make_stroke.py; tools/check_firmware.py compares both on synthetic
// strokes.
#include "detector.h"
#include "params.h"
#include <math.h>

using namespace params;

static const char* FAULT_NAMES[N_FAULTS] = {"good", "wobble", "no pause", "decelerate", "raised",
                                            "short follow"};
static const char* PACE_NAMES[3] = {"soft", "right", "hard"};
static const int PRIORITY[] = {F_WOBBLE, F_NO_PAUSE, F_DECELERATE, F_RAISED, F_SHORT_FOLLOW};

const char* fault_name(int f) { return (f >= 0 && f < N_FAULTS) ? FAULT_NAMES[f] : "?"; }
const char* pace_name(int p) { return (p >= 0 && p < 3) ? PACE_NAMES[p] : "?"; }

StrokeResult detect(const float* ax, const float* up, const float* yaw_rate,
                    const float* pitch_rate, int n, int level, float* work) {
    StrokeResult r = {};
    const double dt = 1.0 / FS;
    const int n0 = (int)(T_ADDR_WIN * FS);
    if (n <= n0 || level < 1 || level > N_LEVELS) return r;
    double ax0 = 0, up0 = 0, yaw0 = 0, gp0 = 0;
    for (int i = 0; i < n0; i++) {
        ax0 += ax[i]; up0 += up[i]; yaw0 += yaw_rate[i]; gp0 += pitch_rate[i];
    }
    ax0 /= n0; up0 /= n0; yaw0 /= n0; gp0 /= n0;
    const double th0 = atan2(-ax0, up0);
    r.pitch = (float)(th0 * 180.0 / M_PI);
    int i_imp = -1;                             // first sample over the impact threshold
    for (int i = 0; i < n; i++)
        if (fabs(ax[i] - ax0) > IMPACT_G * G) { i_imp = i; break; }
    if (i_imp < 2) return r;
    r.i_impact = i_imp;
    float* a = work;                            // axial acceleration, gravity by the pitch
    float* v = work + n;                        // speed from address
    double th = th0, s = 0;
    int i_back = 0;
    for (int i = 0; i < i_imp; i++) {
        th += (pitch_rate[i] - gp0) * dt * M_PI / 180.0;
        a[i] = (float)(ax[i] - ax0 + G * (sin(th) - sin(th0)));
        s += a[i] * dt;
        v[i] = (float)s;
        if (v[i] < v[i_back]) i_back = i;
    }
    for (int i = i_imp; i < n; i++) {
        th += (pitch_rate[i] - gp0) * dt * M_PI / 180.0;
        a[i] = (float)(ax[i] - ax0 + G * (sin(th) - sin(th0)));
    }
    if (v[i_imp - 1] < V_SHOT_MIN) { r.i_impact = 0; return r; }   // a tap, not a shot
    int j = i_back;
    while (j > n0 && v[j] < -V_STILL) j--;
    const int b0 = j > n0 ? j : n0;             // start of the backswing
    j = i_imp - 1;
    while (j > i_back && v[j] > V_STILL) j--;
    const int d0 = j;
    while (j > i_back && fabs(v[j]) <= V_STILL) j--;
    r.pause = (float)((d0 - j) * dt);
    const int p0 = j + 1;
    const int q = (d0 - p0) / 4, c = (p0 + d0) / 2;
    double bias = INFINITY;
    if (r.pause >= ZUPT_MIN) {
        bias = 0;
        for (int i = p0 + q; i < d0 - q; i++) bias += a[i];
        bias /= (d0 - q) - (p0 + q);
    }
    double v_imp, v_peak = -1e9;
    if (fabs(bias) <= ZUPT_A) {                 // zero-velocity update: middle half of the pause
        double vd = 0;
        for (int i = c; i < i_imp; i++) {
            vd += (a[i] - bias) * dt;
            if (i >= d0 && vd > v_peak) v_peak = vd;
        }
        v_imp = vd;
    } else {
        for (int i = d0; i < i_imp; i++)
            if (v[i] > v_peak) v_peak = v[i];
        v_imp = v[i_imp - 1];
    }
    double psi = 0, line = 0, yaw_max = 0;      // heading; line: mean before the backswing
    for (int i = 0; i < b0; i++) {
        psi += (yaw_rate[i] - yaw0) * dt;
        line += psi;
    }
    line /= b0;
    for (int i = b0; i < i_imp; i++) {
        psi += (yaw_rate[i] - yaw0) * dt;
        if (i >= d0 && fabs(psi - line) > yaw_max) yaw_max = fabs(psi - line);
    }
    const int k0 = i_imp + (int)(SKIP_SPIKE * FS);
    double vb = 0, follow = 0;                  // from rest at the end, backwards
    for (int i = n - 1; i >= k0; i--) {
        vb -= a[i] * dt;
        if (vb > 0) follow += vb * dt;
    }
    r.v = (float)v_imp;
    r.yaw = (float)yaw_max;
    r.follow = (float)follow;
    if (yaw_max > YAW_MAX) r.faults |= 1u << F_WOBBLE;
    if (r.pause < PAUSE_MIN) r.faults |= 1u << F_NO_PAUSE;
    if (v_imp < DECEL_MAX * v_peak) r.faults |= 1u << F_DECELERATE;
    if (r.pitch > PITCH_MAX) r.faults |= 1u << F_RAISED;
    if (follow < FOLLOW_MIN * (FOLLOW_A + FOLLOW_B * v_imp)) r.faults |= 1u << F_SHORT_FOLLOW;
    const double ratio = v_imp / V_LEVEL[level];
    r.pace = ratio < PACE_LO ? PACE_SOFT
           : ratio > PACE_HI && level < N_LEVELS ? PACE_HARD : PACE_RIGHT;
    r.top = F_GOOD;
    for (int f : PRIORITY)
        if (r.faults & (1u << f)) { r.top = f; break; }
    r.ok = true;
    return r;
}
