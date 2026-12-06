#include "tracker.h"
#include "params.h"
#include <math.h>

using namespace params;

static const int BLOCK = 166;                   // samples, 50 ms at 3.33 kHz
static const int ADDR_BLOCKS = 8;               // 0.4 s still for address
static const float STD_AX = 0.15f;              // m/s^2, still block
static const float STD_YAW = 1.0f;              // deg/s, still block
static const float A_STILL = 0.04f;             // m/s^2, block mean off the address offset
static const float AFTER_MAX = 2.0f;            // s after impact at most in the window
static const float AFTER_STILL = 0.2f;          // s still after impact ends the window
static const float STATE_MAX = 10.0f;           // s in one state before the stroke is dropped

void Tracker::reset() {
    st = last_st = IDLE; i = i_state = 0; nb = 0; quiet_run = 0;
    s_ax = s2_ax = s_up = s_yaw = s2_yaw = s_a = s_gp = 0;
    v = x = x_min = 0;
}

TrackEvent Tracker::push(float ax, float up, float yaw, float pitch_rate) {
    TrackEvent ev = EV_NONE;
    double a = 0;                               // axial acceleration, gravity by the pitch
    if (st >= ADDRESS) {
        th += (pitch_rate - off_gp) / FS * M_PI / 180.0;
        a = ax - off_ax + G * (sin(th) - sin_th0);
    }
    if (st >= ADDRESS && st <= DELIVERY && fabs(ax - off_ax) > IMPACT_G * G) {
        st = AFTER;
        i_impact = i;
        ev = EV_IMPACT;
    }
    if (st >= ADDRESS && st < AFTER) {
        v += a / FS;
        x += v / FS;
    }
    s_ax += ax; s2_ax += (double)ax * ax; s_up += up; s_yaw += yaw; s2_yaw += (double)yaw * yaw;
    s_a += a; s_gp += pitch_rate;
    i++;
    if (++nb == BLOCK) {
        const double m_ax = s_ax / nb, m_yaw = s_yaw / nb;
        const double sd_ax = sqrt(fmax(0.0, s2_ax / nb - m_ax * m_ax));
        const double sd_yaw = sqrt(fmax(0.0, s2_yaw / nb - m_yaw * m_yaw));
        for (int k = 7; k > 0; k--) {
            hist_ax[k] = hist_ax[k - 1]; hist_up[k] = hist_up[k - 1]; hist_yaw[k] = hist_yaw[k - 1];
            hist_gp[k] = hist_gp[k - 1];
        }
        hist_ax[0] = m_ax; hist_up[0] = s_up / nb; hist_yaw[0] = m_yaw; hist_gp[0] = s_gp / nb;
        bool quiet = sd_ax < STD_AX && sd_yaw < STD_YAW;
        if (st >= ADDRESS) quiet = quiet && fabs(s_a / nb) < A_STILL;
        quiet_run = quiet ? quiet_run + 1 : 0;
        bool still = quiet_run >= 2;                // quiet for two blocks
        if (st >= ADDRESS && st < AFTER) still = still && fabs(v) < 2 * V_STILL;
        TrackEvent e2 = block_done(still);
        if (st != last_st) { last_st = st; i_state = i; }
        if (EV_NONE == ev) ev = e2;
        nb = 0;
        s_ax = s2_ax = s_up = s_yaw = s2_yaw = s_a = s_gp = 0;
    }
    return ev;
}

TrackEvent Tracker::block_done(bool still) {
    if (still && st >= ADDRESS && st < AFTER) v = 0;    // zero-velocity update
    const double back = set.back_share * L_LEVEL[set.level] * 1e-3;
    if (st >= ADDRESS && st < AFTER && i - i_state > STATE_MAX * FS) {
        st = IDLE;
        return EV_ABORT;
    }
    if ((ADDRESS == st || READY == st) && quiet_run >= ADDR_BLOCKS)
        addr_start = i - ADDR_BLOCKS * BLOCK;       // window starts with the last 0.4 s still
    switch (st) {
    case IDLE:
        if (quiet_run >= ADDR_BLOCKS) {
            double lo = hist_ax[0], hi = hist_ax[0];
            off_ax = off_up = off_yaw = off_gp = 0;
            for (int k = 0; k < ADDR_BLOCKS; k++) {
                off_ax += hist_ax[k]; off_up += hist_up[k]; off_yaw += hist_yaw[k];
                off_gp += hist_gp[k];
                lo = fmin(lo, hist_ax[k]); hi = fmax(hi, hist_ax[k]);
            }
            off_ax /= ADDR_BLOCKS; off_up /= ADDR_BLOCKS; off_yaw /= ADDR_BLOCKS;
            off_gp /= ADDR_BLOCKS;
            const double pitch = atan2(-off_ax, off_up) * 180.0 / M_PI;
            if (hi - lo < A_STILL && fabs(pitch) < 30.0) {
                addr_start = i - ADDR_BLOCKS * BLOCK;
                v = x = x_min = 0;
                th = atan2(-off_ax, off_up);
                sin_th0 = sin(th);
                st = ADDRESS;
                return EV_ADDRESS;
            }
        }
        break;
    case ADDRESS:
        if (!still) st = FEATHER;
        break;
    case FEATHER:
        if (still && fabs(x) < 0.05) {
            x = x_min = 0;
            st = READY;
            return EV_READY;
        }
        break;
    case READY:
        if (still) x = x_min = 0;
        else if (x < -0.02) st = BACK;
        break;
    case BACK:
        if (x < x_min) x_min = x;
        if (still && -x_min >= back) st = PAUSE;
        else if (still && x > -0.02) { x = x_min = 0; st = READY; }
        break;
    case PAUSE:
        if (!still) st = DELIVERY;
        else if ((quiet_run + 0.5) * BLOCK / FS >= set.deliver_pause) {
            st = DELIVERY;
            return EV_DELIVER;
        }
        break;
    case DELIVERY:
        break;
    case AFTER:
        if ((still && (quiet_run + 0.5) * BLOCK / FS >= AFTER_STILL)
            || i - i_impact >= AFTER_MAX * FS) {
            win_end = i;
            st = IDLE;
            return EV_DONE;
        }
        break;
    }
    return EV_NONE;
}
